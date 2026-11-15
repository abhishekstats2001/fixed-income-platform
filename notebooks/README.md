# Jupyter walkthrough — start here

**M10 credit research:** open `09_M10_Credit_Risk_Walkthrough.ipynb` or its HTML
reading copy. Fourteen executed code cells and ten figures cover ROC/PR,
calibration, score distributions/confusion matrix, exact feature points, PD bands,
monthly defaults/losses, migration and sensitivity. Every borrower/outcome is
synthetic. Editable controls select a borrower and the training bin count.

Read [M10 methodology](../docs/m10_credit_risk.md) for formulas, maturity gaps,
class imbalance, findings and operating instructions. JSON scorecards and all
predictions are saved under `artifacts/m10_credit/study/`. The notebook recomputes
the study and verifies that the synthetic CSV and Treasury archives stay unchanged.

```powershell
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 09_M10_Credit_Risk_Walkthrough.ipynb --minimum-plots 10 --output-dir .tmp/new-m10-notebook
```


**M9 market-data exceptions:** open `08_M9_Exception_Monitoring_Walkthrough.ipynb`
or its HTML reading copy. Twelve code cells and eight figures show historical
rule counts, yearly patterns, moves, z/robust scores, repeated quotes, slope,
synthetic controls, investigation history and threshold sensitivity. Editable
controls include tenor, jump threshold and z threshold. All public cases remain
open; the resolve/reopen example uses an in-memory synthetic ledger.

The separate [exception desk](../artifacts/m9_exceptions/study/desk/exception_desk.html)
provides read-only filters and case histories. Download HTML to view locally.
[M9 methodology](../docs/m9_exception_monitoring.md) explains persistent review
commands and how to export a new desk after changes.

```powershell
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 08_M9_Exception_Monitoring_Walkthrough.ipynb --minimum-plots 8 --output-dir .tmp/new-m9-notebook
```


**M8 model validation:** open `07_M8_Model_Validation_Walkthrough.ipynb` or its
`.html` reading copy. Eleven code cells and nine figures cover numerical checks,
performance/quarterly backtests, residuals, sensitivity, data drift, conditional
calibration shifts, shadow parameters and findings. Editable controls are
`PSI_THRESHOLD`, `CONDITIONAL_SHIFT_THRESHOLD`, `WINDOW_OBSERVATIONS` and
`MINIMUM_OBSERVATIONS`. Run All recomputes the historical review.
Read [M8 methodology](../docs/m8_model_validation.md): technical code separation
is not organizational independence, and passing checks do not grant live approval.

```powershell
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 07_M8_Model_Validation_Walkthrough.ipynb --minimum-plots 9 --output-dir .tmp/new-m8-notebook
```

**M7 machine learning:** open `06_M7_Machine_Learning_Walkthrough.ipynb` or its
`.html` reading copy. Twelve code cells and ten figures cover forecast model
comparisons, classification, variance, annual stability, PCA, K-Means states,
anomaly scores/probes, feature importance, TreeSHAP and partial dependence.
Edit `STUDY_START`, `TRAIN_END`, `VALIDATION_END`, `TEST_END`, then Run All.
Read the [M7 methodology](../docs/m7_machine_learning.md), especially the reused
evaluation-period and synthetic-label limits. Negative model results are retained.

```powershell
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 06_M7_Machine_Learning_Walkthrough.ipynb --minimum-plots 10 --output-dir .tmp/new-m7-notebook
```

**M6 statistics/time series:** open `05_M6_Statistics_Time_Series_Walkthrough.ipynb`
or its `.html` reading copy. Twelve code cells and eight figures show yield
levels/changes, correlation, ACF/PACF, regression intervals, held-out RMSE,
probability calibration, rolling volatility and GARCH forecasts. Edit
`STUDY_START`, `TRAIN_END`, `VALIDATION_END` and `TEST_END`, then Run All.
Keep chronological partitions and valid source coverage. Read the
[M6 methodology](../docs/m6_statistics_time_series.md) before interpreting scores.

```powershell
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 05_M6_Statistics_Time_Series_Walkthrough.ipynb --minimum-plots 8 --output-dir .tmp/new-m6-notebook
```

**M5 market risk:** open `04_M5_Market_Risk_Walkthrough.ipynb` or its `.html`.
Eleven code cells and six figures show VaR/ES comparisons, loss distributions,
portfolio ES contributions, stress losses, rolling forecasts/exceptions and
Monte Carlo sampling error. Edit `LOOKBACK`, `CONFIDENCES`, `HORIZONS`,
`SIMULATIONS`, `SEED`, `ROLLING_SIMULATIONS` and `BACKTEST_END`, then Run All.
Read the [M5 assumptions](../docs/m5_market_risk.md): this is frozen-date
hypothetical P&L with an explicit Treasury par-to-zero shock proxy.

```powershell
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 04_M5_Market_Risk_Walkthrough.ipynb --minimum-plots 6 --output-dir .tmp/new-m5-notebook
```

**M4 interest-rate risk:** open `03_M4_Interest_Rate_Risk_Walkthrough.ipynb`
(or its `.html` reading copy). Ten code cells and five figures explain duration,
convexity, DV01, key rates, finite-difference convergence and signed bond/swap
portfolio scenarios. Edit `YIELD_RATE`, `SCENARIO_BPS` and `FD_BUMP_BPS`, then
Run All. The same project kernel below works. See the
[M4 methodology](../docs/m4_interest_rate_risk.md).

```powershell
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 03_M4_Interest_Rate_Risk_Walkthrough.ipynb --minimum-plots 5 --output-dir .tmp/new-m4-notebook
```

**M3 pricing:** open `02_M3_Pricing_Walkthrough.ipynb` (or the matching `.html`).
Ten code cells and four plots show actual-date bond cash flows, clean/dirty
prices, accrued interest, YTM round trips, the M2 research-curve bridge and basic
fixed/floating swaps. Edit its coupon/yield/curve/swap controls and Run All.
See [M3 conventions and reproduction](../docs/m3_pricing.md). Use the same kernel
and dependency setup below. The first M1/M2 notebook remains an earlier walkthrough.

**Pehle results dekho:** open `01_M1_M2_Interactive_Walkthrough.ipynb` in VS Code or
JupyterLab. All 16 code cells have been executed; tables and seven figures are saved.
Without Jupyter, open `01_M1_M2_Interactive_Walkthrough.html` in a browser. The HTML
contains the tables and embedded images; it is a reading copy, not an execution UI.

The first notebook includes the [M1/M2 closure status](../docs/m1_m2_closure_2026-11-15.md).
Its original 65-date tables remain labelled historical study evidence; the
four-date follow-up review is separately linked, with all four rejections retained.

## Isi laptop par

The project Python environment has the notebook dependencies installed. Select
the **Fixed Income Platform (Python 3.12)** kernel, or select this interpreter:

`C:\Users\Akumar\source\git-practice\fixed-income-platform\.venv\Scripts\python.exe`

In VS Code, use **Select Kernel** at the notebook's top right. If that environment
does not appear immediately, reload the notebook window and select the interpreter
directly. Use **Shift+Enter** for one cell, or **Restart Kernel → Run All** to run
the notebook from a clean state.

The `.ipynb` must stay inside the extracted project folder for recalculation.
The delivered notebook package includes its `src/`, `data/` and `artifacts/`.
Saved outputs remain readable even when a kernel is unavailable. If using only a
copied notebook with a different working directory, set `PROJECT_ROOT` in its
first code cell to the complete project directory.

## Controls

Edit the parameter cell near the top, then Run All:

```python
SELECTED_DATE = '2025-12-31'  # Also try 2020-03-16 or 2022-12-30
SHOCK_BPS = 25.0            # +25bp = +0.25 percentage point
SHOCK_TENOR_YEARS = None    # None: parallel shock; 10.0: 10Y quote only
```

Use a published day from 2010–2025. Holidays and unavailable dates are rejected
with an explanation. The real-auction section remains on its explicitly stated
2025 benchmark. Archived 65-date decisions are labeled as saved evidence, while
the selected-date fit, held-out 5Y test and shock scenario are recalculated.

The seven figure outputs show historical rates, selected inputs, the four curve
methods, held-out quote errors, shock effects, historical study results and
solver-start sensitivity. Tables show raw rates, quality findings, model
parameters, fit errors, discount factors, hypothetical present values and the
actual Treasury auction quote comparison with QuantLib.

## New machine / fresh clone

Use Python 3.12 and a virtual environment. From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-notebooks-lock.txt
.\.venv\Scripts\python.exe -m ipykernel install --user --name fi-platform --display-name "Fixed Income Platform (Python 3.12)"
.\.venv\Scripts\python.exe -m jupyterlab notebooks/01_M1_M2_Interactive_Walkthrough.ipynb
```

On Linux/macOS use `.venv/bin/python` in place of the Windows interpreter path.
The notebook adds the extracted project's `src/` to its import path. It can run
without an editable install, PostgreSQL service or an internet data download.
Installing dependencies still needs package access unless they are already cached.

Both lockfiles include the M6 statistical and M7 machine-learning dependencies. The notebook
lock additionally includes the interactive/execution packages, with platform markers for Windows
and Linux-specific dependencies.

## Reproduce the executed notebook and HTML

```powershell
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py
```

This restarts a fresh kernel using that interpreter, runs the notebook top to
bottom and replaces its saved outputs/HTML only after a successful execution.
It leaves historical input files unchanged and records their hashes, the executed
cell count, plot count and output hashes in `execution_receipt.json`.

For a separate scenario without overwriting the default notebook:

```powershell
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --date 2020-03-16 --shock-bps -25 --output-dir .tmp/walkthrough_stress
```

Notebook calculations do not start ingestion, write to the history database,
modify the 13:00 IST schedule or push anything to GitHub. This walkthrough closes
the M1/M2 presentation gap. M3 pricing and M4 rate risk now have separate
walkthroughs, M5 adds market risk, M6 statistics/time series and M7 machine
learning. M8 adds validation/monitoring and M9 adds exception investigations. M10 adds synthetic credit research. Final application/API integration remains future work.
