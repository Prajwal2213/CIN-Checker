import json
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.api.body_limit import MAX_BODY_BYTES
from app.api import routes_validate
from app.core import checker
from app.main import app
from app.mappings.loader import RULES_VERSION


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def assert_envelope(response, *, success):
    body = response.json()
    assert body["success"] is success
    assert body["meta"]["rules_version"] == RULES_VERSION
    UUID(body["meta"]["request_id"])
    if success:
        assert body["error"] is None
    else:
        assert body["data"] is None
        assert body["error"]["code"] and body["error"]["message"]
    return body


def test_health(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "1.0.0"}


def test_single_cin(client):
    response = client.post("/api/v1/validate", json={"identifier": "l17110mh1973plc019786"})
    assert response.status_code == 200
    body = assert_envelope(response, success=True)
    assert body["data"]["summary"] == {"total": 1, "valid": 1, "invalid": 0, "duplicates": 0}
    result = body["data"]["results"][0]
    assert result["line"] == 1
    assert result["original"] == "l17110mh1973plc019786"
    assert result["normalized"] == "L17110MH1973PLC019786"
    assert result["type"] == "CIN" and result["is_valid"]
    assert result["decoded"] == {
        "listing_status": {"code": "L", "label": "Listed"},
        "industry_code": "17110", "state": {"code": "MH", "label": "Maharashtra"},
        "year": 1973, "company_class": {"code": "PLC", "label": "Public limited company"},
        "registration_number": "019786",
    }
    assert result["notices"][0]["code"] == "UPPERCASED"
    assert result["verification"] == {"status": "NOT_CHECKED", "source": None, "as_of": None, "record": None, "fetched_at": None, "reason": None}


@pytest.mark.parametrize(("identifier", "code"), [("", "EMPTY_INPUT"), ("INVALID123", "UNSUPPORTED_FORMAT"), ("A" * 65, "TOO_LONG")])
def test_invalid_identifier_is_a_normal_result(client, identifier, code):
    response = client.post("/api/v1/validate", json={"identifier": identifier})
    assert response.status_code == 200
    result = assert_envelope(response, success=True)["data"]["results"][0]
    assert not result["is_valid"] and result["decoded"] is None
    assert result["errors"][0]["code"] == code


def test_four_line_bulk_and_order(client):
    identifiers = ["L17110MH1973PLC019786", "AAA-1234", "INVALID123", "U72900KA2020PTC123456"]
    response = client.post("/api/v1/validate/bulk", json={"identifiers": identifiers})
    assert response.status_code == 200
    data = assert_envelope(response, success=True)["data"]
    assert data["summary"] == {"total": 4, "valid": 3, "invalid": 1, "duplicates": 0}
    assert [r["original"] for r in data["results"]] == identifiers
    assert [r["line"] for r in data["results"]] == [1, 2, 3, 4]
    assert data["results"][1]["decoded"] == {"letters": "AAA", "number": "1234"}
    assert all(r["verification"]["status"] == "NOT_CHECKED" for r in data["results"])


def test_bulk_duplicates_and_blank_items(client):
    response = client.post("/api/v1/validate/bulk", json={"identifiers": ["aaa1234", "AAA-1234", ""]})
    data = assert_envelope(response, success=True)["data"]
    assert data["summary"] == {"total": 3, "valid": 2, "invalid": 1, "duplicates": 1}
    assert [r["duplicate_of"] for r in data["results"]] == [None, 1, None]
    assert data["results"][2]["errors"][0]["code"] == "EMPTY_INPUT"


@pytest.mark.parametrize(("count", "status", "code"), [(0, 422, "EMPTY_BATCH"), (100, 200, None), (101, 422, "TOO_MANY_ITEMS")])
def test_bulk_item_limits(client, count, status, code):
    response = client.post("/api/v1/validate/bulk", json={"identifiers": ["AAA-1234"] * count})
    assert response.status_code == status
    body = assert_envelope(response, success=status == 200)
    if code:
        assert body["error"]["code"] == code
    else:
        assert len(body["data"]["results"]) == count


@pytest.mark.parametrize(("path", "payload"), [
    ("/api/v1/validate", {}), ("/api/v1/validate", {"identifier": 123}),
    ("/api/v1/validate", {"identifier": None}), ("/api/v1/validate", {"identifier": "AAA-1234", "extra": True}),
    ("/api/v1/validate/bulk", {"identifiers": "AAA-1234"}),
    ("/api/v1/validate/bulk", {"identifiers": ["AAA-1234", 42]}),
])
def test_request_schema_errors(client, path, payload):
    response = client.post(path, json=payload)
    assert response.status_code == 422
    assert assert_envelope(response, success=False)["error"]["code"] == "INVALID_REQUEST"


def test_malformed_json(client):
    response = client.post("/api/v1/validate", content=b'{"identifier":', headers={"content-type": "application/json"})
    assert response.status_code == 422
    assert assert_envelope(response, success=False)["error"]["code"] == "INVALID_JSON"


@pytest.mark.parametrize("size", [MAX_BODY_BYTES - 1, MAX_BODY_BYTES, MAX_BODY_BYTES + 1])
def test_body_size_boundary(client, size):
    prefix, suffix = b'{"identifier":"', b'"}'
    payload = prefix + b"A" * (size - len(prefix) - len(suffix)) + suffix
    response = client.post("/api/v1/validate", content=payload, headers={"content-type": "application/json"})
    if size > MAX_BODY_BYTES:
        assert response.status_code == 413
        assert assert_envelope(response, success=False)["error"]["code"] == "BODY_TOO_LARGE"
    else:
        assert response.status_code == 200
        assert assert_envelope(response, success=True)["data"]["results"][0]["errors"][0]["code"] == "TOO_LONG"


def test_streamed_body_limit_uses_bytes(client):
    payload = json.dumps({"identifier": "é" * 17000}, ensure_ascii=False).encode("utf-8")
    response = client.post("/api/v1/validate", content=iter([payload[:16000], payload[16000:]]), headers={"content-type": "application/json"})
    assert response.status_code == 413
    assert assert_envelope(response, success=False)["error"]["code"] == "BODY_TOO_LARGE"


def test_per_item_failure_does_not_stop_batch(client, monkeypatch):
    original = checker.check_identifier

    def failing_check(value, *, line=1):
        if line == 2:
            raise ValueError("example failure")
        return original(value, line=line)

    monkeypatch.setattr(checker, "check_identifier", failing_check)
    response = client.post("/api/v1/validate/bulk", json={"identifiers": ["AAA-1234", "BBB-1234", "CCC-1234"]})
    assert response.status_code == 200
    data = assert_envelope(response, success=True)["data"]
    assert data["summary"] == {"total": 3, "valid": 2, "invalid": 1, "duplicates": 0}
    assert data["results"][1]["errors"][0]["code"] == "INTERNAL_ITEM_ERROR"
    assert data["results"][2]["is_valid"]


def test_http_errors_use_envelope(client):
    response = client.get("/api/v1/missing")
    assert response.status_code == 404
    assert assert_envelope(response, success=False)["error"]["code"] == "NOT_FOUND"
    response = client.get("/api/v1/validate")
    assert response.status_code == 405
    assert assert_envelope(response, success=False)["error"]["code"] == "METHOD_NOT_ALLOWED"


def test_unexpected_request_failure_uses_envelope(monkeypatch):
    def fail_service(identifier):
        raise RuntimeError("example failure")

    monkeypatch.setattr(routes_validate, "validate_one", fail_service)
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post("/api/v1/validate", json={"identifier": "AAA-1234"})
    assert response.status_code == 500
    body = assert_envelope(response, success=False)
    assert body["error"]["code"] == "INTERNAL_ERROR"
