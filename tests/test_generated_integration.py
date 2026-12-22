"""Generated tools: a write is sent exactly once; the server hides them without check_grant."""
import httpx
import pytest

from freshdesk_mcp.api_client import FreshdeskClient, FreshdeskCredentials, FreshdeskError, GeneratedClient
from freshdesk_mcp.server import create_mcp_server


def _client():
    return GeneratedClient(FreshdeskClient(FreshdeskCredentials("acme", "k")))


@pytest.mark.parametrize("status", [500, 503])
async def test_write_not_retried_on_5xx(monkeypatch, status):
    calls = []

    async def send(self, request, **kw):
        calls.append(request)
        return httpx.Response(status, json={"description": "x"}, request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    with pytest.raises(FreshdeskError):
        await _client().request("POST", "/api/v2/tickets/1/reply", json_body={"body": "hi"})
    assert len(calls) == 1
    assert calls[0].url.path == "/api/v2/tickets/1/reply"


async def test_rejects_path_outside_api():
    with pytest.raises(FreshdeskError):
        await _client().request("GET", "/other")


async def test_server_hides_generated_tools_without_grant():
    names = {t.name for t in await create_mcp_server().list_tools()}
    assert not any(n.startswith("freshdesk_get_") or n.startswith("freshdesk_post_") for n in names)
    granted = {t.name for t in await create_mcp_server(check_grant=lambda n: True).list_tools()}
    assert "freshdesk_get_groups" in granted  # served class: read only
    assert names < granted
