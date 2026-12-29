"""Provider-neutral record lookup types."""

from dataclasses import dataclass
from typing import Literal, Protocol

VerificationStatus = Literal["NOT_CHECKED", "RECORD_FOUND", "RECORD_NOT_FOUND", "PARTIAL", "SOURCE_UNAVAILABLE"]
LookupReason = Literal["TEST_KEY_SCOPE", "AUTH_FAILED", "PAYMENT_REQUIRED", "RATE_LIMITED", "TIMEOUT", "SOURCE_ERROR", "UNEXPECTED_RESPONSE", "NOT_FOUND", "HISTORICAL_IDENTIFIER"]


@dataclass(frozen=True)
class Capital:
    authorised: str | None = None
    paid_up: str | None = None
    obligated_contribution: str | None = None


@dataclass(frozen=True)
class CompanyRecord:
    name: str | None = None
    status: str | None = None
    company_class: str | None = None
    incorporation_date: str | None = None
    registered_address: str | None = None
    capital: Capital | None = None


@dataclass(frozen=True)
class LookupOutcome:
    status: VerificationStatus
    source: str | None = None
    as_of: str | None = None
    record: CompanyRecord | None = None
    fetched_at: str | None = None
    reason: LookupReason | None = None


class ProviderDisabled(Exception):
    """No usable lookup provider is configured."""


class LookupProvider(Protocol):
    def lookup(self, identifier: str, kind: str) -> LookupOutcome: ...


class NullProvider:
    def lookup(self, identifier: str, kind: str) -> LookupOutcome:
        raise ProviderDisabled("A test-key lookup provider is not configured.")
