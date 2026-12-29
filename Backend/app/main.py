"""Application entry point."""

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.body_limit import RequestBodyLimit
from app.api.routes_health import router as health_router
from app.api.routes_lookup import router as lookup_router
from app.api.routes_validate import router as validate_router
from app.errors import error_response

app = FastAPI(title="CIN & LLPIN Checker", version="1.0.0")
app.add_middleware(RequestBodyLimit)
app.include_router(validate_router, prefix="/api/v1")
app.include_router(health_router, prefix="/api/v1")
app.include_router(lookup_router, prefix="/api/v1")


@app.exception_handler(RequestValidationError)
async def invalid_request(request, exc):
    malformed_json = any(error["type"] == "json_invalid" for error in exc.errors())
    if malformed_json:
        return error_response(request, 422, "INVALID_JSON", "Request body must contain valid JSON.")
    return error_response(request, 422, "INVALID_REQUEST", "Request body does not match the expected schema.")


@app.exception_handler(StarletteHTTPException)
async def http_error(request, exc):
    code = {404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}.get(exc.status_code, "HTTP_ERROR")
    return error_response(request, exc.status_code, code, "The requested operation is unavailable.")


@app.exception_handler(Exception)
async def internal_error(request, exc):
    return error_response(request, 500, "INTERNAL_ERROR", "The request could not be completed.")
