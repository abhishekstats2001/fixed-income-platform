"""Run an offline real-data demonstration and verify idempotent storage."""

import json
from pathlib import Path
import platform
from uuid import uuid4

from fi_platform.database import initialise, make_engine
from fi_platform.pipeline import ingest, summary, utc_now
from fi_platform.reporting import export_dataset
from fi_platform.treasury import source_url


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    sample = root / "data/examples/treasury_2025.xml"
    output = root / "artifacts" / ("demo_" + str(uuid4())[:8])
    output.mkdir(parents=True)
    engine = make_engine("sqlite:///" + (output / "demo.db").as_posix())
    try:
        initialise(engine)
        first = ingest(engine, sample.read_bytes(), source_url(2025), output / "data", expected_year=2025)
        before = summary(engine)
        replay = ingest(engine, sample.read_bytes(), source_url(2025), output / "data", expected_year=2025)
        after = summary(engine)
        assert before["counts"]["observations"] == after["counts"]["observations"]
        assert after["counts"]["dataset_versions"] == 1
        assert replay["status"] == "replayed"
        paths = export_dataset(engine, first["dataset_id"], output / "exports")
        evidence = {"verified_at_utc": utc_now().isoformat(), "python": platform.python_version(),
                    "backend": "SQLite", "first_run": first, "replay": replay,
                    "database_summary": after, "replay_preserved_observation_count": True,
                    "exports": {key: str(Path(path).relative_to(root)) for key, path in paths.items()},
                    "limitations": ["PostgreSQL integration has not been executed locally.",
                        "No verified full-year publication calendar was supplied; full-date coverage is not certified.",
                        "Repeated-value flags are review candidates, not confirmed stale market data."]}
        (output / "verification.json").write_text(json.dumps(evidence, indent=2, default=str), encoding="utf-8")
        print(json.dumps(evidence, indent=2, default=str))
        print(f"Evidence directory: {output}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
