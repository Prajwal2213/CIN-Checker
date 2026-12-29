"""Format validation routes."""

from fastapi import APIRouter, Request

from app.api.schemas import BulkValidateRequest, Envelope, ResultResponse, ValidateRequest, ValidationData
from app.core.checker import BulkLimitError
from app.errors import error_response, success_envelope
from app.services.check_service import validate_bulk, validate_one

router = APIRouter()


def format_response(request, batch):
    data = ValidationData(summary=batch.summary, results=[ResultResponse.from_core(result) for result in batch.results])
    return success_envelope(request, data)


@router.post("/validate", response_model=Envelope)
def validate(payload: ValidateRequest, request: Request):
    return format_response(request, validate_one(payload.identifier))


@router.post("/validate/bulk", response_model=Envelope)
def validate_batch(payload: BulkValidateRequest, request: Request):
    try:
        batch = validate_bulk(payload.identifiers)
    except BulkLimitError as exc:
        return error_response(request, 422, exc.code, str(exc))
    return format_response(request, batch)
