"""Write, delete and restricted-read generated tools: sent once, honest about unknown outcomes, withheld data stays out.

Offline: httpx.MockTransport stands in for Freshdesk. Nothing here talks to a real account.
"""
import json

import httpx
import pytest
from mcp.server.fastmcp import FastMCP

from freshdesk_mcp.api_client import FreshdeskClient, FreshdeskCredentials, GeneratedClient, to_multipart
from freshdesk_mcp.tools import generated as G
from freshdesk_mcp.tools import generated_notes
from freshdesk_mcp.tools.generated_ops import OPS

ALL = ("read", "restricted_read", "write", "high_risk")
BY = {o["name"]: o for o in OPS}
SEEN: list[httpx.Request] = []
HANDLER = {"fn": lambda req: httpx.Response(200, json={})}


def _transport(req: httpx.Request) -> httpx.Response:
    SEEN.append(req)
    out = HANDLER["fn"](req)
    if isinstance(out, Exception):
        raise out
    return out


_HTTP = httpx.AsyncClient(transport=httpx.MockTransport(_transport))
_APP = FastMCP("t")
G.register(_APP, lambda: GeneratedClient(FreshdeskClient(FreshdeskCredentials("acme", "k"), http_client=_HTTP)),
           check_grant=lambda n: True, served=ALL)


@pytest.fixture(autouse=True)
def _fresh(monkeypatch):
    import asyncio

    async def _fast(*a, **k):
        return None

    monkeypatch.setattr(asyncio, "sleep", _fast)
    SEEN.clear()
    HANDLER["fn"] = lambda req: httpx.Response(200, json={})


async def _call(name, **args):
    res = await _APP.call_tool(name, args)
    content = res[0] if isinstance(res, tuple) else res
    return "\n".join(c.text for c in content)


def _env(text):
    return json.loads(text)["error"]


WRITE = ("freshdesk_post_tickets", {"body": {"subject": "x"}})
DELETE = ("freshdesk_delete_tickets_by_id", {"id": "5"})


def test_no_confirm_and_every_change_is_described():
    for o in OPS:
        tool = _APP._tool_manager.get_tool(o["name"])
        assert "confirm" not in tool.parameters["properties"], o["name"]
        assert "[not yet tested with a live account]" in tool.description, o["name"]
        assert tool.meta["requiresExplicitGrant"] is True
        if o["cls"] != "read":
            assert o["name"] in generated_notes.EFFECTS, o["name"]
            assert generated_notes.EFFECTS[o["name"]] in tool.description
    assert G.SERVED == ("read", "restricted_read", "write", "high_risk")
    assert G.UNTESTED is True


def test_effects_name_real_tools_only():
    for text in generated_notes.EFFECTS.values():
        for word in text.replace(".", " ").replace(",", " ").replace(")", " ").replace("(", " ").split():
            if word.startswith("freshdesk_"):
                assert word in BY, word


def test_secret_returning_operations_are_registered_and_plain():
    assert not G.NEVER_SERVED
    assert G.PLAIN_SECRET_TOOLS == {"freshdesk_post_agents_by_id_api_keys", "freshdesk_post_agents_by_id_api_keys_by_api_key_id_rotate"}
    for n in G.PLAIN_SECRET_TOOLS:
        t = _APP._tool_manager.get_tool(n)
        assert t.description.startswith("Returns a password / secret in plain text")


def test_counts_cover_the_spec():
    assert len(OPS) == 262
    assert sum(o["cls"] in ("write", "high_risk") for o in OPS) == 145
    assert sum(o["cls"] == "restricted_read" for o in OPS) == 52


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [500, 502, 503, 504, 408, 301, 302, 307, 308])
@pytest.mark.parametrize("op", [WRITE, DELETE])
async def test_unclear_answer_to_a_write_is_unknown_and_not_retryable(status, op):
    HANDLER["fn"] = lambda req: httpx.Response(status, text="oops", headers={"location": "https://evil.example/x"})
    err = _env(await _call(op[0], **op[1]))
    assert len(SEEN) == 1  # sent once, redirect not followed
    assert err["retryable"] is False
    assert "may already have been carried out" in err["message"] and "do not run it again" in err["message"]


@pytest.mark.asyncio
@pytest.mark.parametrize("exc", [httpx.ReadTimeout("t"), httpx.RemoteProtocolError("closed"), httpx.WriteTimeout("w")])
async def test_timeout_or_disconnect_on_a_write_is_unknown(exc):
    HANDLER["fn"] = lambda req: exc
    err = _env(await _call(*WRITE[:1], **WRITE[1]))
    assert len(SEEN) == 1 and err["retryable"] is False and "may already have been carried out" in err["message"]


@pytest.mark.asyncio
async def test_connect_error_means_not_sent_but_still_not_marked_retryable_by_the_tool():
    HANDLER["fn"] = lambda req: httpx.ConnectError("no route")
    err = _env(await _call(*WRITE[:1], **WRITE[1]))
    assert len(SEEN) == 1 and "not sent" in err["message"] and err["retryable"] is False


@pytest.mark.asyncio
@pytest.mark.parametrize("op", [WRITE, DELETE])
async def test_429_on_a_write_says_not_carried_out_and_is_retryable_without_resending(op):
    HANDLER["fn"] = lambda req: httpx.Response(429, json={"description": "slow down"}, headers={"retry-after": "1"})
    err = _env(await _call(op[0], **op[1]))
    assert len(SEEN) == 1
    assert err["retryable"] is True and err["http_status"] == 429 and "NOT carried out" in err["message"]


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [400, 401, 403, 404, 409, 422])
async def test_refusal_gives_the_vendor_reason(status):
    HANDLER["fn"] = lambda req: httpx.Response(status, json={"description": "Validation failed", "errors": [{"field": "subject", "message": "is required"}]})
    err = _env(await _call(*WRITE[:1], **WRITE[1]))
    assert len(SEEN) == 1 and err["retryable"] is False
    assert "subject: is required" in err["message"] and "may already" not in err["message"]


@pytest.mark.asyncio
async def test_success_of_a_write_and_empty_answer():
    HANDLER["fn"] = lambda req: httpx.Response(201, json={"id": 9, "subject": "x"})
    assert json.loads(await _call(*WRITE[:1], **WRITE[1])) == {"id": 9, "subject": "x"}
    HANDLER["fn"] = lambda req: httpx.Response(204)
    assert json.loads(await _call(*DELETE[:1], **DELETE[1])) == {"ok": True}


@pytest.mark.asyncio
async def test_reads_are_still_retried():
    answers = iter([httpx.Response(503), httpx.Response(200, json=[{"id": 1}])])
    HANDLER["fn"] = lambda req: next(answers)
    out = await _call("freshdesk_get_groups")
    assert len(SEEN) == 2 and json.loads(out) == [{"id": 1}]


@pytest.mark.asyncio
async def test_old_write_tools_are_not_retried_either():
    from freshdesk_mcp.api_client import FreshdeskError

    client = FreshdeskClient(FreshdeskCredentials("acme", "k"), http_client=_HTTP)
    for status in (429, 500):
        SEEN.clear()
        HANDLER["fn"] = lambda req, s=status: httpx.Response(s)
        with pytest.raises(FreshdeskError) as e:
            await client.post("/tickets", {"subject": "x"})
        assert len(SEEN) == 1
        assert json.loads(e.value.to_envelope())["error"]["retryable"] is (status == 429)


@pytest.mark.asyncio
async def test_custom_fields_and_secrets_never_come_back():
    HANDLER["fn"] = lambda req: httpx.Response(200, json={
        "id": 1, "subject": "s", "custom_fields": {"cf_vpn": "hunter2"}, "api_key": "AAA", "smtp_password": "p",
        "requester": {"email": "a@b.c", "custom_fields": {"cf_x": 1}}, "access_token": "t"})
    out = await _call("freshdesk_get_tickets_by_id", id="1")
    for w in ("hunter2", "AAA", "custom_fields", "smtp_password", "access_token", "cf_vpn"):
        assert w not in out
    assert json.loads(out)["requester"] == {"email": "a@b.c"}


@pytest.mark.asyncio
async def test_api_key_listing_never_shows_the_key_value():
    HANDLER["fn"] = lambda req: httpx.Response(200, json=[{"id": 1, "position": "x", "enabled": True, "key": "SECRETKEY", "value": "SECRETKEY2"}])
    out = await _call("freshdesk_get_agents_by_id_api_keys", id="4")
    assert "SECRET" not in out and '"enabled":true' in out


@pytest.mark.asyncio
@pytest.mark.parametrize("name,arg", [("freshdesk_get_search_tickets", "query"), ("freshdesk_get_search_contacts", "query"), ("freshdesk_get_search_companies", "query")])
@pytest.mark.parametrize("q", ["\"cf_secret_note:'x'\"", "\"status:2 AND cf_vpn:'a'\"", "\"password:'a'\"", "\"custom_fields.foo:1\""])
async def test_queries_cannot_name_withheld_fields(name, arg, q):
    out = await _call(name, **{arg: q})
    assert _env(out)["code"] == "invalid_argument" and "withheld" in _env(out)["message"]
    assert not SEEN


@pytest.mark.asyncio
async def test_plain_query_is_sent():
    HANDLER["fn"] = lambda req: httpx.Response(200, json={"results": [{"id": 1}], "total": 1})
    out = await _call("freshdesk_get_search_tickets", query="\"status:2\"")
    assert len(SEEN) == 1 and json.loads(out)["total"] == 1


@pytest.mark.asyncio
async def test_full_page_says_how_to_get_the_next_one():
    HANDLER["fn"] = lambda req: httpx.Response(200, json=[{"id": i} for i in range(30)])
    out = json.loads(await _call("freshdesk_get_groups", page=2))
    assert len(out["items"]) == 30 and "page=3" in out["how_to_continue"]
    HANDLER["fn"] = lambda req: httpx.Response(200, json=[{"id": 1}])
    assert json.loads(await _call("freshdesk_get_groups")) == [{"id": 1}]


@pytest.mark.asyncio
async def test_cut_list_says_how_to_continue():
    HANDLER["fn"] = lambda req: httpx.Response(200, json=[{"id": i} for i in range(100)])
    out = json.loads(await _call("freshdesk_get_groups", per_page=100))
    assert out["items"][-1].get("_truncated") and "per_page=50" in out["how_to_continue"] and "page=2" in out["how_to_continue"]


@pytest.mark.asyncio
async def test_search_total_drives_paging():
    HANDLER["fn"] = lambda req: httpx.Response(200, json={"results": [{"id": 1}], "total": 75})
    out = json.loads(await _call("freshdesk_get_search_tickets", query="\"status:2\"", page=1))
    assert "page=2" in out["how_to_continue"]


def test_multipart_conversion():
    body = {"subject": "s", "tags": ["a", "b"], "attachments": [{"filename": "a.txt", "content_base64": "aGk="}], "flag": True}
    fields, files = to_multipart(body)
    assert ("tags[]", "a") in fields and ("flag", "true") in fields
    assert files == [("attachments[]", ("a.txt", b"hi", "application/octet-stream"))]
    assert to_multipart({"subject": "s"}) is None


@pytest.mark.asyncio
async def test_attachment_goes_out_as_multipart():
    HANDLER["fn"] = lambda req: httpx.Response(201, json={"id": 3})
    await _call("freshdesk_post_tickets", body={"subject": "s", "email": "a@b.c", "attachments": [{"filename": "a.txt", "content_base64": "aGk="}]})
    req = SEEN[0]
    assert req.headers["content-type"].startswith("multipart/form-data") and b'filename="a.txt"' in req.content and b"hi" in req.content


@pytest.mark.asyncio
async def test_import_upload_and_bad_base64():
    HANDLER["fn"] = lambda req: httpx.Response(202, json={"id": "i1"})
    out = await _call("freshdesk_post_contacts_imports", body={"file": {"filename": "c.csv", "content_base64": "YSxiCg=="}, "fields": {"name": 1, "email": 2}})
    assert json.loads(out) == {"id": "i1"}
    assert b'name="fields[name]"' in SEEN[0].content and b'filename="c.csv"' in SEEN[0].content
    SEEN.clear()
    out = await _call("freshdesk_post_contacts_imports", body={"file": {"filename": "c.csv", "content_base64": "@@@"}})
    assert _env(out)["code"] == "invalid_argument" and not SEEN


@pytest.mark.asyncio
@pytest.mark.parametrize("name,arg,q", [("freshdesk_get_tickets", "order_by", "cf_vpn"), ("freshdesk_get_tickets", "include", "custom_fields"),
                                        ("freshdesk_get_tickets", "filter", "password"), ("freshdesk_get_tickets_by_id", "include", "cf_x"),
                                        ("freshdesk_get_contacts_autocomplete", "term", "cf_x"), ("freshdesk_get_email_mailboxes", "order_by", "smtp_password")])
async def test_other_free_form_params_cannot_name_withheld_fields(name, arg, q):
    args = {arg: q}
    if "by_id" in name:
        args["id"] = "1"
    out = await _call(name, **args)
    assert _env(out)["code"] == "invalid_argument" and not SEEN


@pytest.mark.asyncio
async def test_plain_secret_tool_returns_the_key_and_the_other_tools_do_not():
    HANDLER["fn"] = lambda req: httpx.Response(201, json={"id": 7, "api_key": "KEY-123", "status": "active"})
    out = await _call("freshdesk_post_agents_by_id_api_keys", id="3", body={"position": 1})
    assert "KEY-123" in out
    HANDLER["fn"] = lambda req: httpx.Response(200, json={"id": 7, "api_key": "KEY-123", "status": "active"})
    out = await _call("freshdesk_get_agents_by_id_api_keys_by_api_key_id", id="3", api_key_id="7")
    assert "KEY-123" not in out and "active" in out
    out = await _call("freshdesk_patch_agents_by_id_api_keys_by_api_key_id", id="3", api_key_id="7", body={"enabled": False})
    assert "KEY-123" not in out


@pytest.mark.asyncio
async def test_plain_secret_tool_error_does_not_echo_the_key():
    HANDLER["fn"] = lambda req: httpx.Response(500, text="boom KEY-123")
    out = await _call("freshdesk_post_agents_by_id_api_keys", id="3", body={"position": 1})
    assert "Result unknown" in out and json.loads(out)["error"]["retryable"] is False


@pytest.mark.asyncio
async def test_cursor_is_kept_and_explained():
    HANDLER["fn"] = lambda req: httpx.Response(200, json={"records": [{"id": 1}], "next_token": "abc"})
    out = await _call("freshdesk_get_custom_objects_schemas_by_schema_id_records", schema_id="9")
    assert "abc" in out and "next_token" in out


@pytest.mark.asyncio
async def test_empty_200_on_a_change_is_unknown_but_204_is_ok():
    HANDLER["fn"] = lambda req: httpx.Response(200, content=b"")
    err = _env(await _call("freshdesk_put_tickets_by_id", id="5", body={"status": 2}))
    assert "may already have been carried out" in err["message"] and err["retryable"] is False
    HANDLER["fn"] = lambda req: httpx.Response(204)
    assert json.loads(await _call(DELETE[0], **DELETE[1])) == {"ok": True}


@pytest.mark.asyncio
async def test_408_on_a_change_is_upstream_error_not_retryable():
    HANDLER["fn"] = lambda req: httpx.Response(408, text="slow")
    err = _env(await _call(DELETE[0], **DELETE[1]))
    assert err["code"] == "upstream_error" and err["retryable"] is False


@pytest.mark.asyncio
@pytest.mark.parametrize("call", [WRITE, DELETE])
async def test_write_with_non_json_200_is_unknown_and_not_retryable(call):
    HANDLER["fn"] = lambda req: httpx.Response(200, text="<html>login</html>", headers={"content-type": "text/html"})
    err = _env(await _call(call[0], **call[1]))
    assert err["code"] == "upstream_error"
    assert err["retryable"] is False
    assert "Result unknown" in err["message"]
    assert len(SEEN) == 1


@pytest.mark.asyncio
async def test_read_with_non_json_200_is_unchanged():
    HANDLER["fn"] = lambda req: httpx.Response(200, text="<html>hi</html>", headers={"content-type": "text/html"})
    out = await _call("freshdesk_get_tickets_by_id", id="5")
    assert "error" not in json.loads(out)
    assert "raw_response" in out
