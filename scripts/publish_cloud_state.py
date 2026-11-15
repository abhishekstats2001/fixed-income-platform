"""Commit only cloud data paths, using checkout's short-lived GitHub credentials."""
import argparse,os,subprocess
from pathlib import Path


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--state-dir',type=Path,required=True)
    state=parser.parse_args().state_dir.resolve()
    def git(*args):return subprocess.check_output(['git','-C',str(state),*args],text=True).strip()
    if git('branch','--show-current')!='operations-data':raise ValueError('Refusing to publish outside operations-data')
    if not (state/'latest_run.json').exists():
        print('No ingestion receipt produced; no data commit')
        return
    paths=[name for name in ('README.md','latest_run.json','latest_success.json','archive','snapshots') if (state/name).exists()]
    git('add','--',*paths)
    if not git('diff','--cached','--name-only'):
        print('No state changes')
        return
    git('config','user.name','github-actions[bot]')
    git('config','user.email','41898282+github-actions[bot]@users.noreply.github.com')
    run_id=os.environ.get('GITHUB_RUN_ID','local')
    git('commit','-m',f'Record Treasury ingestion run {run_id}')
    git('push','origin','HEAD:operations-data')
    print('Published cloud state',git('rev-parse','HEAD'))


if __name__=='__main__':main()
