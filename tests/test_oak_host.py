"""OAK's address, and the one retry of a failed connection (5 December 2026).

Every OAK call returned a ConnectError while the site was up. The cause was
intermittent (a lookup that did not answer, dropped TLS handshakes), under
either host name, so _get tries a failed connection once more.
"""
from __future__ import annotations

import asyncio
from urllib.parse import urlsplit

import httpx

from korea_scholarship_mcp import server as S


class _Client:
    """Stands in for httpx.AsyncClient: fails `fails` times, then answers."""
    calls = 0
    fails = 0
    exc: type[Exception] = httpx.ConnectError

    def __init__(self, *a, **k):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    async def get(self, url, **k):
        type(self).calls += 1
        if type(self).calls <= type(self).fails:
            raise type(self).exc("boom")
        return httpx.Response(200, text="<ok/>", request=httpx.Request("GET", url))


def _run(monkeypatch, fails, exc=httpx.ConnectError):
    _Client.calls, _Client.fails, _Client.exc = 0, fails, exc
    monkeypatch.setattr(S.httpx, "AsyncClient", _Client)
    monkeypatch.setattr(S, "RETRY_PAUSE", 0)
    return asyncio.run(S._get(S.OAK_OAI_URL, {"verb": "Identify"}))


def test_connect_failure_is_retried_once(monkeypatch):
    text, err = _run(monkeypatch, fails=1)
    assert (text, err) == ("<ok/>", None) and _Client.calls == 2


def test_two_connect_failures_are_reported(monkeypatch):
    text, err = _run(monkeypatch, fails=2)
    assert text is None and err["code"] == "TRANSPORT_ERROR" and "twice" in err["message"]
    assert _Client.calls == 2


def test_read_timeout_is_not_retried(monkeypatch):
    text, err = _run(monkeypatch, fails=1, exc=httpx.ReadTimeout)
    assert text is None and err["code"] == "TRANSPORT_ERROR" and _Client.calls == 1


def test_oak_uses_www_host():
    assert urlsplit(S.OAK_OAI_URL).hostname == "www.oak.go.kr"


def test_oak_keeps_https_and_handler_path():
    parts = urlsplit(S.OAK_OAI_URL)
    assert parts.scheme == "https"
    assert parts.path == "/OAIHandler"
