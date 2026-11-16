# Upgrade gap assessment - Phase 0

Audited baseline: `7bda31cd690f3c7341f9b2ec1373400275c4b27a` (release 0.13.0), 16 November 2026. This report assesses the **new model-development upgrade**, not the already delivered original M1-M10 scope. No application source, model, configuration, database schema or architecture is changed in Phase 0.

The [new master prompt](specification/upgrade_master_engineering_prompt.txt) is preserved byte-for-byte; its hash is recorded in [baseline evidence](../artifacts/upgrade_phase0_2026-11-16/baseline.json). The file-wise [implementation plan](upgrade_implementation_plan.md) is proposed, not implemented.

## Audit scope and evidence

- Inventoried 820 tracked files; parsed all 72 application Python files and all 23 test files (including conftest), configurations, SQL, scripts, API/UI entry points and CI/container definitions. Source symbol/import/hash inventory is retained.
- Reviewed README, architecture, technical/remediation/acceptance records and module documentation; inspected targeted source/test implementations across every subsystem. This is not a claim of a line-by-line formal correctness proof.
- Inspected all ten tracked notebook files: nine main walkthroughs plus one preserved stress variant; 124 saved code cells and 74 saved PNG outputs, zero saved errors. These counts describe stored outputs, not a fresh local notebook rerun. CI executes the nine main notebooks separately.
- Reviewed 16 JSON model/data configurations and tested existing dependency capabilities. No package was installed or upgraded.
- Exact function-body comparison found no duplicated application function bodies above the comparison threshold. Semantic overlap still exists intentionally: market_risk/ScenarioPricer independently compiles supported M3 valuation terms for speed; its existing cross-pricer regression must be preserved.

## Fresh baseline

- **550 passed; 0 failed; 0 errors; 0 skipped.** No new tests were added.
- Statement/branch coverage: **83.7129%**. Pytest elapsed: **294.54 seconds**. One existing upstream Starlette/HTTPX deprecation warning is retained.
- Actual local PostgreSQL integration was enabled. The existing server was stopped initially and was started with the project script; no database was reset.
- Existing benchmark/reference tests pass; this does not validate unimplemented Vasicek/CIR/Hull-White or options. Their installed-library capability probes are environment checks only.
- Baseline GitHub main matched the local SHA and was unprotected. Hosted baseline tests/security had passed. Publication receipts record the subsequent documentation revision and its actual hosted CI; no early CI success is inferred.

## Main findings

1. **A1-A4 and B1-B6 are new platform capabilities.** Source inventory and inspected dispatch/contracts contain no short-rate SDE, equity/forward option, CRR tree, option Monte Carlo, rate-option or volatility-surface implementation.
2. **Preserve the financial foundation.** Deterministic curves, dated bonds/swaps, existing risk, provenance, exception workflows, API/UI and containers provide reusable infrastructure.
3. **MC VaR is not option MC.** M5 simulates Gaussian risk-factor shocks for frozen-date P&L; the upgrade needs process simulation and risk-neutral discounted payoff estimators.
4. **Credit metrics are not missing.** Brier, calibration/reliability, AUC/Gini/KS and loss components already have source and test evidence. Improvement should target protocol/diagnostics only where justified.
5. **Chronological splitting is not a full walk-forward study.** M6/M7 have one validation segment and frozen final parameters; M8 shadow refits do not replace repeated forecast evaluation/selection.
6. **No newly confirmed incorrect financial formula emerged from this bounded review and baseline.** This is not a guarantee of no bugs. Known baseline underperformance, four rejected curve dates, historical-vintage limitations and inspected holdout remain research restrictions.
7. **Calibration data and measures need explicit design.** Do not estimate from a 10Y yield proxy and silently call it a risk-neutral instantaneous-rate calibration. Synthetic data is a permitted starting point, not market evidence.

## Capability / gap register

Statuses describe the upgrade request. Each entry includes all requested audit fields. Paths without the `src/fi_platform/` prefix in a source-reference sentence continue within that package. Proposed files do not exist yet unless explicitly identified as existing.

| ID | Current status | Priority / disposition |
|---|---|---|
| A1 | not_implemented | A / Phase 1 first |
| A2 | not_implemented | A / Phase 1 |
| A3 | not_implemented | A / Phase 1 |
| A4 | not_implemented | A / Phase 1 |
| B1 | not_implemented | B / Phase 2 |
| B2 | not_implemented | B / Phase 2 |
| B3 | not_implemented | B / Phase 2 |
| B4 | not_implemented | B / Phase 2 |
| B5 | not_implemented | B / Phase 2 after A |
| B6 | not_implemented | B / Phase 2 |
| C1 | partially_implemented | C / embedded in Phases 1-3 |
| C2 | implemented_for_existing_products | C / Phase 3 |
| C3 | partially_implemented | C/E / Phase 5 |
| C4 | implemented_for_synthetic_research | C/E / Phase 5 |
| D1 | partially_implemented | D / minimal contracts Phase 1; integration Phase 4 |
| D2 | partially_implemented | D / Phase 4 |
| D3 | partially_implemented | D / Phase 4 |
| D4 | partially_implemented | D / Phase 4 |
| D5 | implemented_foundation | D / all phases; finalize Phase 6 |
| E1 | partially_implemented | E / Phase 5 |
| E2 | partially_implemented | E / Phase 5 |
| EDU | partially_implemented | All phases |
| DOC | partially_implemented | All phases / final Phase 6 |
| DATA | partially_implemented | Prerequisite / Phase 1 onward |

### A1

- **Existing capability:** Deterministic discount curves and bond PV exist.
- **Source/test evidence:** src/fi_platform/curves/models.py:Curve; pricing/curves.py:DatedCurve; tests/test_pricing.py:test_zero_coupon_closed_form_and_settlement_discount_ratio; no Vasicek implementation in source inventory.
- **Limitation:** No short-rate state process, exact transition, Euler comparison, estimator or affine-model bond pricer.
- **Proposed improvement:** Add short_rates/vasicek.py and estimation.py; reuse curve/date adapters and existing reporting.
- **Mathematics:** OU transition/conditional moments; Euler error; affine bond derivation; separate historical P estimation and Q pricing; joint rate/integrated-rate distribution; stable small-kappa and zero-volatility limits.
- **Validation:** Hand moments, analytic bond identities, independent quadrature/Monte Carlo discount expectation, QuantLib reference, estimation recovery/identifiability, seed and grid convergence.
- **Priority:** A / Phase 1 first
- **Deliverable:** Own Vasicek implementation, separate references, synthetic estimation/calibration examples and worked derivation.

### A2

- **Existing capability:** NumPy/SciPy/QuantLib already installed; distribution and CIR reference probes passed.
- **Source/test evidence:** artifacts/upgrade_phase0_2026-11-16/dependency_compatibility.json; src inventory has no CIR/Feller implementation.
- **Limitation:** No positivity-preserving rate simulator, CIR likelihood/calibration or boundary tests.
- **Proposed improvement:** Add short_rates/cir.py; use an exact noncentral-chi-square transition where its domain applies, with explicitly handled deterministic/boundary branches.
- **Mathematics:** Square-root diffusion, Feller boundary classification, conditional distribution/moments, affine bond pricing; P/Q distinction; invalid negative inputs rejected without clipping.
- **Validation:** Transition moments and nonnegativity on both sides of Feller boundary; zero/near-zero states, sigma limits, Monte Carlo time-integration bias versus bond formula, independent/library comparisons.
- **Priority:** A / Phase 1
- **Deliverable:** CIR model, estimator/calibrator, Feller/boundary report and numerical validation.

### A3

- **Existing capability:** Curve.discount/zero_rate and dated curves exist; QuantLib HullWhite reference callable.
- **Source/test evidence:** src/fi_platform/curves/models.py:Curve.forward_rate; pricing/curves.py:DatedCurve; tests/test_curves.py:test_forward_discount_identity.
- **Limitation:** Existing forward is a finite interval; no instantaneous-forward derivative contract or Hull-White drift/shift. Linear-zero curves have knots unsuitable for silently differentiating a smooth drift.
- **Proposed improvement:** Add short_rates/hull_white.py and initial_curve.py; use explicit supported curve adapters, beginning with labelled smooth synthetic curves; preserve original curve behavior.
- **Mathematics:** Time-dependent drift in the prompt convention, shifted OU representation, initial-curve consistency, affine bond pricing, volatility/mean-reversion sensitivity and bond-option foundation.
- **Validation:** P(0,T) reconstruction on nodes and between nodes, independent affine prices, exact/controlled simulation, derivative/knot and horizon checks, sigma/a limits; curve fit separated from option calibration.
- **Priority:** A / Phase 1
- **Deliverable:** Hull-White model, curve-fit and calibration diagnostics, documented supported curve classes.

### A4

- **Existing capability:** M2 compares four deterministic curve methods.
- **Source/test evidence:** src/fi_platform/curves/service.py:comparison; docs/m2_yield_curves.md; artifacts/completion/curves/summary.json.
- **Limitation:** NS/NSS curve comparison is not stochastic short-rate model comparison.
- **Proposed improvement:** Add a common short-rate comparison study using aligned units/horizons and explicit model-specific domains.
- **Mathematics:** Assumptions, rate support, mean reversion, tractability, initial-curve fit, calibration flexibility and numerical stability.
- **Validation:** Common scenario definitions, documented invalid-input differences, reproducible synthetic inputs, tolerances and findings; never relabel synthetic quotes as live market.
- **Priority:** A / Phase 1
- **Deliverable:** Model comparison table, JSON/CSV results, notebook and limitations.

### B1

- **Existing capability:** Normal-distribution and root-solving dependencies exist; bond YTM uses its own convention-specific root.
- **Source/test evidence:** src/fi_platform/pricing/bonds.py; tests/test_pricing.py:test_yield_roundtrip_and_scaling; no option implementation found.
- **Limitation:** Bond YTM is not option implied volatility; no European stock-option formula or Greeks.
- **Proposed improvement:** Add pricing/options/black_scholes.py, implied_vol.py and contracts.py; reuse input-validation patterns, not the YTM objective.
- **Mathematics:** European call/put with continuous carry/dividend convention; delta/gamma/vega/theta/rho units; parity, volatility inversion and exact zero-time/zero-volatility branches.
- **Validation:** Hand cases, separate reference/library, finite differences, no-arbitrage price bounds, root bracket and price roundtrip, deep ITM/OTM and degenerate vega.
- **Priority:** B / Phase 2
- **Deliverable:** Black-Scholes engine, Greeks, robust IV, examples and derivation.

### B2

- **Existing capability:** Basic swaps calculate forwards and use separate supplied discount/projection curves.
- **Source/test evidence:** src/fi_platform/pricing/swaps.py:price_swap; tests/test_pricing.py:test_swap_single_dual_curve_against_quantlib.
- **Limitation:** No forward/futures option formula. Existing simple forwards must not be confused with option volatility or forward-measure dynamics.
- **Proposed improvement:** Add pricing/options/black76.py using explicit forward, strike, discount factor, expiry and volatility.
- **Mathematics:** Black lognormal call/put, parity, Greeks with declared held-fixed variables, IV inversion; positive forward/strike domain, no silent shift for negative rates.
- **Validation:** Black-Scholes forward/discount equivalence, QuantLib blackFormula, parity, finite differences, boundary/IV roundtrips.
- **Priority:** B / Phase 2
- **Deliverable:** Black-76 pricing and inversion; quote/Greek conventions.

### B3

- **Existing capability:** No lattice engine; the binomial helper in market-risk code is a coverage likelihood.
- **Source/test evidence:** src/fi_platform/market_risk/backtest.py:binomial_log_likelihood; tests/test_market_risk.py:test_coverage_matches_published_mathworks_example.
- **Limitation:** A binomial probability test is not a CRR pricing tree.
- **Proposed improvement:** Add pricing/options/binomial.py with bounded step counts and explicit exercise style.
- **Mathematics:** Risk-neutral CRR probabilities, backward induction, continuation versus exercise, tree delta and deterministic branches.
- **Validation:** European convergence against analytical prices; American at least European; American no-dividend call equality only under the appropriate rate assumptions; dividend/put exercise cases; invalid probabilities rejected.
- **Priority:** B / Phase 2
- **Deliverable:** European/American tree, convergence report and early-exercise examples.

### B4

- **Existing capability:** M5 already uses seeded Gaussian curve shocks for full-revaluation VaR.
- **Source/test evidence:** src/fi_platform/market_risk/models.py:forecast; market_risk/metrics.py:gaussian_draws; tests/test_market_risk.py:test_monte_carlo_zero_bond_matches_analytic_lognormal_loss_tail.
- **Limitation:** Risk-scenario sampling is not risk-neutral GBM option pricing; no option-payoff confidence interval, antithetic or control-variate estimator.
- **Proposed improvement:** Add pricing/options/monte_carlo.py; share a small numerical RNG/result contract with short-rate simulation only where justified.
- **Mathematics:** Risk-neutral GBM, discounted payoff expectation, estimator SE/CI, antithetic pair covariance and control-variate coefficient estimation.
- **Validation:** Analytical comparison over predeclared seeds/sample sizes; SE calculated on independent pairs; independent pilot or cross-fit control coefficient; bias separated from stochastic error.
- **Priority:** B / Phase 2
- **Deliverable:** Seeded MC pricing, raw/antithetic/control comparisons and uncertainty/convergence report.

### B5

- **Existing capability:** Dated bonds, coupon schedules, fixings and single/dual-curve term swaps work.
- **Source/test evidence:** src/fi_platform/pricing/dates.py; pricing/swaps.py; tests/test_pricing.py:test_seasoned_swap_fixing_against_quantlib_and_settlement_date_exclusion.
- **Limitation:** No caplet, floorlet or swaption instruments; existing multi-curve swap support does not supply stochastic basis dynamics.
- **Proposed improvement:** Add pricing/rate_options.py using existing schedules and forwards; integrate Phase 1 models with an explicit model/instrument support matrix.
- **Mathematics:** Fixing/payment/expiry ordering, accrual and notional; cap/floor parity, swap annuity/forward; Black-76 benchmarks and short-rate model valuation with explicit single-curve assumptions where required.
- **Validation:** Independent bond-option transforms, analytic versus MC/appropriate numerical benchmark; Greek differences, zero-volatility, fixings, expired instruments and convention alignment.
- **Priority:** B / Phase 2 after A
- **Deliverable:** Caplets/floorlets and European swaptions; supported combinations and rejected combinations documented.

### B6

- **Existing capability:** Yield-curve interpolation and Plotly display infrastructure exist.
- **Source/test evidence:** src/fi_platform/curves/models.py:InterpolatedCurve; application/dashboard.py; no volatility-surface schema or quote data found.
- **Limitation:** Yield interpolation cannot be reused as a volatility surface without new domains/quote semantics. No verified option quote dataset.
- **Proposed improvement:** Add pricing/volatility_surface.py with a dedicated quote/config schema; explicit synthetic surface and no extrapolation by default.
- **Mathematics:** Strike/expiry or log-moneyness/total-variance representation; convention-specific price bounds, strike monotonicity/convexity and meaningful calendar checks.
- **Validation:** Node recovery, interpolation-choice sensitivity, constructed arbitrage violations, missing/duplicate quotes and domain/extrapolation controls. Discrete sanity tests are not full continuous arbitrage proof.
- **Priority:** B / Phase 2
- **Deliverable:** Research 2D surface and diagnostics; a swaption expiry-tenor-strike cube is not silently added.

### C1

- **Existing capability:** Independent formula/reference tests, sensitivities, failure gates and M8 findings are established.
- **Source/test evidence:** src/fi_platform/validation/reference.py; validation/governance.py:decision; tests/test_validation.py; docs/numerical_validation_register.md.
- **Limitation:** Current references cover existing financial calculations and five detailed ML models, not the new short-rate/option models.
- **Proposed improvement:** Extend validation with separate short_rates_reference.py and options_reference.py plus model-specific verification scripts; preserve existing references.
- **Mathematics:** Analytical identities, finite-difference Greeks, MC uncertainty, boundary/stability, calibration residuals/identifiability and model risk.
- **Validation:** Every new model gets independent critical-formula comparisons, sensitivity/limit cases and frozen regression examples; no production approval inferred.
- **Priority:** C / embedded in Phases 1-3
- **Deliverable:** New-model validation reports with evidence, tolerances and residual limitations.

### C2

- **Existing capability:** Duration, convexity, DV01/key rates, historical/parametric/MC VaR, ES, stress and backtests exist.
- **Source/test evidence:** src/fi_platform/risk/portfolio.py:portfolio_risk; market_risk/models.py:forecast; tests/test_risk.py; tests/test_market_risk.py.
- **Limitation:** ScenarioPricer compiles fixed cash-flow/simple-forward swap terms; it does not support option exercise or stochastic recalibration. Key rates are zero-node risk.
- **Proposed improvement:** Extend supported position/value adapters only after new pricers validate; keep current fast bond/swap path and regression benchmarks.
- **Mathematics:** Currency/sign normalization, bump-and-reprice options, frozen-parameter versus recalibrated risk, joint/discount/projection scenarios.
- **Validation:** Portfolio additivity, long/short cancellation, option Greeks and independent scenarios; distinguish physical risk scenarios from Q pricing within each scenario.
- **Priority:** C / Phase 3
- **Deliverable:** Documented option/model risk integration without changing old risk meanings.

### C3

- **Existing capability:** Chronological selection includes simple baselines and retains negative held-out findings.
- **Source/test evidence:** src/fi_platform/timeseries/study.py:select_validation; ml/study.py:select,heldout; tests/test_ml.py:test_selection_validation_only_tie_break_and_no_test_dependency.
- **Limitation:** Selection minimizes one validation-window score. No multi-fold consistency/complexity rule; examined 2024-2025 outcomes cannot become untouched holdout.
- **Proposed improvement:** Add a predeclared fold-based eligibility/promotion policy, baseline eligibility and explicit selected-versus-promoted statuses.
- **Mathematics:** Target-specific losses, fold aggregation, uncertainty, consistent baseline comparison and complexity tie-breaking without future leakage.
- **Validation:** Constructed baseline-dominance and tie/failure tests; future-outcome mutation invariance; no retroactive reselection on final test.
- **Priority:** C/E / Phase 5
- **Deliverable:** Selection protocol and failure/defer decisions; honest negative findings preserved.

### C4

- **Existing capability:** Credit already has PD calibration, Brier, AUC/Gini/KS, reliability, mature-outcome backtests and documented pooled LGD/CCF/EAD/EL.
- **Source/test evidence:** src/fi_platform/credit/metrics.py:evaluate,reliability,loss_components; credit/scorecard.py:calibrate; tests/test_credit.py:test_reliability_prob_one_and_wilson_extremes,test_calibrator_monotone_and_improves_own_fit.
- **Limitation:** Synthetic cohorts only; same validation partition selects regularization, calibration and threshold, explicitly not independent performance evidence. No general real-data onboarding contract.
- **Proposed improvement:** Preserve existing metrics; in Phase 5 evaluate temporal calibration/selection separation and capability documentation. Add real data only if lawful public inputs are actually obtained.
- **Mathematics:** Probability calibration versus discrimination, outcome availability, class imbalance, loss components and calibration-sample reuse.
- **Validation:** Existing hand/reference checks plus temporal split and calibration isolation tests for any protocol change; retain synthetic labels and final-test non-refitting.
- **Priority:** C/E / Phase 5
- **Deliverable:** Evidence-backed retention of existing credit work; targeted calibration-protocol improvement rather than duplicate metrics.

### D1

- **Existing capability:** Versioned package, JSON configurations, model cards, shared service envelopes and 54-entry inventory exist.
- **Source/test evidence:** src/fi_platform/application/service.py:envelope,model_inventory; validation/governance.py:validate_cards; config/ml/study_stable.json.
- **Limitation:** No uniform execution contract for stochastic models, measure/parameter provenance, calibration result and run status; public API accepts generic dict bodies.
- **Proposed improvement:** Add small dataclass/typed request-result contracts for new models; extend inventory rather than introduce another registry framework.
- **Mathematics:** Explicit P/Q measure, units/time basis, model/config/data versions, parameters, RNG settings and calibration diagnostics.
- **Validation:** Roundtrip, invalid parameters, schema-version rejection, missing provenance and unsupported model/instrument tests.
- **Priority:** D / minimal contracts Phase 1; integration Phase 4
- **Deliverable:** Versioned new-model contracts and backward-compatible API schema.

### D2

- **Existing capability:** SQL stores observations, versions, ingestion/monitoring and investigations; research studies persist JSON/CSV.
- **Source/test evidence:** src/fi_platform/database.py; migrations.py:LATEST=2; exceptions/ledger.py; sql/schema.sql; tests/test_completion.py:test_upgrade_preserves_legacy_observations.
- **Limitation:** No calibration-run/model-execution tables or consistent transaction linking configurations, inputs, parameters, diagnostics and outputs.
- **Proposed improvement:** Add a narrowly scoped run/result persistence adapter and additive migration when Phase 4 requirements are finalized; preserve archival DBs.
- **Mathematics:** Run/config/content identity, status transitions, immutable input hashes and finite numeric JSON serialization.
- **Validation:** SQLite and PostgreSQL migration/replay, failure rollback, concurrent/status updates and before/after archive hashes.
- **Priority:** D / Phase 4
- **Deliverable:** Queryable model-run/calibration metadata with durable artifact references.

### D3

- **Existing capability:** Authenticated deployed API, bounded bodies/workloads, typed query parameters and eleven dashboard pages work.
- **Source/test evidence:** src/fi_platform/application/api.py:create_app; application/service.py:calculate; tests/test_application.py:test_api_auth_and_body_limit; tests/test_dashboard.py.
- **Limitation:** No new-model execution/calibration endpoints; limited nested OpenAPI typing. Empty API token intentionally permits local mode, so production-style fail-closed deployment must be explicit.
- **Proposed improvement:** Add bounded model endpoints and typed bodies/responses; preserve old routes; make local-versus-authenticated deployment mode explicit before broadening use.
- **Mathematics:** Safe workload bounds, domain-consistent requests, clear numerical/calibration failure status and provenance-preserving outputs.
- **Validation:** Unauthorized/oversized requests, missing config, wrong types, failed calibration, API-to-engine equality and actual container acceptance.
- **Priority:** D / Phase 4
- **Deliverable:** Model execution API and focused dashboard workspaces; no assumed async/distributed platform.

### D4

- **Existing capability:** Ingestion logging/receipts and explicit service exceptions exist.
- **Source/test evidence:** src/fi_platform/pipeline.py; treasury.py; application/api.py; scripts/start_platform.py; tests/test_history.py:test_early_network_failure_is_audited_without_secret_message.
- **Limitation:** No consistent model-run correlation ID, calibration-stage events or model-specific diagnostics logging.
- **Proposed improvement:** Extend current logging with structured run events and bounded diagnostic summaries; keep credentials/large arrays out of logs.
- **Mathematics:** State transition semantics, error classification and immutable reproducibility context.
- **Validation:** Failure-path log capture and secret-redaction controls; align persisted status with returned execution result.
- **Priority:** D / Phase 4
- **Deliverable:** Structured model-run observability using existing logging tools.

### D5

- **Existing capability:** Pinned locks/images/Actions, PostgreSQL tests, notebook/container jobs and security checks exist.
- **Source/test evidence:** .github/workflows/ci.yml; .github/workflows/quality.yml; Dockerfile; .devcontainer/Dockerfile; requirements-app-lock.txt.
- **Limitation:** No new-model tests yet. Existing test/notebook job timeouts must accommodate simulation/calibration studies. Apt package installation is not a byte-identical OS snapshot.
- **Proposed improvement:** Extend existing jobs and artifact retention; keep deterministic fast tests separate from bounded statistical studies; review timings before any split/new dependency.
- **Mathematics:** Seed/version reproducibility, deterministic versus stochastic tolerances and numerical precision across platforms.
- **Validation:** Fresh Linux container and Windows checks, archive preservation, pinned installation/advisory scan and exact-revision CI.
- **Priority:** D / all phases; finalize Phase 6
- **Deliverable:** Reproducible new-model CI/evidence with unchanged existing jobs until measured changes justify adaptation.

### E1

- **Existing capability:** M6/M7 have train/validation/test partitions, training-only features/scalers and frozen test parameters.
- **Source/test evidence:** src/fi_platform/timeseries/service.py:statistics_request; ml/service.py:ml_request; tests/test_timeseries.py:test_causal_features_exact_lags_and_future_perturbation.
- **Limitation:** One-step causal state updates are not repeated walk-forward parameter selection/refitting. M8 monthly shadow refits monitor, rather than select and evaluate a full forecasting protocol.
- **Proposed improvement:** Add timeseries/walk_forward.py shared by M6/M7; explicit expanding/rolling windows, refit schedule and target-information cutoffs.
- **Mathematics:** Chronological nested tuning; transformations fit per training fold; gap/embargo only when target overlap or information timing requires it.
- **Validation:** Fold boundary tests, future perturbations, per-fold fit/scaler evidence, failed-fold reporting, deterministic repeated runs and aggregate RMSE/MAE/target losses.
- **Priority:** E / Phase 5
- **Deliverable:** Walk-forward study with full prediction/provenance records, without replacing legacy evidence.

### E2

- **Existing capability:** Residual diagnostics, annual metrics, drift/shadow stability, PCA, anomaly tests and explanation tools exist.
- **Source/test evidence:** src/fi_platform/timeseries/diagnostics.py; ml/study.py:heldout,seed_stability,explain; validation/service.py:replay; tests/test_validation.py.
- **Limitation:** Diagnostics are tied to existing fixed splits; supervised direction calibration and repeated-fold feature stability are not a common fitted protocol.
- **Proposed improvement:** Extend the walk-forward outputs with residual/regime/feature and probability-calibration diagnostics, fitted within each allowed information set.
- **Mathematics:** Proper probability scores, dependence-aware diagnostics, frozen regime definitions and noncausal interpretation of SHAP/PDP.
- **Validation:** Unchanged earlier outputs under future mutation; synthetic miscalibration controls; fold/regime comparisons and leakage-free calibrator fit.
- **Priority:** E / Phase 5
- **Deliverable:** Useful diagnostic extensions; no deep learning or score-only tuning.

### EDU

- **Existing capability:** Existing mathematical module docs, nine main notebooks, numerical register and Hinglish/interview walkthroughs exist.
- **Source/test evidence:** docs/project_walkthrough_hinglish.md; docs/interview_guide.md; docs/numerical_validation_register.md; notebook inventory.
- **Limitation:** No structured Brownian/Ito/SDE-to-model-development curriculum or step-by-step derivations for newly requested models.
- **Proposed improvement:** Create docs/model_development_learning_guide/ with per-model derivations, implementation explanations, calibration, validation, questions and independent exercises alongside each phase.
- **Mathematics:** Brownian increments/quadratic variation, Ito, SDE measures, affine/Feynman-Kac pricing, numerical integration, Greeks and calibration identifiability.
- **Validation:** Worked small cases reconciled to executed examples; fresh notebook execution; explicit common mistakes and limitations; personal mastery not machine-certified.
- **Priority:** All phases
- **Deliverable:** Complete model learning chapters as their implementations are delivered; curriculum in Phase 0 is a plan only.

### DOC

- **Existing capability:** Original 200-row/20-deliverable evidence mapping and reports are present.
- **Source/test evidence:** docs/specification/acceptance.json; scripts/verify_original_scope.py; docs/original_scope_closure_2026-11-16.md.
- **Limitation:** Original acceptance does not include this upgrade; its passing status must not imply stochastic/derivative completion.
- **Proposed improvement:** Keep a separate upgrade matrix and extend model inventory, architecture, README, limitations and phase release reports as evidence arrives.
- **Mathematics:** Distinguish implemented/tested/reference-validated/partial/missing and research versus live use.
- **Validation:** Exact test/reference evidence for every new capability; fresh final baseline and failed-attempt record; source/asset checksum verification.
- **Priority:** All phases / final Phase 6
- **Deliverable:** Upgrade acceptance report and versioned public/synthetic evidence, GitHub and OneDrive delivery.

### DATA

- **Existing capability:** Public Treasury par-yield history and labelled synthetic credit are preserved; no option quote dataset in current configuration.
- **Source/test evidence:** config/timeseries/study.json; config/credit/study.json; docs/history_backfill.md; dependency/source inventory.
- **Limitation:** Ten-year yield changes are not observed instantaneous short rates; par estimates are not executable OIS instruments. No verified option-volatility market surface for Q calibration.
- **Proposed improvement:** Begin with separate labelled synthetic rate paths/curves/option quotes with generators, seeds and manifests; evaluate lawful public calibration data before making any market-fit claim.
- **Mathematics:** Separate physical estimation, risk-neutral calibration and arbitrary initial-curve fit; identify units, sampling intervals, instrument/quote convention and measurement error.
- **Validation:** Synthetic recovery with estimation uncertainty, quote holdout and identifiability checks; hashes and no mixing with protected history/credit datasets.
- **Priority:** Prerequisite / Phase 1 onward
- **Deliverable:** Data-source/parameter-provenance contract and clearly labelled calibration fixtures.

## Dependency compatibility

| Package | Installed / locked version |
|---|---|
| numpy | 2.5.4 |
| scipy | 1.18.1 |
| pandas | 3.1.1 |
| QuantLib | 1.44 |
| statsmodels | 0.15.0 |
| arch | 8.0.0 |
| scikit-learn | 1.9.1 |
| xgboost | 3.4.1 |
| lightgbm | 4.7.0 |
| SQLAlchemy | 2.0.57 |
| psycopg | 3.3.9 |
| fastapi | 0.163.1 |
| pydantic | 2.14.3 |
| streamlit | 1.67.0 |
| pytest | 9.2.0 |

Core numerical versions agree across the runtime, notebook and application locks. `pip check` passed. Existing NumPy/SciPy provide RNG, noncentral-chi-square, optimization and integration primitives; QuantLib reference objects and Black pricing were exercised successfully. No new numerical package is justified for the initial phases. API bindings required for later calibration must still be exercised with realistic cases before those features are accepted.

Primary implementation references consulted: [QuantLib Vasicek](https://github.com/lballabio/QuantLib/blob/master/ql/models/shortrate/onefactormodels/vasicek.cpp), [CIR](https://github.com/lballabio/QuantLib/blob/master/ql/models/shortrate/onefactormodels/coxingersollross.cpp), [Hull-White](https://github.com/lballabio/QuantLib/blob/master/ql/models/shortrate/onefactormodels/hullwhite.cpp), and [SciPy noncentral chi-square](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ncx2.html). These are design references, not frozen platform validation results; installed versions are recorded above. Freeze reference revisions during numerical implementation.

## External operations and honest status

- Daily GitHub ingestion remains configured at 13:00 IST Monday-Sunday. Audit inspection still found zero schedule-triggered runs; successful manual runs are distinct evidence.
- Branch protection remains disabled under the previously recorded GitHub plan restriction. No billing, repository visibility, scheduler or Codespace changes are part of this audit.
- Institutional independence, production suitability, new prospective outcomes and user interview mastery cannot be established by this audit.
- Source and evidence use public or explicitly synthetic data; credentials/runtime state remain excluded from publication.

Phase 0 acceptance is audit/plan/baseline delivery. It does **not** mark Phase 1-6 implementations, full model-learning chapters, or new independent numerical validations complete.
