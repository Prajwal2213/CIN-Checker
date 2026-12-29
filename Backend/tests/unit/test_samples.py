"""Every sample from blueprint section 16 and the approved four-line example."""

import pytest

from app.core.checker import BulkLimitError, check_identifier, check_identifiers
from app.core.models import CinDetails, LlpinDetails, Summary


@pytest.mark.parametrize(
    ("value", "valid", "kind", "errors", "warnings"),
    [
        ("L17110MH1973PLC019786", True, "CIN", [], []),
        ("u72900ka2020ptc123456", True, "CIN", [], []),
        ("U72900KA2020PTC12345", False, "CIN", ["CIN_LENGTH"], []),
        ("X72900KA2020PTC123456", False, "CIN", ["CIN_LISTING_STATUS"], []),
        ("U7290AKA2020PTC123456", False, "CIN", ["CIN_INDUSTRY_CODE"], []),
        ("U72900ZZ2099ABC123456", False, "CIN", ["CIN_FUTURE_YEAR"], ["CIN_STATE_UNRECOGNIZED", "CIN_CLASS_UNRECOGNIZED"]),
        ("AAA-1234", True, "LLPIN", [], []),
        ("aaa1234", True, "LLPIN", [], []),
        ("AA-1234", False, "LLPIN", ["LLPIN_LETTERS"], []),
        ("AAA-12A4", False, "LLPIN", ["LLPIN_DIGITS"], []),
        ("INVALID123", False, "UNKNOWN", ["UNSUPPORTED_FORMAT"], []),
        ("", False, "UNKNOWN", ["EMPTY_INPUT"], []),
        ("U74999HR2015FTC056386", True, "CIN", [], []),
    ],
)
def test_blueprint_samples(value, valid, kind, errors, warnings):
    result = check_identifier(value)
    assert result.is_valid is valid
    assert result.type == kind
    assert [issue.code for issue in result.errors] == errors
    assert [issue.code for issue in result.warnings] == warnings
    assert (result.decoded is not None) is valid


def test_sample_decoding_and_notices():
    cin = check_identifier("L17110MH1973PLC019786").decoded
    assert isinstance(cin, CinDetails)
    assert (cin.listing_status.code, cin.industry_code, cin.state.code, cin.year, cin.company_class.code, cin.registration_number) == ("L", "17110", "MH", 1973, "PLC", "019786")
    lowercase = check_identifier("u72900ka2020ptc123456")
    assert [n.code for n in lowercase.notices] == ["UPPERCASED"]
    padded = check_identifier(" u72900ka2020ptc123456 ")
    assert [n.code for n in padded.notices] == ["TRIMMED", "UPPERCASED"]
    llpin = check_identifier("aaa1234")
    assert llpin.normalized == "AAA-1234"
    assert llpin.decoded == LlpinDetails("AAA", "1234")
    assert [n.code for n in llpin.notices] == ["UPPERCASED", "HYPHEN_INSERTED"]
    reference = check_identifier("U74999HR2015FTC056386").decoded
    assert isinstance(reference, CinDetails)
    assert (reference.listing_status.label, reference.state.code, reference.year, reference.company_class.code, reference.registration_number) == ("Unlisted", "HR", 2015, "FTC", "056386")


def test_blueprint_bulk_limit():
    with pytest.raises(BulkLimitError) as exc:
        check_identifiers(["AAA-1234"] * 101)
    assert exc.value.code == "TOO_MANY_ITEMS"


def test_approved_four_line_example():
    batch = check_identifiers([
        "L17110MH1973PLC019786", "AAA-1234", "INVALID123", "U72900KA2020PTC123456"
    ])
    assert batch.summary == Summary(total=4, valid=3, invalid=1, duplicates=0)
    assert [r.line for r in batch.results] == [1, 2, 3, 4]
    assert [r.type for r in batch.results] == ["CIN", "LLPIN", "UNKNOWN", "CIN"]
