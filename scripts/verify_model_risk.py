"""Phase 3 numerical evidence with separate budgets and retained failed checks."""
import argparse
from dataclasses import replace
from datetime import timedelta
import hashlib
import json
from pathlib import Path
import numpy as np

from fi_platform.pricing import ZeroCouponBond
from fi_platform.pricing.curves import DatedCurve, FlatCurve
from fi_platform.pricing.rate_options import Caplet, model_mc_sensitivity
from fi_platform.risk.portfolio import Position
from fi_platform.risk.revaluation import CurveRevaluationPricer, HullWhiteCurvePricer, ModelStatePricer, SmoothZeroShock
from fi_platform.risk.upgrade import run_request, example_market
from fi_platform.validation.derivatives_risk import numerical_check
from fi_platform.validation.revaluation_reference import black_rate_reference, gaussian_rate_reference, five_point_derivatives
from fi_platform.validation.options_reference import cir_discounted_payoff_pde
from fi_platform.pricing.options.service import write_csv
from fi_platform.short_rates import HullWhite

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser();parser.add_argument('--output', type=Path, required=True);args = parser.parse_args()
    out = args.output
    if out.exists():raise ValueError('Choose a new benchmark directory')
    report = run_request(ROOT/'config/model_risk/synthetic_study.json', out/'study')
    checks = list(report['validation']['checks']);convergence = []
    def check(name, actual, reference, absolute, relative=0., budget='deterministic_price'):
        checks.append(numerical_check(name, actual, reference, absolute, relative, budget=budget))
    c = report['config'];today, d, p, legacy, options, models = example_market(c)
    # Independent normal-payoff integration, including curve and vol perturbations.
    for position in options:
        instrument = position.instrument
        pricer = CurveRevaluationPricer([position], d, p, keys=[1.], volatility_factor=True)
        for dr, dv in [(0., 0.), (.0025, .025), (-.0025, -.025)]:
            ref = position.quantity*black_rate_reference(instrument, DatedCurve(today, FlatCurve(c['discount_rate']+dr)),
                                                         DatedCurve(today, FlatCurve(c['projection_rate']+dr)), position.volatility+dv)
            check(position.name+f'_price_{dr}_{dv}', pricer.values([dr, dv])[0], ref, 2e-5, 1e-10)
        reference = lambda x:position.quantity*black_rate_reference(instrument, DatedCurve(today, FlatCurve(c['discount_rate']+x)),
                                                                   DatedCurve(today, FlatCurve(c['projection_rate']+x)), position.volatility)
        ref = five_point_derivatives(reference, .00025)
        for h in (.0004, .0002, .0001, .00005):
            delta, gamma = pricer.derivatives([h, .001], hessian=False)
            error = float((delta[0, 0]-ref['delta'])*1e-4)
            convergence.append({'instrument':position.name, 'method':'Black curve DV01', 'bump':h,
                                'actual':float(-delta[0, 0]*1e-4), 'reference':-ref['delta']*1e-4, 'error':error})
        check(position.name+'_curve_dv01', -pricer.position_delta[0, 0]*1e-4, -ref['delta']*1e-4, .002, 2e-5, 'finite_difference')
        vol_ref = five_point_derivatives(lambda x:position.quantity*black_rate_reference(instrument, d, p, position.volatility+x), .001)
        check(position.name+'_vega_per_point', pricer.position_delta[0, 1]*.01, vol_ref['delta']*.01, 2e-4, 2e-5, 'finite_difference')
    # Rate-model option integration is independent of production exchange/Jamshidian formulas.
    for name in ('vasicek', 'hull_white'):
        model = models[name]
        for original in (options[0], options[-1]):
            # Unit notional bounds quadrature error before derivative differencing.
            inst = replace(original.instrument, notional=1.) if isinstance(original.instrument, Caplet) else replace(original.instrument, swap=replace(original.instrument.swap, notional=1.))
            pos = replace(original, instrument=inst, volatility=None)
            pricer = ModelStatePricer([pos], today, model, c['discount_rate'])
            for shift in (-.0025, 0., .0025):
                reference = gaussian_rate_reference(inst, today, model, c['discount_rate']+shift)
                check(name+'_'+pos.name+f'_integration_{shift}', pricer.values([shift])[0], reference, 3e-8)
            ref = five_point_derivatives(lambda x:gaussian_rate_reference(inst, today, model, c['discount_rate']+x), .0005)
            delta, gamma = pricer.derivatives()
            check(name+'_'+pos.name+'_state_delta', delta[0, 0], ref['delta'], 2e-5, 2e-5, 'finite_difference')
            check(name+'_'+pos.name+'_state_gamma', gamma[0, 0, 0], ref['gamma'], .015, .001, 'finite_difference')
    # HW initial-curve refit compared with direct discounted zero cash flow.
    model = models['hull_white'];keys = c['key_tenors_years']
    zero = Position('zero', ZeroCouponBond(today, today+timedelta(days=365*5), 100., 'null', 'unadjusted'))
    hw = HullWhiteCurvePricer([zero], today, model, keys=keys)
    for move in [-.005, -.001, 0., .001, .005]:
        check('HW_refit_zero_'+str(move), hw.values([move]*len(keys))[0], 100*np.exp(-(.03+move)*5), 1e-10)
    state = ModelStatePricer([zero], today, model, .03)
    check('HW_state_is_not_parallel_curve', float(abs(hw.values([.002]*len(keys))[0]-state.values([.002])[0]) > .1), 1., 0., budget='accounting')
    # CIR finite-bump sensitivity: independent MC up/down uncertainty versus PDE.
    cir = models['cir'];cap = replace(options[0].instrument, notional=1.)
    expiry = (cap.fixing-today).days/365.;start = (cap.start-today).days/365.;end = (cap.end-today).days/365.
    def pde(model, rate, grid):
        def payoff(r):return max(model.bond(expiry, start, r)-(1+cap.accrual*cap.strike)*model.bond(expiry, end, r), 0.)
        return cir_discounted_payoff_pde(model, rate, expiry, payoff, grid_points=grid, time_steps=1200)['price']
    cir_rows = []
    for row in report['cir_mc_sensitivities']:
        parameter, bump = row['parameter'], row['bump'];references = []
        for grid in (1601, 3201):
            up_model = replace(cir, sigma=cir.sigma+bump) if parameter == 'sigma' else cir
            down_model = replace(cir, sigma=cir.sigma-bump) if parameter == 'sigma' else cir
            up_rate = .03+bump if parameter == 'initial_rate' else .03
            down_rate = .03-bump if parameter == 'initial_rate' else .03
            value = (pde(up_model, up_rate, grid)-pde(down_model, down_rate, grid))/(2*bump)
            references.append(value)
            cir_rows.append({'parameter':parameter, 'grid_points':grid, 'finite_bump_reference':value,
                             'mc_sensitivity':row['sensitivity'], 'mc_standard_error':row['standard_error']})
        # Derivative grid error is explicitly separate from sampling and finite-bump truncation.
        check('CIR_'+parameter+'_PDE_refinement', references[-1], references[-2], .003, budget='discretization')
        check('CIR_'+parameter+'_MC_vs_PDE', row['sensitivity'], references[-1], 5*row['standard_error']+.003, budget='sampling')
    small = next(r for r in report['curve_risk']['scenarios'] if r['name'] == 'combined_small')
    check('cross_gamma_improves_small_stress', float(abs(small['quadratic_error']) < abs(small['linear_error'])), 1., 0., budget='finite_difference')
    check('backtest_strict_information_lag', float(all(r['training_end'] < r['date'] for r in report['backtest']['rows'])), 1., 0., budget='accounting')
    write_csv(out/'numerical_benchmarks.csv', checks);write_csv(out/'greek_convergence.csv', convergence);write_csv(out/'cir_sensitivity_reference.csv', cir_rows)
    result = {'status':'passed' if all(r['status'] == 'pass' for r in checks) else 'failed', 'checks':checks,
              'source_revision':report['source_revision'], 'working_tree_dirty':report['working_tree_dirty'],
              'source_hashes':report['source_hashes'], 'versions':report['versions'],
              'reference_sha256':hashlib.sha256((ROOT/'src/fi_platform/validation/revaluation_reference.py').read_bytes()).hexdigest(),
              'verifier_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'limitations':['References share financial conventions, validated bond functions and project ownership.',
                             'CIR sensitivity sampling gate includes a separate PDE grid budget; no statistical coverage certification.',
                             'Predeclared synthetic frozen-date research; no human signoff or trading returns.']}
    result['evidence_sha256'] = {p.relative_to(out).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*')) if p.is_file()}
    (out/'verification.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    print(json.dumps({'status':result['status'], 'checks':len(checks), 'output':str(out)}))
    if result['status'] != 'passed':raise SystemExit(1)


if __name__ == '__main__':main()
