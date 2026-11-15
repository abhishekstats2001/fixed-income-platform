"""Reproducible M3 examples, analytical identities and QuantLib price benchmarks."""
import argparse
from dataclasses import asdict,replace
from datetime import date,datetime,timezone
import csv,hashlib,json,platform
from pathlib import Path
import QuantLib as ql
from fi_platform import __version__
from fi_platform.pricing import (FixedRateBond,ZeroCouponBond,ScheduleSpec,DatedCurve,FlatCurve,
    price_bond,price_from_yield,yield_to_maturity,VanillaSwap,price_swap)
from fi_platform.pricing.dates import qdate,qschedule,day_counter,calendar,convention
from fi_platform.pricing.service import price_request,load_curve

ROOT=Path(__file__).resolve().parents[1]
D=date.fromisoformat


def write(path,data):
    path.write_text(json.dumps(data,indent=2,default=str,allow_nan=False),encoding='utf-8')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'artifacts/m3_pricing')
    args=parser.parse_args()
    out=args.output
    if out.exists() and any(out.iterdir()):raise ValueError('Choose a new/empty benchmark output directory')
    out.mkdir(parents=True,exist_ok=True)
    before=hashlib.sha256((ROOT/'data/history/demo.db').read_bytes()).hexdigest()
    tolerances={'bond_price_per_100':1e-9,'swap_currency_per_1m_notional':1e-7,'yield_absolute':1e-10}
    comparisons=[]
    examples={}
    for name in ('fixed_bond','zero_bond','swap','treasury_research_bond'):
        source=ROOT/f'config/pricing/{name}.json'
        example=price_request(json.loads(source.read_text()),source.parent)
        write(out/(name+'.json'),example)
        examples[name]=example
    base=ScheduleSpec(D('2024-01-15'),D('2029-01-15'),6,'weekends','following')
    specs={'regular':base,'short_first':replace(base,start=D('2024-03-01')),
        'long_first':replace(base,first_coupon=D('2025-01-15')),
        'short_last':replace(base,end=D('2028-11-20'),rule='forward'),
        'long_last':replace(base,penultimate_coupon=D('2028-01-15')),
        'leap_eom':ScheduleSpec(D('2024-02-29'),D('2028-02-29'),6,'weekends','following',end_of_month=True)}
    settle=D('2024-05-20')
    for name,spec in specs.items():
        bond=FixedRateBond(spec,.0425)
        own=price_bond(bond,settle,DatedCurve(settle,FlatCurve(.035)))
        qb=ql.FixedRateBond(0,100,qschedule(spec),[bond.coupon],day_counter(bond.day_count,spec),
            convention(spec.payment_roll),100,qdate(spec.start),calendar(spec.calendar))
        qc=ql.FlatForward(qdate(settle),.035,ql.Actual365Fixed())
        benchmark=ql.BondFunctions.cleanPrice(qb,qc,qdate(settle))
        quoted=price_from_yield(bond,settle,.047)
        qquoted=qb.cleanPrice(.047,ql.Actual365Fixed(),ql.Compounded,ql.Semiannual,qdate(settle))
        recovered=yield_to_maturity(bond,settle,quoted.clean_per_100)
        assert abs(own.clean_per_100-benchmark)<tolerances['bond_price_per_100']
        assert abs(quoted.clean_per_100-qquoted)<tolerances['bond_price_per_100']
        assert abs(recovered-.047)<tolerances['yield_absolute']
        comparisons.append({'case':name,'curve_clean':own.clean_per_100,'quantlib_curve_clean':benchmark,
            'curve_error_per_100':own.clean_per_100-benchmark,'yield_price_error_per_100':quoted.clean_per_100-qquoted,
            'recovered_yield':recovered,'accrued':own.accrued})
    # QuantLib uses the same date/day-count conventions, but an independent
    # leg/pricing engine. Hand schedule/day-count fixtures are in test_pricing.py.
    source=ROOT/'config/pricing/treasury_research_bond.json'
    request=json.loads(source.read_text())
    research_curve,_=load_curve(request['discount_curve'],source.parent)
    spec=ScheduleSpec(D('2025-11-30'),D('2030-11-30'),6,'us_government_bond','following',end_of_month=True)
    bond=FixedRateBond(spec,.035,1e6)
    settlement=D('2026-01-02')
    nodes=sorted({research_curve.reference_date,settlement}|{f.payment for f in bond.cashflows()})
    qcurve=ql.DiscountCurve([qdate(d) for d in nodes],[research_curve.discount(d) for d in nodes],ql.Actual365Fixed())
    qb=ql.FixedRateBond(0,1e6,qschedule(spec),[.035],day_counter('ACT/ACT-ICMA',spec),ql.Following,100,qdate(spec.start),calendar(spec.calendar))
    own=price_bond(bond,settlement,research_curve)
    expected=ql.BondFunctions.cleanPrice(qb,qcurve,qdate(settlement))
    assert abs(own.clean_per_100-expected)<tolerances['bond_price_per_100']
    comparisons.append({'case':'dated_M2_Treasury_research','curve_clean':own.clean_per_100,
        'quantlib_curve_clean':expected,'curve_error_per_100':own.clean_per_100-expected,
        'yield_price_error_per_100':None,'recovered_yield':None,'accrued':own.accrued/bond.face*100})
    swap=VanillaSwap(D('2025-01-06'),D('2030-01-06'),1e6,.04,spread=.001)
    today=D('2025-01-02')
    swap_cases=[]
    old=ql.Settings.instance().evaluationDate
    try:
        ql.Settings.instance().evaluationDate=qdate(today)
        for projection_rate in (.035,.045,-.005):
            disc=DatedCurve(today,FlatCurve(.035)); proj=DatedCurve(today,FlatCurve(projection_rate))
            r=price_swap(swap,disc,proj)
            dh=ql.YieldTermStructureHandle(ql.FlatForward(qdate(today),.035,ql.Actual365Fixed()))
            ph=ql.YieldTermStructureHandle(ql.FlatForward(qdate(today),projection_rate,ql.Actual365Fixed()))
            index=ql.IborIndex('M3Benchmark',ql.Period(3,ql.Months),2,ql.EURCurrency(),ql.TARGET(),ql.ModifiedFollowing,False,ql.Actual360(),ph)
            qs=ql.VanillaSwap(ql.VanillaSwap.Payer,1e6,qschedule(swap.schedule(True)),.04,
                ql.Thirty360(ql.Thirty360.EurobondBasis),qschedule(swap.schedule(False)),index,.001,ql.Actual360())
            qs.setPricingEngine(ql.DiscountingSwapEngine(dh,False))
            assert abs(r['npv']-qs.NPV())<tolerances['swap_currency_per_1m_notional']
            fair_npv=price_swap(replace(swap,fixed_rate=r['fair_fixed_rate']),disc,proj)['npv']
            assert abs(fair_npv)<tolerances['swap_currency_per_1m_notional']
            swap_cases.append({'projection_rate':projection_rate,'own_npv':r['npv'],'quantlib_npv':qs.NPV(),
                'error':r['npv']-qs.NPV(),'fair_rate':r['fair_fixed_rate'],'npv_at_fair_rate':fair_npv})
    finally:ql.Settings.instance().evaluationDate=old
    # Positive/negative yield price curve, explicitly a synthetic illustration.
    bond=FixedRateBond(base,.0425)
    with (out/'price_yield.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.writer(stream); writer.writerow(['yield_decimal','clean_price_per_100'])
        for i in range(-10,101,2):
            y=i/1000
            writer.writerow([y,price_from_yield(bond,settle,y).clean_per_100])
    flows=examples['fixed_bond']['result']['cashflows']
    with (out/'bond_cashflows.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(flows[0]));writer.writeheader();writer.writerows(flows)
    after=hashlib.sha256((ROOT/'data/history/demo.db').read_bytes()).hexdigest()
    assert before==after
    summary={'status':'passed','created_at_utc':datetime.now(timezone.utc).isoformat(),
        'package_version':__version__,'python':platform.python_version(),'quantlib':ql.__version__,
        'tolerances':tolerances,'bond_benchmarks':comparisons,'swap_benchmarks':swap_cases,
        'archived_database_unchanged':True,'database_sha256':before,
        'input_labels':'Synthetic instruments/rates except the explicitly identified archived M2 Treasury curve inputs.',
        'independence':'Own PV/YTM/swap formulas compared with QuantLib pricing engines; date/day-count library is shared and separately checked with hand fixtures.',
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'limitations':['Plain bullet fixed/zero bonds and basic term-rate fixed/floating swaps.',
            'Coupon day count and YTM clock are separate; default YTM ACT/365F is not the Treasury auction yield convention.',
            'No ex-coupon entitlement, optionality, default, amortization, overnight compounding or market OIS calibration.',
            'M2 Treasury-derived pricing is explicitly research-only, not live approval.']}
    write(out/'verification.json',summary)
    print(json.dumps({'status':'passed','bond_benchmarks':len(comparisons),'swap_benchmarks':len(swap_cases),
        'max_bond_error':max(abs(x['curve_error_per_100']) for x in comparisons),
        'max_swap_error':max(abs(x['error']) for x in swap_cases)},indent=2))


if __name__=='__main__':main()
