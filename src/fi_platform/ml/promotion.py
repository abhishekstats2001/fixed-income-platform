"""Predeclared validation-only baseline promotion; no test ranking input."""
import math

BASELINES={'mean':'zero_change','direction':'training_up_rate','variance':'rolling60'}
DEFAULT_POLICY={'minimum_relative_gain':.01,'minimum_win_fraction':2/3,
                'maximum_fold_deterioration':.10,'near_tie_tolerance':1e-6}


def complexity(name):
    if name in BASELINES.values():return 0
    if name in ('training_mean','last_change','constant_variance','rolling20','EWMA094'):return 1
    if name.startswith(('linear','logistic','AR','MA','GARCH')):return 2
    if name.startswith('tree'):return 3
    return 4


def promote(rows, fold_names, policy=None):
    policy=DEFAULT_POLICY if policy is None else policy
    if set(policy)!=set(DEFAULT_POLICY) or any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in policy.values()):
        raise ValueError('Finite nonnegative promotion policy required')
    if policy['minimum_win_fraction']>1:raise ValueError('Win fraction must not exceed one')
    if len(fold_names)<2 or len(set(fold_names))!=len(fold_names):raise ValueError('Multiple distinct validation folds required')
    if any(r['stage']!='validation' or r['fold'] not in fold_names for r in rows):
        raise ValueError('Only declared validation folds may select models')
    keys=[(r['category'],r['model'],r['fold']) for r in rows]
    if len(set(keys))!=len(keys):raise ValueError('Duplicate fold scores')
    if any(not math.isfinite(r['loss']) or type(r['observations']) is not int or r['observations']<=0 for r in rows):
        raise ValueError('Finite losses and positive observation counts required')
    result={}
    for category,baseline in BASELINES.items():
        subset=[r for r in rows if r['category']==category]
        base={r['fold']:r for r in subset if r['model']==baseline}
        if set(base)!=set(fold_names):raise ValueError('Baseline required in every validation fold')
        total=sum(r['observations'] for r in base.values())
        base_loss=sum(r['loss']*r['observations'] for r in base.values())/total
        candidates=[]
        for name in sorted({r['model'] for r in subset} - {baseline}):
            scores={r['fold']:r for r in subset if r['model']==name}
            complete=set(scores)==set(fold_names) and all(scores[f]['observations']==base[f]['observations'] for f in scores)
            row={'model':name,'complete_folds':complete,'eligible':False,'complexity':complexity(name)}
            if complete:
                loss=sum(r['loss']*r['observations'] for r in scores.values())/total
                gain=(base_loss-loss)/max(abs(base_loss),1e-12)
                wins=sum(scores[f]['loss']<base[f]['loss'] for f in fold_names)
                worst=max((scores[f]['loss']-base[f]['loss'])/max(abs(base[f]['loss']),1e-12) for f in fold_names)
                row.update(loss=loss,relative_gain=gain,winning_folds=wins,worst_relative_deterioration=worst,
                    eligible=gain>=policy['minimum_relative_gain'] and wins/len(fold_names)>=policy['minimum_win_fraction'] and worst<=policy['maximum_fold_deterioration'])
            candidates.append(row)
        eligible=[r for r in candidates if r['eligible']]
        if eligible:
            best=min(r['loss'] for r in eligible)
            tied=[r for r in eligible if r['loss']<=best+policy['near_tie_tolerance']*max(abs(base_loss),1e-12)]
            selected=min(tied,key=lambda r:(r['complexity'],r['model']))['model']
        else:selected=baseline
        result[category]={'selected_model':selected,'baseline':baseline,'baseline_loss':base_loss,
            'disposition':'promoted_research_forecast' if eligible else 'policy_baseline',
            'candidates':candidates,'policy':dict(policy),'production_approved':False}
    return result
