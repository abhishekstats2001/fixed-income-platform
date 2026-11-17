"""Upgrade model governance and explicitly budgeted numerical evidence.

Reuses the M8 decision/finding/card contracts without modifying archived M8 runs.
Independent numerical methods do not constitute independent human ownership.
"""
import numpy as np
from .governance import REQUIRED, validate_cards, finding, decision


def numerical_check(name, actual, reference, absolute_tolerance, relative_tolerance=0., *, budget='deterministic_price'):
    values = np.array([actual, reference, absolute_tolerance, relative_tolerance], dtype=float)
    if not np.isfinite(values).all() or absolute_tolerance < 0 or relative_tolerance < 0 or not name:
        raise ValueError('Finite numerical values and nonnegative predeclared tolerances required')
    if budget not in ('deterministic_price', 'finite_difference', 'sampling', 'discretization', 'calibration', 'accounting'):
        raise ValueError('Explicit supported numerical budget required')
    error = abs(float(actual)-float(reference))
    tolerance = float(absolute_tolerance+relative_tolerance*abs(reference))
    return {'check':name, 'actual':float(actual), 'reference':float(reference), 'error':error,
            'tolerance':tolerance, 'absolute_tolerance':absolute_tolerance, 'relative_tolerance':relative_tolerance,
            'budget':budget, 'status':'pass' if error <= tolerance else 'fail'}


def calibration_diagnostics(report):
    if report.get('measure') != 'Q' or report.get('status') not in ('completed', 'poor_fit'):
        return {'status':'blocked', 'reason':'Successful Q price fit evidence required'}
    residuals = np.asarray(report['residuals'], dtype=float)
    starts = report['starts'];params = np.asarray([s['parameters'] for s in starts if s['optimizer_success']], dtype=float)
    if residuals.ndim != 1 or not len(residuals) or not np.isfinite(residuals).all() or params.ndim != 2 or not np.isfinite(params).all():
        raise ValueError('Finite residuals and successful starting-point outcomes required')
    maximum = float(np.max(np.abs(residuals)))
    tolerance = report['acceptance_tolerance']
    if not np.isfinite(tolerance) or tolerance <= 0:raise ValueError('Positive calibration tolerance required')
    accepted = report['status'] == 'completed' and maximum <= tolerance
    return {'status':'accepted_research_fit' if accepted else 'blocked', 'residual_mean':float(residuals.mean()),
            'residual_rmse':float(np.sqrt(np.mean(residuals**2))), 'residual_max':maximum,
            'acceptance_tolerance':tolerance, 'successful_starts':len(params), 'total_starts':len(starts),
            'parameter_range_across_successful_starts':np.ptp(params, axis=0).tolist(),
            'weak_identification':bool(report['weak_identification']), 'at_boundary':bool(report['at_boundary']),
            'interpretation':'Residual acceptance and local identification are separate. Parameter range includes poor-fit optimizer successes; inspect their residuals before interpreting dispersion.'}


def parameter_monitor(previous, current, *, relative_threshold=.25, absolute_floor=1e-6):
    if not previous or set(previous) != set(current) or not np.isfinite([relative_threshold, absolute_floor]).all() or relative_threshold <= 0 or absolute_floor <= 0:
        raise ValueError('Same nonempty parameter keys and positive finite monitoring thresholds required')
    rows = []
    for name in sorted(previous):
        old, new = previous[name], current[name]
        if not np.isfinite([old, new]).all():raise ValueError('Finite parameter snapshots required')
        relative = abs(new-old)/max(abs(old), absolute_floor)
        rows.append({'parameter':name, 'previous':old, 'current':new, 'relative_change':relative,
                     'threshold':relative_threshold, 'absolute_floor':absolute_floor, 'alert':bool(relative > relative_threshold)})
    return {'status':'review_required' if any(r['alert'] for r in rows) else 'within_thresholds', 'parameters':rows,
            'interpretation':'Synthetic snapshot comparison; thresholds are diagnostics, never approval or automatic recalibration.'}


def upgrade_registry():
    definitions = {
        'vasicek':('Gaussian OU short rate and affine bonds', 'Gaussian conditional integration and QuantLib', 'Negative rates; Q parameters need market calibration'),
        'cir':('Square-root nonnegative short rate and affine bonds', 'Separate bounded backward PDE, refinement and MC comparisons', 'MC discount-integration bias; CIR options excluded from deterministic VaR'),
        'hull_white':('Curve-fitted shifted OU model', 'Gaussian conditional integration, QuantLib and initial-curve identities', 'Curve fit is not volatility calibration; smooth curves required'),
        'black_scholes_black76':('Lognormal European payoff and Greeks', 'Normal-payoff quadrature, QuantLib, parity and finite differences', 'Unshifted positive-underlying assumptions; no jumps or stochastic basis'),
        'crr':('Risk-neutral backward induction with early exercise', 'European analytic limits and hand two-step fixture', 'Lattice oscillation; invalid transition probabilities rejected'),
        'option_mc':('Discounted exact-GBM terminal payoff estimation', 'Analytical prices, fixed-seed comparisons and pair-level SE checks', 'Normal CI approximate; rare payoff and sampling error remain'),
        'volatility_surface':('Bounded strike-expiry total-variance interpolation', 'Quote reproduction, sampled arbitrage diagnostics and negative controls', 'Finite-grid checks are not a global arbitrage proof'),
        'revaluation_risk':('Frozen-date full repricing and physical-factor VaR/ES', 'Legacy compiler reconciliation, separate references, FD ladders and accounting', 'No carry/trading P&L; Gaussian delta-normal approximation may miss nonlinear tails'),
    }
    cards = []
    for name, (framework, reference, limitation) in definitions.items():
        card = {key:'Not applicable to this numerical pricing/risk model' for key in REQUIRED}
        card.update(model_id=name, version='1.0.0', objective='Transparent research pricing and quantitative risk',
                    conceptual_framework=framework, mathematical_assumptions=limitation,
                    data_selection='Labelled synthetic cases; original public archives preserved',
                    feature_engineering='Explicit dates, measures, decimal factors and named scenario order',
                    parameter_estimation='P historical estimation is separate from Q pricing parameters',
                    calibration='Price residuals, starts, bounds and local identification diagnostics; synthetic only',
                    implementation='Own production formulas/adapters; reuse documented conventions and numerical primitives',
                    outputs='Prices, sensitivities, scenario P&L, VaR/ES and evidence with declared budgets',
                    intended_use='Research demonstration and interview explanation', prohibited_use='Live trading, regulatory or independent human approval claims',
                    limitations=limitation, development_role='Project model implementation',
                    validation_role='Separate technical challenge methods under the same project ownership: '+reference)
        cards.append(card)
    validate_cards(cards)
    return cards


def validation_report(checks, calibrations, monitoring):
    diagnostics = {name:calibration_diagnostics(value) for name, value in calibrations.items()}
    checks = list(checks)
    for name, result in diagnostics.items():
        checks.append(numerical_check(name+'_accepted_calibration', float(result['status'] != 'blocked'), 1., 0., budget='calibration'))
    findings = [finding('revaluation_risk', 'scope', 'high', 'No independent human approval or prospective trading outcomes.',
                        'Synthetic frozen-date valuation and replay', 'Obtain independent review and prospective operational evidence before production use.')]
    findings.append(finding('cir', 'numerical', 'medium', 'CIR option sampling error is separate from integration bias; MC option VaR is unsupported.',
                            'Phase 2 PDE/integration study and Phase 3 rejection gate', 'Use grid and sampling budgets; do not rank noisy prices as exact scenario P&L.'))
    for name, result in diagnostics.items():
        if result.get('weak_identification'):
            findings.append(finding(name, 'calibration', 'medium', 'Weak local parameter identification despite possible price fit.',
                                    'Calibration Jacobian and starting-point diagnostics', 'Inspect quote informativeness and parameter stability.'))
    if monitoring['status'] == 'review_required':
        findings.append(finding('hull_white', 'monitoring', 'medium', 'Synthetic parameter snapshot breached the declared threshold.',
                                'Parameter monitoring rows', 'Review synthetic drift; do not automatically promote or recalibrate.'))
    return {'status':'completed', 'registry':upgrade_registry(), 'checks':checks, 'calibration_diagnostics':diagnostics,
            'monitoring':monitoring, 'findings':findings, 'decision':decision(checks, findings),
            'validation_protocol':'Separate equations/methods and predeclared deterministic, sampling, discretization and calibration budgets; reference code shares numerical primitives and project ownership.'}
