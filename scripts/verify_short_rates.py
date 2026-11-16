"""Phase 1 independent references, fixed-seed MC and calibration evidence."""
import argparse,csv,json,hashlib
from pathlib import Path
import numpy as np
import QuantLib as ql
from fi_platform.short_rates import Vasicek,CIR,HullWhite,SmoothDiscountCurve
from fi_platform.short_rates.service import run_request,models
from fi_platform.short_rates.estimation import estimate
from fi_platform.validation.short_rates_reference import riccati_bond,hull_white_pde_bond,gaussian_integral_bond

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    out=args.output
    if out.exists():raise ValueError('Choose a new evidence directory')
    config=ROOT/'config/short_rates/synthetic_study.json'
    report=run_request(config,out/'study');assert report['status']=='completed'
    objects=models(report['config']);checks=[]
    def check(name,actual,expected,tolerance):
        error=float(abs(actual-expected));passed=bool(np.isfinite(error) and error<=tolerance)
        checks.append({'check':name,'actual':float(actual),'reference':float(expected),'absolute_error':error,'tolerance':float(tolerance),'passed':passed})
    for name in ('vasicek','cir'):
        m=objects[name]
        ref=ql.Vasicek(.03,m.kappa,m.theta,m.sigma,0.) if name=='vasicek' else ql.CoxIngersollRoss(.03,m.theta,m.kappa,m.sigma)
        for t in [.1,1.,5.,10.,30.]:
            own=m.bond(0,t,.03)
            check(name+'_riccati_'+str(t),own,riccati_bond(name,m.kappa,m.theta,m.sigma,t,.03),2e-9)
            check(name+'_quantlib_'+str(t),own,ref.discountBond(0,t,.03),1e-10)
            if name=='vasicek':check(name+'_quadrature_'+str(t),own,gaussian_integral_bond(m.kappa,m.theta,m.sigma,t,.03),1e-10)
    hw=objects['hull_white']
    for t,T,r in [(0.,5.,hw.shift(0)),(.5,4.,.02),(1.,10.,.06)]:
        check('hull_white_backward_pde_'+str(t),hw.bond(t,T,r),hull_white_pde_bond(hw,t,T,r),1e-8)
    flat=SmoothDiscountCurve([0.,5.,30.],np.exp(-.03*np.array([0.,5.,30.])),'synthetic://flat-reference')
    hm=HullWhite(.2,.012,flat,'Q');handle=ql.YieldTermStructureHandle(ql.FlatForward(ql.Date(16,11,2026),.03,ql.Actual365Fixed()));qh=ql.HullWhite(handle,.2,.012)
    for expiry,maturity,strike in [(1.,5.,.8),(2.,7.,.9),(3.,10.,.7)]:
        check('hull_white_ql_option_'+str(expiry),hm.bond_option(expiry,maturity,strike),qh.discountBondOption(ql.Option.Call,strike,expiry,maturity),1e-10)
    mc=[]
    for seed in [13,29,71]:
        for name in ('vasicek','hull_white'):
            m=objects[name];r0=hw.shift(0) if name=='hull_white' else .03
            s=m.simulate(r0,[0.,5.],60000,seed);r=s.discount_summary();truth=m.bond(0,5,r0)
            mc.append({'model':name,'seed':seed,**r,'analytic':truth,'covered_95':bool(r['ci95'][0]<=truth<=r['ci95'][1])})
            check(name+'_mc_sampling_seed_'+str(seed),r['price'],truth,5*r['standard_error'])
    # One fine exact-state CIR path set; coarse trapezoids are coupled subsamples.
    cir=objects['cir'];times=np.linspace(0,5,257);s=cir.simulate(.03,times,12000,43)
    fine=np.exp(-s.integrals[:,-1]);grid_rows=[]
    for steps in [8,32,128,256]:
        stride=256//steps;discounts=np.exp(-np.trapezoid(s.rates[:,::stride],times[::stride],axis=1))
        diff=discounts-fine
        grid_rows.append({'steps':steps,'price':float(np.mean(discounts)),'analytic':cir.bond(0,5,.03),
                          'standard_error':float(np.std(discounts,ddof=1)/np.sqrt(len(discounts))),
                          'paired_difference_from_finest':float(np.mean(diff)),
                          'paired_difference_se':float(np.std(diff,ddof=1)/np.sqrt(len(diff)))})
    check('cir_finest_sampling_plus_declared_bias_budget',np.mean(fine),cir.bond(0,5,.03),5*np.std(fine,ddof=1)/np.sqrt(len(fine))+2e-5)
    assert abs(grid_rows[2]['paired_difference_from_finest'])<abs(grid_rows[0]['paired_difference_from_finest'])
    recovery=[]
    for name,cls,sigma in [('vasicek',Vasicek,.015),('cir',CIR,.12)]:
        for seed in [101,202,303]:
            m=cls(.6,.04,sigma,'P');t=np.linspace(0,80,2081);rates=m.simulate(.03,t,2,seed).rates[0]
            fit=estimate(name,rates,t)
            assert fit['status']=='completed'
            recovery.append({'model':name,'seed':seed,'truth':{'kappa':.6,'theta':.04,'sigma':sigma},'estimated':fit['parameters'],'uncertainty':fit['uncertainty'],'at_boundary':fit['at_boundary']})
    # Deliberately poorly identified repeated quote set; must be diagnosed.
    duplicate=objects['vasicek'].bond(0,5,.03)
    from fi_platform.short_rates.calibration import calibrate
    weak=calibrate('vasicek',[5.]*4,[duplicate]*4,[[.2,.03,.02]],rate=.03)
    assert weak['weak_identification']
    with (out/'numerical_benchmarks.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(checks[0]));writer.writeheader();writer.writerows(checks)
    result={'status':'passed' if all(c['passed'] for c in checks) else 'failed','scope':'Phase 1 short-rate research models',
            'source_revision':report['source_revision'],'working_tree_dirty':report['working_tree_dirty'],'source_hashes':report['source_hashes'],
            'versions':report['versions'],'checks':checks,'monte_carlo':mc,'cir_grid_convergence':grid_rows,
            'parameter_recovery':recovery,'weak_identification_control':weak,
            'curve_fit_max_error':report['curve_fit_max_error'],
            'limitations':['Fixed-seed sampling gates use 5 SE; 95% coverage is reported, not forced.',
                          'CIR finest-grid error includes a declared 2e-5 bias allowance, not a proof of zero bias.',
                          'Six synthetic parameter-recovery samples are a diagnostic, not an empirical coverage certification.',
                          'QuantLib model references use installed version; independent ODE and quadrature provide separate numerical approaches.',
                          'No live calibration quotes or independent human approval.']}
    result['evidence_sha256']={p.relative_to(out).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*')) if p.is_file()}
    (out/'verification.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'checks':len(checks),'output':str(out)}))
    if result['status']!='passed':raise SystemExit(1)


if __name__=='__main__':main()
