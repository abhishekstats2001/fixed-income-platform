from dataclasses import replace
from datetime import date
from math import exp
import pytest
import QuantLib as ql
from fi_platform.pricing import (ScheduleSpec,build_schedule,FixedRateBond,ZeroCouponBond,
    FlatCurve,DatedCurve,price_bond,price_from_yield,yield_to_maturity,VanillaSwap,price_swap)
from fi_platform.pricing.dates import year_fraction,qdate,qschedule,calendar,convention,day_counter

D=date.fromisoformat


def bond_spec(**changes):
    return replace(ScheduleSpec(D('2024-01-15'),D('2029-01-15'),calendar='null',payment_roll='unadjusted'),**changes)


def test_literal_end_of_month_schedule_and_leap_year():
    spec=ScheduleSpec(D('2023-08-31'),D('2024-08-31'),3,'weekends','following',end_of_month=True)
    periods=build_schedule(spec)
    assert [p.end for p in periods]==list(map(D,['2023-11-30','2024-02-29','2024-05-31','2024-08-31']))
    assert periods[-1].payment==D('2024-09-02')
    assert year_fraction(D('2023-08-31'),D('2024-02-29'),'ACT/ACT-ICMA',replace(spec,months=6))==.5


def test_modified_following_and_short_last_stub():
    spec=ScheduleSpec(D('2025-01-31'),D('2025-09-10'),3,'weekends','modified_following',rule='forward',end_of_month=True)
    p=build_schedule(spec)
    assert [x.end for x in p]==list(map(D,['2025-04-30','2025-07-31','2025-09-10']))
    spec=replace(spec,end=D('2025-08-31'),rule='backward')
    assert build_schedule(spec)[-1].payment==D('2025-08-29')


@pytest.mark.parametrize('basis,expected',[('ACT/365F',181/365),('ACT/360',181/360),('30E/360',.5)])
def test_hand_day_counts(basis,expected):
    assert year_fraction(D('2025-01-01'),D('2025-07-01'),basis)==pytest.approx(expected)


def test_short_and_long_first_coupon_hand_accrual():
    short=ScheduleSpec(D('2025-03-01'),D('2026-01-01'),6,'null','unadjusted')
    b=FixedRateBond(short,.06)
    assert b.cashflows()[0].amount==pytest.approx(3*122/181)
    long=replace(short,start=D('2024-10-01'),first_coupon=D('2025-07-01'))
    b=FixedRateBond(long,.06)
    assert b.cashflows()[0].amount==pytest.approx(3+3*92/184)
    assert b.accrued(D('2025-03-01'))==pytest.approx(3*92/184+3*59/181)


@pytest.mark.parametrize('frequency',[1,2,4,12])
@pytest.mark.parametrize('rate',[-.03,0.,.045,.25])
def test_yield_roundtrip_and_scaling(frequency,rate):
    bond=FixedRateBond(bond_spec(months=12//frequency),.05,face=750000)
    settle=D('2024-03-20')
    price=price_from_yield(bond,settle,rate,frequency=frequency)
    assert price.dirty-price.clean==pytest.approx(price.accrued)
    for kind in ('clean','dirty'):
        quote=getattr(price,kind+'_per_100')
        assert yield_to_maturity(bond,settle,quote,price_type=kind,frequency=frequency)==pytest.approx(rate,abs=1e-11)


@pytest.mark.parametrize('compounding',['simple','continuous'])
@pytest.mark.parametrize('rate',[-.01,0.,.08])
def test_other_yield_conventions(compounding,rate):
    bond=FixedRateBond(bond_spec(),.04)
    p=price_from_yield(bond,D('2024-02-01'),rate,compounding=compounding,basis='ACT/360')
    assert yield_to_maturity(bond,D('2024-02-01'),p.clean_per_100,compounding=compounding,basis='ACT/360')==pytest.approx(rate,abs=1e-11)


def test_zero_coupon_closed_form_and_settlement_discount_ratio():
    bond=ZeroCouponBond(D('2024-01-01'),D('2026-01-01'),250000,'null','unadjusted')
    settle=D('2024-07-01')
    curve=DatedCurve(D('2024-01-01'),FlatCurve(.04))
    p=price_bond(bond,settle,curve)
    assert p.clean==pytest.approx(250000*exp(-.04*(bond.maturity-settle).days/365),abs=1e-8)
    assert p.accrued==0
    q=price_from_yield(bond,settle,.04)
    assert q.dirty==pytest.approx(250000/(1+.04/2)**(2*(bond.maturity-settle).days/365))
    assert yield_to_maturity(bond,settle,q.clean_per_100)==pytest.approx(.04)


@pytest.mark.parametrize('compounding,expected',[('simple',100/1.05),('continuous',100*exp(-.05)),('periodic',100/1.025**2)])
def test_one_year_zero_independent_compounding_formulas(compounding,expected):
    bond=ZeroCouponBond(D('2025-01-01'),D('2026-01-01'),calendar='null',payment_roll='unadjusted')
    assert price_from_yield(bond,bond.issue,.05,compounding=compounding).dirty==pytest.approx(expected,abs=1e-12)


def test_hand_coupon_pv_and_coupon_date_entitlement():
    spec=ScheduleSpec(D('2025-01-01'),D('2026-01-01'),6,'null','unadjusted')
    bond=FixedRateBond(spec,.06)
    settle=D('2025-07-01')
    curve=DatedCurve(settle,FlatCurve(.05))
    assert price_bond(bond,settle,curve).dirty==pytest.approx(103*exp(-.05*184/365))
    assert bond.accrued(settle)==0


def test_holiday_delayed_coupon_accrual_and_payment_date():
    bond=FixedRateBond(ScheduleSpec(D('2024-03-01'),D('2026-03-01'),6,'weekends','following'),.06)
    assert bond.accrued(D('2025-03-02'))==pytest.approx(3)
    assert bond.accrued(D('2025-03-03'))==pytest.approx(3*2/184)


@pytest.mark.parametrize('spec',[
    bond_spec(),bond_spec(start=D('2024-03-01')),
    bond_spec(first_coupon=D('2025-01-15')),
    bond_spec(end=D('2028-11-20'),rule='forward'),
    bond_spec(penultimate_coupon=D('2028-01-15')),
    ScheduleSpec(D('2024-02-29'),D('2028-02-29'),6,'weekends','following',end_of_month=True),
])
@pytest.mark.parametrize('basis',['ACT/ACT-ICMA','ACT/365F','30E/360'])
def test_bond_prices_cashflows_accrual_and_ytm_against_quantlib(spec,basis):
    bond=FixedRateBond(spec,.0425,face=1000,day_count=basis)
    settle=max(D('2024-05-20'),spec.start)
    own=price_bond(bond,settle,DatedCurve(settle,FlatCurve(.035)))
    qb=ql.FixedRateBond(0,bond.face,qschedule(spec),[bond.coupon],day_counter(basis,spec),
        convention(spec.payment_roll),100,qdate(spec.start),calendar(spec.calendar))
    qc=ql.FlatForward(qdate(settle),.035,ql.Actual365Fixed())
    expected=ql.BondFunctions.cleanPrice(qb,qc,qdate(settle))
    assert own.clean_per_100==pytest.approx(expected,abs=1e-9)
    assert own.accrued/bond.face*100==pytest.approx(qb.accruedAmount(qdate(settle)),abs=1e-10)
    assert [f.amount for f in bond.cashflows()]==pytest.approx([f.amount() for f in qb.cashflows()],abs=1e-9)
    yp=price_from_yield(bond,settle,.047)
    assert yp.clean_per_100==pytest.approx(qb.cleanPrice(.047,ql.Actual365Fixed(),ql.Compounded,ql.Semiannual,qdate(settle)),abs=1e-9)
    qy=qb.bondYield(ql.BondPrice(yp.clean_per_100,ql.BondPrice.Clean),ql.Actual365Fixed(),ql.Compounded,ql.Semiannual,qdate(settle),1e-12,1000)
    assert yield_to_maturity(bond,settle,yp.clean_per_100)==pytest.approx(qy,abs=1e-10)


@pytest.mark.parametrize('bad',[-1,0,float('nan'),float('inf')])
def test_invalid_prices_rejected(bad):
    with pytest.raises(ValueError):yield_to_maturity(FixedRateBond(bond_spec(),.05),D('2024-02-01'),bad)


def test_invalid_conventions_dates_curve_horizon_and_yields():
    b=FixedRateBond(bond_spec(),.05)
    with pytest.raises(ValueError):price_from_yield(b,D('2024-03-01'),-2)
    with pytest.raises(ValueError):price_from_yield(b,D('2024-03-01'),-1,compounding='simple')
    with pytest.raises(ValueError):price_from_yield(b,D('2024-03-01'),.05,basis='ACT/ACT-ICMA')
    with pytest.raises(ValueError):price_bond(b,D('2023-01-01'),DatedCurve(D('2023-01-01'),FlatCurve(.05)))
    with pytest.raises(ValueError):price_bond(b,D('2029-01-15'),DatedCurve(D('2029-01-15'),FlatCurve(.05)))
    with pytest.raises(ValueError):price_bond(b,D('2024-03-01'),DatedCurve(D('2024-03-01'),FlatCurve(.05,1)))
    with pytest.raises(ValueError):ScheduleSpec(D('2025-01-01'),D('2024-01-01'))
    with pytest.raises(ValueError):FixedRateBond(bond_spec(),float('nan'))
    with pytest.raises(ValueError):ScheduleSpec(D('2024-01-01'),D('2025-01-01'),calendar='guess')
    with pytest.raises(ValueError):ScheduleSpec(D('2024-01-01'),D('2025-01-01'),end_of_month='false')


def swap_fixture():
    return VanillaSwap(D('2025-01-06'),D('2030-01-07'),1000000,.04)


def test_swap_telescoping_identity_fair_rate_and_payer_receiver():
    swap=swap_fixture()
    c=DatedCurve(D('2025-01-02'),FlatCurve(.035))
    r=price_swap(swap,c)
    floating=swap.notional*(c.discount(D(r['floating_flows'][0]['start']))-c.discount(D(r['floating_flows'][-1]['end'])))
    assert r['floating_leg_pv']==pytest.approx(floating,abs=1e-8)
    assert price_swap(replace(swap,fixed_rate=r['fair_fixed_rate']),c)['npv']==pytest.approx(0,abs=1e-8)
    assert price_swap(replace(swap,pay_fixed=False),c)['npv']==pytest.approx(-r['npv'])


@pytest.mark.parametrize('projection_rate',[.035,.05,-.005])
@pytest.mark.parametrize('spread',[0,.001])
def test_swap_single_dual_curve_against_quantlib(projection_rate,spread):
    swap=replace(swap_fixture(),spread=spread)
    today=D('2025-01-02')
    disc=DatedCurve(today,FlatCurve(.035))
    proj=DatedCurve(today,FlatCurve(projection_rate))
    r=price_swap(swap,disc,proj)
    old=ql.Settings.instance().evaluationDate
    try:
        ql.Settings.instance().evaluationDate=qdate(today)
        dh=ql.YieldTermStructureHandle(ql.FlatForward(qdate(today),.035,ql.Actual365Fixed()))
        ph=ql.YieldTermStructureHandle(ql.FlatForward(qdate(today),projection_rate,ql.Actual365Fixed()))
        index=ql.IborIndex('M3Synthetic',ql.Period(3,ql.Months),2,ql.EURCurrency(),ql.TARGET(),ql.ModifiedFollowing,False,ql.Actual360(),ph)
        qs=ql.VanillaSwap(ql.VanillaSwap.Payer,swap.notional,qschedule(swap.schedule(True)),swap.fixed_rate,
            ql.Thirty360(ql.Thirty360.EurobondBasis),qschedule(swap.schedule(False)),index,spread,ql.Actual360())
        qs.setPricingEngine(ql.DiscountingSwapEngine(dh,False))
        assert r['npv']==pytest.approx(qs.NPV(),abs=1e-7)
        assert r['fair_fixed_rate']==pytest.approx(qs.fairRate(),abs=1e-11)
    finally:ql.Settings.instance().evaluationDate=old


def test_swap_historical_fixing_required_and_used():
    swap=swap_fixture()
    c=DatedCurve(D('2025-02-03'),FlatCurve(.04))
    with pytest.raises(ValueError,match='Missing historical fixing'):price_swap(swap,c)
    # The one-day first stub has already paid; the remaining Jan-7 coupon
    # resets two TARGET business days earlier, on Jan 3.
    r=price_swap(swap,c,fixings={D('2025-01-03'):.032})
    first=r['floating_flows'][0]
    assert first['rate_source']=='supplied_fixing'
    assert first['amount']==pytest.approx(1000000*.032*first['accrual'])
    with pytest.raises(ValueError,match='future-dated'):price_swap(swap,c,fixings={D('2026-01-01'):.03})


def test_matured_swap_zero_and_reference_mismatch():
    swap=swap_fixture()
    c=DatedCurve(D('2031-01-01'),FlatCurve(.04))
    assert price_swap(swap,c)['npv']==0
    assert price_swap(swap,c)['fair_fixed_rate'] is None
    with pytest.raises(ValueError):price_swap(swap,c,DatedCurve(D('2030-01-01'),FlatCurve(.04)))
    with pytest.raises(ValueError,match='overflowed'):
        price_swap(replace(swap,notional=1e308,fixed_rate=1e308),DatedCurve(D('2025-01-02'),FlatCurve(.04)))


def test_seasoned_swap_fixing_against_quantlib_and_settlement_date_exclusion():
    swap=swap_fixture()
    today=D('2025-02-03')
    curve=DatedCurve(today,FlatCurve(.04))
    own=price_swap(swap,curve,fixings={D('2025-01-03'):.032})
    old=ql.Settings.instance().evaluationDate
    handle=ql.YieldTermStructureHandle(ql.FlatForward(qdate(today),.04,ql.Actual365Fixed()))
    index=ql.IborIndex('M3SeasonedFixture',ql.Period(3,ql.Months),2,ql.EURCurrency(),ql.TARGET(),ql.ModifiedFollowing,False,ql.Actual360(),handle)
    try:
        ql.Settings.instance().evaluationDate=qdate(today)
        index.addFixing(qdate(D('2025-01-03')),.032)
        qs=ql.VanillaSwap(ql.VanillaSwap.Payer,swap.notional,qschedule(swap.schedule(True)),swap.fixed_rate,
            ql.Thirty360(ql.Thirty360.EurobondBasis),qschedule(swap.schedule(False)),index,0.,ql.Actual360())
        qs.setPricingEngine(ql.DiscountingSwapEngine(handle,False))
        assert own['npv']==pytest.approx(qs.NPV(),abs=1e-7)
    finally:
        index.clearFixings()
        ql.Settings.instance().evaluationDate=old
    # First stub pays on January 7 and is excluded on that valuation date.
    today=D('2025-01-07')
    result=price_swap(swap,DatedCurve(today,FlatCurve(.04)),fixings={D('2025-01-03'):.032})
    assert all(D(f['payment'])>today for f in result['floating_flows']+result['fixed_flows'])
