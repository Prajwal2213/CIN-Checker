from datetime import timedelta
import json

import pytest

from app.core.checker import BulkLimitError, check_identifier, check_identifiers
from app.core.cin_validator import IST, validate_cin
from app.core.detect import detect_type
from app.core.llpin_validator import validate_llpin
from app.core.models import LlpinDetails, Summary
from app.core.normalize import normalize_identifier
from app.mappings.loader import CLASSES, STATES, _load_table
from app.mappings import loader


def codes(issues):
    return [issue.code for issue in issues]


@pytest.mark.parametrize("code", "AN AP AR AS BR CH CT DD DN DL GA GJ HP HR JK JH KA KL LD MP MH MN ML MZ NL OR PB PY RJ SK TG TN TR UP UR WB".split())
def test_all_accepted_states(code):
    result = check_identifier(f"U12345{code}2020PTC123456")
    assert result.is_valid and not result.warnings
    assert result.decoded.state.code == code
    assert result.decoded.state.label == STATES[code]["label"]


@pytest.mark.parametrize("code", "PLC PTC OPC NPL FTC GOI SGC ULL ULT GAP GAT FLC".split())
def test_all_accepted_classes(code):
    result = check_identifier(f"U12345MH2020{code}123456")
    assert result.is_valid and not result.warnings
    assert result.decoded.company_class.label == CLASSES[code]["label"]


@pytest.mark.parametrize("state", "CG LA OD TS UK UT PN TZ ZZ".split())
def test_unlisted_states_warn(state):
    result = check_identifier(f"U12345{state}2020PTC123456")
    assert result.is_valid
    assert codes(result.warnings) == ["CIN_STATE_UNRECOGNIZED"]
    assert result.decoded.state.label == "Unrecognized state code"


def test_unlisted_class_and_zero_number_warn():
    result = check_identifier("U12345MH2020XYZ000000")
    assert result.is_valid
    assert codes(result.warnings) == ["CIN_CLASS_UNRECOGNIZED", "CIN_ZERO_REG_NUMBER"]
    assert result.decoded.company_class.label == "Unrecognized class code"


def test_all_segment_errors_are_reported():
    result = check_identifier("X12O45M120X0P1C12O456")
    assert codes(result.errors) == ["CIN_LISTING_STATUS", "CIN_INDUSTRY_CODE", "CIN_STATE_CODE", "CIN_YEAR", "CIN_CLASS", "CIN_REG_NUMBER"]
    assert all(issue.message and issue.segment and issue.expected is not None for issue in result.errors)
    assert result.decoded is None


def test_wrong_length_stops_segment_checks():
    result = check_identifier("U1!234")
    assert codes(result.errors) == ["CIN_LENGTH", "CIN_CHARACTERS"]
    assert not result.warnings


def test_non_alphanumeric_cin_reports_character_and_segment():
    result = check_identifier("U12!45MH2020PTC123456")
    assert codes(result.errors) == ["CIN_CHARACTERS", "CIN_INDUSTRY_CODE"]


@pytest.mark.parametrize(("year", "error"), [("1849", "CIN_YEAR"), ("1850", None), ("2026", None), ("2027", "CIN_FUTURE_YEAR"), ("20O0", "CIN_YEAR")])
def test_year_boundaries(year, error):
    errors, _ = validate_cin(f"U12345MH{year}PTC123456", current_year=2026)
    assert codes(errors) == ([error] if error else [])
    assert IST.utcoffset(None) == timedelta(hours=5, minutes=30)


@pytest.mark.parametrize("value", ["AAB/1234", "AAB_1234", "AAB.1234"])
def test_invalid_llpin_separator(value):
    assert codes(check_identifier(value).errors) == ["LLPIN_SEPARATOR"]


@pytest.mark.parametrize("value", ["aab-1234", "AAB1234", "AAB – 1234", "AAB — 1234"])
def test_llpin_normalization(value):
    result = check_identifier(value)
    assert result.is_valid and result.normalized == "AAB-1234"
    assert result.decoded == LlpinDetails("AAB", "1234")


def test_llpin_reports_multiple_issues():
    result = check_identifier("AA/12A4")
    assert codes(result.errors) == ["LLPIN_SEPARATOR", "LLPIN_LETTERS", "LLPIN_DIGITS"]


def test_llpin_missing_separator_when_validating_raw_segments():
    errors, warnings = validate_llpin("AAA1234")
    assert codes(errors) == ["LLPIN_SEPARATOR"]
    assert not warnings
    assert check_identifier("AAA1234").is_valid


def test_unicode_lookalikes_are_not_converted():
    result = check_identifier("U12345MН2020PTC123456")  # Cyrillic Н
    assert not result.is_valid
    assert codes(result.errors) == ["CIN_CHARACTERS", "CIN_STATE_CODE"]
    assert not check_identifier("AAА-1234").is_valid  # Cyrillic А
    assert normalize_identifier("ıß")[0] == "ıß"


def test_normalization_notices_and_empty_input():
    value, notices = normalize_identifier("  u12\u200b345 mh  ")
    assert value == "U12345MH"
    assert [n.code for n in notices] == ["TRIMMED", "INVISIBLE_REMOVED", "WHITESPACE_REMOVED", "UPPERCASED"]
    assert codes(check_identifier(" \u200b ").errors) == ["EMPTY_INPUT"]


def test_bulk_preserves_duplicates_and_blank_lines():
    batch = check_identifiers(["aaa1234", "AAA-1234", "", "AAA – 1234"])
    assert batch.summary == Summary(4, 3, 1, 2)
    assert [r.duplicate_of for r in batch.results] == [None, 1, None, 1]
    assert codes(batch.results[2].errors) == ["EMPTY_INPUT"]


def test_limits():
    assert codes(check_identifier("A" * 65).errors) == ["TOO_LONG"]
    assert len(check_identifiers(["AAA-1234"] * 100).results) == 100
    with pytest.raises(BulkLimitError) as exc:
        check_identifiers([])
    assert exc.value.code == "EMPTY_BATCH"


@pytest.mark.parametrize(("value", "kind"), [("L1", "CIN"), ("X" * 17, "CIN"), ("AA-1234", "LLPIN"), ("AA1234", "LLPIN"), ("INVALID123", "UNKNOWN"), ("ABCDE1234", "UNKNOWN")])
def test_detection(value, kind):
    assert detect_type(value) == kind


def test_mapping_metadata():
    assert set(_load_table("states.json", r"[A-Z]{2}")) == set(STATES)
    assert set(_load_table("classes.json", r"[A-Z]{3}")) == set(CLASSES)
    for entry in [*STATES.values(), *CLASSES.values()]:
        assert entry["source"] and entry["review_date"] and entry["status"]


@pytest.mark.parametrize("problem", ["version", "code", "duplicate", "metadata", "status", "accepted"])
def test_mapping_loader_rejects_invalid_tables(tmp_path, monkeypatch, problem):
    entry = dict(STATES["MH"])
    document = {"version": loader.RULES_VERSION, "entries": [entry]}
    if problem == "version":
        document["version"] = "wrong"
    elif problem == "code":
        entry["code"] = "M1"
    elif problem == "duplicate":
        document["entries"].append(dict(entry))
    elif problem == "metadata":
        del entry["source"]
    elif problem == "status":
        entry["status"] = "unknown"
    elif problem == "accepted":
        entry["accepted"] = "yes"
    (tmp_path / "table.json").write_text(json.dumps(document), encoding="utf-8")
    monkeypatch.setattr(loader, "_DIRECTORY", tmp_path)
    with pytest.raises(ValueError):
        loader._load_table("table.json", r"[A-Z]{2}")
