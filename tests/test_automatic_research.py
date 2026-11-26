"""Information boundaries, publication safety and final forecasting adapters."""
from datetime import date,datetime,timedelta,timezone
from pathlib import Path
import json
import numpy as np
import pytest
from threadpoolctl import threadpool_limits
from fi_platform import automatic_research as auto
from fi_platform.timeseries.data import ForecastData,make_features
from fi_platform.market_risk.history import HistoryPanel


def fixture_data(n=420):
    rng=np.random.default_rng(141);y=rng.normal(0,3,n);x=rng.normal(size=(n,6))
    dates=tuple(date(2020,1,2)+timedelta(days=i) for i in range(n))
    return ForecastData(dates,tuple(d-timedelta(days=1) for d in dates),x,y,400+np.cumsum(y),np.arange(n),feature_contract='bp-8dp-v2')


@pytest.mark.parametrize('category',['mean','direction','variance'])
@pytest.mark.parametrize('name',list(auto.SPECS))
def test_all_ml_final_adapters_and_numeric_exports(category,name):
    d=fixture_data()
    with threadpool_limits(limits=1):r=auto.final_forecast(name,category,d,d.features[-1:])
    assert r['reference']['passed'] and np.isfinite(r['forecast'])
    assert r['parameter_training_end']==str(d.dates[-1])
    json.dumps(r,allow_nan=False)


@pytest.mark.parametrize('category,name',[('mean','zero_change'),('mean','training_mean'),('mean','last_change'),
 ('direction','training_up_rate'),('variance','rolling60'),('variance','rolling20'),('variance','constant_variance'),('variance','EWMA094'),
 ('mean','linear_regression'),('direction','logistic_regression'),('direction','linear_sigmoid'),('direction','logistic_regression_sigmoid'),
 ('mean','AR1'),('mean','ARIMA111'),('variance','GARCH11_normal')])
def test_statistics_final_forecast_uses_only_mature_history(category,name):
    d=fixture_data()
    with threadpool_limits(limits=1):r=auto.final_forecast(name,category,d,d.features[-1:])
    assert r['reference']['passed']
    if name.endswith('_sigmoid'):
        assert r['parameter_training_end']<r['calibration_end']==str(d.dates[-1])
    else:assert r['parameter_training_end']==str(d.dates[-1])


def test_unknown_target_features_match_existing_causal_contract():
    rng=np.random.default_rng(7);levels=.04+np.cumsum(rng.normal(0,.0001,(70,10)),axis=0)
    days=tuple(date(2020,1,1)+timedelta(days=i) for i in range(70));keys=np.array(auto.TENORS)/12
    p=HistoryPanel(days,keys,levels,{})
    before=HistoryPanel(days[:-1],keys,levels[:-1],{})
    d=make_features(p,days[25],days[-1],'bp-8dp-v2')
    np.testing.assert_array_equal(auto.next_features(before),d.features[-1:])
    changed=levels.copy();changed[-1]+=10
    np.testing.assert_array_equal(auto.next_features(before),make_features(HistoryPanel(days,keys,changed,{}),days[25],days[-1],'bp-8dp-v2').features[-1:])


def test_dynamic_folds_validation_precedes_holdout():
    d=fixture_data(1600);r=auto.request_for(d)
    from fi_platform.timeseries.walk_forward import build_folds
    folds=build_folds(d.origin_dates,d.dates,r['blocks'],**r['windows'])
    assert len(folds)==4 and folds[-1].stage=='test'
    for f in folds:assert d.dates[f.train[-1]]<=d.origin_dates[f.calibration[0]]<d.dates[f.calibration[-1]]<=d.origin_dates[f.evaluation[0]]


def test_stale_or_failed_ingestion_cannot_reuse_old_success(tmp_path):
    state=tmp_path/'state';state.mkdir()
    auto.atomic(state/'latest_success.json',{'status':'fresh','run_id':'old'})
    auto.atomic(state/'latest_run.json',{'status':'failed','run_id':'new'})
    with pytest.raises(ValueError,match='Latest ingestion'):auto.load_panel(tmp_path,state,tmp_path/'out',datetime.now(timezone.utc))


def test_path_escape_rejected(tmp_path):
    with pytest.raises(ValueError):auto.contained(tmp_path,'../outside')


def test_synthetic_input_rejected():
    raw=b'observed_on,tenor_months,rate,is_synthetic,quote_type,unit,quality_status,dataset_id\n2025-01-02,120,.04,True,par_yield,decimal,valid,x\n'
    with pytest.raises(ValueError,match='real public'):auto.observations(raw)


def install_stub(monkeypatch,*,passed=True):
    rng=np.random.default_rng(3);days=tuple(date(2011,1,3)+timedelta(days=i) for i in range(1600))
    panel=HistoryPanel(days,np.array(auto.TENORS)/12,.04+np.cumsum(rng.normal(0,.0001,(1600,10)),axis=0),{})
    def load(root,state,out,now):
        (out/'selected_observations.csv').write_text('public-fixture',encoding='utf-8')
        return panel,{'snapshot_sha256':'fixture','ingestion_run_url':'https://example.test/'+out.name}
    monkeypatch.setattr(auto,'load_panel',load)
    def study(data,request):
        import pandas as pd
        return {'status':'completed','selection':{cat:{'selected_model':name} for cat,name in auto.BASELINES.items()},
         'heldout_findings':[{'status':'evaluated','selected_loss':1 if passed else 2,'baseline_loss':1}],
         'folds':[],'scores':[],'references':[],'selected_reference_checks':[],'failures':[]},pd.DataFrame([{'forecast':0}])
    monkeypatch.setattr(auto,'run_study',study)
    monkeypatch.setattr(auto,'final_forecast',lambda name,cat,data,x:{'model':name,'forecast':0})


def test_duplicate_skip_and_failed_gate_keeps_last_good(tmp_path,monkeypatch):
    root=tmp_path/'root';root.mkdir();state=tmp_path/'state';state.mkdir();install_stub(monkeypatch)
    r=auto.run(root,state,tmp_path/'first',code_revision='a')
    assert r['status']=='completed'
    previous=(state/'research/latest_success.json').read_bytes()
    monkeypatch.setattr(auto,'run_study',lambda *a,**k:pytest.fail('Unchanged input must not retrain'))
    assert auto.run(root,state,tmp_path/'second',code_revision='a')['status']=='skipped_unchanged'
    assert (state/'research/latest_success.json').read_bytes()==previous
    install_stub(monkeypatch,passed=False)
    assert auto.run(root,state,tmp_path/'third',code_revision='b')['status']=='review_required'
    assert (state/'research/latest_success.json').read_bytes()==previous
    monkeypatch.setattr(auto,'load_panel',lambda *args:(_ for _ in ()).throw(ValueError('untrusted detail')))
    failed=auto.run(root,state,tmp_path/'fourth',code_revision='c')
    assert failed['status']=='failed' and 'untrusted detail' not in json.dumps(failed)
    assert (state/'research/latest_success.json').read_bytes()==previous


def test_api_routes_require_configured_auth(tmp_path):
    from fi_platform.application.api import create_app
    from fi_platform.application.service import Platform
    from fastapi.testclient import TestClient
    platform=Platform(state=tmp_path)
    with TestClient(create_app(platform,api_token='test-only')) as client:
        assert client.get('/v1/automatic-research').status_code==401
        assert client.post('/v1/automatic-research/refresh').status_code==401
        assert client.get('/v1/automatic-research',headers={'Authorization':'Bearer test-only'}).json()['result']['status']=='not_synced'
    with TestClient(create_app(platform,api_token='')) as client:
        assert client.get('/v1/automatic-research').status_code==503

def test_cloud_sync_verifies_bytes_and_retains_cache_on_tampering(tmp_path,monkeypatch):
    import subprocess
    from fi_platform.application import automatic_research as cloud
    def git(folder,*args):return subprocess.check_output(['git','-C',str(folder),*args],stderr=subprocess.DEVNULL,text=True).strip()
    state=tmp_path/'state';state.mkdir();root=tmp_path/'root';root.mkdir();install_stub(monkeypatch)
    auto.run(root,state,tmp_path/'study',code_revision='a')
    git(state,'init','-b','operations-data');git(state,'config','user.name','Audit Fixture');git(state,'config','user.email','fixture@example.test')
    git(state,'add','.');git(state,'commit','-m','synthetic test research')
    git(root,'init');git(root,'remote','add','origin',str(state));monkeypatch.setattr(cloud,'ORIGINS',{str(state)})
    app_state=tmp_path/'app';result=cloud.sync(root,app_state)
    assert result['artifacts_verified']
    old=(app_state/'automatic-research/view.json').read_bytes()
    pointer=auto.read(state/'research/latest_success.json');report=state/'research/runs'/pointer['run_id']/'report.json'
    report.write_text('{}',encoding='utf-8');git(state,'add','.');git(state,'commit','-m','tampered fixture')
    with pytest.raises(ValueError,match='cache retained'):cloud.sync(root,app_state)
    assert (app_state/'automatic-research/view.json').read_bytes()==old
    assert cloud.view(app_state)['last_refresh']['status']=='failed'


def test_cloud_sync_rejects_unregistered_origin_without_network(tmp_path):
    from fi_platform.application import automatic_research as cloud
    with pytest.raises(ValueError):cloud.sync(tmp_path,tmp_path/'state')
    assert cloud.view(tmp_path/'state')['status']=='not_synced'

@pytest.fixture
def public_state(tmp_path):
    import pandas as pd
    root=Path(__file__).resolve().parents[1];state=tmp_path/'state';state.mkdir()
    frame=pd.read_csv(root/auto.HISTORY);frame=frame[frame.observed_on.str.startswith('2025-')].copy();frame['is_synthetic']=False
    identity=frame.dataset_id.iloc[0];folder=state/'snapshots'/identity;folder.mkdir(parents=True)
    raw=(root/'data/history/raw/fbf12e16acfdab17077d827bf9efd8e426861e9e6da60570eb67456b4a1299f7.xml').read_bytes()
    (state/'archive/raw').mkdir(parents=True);(state/'archive/raw/fixture.xml').write_bytes(raw)
    frame.to_csv(folder/'observations.csv',index=False,lineterminator='\n');(folder/'findings.csv').write_text('fixture\n',encoding='utf-8')
    auto.atomic(folder/'dataset.json',{'dataset_id':identity,'is_synthetic':False,'expected_year':2025,'raw_archive':'archive/raw/fixture.xml',
         'raw_sha256':auto.sha(raw),'source_url':'https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value=2025'})
    pointer={'run_id':'fixture','status':'fresh','expected_latest_date':'2025-12-31','latest_complete_date':'2025-12-31',
             'snapshot':'snapshots/'+identity,'ingestion':{'dataset_id':identity},'workflow_run_url':'https://example.test/synthetic-test-receipt'}
    def save():
        pointer['snapshot_sha256']={p.name:auto.sha(p.read_bytes()) for p in folder.iterdir()}
        auto.atomic(state/'latest_run.json',pointer);auto.atomic(state/'latest_success.json',pointer)
    save();return root,state,folder,save


def test_verified_real_history_and_snapshot_schema(public_state,tmp_path):
    root,state,folder,save=public_state
    panel,provenance=auto.load_panel(root,state,tmp_path/'output',datetime(2026,1,1,12,tzinfo=timezone.utc))
    assert str(panel.dates[-1])=='2025-12-31' and np.isfinite(panel.levels).all()
    assert provenance['history_sha256']==auto.HISTORY_SHA


@pytest.mark.parametrize('damage',['checksum','synthetic','missing_date','duplicate','bad_origin','raw_checksum'])
def test_input_integrity_and_no_gap_fill(public_state,tmp_path,damage):
    import pandas as pd
    root,state,folder,save=public_state
    if damage=='bad_origin':
        m=auto.read(folder/'dataset.json');m['source_url']='https://example.test/private';auto.atomic(folder/'dataset.json',m)
    elif damage=='raw_checksum':(state/'archive/raw/fixture.xml').write_bytes(b'corrupted')
    else:
        p=folder/'observations.csv';frame=pd.read_csv(p)
        if damage=='synthetic':frame['is_synthetic']=True
        elif damage=='missing_date':frame=frame[frame.observed_on!=frame.observed_on.iloc[10]]
        elif damage=='duplicate':frame=pd.concat([frame,frame.iloc[:1]])
        else:frame.iloc[0,frame.columns.get_loc('rate')]=.15
        frame.to_csv(p,index=False,lineterminator='\n')
    if damage!='checksum':save()
    with pytest.raises(ValueError):auto.load_panel(root,state,tmp_path/'output',datetime(2026,1,1,12,tzinfo=timezone.utc))


def test_automatic_dashboard_renders_cached_forecasts(tmp_path,monkeypatch):
    from streamlit.testing.v1 import AppTest
    root=Path(__file__).resolve().parents[1];state=tmp_path/'app'
    report={'as_of':'2025-12-31','final_forecasts':{c:{'model':n,'forecast':.5 if c=='direction' else 1.,'forecast_origin':'2025-12-31'} for c,n in auto.BASELINES.items()},
            'forecast_horizon':'Next observed publication','gate':{'numerical_references':True},'scores':[],'provenance':{},'failures':[],'limitations':['Synthetic test receipt']}
    auto.atomic(state/'automatic-research/view.json',{'status':'available','report':report,'latest_attempt':{'status':'skipped_unchanged'},'last_success':{'run_id':'a'*64}})
    monkeypatch.setenv('FI_PROJECT_ROOT',str(root));monkeypatch.setenv('FI_APP_STATE',str(state));monkeypatch.delenv('FI_API_URL',raising=False)
    app=AppTest.from_file(str(root/'dashboard.py'),default_timeout=90).run()
    app.sidebar.radio[0].set_value('Walk-forward research').run()
    assert not app.exception and not app.error
    assert any(b.label=='Refresh automatic research from GitHub' for b in app.button)
    assert any('Latest automatic Treasury research' in h.value for h in app.subheader)
