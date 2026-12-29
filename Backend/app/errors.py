"""Construct consistent API response envelopes."""

from uuid import uuid4

from fastapi import Request
from fastapi.responses import JSONResponse

from app.api.schemas import Envelope, ErrorDetail, ResponseMeta, ValidationData
from app.mappings.loader import RULES_VERSION


def response_meta(request: Request) -> ResponseMeta:
    return ResponseMeta(request_id=getattr(request.state, "request_id", None) or str(uuid4()), rules_version=RULES_VERSION)


def success_envelope(request: Request, data: ValidationData) -> Envelope:
    return Envelope(success=True, data=data, meta=response_meta(request))


def error_response(request: Request, status: int, code: str, message: str) -> JSONResponse:
    envelope = Envelope(success=False, error=ErrorDetail(code=code, message=message), meta=response_meta(request))
    return JSONResponse(status_code=status, content=envelope.model_dump(mode="json"))
