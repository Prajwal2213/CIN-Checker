"""Validate LLPINs independently of CIN rules."""

import re

from .models import Issue


def split_llpin(value: str) -> tuple[str, str, str]:
    for index, character in enumerate(value):
        if not character.isalnum():
            return value[:index], character, value[index + 1:]
    match = re.match(r"[A-Z]*", value)
    split = match.end()
    return value[:split], "", value[split:]


def validate_llpin(value: str) -> tuple[list[Issue], list[Issue]]:
    letters, separator, digits = split_llpin(value)
    errors: list[Issue] = []
    if separator != "-":
        errors.append(Issue("LLPIN_SEPARATOR", "separator", "The LLPIN separator must be a hyphen.", "-", separator or "missing"))
    if not re.fullmatch(r"[A-Z]{3}", letters):
        errors.append(Issue("LLPIN_LETTERS", "letters", "The LLPIN letter section must contain three letters.", "3 ASCII letters", letters))
    if not re.fullmatch(r"[0-9]{4}", digits):
        errors.append(Issue("LLPIN_DIGITS", "number", "The LLPIN number section must contain four digits.", "4 digits", digits))
    return errors, []
