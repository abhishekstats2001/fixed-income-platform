"""Reproducible Phase 2 numerical evidence, including CIR option PDE comparisons."""
import argparse,hashlib,json
from datetime import date,timedelta
from pathlib import Path
import numpy as np
import QuantLib as ql
from fi_platform.pricing.options import black_scholes_price as bs,black_scholes_greeks as greeks,black76_price as black,crr
from fi_platform.pricing.options.service import run_request,write_csv
from fi_platform.pricing.rate_options import Caplet,EuropeanSwaption,model_price
from fi_platform.pricing.swaps import VanillaSwap
from fi_platform.pricing.dates import build_schedule,year_fraction
from fi_platform.short_rates import CIR,HullWhite,SmoothDiscountCurve,Vasicek
from fi_platform.validation.options_reference import lognormal_payoff_integral,gaussian_rate_option_integral,cir_discounted_payoff_pde

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();out=args.output
    if out.exists():raise ValueError('Choose a new benchmark directory')
    report=run_request(ROOT/'config/options/synthetic_study.json',out/'study');assert report['status']=='completed'
    checks=[]
    def check(name,actual,reference,tolerance):
        error=float(abs(actual-reference));checks.append({'check':name,'actual':float(actual),'reference':float(reference),'error':error,'tolerance':float(tolerance),'passed':bool(np.isfinite(error) and error<=tolerance)})
    check('BS_standard_regression_fixture',bs(100,100,1,.05,.2),10.450583572185565,1e-11)
    for kind in ('call','put'):
        for strike in (80.,100.,120.):
            for t in (.25,1.,3.):
                forward=100*np.exp(.02*t);df=np.exp(-.03*t);value=bs(100,strike,t,.03,.2,.01,kind)
                check(f'{kind}_{strike}_{t}_QuantLib',value,ql.blackFormula(ql.Option.Call if kind=='call' else ql.Option.Put,strike,forward,.2*np.sqrt(t),df),2e-11)
                check(f'{kind}_{strike}_{t}_quadrature',value,lognormal_payoff_integral(forward,strike,t,.2,df,kind),5e-10)
        g=greeks(100,100,1,.03,.2,.01,kind);params=[100.,100.,1.,.03,.2,.01,kind]
        for key,axis,h in [('delta',0,1e-3),('vega',4,1e-5),('theta',2,1e-5),('rho',3,1e-5),('dividend_rho',5,1e-5)]:
            up=params.copy();down=params.copy();up[axis]+=h;down[axis]-=h
            derivative=(bs(*up)-bs(*down))/(2*h)*(-1 if key=='theta' else 1)
            check(kind+'_'+key+'_FD',g[key],derivative,2e-6)
        check(kind+'_CRR_1600',crr(**dict(zip(('spot','strike','expiry','rate','volatility','dividend','kind'),params)),steps=1600)['price'],g['price'],.003)
    mc=[]
    for row in report['monte_carlo']:
        truth=row['analytic'];covered=row['ci95'][0]<=truth<=row['ci95'][1]
        mc.append({k:row[k] for k in ('kind','method','seed','paths','price','standard_error','analytic') }|{'covered_95':bool(covered)})
        check(f"MC_{row['kind']}_{row['method']}_{row['seed']}_{row['paths']}",row['price'],truth,5*row['standard_error'])
    today=date(2026,11,16);start=today+timedelta(days=365);end=today+timedelta(days=730)
    cap=Caplet(start,start,end,end,.035)
    swap=VanillaSwap(start,today+timedelta(days=365*6),1.,.035,floating_months=6,calendar='null',roll='unadjusted',fixing_lag=0)
    sw=EuropeanSwaption(start,swap);periods=build_schedule(swap.schedule(True))
    def cap_payoff(model):return lambda r:max(1-(1+cap.accrual*cap.strike)*model.bond(1,2,r),0.)
    def swap_payoff(model):
        payments=[(p.payment-today).days/365 for p in periods];accruals=[year_fraction(p.start,p.end,swap.fixed_day_count) for p in periods]
        return lambda r:max(1-model.bond(1,6,r)-swap.fixed_rate*sum(a*model.bond(1,t,r) for a,t in zip(accruals,payments)),0.)
    curve=SmoothDiscountCurve([0,5,30],np.exp(-.03*np.array([0,5,30])),'synthetic://flat')
    for name,model in [('vasicek',Vasicek(.4,.04,.015,'Q')),('hull_white',HullWhite(.2,.012,curve,'Q'))]:
        for instrument,payoff,label in [(cap,cap_payoff(model),'caplet'),(sw,swap_payoff(model),'swaption')]:
            analytical=model_price(instrument,today,model,.03)['price'];reference=gaussian_rate_option_integral(model,.03,1,payoff)
            check(name+'_'+label+'_conditional_integral',analytical,reference,1e-8)
            simulated=model_price(instrument,today,model,.03,'conditional_mc',paths=30000,steps=1,seed=29)
            check(name+'_'+label+'_MC',simulated['price'],analytical,5*simulated['standard_error'])
    cir=CIR(.6,.04,.12,'Q');pde_studies={};cir_grid=[]
    for instrument,payoff,label in [(cap,cap_payoff(cir),'caplet'),(sw,swap_payoff(cir),'swaption')]:
        refinement=[cir_discounted_payoff_pde(cir,.03,1,payoff,grid_points=n,time_steps=2*n) for n in (801,1601,3201)]
        fine=refinement[-1]['price'];difference=abs(refinement[-1]['price']-refinement[-2]['price'])
        check('CIR_'+label+'_PDE_grid_budget',difference,0.,2e-5)
        boundary=cir_discounted_payoff_pde(cir,.03,1,payoff,grid_points=3841,time_steps=6402,max_rate=.6)
        check('CIR_'+label+'_PDE_boundary',boundary['price'],fine,1e-6)
        simulated=model_price(instrument,today,cir,.03,'conditional_mc',paths=30000,steps=128,seed=71)
        check('CIR_'+label+'_MC_vs_PDE',simulated['price'],fine,5*simulated['standard_error']+2e-5)
        pde_studies[label]={'refinement':refinement,'boundary_challenger':boundary,'monte_carlo':simulated,'finite_grid_budget':2e-5}
    # Coupled CIR state grid isolates discount integration differences for a fixed payoff.
    sim=cir.simulate(.03,np.linspace(0,1,257),12000,43);terminal=sim.rates[:,-1]
    payoff=np.array([cap_payoff(cir)(r) for r in terminal]);fine=np.exp(-sim.integrals[:,-1])*payoff
    for steps in (8,32,128,256):
        stride=256//steps;estimate=np.exp(-np.trapezoid(sim.rates[:,::stride],sim.times[::stride],axis=1))*payoff;difference=estimate-fine
        cir_grid.append({'steps':steps,'price':float(np.mean(estimate)),'paired_difference_from_finest':float(np.mean(difference)),
                         'paired_difference_se':float(np.std(difference,ddof=1)/np.sqrt(len(difference)))})
    assert all(d['status']=='passed' for d in report['surface_diagnostics'].values())
    write_csv(out/'numerical_benchmarks.csv',checks)
    result={'status':'passed' if all(c['passed'] for c in checks) else 'failed','scope':'Phase 2 research derivatives and surfaces',
            'source_revision':report['source_revision'],'working_tree_dirty':report['working_tree_dirty'],'source_hashes':report['source_hashes'],
            'verifier_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'reference_sha256':hashlib.sha256((ROOT/'src/fi_platform/validation/options_reference.py').read_bytes()).hexdigest(),
            'versions':report['versions'],'checks':checks,'monte_carlo_coverage':mc,'cir_pde_studies':pde_studies,'cir_integration_grid':cir_grid,
            'surface_diagnostics':report['surface_diagnostics'],
            'limitations':['Sampling regression uses 5 SE; actual 95% coverage is reported, not forced.','CIR PDE has finite grid/time and reflecting-upper-boundary errors; sensitivity is measured, not assumed absent.',
                          'CIR MC discount integration and finite-bump Greek truncation are separate from sampling CI.','All quotes and instruments are synthetic; no independent human or production approval.']}
    result['evidence_sha256']={p.relative_to(out).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*')) if p.is_file()}
    (out/'verification.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'comparisons':len(checks),'mc_95_covered':sum(r['covered_95'] for r in mc),'mc_experiments':len(mc),'output':str(out)}))
    if result['status']!='passed':raise SystemExit(1)


if __name__=='__main__':main()
