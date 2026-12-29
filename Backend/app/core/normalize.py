"""Normalize only the explicitly supported input variations."""

import re
import string

from .models import Notice

_UPPERCASE = str.maketrans(string.ascii_lowercase, string.ascii_uppercase)
_INVISIBLE = re.compile("[\u200b\u200c\u200d\u2060\ufeff]")


def normalize_identifier(value: str) -> tuple[str, list[Notice]]:
    notices = []
    trimmed = value.strip()
    if trimmed != value:
        notices.append(Notice("TRIMMED", "Removed surrounding whitespace."))
    visible = _INVISIBLE.sub("", trimmed)
    if visible != trimmed:
        notices.append(Notice("INVISIBLE_REMOVED", "Removed invisible characters."))
    compact = re.sub(r"\s+", "", visible)
    if compact != visible:
        notices.append(Notice("WHITESPACE_REMOVED", "Removed internal whitespace."))
    uppercase = compact.translate(_UPPERCASE)
    if uppercase != compact:
        notices.append(Notice("UPPERCASED", "Converted to uppercase."))
    return uppercase, notices


def normalize_llpin(value: str) -> tuple[str, list[Notice]]:
    notices = []
    normalized = value.replace("–", "-").replace("—", "-")
    if normalized != value:
        notices.append(Notice("DASH_NORMALIZED", "Normalized the dash to a hyphen."))
    if re.fullmatch(r"[A-Z]{3}[0-9].{3}", normalized):
        normalized = normalized[:3] + "-" + normalized[3:]
        notices.append(Notice("HYPHEN_INSERTED", "Inserted the LLPIN hyphen."))
    return normalized, notices
