"""Small predeclared model catalogue, explicit targets and common scoring."""
import warnings
import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor, XGBClassifier, DMatrix
from lightgbm import LGBMRegressor, LGBMClassifier
from fi_platform.timeseries.evaluation import mean_scores, classification_scores, variance_scores
from fi_platform.timeseries.data import canonical_features

SEED = 20261116
VARIANCE_FLOOR = 0.01  # bp squared, declared before evaluating models
SPECS = {'linear': {}, 'tree_d3': {'depth': 3}, 'tree_d5': {'depth': 5},
         'forest_d4': {'depth': 4}, 'forest_d8': {'depth': 8},
         'xgboost_d2': {'depth': 2}, 'xgboost_d3': {'depth': 3},
         'lightgbm_l7': {'leaves': 7}, 'lightgbm_l15': {'leaves': 15}}


def estimator(name, category, seed=SEED):
    if name not in SPECS or category not in ('mean', 'direction', 'variance'):
        raise ValueError('Unknown model/target')
    classification = category == 'direction'; spec = SPECS[name]
    if name == 'linear':
        model = LogisticRegression(C=np.inf, max_iter=2000, tol=1e-9) if classification else LinearRegression()
        return make_pipeline(StandardScaler(), model)
    if name.startswith('tree'):
        cls = DecisionTreeClassifier if classification else DecisionTreeRegressor
        return cls(max_depth=spec['depth'], min_samples_leaf=40, random_state=seed)
    if name.startswith('forest'):
        cls = RandomForestClassifier if classification else RandomForestRegressor
        return cls(n_estimators=120, max_depth=spec['depth'], min_samples_leaf=30,
                   max_features=1.0, random_state=seed, n_jobs=1)
    if name.startswith('xgboost'):
        cls = XGBClassifier if classification else XGBRegressor
        return cls(n_estimators=100, max_depth=spec['depth'], learning_rate=.04,
                   min_child_weight=30, reg_lambda=5, subsample=1, colsample_bytree=1,
                   tree_method='hist', n_jobs=1, random_state=seed,
                   objective='binary:logistic' if classification else 'reg:squarederror')
    cls = LGBMClassifier if classification else LGBMRegressor
    return cls(n_estimators=100, num_leaves=spec['leaves'], learning_rate=.04,
               min_child_samples=40, reg_lambda=5, random_state=seed, n_jobs=1,
               deterministic=True, force_col_wise=True, verbosity=-1)


def fit_model(name, category, x, changes, seed=SEED, feature_contract='raw-v1'):
    x = np.asarray(x, dtype=float); y = np.asarray(changes, dtype=float)
    if x.ndim != 2 or len(x) < 100 or y.shape != (len(x),) or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('Need finite aligned training data and >=100 observations')
    target = (y > 0).astype(int) if category == 'direction' else y*y if category == 'variance' else y
    if category == 'direction' and len(np.unique(target)) != 2:
        raise ValueError('Direction training needs both classes')
    model = estimator(name, category, seed)
    x = canonical_features(x, feature_contract)
    model.fi_feature_contract_ = feature_contract
    with warnings.catch_warnings():
        warnings.simplefilter('error', ConvergenceWarning)
        model.fit(x, target)
    return model


def predict(model, category, x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or not np.isfinite(x).all(): raise ValueError('Finite prediction matrix required')
    x = canonical_features(x, getattr(model,'fi_feature_contract_','raw-v1'))
    # Native LightGBM prediction avoids sklearn feature-name warnings on arrays.
    if isinstance(model, (LGBMClassifier, LGBMRegressor)):
        values = np.asarray(model.booster_.predict(x))
    else:
        values = model.predict_proba(x)[:, 1] if category == 'direction' else model.predict(x)
    if not np.isfinite(values).all(): raise ValueError('Nonfinite prediction')
    return np.maximum(values, VARIANCE_FLOOR) if category == 'variance' else values


def binary_scores(actual, predicted):
    y = np.asarray(actual); p = np.asarray(predicted)
    if y.ndim != 1 or not len(y) or y.shape != p.shape or not np.isin(y, [0, 1]).all() or not np.isin(p, [0, 1]).all():
        raise ValueError('Aligned nonempty binary labels required')
    tp = int(np.sum((y == 1) & (p == 1))); tn = int(np.sum((y == 0) & (p == 0)))
    fp = int(np.sum((y == 0) & (p == 1))); fn = int(np.sum((y == 1) & (p == 0)))
    ratio = lambda a, b: float(a / b) if b else None
    return {'true_positive': tp, 'true_negative': tn, 'false_positive': fp, 'false_negative': fn,
            'precision': ratio(tp, tp+fp), 'recall': ratio(tp, tp+fn),
            'f1': ratio(2*tp, 2*tp+fp+fn), 'false_positive_rate': ratio(fp, fp+tn),
            'false_negative_rate': ratio(fn, fn+tp), 'accuracy': (tp+tn)/len(y)}


def scores(category, actual, prediction):
    if category == 'mean': return mean_scores(actual, prediction)
    if category == 'variance': return variance_scores(actual, prediction)
    if category != 'direction': raise ValueError('Unknown category')
    return {**classification_scores((actual > 0).astype(int), prediction),
            **binary_scores((actual > 0).astype(int), (prediction >= .5).astype(int))}


def tree_shap(model, x):
    """Native exact TreeSHAP for XGBoost raw regression outputs, bias last."""
    if not isinstance(model, XGBRegressor): raise ValueError('XGBoost regressor required')
    contribution = model.get_booster().predict(DMatrix(x), pred_contribs=True, approx_contribs=False)
    raw = model.get_booster().predict(DMatrix(x), output_margin=True)
    error = float(np.max(np.abs(contribution.sum(axis=1)-raw)))
    if error > 1e-4: raise ValueError('SHAP additivity check failed')
    return contribution, error
