# Copyright 2026 MSPbots.ai
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Async client for the Freshdesk REST API (v2)."""

import asyncio
import base64
import logging
import time
from dataclasses import dataclass
from http.cookiejar import CookieJar, DefaultCookiePolicy
from typing import Any

import httpx

from ._json import error_envelope
from .config import API_URL_TEMPLATE

logger = logging.getLogger("freshdesk_mcp.api")

_TIMEOUT = httpx.Timeout(connect=5.0, read=30.0, write=10.0, pool=5.0)
_MAX_RETRIES = 2
_MAX_BACKOFF_SECONDS = 20.0
# Whole-call budget including retries; the gateway times a tool call out at 120s.
_CALL_BUDGET_SECONDS = 100.0

# One connection pool for the process. It never holds credentials: the
# Authorization header is built per request from the caller's own key, so
# sharing the pool across tenants is safe.
_shared_http_client: httpx.AsyncClient | None = None


class _RejectAllCookies(DefaultCookiePolicy):
    """Never store or send a cookie: the HTTP client is shared by every tenant."""

    def set_ok(self, cookie, request) -> bool:  # noqa: ANN001 - stdlib signature
        return False

    def return_ok(self, cookie, request) -> bool:  # noqa: ANN001 - stdlib signature
        return False


def _no_cookies() -> CookieJar:
    # A plain CookieJar: httpx uses it as is (an httpx.Cookies would be copied into a default jar).
    return CookieJar(policy=_RejectAllCookies())


def _get_shared_http_client() -> httpx.AsyncClient:
    global _shared_http_client
    if _shared_http_client is None:
        _shared_http_client = httpx.AsyncClient(cookies=_no_cookies(), timeout=_TIMEOUT)
    return _shared_http_client


# status_code -> (error code, retryable). 0 means no HTTP response at all
# (connection error or timeout).
_STATUS_TO_CODE: dict[int, tuple[str, bool]] = {
    0: ("upstream_error", True),
    400: ("invalid_argument", False),
    401: ("unauthorized", False),
    403: ("unauthorized", False),
    404: ("not_found", False),
    409: ("invalid_argument", False),
    422: ("invalid_argument", False),
    429: ("rate_limited", True),
}


def classify_status(status_code: int) -> tuple[str, bool]:
    if status_code in _STATUS_TO_CODE:
        return _STATUS_TO_CODE[status_code]
    if status_code >= 500:
        return "upstream_error", True
    if status_code >= 400:
        return "invalid_argument", False
    return "upstream_error", True


# A write that failed this way never reached Freshdesk; any other failure without an answer may have.
_NOT_SENT = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)


class FreshdeskError(Exception):
    """``write`` marks a failed change: only a 429 (not carried out) is ever reported as retryable."""

    def __init__(self, status_code: int, message: str, *, write: bool = False, refused: bool | None = None):
        self.status_code = status_code
        self.message = message
        self.write = write
        self.refused = refused
        super().__init__(f"Freshdesk API error {status_code}: {message}")

    @property
    def retryable(self) -> bool:
        return classify_status(self.status_code)[1] and (not self.write or self.status_code == 429)

    def to_envelope(self) -> str:
        code, _ = classify_status(self.status_code)
        if self.write and self.refused is False:
            code = "upstream_error"  # outcome unknown, whatever the status (e.g. 408)
        return error_envelope(code, self.message, self.retryable)


def _write_error(status_code: int, *, sent: bool = True, detail: str = "") -> FreshdeskError:
    """The error for a change that got no clear answer. It is sent once and never again."""
    if not sent:
        return FreshdeskError(0, "Could not connect to Freshdesk. The request was not sent.", write=True, refused=True)
    what = f"Freshdesk answered HTTP {status_code}" if status_code else "Freshdesk did not answer"
    if detail:
        what += f" ({detail[:300]})"
    return FreshdeskError(
        status_code,
        f"Result unknown: {what}. The change may already have been carried out. "
        "Check in Freshdesk first; do not run it again before that.",
        write=True,
        refused=False,
    )


@dataclass(frozen=True)
class FreshdeskCredentials:
    subdomain: str
    api_key: str

    def __repr__(self) -> str:  # never leak the key into logs or tracebacks
        return f"FreshdeskCredentials(subdomain={self.subdomain!r}, api_key=<redacted>)"


@dataclass
class Page:
    items: list
    has_more: bool


class FreshdeskClient:
    """Thin wrapper over the Freshdesk API for one caller's key."""

    def __init__(self, credentials: FreshdeskCredentials, http_client: httpx.AsyncClient | None = None):
        self._credentials = credentials
        self._http = http_client
        self.subdomain = credentials.subdomain
        self.base_url = API_URL_TEMPLATE.format(subdomain=credentials.subdomain)

    def _headers(self) -> dict[str, str]:
        # Freshdesk API keys go in HTTP Basic auth as the user name, with "X" as the password.
        token = base64.b64encode(f"{self._credentials.api_key}:X".encode()).decode()
        return {"Authorization": f"Basic {token}", "Accept": "application/json"}

    async def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return (await self.request("GET", path, params=params))[0]

    async def page(self, path: str, params: dict[str, Any] | None = None) -> Page:
        """One page of a list endpoint; has_more follows the Link: rel="next" header."""
        payload, resp = await self.request("GET", path, params=params)
        items = payload if isinstance(payload, list) else []
        return Page(items, 'rel="next"' in resp.headers.get("link", ""))

    async def post(self, path: str, body: Any = None) -> Any:
        return (await self.request("POST", path, body=body))[0]

    async def put(self, path: str, body: Any = None) -> Any:
        return (await self.request("PUT", path, body=body))[0]

    async def delete(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return (await self.request("DELETE", path, params=params))[0]

    async def request(
        self, method: str, path: str, params: dict[str, Any] | None = None, body: Any = None
    ) -> tuple[Any, httpx.Response]:
        http = self._http or _get_shared_http_client()
        url = f"{self.base_url}/{path.lstrip('/')}"
        query = {k: _param_value(v) for k, v in (params or {}).items() if v is not None}
        headers = self._headers()
        started = time.monotonic()
        attempt = 0
        while True:
            t0 = time.monotonic()
            resp: httpx.Response | None = None
            error: FreshdeskError | None = None
            exc: Exception | None = None
            try:
                if isinstance(body, _Multipart):
                    form: dict[str, Any] = {}
                    for k, v in body.fields:
                        form.setdefault(k, []).append(v)
                    resp = await http.request(method, url, params=query, data=form, files=body.files, headers=headers)
                else:
                    resp = await http.request(method, url, params=query, json=body, headers=headers)
                status = resp.status_code
            except httpx.TimeoutException as e:
                exc, status, error = e, 0, FreshdeskError(0, f"Timed out calling Freshdesk ({method} {path})")
            except httpx.RequestError as e:
                exc, status, error = e, 0, FreshdeskError(0, f"Network error calling Freshdesk ({method} {path}): {type(e).__name__}")

            logger.info(
                "freshdesk_api method=%s path=%s status=%s ms=%d attempt=%d remaining=%s",
                method, path, status, (time.monotonic() - t0) * 1000, attempt,
                resp.headers.get("X-Ratelimit-Remaining") if resp is not None else "-",
            )

            # A change is sent once: after a 429, a timeout or a 5xx the caller decides, because
            # Freshdesk may already have done it. Only reads are retried here.
            write = method != "GET"
            retryable = not write and (status in (0, 429) or status >= 500)
            if retryable and attempt < _MAX_RETRIES:
                delay = _retry_delay(resp, attempt)
                if time.monotonic() - started + delay < _CALL_BUDGET_SECONDS:
                    attempt += 1
                    await asyncio.sleep(delay)
                    continue
            if error is not None:
                if write:
                    raise _write_error(0, sent=not isinstance(exc, _NOT_SENT)) from exc
                raise error
            assert resp is not None
            # An unfollowed redirect is no confirmation of a change either.
            if resp.status_code >= 400 or (write and resp.status_code >= 300):
                if write and (resp.status_code >= 500 or resp.status_code == 408 or resp.status_code < 400):
                    raise _write_error(resp.status_code, detail=_error_message(resp, path))
                if write and resp.status_code == 429:
                    raise FreshdeskError(429, "Rate limited (HTTP 429). The change was NOT carried out. Wait a little, then send it again.", write=True, refused=True)
                raise FreshdeskError(resp.status_code, _error_message(resp, path), write=write)
            if not resp.content or not resp.content.strip():
                return None, resp
            try:
                return resp.json(), resp
            except ValueError:
                if write:  # a 200 that is not JSON (e.g. an HTML page) confirms nothing
                    raise _write_error(resp.status_code, detail="the answer was not JSON")
                return {"raw_response": resp.text[:2000]}, resp


def _param_value(value: Any) -> Any:
    if isinstance(value, bool):
        return "true" if value else "false"
    return value


def _retry_delay(resp: httpx.Response | None, attempt: int) -> float:
    if resp is not None:
        retry_after = resp.headers.get("Retry-After")
        if retry_after:
            try:
                return max(0.0, min(float(retry_after), _MAX_BACKOFF_SECONDS))
            except ValueError:
                pass
    return min(float(2**attempt), _MAX_BACKOFF_SECONDS)


def _error_message(resp: httpx.Response, path: str) -> str:
    """Freshdesk errors: {"description": ..., "errors": [{"field", "message", "code"}]}."""
    fallback = f"Freshdesk returned HTTP {resp.status_code} for {path}"
    try:
        payload = resp.json()
    except ValueError:
        text = resp.text.strip()
        return f"{fallback}: {text[:300]}" if text else fallback
    if not isinstance(payload, dict):
        return fallback
    parts = [str(payload.get("description") or payload.get("message") or "")]
    for item in payload.get("errors") or []:
        if isinstance(item, dict):
            field = item.get("field")
            parts.append(f"{field}: {item.get('message')}" if field else str(item.get("message")))
    text = " - ".join(p for p in parts if p and p != "None")
    return f"{fallback}: {text[:500]}" if text else fallback


def _is_file(v: Any) -> bool:
    return isinstance(v, dict) and isinstance(v.get("filename"), str) and isinstance(v.get("content_base64"), str)


def _file_part(v: dict) -> tuple[str, bytes, str]:
    try:
        raw = base64.b64decode(v["content_base64"], validate=True)
    except ValueError:
        raise FreshdeskError(400, f"content_base64 of {v['filename']!r} is not valid base64") from None
    return v["filename"], raw, v.get("content_type") or "application/octet-stream"


def to_multipart(body: dict) -> tuple[dict[str, Any], list[tuple[str, tuple[str, bytes, str]]]] | None:
    """Freshdesk's multipart form (attachments, imports) from a JSON body, or None when the body holds no file.

    A file is {"filename", "content_base64", "content_type"?}. Other values follow Freshdesk's form style:
    lists repeat as key[], objects as key[sub]. Returns (form fields as a list of pairs, files)."""
    files: list[tuple[str, tuple[str, bytes, str]]] = []
    fields: list[tuple[str, str]] = []

    def walk(key: str, v: Any) -> None:
        if _is_file(v):
            files.append((key, _file_part(v)))
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(f"{key}[{k}]", x)
        elif isinstance(v, (list, tuple)):
            for x in v:
                walk(key + "[]", x)
        elif v is not None:
            fields.append((key, "true" if v is True else "false" if v is False else str(v)))

    for k, v in body.items():
        walk(k, v)
    return (fields, files) if files else None  # type: ignore[return-value]


class _Multipart:
    def __init__(self, fields: list, files: list) -> None:
        self.fields, self.files = fields, files


class GeneratedClient:
    """Adapter for spec-generated tools (tools/generated.py): one generic request over FreshdeskClient.

    Generated paths carry the documented "/api/v2" prefix, which FreshdeskClient already adds.
    Only reads are retried; a write is sent exactly once, whatever the answer (a 429 is reported as not carried out).
    """

    def __init__(self, client: FreshdeskClient) -> None:
        self._client = client

    async def request(self, method: str, path: str, *, params=None, json_body=None, headers=None, **_unused: Any) -> Any:
        if not path.startswith("/api/v2/"):
            raise FreshdeskError(400, "Invalid path")
        parts = to_multipart(json_body) if isinstance(json_body, dict) else None
        if parts is not None:
            json_body = _Multipart(*parts)
        payload, resp = await self._client.request(method, path[len("/api/v2/"):], params=params, body=json_body)
        if method != "GET" and payload is None and resp.status_code != 204:
            raise _write_error(resp.status_code, detail="empty answer")  # no confirmation of the change
        return payload
