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
from filelock import FileLock

ROOT=Path(__file__).resolve().parents[1]


def owned_processes(receipt,strict=False):
    import psutil
    result=[]
    for pid in receipt.get('pids',[]):
        try:
            process=psutil.Process(pid);command=process.cmdline()
            matches=(('fi_platform.application.api:app' in command or ('streamlit' in command and 'dashboard.py' in command))
                     and Path(process.cwd()).resolve()==ROOT.resolve()
                     and receipt.get('process_created_at',{}).get(str(pid))==process.create_time())
            if not matches:
                if strict:raise ValueError('Recorded PID identity changed; refusing to stop it')
                continue
            if process.status()!=psutil.STATUS_ZOMBIE:result.append(process)
        except psutil.NoSuchProcess:pass
    return result


def stop_owned(processes):
    import psutil
    targets=[]
    for process in processes:
        try:targets.extend(process.children(recursive=True));targets.append(process)
        except psutil.NoSuchProcess:pass
    for process in targets:
        try:process.terminate()
        except psutil.NoSuchProcess:pass
    _,alive=psutil.wait_procs(targets,timeout=10)
    for process in alive:
        try:process.kill()
        except psutil.NoSuchProcess:pass
    psutil.wait_procs(alive,timeout=5)


def healthy(api_port,dashboard_port,token):
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        for url,headers in [(f'http://127.0.0.1:{api_port}/health',{'Authorization':'Bearer '+token}),
                            (f'http://127.0.0.1:{dashboard_port}/_stcore/health',{})]:
            with opener.open(urllib.request.Request(url,headers=headers),timeout=2) as response:
                if response.status!=200:return False
        return True
    except OSError:return False


def assert_port_available(port):
    import socket
    with socket.socket() as sock:
        # Match the POSIX server policy: TIME_WAIT is not a live listener.
        # Do not enable Windows SO_REUSEADDR, which has different safety semantics.
        if os.name!='nt':sock.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        sock.bind(('127.0.0.1',port))


def browser_args(environment,port):
    import re
    if environment.get('CODESPACES')!='true':return []
    name=environment.get('CODESPACE_NAME','')
    # GitHub SSH shells may identify Codespaces without supplying the editor's
    # instance-name variable. Keep secure Streamlit defaults, not a startup crash.
    if not name:return []
    domain=environment.get('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN','app.github.dev')
    if not re.fullmatch(r'[a-z0-9-]+',name) or not re.fullmatch(r'[a-z0-9.-]+',domain):
        raise ValueError('Invalid Codespaces forwarded hostname')
    return [f'--browser.serverAddress={name}-{port}.{domain}','--browser.serverPort=443']


def atomic_json(path,value):
    temporary=path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value,indent=2),encoding='utf-8')
    if os.name!='nt':temporary.chmod(0o600)
    # Antivirus/indexing on Windows can briefly deny replacement. Keep the last
    # complete file intact; retry the atomic operation, never unlink the target.
    for attempt in range(6):
        try:
            temporary.replace(path)
            break
        except PermissionError:
            if attempt==5:raise
            time.sleep(.05*(2**attempt))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--api-port',type=int,default=8000)
    parser.add_argument('--dashboard-port',type=int,default=8501)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--stop',action='store_true',help='Stop only the recorded project services')
    mode.add_argument('--ensure',action='store_true',help='Reuse healthy owned services or recover a partial startup')
    parser.add_argument('--runtime-dir',type=Path,default=ROOT/'.runtime/application')
    args=parser.parse_args()
    if args.api_port==args.dashboard_port or not all(1<=p<=65535 for p in (args.api_port,args.dashboard_port)):
        parser.error('Use distinct ports between 1 and 65535')
    runtime=args.runtime_dir.resolve();runtime.mkdir(parents=True,exist_ok=True)
    with FileLock(str(runtime/'launcher.lock'),timeout=90):
        try:run(args,runtime)
        except Exception as exc:
            atomic_json(runtime/'startup-error.json',{'status':'failed','error_type':type(exc).__name__,'at':time.time()})
            raise


def run(args,runtime):
    receipt_path=runtime/'services.json'
    if args.stop:
        import psutil
        if not receipt_path.exists():raise ValueError('No recorded project services')
        receipt=json.loads(receipt_path.read_bytes())
        stop_owned(owned_processes(receipt,strict=True))
        atomic_json(runtime/'startup-status.json',{'status':'stopped','at':time.time()})
        print('Recorded project services stopped.');return
    credentials=runtime/'local_credentials.json'
    if not credentials.exists():
        atomic_json(credentials,{'api_token':secrets.token_urlsafe(32),'review_token':secrets.token_urlsafe(32)})
    settings=json.loads(credentials.read_bytes());env=os.environ.copy()
    if args.ensure and receipt_path.exists():
        receipt=json.loads(receipt_path.read_bytes());owned=owned_processes(receipt)
        same_ports=(receipt.get('api')==f'http://127.0.0.1:{args.api_port}' and
                    receipt.get('dashboard')==f'http://127.0.0.1:{args.dashboard_port}')
        if len(owned)==2 and same_ports and healthy(args.api_port,args.dashboard_port,settings['api_token']):
            print(json.dumps({'status':'already_running','health_verified':True,'pids':receipt['pids']}));return
        stop_owned(owned)
    env.update(FI_PROJECT_ROOT=str(ROOT),FI_APP_STATE=str(runtime),FI_API_TOKEN=settings['api_token'],
               FI_REVIEW_TOKEN=settings['review_token'],FI_API_URL=f'http://127.0.0.1:{args.api_port}')
    # Refuse occupied ports: never replace another running service.
    for port in (args.api_port,args.dashboard_port):
        assert_port_available(port)
    flags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0
    processes=[]
    commands=[('api',[sys.executable,'-m','uvicorn','fi_platform.application.api:app','--host','127.0.0.1','--port',str(args.api_port)]),
              ('dashboard',[sys.executable,'-m','streamlit','run','dashboard.py','--server.address=127.0.0.1',
                            '--server.port='+str(args.dashboard_port),'--server.headless=true','--browser.gatherUsageStats=false',
                            *browser_args(env,args.dashboard_port)])]
    try:
        for name,command in commands:
            with (runtime/(name+'.log')).open('a',encoding='utf-8') as log:
                process=subprocess.Popen(command,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,
                    stdout=log,stderr=log,creationflags=flags,start_new_session=os.name!='nt')
            processes.append(process)
        deadline=time.monotonic()+90
        while time.monotonic()<deadline:
            if any(p.poll() is not None for p in processes):raise RuntimeError('Service exited; inspect .runtime/application logs')
            if healthy(args.api_port,args.dashboard_port,settings['api_token']):break
            time.sleep(.5)
        else:raise RuntimeError('Service startup timed out; inspect logs')
    except Exception:
        import psutil
        stop_owned([psutil.Process(p.pid) for p in processes if p.poll() is None])
        raise
    receipt={'api':f'http://127.0.0.1:{args.api_port}','dashboard':f'http://127.0.0.1:{args.dashboard_port}',
             'pids':[p.pid for p in processes],'credentials_file':str(credentials),'health_verified':True}
    import psutil
    receipt['process_created_at']={str(p.pid):psutil.Process(p.pid).create_time() for p in processes}
    atomic_json(receipt_path,receipt)
    atomic_json(runtime/'startup-status.json',{'status':'healthy','at':time.time()})
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
