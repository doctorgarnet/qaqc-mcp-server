"""Replay every file in docs/requests/ against the running HTTP server and save the replies.

Start the server first:  python qaqc_mcp_server.py
Then:                    python scripts/capture_responses.py
"""
import json
from pathlib import Path

import httpx

URL = "http://127.0.0.1:8000/mcp"
ROOT = Path(__file__).resolve().parent.parent
headers = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
    "MCP-Protocol-Version": "2025-06-18",
}


def body_of(response):
    if "text/event-stream" in response.headers.get("content-type", ""):
        for line in response.text.splitlines():
            if line.startswith("data:"):
                return json.loads(line[5:].strip())
    return response.json() if response.text.strip() else {"http_status": response.status_code}


with httpx.Client(timeout=15) as client:
    for path in sorted((ROOT / "docs" / "requests").glob("*.json")):
        r = client.post(URL, json=json.loads(path.read_text(encoding="utf-8")), headers=headers)
        if r.headers.get("mcp-session-id"):
            headers["Mcp-Session-Id"] = r.headers["mcp-session-id"]
        out = body_of(r)
        (ROOT / "docs" / "responses" / path.name).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        kind = "isError" if out.get("result", {}).get("isError") else "error" if "error" in out else "ok"
        print(f"{r.status_code}  {kind:8}  {path.name}")
