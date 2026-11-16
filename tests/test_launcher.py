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


@pytest.mark.parametrize('name',['','host/path','host\n--server.enableCORS=false'])
def test_invalid_forwarded_hostname_is_rejected(name):
    with pytest.raises(ValueError):launcher.browser_args({'CODESPACES':'true','CODESPACE_NAME':name},8501)


def test_atomic_status_replacement(tmp_path):
    path=tmp_path/'status.json'
    launcher.atomic_json(path,{'status':'starting'})
    launcher.atomic_json(path,{'status':'healthy'})
    assert json.loads(path.read_text())=={'status':'healthy'}
    assert not path.with_suffix('.tmp').exists()
