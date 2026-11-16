"""Real-process lifecycle checks using isolated state and disposable ports."""
import argparse
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time
import uuid

import psutil
from start_platform import healthy, assert_port_available, ROOT


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    runtime=ROOT/'.tmp'/('launcher-'+uuid.uuid4().hex)
    holders=[socket.socket(),socket.socket()]
    for sock in holders:sock.bind(('127.0.0.1',0))
    api_port,dashboard_port=[sock.getsockname()[1] for sock in holders]
    for sock in holders:sock.close()
    command=[sys.executable,str(ROOT/'scripts/start_platform.py'),'--runtime-dir',str(runtime),
             '--api-port',str(api_port),'--dashboard-port',str(dashboard_port)]
    def launch(*extra):
        result=subprocess.run(command+list(extra),cwd=ROOT,capture_output=True,text=True,timeout=120)
        if result.returncode:raise RuntimeError('Launcher check failed: '+result.stderr[-2000:])
        return result.stdout
    def receipt():return json.loads((runtime/'services.json').read_text())
    checks=[]
    try:
        if os.name!='nt':
            with socket.socket() as listener:
                listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
                listener.bind(('127.0.0.1',0));listener.listen()
                port=listener.getsockname()[1]
                client=socket.create_connection(('127.0.0.1',port))
                accepted,_=listener.accept()
                accepted.shutdown(socket.SHUT_WR)
                assert client.recv(1)==b''
                client.close();accepted.close()
            # Demonstrate the original false positive before checking the fix.
            with socket.socket() as original_probe:
                try:original_probe.bind(('127.0.0.1',port))
                except OSError as exc:
                    import errno
                    assert exc.errno==errno.EADDRINUSE
                else:raise AssertionError('TIME_WAIT regression was not reproduced')
            assert_port_available(port)
            checks.append('TIME_WAIT restart false positive reproduced and repaired')
        parent=subprocess.Popen(command,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                text=True,start_new_session=os.name!='nt')
        stdout,stderr=parent.communicate(timeout=120)
        if parent.returncode:raise RuntimeError(stderr[-2000:])
        first=receipt();settings=json.loads((runtime/'local_credentials.json').read_text())
        assert healthy(api_port,dashboard_port,settings['api_token'])
        checks.append('fresh API and dashboard startup')
        if os.name!='nt':
            assert all(os.getsid(pid)!=parent.pid for pid in first['pids'])
            try:os.killpg(parent.pid,signal.SIGHUP)
            except ProcessLookupError:pass
            time.sleep(.5)
            assert healthy(api_port,dashboard_port,settings['api_token'])
            checks.append('services survive launcher session hangup')
        results=[subprocess.Popen(command+['--ensure'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
                 for _ in range(2)]
        for process in results:
            out,err=process.communicate(timeout=120)
            assert process.returncode==0,err
            assert json.loads(out)['status']=='already_running'
        assert receipt()['pids']==first['pids']
        checks.append('concurrent ensure calls reuse both processes')
        api=psutil.Process(first['pids'][0]);api.terminate()
        deadline=time.monotonic()+15
        while api.is_running() and api.status()!=psutil.STATUS_ZOMBIE and time.monotonic()<deadline:time.sleep(.1)
        assert not api.is_running() or api.status()==psutil.STATUS_ZOMBIE
        launch('--ensure');second=receipt()
        assert second['pids']!=first['pids'] and healthy(api_port,dashboard_port,settings['api_token'])
        assert json.loads((runtime/'local_credentials.json').read_text())==settings
        checks.append('partial crash recovery preserves credentials')
        launch('--stop')
        with socket.socket() as occupied:
            # Reuse closed connections so this fixture creates a real listener,
            # rather than itself failing on TIME_WAIT before testing the guard.
            if os.name!='nt':occupied.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
            occupied.bind(('127.0.0.1',api_port));occupied.listen()
            refused=subprocess.run(command+['--ensure'],cwd=ROOT,capture_output=True,text=True,timeout=120)
            assert refused.returncode!=0
            assert occupied.getsockname()[1]==api_port
        checks.append('occupied unrelated port is refused')
        launch('--ensure')
        assert healthy(api_port,dashboard_port,settings['api_token'])
        checks.append('restart after stop reuses private state')
        args.output.parent.mkdir(parents=True,exist_ok=True)
        result={'status':'passed','checks':checks,'platform':sys.platform,
                'limitations':'Real local/container processes; actual Codespaces stop/resume is separate evidence.'}
        args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(result))
    finally:
        if (runtime/'services.json').exists():
            subprocess.run(command+['--stop'],cwd=ROOT,capture_output=True,timeout=45)


if __name__=='__main__':main()
