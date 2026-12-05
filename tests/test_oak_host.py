"""OAK must be reached through the www host (5 December 2026).

oak.go.kr publishes an A record but no AAAA. On Windows, getaddrinfo with
AF_UNSPEC, which is what httpx asks for, fails the whole lookup with error
11002, so every OAK call returned a ConnectError while the site was up.
www.oak.go.kr resolves both ways and answers the same OAI-PMH handler.
"""
from __future__ import annotations

from urllib.parse import urlsplit

from korea_scholarship_mcp import server as S


def test_oak_uses_www_host():
    assert urlsplit(S.OAK_OAI_URL).hostname == "www.oak.go.kr"


def test_oak_keeps_https_and_handler_path():
    parts = urlsplit(S.OAK_OAI_URL)
    assert parts.scheme == "https"
    assert parts.path == "/OAIHandler"
