from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,xml.etree.ElementTree as ET
from fi_platform.curves.policy import POLICY,assess,select_method

root=Path(__file__).resolve().parents[1]
out=root/'artifacts/m2_closure'
def read(path):return json.loads((root/path).read_text(encoding='utf-8'))
suite=ET.parse(root/'artifacts/completion/test-results.xml').getroot().find('testsuite')
assert int(suite.attrib['tests'])==111
assert all(int(suite.attrib[k])==0 for k in ('errors','failures','skipped'))
sql=read('artifacts/m2_closure/sql_verification.json')
assert sql['archive_before']==sql['archive_after'] and sql['archive_before']['rows']==40020
assert sql['sql_sha256']==hashlib.sha256((root/'sql/controlled_crud.sql').read_bytes()).hexdigest()
summary=read('artifacts/m2_closure/curve_review/summary.json')
assert summary['policy']==POLICY and summary['all_dates_remain_unselected']
assert summary['script_sha256']==hashlib.sha256((root/'scripts/review_curve_findings.py').read_bytes()).hexdigest()
cases=[]
for day in summary['dispositions']:
    r=read(f'artifacts/m2_closure/curve_review/{day}.json')
    source=root/f'artifacts/completion/curves/{day}.json'
    assert r['source_report_sha256']==hashlib.sha256(source.read_bytes()).hexdigest()
    assert r['inputs']==json.loads(source.read_text())['inputs']
    decisions={m:assess(v['diagnostics'],v['held_out_5y_error_bps'],v['sensitivity']) for m,v in r['methods'].items()}
    assert all(decisions[m]==v['decision'] for m,v in r['methods'].items())
    assert select_method(decisions) is None
    cases.append(day)
nb=read('notebooks/execution_receipt.json')
assert nb['code_cells']==16 and nb['embedded_plots']==7 and nb['errors']==0 and nb['archived_inputs_unchanged']
for kind in ('notebook','html'):
    assert nb[kind+'_sha256']==hashlib.sha256((root/'notebooks'/nb[kind]).read_bytes()).hexdigest()
for name,digest in nb['input_sha256'].items():
    assert hashlib.sha256((root/name.replace('\\','/')).read_bytes()).hexdigest()==digest
result={'verified_at_utc':datetime.now(timezone.utc).isoformat(),
    'tests':111,'failures':0,'errors':0,'skipped':0,'test_evidence':'artifacts/completion/test-results.xml',
    'sql_archive_rows_unchanged':40020,'sql_checks':'passed','reviewed_rejected_dates':cases,
    'original_policy_and_input_provenance_verified':True,'fresh_notebook_code_cells':16,
    'embedded_plots':7,'notebook_errors':0,'archived_inputs_unchanged':True,
    'sandbox_note':'Initial sandbox temp/ACL permission failures resolved by authorized normal Windows execution.'}
(out/'local_verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
