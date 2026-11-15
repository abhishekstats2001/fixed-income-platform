"""Synthetic annual rating transitions; absorbing default is an explicit assumption."""
import numpy as np
from .data import RATINGS


def fit_migration(frame,alpha:float=.5):
    if not np.isfinite(alpha) or alpha<=0:raise ValueError('Positive transition smoothing required')
    if frame.empty or not frame.rating_start.isin(RATINGS[:-1]).all() or not frame.rating_end.isin(RATINGS).all():
        raise ValueError('Valid nondefault origin rating pairs required')
    counts=np.zeros((len(RATINGS),len(RATINGS)),dtype=int)
    for start,end in zip(frame.rating_start,frame.rating_end):counts[RATINGS.index(start),RATINGS.index(end)]+=1
    matrix=np.zeros_like(counts,dtype=float);empirical=[]
    for i in range(len(RATINGS)-1):
        n=int(counts[i].sum())
        matrix[i]=(counts[i]+alpha)/(n+alpha*len(RATINGS))
        empirical.append((counts[i]/n).tolist() if n else [None]*len(RATINGS))
    matrix[-1,-1]=1.;empirical.append([None]*len(RATINGS))
    return {'ratings':list(RATINGS),'counts':counts.tolist(),'empirical':empirical,'matrix':matrix.tolist(),
            'alpha':alpha,'unobserved_origin_ratings':[RATINGS[i] for i in range(len(RATINGS)-1) if counts[i].sum()==0],
            'default_row':'absorbing modelling assumption; no already-defaulted origin cohort is observed',
            'multi_year_assumption':'time-homogeneous Markov scenario, not a validated multi-year forecast'}


def project(matrix,years:int):
    x=np.asarray(matrix,dtype=float)
    if x.ndim!=2 or x.shape[0]!=x.shape[1] or not np.isfinite(x).all() or (x<0).any() or not np.allclose(x.sum(axis=1),1):
        raise ValueError('Row-stochastic transition matrix required')
    if type(years) is not int or years<1:raise ValueError('Positive integer horizon required')
    return np.linalg.matrix_power(x,years)


def backtest_migration(frame,model):
    matrix=np.asarray(model['matrix']);start=np.array([RATINGS.index(r) for r in frame.rating_start]);end=np.array([RATINGS.index(r) for r in frame.rating_end])
    predictions=matrix[start];truth=np.eye(len(RATINGS))[end]
    return {'observations':len(frame),'multiclass_log_loss':float(-np.log(predictions[np.arange(len(frame)),end]).mean()),
            'multiclass_brier':float(np.mean(np.sum((predictions-truth)**2,axis=1))),
            'mean_rating_implied_pd':float(predictions[:,-1].mean()),'observed_default_rate':float(np.mean(end==len(RATINGS)-1))}
