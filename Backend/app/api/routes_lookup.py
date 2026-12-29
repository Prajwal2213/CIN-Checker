"""Explicit, single-record lookup after a successful format check."""

from fastapi import APIRouter, Request

from app.api.routes_validate import format_response
from app.api.schemas import Envelope, ResultResponse, ValidateRequest, ValidationData, Verification
from app.errors import error_response, success_envelope
from app.providers.base import ProviderDisabled
from app.providers.factory import get_provider
from app.services.check_service import validate_one

router = APIRouter()


@router.post("/lookup", response_model=Envelope)
def lookup(payload: ValidateRequest, request: Request):
    batch = validate_one(payload.identifier)
    result = batch.results[0]
    if not result.is_valid:
        return format_response(request, batch)
    try:
        provider = get_provider()
        outcome = provider.lookup(result.normalized, result.type)
    except ProviderDisabled as exc:
        return error_response(request, 501, "PROVIDER_DISABLED", str(exc))
    response_result = ResultResponse.from_core(result)
    response_result.verification = Verification.model_validate(outcome)
    return success_envelope(request, ValidationData(summary=batch.summary, results=[response_result]))
