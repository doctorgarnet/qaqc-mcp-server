# Teaching companion to Session 2: Creating APIs with FastAPI (QA/QC version).
# Run with:  python -m uvicorn main:app --port 8080     then open http://127.0.0.1:8080/docs

from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from qaqc_core import check_crm, check_duplicate

Element = Literal["Fe", "SiO2", "Al2O3", "P", "LOI"]


class CRMResult(BaseModel):
    crm_id: str = Field(description="CRM id")
    element: str = Field(description="Analyte")
    measured_value: float = Field(description="Lab result in wt%")
    certified_value: float = Field(description="Certified value in wt%")
    z_score: float = Field(description="(measured - certified) / SD")
    status: str = Field(description="PASS, WARNING or FAIL")


class DuplicateResult(BaseModel):
    element: str = Field(description="Analyte")
    duplicate_type: str = Field(description="field or lab")
    rpd_pct: float = Field(description="Relative percent difference in %")
    max_rpd_pct: float = Field(description="Maximum allowed RPD in %")
    status: str = Field(description="PASS or FAIL")


app = FastAPI(title="Geochemical QAQC API", version="1.0.0")


@app.get("/")
def root():
    """Describe the service and link to its documentation."""
    return {"message": "Geochemical QAQC API", "docs": "/docs"}


@app.get("/health")
def health():
    """Report that the service is running."""
    return {"status": "ok"}


@app.get("/crm-check", response_model=CRMResult)
def crm_check(crm_id: str, element: Element, measured_value: float = Query(ge=0)):
    """Check a CRM result using a z-score."""
    try:
        return check_crm(crm_id, element, measured_value)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.get("/duplicate-check", response_model=DuplicateResult)
def duplicate_check(element: Element, original: float, duplicate: float, duplicate_type: Literal["field", "lab"]):
    """Evaluate an original and duplicate pair using RPD."""
    try:
        return check_duplicate(element, original, duplicate, duplicate_type)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
