"""Run the same tests as CI using the actual local PostgreSQL cluster when present."""
import argparse,os,subprocess,sys
from pathlib import Path
from sqlalchemy import URL
from sqlalchemy.engine import make_url
import psycopg

root=Path(__file__).resolve().parents[1]
password=root/'.runtime/pg_password.txt'
environment=os.environ.copy()
if password.exists() and not environment.get('FI_TEST_DATABASE_URL'):
    environment['FI_TEST_DATABASE_URL']=URL.create('postgresql+psycopg',username='fi_local',password=password.read_text(encoding='ascii'),host='127.0.0.1',port=55432,database='fi_validation').render_as_string(hide_password=False)
parser=argparse.ArgumentParser()
parser.add_argument('--output',default='artifacts/latest/test-results.xml',help='JUnit report; preserve earlier milestone evidence')
parser.add_argument('--coverage',action='store_true',help='Measure branch coverage of application and research code')
args=parser.parse_args()
if environment.get('FI_TEST_DATABASE_URL'):
    # Fail promptly rather than let each PostgreSQL test repeat a long OS timeout.
    url=make_url(environment['FI_TEST_DATABASE_URL']).set(drivername='postgresql')
    try:
        with psycopg.connect(url.render_as_string(hide_password=False),connect_timeout=5) as connection:
            connection.execute('SELECT 1')
    except psycopg.Error:
        print('PostgreSQL preflight failed. Start the configured test server (local: scripts/start_local_postgres.ps1). No database tests were silently skipped.',file=sys.stderr)
        raise SystemExit(2)
command=[sys.executable,'-m','pytest','-q','--junitxml',args.output]
if args.coverage:
    folder=Path(args.output).parent
    command += ['--cov=fi_platform','--cov-branch','--cov-report=term',
                '--cov-report=xml:'+str(folder/'coverage.xml'),'--cov-report=json:'+str(folder/'coverage.json')]
result=subprocess.run(command,cwd=root,env=environment)
raise SystemExit(result.returncode)
