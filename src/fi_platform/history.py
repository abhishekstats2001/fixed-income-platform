"""Resumable annual backfill with content-checked cache and fetch audit records."""

import hashlib
import json
import logging
from pathlib import Path
from typing import Callable
from uuid import uuid4

from sqlalchemy.engine import Engine

from fi_platform.domain import DataError, QualityRules
from fi_platform.pipeline import ingest, utc_now
from fi_platform.treasury import fetch_year, source_url

LOG = logging.getLogger(__name__)


def write_json(path: Path, value: dict) -> None:
    """Atomically replace a generated report/index, not an immutable raw file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + "." + str(uuid4()) + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, default=str), encoding="utf-8")
    temporary.replace(path)


def fetch_recorded(year: int, root: Path,
                   fetcher: Callable[[int], tuple[bytes, str]] = fetch_year) -> tuple[bytes, str]:
    """Log a download attempt before HTTP, including failures with no response body."""
    attempt_id = str(uuid4())
    record = {"attempt_id": attempt_id, "year": year, "source_url": source_url(year),
              "started_at_utc": utc_now().isoformat(), "status": "started"}
    path = root / "fetch_attempts" / f"{attempt_id}.json"
    write_json(path, record)
    try:
        payload, origin = fetcher(year)
        record.update(status="downloaded", source_url=origin,
                      raw_sha256=hashlib.sha256(payload).hexdigest(), bytes=len(payload))
        return payload, origin
    except Exception as exc:
        # Arbitrary exception strings may contain connection details; store class only.
        record.update(status="failed", error_type=type(exc).__name__)
        status_code = getattr(getattr(exc, "response", None), "status_code", None)
        if isinstance(status_code, int) and 100 <= status_code <= 599:
            record["http_status_code"] = status_code
        raise
    finally:
        record["finished_at_utc"] = utc_now().isoformat()
        write_json(path, record)


def backfill(engine: Engine, root: Path, start_year: int, end_year: int,
             rules: QualityRules | None = None, refresh: bool = False,
             fetcher: Callable[[int], tuple[bytes, str]] = fetch_year) -> dict:
    if not 1990 <= start_year <= end_year <= 2100:
        raise ValueError("Backfill years must satisfy 1990 <= start <= end <= 2100")
    rules = rules or QualityRules()
    report_id = str(uuid4())
    report_path = root / "history_reports" / f"{report_id}.json"
    report = {"report_id": report_id, "start_year": start_year, "end_year": end_year,
              "started_at_utc": utc_now().isoformat(), "status": "running", "years": [],
              "report_path": str(report_path)}
    write_json(report_path, report)
    for year in range(start_year, end_year + 1):
        cache_path = root / "annual_cache" / f"{year}.json"
        try:
            cached = cache_path.exists() and not refresh
            if cached:
                cache = json.loads(cache_path.read_text(encoding="utf-8"))
                digest = cache["raw_sha256"]
                if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                    raise DataError("Invalid cache checksum")
                if cache["year"] != year or cache["source_url"] != source_url(year):
                    raise DataError("Cache source/year mismatch")
                payload = (root / "raw" / f"{digest}.xml").read_bytes()
                if hashlib.sha256(payload).hexdigest() != digest:
                    raise DataError("Cached raw file checksum mismatch; no silent replacement")
                origin = cache["source_url"]
            else:
                payload, origin = fetch_recorded(year, root, fetcher)
                # Restrict cache provenance to the canonical public annual source.
                if origin != source_url(year):
                    raise DataError("Unexpected annual source URL after redirects")
            result = ingest(engine, payload, origin, root, rules, expected_year=year)
            if not cached:
                write_json(cache_path, {"year": year, "source_url": origin,
                    "raw_sha256": hashlib.sha256(payload).hexdigest(), "cached_at_utc": utc_now().isoformat()})
            report["years"].append({"year": year, "from_cache": cached, **result})
            LOG.info("Backfill %s: %s observations (%s)", year, result["observations"], result["status"])
        except Exception as exc:
            report["years"].append({"year": year, "status": "failed", "error_type": type(exc).__name__})
            LOG.error("Backfill %s failed: %s; other years will continue", year, type(exc).__name__)
        write_json(report_path, report)
    report["status"] = "complete" if all(y["status"] != "failed" for y in report["years"]) else "partial_failure"
    report["finished_at_utc"] = utc_now().isoformat()
    report["observations_in_selected_versions"] = sum(y.get("observations", 0) for y in report["years"])
    write_json(report_path, report)
    return report
