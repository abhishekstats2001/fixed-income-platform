"""Reproduce four-method curve comparisons from the selected historical data."""

import argparse
from datetime import date
import json
from pathlib import Path

from fi_platform.curves.service import run_comparison
from fi_platform.database import make_engine
from fi_platform.history import write_json


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("artifacts/curve_demo_m2_2026-11-15"))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    replay = json.loads((root / "artifacts/history_audit/replay_verification.json").read_text())
    report = root / Path(replay["history_report"].replace("\\", "/"))
    output = args.output if args.output.is_absolute() else root / args.output
    if output.exists():
        raise ValueError("Choose a new output directory to preserve previous curve results")
    engine = make_engine("sqlite:///" + (root / "data/history/demo.db").as_posix())
    results = []
    try:
        for day in (date(2020, 3, 16), date(2022, 12, 30), date(2025, 12, 31)):
            result = run_comparison(engine, report, day, output / str(day))
            result["output"] = str(Path(result["output"]).relative_to(root))
            results.append(result)
            print(json.dumps(result), flush=True)
        write_json(output / "summary.json", {"results": results,
            "selection": "Three preselected illustrative dates; not a full-history performance study",
            "units": "Fit errors in basis points; all curve CSV rates are decimals",
            "synthetic_conventions": True})
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
