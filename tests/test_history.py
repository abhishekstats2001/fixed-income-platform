from datetime import date
import hashlib
import json
from pathlib import Path

import pytest
import requests

from fi_platform.coverage import FRED_SERIES, audit_history, parse_reference, selected_history, temporal_findings
from fi_platform.domain import DataError, QualityRules, TENORS
from fi_platform.history import backfill, fetch_recorded
from fi_platform.pipeline import summary
from fi_platform.treasury import parse_xml, source_url


def fake_fetcher(xml_feed):
    return lambda year: (xml_feed([(f"{year}-01-02", {})]), source_url(year))


def reference_bytes(rows):
    lines = ["observation_date," + ",".join(FRED_SERIES)]
    for day, changes in rows:
        lines.append(day + "," + ",".join(changes.get(code, "4.00") for code in FRED_SERIES))
    return ("\n".join(lines) + "\n").encode()


def reference_files(tmp_path, payload):
    csv = tmp_path / "reference.csv"
    receipt = tmp_path / "reference.json"
    csv.write_bytes(payload)
    receipt.write_text(json.dumps({"source_url": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=test-fixture",
                                  "retrieved_at_utc": "2026-11-15T00:00:00+00:00",
                                  "sha256": hashlib.sha256(payload).hexdigest()}))
    return csv, receipt


def test_backfill_reuses_cache_without_network(engine, tmp_path, xml_feed):
    first = backfill(engine, tmp_path, 2024, 2025, fetcher=fake_fetcher(xml_feed))
    def no_network(year):
        raise AssertionError("Cache replay must not use the network")
    second = backfill(engine, tmp_path, 2024, 2025, fetcher=no_network)
    assert first["status"] == second["status"] == "complete"
    assert all(row["from_cache"] and row["status"] == "replayed" for row in second["years"])
    assert summary(engine)["counts"]["observations"] == 20
    assert len(list((tmp_path / "fetch_attempts").glob("*.json"))) == 2


def test_failed_year_does_not_stop_other_years_and_resume_works(engine, tmp_path, xml_feed):
    def faulty(year):
        if year == 2024:
            raise requests.Timeout("synthetic timeout")
        return fake_fetcher(xml_feed)(year)
    first = backfill(engine, tmp_path, 2024, 2025, fetcher=faulty)
    assert first["status"] == "partial_failure"
    assert [entry["status"] for entry in first["years"]] == ["failed", "completed"]
    second = backfill(engine, tmp_path, 2024, 2025, fetcher=fake_fetcher(xml_feed))
    assert second["status"] == "complete"
    assert [entry["status"] for entry in second["years"]] == ["completed", "replayed"]
    assert summary(engine)["counts"]["observations"] == 20


def test_early_network_failure_is_audited_without_secret_message(tmp_path):
    def fail(year):
        raise requests.Timeout("sensitive-placeholder-must-not-be-logged")
    with pytest.raises(requests.Timeout):
        fetch_recorded(2025, tmp_path, fail)
    file = next((tmp_path / "fetch_attempts").glob("*.json"))
    result = json.loads(file.read_text())
    assert result["status"] == "failed" and result["error_type"] == "Timeout"
    assert "sensitive-placeholder" not in file.read_text()


def test_corrupted_cache_fails_without_silently_refetching(engine, tmp_path, xml_feed):
    backfill(engine, tmp_path, 2025, 2025, fetcher=fake_fetcher(xml_feed))
    next((tmp_path / "raw").glob("*.xml")).write_bytes(b"modified")
    result = backfill(engine, tmp_path, 2025, 2025, fetcher=fake_fetcher(xml_feed))
    assert result["status"] == "partial_failure"
    assert summary(engine)["counts"]["observations"] == 10


def test_refresh_preserves_old_vintage(engine, tmp_path, xml_feed):
    backfill(engine, tmp_path, 2025, 2025, fetcher=fake_fetcher(xml_feed))
    result = backfill(engine, tmp_path, 2025, 2025, refresh=True,
                      fetcher=lambda year: (xml_feed([("2025-01-02", {"BC_10YEAR": "4.1"})]), source_url(year)))
    assert result["status"] == "complete" and not result["years"][0]["from_cache"]
    assert summary(engine)["counts"]["dataset_versions"] == 2


@pytest.mark.parametrize("start,end", [(2025, 2024), (1989, 2025), (2025, 2101)])
def test_invalid_year_ranges_rejected(engine, tmp_path, start, end):
    with pytest.raises(ValueError):
        backfill(engine, tmp_path, start, end)


def test_empty_historical_curve_row_is_retained(xml_feed):
    # Regression for the real dated-but-empty 2010-10-11 source row.
    payload = xml_feed([("2010-10-08", {}), ("2010-10-11", {key: None for key in TENORS}), ("2010-10-12", {})])
    result = parse_xml(payload, QualityRules(), 2010)
    assert len(result.observations) == 30
    empty = [row for row in result.observations if row.observed_on == date(2010, 10, 11)]
    assert len(empty) == 10 and all(row.rate is None for row in empty)
    assert sum(f.category == "empty_curve_row" for f in result.findings) == 1
    assert sum(f.category == "missing_value" for f in result.findings) == 10


def test_reference_date_filter_and_nulls():
    data = reference_bytes([("1962-01-02", {}), ("2025-01-02", {}), ("2025-01-03", {"DGS10": "."})])
    result = parse_reference(data, date(2025, 1, 1), date(2025, 12, 31))
    assert len(result) == 20
    assert result[(date(2025, 1, 3), 120)] is None
    assert result[(date(2025, 1, 2), 120)] == pytest.approx(0.04)


@pytest.mark.parametrize("changes", [{"DGS10": "NaN"}, {"DGS10": "Infinity"}, {"DGS10": "bad"}])
def test_bad_reference_values_fail(changes):
    with pytest.raises(DataError):
        parse_reference(reference_bytes([("2025-01-02", changes)]), date(2025, 1, 1), date(2025, 12, 31))


def test_reference_duplicate_and_absent_year_rejected():
    with pytest.raises(DataError, match="Duplicate"):
        parse_reference(reference_bytes([("2025-01-02", {}), ("2025-01-02", {})]), date(2025, 1, 1), date(2025, 12, 31))
    with pytest.raises(DataError, match="lacks"):
        parse_reference(reference_bytes([("2025-01-02", {})]), date(2024, 1, 1), date(2025, 12, 31))


def test_audit_matches_values_and_selects_only_one_revision(engine, tmp_path, xml_feed):
    root = tmp_path / "history"
    first = backfill(engine, root, 2025, 2025, fetcher=fake_fetcher(xml_feed))
    backfill(engine, root, 2025, 2025, refresh=True,
             fetcher=lambda year: (xml_feed([("2025-01-02", {"BC_10YEAR": "4.1"})]), source_url(year)))
    csv, receipt = reference_files(tmp_path, reference_bytes([("2025-01-02", {})]))
    result = audit_history(engine, Path(first["report_path"]), csv, receipt, tmp_path / "audit")
    assert result["observations"] == 10 and result["comparable_pairs"] == 10
    assert result["status"] == "consistent_with_reference"
    assert summary(engine)["counts"]["observations"] == 20


def test_audit_reports_missing_dates_and_value_mismatch(engine, tmp_path, xml_feed):
    run = backfill(engine, tmp_path / "history", 2025, 2025, fetcher=fake_fetcher(xml_feed))
    csv, receipt = reference_files(tmp_path, reference_bytes([("2025-01-02", {"DGS10": "4.01"}), ("2025-01-03", {})]))
    result = audit_history(engine, Path(run["report_path"]), csv, receipt, tmp_path / "audit")
    assert result["status"] == "review_required"
    assert result["value_mismatches"] == 1
    assert result["missing_or_unusable_treasury"] == 10
    assert result["missing_reference_observed_dates"] == ["2025-01-03"]
    assert result["max_absolute_difference_bps"] == pytest.approx(1)


def test_reference_checksum_verified(engine, tmp_path, xml_feed):
    run = backfill(engine, tmp_path / "history", 2025, 2025, fetcher=fake_fetcher(xml_feed))
    csv, receipt = reference_files(tmp_path, reference_bytes([("2025-01-02", {})]))
    csv.write_bytes(b"changed")
    with pytest.raises(DataError, match="checksum"):
        audit_history(engine, Path(run["report_path"]), csv, receipt, tmp_path / "audit")


def test_partial_report_cannot_be_audited(engine):
    with pytest.raises(DataError, match="complete"):
        selected_history(engine, {"start_year": 2024, "end_year": 2025, "status": "partial_failure"})


def test_duplicate_year_selection_rejected(engine, tmp_path, xml_feed):
    report = backfill(engine, tmp_path, 2025, 2025, fetcher=fake_fetcher(xml_feed))
    report["years"].append(report["years"][0])
    with pytest.raises(DataError, match="exactly one"):
        selected_history(engine, report)


def test_temporal_monitoring_crosses_year_and_resets_at_reference_gap():
    days = [date(2024, 12, 30), date(2024, 12, 31), date(2025, 1, 2), date(2025, 1, 3), date(2025, 1, 6)]
    rows = [{"observed_on": day, "tenor_months": 3, "rate": 0.04} for day in days]
    reference = {(day, 3): 0.04 for day in days}
    findings = temporal_findings(rows, reference, QualityRules())
    assert len(findings) == 1 and findings[0]["crosses_year_boundary"]
    assert not temporal_findings(rows[:2] + rows[3:], reference, QualityRules())


def test_large_change_at_year_boundary():
    days = [date(2024, 12, 31), date(2025, 1, 2)]
    rows = [{"observed_on": days[0], "tenor_months": 3, "rate": 0.04},
            {"observed_on": days[1], "tenor_months": 3, "rate": 0.05}]
    reference = {(day, 3): 0.04 for day in days}
    findings = temporal_findings(rows, reference, QualityRules())
    assert len(findings) == 1 and findings[0]["category"] == "large_change"
    assert findings[0]["crosses_year_boundary"]
