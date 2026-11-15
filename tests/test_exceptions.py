"""M9 numerical, causal, evidence and transactional acceptance tests."""
import copy
import json
import os
from dataclasses import replace
from datetime import datetime, timezone
from uuid import uuid4

import numpy as np
import pytest
from sqlalchemy import event, select, update

from fi_platform.database import make_engine
from fi_platform.exceptions.detector import Policy, Quote, breach, detect, standardized
from fi_platform.exceptions.fixtures import scenarios, synthetic_base
from fi_platform.exceptions import ledger as db
from fi_platform.exceptions.presentation import desk_html
from fi_platform.exceptions.service import export_files, load_history, run_request


def run(quotes, calendar, **kwargs):
    return detect(quotes, calendar, kwargs.pop('policy', Policy()), calendar[0], calendar[-1],
                  kwargs.pop('snapshot_id', 'synthetic-test'), is_synthetic=True,
                  checked_at=datetime(2026, 1, 1, tzinfo=timezone.utc), **kwargs)


@pytest.fixture(scope='module')
def controls():
    return scenarios()


@pytest.mark.parametrize('index', range(10))
def test_controlled_injection_detected(controls, index):
    f = controls[index]
    assert f['detected']
    target = next(c for c in f['report']['cases'] if c['case_id'] == f['matched_case_id'])
    assert target['is_synthetic'] and target['source_kind'] == 'synthetic'
    assert target['category'] == f['expected_category']
    assert target['investigation_status'] == 'open'


def test_z_and_mad_agree_with_hand_reference_and_floor():
    policy = Policy(minimum_history=3)
    z, robust, baseline = standardized(8., [1., 2., 3.], policy)
    assert z == pytest.approx(6.)
    assert robust == pytest.approx(6. / 1.4826)
    assert baseline['sample_std_bps'] == 1
    assert standardized(8., [2., 2., 2.], policy)[:2] == (6., 6.)
    assert standardized(8., [1., 2.], policy) == (None, None, None)


@pytest.mark.parametrize('bad', [{'lookback': 2}, {'minimum_history': True}, {'jump_bps': 0},
                               {'z_threshold': float('nan')}, {'min_rate': .4}])
def test_invalid_policy_rejected(bad):
    with pytest.raises(ValueError):
        Policy(**bad)


def test_strict_threshold_boundary():
    assert not breach(25., 25.) and not breach(-25., 25.)
    assert breach(-25.00001, 25.)


def test_future_mutation_cannot_change_past_and_current_not_in_baseline():
    dates, quotes = synthetic_base()
    initial = run(quotes, dates)
    changed = [replace(q, rate=q.rate + .01) if q.day >= dates[100] and q.tenor == 120 else q for q in quotes]
    result = run(changed, dates)
    assert [r for r in initial['metrics'] if r['observed_on'] < str(dates[100])] == [r for r in result['metrics'] if r['observed_on'] < str(dates[100])]
    metric = next(r for r in result['metrics'] if r['observed_on'] == str(dates[100]) and r['tenor_months'] == 120)
    history = [r['change_bps'] for r in initial['metrics'] if r['tenor_months'] == 120 and str(dates[40]) <= r['observed_on'] < str(dates[100])]
    expected = (metric['change_bps'] - np.mean(history)) / max(np.std(history, ddof=1), 1.)
    assert metric['z_score'] == pytest.approx(expected)


@pytest.mark.parametrize('conflict', [False, True])
def test_gap_or_conflict_resets_baseline(conflict):
    dates, quotes = synthetic_base()
    target = next(q for q in quotes if q.day == dates[100] and q.tenor == 120)
    if conflict:
        quotes.append(replace(target, rate=target.rate + .01, record_id='conflict'))
    else:
        quotes.remove(target)
    result = run(quotes, dates)
    next_row = next(r for r in result['metrics'] if r['observed_on'] == str(dates[101]) and r['tenor_months'] == 120)
    assert next_row['change_bps'] is None and next_row['prior_changes'] == 0
    assert next_row['z_score'] is None
    if conflict:
        case = next(c for c in result['cases'] if c['category'] == 'duplicate_observation')
        assert len(case['current_observation']['source_observations']) == 2
        assert case['current_observation']['rate_decimal'] is None


def test_equivalent_duplicate_does_not_change_metrics():
    dates, quotes = synthetic_base()
    original = run(quotes, dates)
    quotes.append(replace(quotes[1000], record_id='equivalent'))
    duplicated = run(quotes, dates)
    assert original['metrics'] == duplicated['metrics']
    assert any(c['category'] == 'duplicate_observation' and not c['details']['conflicting'] for c in duplicated['cases'])


def test_explicit_calendar_and_stale_one_per_episode():
    dates, quotes = synthetic_base(35)
    quotes = [replace(q, rate=.03 + .000001 * q.tenor) for q in quotes]
    result = run(quotes, dates)
    assert len(result['cases']) == 10
    assert all(c['category'] == 'stale_candidate' and c['observed_on'] == str(dates[9]) for c in result['cases'])
    assert all(r['prior_changes'] > 0 for r in result['metrics'] if r['observed_on'] == str(dates[5]))


def test_inverted_linear_curve_is_not_maturity_error():
    dates, quotes = synthetic_base(12)
    result = run([replace(q, rate=.04 - q.tenor*.00001) for q in quotes], dates)
    assert not any(c['category'] in ('maturity_inconsistency', 'curve_slope_change') for c in result['cases'])


@pytest.mark.parametrize('rate', [float('nan'), float('inf'), .9, -.1, 'bad'])
def test_invalid_rate_quarantined_and_json_serializable(rate):
    dates, quotes = synthetic_base(3)
    quotes[10] = replace(quotes[10], rate=rate)
    result = run(quotes, dates)
    assert any(c['category'] == 'invalid_observation' for c in result['cases'])
    json.dumps(result, allow_nan=False)


@pytest.fixture
def engine():
    engine = make_engine('sqlite://')
    db.initialize(engine)
    yield engine
    engine.dispose()


def one_case(controls, public=False):
    report = copy.deepcopy(controls[0]['report'])
    report['cases'] = [next(c for c in report['cases'] if c['case_id'] == controls[0]['matched_case_id'])]
    if public:  # Storage guard test only: never exported as real-world evidence.
        report['is_synthetic'] = False
        report['cases'][0]['is_synthetic'] = False
        report['cases'][0]['source_kind'] = 'public_history'
    return report


def test_ledger_full_lifecycle_replay_and_stale_version(engine, controls):
    report = one_case(controls); cid = report['cases'][0]['case_id']
    assert db.import_run(engine, report)['inserted'] == 1
    actions = [('start_review', None), ('comment', None), ('resolve', 'confirmed_synthetic_injection'), ('reopen', None), ('resolve', 'confirmed_synthetic_injection')]
    for version, (action, resolution) in enumerate(actions):
        db.review(engine, cid, version, action, 'test', 'Controlled fixture review', resolution)
    assert db.import_run(engine, report)['inserted'] == 0
    snapshot = db.export_ledger(engine)
    assert snapshot['cases'][0]['investigation_status'] == 'resolved'
    assert snapshot['cases'][0]['version'] == 5 and len(snapshot['events']) == 6
    with pytest.raises(ValueError, match='Stale'):
        db.review(engine, cid, 4, 'comment', 'test', 'Outdated edit')
    report['cases'][0]['threshold'] += 1
    with pytest.raises(ValueError, match='immutable'):
        db.import_run(engine, report)


@pytest.mark.parametrize('action,actor,note,resolution', [('resolve','x','x','false_positive'),
    ('reopen','x','x',None), ('start_review','','x',None), ('comment','x','',None),
    ('comment','x','x','false_positive')])
def test_illegal_review_rejected_without_change(engine, controls, action, actor, note, resolution):
    report = one_case(controls); db.import_run(engine, report)
    with pytest.raises(ValueError):
        db.review(engine, report['cases'][0]['case_id'], 0, action, actor, note, resolution)
    assert len(db.export_ledger(engine)['events']) == 1


@pytest.mark.parametrize('public', [True, False])
def test_source_specific_resolution_guard(engine, controls, public):
    report = one_case(controls, public); cid = report['cases'][0]['case_id']
    db.import_run(engine, report); db.review(engine, cid, 0, 'start_review', 'test', 'Review')
    resolution = 'confirmed_synthetic_injection' if public else 'confirmed_data_error'
    with pytest.raises(ValueError):
        db.review(engine, cid, 1, 'resolve', 'test', 'Invalid classification', resolution)


def rollback_check(engine, report):
    cid = report['cases'][0]['case_id']
    def fail(conn, cursor, statement, params, context, many):
        if statement.startswith('INSERT INTO exception_events'):
            raise RuntimeError('Injected event insert failure')
    event.listen(engine, 'before_cursor_execute', fail)
    try:
        with pytest.raises(RuntimeError, match='Injected'):
            db.review(engine, cid, 0, 'start_review', 'test', 'Rollback demonstration')
    finally:
        event.remove(engine, 'before_cursor_execute', fail)
    with engine.connect() as conn:
        case, _, events = db._verified(conn, cid)
    assert case['version'] == 0 and case['status'] == 'open' and len(events) == 1


def test_event_insert_failure_rolls_back_state(engine, controls):
    report = one_case(controls); db.import_run(engine, report)
    rollback_check(engine, report)


@pytest.mark.parametrize('part', ['evidence', 'event', 'source'])
def test_tampering_detected(engine, controls, part):
    report = one_case(controls); db.import_run(engine, report)
    with engine.begin() as conn:
        if part == 'evidence': conn.execute(update(db.cases).values(evidence_json='{}'))
        elif part == 'event': conn.execute(update(db.events).values(event_hash='0'*64))
        else: conn.execute(update(db.cases).values(is_synthetic=False))
    with pytest.raises(ValueError, match='integrity'):
        db.export_ledger(engine)


def test_changed_replay_case_set_rejected(engine, controls):
    report = one_case(controls); db.import_run(engine, report)
    report['cases'] = []
    with pytest.raises(ValueError, match='case set'):
        db.import_run(engine, report)


def test_cli_review_export_and_html_escape(tmp_path, controls):
    from fi_platform.cli import main
    path = tmp_path/'ledger.db'; engine = make_engine('sqlite:///' + path.as_posix())
    db.initialize(engine); report = one_case(controls); db.import_run(engine, report); engine.dispose()
    args = ['exception-review','--ledger',str(path),'--case-id',report['cases'][0]['case_id'],
            '--expected-version','0','--action','start_review','--actor','test','--note','</script><script>alert(1)</script>']
    assert main(args) == 0 and main(args) == 1
    out = tmp_path/'export'
    assert main(['exception-export','--ledger',str(path),'--output',str(out)]) == 0
    snapshot = json.loads((out/'ledger_snapshot.json').read_text())
    assert snapshot['cases'][0]['investigation_status'] == 'in_review'
    html = (out/'exception_desk.html').read_text(encoding='utf-8')
    assert '</script><script>alert(1)</script>' not in html and 'textContent' in html
    assert main(['exception-export','--ledger',str(path),'--output',str(out)]) == 1


def test_history_checksum_and_existing_output_fail_closed(tmp_path):
    file = tmp_path/'history.csv'; file.write_text('tampered')
    with pytest.raises(ValueError, match='checksum'):
        load_history({'history':{'csv':'history.csv','sha256':'0'*64,'calendar_dir':'calendar'}},tmp_path)
    with pytest.raises(ValueError, match='already exists'):
        run_request(tmp_path/'request.json',tmp_path)


@pytest.mark.postgres
def test_postgres_ledger_atomic_review_and_replay(controls):
    url = os.environ.get('FI_TEST_DATABASE_URL')
    if not url: pytest.skip('No disposable PostgreSQL server configured')
    engine = make_engine(url); db.initialize(engine)
    dates, quotes = synthetic_base()
    quotes[1000] = replace(quotes[1000], rate=quotes[1000].rate+.01)
    report = run(quotes, dates, snapshot_id=str(uuid4()))
    report['cases'] = report['cases'][:1]
    batch = db.import_run(engine, report)['batch_id']
    try:
        rollback_check(engine, report)
        cid = report['cases'][0]['case_id']
        db.review(engine, cid, 0, 'start_review', 'pg_fixture', 'Actual PostgreSQL transaction')
        assert db.import_run(engine, report)['inserted'] == 0
        with pytest.raises(ValueError, match='Stale'):
            db.review(engine, cid, 0, 'comment', 'pg_fixture', 'Stale edit')
        with engine.connect() as conn:
            assert db._verified(conn, cid)[0]['version'] == 1
    finally:
        with engine.begin() as conn:
            ids = select(db.cases.c.case_id).where(db.cases.c.batch_id == batch)
            conn.execute(db.events.delete().where(db.events.c.case_id.in_(ids)))
            conn.execute(db.cases.delete().where(db.cases.c.batch_id == batch))
            conn.execute(db.batches.delete().where(db.batches.c.batch_id == batch))
        engine.dispose()
