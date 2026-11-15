"""Publication-calendar checks and freshness, separately from repeated quote values."""

from collections import defaultdict
from datetime import date, datetime, time, timedelta
import json
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo
import QuantLib as ql
from sqlalchemy import select
from fi_platform import database as db
from fi_platform.domain import TENORS
from fi_platform.history import fetch_recorded, write_json
from fi_platform.migrations import monitor_runs
from fi_platform.pipeline import ingest, utc_now

CALENDAR_VERSION = "QuantLib-" + ql.__version__ + "-US-GovernmentBond"


def publication_dates(start: date, end: date) -> set[date]:
    if start > end or start.year < 2010 or end.year > 2027:
        raise ValueError("Calendar reviewed range is 2010-2027; update review before extending")
    cal = ql.UnitedStates(ql.UnitedStates.GovernmentBond)
    result = set()
    day = start
    while day <= end:
        if cal.isBusinessDay(ql.Date(day.day, day.month, day.year)):
            result.add(day)
        day += timedelta(days=1)
    return result


def latest_due(now: datetime, cutoff_hour=18) -> date:
    if now.tzinfo is None:
        raise ValueError("Freshness clock must be timezone-aware")
    if type(cutoff_hour) is not int or not 0 <= cutoff_hour <= 23:
        raise ValueError("Cutoff hour must be an integer 0-23")
    local = now.astimezone(ZoneInfo("America/New_York"))
    end = local.date() if local.time() >= time(cutoff_hour) else local.date()-timedelta(days=1)
    return max(publication_dates(end-timedelta(days=14), end))


def evaluate_freshness(rows, now: datetime) -> dict:
    due = latest_due(now)
    by_day = defaultdict(set)
    for row in rows:
        if row["quality_status"] == "valid" and row["rate"] is not None:
            by_day[row["observed_on"]].add(row["tenor_months"])
    complete = {d for d,tenors in by_day.items() if tenors == set(TENORS.values())}
    expected = publication_dates(date(due.year,1,1),due)
    missing = expected-complete
    future = {d for d in by_day if d > now.astimezone(ZoneInfo("America/New_York")).date()}
    latest = max(complete,default=None)
    status = "fresh" if due in complete and not missing and not future else "review_required"
    return {"status":status,"expected_latest_date":str(due),"latest_complete_date":str(latest) if latest else None,
            "missing_expected_dates":[str(d) for d in sorted(missing)],"future_dates":[str(d) for d in sorted(future)],
            "calendar":CALENDAR_VERSION,"cutoff":"18:00 America/New_York; internal operational SLA, not a Treasury guarantee",
            "repeated_values_are_not_publication_lateness":True}


def run_daily(engine, artifact_root: Path, now=None, fetcher=fetch_recorded):
    now = now or utc_now()
    report = {"run_id":str(uuid4()),"checked_at":now.isoformat(),"status":"started"}
    path = artifact_root / "monitoring" / (report["run_id"]+".json")
    write_json(path,report)
    try:
        due = latest_due(now)
        payload,origin = fetcher(due.year,artifact_root)
        result = ingest(engine,payload,origin,artifact_root,expected_year=due.year)
        report["ingestion"] = result
        with engine.connect() as conn:
            rows = list(conn.execute(select(db.observations,db.series.c.tenor_months).join(
                db.series,db.observations.c.series_id==db.series.c.series_id).where(
                db.observations.c.dataset_id==result["dataset_id"])).mappings())
        report.update(evaluate_freshness(rows,now))
    except Exception as exc:
        # Never put connection strings, proxy credentials or source response text in reports.
        report.update(status="failed",error_type=type(exc).__name__)
    report["finished_at"] = utc_now().isoformat()
    write_json(path,report)
    with engine.begin() as conn:
        conn.execute(monitor_runs.insert().values(run_id=report["run_id"],checked_at=now,status=report["status"],report_json=json.dumps(report)))
    return report
