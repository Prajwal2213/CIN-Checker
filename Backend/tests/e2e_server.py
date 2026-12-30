"""Browser-test application with a fixture-backed FileSure provider."""

import json
from pathlib import Path

import httpx
from fastapi.staticfiles import StaticFiles

from app.serve import app
from app.api import routes_lookup
from app.providers.filesure import FileSureProvider

_FIXTURES = Path(__file__).parent / "data" / "filesure"


def _transport(request: httpx.Request) -> httpx.Response:
    path = request.url.path
    if path == "/v1/sandbox":
        name = "sandbox"
    elif path == "/v1/companies/U12345MH2020PTC123456":
        name = "cin"
    elif path == "/v1/companies/AAA-1234":
        name = "llpin"
    else:
        return httpx.Response(404)
    return httpx.Response(200, json=json.loads((_FIXTURES / f"{name}.json").read_text(encoding="utf-8")))


def _provider():
    return FileSureProvider("fsk_test_fixture", transport=httpx.MockTransport(_transport))


routes_lookup.get_provider = _provider

_frontend = Path(__file__).resolve().parents[2] / "frontend" / "out"
app.mount("/", StaticFiles(directory=_frontend, html=True), name="test-frontend")
