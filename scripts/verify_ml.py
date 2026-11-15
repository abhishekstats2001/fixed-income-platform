"""M7 full research run with formula, causality and attribution benchmarks."""
import argparse,hashlib,json,time
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
from scipy.special import expit
from sklearn.metrics import precision_score,recall_score,f1_score
from threadpoolctl import threadpool_limits
from fi_platform import __version__
from fi_platform.ml.service import run_request,load_data
from fi_platform.ml.models import fit_model,predict,tree_shap,binary_scores
from fi_platform.timeseries.service import write_csv

ROOT=Path(__file__).resolve().parents[1]


@threadpool_limits.wrap(limits=1)
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'artifacts/m7_ml');args=parser.parse_args()
    if args.output.exists():raise ValueError('Choose a new output directory')
    inputs=[ROOT/'data/history/demo.db',ROOT/'artifacts/history_audit/history_observations.csv']
    hashes=lambda:{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    before=hashes();start=time.monotonic();path=ROOT/'config/ml/study.json';r=run_request(path,args.output/'study')
    panel,data,masks=load_data(json.loads(path.read_text()),path.parent)
    refit=data.subset(masks['train']|masks['validation']);test=data.subset(masks['test']);checks=[]
    def check(name,error,tolerance):
        assert np.isfinite(error) and error<=tolerance,(name,error,tolerance)
        checks.append({'check':name,'absolute_error':float(error),'tolerance':tolerance})
    check('PCA_covariance_eigenvalues',r['pca']['eigenvalue_reference_max_error'],1e-8)
    check('PCA_orthonormal_components',r['pca']['orthogonality_error'],1e-10)
    check('TreeSHAP_prediction_additivity',r['explainability']['shap_additivity_max_error_bp'],1e-4)
    for stage,training in [('validation',data.subset(masks['train'])),('test',refit)]:
        for cat in ('mean','direction','variance'):
            fit=next(f for f in r[stage]['fits'] if f['category']==cat and f['model']=='linear')
            x=np.c_[np.ones(len(training.changes)),(training.features-fit['scaler_center'])/fit['scaler_scale']]
            b=np.r_[np.asarray(fit['intercept']).ravel(),np.asarray(fit['coefficients']).ravel()]
            if cat=='direction':
                err=np.max(np.abs(x.T@((training.changes>0)-expit(x@b))));check(stage+'_logistic_score',err,1e-3)
            else:
                y=training.changes if cat=='mean' else training.changes**2
                beta=np.linalg.lstsq(x,y,rcond=None)[0];check(stage+'_'+cat+'_OLS_matrix',np.max(np.abs(beta-b)),1e-8)
    for name in ('tree_d3','forest_d4','xgboost_d2','lightgbm_l7'):
        model=fit_model(name,'mean',refit.features,refit.changes)
        p=predict(model,'mean',test.features);changed=test.features.copy();changed[50:]+=100
        check(name+'_future_feature_prefix',np.max(np.abs(p[:50]-predict(model,'mean',changed)[:50])),1e-10)
        if name.startswith('forest'):
            average=np.mean([tree.predict(test.features) for tree in model.estimators_],axis=0)
            check('RandomForest_tree_average',np.max(np.abs(average-p)),1e-10)
    for stage in ('validation','test'):
        for score in r[stage]['scores']:
            rows=[row for row in r[stage]['predictions'] if row['category']==score['category'] and row['model']==score['model']]
            assert len(rows)==r[stage]['forecast_dates']
            assert all(row['parameter_training_end']<=row['forecast_origin']<row['target_date'] for row in rows)
            y=np.array([row['actual_change_bp'] for row in rows]);p=np.array([row['forecast'] for row in rows])
            if score['category']=='mean':check(stage+'_'+score['model']+'_RMSE_rows',abs(np.sqrt(np.mean((y-p)**2))-score['rmse_bp']),1e-10)
            if score['category']=='direction':
                for metric,fn in [('precision',precision_score),('recall',recall_score),('f1',f1_score)]:
                    if score[metric] is not None:check(stage+'_'+score['model']+'_'+metric,abs(score[metric]-fn(y>0,p>=.5,zero_division=0)),1e-12)
    assert before==hashes();assert r['status']=='completed'
    write_csv(args.output/'numerical_benchmarks.csv',checks)
    receipt={'status':'passed','created_at_utc':datetime.now(timezone.utc).isoformat(),'package_version':__version__,
             'versions':r['versions'],'elapsed_seconds':time.monotonic()-start,'numerical_checks':len(checks),
             'splits':r['splits'],'candidate_series_per_stage':len(r['test']['scores']),
             'validation_forecast_rows':len(r['validation']['predictions']),'test_forecast_rows':len(r['test']['predictions']),
             'synthetic_anomaly_scenarios':len(r['anomalies']['synthetic_benchmarks']),
             'selection':r['selection'],'findings':r['heldout_findings']['selected_models'],
             'pca_explained_variance_ratio':r['pca']['explained_variance_ratio'],
             'shap_additivity_error_bp':r['explainability']['shap_additivity_max_error_bp'],
             'archived_inputs_unchanged':True,'input_sha256':before,
             'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             'independence':'Matrix OLS/logistic score, covariance eigensystem, forest average and SHAP additivity complement library metric comparisons and causal-prefix tests; not independent economic validation.',
             'limitations':r['limitations']}
    (args.output/'verification.json').write_text(json.dumps(receipt,indent=2,allow_nan=False),encoding='utf-8')
    print(json.dumps({k:receipt[k] for k in ('status','numerical_checks','candidate_series_per_stage','validation_forecast_rows','test_forecast_rows','synthetic_anomaly_scenarios','elapsed_seconds')},indent=2))


if __name__=='__main__':main()
