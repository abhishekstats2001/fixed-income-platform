"""Versioned synthetic Phase 3 portfolio, risk and validation study."""
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from importlib.metadata import version
from pathlib import Path
import hashlib
import json
import subprocess
import numpy as np

from fi_platform.pricing import FixedRateBond, ZeroCouponBond, VanillaSwap
from fi_platform.pricing.dates import ScheduleSpec
from fi_platform.pricing.curves import DatedCurve, FlatCurve
from fi_platform.pricing.rate_options import Caplet, EuropeanSwaption, model_mc_sensitivity, model_sensitivities
from fi_platform.pricing.options.service import write_csv
from fi_platform.short_rates import Vasicek, CIR, HullWhite, SmoothDiscountCurve
from fi_platform.short_rates.calibration import calibrate
from fi_platform.market_risk.pricing import ScenarioPricer
from fi_platform.market_risk.revaluation import FactorHistory, forecast_revaluation, rolling_revaluation_backtest
from fi_platform.validation.derivatives_risk import numerical_check, parameter_monitor, validation_report
from .portfolio import Position
from .revaluation import RateOptionPosition, CurveRevaluationPricer, HullWhiteCurvePricer, ModelStatePricer, revaluation_risk


ROOT = Path(__file__).resolve().parents[3]


def example_market(config):
    today = date(2026, 11, 17)
    discount = DatedCurve(today, FlatCurve(config['discount_rate']), 'synthetic discount')
    projection = DatedCurve(today, FlatCurve(config['projection_rate']), 'synthetic projection')
    fixed = FixedRateBond(ScheduleSpec(date(2024, 11, 17), date(2031, 11, 17), 6, 'null', 'unadjusted'), .04, 100000., 'ACT/365F')
    zero = ZeroCouponBond(date(2024, 11, 17), date(2033, 11, 17), 50000.)
    swap = VanillaSwap(date(2027, 11, 19), date(2032, 11, 19), 100000., .035,
                       floating_months=6, calendar='null', roll='unadjusted', fixing_lag=0)
    legacy = [Position('fixed_bond', fixed), Position('payer_swap', swap), Position('short_zero', zero, -1.)]
    cap = Caplet(date(2027, 11, 17), date(2027, 11, 19), date(2028, 11, 19), date(2028, 11, 19), .035, 100000.)
    swpt = EuropeanSwaption(date(2027, 11, 17), swap)
    options = [RateOptionPosition('caplet', cap, volatility=config['black_volatility']),
               RateOptionPosition('short_floorlet', replace(cap, kind='floorlet'), -.5, volatility=config['black_volatility']),
               RateOptionPosition('payer_swaption', swpt, volatility=config['black_volatility'])]
    curve = SmoothDiscountCurve([0., 1., 3., 10., 30.], np.exp(-config['discount_rate']*np.array([0., 1., 3., 10., 30.])), 'synthetic://phase3-flat')
    models = {'vasicek':Vasicek(.4, .04, .015, 'Q'), 'cir':CIR(.6, .04, .12, 'Q'),
              'hull_white':HullWhite(.2, .012, curve, 'Q')}
    return today, discount, projection, legacy, options, models


def synthetic_history(pricer, rows, seed):
    if type(rows) is not int or not 40 <= rows <= 500:
        raise ValueError('Synthetic history rows must be 40..500')
    rng = np.random.Generator(np.random.PCG64(seed))
    n = len(pricer.factor_names)
    if pricer.factor_names == ('initial_short_rate',):
        changes = rng.normal(0, .0006, (rows, 1))
    else:
        # Fixed predeclared P-factor generator, not Q rate-model pricing paths.
        level = rng.normal(0, .00045, (rows, 1));slope = rng.normal(0, .0002, (rows, 1))
        changes = level+slope*np.linspace(-1, 1, n)+rng.normal(0, .00008, (rows, n))
        if pricer.factor_names[-1] == 'black_volatility':
            changes[:, -1] = -.8*level[:, 0]+rng.normal(0, .003, rows)
    days = tuple(date(2024, 1, 1)+timedelta(days=i) for i in range(rows))
    return FactorHistory(days, changes, pricer.factor_names, 'P', 'synthetic://fixed-seed-level-slope-vol', 'synthetic')


def calibration_study(models, rate):
    result = {};maturities = [.25, .5, 1., 2., 3., 5., 10., 20.]
    for name in ('vasicek', 'cir'):
        model = models[name]
        targets = [model.bond(0, t, rate) for t in maturities]
        result[name] = calibrate(name, maturities, targets, [[.2, .03, .01], [.8, .05, .15]], rate=rate, tolerance=1e-7)
    model = models['hull_white']
    instruments = [[e, e+t, k] for e, t, k in [(1, 3, .9), (2, 5, .8), (3, 7, .7), (1, 8, .8), (4, 4, .9)]]
    targets = [model.bond_option(*row) for row in instruments]
    result['hull_white'] = calibrate('hull_white', instruments, targets, [[.1, .008], [.5, .025]], curve=model.curve, tolerance=1e-7)
    return result


def run_request(path, output):
    path, output = Path(path), Path(output)
    if output.exists():raise ValueError('Choose a new immutable output directory')
    raw = path.read_bytes();config = json.loads(raw)
    required = {'schema_version', 'data_label', 'seed', 'history_rows', 'simulations', 'lookback', 'replay_stride',
                'key_tenors_years', 'discount_rate', 'projection_rate', 'black_volatility'}
    if set(config) != required or type(config['schema_version']) is not int or config['schema_version'] != 1 or config['data_label'] != 'synthetic':
        raise ValueError('Exact version-1 synthetic study configuration required')
    for key, low, high in [('seed', 0, 2**63-1000), ('history_rows', 40, 500), ('simulations', 32, 4096), ('lookback', 20, 400), ('replay_stride', 1, 100)]:
        if type(config[key]) is not int or not low <= config[key] <= high:raise ValueError('Invalid '+key)
    if not 2 <= len(range(config['lookback'], config['history_rows'], config['replay_stride'])) <= 100:
        raise ValueError('Need 2..100 out-of-sample replay forecasts')
    today, discount, projection, legacy, options, models = example_market(config)
    keys = config['key_tenors_years'];n = len(keys)
    pricer = CurveRevaluationPricer(legacy+options, discount, projection, keys=keys, volatility_factor=True)
    stresses = [{'name':'parallel_up_25bp', 'shocks':[.0025]*n+[0.]},
                {'name':'parallel_down_25bp', 'shocks':[-.0025]*n+[0.]},
                {'name':'steepener', 'shocks':np.r_[np.linspace(-.0025, .0025, n), 0.].tolist()},
                {'name':'vol_up_5_points', 'shocks':[0.]*n+[.05]},
                {'name':'combined_small', 'shocks':[.0005]*n+[.005]},
                {'name':'combined_stress', 'shocks':[.005]*n+[.1]}]
    curve_risk = revaluation_risk(pricer, stresses)
    history = synthetic_history(pricer, config['history_rows'], config['seed'])
    market, losses = forecast_revaluation(pricer, history, simulations=config['simulations'], seed=config['seed']+1)
    backtest = rolling_revaluation_backtest(pricer, history, lookback=config['lookback'], stride=config['replay_stride'],
                                          simulations=min(512, config['simulations']), seed=config['seed']+2)
    model_positions = legacy + [replace(p, volatility=None) for p in options]
    hw_pricer = HullWhiteCurvePricer(model_positions, today, models['hull_white'], keys=keys)
    hw_risk = revaluation_risk(hw_pricer, [{'name':'parallel_up_25bp', 'shocks':[.0025]*n},
                                        {'name':'steepener', 'shocks':np.linspace(-.0025, .0025, n).tolist()}])
    state_risks = {};state_market = {}
    for name, model in models.items():
        state = ModelStatePricer(legacy if name == 'cir' else model_positions, today, model, config['discount_rate'])
        state_risks[name] = revaluation_risk(state, [{'name':'state_up_25bp', 'shocks':[.0025]}, {'name':'state_down_25bp', 'shocks':[-.0025]}])
        state_market[name] = forecast_revaluation(state, synthetic_history(state, config['history_rows'], config['seed']),
                                                 simulations=min(512, config['simulations']), seed=config['seed']+3)[0]
    checks = [];rng = np.random.default_rng(71);shocks = rng.normal(0, .002, (32, n))
    for channel in ('joint', 'discount', 'projection'):
        slow = CurveRevaluationPricer(legacy, discount, projection, keys=keys, channel=channel)
        fast = ScenarioPricer(legacy, discount, projection, keys=keys, channel=channel)
        checks.append(numerical_check(channel+'_legacy_pnl_max_error', float(np.max(np.abs(slow.pnl(shocks)-fast.pnl(shocks)))), 0., 1e-6, budget='accounting'))
        checks.append(numerical_check(channel+'_legacy_dv01_max_error', float(np.max(np.abs((slow.position_delta-fast.position_delta)*1e-4))), 0., .001, budget='finite_difference'))
    for row in market['models']:
        if 'es_allocation_error' in row:checks.append(numerical_check(row['method']+str(row['confidence'])+'_es_allocation', row['es_allocation_error'], 0., 1e-8, budget='accounting'))
    calibrations = calibration_study(models, config['discount_rate'])
    monitoring = parameter_monitor({'a':.2, 'sigma':.012}, {'a':.205, 'sigma':.017})
    validation = validation_report(checks, calibrations, monitoring)
    sensitivities = {name:model_sensitivities(options[0].instrument, today, model, config['discount_rate'])
                     for name, model in models.items() if name != 'cir'}
    unit_cap = replace(options[0].instrument, notional=1.)
    cir_sensitivities = [model_mc_sensitivity(unit_cap, today, models['cir'], config['discount_rate'], parameter, bump,
                                           paths=12000, steps=128, seed=config['seed']+10)
                         for parameter, bump in [('initial_rate', .002), ('sigma', .006)]]
    # Create the artifact directory after calculations succeed, preserving old runs.
    output.mkdir(parents=True, exist_ok=False)
    write_csv(output/'factor_history.csv', [{'date':str(day), **dict(zip(history.factor_names, row))} for day, row in zip(history.dates, history.changes)])
    write_csv(output/'stress.csv', [{k:r[k] for k in ('name', 'exact_pnl', 'linear_pnl', 'quadratic_pnl', 'linear_error', 'quadratic_error')} for r in curve_risk['scenarios']])
    write_csv(output/'risk_forecasts.csv', [{k:r[k] for k in ('method', 'confidence', 'var', 'expected_shortfall')} for r in market['models']])
    write_csv(output/'backtest.csv', backtest['rows'])
    for name, values in losses.items():
        write_csv(output/(name+'_losses.csv'), [dict(zip(pricer.names, row)) for row in values])
    sources = [Path(__file__), ROOT/'src/fi_platform/risk/revaluation.py', ROOT/'src/fi_platform/market_risk/revaluation.py', ROOT/'src/fi_platform/validation/derivatives_risk.py']
    try:
        revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
        dirty = bool(subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True, stderr=subprocess.DEVNULL))
    except (OSError, subprocess.CalledProcessError):
        # Source-archive reproduction still has exact file hashes without .git.
        revision, dirty = None, None
    report = {'schema_version':1, 'model_version':'1.0.0', 'status':'completed' if validation['decision']['technical_checks'] == 'passed' else 'review_required',
              'created_at_utc':datetime.now(timezone.utc).isoformat(), 'source_revision':revision, 'working_tree_dirty':dirty,
              'config':config, 'config_sha256':hashlib.sha256(raw).hexdigest(),
              'source_hashes':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
              'versions':{p:version(p) for p in ('numpy', 'scipy', 'QuantLib')}, 'curve_risk':curve_risk, 'market_risk':market,
              'backtest':backtest, 'hull_white_curve_risk':hw_risk, 'state_risks':state_risks, 'state_market_risk':state_market,
              'parameter_sensitivities':sensitivities, 'cir_mc_sensitivities':cir_sensitivities, 'calibrations':calibrations,
              'validation':validation, 'live_risk_approved':False,
              'limitations':['Synthetic physical factor scenarios and Q pricing assumptions; not market calibration or actual trading P&L.',
                             'CIR options remain separate sampling/integration diagnostics, excluded from deterministic portfolio VaR.',
                             'HW curve shocks refit deterministic shift only; a/sigma are frozen. Cubic node risk differs from linear-hat key risk.',
                             'Short sparse replay cannot certify coverage or independence. No independent human approval.',
                             'New model API/SQL/dashboard integration remains Phase 4.']}
    report['artifact_sha256'] = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in output.iterdir() if p.is_file()}
    (output/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    return report
