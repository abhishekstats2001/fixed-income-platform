"""Physical factor scenarios with deterministic Q valuation, and lagged replay."""
from dataclasses import dataclass
from datetime import date
import numpy as np
from .models import forecast
from .backtest import coverage_tests
from .metrics import integer, matrix


@dataclass(frozen=True)
class FactorHistory:
    dates: tuple[date, ...]
    changes: np.ndarray
    factor_names: tuple[str, ...]
    measure: str
    source: str
    data_label: str

    def __post_init__(self):
        dates = tuple(self.dates);names = tuple(self.factor_names)
        values = np.array(matrix(self.changes, 'Factor changes', 2), copy=True)
        if self.measure != 'P' or self.data_label not in ('synthetic', 'public') or not isinstance(self.source, str) or not self.source.strip():
            raise ValueError('Labelled physical-measure factor history required; Q pricing paths are not VaR scenarios')
        if values.shape != (len(dates), len(names)) or len(set(names)) != len(names) or any(not isinstance(n, str) or not n for n in names):
            raise ValueError('Unique factor names and aligned history required')
        if any(type(d) is not date for d in dates) or any(b <= a for a, b in zip(dates, dates[1:])):
            raise ValueError('Strictly increasing increment-end dates required')
        values.setflags(write=False)
        object.__setattr__(self, 'dates', dates);object.__setattr__(self, 'factor_names', names)
        object.__setattr__(self, 'changes', values)


def forecast_revaluation(pricer, history, confidences=(.95, .99), *, simulations=2000, seed=17, horizon=1, mean_policy='zero'):
    if not isinstance(history, FactorHistory) or tuple(pricer.factor_names) != history.factor_names:
        raise ValueError('History columns must match named pricing factors in exact order')
    integer(simulations, 'Simulations', 2);integer(seed, 'Seed', 0);integer(horizon, 'Horizon')
    if simulations > 10000 or seed >= 2**63 or horizon > 20 or len(history.dates) > 20000:
        raise ValueError('Bounded research budget: <=10000 draws, <=20 horizon observations, <=20000 history rows')
    result, losses = forecast(pricer, history.changes, confidences, horizon=horizon, simulations=simulations, seed=seed, mean_policy=mean_policy)
    result.update(factor_names=list(history.factor_names), scenario_measure='P', valuation_measure='Q',
                  data_label=history.data_label, source=history.source, pricing_policy=pricer.policy,
                  history_start=str(history.dates[0]), history_end=str(history.dates[-1]),
                  factor_contract='Additive decimal curve/state/volatility changes in named order; horizon counts observations, not calendar days.',
                  scenario_rejection='Any out-of-domain scenario aborts the request; no clipping, fallback model or discarded draws.',
                  live_risk_approved=False)
    result['monte_carlo']['distribution'] = 'iid Gaussian physical factor increments; includes curve/state/vol factors as named; not Q pricing paths'
    return result, losses


def rolling_revaluation_backtest(pricer, history, *, lookback=100, stride=5, simulations=512, seed=71, confidences=(.95,)):
    if not isinstance(history, FactorHistory) or tuple(pricer.factor_names) != history.factor_names:
        raise ValueError('Matching physical factor history required')
    integer(lookback, 'Lookback', 20);integer(stride, 'Stride');integer(simulations, 'Simulations', 2)
    indices = list(range(lookback, len(history.dates), stride))
    if not 2 <= len(indices) <= 100 or simulations > 2000:
        raise ValueError('Need 2..100 replay forecasts and <=2000 MC draws per forecast')
    rows = []
    for i in indices:
        training = FactorHistory(history.dates[i-lookback:i], history.changes[i-lookback:i], history.factor_names,
                                 history.measure, history.source, history.data_label)
        result, _ = forecast_revaluation(pricer, training, confidences, simulations=simulations, seed=seed+i)
        loss = float(pricer.losses(history.changes[i:i+1]).sum())
        for model in result['models']:
            c, var, es = model['confidence'], model['var'], model['expected_shortfall']
            rows.append({'date':str(history.dates[i]), 'forecast_as_of':str(training.dates[-1]),
                         'training_start':str(training.dates[0]), 'training_end':str(training.dates[-1]),
                         'method':model['method'], 'confidence':c, 'var':var, 'expected_shortfall':es,
                         'realized_loss':loss, 'exception':loss > var, 'sequence_index':i,
                         'quantile_loss':float((c-float(loss < var))*(loss-var)),
                         'es_tail_residual':float((loss-var)*(loss > var)/(1-c)-(es-var))})
    summaries = []
    for method in ('historical', 'parametric', 'monte_carlo'):
        for c in confidences:
            selected = [r for r in rows if r['method'] == method and r['confidence'] == c]
            flags = np.array([r['exception'] for r in selected], dtype=bool)
            summaries.append({'method':method, 'confidence':c,
                              **coverage_tests(flags, c, np.diff(indices) == 1),
                              'mean_quantile_loss':float(np.mean([r['quantile_loss'] for r in selected])),
                              'mean_es_tail_residual':float(np.mean([r['es_tail_residual'] for r in selected]))})
    return {'rows':rows, 'summaries':summaries, 'lookback':lookback, 'stride':stride,
            'forecast_count':len(indices), 'valuation_date':str(pricer.valuation_date),
            'interpretation':'Strictly lagged synthetic/public factor replay on one frozen-date portfolio. No time roll, cash-flow lifecycle or actual trading returns. Nonadjacent forecasts are excluded from transition tests; ES residual is descriptive.',
            'live_risk_approved':False}
