"""Request and response models for the versioned API."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, StrictStr

from app.core.models import CinDetails, IdentifierType, Issue, LlpinDetails, Notice, Result, Summary
from app.providers.base import CompanyRecord, LookupReason, VerificationStatus


class ValidateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    identifier: StrictStr


class BulkValidateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    identifiers: list[StrictStr]


class Verification(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    status: VerificationStatus = "NOT_CHECKED"
    source: str | None = None
    as_of: str | None = None
    record: CompanyRecord | None = None
    fetched_at: str | None = None
    reason: LookupReason | None = None


class ResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    line: int
    original: str
    normalized: str
    type: IdentifierType
    entity_type: str | None
    is_valid: bool
    decoded: CinDetails | LlpinDetails | None
    errors: list[Issue]
    warnings: list[Issue]
    notices: list[Notice]
    duplicate_of: int | None
    verification: Verification = Verification()

    @classmethod
    def from_core(cls, result: Result) -> "ResultResponse":
        return cls.model_validate(result)


class ValidationData(BaseModel):
    summary: Summary
    results: list[ResultResponse]


class ErrorDetail(BaseModel):
    code: str
    message: str


class ResponseMeta(BaseModel):
    request_id: str
    rules_version: str


class Envelope(BaseModel):
    success: bool
    data: ValidationData | None = None
    error: ErrorDetail | None = None
    meta: ResponseMeta


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    version: str
