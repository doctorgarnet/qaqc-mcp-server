"""Phase 1 test: the combined app used on Render serves REST and MCP from one entry point."""

from fastapi.testclient import TestClient

from qaqc_streamable_http_server import app


def test_health_and_crm_check_on_combined_app():
    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "ok"}
        reply = client.get("/crm-check", params={"crm_id": "CRM-HG01", "element": "Fe", "measured_value": 64.9})
        assert reply.json()["status"] == "PASS"

def test_docs_list_the_rest_routes():
    with TestClient(app) as client:
        paths = client.get("/openapi.json").json()["paths"]
        assert "/crm-check" in paths and "/duplicate-check" in paths and "/health" in paths
        
def test_mcp_endpoint_answers_initialize():
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    body = {"jsonrpc": "2.0", "id": 0, "method": "initialize",
            "params": {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "pytest", "version": "1"}}}
    with TestClient(app) as client:
        reply = client.post("/mcp/", json=body, headers=headers)
        assert reply.status_code == 200
        assert "Geochemical QAQC Server" in reply.text