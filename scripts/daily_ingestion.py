"""Scheduled task entry point: fresh annual download, versioned ingest, release SLA."""
import json
import os
from pathlib import Path
from fi_platform.database import make_engine, initialise
from fi_platform.monitoring import run_daily


def main():
    root=Path(__file__).resolve().parents[1]
    data=root/"data/operations"
    data.mkdir(parents=True,exist_ok=True)
    engine=make_engine(os.environ.get("FI_DATABASE_URL") or "sqlite:///"+(data/"monitor.db").as_posix())
    try:
        initialise(engine)
        report=run_daily(engine,data)
        print(json.dumps(report,indent=2))
        return 0 if report["status"] == "fresh" else 1
    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
