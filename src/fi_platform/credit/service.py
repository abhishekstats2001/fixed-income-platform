"""Reproducible credit study integrated with the platform CLI and artifact layer."""
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from fi_platform.pricing.service import fields
from fi_platform.timeseries.service import write_csv
from .data import FEATURES, RATINGS, load_data, split_cohorts
from .scorecard import ScorePolicy, fit_scorecard, score, points_table
from .metrics import evaluate, reliability, rank_auc, loss_components, fit_loss_components, wilson
from .migration import fit_migration, project, backtest_migration


def study(frame: pd.DataFrame, request: dict, *, fitted_card=None, candidate_results=None) -> dict:
    parts=split_cohorts(frame,request['splits']);train=parts['train'];validation=parts['validation'];test=parts['test']
    policy=ScorePolicy(**request['scorecard'])
    if fitted_card is None:
        card,candidates=fit_scorecard(train,validation,policy)
    else:
        if candidate_results is None:raise ValueError('Candidate evidence required with supplied scorecard')
        card,candidates=fitted_card,candidate_results
    components=fit_loss_components(train);migration=fit_migration(train,request['migration_smoothing'])
    prediction_parts=[];metrics=[];calibration=[]
    threshold=card['classification_threshold'];baseline=float(train.default_12m.mean())
    keep=['borrower_id','source_kind','currency','origin_date','outcome_date','default_12m','drawn_balance',
          'undrawn_commitment','observed_ead','recovery','realized_loss','rating_start','rating_end']
    for stage,part in parts.items():
        pred=part[keep].join(score(part,card));pred['stage']=stage
        pred['lgd']=components['lgd'];pred['ccf']=components['ccf']
        pred['ead'],pred['expected_loss']=loss_components(pred['pd'],pred.lgd,pred.drawn_balance,pred.undrawn_commitment,pred.ccf)
        pred['baseline_pd']=baseline
        prediction_parts.append(pred)
        for name,prob in [('scorecard_raw',pred.raw_pd),('scorecard_calibrated',pred['pd']),('training_prevalence',np.full(len(pred),baseline))]:
            metrics.append({'stage':stage,'model':name,**evaluate(pred.default_12m,prob,threshold)})
            calibration.extend({'stage':stage,'model':name,**r} for r in reliability(pred.default_12m,prob))
    predictions=pd.concat(prediction_parts,ignore_index=True);held=predictions.loc[predictions.stage=='test']
    backtests=[]
    for month,part in held.groupby('origin_date',sort=True):
        result=evaluate(part.default_12m,part['pd'],threshold)
        lo,hi=wilson(result['defaults'],len(part))
        backtests.append({'cohort_month':month,'outcomes_available_through':str(part.outcome_date.max()),**result,
                          'observed_default_rate_lower':lo,'observed_default_rate_upper':hi,
                          'predicted_defaults':float(part['pd'].sum()),'expected_loss_usd':float(part.expected_loss.sum()),
                          'realized_loss_usd':float(part.realized_loss.sum())})
    totals=[];loss_diagnostics=[]
    for stage,part in predictions.groupby('stage',sort=False):
        expected=float(part.expected_loss.sum());actual=float(part.realized_loss.sum())
        totals.append({'stage':stage,'observations':len(part),'default_count':int(part.default_12m.sum()),
                       'predicted_defaults':float(part['pd'].sum()),'ead_usd':float(part.ead.sum()),
                       'expected_loss_usd':expected,'realized_loss_usd':actual,
                       'realized_to_expected_loss':actual/expected if expected else None})
        defaulted=part.loc[part.default_12m==1]
        if len(defaulted):
            observed_lgd=defaulted.realized_loss/defaulted.observed_ead
            loss_diagnostics.append({'stage':stage,'defaults':len(defaulted),
                'lgd_mae':float(np.abs(observed_lgd-components['lgd']).mean()),
                'ead_mae_usd':float(np.abs(defaulted.observed_ead-defaulted.ead).mean()),
                'observed_exposure_weighted_lgd':float(defaulted.realized_loss.sum()/defaulted.observed_ead.sum()),
                'observed_undrawn_weighted_ccf':float((defaulted.observed_ead-defaulted.drawn_balance).sum()/defaulted.undrawn_commitment.sum())})
    sensitivities=[]
    for name,odds_factor,lgd_shift,ccf_shift in [('base',1.,0.,0.),('pd_odds_x1.5',1.5,0.,0.),('pd_odds_x2',2.,0.,0.),
                                             ('lgd_plus_10pp',1.,.1,0.),('ccf_plus_10pp',1.,0.,.1),('combined',2.,.1,.1)]:
        p=expit(logit(np.clip(held['pd'],1e-12,1-1e-12))+np.log(odds_factor))
        ead,el=loss_components(p,min(1.,components['lgd']+lgd_shift),held.drawn_balance,held.undrawn_commitment,min(1.,components['ccf']+ccf_shift))
        sensitivities.append({'scenario':name,'expected_loss_usd':float(el.sum()),'ead_usd':float(ead.sum()),
                              'pd_odds_multiplier':odds_factor,'lgd_shift':lgd_shift,'ccf_shift':ccf_shift})
    projections=[]
    for years in (1,3,5):
        matrix=project(migration['matrix'],years)
        for i,origin in enumerate(RATINGS):
            for j,target in enumerate(RATINGS):
                projections.append({'years':years,'rating_start':origin,'rating_end':target,'probability':float(matrix[i,j]),
                                    'is_synthetic':True,'interpretation':'stationary Markov scenario'})
    raw=next(r for r in metrics if r['stage']=='test' and r['model']=='scorecard_raw')
    final=next(r for r in metrics if r['stage']=='test' and r['model']=='scorecard_calibrated')
    base=next(r for r in metrics if r['stage']=='test' and r['model']=='training_prevalence')
    reloaded=json.loads(json.dumps(card,allow_nan=False));again=score(test,reloaded)
    manual_auc=rank_auc(held.default_12m,held['pd'])
    factor=policy.points_to_double_odds/np.log(2.)
    implied=expit((policy.base_score-held.score)/factor-np.log(policy.base_good_bad_odds))
    checks=[{'check':'manual logistic versus sklearn','passed':card['manual_prediction_max_error']<1e-12,'max_error':card['manual_prediction_max_error']},
            {'check':'JSON model scoring roundtrip','passed':bool(np.array_equal(again['pd'],held['pd']))},
            {'check':'rank-sum AUC reference','passed':manual_auc==final['roc_auc'] if manual_auc is None else abs(manual_auc-final['roc_auc'])<1e-12,
             'status':'evaluated' if manual_auc is not None else 'insufficient_classes'},
            {'check':'positive calibration preserves ranking','passed':raw['roc_auc']==final['roc_auc'] if raw['roc_auc'] is None else abs(raw['roc_auc']-final['roc_auc'])<1e-12,
             'status':'evaluated' if raw['roc_auc'] is not None else 'insufficient_classes'},
            {'check':'score to PD inverse','passed':bool(np.allclose(implied,held['pd'],rtol=0,atol=1e-12))},
            {'check':'EL equals PD times LGD times EAD','passed':bool(np.allclose(held.expected_loss,held['pd']*held.lgd*held.ead,rtol=0,atol=1e-10))},
            {'check':'stressed EL is not below base','passed':all(r['expected_loss_usd']>=sensitivities[0]['expected_loss_usd']-1e-8 for r in sensitivities)},
            {'check':'absorbing default and stochastic transitions','passed':bool(np.allclose(np.sum(migration['matrix'],axis=1),1) and migration['matrix'][-1]==[0,0,0,0,0,1])}]
    findings=[{'id':'CREDIT-01','severity':'restriction','finding':'Synthetic cohorts only; no external borrower validation or lending suitability established.'},
              {'id':'CREDIT-02','severity':'restriction','finding':'LGD and CCF are pooled training estimates. Individual recovery and drawdown uncertainty is not modelled.'},
              {'id':'CREDIT-03','severity':'restriction','finding':'Validation selects regularization, calibration and threshold; validation metrics are not independent performance evidence.'},
              {'id':'CREDIT-04','severity':'restriction','finding':'Migration powers assume time-homogeneous Markov transitions and absorbing default; multi-year predictions are unvalidated scenarios.'}]
    if final['log_loss']>=base['log_loss']:
        findings.append({'id':'CREDIT-05','severity':'warning','finding':'Held-out log loss does not improve on frozen training-prevalence benchmark.'})
    if final['log_loss']>raw['log_loss']:
        findings.append({'id':'CREDIT-06','severity':'warning','finding':'Validation sigmoid calibration worsens held-out log loss relative to the raw scorecard; no guaranteed calibration improvement.'})
    if card['calibration']['at_boundary']:
        findings.append({'id':'CREDIT-07','severity':'warning','finding':'Calibration solution touches a declared parameter bound; review required.'})
    if migration['unobserved_origin_ratings']:
        findings.append({'id':'CREDIT-08','severity':'warning','finding':'Some origin rating rows contain only smoothing prior, not empirical transition evidence.'})
    if final['roc_auc'] is None:
        findings.append({'id':'CREDIT-09','severity':'warning','finding':'Only one test outcome class is present; discrimination statistics are undefined.'})
    held_total=next(row for row in totals if row['stage']=='test')
    findings.append({'id':'CREDIT-10','severity':'observation',
                     'finding':f"Held-out mean PD {final['mean_pd']:.6%} versus default rate {final['default_rate']:.6%}; expected loss USD {held_total['expected_loss_usd']:.2f} versus realized synthetic loss USD {held_total['realized_loss_usd']:.2f}. These gaps remain recorded; no test-set recalibration is performed."})
    model_card={'purpose':'12-month synthetic borrower default prediction and nominal expected-loss research',
                'features':list(FEATURES),'target':'Bernoulli default within exactly twelve months; generated, not observed real loans',
                'method':'Training-only quantile WoE bins and L2 logistic regression; held-out monotone sigmoid calibration',
                'missing_values':'Separate smoothed missing bin per feature; no outcome-informed imputation',
                'class_imbalance':'No resampling or balanced class weights; prevalence, PR average precision, confusion rates and calibration reported',
                'selection':'C minimizes validation log loss; binary threshold maximizes validation F1 on fixed 0.01-0.50 grid',
                'splits':request['splits'],'currency':'USD','horizon_months':12,'discounting':'none; nominal one-year loss, zero recovery costs',
                'integration':'Platform CLI and shared JSON/CSV reporting; no mixing with Treasury market-risk P&L',
                'independence':'Separate numerical references are technical checks by the same project, not organizationally independent validation',
                'live_lending_approved':False}
    report={'status':'completed' if all(c['passed'] for c in checks) else 'failed_verification','module':'M10','source_kind':'synthetic',
            'created_at_utc':datetime.now(timezone.utc).isoformat(),'model_card':model_card,
            'split_counts':{stage:len(part) for stage,part in parts.items()},
            'excluded_gap_rows':len(frame)-sum(len(part) for part in parts.values()),
            'scorecard':card,'scorecard_points':points_table(card),'candidates':candidates,'loss_components':components,'metrics':metrics,'calibration':calibration,
            'monthly_backtests':backtests,'portfolio_totals':totals,'loss_diagnostics':loss_diagnostics,
            'sensitivities':sensitivities,'migration':migration,'migration_backtest':backtest_migration(test,migration),
            'migration_projections':projections,'checks':checks,'findings':findings,
            'live_lending_approved':False}
    return {'report':report,'predictions':predictions}


def report_markdown(report):
    final=next(r for r in report['metrics'] if r['stage']=='test' and r['model']=='scorecard_calibrated')
    total=next(r for r in report['portfolio_totals'] if r['stage']=='test')
    lines=['# M10 credit research validation report','','**Synthetic data only. No live lending approval.**','',
           f"Split counts: {report['split_counts']}; gap rows excluded: {report['excluded_gap_rows']}.",
           f"Held-out ROC-AUC {final['roc_auc']}, Gini {final['gini']}, KS {final['ks']} (null means insufficient classes).",
           f"Held-out Brier {final['brier']:.6f}, log loss {final['log_loss']:.6f}, F1 {final['f1']:.6f}.",
           f"Expected loss USD {total['expected_loss_usd']:.2f}; realized synthetic loss USD {total['realized_loss_usd']:.2f}.",
           '', '## Method and validation','',
           'Train-only quantile bins with additive-smoothed default/nondefault WoE; L2 logistic PD.',
           'Validation selects C, fits monotone sigmoid calibration and selects a fixed-grid F1 threshold.',
           'Test outcomes never participate in fitting or selection. Twelve-month maturity gaps are explicit.',
           'Training-default-only pooled LGD and CCF produce EAD and nominal PD x LGD x EAD loss.',
           'The score is an exact additive good/bad-odds transformation; higher points imply lower PD.',
           'Annual rating migration has explicit smoothing and absorbing default; longer horizons are scenarios.',
           '', '## Numerical checks','']
    lines += [f"- {r['check']}: {'PASS' if r['passed'] else 'FAIL'}." for r in report['checks']]
    lines += ['', '## Findings and recommendations','']
    lines += [f"- {r['id']} ({r['severity']}): {r['finding']}" for r in report['findings']]
    lines += ['', 'Before any real use, obtain suitable governed borrower/default/recovery data, reassess target',
              'definitions, fairness and legal requirements, validate independent vintages and stress scenarios,',
              'and establish independent review, monitoring and deployment controls. This report supplies no such approval.',
              '', '## Artifacts','',
              'See report.json for model card, exact split/freeze dates, calibration, backtests and findings;',
              'scorecard.json for portable coefficients/bins/points settings; predictions.csv for synthetic',
              'borrower-level outputs; and the associated CSV files for reproducible analysis.',
              'Technical benchmark separation does not constitute organizational independence.','']
    return '\n'.join(lines)


def run_request(path: Path, output: Path) -> dict:
    if output.exists():raise ValueError('Choose a fresh credit output directory')
    raw=path.read_bytes();request=json.loads(raw)
    fields(request,('data','splits','scorecard','migration_smoothing'),('data','splits','scorecard','migration_smoothing'))
    fields(request['data'],('csv','sha256'),('csv','sha256'))
    fields(request['splits'],('train','validation','test','fit_date','freeze_date','evaluation_date'),('train','validation','test','fit_date','freeze_date','evaluation_date'))
    frame=load_data(request['data'],path.resolve().parent)
    result=study(frame,request);report=result['report']
    report['provenance']={'dataset_sha256':request['data']['sha256'],'request_sha256':hashlib.sha256(raw).hexdigest(),'input_rows':len(frame)}
    if report['status']!='completed':raise ValueError('Credit numerical verification failed')
    output.mkdir(parents=True,exist_ok=False)
    for name,value in [('report.json',report),('scorecard.json',report['scorecard']),('model_card.json',report['model_card'])]:
        (output/name).write_text(json.dumps(value,indent=2,allow_nan=False),encoding='utf-8')
    (output/'validation_report.md').write_text(report_markdown(report),encoding='utf-8')
    result['predictions'].to_csv(output/'predictions.csv',index=False,lineterminator='\n')
    for key in ('scorecard_points','candidates','metrics','calibration','monthly_backtests','portfolio_totals','loss_diagnostics','sensitivities','migration_projections'):
        write_csv(output/(key+'.csv'),report[key])
    rows=[]
    for i,start in enumerate(RATINGS):
        for j,end in enumerate(RATINGS):
            rows.append({'rating_start':start,'rating_end':end,'training_count':report['migration']['counts'][i][j],
                         'empirical_probability':report['migration']['empirical'][i][j],
                         'smoothed_probability':report['migration']['matrix'][i][j],
                         'is_assumed_default_row':start=='D'})
    write_csv(output/'migration_matrix.csv',rows)
    return report
