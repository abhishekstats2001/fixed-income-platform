import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import psutil
import pytest

spec=importlib.util.spec_from_file_location('project_launcher',Path(__file__).resolve().parents[1]/'scripts/start_platform.py')
launcher=importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)


def test_foreign_process_is_not_owned_or_stopped():
    process=psutil.Process()
    receipt={'pids':[process.pid],'process_created_at':{str(process.pid):process.create_time()}}
    assert launcher.owned_processes(receipt)==[]
    with pytest.raises(ValueError,match='identity changed'):launcher.owned_processes(receipt,strict=True)
    assert process.is_running()


@pytest.mark.parametrize('created',[None,9.0])
def test_missing_or_reused_pid_creation_time_is_not_accepted(monkeypatch,created):
    fake=SimpleNamespace(cmdline=lambda:['python','-m','uvicorn','fi_platform.application.api:app'],
                         cwd=lambda:str(launcher.ROOT),create_time=lambda:10.0,status=lambda:'running')
    monkeypatch.setattr(psutil,'Process',lambda pid:fake)
    receipt={'pids':[123],'process_created_at':{} if created is None else {'123':created}}
    assert launcher.owned_processes(receipt)==[]


def test_codespaces_origin_is_exact_and_local_default_unchanged():
    assert launcher.browser_args({},8501)==[]
    assert launcher.browser_args({'CODESPACES':'true','CODESPACE_NAME':'example-123'},8501)==[
        '--browser.serverAddress=example-123-8501.app.github.dev','--browser.serverPort=443']


@pytest.mark.parametrize('name',['host.name','host/path','host\n--server.enableCORS=false'])
def test_invalid_forwarded_hostname_is_rejected(name):
    with pytest.raises(ValueError):launcher.browser_args({'CODESPACES':'true','CODESPACE_NAME':name},8501)


def test_partial_ssh_environment_keeps_secure_defaults():
    assert launcher.browser_args({'CODESPACES':'true'},8501)==[]


def test_atomic_status_replacement(tmp_path):
    path=tmp_path/'status.json'
    launcher.atomic_json(path,{'status':'starting'})
    launcher.atomic_json(path,{'status':'healthy'})
    assert json.loads(path.read_text())=={'status':'healthy'}
    assert not path.with_suffix('.tmp').exists()


def test_active_unrelated_listener_remains_protected():
    import socket
    with socket.socket() as listener:
        if launcher.os.name!='nt':listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        listener.bind(('127.0.0.1',0));listener.listen()
        with pytest.raises(OSError):launcher.assert_port_available(listener.getsockname()[1])


def test_transient_replacement_lock_recovers(tmp_path,monkeypatch):
    path=tmp_path/'status.json';launcher.atomic_json(path,{'status':'previous'})
    original=launcher.os.replace
    calls=[]
    def locked_once(source,target):
        calls.append(1)
        if len(calls)==1:raise PermissionError('Simulated transient file lock')
        return original(source,target)
    monkeypatch.setattr(launcher.os,'replace',locked_once)
    monkeypatch.setattr(launcher.time,'sleep',lambda seconds:None)
    launcher.atomic_json(path,{'status':'healthy'})
    assert json.loads(path.read_text())=={'status':'healthy'}


def test_persistent_replacement_failure_keeps_last_good_file(tmp_path,monkeypatch):
    path=tmp_path/'status.json';launcher.atomic_json(path,{'status':'previous'})
    def always_locked(source,target):raise PermissionError('Simulated persistent file lock')
    monkeypatch.setattr(launcher.os,'replace',always_locked)
    monkeypatch.setattr(launcher.time,'sleep',lambda seconds:None)
    with pytest.raises(PermissionError):launcher.atomic_json(path,{'status':'partial'})
    assert json.loads(path.read_text())=={'status':'previous'}
