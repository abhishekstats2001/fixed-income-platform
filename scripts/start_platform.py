"""Start private local API/dashboard with generated, untracked credentials."""
import argparse
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--api-port',type=int,default=8000)
    parser.add_argument('--dashboard-port',type=int,default=8501)
    parser.add_argument('--stop',action='store_true',help='Stop only the recorded project services')
    args=parser.parse_args()
    runtime=ROOT/'.runtime/application';runtime.mkdir(parents=True,exist_ok=True)
    receipt_path=runtime/'services.json'
    if args.stop:
        import psutil
        if not receipt_path.exists():raise ValueError('No recorded project services')
        receipt=json.loads(receipt_path.read_bytes())
        for pid in receipt['pids']:
            try:
                process=psutil.Process(pid);command=' '.join(process.cmdline())
                if not ('fi_platform.application.api:app' in command or ('streamlit' in command and 'dashboard.py' in command)):
                    raise ValueError('Recorded PID no longer identifies a project service; refusing to stop it')
                if str(ROOT).lower()!=process.cwd().lower():raise ValueError('Recorded process belongs to a different project directory')
                if receipt.get('process_created_at',{}).get(str(pid),process.create_time())!=process.create_time():
                    raise ValueError('Recorded process ID was reused; refusing to stop it')
                children=process.children(recursive=True)
                for child in children:child.terminate()
                process.terminate();psutil.wait_procs(children+[process],timeout=10)
            except psutil.NoSuchProcess:pass
        print('Recorded project services stopped.');return
    credentials=runtime/'local_credentials.json'
    if not credentials.exists():
        with credentials.open('x',encoding='utf-8') as out:
            json.dump({'api_token':secrets.token_urlsafe(32),'review_token':secrets.token_urlsafe(32)},out)
        if os.name!='nt':credentials.chmod(0o600)
    settings=json.loads(credentials.read_bytes());env=os.environ.copy()
    env.update(FI_PROJECT_ROOT=str(ROOT),FI_APP_STATE=str(runtime),FI_API_TOKEN=settings['api_token'],
               FI_REVIEW_TOKEN=settings['review_token'],FI_API_URL=f'http://127.0.0.1:{args.api_port}')
    # Refuse occupied ports: never replace another running service.
    import socket
    for port in (args.api_port,args.dashboard_port):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',port))
    flags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0
    processes=[]
    commands=[('api',[sys.executable,'-m','uvicorn','fi_platform.application.api:app','--host','127.0.0.1','--port',str(args.api_port)]),
              ('dashboard',[sys.executable,'-m','streamlit','run','dashboard.py','--server.address=127.0.0.1',
                            '--server.port='+str(args.dashboard_port),'--server.headless=true','--browser.gatherUsageStats=false'])]
    try:
        for name,command in commands:
            with (runtime/(name+'.log')).open('a',encoding='utf-8') as log:
                process=subprocess.Popen(command,cwd=ROOT,env=env,stdout=log,stderr=log,creationflags=flags)
            processes.append(process)
        deadline=time.monotonic()+60
        checks=[(f'http://127.0.0.1:{args.api_port}/health',{'Authorization':'Bearer '+settings['api_token']}),
                (f'http://127.0.0.1:{args.dashboard_port}/_stcore/health',{})]
        while time.monotonic()<deadline:
            if any(p.poll() is not None for p in processes):raise RuntimeError('Service exited; inspect .runtime/application logs')
            try:
                for url,headers in checks:
                    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=2) as response:
                        assert response.status==200
                break
            except (OSError,AssertionError):time.sleep(.5)
        else:raise RuntimeError('Service startup timed out; inspect logs')
    except Exception:
        for process in processes:process.terminate()
        raise
    receipt={'api':f'http://127.0.0.1:{args.api_port}','dashboard':f'http://127.0.0.1:{args.dashboard_port}',
             'pids':[p.pid for p in processes],'credentials_file':str(credentials),'health_verified':True}
    import psutil
    receipt['process_created_at']={str(p.pid):psutil.Process(p.pid).create_time() for p in processes}
    (runtime/'services.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
