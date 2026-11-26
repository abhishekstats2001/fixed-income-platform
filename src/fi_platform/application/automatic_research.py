"""Read verified automatic-research JSON from the fixed private Git origin.

Fetches only operations-data, never checks out files or deserializes fitted code.
Runtime caches are separate from immutable historical application reports.
"""
from pathlib import Path
import json,re,subprocess,hashlib
from filelock import FileLock
def atomic(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    temp.replace(path)

ORIGINS={'https://github.com/abhishekstats2001/fixed-income-platform.git',
         'https://github.com/abhishekstats2001/fixed-income-platform',
         'git@github.com:abhishekstats2001/fixed-income-platform.git'}
REF='refs/remotes/origin/operations-data'


def sync(root,state):
    root,state=Path(root).resolve(),Path(state).resolve();cache=state/'automatic-research';cache.mkdir(parents=True,exist_ok=True)
    def git(*args):return subprocess.check_output(['git','-C',str(root),*args],stderr=subprocess.DEVNULL,timeout=90)
    with FileLock(str(cache/'sync.lock'),timeout=1):
        try:
            if git('remote','get-url','origin').decode().strip() not in ORIGINS:raise ValueError('Unregistered origin')
            git('fetch','--no-tags','origin','refs/heads/operations-data:'+REF)
            revision=git('rev-parse',REF).decode().strip()
            def blob(path,limit=20_000_000):
                size=int(git('cat-file','-s',revision+':research/'+path))
                if size>limit:raise ValueError('Research artifact exceeds limit')
                return git('cat-file','blob',revision+':research/'+path)
            latest=json.loads(blob('latest_run.json',100000))
            try:
                git('cat-file','-e',revision+':research/latest_success.json')
            except subprocess.CalledProcessError:
                result={'status':'no_success','operations_revision':revision,'latest_attempt':latest,'production_approved':False}
                atomic(cache/'view.json',result);atomic(cache/'sync-status.json',{'status':'success','operations_revision':revision})
                return result
            pointer=json.loads(blob('latest_success.json',100000))
            run_id=pointer['run_id']
            if not re.fullmatch('[a-f0-9]{64}',run_id) or pointer['status']!='completed':raise ValueError('Invalid research pointer')
            raw=blob('runs/'+run_id+'/manifest.json',100000)
            if hashlib.sha256(raw).hexdigest()!=pointer['manifest_sha256']:raise ValueError('Manifest integrity failure')
            manifest=json.loads(raw)
            allowed={'report.json','forecast.json','request.json','selected_observations.csv','evaluation_predictions.csv'}
            if set(manifest)!=allowed:raise ValueError('Unexpected artifact registry')
            artifacts={name:blob('runs/'+run_id+'/'+name) for name in manifest}
            if any(hashlib.sha256(payload).hexdigest()!=manifest[name] for name,payload in artifacts.items()):raise ValueError('Artifact checksum failure')
            report=json.loads(artifacts['report.json']);forecast=json.loads(artifacts['forecast.json'])
            if report['run_id']!=run_id or report['status']!='completed' or report['as_of']!=pointer['as_of']:raise ValueError('Report identity mismatch')
            if forecast!=report['final_forecasts']:raise ValueError('Forecast identity mismatch')
            result={'status':'available','operations_revision':revision,'latest_attempt':latest,'last_success':pointer,
                    'report':report,'artifacts_verified':True,'scope':'Automatic Treasury research; separate from archived Phase 5','production_approved':False}
            atomic(cache/'view.json',result);atomic(cache/'sync-status.json',{'status':'success','operations_revision':revision})
            return result
        except Exception as exc:
            # Git diagnostics may contain credential-bearing remote URLs; publish class only.
            atomic(cache/'sync-status.json',{'status':'failed','error_type':type(exc).__name__})
            raise ValueError('Cloud research refresh failed; last verified cache retained') from None


def view(state):
    folder=Path(state)/'automatic-research';p=folder/'view.json'
    result=json.loads(p.read_bytes()) if p.exists() else {'status':'not_synced','production_approved':False}
    if (folder/'sync-status.json').exists():result['last_refresh']=json.loads((folder/'sync-status.json').read_bytes())
    return result
