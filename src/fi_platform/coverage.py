"""History audit against separately retrieved FRED distribution data.

This checks publication/data consistency, not independent price correctness or
a certified exchange/market calendar. Both providers share underlying sources.
"""

from collections import Counter
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
import math
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.engine import Engine

from fi_platform import database as db
from fi_platform.domain import DataError, QualityRules, TENORS
from fi_platform.history import write_json
from fi_platform.pipeline import utc_now

FRED_SERIES = {"DGS3MO": 3, "DGS6MO": 6, "DGS1": 12, "DGS2": 24,
               "DGS3": 36, "DGS5": 60, "DGS7": 84, "DGS10": 120,
               "DGS20": 240, "DGS30": 360}


def parse_reference(payload: bytes, start: date, end: date) -> dict[tuple[date, int], float | None]:
    reader = csv.DictReader(io.StringIO(payload.decode("utf-8-sig")))
    if reader.fieldnames is None or not {"observation_date", *FRED_SERIES}.issubset(reader.fieldnames):
        raise DataError("FRED CSV must contain observation_date and all ten selected DGS series")
    result = {}
    seen_dates = set()
    for row in reader:
        try:
            day = date.fromisoformat(row["observation_date"])
        except (TypeError, ValueError) as exc:
            raise DataError("Invalid FRED observation date") from exc
        if not start <= day <= end:
            continue  # Endpoint may return full history despite requested bounds.
        if day in seen_dates:
            raise DataError("Duplicate date in reference file")
        seen_dates.add(day)
        for code, months in FRED_SERIES.items():
            raw = row.get(code)
            if raw is None:
                raise DataError("Truncated FRED CSV row")
            raw = raw.strip()
            rate = None
            if raw not in {"", "."}:
                try:
                    value = Decimal(raw) / 100
                    rate = float(value)
                    if not value.is_finite() or not math.isfinite(rate):
                        raise InvalidOperation
                except (InvalidOperation, ValueError, OverflowError) as exc:
                    raise DataError("Invalid FRED numeric value") from exc
            result[(day, months)] = rate
    if not any(value is not None for value in result.values()):
        raise DataError("No usable reference observations in requested range")
    for year in range(start.year, end.year + 1):
        for tenor in TENORS.values():
            if not any(day.year == year and maturity == tenor and rate is not None
                       for (day, maturity), rate in result.items()):
                raise DataError(f"Reference lacks usable data for {year}, tenor {tenor}")
    return result


def selected_history(engine: Engine, report: dict) -> list[dict]:
    start, end = report["start_year"], report["end_year"]
    if not 1990 <= start <= end <= 2100 or report["status"] != "complete":
        raise DataError("Audit requires a complete backfill report with a valid year range")
    entries = report["years"]
    if len(entries) != end - start + 1 or {r["year"] for r in entries} != set(range(start, end + 1)):
        raise DataError("History must select exactly one dataset per requested year")
    records = []
    with engine.connect() as conn:
        for entry in sorted(entries, key=lambda item: item["year"]):
            if entry["status"] not in {"completed", "replayed"}:
                raise DataError("History contains a failed year")
            dataset = conn.execute(select(db.datasets).where(db.datasets.c.dataset_id == entry["dataset_id"])).mappings().one_or_none()
            if dataset is None or dataset["is_synthetic"] or dataset["source_id"] != "us_treasury_par" or dataset["expected_year"] != entry["year"]:
                raise DataError("History dataset missing or has inconsistent source/year metadata")
            query = (select(db.observations, db.series.c.tenor_months)
                     .join(db.series, db.observations.c.series_id == db.series.c.series_id)
                     .where(db.observations.c.dataset_id == entry["dataset_id"]))
            annual = [dict(row) for row in conn.execute(query).mappings()]
            if not annual or any(row["observed_on"].year != entry["year"] for row in annual):
                raise DataError("History observations have inconsistent dates")
            records.extend(annual)
    keys = {(row["observed_on"], row["tenor_months"]) for row in records}
    if len(keys) != len(records):
        raise DataError("Selected history has duplicate date/tenor keys")
    return sorted(records, key=lambda row: (row["observed_on"], row["tenor_months"]))


def temporal_findings(records: list[dict], reference: dict, rules: QualityRules) -> list[dict]:
    """Check continuity across year boundaries; missing expected dates reset streaks."""
    findings = []
    for tenor in TENORS.values():
        expected = sorted(day for (day, maturity), rate in reference.items() if maturity == tenor and rate is not None)
        next_date = dict(zip(expected, expected[1:]))
        previous = None
        streak = 0
        streak_start = None
        for row in (item for item in records if item["tenor_months"] == tenor):
            day, value = row["observed_on"], row["rate"]
            if value is None:
                previous, streak, streak_start = None, 0, None
                continue
            continuous = previous is not None and next_date.get(previous["observed_on"]) == day
            if continuous:
                delta = (value - previous["rate"]) * 10000
                if abs(delta) > rules.jump_bps and not math.isclose(abs(delta), rules.jump_bps, abs_tol=1e-9):
                    findings.append({"category": "large_change", "observed_on": str(day), "tenor_months": tenor,
                        "previous_date": str(previous["observed_on"]), "change_bps": delta,
                        "crosses_year_boundary": day.year != previous["observed_on"].year})
            if continuous and value == previous["rate"]:
                streak += 1
            else:
                streak, streak_start = 1, day
            if streak == rules.stale_run_length:
                findings.append({"category": "stale_candidate", "observed_on": str(day), "tenor_months": tenor,
                    "streak_start": str(streak_start), "streak_length": streak,
                    "crosses_year_boundary": day.year != streak_start.year})
            previous = row
    return findings


def audit_history(engine: Engine, history_path: Path, reference_csv: Path,
                  reference_manifest: Path, output: Path, rules: QualityRules | None = None) -> dict:
    rules = rules or QualityRules()
    report = json.loads(history_path.read_text(encoding="utf-8"))
    receipt = json.loads(reference_manifest.read_text(encoding="utf-8"))
    payload = reference_csv.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    if receipt.get("sha256") != digest:
        raise DataError("Reference file checksum does not match its receipt")
    if not str(receipt.get("source_url", "")).startswith("https://fred.stlouisfed.org/") or not receipt.get("retrieved_at_utc"):
        raise DataError("Reference receipt must identify FRED and its retrieval timestamp")
    start, end = date(report["start_year"], 1, 1), date(report["end_year"], 12, 31)
    records = selected_history(engine, report)
    reference = parse_reference(payload, start, end)
    treasury = {(row["observed_on"], row["tenor_months"]): row["rate"] for row in records}
    comparable, missing, extra, mismatches = 0, [], [], []
    max_difference = 0.0
    for key in sorted(set(treasury) | set(reference)):
        actual, expected = treasury.get(key), reference.get(key)
        label = {"observed_on": str(key[0]), "tenor_months": key[1], "treasury_rate": actual, "fred_rate": expected}
        if expected is not None and actual is None:
            missing.append({"category": "missing_or_unusable_treasury", **label})
        elif actual is not None and expected is None:
            extra.append({"category": "missing_reference", **label})
        elif actual is not None and expected is not None:
            comparable += 1
            difference = abs(actual - expected) * 10000
            max_difference = max(max_difference, difference)
            if difference > 1e-6:
                mismatches.append({"category": "value_mismatch", **label, "absolute_difference_bps": difference})
    temporal = temporal_findings(records, reference, rules)
    annual = []
    for year in range(start.year, end.year + 1):
        rows = [row for row in records if row["observed_on"].year == year]
        annual.append({"year": year, "dates": len({row["observed_on"] for row in rows}),
            "observations": len(rows), "usable": sum(row["rate"] is not None for row in rows),
            "reference_observed_dates": len({day for (day, _), rate in reference.items() if day.year == year and rate is not None})})
    usable_days = {row["observed_on"] for row in records if row["rate"] is not None}
    reference_days = {day for (day, _), rate in reference.items() if rate is not None}
    result = {"generated_at_utc": utc_now().isoformat(), "history_report_id": report["report_id"],
        "start_year": start.year, "end_year": end.year, "selected_dataset_ids": [entry["dataset_id"] for entry in report["years"]],
        "reference_sha256": digest, "reference_source_url": receipt["source_url"],
        "reference_retrieved_at_utc": receipt["retrieved_at_utc"], "observations": len(records),
        "comparable_pairs": comparable, "max_absolute_difference_bps": max_difference,
        "value_mismatches": len(mismatches), "missing_or_unusable_treasury": len(missing),
        "missing_reference": len(extra), "missing_reference_observed_dates": [str(day) for day in sorted(reference_days - usable_days)],
        "latest_treasury_date": str(max(usable_days)) if usable_days else None,
        "latest_reference_date": str(max(reference_days)),
        "annual_coverage": annual, "temporal_findings": dict(Counter(item["category"] for item in temporal)),
        "cross_year_findings": sum(item["crosses_year_boundary"] for item in temporal),
        "rules": rules.to_dict(), "numeric_tolerance_bps": 1e-6,
        "status": "consistent_with_reference" if not missing and not extra and not mismatches else "review_required",
        "limitations": ["FRED and Treasury share underlying sources; this is not independent economic validation.",
            "FRED observed dates are a coverage reference, not a certified publication calendar; dates absent from both sources are not detected.",
            "Revised present-day histories do not reconstruct point-in-time historical vintages.",
            "Repeated values and large moves are review candidates, not confirmed market-data errors."]}
    output.mkdir(parents=True, exist_ok=True)
    with (output / "history_observations.csv").open("w", newline="", encoding="utf-8") as file:
        fields = ["dataset_id", "observed_on", "tenor_months", "rate", "quality_status", "unit", "quote_type"]
        writer = csv.DictWriter(file, fields)
        writer.writeheader()
        for row in records:
            writer.writerow({**{key: row[key] for key in fields if key in row}, "unit": "decimal", "quote_type": "par_yield"})
    write_json(output / "coverage_report.json", result)
    write_json(output / "discrepancies.json", {"items": missing + extra + mismatches})
    write_json(output / "temporal_findings.json", {"items": temporal})
    # The filename is explicit about being observed reference dates, not a certified calendar.
    for year in range(start.year, end.year + 1):
        path = output / "reference_observed_dates" / f"{year}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps([str(day) for day in sorted(reference_days) if day.year == year], indent=2), encoding="utf-8")
    return result
