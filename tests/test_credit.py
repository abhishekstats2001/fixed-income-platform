"""M10 formulas, chronology, scorecards, calibration, migrations and integration."""
import copy
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from scipy.special import expit
from fi_platform.credit.data import FEATURES, synthetic_cohorts, validate_cohorts, split_cohorts, load_data
from fi_platform.credit.scorecard import ScorePolicy, fit_bins, transform, score, fit_scorecard, calibrate
from fi_platform.credit.metrics import loss_components, fit_loss_components, rank_auc, ks_statistic, evaluate, reliability, wilson
from fi_platform.credit.migration import fit_migration, project, backtest_migration
from fi_platform.credit.service import study, run_request, report_markdown

ROOT=Path(__file__).resolve().parents[1]


@pytest.fixture(scope='module')
def request_spec():
    return json.loads((ROOT/'config/credit/study.json').read_text())


@pytest.fixture(scope='module')
def frame():
    return synthetic_cohorts(per_month=40)


@pytest.fixture(scope='module')
def fitted(frame,request_spec):
    parts=split_cohorts(frame,request_spec['splits'])
    card,_=fit_scorecard(parts['train'],parts['validation'],ScorePolicy())
    return parts,card


def test_generator_reproducible_explicit_labels_and_maturity():
    a=synthetic_cohorts(seed=7,per_month=2);b=synthetic_cohorts(seed=7,per_month=2)
    pd.testing.assert_frame_equal(a,b)
    validate_cohorts(a)
    assert len(a)==216 and a.borrower_id.is_unique and a.source_kind.eq('synthetic').all()
    assert set(FEATURES).isdisjoint({'default_12m','generator_pd_diagnostic_only','rating_end','realized_loss','observed_ead'})


@pytest.mark.parametrize('pd_,lgd,drawn,undrawn,ccf,expected',[(.02,.4,80000,20000,.5,720),
    (0,.4,80000,20000,.5,0),(1,1,80000,20000,1,100000),(.1,0,10,10,1,0)])
def test_expected_loss_hand_calculations(pd_,lgd,drawn,undrawn,ccf,expected):
    ead,el=loss_components(pd_,lgd,drawn,undrawn,ccf)
    assert float(el)==pytest.approx(expected)
    assert float(ead)==drawn+ccf*undrawn


@pytest.mark.parametrize('values',[(-.1,.5,1,1,.5),(.1,1.1,1,1,.5),(.1,.5,-1,1,.5),(.1,.5,1,1,1.1),(float('nan'),.5,1,1,.5)])
def test_bad_components_rejected(values):
    with pytest.raises(ValueError):loss_components(*values)


def test_exposure_weighted_lgd_and_ccf_reference():
    sample=pd.DataFrame({'default_12m':[1,1,0],'observed_ead':[100.,200.,0.],
                         'realized_loss':[20.,160.,0.],'drawn_balance':[80.,140.,1000.],
                         'undrawn_commitment':[40.,100.,1000.]})
    result=fit_loss_components(sample)
    assert result['lgd']==pytest.approx(.6)
    assert result['ccf']==pytest.approx(80/140)


@pytest.mark.parametrize('mutation',['duplicate','source','future_feature','immature','loss','rating','negative','nonfinite'])
def test_invalid_cohorts_fail_closed(frame,mutation):
    x=frame.copy()
    if mutation=='duplicate':x.loc[1,'borrower_id']=x.loc[0,'borrower_id']
    if mutation=='source':x.loc[0,'source_kind']='real'
    if mutation=='future_feature':x.loc[0,'feature_date']='2030-01-01'
    if mutation=='immature':x.loc[0,'outcome_date']='2016-02-01'
    if mutation=='loss':x.loc[0,'realized_loss']+=100
    if mutation=='rating':x.loc[0,'rating_end']='D' if x.loc[0,'default_12m']==0 else 'A'
    if mutation=='negative':x.loc[0,'drawn_balance']=-1
    if mutation=='nonfinite':x.loc[0,'utilization']=np.inf
    with pytest.raises(ValueError):validate_cohorts(x)


@pytest.mark.parametrize('setting,value',[('fit_date','2019-12-31'),('freeze_date','2021-12-31'),('evaluation_date','2024-12-31')])
def test_outcome_availability_gates(frame,request_spec,setting,value):
    splits=copy.deepcopy(request_spec['splits']);splits[setting]=value
    with pytest.raises(ValueError,match='Immature'):split_cohorts(frame,splits)


def test_split_overlap_rejected(frame,request_spec):
    splits=copy.deepcopy(request_spec['splits']);splits['test']=splits['validation']
    with pytest.raises(ValueError,match='overlap'):split_cohorts(frame,splits)


def test_training_only_woe_and_missing_bins(fitted):
    parts,card=fitted
    assert all(sum(b['defaults'])==int(parts['train'].default_12m.sum()) for b in card['bins'].values())
    assert all(sum(b['nondefaults'])==int((1-parts['train'].default_12m).sum()) for b in card['bins'].values())
    sample=parts['test'].iloc[:2].copy();sample.loc[:,list(FEATURES)]=np.nan
    x=transform(sample,card['bins'])
    assert np.isfinite(x).all()
    assert x[0].tolist()==[card['bins'][f]['woe'][-1] for f in FEATURES]


def test_woe_smoothing_hand_reference():
    x=pd.DataFrame({f:[1.,1.,2.,2.] for f in FEATURES})
    x['utilization']=[.1,.1,.9,.9]
    x['debt_to_income']=[.1,.1,.9,.9]
    bins=fit_bins(x,[0,0,1,1],ScorePolicy(bins=2))
    assert bins['utilization']['woe']==pytest.approx([np.log(.5/2.5),np.log(2.5/.5),0.])


def test_heldout_outcomes_cannot_affect_fitting(frame,request_spec,fitted):
    _,original=fitted
    modified=frame.copy();held=modified.origin_date>='2023-01-01'
    modified.loc[held,'default_12m']=0;modified.loc[held,['observed_ead','recovery','realized_loss']]=0.
    modified.loc[held,'rating_end']=modified.loc[held,'rating_start']
    parts=split_cohorts(modified,request_spec['splits'])
    card,_=fit_scorecard(parts['train'],parts['validation'],ScorePolicy())
    assert original==card


def test_serialized_score_additivity_inverse_and_pdo(fitted):
    parts,card=fitted;sample=parts['test'].iloc[:30]
    pred=score(sample,card);reloaded=score(sample,json.loads(json.dumps(card)))
    pd.testing.assert_frame_equal(pred,reloaded)
    factor=card['policy']['points_to_double_odds']/np.log(2.)
    assert np.allclose(pred.score,pred.score_intercept+pred[['points_'+f for f in FEATURES]].sum(axis=1))
    implied=expit((600-pred.score)/factor-np.log(50))
    assert np.allclose(implied,pred['pd'])
    p=pred['pd'].to_numpy();score1=600+factor*np.log(((1-p)/p)/50)
    score2=600+factor*np.log((2*(1-p)/p)/50)
    assert np.allclose(score2-score1,20)
    assert pred.loc[pred['pd'].idxmax(),'score'] == pytest.approx(pred.score.min())


def test_post_outcome_columns_do_not_change_scoring(fitted):
    parts,card=fitted;x=parts['test'].copy();before=score(x,card)
    x['default_12m']=1-x.default_12m;x['realized_loss']=1e12;x['generator_pd_diagnostic_only']=.999
    pd.testing.assert_frame_equal(before,score(x,card))


@pytest.mark.parametrize('labels,prob,auc,ks',[([0,1,0,1],[.1,.9,.2,.8],1.,1.),
    ([0,1,0,1],[.9,.1,.8,.2],0.,1.),([0,1,0,1],[.5,.5,.5,.5],.5,0.),([0,1,0,1],[.1,.1,.9,.9],.5,0.)])
def test_auc_gini_and_tied_ks(labels,prob,auc,ks):
    m=evaluate(labels,prob,.5)
    assert m['roc_auc']==pytest.approx(auc) and rank_auc(labels,prob)==pytest.approx(auc)
    assert m['gini']==pytest.approx(2*auc-1) and ks_statistic(labels,prob)==pytest.approx(ks)


def test_single_class_metrics_are_explicitly_undefined():
    result=evaluate([0,0,0],[.1,.2,.3],.5)
    assert result['roc_auc'] is None and result['ks'] is None and result['ranking_status']=='insufficient_classes'
    assert result['brier']==pytest.approx((.01+.04+.09)/3)


def test_reliability_prob_one_and_wilson_extremes():
    rows=reliability([0,1],[0.,1.])
    assert sum(r['observations'] for r in rows)==2 and rows[-1]['bin']==9
    lo,hi=wilson(0,10);assert lo==0 and 0<hi<1
    lo,hi=wilson(10,10);assert 0<lo<1 and hi==1


def test_calibrator_monotone_and_improves_own_fit():
    z=np.linspace(-3,3,200);y=np.array([0]*130+[1]*70)
    c=calibrate(z,y);p=expit(c['intercept']+c['slope']*z)
    assert c['slope']>0 and (np.diff(p)>0).all()
    assert evaluate(y,p,.5)['log_loss']<=evaluate(y,expit(z),.5)['log_loss']


@pytest.mark.parametrize('bad',[{'bins':1},{'smoothing':0},{'candidates':[]},{'points_to_double_odds':-20}])
def test_invalid_score_policy(bad):
    with pytest.raises(ValueError):ScorePolicy(**bad)


def test_migration_count_smoothing_and_absorbing_default():
    frame=pd.DataFrame({'rating_start':['A','A','BBB'],'rating_end':['A','D','BB']})
    model=fit_migration(frame,.5)
    assert model['counts'][0]==[1,0,0,0,0,1]
    assert model['matrix'][0]==pytest.approx([1.5/5,.5/5,.5/5,.5/5,.5/5,1.5/5])
    assert model['matrix'][-1]==[0,0,0,0,0,1] and model['empirical'][-1]==[None]*6
    assert 'CCC' in model['unobserved_origin_ratings']
    m1=project(model['matrix'],1);m3=project(model['matrix'],3)
    assert np.allclose(m3,m1@m1@m1) and (m3[:,-1]>=m1[:,-1]-1e-15).all()


@pytest.mark.parametrize('matrix,years',[([[.9,.2],[0,1]],1),([[1,0],[0,1]],0),([[1,0],[0,1]],1.5)])
def test_bad_transition_projection_rejected(matrix,years):
    with pytest.raises(ValueError):project(matrix,years)


def test_migration_heldout_scoring(fitted):
    parts,_=fitted;model=fit_migration(parts['train']);result=backtest_migration(parts['test'],model)
    assert result['observations']==len(parts['test']) and np.isfinite(result['multiclass_log_loss'])


def test_checksum_and_existing_output_protection(tmp_path):
    (tmp_path/'data.csv').write_text('not the dataset')
    with pytest.raises(ValueError,match='checksum'):load_data({'csv':'data.csv','sha256':'0'*64},tmp_path)
    with pytest.raises(ValueError,match='fresh'):run_request(tmp_path/'request.json',tmp_path)


def test_end_to_end_study_findings_and_monthly_backtests(frame,request_spec):
    result=study(frame,request_spec);r=result['report']
    assert r['status']=='completed' and len(r['monthly_backtests'])==24 and all(c['passed'] for c in r['checks'])
    assert not r['live_lending_approved'] and r['source_kind']=='synthetic'
    assert len(r['migration_projections'])==108 and len(r['sensitivities'])==6
    assert all(c['source_kind']=='synthetic' for c in result['predictions'].to_dict('records'))
    assert 'Synthetic data only' in report_markdown(r)
    json.dumps(r,allow_nan=False)


def test_no_defaults_in_test_has_explicit_ranking_limit(frame,request_spec):
    x=frame.copy();keep=x.origin_date>='2023-01-01'
    x.loc[keep,'default_12m']=0;x.loc[keep,['observed_ead','recovery','realized_loss']]=0.
    x.loc[keep,'rating_end']=x.loc[keep,'rating_start']
    report=study(x,request_spec)['report']
    assert report['status']=='completed'
    metric=next(r for r in report['metrics'] if r['stage']=='test' and r['model']=='scorecard_calibrated')
    assert metric['roc_auc'] is None and any(f['id']=='CREDIT-09' for f in report['findings'])
    assert 'None' in report_markdown(report)


def test_cli_writes_complete_credit_evidence(tmp_path,frame,request_spec):
    import hashlib
    from fi_platform.cli import main
    dataset=tmp_path/'synthetic.csv';frame.to_csv(dataset,index=False)
    request=copy.deepcopy(request_spec)
    request['data']={'csv':'synthetic.csv','sha256':hashlib.sha256(dataset.read_bytes()).hexdigest()}
    path=tmp_path/'request.json';path.write_text(json.dumps(request))
    output=tmp_path/'study'
    args=['credit','--request',str(path),'--output',str(output)]
    assert main(args)==0 and main(args)==1
    assert (output/'scorecard.json').is_file() and (output/'predictions.csv').is_file()
    report=json.loads((output/'report.json').read_text())
    assert report['source_kind']=='synthetic' and report['provenance']['dataset_sha256']==request['data']['sha256']
