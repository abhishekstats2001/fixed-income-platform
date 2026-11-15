"""M4 reproducible acceptance evidence: analytic, finite-difference and QuantLib."""
import argparse,csv,hashlib,json,platform
from datetime import date,datetime,timezone
from pathlib import Path
from dataclasses import replace
import numpy as np
import QuantLib as ql
from fi_platform import __version__
from fi_platform.pricing import FixedRateBond,ScheduleSpec,DatedCurve,FlatCurve,VanillaSwap
from fi_platform.pricing.dates import qdate,qschedule,calendar,convention,day_counter
from fi_platform.risk import yield_risk,bond_curve_risk,shifted,central_risk,Position,portfolio_risk
from fi_platform.risk.service import risk_request
from fi_platform.risk.portfolio import shifted_market

ROOT=Path(__file__).resolve().parents[1]
D=date.fromisoformat

def write(path,data):path.write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf-8')

def qbond(b):
    s=b.schedule
    return ql.FixedRateBond(0,b.face,qschedule(s),[b.coupon],day_counter(b.day_count,s),
        convention(s.payment_roll),100,qdate(s.start),calendar(s.calendar))

def qcurve(curve,dates):
    nodes=sorted({curve.reference_date}|{d for d in dates if d>curve.reference_date})
    return ql.DiscountCurve([qdate(d) for d in nodes],[curve.discount(d) for d in nodes],ql.Actual365Fixed())

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'artifacts/m4_risk');args=parser.parse_args()
    out=args.output
    if out.exists() and any(out.iterdir()):raise ValueError('Choose a new/empty benchmark directory')
    out.mkdir(parents=True,exist_ok=True)
    inputs=[ROOT/'data/history/demo.db',ROOT/'artifacts/history_audit/history_observations.csv']
    before={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    tolerances={'duration_years':1e-10,'convexity_years_squared':1e-9,
        'bond_curve_fd_dv01_per_100':1e-9,'swap_fd_dv01_per_1m':1e-7,
        'portfolio_aggregation_currency':1e-7,'analytic_key_sum_currency':1e-8,
        'dv01_relative_fd_error_at_1bp':1e-6,'convexity_relative_fd_error_at_1bp':1e-6}
    spec=ScheduleSpec(D('2024-01-15'),D('2030-01-15'),6,'weekends','following')
    specs={'regular':spec,'short_first':replace(spec,start=D('2024-03-01')),
        'long_first':replace(spec,first_coupon=D('2025-01-15')),
        'short_last':replace(spec,end=D('2029-11-20'),rule='forward'),
        'long_last':replace(spec,penultimate_coupon=D('2029-01-15')),
        'leap_eom':ScheduleSpec(D('2024-02-29'),D('2030-02-28'),6,'weekends','following',end_of_month=True)}
    settle=D('2024-05-20');keys=(.25,.5,1,2,3,5,7,10,20,30)
    comparisons=[];convergence=[];bucket_checks=[]
    for name,s in specs.items():
        b=FixedRateBond(s,.045);qb=qbond(b)
        for y in (-.01,.047):
            r=yield_risk(b,settle,y)
            ir=ql.InterestRate(y,ql.Actual365Fixed(),ql.Compounded,ql.Semiannual)
            macaulay=ql.BondFunctions.duration(qb,ir,ql.Duration.Macaulay,qdate(settle))
            duration=ql.BondFunctions.duration(qb,ir,ql.Duration.Modified,qdate(settle))
            convexity=ql.BondFunctions.convexity(qb,ir,qdate(settle))
            assert abs(r['macaulay_duration_years']-macaulay)<tolerances['duration_years']
            assert abs(r['modified_duration']-duration)<tolerances['duration_years']
            assert abs(r['convexity']-convexity)<tolerances['convexity_years_squared']
            comparisons.append({'case':name,'yield':y,'macaulay_error':r['macaulay_duration_years']-macaulay,
                'modified_duration_error':r['modified_duration']-duration,'convexity_error':r['convexity']-convexity})
        curve=DatedCurve(D('2024-05-17'),FlatCurve(.04))
        cr=bond_curve_risk(b,settle,curve,keys=keys)
        dates=[settle]+[f.payment for f in b.cashflows()]
        for i,row in enumerate(cr['key_rates']):
            direction=np.eye(len(keys))[i]
            qprices=[ql.BondFunctions.cleanPrice(qb,qcurve(shifted(curve,keys,direction*sign),dates),qdate(settle)) for sign in (1,-1)]
            error=row['finite_difference_dv01']-(qprices[1]-qprices[0])/2
            assert abs(error)<tolerances['bond_curve_fd_dv01_per_100']
            bucket_checks.append({'case':name,'tenor':row['tenor_years'],'quantlib_fd_error':error})
        assert abs(cr['analytic_key_dv01_sum_error'])<tolerances['analytic_key_sum_currency']
    b=FixedRateBond(spec,.045,1e6)
    for comp in ('periodic','continuous','simple'):
        rows=[]
        for bump in (10,5,1,.5,.1):
            r=yield_risk(b,settle,.04,compounding=comp,bump_bps=bump)
            rows.append({'compounding':comp,'bump_bps':bump,'analytical_dv01':r['dv01'],
                'finite_difference_dv01':r['finite_difference']['dv01'],'absolute_dv01_error':abs(r['dv01_fd_error']),
                'relative_dv01_error':abs(r['dv01_fd_error']/r['dv01']),'convexity_error':r['convexity_fd_error'],
                'relative_convexity_error':abs(r['convexity_fd_error']/r['convexity'])})
        assert rows[0]['absolute_dv01_error']>rows[1]['absolute_dv01_error']>rows[2]['absolute_dv01_error']
        assert rows[2]['relative_dv01_error']<tolerances['dv01_relative_fd_error_at_1bp']
        assert abs(rows[0]['convexity_error'])>abs(rows[1]['convexity_error'])>abs(rows[2]['convexity_error'])
        assert rows[2]['relative_convexity_error']<tolerances['convexity_relative_fd_error_at_1bp']
        convergence.extend(rows)
    # Independent swap repricing with exact discount nodes at every fixing/value/payment date.
    today=D('2025-01-02');swap=VanillaSwap(D('2025-01-06'),D('2030-01-06'),1e6,.04,spread=.001)
    discount=DatedCurve(today,FlatCurve(.035));projection=DatedCurve(today,FlatCurve(.045))
    own=portfolio_risk([Position('payer',swap)],discount,projection,keys=keys)
    from fi_platform.pricing.dates import build_schedule
    dates=[d for fixed in (True,False) for p in build_schedule(swap.schedule(fixed)) for d in (p.start,p.end,p.payment)]
    swap_checks=[];old=ql.Settings.instance().evaluationDate
    try:
        ql.Settings.instance().evaluationDate=qdate(today)
        for channel in ('joint','discount','projection'):
            def qvalue(moves):
                dc,pc=shifted_market(discount,projection,keys,moves,channel)
                dh=ql.YieldTermStructureHandle(qcurve(dc,dates));ph=ql.YieldTermStructureHandle(qcurve(pc,dates))
                index=ql.IborIndex('M4Benchmark',ql.Period(3,ql.Months),2,ql.EURCurrency(),ql.TARGET(),ql.ModifiedFollowing,False,ql.Actual360(),ph)
                qs=ql.VanillaSwap(ql.VanillaSwap.Payer,1e6,qschedule(swap.schedule(True)),.04,
                    ql.Thirty360(ql.Thirty360.EurobondBasis),qschedule(swap.schedule(False)),index,.001,ql.Actual360())
                qs.setPricingEngine(ql.DiscountingSwapEngine(dh,False))
                return qs.NPV()
            directions=[('parallel',np.ones(len(keys)))]+[(str(key),np.eye(len(keys))[i]) for i,key in enumerate(keys)]
            for label,direction in directions:
                qr=central_risk(lambda x:qvalue(direction*x/1e-4))
                cr=own['channels'][channel]
                actual=cr['parallel']['dv01'] if label=='parallel' else cr['key_rates'][list(map(str,keys)).index(label)]['dv01']
                error=actual-qr['dv01']
                assert abs(error)<tolerances['swap_fd_dv01_per_1m']
                swap_checks.append({'channel':channel,'bucket':label,'own_dv01':actual,'quantlib_dv01':qr['dv01'],'error':error})
    finally:ql.Settings.instance().evaluationDate=old
    examples={}
    for name in ('bond','portfolio','treasury_research_bond'):
        path=ROOT/f'config/risk/{name}.json'
        result=risk_request(json.loads(path.read_text()),path.parent)
        write(out/(name+'.json'),result);examples[name]=result
    portfolio=examples['portfolio']['result']
    for ch in portfolio['channels'].values():
        assert abs(ch['aggregation_error'])<tolerances['portfolio_aggregation_currency']
        assert max(map(abs,ch['key_aggregation_errors']))<tolerances['portfolio_aggregation_currency']
    with (out/'finite_difference_convergence.csv').open('w',newline='',encoding='utf-8') as stream:
        w=csv.DictWriter(stream,fieldnames=list(convergence[0]));w.writeheader();w.writerows(convergence)
    after={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    assert before==after
    verification={'status':'passed','created_at_utc':datetime.now(timezone.utc).isoformat(),'package_version':__version__,
        'python':platform.python_version(),'quantlib':ql.__version__,'tolerances':tolerances,
        'bond_yield_benchmarks':comparisons,'bond_bucket_benchmarks':bucket_checks,'swap_benchmarks':swap_checks,
        'finite_difference_convergence':convergence,'archived_inputs_unchanged':True,'input_sha256':before,
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'independence':'Own analytic derivatives and repricing compared with QuantLib. Calendars/day counts shared; hand fixtures and closed forms supplement the comparison.',
        'limitations':['Research only; synthetic instruments and rates except explicitly identified M2 Treasury inputs.',
            'Zero-curve sensitivity is not market-quote sensitivity; no par recalibration, OIS/SOFR or spread/credit risk.',
            'Portfolio requires a common currency/date; signed cash risk without NPV normalization.',
            'Finite-bump key/channel sums have truncation error; exact analytic bond partition and aggregation checked separately.',
            'M5 VaR/ES and later model-validation/backtesting modules are not part of M4.']}
    write(out/'verification.json',verification)
    print(json.dumps({'status':'passed','bond_yield_cases':len(comparisons),'bond_key_cases':len(bucket_checks),
        'swap_cases':len(swap_checks),'max_swap_dv01_error':max(abs(r['error']) for r in swap_checks),
        'max_bond_duration_error':max(abs(r['modified_duration_error']) for r in comparisons)},indent=2))

if __name__=='__main__':main()
