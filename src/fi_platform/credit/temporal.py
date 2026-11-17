"""Disjoint mature selection/calibration cohorts for synthetic credit research."""
from dataclasses import asdict
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from .data import FEATURES, split_cohorts
from .scorecard import ScorePolicy, fit_bins, transform, calibrate, score


def fit_temporal(frame, request, selection_end='2021-06-30'):
    parts=split_cohorts(frame,request['splits']);train=parts['train'];valid=parts['validation']
    selection=valid.loc[valid.origin_date<=selection_end]
    calibration=valid.loc[valid.origin_date>selection_end]
    for part in (selection,calibration):
        if len(part)<100 or set(part.default_12m.unique())!={0,1}:
            raise ValueError('Separate selection and calibration cohorts need >=100 rows and both classes')
    if set(selection.borrower_id)&set(calibration.borrower_id):raise ValueError('Overlapping borrower cohorts')
    policy=ScorePolicy(**request['scorecard']);bins=fit_bins(train,train.default_12m,policy)
    x=transform(train,bins);xs=transform(selection,bins);xc=transform(calibration,bins)
    models=[];candidates=[]
    for c in policy.candidates:
        model=LogisticRegression(C=c,solver='lbfgs',max_iter=2000,tol=1e-9).fit(x,train.default_12m)
        if model.n_iter_[0]>=model.max_iter:raise ValueError('PD estimator did not converge')
        models.append(model)
        candidates.append({'C':float(c),'selection_log_loss':float(log_loss(selection.default_12m,model.predict_proba(xs)[:,1]))})
    best=min(range(len(models)),key=lambda i:(candidates[i]['selection_log_loss'],candidates[i]['C']))
    model=models[best]
    for i,row in enumerate(candidates):row['selected']=i==best
    card={'version':'phase5-temporal-credit-v1','features':list(FEATURES),'bins':bins,'policy':asdict(policy),
        'intercept':float(model.intercept_[0]),'coefficients':model.coef_[0].tolist(),'selected_C':candidates[best]['C'],
        'calibration':calibrate(model.decision_function(xc),calibration.default_12m),
        'training_end':str(train.origin_date.max()),'training_outcomes_through':str(train.outcome_date.max()),
        'selection_end':str(selection.origin_date.max()),'selection_outcomes_through':str(selection.outcome_date.max()),
        'calibration_end':str(calibration.origin_date.max()),'calibration_outcomes_through':str(calibration.outcome_date.max()),
        'classification_threshold':.10,'threshold_policy':'Fixed research threshold, declared before evaluation; not F1 optimized',
        'class_weight':None,'live_lending_approved':False}
    card['manual_prediction_max_error']=float(np.max(np.abs(score(calibration,card).raw_pd-model.predict_proba(xc)[:,1])))
    protocol={'selection_end':selection_end,'counts':{'train':len(train),'selection':len(selection),'calibration':len(calibration),'test':len(parts['test'])},
        'freeze_date':request['splits']['freeze_date'],'selection_and_calibration_disjoint':True,
        'interpretation':'Retrospective mature cohorts: all base candidates fit before validation origins; selection and calibration outcomes mature before test freeze. Calibration-cohort scores are not independent performance estimates.',
        'threshold':.10,'test_previously_inspected':True,'synthetic_only':True}
    return card,candidates,protocol


def temporal_study(frame,request):
    from .service import study
    card,candidates,protocol=fit_temporal(frame,request)
    result=study(frame,request,fitted_card=card,candidate_results=candidates)
    report=result['report'];report['module']='Phase5-credit';report['temporal_protocol']=protocol
    report['model_card']['selection']='C selected on January-June 2021; sigmoid calibrated on July-December 2021; fixed 0.10 threshold; no test calibration.'
    report['findings']=[r for r in report['findings'] if r['id']!='CREDIT-03']
    report['findings'].append({'id':'CREDIT-03','severity':'restriction','finding':protocol['interpretation']})
    metrics={r['model']:r for r in report['metrics'] if r['stage']=='test'}
    if metrics['scorecard_calibrated']['brier']>metrics['scorecard_raw']['brier']:
        report['findings'].append({'id':'CREDIT-11','severity':'warning',
            'finding':'Calibration worsens retrospective test Brier score relative to raw PD. Test outcomes are not used to revise calibration.'})
    return result
