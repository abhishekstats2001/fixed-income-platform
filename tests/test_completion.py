from datetime import date,datetime,timezone
import json
import pytest
from sqlalchemy import select,inspect,event,text
from fi_platform import database as db
from fi_platform.migrations import upgrade,versions,monitor_runs
from fi_platform.monitoring import publication_dates,latest_due,evaluate_freshness,run_daily
from fi_platform.domain import TENORS
from fi_platform.pipeline import ingest,summary
from fi_platform.curves.bonds import quote_price,regular_coupon_dates
from fi_platform.curves.policy import assess,select_method


def test_upgrade_preserves_legacy_observations(tmp_path,xml_feed):
    engine=db.make_engine('sqlite:///'+str(tmp_path/'legacy.db'))
    db.metadata.create_all(engine)  # Old, genuinely unversioned baseline.
    run=ingest(engine,xml_feed([('2025-01-02',{})]),'synthetic://legacy',tmp_path,synthetic=True)
    before=summary(engine)['counts']
    upgrade(engine)
    upgrade(engine)
    assert summary(engine)['counts']==before
    with engine.connect() as conn:
        assert list(conn.execute(select(versions.c.version).order_by(versions.c.version)).scalars())==[1,2,3]
    assert 'ix_observations_dataset_date' in {i['name'] for i in inspect(engine).get_indexes('observations')}


def test_migration_failure_rolls_back(tmp_path):
    engine=db.make_engine('sqlite:///'+str(tmp_path/'rollback.db'))
    upgrade(engine,1)
    def fail(conn,cursor,statement,parameters,context,executemany):
        if 'CREATE TABLE monitor_runs' in statement:raise RuntimeError('injected')
    event.listen(engine,'before_cursor_execute',fail)
    try:
        with pytest.raises(RuntimeError,match='injected'):upgrade(engine)
    finally:event.remove(engine,'before_cursor_execute',fail)
    with engine.connect() as conn:
        assert list(conn.execute(select(versions.c.version)).scalars())==[1]
    assert not inspect(engine).has_table('monitor_runs')
    upgrade(engine)


def test_future_schema_rejected(engine):
    with engine.begin() as conn:
        conn.execute(versions.insert().values(version=99,applied_at=datetime.now(timezone.utc)))
    with pytest.raises(ValueError,match='schema version'):upgrade(engine)


def test_partial_legacy_rejected(tmp_path):
    engine=db.make_engine('sqlite:///'+str(tmp_path/'partial.db'))
    db.sources.create(engine)
    with pytest.raises(ValueError,match='Partial legacy'):upgrade(engine)


@pytest.mark.parametrize('clock,expected',[
    ('2026-11-13T22:59:00+00:00','2026-11-12'),
    ('2026-11-13T23:00:00+00:00','2026-11-13'),
    ('2026-07-02T22:00:00+00:00','2026-07-02'),
    ('2026-07-03T23:00:00+00:00','2026-07-02'),
    ('2026-11-15T10:00:00+00:00','2026-11-13'),
    ('2026-01-01T23:00:00+00:00','2025-12-31')])
def test_release_deadline_dst_holidays_and_year_boundary(clock,expected):
    assert latest_due(datetime.fromisoformat(clock))==date.fromisoformat(expected)


def test_naive_clock_rejected():
    with pytest.raises(ValueError,match='timezone'):latest_due(datetime(2026,11,15))


def test_calendar_exceptional_closures_and_good_friday():
    assert date(2012,10,30) not in publication_dates(date(2012,10,29),date(2012,10,31))
    assert date(2018,12,5) not in publication_dates(date(2018,12,4),date(2018,12,6))
    assert not publication_dates(date(2025,4,18),date(2025,4,18))
    assert publication_dates(date(2026,4,3),date(2026,4,3))=={date(2026,4,3)}


def rows_for(days):
    return [dict(observed_on=d,tenor_months=t,rate=.04,quality_status='valid') for d in days for t in TENORS.values()]


def test_repeated_values_fresh_but_missing_tenor_not_fresh():
    now=datetime(2026,1,5,23,tzinfo=timezone.utc)
    rows=rows_for([date(2026,1,2),date(2026,1,5)])
    assert evaluate_freshness(rows,now)['status']=='fresh'
    result=evaluate_freshness(rows[:-1],now)
    assert result['status']=='review_required' and result['missing_expected_dates']==['2026-01-05']


def test_missing_interior_day_detected_even_when_latest_present():
    now=datetime(2026,1,5,23,tzinfo=timezone.utc)
    result=evaluate_freshness(rows_for([date(2026,1,5)]),now)
    assert result['latest_complete_date']=='2026-01-05'
    assert result['missing_expected_dates']==['2026-01-02']


def test_daily_fetch_failure_is_persisted(engine,tmp_path):
    def fail(*args):raise ConnectionError('sensitive URL must not be logged')
    result=run_daily(engine,tmp_path,datetime(2026,1,2,23,tzinfo=timezone.utc),fail)
    assert result['status']=='failed'
    assert 'sensitive' not in json.dumps(result)
    with engine.connect() as conn:assert conn.execute(select(monitor_runs.c.status)).scalar_one()=='failed'


def test_daily_ingest_replay_and_freshness(engine,tmp_path,xml_feed):
    def fetch(*args):return xml_feed([('2026-01-02',{})]),'https://example.org/test-fixture'
    now=datetime(2026,1,2,23,tzinfo=timezone.utc)
    first=run_daily(engine,tmp_path,now,fetch)
    second=run_daily(engine,tmp_path,now,fetch)
    assert first['status']==second['status']=='fresh'
    assert second['ingestion']['status']=='replayed'


def test_actual_auction_price_and_ql_convention_are_distinct():
    args=(date(2025,11,30),date(2027,11,30),date(2025,12,1),.03375,.03489)
    auction=quote_price(*args)
    compound=quote_price(*args,first_period='compound')
    assert auction['clean']==pytest.approx(99.781736,abs=.0000005)
    assert auction['accrued']*10==pytest.approx(.09272,abs=.000005)
    assert compound['clean']-auction['clean']>0.00008


def test_treasury_published_regular_coupon_example():
    result=quote_price(date(1990,5,15),date(2020,5,15),date(1990,5,15),.0875,.0884)
    assert result['clean']==pytest.approx(99.057893,abs=.0000005)
    assert result['accrued']==0


def test_coupon_schedule_leap_year_and_stub_rejection():
    assert regular_coupon_dates(date(2023,8,31),date(2024,8,31))==[date(2023,8,31),date(2024,2,29),date(2024,8,31)]
    with pytest.raises(ValueError,match='Odd'):regular_coupon_dates(date(2023,8,30),date(2024,8,31))


def test_policy_rejects_weak_fit_and_invalid_holdout():
    d=dict(all_sampled_discounts_positive=True,max_abs_error_bps=1,minimum_sampled_forward_cc=.01,maximum_adjacent_forward_change_bps=1)
    assert assess(d,2)['status']=='research_eligible'
    assert assess(d,float('nan'))['status']=='review_required'
    assert assess(dict(d,weak_identification_warning=True),2)['status']=='review_required'
    assert assess(d,2,{'quote_zero_change_bps':11,'settings_zero_change_bps':0})['status']=='review_required'
    assert select_method({m:dict(status='review_required') for m in ('ns','nss','linear','cubic')}) is None
