"""Chronological folds purged by label availability, shared by M6 and M7.

Dates are observation dates, not an assumed Monday-Friday trading calendar.
An outcome observed at an origin close is available for the next forecast.
"""
from dataclasses import dataclass
from datetime import date
import numpy as np


@dataclass(frozen=True)
class Fold:
    name: str
    stage: str
    train: tuple[int, ...]
    calibration: tuple[int, ...]
    evaluation: tuple[int, ...]
    refit_date: str
    purged_before_calibration: int
    purged_before_evaluation: int


def build_folds(origins, outcomes, blocks, *, window='expanding', train_size=None,
                min_train=1000, calibration_size=126, min_evaluation=20):
    origins=tuple(date.fromisoformat(str(x)) for x in origins)
    outcomes=tuple(date.fromisoformat(str(x)) for x in outcomes)
    if not origins or len(origins)!=len(outcomes):
        raise ValueError('Aligned nonempty information dates required')
    if any(a>=b for a,b in zip(origins,origins[1:])) or any(a>=b for a,b in zip(outcomes,outcomes[1:])):
        raise ValueError('Strictly increasing unique information dates required')
    if any(a>=b for a,b in zip(origins,outcomes)):
        raise ValueError('Every label must mature after its feature origin')
    if window not in ('expanding','rolling') or any(type(x) is not int or x<1 for x in (min_train,calibration_size,min_evaluation)):
        raise ValueError('Valid window and positive integer observation counts required')
    if window=='rolling' and (type(train_size) is not int or train_size<min_train):
        raise ValueError('Rolling training size must meet minimum observations')
    if window=='expanding' and train_size is not None:
        raise ValueError('Expanding window does not accept a rolling size')
    folds=[];last_end=None;names=set();test_started=False
    for block in blocks:
        start,end=(date.fromisoformat(block[k]) for k in ('start','end'))
        name=block['name'];stage=block['stage']
        if not isinstance(name,str) or not name or name in names or stage not in ('validation','test'):
            raise ValueError('Unique fold names and validation/test stage required')
        if start>end or (last_end is not None and start<=last_end) or (test_started and stage!='test'):
            raise ValueError('Ordered disjoint validation blocks must precede test blocks')
        names.add(name);last_end=end;test_started |= stage=='test'
        ev=[i for i,d in enumerate(outcomes) if start<=d<=end]
        if len(ev)<min_evaluation:raise ValueError('Insufficient evaluation observations')
        # Features and targets cannot straddle the evaluation origin boundary.
        before=[i for i in range(ev[0]) if outcomes[i]<=origins[ev[0]]]
        if len(before)<calibration_size:raise ValueError('Insufficient mature calibration observations')
        cal=before[-calibration_size:]
        eligible=[i for i in range(cal[0]) if outcomes[i]<=origins[cal[0]]]
        purged_train=cal[0]-len(eligible)
        tr=eligible[-train_size:] if window=='rolling' else eligible
        if len(tr)<min_train:raise ValueError('Insufficient mature training observations')
        folds.append(Fold(name,stage,tuple(tr),tuple(cal),tuple(ev),str(origins[ev[0]]),
                          purged_train,ev[0]-len(before)))
    if not folds:raise ValueError('At least one fold required')
    return folds


def aggregate_horizon(data, horizon=1):
    """Direct cumulative-bp targets and actual maturity dates for overlap tests.

    Statistical ARIMA/GARCH study currently supports horizon=1 only; this helper
    does not pretend that one-step variance forecasts are multi-step forecasts.
    """
    from .data import ForecastData
    if type(horizon) is not int or horizon<1 or horizon>len(data.dates):
        raise ValueError('Valid observation horizon required')
    if np.any(np.diff(data.source_indices)!=1):raise ValueError('Contiguous observed targets required')
    n=len(data.dates)-horizon+1
    return ForecastData(dates=data.dates[horizon-1:],origin_dates=data.origin_dates[:n],
        features=data.features[:n].copy(),changes=np.convolve(data.changes,np.ones(horizon),'valid'),
        levels=data.levels[horizon-1:].copy(),source_indices=data.source_indices[horizon-1:].copy(),
        feature_names=data.feature_names,feature_contract=data.feature_contract)
