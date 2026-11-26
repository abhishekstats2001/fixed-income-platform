"""Persist only the retraining subtree; never force or overwrite ingestion state."""
import argparse,os,subprocess
from pathlib import Path


def main():
    p=argparse.ArgumentParser();p.add_argument('--state-dir',type=Path,required=True);state=p.parse_args().state_dir.resolve()
    def git(*args):return subprocess.check_output(['git','-C',str(state),*args],text=True).strip()
    if git('branch','--show-current')!='operations-data':raise ValueError('operations-data checkout required')
    if git('diff','--cached','--name-only'):raise ValueError('Unexpected staged data; refusing mixed publication')
    if not (state/'research/latest_run.json').exists():return
    git('add','--','research')
    if not git('diff','--cached','--name-only'):return
    git('config','user.name','github-actions[bot]');git('config','user.email','41898282+github-actions[bot]@users.noreply.github.com')
    git('commit','-m','Record automatic research run '+os.environ.get('GITHUB_RUN_ID','local'))
    git('push','origin','HEAD:operations-data')
    print('Published research state',git('rev-parse','HEAD'))


if __name__=='__main__':main()
