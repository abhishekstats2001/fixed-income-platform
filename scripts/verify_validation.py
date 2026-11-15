"""M8 executable acceptance, negative controls and evidence-preservation checks."""
import argparse,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
from fi_platform import __version__
from fi_platform.validation.service import run_request
from fi_platform.validation.reference import chronology,tree_predict
from fi_platform.validation.monitoring import psi
from fi_platform.validation.governance import decision

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'artifacts/m8_validation');args=parser.parse_args()
    if args.output.exists():raise ValueError('Choose a fresh benchmark directory')
    inputs=[ROOT/p for p in ('data/history/demo.db','artifacts/history_audit/history_observations.csv','artifacts/m7_ml/study/report.json')]
    hashes=lambda:{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    before=hashes();r=run_request(ROOT/'config/validation/study.json',args.output/'study')
    assert r['status']=='completed' and all(c['status']=='pass' for c in r['checks'])
    controls=[]
    row={'stage':'test','category':'mean','model':'control','target_date':'2024-02-02','forecast_origin':'2024-02-01','parameter_training_end':'2023-12-29'}
    for name,rows in [('duplicate_forecast',[row,row]),('future_fit',[{**row,'parameter_training_end':'2024-02-02'}]),('target_leakage',[{**row,'forecast_origin':'2024-02-02'}])]:
        try:chronology(rows)
        except ValueError:controls.append({'control':name,'detected':True})
        else:raise AssertionError(name+' was not detected')
    assert decision([{'status':'fail'}],r['findings'])['research_disposition']=='blocked_numerical_review'
    controls.append({'control':'failed_check_blocks_use','detected':True})
    assert not decision([{'status':'pass'}],[])['live_approved']
    controls.append({'control':'passing_tests_do_not_grant_live_approval','detected':True})
    x=np.linspace(-1,1,1000);assert psi(x,x+10)['psi']>.25 and psi(x,x)['psi']==0
    controls.append({'control':'synthetic_covariate_shift','detected':True})
    for rec in r['monitoring']:
        assert rec['shadow_training_end']==rec['as_of']
        assert rec['frozen_parameter_end']<rec['reference_end']<rec['window_start']<=rec['as_of']
        assert rec['parameter_status']=='evaluated'
        if rec['status']=='evaluated':assert rec['observations']>=r['thresholds']['minimum_observations']
    assert before==hashes()
    counts={signal:sum(bool(row.get(signal,False)) for row in r['monitoring']) for signal in ('data_drift_alert','performance_alert','concept_drift_proxy_alert','parameter_alert','any_alert')}
    receipt={'status':'passed','created_at_utc':datetime.now(timezone.utc).isoformat(),'package_version':__version__,
             'registered_models':len(r['registry']),'numerical_checks':len(r['checks']),'negative_controls':controls,
             'sensitivity_cases':len(r['sensitivity']),'quarterly_backtest_rows':len(r['quarterly_backtest']),
             'monitoring_rows':len(r['monitoring']),'evaluated_monitoring_rows':sum(x['status']=='evaluated' for x in r['monitoring']),
             'insufficient_data_rows':sum(x['status']=='insufficient_data' for x in r['monitoring']),
             'alert_counts':counts,'findings':len(r['findings']),'roundoff_sensitivity':r['roundoff_sensitivity'],
             'decision':r['decision'],'archived_inputs_unchanged':True,'input_sha256':before,
             'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             'independence':'Reference code uses separate QR/Newton/tree traversal and feature reconstruction; same project ownership and shared numerical/data primitives remain. No organizational independence or signoff claimed.'}
    (args.output/'verification.json').write_text(json.dumps(receipt,indent=2,allow_nan=False),encoding='utf-8')
    print(json.dumps({k:receipt[k] for k in ('status','registered_models','numerical_checks','sensitivity_cases','quarterly_backtest_rows','monitoring_rows','evaluated_monitoring_rows','insufficient_data_rows','alert_counts','findings')},indent=2))


if __name__=='__main__':main()
