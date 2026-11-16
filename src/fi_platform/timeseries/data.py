"""Causal targets/features on the audited observation calendar; no gap filling."""
from dataclasses import dataclass
from datetime import date
import numpy as np
from fi_platform.market_risk.metrics import integer

FEATURE_NAMES=('last_change_bp','change_lag2_bp','change_lag5_bp','level_10y_bp','slope_10y_2y_bp','past_20_std_bp')
FEATURE_CONTRACTS = ('raw-v1', 'bp-8dp-v2')


def canonical_features(values, contract='bp-8dp-v2'):
    """Versioned basis-point feature precision, applied before fit AND inference.

    Eight decimals in bp is far below the public quote resolution. This removes
    measured arithmetic noise, not genuine changes or all possible split edges.
    Historical raw-v1 studies remain reproducible and explicitly restricted.
    """
    if contract not in FEATURE_CONTRACTS:
        raise ValueError('Unknown feature contract')
    values = np.asarray(values, dtype=float)
    if values.ndim != 2 or not np.isfinite(values).all():
        raise ValueError('Finite feature matrix required')
    return np.around(values, 8) if contract == 'bp-8dp-v2' else values.copy()


@dataclass(frozen=True)
class ForecastData:
    dates: tuple
    origin_dates: tuple
    features: np.ndarray
    changes: np.ndarray
    levels: np.ndarray
    source_indices: np.ndarray
    feature_names: tuple = FEATURE_NAMES
    feature_contract: str = 'raw-v1'

    def subset(self,mask):
        mask=np.asarray(mask)
        if mask.shape!=(len(self.dates),) or mask.dtype!=np.bool_:raise ValueError('Invalid date mask')
        return ForecastData(tuple(d for d,k in zip(self.dates,mask) if k),tuple(d for d,k in zip(self.origin_dates,mask) if k),
            self.features[mask],self.changes[mask],self.levels[mask],self.source_indices[mask],self.feature_names,self.feature_contract)


def make_features(panel,start,end,feature_contract='raw-v1'):
    if not start<=end:raise ValueError('Study dates must be ordered')
    keys=list(panel.keys)
    if 10. not in keys or 2. not in keys:raise ValueError('Study requires 10Y and 2Y observations')
    j,k=keys.index(10.),keys.index(2.);changes=np.diff(panel.levels[:,j])*10000
    dates=[];origins=[];x=[];y=[];levels=[];indices=[];missing=[]
    for i,d in enumerate(panel.dates):
        if not start<=d<=end:continue
        # Target is observed at i; every input uses information available at i-1.
        if i<21 or not np.isfinite(panel.levels[i-21:i+1]).all():
            missing.append(str(d));continue
        past=changes[i-21:i-1]
        x.append([changes[i-2],changes[i-3],changes[i-6],panel.levels[i-1,j]*10000,
            (panel.levels[i-1,j]-panel.levels[i-1,k])*10000,np.std(past,ddof=1)])
        y.append(changes[i-1]);levels.append(panel.levels[i,j]*10000)
        dates.append(d);origins.append(panel.dates[i-1]);indices.append(i)
    if missing:raise ValueError(f'Study crosses insufficient/missing feature or target history: {missing[:5]}; no filling or gap compression')
    if len(dates)<40:raise ValueError('Study requires at least 40 target observations')
    return ForecastData(tuple(dates),tuple(origins),canonical_features(x,feature_contract),np.asarray(y),np.asarray(levels),np.asarray(indices),feature_contract=feature_contract)


def split_masks(data,train_end,validation_end,test_end):
    if not data.dates[0]<train_end<validation_end<test_end:raise ValueError('Require ordered nonoverlapping train/validation/test dates')
    if test_end>data.dates[-1]:raise ValueError('Test end exceeds available observations')
    dates=np.array(data.dates,dtype=object)
    masks={'train':dates<=train_end,'validation':(dates>train_end)&(dates<=validation_end),
        'test':(dates>validation_end)&(dates<=test_end)}
    if masks['train'].sum()<100 or any(masks[s].sum()<20 for s in ('validation','test')):
        raise ValueError('Need >=100 train and >=20 validation/test targets')
    return masks


def rolling_std(values,window):
    integer(window,'Rolling window',2);x=np.asarray(values,dtype=float)
    if x.ndim!=1 or not np.isfinite(x).all():raise ValueError('Finite univariate values required')
    result=np.full(len(x),np.nan)
    for i in range(window-1,len(x)):result[i]=np.std(x[i-window+1:i+1],ddof=1)
    return result
