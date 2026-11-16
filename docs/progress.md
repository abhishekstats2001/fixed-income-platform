# Progress — 16 November 2026

Current original-specification mapping, new forecast-reference checks and
interview materials are in the [original-scope closure report](original_scope_closure_2026-11-16.md).
Its local run passed 550 tests (13 new); hosted exact-revision evidence accompanies
the release. The [requirement map](original_scope_acceptance.md) distinguishes
tested implementation, reference strength and pending external conditions.

Earlier operational repairs and verification are in the
[16 November investigation](operations_investigation_2026-11-16.md). The research
milestone descriptions and test counts below are historical unless explicitly
identified as the current application release. A configured timer is not evidence
of a scheduled execution; a pushed devcontainer is not proof an existing instance
has been rebuilt.

All ten original modules remain in scope. The earlier 11-21 month estimate was
withdrawn; work is tracked through demonstrable module outputs, not that estimate.

**M1/M2 research milestone closure:** see the authoritative
[acceptance checklist and findings disposition](m1_m2_closure_2026-11-15.md).
The final SQL exercises and four-date findings investigations are complete.

**M3 pricing complete:** see [the pricing acceptance checklist](m3_pricing.md).
Release 0.5.0 includes dated bonds, clean/dirty/accrued values, YTM, basic swaps,
JSON CLI requests, seven bond/three swap benchmarks and an executed M3 notebook.

**M4 rate risk complete:** see [the risk acceptance checklist](m4_interest_rate_risk.md).
Release 0.6.0 adds bond Greeks, key-rate risk, three curve channels and portfolio
shock repricing. M5 is now delivered below.

**M5 market risk complete:** release 0.7.0 adds three VaR methods, ES, stress
replay, portfolio contributions and rolling backtests. See [the M5 methodology](m5_market_risk.md).
The default study is explicitly frozen-date risk-only P&L with Treasury proxy
shocks.

**M6 statistics/time series complete:** release 0.8.0 adds all original statistical
requirements, three explicit targets, validation-only model selection and
held-out forecasts. See [the M6 acceptance checklist](m6_statistics_time_series.md).
M7 is now delivered below.

**M7 machine learning complete:** release 0.9.0 covers all nine requested algorithm
families, three forecast targets, anomaly probes, PCA, statistical states,
SHAP/importance/PDP and stability checks. See [M7 methodology](m7_machine_learning.md).
M8 is now delivered below.

**M8 model development/validation/monitoring complete:** release 0.10.0 provides
four model cards, separate QR/Newton/tree references, numerical and leakage checks,
sensitivities, residual/backtest evidence and as-of monitoring. See
[M8 methodology](m8_model_validation.md). Eleven findings remain research
restrictions; organizational independence and live approval are not claimed.
M9 is now delivered below.

**M9 market-data exception workflow complete:** release 0.11.0 provides all eight
required rule families, configurable policies, causal baselines, explicit calendars,
controlled fixtures and a transactional SQLite/PostgreSQL investigation ledger.
The study has 478 open historical candidates and 49 labelled synthetic cases;
a synthetic resolve/reopen example produces six linked history events. Read
[M9 methodology](m9_exception_monitoring.md). M10 is now delivered below.

**M10 credit research complete:** release 0.12.0 supplies PD, pooled LGD/CCF,
EAD, expected loss, an additive logistic scorecard, classification, rating
migration, ROC-AUC/Gini/KS, calibration and mature-outcome monthly backtests.
All credit data is explicitly synthetic. See [M10 methodology](m10_credit_risk.md).
All ten original modules have research implementations. Unified application/API
integration was subsequently implemented in release 0.13.0.

| Area | Status |
|---|---|
| Phase 1 plan | Reviewed; user authorised implementation |
| M1 first working increment | Implemented: XML adapter, parsing, quality rules, raw archive, versioned storage, CLI, exports, SQL |
| M1 local demonstration | Real 2025 data ingested and replayed on SQLite |
| M1 PostgreSQL integration | Executed on PostgreSQL 17.12; 40,020 observations identical to selected SQLite history; replay test passes |
| M1 2010-2025 backfill | Implemented and executed; sixteen annual source files with reproducible cache |
| M1 cross-source coverage/value audit | 40,010 usable values match FRED; independent QuantLib calendar matches all 4,001 usable dates; no formal Treasury certification claimed |
| M1 temporal checks across years | Implemented; reference gaps reset comparisons/streaks |
| M1 HTTP failure auditing | Implemented via durable per-attempt JSON receipts before HTTP starts |
| M1 scheduling/database migrations/performance | Populated v1-to-v2 upgrade verified; four SQL queries and actual query plans executed; daily Windows task verified and subsequently rescheduled to 13:00 IST |
| Daily cloud operations | GitHub-hosted 13:00 IST daily workflow enabled; first real run verified fresh with 2,180 observations; durable operations-data branch and last-success protection; old Windows task disabled |
| M1 live publication freshness | 2,180 current-year values loaded; expected/latest date 2026-11-13; no missing due dates |
| M2 yield curves | First research implementation complete: four methods, synthetic par bootstrap, curve outputs and three-date comparisons |
| M2 further validation | Completed 65-date study, held-out 5Y, three-regime quote/settings sensitivity, explicit selection gates, one actual auction and QuantLib benchmark; flagged models remain review-required |
| M1 SQL coverage closure | Controlled INSERT/UPDATE/DELETE, correlated subqueries, savepoint/outer rollback verified on PostgreSQL; all 40,020 archived observations unchanged |
| M2 findings closure | All four unselected dates freshly investigated with bumps, alternative starts and grid checks; retain rejection under unchanged gates; detailed dispositions delivered |
| M1/M2 Jupyter walkthrough | Executed notebook with 16 code cells, seven figures, editable date/shock controls and an HTML reading copy; default and March 2020 stress runs verified |
| M3 pricing | Complete for plain fixed/zero bullet bonds and basic term-rate swaps; schedules/stubs, YTM, single/dual curves, historical fixings and M2 research integration verified |
| M3 presentation | Ten executed notebook code cells, four figures, HTML, JSON examples, CSV cash flows and benchmark report |
| M4 interest-rate risk | Complete: yield duration/convexity, DV01/PV01, analytical bond key rates, explicit shocks, signed portfolio/channel risk and independent benchmarks |
| M4 presentation | Ten executed notebook code cells, five figures, HTML, three JSON request/report examples and convergence CSV |
| M5 market risk | Complete within documented research scope: Historical/Parametric/MC VaR, ES, aggregation, 8 stresses, 248 rolling forecast dates, coverage/exception analysis and model comparison |
| M5 presentation | Eleven executed notebook code cells, six figures, HTML, reproducible JSON/CSV forecasts, distributions, backtests and benchmark evidence |
| M6 statistics/time series | Complete: descriptive/covariance/correlation analysis, linear/logistic regression, tests/intervals, stationarity/ADF/KPSS, ACF/PACF, AR/MA/ARIMA/GARCH, rolling volatility and chronological forecast evaluation |
| M6 presentation | Twelve executed code cells, eight figures, HTML, 17 candidate series, 4,250 validation and 8,483 held-out test forecast rows |
| M7 machine learning | Complete within research scope: linear/logistic, trees, Random Forest, XGBoost, LightGBM, K-Means, PCA, Isolation Forest; chronological comparison, labelled synthetic probes, stability and explainability |
| M7 presentation | Twelve executed code cells, ten figures, HTML, 33 candidate series, 8,250 validation/16,467 test forecasts and 18 detector/scenario comparisons |
| M8 validation/monitoring framework | Complete research framework: development cards, separate technical references, numerical/leakage checks, 48 sensitivities, 32 quarterly results, 96 model/month monitoring records and findings |
| M8 presentation | Eleven executed code cells, nine figures, HTML, populated validation report, reusable template, JSON/CSV evidence; no organizational independence or live signoff claimed |
| M9 exception workflow | Complete: eight rule families, ten controlled scenarios, 478 open historical flags, persistent versioned ledger, investigation history and read-only filterable HTML desk |
| M9 presentation | Twelve executed code cells, eight figures, HTML, policy sensitivity, CSV/JSON evidence and SQLite ledger; CLI updates with fresh snapshot export |
| M10 credit extension (original module 10) | Complete research extension: PD/LGD/EAD/EL, logistic scorecard, classification, migration, discrimination, calibration and 24 monthly backtests on synthetic data |
| M10 presentation | Fourteen executed code cells, ten figures, HTML, portable scorecard/bin points, validation report and full CSV/JSON evidence; no lending approval |
| API/dashboard/final packaging | Implemented in release 0.13.0: FastAPI, eleven-page Streamlit workstation, application container, API/UI/HTTP tests and final documentation; see docs/remediation.md for execution evidence and external conditions |

Current M10 evidence is in `artifacts/m10_credit/` and `docs/m10_credit_risk.md`.
The cumulative suite passes 481 tests, zero skipped (48 new M10 cases), including
the earlier actual PostgreSQL checks. Eight credit numerical checks, three
immature-outcome negative controls and synthetic generator reproduction pass.
The M10 notebook has 14 code cells and ten figures; CI checks all nine notebooks.
Five credit findings retain scope restrictions and held-out calibration/loss gaps.
See `docs/verification_m10_2026-11-16.md`. Earlier milestone outputs and
limitations remain preserved, including M8 findings and open M9 public cases.
Cloud setup, data recovery and cutover evidence are documented in
`docs/cloud_daily_ingestion.md` and `artifacts/cloud_automation/`.
The 111-test M1/M2 reports in `artifacts/completion/` remain historical evidence.
The workflow also includes a separate Docker Compose integration job; current
run status is linked in `docs/github_setup_2026-11-15.md`. Docker/WSL remains
uninstalled locally. All ten research modules and the unified application/API are now implemented; current integration evidence and unresolved external validation conditions are in docs/remediation.md. Earlier test counts above refer to their historical milestones.

The data and numerical layers remain separate. The
database service supplies versioned inputs; numerical functions have no database
or dashboard dependency. The completed core algorithms do not establish suitability
for live trading, regulatory use or actual security valuation.
