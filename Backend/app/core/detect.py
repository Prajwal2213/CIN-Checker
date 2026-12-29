"""Classify candidates before applying their format rules."""

import re

from .models import IdentifierType


def detect_type(value: str) -> IdentifierType:
    if re.match(r"^[LU][0-9]", value) or 17 <= len(value) <= 25:
        return "CIN"
    if len(value) <= 10 and (
        any(dash in value for dash in "-–—")
        or re.match(r"^[A-Z]{2,3}[0-9]", value)
        or re.match(r"^[A-Z]{2,3}[^A-Z0-9][0-9A-Z]", value)
    ):
        return "LLPIN"
    return "UNKNOWN"
