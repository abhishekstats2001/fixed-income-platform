"""SQLAlchemy schema for PostgreSQL and a portable SQLite demonstration."""

from sqlalchemy import (
    Boolean, CheckConstraint, Column, Date, DateTime, Float, ForeignKey,
    Index, Integer, MetaData, String, Table, Text, UniqueConstraint,
    create_engine, event,
)
from sqlalchemy.engine import Engine

metadata = MetaData()
sources = Table("data_sources", metadata,
    Column("source_id", String(80), primary_key=True),
    Column("name", Text, nullable=False), Column("methodology_url", Text, nullable=False))
datasets = Table("dataset_versions", metadata,
    Column("dataset_id", String(64), primary_key=True),
    Column("source_id", ForeignKey("data_sources.source_id"), nullable=False),
    Column("raw_sha256", String(64), nullable=False),
    Column("raw_path", Text, nullable=False), Column("source_url", Text, nullable=False),
    Column("retrieved_at", DateTime(timezone=True), nullable=False),
    Column("parser_version", String(80), nullable=False), Column("rules_json", Text, nullable=False),
    Column("is_synthetic", Boolean, nullable=False), Column("expected_year", Integer),
    Column("source_rows", Integer, nullable=False))
series = Table("market_series", metadata,
    Column("series_id", String(80), primary_key=True),
    Column("source_id", ForeignKey("data_sources.source_id"), nullable=False),
    Column("source_field", String(40), nullable=False), Column("tenor_months", Integer, nullable=False),
    Column("currency", String(3), nullable=False), Column("quote_type", String(30), nullable=False),
    Column("raw_unit", String(20), nullable=False), Column("normalised_unit", String(20), nullable=False),
    UniqueConstraint("source_id", "source_field"), CheckConstraint("tenor_months > 0"))
observations = Table("observations", metadata,
    Column("dataset_id", ForeignKey("dataset_versions.dataset_id"), primary_key=True),
    Column("series_id", ForeignKey("market_series.series_id"), primary_key=True),
    Column("observed_on", Date, primary_key=True), Column("rate", Float),
    Column("raw_value", Text), Column("quality_status", String(30), nullable=False),
    Column("source_row", Integer, nullable=False),
    CheckConstraint("quality_status IN ('valid','missing','invalid','out_of_range','conflict')"))
Index("ix_observations_series_date", observations.c.series_id, observations.c.observed_on)
findings = Table("quality_findings", metadata,
    Column("dataset_id", ForeignKey("dataset_versions.dataset_id"), primary_key=True),
    Column("finding_number", Integer, primary_key=True), Column("category", String(40), nullable=False),
    Column("severity", String(10), nullable=False), Column("message", Text, nullable=False),
    Column("source_row", Integer), Column("observed_on", Date), Column("tenor_months", Integer))
runs = Table("ingestion_runs", metadata,
    Column("run_id", String(36), primary_key=True),
    Column("dataset_id", ForeignKey("dataset_versions.dataset_id")),
    Column("started_at", DateTime(timezone=True), nullable=False),
    Column("finished_at", DateTime(timezone=True), nullable=False),
    Column("status", String(30), nullable=False), Column("source_url", Text, nullable=False),
    Column("raw_sha256", String(64), nullable=False), Column("message", Text, nullable=False))


def make_engine(url: str) -> Engine:
    engine = create_engine(url, future=True)
    if engine.dialect.name == "sqlite":
        @event.listens_for(engine, "connect")
        def enable_fk(dbapi_connection, connection_record):
            dbapi_connection.execute("PRAGMA foreign_keys=ON")
    elif engine.dialect.name != "postgresql":
        engine.dispose()
        raise ValueError("Only PostgreSQL and SQLite are supported")
    return engine


def initialise(engine: Engine) -> None:
    from fi_platform.migrations import upgrade
    upgrade(engine)
