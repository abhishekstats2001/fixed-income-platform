import csv
import json
import os
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import func, select
from sqlalchemy import event

from fi_platform import database as db
from fi_platform.domain import DataError, QualityRules
from fi_platform.pipeline import ingest, summary
from fi_platform.reporting import export_dataset


def test_replay_does_not_duplicate_observations(engine, xml_feed, tmp_path):
    payload = xml_feed([("2025-01-02", {})])
    first = ingest(engine, payload, "synthetic://test", tmp_path, synthetic=True)
    second = ingest(engine, payload, "synthetic://test", tmp_path, synthetic=True)
    assert first["dataset_id"] == second["dataset_id"]
    assert second["status"] == "replayed"
    assert summary(engine)["counts"] == {"dataset_versions": 1, "observations": 10, "quality_findings": 0, "ingestion_runs": 2}
    assert len(list((tmp_path / "raw").glob("*.xml"))) == 1
    assert len(list((tmp_path / "manifests").glob("*.json"))) == 2


def test_revisions_and_rule_changes_preserve_history(engine, xml_feed, tmp_path):
    old = ingest(engine, xml_feed([("2025-01-02", {})]), "synthetic://test", tmp_path, synthetic=True)
    new = ingest(engine, xml_feed([("2025-01-02", {"BC_10YEAR": "4.2"})]), "synthetic://test", tmp_path, synthetic=True)
    rules_changed = ingest(engine, xml_feed([("2025-01-02", {})]), "synthetic://test", tmp_path, QualityRules(jump_bps=25), synthetic=True)
    assert len({old["dataset_id"], new["dataset_id"], rules_changed["dataset_id"]}) == 3
    assert summary(engine)["counts"]["observations"] == 30
    with engine.connect() as connection:
        rate = connection.execute(select(db.observations.c.rate).where(
            db.observations.c.dataset_id == old["dataset_id"], db.observations.c.series_id.endswith("BC_10YEAR"))).scalar_one()
    assert rate == pytest.approx(0.04)


def test_failed_parse_logged_without_partial_rows(engine, tmp_path):
    with pytest.raises(DataError):
        ingest(engine, b"invalid xml", "synthetic://bad", tmp_path, synthetic=True)
    result = summary(engine)
    assert result["counts"]["dataset_versions"] == 0
    assert result["counts"]["observations"] == 0
    with engine.connect() as connection:
        assert connection.execute(select(db.runs.c.status)).scalar_one() == "failed"
    assert list((tmp_path / "raw").glob("*.xml"))


def test_synthetic_and_real_are_separate_versions(engine, tmp_path, xml_feed):
    payload = xml_feed([("2025-01-02", {})])
    # Test the storage distinction only: this fixture is never published as real data.
    synthetic = ingest(engine, payload, "fixture", tmp_path, synthetic=True)
    other = ingest(engine, payload, "fixture", tmp_path, synthetic=False)
    assert synthetic["dataset_id"] != other["dataset_id"]


def test_export_has_explicit_units_and_dataset_id(engine, tmp_path, xml_feed):
    run = ingest(engine, xml_feed([("2025-01-02", {"BC_3MONTH": None})]), "synthetic://test", tmp_path, synthetic=True)
    paths = export_dataset(engine, run["dataset_id"], tmp_path / "exports")
    with Path(paths["observations_csv"]).open() as source:
        rows = list(csv.DictReader(source))
    assert len(rows) == 10
    assert rows[0]["rate"] == ""
    assert rows[0]["is_synthetic"] == "True"
    assert all(row["dataset_id"] == run["dataset_id"] and row["unit"] == "decimal" for row in rows)
    with pytest.raises(ValueError, match="Unknown dataset"):
        export_dataset(engine, "unknown", tmp_path)


def test_modified_raw_artifact_detected(engine, tmp_path, xml_feed):
    payload = xml_feed([("2025-01-02", {})])
    ingest(engine, payload, "synthetic://test", tmp_path, synthetic=True)
    raw = next((tmp_path / "raw").glob("*.xml"))
    raw.write_bytes(b"tampered")
    with pytest.raises(ValueError, match="Immutable artifact"):
        ingest(engine, payload, "synthetic://test", tmp_path, synthetic=True)


def test_partial_transaction_rolls_back(engine, tmp_path, xml_feed):
    def fail_insert(conn, cursor, statement, parameters, context, executemany):
        if statement.startswith("INSERT INTO observations"):
            raise RuntimeError("Injected test failure")
    event.listen(engine, "before_cursor_execute", fail_insert)
    try:
        with pytest.raises(RuntimeError, match="Injected"):
            ingest(engine, xml_feed([("2025-01-02", {})]), "synthetic://failure", tmp_path, synthetic=True)
    finally:
        event.remove(engine, "before_cursor_execute", fail_insert)
    assert summary(engine)["counts"]["dataset_versions"] == 0
    assert summary(engine)["counts"]["observations"] == 0
    with engine.connect() as connection:
        assert connection.execute(select(db.runs.c.status)).scalar_one() == "failed"


@pytest.mark.postgres
def test_postgres_transactional_replay(xml_feed, tmp_path):
    url = os.environ.get("FI_TEST_DATABASE_URL")
    if not url:
        pytest.skip("No disposable PostgreSQL server configured")
    engine = db.make_engine(url)
    assert engine.dialect.name == "postgresql"
    db.initialise(engine)
    origin = "synthetic://postgres/" + str(uuid4())
    payload = xml_feed([("2025-01-02", {})])
    try:
        first = ingest(engine, payload, origin, tmp_path, synthetic=True)
        second = ingest(engine, payload, origin, tmp_path, synthetic=True)
        assert second["status"] == "replayed"
        with engine.connect() as connection:
            assert connection.execute(select(func.count()).select_from(db.observations).where(
                db.observations.c.dataset_id == first["dataset_id"])).scalar_one() == 10
            # Execute every shipped query on PostgreSQL; SQLite tolerates some
            # identifiers (e.g. TRAILING) that are reserved on PostgreSQL.
            from sqlalchemy import text
            sql_path = Path(__file__).resolve().parents[1] / "sql/analysis.sql"
            sql = "\n".join(line for line in sql_path.read_text().splitlines() if not line.lstrip().startswith("--"))
            counts = [len(connection.execute(text(query), {"dataset_id": first["dataset_id"]}).fetchall())
                      for query in sql.split(";") if query.strip()]
            assert counts == [10, 10, 0, 0]
    finally:
        # Only this test's synthetic records are removed, never shared schemas/tables.
        with engine.begin() as connection:
            ids = select(db.datasets.c.dataset_id).where(db.datasets.c.source_url == origin)
            for table in (db.findings, db.observations, db.runs):
                connection.execute(table.delete().where(table.c.dataset_id.in_(ids)))
            connection.execute(db.datasets.delete().where(db.datasets.c.source_url == origin))
        engine.dispose()
