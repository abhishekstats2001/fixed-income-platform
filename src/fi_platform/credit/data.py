"""Labelled synthetic one-year borrower cohorts and outcome-availability gates."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.special import expit

FEATURES = ('debt_to_income', 'utilization', 'annual_income', 'delinquencies', 'credit_age_years')
RATINGS = ('A', 'BBB', 'BB', 'B', 'CCC', 'D')
BOUNDS = {'debt_to_income': (0, 2), 'utilization': (0, 1), 'annual_income': (1, 1e7),
          'delinquencies': (0, 100), 'credit_age_years': (0, 100)}


def synthetic_cohorts(seed: int = 10026, per_month: int = 160) -> pd.DataFrame:
    """Independent synthetic borrowers; no real people, loan records or agency ratings."""
    if type(seed) is not int or seed < 0 or type(per_month) is not int or per_month < 1:
        raise ValueError('Nonnegative seed and positive integer cohort size required')
    rng = np.random.default_rng(seed)
    rows = []
    for month in pd.date_range('2016-01-31', '2024-12-31', freq='ME'):
        income = np.clip(rng.lognormal(np.log(55000), .55, per_month), 8000, 500000)
        utilization = rng.beta(2.2, 2.4, per_month)
        dti = np.clip(rng.beta(2, 4, per_month)*1.2, 0, 1.2)
        delinquency = rng.poisson(.45, per_month)
        age = rng.uniform(.5, 25, per_month)
        macro = .12 if month.year == 2021 else .35 if month.year >= 2023 else 0.
        logit = (-3.35 + 2.2*(dti-.35) + 2.8*(utilization-.45) + .55*delinquency
                 - .35*np.log(income/55000) - .045*(age-8) + macro)
        true_pd = expit(logit)
        default = rng.binomial(1, true_pd)
        limit = income*rng.uniform(.2, .8, per_month)
        drawn = limit*utilization
        undrawn = limit-drawn
        realized_ccf = rng.beta(2.5, 3.5, per_month)
        realized_lgd = rng.beta(4, 4, per_month)
        actual_ead = (drawn+realized_ccf*undrawn)*default
        recovery = actual_ead*(1-realized_lgd)
        loss = actual_ead-recovery
        initial = np.searchsorted([.015,.035,.08,.16], true_pd, side='right')
        shift = rng.choice([-2,-1,0,1,2], per_month, p=[.025,.15,.65,.15,.025])
        end = np.where(default == 1, 5, np.clip(initial+shift, 0, 4))
        for i in range(per_month):
            row = dict(borrower_id=f'SYN-{month:%Y%m}-{i:04d}', source_kind='synthetic', currency='USD',
                       origin_date=str(month.date()), feature_date=str(month.date()),
                       outcome_date=str((month+pd.DateOffset(years=1)).date()),
                       debt_to_income=dti[i], utilization=utilization[i], annual_income=income[i],
                       delinquencies=int(delinquency[i]), credit_age_years=age[i],
                       drawn_balance=drawn[i], undrawn_commitment=undrawn[i], default_12m=int(default[i]),
                       observed_ead=actual_ead[i], recovery=recovery[i], realized_loss=loss[i],
                       rating_start=RATINGS[initial[i]], rating_end=RATINGS[end[i]],
                       generator_pd_diagnostic_only=true_pd[i])
            # Explicit missing feature bins; missingness is independent of outcomes.
            for feature in FEATURES:
                if rng.random() < .015:
                    row[feature] = np.nan
            rows.append(row)
    return pd.DataFrame(rows)


def feature_frame(frame: pd.DataFrame) -> pd.DataFrame:
    if not set(FEATURES).issubset(frame.columns):
        raise ValueError('All five origination features are required')
    result = frame.loc[:, FEATURES].apply(pd.to_numeric, errors='raise')
    for feature, (lower, upper) in BOUNDS.items():
        values = result[feature].dropna()
        if not np.isfinite(values).all() or not values.between(lower, upper).all():
            raise ValueError(f'Invalid origination feature: {feature}')
    return result


def validate_cohorts(frame: pd.DataFrame) -> None:
    feature_frame(frame)
    required = {'borrower_id','source_kind','currency','origin_date','feature_date','outcome_date',
                'drawn_balance','undrawn_commitment','default_12m','observed_ead','recovery',
                'realized_loss','rating_start','rating_end'}
    if not required.issubset(frame.columns) or frame.empty:
        raise ValueError('Missing credit cohort columns or empty data')
    if frame.borrower_id.isna().any() or frame.borrower_id.duplicated().any():
        raise ValueError('Unique non-null borrower identities required')
    if not frame.source_kind.eq('synthetic').all() or not frame.currency.eq('USD').all():
        raise ValueError('This study requires explicitly synthetic USD cohorts')
    dates = {name: pd.to_datetime(frame[name], errors='raise') for name in ('origin_date','feature_date','outcome_date')}
    if any(v.isna().any() for v in dates.values()):
        raise ValueError('Non-null cohort dates required')
    if any(not dates[name].dt.strftime('%Y-%m-%d').eq(frame[name]).all() for name in dates):
        raise ValueError('Canonical ISO date strings required')
    if (dates['feature_date'] > dates['origin_date']).any():
        raise ValueError('Future feature leakage')
    expected = dates['origin_date'].map(lambda d: d+pd.DateOffset(years=1))
    if not dates['outcome_date'].eq(expected).all():
        raise ValueError('Exactly twelve-month outcomes required')
    if not frame.default_12m.isin([0,1]).all():
        raise ValueError('Binary default labels required')
    for column in ('drawn_balance','undrawn_commitment','observed_ead','recovery','realized_loss'):
        x = frame[column].to_numpy(dtype=float)
        if not np.isfinite(x).all() or (x < 0).any():
            raise ValueError('Finite nonnegative exposures and losses required')
    if (frame.drawn_balance+frame.undrawn_commitment <= 0).any():
        raise ValueError('Positive exposure facilities required')
    if not frame.rating_start.isin(RATINGS[:-1]).all() or not frame.rating_end.isin(RATINGS).all():
        raise ValueError('Unknown or already-defaulted origin rating')
    if not frame.rating_end.eq('D').eq(frame.default_12m.eq(1)).all():
        raise ValueError('Default and migration outcome disagree')
    defaults = frame.default_12m.eq(1)
    if (frame.loc[defaults,'observed_ead'] <= 0).any():
        raise ValueError('Positive observed EAD required for defaulted borrowers')
    if not np.allclose(frame.realized_loss, frame.observed_ead-frame.recovery, atol=1e-7, rtol=1e-10):
        raise ValueError('Loss/recovery reconciliation failed')
    if (frame.recovery > frame.observed_ead).any() or (frame.loc[~defaults,'observed_ead'] != 0).any():
        raise ValueError('Invalid default-only recovery/EAD data')
    d = frame.loc[defaults]
    if ((d.observed_ead < d.drawn_balance-1e-7) | (d.observed_ead > d.drawn_balance+d.undrawn_commitment+1e-7)).any():
        raise ValueError('Observed default exposure outside facility bounds')


def split_cohorts(frame: pd.DataFrame, policy: dict) -> dict[str, pd.DataFrame]:
    validate_cohorts(frame)
    result = {}
    origin = pd.to_datetime(frame.origin_date)
    for name in ('train','validation','test'):
        start, end = map(pd.Timestamp, policy[name])
        if start > end:
            raise ValueError('Invalid split date range')
        result[name] = frame.loc[origin.between(start,end)].copy()
        if result[name].empty:
            raise ValueError(f'Empty {name} split')
    train, valid, test = (result[k] for k in ('train','validation','test'))
    if not (train.origin_date.max() < valid.origin_date.min() and valid.origin_date.max() < test.origin_date.min()):
        raise ValueError('Split overlap or chronology violation')
    fit, freeze, evaluation = map(pd.Timestamp, (policy['fit_date'],policy['freeze_date'],policy['evaluation_date']))
    if not (pd.to_datetime(train.outcome_date).max() <= fit < pd.to_datetime(valid.origin_date).min()
            and pd.to_datetime(valid.outcome_date).max() <= freeze < pd.to_datetime(test.origin_date).min()
            and pd.to_datetime(test.outcome_date).max() <= evaluation):
        raise ValueError('Immature labels or future-outcome leakage')
    if any(part.default_12m.nunique() != 2 for part in (train,valid)):
        raise ValueError('Both outcome classes required for training and calibration')
    return result


def load_data(spec: dict, base: Path) -> pd.DataFrame:
    raw = (base/spec['csv']).read_bytes()
    if hashlib.sha256(raw).hexdigest() != spec['sha256']:
        raise ValueError('Credit dataset checksum mismatch')
    frame = pd.read_csv(base/spec['csv'])
    validate_cohorts(frame)
    return frame
