from fastapi.testclient import TestClient
import httpx

from app.api import routes_lookup
from app.main import app
from app.providers.base import NullProvider
from app.providers.filesure import FileSureProvider
from tests.tests_data_helpers import filesure_fixture


def test_lookup_uses_provider_for_valid_result(monkeypatch):
    def handler(request):
        return httpx.Response(200, json=filesure_fixture("sandbox") if request.url.path == "/v1/sandbox" else filesure_fixture("cin"))

    monkeypatch.setattr(routes_lookup, "get_provider", lambda: FileSureProvider("fsk_test_fixture", transport=httpx.MockTransport(handler)))
    with TestClient(app) as client:
        response = client.post("/api/v1/lookup", json={"identifier": "U12345MH2020PTC123456"})
    assert response.status_code == 200
    verification = response.json()["data"]["results"][0]["verification"]
    assert verification["status"] == "RECORD_FOUND"
    assert verification["record"]["name"] == "Example Private Limited"


def test_invalid_input_does_not_construct_provider(monkeypatch):
    def unexpected():
        raise AssertionError("Provider should not be used")

    monkeypatch.setattr(routes_lookup, "get_provider", unexpected)
    with TestClient(app) as client:
        response = client.post("/api/v1/lookup", json={"identifier": "INVALID123"})
    assert response.status_code == 200
    assert response.json()["data"]["results"][0]["verification"]["status"] == "NOT_CHECKED"


def test_disabled_provider_returns_501(monkeypatch):
    monkeypatch.setattr(routes_lookup, "get_provider", NullProvider)
    with TestClient(app) as client:
        response = client.post("/api/v1/lookup", json={"identifier": "AAA-1234"})
    assert response.status_code == 501
    assert response.json()["error"]["code"] == "PROVIDER_DISABLED"
