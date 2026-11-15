from datetime import datetime,timezone
import csv,hashlib,json
from pathlib import Path
import pytest
from sqlalchemy import select
from fi_platform import database as db
from fi_platform.cloud import run_cloud
from fi_platform.pipeline import ingest

NOW=datetime(2026,1,2,23,tzinfo=timezone.utc)


def fixture_fetch(xml_feed,days):
    return lambda year,root:(xml_feed([(day,{}) for day in days]),'https://example.org/public-test-fixture')


def test_cloud_preserves_identical_snapshot_across_fresh_runners(tmp_path,xml_feed):
    state=tmp_path/'state'
    fetch=fixture_fetch(xml_feed,['2026-01-02'])
    first=run_cloud(state,tmp_path/'run1',now=NOW,fetcher=fetch)
    snapshot=state/first['snapshot']
    original={p.name:p.read_bytes() for p in snapshot.iterdir()}
    second=run_cloud(state,tmp_path/'run2',now=NOW,fetcher=fetch)
    assert first['status']==second['status']=='fresh'
    assert first['snapshot']==second['snapshot']
    assert {p.name:p.read_bytes() for p in snapshot.iterdir()}==original
    assert len(list((state/'snapshots').iterdir()))==1
    assert len(list((state/'archive/monitoring').glob('*.json')))==2
    assert len(list((state/'archive/raw').glob('*.xml')))==1
    with (snapshot/'observations.csv').open() as stream:assert len(list(csv.DictReader(stream)))==10
    assert (tmp_path/'run1/monitor.db').exists() and (tmp_path/'run2/monitor.db').exists()
    assert not list(state.rglob('*.db'))
    assert json.loads((state/'latest_run.json').read_text())['run_id']==second['run_id']


def test_failed_fetch_preserves_last_success_and_hides_sensitive_error(tmp_path,xml_feed):
    state=tmp_path/'state'
    run_cloud(state,tmp_path/'good',now=NOW,fetcher=fixture_fetch(xml_feed,['2026-01-02']))
    previous=(state/'latest_success.json').read_bytes()
    def fail(*args):raise ConnectionError('password=DO_NOT_PUBLISH')
    failed=run_cloud(state,tmp_path/'failed',now=NOW,fetcher=fail)
    assert failed['status']=='failed'
    assert (state/'latest_success.json').read_bytes()==previous
    assert 'DO_NOT_PUBLISH' not in json.dumps(failed)
    assert 'failed' in (state/'README.md').read_text()


def test_review_required_data_cannot_replace_successful_snapshot(tmp_path,xml_feed):
    state=tmp_path/'state'
    run_cloud(state,tmp_path/'good',now=NOW,fetcher=fixture_fetch(xml_feed,['2026-01-02']))
    before=(state/'latest_success.json').read_bytes()
    result=run_cloud(state,tmp_path/'review',now=datetime(2026,1,5,23,tzinfo=timezone.utc),
        fetcher=fixture_fetch(xml_feed,['2026-01-05']))
    assert result['status']=='review_required' and result['missing_expected_dates']==['2026-01-02']
    assert (state/'latest_success.json').read_bytes()==before
    assert len(list((state/'snapshots').iterdir()))==1


def test_raw_archive_can_rebuild_identical_dataset(tmp_path,xml_feed):
    state=tmp_path/'state'
    r=run_cloud(state,tmp_path/'cloud',now=NOW,fetcher=fixture_fetch(xml_feed,['2026-01-02']))
    metadata=json.loads((state/r['snapshot']/'dataset.json').read_text())
    raw=(state/metadata['raw_archive']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==metadata['raw_sha256']
    engine=db.make_engine('sqlite:///'+(tmp_path/'recovered.db').as_posix())
    try:
        db.initialise(engine)
        replay=ingest(engine,raw,metadata['source_url'],tmp_path/'recovered_archive',expected_year=metadata['expected_year'])
        assert replay['dataset_id']==metadata['dataset_id']
        with engine.connect() as conn:assert len(list(conn.execute(select(db.observations))))==10
    finally:engine.dispose()


def test_corrupt_snapshot_is_not_silently_overwritten(tmp_path,xml_feed):
    state=tmp_path/'state';fetch=fixture_fetch(xml_feed,['2026-01-02'])
    first=run_cloud(state,tmp_path/'first',now=NOW,fetcher=fetch)
    target=state/first['snapshot']/'observations.csv'
    target.write_text('tampered')
    result=run_cloud(state,tmp_path/'second',now=NOW,fetcher=fetch)
    assert result['status']=='failed' and result['error_type']=='ValueError'
    assert target.read_text()=='tampered'


def test_state_and_output_cannot_overlap(tmp_path):
    with pytest.raises(ValueError,match='separate directories'):
        run_cloud(tmp_path,tmp_path/'nested')
