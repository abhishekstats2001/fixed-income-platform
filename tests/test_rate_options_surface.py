from dataclasses import replace
from datetime import date,timedelta
import numpy as np
import pytest
from fi_platform.pricing.rate_options import Caplet,EuropeanSwaption,caplets_from_schedule,caplet_black,swaption_black,model_price,model_sensitivities,gaussian_exchange
from fi_platform.pricing.dates import ScheduleSpec,year_fraction
from fi_platform.pricing.swaps import VanillaSwap,price_swap
from fi_platform.pricing.curves import DatedCurve,FlatCurve
from fi_platform.short_rates import Vasicek,CIR,HullWhite,SmoothDiscountCurve,ModelCurve
from fi_platform.pricing.volatility_surface import VolatilitySurface
from fi_platform.validation.options_reference import gaussian_rate_option_integral

TODAY=date(2026,11,16)
START=TODAY+timedelta(days=365);END=TODAY+timedelta(days=730)
CURVE=SmoothDiscountCurve([0,5,30],np.exp(-.03*np.array([0,5,30])),'synthetic://flat')


def swaption(pay=True):
    swap=VanillaSwap(START,TODAY+timedelta(days=365*6),1.,.035,fixed_months=12,floating_months=6,calendar='null',roll='unadjusted',fixing_lag=0,pay_fixed=pay)
    return EuropeanSwaption(START,swap)


def test_dated_black_parity_fixings_and_dual_curves():
    d=DatedCurve(TODAY,FlatCurve(.03));p=DatedCurve(TODAY,FlatCurve(.04));cap=Caplet(START-timedelta(days=2),START,END,END,.035)
    a=caplet_black(cap,d,.2,p);b=caplet_black(replace(cap,kind='floorlet'),d,.2,p)
    assert a['price']-b['price']==pytest.approx(cap.accrual*d.discount(END)*(a['forward']-cap.strike))
    schedule=ScheduleSpec(START,END,months=6,calendar='null',payment_roll='unadjusted')
    assert len(caplets_from_schedule(schedule,.03,fixing_lag=2))==2
    old=replace(cap,fixing=TODAY)
    with pytest.raises(ValueError):caplet_black(old,d,.2)
    fixed=caplet_black(old,d,.2,fixings={TODAY:.05})
    assert fixed['price']==pytest.approx(cap.accrual*d.discount(END)*(.05-cap.strike))
    expired=Caplet(TODAY-timedelta(days=400),TODAY-timedelta(days=365),TODAY,TODAY,.03)
    assert caplet_black(expired,d,.2)['price']==0
    with pytest.raises(ValueError):caplet_black(replace(cap,strike=-.01),d,.2)
    payer=swaption_black(swaption(),d,.2);receiver=swaption_black(swaption(False),d,.2)
    assert payer['price']-receiver['price']==pytest.approx(price_swap(swaption().swap,d)['npv'])


@pytest.mark.parametrize('model',[Vasicek(.4,.04,.015,'Q'),HullWhite(.2,.012,CURVE,'Q')])
@pytest.mark.parametrize('kind',['caplet','floorlet'])
def test_gaussian_caplet_exchange_against_integrated_payoff(model,kind):
    rate=.03;instrument=Caplet(START-timedelta(days=2),START,END,END,.035,kind=kind)
    expiry=(instrument.fixing-TODAY).days/365;alpha=instrument.accrual;sign=1 if kind=='caplet' else -1
    def payoff(r):return max(sign*(model.bond(expiry,1.,r)-(1+alpha*instrument.strike)*model.bond(expiry,2.,r)),0.)
    reference=gaussian_rate_option_integral(model,rate,expiry,payoff)
    result=model_price(instrument,TODAY,model,rate)
    assert result['price']==pytest.approx(reference,abs=3e-9)
    mc=model_price(instrument,TODAY,model,rate,'conditional_mc',paths=50000,steps=1,seed=29)
    assert abs(mc['price']-reference)<5*mc['standard_error']


@pytest.mark.parametrize('model',[Vasicek(.4,.04,.015,'Q'),HullWhite(.2,.012,CURVE,'Q')])
@pytest.mark.parametrize('pay',[True,False])
def test_jamshidian_mc_and_parity(model,pay):
    instrument=swaption(pay);rate=.03;result=model_price(instrument,TODAY,model,rate)
    assert abs(result['root_residual'])<1e-10
    mc=model_price(instrument,TODAY,model,rate,'conditional_mc',paths=60000,steps=1,seed=71)
    assert abs(result['price']-mc['price'])<5*mc['standard_error']
    other=model_price(swaption(not pay),TODAY,model,rate)['price']
    curve=DatedCurve(TODAY,ModelCurve(model,rate,10))
    assert result['price']-other==pytest.approx(price_swap(instrument.swap,curve)['npv'],abs=1e-10)
    risk=model_sensitivities(instrument,TODAY,model,rate)
    assert np.isfinite(risk['dP_dr0']) and np.isfinite(risk['dP_dsigma'])


def test_cir_conditional_mc_and_supported_method_boundaries():
    model=CIR(.6,.04,.12,'Q');cap=Caplet(START,START,END,END,.03)
    result=model_price(cap,TODAY,model,.03,'conditional_mc',paths=6000,steps=128)
    assert result['price']>0 and result['integration']=='trapezoid_biased'
    sw=model_price(swaption(),TODAY,model,.03,'conditional_mc',paths=6000,steps=128)
    assert sw['price']>0 and sw['standard_error']>0
    with pytest.raises(ValueError):model_price(cap,TODAY,model,.03,'analytic')
    with pytest.raises(ValueError):model_price(cap,TODAY,replace(model,measure='P'),.03,'conditional_mc')
    hw=HullWhite(.2,.012,CURVE,'Q');lagged=replace(cap,payment=END+timedelta(days=2))
    with pytest.raises(ValueError):model_price(lagged,TODAY,hw,.03)
    assert model_price(lagged,TODAY,hw,.03,'conditional_mc',paths=1000,steps=1)['price']>0
    with pytest.raises(ValueError):model_price(EuropeanSwaption(START,replace(swaption().swap,fixed_rate=-.01)),TODAY,hw,.03)
    with pytest.raises(ValueError):EuropeanSwaption(START+timedelta(days=1),swaption().swap)


@pytest.mark.parametrize('method',['linear','pchip'])
def test_surface_reproduction_and_diagnostics(method):
    t=np.array([.25,.5,1.,2.]);k=np.array([70,85,100,115,130]);v=np.full((4,5),.2)
    surface=VolatilitySurface(t,k,v,100,.03,'synthetic://flat')
    for ti in t:
        for ki in k:assert surface.volatility(ti,ki,method)==pytest.approx(.2)
    assert surface.volatility(.75,103,method)==pytest.approx(.2)
    assert surface.diagnostics(method)['status']=='passed'
    with pytest.raises(ValueError):surface.volatility(3,100)
    assert surface.volatility(3,150,method,'flat_vol')==pytest.approx(.2)
    assert surface.price(1,100)>0
    with pytest.raises(ValueError):surface.vols[0,0]=.8


def test_surface_reports_bad_quotes_and_rejects_domains():
    t=[.5,1.,2.];k=[80.,100.,120.];vol=np.array([[.4,.4,.4],[.2,.2,.2],[.1,.1,.1]])
    surface=VolatilitySurface(t,k,vol,100,label='synthetic://bad-calendar')
    result=surface.diagnostics();assert result['status']=='failed' and result['quotes']['calendar_violations']>0
    bad=VolatilitySurface(t,k,[[.01,.8,.01]]*3,100,label='synthetic://bad-strike')
    assert bad.diagnostics()['status']=='failed'
    with pytest.raises(ValueError):VolatilitySurface(t,k,np.full((3,3),-.1),100,label='bad')
    with pytest.raises(ValueError):surface.volatility(1,100,'cubic_unbounded')


@pytest.mark.parametrize('pay',[True,False])
def test_dated_swaption_quantlib_black_and_hull_white(pay):
    import QuantLib as ql
    from fi_platform.pricing.dates import qdate,qschedule
    instrument=swaption(pay);s=instrument.swap;old=ql.Settings.instance().evaluationDate
    try:
        ql.Settings.instance().evaluationDate=qdate(TODAY)
        handle=ql.YieldTermStructureHandle(ql.FlatForward(qdate(TODAY),.03,ql.Actual365Fixed()))
        index=ql.IborIndex('Phase2SyntheticSwap',ql.Period(6,ql.Months),0,ql.USDCurrency(),ql.NullCalendar(),ql.Unadjusted,False,ql.Actual360(),handle)
        swap=ql.VanillaSwap(ql.VanillaSwap.Payer if pay else ql.VanillaSwap.Receiver,1.,qschedule(s.schedule(True)),s.fixed_rate,
                            ql.Thirty360(ql.Thirty360.EurobondBasis),qschedule(s.schedule(False)),index,0.,ql.Actual360(),ql.Unadjusted)
        option=ql.Swaption(swap,ql.EuropeanExercise(qdate(instrument.expiry)))
        option.setPricingEngine(ql.BlackSwaptionEngine(handle,ql.QuoteHandle(ql.SimpleQuote(.2)),ql.Actual365Fixed()))
        assert swaption_black(instrument,DatedCurve(TODAY,FlatCurve(.03)),.2)['price']==pytest.approx(option.NPV(),abs=1e-10)
        option.setPricingEngine(ql.JamshidianSwaptionEngine(ql.HullWhite(handle,.2,.012)))
        model=HullWhite(.2,.012,CURVE,'Q');own=model_price(instrument,TODAY,model,.03)
        # QuantLib Jamshidian uses a 1e-8 root-rate tolerance; propagate that
        # through the bond strikes instead of demanding more precision than its solver.
        from fi_platform.pricing.dates import build_schedule
        from fi_platform.short_rates.contracts import loading
        periods=build_schedule(s.schedule(True));coeff=np.array([s.fixed_rate*year_fraction(p.start,p.end,s.fixed_day_count) for p in periods]);coeff[-1]+=1
        b=np.array([loading(model.a,(p.payment-instrument.expiry).days/365) for p in periods])
        root_error_budget=1e-8*model.bond(0,1.,.03)*np.dot(coeff*np.array(own['bond_strikes']),b)
        assert own['price']==pytest.approx(option.NPV(),abs=root_error_budget+1e-10)
    finally:ql.Settings.instance().evaluationDate=old


@pytest.mark.parametrize('kind',['caplet','floorlet'])
def test_caplet_quantlib_engines(kind):
    import QuantLib as ql
    from fi_platform.pricing.dates import qdate,qschedule
    # Calendar-year dates align the index tenor and coupon end exactly.
    start=date(2027,11,16);end=date(2028,11,16);instrument=Caplet(start,start,end,end,.035,kind=kind)
    old=ql.Settings.instance().evaluationDate
    try:
        ql.Settings.instance().evaluationDate=qdate(TODAY)
        handle=ql.YieldTermStructureHandle(ql.FlatForward(qdate(TODAY),.03,ql.Actual365Fixed()))
        # AnalyticCapFloorEngine exercises at accrual start; align to zero lag.
        # Two-day fixing lag is independently checked by conditional integration above.
        index=ql.IborIndex('Phase2SyntheticCap',ql.Period(12,ql.Months),0,ql.USDCurrency(),ql.NullCalendar(),ql.Unadjusted,False,ql.Actual360(),handle)
        leg=ql.IborLeg([1.],qschedule(ScheduleSpec(start,end,12,'null','unadjusted')),index,ql.Actual360(),ql.Unadjusted)
        option=ql.Cap(leg,[.035]) if kind=='caplet' else ql.Floor(leg,[.035])
        option.setPricingEngine(ql.BlackCapFloorEngine(handle,ql.QuoteHandle(ql.SimpleQuote(.2)),ql.Actual365Fixed()))
        assert caplet_black(instrument,DatedCurve(TODAY,FlatCurve(.03)),.2)['price']==pytest.approx(option.NPV(),abs=1e-10)
        option.setPricingEngine(ql.AnalyticCapFloorEngine(ql.HullWhite(handle,.2,.012)))
        assert model_price(instrument,TODAY,HullWhite(.2,.012,CURVE,'Q'),.03)['price']==pytest.approx(option.NPV(),abs=1e-9)
    finally:ql.Settings.instance().evaluationDate=old


def test_cir_pde_reference_semigroup_and_grid_convergence():
    from fi_platform.validation.options_reference import cir_discounted_payoff_pde
    m=CIR(.6,.04,.12,'Q');truth=m.bond(0,2,.03)
    results=[cir_discounted_payoff_pde(m,.03,1,lambda r:m.bond(1,2,r),grid_points=n,time_steps=2*n)['price'] for n in (201,401,801)]
    assert abs(results[-1]-truth)<3e-6
    assert abs(results[-1]-truth)<abs(results[0]-truth)
    cap=Caplet(START,START,END,END,.035)
    payoff=lambda r:max(1-(1+cap.accrual*cap.strike)*m.bond(1,2,r),0.)
    reference=cir_discounted_payoff_pde(m,.03,1,payoff,grid_points=801,time_steps=1600)['price']
    mc=model_price(cap,TODAY,m,.03,'conditional_mc',paths=20000,steps=128,seed=71)
    assert abs(mc['price']-reference)<5*mc['standard_error']+2e-5


def test_derivatives_cli_service_and_report_provenance(tmp_path):
    import json
    from pathlib import Path
    from fi_platform.cli import main
    from fi_platform.pricing.options.service import run_request
    config=json.loads(Path('config/options/synthetic_study.json').read_text());config['paths']=100
    request=tmp_path/'request.json';request.write_text(json.dumps(config));out=tmp_path/'study'
    assert main(['derivatives','--request',str(request),'--output',str(out)])==0
    report=json.loads((out/'report.json').read_text())
    assert report['status']=='completed' and len(report['monte_carlo'])==72
    assert report['source_hashes'] and all(d['status']=='passed' for d in report['surface_diagnostics'].values())
    assert main(['derivatives','--request',str(request),'--output',str(out)])==1
    config['data_label']='live';request.write_text(json.dumps(config))
    with pytest.raises(ValueError):run_request(request,tmp_path/'invalid')


def test_mc_finite_bump_sensitivity_reports_sampling_error():
    from fi_platform.pricing.rate_options import model_mc_sensitivity
    cap=Caplet(START,START,END,END,.035);model=HullWhite(.2,.012,CURVE,'Q');h=.002
    estimate=model_mc_sensitivity(cap,TODAY,model,.03,'initial_rate',h,paths=30000,steps=1,seed=17)
    exact=(model_price(cap,TODAY,model,.03+h)['price']-model_price(cap,TODAY,model,.03-h)['price'])/(2*h)
    assert abs(estimate['sensitivity']-exact)<5*estimate['standard_error']
    assert estimate['independent_seeds']==[17,18]
    with pytest.raises(ValueError):model_mc_sensitivity(cap,TODAY,CIR(.6,.04,.12,'Q'),.001,'initial_rate',.002)
