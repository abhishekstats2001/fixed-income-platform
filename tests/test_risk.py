from dataclasses import replace
from datetime import date
from math import exp
import json
from pathlib import Path
import numpy as np
import pytest
import QuantLib as ql
from fi_platform.pricing import (FixedRateBond,ZeroCouponBond,ScheduleSpec,FlatCurve,DatedCurve,
    VanillaSwap,price_bond,price_swap)
from fi_platform.pricing.dates import qdate,qschedule,day_counter,calendar,convention
from fi_platform.risk import (yield_risk,yield_scenario,bond_curve_risk,bond_curve_scenario,
    Position,portfolio_risk,shifted,scenario_shifts,central_risk)
from fi_platform.risk.shocks import weights
from fi_platform.risk.service import risk_request,run_request

D=date.fromisoformat
TODAY=D('2025-01-02');KEYS=(.25,1.,3.,5.,10.)

def coupon_bond():
    return FixedRateBond(ScheduleSpec(D('2024-01-15'),D('2030-01-15'),6,'weekends','following'),.045)

def qbond(b):
    s=b.schedule
    return ql.FixedRateBond(0,b.face,qschedule(s),[b.coupon],day_counter(b.day_count,s),
        convention(s.payment_roll),100,qdate(s.start),calendar(s.calendar))

@pytest.mark.parametrize('compounding',['periodic','continuous','simple'])
@pytest.mark.parametrize('rate',[-.01,0.,.05])
def test_zero_closed_form(compounding,rate):
    b=ZeroCouponBond(TODAY,D('2030-01-02'),calendar='null',payment_roll='unadjusted')
    t=(b.maturity-TODAY).days/365
    r=yield_risk(b,TODAY,rate,compounding=compounding)
    if compounding=='periodic':duration=t/(1+rate/2);convexity=t*(t+.5)/(1+rate/2)**2
    elif compounding=='continuous':duration=t;convexity=t*t
    else:duration=t/(1+rate*t);convexity=2*t*t/(1+rate*t)**2
    assert r['modified_duration']==pytest.approx(duration)
    assert r['convexity']==pytest.approx(convexity)
    assert r['pv_weighted_time_years']==pytest.approx(t)
    assert r['pv01_signed']==-r['dv01']
    assert r['exact_up_1bp_pnl']<0<r['dv01']
    assert abs(r['dv01_fd_error'])<1e-7

@pytest.mark.parametrize('rate',[-.02,.04])
@pytest.mark.parametrize('basis,qdc',[('ACT/365F',ql.Actual365Fixed()),('ACT/360',ql.Actual360())])
@pytest.mark.parametrize('frequency,qfreq',[(1,ql.Annual),(2,ql.Semiannual),(4,ql.Quarterly),(12,ql.Monthly)])
def test_quantlib_analytical_yield_greeks(rate,basis,qdc,frequency,qfreq):
    b=coupon_bond();settle=D('2025-03-20')
    r=yield_risk(b,settle,rate,frequency=frequency,basis=basis)
    qb=qbond(b);ir=ql.InterestRate(rate,qdc,ql.Compounded,qfreq)
    assert r['macaulay_duration_years']==pytest.approx(ql.BondFunctions.duration(qb,ir,ql.Duration.Macaulay,qdate(settle)),abs=1e-10)
    assert r['modified_duration']==pytest.approx(ql.BondFunctions.duration(qb,ir,ql.Duration.Modified,qdate(settle)),abs=1e-10)
    assert r['convexity']==pytest.approx(ql.BondFunctions.convexity(qb,ir,qdate(settle)),abs=1e-9)

def test_yield_fd_convergence_and_face_scaling():
    b=coupon_bond()
    errors=[abs(yield_risk(b,TODAY,.04,bump_bps=h)['dv01_fd_error']) for h in (10,5,1)]
    assert errors[0]>errors[1]>errors[2] and errors[2]<1e-8
    r=yield_risk(b,TODAY,.04);big=yield_risk(replace(b,face=1e6),TODAY,.04)
    assert big['dv01']==pytest.approx(10000*r['dv01'])
    assert big['modified_duration']==pytest.approx(r['modified_duration'])
    assert big['dv01_per_100']==pytest.approx(r['dv01'])
    s=yield_scenario(b,TODAY,.04,10)
    assert abs(s['second_order_error'])<abs(s['first_order_pnl']-s['exact_pnl'])/100

def test_stub_and_end_of_month_yield_greeks():
    for spec in (ScheduleSpec(D('2024-02-29'),D('2030-02-28'),6,'weekends','following',end_of_month=True),
                 ScheduleSpec(D('2024-03-01'),D('2030-01-15'),6,'weekends','following',first_coupon=D('2025-01-15'))):
        b=FixedRateBond(spec,.06)
        r=yield_risk(b,TODAY,.035)
        expected=ql.BondFunctions.convexity(qbond(b),.035,ql.Actual365Fixed(),ql.Compounded,ql.Semiannual,qdate(TODAY))
        assert r['convexity']==pytest.approx(expected,abs=1e-9)

def test_hat_partition_knots_tails_and_immutable_curve():
    t=np.array([0,.1,.25,.7,1,2,3,5,7,10,20])
    w=weights(t,KEYS)
    np.testing.assert_allclose(w.sum(axis=1),1,atol=1e-15)
    np.testing.assert_allclose(weights(KEYS,KEYS),np.eye(len(KEYS)))
    np.testing.assert_array_equal(w[0],w[2]);np.testing.assert_array_equal(w[-1],w[-2])
    c=DatedCurve(TODAY,FlatCurve(.04));moves=np.ones(len(KEYS))*25
    bumped=shifted(c,KEYS,moves);moves[:]=99
    np.testing.assert_allclose(bumped.curve.zero_rate(t),.0425)
    assert c.curve.zero_rate(5)==.04
    with pytest.raises(ValueError):bumped.curve.zero_rate(101)

@pytest.mark.parametrize('keys',[[],[1,1],[2,1],[0,1],[-1,2],[1,float('nan')],[[1,2]]])
def test_bad_grids_rejected(keys):
    with pytest.raises(ValueError):weights([1],keys)

@pytest.mark.parametrize('bump',[0,-1,float('inf'),float('nan'),1e-300,1e300])
def test_bad_bumps_rejected(bump):
    with pytest.raises(ValueError):central_risk(lambda x:100*exp(-5*x),bump)

def test_bad_shocks_horizon_and_domain():
    c=DatedCurve(TODAY,FlatCurve(.04,max_time=5))
    for keys,moves in [([1,10],[0,0]),([1,2],[1]),([1,2],[0,float('inf')])]:
        with pytest.raises(ValueError):shifted(c,keys,moves)
    b=coupon_bond()
    with pytest.raises(ValueError):yield_risk(b,TODAY,-2)
    with pytest.raises(ValueError):yield_risk(b,D('2040-01-01'),.04)

def test_curve_settlement_ratio_analytic_buckets_and_hessian():
    c=DatedCurve(TODAY,FlatCurve(-.01));settle=D('2025-06-02');b=coupon_bond()
    r=bond_curve_risk(b,settle,c,keys=KEYS)
    assert abs(r['analytic_key_dv01_sum_error'])<1e-13
    assert max(abs(k['dv01_fd_error']) for k in r['key_rates'])<1e-8
    h=np.array(r['key_rate_hessian'])
    np.testing.assert_allclose(h,h.T,atol=1e-10)
    assert np.linalg.eigvalsh(h).min()>-1e-10
    assert h.sum()==pytest.approx(r['parallel']['gamma_per_decimal_rate_squared'])
    # Settlement normalization creates an offset exposure in early buckets.
    assert r['key_rates'][0]['dv01']<0
    s=bond_curve_scenario(b,settle,c,KEYS,scenario_shifts(KEYS,'steepener',10))
    assert abs(s['second_order_error'])<abs(s['first_order_pnl']-s['exact_pnl'])/50

def test_quantlib_full_curve_repricing_bucket_dv01():
    b=coupon_bond();settle=D('2025-03-20');c=DatedCurve(TODAY,FlatCurve(.04));r=bond_curve_risk(b,settle,c,keys=KEYS)
    dates=sorted({TODAY,settle}|{f.payment for f in b.cashflows() if f.payment>TODAY})
    qb=qbond(b)
    for i,row in enumerate(r['key_rates']):
        prices=[]
        for sign in (1,-1):
            curve=shifted(c,KEYS,np.eye(len(KEYS))[i]*sign)
            qc=ql.DiscountCurve([qdate(d) for d in dates],[curve.discount(d) for d in dates],ql.Actual365Fixed())
            prices.append(ql.BondFunctions.cleanPrice(qb,qc,qdate(settle)))
        assert row['finite_difference_dv01']==pytest.approx((prices[1]-prices[0])/2,abs=1e-10)

def test_scenario_definitions():
    a=scenario_shifts(KEYS,'steepener',25);b=scenario_shifts(KEYS,'flattener',25)
    assert a[0]==-25 and a[-1]==25
    np.testing.assert_array_equal(a,-b)
    np.testing.assert_array_equal(scenario_shifts(KEYS,'parallel',0),np.zeros(len(KEYS)))
    with pytest.raises(ValueError):scenario_shifts([1],'steepener',25)

def sample_portfolio():
    return [Position('bond',replace(coupon_bond(),face=1e6)),
        Position('payer',VanillaSwap(D('2025-01-06'),D('2030-01-06'),1e6,.04))]

def test_portfolio_curve_channels_aggregation_and_scenarios():
    c=DatedCurve(TODAY,FlatCurve(.035));p=DatedCurve(TODAY,FlatCurve(.045))
    positions=sample_portfolio()
    r=portfolio_risk(positions,c,p,keys=KEYS,scenarios=[{'name':'up','shifts_bps':[10]*5},{'name':'twist','shifts_bps':[-10,-5,0,5,10]}])
    for channel in r['channels'].values():
        assert abs(channel['aggregation_error'])<1e-8
        assert max(map(abs,channel['key_aggregation_errors']))<1e-8
    assert r['positions'][0]['channels']['projection']['parallel']['dv01']==0
    assert r['positions'][1]['channels']['projection']['parallel']['dv01']<0
    assert abs(r['joint_decomposition_dv01_error'])<.001
    for s in r['scenarios']:
        assert s['exact_pnl']==pytest.approx(sum(p['pnl'] for p in s['positions']))
    up=r['scenarios'][0]
    assert abs(up['second_order_parallel_pnl']-up['exact_pnl'])<abs(up['first_order_pnl']-up['exact_pnl'])
    assert r['scenarios'][1]['second_order_parallel_pnl'] is None

def test_signed_cancellation_zero_npv_and_scaling():
    c=DatedCurve(TODAY,FlatCurve(.04));b=coupon_bond()
    r=portfolio_risk([Position('long',b),Position('short',b,-1)],c,keys=(1,5))
    assert r['net_value']==0
    assert r['channels']['joint']['parallel']['dv01']==0
    assert r['gross_absolute_value']>0
    assert 'duration' not in r
    one=portfolio_risk([Position('one',b)],c,keys=(1,5))
    short=portfolio_risk([Position('short',b,-3)],c,keys=(1,5))
    assert short['channels']['joint']['parallel']['dv01']==pytest.approx(-3*one['channels']['joint']['parallel']['dv01'])
    swap=sample_portfolio()[1].instrument
    fair=price_swap(swap,c)['fair_fixed_rate']
    par=portfolio_risk([Position('par',replace(swap,fixed_rate=fair))],c,keys=(1,5))
    assert abs(par['net_value'])<1e-7
    assert abs(par['channels']['joint']['parallel']['dv01'])>100

def test_portfolio_rejections_and_fixing_requirement():
    c=DatedCurve(TODAY,FlatCurve(.04));b=coupon_bond()
    for positions in ([],[Position('x',b),Position('x',b)],
                      [Position('x',b,currency='USD'),Position('y',b,currency='EUR')],
                      [Position('x',b,settlement=D('2025-01-03'))]):
        with pytest.raises(ValueError):portfolio_risk(positions,c,keys=(1,5))
    seasoned=VanillaSwap(D('2024-10-02'),D('2026-10-02'),1e6,.04)
    with pytest.raises(ValueError,match='fixing'):portfolio_risk([Position('s',seasoned)],c,keys=(1,5))
    with pytest.raises(ValueError):portfolio_risk([Position('b',b)],c,DatedCurve(D('2025-01-03'),FlatCurve(.04)),keys=(1,5))

def test_json_cli_exclusive_output_and_no_database(tmp_path):
    from fi_platform.cli import main
    request={'kind':'bond','instrument':{'type':'zero','issue':'2025-01-02','maturity':'2030-01-02'},
        'settlement':'2025-01-02','discount_curve':{'kind':'flat','reference_date':'2025-01-02','rate':.04},
        'key_tenors_years':[1,5,10],'scenarios':[{'name':'up','shape':'parallel','magnitude_bps':25}]}
    source=tmp_path/'request.json';source.write_text(json.dumps(request));out=tmp_path/'report.json'
    assert main(['--data-dir',str(tmp_path/'no-db'),'risk','--request',str(source),'--output',str(out)])==0
    assert not (tmp_path/'no-db').exists()
    result=json.loads(out.read_text());assert result['module']=='M4' and result['result']['yield_source']=='implied by curve price'
    with pytest.raises(ValueError,match='exists'):run_request(source,out)
    with pytest.raises(ValueError):risk_request({**request,'unknown':True})
    with pytest.raises(ValueError):risk_request({**request,'projection_curve':request['discount_curve']})
    with pytest.raises(ValueError):risk_request({**request,'scenarios':[{'name':'bad','shifts_bps':[0,0,0],'shape':'parallel'}]})

def test_fixed_historical_coupon_has_no_projection_risk_and_receiver_sign():
    c=DatedCurve(TODAY,FlatCurve(.04))
    swap=VanillaSwap(D('2024-10-02'),D('2025-04-02'),1e6,.04,fixed_months=6,floating_months=6)
    fixings={D('2024-09-30'):.041}
    r=portfolio_risk([Position('payer',swap,fixings=fixings),Position('receiver',replace(swap,pay_fixed=False),fixings=fixings)],c,keys=(.25,1))
    assert r['net_value']==0
    assert r['positions'][0]['channels']['projection']['parallel']['dv01']==0
    assert r['channels']['joint']['parallel']['dv01']==0

def test_risk_bridge_keeps_rejected_m2_curve_blocked():
    root=Path(__file__).resolve().parents[1]
    request={'kind':'bond','discount_curve':{'kind':'m2_study','report':'artifacts/completion/curves/2022-12-30.json'},
        'instrument':{'type':'zero','issue':'2022-01-01','maturity':'2025-01-01'},'settlement':'2022-12-30'}
    with pytest.raises(ValueError,match='no eligible|rejected'):risk_request(request,root)

@pytest.mark.parametrize('name',['bond','portfolio','treasury_research_bond'])
def test_saved_risk_configs(name):
    path=Path(__file__).resolve().parents[1]/f'config/risk/{name}.json'
    r=risk_request(json.loads(path.read_text()),path.parent)
    assert r['status']=='completed' and r['live_risk_approved'] is False
    assert len(r['result']['scenarios'])>=4
