"""Quarterly 2010-2025, held-out 5Y, and stress-date sensitivity study."""

from collections import Counter
from datetime import date
import json
from pathlib import Path
import numpy as np
from sqlalchemy import select
from fi_platform import database as db
from fi_platform.curves.service import load_curve_inputs, comparison
from fi_platform.curves.calibration import fit_parametric
from fi_platform.curves.policy import POLICY, assess, select_method
from fi_platform.history import write_json
from fi_platform.pipeline import utc_now


def main():
    root = Path(__file__).resolve().parents[1]
    out = root / "artifacts/completion/curves"
    out.mkdir(parents=True, exist_ok=True)
    engine = db.make_engine("sqlite:///" + (root / "data/history/demo.db").as_posix())
    receipt = json.loads((root / "artifacts/history_audit/replay_verification.json").read_text())
    history = root / receipt["history_report"].replace("\\", "/")
    selection = json.loads(history.read_text())
    ids = [y["dataset_id"] for y in selection["years"]]
    with engine.connect() as conn:
        dates = sorted(set(conn.execute(select(db.observations.c.observed_on).where(
            db.observations.c.dataset_id.in_(ids), db.observations.c.quality_status == "valid")).scalars()))
    quarters = {}
    for d in dates:
        quarters[(d.year, (d.month - 1)//3)] = d
    stresses = {date(2020, 3, 16), date(2022, 12, 30), date(2025, 12, 31)}
    chosen = sorted(set(quarters.values()) | stresses)
    reports = []
    grid = np.linspace(0.25, 30, 120)
    write_json(out / "policy.json", POLICY)
    for index, day in enumerate(chosen):
        destination = out / f"{day}.json"
        if destination.exists():
            reports.append(json.loads(destination.read_text()))
            continue
        inputs = load_curve_inputs(engine, history, day)
        times, rates = np.array(inputs["times"]), np.array(inputs["par_rates"])
        curves, diagnostics = comparison(times, rates)
        # Remove before bootstrap, interpolation and fitting: no held-out leakage.
        keep = times != 5.0
        held_curves, _ = comparison(times[keep], rates[keep])
        held = {m: float((c.par_yield(5.0)-rates[~keep][0])*10000) for m,c in held_curves.items()}
        sensitivity = {}
        experiments = []
        if day in stresses:
            sensitivity = {m: {"quote_zero_change_bps": 0.0, "settings_zero_change_bps": 0.0} for m in curves}
            for kind in ("parallel", "10y"):
                for sign in (-1, 1):
                    bumped = rates.copy()
                    bumped += sign*0.0001*(np.ones(len(times)) if kind == "parallel" else (times == 10))
                    new, new_details = comparison(times, bumped)
                    for m,c in new.items():
                        delta = float(np.max(np.abs(c.zero_rate(grid)-curves[m].zero_rate(grid)))*10000)
                        sensitivity[m]["quote_zero_change_bps"] = max(sensitivity[m]["quote_zero_change_bps"], delta)
                        entry = {"method":m, "experiment":f"{kind}_{sign:+d}bp", "max_zero_change_bps":delta}
                        if m in ("ns", "nss"):
                            entry["parameter_changes"] = (np.array(new_details[m]["parameters"])-diagnostics[m]["parameters"]).tolist()
                        experiments.append(entry)
            for m in ("ns", "nss"):
                for scale in (0.5, 2.0):
                    fit = fit_parametric(times, rates, m, max_evaluations=3000, tau_start_scale=scale)
                    delta = float(np.max(np.abs(fit.curve.zero_rate(grid)-curves[m].zero_rate(grid)))*10000)
                    sensitivity[m]["settings_zero_change_bps"] = max(sensitivity[m]["settings_zero_change_bps"], delta)
                    experiments.append({"method":m, "experiment":f"tau_starts_x{scale}_max_nfev3000", "max_zero_change_bps":delta,
                                        "parameter_changes":(fit.curve.parameters-np.array(diagnostics[m]["parameters"])).tolist()})
        decisions = {m:assess(diagnostics[m],held[m],sensitivity.get(m)) for m in curves}
        report = {"date":str(day), "inputs":inputs, "in_sample":diagnostics, "held_out_5y_error_bps":held,
                  "sensitivity":sensitivity,"experiments":experiments,"decisions":decisions,
                  "selected_research_method":select_method(decisions)}
        write_json(destination,report)
        reports.append(report)
        print(f"Validated {index+1}/{len(chosen)}: {day}",flush=True)
    metrics = {}
    for m in ("linear","cubic","ns","nss"):
        errors = np.array([r["held_out_5y_error_bps"][m] for r in reports])
        metrics[m] = {"held_out_5y_rmse_bps":float(np.sqrt(np.mean(errors**2))),
                      "held_out_5y_max_abs_bps":float(np.max(np.abs(errors))),
                      "decision_counts":dict(Counter(r["decisions"][m]["status"] for r in reports)),
                      "review_reasons":dict(Counter(reason for r in reports for reason in r["decisions"][m]["reasons"]))}
    write_json(out/"summary.json", {"created_at":utc_now().isoformat(),"dates":len(reports),"quarter_ends":len(quarters),
        "stress_dates":[str(d) for d in sorted(stresses)],"policy":POLICY,"metrics":metrics,
        "selection_counts":dict(Counter(r["selected_research_method"] or "none" for r in reports)),
        "scope":"64 quarter ends plus March 2020 stress; cross-sectional held-out 5Y, not future-return forecasting",
        "limitations":["Sparse quotes and synthetic coupon assumptions remain.","Sensitivity sampled on three regimes, not every historical day.",
                       "Policy thresholds are declared research tolerances, not regulatory standards.","No live-pricing approval."]})
    print(json.dumps(metrics,indent=2))


if __name__ == "__main__":
    main()
