"""Cloud entry point; uses only a disposable local SQLite DB, never DB secrets."""
import argparse,json,os
from pathlib import Path
from fi_platform.cloud import run_cloud


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--state-dir',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args()
    repo=os.environ.get('GITHUB_REPOSITORY','')
    run_id=os.environ.get('GITHUB_RUN_ID','')
    url=f'https://github.com/{repo}/actions/runs/{run_id}' if repo and run_id else ''
    report=run_cloud(args.state_dir,args.output_dir,code_revision=os.environ.get('GITHUB_SHA','local'),run_url=url)
    print(json.dumps(report,indent=2))
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf-8') as stream:
            stream.write(f"## Treasury ingestion: {report['status']}\n\n")
            stream.write(f"Expected: {report.get('expected_latest_date','unavailable')}; latest complete: {report.get('latest_complete_date','unavailable')}.\n\n")
            stream.write(f"[Persisted data and status](https://github.com/{repo}/tree/operations-data)\n")
    return 0 if report['status']=='fresh' else 1


if __name__=='__main__':raise SystemExit(main())
