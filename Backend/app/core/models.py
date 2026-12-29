"""Values returned by the validation core."""

from dataclasses import dataclass, field
from typing import Literal

IdentifierType = Literal["CIN", "LLPIN", "UNKNOWN"]


@dataclass(frozen=True)
class Issue:
    code: str
    segment: str | None
    message: str
    expected: str | None = None
    received: str | None = None


@dataclass(frozen=True)
class Notice:
    code: str
    message: str


@dataclass(frozen=True)
class Segment:
    code: str
    label: str


@dataclass(frozen=True)
class CinDetails:
    listing_status: Segment
    industry_code: str
    state: Segment
    year: int
    company_class: Segment
    registration_number: str


@dataclass(frozen=True)
class LlpinDetails:
    letters: str
    number: str


@dataclass(frozen=True)
class Result:
    line: int
    original: str
    normalized: str
    type: IdentifierType
    entity_type: str | None
    is_valid: bool
    decoded: CinDetails | LlpinDetails | None
    errors: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)
    notices: list[Notice] = field(default_factory=list)
    duplicate_of: int | None = None


@dataclass(frozen=True)
class Summary:
    total: int
    valid: int
    invalid: int
    duplicates: int


@dataclass(frozen=True)
class BatchResult:
    summary: Summary
    results: list[Result]
