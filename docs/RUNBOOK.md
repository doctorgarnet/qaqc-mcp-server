# Runbook: QA/QC MCP server (course-aligned version)

Estimated time: **5 to 6 hours** (my estimate). Do the phases in order. Each has a "done when" check.
Commands: PowerShell on Windows; replace `<you>` with `doctorgarnet`.

## Files in this project

| File | Purpose | Based on |
|---|---|---|
| `qaqc_mcp_server.py` | The MCP server: 2 tools, 2 resources (1 fixed, 1 template), 2 prompts, `/health` | `weather_mcp_server.py` (Session 5) |
| `qaqc_core.py` | Synthetic data and the two calculations | the `get_weather` function, moved to its own file |
| `main.py` | FastAPI app with Pydantic models, `/docs` and OpenAPI | `main.py` (Session 2) |
| `openapi.json` | OpenAPI schema (exported from `main.py`) | `/openapi.json` |
| `docs/requests/` | 17 JSON-RPC request files (all primitives + error cases) | Session 3 JSON-RPC |
| `docs/responses/` | Real server replies to those requests | |
| `tests/test_server.py` | 7 quick checks | optional |

## Phase 0. Lecturer approval (15 min)

Send the email (reuse `LECTURER_EMAIL.md` from the first package). Wait for the reply before Phase 3. Screenshot it as `S00_lecturer_approval`.

## Phase 1. Set up (45 min)

1. Check: `python --version` (3.10+), `node --version` (**22.19+**), `git --version`.
2. On GitHub create an empty repo `qaqc-mcp-server`. Clone it and `cd` into it.
3. `python -m venv .venv` then `.venv\Scripts\Activate.ps1` (if blocked: `Set-ExecutionPolicy -Scope Process RemoteSigned`).
4. Add `requirements.txt` and `.gitignore`, then `python -m pip install -r requirements.txt`.

**Done when:** `python -c "import fastmcp, fastapi; print(fastmcp.__version__)"` prints a version.
**Commit:** `chore: project skeleton and requirements`

## Phase 2. Core logic (20 min)

Add `qaqc_core.py`. Read it: you must be able to explain the two formulas.
- z = (measured − certified) / SD. |z| ≤ 2 PASS, ≤ 3 WARNING, above 3 FAIL.
- RPD = |original − duplicate| / mean × 100, compared with the limit for that analyte and duplicate type.

Check by hand: CRM-MG02 Fe certified 58.20, SD 0.30. Measured 58.90 gives z = 0.70 / 0.30 = 2.333, so WARNING.
**Commit:** `feat: synthetic CRM data and QA/QC calculations`

## Phase 3. MCP server and Inspector on STDIO (1 h)

Add `qaqc_mcp_server.py`. (Better history: add it in three passes, tools first, then resources, then prompts, and commit each.)

Run Inspector exactly as in Session 5:
```
npx @modelcontextprotocol/inspector python qaqc_mcp_server.py -- --transport stdio
```
Open the URL it prints (it contains a token; use the whole URL). Transport = STDIO, **Connect**, then:
- Tools: List Tools, run `check_crm_performance` with `CRM-MG02`, `Fe`, `58.9`. Expect `z_score 2.333`, `WARNING`.
- Run `evaluate_duplicate_pair` with `Fe`, `58.1`, `58.4`, `field`. Expect `PASS`.
- Resources: read `qaqc://crm-certificates`; then the template `qaqc://rules/{element}` with `Fe`.
- Prompts: get `explain_qaqc_failure` with `CRM-LG03`, `SiO2`, `13.6`.

**Screenshots:** S01 connected (STDIO visible), S02 tools list, S03 tool result, S04 fixed resource, S05 template resource, S06 prompt.
**Commit:** `feat: add QA/QC tools, resources and prompts (STDIO tested)`

## Phase 4. Streamable HTTP (45 min)

Terminal 1 (venv active): `python qaqc_mcp_server.py`  (serves `http://127.0.0.1:8000/mcp`)
Browser: `http://127.0.0.1:8000/health` should show `OK`.
Terminal 2:
```
npx @modelcontextprotocol/inspector --server-url http://127.0.0.1:8000/mcp --transport http
```
Transport = Streamable HTTP, URL shown, **Connect**. Repeat one tool, one resource, one prompt.

**Screenshots:** S07 connected (URL visible), S08 tool result, S09 resource, S10 prompt, S11 Terminal 1 showing request logs, S12 `/health`.

## Phase 5. Error handling evidence (20 min)

In Inspector (either transport), screenshot each with the input and response visible:

| Case | Input | What you see |
|---|---|---|
| S13 tool error | `crm_id = CRM-XX` | `isError: true`, "Unknown CRM id..." |
| S14 tool error | `element = Cu` | `isError: true`, "Unknown analyte..." |
| S15 resource error | read `qaqc://rules/Cu` | error "Choose one of: Fe, SiO2, Al2O3, P, LOI." |
| S16 prompt error | omit `element` and `measured_value` | error "Missing required arguments" |

Know the difference: a tool failure comes back as a normal result with `isError: true`; a resource or prompt failure comes back as a JSON-RPC `error` object.

## Phase 6. JSON request files (30 min)

`docs/requests/` already has 17 files. With the HTTP server running:
```
python scripts/capture_responses.py
```
Open two or three request/response pairs side by side and read them. This is the JSON-RPC you describe in the demo.
**Done when:** `docs/responses/` has 17 files. Screenshot the terminal output as S17.
**Commit:** `test: JSON-RPC request files and captured responses`

## Phase 7. FastAPI and OpenAPI (20 min)

```
python -m uvicorn main:app --port 8080
```
Open `http://127.0.0.1:8080/docs`; try `/crm-check` (crm_id `CRM-MG02`, element `Fe`, measured_value `58.9`). Screenshot S18. Open `/openapi.json`, confirm it matches `openapi.json` in the repo (it lists `/`, `/health`, `/crm-check`, `/duplicate-check`).
**Commit:** `feat: FastAPI app and OpenAPI schema`

Optional: `python -m pytest -q` shows 7 passed (S19).

## Phase 8. Debugging evidence (30 min)

Do each on a branch (`git checkout -b fault-drill`), screenshot the symptom, fix it, commit the fix. I checked each of these behaves as described.

| Break it by | Symptom | Fix |
|---|---|---|
| Delete `@mcp.tool()` above `evaluate_duplicate_pair` | Inspector lists only one tool | Restore the decorator |
| Change `{element}` to `{analyte}` in the template URI | Server fails to start: "Required function arguments {'element'} must be a subset of the URI path parameters {'analyte'}" | Make the URI placeholder and the function argument the same name |
| Read `qaqc://rule/Fe` (typo) | "Resource not found" | Use the exact URI from `resources/list` |
| Stop Terminal 1, or use the wrong port | Inspector "Connection Error" | Start the server; URL must be `http://127.0.0.1:8000/mcp` |

Label these in the journal as deliberate fault drills. Real errors you hit by accident are better evidence, so screenshot those too.

## Phase 9. Journal, git, submit (1 h)

1. Update the journal (`DEVELOPMENT_JOURNAL.docx` from the first package): edit the Planning bullets to match this version, fill the commit table, and write Challenges, Key learning and Reflection yourself.
2. Put screenshots in `docs/screenshots/`.
3. `git add -A`, `git commit -m "docs: journal and screenshots"`, `git tag -a v1.0.0 -m "Submission"`, `git push --follow-tags`.
4. Zip the folder **without** `.venv`. Upload to Blackboard with **Browse Computer**: code ZIP, journal `.docx`, screenshots.

**Checklist:** code, error handling, git link, journal, 17 request files, `openapi.json`, screenshots (STDIO, HTTP, tool success, resource retrieval, debugging).

## Phase 10. Demo (45 min)

Run it live in about three minutes: start the server, connect Inspector, one tool, one resource, one prompt, one error. Then say the chain out loud without notes:

> Inspector (client) → transport (STDIO pipe, or HTTP POST to `/mcp`) → JSON-RPC message (`initialize`, `tools/call`, `resources/read`, `prompts/get`) → FastMCP checks the arguments against the schema from my type hints and routes the call → my decorated function → `qaqc_core.py` does the calculation → result returns the same way.

- **Tool:** an action with inputs. `check_crm_performance` returns a z-score and status.
- **Resource:** read-only reference data. The template fills `{element}` to return different limits.
- **Prompt:** a reusable instruction template. It doesn't call the model or run tools; it tells the model to use the tool so the numbers are reproducible.
- **Fixing a fault:** say the symptom, which link in the chain failed, the fix, then re-run to prove it.
