"""Validator-side formulas; no imports from the development model package.

Independent code paths are technical challenges, not organizational independence.
"""
import numpy as np
from scipy.special import expit


def finite(values,ndim):
    a=np.asarray(values,dtype=float)
    if a.ndim!=ndim or not a.size or not np.isfinite(a).all():raise ValueError('Finite nonempty input required')
    return a


def design(x,center=None,scale=None):
    x=finite(x,2)
    center=x.mean(axis=0) if center is None else finite(center,1)
    scale=x.std(axis=0) if scale is None else finite(scale,1)
    if center.shape!=(x.shape[1],) or scale.shape!=center.shape or np.any(scale<=1e-12):raise ValueError('Invalid scaler')
    return np.column_stack((np.ones(len(x)),(x-center)/scale)),center,scale


def qr_fit(x,y):
    a,center,scale=design(x);y=finite(y,1)
    if y.shape!=(len(a),) or len(a)<=a.shape[1] or np.linalg.matrix_rank(a)<a.shape[1]:raise ValueError('Invalid/rank-deficient OLS design')
    q,r=np.linalg.qr(a,mode='reduced');beta=np.linalg.solve(r,q.T@y)
    return {'beta':beta,'center':center,'scale':scale,'iterations':1}


def newton_logit(x,y,max_iter=100,tolerance=1e-8):
    a,center,scale=design(x);y=finite(y,1)
    if y.shape!=(len(a),) or not np.isin(y,[0,1]).all() or len(np.unique(y))!=2 or np.linalg.matrix_rank(a)<a.shape[1]:raise ValueError('Invalid binary design')
    beta=np.zeros(a.shape[1]);objective=lambda b:float(np.sum(np.logaddexp(0,a@b)-y*(a@b)))
    for iteration in range(max_iter):
        p=expit(a@beta);gradient=a.T@(p-y)
        if np.max(np.abs(gradient))<tolerance:
            return {'beta':beta,'center':center,'scale':scale,'iterations':iteration,'score_max':float(np.max(np.abs(gradient)))}
        weights=p*(1-p);hessian=(a.T*weights)@a
        if np.linalg.cond(hessian)>1e12:raise ValueError('Logistic separation or ill conditioning')
        step=np.linalg.solve(hessian,gradient);factor=1.;old=objective(beta)
        while factor>1e-10:
            candidate=beta-factor*step
            if objective(candidate)<=old-1e-4*factor*float(gradient@step):break
            factor*=.5
        if factor<=1e-10:raise ValueError('Logistic line search failed')
        beta=candidate
    raise ValueError('Logistic reference failed to converge')


def reference_predict(fit,x,kind='mean',floor=.01):
    a,_,_=design(x,fit['center'],fit['scale']);p=a@fit['beta']
    if kind=='direction':return expit(p)
    if kind=='variance':return np.maximum(p,floor)
    if kind!='mean':raise ValueError('Unknown target')
    return p


def tree_predict(dump,x):
    """Evaluate exported numerical LightGBM regression trees without LightGBM.

    Deliberately reject categorical trees, missing inputs and other objectives.
    Leaf values already contain shrinkage/base score in this export format.
    """
    x=finite(x,2)
    contract=dump.get('fi_feature_contract','raw-v1')
    if contract not in ('raw-v1','bp-8dp-v2'):raise ValueError('Unknown feature contract')
    if contract=='bp-8dp-v2':x=np.round(x,8)
    if dump.get('objective') not in ('regression','regression_l2') or dump.get('num_tree_per_iteration')!=1:
        raise ValueError('Only scalar regression tree dumps supported')
    if x.shape[1]!=dump['max_feature_idx']+1 or not dump.get('tree_info'):raise ValueError('Tree dimensions mismatch')
    result=np.zeros(len(x))
    for info in dump['tree_info']:
        for i,row in enumerate(x):
            node=info['tree_structure']
            while 'leaf_value' not in node:
                if node.get('decision_type')!='<=':raise ValueError('Unsupported tree split')
                node=node['left_child'] if row[node['split_feature']]<=float(node['threshold']) else node['right_child']
            result[i]+=float(node['leaf_value'])
    if not np.isfinite(result).all():raise ValueError('Nonfinite tree result')
    return result


def loss_values(kind,y,p):
    y,p=finite(y,1),finite(p,1)
    if y.shape!=p.shape:raise ValueError('Unaligned outcomes/predictions')
    if kind=='mean':return (y-p)**2
    if kind=='direction':
        if np.any((p<0)|(p>1)):raise ValueError('Invalid probability')
        p=np.clip(p,np.finfo(float).eps,1-np.finfo(float).eps);up=(y>0).astype(float)
        return -up*np.log(p)-(1-up)*np.log1p(-p)
    if kind=='variance':
        if np.any(p<=0):raise ValueError('Positive variance required')
        return np.log(p)+y*y/p
    raise ValueError('Unknown target')


def xgboost_predict(dump,x):
    """Independent scalar regression traversal of XGBoost's JSON arrays.

    XGBoost compares float32 features with strict less-than numeric thresholds.
    Categorical/vector outputs and missing features are explicitly unsupported.
    """
    import json
    x=finite(x,2)
    contract=dump.get('fi_feature_contract','raw-v1')
    if contract not in ('raw-v1','bp-8dp-v2'):raise ValueError('Unknown feature contract')
    if contract=='bp-8dp-v2':x=np.around(x,8)
    x=x.astype(np.float32)
    learner=dump['learner']
    if learner['objective']['name']!='reg:squarederror':raise ValueError('Only scalar square-error regression supported')
    params=learner['learner_model_param']
    if int(params['num_feature'])!=x.shape[1] or int(params.get('num_target','1'))!=1:
        raise ValueError('XGBoost feature/target dimensions mismatch')
    base=json.loads(params['base_score'])
    if isinstance(base,list):
        if len(base)!=1:raise ValueError('Scalar base score required')
        base=base[0]
    # Native prediction accumulates in float32; mirror that arithmetic explicitly.
    result=np.full(len(x),float(base),dtype=np.float32)
    model=learner['gradient_booster']['model']
    for tree in model['trees']:
        if any(tree['split_type']):raise ValueError('Categorical tree not supported')
        for i,row in enumerate(x):
            node=0
            while tree['left_children'][node]!=-1:
                feature=tree['split_indices'][node];threshold=np.float32(tree['split_conditions'][node])
                node=tree['left_children'][node] if row[feature]<threshold else tree['right_children'][node]
            result[i]+=np.float32(tree['split_conditions'][node])
    return result.astype(float)


def metric(kind,y,p):
    value=float(np.mean(loss_values(kind,y,p)))
    return float(np.sqrt(value)) if kind=='mean' else value


def feature_reference(panel,indices,feature_contract='raw-v1'):
    """Rebuild six causal features directly from dated source vectors."""
    keys=list(panel.keys);j=keys.index(10.);k=keys.index(2.);rows=[];targets=[]
    for end in indices:
        if end<21 or not np.isfinite(panel.levels[end-21:end+1]).all():raise ValueError('Invalid feature window')
        history=panel.levels[:end,j]*10000
        delta=history[1:]-history[:-1]
        rows.append([delta[-1],delta[-2],delta[-5],history[-1],
                     (panel.levels[end-1,j]-panel.levels[end-1,k])*10000,
                     float(np.sqrt(np.sum((delta[-20:]-delta[-20:].mean())**2)/19))])
        targets.append((panel.levels[end,j]-panel.levels[end-1,j])*10000)
    if feature_contract not in ('raw-v1','bp-8dp-v2'):
        raise ValueError('Unknown feature contract')
    # Separate implementation of the documented decimal precision contract.
    # Do not import the development feature builder here.
    features=np.asarray(rows)
    if feature_contract=='bp-8dp-v2':
        from decimal import Decimal, ROUND_HALF_EVEN
        features=np.array([[float(Decimal(str(v)).quantize(Decimal('0.00000001'),rounding=ROUND_HALF_EVEN))
                            for v in row] for row in features])
    return features,np.asarray(targets)


def chronology(rows):
    from datetime import date
    seen=set()
    for row in rows:
        key=(row['stage'],row['category'],row['model'],row['target_date'])
        if key in seen:raise ValueError('Duplicate forecast row')
        seen.add(key)
        fit,origin,target=[date.fromisoformat(row[k]) for k in ('parameter_training_end','forecast_origin','target_date')]
        if not fit<=origin<target:raise ValueError('Future-information chronology breach')
    return {'rows':len(rows),'duplicates':0,'future_information_breaches':0}
