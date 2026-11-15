"""Strictly lagged rolling risk-only backtest with explicit sparse-test outcomes."""
import numpy as np
from scipy.special import xlogy
from scipy.stats import chi2,binomtest
from .metrics import confidence_level,integer
from .models import forecast


def binomial_log_likelihood(successes,total,probability):
    return float(xlogy(successes,probability)+xlogy(total-successes,1-probability))


def coverage_tests(exceptions,confidence,adjacent=None):
    c=confidence_level(confidence);flags=np.asarray(exceptions)
    if flags.ndim!=1 or len(flags)<2 or flags.dtype!=np.bool_:raise ValueError('Need >=2 boolean exception indicators')
    n=len(flags);x=int(flags.sum());p=1-c
    lr=max(0.,2*(binomial_log_likelihood(x,n,x/n)-binomial_log_likelihood(x,n,p)))
    uc={'statistic':lr,'p_value':float(chi2.sf(lr,1)),'degrees_of_freedom':1}
    exact=binomtest(x,n,p);interval=exact.proportion_ci(confidence_level=.95,method='exact')
    adjacent=np.ones(n-1,dtype=bool) if adjacent is None else np.asarray(adjacent)
    if adjacent.shape!=(n-1,) or adjacent.dtype!=np.bool_:raise ValueError('Invalid adjacency mask')
    transitions=np.zeros((2,2),dtype=int)
    for a,b,include in zip(flags[:-1],flags[1:],adjacent):
        if include:transitions[int(a),int(b)]+=1
    n0,n1=transitions.sum(axis=1);total=n0+n1
    independence=None;conditional=None
    if n0>0 and n1>0:
        n01,n11=transitions[:,1];pooled=(n01+n11)/total
        null=binomial_log_likelihood(n01+n11,total,pooled)
        alternative=binomial_log_likelihood(n01,n0,n01/n0)+binomial_log_likelihood(n11,n1,n11/n1)
        li=max(0.,2*(alternative-null))
        independence={'statistic':li,'p_value':float(chi2.sf(li,1)),'degrees_of_freedom':1}
        conditional={'statistic':lr+li,'p_value':float(chi2.sf(lr+li,2)),'degrees_of_freedom':2}
    return {'observations':n,'exceptions':x,'expected_exceptions':n*p,'exception_rate':x/n,
        'kupiec_unconditional_coverage':uc,'exact_binomial_p_value':float(exact.pvalue),
        'exception_rate_95pct_interval':[float(interval.low),float(interval.high)],
        'christoffersen_independence':independence,'conditional_coverage':conditional,
        'transition_counts':transitions.tolist(),
        'independence_status':'estimated' if independence else 'not estimable: one previous-state class has no observations',
        'sparse_sample_warning':n*p<5 or bool((transitions<5).any()),
        'interpretation':'Small p-values are evidence against the null; large p-values do not establish model validity. No regulatory approval.'}


def rolling_backtest(pricer,panel,start,end,*,lookback=250,confidences=(.95,.99),simulations=4000,seed=17,mean_policy='zero'):
    integer(lookback,'Lookback',2);integer(seed,'Seed',0)
    if not pricer.valuation_date<start<=end:raise ValueError('Backtest must start after frozen portfolio valuation and end after start')
    if end>panel.dates[-1]:raise ValueError('Backtest end exceeds available history')
    rows=[];skipped=[];daily=panel.changes()
    for i,realized_date in enumerate(panel.dates[1:]):
        if not start<=realized_date<=end:continue
        # daily[i] is the unseen outcome. The training slice excludes it.
        if i<lookback or not np.isfinite(panel.levels[i-lookback:i+2]).all():
            skipped.append({'date':str(realized_date),'reason':'Insufficient contiguous complete training/outcome history'});continue
        training=daily[i-lookback:i]
        result,_=forecast(pricer,training,confidences,horizon=1,simulations=simulations,seed=seed+i,mean_policy=mean_policy)
        realized=float(pricer.losses(daily[i:i+1]).sum())
        for model in result['models']:
            var,es=model['var'],model['expected_shortfall'];exception=realized>var
            rows.append({'date':str(realized_date),'forecast_as_of':str(panel.dates[i]),
                'training_start':str(panel.dates[i-lookback]),'training_end':str(panel.dates[i]),
                'method':model['method'],'confidence':model['confidence'],'var':var,'expected_shortfall':es,
                'realized_loss':realized,'exception':exception,'excess_loss':max(0.,realized-var),
                'quantile_loss':float((model['confidence']-float(realized<var))*(realized-var)),
                'es_tail_residual':float((realized-var)*exception/(1-model['confidence'])-(es-var)),
                'sequence_index':i})
    if not rows:raise ValueError('No usable out-of-sample forecasts')
    summaries=[]
    for method in ('historical','parametric','monte_carlo'):
        for c in confidences:
            selected=[r for r in rows if r['method']==method and r['confidence']==c]
            flags=np.array([r['exception'] for r in selected],dtype=bool)
            adjacency=np.diff([r['sequence_index'] for r in selected])==1
            coverage=coverage_tests(flags,c,adjacency)
            summaries.append({'method':method,'confidence':c,**coverage,
                'mean_quantile_loss':float(np.mean([r['quantile_loss'] for r in selected])),
                'mean_es_tail_residual':float(np.mean([r['es_tail_residual'] for r in selected])),
                'maximum_excess_loss':max(r['excess_loss'] for r in selected),
                'exception_dates':[r['date'] for r in selected if r['exception']]})
    return {'rows':rows,'summaries':summaries,'skipped_dates':skipped,'horizon_observations':1,'lookback':lookback,
        'forecast_count':len(rows)//(3*len(confidences)),
        'interpretation':'Chronologically out-of-sample, frozen-date portfolio replay; risk-only hypothetical P&L, not realized trading returns. ES residual is descriptive, not a formal ES backtest.'}
