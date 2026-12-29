"""Read-only FileSure sandbox lookup using a test key."""

from datetime import datetime, timezone
from urllib.parse import quote

import httpx
from pydantic import ValidationError

from .base import Capital, CompanyRecord, LookupOutcome, LookupReason, ProviderDisabled
from .filesure_models import CompanyData, CommonData, DetailResponse, SandboxResponse

BASE_URL = "https://api.filesure.in/v1"
KEY_HEADER = "x-api-key"
TIMEOUT_SECONDS = 5.0


def _text(value) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _registered_address(addresses) -> str | None:
    for address in addresses or []:
        kind = " ".join(filter(None, [address.addressType, address.officeType])).lower()
        if "registered" in kind:
            parts = [address.streetAddress, address.locality, address.district, address.city,
                     address.state, address.postalCode, address.country]
            return ", ".join(dict.fromkeys(part.strip() for part in parts if part and part.strip())) or None
    return None


def _record(detail: DetailResponse) -> CompanyRecord:
    master = detail.data.masterData
    common = (master.commonData if master else None) or CommonData()
    company = (master.companyData if master else None) or CompanyData()
    capital = Capital(
        authorised=_text(common.authorised_capital) or _text(company.authorisedCapital),
        paid_up=_text(common.paid_up_capital) or _text(company.paidUpCapital) or _text(company.paidupCapital),
        obligated_contribution=_text(common.obligated_contribution) or _text(company.totalObligationOfContribution),
    )
    return CompanyRecord(
        name=_text(common.company_name) or _text(company.company) or _text(detail.data.company),
        status=_text(common.status) or _text(company.llpStatus),
        company_class=_text(common.class_of_company) or _text(company.classOfCompany),
        incorporation_date=_text(common.date_of_incorporation) or _text(company.dateOfIncorporation),
        registered_address=_registered_address(company.MCAMDSCompanyAddress),
        capital=capital if any((capital.authorised, capital.paid_up, capital.obligated_contribution)) else None,
    )


class FileSureProvider:
    def __init__(self, api_key: str, *, transport: httpx.BaseTransport | None = None):
        if not api_key.startswith("fsk_test_"):
            raise ProviderDisabled("FileSure requires a test key in this version.")
        self._api_key = api_key
        self._transport = transport

    def _get(self, client: httpx.Client, path: str, *, params=None) -> tuple[httpx.Response | None, LookupReason | None]:
        for attempt in range(2):
            try:
                response = client.get(BASE_URL + path, params=params, headers={KEY_HEADER: self._api_key})
                return response, None
            except httpx.TimeoutException:
                if attempt == 1:
                    return None, "TIMEOUT"
            except httpx.TransportError:
                if attempt == 1:
                    return None, "SOURCE_ERROR"
        return None, "SOURCE_ERROR"

    def lookup(self, identifier: str, kind: str) -> LookupOutcome:
        fetched_at = datetime.now(timezone.utc).isoformat()

        def outcome(status="SOURCE_UNAVAILABLE", reason=None, **kwargs):
            return LookupOutcome(status=status, source="FileSure", fetched_at=fetched_at, reason=reason, **kwargs)

        if kind not in {"CIN", "LLPIN"}:
            return outcome(reason="UNEXPECTED_RESPONSE")
        with httpx.Client(timeout=TIMEOUT_SECONDS, follow_redirects=False, transport=self._transport) as client:
            response, reason = self._get(client, "/sandbox")
            if reason:
                return outcome(reason=reason)
            if response.status_code != 200:
                return outcome(reason=_status_reason(response.status_code))
            try:
                sandbox = SandboxResponse.model_validate(response.json())
            except (ValueError, ValidationError):
                return outcome(reason="UNEXPECTED_RESPONSE")
            if not any(identifier in (entry.cin, entry.llpin) for entry in sandbox.data.companies):
                return outcome(reason="TEST_KEY_SCOPE")

            response, reason = self._get(client, "/companies/" + quote(identifier, safe=""), params={"idType": kind.lower()})
            if reason:
                return outcome(reason=reason)
            if response.status_code == 404:
                return outcome("RECORD_NOT_FOUND", "NOT_FOUND")
            if response.status_code != 200:
                return outcome(reason=_status_reason(response.status_code))
            try:
                detail = DetailResponse.model_validate(response.json())
            except (ValueError, ValidationError):
                return outcome(reason="UNEXPECTED_RESPONSE")
            master = detail.data.masterData
            returned_id = detail.data.cin or (master.commonData.ucin if master and master.commonData else None)
            historical = bool(returned_id) and kind == "CIN" and any(entry.oldCin == identifier for entry in detail.data.cinHistory or [])
            if (returned_id != identifier and not historical) or master is None or not (master.commonData or master.companyData):
                return outcome(reason="UNEXPECTED_RESPONSE")
            record = _record(detail)
            complete = all((record.name, record.status, record.company_class, record.incorporation_date,
                            record.registered_address, record.capital))
            return outcome("RECORD_FOUND" if complete else "PARTIAL", reason="HISTORICAL_IDENTIFIER" if historical and returned_id != identifier else None, record=record,
                           as_of=detail.meta.updatedAt if detail.meta else None)


def _status_reason(status: int) -> LookupReason:
    return {401: "AUTH_FAILED", 403: "AUTH_FAILED", 402: "PAYMENT_REQUIRED", 429: "RATE_LIMITED"}.get(status, "SOURCE_ERROR")
