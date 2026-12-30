"""Aggregate a streamed data.gov.in audit. Never write source identifiers."""

import json
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.checker import check_identifier  # noqa: E402
from app.mappings.loader import CLASSES, STATES  # noqa: E402


def state_name_key(value):
    return re.sub(r"[^a-z]", "", str(value).lower())


STATE_NAMES = {state_name_key(entry["label"]): {code} for code, entry in STATES.items()}
for name, codes in {
    "Odisha": {"OR", "OD"}, "Orissa": {"OR", "OD"},
    "Telangana": {"TG", "TS"}, "Uttarakhand": {"UR", "UK"},
    "Chhattisgarh": {"CT", "CG"},
    "Andaman and Nicobar Islands": {"AN"}, "Andaman & Nicobar Islands": {"AN"},
}.items():
    STATE_NAMES[state_name_key(name)] = codes


def audit_record(record, counts, states, classes, errors, warnings):
    value = str(record.get("CIN") or "").strip().upper()
    counts["records"] += 1
    if re.fullmatch(r"[A-Z]{3}-[0-9]{4}", value):
        counts["llpin_records"] += 1
    elif len(value) == 21:
        counts["cin_candidates"] += 1
        state, company_class = value[6:8], value[12:15]
        if re.fullmatch(r"[A-Z]{2}", state):
            states[state] += 1
        if re.fullmatch(r"[A-Z]{3}", company_class):
            classes[company_class] += 1
    else:
        counts["other_or_missing"] += 1

    result = check_identifier(value)
    counts["valid_format" if result.is_valid else "invalid_format"] += 1
    errors.update(issue.code for issue in result.errors)
    warnings.update(issue.code for issue in result.warnings)
    if result.type != "CIN" or not result.decoded:
        return
    decoded = result.decoded
    source_state = state_name_key(record.get("CompanyStateCode") or "")
    if source_state:
        equivalent_codes = STATE_NAMES.get(source_state)
        if not equivalent_codes and len(source_state) == 2:
            equivalent_codes = {source_state.upper()}
        if equivalent_codes:
            counts["state_comparisons"] += 1
            if decoded.state.code not in equivalent_codes:
                counts["state_mismatches"] += 1
        else:
            counts["state_unmapped"] += 1
    listing = str(record.get("Listingstatus") or "").strip().lower()
    if listing in {"listed", "unlisted"}:
        counts["listing_comparisons"] += 1
        if decoded.listing_status.label.lower() != listing:
            counts["listing_mismatches"] += 1
    date = str(record.get("CompanyRegistrationdate_date") or "")
    year = re.search(r"\b(?:18|19|20)\d{2}\b", date)
    if year:
        counts["year_comparisons"] += 1
        if decoded.year != int(year.group()):
            counts["year_mismatches"] += 1


def main():
    header = json.loads(sys.stdin.readline())
    expected, page_size = int(header["total"]), int(header["page_size"])
    counts, states, classes, errors, warnings = (Counter() for _ in range(5))
    offsets = set()
    for line in sys.stdin:
        page = json.loads(line)
        offset = int(page["offset"])
        if page.get("failed") or int(page["total"]) != expected or offset in offsets:
            raise ValueError("A page failed, changed total, or was duplicated")
        records = page["records"]
        if len(records) != min(page_size, expected - offset):
            raise ValueError("A page returned an unexpected number of records")
        offsets.add(offset)
        for record in records:
            audit_record(record, counts, states, classes, errors, warnings)
        if len(offsets) % 25 == 0:
            print(f"Audited {counts['records']} of {expected} records", file=sys.stderr, flush=True)
    if offsets != set(range(0, expected, page_size)) or counts["records"] != expected:
        raise ValueError("The audit did not receive every page")
    report = {
        "source": "https://data.gov.in/resource/registrars-companies-roc-wise-company-master-data",
        "resource_id": "4dbe5667-7b6b-41d7-82af-211562424d9a",
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "counts": dict(counts),
        "error_counts": dict(sorted(errors.items())),
        "warning_counts": dict(sorted(warnings.items())),
        "state_code_counts": dict(sorted(states.items())),
        "class_code_counts": dict(sorted(classes.items())),
        "unaccepted_states": sorted(code for code in states if not STATES.get(code, {}).get("accepted")),
        "unaccepted_classes": sorted(code for code in classes if not CLASSES.get(code, {}).get("accepted")),
        "limitations": "State names are compared using the reference labels and explicit historical aliases. Unmapped names are excluded from comparisons. Snapshot comparisons are not proof of current registration. No manual MCA spot checks were performed.",
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        print("Audit incomplete. No report was produced.", file=sys.stderr)
        raise SystemExit(1)
