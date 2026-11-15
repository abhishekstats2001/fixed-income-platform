# Fixed Income Quantitative Risk, Model Validation & Financial Analytics Platform

## Phase 1: Architecture and development plan

Date: 12 November 2026  
Status: Proposed plan for review; implementation has not started.  
Scope: All ten original modules retained. Deep learning remains an optional future extension, exactly as specified.  
Purpose: A reproducible research and learning platform, with technically defensible pricing, risk, modelling and validation outputs.

## 1. Critical review and scope assessment

The specification is a long-term programme combining data engineering, fixed-income analytics, market risk, statistics, machine learning, model validation and a separate credit-risk domain. Its strongest feature is the requirement to explain and independently verify calculations. Its largest risks are scope spread, weak data semantics, and presenting model estimates as directly observed market facts.

The following clarifications preserve the scope while making implementation defensible:

1. Treasury par yields are not zero rates, individual bond quotes, or an OIS discount curve. Every series and curve must carry its type and financial conventions.
2. Public yield histories alone do not provide an actual bond portfolio or its traded P&L. Use explicitly hypothetical instruments and positions initially; identify reconstructed valuations as model-derived.
3. A model fitted to another model's published curve is a reconstruction experiment, not independent proof of market accuracy. QuantLib comparisons test implementation under matched inputs and conventions.
4. An individual developer can implement independent numerical benchmarks and separate validation workflows, but cannot claim organisationally independent validation. Record this limitation.
5. Unlabelled anomalies cannot support real precision/recall claims without verified labels. Synthetic injections support controlled tests, with results labelled synthetic.
6. Credit PD data do not automatically support LGD, EAD or rating-transition estimation. These remain planned components with separate data contracts and evidence requirements.
7. Treasury-only analytics do not constitute a full bank IRRBB system: behavioural deposits, prepayments, balance-sheet modelling, NII/EVE governance and regulatory reporting are not specified deliverables.
8. All listed statistical and ML algorithms receive a documented investigation or benchmark where applicable. A model is adopted only if its use is justified; a recorded negative result is valid research.
9. Validation, documentation and a thin dashboard begin early and expand with each module. They are not postponed until the end.

Planning estimate, not a commitment: approximately 700-1,100 focused hours including study, coding, tests, documentation and rework. At 12-15 hours per week, this is roughly 11-21 months before allowance for breaks. Re-estimate after the first two milestones using actual effort. Learning unfamiliar mathematics or finding suitable credit data can extend this range.

## 2. Proposed initial decisions

| Decision | Proposed starting choice | Reason / boundary |
|---|---|---|
| First market | USD nominal U.S. government yield data | Public sources with documented methodologies |
| Frequency | Daily | Appropriate for the initial research and monitoring workflow |
| Historical window | Start with 2010-2025; expand after coverage audit | Fixed completed years; no claim of complete tenor coverage yet |
| Initial tenor candidates | 3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y, 10Y, 20Y, 30Y | Confirm availability by date; preserve gaps |
| First instruments | Hypothetical zero-coupon and standard fixed-coupon bonds | Separates pricing mechanics from missing security-level quotes |
| Initial portfolio | Versioned synthetic positions in those instruments | Transparent demonstration, not an employer portfolio |
| Initial market-risk convention | 1-business-day horizon, positive numbers denote losses, 95% and 99% confidence | Declare rolling window and valuation convention in each run |
| Runtime | Local Python package and PostgreSQL; Docker added during integration | Simple deployment with reproducible dependencies |
| Code organisation | One modular application, one repository | Avoid unnecessary service and deployment complexity |
| Delivery language | Technical documentation in English; explanations can be Hinglish | Useful for interviews and day-to-day learning |

These are proposed implementation defaults. Major changes are recorded in architecture decision records with reasons before implementation.

## 3. Public data and benchmark sources

Sources below were checked at the documentation/page level on 12 November 2026. Bulk downloads, endpoint reliability, full coverage and parsing have not yet been tested.

| Source | Planned use | Constraints |
|---|---|---|
| [U.S. Treasury interest-rate statistics](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/) | Primary daily par-curve history and data-quality exercises | Derived curve points; not individual security prices |
| [Treasury curve methodology](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology) and [FAQ](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/interest-rates-frequently-asked-questions) | Quote interpretation and methodology metadata | Preserve methodology changes and source conventions |
| [Federal Reserve nominal yield curve](https://www.federalreserve.gov/data/nominal-yield-curve.htm) | Published fitted curve parameters and model-derived yield series | Off-the-run coupon-security research estimates; revisions and publication delays matter |
| [FRED DGS10](https://fred.stlouisfed.org/series/DGS10) and related maturity series, individually verified when added | Secondary distribution channel and time-series comparison | DGS10 is daily and expressed in percent; shared underlying sources do not provide independent economic validation |
| [New York Fed SOFR](https://www.newyorkfed.org/markets/reference-rates/sofr) | Later overnight-rate history and floating-rate examples | Overnight fixings alone cannot supply a full market-calibrated OIS term structure |
| [UCI Default of Credit Card Clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) | PD classification, scorecard and calibration exercises | 30,000 observations, 23 features, historical Taiwan credit-card context; CC BY 4.0 attribution required |
| [QuantLib](https://www.quantlib.org/) | Independent pricing and convention benchmarks | Match schedules, settlement, compounding and library versions |
| Internally generated, clearly labelled synthetic fixtures | Closed-form pricing, invalid observations, anomalies, swaps and credit components lacking suitable public labels | Never describe simulated records or performance as observed market evidence |

For UCI PD work, borrower-level holdouts are feasible, but the dataset does not establish a rolling multi-vintage out-of-time study. Do not fabricate dates or claim temporal validation from a random split. LGD recovery histories, EAD-at-default observations and longitudinal external ratings are not established by this source; use a separate verified public source if available, otherwise explicit synthetic studies for those components. Synthetic migration results are demonstrations, not estimated institutional transition rates.

Data provenance must include source URL, source series ID, retrieval timestamp, observation date, known publication time where available, vintage, units, quote type, licence, content hash and synthetic flag. Current revised history is not automatically point-in-time history.

## 4. Recommended architecture

```mermaid
flowchart TD
    A[Public source adapters] --> B[Immutable raw files and manifests]
    B --> C[Normalisation and data quality]
    C --> D[PostgreSQL observations and provenance]
    D --> E[Curve construction]
    E --> F[Cash flows and pricing]
    F --> G[Rate risk and market risk]
    D --> H[Statistics and machine learning]
    D --> I[Exception monitoring]
    J[Separate public or synthetic credit datasets] --> K[Credit risk]
    E --> V[Validation and model monitoring]
    F --> V
    G --> V
    H --> V
    K --> V
    G --> S[Application services and stored run outputs]
    H --> S
    I --> S
    K --> S
    V --> S
    S --> P[Streamlit dashboard and exports]
    S --> Q[FastAPI]
```

The numerical domain layer contains pure calculations and typed objects. It must not depend on Streamlit, HTTP, SQLAlchemy sessions or network access. Repository adapters read/write the database. Application services orchestrate ingestion, fitting, pricing, risk and reporting. Both API and dashboard call those same services, preventing duplicated financial formulas.

Use Python, NumPy, Pandas and SciPy for the numerical core; Statsmodels for statistical models; an appropriate dedicated GARCH dependency when that milestone starts; PostgreSQL and SQLAlchemy for storage; scikit-learn for ML workflows; XGBoost, LightGBM and SHAP for justified experiments. Streamlit/Plotly provide interaction, Matplotlib supports exportable research figures, FastAPI exposes services. pytest, Git, Docker and CI support reproducibility. Select and lock compatible package versions during setup, not by assuming versions in this plan are current.

## 5. Complete target folder structure

This is a target structure. Create components as their milestones begin; do not fill the repository with empty placeholders or unimplemented features.

```text
fixed-income-platform/
|-- README.md
|-- pyproject.toml
|-- dependency-lock-file
|-- .gitignore
|-- .env.example
|-- Dockerfile
|-- compose.yaml
|-- .github/workflows/ci.yml
|-- config/
|   |-- sources.yaml
|   |-- conventions.yaml
|   |-- quality_rules.yaml
|   |-- scenarios.yaml
|   `-- model_settings.yaml
|-- src/fi_platform/
|   |-- __init__.py
|   |-- domain/                 # instruments, portfolios, conventions, result types
|   |-- data/
|   |   |-- sources/            # Treasury, Fed, FRED, SOFR, credit adapters
|   |   |-- ingestion.py
|   |   |-- normalisation.py
|   |   |-- quality.py
|   |   `-- provenance.py
|   |-- database/
|   |   |-- models.py
|   |   |-- repositories.py
|   |   `-- session.py
|   |-- curves/
|   |   |-- base.py
|   |   |-- interpolation.py
|   |   |-- nelson_siegel.py
|   |   |-- svensson.py
|   |   `-- bootstrap.py
|   |-- pricing/
|   |   |-- schedules.py
|   |   |-- cashflows.py
|   |   |-- bonds.py
|   |   `-- swaps.py
|   |-- risk/
|   |   |-- sensitivities.py
|   |   |-- scenarios.py
|   |   |-- market_risk.py
|   |   `-- backtesting.py
|   |-- statistics/            # descriptive, regression, tests, time series, forecasts
|   |-- ml/                    # features, splits, pipelines, models, explainability
|   |-- validation/            # benchmarks, diagnostics, findings, report generation
|   |-- monitoring/            # exceptions, drift, parameter and performance tracking
|   |-- credit/                # PD, scorecards, LGD, EAD, EL, migration, evaluation
|   |-- services/              # orchestration and use cases
|   |-- api/                   # FastAPI routes and request/response contracts
|   |-- reporting/             # CSV, figures and report exports
|   `-- cli.py
|-- app/
|   |-- streamlit_app.py
|   `-- pages/                 # market data, pricing, risk, models, validation, credit
|-- sql/
|   |-- schema.sql
|   |-- migrations/
|   |-- views/
|   `-- analysis/              # joins, CTEs, windows, aggregations, query plans
|-- tests/
|   |-- unit/
|   |-- integration/
|   |-- numerical/
|   |-- reproducibility/
|   `-- fixtures/
|-- notebooks/                # research and explanation, no sole production logic
|-- scripts/                  # ingest, demo, validate, export
|-- data/
|   |-- raw/
|   |-- processed/
|   |-- synthetic/
|   `-- manifests/
|-- artifacts/                # model and run outputs, mostly excluded from Git
`-- docs/
    |-- architecture.md
    |-- data_dictionary.md
    |-- data_sources.md
    |-- conventions.md
    |-- methodology/
    |-- model_cards/
    |-- validation_reports/
    |-- decisions/
    |-- installation.md
    |-- limitations.md
    |-- progress.md
    |-- technical_report.md
    `-- interview_questions.md
```

Local development should use an isolated project directory rather than modifying unrelated existing workspace files. Final requested deliverables are also saved under the user's Hudson corporate OneDrive destination. A local save does not establish cloud synchronisation.

## 6. Database schema design

PK means primary key; FK means foreign key. UUID or generated integer identifiers are acceptable; use one consistent convention. Store event timestamps with timezone and observation dates as dates. Preserve raw text as well as parsed numeric values in the ingestion layer.

| Table | Key fields and relationships |
|---|---|
| data_sources | source_id PK; name, URL, licence, methodology version |
| dataset_versions | dataset_version_id PK; source_id FK; file URI, SHA-256, retrieved_at, vintage, synthetic flag |
| ingestion_runs | ingestion_run_id PK; dataset_version_id FK; parser version, status, counts, started/finished timestamps |
| market_series | series_id PK; source_id FK; source code, currency, tenor months, quote type, units, conventions |
| observations | observation_id PK; series_id FK; dataset_version_id FK; observation_date, published_at if known, value, quality status |
| quality_findings | finding_id PK; ingestion_run_id FK; observation_id nullable FK; source row locator, rule, severity, details |
| instruments | instrument_id PK; synthetic flag, instrument type, currency, issue/maturity dates, coupon, face value, schedule conventions |
| portfolios | portfolio_id PK; name, base currency, synthetic flag |
| position_snapshots | snapshot_id PK; portfolio_id FK; as_of_date, version |
| positions | snapshot_id FK; instrument_id FK; quantity, trade direction; composite PK |
| cashflows | instrument_id FK; schedule_version, sequence; accrual start/end, payment date, type, amount; composite PK |
| model_versions | model_version_id PK; family, version, purpose, configuration hash, artifact URI |
| analysis_runs | run_id PK; model_version_id nullable FK; code revision, environment hash, config, seed, valuation date, status |
| run_inputs | run_id FK; dataset_version_id FK; composite PK |
| curve_runs | curve_run_id PK; run_id FK; curve type, conventions, calibration objective, convergence diagnostics |
| curve_parameters | curve_run_id FK; parameter name, value; composite PK |
| curve_nodes | curve_run_id FK; maturity, discount factor, zero/forward/par outputs as appropriate; composite PK |
| valuation_results | run_id FK; snapshot_id FK; instrument_id FK; clean/dirty price, accrued, currency and units |
| risk_results | risk_result_id PK; run_id FK; portfolio/instrument, metric, horizon, confidence, scenario, value, units |
| backtest_results | run_id FK; forecast date, target date, VaR/ES, realised defined loss, exception, forecast cutoff |
| model_metrics | run_id FK; split/fold, metric, value, sample period and count |
| validation_findings | finding_id PK; run_id FK; test, benchmark, observed error, tolerance, severity, status |
| monitoring_rules | rule_id PK; version, scope, threshold configuration, effective dates |
| exceptions | exception_id PK; rule_id FK; series/instrument, current/previous observations, changes, threshold, category, timestamp, status |
| exception_events | event_id PK; exception_id FK; timestamp, old/new status, investigation note |
| credit_observations | dataset_version_id FK; anonymised record ID, snapshot/target dates if available, documented feature fields, target; composite PK |
| credit_predictions | run_id FK; record ID, PD, LGD/EAD where supported, EL, horizon, synthetic flag |
| rating_observations | dataset_version_id FK; entity ID, observation date, rating, default indicator; composite PK |
| transition_results | run_id FK; from/to rating, horizon, count, probability; composite PK |

Core constraints and operations:

- Unique (series_id, observation_date, dataset_version_id). Re-ingesting identical source content is idempotent; revisions create new versions instead of silently overwriting history.
- A series metadata change requires an explicit new metadata version or series identifier. Never reinterpret old observations silently.
- Index observations by (series_id, observation_date); findings and exceptions by status/date; positions by snapshot; results by run_id. Add further indexes only after measured query plans.
- Keep normalised rates as decimals and explicitly convert source percentage values. Monetary accounting quantities can use NUMERIC; numerical model outputs may use double precision with declared precision/tolerances.
- Missing values remain missing. Imputation creates a documented derived dataset; no universal forward-fill policy.
- Business-day calendars distinguish expected non-publication from unexpected missing data. Repeated values are review candidates, not automatically errors.
- Use transactions, FK constraints and parameterised queries. Exercise DELETE on disposable staging/test records, preserving research lineage.
- Implement SQL exercises through useful queries: LAG for yield changes, rolling windows, joins for tenor comparisons, CTE-based exception summaries, GROUP BY/HAVING quality reports, subqueries and EXPLAIN-based optimisation.

## 7. Module interfaces and numerical conventions

Proposed conceptual contracts, not implemented code:

| Interface | Input | Output / guarantees |
|---|---|---|
| SourceAdapter.fetch | date range, source configuration | raw bytes/files plus provenance manifest |
| Normaliser.parse | raw dataset and series metadata | typed observations and rejected-record report |
| QualityEngine.check | observations, calendar, rules | findings; raw inputs unchanged |
| CurveBuilder.fit | typed quotes, valuation date, conventions, settings | curve object and calibration diagnostics |
| Curve.discount | future date/time | finite positive discount factor within supported domain |
| CashflowEngine.generate | instrument and schedule conventions | auditable dated cash flows |
| Pricer.value | instrument, settlement date, discount/projection curves | clean/dirty price, accrued, cash-flow valuation details |
| SensitivityEngine.calculate | instrument/portfolio, curves, bump specification | sensitivity values, signs, units and numerical diagnostics |
| MarketRiskEngine.estimate | portfolio snapshot, factor history, window/horizon | loss distribution, VaR/ES and scenario metadata |
| Forecaster.fit/predict | point-in-time training set and forecast timestamps | dated predictions and model artifacts |
| Validator.evaluate | candidate output, separate benchmark, test configuration | pass/fail findings and measured errors |
| Monitor.evaluate | observations/model outputs, versioned thresholds | exceptions and monitoring metrics |
| CreditEngine.evaluate | appropriately labelled credit data and model | PD/LGD/EAD/EL outputs with applicability and horizon |

Each analytical result must identify input data versions, code revision, model/configuration version, timestamp, units and assumptions. Unsupported operations raise explicit errors.

Define rate compounding, time basis, settlement lag, calendars, business-day adjustment, end-of-month behaviour, payment frequency, principal repayment and price-per-100 versus monetary PV before pricing. Negative rates are permitted when mathematically admissible; do not require all discount factors to be below one.

Separate yield-to-maturity sensitivity from curve sensitivity. Specify whether DV01 is a signed change for a +1 bp bump or a positive loss approximation; expose both with unambiguous names if needed. Key-rate shocks specify bump shape and which curve is bumped.

For par-input calibration, either build an explicitly assumed synthetic par-instrument set and solve discount factors, or fit a zero-curve model through a par-yield observation equation. Do not insert par yields into zero-discount formulas. Linear/cubic interpolation experiments must identify whether they interpolate par rates, zero rates, forwards or log discount factors. NS/NSS use parameter constraints, multiple starting points and convergence diagnostics. Bootstrapping actual market instruments remains dependent on suitable quotes and conventions.

Swap valuation supports separate discount and projection curves. A single-curve or synthetic example is labelled as such. Complete market OIS calibration remains conditional on suitable term quotes; Treasury curves and overnight SOFR observations are insufficient substitutes.

For market risk, initially use a clearly defined frozen-portfolio, curve-shock P&L to isolate rate risk. Separately specify any later ageing, carry and cash-flow treatment. Yield changes are risk factors, not bond returns. Apply scenarios through repricing; retain delta approximations for comparison. Estimate covariance on aligned training data and check conditioning/positive semidefiniteness before simulation.

## 8. Dependency-ordered roadmap and acceptance gates

All modules remain in scope. Later means scheduled after prerequisites, not removed.

| Milestone | Original modules | Work and tangible output | Exit evidence |
|---|---|---|---|
| M0: Plan and conventions | All | Scope, design, data register, progress record, numerical conventions | User reviews plan before major implementation |
| M1: Reproducible data foundation | 1, initial 8/9 | Isolated repo, environment, PostgreSQL, immutable samples, ingestion and SQL analyses | Rerun does not duplicate data; missing/invalid/revised fixtures handled; provenance retained |
| M2: Curves | 2, 8 | Linear, cubic, NS, NSS; appropriate par/zero transformations; bootstrap study | Flat/synthetic known curves recovered to stated tolerances; failures surfaced; comparison report |
| M3: Pricing | 3, 8 | Schedules, zero/coupon bonds, YTM, clean/dirty pricing; basic swap study | Independent price and schedule comparisons; YTM round trips; matched conventions |
| M4: Rate risk | 4, 8 | Duration, convexity, DV01/PV01, KRD, parallel/steepener/flattener scenarios | Finite-difference convergence and portfolio aggregation checks |
| M5: Market risk | 5, 8 | Historical/parametric/Monte Carlo VaR, ES, stress tests, rolling backtests | Known-distribution tests, out-of-sample exceptions and seed/error analysis |
| M6: Statistics and time series | 6, 8 | Descriptive/correlation/covariance, regression, hypothesis tests, ADF/KPSS, ACF/PACF, AR/MA/ARIMA/GARCH, forecasts | Baselines, walk-forward evaluation, residual diagnostics, leakage checks |
| M7: Financial ML | 7, 8 | All listed algorithm families investigated through useful experiments; anomalies, factors, regimes, volatility; SHAP | Training-only preprocessing, appropriate metrics, stability and baseline comparison |
| M8: Monitoring and validation completion | 8, 9 | Full validation reports, exception workflow, drift/performance/parameter monitoring | Synthetic breach fixtures detected; status history retained; limitations explicit |
| M9: Credit extension | 10, 8 | PD scorecard/classification, LGD, EAD, EL, rating migration, discrimination and calibration | Proper targets/holdouts; imbalance treatment; observed versus synthetic evidence separated |
| M10: Integrated application and release | All | Complete Streamlit pages, FastAPI, exports, Docker, CI, final reports and demo | Fresh-environment demonstration and complete final acceptance checklist |

At each milestone: explain purpose and mathematics, define notation and assumptions, implement, test, verify, inspect edge cases, document and integrate. A small dashboard and documentation evolve from M1 onward; M10 completes integration and presentation. Do not wait until M8 to validate earlier engines.

Initial sequencing priority: conventions, data integrity, curves, pricing and risk. Advanced ML, full monitoring, credit and final packaging follow their dependencies. Deep learning remains outside the initial core programme and receives a separate justification only after completion.

## 9. Mathematical prerequisites, learned alongside the milestones

| Before / during | Required knowledge | Readiness exercise |
|---|---|---|
| M1 | Percent versus decimal units, descriptive statistics, date arithmetic, relational keys | Explain 1 bp and compute date-aligned yield changes without future information |
| M2 | Exponentials/logarithms, present value, spot/par/forward relationships, interpolation, constrained optimisation | Convert consistently between discount factors, zero rates and par coupons |
| M3 | Annuities, cash-flow schedules, day counts, root finding, numerical conditioning | Price a simple coupon bond by hand and recover YTM numerically |
| M4 | First/second derivatives, Taylor expansion, partial derivatives, finite differences | Derive duration/convexity for a fixed cash-flow bond and compare bumped prices |
| M5 | Probability, quantiles, conditional expectation, covariance, multivariate simulation, sampling uncertainty | Derive normal-loss VaR/ES and explain why tail estimates are unstable in small samples |
| M6 | Estimation, hypothesis tests, confidence intervals, regression, stationarity, autocorrelation, conditional variance | Define a forecast target and an evaluation period; interpret residual diagnostics |
| M7 | Linear algebra, eigendecomposition/PCA, regularisation, classification, clustering, validation design | Fit preprocessing only on training data and explain a baseline comparison |
| M8 | Statistical monitoring, multiple testing, drift versus performance deterioration | Explain why feature drift alone does not establish concept drift |
| M9 | Bernoulli/logistic models, conditional loss, calibration, scorecard binning/WOE, Markov transitions | Explain PD horizon, EL assumptions and a row-stochastic transition matrix |

Stochastic-process concepts and Monte Carlo are studied when needed. Advanced stochastic calculus is not a prerequisite for beginning data ingestion or deterministic bond pricing.

## 10. Testing and validation strategy

Use deterministic unit tests for pure functions, integration tests against a disposable PostgreSQL database, numerical comparisons against independently coded formulas/QuantLib, and end-to-end tests on a fixed small demonstration dataset. Keep network-source smoke tests separate from offline CI so routine runs do not depend on a live external site.

| Area | Required cases and acceptance approach |
|---|---|
| Ingestion | Exact replay, conflicting duplicates, malformed files, missing tenors, revisions, holidays, units; assert expected row counts and lineage |
| Curves | Flat curves, known synthetic parameters, small maturity limits, negative rates, sparse inputs, nonconvergence; require DF(0)=1 and positive finite DFs |
| Pricing | Zero coupon, par instrument under matched assumptions, coupon date, leap year, settlement boundary, matured/invalid instruments; clean + accrued = dirty |
| Root finding | Price/YTM round trip, failed bracket, invalid domain, near-zero yields; clear convergence errors |
| Sensitivities | Analytic versus central differences over several bump sizes, long/short signs, KRD/parallel consistency under matched bump definitions |
| VaR/ES | Analytic distributions, empirical quantile conventions, tail ties, sample-size limits, reproducible seeds; ES >= VaR under the chosen consistent loss convention |
| Backtesting | Forecast cutoff precedes outcomes, fixed portfolio definition, documented carry treatment, exception coverage and independence checks; disclose low test power |
| Forecasts/ML | Walk-forward splits, training-only feature fitting and tuning, baseline comparison, overlapping-label gaps where necessary, residuals and uncertainty |
| Monitoring | Known injected errors and non-errors, threshold boundaries, repeated alerts, status history, zero-variance Z-score handling |
| Credit | Probability bounds, imbalance handling inside training folds, PD calibration, ROC-AUC/Gini/KS, Brier/log loss, migration row sums and absorbing default when assumed |
| Integration | Service/API/dashboard numerical agreement, invalid inputs, database rollback, export metadata and fresh environment run |

Set tolerances before evaluating each benchmark. A provisional target for simple deterministic bond prices is absolute error <= 1e-6 per 100 face with identical conventions; validate whether it is appropriate for each instrument and numerical method. Never apply a single tolerance to all outputs. Express curve fit errors in basis points and disclose source precision. Compare finite differences across bump sizes. Use Monte Carlo uncertainty estimates instead of expecting exact agreement with an analytic quantile. Tight unit-test identities and economic model performance are separate acceptance questions.

Unsupervised clustering uses stability and economically interpretable diagnostics; classification metrics require labels. Volatility forecasts use defined realised-volatility proxies and appropriate loss functions. Do not reuse precision/recall for every task. No model is required to outperform its baseline to complete a valid research experiment; a claimed improvement must be supported by held-out evidence.

Validation report template: purpose and use, model owner/version, data and provenance, mathematics/conventions, independent benchmark, test design and tolerances, numerical results, conceptual findings, out-of-sample results, sensitivity/stability, limitations, severity-ranked recommendations, unresolved issues and disposition. A solo project explicitly discloses its governance limitation.

## 11. Final acceptance and deliverable mapping

| Original deliverables | Planned location / evidence |
|---|---|
| Python source and ingestion | src/, scripts/, reproducible example |
| SQL schema | sql/schema.sql, migrations, data dictionary |
| Pricing and both risk engines | pricing/, risk/, benchmark reports |
| Statistics and time-series models | statistics/, experiment records |
| Machine learning | ml/, model cards and held-out comparisons |
| Validation framework and report | validation/, docs/validation_reports/ |
| Credit extension | credit/, separate dataset card and evaluation |
| Dashboard and API | app/, api/, integration tests |
| Unit/integration tests | tests/, CI evidence |
| Docker | Dockerfile, compose.yaml, fresh-environment check |
| GitHub-ready README and setup | README.md, installation guide, pinned dependencies |
| Architecture diagram | architecture.md and exportable figure |
| Mathematical methodology | docs/methodology/, notation and conventions |
| Technical project report | docs/technical_report.md |
| Demonstration dataset and instructions | small redistributable/synthetic fixtures, manifests and demo command |

Completion requires that all ten modules have documented outcomes, no unsupported completed-feature claims remain, tests pass with recorded tolerances, important findings are resolved or disclosed, and another person can reproduce the demonstration. Live data downloads must be separable from the offline demo. Review dataset redistribution permissions before packaging data.

## 12. Current progress and next action

| Item | Status |
|---|---|
| Original scope captured | Complete; all ten modules retained |
| Phase 1 design and roadmap | Draft complete for user review |
| Public source documentation review | Complete for listed pages |
| Download/coverage/endpoint validation | Pending M1 |
| Project repository and dependency setup | Not started |
| Financial conventions implemented | Not started |
| Modules 1-10 implementation | Not started |
| Numerical tests and empirical model results | Not yet produced |

Next work after plan approval: M1, beginning with a source/series inventory, a small immutable sample download, its data dictionary and quality rules. Then create the isolated project skeleton, database schema migration and a minimal idempotent ingestion path. Explain each step and record evidence before expanding history.

Approval checkpoint comes from the user's original specification: present the plan before major implementation, then wait for approval. This document is the concrete plan to review; no application implementation has been represented as complete.
