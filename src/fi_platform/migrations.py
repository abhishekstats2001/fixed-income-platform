"""Ordered, forward-only schema upgrades; explicit adoption of the legacy schema."""

from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, MetaData, String, Table, Text, Index, inspect, select, text
from fi_platform import database as db

LATEST = 3
versions = Table("schema_migrations", MetaData(),
    Column("version", Integer, primary_key=True),
    Column("applied_at", DateTime(timezone=True), nullable=False))
monitor_runs = Table("monitor_runs", MetaData(),
    Column("run_id", String(36), primary_key=True),
    Column("checked_at", DateTime(timezone=True), nullable=False),
    Column("status", String(40), nullable=False),
    Column("report_json", Text, nullable=False))


def upgrade(engine, target=LATEST):
    if target not in (1, 2, 3):
        raise ValueError("Unsupported target schema version")
    with engine.begin() as conn:
        if engine.dialect.name == "postgresql":
            conn.execute(text("SELECT pg_advisory_xact_lock(71420261115)"))
        else:
            conn.exec_driver_sql("BEGIN IMMEDIATE")
        versions.create(conn, checkfirst=True)
        applied = list(conn.execute(select(versions.c.version).order_by(versions.c.version)).scalars())
        if applied != list(range(1, len(applied) + 1)) or (applied and applied[-1] > LATEST):
            raise ValueError("Unknown or non-contiguous schema version; upgrade this application first")
        current = applied[-1] if applied else 0
        if target < current:
            raise ValueError("Downgrades are not supported")
        if current < 1:
            # Refuse silent adoption of partial/incompatible pre-versioning schemas.
            inspector = inspect(conn)
            existing = set(inspector.get_table_names()) & set(db.metadata.tables)
            if existing and existing != set(db.metadata.tables):
                raise ValueError("Partial legacy schema cannot be adopted")
            for name in existing:
                if {c['name'] for c in inspector.get_columns(name)} != set(db.metadata.tables[name].c.keys()):
                    raise ValueError("Legacy schema columns do not match baseline")
            db.metadata.create_all(conn)
            conn.execute(versions.insert().values(version=1, applied_at=datetime.now(timezone.utc)))
        if current < 2 and target >= 2:
            monitor_runs.create(conn, checkfirst=True)
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_observations_dataset_date ON observations (dataset_id, observed_on)"))
            conn.execute(versions.insert().values(version=2, applied_at=datetime.now(timezone.utc)))
        if current < 3 and target >= 3:
            from fi_platform.model_storage import model_runs
            # An unversioned collision is not silently adopted as a valid v3 table.
            if inspect(conn).has_table('model_runs'):
                raise ValueError('Unversioned model_runs table; reconcile before upgrade')
            model_runs.create(conn)
            conn.execute(versions.insert().values(version=3, applied_at=datetime.now(timezone.utc)))
    return {"schema_version": target, "backend": engine.dialect.name}
