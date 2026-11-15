from datetime import date,timedelta
from dataclasses import replace
from pathlib import Path
import csv,hashlib,json
import numpy as np
import pytest
from scipy.stats import norm
from fi_platform.pricing import FixedRateBond,ZeroCouponBond,ScheduleSpec,VanillaSwap,FlatCurve,DatedCurve
from fi_platform.risk import Position
from fi_platform.risk.portfolio import shifted_market,position_value
from fi_platform.market_risk import (ScenarioPricer,empirical_tail,empirical_portfolio,gaussian_portfolio,
    gaussian_draws,fit_gaussian,forecast,coverage_tests,rolling_backtest,load_history,horizon_changes)
from fi_platform.market_risk.metrics import covariance_root
from fi_platform.market_risk.history import HistoryPanel

D=date.fromisoformat;TODAY=D('2025-01-02');KEYS=(.25,1.,3.,5.,10.)

def setup_portfolio():
    bond=FixedRateBond(ScheduleSpec(D('2024-01-15'),D('2030-01-15'),6,'weekends','following'),.045,1e6)
    swap=VanillaSwap(D('2025-01-06'),D('2030-01-06'),1e6,.04,spread=.001)
    zero=ZeroCouponBond(D('2024-01-02'),D('2035-01-02'),250000)
    return [Position('bond',bond),Position('payer',swap),Position('short_zero',zero,-1)],DatedCurve(TODAY,FlatCurve(.035)),DatedCurve(TODAY,FlatCurve(.045))


@pytest.mark.parametrize('channel',['joint','discount','projection'])
def test_compiled_full_repricing_matches_m3_for_nonparallel_and_large_shocks(channel):
    positions,d,p=setup_portfolio();engine=ScenarioPricer(positions,d,p,keys=KEYS,channel=channel)
    draws=np.random.default_rng(17).normal(0,.005,(12,len(KEYS)))
    draws=np.vstack([draws,np.zeros(len(KEYS)),np.full(len(KEYS),.02),np.full(len(KEYS),-.02)])
    pnl=engine.pnl(draws,chunk_size=3)
    for row,shock in zip(pnl,draws):
        dc,pc=shifted_market(d,p,KEYS,shock*10000,channel)
        expected=[position_value(x,dc,pc)-position_value(x,d,p) for x in positions]
        np.testing.assert_allclose(row,expected,rtol=1e-10,atol=3e-8)
    np.testing.assert_allclose(engine.pnl(np.zeros((1,len(KEYS)))),0,atol=0)


def test_compiled_fixings_receiver_expired_and_delta():
    _,d,p=setup_portfolio();swap=VanillaSwap(D('2024-10-02'),D('2025-04-02'),1e6,.04,fixed_months=6,floating_months=6,pay_fixed=False)
    positions=[Position('receiver',swap,fixings={D('2024-09-30'):.041}),Position('expired',replace(swap,maturity=D('2024-12-02')))]
    e=ScenarioPricer(positions,d,p,keys=KEYS,channel='projection')
    np.testing.assert_array_equal(e.pnl(np.full((1,len(KEYS)),.01)),0)
    e=ScenarioPricer(setup_portfolio()[0],d,p,keys=KEYS)
    for i in range(len(KEYS)):
        direction=np.eye(len(KEYS))[i]*1e-6
        fd=(e.pnl(direction[None,:])-e.pnl(-direction[None,:]))[0]/2e-6
        np.testing.assert_allclose(fd,e.position_delta[:,i],rtol=1e-8,atol=1e-4)


@pytest.mark.parametrize('confidence,var,es',[(.5,2,3.2),(.8,3,4),(.9,4,4)])
def test_empirical_fractional_tail_hand_example(confidence,var,es):
    r,w=empirical_tail([0,1,2,3,4],confidence)
    assert r['var']==var;assert r['expected_shortfall']==pytest.approx(es)
    assert w.sum()==pytest.approx(1)


def test_ties_negative_losses_and_es_additivity():
    r,w=empirical_tail([1,2,2,2,4],.5)
    np.testing.assert_allclose(w,[0,.2,.2,.2,.4])
    assert r['expected_shortfall']==pytest.approx(2.8)
    r,_=empirical_tail([-5,-4,-3,-2],.5)
    assert r['var']==-4 and r['expected_shortfall']==-2.5
    losses=np.array([[1,4],[2,3],[3,2],[4,1.]])
    r=empirical_portfolio(losses,.75,['a','b'])
    assert r['var']==5 and r['expected_shortfall']==5
    assert r['es_allocation_error']==pytest.approx(0)
    assert [p['portfolio_es_contribution'] for p in r['positions']]==[2.5,2.5]


@pytest.mark.parametrize('confidence',[0,1,-.1,float('nan'),float('inf'),True])
def test_bad_confidences(confidence):
    with pytest.raises(ValueError):empirical_tail([1,2],confidence)


@pytest.mark.parametrize('losses',[[],[1],[1,float('nan')],[[1,2]], [1,float('inf')]])
def test_bad_loss_samples(losses):
    with pytest.raises(ValueError):empirical_tail(losses,.95)


def test_near_one_confidence_and_complete_cancellation():
    r,w=empirical_tail([1,2],np.nextafter(1.,0.))
    assert r['expected_shortfall']==2 and w.sum()==1
    x=np.array([[-10,10],[10,-10],[5,-5.]])
    r=empirical_portfolio(x,.95)
    assert r['var']==0 and r['expected_shortfall']==0


def test_gaussian_closed_form_horizon_covariance_and_euler_allocation():
    delta=np.array([[100,0],[0,200.]])
    cov=np.array([[.01,.005],[.005,.04]])
    r=gaussian_portfolio(delta,[.01,-.01],cov,.95,horizon=10)
    mean=10.;sigma=np.sqrt(10*(100+1600+200))
    assert r['loss_mean']==pytest.approx(mean)
    assert r['loss_standard_deviation']==pytest.approx(sigma)
    assert r['var']==pytest.approx(mean+sigma*norm.ppf(.95))
    assert r['expected_shortfall']==pytest.approx(mean+sigma*norm.pdf(norm.ppf(.95))/.05)
    assert sum(p['var_contribution'] for p in r['positions'])==pytest.approx(r['var'])
    assert sum(p['es_contribution'] for p in r['positions'])==pytest.approx(r['expected_shortfall'])
    cancel=gaussian_portfolio([[1,2],[-1,-2]],[0,0],cov,.99)
    assert cancel['var']==0 and cancel['expected_shortfall']==0


def test_covariance_singular_reproducible_draws_and_rejections():
    x=np.column_stack([np.arange(10),np.arange(10)])*.001
    a,meta=gaussian_draws(x,1000,7);b,_=gaussian_draws(x,1000,7)
    np.testing.assert_array_equal(a,b)
    np.testing.assert_allclose(a[:,0],a[:,1],atol=1e-10)
    assert meta['covariance_diagnostics']['numerical_rank']==1
    for cov in ([[1,2],[2,1]],[[1,0],[1,1]],[[float('nan')]]):
        with pytest.raises(ValueError):covariance_root(cov)
    for seed in (-1,True,1.5):
        with pytest.raises(ValueError):gaussian_draws(x,100,seed)
    _,cov,_,_=fit_gaussian([[1],[2],[3]],'sample')
    assert cov[0,0]==1


def test_historical_horizon_is_observed_sums_not_square_root():
    np.testing.assert_array_equal(horizon_changes([[1],[3],[-2],[5]],2),[[4],[1],[3]])
    with pytest.raises(ValueError):horizon_changes([[1],[2]],2)


def test_monte_carlo_zero_bond_matches_analytic_lognormal_loss_tail():
    bond=ZeroCouponBond(TODAY,D('2030-01-02'),1e6,'null','unadjusted')
    curve=DatedCurve(TODAY,FlatCurve(.04));engine=ScenarioPricer([Position('zero',bond)],curve,keys=[5])
    sigma=.003;t=(bond.maturity-TODAY).days/365;p=engine.base_values[0];confidence=.99
    z=norm.ppf(confidence);a=t*sigma
    expected_var=p*(1-np.exp(-a*z))
    expected_es=p*(1-np.exp(.5*a*a)*norm.sf(z+a)/(1-confidence))
    draws=np.random.default_rng(19).normal(0,sigma,(150000,1))
    r,_=empirical_tail(engine.losses(draws)[:,0],confidence)
    assert r['var']==pytest.approx(expected_var,rel=.015)
    assert r['expected_shortfall']==pytest.approx(expected_es,rel=.015)


def test_coverage_matches_published_mathworks_example():
    # Published transition table: n00=932,n01=53,n10=53,n11=4; n=1043, failures=57.
    flags=[False]*933
    for i in range(53):flags.extend([True]*(2 if i<4 else 1)+[False])
    r=coverage_tests(np.array(flags),.95)
    assert r['transition_counts']==[[932,53],[53,4]]
    assert r['kupiec_unconditional_coverage']['statistic']==pytest.approx(.46147,abs=5e-6)
    assert r['christoffersen_independence']['statistic']==pytest.approx(.25866,abs=5e-6)
    assert r['conditional_coverage']['p_value']==pytest.approx(.69763,abs=5e-6)


@pytest.mark.parametrize('flags',[[False]*250,[True]*250])
def test_coverage_boundary_no_fake_independence_pass(flags):
    r=coverage_tests(np.array(flags),.99)
    assert np.isfinite(r['kupiec_unconditional_coverage']['statistic'])
    assert r['christoffersen_independence'] is None and r['conditional_coverage'] is None


def test_coverage_ignores_transitions_across_gaps():
    r=coverage_tests(np.array([False,True,True,False]),.95,np.array([True,False,True]))
    assert r['transition_counts']==[[0,1],[1,0]]


def synthetic_panel():
    dates=tuple(TODAY+timedelta(days=i-40) for i in range(55))
    levels=.04+np.cumsum(np.random.default_rng(18).normal(0,.001,(55,1)),axis=0)
    return HistoryPanel(dates,np.array([5.]),levels,{})


def test_rolling_no_lookahead_and_exception_strictness():
    panel=synthetic_panel();b=ZeroCouponBond(TODAY,D('2030-01-02'),100,'null','unadjusted')
    e=ScenarioPricer([Position('zero',b)],DatedCurve(TODAY,FlatCurve(.04)),keys=[5])
    args=dict(start=TODAY+timedelta(days=1),end=TODAY+timedelta(days=6),lookback=20,confidences=[.95],simulations=1000,seed=3)
    original=rolling_backtest(e,panel,**args)
    changed=panel.levels.copy();changed[42:]+=.05
    altered=rolling_backtest(e,replace(panel,levels=changed),**args)
    first=original['rows'][:3];other=altered['rows'][:3]
    assert first==other
    for row in original['rows']:
        assert row['training_end']==row['forecast_as_of']<row['date']
        assert row['exception']==(row['realized_loss']>row['var'])
    assert original['forecast_count']==6
    with pytest.raises(ValueError):rolling_backtest(e,panel,TODAY,TODAY+timedelta(days=3),lookback=20)


def test_missing_data_never_filled_or_bridged():
    panel=synthetic_panel();levels=panel.levels.copy();levels[35]=np.nan;panel=replace(panel,levels=levels)
    with pytest.raises(ValueError,match='missing'):panel.window(TODAY,20)
    with pytest.raises(ValueError,match='missing'):panel.event(panel.dates[30],panel.dates[40],TODAY)
    with pytest.raises(ValueError):panel.event(panel.dates[40],panel.dates[41],TODAY)


def test_history_hash_duplicate_quality_and_calendar_gap(tmp_path):
    path=tmp_path/'history.csv';cal=tmp_path/'calendar';cal.mkdir()
    (cal/'2025.json').write_text(json.dumps(['2025-01-02','2025-01-03','2025-01-06','2025-01-07']))
    rows=[['v','2025-01-02',60,.04,'valid','decimal','par_yield'],['v','2025-01-06',60,.041,'valid','decimal','par_yield'],['v','2025-01-07',60,.042,'valid','decimal','par_yield']]
    def write():
        with path.open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['dataset_id','observed_on','tenor_months','rate','quality_status','unit','quote_type']);w.writerows(rows)
        return hashlib.sha256(path.read_bytes()).hexdigest()
    digest=write();panel=load_history(path,[5],expected_sha256=digest,calendar_dir=cal)
    assert panel.provenance['incomplete_dates']==['2025-01-03']
    assert np.isnan(panel.changes()[:2]).all()
    with pytest.raises(ValueError,match='SHA256'):load_history(path,[5],expected_sha256='bad',calendar_dir=cal)
    rows.append(rows[-1]);digest=write()
    with pytest.raises(ValueError,match='Duplicate'):load_history(path,[5],expected_sha256=digest,calendar_dir=cal)


def test_forecast_horizons_methods_and_es_order():
    positions,d,p=setup_portfolio();engine=ScenarioPricer(positions,d,p,keys=KEYS)
    changes=np.random.default_rng(8).normal(0,.001,(250,len(KEYS)))
    r,_=forecast(engine,changes,[.95,.99],horizon=10,simulations=2000)
    assert len(r['models'])==6
    for model in r['models']:
        assert model['expected_shortfall']>=model['var']
        assert model['horizon_observations']==10
    historical=[m for m in r['models'] if m['method']=='historical']
    assert historical[0]['observations']==241


def test_pricer_rejects_wrong_dimension_and_nonfinite_draws():
    positions,d,p=setup_portfolio();e=ScenarioPricer(positions,d,p,keys=KEYS)
    for shocks in ([[1]],[[np.nan]*5],[[1e6]*5]):
        with pytest.raises(ValueError):e.pnl(shocks)
    with pytest.raises(ValueError):ScenarioPricer([positions[0],replace(positions[1],currency='EUR')],d,p,keys=KEYS)


def test_sample_mean_policy_and_horizon_scaling():
    changes=np.array([[.01,.02],[.02,.01],[.03,.04]])
    mean,cov,_,_=fit_gaussian(changes,'sample')
    np.testing.assert_allclose(mean,changes.mean(axis=0))
    zero,_,_,_=fit_gaussian(changes,'zero');np.testing.assert_array_equal(zero,0)
    one=gaussian_portfolio([[100,200]],mean,cov,.99,1)
    ten=gaussian_portfolio([[100,200]],mean,cov,.99,10)
    assert ten['loss_mean']==pytest.approx(10*one['loss_mean'])
    assert ten['loss_standard_deviation']==pytest.approx(np.sqrt(10)*one['loss_standard_deviation'])
    with pytest.raises(ValueError):fit_gaussian(changes,'unknown')


@pytest.mark.parametrize('horizon',[0,-1,1.5,True])
def test_invalid_holding_period_rejected(horizon):
    with pytest.raises(ValueError):gaussian_portfolio([[1]],[0],[[1]],.95,horizon)


def test_cli_delivers_reports_without_database_or_overwrite(tmp_path):
    from fi_platform.cli import main
    from fi_platform.market_risk.service import run_request,market_request
    root=Path(__file__).resolve().parents[1];base=root/'config/market_risk'
    r=json.loads((base/'study.json').read_text());r['portfolio']=str(base/'portfolio.json')
    r['history']['csv']=str((base/r['history']['csv']).resolve())
    r['history']['calendar_dir']=str((base/r['history']['calendar_dir']).resolve())
    r['simulations']=500;r['backtest']={'start':'2025-01-03','end':'2025-01-07','simulations':500}
    path=tmp_path/'request.json';path.write_text(json.dumps(r));out=tmp_path/'study'
    assert main(['--data-dir',str(tmp_path/'no-db'),'market-risk','--request',str(path),'--output',str(out)])==0
    report=json.loads((out/'report.json').read_text())
    assert report['backtest']['forecast_count']==3
    assert not (tmp_path/'no-db').exists()
    assert (out/'model_comparison.csv').exists() and (out/'rolling_backtest.csv').exists()
    with pytest.raises(ValueError,match='exists'):run_request(path,out)
    r['history']['mapping']='silently_assume_zero'
    with pytest.raises(ValueError,match='mapping'):market_request(r,tmp_path)


def test_adverse_stress_exact_aggregation_and_historical_cutoff():
    positions,d,p=setup_portfolio();engine=ScenarioPricer(positions,d,p,keys=KEYS)
    moves=np.array([[.02]*5,[-.01]*5,[-.01,-.005,0,.005,.01]])
    pnl=engine.pnl(moves)
    for i,position in enumerate(positions):
        one=ScenarioPricer([position],d,p,keys=KEYS)
        np.testing.assert_allclose(one.pnl(moves)[:,0],pnl[:,i],atol=1e-9)
    panel=synthetic_panel()
    with pytest.raises(ValueError):panel.event(TODAY,TODAY+timedelta(days=2),TODAY)


def test_backtest_skips_missing_training_and_preserves_gap_evidence():
    panel=synthetic_panel();levels=panel.levels.copy();levels[42]=np.nan;panel=replace(panel,levels=levels)
    b=ZeroCouponBond(TODAY,D('2030-01-02'),100,'null','unadjusted')
    engine=ScenarioPricer([Position('zero',b)],DatedCurve(TODAY,FlatCurve(.04)),keys=[5])
    result=rolling_backtest(engine,panel,TODAY+timedelta(days=1),TODAY+timedelta(days=10),lookback=2,simulations=100,confidences=[.95])
    assert len(result['skipped_dates'])==4
    assert result['forecast_count']==6
