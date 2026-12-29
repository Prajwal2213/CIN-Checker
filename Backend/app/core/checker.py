"""Coordinate normalization, detection, validation and decoding without I/O."""

from dataclasses import replace

from .cin_decoder import decode_cin
from .cin_validator import validate_cin
from .detect import detect_type
from .llpin_decoder import decode_llpin
from .llpin_validator import validate_llpin
from .models import BatchResult, Issue, Result, Summary
from .normalize import normalize_identifier, normalize_llpin

MAX_ITEM_LENGTH = 64
MAX_BULK_ITEMS = 100


class BulkLimitError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def check_identifier(value: str, *, line: int = 1) -> Result:
    normalized, notices = normalize_identifier(value)
    identifier_type = "UNKNOWN"
    errors: list[Issue] = []
    warnings: list[Issue] = []
    decoded = None
    entity_type = None

    if len(value) > MAX_ITEM_LENGTH:
        errors.append(Issue("TOO_LONG", "length", "An identifier may contain at most 64 characters.", "At most 64 characters", str(len(value))))
    elif not normalized:
        errors.append(Issue("EMPTY_INPUT", None, "Enter a CIN or LLPIN."))
    else:
        identifier_type = detect_type(normalized)
        if identifier_type == "CIN":
            entity_type = "Company"
            errors, warnings = validate_cin(normalized)
            if not errors:
                decoded = decode_cin(normalized)
        elif identifier_type == "LLPIN":
            entity_type = "LLP"
            normalized, additional_notices = normalize_llpin(normalized)
            notices.extend(additional_notices)
            errors, warnings = validate_llpin(normalized)
            if not errors:
                decoded = decode_llpin(normalized)
        else:
            errors.append(Issue("UNSUPPORTED_FORMAT", None, "Only CIN and LLPIN formats are supported.", "CIN or LLPIN", None))

    return Result(line, value, normalized, identifier_type, entity_type, not errors, decoded, errors, warnings, notices)


def check_identifiers(values: list[str]) -> BatchResult:
    if not values:
        raise BulkLimitError("EMPTY_BATCH", "Provide at least one identifier.")
    if len(values) > MAX_BULK_ITEMS:
        raise BulkLimitError("TOO_MANY_ITEMS", f"At most {MAX_BULK_ITEMS} items are allowed.")
    results = []
    first_lines: dict[str, int] = {}
    for line, value in enumerate(values, start=1):
        try:
            result = check_identifier(value, line=line)
        except Exception:
            result = Result(
                line, value, "", "UNKNOWN", None, False, None,
                errors=[Issue("INTERNAL_ITEM_ERROR", None, "This item could not be processed.")],
            )
        if result.normalized:
            previous = first_lines.setdefault(result.normalized, line)
            if previous != line:
                result = replace(result, duplicate_of=previous)
        results.append(result)
    valid = sum(result.is_valid for result in results)
    return BatchResult(Summary(len(results), valid, len(results) - valid, sum(r.duplicate_of is not None for r in results)), results)
