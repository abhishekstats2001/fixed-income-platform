"""M10 independent numerical controls, synthetic study and input preservation."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from fi_platform import __version__
from fi_platform.credit.data import load_data, split_cohorts, synthetic_cohorts
from fi_platform.credit.metrics import loss_components, rank_auc, ks_statistic
from fi_platform.credit.service import run_request

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'artifacts/m10_credit');args=parser.parse_args()
    if args.output.exists():raise ValueError('Choose a fresh benchmark directory')
    inputs=[ROOT/p for p in ('data/history/demo.db','artifacts/history_audit/history_observations.csv','data/credit/synthetic_loans.csv')]
    hashes=lambda:{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    before=hashes();report=run_request(ROOT/'config/credit/study.json',args.output/'study')
    assert report['status']=='completed' and all(r['passed'] for r in report['checks'])
    ead,el=loss_components(.02,.4,80000,20000,.5)
    assert float(ead)==90000 and abs(float(el)-720)<1e-12
    assert rank_auc([0,1,0,1],[.1,.9,.2,.8])==1
    assert rank_auc([0,1,0,1],[.5,.5,.5,.5])==.5 and ks_statistic([0,1,0,1],[.5,.5,.5,.5])==0
    request=json.loads((ROOT/'config/credit/study.json').read_text());frame=load_data(request['data'],ROOT/'config/credit')
    regenerated=synthetic_cohorts()
    pd.testing.assert_frame_equal(frame,regenerated,check_dtype=False,rtol=1e-12,atol=1e-10)
    controls=[]
    for field,date in [('fit_date','2019-12-31'),('freeze_date','2021-12-31'),('evaluation_date','2024-12-31')]:
        bad=dict(request['splits']);bad[field]=date
        try:split_cohorts(frame,bad)
        except ValueError:controls.append({'control':field+'_immature_labels','detected':True})
        else:raise AssertionError('Future outcomes were accepted')
    assert before==hashes()
    test=next(r for r in report['metrics'] if r['stage']=='test' and r['model']=='scorecard_calibrated')
    totals=next(r for r in report['portfolio_totals'] if r['stage']=='test')
    receipt={'status':'passed','module':'M10','package_version':__version__,
             'created_at_utc':datetime.now(timezone.utc).isoformat(),'source_kind':'synthetic',
             'dataset_rows':len(frame),'split_counts':report['split_counts'],'excluded_gap_rows':report['excluded_gap_rows'],
             'numerical_checks':len(report['checks']),'negative_controls':controls,'generator_reproduced':True,
             'monthly_backtests':len(report['monthly_backtests']),'sensitivity_scenarios':len(report['sensitivities']),
             'migration_projection_rows':len(report['migration_projections']),'test_metrics':test,'test_loss_totals':totals,
             'findings':report['findings'],'live_lending_approved':False,'archived_inputs_unchanged':True,
             'input_sha256':before,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (args.output/'verification.json').write_text(json.dumps(receipt,indent=2,allow_nan=False),encoding='utf-8')
    print(json.dumps({k:receipt[k] for k in ('status','dataset_rows','split_counts','numerical_checks','monthly_backtests','test_metrics','test_loss_totals')},indent=2))


if __name__=='__main__':main()
