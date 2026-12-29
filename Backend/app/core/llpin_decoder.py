"""Decode only the sections actually present in an LLPIN."""

from .llpin_validator import split_llpin
from .models import LlpinDetails


def decode_llpin(value: str) -> LlpinDetails:
    letters, _, number = split_llpin(value)
    return LlpinDetails(letters=letters, number=number)
