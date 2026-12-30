from collections import Counter

from scripts.audit_master_data import audit_record


def test_aggregate_audit_compares_decoded_fields_without_retaining_identifiers():
    counts, states, classes, errors, warnings = (Counter() for _ in range(5))
    audit_record({
        "CIN": "L17110MH1973PLC019786",
        "CompanyStateCode": "Maharashtra",
        "CompanyRegistrationdate_date": "1973-05-01",
        "Listingstatus": "Listed",
    }, counts, states, classes, errors, warnings)
    assert counts["valid_format"] == 1
    assert counts["state_comparisons"] == counts["year_comparisons"] == 1
    assert counts["listing_comparisons"] == 1
    assert not counts["state_mismatches"] and not counts["year_mismatches"]
    assert states == {"MH": 1} and classes == {"PLC": 1}
    assert not errors


def test_audit_handles_known_historical_names_and_unknown_states():
    counts, states, classes, errors, warnings = (Counter() for _ in range(5))
    audit_record({"CIN": "U12345OD2020PTC123456", "CompanyStateCode": "Odisha"},
                 counts, states, classes, errors, warnings)
    audit_record({"CIN": "U12345MH2020PTC123456", "CompanyStateCode": "Unknown"},
                 counts, states, classes, errors, warnings)
    assert counts["state_comparisons"] == 1
    assert not counts["state_mismatches"]
    assert counts["state_unmapped"] == 1


def test_aggregate_audit_counts_llpin_and_missing_values():
    counts, states, classes, errors, warnings = (Counter() for _ in range(5))
    audit_record({"CIN": "AAA-1234"}, counts, states, classes, errors, warnings)
    audit_record({}, counts, states, classes, errors, warnings)
    assert counts["llpin_records"] == 1
    assert counts["other_or_missing"] == 1
    assert counts["valid_format"] == counts["invalid_format"] == 1
    assert not states and not classes
