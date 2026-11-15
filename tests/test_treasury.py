from datetime import date

import pytest

from fi_platform.domain import DataError, QualityRules
from fi_platform.treasury import parse_xml, source_url


def test_percentage_conversion_and_negative_yields(xml_feed):
    result = parse_xml(xml_feed([("2025-01-02", {"BC_3MONTH": "4.36", "BC_10YEAR": "-0.50"})]), QualityRules(), 2025)
    rates = {o.tenor_months: o.rate for o in result.observations}
    assert rates[3] == pytest.approx(0.0436)
    assert rates[120] == pytest.approx(-0.005)
    assert len(result.observations) == 10
    assert not result.findings


@pytest.mark.parametrize("value,status,category", [
    (None, "missing", "missing_value"), ("", "missing", "missing_value"),
    ("N/A", "missing", "missing_value"), ("bad", "invalid", "invalid_numeric"),
    ("NaN", "invalid", "invalid_numeric"), ("Infinity", "invalid", "invalid_numeric"),
    ("31", "out_of_range", "out_of_range"), ("-6", "out_of_range", "out_of_range"),
])
def test_missing_and_invalid_values_quarantined(xml_feed, value, status, category):
    result = parse_xml(xml_feed([("2025-01-02", {"BC_3MONTH": value})]), QualityRules())
    record = next(o for o in result.observations if o.tenor_months == 3)
    assert record.rate is None
    assert record.quality_status == status
    assert record.raw_value == value or (value == "" and record.raw_value is None)
    assert any(f.category == category for f in result.findings)


def test_null_attribute(xml_feed):
    data = xml_feed([("2025-01-02", {})]).replace(b"<d:BC_3MONTH>4.00</d:BC_3MONTH>", b'<d:BC_3MONTH m:null="true"/>')
    result = parse_xml(data, QualityRules())
    assert result.observations[0].quality_status == "missing"


def test_duplicates_and_conflicts_are_not_silently_overwritten(xml_feed):
    result = parse_xml(xml_feed([("2025-01-02", {}), ("2025-01-02", {"BC_10YEAR": "4.01"})]), QualityRules())
    assert len(result.observations) == 10
    assert sum(f.category == "duplicate" for f in result.findings) == 9
    conflicting = next(o for o in result.observations if o.tenor_months == 120)
    assert conflicting.rate is None and conflicting.quality_status == "conflict"


def test_equivalent_numeric_duplicates(xml_feed):
    result = parse_xml(xml_feed([("2025-01-02", {}), ("2025-01-02", {"BC_10YEAR": "4.0"})]), QualityRules())
    assert all(o.quality_status == "valid" for o in result.observations)


def test_time_order_stale_and_jump_rules(xml_feed):
    data = xml_feed([("2025-01-08", {"BC_10YEAR": "5.00"}),
                     ("2025-01-06", {}), ("2025-01-03", {}), ("2025-01-07", {})])
    result = parse_xml(data, QualityRules(stale_run_length=3))
    assert result.observations[0].observed_on == date(2025, 1, 3)
    assert sum(f.category == "stale_candidate" for f in result.findings) == 10
    jumps = [f for f in result.findings if f.category == "large_change"]
    assert len(jumps) == 1 and jumps[0].tenor_months == 120


def test_missing_value_breaks_stale_streak(xml_feed):
    data = xml_feed([("2025-01-02", {}), ("2025-01-03", {"BC_10YEAR": None}), ("2025-01-06", {})])
    result = parse_xml(data, QualityRules(stale_run_length=2))
    assert not any(f.category == "stale_candidate" and f.tenor_months == 120 for f in result.findings)


def test_exact_jump_threshold_is_not_a_breach(xml_feed):
    data = xml_feed([("2025-01-02", {}), ("2025-01-03", {"BC_10YEAR": "4.50"})])
    assert not any(f.category == "large_change" for f in parse_xml(data, QualityRules()).findings)


def test_invalid_date_row_is_logged(xml_feed):
    result = parse_xml(xml_feed([("bad", {}), ("2025-01-02", {})]), QualityRules())
    assert len(result.observations) == 10
    assert result.findings[0].category == "invalid_date"


def test_wrong_year_rejected(xml_feed):
    with pytest.raises(DataError, match="outside requested year"):
        parse_xml(xml_feed([("2024-01-02", {})]), QualityRules(), expected_year=2025)


@pytest.mark.parametrize("payload", [b"<html>Access denied</html>", b"garbage", b"<!DOCTYPE feed [<!ENTITY x SYSTEM 'file:///secret'>]><feed>&x;</feed>"])
def test_unexpected_or_unsafe_documents_rejected(payload):
    with pytest.raises(DataError):
        parse_xml(payload, QualityRules())


def test_empty_and_paginated_feeds_rejected(xml_feed):
    with pytest.raises(DataError, match="no observations"):
        parse_xml(xml_feed([]), QualityRules())
    partial = xml_feed([("2025-01-02", {})]).replace(b"</feed>", b'<link rel="next" href="next"/></feed>')
    with pytest.raises(DataError, match="Paginated"):
        parse_xml(partial, QualityRules())


def test_schema_change_rejected(xml_feed):
    payload = xml_feed([("2025-01-02", {})]).replace(b"BC_", b"UNEXPECTED_")
    with pytest.raises(DataError, match="none of the selected"):
        parse_xml(payload, QualityRules())


@pytest.mark.parametrize("kwargs", [{"min_rate": 1, "max_rate": 0}, {"jump_bps": 0}, {"jump_bps": float("nan")}, {"stale_run_length": 1}, {"stale_run_length": 2.5}])
def test_invalid_rules_rejected(kwargs):
    with pytest.raises(ValueError):
        QualityRules(**kwargs)


def test_annual_url():
    assert "field_tdr_date_value=2025" in source_url(2025)
    with pytest.raises(ValueError):
        source_url(1800)


def test_whole_missing_date_requires_explicit_calendar(xml_feed):
    payload = xml_feed([("2025-01-02", {}), ("2025-01-06", {})])
    calendar = {date(2025, 1, 2), date(2025, 1, 3), date(2025, 1, 6)}
    result = parse_xml(payload, QualityRules(), 2025, calendar)
    missing = [f for f in result.findings if f.category == "missing_date"]
    assert len(missing) == 1 and missing[0].observed_on == date(2025, 1, 3)
    assert len(result.observations) == 20
    assert not any(f.category == "missing_date" for f in parse_xml(payload, QualityRules()).findings)


def test_calendar_outside_year_rejected(xml_feed):
    with pytest.raises(ValueError, match="outside"):
        parse_xml(xml_feed([("2025-01-02", {})]), QualityRules(), 2025, {date(2024, 1, 2)})
