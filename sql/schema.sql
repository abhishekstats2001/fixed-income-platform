CREATE TABLE data_sources (
	source_id VARCHAR(80) NOT NULL, 
	name TEXT NOT NULL, 
	methodology_url TEXT NOT NULL, 
	PRIMARY KEY (source_id)
);

CREATE TABLE dataset_versions (
	dataset_id VARCHAR(64) NOT NULL, 
	source_id VARCHAR(80) NOT NULL, 
	raw_sha256 VARCHAR(64) NOT NULL, 
	raw_path TEXT NOT NULL, 
	source_url TEXT NOT NULL, 
	retrieved_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	parser_version VARCHAR(80) NOT NULL, 
	rules_json TEXT NOT NULL, 
	is_synthetic BOOLEAN NOT NULL, 
	expected_year INTEGER, 
	source_rows INTEGER NOT NULL, 
	PRIMARY KEY (dataset_id), 
	FOREIGN KEY(source_id) REFERENCES data_sources (source_id)
);

CREATE TABLE market_series (
	series_id VARCHAR(80) NOT NULL, 
	source_id VARCHAR(80) NOT NULL, 
	source_field VARCHAR(40) NOT NULL, 
	tenor_months INTEGER NOT NULL, 
	currency VARCHAR(3) NOT NULL, 
	quote_type VARCHAR(30) NOT NULL, 
	raw_unit VARCHAR(20) NOT NULL, 
	normalised_unit VARCHAR(20) NOT NULL, 
	PRIMARY KEY (series_id), 
	UNIQUE (source_id, source_field), 
	CHECK (tenor_months > 0), 
	FOREIGN KEY(source_id) REFERENCES data_sources (source_id)
);

CREATE TABLE observations (
	dataset_id VARCHAR(64) NOT NULL, 
	series_id VARCHAR(80) NOT NULL, 
	observed_on DATE NOT NULL, 
	rate FLOAT, 
	raw_value TEXT, 
	quality_status VARCHAR(30) NOT NULL, 
	source_row INTEGER NOT NULL, 
	PRIMARY KEY (dataset_id, series_id, observed_on), 
	CHECK (quality_status IN ('valid','missing','invalid','out_of_range','conflict')), 
	FOREIGN KEY(dataset_id) REFERENCES dataset_versions (dataset_id), 
	FOREIGN KEY(series_id) REFERENCES market_series (series_id)
);

CREATE INDEX ix_observations_series_date ON observations (series_id, observed_on);

CREATE TABLE quality_findings (
	dataset_id VARCHAR(64) NOT NULL, 
	finding_number INTEGER NOT NULL, 
	category VARCHAR(40) NOT NULL, 
	severity VARCHAR(10) NOT NULL, 
	message TEXT NOT NULL, 
	source_row INTEGER, 
	observed_on DATE, 
	tenor_months INTEGER, 
	PRIMARY KEY (dataset_id, finding_number), 
	FOREIGN KEY(dataset_id) REFERENCES dataset_versions (dataset_id)
);

CREATE TABLE ingestion_runs (
	run_id VARCHAR(36) NOT NULL, 
	dataset_id VARCHAR(64), 
	started_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	finished_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	source_url TEXT NOT NULL, 
	raw_sha256 VARCHAR(64) NOT NULL, 
	message TEXT NOT NULL, 
	PRIMARY KEY (run_id), 
	FOREIGN KEY(dataset_id) REFERENCES dataset_versions (dataset_id)
);

CREATE TABLE schema_migrations (
	version SERIAL NOT NULL, 
	applied_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (version)
);

CREATE TABLE monitor_runs (
	run_id VARCHAR(36) NOT NULL, 
	checked_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	status VARCHAR(40) NOT NULL, 
	report_json TEXT NOT NULL, 
	PRIMARY KEY (run_id)
);

CREATE INDEX ix_observations_dataset_date ON observations (dataset_id, observed_on);

-- Schema version 3: metadata only; reports and numeric arrays are hashed files.
CREATE TABLE model_runs (
    run_id VARCHAR(36) PRIMARY KEY,
    store_id VARCHAR(36) NOT NULL,
    kind VARCHAR(30) NOT NULL CHECK (kind IN ('short_rates','derivatives','portfolio_risk')),
    status VARCHAR(30) NOT NULL CHECK (status IN ('running','completed','review_required','failed','interrupted')),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    finished_at TIMESTAMP WITH TIME ZONE,
    model_version VARCHAR(20) NOT NULL,
    config_sha256 VARCHAR(64) NOT NULL,
    config_json TEXT NOT NULL,
    calibration_json TEXT NOT NULL,
    artifacts_json TEXT NOT NULL,
    error_code VARCHAR(50)
);
CREATE INDEX ix_model_runs_created ON model_runs (created_at, run_id);
