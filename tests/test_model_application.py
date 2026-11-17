"""Phase 4 persistence, authenticated contracts and actual engine-to-UI flows."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from filelock import FileLock
from sqlalchemy import event, inspect, select, text
from fi_platform.database import make_engine
from fi_platform.migrations import upgrade, versions, monitor_runs
from fi_platform.model_storage import model_runs
from fi_platform.application.api import create_app
from fi_platform.application.service import Platform
from fi_platform.application.model_service import ModelRuns, RunBusy, EvidenceCorrupt, RunQuota
from fi_platform.application.model_contracts import REQUEST

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope='module')
def executed(tmp_path_factory):
    state = tmp_path_factory.mktemp('model-runs')
    service = ModelRuns(ROOT, state)
    results = {}
    for request in [{'kind':'short_rates','paths':100,'steps':16},
                    {'kind':'derivatives','paths':100},
                    {'kind':'portfolio_risk','simulations':32,'history_rows':40,'lookback':20}]:
        result = service.run(request)
        assert result['status'] in ('completed','review_required'), result
        results[request['kind']] = result
    yield service, results
    service.engine.dispose()


@pytest.mark.parametrize('kind',['short_rates','derivatives','portfolio_risk'])
def test_real_engine_run_is_persisted_and_reopened(executed,kind):
    service, results = executed; result = results[kind]
    reopened = ModelRuns(ROOT, service.state)
    try:
        assert reopened.get(result['run_id']) == result
        assert result['report']['config_sha256'] == result['config_sha256']
        assert not result['live_approved']
        assert result['reference']['status'] == 'passed'
        for name, sha in result['artifacts'].items():
            downloaded = reopened.artifact(result['run_id'],name)
            assert hashlib.sha256(downloaded['text'].encode()).hexdigest() == sha
        with reopened.engine.connect() as conn:
            row = conn.execute(select(model_runs).where(model_runs.c.run_id==result['run_id'])).mappings().one()
            assert len(row['config_json']) < 4000 and len(row['calibration_json']) < 10000
            assert 'report_json' not in row
        if kind != 'derivatives':
            assert result['calibration']['timestamp'] and result['calibration']['models']['hull_white']['objective']
    finally: reopened.engine.dispose()


@pytest.mark.parametrize('payload',[
    {'kind':'unknown'}, {'kind':'short_rates','paths':True}, {'kind':'short_rates','paths':'100'},
    {'kind':'short_rates','paths':999999}, {'kind':'short_rates','steps':300},
    {'kind':'short_rates','initial_rate':float('nan')}, {'kind':'short_rates','hull_white':{'a':0.}},
    {'kind':'short_rates','output':'../../secret'}, {'kind':'short_rates','measure':'P'},
    {'kind':'derivatives','paths':101}, {'kind':'derivatives','volatility':float('inf')},
    {'kind':'derivatives','expiry':0.}, {'kind':'portfolio_risk','simulations':513},
    {'kind':'portfolio_risk','history_rows':40,'lookback':40},
    {'kind':'portfolio_risk','history_rows':180,'lookback':20,'replay_stride':5},
    {'kind':'portfolio_risk','discount_rate':-.1},
])
def test_strict_domain_and_resource_contracts(payload):
    with pytest.raises(ValueError): REQUEST.validate_python(payload)


def test_api_authentication_is_required_even_without_environment_token(tmp_path):
    p = Platform(ROOT,tmp_path)
    with TestClient(create_app(p,api_token='')) as c:
        assert c.get('/v1/model-studies').status_code==503
        assert c.post('/v1/model-runs',json={'kind':'short_rates'}).status_code==503
    with TestClient(create_app(p,api_token='isolated-model-test')) as c:
        assert c.get('/v1/model-studies').status_code==401
        headers={'Authorization':'Bearer isolated-model-test'}
        assert c.get('/v1/model-studies',headers=headers).status_code==200
        assert c.post('/v1/model-runs',headers=headers,json={'kind':'derivatives','paths':True}).status_code==422
        assert c.get('/v1/model-runs?limit=101',headers=headers).status_code==422
        assert c.get('/v1/model-runs/'+str(uuid4()),headers=headers).status_code==404
        assert c.get('/v1/model-runs/not-a-uuid',headers=headers).status_code==422
        assert c.post('/v1/model-runs',headers=headers,content='x'*1_000_001).status_code==413
        schema=c.get('/openapi.json').json()
        assert 'discriminator' in schema['paths']['/v1/model-runs']['post']['requestBody']['content']['application/json']['schema']
    p.model_runs().engine.dispose()


def test_http_retrieval_and_download_use_same_persisted_run(executed):
    service, results=executed
    p=Platform(ROOT,service.state)
    with TestClient(create_app(p,api_token='isolated-model-test')) as c:
        c.headers['Authorization']='Bearer isolated-model-test'
        for kind,result in results.items():
            assert c.get('/v1/model-runs/'+result['run_id']).json()==result
            assert c.get('/v1/model-studies/'+kind).json()['origin']=='archived_phase_baseline'
            artifact=next(n for n in result['artifacts'] if n.endswith('.csv'))
            response=c.get('/v1/model-runs/'+result['run_id']+'/artifacts/'+artifact)
            assert response.status_code==200
            assert response.json()['sha256']==result['artifacts'][artifact]
        assert len(c.get('/v1/model-runs').json()['runs'])==3
    p.model_runs().engine.dispose()


def test_failure_is_durable_and_does_not_expose_exception(tmp_path,monkeypatch,caplog):
    service=ModelRuns(ROOT,tmp_path)
    def fail(*args): raise RuntimeError('secret-password-or-filesystem-path')
    monkeypatch.setattr('fi_platform.application.model_service.run_engine',fail)
    result=service.run({'kind':'short_rates'})
    assert result['status']=='failed' and result['error_code']=='calculation_failed'
    assert 'secret-password' not in json.dumps(result)+caplog.text
    assert service.get(result['run_id'])==result and not result['artifacts']
    service.engine.dispose()


def test_lock_and_crash_recovery_do_not_claim_success(tmp_path,monkeypatch):
    service=ModelRuns(ROOT,tmp_path)
    with FileLock(str(tmp_path/'model-run.lock')):
        with pytest.raises(RunBusy):service.run({'kind':'short_rates'})
    assert service.list()['runs']==[]
    run_id=str(uuid4())
    with service.engine.begin() as conn:
        conn.execute(model_runs.insert().values(run_id=run_id,store_id=service.store_id,kind='short_rates',status='running',
            created_at=datetime.now(timezone.utc),model_version='1.0.0',config_sha256='0'*64,
            config_json='{}',calibration_json='{}',artifacts_json='{}'))
    def fail(*args): raise ValueError('injected')
    monkeypatch.setattr('fi_platform.application.model_service.run_engine',fail)
    service.run({'kind':'short_rates'})
    assert service.get(run_id)['status']=='interrupted'
    service.engine.dispose()


def test_artifact_tampering_and_unregistered_names_rejected(executed):
    service,results=executed; result=results['short_rates']
    target=service._path(result['run_id'])/'output/report.json';raw=target.read_bytes()
    try:
        target.write_bytes(raw+b' ')
        with pytest.raises(EvidenceCorrupt):service.get(result['run_id'])
    finally:target.write_bytes(raw)
    with pytest.raises(ValueError):service.artifact(result['run_id'],'../../request.json')
    with pytest.raises(ValueError):service.get('../../secret')


def test_separate_artifact_stores_cannot_recover_each_others_runs(tmp_path,monkeypatch):
    engine=make_engine('sqlite:///'+str(tmp_path/'shared.db'))
    a=ModelRuns(ROOT,tmp_path/'a',engine);b=ModelRuns(ROOT,tmp_path/'b',engine)
    run_id=str(uuid4())
    with engine.begin() as conn:
        conn.execute(model_runs.insert().values(run_id=run_id,store_id=a.store_id,kind='short_rates',status='running',
            created_at=datetime.now(timezone.utc),model_version='1.0.0',config_sha256='0'*64,
            config_json='{}',calibration_json='{}',artifacts_json='{}'))
    def fail(*args):raise RuntimeError('injected')
    monkeypatch.setattr('fi_platform.application.model_service.run_engine',fail)
    b.run({'kind':'short_rates'})
    assert a.get(run_id)['status']=='running' and len(a.list()['runs'])==1
    with pytest.raises(ValueError,match='not found'):b.get(run_id)
    engine.dispose()


def test_completed_status_transaction_failure_retains_failed_evidence(executed,tmp_path,monkeypatch):
    import shutil
    source=executed[0]._path(executed[1]['short_rates']['run_id'])/'output'
    service=ModelRuns(ROOT,tmp_path)
    def reproduce(kind,request,output):
        shutil.copytree(source,output)
        report=json.loads((output/'report.json').read_bytes())
        report['config']=json.loads(request.read_bytes())
        report['config_sha256']=hashlib.sha256(request.read_bytes()).hexdigest()
        (output/'report.json').write_text(json.dumps(report))
        return report
    monkeypatch.setattr('fi_platform.application.model_service.run_engine',reproduce)
    triggered=[]
    def fail(conn,cursor,statement,parameters,context,executemany):
        if statement.startswith('UPDATE model_runs') and 'calibration_json' in statement and not triggered:
            triggered.append(True);raise RuntimeError('commit-stage failure')
    event.listen(service.engine,'before_cursor_execute',fail)
    try:result=service.run({'kind':'short_rates'})
    finally:event.remove(service.engine,'before_cursor_execute',fail)
    assert triggered and result['status']=='failed' and result['artifacts']=={}
    service.engine.dispose()


def test_run_quota_rejects_before_engine_execution(tmp_path,monkeypatch):
    service=ModelRuns(ROOT,tmp_path)
    with service.engine.begin() as conn:
        conn.execute(model_runs.insert(),[dict(run_id=str(uuid4()),store_id=service.store_id,kind='short_rates',status='failed',
            created_at=datetime.now(timezone.utc),model_version='1.0.0',config_sha256='0'*64,
            config_json='{}',calibration_json='{}',artifacts_json='{}') for _ in range(500)])
    with pytest.raises(RunQuota):service.run({'kind':'short_rates'})
    assert not list(service.folder.iterdir())
    service.engine.dispose()


def test_platform_services_are_per_instance_and_release_database_handles(tmp_path):
    a=Platform(ROOT,tmp_path/'a');b=Platform(ROOT,tmp_path/'b')
    first=a.model_runs();second=b.model_runs()
    assert a.model_runs() is first and b.model_runs() is second
    with TestClient(create_app(a,api_token='isolated-model-test')) as client:
        client.get('/v1/model-runs',headers={'Authorization':'Bearer isolated-model-test'})
    b.close_model_runs()
    # Windows cannot rename an open SQLite database: this is a resource-lifecycle regression check.
    for directory in (a.state,b.state):
        db=directory/'model_runs.db';db.rename(directory/'closed.db')


def migration_roundtrip(engine):
    upgrade(engine,2)
    run_id=str(uuid4())
    with engine.begin() as conn:
        conn.execute(monitor_runs.insert().values(run_id=run_id,checked_at=datetime.now(timezone.utc),status='preserve',report_json='{}'))
    def fail(conn,cursor,statement,parameters,context,executemany):
        if 'CREATE INDEX ix_model_runs_created' in statement:raise RuntimeError('injected migration failure')
    event.listen(engine,'before_cursor_execute',fail)
    try:
        with pytest.raises(RuntimeError,match='injected'):upgrade(engine)
    finally:event.remove(engine,'before_cursor_execute',fail)
    assert not inspect(engine).has_table('model_runs')
    with engine.connect() as conn:
        assert list(conn.execute(select(versions.c.version).order_by(versions.c.version)).scalars())==[1,2]
        assert conn.execute(select(monitor_runs.c.status).where(monitor_runs.c.run_id==run_id)).scalar_one()=='preserve'
    upgrade(engine);upgrade(engine)
    with engine.connect() as conn:
        assert list(conn.execute(select(versions.c.version).order_by(versions.c.version)).scalars())==[1,2,3]
    with pytest.raises(ValueError,match='Downgrades'):upgrade(engine,2)


def test_sqlite_upgrade_transaction_and_rollback(tmp_path):
    engine=make_engine('sqlite:///'+str(tmp_path/'schema.db'))
    try:migration_roundtrip(engine)
    finally:engine.dispose()


@pytest.mark.postgres
def test_postgres_upgrade_rollback_and_model_persistence(tmp_path,monkeypatch):
    url=os.environ.get('FI_TEST_DATABASE_URL')
    if not url:pytest.skip('No disposable PostgreSQL configured')
    admin=make_engine(url);schema='phase4_test_'+uuid4().hex
    with admin.begin() as conn:conn.execute(text('CREATE SCHEMA '+schema))
    engine=make_engine(url)
    @event.listens_for(engine,'connect')
    def set_schema(conn,record):
        with conn.cursor() as cursor:cursor.execute('SET search_path TO '+schema)
        conn.commit()
    try:
        migration_roundtrip(engine)
        service=ModelRuns(ROOT,tmp_path,engine)
        result=service.run({'kind':'short_rates','paths':100,'steps':16})
        assert result['status'] in ('completed','review_required')
        assert ModelRuns(ROOT,tmp_path,engine).get(result['run_id'])==result
        with pytest.raises(RuntimeError):
            with engine.begin() as conn:
                conn.execute(model_runs.update().where(model_runs.c.run_id==result['run_id']).values(status='failed'))
                raise RuntimeError('transaction failure')
        assert service.get(result['run_id'])['status']==result['status']
    finally:
        engine.dispose()
        # Drop only the UUID-named schema created by this test, never shared records.
        with admin.begin() as conn:conn.execute(text('DROP SCHEMA '+schema+' CASCADE'))
        admin.dispose()
