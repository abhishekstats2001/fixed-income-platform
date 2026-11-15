"""Reproduce M5 study and numerical acceptance evidence without altering inputs."""
import argparse,csv,hashlib,json,platform
from pathlib import Path
from datetime import date,datetime,timezone
import numpy as np
from scipy.stats import norm
from fi_platform import __version__
from fi_platform.pricing import ZeroCouponBond,FlatCurve,DatedCurve
from fi_platform.pricing.service import load_curve
from fi_platform.risk import Position
from fi_platform.risk.service import parse_positions
from fi_platform.risk.portfolio import shifted_market,position_value
from fi_platform.market_risk import ScenarioPricer,empirical_tail,coverage_tests
from fi_platform.market_risk.service import run_request,write_csv

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'artifacts/m5_market_risk');args=parser.parse_args()
    out=args.output
    if out.exists():raise ValueError('Choose a new benchmark output directory')
    inputs=[ROOT/'data/history/demo.db',ROOT/'artifacts/history_audit/history_observations.csv']
    before={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    tolerances={'scenario_pnl_currency_per_1m':3e-7,'es_allocation_currency':1e-7,
        'lognormal_mc_relative_error_100k':.02,'published_test_statistic_absolute':5e-6}
    study=run_request(ROOT/'config/market_risk/study.json',out/'study')
    config=json.loads((ROOT/'config/market_risk/portfolio.json').read_text())
    positions=parse_positions(config['positions']);d,_=load_curve(config['discount_curve'],ROOT);p,_=load_curve(config['projection_curve'],ROOT)
    keys=study['key_tenors_years'];shocks=np.random.default_rng(71).normal(0,.004,(20,len(keys)))
    shocks=np.vstack([shocks,np.zeros(len(keys)),np.full(len(keys),.02),np.full(len(keys),-.01)])
    comparisons=[]
    for channel in ('joint','discount','projection'):
        engine=ScenarioPricer(positions,d,p,keys=keys,channel=channel);pnl=engine.pnl(shocks)
        for j,move in enumerate(shocks):
            dc,pc=shifted_market(d,p,keys,move*10000,channel)
            for i,position in enumerate(positions):
                expected=position_value(position,dc,pc)-position_value(position,d,p)
                error=float(pnl[j,i]-expected)
                assert abs(error)<tolerances['scenario_pnl_currency_per_1m']
                comparisons.append({'channel':channel,'scenario':j,'position':position.name,'compiled_pnl':float(pnl[j,i]),'m3_pnl':expected,'error':error})
    for f in study['forecasts']:
        for model in f['models']:
            assert model['expected_shortfall']>=model['var']
            if model['method']=='parametric':
                assert abs(sum(x['es_contribution'] for x in model['positions'])-model['expected_shortfall'])<tolerances['es_allocation_currency']
                assert abs(sum(x['var_contribution'] for x in model['positions'])-model['var'])<tolerances['es_allocation_currency']
            else:assert abs(model['es_allocation_error'])<tolerances['es_allocation_currency']
    for row in study['backtest']['rows']:assert row['training_end']==row['forecast_as_of']<row['date']
    # Independent exact loss distribution of a zero bond under a Gaussian rate shock.
    today=date(2025,1,2);maturity=date(2030,1,2);sigma=.003;c=.99
    bond=ZeroCouponBond(today,maturity,1e6,'null','unadjusted')
    engine=ScenarioPricer([Position('zero',bond)],DatedCurve(today,FlatCurve(.04)),keys=[5])
    t=(maturity-today).days/365;value=float(engine.base_values[0]);z=norm.ppf(c);a=t*sigma
    exact_var=float(value*(1-np.exp(-a*z)))
    exact_es=float(value*(1-np.exp(.5*a*a)*norm.sf(z+a)/(1-c)))
    convergence=[]
    for n in (1000,5000,20000,100000):
        for seed in (19,29,39):
            draws=np.random.default_rng(seed).normal(0,sigma,(n,1))
            result,_=empirical_tail(engine.losses(draws)[:,0],c)
            ve=(result['var']-exact_var)/exact_var;ee=(result['expected_shortfall']-exact_es)/exact_es
            convergence.append({'simulations':n,'seed':seed,'var':result['var'],'expected_shortfall':result['expected_shortfall'],
                'exact_var':exact_var,'exact_es':exact_es,'var_relative_error':ve,'es_relative_error':ee})
            if n==100000:
                assert abs(ve)<tolerances['lognormal_mc_relative_error_100k']
                assert abs(ee)<tolerances['lognormal_mc_relative_error_100k']
    flags=[False]*933
    for i in range(53):flags.extend([True]*(2 if i<4 else 1)+[False])
    stats=coverage_tests(np.array(flags),.95)
    assert abs(stats['kupiec_unconditional_coverage']['statistic']-.46147)<tolerances['published_test_statistic_absolute']
    assert abs(stats['christoffersen_independence']['statistic']-.25866)<tolerances['published_test_statistic_absolute']
    write_csv(out/'repricing_benchmarks.csv',comparisons)
    write_csv(out/'monte_carlo_convergence.csv',convergence)
    after={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs};assert before==after
    verification={'status':'passed','created_at_utc':datetime.now(timezone.utc).isoformat(),'package_version':__version__,
        'python':platform.python_version(),'tolerances':tolerances,'scenario_comparisons':len(comparisons),
        'maximum_scenario_pnl_error':max(abs(x['error']) for x in comparisons),
        'monte_carlo_analytic_cases':len(convergence),'lognormal_exact_var':exact_var,'lognormal_exact_es':exact_es,
        'published_coverage_benchmark':stats,'published_reference':'https://www.mathworks.com/help/risk/varbacktest.cc.html',
        'forecast_dates':study['backtest']['forecast_count'],'forecast_model_confidence_rows':len(study['backtest']['rows']),
        'historical_stresses':sum(s['kind']=='historical' for s in study['stresses']),
        'hypothetical_stresses':sum(s['kind']=='hypothetical' for s in study['stresses']),
        'archived_inputs_unchanged':True,'input_sha256':before,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'independence':'Compiled scenario pricer versus M3 scalar engine (already benchmarked to QuantLib); exact lognormal zero-bond tail; published statistical example; hand-checked empirical tails.',
        'limitations':study['limitations']}
    (out/'verification.json').write_text(json.dumps(verification,indent=2,allow_nan=False),encoding='utf-8')
    print(json.dumps({k:verification[k] for k in ('status','scenario_comparisons','maximum_scenario_pnl_error','monte_carlo_analytic_cases','forecast_dates','forecast_model_confidence_rows')},indent=2))


if __name__=='__main__':main()
