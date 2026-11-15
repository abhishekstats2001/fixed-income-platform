from datetime import date,timedelta
from dataclasses import replace
from pathlib import Path
import json
import numpy as np
import pytest
from scipy.special import expit
from threadpoolctl import threadpool_limits
from fi_platform.validation.reference import (qr_fit,newton_logit,reference_predict,tree_predict,
                                               loss_values,metric,feature_reference,chronology)
from fi_platform.validation.monitoring import psi,surveillance,month_ends,validate_thresholds
from fi_platform.validation.governance import validate_cards,finding,decision
from fi_platform.validation.service import replay,validation_request
from fi_platform.ml.models import fit_model,predict
from fi_platform.timeseries.data import ForecastData,make_features
from fi_platform.market_risk.history import HistoryPanel

ROOT=Path(__file__).resolve().parents[1]
CONFIG=json.loads((ROOT/'config/validation/study.json').read_text())


@pytest.fixture(autouse=True)
def threads():
    with threadpool_limits(limits=1):yield


def data(n=450):
    rng=np.random.default_rng(81);x=rng.normal(size=(n,6));y=.5+x[:,0]+rng.normal(size=n)
    dates=tuple(date(2020,1,1)+timedelta(days=i) for i in range(n))
    return ForecastData(dates,tuple(d-timedelta(days=1) for d in dates),x,y,np.cumsum(y),np.arange(n))


def test_qr_reference_recovers_exact_linear_relation():
    d=data();y=2+d.features@np.array([1,-2,3,.2,.5,-1])
    r=qr_fit(d.features,y);np.testing.assert_allclose(reference_predict(r,d.features),y,atol=1e-12)


def test_newton_logistic_score_and_development_agreement():
    d=data();fit=newton_logit(d.features,(d.changes>0).astype(int));p=reference_predict(fit,d.features,'direction')
    a=np.c_[np.ones(len(p)),(d.features-fit['center'])/fit['scale']]
    assert np.max(np.abs(a.T@(p-(d.changes>0))))<1e-8
    development=fit_model('linear','direction',d.features,d.changes)
    np.testing.assert_allclose(p,predict(development,'direction',d.features),atol=1e-6)


@pytest.mark.parametrize('kind',['mean','direction','variance'])
def test_loss_formulas_and_invalid_predictions(kind):
    y=np.array([-2.,0.,3.]);p=np.array([.2,.4,.8])
    expected=(y-p)**2 if kind=='mean' else -np.array([0,0,1])*np.log(p)-(1-np.array([0,0,1]))*np.log1p(-p) if kind=='direction' else np.log(p)+y*y/p
    np.testing.assert_allclose(loss_values(kind,y,p),expected)
    assert metric(kind,y,p)==pytest.approx(np.sqrt(expected.mean()) if kind=='mean' else expected.mean())
    with pytest.raises(ValueError):loss_values(kind,y,[np.nan,0,1])


def test_tree_traversal_exact_threshold_and_sum():
    tree={'split_feature':0,'decision_type':'<=','threshold':1.,'left_child':{'leaf_value':2.},'right_child':{'leaf_value':-3.}}
    dump={'objective':'regression','num_tree_per_iteration':1,'max_feature_idx':0,
          'tree_info':[{'tree_structure':tree},{'tree_structure':{'leaf_value':.5}}]}
    np.testing.assert_array_equal(tree_predict(dump,[[0],[1],[2]]),[2.5,2.5,-2.5])
    tree['decision_type']='=='
    with pytest.raises(ValueError):tree_predict(dump,[[0]])


def test_tree_export_matches_native_development_prediction():
    d=data();model=fit_model('lightgbm_l7','mean',d.features[:300],d.changes[:300])
    np.testing.assert_allclose(tree_predict(model.booster_.dump_model(),d.features[300:]),predict(model,'mean',d.features[300:]),atol=1e-12)


def test_separate_feature_builder_and_future_source_mutation():
    d=data();rng=np.random.default_rng(4);levels=.03+np.cumsum(rng.normal(0,.0002,(len(d.dates),2)),axis=0)
    panel=HistoryPanel(d.dates,np.array([2.,10.]),levels,{})
    built=make_features(panel,d.dates[30],d.dates[-1]);x,y=feature_reference(panel,built.source_indices)
    np.testing.assert_allclose(x,built.features,atol=1e-10);np.testing.assert_allclose(y,built.changes,atol=1e-10)
    changed=levels.copy();changed[200:]+=.1
    xx,_=feature_reference(replace(panel,levels=changed),built.source_indices)
    np.testing.assert_allclose(x[built.source_indices<=200],xx[built.source_indices<=200],atol=1e-10)


@pytest.mark.parametrize('fault',['duplicate','origin','fit','invalid_date'])
def test_chronology_detects_positive_controls(fault):
    row={'stage':'test','category':'mean','model':'m','target_date':'2024-01-03','forecast_origin':'2024-01-02','parameter_training_end':'2023-12-29'}
    assert chronology([row])['rows']==1
    rows=[row,row] if fault=='duplicate' else [row]
    if fault=='origin':row['forecast_origin']='2024-01-03'
    if fault=='fit':row['parameter_training_end']='2024-01-03'
    if fault=='invalid_date':row['target_date']='not-a-date'
    with pytest.raises(ValueError):chronology(rows)


def test_psi_hand_histogram_and_tail_capture():
    a=np.arange(10.);b=np.array([-100,100.]);r=psi(a,b,bins=2)
    assert r['reference_counts']==[5,5] and r['current_counts']==[1,1]
    assert r['psi']==pytest.approx(0)
    r=psi(a,np.ones(10)*100,bins=2);pa=np.array([5.5,5.5])/11;pb=np.array([.5,10.5])/11
    assert r['psi']==pytest.approx(np.sum((pb-pa)*np.log(pb/pa)))
    assert psi(a,a)['psi']==pytest.approx(0)


def test_surveillance_detects_covariate_shift_and_conditional_failure():
    d=data(400);ref=d.subset(np.arange(400)<200);cur=d.subset(np.arange(400)>=200)
    baseline=surveillance(ref,cur,'mean',ref.changes,cur.changes,ref.feature_names,CONFIG['thresholds'])
    assert not baseline['performance_alert'] and not baseline['concept_drift_proxy_alert']
    moved=replace(cur,features=cur.features+10,changes=cur.changes+10)
    bad=surveillance(ref,moved,'mean',ref.changes,cur.changes,ref.feature_names,CONFIG['thresholds'])
    assert all(r['alert'] for r in bad['data_drift']) and bad['concept_drift_proxy_alert'] and bad['performance_alert']


def test_insufficient_windows_and_reference_overlap_rejected():
    d=data();ref=d.subset(np.arange(450)<200);short=d.subset((np.arange(450)>=200)&(np.arange(450)<220))
    assert surveillance(ref,short,'mean',ref.changes,short.changes,ref.feature_names,CONFIG['thresholds'])['status']=='insufficient_data'
    with pytest.raises(ValueError):surveillance(ref,ref,'mean',ref.changes,ref.changes,ref.feature_names,CONFIG['thresholds'])


def test_asof_monitoring_and_shadow_refits_do_not_see_future():
    d=data();train=d.subset(np.arange(450)<150);ref=d.subset((np.arange(450)>=150)&(np.arange(450)<250));test=d.subset(np.arange(450)>=250)
    card=CONFIG['cards'][1];frozen={card['model_id']:fit_model('linear','mean',train.features,train.changes)}
    a,_=replay(d,train,ref,test,[card],frozen,CONFIG['thresholds'])
    x=d.features.copy();y=d.changes.copy();x[380:]+=100;y[380:]*=100
    altered=replace(d,features=x,changes=y)
    b,_=replay(altered,train,ref,altered.subset(np.arange(450)>=250),[card],frozen,CONFIG['thresholds'])
    for first,second in zip(a,b):
        assert first['shadow_training_end']==first['as_of']
        if first['as_of']<str(d.dates[380]):assert first==second


@pytest.mark.parametrize('fault',['missing','negative','fraction','short_window','bool'])
def test_invalid_threshold_policy(fault):
    t=CONFIG['thresholds'].copy()
    if fault=='missing':del t['psi']
    if fault=='negative':t['psi']=-1
    if fault=='fraction':t['window_observations']=63.5
    if fault=='short_window':t['window_observations']=20
    if fault=='bool':t['psi']=True
    with pytest.raises(ValueError):validate_thresholds(t)


@pytest.mark.parametrize('fault',['missing','duplicate','same_role'])
def test_model_registry_requires_complete_distinct_records(fault):
    cards=json.loads(json.dumps(CONFIG['cards']))
    if fault=='missing':del cards[0]['objective']
    if fault=='duplicate':cards.append(cards[0])
    if fault=='same_role':cards[0]['validation_role']=cards[0]['development_role']
    with pytest.raises(ValueError):validate_cards(cards)


def test_decision_never_turns_test_pass_into_live_approval():
    f=finding('m','performance','high','Weak result','outcomes.csv','Keep research restriction')
    passed=decision([{'status':'pass'}],[f]);assert not passed['live_approved']
    assert passed['research_disposition']=='research_only_with_restrictions'
    failed=decision([{'status':'fail'}],[f]);assert failed['research_disposition']=='blocked_numerical_review'
    assert f['finding_id']==finding('m','performance','high','Weak result','other.csv','Investigate')['finding_id']


def test_evidence_checksum_mismatch_stops_before_fitting(tmp_path):
    p=tmp_path/'evidence.json';p.write_text('{}')
    request={**CONFIG,'evidence_report':str(p),'evidence_sha256':'0'*64}
    with pytest.raises(ValueError,match='checksum'):validation_request(request,tmp_path)


def test_cli_dispatch_and_exclusive_output(tmp_path,monkeypatch):
    from fi_platform import cli
    from fi_platform.validation import service
    def generate(request,base):
        return {'status':'completed','decision':{'research_disposition':'research_only_with_restrictions'}},{}
    monkeypatch.setattr(service,'validation_request',generate);monkeypatch.setattr(service,'render_report',lambda r:'# Report\n')
    p=tmp_path/'request.json';p.write_text('{}');out=tmp_path/'output'
    assert cli.main(['model-validation','--request',str(p),'--output',str(out)])==0
    assert (out/'validation_report.md').exists()
    with pytest.raises(ValueError):service.run_request(p,out)
