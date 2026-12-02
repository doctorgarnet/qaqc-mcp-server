"""QA/QC calculations shared by the MCP server and the FastAPI app (synthetic data only)."""

# Fictional CRMs: element -> (certified value in wt%, standard deviation).
CRMS = {
    "CRM-HG01": {"Fe": (64.50, 0.25), "SiO2": (2.90, 0.12), "Al2O3": (1.80, 0.08), "P": (0.060, 0.004), "LOI": (3.60, 0.15)},
    "CRM-MG02": {"Fe": (58.20, 0.30), "SiO2": (6.10, 0.20), "Al2O3": (2.90, 0.12), "P": (0.110, 0.006), "LOI": (6.40, 0.20)},
    "CRM-LG03": {"Fe": (50.80, 0.35), "SiO2": (12.40, 0.30), "Al2O3": (4.30, 0.15), "P": (0.080, 0.005), "LOI": (5.10, 0.18)},
}

# Illustrative maximum relative percent difference (%) per analyte and duplicate type.
RPD_LIMITS = {
    "Fe": {"field": 2.0, "lab": 1.0},
    "SiO2": {"field": 10.0, "lab": 5.0},
    "Al2O3": {"field": 10.0, "lab": 5.0},
    "P": {"field": 15.0, "lab": 5.0},
    "LOI": {"field": 10.0, "lab": 5.0},
}


def check_crm(crm_id: str, element: str, measured_value: float) -> dict:
    """Return the z-score and status of a CRM result: |z| <= 2 PASS, <= 3 WARNING, else FAIL."""
    crm_id = crm_id.strip().upper()
    if crm_id not in CRMS:
        raise ValueError(f"Unknown CRM id. Choose one of: {', '.join(CRMS)}.")
    if element not in RPD_LIMITS:
        raise ValueError(f"Unknown analyte. Choose one of: {', '.join(RPD_LIMITS)}.")
    if measured_value < 0:
        raise ValueError("measured_value cannot be negative.")

    certified, sd = CRMS[crm_id][element]
    z = (measured_value - certified) / sd
    status = "PASS" if abs(z) <= 2 else "WARNING" if abs(z) <= 3 else "FAIL"
    return {
        "crm_id": crm_id,
        "element": element,
        "measured_value": measured_value,
        "certified_value": certified,
        "z_score": round(z, 3),
        "status": status,
    }


def check_duplicate(element: str, original: float, duplicate: float, duplicate_type: str) -> dict:
    """Return the RPD of an original/duplicate pair and whether it is within the limit."""
    if element not in RPD_LIMITS:
        raise ValueError(f"Unknown analyte. Choose one of: {', '.join(RPD_LIMITS)}.")
    if duplicate_type not in ("field", "lab"):
        raise ValueError("duplicate_type must be 'field' or 'lab'.")
    if original < 0 or duplicate < 0:
        raise ValueError("Assay values cannot be negative.")
    mean = (original + duplicate) / 2
    if mean == 0:
        raise ValueError("Both values are zero, so RPD cannot be calculated.")

    rpd = abs(original - duplicate) / mean * 100
    limit = RPD_LIMITS[element][duplicate_type]
    return {
        "element": element,
        "duplicate_type": duplicate_type,
        "rpd_pct": round(rpd, 3),
        "max_rpd_pct": limit,
        "status": "PASS" if rpd <= limit else "FAIL",
    }
