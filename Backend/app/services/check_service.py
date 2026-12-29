"""Application entry points for format checks."""

from app.core.checker import check_identifiers
from app.core.models import BatchResult


def validate_one(identifier: str) -> BatchResult:
    return check_identifiers([identifier])


def validate_bulk(identifiers: list[str]) -> BatchResult:
    return check_identifiers(identifiers)
