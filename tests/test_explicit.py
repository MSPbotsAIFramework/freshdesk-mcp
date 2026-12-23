# Copyright 2026 MSPbots.ai
# SPDX-License-Identifier: Apache-2.0
"""Generated tools shipped switched off, over HTTP as a gateway or the Context Engine calls this server (T-725). Mocked transport only."""
import json

import httpx
import pytest
from starlette.testclient import TestClient

from freshdesk_mcp.__main__ import build_http_app
from freshdesk_mcp.server import create_mcp_server
from freshdesk_mcp.tools import explicit, generated as G
from freshdesk_mcp.tools.generated_ops import NEVER_SERVED as NEVER
from freshdesk_mcp.tools.generated_ops import OPS

OPEN = {explicit.HEADER: "1"}
CREDS = {"X-Freshdesk-Domain": "acme", "X-Freshdesk-Api-Key": "key"}


def _ops(cls):
    return [o["name"] for o in OPS if o["cls"] == cls and o["name"] not in NEVER]


def _all():
    return [o["name"] for o in OPS if o["name"] not in NEVER]


@pytest.fixture
def rpc(monkeypatch):
    sent = []

    async def send(client, request, **kw):
        sent.append(request)
        return httpx.Response(200, json={"data": {}}, request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    with TestClient(build_http_app(create_mcp_server(check_grant=explicit.opened))) as client:

        def call(method, params=None, headers=None):
            r = client.post(
                "/mcp",
                json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}},
                headers={"Accept": "application/json, text/event-stream", **CREDS, **(headers or {})},
            )
            assert r.status_code == 200, r.text
            if r.headers["content-type"].startswith("text/event-stream"):
                data = next(line[5:] for line in r.text.splitlines() if line.startswith("data:"))
                return json.loads(data)["result"]
            return r.json()["result"]

        call.sent = sent
        yield call


def tools(result):
    return {t["name"]: t for t in result["tools"]}


def test_listed_only_with_the_header(rpc):
    before = tools(rpc("tools/list"))
    after = tools(rpc("tools/list", headers=OPEN))
    new = set(after) - set(before)
    assert new == set(_all()) and new
    assert all(after[n]["_meta"][explicit.MARK] is True for n in new)
    assert {n: after[n] for n in before} == before
    assert set(tools(rpc("tools/list"))) == set(before)
    assert not set(before) & set(_all())  # no generated tool is visible without the header
    assert not rpc.sent


def test_a_generated_read_is_refused_without_the_header_and_runs_with_it(rpc):
    name = _ops("read")[0]
    refused = rpc("tools/call", {"name": name, "arguments": {}})
    assert refused["isError"] and "Unknown tool" in refused["content"][0]["text"]
    assert not rpc.sent
    opened = rpc("tools/call", {"name": name, "arguments": {}}, OPEN)
    assert "Unknown tool" not in opened["content"][0]["text"]  # past the gate: it ran, or failed on its own arguments
    assert len(rpc.sent) <= 1


@pytest.mark.parametrize("cls", ["read", "restricted_read", "write", "high_risk"])
def test_every_class_is_listed_with_the_header_and_hidden_without(rpc, cls):
    names = set(_ops(cls))
    assert names
    assert not names & set(tools(rpc("tools/list")))
    listed = tools(rpc("tools/list", headers=OPEN))
    assert names <= set(listed)
    assert all(listed[n]["_meta"][explicit.MARK] is True for n in names)
    for name in sorted(names)[:5]:
        refused = rpc("tools/call", {"name": name, "arguments": {}})
        assert refused["isError"] and "Unknown tool" in refused["content"][0]["text"]
    assert not rpc.sent


def test_secret_returning_tools_are_listed_like_the_others(rpc):
    assert not NEVER
    listed = tools(rpc("tools/list", headers=OPEN))
    for name in G.PLAIN_SECRET_TOOLS:
        assert name in listed and listed[name]["_meta"][explicit.MARK] is True
        assert listed[name]["description"].startswith("Returns a password / secret in plain text")
        assert name not in tools(rpc("tools/list"))


def test_every_operation_of_the_spec_is_present_or_never_served():
    import pathlib
    spec = pathlib.Path("/work/in/allspecs/freshdesk.oas.json")
    if not spec.exists():
        pytest.skip("spec not available")
    have = {(o["method"], o["path"]) for o in OPS}
    for path, item in json.loads(spec.read_text())["paths"].items():
        for m, op in item.items():
            if m in ("get", "post", "put", "patch", "delete") and not op.get("deprecated"):
                assert (m.upper(), path) in have
