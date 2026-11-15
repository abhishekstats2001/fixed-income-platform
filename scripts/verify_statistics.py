"""M6 full study plus independent formula, library and causal-prefix evidence."""
import argparse,hashlib,json,platform
from pathlib import Path
from datetime import date,datetime,timezone
from importlib.metadata import version
import numpy as np
from scipy.special import expit
from arch import arch_model
from arch.unitroot import ADF,KPSS
from statsmodels.tsa.arima.model import ARIMA
from fi_platform import __version__
from fi_platform.market_risk.history import load_history
from fi_platform.timeseries import make_features,split_masks,predict_arima,predict_garch
from fi_platform.timeseries.service import run_request,write_csv

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'artifacts/m6_statistics');args=parser.parse_args()
    out=args.output
    if out.exists():raise ValueError('Choose a new benchmark output directory')
    inputs=[ROOT/'data/history/demo.db',ROOT/'artifacts/history_audit/history_observations.csv']
    before={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    tolerances={'unit_root_statistic_absolute':1e-7,'ols_coefficient_absolute':1e-9,
        'hac_covariance_absolute':1e-8,'logit_score_absolute':1e-6,'forecast_prefix_absolute':1e-9,
        'garch_variance_relative':1e-10,'score_reconciliation_absolute':1e-10}
    path=ROOT/'config/timeseries/study.json';report=run_request(path,out/'study')
    assert report['status']=='completed'
    for stage in ('validation','test'):
        assert not report[stage]['failures']
        assert all(f.get('converged',True) for f in report[stage]['fits'].values())
    config=json.loads(path.read_text());hist=config['history'];keys=(.25,.5,1,2,3,5,7,10,20,30)
    panel=load_history(path.parent/hist['csv'],keys,expected_sha256=hist['sha256'],calendar_dir=path.parent/hist['calendar_dir'])
    data=make_features(panel,date.fromisoformat(config['study_start']),date.fromisoformat(config['test_end']))
    masks=split_masks(data,*(date.fromisoformat(config[k]) for k in ('train_end','validation_end','test_end')))
    train=data.subset(masks['train']);refit=data.subset(masks['train']|masks['validation']);test=data.subset(masks['test'])
    benchmarks=[]
    for name,values in [('target_level_stationarity',train.levels),('target_change_stationarity',train.changes)]:
        r=report['diagnostics'][name]
        a=ADF(values,lags=r['adf']['lags'],trend='c');k=KPSS(values,lags=r['kpss']['lags'],trend='c')
        for method,own,reference in [('ADF',r['adf']['statistic'],a.stat),('KPSS',r['kpss']['statistic'],k.stat)]:
            error=abs(own-reference);assert error<tolerances['unit_root_statistic_absolute']
            benchmarks.append({'check':name+'_'+method,'error':error,'tolerance':tolerances['unit_root_statistic_absolute']})
    for stage,training in [('validation',train),('test',refit)]:
        fit=report[stage]['fits']['linear_regression']
        x=np.column_stack([np.ones(len(training.changes)),(training.features-np.array(fit['scaler_center']))/np.array(fit['scaler_scale'])])
        beta=np.linalg.lstsq(x,training.changes,rcond=None)[0];saved=np.array([p['estimate'] for p in fit['coefficients']])
        error=float(np.max(np.abs(beta-saved)));assert error<tolerances['ols_coefficient_absolute']
        benchmarks.append({'check':stage+'_OLS_coefficients','error':error,'tolerance':tolerances['ols_coefficient_absolute']})
        residual=training.changes-x@beta;xu=x*residual[:,None];meat=xu.T@xu
        for lag in range(1,6):
            product=xu[lag:].T@xu[:-lag];meat+=(1-lag/6)*(product+product.T)
        bread=np.linalg.inv(x.T@x);cov=bread@meat@bread
        saved_variance=np.array([p['standard_error']**2 for p in fit['coefficients']])
        error=float(np.max(np.abs(np.diag(cov)-saved_variance)));assert error<tolerances['hac_covariance_absolute']
        benchmarks.append({'check':stage+'_Newey_West_variances','error':error,'tolerance':tolerances['hac_covariance_absolute']})
        logit=report[stage]['fits']['logistic_regression'];b=np.array([p['estimate'] for p in logit['coefficients']])
        gradient=x.T@((training.changes>0).astype(float)-expit(x@b))
        error=float(np.max(np.abs(gradient)));assert error<tolerances['logit_score_absolute']
        benchmarks.append({'check':stage+'_logistic_MLE_score','error':error,'tolerance':tolerances['logit_score_absolute']})
    for name in ('AR1','AR5','MA1','MA2','ARIMA111'):
        fit=report['test']['fits'][name];order=tuple(fit['order']);tr=refit.levels if order[1] else refit.changes;future=test.levels if order[1] else test.changes
        model=ARIMA(tr,order=order,trend=fit['trend'],enforce_stationarity=True,enforce_invertibility=True)
        fitted=model.filter([fit['parameters'][p] for p in model.param_names])
        a,_=predict_arima(fitted,tr,future);changed=future.copy();changed[50:]+=20
        b,_=predict_arima(fitted,tr,changed)
        error=float(np.max(np.abs(a[:51]-b[:51])));assert error<tolerances['forecast_prefix_absolute']
        benchmarks.append({'check':name+'_future_perturbation','error':error,'tolerance':tolerances['forecast_prefix_absolute']})
    for dist in ('normal','t'):
        fit=report['test']['fits']['GARCH11_'+dist];params=fit['parameters']
        names=['omega','alpha[1]','beta[1]']+(['nu'] if dist=='t' else [])
        model=arch_model(refit.changes,mean='Zero',vol='GARCH',p=1,q=1,dist=dist,rescale=False).fix([params[k] for k in names])
        a=predict_garch(model,refit.changes,test.changes)
        expected=float(model.forecast(horizon=1,reindex=False).variance.iloc[-1,0]);error=abs(a[0]-expected)/expected
        assert error<tolerances['garch_variance_relative']
        benchmarks.append({'check':'GARCH_'+dist+'_library_recursion','error':error,'tolerance':tolerances['garch_variance_relative']})
        changed=test.changes.copy();changed[50:]*=100;b=predict_garch(model,refit.changes,changed)
        error=float(np.max(np.abs(a[:51]-b[:51])));assert error<tolerances['forecast_prefix_absolute']
        benchmarks.append({'check':'GARCH_'+dist+'_future_perturbation','error':error,'tolerance':tolerances['forecast_prefix_absolute']})
    for stage in ('validation','test'):
        rows=report[stage]['predictions']
        assert all(r['parameter_training_end']<=r['forecast_origin']<r['target_date'] for r in rows)
        for score in report[stage]['scores']:
            subset=[r for r in rows if r['model']==score['model'] and r['category']==score['category']]
            assert len(subset)==report[stage]['forecast_dates']
            if score['category']=='mean':
                mse=np.mean([(r['actual_change_bp']-r['forecast'])**2 for r in subset])
                assert abs(np.sqrt(mse)-score['rmse_bp'])<tolerances['score_reconciliation_absolute']
    after={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs};assert before==after
    write_csv(out/'numerical_benchmarks.csv',benchmarks)
    verification={'status':'passed','created_at_utc':datetime.now(timezone.utc).isoformat(),'package_version':__version__,
        'python':platform.python_version(),'statsmodels':version('statsmodels'),'arch':version('arch'),'tolerances':tolerances,
        'numerical_benchmarks':len(benchmarks),'splits':report['splits'],'selection':report['selection'],
        'heldout_findings':report['heldout_findings'],'candidate_series_per_stage':len(report['test']['scores']),
        'validation_forecast_rows':len(report['validation']['predictions']),'test_forecast_rows':len(report['test']['predictions']),
        'all_fits_converged':True,'archived_inputs_unchanged':True,'input_sha256':before,
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'independence':'ADF/KPSS compared with arch unitroot implementations; OLS/HAC formulas and logistic score checked directly; ARIMA prefix invariance; own GARCH recursion checked against arch forecasts. Statistical estimators use audited libraries rather than duplicated black-box claims.',
        'limitations':report['limitations']}
    (out/'verification.json').write_text(json.dumps(verification,indent=2,allow_nan=False),encoding='utf-8')
    print(json.dumps({k:verification[k] for k in ('status','numerical_benchmarks','candidate_series_per_stage','validation_forecast_rows','test_forecast_rows','all_fits_converged')},indent=2))


if __name__=='__main__':main()
