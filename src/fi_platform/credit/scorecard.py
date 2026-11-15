"""Train-only smoothed WoE bins, logistic PD and an exact additive points score."""
from dataclasses import dataclass, asdict
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, f1_score
from .data import FEATURES, feature_frame


@dataclass(frozen=True)
class ScorePolicy:
    bins: int = 6
    smoothing: float = .5
    candidates: tuple = (.1, 1., 10.)
    base_score: float = 600.
    base_good_bad_odds: float = 50.
    points_to_double_odds: float = 20.

    def __post_init__(self):
        if type(self.bins) is not int or not 2 <= self.bins <= 20:
            raise ValueError('Between 2 and 20 bins required')
        numbers = [self.smoothing,self.base_good_bad_odds,self.points_to_double_odds,*self.candidates]
        if not self.candidates or any(isinstance(x,bool) or not np.isfinite(x) or x <= 0 for x in numbers) or not np.isfinite(self.base_score):
            raise ValueError('Finite positive scorecard settings required')


def bin_indices(values, cuts):
    values = np.asarray(values, dtype=float)
    return np.where(np.isnan(values), len(cuts)+1, np.searchsorted(cuts,values,side='right'))


def fit_bins(frame: pd.DataFrame, labels, policy: ScorePolicy) -> dict:
    features = feature_frame(frame)
    y = np.asarray(labels)
    if y.shape != (len(features),) or set(np.unique(y)) != {0,1}:
        raise ValueError('Both binary classes required for WoE')
    model = {}
    for name in FEATURES:
        values = features[name].to_numpy()
        observed = values[~np.isnan(values)]
        if not len(observed):
            raise ValueError('Entirely missing training feature')
        cuts = np.unique(np.quantile(observed,np.linspace(0,1,policy.bins+1)[1:-1])).tolist()
        indices = bin_indices(values,cuts); size = len(cuts)+2
        bad = np.bincount(indices[y==1],minlength=size)
        good = np.bincount(indices[y==0],minlength=size)
        bad_share = (bad+policy.smoothing)/(bad.sum()+size*policy.smoothing)
        good_share = (good+policy.smoothing)/(good.sum()+size*policy.smoothing)
        woe = np.log(bad_share/good_share)
        model[name] = {'cuts':cuts,'woe':woe.tolist(),'defaults':bad.tolist(),'nondefaults':good.tolist(),
                       'iv':float(np.sum((bad_share-good_share)*woe)), 'missing_bin':size-1}
    return model


def transform(frame: pd.DataFrame, bins: dict) -> np.ndarray:
    features = feature_frame(frame)
    return np.column_stack([np.asarray(bins[name]['woe'])[bin_indices(features[name],bins[name]['cuts'])] for name in FEATURES])


def calibrate(logits, labels) -> dict:
    z = np.asarray(logits,dtype=float); y = np.asarray(labels,dtype=float)
    if z.shape != y.shape or z.ndim != 1 or not np.isfinite(z).all() or set(np.unique(y)) != {0,1}:
        raise ValueError('Finite logits and both outcome classes required')
    def objective(parameters):
        eta = parameters[0]+parameters[1]*z
        residual = expit(eta)-y
        return float(np.mean(np.logaddexp(0,eta)-y*eta)), np.array([residual.mean(),np.mean(residual*z)])
    fit = minimize(objective,[0.,1.],jac=True,method='L-BFGS-B',bounds=[(-10.,10.),(.05,5.)],options={'ftol':1e-13,'gtol':1e-9,'maxiter':2000})
    if not fit.success:
        raise ValueError('Calibration optimizer did not converge')
    a,b = map(float,fit.x)
    return {'intercept':a,'slope':b,'method':'bounded monotone sigmoid on held-out validation logits',
            'at_boundary':abs(a)>=9.999 or b<=.05001 or b>=4.999}


def score(frame: pd.DataFrame, card: dict) -> pd.DataFrame:
    x = transform(frame,card['bins'])
    coef = np.asarray(card['coefficients'])
    raw = card['intercept']+x@coef
    a,b = card['calibration']['intercept'],card['calibration']['slope']
    eta = a+b*raw
    settings = card['policy']; factor = settings['points_to_double_odds']/np.log(2.)
    offset = settings['base_score']-factor*np.log(settings['base_good_bad_odds'])-factor*(a+b*card['intercept'])
    points = -factor*b*x*coef
    result = pd.DataFrame({'raw_pd':expit(raw),'pd':expit(eta),'score':offset+points.sum(axis=1),
                           'score_intercept':offset},index=frame.index)
    for i,name in enumerate(FEATURES):
        result['points_'+name] = points[:,i]
    result['risk_band'] = pd.cut(result['pd'],[-np.inf,.03,.10,.20,np.inf],labels=['low','moderate','high','very_high'],right=False).astype(str)
    if 'classification_threshold' in card:
        result['predicted_default'] = (result['pd'] >= card['classification_threshold']).astype(int)
    return result


def fit_scorecard(train: pd.DataFrame, validation: pd.DataFrame, policy: ScorePolicy) -> tuple[dict,list]:
    bins = fit_bins(train,train.default_12m,policy)
    xtrain, xvalid = transform(train,bins), transform(validation,bins)
    candidates=[]; models=[]
    for c in policy.candidates:
        model = LogisticRegression(C=c,solver='lbfgs',max_iter=2000,tol=1e-9)
        model.fit(xtrain,train.default_12m)
        if model.n_iter_[0] >= model.max_iter:
            raise ValueError('PD estimator did not converge')
        models.append(model)
        candidates.append({'C':float(c),'validation_log_loss':float(log_loss(validation.default_12m,model.predict_proba(xvalid)[:,1]))})
    selected = int(np.argmin([r['validation_log_loss'] for r in candidates])); model=models[selected]
    for i,row in enumerate(candidates): row['selected'] = i == selected
    card = {'version':'m10-scorecard-v1','features':list(FEATURES),'bins':bins,'policy':asdict(policy),
            'intercept':float(model.intercept_[0]),'coefficients':model.coef_[0].tolist(),'selected_C':candidates[selected]['C'],
            'calibration':calibrate(model.decision_function(xvalid),validation.default_12m),
            'training_end':str(train.origin_date.max()),'training_outcomes_through':str(train.outcome_date.max()),
            'calibration_end':str(validation.origin_date.max()),'calibration_outcomes_through':str(validation.outcome_date.max()),
            'class_weight':None,'live_lending_approved':False}
    predicted = score(validation,card)
    errors = np.abs(predicted.raw_pd.to_numpy()-model.predict_proba(xvalid)[:,1])
    card['manual_prediction_max_error'] = float(errors.max())
    # A fixed, declared research grid; optimize only on validation, never test.
    grid=np.arange(.01,.501,.01)
    f1=[f1_score(validation.default_12m,predicted['pd']>=t,zero_division=0) for t in grid]
    best=int(np.argmax(f1))
    card['classification_threshold']=float(grid[best]);card['validation_threshold_f1']=float(f1[best])
    return card,candidates


def points_table(card: dict) -> list[dict]:
    """Readable feature-bin contributions; one applicable row per feature."""
    factor=card['policy']['points_to_double_odds']/np.log(2.)
    slope=card['calibration']['slope'];rows=[]
    for name,coefficient in zip(FEATURES,card['coefficients']):
        model=card['bins'][name];cuts=model['cuts']
        for index,woe in enumerate(model['woe']):
            missing=index==model['missing_bin']
            lower=None if missing or index==0 else cuts[index-1]
            upper=None if missing or index==len(cuts) else cuts[index]
            rows.append({'feature':name,'bin':index,'is_missing_bin':missing,'lower_inclusive':lower,
                         'upper_exclusive':upper,'woe_bad_over_good':woe,'coefficient':coefficient,
                         'points':-factor*slope*coefficient*woe,'training_defaults':model['defaults'][index],
                         'training_nondefaults':model['nondefaults'][index]})
    return rows
