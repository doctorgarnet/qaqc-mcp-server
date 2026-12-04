"""Single entry point for Render: FastAPI REST routes + FastMCP at /mcp (Session 14 pattern)."""

from fastapi import FastAPI

from main import app as rest_app          # Version 1 REST routes: /, /health, /crm-check, /duplicate-check
from qaqc_mcp_server import mcp           # Version 1 MCP server: tools, resources, prompts

mcp_app = mcp.http_app(path="/")          # MCP endpoint, mounted below at /mcp

app = FastAPI(title="Geochemical QAQC API + MCP", version="1.1.0", lifespan=mcp_app.lifespan)
app.include_router(rest_app.router)       # copy the V1 REST routes so they appear in /docs
app.mount("/mcp", mcp_app)                # MCP clients connect to /mcp/