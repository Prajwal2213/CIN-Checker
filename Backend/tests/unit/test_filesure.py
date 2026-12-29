"""FileSure behavior using sanitized fixtures and an in-process HTTP transport."""

import json
from pathlib import Path

import httpx
import pytest

from app.providers.base import ProviderDisabled
from app.providers import factory
from app.providers.filesure import FileSureProvider, KEY_HEADER, TIMEOUT_SECONDS

FIXTURES = Path(__file__).parents[1] / "data" / "filesure"
IDENTIFIERS = {"cin": "U12345MH2020PTC123456", "llpin": "AAA-1234"}


def fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


def make_provider(handler):
    return FileSureProvider("fsk_test_fixture", transport=httpx.MockTransport(handler))


@pytest.mark.parametrize("kind", ["cin", "llpin"])
def test_observed_response_shapes(kind):
    requests = []

    def handler(request):
        requests.append(request)
        assert request.headers[KEY_HEADER] == "fsk_test_fixture"
        assert request.extensions["timeout"]["read"] == TIMEOUT_SECONDS
        if request.url.path == "/v1/sandbox":
            return httpx.Response(200, json=fixture("sandbox"))
        assert request.url.path == "/v1/companies/" + IDENTIFIERS[kind]
        assert request.url.params["idType"] == kind
        return httpx.Response(200, json=fixture(kind))

    result = make_provider(handler).lookup(IDENTIFIERS[kind], kind.upper())
    assert result.status == ("RECORD_FOUND" if kind == "cin" else "PARTIAL")
    assert result.reason == ("HISTORICAL_IDENTIFIER" if kind == "cin" else None)
    assert result.source == "FileSure" and result.as_of and result.fetched_at
    assert result.record.name == ("Example Private Limited" if kind == "cin" else "Example LLP")
    assert result.record.status == "Active"
    assert "1 Example Road" in result.record.registered_address
    assert result.record.capital.paid_up == ("100000" if kind == "cin" else None)
    assert result.record.capital.obligated_contribution == (None if kind == "cin" else "100000")
    assert len(requests) == 2


def test_outside_sandbox_never_requests_details():
    paths = []

    def handler(request):
        paths.append(request.url.path)
        return httpx.Response(200, json=fixture("sandbox"))

    result = make_provider(handler).lookup("U12345KA2020PTC123456", "CIN")
    assert (result.status, result.reason) == ("SOURCE_UNAVAILABLE", "TEST_KEY_SCOPE")
    assert paths == ["/v1/sandbox"]


@pytest.mark.parametrize("key", ["", "fsk_live_example", "other"])
def test_only_test_keys_are_accepted(key):
    with pytest.raises(ProviderDisabled):
        FileSureProvider(key)


@pytest.mark.parametrize(("status", "expected_status", "reason"), [
    (404, "RECORD_NOT_FOUND", "NOT_FOUND"), (401, "SOURCE_UNAVAILABLE", "AUTH_FAILED"),
    (402, "SOURCE_UNAVAILABLE", "PAYMENT_REQUIRED"), (429, "SOURCE_UNAVAILABLE", "RATE_LIMITED"),
    (500, "SOURCE_UNAVAILABLE", "SOURCE_ERROR"),
])
def test_detail_http_errors(status, expected_status, reason):
    def handler(request):
        return httpx.Response(200, json=fixture("sandbox")) if request.url.path == "/v1/sandbox" else httpx.Response(status)

    result = make_provider(handler).lookup(IDENTIFIERS["cin"], "CIN")
    assert (result.status, result.reason) == (expected_status, reason)
    assert result.record is None


def test_sandbox_failure_is_not_record_not_found():
    result = make_provider(lambda request: httpx.Response(404)).lookup(IDENTIFIERS["cin"], "CIN")
    assert (result.status, result.reason) == ("SOURCE_UNAVAILABLE", "SOURCE_ERROR")


@pytest.mark.parametrize("bad_response", [httpx.Response(200, text="not JSON"), httpx.Response(200, json={"data": {}})])
def test_unexpected_sandbox_response(bad_response):
    result = make_provider(lambda request: bad_response).lookup(IDENTIFIERS["cin"], "CIN")
    assert (result.status, result.reason) == ("SOURCE_UNAVAILABLE", "UNEXPECTED_RESPONSE")


def test_wrong_detail_identity_is_unavailable():
    detail = fixture("cin")
    detail["data"]["cin"] = "different"
    detail["data"]["cinHistory"] = []

    def handler(request):
        return httpx.Response(200, json=fixture("sandbox") if request.url.path == "/v1/sandbox" else detail)

    result = make_provider(handler).lookup(IDENTIFIERS["cin"], "CIN")
    assert (result.status, result.reason) == ("SOURCE_UNAVAILABLE", "UNEXPECTED_RESPONSE")


def test_partial_record():
    detail = fixture("llpin")
    detail["data"]["masterData"]["commonData"]["status"] = None
    detail["data"]["masterData"]["companyData"]["llpStatus"] = None

    def handler(request):
        return httpx.Response(200, json=fixture("sandbox") if request.url.path == "/v1/sandbox" else detail)

    result = make_provider(handler).lookup(IDENTIFIERS["llpin"], "LLPIN")
    assert result.status == "PARTIAL" and result.record.status is None


@pytest.mark.parametrize("timeout_count", [1, 2])
def test_timeout_retries_once(timeout_count):
    attempts = 0

    def handler(request):
        nonlocal attempts
        attempts += 1
        if attempts <= timeout_count:
            raise httpx.ReadTimeout("example", request=request)
        return httpx.Response(200, json=fixture("sandbox")) if request.url.path == "/v1/sandbox" else httpx.Response(200, json=fixture("cin"))

    result = make_provider(handler).lookup(IDENTIFIERS["cin"], "CIN")
    assert result.status == ("RECORD_FOUND" if timeout_count == 1 else "SOURCE_UNAVAILABLE")
    assert result.reason == ("HISTORICAL_IDENTIFIER" if timeout_count == 1 else "TIMEOUT")
    assert attempts == (3 if timeout_count == 1 else 2)


def test_no_lookup_cache():
    paths = []

    def handler(request):
        paths.append(request.url.path)
        return httpx.Response(200, json=fixture("sandbox") if request.url.path == "/v1/sandbox" else fixture("cin"))

    provider = make_provider(handler)
    for _ in range(2):
        assert provider.lookup(IDENTIFIERS["cin"], "CIN").status == "RECORD_FOUND"
    assert paths == ["/v1/sandbox", "/v1/companies/" + IDENTIFIERS["cin"]] * 2


def test_detail_timeout_retries_once():
    attempts = 0

    def handler(request):
        nonlocal attempts
        if request.url.path == "/v1/sandbox":
            return httpx.Response(200, json=fixture("sandbox"))
        attempts += 1
        raise httpx.ReadTimeout("example", request=request)

    result = make_provider(handler).lookup(IDENTIFIERS["cin"], "CIN")
    assert (result.status, result.reason) == ("SOURCE_UNAVAILABLE", "TIMEOUT")
    assert attempts == 2


def test_transport_failure_retries_once():
    attempts = 0

    def handler(request):
        nonlocal attempts
        attempts += 1
        raise httpx.ConnectError("example", request=request)

    result = make_provider(handler).lookup(IDENTIFIERS["cin"], "CIN")
    assert (result.status, result.reason) == ("SOURCE_UNAVAILABLE", "SOURCE_ERROR")
    assert attempts == 2


def test_provider_configuration(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    monkeypatch.setattr(factory, "_ENV_FILE", env)
    monkeypatch.delenv("FILESURE_API_KEY", raising=False)
    monkeypatch.delenv("VERIFICATION_PROVIDER", raising=False)
    env.write_text("FILESURE_API_KEY=fsk_test_fixture\n", encoding="utf-8")
    assert isinstance(factory.get_provider(), FileSureProvider)
    env.write_text("FILESURE_API_KEY=fsk_live_fixture\n", encoding="utf-8")
    with pytest.raises(ProviderDisabled):
        factory.get_provider()
    env.write_text("VERIFICATION_PROVIDER=null\n", encoding="utf-8")
    with pytest.raises(ProviderDisabled):
        factory.get_provider().lookup(IDENTIFIERS["cin"], "CIN")
