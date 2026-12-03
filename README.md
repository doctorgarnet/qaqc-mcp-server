# Geochemical QA/QC MCP server

MCP server for geochemical assay QA/QC (Quality Assurance & Quality Control), built for a project *Build AI Apps with REST API & MCP*. 
The data provided is simply dummy data.

## What it has

| Type | Name | What it does |
|---|---|---|
| Tool | `check_crm_performance` | Z-score check of a CRM result (PASS, WARNING, FAIL) |
| Tool | `evaluate_duplicate_pair` | RPD check of an original and duplicate assay |
| Resource | `qaqc://crm-certificates` | Certified values and SDs of three synthetic CRMs |
| Resource | `qaqc://rules/{element}` | Maximum RPD limits for one analyte |
| Prompt | `review_qaqc_batch` | Review of an assay batch |
| Prompt | `explain_qaqc_failure` | Troubleshooting checklist for a CRM result outside limits |


## Glossary

### Geochemical QA/QC terms

| Term | Meaning |
|---|---|
| QA/QC | Quality assurance and quality control. QA is the process that helps prevent errors. QC is the checks that find errors in the results. |
| Assay | A laboratory measurement of how much of an element or compound is in a sample. |
| Analyte | The element or compound being measured (in this example they are: Fe, SiO2, Al2O3, P and LOI). |
| LOI | Loss on ignition. The mass a sample loses when it is heated. It is not an element, which is why this project says "analyte". |
| wt% | Weight percent. The unit used for all values in this project. |
| Batch | A group of samples sent to the lab and reported together. |
| CRM | Certified reference material. A sample with known (certified) values, used to check that the lab results are accurate. |
| Certified value | The accepted true value of an analyte in a CRM. |
| SD | Standard deviation. The normal spread of results around the certified value. |
| Z-score | How far a measured value is from the certified value, in SDs: (measured - certified) / SD. |
| PASS / WARNING / FAIL | Result of the CRM check. PASS: z-score within 2 (either direction). WARNING: more than 2 and up to 3. FAIL: more than 3. |
| Duplicate | A second result for the same sample, used to check precision (how repeatable the results are). |
| Field duplicate | A second sample taken at the same place in the field. It also shows sampling variability, so its limit is looser. |
| Lab duplicate | A second portion of the same sample analysed by the lab. It shows lab precision, so its limit is tighter. |
| RPD | Relative percent difference between an original and a duplicate: abs(a - b) / mean x 100. |
| Synthetic data | Made-up data created for learning. No real samples or results are used. |

### MCP and API terms

| Term | Meaning |
|---|---|
| MCP | Model Context Protocol. A standard way for AI applications to find and use tools, data and prompts from a server. |
| MCP server | The program that offers tools, resources and prompts (`qaqc_mcp_server.py`). |
| MCP client | The program that connects to the server and uses it. In this project, MCP Inspector. |
| Tool | An action the client can ask the server to run, for example `check_crm_performance`. |
| Resource | Read-only data the server offers as context, for example `qaqc://crm-certificates`. |
| Resource template | A resource whose URI has a placeholder, for example `qaqc://rules/{element}`. |
| Prompt | A reusable instruction template. The server fills in the values and returns text. |
| FastMCP | The Python library used to build the MCP server with decorators such as `@mcp.tool()`. |
| MCP Inspector | A tool for testing an MCP server, with a screen for tools, resources and prompts. |
| STDIO | A transport where the client starts the server and they talk through standard input and output. |
| Streamable HTTP | A transport where the server runs on its own and the client connects to a URL (here `http://127.0.0.1:8000/mcp`). |
| JSON-RPC | The message format used between the MCP client and server. |
| `isError` | A flag in a tool reply that shows the tool call failed, together with an error message. |
| REST API | A web interface where an application sends requests to URLs such as `/crm-check`. |
| FastAPI | The Python library used for the REST layer (`main.py`). |
| OpenAPI | A standard description of a REST API. FastAPI creates it automatically (`openapi.json`). |
| pytest | The Python tool used to run the automated tests. |


## Setup

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

```
python qaqc_mcp_server.py                      # Streamable HTTP at http://127.0.0.1:8000/mcp
python qaqc_mcp_server.py --transport stdio    # STDIO
```

Test with MCP Inspector (Node 22.19 or later):

```
npx @modelcontextprotocol/inspector python qaqc_mcp_server.py -- --transport stdio
npx @modelcontextprotocol/inspector --server-url http://127.0.0.1:8000/mcp --transport http
```

REST layer (FastAPI) and OpenAPI schema:

```
python -m uvicorn main:app --port 8080         # docs at http://127.0.0.1:8080/docs
```

## Tests

```
python -m pytest
```

## Folder guide

- `qaqc_core.py` – QA/QC calculations
- `qaqc_mcp_server.py` – MCP server (tools, resources, prompts)
- `main.py` and `openapi.json` – FastAPI layer and exported schema
- `docs/requests` and `docs/responses` – JSON-RPC request files and the real replies
- `docs/screenshots` – testing and debugging evidence
- `tests` – pytest tests
