"""Recompute and investigate every unselected date; never relax research gates."""
import argparse
import hashlib
import json
from pathlib import Path
import platform

import numpy as np
import scipy
from fi_platform.curves.calibration import fit_parametric
from fi_platform.curves.policy import POLICY, assess, select_method
from fi_platform.curves.service import comparison
from fi_platform.history import write_json

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'artifacts/completion/curves'


def shape(curve, intervals):
    edges = np.linspace(0, 30, intervals+1)
    forwards = curve.forward_rate(edges[:-1], edges[1:])
    jumps = np.abs(np.diff(forwards))*10000
    worst = int(np.argmax(jumps))
    negative = np.flatnonzero(forwards < -1e-10)
    return {'intervals': intervals, 'max_adjacent_change_bps': float(jumps[worst]),
        'largest_jump_boundary_years': float(edges[worst+1]),
        'minimum_forward_cc': float(np.min(forwards)),
        'minimum_forward_inside_quote_support_cc': float(np.min(forwards[edges[:-1] >= .25])),
        'negative_interval_count': len(negative),
        'negative_interval_envelope_years': [float(edges[negative[0]]), float(edges[negative[-1]+1])] if len(negative) else None}


def review(saved):
    times = np.asarray(saved['inputs']['times'])
    rates = np.asarray(saved['inputs']['par_rates'])
    curves, details = comparison(times, rates)
    keep = times != 5.0
    held, _ = comparison(times[keep], rates[keep])
    holdout = {m: float((c.par_yield(5)-rates[~keep][0])*10000) for m,c in held.items()}
    grid = np.linspace(.25, 30, 120)
    sensitivity = {m: {'quote_zero_change_bps': 0., 'settings_zero_change_bps': 0.} for m in curves}
    experiments = []
    for kind in ('parallel', '10y'):
        for sign in (-1, 1):
            bumped = rates + sign*.0001*(np.ones(len(times)) if kind == 'parallel' else (times == 10))
            new, _ = comparison(times, bumped)
            for m, c in new.items():
                delta = float(np.max(np.abs(c.zero_rate(grid)-curves[m].zero_rate(grid)))*10000)
                sensitivity[m]['quote_zero_change_bps'] = max(sensitivity[m]['quote_zero_change_bps'], delta)
                experiments.append({'method': m, 'experiment': f'{kind}_{sign:+d}bp', 'max_zero_change_bps': delta})
    for m in ('ns', 'nss'):
        for scale in (.5, 2.):
            fit = fit_parametric(times, rates, m, max_evaluations=3000, tau_start_scale=scale)
            delta = float(np.max(np.abs(fit.curve.zero_rate(grid)-curves[m].zero_rate(grid)))*10000)
            sensitivity[m]['settings_zero_change_bps'] = max(sensitivity[m]['settings_zero_change_bps'], delta)
            experiments.append({'method': m, 'experiment': f'tau_starts_x{scale}_max_nfev3000',
                'max_zero_change_bps': delta, 'alternative_fit_diagnostics': fit.diagnostics,
                'parameter_changes': (fit.curve.parameters-np.asarray(details[m]['parameters'])).tolist()})
    decisions = {m: assess(details[m], holdout[m], sensitivity[m]) for m in curves}
    methods = {}
    for m, curve in curves.items():
        residuals = [(float(curve.par_yield(t))-r)*10000 for t,r in zip(times,rates)]
        worst = int(np.argmax(np.abs(residuals)))
        methods[m] = {'diagnostics': details[m], 'held_out_5y_error_bps': holdout[m],
            'worst_quote_tenor_years': float(times[worst]), 'worst_quote_error_bps': float(residuals[worst]),
            'shape_grid_checks': [shape(curve,n) for n in (600,1200,2400)],
            'sensitivity': sensitivity[m], 'decision': decisions[m],
            'baseline_max_error_change_from_archive_bps': float(abs(details[m]['max_abs_error_bps']-saved['in_sample'][m]['max_abs_error_bps']))}
    selected = select_method(decisions)
    return {'date': saved['date'], 'inputs': saved['inputs'], 'methods': methods,
        'experiments': experiments, 'selected_research_method': selected,
        'disposition': 'retain_rejection_no_automatic_fallback' if selected is None else 'requires_further_review',
        'live_pricing_approved': False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', type=Path, default=ROOT/'artifacts/m2_closure/curve_review')
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    candidates = []
    for path in sorted(SOURCE.glob('????-??-??.json')):
        saved = json.loads(path.read_text())
        if saved['selected_research_method'] is None:
            candidates.append((path, saved))
    if len(candidates) != 4:
        raise ValueError('Study changed: revisit the four-date closure scope explicitly')
    results = []
    for path, saved in candidates:
        print(f"Recomputing and investigating {saved['date']}", flush=True)
        result = review(saved)
        result['source_report_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        write_json(args.output_dir/path.name, result)
        results.append(result)
        print(f"{saved['date']}: {result['disposition']}", flush=True)
    summary = {'policy': POLICY, 'python': platform.python_version(), 'numpy': np.__version__,
        'scipy': scipy.__version__, 'dates_reviewed': len(results),
        'dispositions': {r['date']: r['disposition'] for r in results},
        'all_dates_remain_unselected': all(r['selected_research_method'] is None for r in results),
        'thresholds_relaxed': False, 'independent_validation_claimed': False,
        'limitations': ['Same developer and numerical engine; not organizationally independent validation.',
            'Grid roughness is resolution-dependent; original 1200-interval policy remains unchanged.',
            'Four rejected dates investigated, not exhaustive daily parameter sensitivity.',
            'Disposition closes the research investigation, not the underlying model limitations.'],
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    write_json(args.output_dir/'summary.json', summary)
    # Export a concise comparable table alongside full JSON diagnostics.
    import csv
    with (args.output_dir/'findings.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream)
        writer.writerow(['date','method','max_quote_error_bp','held_out_5y_error_bp','roughness_bp',
            'worst_jump_years','quote_sensitivity_bp','solver_sensitivity_bp','reasons','disposition'])
        for r in results:
            for m, item in r['methods'].items():
                writer.writerow([r['date'],m,item['diagnostics']['max_abs_error_bps'],item['held_out_5y_error_bps'],
                    item['shape_grid_checks'][1]['max_adjacent_change_bps'],
                    item['shape_grid_checks'][1]['largest_jump_boundary_years'],
                    item['sensitivity']['quote_zero_change_bps'],item['sensitivity']['settings_zero_change_bps'],
                    '|'.join(item['decision']['reasons']),r['disposition']])
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
