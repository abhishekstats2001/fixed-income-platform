"""Schema-v3 metadata only. Numeric reports and paths remain hashed artifacts."""
from sqlalchemy import CheckConstraint, Column, DateTime, Index, MetaData, String, Table, Text

model_runs = Table('model_runs', MetaData(),
    Column('run_id', String(36), primary_key=True),
    Column('store_id', String(36), nullable=False),
    Column('kind', String(30), nullable=False),
    Column('status', String(30), nullable=False),
    Column('created_at', DateTime(timezone=True), nullable=False),
    Column('finished_at', DateTime(timezone=True)),
    Column('model_version', String(20), nullable=False),
    Column('config_sha256', String(64), nullable=False),
    Column('config_json', Text, nullable=False),
    Column('calibration_json', Text, nullable=False),
    Column('artifacts_json', Text, nullable=False),
    Column('error_code', String(50)),
    CheckConstraint("kind IN ('short_rates','derivatives','portfolio_risk')"),
    CheckConstraint("status IN ('running','completed','review_required','failed','interrupted')"))
Index('ix_model_runs_created', model_runs.c.created_at, model_runs.c.run_id)
