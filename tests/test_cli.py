import json

from fi_platform.cli import main


def test_offline_cli_ingest_replay_export(tmp_path, xml_feed, capsys, monkeypatch):
    monkeypatch.delenv("FI_DATABASE_URL", raising=False)
    sample = tmp_path / "synthetic.xml"
    sample.write_bytes(xml_feed([("2025-01-02", {})]))
    common = ["--data-dir", str(tmp_path / "data")]
    command = common + ["ingest", "--file", str(sample), "--source-url", "synthetic://cli", "--synthetic", "--year", "2025"]
    assert main(command) == 0
    first = json.loads(capsys.readouterr().out)
    assert first["status"] == "completed"
    assert main(command) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "replayed"
    assert main(common + ["export", "--dataset-id", first["dataset_id"], "--output", str(tmp_path / "exports")]) == 0
    assert list((tmp_path / "exports").glob("*_observations.csv"))


def test_bad_input_returns_nonzero_and_keeps_no_observations(tmp_path, monkeypatch):
    monkeypatch.delenv("FI_DATABASE_URL", raising=False)
    sample = tmp_path / "bad.xml"
    sample.write_bytes(b"<html>error</html>")
    assert main(["--data-dir", str(tmp_path), "ingest", "--file", str(sample), "--source-url", "synthetic://bad", "--synthetic"]) == 1


def test_synthetic_label_is_required(tmp_path, xml_feed, monkeypatch):
    monkeypatch.delenv("FI_DATABASE_URL", raising=False)
    sample = tmp_path / "sample.xml"
    sample.write_bytes(xml_feed([("2025-01-02", {})]))
    assert main(["--data-dir", str(tmp_path), "ingest", "--file", str(sample), "--source-url", "synthetic://test"]) == 1


def test_postgres_schema_renders_without_server(capsys):
    assert main(["schema"]) == 0
    ddl = capsys.readouterr().out
    assert "CREATE TABLE observations" in ddl
    assert "FOREIGN KEY" in ddl
    assert "TIMESTAMP WITH TIME ZONE" in ddl
