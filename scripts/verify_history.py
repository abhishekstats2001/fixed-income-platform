"""Replay all cached years, verify counts, then reproduce the reference audit offline."""

from pathlib import Path

from fi_platform.coverage import audit_history
from fi_platform.database import initialise, make_engine
from fi_platform.history import backfill, write_json
from fi_platform.pipeline import summary, utc_now


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    history_root = root / "data/history"
    engine = make_engine("sqlite:///" + (history_root / "demo.db").as_posix())
    def no_network(year):
        raise RuntimeError("Offline verification requires all annual cache files")
    try:
        initialise(engine)
        before = summary(engine)["counts"]
        result = backfill(engine, history_root, 2010, 2025, fetcher=no_network)
        if result["status"] != "complete":
            raise RuntimeError("Incomplete cached history; see backfill report")
        after = summary(engine)["counts"]
        if before["observations"] != after["observations"] or before["dataset_versions"] != after["dataset_versions"]:
            raise AssertionError("Replay changed stored data/version counts")
        if not all(year["status"] == "replayed" and year["from_cache"] for year in result["years"]):
            raise AssertionError("Expected cached replay for all sixteen years")
        audit = audit_history(engine, Path(result["report_path"]), root / "data/reference/fred_2010_2025.csv",
                              root / "data/reference/fred_2010_2025.json", root / "artifacts/history_audit")
        evidence = {"verified_at_utc": utc_now().isoformat(), "before": before, "after": after,
                    "all_years_replayed_from_cache": True, "history_report": str(Path(result["report_path"]).relative_to(root)),
                    "selected_observations": audit["observations"], "matched_reference_values": audit["comparable_pairs"],
                    "reference_status": audit["status"]}
        write_json(root / "artifacts/history_audit/replay_verification.json", evidence)
        print(evidence)
        if audit["status"] != "consistent_with_reference":
            raise RuntimeError("History requires review; inspect audit discrepancies")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
