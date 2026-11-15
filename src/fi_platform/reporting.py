"""Dataset-specific exports; never silently mix revisions or synthetic data."""

import csv
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.engine import Engine

from fi_platform import database as db


def export_dataset(engine: Engine, dataset_id: str, destination: Path) -> dict:
    with engine.connect() as conn:
        dataset = conn.execute(select(db.datasets).where(db.datasets.c.dataset_id == dataset_id)).mappings().one_or_none()
        if dataset is None:
            raise ValueError("Unknown dataset ID")
        query = (select(db.observations.c.observed_on, db.series.c.tenor_months,
                        db.observations.c.rate, db.observations.c.raw_value,
                        db.observations.c.quality_status, db.observations.c.source_row)
                 .join(db.series, db.observations.c.series_id == db.series.c.series_id)
                 .where(db.observations.c.dataset_id == dataset_id)
                 .order_by(db.observations.c.observed_on, db.series.c.tenor_months))
        records = list(conn.execute(query).mappings())
        issues = list(conn.execute(select(db.findings).where(db.findings.c.dataset_id == dataset_id)
                                  .order_by(db.findings.c.finding_number)).mappings())
    destination.mkdir(parents=True, exist_ok=True)
    # A filename includes the full ID, so separate data vintages cannot overwrite one another.
    observation_path = destination / f"{dataset_id}_observations.csv"
    with observation_path.open("w", encoding="utf-8", newline="") as output:
        columns = ["dataset_id", "is_synthetic", "quote_type", "unit", "observed_on", "tenor_months", "rate", "raw_value", "quality_status", "source_row"]
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()
        for row in records:
            writer.writerow({"dataset_id": dataset_id, "is_synthetic": dataset["is_synthetic"],
                             "quote_type": "par_yield", "unit": "decimal", **dict(row)})
    finding_path = destination / f"{dataset_id}_findings.csv"
    with finding_path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=[c.name for c in db.findings.columns])
        writer.writeheader()
        writer.writerows(dict(row) for row in issues)
    return {"observations_csv": str(observation_path), "findings_csv": str(finding_path)}
