"""Run the same tests as CI using the actual local PostgreSQL cluster when present."""
import os,subprocess,sys
from pathlib import Path
from sqlalchemy import URL

root=Path(__file__).resolve().parents[1]
password=root/'.runtime/pg_password.txt'
environment=os.environ.copy()
if password.exists() and not environment.get('FI_TEST_DATABASE_URL'):
    environment['FI_TEST_DATABASE_URL']=URL.create('postgresql+psycopg',username='fi_local',password=password.read_text(encoding='ascii'),host='127.0.0.1',port=55432,database='fi_validation').render_as_string(hide_password=False)
result=subprocess.run([sys.executable,'-m','pytest','-q','--junitxml','artifacts/completion/test-results.xml'],cwd=root,env=environment)
raise SystemExit(result.returncode)
