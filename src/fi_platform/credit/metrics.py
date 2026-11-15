"""Discrimination, tied-score KS, reliability and pooled loss components."""
import numpy as np
from scipy.stats import rankdata, norm
from sklearn.metrics import (roc_auc_score, average_precision_score, log_loss,
    brier_score_loss, confusion_matrix, precision_score, recall_score, f1_score)


def checked(y,p):
    y=np.asarray(y);p=np.asarray(p,dtype=float)
    if y.ndim!=1 or not len(y) or p.shape!=y.shape or not np.isin(y,[0,1]).all() or not np.isfinite(p).all() or ((p<0)|(p>1)).any():
        raise ValueError('Nonempty binary labels and matching finite probabilities required')
    return y.astype(int),p


def rank_auc(y,p):
    y,p=checked(y,p);bad=int(y.sum());good=len(y)-bad
    if not bad or not good:return None
    return float((rankdata(p,method='average')[y==1].sum()-bad*(bad+1)/2)/(bad*good))


def ks_statistic(y,p):
    y,p=checked(y,p);bad=int(y.sum());good=len(y)-bad
    if not bad or not good:return None
    order=np.argsort(p,kind='stable');values=p[order];labels=y[order]
    ends=np.r_[np.flatnonzero(np.diff(values)),len(values)-1]
    return float(np.max(np.abs(np.cumsum(labels)[ends]/bad-np.cumsum(1-labels)[ends]/good)))


def wilson(defaults:int,total:int,confidence:float=.95):
    if type(defaults) is not int or type(total) is not int or total<=0 or not 0<=defaults<=total or not 0<confidence<1:
        raise ValueError('Valid binomial counts and confidence required')
    p=defaults/total;z=norm.ppf((1+confidence)/2);denom=1+z*z/total
    center=(p+z*z/(2*total))/denom
    width=z*np.sqrt(p*(1-p)/total+z*z/(4*total**2))/denom
    return (0. if defaults==0 else float(max(0,center-width)),
            1. if defaults==total else float(min(1,center+width)))


def reliability(y,p,bins:int=10):
    y,p=checked(y,p)
    if type(bins) is not int or bins<2:raise ValueError('At least two calibration bins required')
    indices=np.minimum((p*bins).astype(int),bins-1);rows=[]
    for b in range(bins):
        keep=indices==b;n=int(keep.sum())
        if n:
            defaults=int(y[keep].sum());lo,hi=wilson(defaults,n)
            rows.append({'bin':b,'lower':b/bins,'upper':(b+1)/bins,'observations':n,'defaults':defaults,
                         'mean_pd':float(p[keep].mean()),'observed_rate':defaults/n,'wilson_lower':lo,'wilson_upper':hi})
    return rows


def evaluate(y,p,threshold:float):
    y,p=checked(y,p)
    if not np.isfinite(threshold) or not 0<=threshold<=1:raise ValueError('Invalid classification threshold')
    prediction=p>=threshold;tn,fp,fn,tp=map(int,confusion_matrix(y,prediction,labels=[0,1]).ravel())
    both=len(np.unique(y))==2;auc=float(roc_auc_score(y,p)) if both else None
    rows=reliability(y,p)
    return {'observations':len(y),'defaults':int(y.sum()),'default_rate':float(y.mean()),'mean_pd':float(p.mean()),
            'roc_auc':auc,'gini':None if auc is None else 2*auc-1,'ks':ks_statistic(y,p),
            'average_precision':float(average_precision_score(y,p)) if both else None,
            'log_loss':float(log_loss(y,p,labels=[0,1])),'brier':float(brier_score_loss(y,p)),
            'ece':float(sum(r['observations']*abs(r['mean_pd']-r['observed_rate']) for r in rows)/len(y)),
            'precision':float(precision_score(y,prediction,zero_division=0)),
            'recall':float(recall_score(y,prediction,zero_division=0)),
            'f1':float(f1_score(y,prediction,zero_division=0)), 'accuracy':float(np.mean(y==prediction)),
            'false_positive_rate':fp/(fp+tn) if fp+tn else None,'false_negative_rate':fn/(fn+tp) if fn+tp else None,
            'true_negative':tn,'false_positive':fp,'false_negative':fn,'true_positive':tp,
            'ranking_status':'evaluated' if both else 'insufficient_classes'}


def loss_components(pd,lgd,drawn,undrawn,ccf):
    pd,lgd,drawn,undrawn,ccf=np.broadcast_arrays(*[np.asarray(x,dtype=float) for x in (pd,lgd,drawn,undrawn,ccf)])
    if not all(np.isfinite(x).all() for x in (pd,lgd,drawn,undrawn,ccf)):
        raise ValueError('Finite credit components required')
    if any(((x<0)|(x>1)).any() for x in (pd,lgd,ccf)) or (drawn<0).any() or (undrawn<0).any():
        raise ValueError('Probabilities/LGD/CCF must be in [0,1]; exposures nonnegative')
    ead=drawn+ccf*undrawn
    return ead,pd*lgd*ead


def fit_loss_components(train):
    defaults=train.loc[train.default_12m==1]
    if defaults.empty or defaults.observed_ead.sum()<=0 or defaults.undrawn_commitment.sum()<=0:
        raise ValueError('Defaults with observed exposure and undrawn commitments required')
    return {'lgd':float(defaults.realized_loss.sum()/defaults.observed_ead.sum()),
            'ccf':float((defaults.observed_ead-defaults.drawn_balance).sum()/defaults.undrawn_commitment.sum()),
            'training_defaults':len(defaults),'method':'pooled default-exposure-weighted LGD and undrawn-weighted CCF; training outcomes only'}
