"""Application health route."""

from fastapi import APIRouter, Request

from app.api.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health(request: Request):
    return HealthResponse(version=request.app.version)
