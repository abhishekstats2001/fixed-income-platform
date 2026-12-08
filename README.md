# Fixed Income Quantitative Risk & Model Validation Platform

<!-- LEARNING_GUIDES_START -->
## Learn the whole project: notebook + detailed PDF

**Start here:** each milestone and upgrade phase now has its own Hinglish learning
companion. Open a notebook, then its **PDF** in the same row. The guide explains
every notebook code line, selected important source functions, saved tables/graphs,
financial interpretation, interview answers and exercises. **17 separate guides**
cover M1-M10 and Phase 0-6; M1/M2 have separate PDFs for their shared notebook.

| Milestone / phase | Original evidence | Learning PDF | GitHub reading copy |
|---|---|---|---|
| **M1** - Public data, quality checks aur SQL lineage | [Notebook](notebooks/01_M1_M2_Interactive_Walkthrough.ipynb) | [PDF](notebooks/01_M1_Learning_Guide.pdf) | [Read online](docs/notebook_learning/01_M1_Learning_Guide.md) |
| **M2** - Par yields se research yield curves | [Notebook](notebooks/01_M1_M2_Interactive_Walkthrough.ipynb) | [PDF](notebooks/01_M2_Learning_Guide.pdf) | [Read online](docs/notebook_learning/01_M2_Learning_Guide.md) |
| **M3** - Dated bonds, clean/dirty price, YTM aur swaps | [Notebook](notebooks/02_M3_Pricing_Walkthrough.ipynb) | [PDF](notebooks/02_M3_Learning_Guide.pdf) | [Read online](docs/notebook_learning/02_M3_Learning_Guide.md) |
| **M4** - Duration, convexity, DV01 aur portfolio shocks | [Notebook](notebooks/03_M4_Interest_Rate_Risk_Walkthrough.ipynb) | [PDF](notebooks/03_M4_Learning_Guide.pdf) | [Read online](docs/notebook_learning/03_M4_Learning_Guide.md) |
| **M5** - Loss distributions, VaR, Expected Shortfall aur backtesting | [Notebook](notebooks/04_M5_Market_Risk_Walkthrough.ipynb) | [PDF](notebooks/04_M5_Learning_Guide.pdf) | [Read online](docs/notebook_learning/04_M5_Learning_Guide.md) |
| **M6** - Statistics, chronological forecasts aur conditional volatility | [Notebook](notebooks/05_M6_Statistics_Time_Series_Walkthrough.ipynb) | [PDF](notebooks/05_M6_Learning_Guide.pdf) | [Read online](docs/notebook_learning/05_M6_Learning_Guide.md) |
| **M7** - Machine learning, baseline discipline aur explainability | [Notebook](notebooks/06_M7_Machine_Learning_Walkthrough.ipynb) | [PDF](notebooks/06_M7_Learning_Guide.pdf) | [Read online](docs/notebook_learning/06_M7_Learning_Guide.md) |
| **M8** - Model challenge, residuals, drift aur governance | [Notebook](notebooks/07_M8_Model_Validation_Walkthrough.ipynb) | [PDF](notebooks/07_M8_Learning_Guide.pdf) | [Read online](docs/notebook_learning/07_M8_Learning_Guide.md) |
| **M9** - Market-data exceptions aur investigation history | [Notebook](notebooks/08_M9_Exception_Monitoring_Walkthrough.ipynb) | [PDF](notebooks/08_M9_Learning_Guide.pdf) | [Read online](docs/notebook_learning/08_M9_Learning_Guide.md) |
| **M10** - Synthetic credit scorecard, PD/LGD/EAD aur migration | [Notebook](notebooks/09_M10_Credit_Risk_Walkthrough.ipynb) | [PDF](notebooks/09_M10_Learning_Guide.pdf) | [Read online](docs/notebook_learning/09_M10_Learning_Guide.md) |
| **Phase 0** - Existing repository audit aur upgrade design | [Audit](docs/upgrade_gap_assessment.md) | [PDF](notebooks/00_Phase0_Learning_Guide.pdf) | [Read online](docs/notebook_learning/00_Phase0_Learning_Guide.md) |
| **Phase 1** - Vasicek, CIR aur Hull-White short-rate models | [Notebook](notebooks/10_Phase1_Short_Rate_Models.ipynb) | [PDF](notebooks/10_Phase1_Learning_Guide.pdf) | [Read online](docs/notebook_learning/10_Phase1_Learning_Guide.md) |
| **Phase 2** - Options, numerical pricing aur volatility surfaces | [Notebook](notebooks/11_Phase2_Derivatives.ipynb) | [PDF](notebooks/11_Phase2_Learning_Guide.pdf) | [Read online](docs/notebook_learning/11_Phase2_Learning_Guide.md) |
| **Phase 3** - Nonlinear option portfolios, P/Q risk aur model challenge | [Notebook](notebooks/12_Phase3_Portfolio_Risk.ipynb) | [PDF](notebooks/12_Phase3_Learning_Guide.pdf) | [Read online](docs/notebook_learning/12_Phase3_Learning_Guide.md) |
| **Phase 4** - API, dashboard, persisted runs aur reproducible execution | [Notebook](notebooks/13_Phase4_Model_Application.ipynb) | [PDF](notebooks/13_Phase4_Learning_Guide.pdf) | [Read online](docs/notebook_learning/13_Phase4_Learning_Guide.md) |
| **Phase 5** - Walk-forward selection aur separated credit calibration | [Notebook](notebooks/14_Phase5_Walk_Forward.ipynb) | [PDF](notebooks/14_Phase5_Learning_Guide.pdf) | [Read online](docs/notebook_learning/14_Phase5_Learning_Guide.md) |
| **Phase 6** - Final evidence, independent demo aur interview defence | [Notebook](notebooks/15_Phase6_Interview_and_Evidence.ipynb) | [PDF](notebooks/15_Phase6_Learning_Guide.pdf) | [Read online](docs/notebook_learning/15_Phase6_Learning_Guide.md) |

[How to study / complete library](notebooks/00_START_HERE.md) |
[Existing end-to-end overview](docs/project_walkthrough_hinglish.md) |
[Interview route](docs/upgrade_interview_walkthrough.md)

The PDFs are static documents and do not need a running dashboard or Codespace.
Original executed notebooks remain unchanged. M7/M8 legacy results and the later
stable pipeline/Phase 5 policy are labelled separately. Phase 0 was an audit and
has no original notebook. Matching HTML companions are in `notebooks/`; download
them to open in a browser, since GitHub normally displays HTML source.
<!-- LEARNING_GUIDES_END -->

## Automatic Treasury research

Daily ingestion now feeds versioned statistical/ML retraining when verified data
changes. Research validation and holdout gates retain the last successful version
on failure. In the dashboard open **Walk-forward research -> Latest automatic
Treasury research -> Refresh automatic research from GitHub**. This downloads
verified cloud results; it does not train models in your browser.

[How it works, exact dashboard steps and limitations](docs/automatic_treasury_research.md).
GitHub run history: **Actions -> Automatic Treasury research**. Permanent results:
**operations-data branch -> research**. Credit and Q option/rate calibration need
other inputs and are not automatically trained on Treasury yields.

## Open the interactive dashboard

### [Open dashboard workspace](https://github.com/codespaces/fixed-income-platform-jj4q7rp7xqpqhq76j)

[Direct dashboard — when running](https://fixed-income-platform-jj4q7rp7xqpqhq76j-8501.app.github.dev) · [Dashboard help](docs/github_dashboard.md) · [Jupyter notebooks](notebooks)

Open the workspace in the browser where you are signed in as **abhishekstats2001**.
This opens/resumes the existing cloud workspace. Once it is ready, select
**Ports → 8501 / Fixed Income Dashboard → Open in Browser** to open the dashboard.
The project is also configured to open port 8501 when it is forwarded automatically.
Keep port visibility **Private**. The dashboard is available while its Codespace
is running; the direct link above is a shortcut for an already-running session.

[![Dashboard preview: click to open the dashboard workspace](artifacts/remediation/dashboard_overview.png)](https://github.com/codespaces/fixed-income-platform-jj4q7rp7xqpqhq76j)

*This image is a static preview; click it or the main link above to open the
workspace, then its dashboard port. Alongside M1–M10, the sidebar now includes
**Short-rate models**, **Derivatives lab** and **Model portfolio risk**, with
saved baselines, editable study controls, graphs and persistent run history.*

For a first setup only, [create a new Codespace](https://codespaces.new/abhishekstats2001/fixed-income-platform?quickstart=1).
Read the [launch and usage guide](docs/github_dashboard.md) before creating another instance.

## Final model-development upgrade: Phase 6

Open **Project evidence** in the dashboard sidebar for the complete capability
map, exact source/test references and validation boundaries. The final interview
notebook derives small examples independently and shows both numerical results
and limitations. Research delivery is distinct from live-use approval.

[Final acceptance report](docs/upgrade_phase6_report.md) ·
[Capability and evidence matrix](docs/upgrade_capability_matrix.md) ·
[Interview walkthrough](docs/upgrade_interview_walkthrough.md) ·
[Executed interview notebook](notebooks/15_Phase6_Interview_and_Evidence.ipynb) ·
[Notebook HTML](notebooks/15_Phase6_Interview_and_Evidence.html) ·
[Limitations](docs/upgrade_limitations.md) ·
[Reproduce the release](docs/upgrade_reproduction.md)

[![Project evidence workspace](artifacts/upgrade_phase6_2026-11-17/browser/dashboard_project_evidence.png)](https://github.com/codespaces/fixed-income-platform-jj4q7rp7xqpqhq76j)

## Phase 5 chronological research

Open **Walk-forward research** in the dashboard sidebar. Compare five chronological
evaluation blocks, see why candidates did or did not earn baseline promotion,
and inspect the separate synthetic credit selection/calibration cohorts.
The declared policy retained all three forecast baselines; complex models remain
research challengers. Previously inspected history is explicitly labelled.

[Phase 5 results and evidence](docs/upgrade_phase5_report.md) ·
[Walk-forward learning chapter](docs/model_development_learning_guide/12_walk_forward_and_credit_calibration.md) ·
[Executed notebook: 8 plots](notebooks/14_Phase5_Walk_Forward.ipynb) ·
[Standalone notebook HTML](notebooks/14_Phase5_Walk_Forward.html)

[![Walk-forward research preview](artifacts/upgrade_phase5_2026-11-17/browser/dashboard_walk_forward.png)](https://github.com/codespaces/fixed-income-platform-jj4q7rp7xqpqhq76j)

## Phase 4 application foundation

The Phase 1–3 engines are now integrated with typed authenticated API requests,
schema-v3 SQLite/PostgreSQL run metadata and three interactive workspaces.
Select **Run and save study**, then reopen it using **Result to display**.
New calculations preserve earlier results; reports and downloads carry hashes.

[Phase 4 scope and evidence](docs/upgrade_phase4_report.md) ·
[Application engineering chapter](docs/model_development_learning_guide/11_model_application_engineering.md) ·
[Executed application notebook](notebooks/13_Phase4_Model_Application.ipynb) ·
[Standalone notebook HTML](notebooks/13_Phase4_Model_Application.html)

[![Model portfolio risk workspace preview](artifacts/upgrade_phase4_2026-11-17/browser/dashboard_portfolio_risk.png)](https://github.com/codespaces/fixed-income-platform-jj4q7rp7xqpqhq76j)

This is a private, bounded synthetic research application. Archived numerical
references validate their stated baseline inputs; they do not automatically
certify every new parameter choice. Phase 5 evidence and the Phase 6 consolidated
upgrade acceptance are linked above; all live-use restrictions remain explicit.

## Phase 3 foundation

Supported Phase 1 models and Phase 2 rate options now connect to full portfolio
repricing, curve/volatility/state sensitivities, stress scenarios, physical-factor
VaR/ES, lagged replay and model validation. Read the
[scope, support matrix and evidence report](docs/upgrade_phase3_report.md), open the
[eleven-plot portfolio risk notebook](notebooks/12_Phase3_Portfolio_Risk.ipynb), or
download its [standalone HTML](notebooks/12_Phase3_Portfolio_Risk.html).

```text
fi-data model-risk --request config/model_risk/synthetic_study.json --output artifacts/my_model_risk
python scripts/verify_model_risk.py --output artifacts/my_model_risk_validation
```

The examples are synthetic frozen-date research. New-model SQL/API/dashboard
integration is delivered in **Phase 4** above. CIR option MC uncertainty is reported separately and is not
silently used as deterministic portfolio VaR. Learn the details in chapters
[09](docs/model_development_learning_guide/09_portfolio_revaluation_and_risk.md) and
[10](docs/model_development_learning_guide/10_numerical_validation_and_governance.md).

## Phase 2 foundation

Phase 2 adds Black-Scholes/Black-76, Greeks and implied volatility, CRR early
exercise, variance-reduced Monte Carlo, dated rate options using the Phase 1 models,
and a research volatility surface. Read the [scope/evidence/limitations report](docs/upgrade_phase2_report.md)
and open the [nine-plot derivatives notebook](notebooks/11_Phase2_Derivatives.ipynb)
or its [standalone HTML](notebooks/11_Phase2_Derivatives.html).

```text
fi-data derivatives --request config/options/synthetic_study.json --output artifacts/my_derivatives_study
python scripts/verify_derivatives.py --output artifacts/my_derivatives_validation
```

Use fresh output directories. Supported portfolio integration is delivered in
Phase 3; new-model application controls are delivered in Phase 4. Synthetic research is not
production approval.

### Phase 1 foundation

The new stochastic-rate/derivatives upgrade has a
[source-backed gap assessment](docs/upgrade_gap_assessment.md),
[file-wise implementation plan](docs/upgrade_implementation_plan.md) and
[learning curriculum](docs/model_development_learning_guide/README.md).
Phase 0's historical audit is preserved. Phase 1 adds own Vasicek, CIR and
Hull-White short-rate models, explicit P/Q estimation/calibration, independent
technical references and synthetic comparison evidence. Read the
[Phase 1 report and limitations](docs/upgrade_phase1_report.md) and open the
[executed notebook with eight plots](notebooks/10_Phase1_Short_Rate_Models.ipynb)
or download its [standalone HTML](notebooks/10_Phase1_Short_Rate_Models.html).
Existing M1-M10 functionality remains preserved. New models are available through
Python/CLI/notebooks and the Phase 4 application; Phase 2 supplies instrument-level rate options.

```text
fi-data short-rates --request config/short_rates/synthetic_study.json --output artifacts/my_short_rate_study
python scripts/verify_short_rates.py --output artifacts/my_short_rate_validation
```

Use a new output directory on every run. Examples are synthetic research, not
live-market calibration or production approval.

## Current application — release 0.13.0

The FastAPI/Streamlit research application now connects all ten modules. Start at
[application setup and API contracts](docs/application.md), [as-built architecture](docs/architecture.md),
[technical report](docs/technical_report.md), [audit remediation/acceptance matrix](docs/remediation.md)
and [interview walkthrough](docs/interview_guide.md).

For completion against the **original master specification**, use the
[requirement/evidence map](docs/original_scope_acceptance.md),
[calculation-level validation register](docs/numerical_validation_register.md),
[worked Hinglish walkthrough](docs/project_walkthrough_hinglish.md) and
[latest closure report](docs/original_scope_closure_2026-11-16.md).
CI verifies the map against actual executed tests and benchmark receipts;
file presence alone is not treated as validation or production approval.

```text
python -m pip install --require-hashes -r requirements-app-lock.txt
python -m pip install --no-build-isolation --no-deps -e .
python scripts/start_platform.py
```

Open http://127.0.0.1:8501. The application displays research-only approval status,
selected data provenance, curve rejections and model limitations. The measured
LightGBM arithmetic issue is repaired by a versioned feature contract; the new
validation-selected mean model is XGBoost, with a separate exported-tree reference.
Neither arithmetic success nor a dashboard establishes forecasting alpha or live
approval. Historical M1–M10 notebooks/reports below remain preserved evidence.

## Start here: visible results and Jupyter walkthrough

**All ten research modules and the application/API integration are implemented within their documented research scope. External validation and production approval are not established.**
Open the [M10 notebook](notebooks/09_M10_Credit_Risk_Walkthrough.ipynb) or
[HTML reading copy](notebooks/09_M10_Credit_Risk_Walkthrough.html): PD/LGD/EAD,
expected loss, an additive logistic scorecard, classification, ROC/PR/calibration,
monthly backtests and rating migration. Fourteen code cells and ten figures are
executed. **Every credit borrower, rating and outcome is synthetic.** Read
[M10 methodology](docs/m10_credit_risk.md) and the
[populated validation report](artifacts/m10_credit/study/validation_report.md).
No actual lending suitability or live approval is claimed.

The [M9 notebook](notebooks/08_M9_Exception_Monitoring_Walkthrough.ipynb) and
[HTML](notebooks/08_M9_Exception_Monitoring_Walkthrough.html) retain configurable
exception rules and investigation examples. Its
[read-only desk](artifacts/m9_exceptions/study/desk/exception_desk.html) provides
case filters and histories; [review instructions](docs/m9_exception_monitoring.md)
explain persistent ledger updates and fresh exports.

The [M8 notebook](notebooks/07_M8_Model_Validation_Walkthrough.ipynb) and
[HTML](notebooks/07_M8_Model_Validation_Walkthrough.html) retain model records,
separate references, sensitivities, backtests, monitoring and findings.
Its [limitations](docs/m8_model_validation.md), including no organizational
independence or live approval, remain applicable.

The [M7 notebook](notebooks/06_M7_Machine_Learning_Walkthrough.ipynb) and
[HTML](notebooks/06_M7_Machine_Learning_Walkthrough.html) retain the ML comparison,
PCA, states, anomaly probes, SHAP and partial dependence. Its
[limitations](docs/m7_machine_learning.md) remain applicable.

The [M6 statistics notebook](notebooks/05_M6_Statistics_Time_Series_Walkthrough.ipynb)
and [HTML](notebooks/05_M6_Statistics_Time_Series_Walkthrough.html) retain the
regression, ADF/KPSS, ARIMA/GARCH and chronological forecasting study.
Its [methodology](docs/m6_statistics_time_series.md) remains applicable.

The [M5 market-risk notebook](notebooks/04_M5_Market_Risk_Walkthrough.ipynb)
and [HTML](notebooks/04_M5_Market_Risk_Walkthrough.html) remain available, with
Historical/Parametric/Monte Carlo VaR and ES, stress and rolling backtests.
Its [assumptions](docs/m5_market_risk.md) remain applicable.

The [M4 rate-risk notebook](notebooks/03_M4_Interest_Rate_Risk_Walkthrough.ipynb)
and [HTML](notebooks/03_M4_Interest_Rate_Risk_Walkthrough.html) cover duration,
convexity, DV01, key rates and curve scenarios. Its
[methodology](docs/m4_interest_rate_risk.md) remains applicable.

The earlier [M3 pricing notebook](notebooks/02_M3_Pricing_Walkthrough.ipynb)
and [HTML](notebooks/02_M3_Pricing_Walkthrough.html) cover cash flows, prices,
YTM and swaps. Its [methodology](docs/m3_pricing.md) remains applicable.

Open [the executed notebook](notebooks/01_M1_M2_Interactive_Walkthrough.ipynb)
to see saved tables and seven figures immediately. It imports the tested project
engine, loads the database read-only and lets you change the date and quote shock.
The matching [HTML reading copy](notebooks/01_M1_M2_Interactive_Walkthrough.html)
includes embedded plots and does not need a running kernel (download it to view
locally; GitHub displays HTML source). See [the notebook guide](notebooks/00_START_HERE.md)
for kernel selection, dependencies, rerunning cells and examples.

Notebook execution is additionally checked on GitHub in a fresh kernel.

## Release 0.12.0: M1-M10 research milestones delivered

M10 uses 17,280 labelled synthetic borrower cohorts with explicit twelve-month
outcome maturity: 7,680 training, 1,920 validation and 3,840 test rows, with 3,840
gap rows excluded. Training-only WoE bins and logistic coefficients, validation
calibration/threshold selection, pooled LGD/CCF and annual migration remain frozen
for the test. Models and exact bin points are portable JSON/CSV artifacts.

Held-out ROC-AUC is 0.724917, Gini 0.449835 and KS 0.345925. Expected loss is
USD 2.699m versus USD 3.014m realized synthetic loss; mean PD 6.774% versus 7.682%
observed defaults. These errors remain documented, alongside 24 monthly backtests,
six sensitivity scenarios and 108 Markov projection entries. They are research
results on generated data, not actual loan performance.

At the M10 release, the cumulative local suite passed **481 tests, zero skipped**, including **48 new
M10 tests**. Eight numerical checks and three immature-outcome controls pass.
Hosted CI checks all nine notebooks, M3-M10 benchmarks, PostgreSQL and Compose.
See [M10 verification](docs/verification_m10_2026-11-16.md).

```powershell
.\.venv\Scripts\python.exe -m fi_platform credit --request config/credit/study.json --output .tmp/my_credit_study
```

The unified Streamlit/FastAPI application, container validation and platform
documentation are now implemented. Codespaces runtime and operational follow-up
are documented in [the dashboard guide](docs/github_dashboard.md). There is no
eleventh research module. Daily Treasury ingestion remains configured separately.
Earlier [M9 evidence](docs/verification_m9_2026-11-16.md) and limitations are preserved.

## Daily cloud ingestion — laptop not required

The [Daily Treasury ingestion workflow](https://github.com/abhishekstats2001/fixed-income-platform/actions/workflows/daily-ingestion.yml)
is scheduled on GitHub-hosted Ubuntu at **05:00 IST the next day** (23:30 UTC), after the U.S. 18:00 New York operational cutoff.
Manual runs have passed; the first actual schedule-triggered run remains unobserved
as of the 16 November 2026 operational investigation.
Open [the operations-data branch](https://github.com/abhishekstats2001/fixed-income-platform/tree/operations-data)
for the latest status and successful CSV snapshot. Public raw data, versions and
run receipts persist there; failed runs retain the last successful snapshot.
The old laptop task is disabled and retained as an optional fallback. See
[cloud operations and recovery](docs/cloud_daily_ingestion.md).

```powershell
.\.venv\Scripts\python.exe -m fi_platform price --request config/pricing/fixed_bond.json --output artifacts/my_bond_report.json
```

## Earlier milestone: M1/M2 research closure

Read the [M1/M2 acceptance checklist and closure report](docs/m1_m2_closure_2026-11-15.md)
for the current status. Controlled PostgreSQL UPDATE/DELETE/subquery exercises
are verified with archive preservation and rollback checks. All four unselected
curve dates have a detailed follow-up review and final research disposition:
**retain rejection**, with unchanged thresholds and no automatic fallback.
The additional September 2022 NSS sensitivity findings are explicitly recorded.

Future completed project work is to be published to the user's private GitHub
repository, with final local deliveries also saved in the designated OneDrive
folder. Credentials and machine-local runtimes remain excluded; see `AGENTS.md`.

## Release 0.4.0 — M1/M2 verification evidence

**111 tests passed, none skipped**, including real PostgreSQL. Sixteen selected
annual datasets (40,020 observations) match SQLite exactly on PostgreSQL 17.12.
Ordered schema migrations, measured query plans, a registered daily ingestion
task, publication freshness and an independent calendar audit are now verified.

M2 validation now covers 65 dates across 2010–2025, held-out 5Y quotes, quote and
solver perturbations, explicit research acceptance gates, and a real Treasury
auction instrument checked against published figures and QuantLib. Four dates
fail all research selection gates; their follow-up investigations are now closed
with rejection retained, as explained in the closure report.

Start with [the completion report](docs/completion_2026-11-15.md). Evidence and
PNG/PDF study charts are in `artifacts/completion/` in the full local release.
Hosted GitHub CI passed all 111 tests on 15 November 2026. The workflow also
includes a job exercising the supplied Docker Compose service; see
[GitHub setup and run links](docs/github_setup_2026-11-15.md) for execution status.
Pricing, rate risk, market-risk, time-series and ML research are delivered in M3-M7.
M8 validation/monitoring, M9 exceptions and M10 synthetic credit are delivered; final dashboard/API integration remains.

The Git checkout now also contains the historical databases, archived public
data, generated study artifacts and portable project PostgreSQL dumps.
Earlier delivery ZIPs are attached to the
[project archive release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/project-archive-2026-11-15).
See [the archive inventory](docs/project_archive_2026-11-15.md) for coverage.
The daily data workflow now runs in GitHub at 23:30 UTC (05:00 IST the next day), after Treasury's evening publication window; the old local task is
disabled. Separate GitHub Actions jobs run tests on pushes and pull requests.

## Earlier release: 0.3.0 — M2 research yield curves

Four curve methods now run on explicitly selected historical Treasury datasets:
linear and natural-cubic interpolation of bootstrapped continuous zero rates,
Nelson-Siegel, and Nelson-Siegel-Svensson. Outputs include discount factors,
continuous zero rates, equivalent semiannual spot rates, par yields, three-month
forward rates, quote-fit errors and calibration diagnostics.

These are research curves built with **synthetic coupon conventions**. They are
not market-calibrated OIS curves. Release 0.4.0 adds one separate actual-security
benchmark; the original three-date reports below retain their original scope.
Some historical parametric fits have review flags; none is approved for live use.
Read [M2 mathematical methodology](docs/m2_yield_curves.md) and
[M2 verification](docs/verification_m2_2026-11-15.md) before interpreting results.

After installing dependencies and the package using the quick-start commands,
reproduce the three-date comparison with a new output folder:

```powershell
.\.venv\Scripts\python.exe scripts/run_curve_demo.py --output artifacts/my_curve_run
```

The supplied results are in `artifacts/curve_demo_m2_2026-11-15/`. Each date has
PNG/PDF charts, curve-node CSV, quote-repricing CSV and a JSON report containing
source IDs, assumptions, parameters, solver status and review flags.

For a single date, use a selected history report from
`artifacts/history_audit/replay_verification.json`:

```powershell
.\.venv\Scripts\python.exe -m fi_platform --data-dir data/history curve-report --history-report PATH_FROM_REPLAY_VERIFICATION --date 2025-12-31 --output artifacts/my_single_date
```

The output directory must be new or empty. Rate risk, VaR and time series are
delivered in M4-M6; M7 ML is also delivered. M8 validation, M9 exception investigations and M10 synthetic credit are delivered; final dashboard/API integration remains. PostgreSQL integration is verified;
the numerical layer does not depend on which supported database supplied inputs.

## Data-engine release: 0.2.0 — 15 November 2026

M1 now supports resumable 2010-2025 backfill, audited HTTP failures, verified raw
cache replay, explicit selection of one dataset version per year, FRED coverage
and value comparison, and temporal checks across year boundaries.

- 40,020 selected records: 40,010 usable yields plus ten preserved NULLs from one
  empty dated source row (11 October 2010).
- All 40,010 usable yields matched the corresponding FRED values in this audit.
  No usable reference observation was missing from the selected Treasury data.
- 62 tests passed, one PostgreSQL test skipped. PostgreSQL/Docker are still not
  installed locally; server integration and hosted CI remain unverified.
- This is a cross-source consistency audit, not independent economic validation
  or certification of a complete publication calendar.

The source histories share underlying data and may be revised. See
[history verification](docs/verification_2026-11-15.md) for exact counts and limits.

After the installation steps below, reproduce the included history offline:

```powershell
.\.venv\Scripts\python.exe scripts/verify_history.py
```

Download/replay the history, or explicitly request a refreshed vintage:

```powershell
.\.venv\Scripts\python.exe -m fi_platform --data-dir data/history backfill --start-year 2010 --end-year 2025
# Add --refresh to deliberately download a new vintage instead of reusing cache.
```

Use the returned history-report path to run the audit:

```powershell
.\.venv\Scripts\python.exe -m fi_platform --data-dir data/history audit-history --history-report PATH_FROM_BACKFILL --reference-csv data/reference/fred_2010_2025.csv --reference-manifest data/reference/fred_2010_2025.json --output artifacts/history_audit
```

Exit code is nonzero for an incomplete backfill or audit discrepancies.
`--refresh` refreshes Treasury data only; the FRED reference file and its checksum
receipt must be refreshed together for a new cross-source vintage comparison.
See [history design and use](docs/history_backfill.md).

The first working increment downloads or imports public U.S. Treasury par-yield
XML, validates observations, stores versioned results and exports quality reports.
All ten modules from the master specification remain in scope. The sections below
describe data-engine behaviour; the M2 section above describes the new curves.

## Verified result (13 November 2026)

- The included 2025 source file contains 249 dated rows.
- Ten selected maturities produce 2,490 normalised observations.
- All 2,490 selected values pass the configured numeric/missing-value checks.
- Two repeated-value sequences are flagged for investigation. They are not
  confirmed data errors.
- Replaying the exact dataset preserves observation counts and logs another run.
- This historical increment tested SQLite locally. Subsequent PostgreSQL,
  migration and Compose verification is recorded in the current closure report.
- Passing numeric checks does not establish full publication-date coverage.

## Quick start (PowerShell, Python 3.12)

Run these commands from this project's folder, after extracting the archive.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps -e .
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/run_demo.py
```

The offline demo needs no account, API key or network download. It creates a new
SQLite database, ingests the included real source file twice, asserts replay
behaviour and writes CSV exports plus `verification.json` in `artifacts/demo_*`.
Synthetic fixtures are generated separately by tests and never combined with the
real demonstration dataset.

On Linux/macOS, replace `.venv\Scripts\python.exe` with `.venv/bin/python`.
Pinned dependencies record the tested environment; installation on other
platforms still needs verification. No package wheel or virtual environment is
included in the release archive.

## Use the CLI

Online ingestion of a single year:

```powershell
.\.venv\Scripts\python.exe -m fi_platform --rules config/quality.json fetch --year 2025
```

Offline ingestion of the included source:

```powershell
.\.venv\Scripts\python.exe -m fi_platform ingest --file data/examples/treasury_2025.xml --year 2025 --source-url "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value=2025"
.\.venv\Scripts\python.exe -m fi_platform summary
.\.venv\Scripts\python.exe -m fi_platform export --dataset-id DATASET_ID_FROM_INGEST_OUTPUT --output artifacts/exports
```

Global arguments (`--data-dir`, `--rules`, `--calendar`, `--database-url`) precede
the command. Default storage is `data/demo.db` (SQLite). The CLI returns nonzero
on rejected documents or connection errors. It does not silently switch a failed
PostgreSQL connection to SQLite.

Use `--synthetic` and a `synthetic://...` origin when importing artificial test
data. The caller is responsible for honest source labelling for arbitrary files.

## PostgreSQL

With Docker installed, choose a local development password, start PostgreSQL and
set the connection string in the shell. The password placeholders below must be
replaced; URL-encode special characters in connection strings.

```powershell
$env:POSTGRES_PASSWORD = 'YOUR_LOCAL_DEVELOPMENT_PASSWORD'
docker compose up -d
$env:FI_DATABASE_URL = 'postgresql+psycopg://fi_user:YOUR_LOCAL_DEVELOPMENT_PASSWORD@localhost:5432/fi_platform'
.\.venv\Scripts\python.exe -m fi_platform init-db
```

Run the same ingestion commands. `.env.example` is documentation; the Python CLI
does not load it automatically. Docker Compose uses its own environment rules.
Do not commit credentials. The database port is bound to localhost.

For the optional PostgreSQL integration test, point `FI_TEST_DATABASE_URL` at a
disposable PostgreSQL database, then run `python -m pytest -q -m postgres`.
The test removes only its own synthetic records. CI config supplies a disposable
service. Hosted CI also executes the controlled SQL lesson and a separate
Docker Compose integration job; see the current closure and GitHub records.

## How the data flows

```text
Annual Treasury XML or an offline file
  -> immutable raw bytes + SHA-256 + per-run manifest
  -> XML schema checks and normalisation
  -> quality findings and quarantined invalid values
  -> transactional database insert / idempotent replay
  -> dataset-specific CSV exports and run evidence
```

`4.36` in the source means `4.36%`, stored as `0.0436`. A change from `0.0436`
to `0.0437` is one basis point: `(0.0437 - 0.0436) * 10,000 = 1`.
These are annual par-yield quotes. No zero-curve construction or discounting is
performed here.

Tenors selected: 3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y, 10Y, 20Y, 30Y.
Other source fields remain available in the unmodified XML.

## Project files

| Location | Purpose |
|---|---|
| `src/fi_platform/treasury.py` | HTTP source adapter, parser, quality checks |
| `src/fi_platform/domain.py` | Typed observations, findings and rule configuration |
| `src/fi_platform/database.py` | Shared SQLAlchemy schema and database connection |
| `src/fi_platform/pipeline.py` | Version identity, transactions, raw archive and audit runs |
| `src/fi_platform/reporting.py` | CSV exports scoped to one dataset version |
| `src/fi_platform/cli.py` | Repeatable commands |
| `config/quality.json` | Configurable rate, jump and repeated-value thresholds |
| `sql/schema.sql` | PostgreSQL DDL generated from the same schema |
| `sql/analysis.sql` | Coverage, changes, findings and trailing-window queries |
| `data/examples/` | Real public source file and provenance note |
| `tests/` | Synthetic parser, transaction, CLI and optional PostgreSQL tests |
| `docs/` | Data dictionary, methodology, limitations and progress |

See [M1 methodology and limitations](docs/m1_data_engine.md) before interpreting
the results. See [progress](docs/progress.md) for the remaining work.
