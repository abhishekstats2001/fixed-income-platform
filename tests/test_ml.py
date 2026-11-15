from dataclasses import replace
from datetime import date,timedelta
import json
import numpy as np
import pytest
from scipy.special import expit
from sklearn.metrics import precision_score,recall_score,f1_score
from threadpoolctl import threadpool_limits
from fi_platform.ml.models import (SPECS,fit_model,predict,binary_scores,tree_shap,VARIANCE_FLOOR)
from fi_platform.ml.unsupervised import risk_factors,states,injected_copy,anomaly_study
from fi_platform.ml.study import select,segment,explain
from fi_platform.timeseries.data import ForecastData


@pytest.fixture(autouse=True)
def limit_threads():
    with threadpool_limits(limits=1):yield


def sample(n=180):
    rng=np.random.default_rng(91);x=rng.normal(size=(n,6));y=.3+x[:,0]-.4*x[:,1]+rng.normal(size=n)
    return x,y


@pytest.mark.parametrize('name',list(SPECS))
@pytest.mark.parametrize('category',['mean','direction','variance'])
def test_all_candidate_models_finite_and_rowwise_prefix_invariant(name,category):
    x,y=sample();model=fit_model(name,category,x[:140],y[:140]);p=predict(model,category,x[140:])
    changed=x[140:].copy();changed[15:]*=100
    np.testing.assert_allclose(p[:15],predict(model,category,changed)[:15],atol=1e-12)
    assert np.isfinite(p).all()
    if category=='direction':assert ((p>=0)&(p<=1)).all()
    if category=='variance':assert (p>=VARIANCE_FLOOR).all()


def test_linear_scaler_and_ols_direct_matrix_reference():
    x,y=sample();model=fit_model('linear','mean',x,y)
    scaler,fit=[s[1] for s in model.steps]
    np.testing.assert_allclose(scaler.mean_,x.mean(axis=0))
    design=np.c_[np.ones(len(x)),(x-x.mean(axis=0))/x.std(axis=0)]
    beta=np.linalg.lstsq(design,y,rcond=None)[0]
    np.testing.assert_allclose(np.r_[fit.intercept_,fit.coef_],beta,atol=1e-12)
    before=scaler.mean_.copy();predict(model,'mean',x+1000)
    np.testing.assert_array_equal(before,scaler.mean_)


def test_logistic_unpenalized_score_equation():
    x,y=sample(500);model=fit_model('linear','direction',x,y)
    scaler,fit=[s[1] for s in model.steps]
    design=np.c_[np.ones(len(x)),scaler.transform(x)]
    beta=np.r_[fit.intercept_,fit.coef_.ravel()]
    assert np.max(np.abs(design.T@((y>0)-expit(design@beta))))<1e-4


def test_tree_leaf_means_and_random_forest_average():
    x,y=sample();tree=fit_model('tree_d3','mean',x,y)
    leaf=tree.apply(x)
    for label in np.unique(leaf):np.testing.assert_allclose(tree.predict(x[leaf==label]),y[leaf==label].mean())
    forest=fit_model('forest_d4','mean',x,y)
    np.testing.assert_allclose(predict(forest,'mean',x),np.mean([t.predict(x) for t in forest.estimators_],axis=0))


def test_binary_metrics_hand_counts_and_library_reference():
    y=np.array([1,1,1,0,0,0,0]);p=np.array([1,1,0,1,0,0,0]);r=binary_scores(y,p)
    assert (r['true_positive'],r['false_negative'],r['false_positive'],r['true_negative'])==(2,1,1,3)
    assert r['precision']==pytest.approx(precision_score(y,p));assert r['recall']==pytest.approx(recall_score(y,p))
    assert r['f1']==pytest.approx(f1_score(y,p));assert r['false_positive_rate']==.25
    assert r['false_negative_rate']==pytest.approx(1/3)
    empty_class=binary_scores([0,0],[0,0]);assert empty_class['precision'] is None and empty_class['recall'] is None


@pytest.mark.parametrize('actual,predicted',[([],[]),([1],[2]),([1,0],[1]),([np.nan],[0])])
def test_invalid_binary_metrics_rejected(actual,predicted):
    with pytest.raises(ValueError):binary_scores(actual,predicted)


def test_pca_against_eigenvalues_and_reconstruction():
    rng=np.random.default_rng(7);train=rng.normal(size=(200,10))@np.diag(np.arange(1,11));test=rng.normal(size=(30,10))
    r=risk_factors(train,test);components=np.array(r['loadings']);center=np.array(r['training_center_bp'])
    eigen=np.linalg.eigvalsh(np.cov(train,rowvar=False))[::-1]
    np.testing.assert_allclose(r['eigenvalues_bp2'],eigen[:3],atol=1e-10)
    np.testing.assert_allclose(r['test_scores_bp'],(test-center)@components.T,atol=1e-12)
    reconstructed=((test-center)@components.T)@components+center
    assert r['test_reconstruction_rmse_bp']==pytest.approx(np.sqrt(np.mean((test-reconstructed)**2)))
    changed=risk_factors(train,test*100);np.testing.assert_allclose(changed['loadings'],components)


@pytest.mark.parametrize('kind',['single_tenor','parallel','twist'])
def test_injection_exact_magnitude_nonmutation_and_known_support(kind):
    x=np.zeros((20,10));z=injected_copy(x,kind,50)
    assert np.all(x==0);assert np.max(np.abs(z))==50
    if kind=='single_tenor':np.testing.assert_array_equal(np.count_nonzero(z,axis=1),np.ones(20))
    if kind=='parallel':np.testing.assert_array_equal(z,z[:,[0]]*np.ones((1,10)))
    if kind=='twist':np.testing.assert_allclose(z[:,0],-z[:,-1])


def test_anomaly_thresholds_never_fit_test_and_synthetic_denominators():
    rng=np.random.default_rng(3);train=rng.normal(size=(200,10));val=rng.normal(size=(50,10));test=rng.normal(size=(25,10))
    a=anomaly_study(train,val,test);b=anomaly_study(train,val,test*100)
    assert len(a['synthetic_benchmarks'])==18
    for name in a['real_unlabelled']:
        assert a['real_unlabelled'][name]['threshold']==b['real_unlabelled'][name]['threshold']
    for row in a['synthetic_benchmarks']:
        assert row['true_positive']+row['false_negative']==25
        assert row['true_negative']+row['false_positive']==25
    np.testing.assert_allclose(a['scaler_center'],train.mean(axis=0))


def test_states_centers_and_scaler_independent_of_test_and_transitions():
    x,_=sample(300);a=states(x[:180],x[:250],x[250:]);b=states(x[:180],x[:250],x[250:]+100)
    np.testing.assert_allclose(a['centers'],b['centers'])
    assert np.diff(np.array(a['centers'])[:,0]).min()>=0
    assert sum(a['test_counts'])==50 and np.sum(a['transition_counts'])==49


def test_shap_additivity_and_partial_dependence_direct_average():
    x,y=sample();model=fit_model('xgboost_d2','mean',x[:140],y[:140]);c,e=tree_shap(model,x[140:])
    np.testing.assert_allclose(c.sum(axis=1),predict(model,'mean',x[140:]),atol=1e-5);assert e<1e-4
    dates=tuple(date(2020,1,1)+timedelta(days=i) for i in range(180))
    d=ForecastData(dates,tuple(day-timedelta(days=1) for day in dates),x,y,np.cumsum(y),np.arange(180))
    train=d.subset(np.arange(180)<140);test=d.subset(np.arange(180)>=140)
    r=explain(model,train,test,d.feature_names);row=r['partial_dependence'][0]
    background=x[:140][np.linspace(0,139,128,dtype=int)].copy();background[:,0]=row['feature_value']
    assert row['mean_prediction_bp']==pytest.approx(predict(model,'mean',background).mean())


def test_selection_validation_only_tie_break_and_no_test_dependency():
    r={'stage':'validation','forecast_end':'2023-12-29','scores':[]}
    for cat,metric in [('mean','rmse_bp'),('direction','log_loss'),('variance','qlike')]:
        r['scores'] += [{'category':cat,'model':'b',metric:1},{'category':cat,'model':'a',metric:1}]
    assert all(s['model']=='a' for s in select(r).values())
    with pytest.raises(ValueError):select({**r,'stage':'test'})


@pytest.mark.parametrize('case',['short','nan','one_class','unknown'])
def test_invalid_fits_reject(case):
    x,y=sample()
    if case=='short':x,y=x[:10],y[:10]
    if case=='nan':x[0,0]=np.nan
    if case=='one_class':y=np.ones(len(y))
    with pytest.raises(ValueError):fit_model('bad' if case=='unknown' else 'linear','direction',x,y)


def test_cli_dispatch_new_output_and_no_database(tmp_path,monkeypatch,capsys):
    from fi_platform import cli
    from fi_platform.ml import service
    calls=[]
    def study(request,base):
        calls.append(request)
        return {'status':'completed','validation':{'predictions':[],'scores':[]},
                'test':{'predictions':[],'scores':[]},'heldout_findings':{'annual_metrics':[]}},{}
    monkeypatch.setattr(service,'ml_request',study)
    request=tmp_path/'request.json';request.write_text('{}');out=tmp_path/'out'
    assert cli.main(['machine-learning','--request',str(request),'--output',str(out)])==0
    assert calls==[{}] and json.loads((out/'report.json').read_text())['status']=='completed'
    with pytest.raises(ValueError,match='exists'):service.run_request(request,out)
