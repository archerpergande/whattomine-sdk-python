"""Discover an existing mock without managing containers from pytest."""

import os
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path
from urllib.parse import urlsplit

import httpx2
import pytest

from tests.integration.mock import MockServer

ENV_FILE = Path(__file__).resolve().parents[2] / ".env.test"
START = "Run uv run python tools/mock_server.py start or set WHATTOMINE_MOCK_URL."


def configured_url() -> str:
    """Read just the SDK mock setting, with the process environment taking priority."""
    key = "WHATTOMINE_MOCK_URL"
    if key in os.environ:
        return os.environ[key].strip()
    if ENV_FILE.is_file():
        for line in ENV_FILE.read_text(encoding="utf8").splitlines():
            name, separator, value = line.partition("=")
            if separator and name.strip() == key:
                return value.strip()
    return ""


@pytest.fixture(scope="session", autouse=True)
def mock_url() -> str:
    """Fail once if the integration endpoint is missing or unhealthy."""
    url = configured_url().rstrip("/")
    if not url:
        pytest.exit(f"Missing WHATTOMINE_MOCK_URL. {START}", returncode=1)
    try:
        parts = urlsplit(url)
        if (
            parts.scheme not in ("http", "https")
            or not parts.hostname
            or parts.path
            or parts.query
            or parts.fragment
            or parts.username is not None
        ):
            raise ValueError("expected an HTTP(S) origin without credentials or a path")
        with closing(MockServer(url)) as server:
            if not server.health():
                raise ValueError("unexpected /_mock/health response")
    except (httpx2.HTTPError, httpx2.InvalidURL, ValueError) as exc:
        pytest.exit(f"Mock unavailable at WHATTOMINE_MOCK_URL ({exc}). {START}", returncode=1)
    return url


@pytest.fixture
def mock_server(mock_url: str) -> Iterator[MockServer]:
    """Scope stub registrations to a single test."""
    with closing(MockServer(mock_url)) as server:
        yield server
