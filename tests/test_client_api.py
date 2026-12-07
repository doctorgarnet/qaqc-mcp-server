"""Client tests: the MCP server and Gemini are replaced by fakes, so no network or key is needed."""

from fastapi.testclient import TestClient

import qaqc_client_api as client_api
from qaqc_client_api import app

BODY = {"crm_id": "CRM-HG01", "element": "Fe", "measured_value": 64.9}
FAKE_RESULT = {"crm_id": "CRM-HG01", "element": "Fe", "measured_value": 64.9,
               "certified_value": 65.0, "z_score": -0.2, "status": "PASS"}


def test_health():
    assert TestClient(app).get("/health").json() == {"status": "ok"}


def test_explain_returns_result_and_explanation(monkeypatch):
    async def fake_mcp(name, args):
        assert name == "check_crm_performance" and args["crm_id"] == "CRM-HG01"
        return FAKE_RESULT

    async def fake_llm(text):
        assert "PASS" in text
        return "The result is within limits."

    monkeypatch.setattr(client_api, "call_mcp_tool", fake_mcp)
    monkeypatch.setattr(client_api, "call_llm", fake_llm)
    reply = TestClient(app).post("/explain", json=BODY)
    assert reply.status_code == 200
    assert reply.json()["result"]["status"] == "PASS"
    assert reply.json()["explanation"] == "The result is within limits."


def test_explain_without_key_returns_503(monkeypatch):
    async def fake_mcp(name, args):
        return FAKE_RESULT

    monkeypatch.setattr(client_api, "call_mcp_tool", fake_mcp)
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    assert TestClient(app).post("/explain", json=BODY).status_code == 503


def test_explain_rejects_unknown_element():
    assert TestClient(app).post("/explain", json={**BODY, "element": "Au"}).status_code == 422
