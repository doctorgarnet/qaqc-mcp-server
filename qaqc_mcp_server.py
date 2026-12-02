"""Expose geochemical QA/QC checks through a local MCP server (same layout as weather_mcp_server.py)."""

import json

from fastmcp import FastMCP
from starlette.responses import PlainTextResponse

from qaqc_core import CRMS, RPD_LIMITS, check_crm, check_duplicate

mcp = FastMCP(name="Geochemical QAQC Server")


@mcp.tool()
def check_crm_performance(crm_id: str, element: str, measured_value: float) -> dict:
    """Check a certified reference material (CRM) result using a z-score.

    Args:
        crm_id: CRM id: CRM-HG01, CRM-MG02 or CRM-LG03.
        element: Analyte: Fe, SiO2, Al2O3, P or LOI.
        measured_value: Lab result in wt%.
    """
    return check_crm(crm_id, element, measured_value)


@mcp.tool()
def evaluate_duplicate_pair(element: str, original: float, duplicate: float, duplicate_type: str) -> dict:
    """Evaluate an original and duplicate assay pair using relative percent difference (RPD).

    Args:
        element: Analyte: Fe, SiO2, Al2O3, P or LOI.
        original: Original assay in wt%.
        duplicate: Duplicate assay in wt%.
        duplicate_type: 'field' or 'lab'.
    """
    return check_duplicate(element, original, duplicate, duplicate_type)


@mcp.resource("qaqc://crm-certificates", mime_type="application/json")
def crm_certificates() -> str:
    """Return the synthetic CRM catalogue: certified value and SD (wt%) for each analyte."""
    return json.dumps(CRMS, indent=2)


@mcp.resource("qaqc://rules/{element}", mime_type="application/json")
def element_rules(element: str) -> str:
    """Return the maximum RPD limits for one analyte (Fe, SiO2, Al2O3, P or LOI)."""
    if element not in RPD_LIMITS:
        raise ValueError(f"Choose one of: {', '.join(RPD_LIMITS)}.")
    return json.dumps({"element": element, "max_rpd_pct": RPD_LIMITS[element]}, indent=2)


@mcp.prompt()
def review_qaqc_batch(batch_id: str, element: str, results: str) -> str:
    """Prepare a review of an assay batch that ends in an accept, hold or re-assay decision."""
    return (
        f"You are a geochemist reviewing QA/QC for batch {batch_id}, analyte {element}.\n"
        f"Results supplied: {results}\n"
        f"1. Read qaqc://crm-certificates and qaqc://rules/{element}.\n"
        "2. Call check_crm_performance for each CRM result.\n"
        "3. Call evaluate_duplicate_pair for each duplicate pair.\n"
        "4. Give a table of the checks, then an overall decision: ACCEPT, HOLD or RE-ASSAY, with one sentence why."
    )


@mcp.prompt()
def explain_qaqc_failure(crm_id: str, element: str, measured_value: float) -> str:
    """Prepare a troubleshooting checklist for a CRM result that is outside limits."""
    return (
        f"A lab reported {element} = {measured_value} wt% for {crm_id}.\n"
        "1. Call check_crm_performance with these values.\n"
        "2. If the status is PASS, say so and stop.\n"
        "3. Otherwise explain the z-score in plain language, then list likely causes under: "
        "sample handling, preparation, instrument or calibration, and data entry.\n"
        "4. End with a recommended action for the batch."
    )


@mcp.custom_route("/health", methods=["GET"])
async def health(request):
    """Health check used in Session 6: the response body should be OK."""
    return PlainTextResponse("OK")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run the QA/QC MCP server.")
    parser.add_argument(
        "--transport", choices=("http", "stdio"), default="http",
        help="Choose HTTP for separate terminals or stdio for a client-managed subprocess.",
    )
    args = parser.parse_args()
    if args.transport == "stdio":
        # Reserve stdout for protocol messages when connected through pipes.
        mcp.run(transport="stdio")
    else:
        # HTTP remains the default for the two-terminal lesson.
        mcp.run(
            transport="http",  # Use Streamable HTTP.
            host="127.0.0.1",  # Accept connections from this computer.
            port=8000,  # Serve MCP requests at http://127.0.0.1:8000/mcp.
        )
