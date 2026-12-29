"""Load and validate reference tables once per process."""

import json
from pathlib import Path

_DIRECTORY = Path(__file__).parent
RULES_VERSION = "2026.12"


def _load_table(filename: str, code_pattern: str) -> dict[str, dict]:
    import re

    document = json.loads((_DIRECTORY / filename).read_text(encoding="utf-8"))
    if document["version"] != RULES_VERSION:
        raise ValueError(f"Unexpected rules version in {filename}")
    entries = document["entries"]
    table = {}
    for entry in entries:
        code = entry["code"]
        if not re.fullmatch(code_pattern, code) or code in table:
            raise ValueError(f"Invalid or duplicate code in {filename}")
        if not all(entry.get(key) for key in ("label", "source", "review_date", "status")):
            raise ValueError(f"Incomplete entry in {filename}")
        if entry["status"] not in {"official", "historical", "compatibility-only"}:
            raise ValueError(f"Invalid status in {filename}")
        if not isinstance(entry["accepted"], bool):
            raise ValueError(f"Invalid acceptance flag in {filename}")
        table[code] = entry
    return table


STATES = _load_table("states.json", r"[A-Z]{2}")
CLASSES = _load_table("classes.json", r"[A-Z]{3}")
