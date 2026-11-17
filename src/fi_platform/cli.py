"""CLI usable online or offline, with explicit source and synthetic labels."""

import argparse
from datetime import date
import json
import logging
import os
from pathlib import Path

import requests
from sqlalchemy import create_mock_engine
from sqlalchemy.exc import SQLAlchemyError

from fi_platform.database import initialise, make_engine, metadata
from fi_platform.coverage import audit_history
from fi_platform.domain import QualityRules
from fi_platform.history import backfill, fetch_recorded
from fi_platform.pipeline import ingest, summary
from fi_platform.reporting import export_dataset


def parser() -> argparse.ArgumentParser:
    app = argparse.ArgumentParser(description="Public Treasury data, research curves and dated fixed-income pricing")
    app.add_argument("--database-url", default=None, help="Prefer FI_DATABASE_URL env var for credentials; default SQLite demo")
    app.add_argument("--data-dir", type=Path, default=Path("data"))
    app.add_argument("--rules", type=Path, help="QualityRules JSON; built-in defaults if omitted")
    app.add_argument("--calendar", type=Path, help="JSON list of explicitly expected publication dates; no weekday/holiday guessing")
    commands = app.add_subparsers(dest="command", required=True)
    walk_forward = commands.add_parser("walk-forward", help="Phase 5 chronological statistical/ML and separated credit evaluation")
    walk_forward.add_argument("--request", type=Path, required=True)
    walk_forward.add_argument("--output", type=Path, required=True, help="New output directory")
    model_risk = commands.add_parser("model-risk", help="Phase 3 synthetic full-revaluation portfolio risk and validation")
    model_risk.add_argument("--request", type=Path, required=True)
    model_risk.add_argument("--output", type=Path, required=True, help="New output directory")
    derivatives = commands.add_parser("derivatives", help="Synthetic option, rate-option and volatility-surface research study")
    derivatives.add_argument("--request", type=Path, required=True)
    derivatives.add_argument("--output", type=Path, required=True, help="New output directory")
    short_rates = commands.add_parser("short-rates", help="Synthetic Vasicek, CIR and Hull-White research study")
    short_rates.add_argument("--request", type=Path, required=True)
    short_rates.add_argument("--output", type=Path, required=True, help="New output directory")
    commands.add_parser("init-db", help="Apply ordered schema migrations, preserving existing observations")
    commands.add_parser("migrate", help="Apply ordered forward-only schema migrations")
    pricing = commands.add_parser("price", help="Price a dated bond or fixed/floating swap from an explicit JSON request")
    pricing.add_argument("--request", type=Path, required=True)
    pricing.add_argument("--output", type=Path, required=True)
    risk = commands.add_parser("risk", help="Calculate M4 bond or portfolio interest-rate risk from JSON")
    risk.add_argument("--request", type=Path, required=True)
    risk.add_argument("--output", type=Path, required=True)
    market = commands.add_parser("market-risk", help="M5 VaR/ES, stress and rolling backtest study")
    market.add_argument("--request", type=Path, required=True)
    market.add_argument("--output", type=Path, required=True, help="New output directory")
    credit = commands.add_parser("credit", help="M10 synthetic credit scorecard, PD/LGD/EAD, expected loss and migration")
    credit.add_argument("--request", type=Path, required=True)
    credit.add_argument("--output", type=Path, required=True, help="New output directory")
    exceptions = commands.add_parser("exceptions", help="M9 market-data exception study and investigation desk")
    exceptions.add_argument("--request", type=Path, required=True)
    exceptions.add_argument("--output", type=Path, required=True)
    review = commands.add_parser("exception-review", help="Append an explicit investigation event to a local M9 ledger")
    review.add_argument("--ledger", type=Path, required=True)
    review.add_argument("--case-id", required=True)
    review.add_argument("--expected-version", type=int, required=True)
    review.add_argument("--action", choices=['start_review','comment','resolve','reopen'], required=True)
    review.add_argument("--actor", required=True)
    review.add_argument("--note", required=True)
    review.add_argument("--resolution")
    desk = commands.add_parser("exception-export", help="Verify and export a local M9 ledger as a fresh read-only desk")
    desk.add_argument("--ledger", type=Path, required=True)
    desk.add_argument("--output", type=Path, required=True)
    validation = commands.add_parser("model-validation", help="M8 development registry, technical validation and monitoring replay")
    validation.add_argument("--request", type=Path, required=True)
    validation.add_argument("--output", type=Path, required=True, help="New output directory")
    ml = commands.add_parser("machine-learning", help="M7 ML forecasts, anomalies, PCA, states and explainability")
    ml.add_argument("--request", type=Path, required=True)
    ml.add_argument("--output", type=Path, required=True, help="New output directory")
    statistics = commands.add_parser("statistics", help="M6 statistics, regression, ARIMA/GARCH and held-out forecasting")
    statistics.add_argument("--request", type=Path, required=True)
    statistics.add_argument("--output", type=Path, required=True, help="New output directory")
    fetch = commands.add_parser("fetch", help="Fetch and ingest one annual Treasury XML feed")
    fetch.add_argument("--year", type=int, required=True)
    history = commands.add_parser("backfill", help="Download a year range with resumable, checksum-verified annual cache")
    history.add_argument("--start-year", type=int, required=True)
    history.add_argument("--end-year", type=int, required=True)
    history.add_argument("--refresh", action="store_true", help="Download a fresh vintage rather than use cached bytes")
    audit = commands.add_parser("audit-history", help="Compare one selected vintage per year with a verified FRED CSV receipt")
    audit.add_argument("--history-report", type=Path, required=True)
    audit.add_argument("--reference-csv", type=Path, required=True)
    audit.add_argument("--reference-manifest", type=Path, required=True)
    audit.add_argument("--output", type=Path, default=Path("artifacts/history_audit"))
    curves = commands.add_parser("curve-report", help="Build four research curves for an explicitly selected history date")
    curves.add_argument("--history-report", type=Path, required=True)
    curves.add_argument("--date", type=date.fromisoformat, required=True)
    curves.add_argument("--output", type=Path, required=True, help="New/empty output directory")
    load = commands.add_parser("ingest", help="Ingest an existing Treasury-shaped XML file")
    load.add_argument("--file", type=Path, required=True)
    load.add_argument("--source-url", required=True, help="Original source URL, or synthetic://... for fixtures")
    load.add_argument("--year", type=int)
    load.add_argument("--synthetic", action="store_true")
    commands.add_parser("summary")
    export = commands.add_parser("export")
    export.add_argument("--dataset-id", required=True)
    export.add_argument("--output", type=Path, default=Path("artifacts/exports"))
    commands.add_parser("schema", help="Print PostgreSQL DDL without connecting to a server")
    return app


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    if args.command == "model-risk":
        from fi_platform.risk.upgrade import run_request
        try:
            result = run_request(args.request, args.output)
            print(json.dumps({'status':result['status'], 'report':str(args.output/'report.json')}))
            return 0 if result['status'] == 'completed' else 1
        except (ValueError, TypeError, OSError) as exc:
            logging.error('%s: %s', type(exc).__name__, exc)
            return 1
    if args.command == "derivatives":
        from fi_platform.pricing.options.service import run_request
        try:
            result = run_request(args.request,args.output)
            print(json.dumps({'status':result['status'],'report':str(args.output/'report.json')}))
            return 0 if result['status']=='completed' else 1
        except (ValueError,TypeError,OSError) as exc:
            logging.error('%s: %s',type(exc).__name__,exc)
            return 1
    if args.command == "short-rates":
        from fi_platform.short_rates.service import run_request
        try:
            result = run_request(args.request,args.output)
            print(json.dumps({'status':result['status'],'report':str(args.output/'report.json')}))
            return 0 if result['status']=='completed' else 1
        except (ValueError,TypeError,OSError) as exc:
            logging.error('%s: %s',type(exc).__name__,exc)
            return 1
    if args.command == "schema":
        def emit(sql, *multiparams, **params):
            print(str(sql.compile(dialect=mock.dialect)).strip() + ";\n")
        mock = create_mock_engine("postgresql+psycopg://", emit)
        metadata.create_all(mock, checkfirst=False)
        from fi_platform.migrations import versions, monitor_runs
        versions.create(mock, checkfirst=False)
        monitor_runs.create(mock, checkfirst=False)
        print("CREATE INDEX ix_observations_dataset_date ON observations (dataset_id, observed_on);")
        return 0
    engine = None
    try:
        if args.command == "credit":
            from fi_platform.credit.service import run_request
            result = run_request(args.request,args.output)
            print(json.dumps({'status':result['status'],'module':'M10','source_kind':'synthetic','split_counts':result['split_counts'],'report':str(args.output/'report.json')}))
            return 0
        if args.command == "exceptions":
            from fi_platform.exceptions.service import run_request
            result = run_request(args.request,args.output)
            print(json.dumps({'status':result['status'],'module':'M9','public_cases':result['public_case_count'],'ledger':result['ledger']}))
            return 0
        if args.command in {'exception-review','exception-export'}:
            from fi_platform.exceptions.ledger import review
            from fi_platform.exceptions.service import export_files
            if not args.ledger.is_file():
                raise ValueError('Existing ledger file required')
            engine = make_engine('sqlite:///' + args.ledger.resolve().as_posix())
            if args.command == 'exception-review':
                result = review(engine,args.case_id,args.expected_version,args.action,args.actor,args.note,args.resolution)
            else:
                snapshot = export_files(engine,args.output)
                result = {'cases':len(snapshot['cases']),'events':len(snapshot['events']),'integrity_verified':snapshot['integrity_verified']}
            print(json.dumps(result))
            return 0
        if args.command == "model-validation":
            from fi_platform.validation.service import run_request
            result = run_request(args.request,args.output)
            print(json.dumps({'status':result['status'],'module':'M8','report':str(args.output/'report.json'),'disposition':result['decision']['research_disposition']}))
            return 0 if result['status']=='completed' else 1
        if args.command == "walk-forward":
            from fi_platform.ml.walk_forward import run_request
            result = run_request(args.request,args.output)
            print(json.dumps({'status':result['status'],'module':'Phase5','report':str(args.output/'report.json')}))
            return 0 if result['status']=='completed' else 1
        if args.command == "machine-learning":
            from fi_platform.ml.service import run_request
            result = run_request(args.request,args.output)
            print(json.dumps({'status':result['status'],'module':'M7','report':str(args.output/'report.json')}))
            return 0 if result['status']=='completed' else 1
        if args.command == "statistics":
            from fi_platform.timeseries.service import run_request
            result = run_request(args.request,args.output)
            print(json.dumps({'status':result['status'],'module':'M6','report':str(args.output/'report.json')}))
            return 0 if result['status']=='completed' else 1
        if args.command == "market-risk":
            from fi_platform.market_risk.service import run_request
            result = run_request(args.request,args.output)
            print(json.dumps({'status':result['status'],'module':'M5','report':str(args.output/'report.json')}))
            return 0
        if args.command == "risk":
            from fi_platform.risk.service import run_request
            result = run_request(args.request,args.output)
            print(json.dumps(result,indent=2,default=str))
            return 0
        if args.command == "price":
            from fi_platform.pricing.service import run_request
            result = run_request(args.request,args.output)
            print(json.dumps(result,indent=2,default=str))
            return 0
        args.data_dir.mkdir(parents=True, exist_ok=True)
        url = args.database_url or os.environ.get("FI_DATABASE_URL")
        if not url:
            url = "sqlite:///" + (args.data_dir / "demo.db").resolve().as_posix()
            logging.info("Using local SQLite demo database; PostgreSQL selected via FI_DATABASE_URL")
        engine = make_engine(url)
        initialise(engine)
        if args.command == "curve-report":
            from fi_platform.curves.service import run_comparison
            result = run_comparison(engine, args.history_report, args.date, args.output)
        elif args.command == "audit-history":
            rules = QualityRules(**json.loads(args.rules.read_text(encoding="utf-8"))) if args.rules else QualityRules()
            result = audit_history(engine, args.history_report, args.reference_csv, args.reference_manifest, args.output, rules)
        elif args.command == "backfill":
            if args.calendar:
                raise ValueError("Backfill does not use one shared calendar; run the history coverage audit separately")
            rules = QualityRules(**json.loads(args.rules.read_text(encoding="utf-8"))) if args.rules else QualityRules()
            result = backfill(engine, args.data_dir, args.start_year, args.end_year, rules, args.refresh)
        elif args.command in {"fetch", "ingest"}:
            rules = QualityRules(**json.loads(args.rules.read_text(encoding="utf-8"))) if args.rules else QualityRules()
            expected_dates = None
            if args.calendar:
                calendar = json.loads(args.calendar.read_text(encoding="utf-8"))
                if not isinstance(calendar, list):
                    raise ValueError("Calendar must be a JSON list of ISO dates")
                expected_dates = {date.fromisoformat(day) for day in calendar}
            if args.command == "fetch":
                payload, origin = fetch_recorded(args.year, args.data_dir)
                synthetic = False
            else:
                payload, origin, synthetic = args.file.read_bytes(), args.source_url, args.synthetic
                if origin.startswith("synthetic:") and not synthetic:
                    raise ValueError("A synthetic source requires --synthetic")
            result = ingest(engine, payload, origin, args.data_dir, rules, args.year, synthetic, expected_dates)
        elif args.command == "summary":
            result = summary(engine)
        elif args.command == "export":
            result = export_dataset(engine, args.dataset_id, args.output)
        else:
            result = {"status": "database_initialised", "backend": engine.dialect.name}
        print(json.dumps(result, indent=2, default=str))
        return 1 if result.get("status") in {"partial_failure", "review_required"} else 0
    except (SQLAlchemyError, requests.RequestException) as exc:
        # Do not print database credentials, SQL parameters, or connection URLs.
        logging.error("%s: database/network operation failed. Check service availability and configuration.", type(exc).__name__)
        return 1
    except (ValueError, TypeError, OSError) as exc:
        logging.error("%s: %s", type(exc).__name__, exc)
        return 1
    finally:
        if engine is not None:
            engine.dispose()
