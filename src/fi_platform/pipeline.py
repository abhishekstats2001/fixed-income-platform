"""Versioned ingestion with explicit lineage, transactional writes and replay."""

from collections import Counter
from dataclasses import asdict
from datetime import date, datetime, timezone
import hashlib
import json
import logging
from pathlib import Path
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.engine import Engine

from fi_platform import database as db
from fi_platform.domain import PARSER_VERSION, QualityRules, TENORS
from fi_platform.treasury import parse_xml

LOG = logging.getLogger(__name__)
METHOD_URL = "https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology"


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def immutable_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("xb") as file:
            file.write(payload)
    except FileExistsError:
        if path.read_bytes() != payload:
            raise ValueError(f"Immutable artifact has changed: {path}")


def ingest(engine: Engine, payload: bytes, source_url: str, artifact_root: Path,
           rules: QualityRules | None = None, expected_year: int | None = None,
           synthetic: bool = False, expected_dates: set[date] | None = None) -> dict:
    """Single-writer ingestion. Revisions and rule changes get new dataset IDs.

    Constraints reject concurrent conflicting inserts. Retry an aborted run;
    this increment does not implement a distributed ingestion scheduler.
    """
    rules = rules or QualityRules()
    started, run_id = utc_now(), str(uuid4())
    sha = hashlib.sha256(payload).hexdigest()
    source_id = "synthetic_treasury_fixture" if synthetic else "us_treasury_par"
    processing_config = rules.to_dict()
    if expected_dates is not None:
        processing_config["expected_dates"] = sorted(str(day) for day in expected_dates)
    rules_json = json.dumps(processing_config, sort_keys=True)
    identity = json.dumps({"sha": sha, "source": source_id, "url": source_url,
                           "parser": PARSER_VERSION, "rules": processing_config,
                           "year": expected_year}, sort_keys=True)
    dataset_id = hashlib.sha256(identity.encode()).hexdigest()
    raw_relative = Path("raw") / f"{sha}.xml"
    immutable_write(artifact_root / raw_relative, payload)
    manifest = {"run_id": run_id, "dataset_id": dataset_id, "raw_sha256": sha,
                "source_url": source_url, "retrieved_or_imported_at": started.isoformat(),
                "timestamp_semantics": "pipeline receipt/import time, not historical publication time",
                "is_synthetic": synthetic, "parser_version": PARSER_VERSION,
                "rules": processing_config, "raw_path": raw_relative.as_posix()}
    immutable_write(artifact_root / "manifests" / f"{run_id}.json",
                    json.dumps(manifest, indent=2).encode())
    run_base = {"run_id": run_id, "started_at": started, "source_url": source_url, "raw_sha256": sha}
    try:
        parsed = parse_xml(payload, rules, expected_year, expected_dates)
        with engine.begin() as conn:
            exists = conn.execute(select(db.datasets.c.dataset_id).where(db.datasets.c.dataset_id == dataset_id)).scalar_one_or_none()
            if exists is None:
                if conn.execute(select(db.sources.c.source_id).where(db.sources.c.source_id == source_id)).scalar_one_or_none() is None:
                    conn.execute(db.sources.insert(), {"source_id": source_id, "name": "Synthetic test fixtures" if synthetic else "U.S. Treasury par yields", "methodology_url": METHOD_URL})
                for field, months in TENORS.items():
                    series_id = f"{source_id}:{field}"
                    if conn.execute(select(db.series.c.series_id).where(db.series.c.series_id == series_id)).scalar_one_or_none() is None:
                        conn.execute(db.series.insert(), {"series_id": series_id, "source_id": source_id,
                            "source_field": field, "tenor_months": months, "currency": "USD",
                            "quote_type": "par_yield", "raw_unit": "percent", "normalised_unit": "decimal"})
                conn.execute(db.datasets.insert(), {"dataset_id": dataset_id, "source_id": source_id,
                    "raw_sha256": sha, "raw_path": raw_relative.as_posix(), "source_url": source_url,
                    "retrieved_at": started, "parser_version": PARSER_VERSION, "rules_json": rules_json,
                    "is_synthetic": synthetic, "expected_year": expected_year, "source_rows": parsed.source_rows})
                fields = {months: field for field, months in TENORS.items()}
                conn.execute(db.observations.insert(), [{"dataset_id": dataset_id,
                    "series_id": f"{source_id}:{fields[o.tenor_months]}", "observed_on": o.observed_on,
                    "rate": o.rate, "raw_value": o.raw_value, "quality_status": o.quality_status,
                    "source_row": o.source_row} for o in parsed.observations])
                if parsed.findings:
                    conn.execute(db.findings.insert(), [{"dataset_id": dataset_id, "finding_number": i,
                        **asdict(f)} for i, f in enumerate(parsed.findings, 1)])
            status = "replayed" if exists else "completed"
            conn.execute(db.runs.insert(), {**run_base, "dataset_id": dataset_id, "finished_at": utc_now(),
                "status": status, "message": f"{len(parsed.observations)} observations; {len(parsed.findings)} findings"})
    except Exception as exc:
        try:
            with engine.begin() as conn:
                conn.execute(db.runs.insert(), {**run_base, "dataset_id": None, "finished_at": utc_now(),
                    "status": "failed", "message": f"{type(exc).__name__}: ingestion rejected; see application log"})
        except Exception:
            LOG.error("Could not persist failed-run record; run_id=%s", run_id)
        LOG.error("Ingestion failed; run_id=%s; error_type=%s", run_id, type(exc).__name__)
        raise
    dates = [o.observed_on for o in parsed.observations]
    result = {"run_id": run_id, "dataset_id": dataset_id, "status": status,
        "source_rows": parsed.source_rows, "observations": len(parsed.observations),
        "valid_observations": sum(o.rate is not None for o in parsed.observations),
        "start_date": str(min(dates)), "end_date": str(max(dates)),
        "findings": dict(Counter(f.category for f in parsed.findings)), "synthetic": synthetic}
    LOG.info("Ingestion %s: %s observations, dataset %s", status, len(parsed.observations), dataset_id[:12])
    return result


def summary(engine: Engine) -> dict:
    with engine.connect() as conn:
        counts = {table.name: conn.execute(select(func.count()).select_from(table)).scalar_one()
                  for table in [db.datasets, db.observations, db.findings, db.runs]}
        versions = [dict(row) for row in conn.execute(select(db.datasets.c.dataset_id,
                    db.datasets.c.expected_year, db.datasets.c.is_synthetic,
                    db.datasets.c.retrieved_at).order_by(db.datasets.c.retrieved_at)).mappings()]
    return {"counts": counts, "datasets": versions}
