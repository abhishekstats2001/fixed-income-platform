"""Database-to-curve research workflow, numerical outputs and standalone figures."""

import csv
from datetime import date
import hashlib
import json
from pathlib import Path
import platform

import numpy as np
import scipy
from sqlalchemy import select
from sqlalchemy.engine import Engine

from fi_platform import __version__, database as db
from fi_platform.domain import DataError, TENORS
from fi_platform.history import write_json
from fi_platform.pipeline import utc_now
from fi_platform.curves.calibration import bootstrap_par, fit_parametric
from fi_platform.curves.models import InterpolatedCurve

CONVENTIONS = {
    "instrument_type": "synthetic unit-par fixed-coupon instruments; not observed security prices",
    "input_rates": "decimal annual Treasury par quotes used as idealised par coupon rates",
    "time_basis": "idealised year fractions = tenor_months / 12; no actual settlement/calendar",
    "coupon_schedule": "semiannual with final stub; <=6M is one simple-accrual payment",
    "bootstrap_gap_fill": "linear interpolation of par quotes onto semiannual maturities",
    "interpolation_variable": "continuous zero rates derived from bootstrapped discount factors",
    "short_end_interpolation": "flat zero rate from t=0 to the first 3M node",
    "cubic_boundary": "natural spline; second derivative zero at first/last positive nodes",
    "zero_compounding": "continuous", "spot_display_compounding": "nominal semiannual",
    "forward_compounding": "continuous, finite 3M interval",
    "extrapolation": "disabled after final supplied maturity",
    "parametric_objective": "equal-weight original par-quote residuals in basis points",
}


def load_curve_inputs(engine: Engine, history_report: Path, observed_on: date) -> dict:
    report = json.loads(history_report.read_text(encoding="utf-8"))
    if report.get("status") != "complete":
        raise DataError("A complete history selection is required")
    matches = [entry for entry in report.get("years", []) if entry["year"] == observed_on.year]
    if len(matches) != 1 or matches[0].get("status") not in {"completed", "replayed"}:
        raise DataError("History must select exactly one successful dataset for the requested year")
    dataset_id = matches[0]["dataset_id"]
    with engine.connect() as conn:
        dataset = conn.execute(select(db.datasets).where(db.datasets.c.dataset_id == dataset_id)).mappings().one_or_none()
        if dataset is None or dataset["is_synthetic"] or dataset["source_id"] != "us_treasury_par" or dataset["expected_year"] != observed_on.year:
            raise DataError("Selected dataset has incompatible source/year metadata")
        rows = list(conn.execute(select(db.observations, db.series.c.tenor_months, db.series.c.quote_type,
                           db.series.c.normalised_unit).join(db.series, db.observations.c.series_id == db.series.c.series_id)
                           .where(db.observations.c.dataset_id == dataset_id, db.observations.c.observed_on == observed_on)
                           .order_by(db.series.c.tenor_months)).mappings())
        findings = [dict(row) for row in conn.execute(select(db.findings).where(
            db.findings.c.dataset_id == dataset_id, db.findings.c.observed_on == observed_on)).mappings()]
    if len(rows) != len(TENORS) or {row["tenor_months"] for row in rows} != set(TENORS.values()):
        raise DataError("Requested date does not have the ten required tenor records")
    if any(row["rate"] is None or row["quality_status"] != "valid" for row in rows):
        raise DataError("Curve input has missing/quarantined rates; no silent fill is allowed")
    if any(row["quote_type"] != "par_yield" or row["normalised_unit"] != "decimal" for row in rows):
        raise DataError("Expected decimal par-yield quotes")
    return {"date": str(observed_on), "dataset_id": dataset_id, "raw_sha256": dataset["raw_sha256"],
            "history_report_id": report["report_id"], "times": [row["tenor_months"] / 12 for row in rows],
            "par_rates": [row["rate"] for row in rows], "input_quality_findings": findings}


def comparison(times, rates) -> tuple[dict, dict]:
    bootstrap = bootstrap_par(times, rates)
    curves = {method: InterpolatedCurve(bootstrap.times, bootstrap.discounts, method) for method in ("linear", "cubic")}
    diagnostics = {}
    for family in ("ns", "nss"):
        fitted = fit_parametric(times, rates, family)
        curves[family], diagnostics[family] = fitted.curve, fitted.diagnostics
    for method in ("linear", "cubic"):
        residual = np.array([curves[method].par_yield(float(t)) for t in times]) - rates
        diagnostics[method] = {"method": method, "rmse_bps": float(np.sqrt(np.mean((residual * 10000) ** 2))),
            "max_abs_error_bps": float(np.max(np.abs(residual)) * 10000), "bootstrap_nodes": len(bootstrap.times),
            "note": "In-sample node repricing follows construction; this is not evidence of superior out-of-sample accuracy."}
    for method, curve in curves.items():
        fine = np.linspace(0, curve.max_time, 1201)
        discounts = np.asarray(curve.discount(fine))
        forwards = np.asarray(curve.forward_rate(fine[:-1], fine[1:]))
        diagnostics[method].update({"discount_at_zero": curve.discount(0), "min_discount": float(discounts.min()),
            "max_discount": float(discounts.max()), "all_sampled_discounts_positive": bool(np.all(discounts > 0)),
            "minimum_sampled_forward_cc": float(forwards.min()), "maximum_sampled_forward_cc": float(forwards.max()),
            "negative_forward_intervals": int(np.sum(forwards < 0)),
            "minimum_forward_within_quote_support_cc": float(forwards[fine[:-1] >= float(times[0])].min()),
            "maximum_adjacent_forward_change_bps": float(np.max(np.abs(np.diff(forwards))) * 10000),
            "diagnostic_grid_intervals": 1200,
            "arbitrage_free_certified": False})
        flags = []
        if diagnostics[method].get("parameter_at_bound"):
            flags.append("calibrated_parameter_at_bound")
        if diagnostics[method].get("weak_identification_warning"):
            flags.append("poorly_conditioned_parameter_fit")
        if np.any(forwards < 0):
            flags.append("negative_implied_forwards_require_contextual_review_not_automatic_arbitrage_failure")
        diagnostics[method]["review_flags"] = flags
    return curves, diagnostics


def save_figure(curves: dict, inputs: dict, output: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    grid = np.linspace(0.25, 30, 300)
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
    colours = {"linear": "#1874a5", "cubic": "#b06010", "ns": "#16816a", "nss": "#7046ad"}
    for method, curve in curves.items():
        label = method.upper()
        colour = colours[method]
        axes[0, 0].plot(grid, [curve.par_yield(t) * 100 for t in grid], label=label, color=colour)
        axes[0, 1].plot(grid, np.asarray(curve.zero_rate(grid)) * 100, label=label, color=colour)
        axes[1, 0].plot(grid, curve.discount(grid), label=label, color=colour)
        short_grid = grid[grid <= 29.75]
        axes[1, 1].plot(short_grid, np.asarray(curve.forward_rate(short_grid, short_grid + 0.25)) * 100, label=label, color=colour)
    axes[0, 0].scatter(inputs["times"], np.asarray(inputs["par_rates"]) * 100, color="#1e293b", marker="o", s=20, label="Input par quotes", zorder=4)
    titles = ["Par yield (%)", "Continuous zero / spot rate (%)", "Discount factor", "3-month continuous forward (%)"]
    for ax, title in zip(axes.flat, titles):
        ax.set_title(title)
        ax.set_xlabel("Maturity / forward start (idealised years)")
        ax.grid(alpha=0.18)
        ax.legend(fontsize=8)
    fig.suptitle(f"Research curve comparison | {inputs['date']}\nSynthetic coupon conventions; not a market OIS discount curve", fontsize=13)
    fig.savefig(output / "curve_comparison.png", dpi=160)
    fig.savefig(output / "curve_comparison.pdf")
    plt.close(fig)


def run_comparison(engine: Engine, history_report: Path, observed_on: date, output: Path) -> dict:
    if output.exists() and any(output.iterdir()):
        raise ValueError("Curve output directory must be new or empty to preserve prior runs")
    inputs = load_curve_inputs(engine, history_report, observed_on)
    curves, diagnostics = comparison(np.array(inputs["times"]), np.array(inputs["par_rates"]))
    output.mkdir(parents=True, exist_ok=True)
    report = {"created_at_utc": utc_now().isoformat(), "package_version": __version__,
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
        "inputs": inputs, "conventions": CONVENTIONS, "methods": diagnostics,
        "status": "completed_with_review_flags" if any(v["review_flags"] for v in diagnostics.values()) else "completed",
        "approved_for_live_pricing": False,
        "methodology_version": "synthetic-par-curves-v1", "input_hash": hashlib.sha256(json.dumps(inputs, default=str, sort_keys=True).encode()).hexdigest(),
        "limitations": ["Published Treasury par yields are not individual-security prices or OIS quotes.",
            "Synthetic coupon schedules omit actual settlement/day-count/business-day conventions.",
            "Linear/cubic methods depend on interpolated par quotes at unobserved semiannual maturities.",
            "NS/NSS calibration is bounded multistart local optimisation; parameters may be weakly identified.",
            "Positive discount factors and in-sample fit do not certify absence of arbitrage.",
            "No out-of-sample superiority or agreement with an actual OIS/swap curve is claimed."]}
    with (output / "curve_nodes.csv").open("w", newline="", encoding="utf-8") as file:
        columns = ["method", "maturity_years", "discount_factor", "zero_rate_cc", "spot_rate_semiannual", "par_rate", "forward_next_3m_cc"]
        writer = csv.DictWriter(file, columns)
        writer.writeheader()
        for method, curve in curves.items():
            for t in np.arange(0.25, 30.01, 0.25):
                writer.writerow({"method": method, "maturity_years": t, "discount_factor": curve.discount(t),
                    "zero_rate_cc": curve.zero_rate(t), "spot_rate_semiannual": curve.spot_semiannual(t),
                    "par_rate": curve.par_yield(t), "forward_next_3m_cc": curve.forward_rate(t, t + 0.25) if t <= 29.75 else None})
    with (output / "quote_repricing.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, ["method", "maturity_years", "input_par_rate", "model_par_rate", "error_bps"])
        writer.writeheader()
        for method, curve in curves.items():
            for t, rate in zip(inputs["times"], inputs["par_rates"]):
                fitted = curve.par_yield(t)
                writer.writerow({"method": method, "maturity_years": t, "input_par_rate": rate,
                                 "model_par_rate": fitted, "error_bps": (fitted - rate) * 10000})
    save_figure(curves, inputs, output)
    write_json(output / "calibration_report.json", report)
    return {"date": inputs["date"], "output": str(output), "dataset_id": inputs["dataset_id"],
            "rmse_bps": {method: details["rmse_bps"] for method, details in diagnostics.items()},
            "status": report["status"], "review_flags": {method: details["review_flags"] for method, details in diagnostics.items() if details["review_flags"]}}
