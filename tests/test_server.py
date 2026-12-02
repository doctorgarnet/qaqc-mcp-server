"""Quick checks that the server works. Run:  python -m pytest -q"""
import asyncio
import json

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from qaqc_mcp_server import mcp


def run(coro):
    return asyncio.run(coro)


async def _call(name, args):
    async with Client(mcp) as c:
        return await c.call_tool(name, args)


def test_lists_all_primitives():
    async def go():
        async with Client(mcp) as c:
            return await c.list_tools(), await c.list_resources(), await c.list_resource_templates(), await c.list_prompts()
    tools, resources, templates, prompts = run(go())
    assert len(tools) == 2 and len(resources) == 1 and len(templates) == 1 and len(prompts) == 2


@pytest.mark.parametrize("value, status", [(58.25, "PASS"), (58.9, "WARNING"), (59.3, "FAIL")])
def test_crm_status(value, status):
    r = run(_call("check_crm_performance", {"crm_id": "CRM-MG02", "element": "Fe", "measured_value": value}))
    assert r.structured_content["status"] == status


def test_duplicate_pair():
    r = run(_call("evaluate_duplicate_pair", {"element": "Fe", "original": 58.1, "duplicate": 58.4, "duplicate_type": "field"}))
    assert r.structured_content["status"] == "PASS"


def test_unknown_crm_is_an_error():
    with pytest.raises(ToolError, match="Unknown CRM id"):
        run(_call("check_crm_performance", {"crm_id": "CRM-XX", "element": "Fe", "measured_value": 58.0}))


def test_resources_and_prompts():
    async def go():
        async with Client(mcp) as c:
            cat = await c.read_resource("qaqc://crm-certificates")
            rules = await c.read_resource("qaqc://rules/Fe")
            prompt = await c.get_prompt("explain_qaqc_failure", {"crm_id": "CRM-LG03", "element": "SiO2", "measured_value": "13.6"})
            return cat, rules, prompt
    cat, rules, prompt = run(go())
    assert set(json.loads(cat[0].text)) == {"CRM-HG01", "CRM-MG02", "CRM-LG03"}
    assert json.loads(rules[0].text)["max_rpd_pct"]["lab"] == 1.0
    assert "check_crm_performance" in prompt.messages[0].content.text
