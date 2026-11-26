"""GitHub entry point for research retraining; public inputs, no DB credentials."""
import argparse,json,os,subprocess
from pathlib import Path
from fi_platform.automatic_research import run


def main():
    p=argparse.ArgumentParser();p.add_argument('--state-dir',type=Path,required=True);p.add_argument('--output-dir',type=Path,required=True)
    a=p.parse_args();repo=os.environ.get('GITHUB_REPOSITORY','');run_id=os.environ.get('GITHUB_RUN_ID','')
    url=f'https://github.com/{repo}/actions/runs/{run_id}' if repo and run_id else ''
    result=run(Path(__file__).resolve().parents[1],a.state_dir,a.output_dir,code_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[1],text=True).strip(),run_url=url)
    summary={k:result[k] for k in ['status','as_of','run_id','error_type','gate'] if k in result};print(json.dumps(summary))
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf-8') as f:
            f.write('## Automatic Treasury research\n\n'+json.dumps(summary,indent=2)+'\n\n')
            f.write('Research only. Last successful result remains available when checks fail.\n')
            f.write(f'[Research history](https://github.com/{repo}/tree/operations-data/research)\n')
    return 0 if result['status'] in ['completed','skipped_unchanged'] else 1


if __name__=='__main__':raise SystemExit(main())
