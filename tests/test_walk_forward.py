"""Information-time leakage, promotion policy and independent scoring checks."""
from copy import deepcopy
from datetime import date,timedelta
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from threadpoolctl import threadpool_limits
from fi_platform.timeseries.data import ForecastData
from fi_platform.timeseries.walk_forward import build_folds, aggregate_horizon
from fi_platform.ml.promotion import promote,BASELINES,DEFAULT_POLICY
from fi_platform.ml.models import SPECS,fit_model,predict
from fi_platform.validation.walk_forward import ml_reference,reference_check,arima_reference
from fi_platform.timeseries.models import ARIMA_SPECS,fit_arima,predict_arima
from fi_platform.credit.temporal import fit_temporal,temporal_study

ROOT=Path(__file__).resolve().parents[1]


def data(n=400):
    rng=np.random.default_rng(57);y=rng.normal(0,3,n);x=rng.normal(size=(n,6))
    dates=tuple(date(2010,1,2)+timedelta(days=i) for i in range(n))
    origins=tuple(d-timedelta(days=1) for d in dates)
    return ForecastData(dates,origins,x,y,400+np.cumsum(y),np.arange(n),feature_contract='bp-8dp-v2')


def blocks(d):
    return [{'name':'v1','stage':'validation','start':str(d.dates[200]),'end':str(d.dates[249])},
            {'name':'v2','stage':'validation','start':str(d.dates[250]),'end':str(d.dates[299])},
            {'name':'test','stage':'test','start':str(d.dates[300]),'end':str(d.dates[-1])}]


@pytest.mark.parametrize('horizon',[1,5,10])
@pytest.mark.parametrize('window',['expanding','rolling'])
def test_information_time_purge_and_rolling(horizon,window):
    d=aggregate_horizon(data(),horizon)
    fs=build_folds(d.origin_dates,d.dates,blocks(d),window=window,train_size=100 if window=='rolling' else None,
                   min_train=100,calibration_size=30)
    for f in fs:
        assert d.dates[f.train[-1]]<=d.origin_dates[f.calibration[0]]
        assert d.dates[f.calibration[-1]]<=d.origin_dates[f.evaluation[0]]
        assert set(f.train).isdisjoint(f.calibration) and set(f.calibration).isdisjoint(f.evaluation)
        assert f.purged_before_evaluation==horizon-1 and f.purged_before_calibration==horizon-1
        if window=='rolling':assert len(f.train)==100
    np.testing.assert_allclose(d.changes[0],sum(data().changes[:horizon]))


@pytest.mark.parametrize('case',['duplicate_dates','overlap','late_validation','empty','rolling_size','short_train','duplicate_name'])
def test_invalid_fold_contracts(case):
    d=data();b=blocks(d);kw={'min_train':100,'calibration_size':30}
    origins=list(d.origin_dates)
    if case=='duplicate_dates':origins[1]=origins[0]
    if case=='overlap':b[1]['start']=b[0]['end']
    if case=='late_validation':b[0]['stage']='test'
    if case=='empty':b=[]
    if case=='rolling_size':kw.update(window='rolling',train_size=50)
    if case=='short_train':kw['min_train']=1000
    if case=='duplicate_name':b[1]['name']=b[0]['name']
    with pytest.raises(ValueError):build_folds(origins,d.dates,b,**kw)


def promotion_rows(candidate=(.95,.95,.95)):
    rows=[]
    for cat,base in BASELINES.items():
        for i in range(3):
            for name,loss in [(base,1.),('linear',candidate[i])]:
                rows.append({'category':cat,'model':name,'fold':str(i),'stage':'validation','loss':loss,'observations':100})
    return rows


@pytest.mark.parametrize('losses,expected',[((.95,.95,.95),'linear'),((.99,1.,1.),'baseline'),((.8,.8,1.11),'baseline'),((.999,.999,.999),'baseline')])
def test_promotion_consistency_not_single_winning_fold(losses,expected):
    result=promote(promotion_rows(losses),['0','1','2'])
    assert all(v['selected_model']==('linear' if expected=='linear' else BASELINES[k]) for k,v in result.items())


def test_promotion_failed_fold_not_fallback_and_complexity_tie():
    rows=promotion_rows();rows=[r for r in rows if not (r['category']=='mean' and r['model']=='linear' and r['fold']=='1')]
    assert promote(rows,['0','1','2'])['mean']['disposition']=='policy_baseline'
    rows=promotion_rows();rows.extend([{**r,'model':'forest_d4'} for r in rows if r['model']=='linear'])
    assert promote(rows,['0','1','2'])['mean']['selected_model']=='linear'


@pytest.mark.parametrize('case',['test','duplicate','nan','missing_baseline'])
def test_selection_rejects_contaminated_scores(case):
    rows=promotion_rows()
    if case=='test':rows[0]['stage']='test'
    if case=='duplicate':rows.append(rows[0])
    if case=='nan':rows[0]['loss']=float('nan')
    if case=='missing_baseline':rows.pop(0)
    with pytest.raises(ValueError):promote(rows,['0','1','2'])


@pytest.mark.parametrize('category',['mean','direction','variance'])
@pytest.mark.parametrize('name',list(SPECS))
def test_every_ml_candidate_has_independent_scoring_adapter(name,category):
    d=data();train=d.features[:300];x=d.features[300:]
    with threadpool_limits(limits=1):
        model=fit_model(name,category,train,d.changes[:300],feature_contract='bp-8dp-v2')
        actual=predict(model,category,x);reference=ml_reference(model,category,x)
    assert reference_check(actual,reference)['passed']
    # Quantization is identical in the scorer and separate reference traversal.
    np.testing.assert_allclose(ml_reference(model,category,np.round(x,8)),reference,rtol=0,atol=0)


@pytest.mark.parametrize('name',list(ARIMA_SPECS))
def test_arima_manual_filter_and_future_outcome_mutation(name):
    d=data();order=ARIMA_SPECS[name];values=d.levels if order[1] else d.changes
    model,_=fit_arima(values[:300],order)
    expected,_=predict_arima(model,values[:300],values[300:])
    actual=arima_reference(model,values[:300],values[300:])
    assert reference_check(expected,actual)['passed']
    changed=values[300:].copy();changed[25:]+=10
    altered=arima_reference(model,values[:300],changed)
    np.testing.assert_allclose(actual[:26],altered[:26],rtol=0,atol=1e-10)


@pytest.fixture(scope='module')
def credit_data():
    frame=pd.read_csv(ROOT/'data/credit/synthetic_loans.csv')
    request=json.loads((ROOT/'config/credit/study.json').read_bytes())
    return frame,request


def change_outcomes(frame,mask):
    frame=frame.copy()
    # Swap complete outcome tuples to preserve exposure/default accounting.
    frame.loc[mask,'default_12m']=1-frame.loc[mask,'default_12m']
    frame.loc[mask,'rating_end']=np.where(frame.loc[mask,'default_12m']==1,'D','B')
    frame.loc[mask,'observed_ead']=np.where(frame.loc[mask,'default_12m']==1,frame.loc[mask,'drawn_balance'],0)
    frame.loc[mask,'recovery']=frame.loc[mask,'observed_ead']*.4
    frame.loc[mask,'realized_loss']=frame.loc[mask,'observed_ead']*.6
    return frame


def test_credit_calibration_labels_cannot_select_regularization(credit_data):
    frame,request=credit_data;card,candidates,protocol=fit_temporal(frame,request)
    changed=change_outcomes(frame,frame.origin_date.between('2021-07-01','2021-12-31'))
    altered,other,_=fit_temporal(changed,request)
    assert other==candidates
    for key in ('selected_C','bins','coefficients','intercept'):assert card[key]==altered[key]
    assert card['calibration']!=altered['calibration']
    assert protocol['counts']['selection']==protocol['counts']['calibration']==960


def test_credit_test_labels_cannot_change_frozen_card(credit_data):
    frame,request=credit_data;card,_,_=fit_temporal(frame,request)
    altered,_,_=fit_temporal(change_outcomes(frame,frame.origin_date>='2023-01-01'),request)
    assert card==altered


@pytest.mark.parametrize('case',['maturity','empty_calibration','single_class'])
def test_credit_rejects_invalid_calibration_cohorts(credit_data,case):
    frame,req=credit_data;request=deepcopy(req);cut='2021-06-30'
    if case=='maturity':request['splits']['freeze_date']='2021-12-31'
    if case=='empty_calibration':cut='2021-12-31'
    if case=='single_class':
        frame=frame.copy();mask=frame.origin_date.between('2021-07-01','2021-12-31') & (frame.default_12m==1)
        frame=change_outcomes(frame,mask)
    with pytest.raises(ValueError):fit_temporal(frame,request,cut)


def test_credit_preserves_financial_and_scoring_checks(credit_data):
    frame,request=credit_data;result=temporal_study(frame,request);r=result['report']
    assert r['status']=='completed' and all(c['passed'] for c in r['checks'])
    assert r['scorecard']['classification_threshold']==.1
    assert len(r['monthly_backtests'])==24 and r['migration_projections']


def test_fold_predictions_do_not_see_future_targets_and_fit_failures_are_retained(monkeypatch):
    from fi_platform.ml import walk_forward as wf
    d=data();fold=build_folds(d.origin_dates,d.dates,blocks(d),min_train=100,calibration_size=30)[0]
    tr,cal,ev=(wf.take(d,ix) for ix in (fold.train,fold.calibration,fold.evaluation))
    with threadpool_limits(limits=1):
        original=wf.score_fold(tr,cal,ev,fold,model_names=['linear'])
        changed=deepcopy(ev);changed.changes[20:]+=50;changed.levels[20:]+=50
        rerun=wf.score_fold(tr,cal,changed,fold,model_names=['linear'])
    before=[r for r in original['predictions'] if r['target_date']<=str(ev.dates[20])]
    after=[r for r in rerun['predictions'] if r['target_date']<=str(ev.dates[20])]
    assert [(r['model'],r['forecast']) for r in before]==[(r['model'],r['forecast']) for r in after]
    def fail(*a,**k):raise ValueError('Injected convergence failure')
    monkeypatch.setattr(wf,'fit_model',fail)
    failed=wf.score_fold(tr,cal,ev,fold,model_names=['linear'])
    assert len([r for r in failed['failures'] if r.get('model')=='linear'])==3
    assert not any(r['model']=='linear' for r in failed['scores'])
    assert any(r['model']=='zero_change' for r in failed['scores'])


@pytest.mark.parametrize('category',['mean','direction','variance'])
def test_phase5_dashboard_and_report_contract(tmp_path,monkeypatch,category):
    from streamlit.testing.v1 import AppTest
    from fastapi.testclient import TestClient
    from fi_platform.application.api import create_app
    from fi_platform.application.service import Platform
    monkeypatch.setenv('FI_APP_STATE',str(tmp_path/'app'))
    monkeypatch.delenv('FI_API_URL',raising=False)
    platform=Platform(ROOT,tmp_path/'api')
    with TestClient(create_app(platform,api_token='phase5_test_only')) as client:
        assert client.get('/v1/reports/walk-forward').status_code==401
        response=client.get('/v1/reports/walk-forward',headers={'Authorization':'Bearer phase5_test_only'})
        assert response.status_code==200
        assert response.json()['result']['protocol']['feature_contract']=='bp-8dp-v2'
    app=AppTest.from_file(str(ROOT/'dashboard.py'),default_timeout=45).run()
    app.sidebar.radio[0].set_value('Walk-forward research').run()
    app.selectbox[0].set_value(category).run()
    assert not app.exception and not app.error
    assert len(app.get('plotly_chart'))==2
    assert app.metric[0].value==BASELINES[category]
