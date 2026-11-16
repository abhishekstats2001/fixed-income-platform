from datetime import date,timedelta
from dataclasses import replace
import json
from pathlib import Path
import numpy as np
import pytest
from scipy.special import expit
from arch.unitroot import ADF,KPSS
from fi_platform.market_risk.history import HistoryPanel
from fi_platform.timeseries import (make_features,split_masks,rolling_std,descriptive,stationarity,dependence,
    hac_mean_test,fit_regression,fit_arima,predict_arima,fit_garch,predict_garch,garch_recursion,
    variance_baseline,mean_scores,classification_scores,variance_scores,select_validation)


def panel(n=400):
    rng=np.random.default_rng(8);dates=tuple(date(2020,1,1)+timedelta(days=i) for i in range(n))
    changes=rng.normal(0,.0003,(n,2));levels=np.cumsum(changes,axis=0)+[.025,.03]
    return HistoryPanel(dates,np.array([2.,10.]),levels,{})


@pytest.mark.parametrize('order', [(1,0,0),(5,0,0),(0,0,1),(0,0,2),(1,1,1)])
def test_arima_forecasts_match_independent_innovation_recursion(order):
    """Challenge one-step forecasts with scalar ARMA equations, not Kalman output.

    A long burn-in removes the difference between zero-initialized innovations
    and exact diffuse/stationary initialization. This checks fixed-parameter
    forecasting and trend/differencing conventions, not optimizer independence.
    """
    from statsmodels.tsa.arima.model import ARIMA
    p, d, q = order
    ar = [.30, -.10, .08, .03, -.02][:p]
    ma = [.40, -.20][:q]
    center, sigma2 = .23, 1.7
    rng = np.random.default_rng(721)
    stationary = rng.normal(center, 1.2, 720)
    values = np.cumsum(stationary) + 250 if d else stationary
    training, future = values[:700], values[700:]
    fitted = ARIMA(training, order=order, trend='t' if d else 'c').filter([center, *ar, *ma, sigma2])
    actual, variance = predict_arima(fitted, training, future)
    transformed = np.diff(values) if d else values
    centered = transformed - center
    innovations, forecasts = [], []
    for t, value in enumerate(centered):
        prediction = sum(a * centered[t-j-1] for j, a in enumerate(ar) if t > j)
        prediction += sum(b * innovations[t-j-1] for j, b in enumerate(ma) if t > j)
        forecasts.append(center + prediction)
        innovations.append(value - prediction)
    expected = np.asarray(forecasts)[len(training)-d:]
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-8)
    np.testing.assert_allclose(variance, sigma2, rtol=0, atol=1e-8)


def test_causal_features_exact_lags_and_future_perturbation():
    p=panel();data=make_features(p,p.dates[30],p.dates[-1]);changes=np.diff(p.levels[:,1])*10000
    i=100;j=list(data.source_indices).index(i)
    np.testing.assert_allclose(data.features[j],[changes[i-2],changes[i-3],changes[i-6],p.levels[i-1,1]*10000,
        (p.levels[i-1,1]-p.levels[i-1,0])*10000,np.std(changes[i-21:i-1],ddof=1)])
    assert data.changes[j]==pytest.approx(changes[i-1])
    changed=p.levels.copy();changed[100:]+=1
    future=make_features(replace(p,levels=changed),p.dates[30],p.dates[-1])
    np.testing.assert_array_equal(data.features[:j+1],future.features[:j+1])
    assert future.changes[j]!=data.changes[j]
    assert data.origin_dates[j]<data.dates[j]


def test_dates_split_and_missing_data_fail_without_compression():
    p=panel();data=make_features(p,p.dates[30],p.dates[-1])
    masks=split_masks(data,p.dates[220],p.dates[300],p.dates[-1])
    assert sum(m.sum() for m in masks.values())==len(data.dates)
    assert not (masks['train']&masks['test']).any()
    bad=p.levels.copy();bad[190,0]=np.nan
    with pytest.raises(ValueError,match='missing'):make_features(replace(p,levels=bad),p.dates[30],p.dates[-1])
    with pytest.raises(ValueError):split_masks(data,p.dates[220],p.dates[200],p.dates[-1])
    with pytest.raises(ValueError):split_masks(data,p.dates[35],p.dates[200],p.dates[-1])


def test_descriptive_covariance_correlation_and_constant_column():
    x=np.array([[1,4,2],[2,3,2],[3,2,2],[4,1,2.]])
    r=descriptive(x,['a','b','constant'])
    np.testing.assert_allclose(r['covariance'],np.cov(x,rowvar=False,ddof=1))
    assert r['correlation'][0][1]==pytest.approx(-1)
    assert r['correlation'][2][0] is None and r['statistics'][2]['skew_unbiased'] is None
    assert r['statistics'][0]['mean']==2.5


def test_rolling_volatility_uses_only_trailing_observations():
    x=np.arange(1.,101.);r=rolling_std(x,20)
    assert np.isnan(r[:19]).all();assert r[19]==pytest.approx(np.std(x[:20],ddof=1))
    changed=x.copy();changed[50:]*=10
    np.testing.assert_array_equal(r[:50],rolling_std(changed,20)[:50])


def test_adf_kpss_against_independent_arch_unitroot_implementation():
    rng=np.random.default_rng(17);x=rng.normal(size=600)
    for series in (x,np.cumsum(x)):
        r=stationarity(series,max_lag=10)
        a=ADF(series,lags=r['adf']['lags'],trend='c')
        k=KPSS(series,lags=r['kpss']['lags'],trend='c')
        assert r['adf']['statistic']==pytest.approx(a.stat,abs=1e-9)
        assert r['adf']['p_value']==pytest.approx(a.pvalue,abs=1e-10)
        assert r['kpss']['statistic']==pytest.approx(k.stat,abs=1e-9)
        assert r['adf']['null']=='unit root' and r['kpss']['null']=='level stationarity'


def test_acf_pacf_first_lag_hand_formula():
    x=np.random.default_rng(23).normal(size=500);r=dependence(x,lags=10)
    centered=x-x.mean();lag1=float(centered[1:]@centered[:-1]/(centered@centered))
    assert r['acf'][1]==pytest.approx(lag1,abs=1e-12)
    assert r['pacf'][1]==pytest.approx(lag1,abs=1e-12)
    assert len(r['acf_95_intervals'])==11


def test_ols_coefficients_and_newey_west_covariance_hand_calculation():
    rng=np.random.default_rng(31);x=rng.normal(size=(300,3));y=2+x@np.array([1.,-2,.5])+rng.normal(0,.2,300)
    fit=fit_regression(x,y,['a','b','c'],hac_lags=3);design=fit.design(x)
    beta=np.linalg.lstsq(design,y,rcond=None)[0];residual=y-design@beta
    bread=np.linalg.inv(design.T@design);xu=design*residual[:,None];meat=xu.T@xu
    for lag in range(1,4):
        product=xu[lag:].T@xu[:-lag];meat+=(1-lag/4)*(product+product.T)
    covariance=bread@meat@bread
    np.testing.assert_allclose(fit.result.params,beta,atol=1e-12)
    np.testing.assert_allclose(fit.result.cov_params(),covariance,rtol=1e-9,atol=1e-12)
    np.testing.assert_array_equal(fit.center,x.mean(axis=0))
    old=fit.center.copy();fit.predict(x*100);np.testing.assert_array_equal(fit.center,old)
    assert (fit.prediction_variance(x[:5])>0).all()


def test_logistic_score_equations_and_probability_bounds():
    rng=np.random.default_rng(9);x=rng.normal(size=(700,2));y=rng.binomial(1,expit(-.2+.8*x[:,0]-.6*x[:,1]))
    fit=fit_regression(x,y,['a','b'],'logistic');p=fit.predict(x)
    assert ((p>0)&(p<1)).all()
    np.testing.assert_allclose(fit.design(x).T@(y-p),0,atol=1e-6)
    assert fit.metadata['converged']
    with pytest.raises(ValueError):fit.prediction_variance(x)


@pytest.mark.parametrize('case',['constant','rank','nonfinite','one_class','bad_kind','constant_target'])
def test_regression_rejects_invalid_designs(case):
    rng=np.random.default_rng(7);x=rng.normal(size=(100,2));y=rng.normal(size=100);kind='linear'
    if case=='constant':x[:,1]=1
    if case=='rank':x[:,1]=x[:,0]
    if case=='nonfinite':x[0,0]=np.nan
    if case=='one_class':kind='logistic';y[:]=1
    if case=='bad_kind':kind='unsupported'
    if case=='constant_target':y[:]=0
    with pytest.raises(ValueError):fit_regression(x,y,['a','b'],kind)


def ar_series(n=400):
    rng=np.random.default_rng(41);x=np.zeros(n)
    for i in range(1,n):x[i]=.6*x[i-1]+rng.normal()
    return x


@pytest.mark.parametrize('order',[(1,0,0),(0,0,1),(1,1,1)])
def test_arima_filtered_forecasts_are_prefix_invariant(order):
    x=ar_series();x=np.cumsum(x)+300 if order[1] else x
    fit,meta=fit_arima(x[:300],order)
    a,v=predict_arima(fit,x[:300],x[300:])
    altered=x[300:].copy();altered[10:]+=50
    b,w=predict_arima(fit,x[:300],altered)
    np.testing.assert_allclose(a[:11],b[:11],atol=1e-10)
    np.testing.assert_allclose(v,w,atol=1e-10)
    prefix,_=predict_arima(fit,x[:300],x[300:310]);np.testing.assert_allclose(a[:10],prefix,atol=1e-10)
    expected=float(np.asarray(fit.forecast(1))[0])-(x[299] if order[1] else 0)
    assert a[0]==pytest.approx(expected,abs=1e-9)
    if order==(1,0,0):
        p=meta['parameters'];assert a[0]==pytest.approx(p['const']+p['ar.L1']*(x[299]-p['const']))
    with pytest.raises(ValueError):predict_arima(fit,x[:300]+1,x[300:])


def garch_series(n=1200):
    rng=np.random.default_rng(15);x=np.zeros(n);variance=5.
    for i in range(n):
        variance=.5+.1*(x[i-1]**2 if i else 0)+.8*variance;x[i]=rng.normal()*np.sqrt(variance)
    return x


@pytest.mark.parametrize('distribution',['normal','t'])
def test_garch_recursion_matches_library_and_reveals_only_past(distribution):
    x=garch_series();fit,meta=fit_garch(x[:1000],distribution)
    v=predict_garch(fit,x[:1000],x[1000:])
    assert v[0]==pytest.approx(float(fit.forecast(horizon=1,reindex=False).variance.iloc[-1,0]),rel=1e-11)
    altered=x[1000:].copy();altered[5:]*=20
    changed=predict_garch(fit,x[:1000],altered)
    np.testing.assert_array_equal(v[:6],changed[:6]);assert changed[6]!=v[6]
    assert meta['persistence']<=1+1e-7


def test_garch_hand_recursion_and_variance_baselines():
    np.testing.assert_allclose(garch_recursion(1,.1,.8,2,4,[3,4]),[4.6,5.58])
    x=np.arange(1.,101.)
    roll=variance_baseline(x,[1000,2000],'rolling',20)
    assert roll[0]==pytest.approx(np.mean(x[-20:]**2))
    assert roll[1]==pytest.approx(np.mean(np.r_[x[-19:],1000]**2))
    a=variance_baseline(x,[1,2],'ewma');b=variance_baseline(x,[1000,2],'ewma')
    assert a[0]==b[0] and a[1]!=b[1]
    with pytest.raises(ValueError):garch_recursion(1,.5,.8,1,2,[1])


def test_mean_classification_and_variance_scores_hand_values():
    m=mean_scores([1,-1,0],[0,0,0],[1,1,1])
    assert m['mae_bp']==pytest.approx(2/3) and m['rmse_bp']==pytest.approx(np.sqrt(2/3))
    assert m['r2_vs_zero_change']==0 and m['prediction_interval_95_coverage']==1
    c=classification_scores([0,1,0,1],[.25,.75,.25,.75])
    assert c['brier_score']==.0625 and c['roc_auc']==1
    assert c['log_loss']==pytest.approx(-np.log(.75))
    assert classification_scores([0,1],[.5,.5])['roc_auc']==.5
    v=variance_scores([1,2],[1,4]);assert v['qlike']==pytest.approx(1+np.log(4)/2)
    assert v['mse_squared_change_proxy_bp4']==0


@pytest.mark.parametrize('kind',['probability','variance','shape','constant_diagnostic','lags'])
def test_invalid_metrics_and_diagnostics(kind):
    with pytest.raises(ValueError):
        if kind=='probability':classification_scores([0,1],[.2,1.1])
        elif kind=='variance':variance_scores([1,2],[0,1])
        elif kind=='shape':mean_scores([1,2],[1])
        elif kind=='constant_diagnostic':stationarity(np.ones(100))
        else:dependence(np.arange(40.),lags=25)


def test_hac_mean_confidence_and_frozen_validation_selection():
    x=2+np.random.default_rng(8).normal(size=300);r=hac_mean_test(x)
    assert r['confidence_interval_95'][0]<r['mean']<r['confidence_interval_95'][1]
    assert r['p_value']<.001
    stage={'stage':'validation','forecast_end':'2023-12-29','scores':[
        {'category':'mean','model':'a','rmse_bp':1.},{'category':'mean','model':'b','rmse_bp':2.},
        {'category':'direction','model':'prior','log_loss':.7},{'category':'variance','model':'rolling','qlike':3.}]}
    s=select_validation(stage);assert s['mean']['selected_model']=='a'
    with pytest.raises(ValueError):select_validation({**stage,'stage':'test'})


def test_cli_exclusive_output_and_no_database(tmp_path,monkeypatch):
    from fi_platform.cli import main
    from fi_platform.timeseries import service
    # Dispatch/IO contract; numerical end-to-end execution is in the benchmark script.
    monkeypatch.setattr(service,'statistics_request',lambda request,base:({'status':'completed','module':'M6',
        'validation':{'predictions':[],'scores':[],'fits':{}},'test':{'predictions':[],'scores':[],'fits':{}}},{}))
    source=tmp_path/'request.json';source.write_text('{}');output=tmp_path/'report'
    assert main(['--data-dir',str(tmp_path/'no-db'),'statistics','--request',str(source),'--output',str(output)])==0
    assert json.loads((output/'report.json').read_text())['module']=='M6'
    assert not (tmp_path/'no-db').exists()
    with pytest.raises(ValueError,match='exists'):service.run_request(source,output)
