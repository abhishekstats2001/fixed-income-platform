# Calculation-level technical validation register

The derivatives upgrade has a separate [Phase 2 support/evidence map](upgrade_phase2_report.md),
covering analytical Greeks/IV, tree exercise, MC sampling units, dated rate-option
conventions, CIR PDE references and surface diagnostics. Its acceptance boundaries
remain separate from the original scope register below.

The new short-rate upgrade has a separate [Phase 1 requirement/evidence
map](upgrade_phase1_report.md#requirement-to-evidence-map), covering own Vasicek,
CIR and Hull-White prices, state/integral simulations, P estimation and Q calibration.
Its numerical references and acceptance scope supplement the original register below.

This register closes the ambiguity between an implemented calculation, a passing
behavioral test, a numerical reference and an externally approved model. Read it
with [the original scope map](original_scope_acceptance.md). Methods, notation,
financial conventions and edge cases are in the linked milestone documents.
Exact test selectors are recorded in `specification/acceptance.json`; CI checks
that those functions exist and actually ran without failures or skips.

| Calculation family | Technical challenge and evidence | What this does not establish |
|---|---|---|
| Input rates, units, quality, dates | Literal XML fixtures; 1 percent = 0.01; duplicate/null/stale fixtures; selected-version replay; independent QuantLib publication calendar. [M1](m1_data_engine.md) | Source economic correctness; point-in-time vintages; FRED is not an independent market source. |
| Par bootstrap | Independent triangular linear system and flat-par closed form; coupon repricing. [M2](m2_yield_curves.md) | Actual OIS instrument calibration. |
| Linear/cubic zero interpolation | Flat-curve identities, node recovery, forward/discount identity, historical holdout/gate studies. [M2](m2_yield_curves.md) | Every interpolation scheme is economically admissible on every date. |
| NS/NSS | Separate scalar loading formulas, small-time limits, synthetic parameter/quote recovery, held-out quotes and starting-point sensitivity. [M2](m2_yield_curves.md) | Globally unique optimal parameters. Rejected dates remain rejected. |
| Cash flows/accrual/day counts | Hand schedules, leap/stub/EOM fixtures, literal day fractions and QuantLib comparisons. [M3](m3_pricing.md) | Fully independent calendar implementation: QuantLib calendar primitives are shared. |
| Bond PV/clean/dirty/YTM | Own discounted cash-flow and yield-root implementation versus QuantLib; zero-bond formulas; scale/round-trip/negative-yield tests. [M3](m3_pricing.md) | Optional, defaultable, amortizing or ex-coupon products. |
| Basic swap | Own legs versus QuantLib single/dual curves; telescoping identity, fair-rate zero NPV, payer/receiver and fixing controls. [M3](m3_pricing.md) | Overnight compounding or market quote calibration. |
| Duration/convexity/DV01 | Analytical zero-bond formulas, QuantLib Greeks, bump-size convergence and currency/face scaling. [M4](m4_interest_rate_risk.md) | Model-free hedging accuracy. |
| Key rates/portfolio scenarios | Analytical bond buckets versus central full repricing/QuantLib; partition identity and signed aggregation. [M4](m4_interest_rate_risk.md) | Par-quote hedge sensitivities: shocks are continuous-zero changes. |
| Historical VaR/ES | Hand order-statistic/fractional-tail/tie examples and contribution sums. [M5](m5_market_risk.md) | Well-estimated extreme tails from small samples. |
| Gaussian/MC risk | Gaussian quantile/ES/Euler formulas; nonlinear lognormal zero-bond loss benchmark at several seeds/sample sizes; M3 repricing comparisons. [M5](m5_market_risk.md) | Correct empirical distribution assumptions or real trading P&L. |
| Backtest statistics | Published coverage example, zero/all-exception boundary checks, gaps and causal rolling windows. [M5](m5_market_risk.md) | Regulatory approval or proof of model adequacy from a nonsignificant p-value. |
| Descriptive/OLS/HAC/logistic statistics | Hand moments, direct least squares, explicit Newey-West covariance, score equations and separate QR/Newton solver for reviewed models. [M6](m6_statistics_time_series.md), [M8](m8_model_validation.md) | Reliable causal inference from observational forecasts. |
| ADF/KPSS/ACF/PACF | ADF/KPSS versus separate `arch` implementation; hand autocorrelation fixtures and degenerate input checks. [M6](m6_statistics_time_series.md) | Stationarity proven by one test or independent reimplementation of all higher-lag library routines. |
| AR/MA/ARIMA forecasts | **Five new scalar innovation-recursion comparisons** for AR1, AR5, MA1, MA2 and ARIMA111; fixed parameters, correct mean/drift/differencing, long burn-in; one-step variance and future-prefix checks. [M6](m6_statistics_time_series.md) | A separately written likelihood optimizer or Kalman filter. Burn-in comparison does not validate initial diffuse-state behavior. |
| GARCH/rolling variance | Own recursion versus library forecast and hand variance recursion; volatility windows and future perturbations. [M6](m6_statistics_time_series.md) | Independent optimizer or correct conditional-volatility specification. |
| ML regression/classification | OLS/logistic equations, leaf means, forest tree average, all-candidate finite/prefix checks, chronological selection and hand/library losses. [M7](m7_machine_learning.md) | Independent retraining implementation for every hyperparameter candidate. |
| Selected boosting predictions/features | Separate LightGBM/XGBoost exported-tree traversal, independent feature reconstruction and `bp-8dp-v2` contract perturbations. [Current repair](remediation.md) | All floating-point boundary cases or improved predictive performance. |
| PCA/K-Means/Isolation Forest | Covariance eigenvalues/reconstruction; cluster centers/transitions and training-only scaling; controlled anomaly injections and threshold isolation. [M7](m7_machine_learning.md) | A separately implemented Isolation Forest or real anomaly ground truth. |
| SHAP/PDP/importance | Native TreeSHAP additivity, direct-average partial dependence and blocked permutation protocol. [M7](m7_machine_learning.md) | Additivity uniquely proves Shapley correctness; correlated features permit causal interpretation. |
| Drift/performance/parameters | Hand PSI bins, synthetic covariate/performance deterioration, conditional residual proxies and as-of shadow fits. [M8](m8_model_validation.md) | Causally identified concept drift, calibrated universal thresholds or independent human approval. |
| Exception metrics/workflow | Hand z/MAD, strict threshold boundaries, controlled rule injections, atomic state/event update and actual concurrency. [M9](m9_exception_monitoring.md) | All flagged public observations are errors or should be auto-resolved. |
| Credit PD/scorecard/LGD/EAD/EL | Hand WOE smoothing, points/log-odds inversion, weighted LGD/CCF, PD times LGD times EAD; independent logistic-score checks. [M10](m10_credit_risk.md) | Individual recovery model, lifetime ECL or real lending suitability. |
| Credit ranks/calibration/migration | Hand AUC/Gini/tied KS, Wilson limits, monotone calibration, transition counts/smoothing/absorbing default and mature-outcome backtests. [M10](m10_credit_risk.md) | Real borrower performance; inputs are explicitly synthetic. |

## Coverage and acceptance interpretation

The 54 inventory entries are 17 statistical/baseline series, 33 ML/baseline series
and four credit entries. They are not 54 independently approved models. Five
current selected/challenger models have detailed M8 development and reference
reviews; other candidates have the family-level checks above. All current selected
models must retain reference coverage when selection changes.

The register documents independent numerical methods where available and clearly
labels library/identity/behavioral checks elsewhere. It does not turn those weaker
checks into a claim that every underlying library algorithm was independently
reimplemented. A truly external reviewer would still need to challenge the design.

The original specification asks for a research platform and technical validation.
No enterprise production or organizational approval is inferred. Underperformance,
retained rejected curves and documented synthetic-data limitations are legitimate
research findings. Unknowns remain visible rather than being assigned a fabricated
completion percentage.
# Phase 3 option/model portfolio risk

The [Phase 3 report](upgrade_phase3_report.md) maps supported instruments, shock
policies, sixty executed numerical comparisons, uncertainty limitations and tests.
Its references separate price, finite-difference, calibration, sampling and
discretization budgets. It does not replace the original-scope register below.
## Phase 4 application evidence

Phase 4 reuses the existing numerical models; its 28 acceptance checks establish
typed HTTP requests, actual computation, persistence, reopening and artifact
integrity. They are engineering checks, not 28 new independent financial-price
benchmarks. The earlier 38/135/60 Phase 1/2/3 numerical comparisons remain separate
CI steps. See the [application scope and evidence report](upgrade_phase4_report.md)
and [executed receipt](../artifacts/upgrade_phase4_2026-11-17/verification.json).

## Phase 5 and final upgrade register

Phase 5 adds 180 candidate scoring comparisons and 15 selected-model/fold reference
checks. These use fitted parameters/state representations, so they do not establish
independent optimizer validation. All policy-selected forecasts are baselines in
the archived study. Credit financial/rank/calibration identities remain separate.
The 287 local acceptance checks become 290 in a fresh cross-platform reproduction;
many are loss/provenance checks, not distinct mathematical pricing benchmarks.

The current [upgrade matrix](upgrade_capability_matrix.md) and
[limitations register](upgrade_limitations.md) supplement the original 54-entry
M6/M7/credit inventory; they do not silently reclassify its candidates as approved.
Phase 6 checks named executed tests, fresh benchmark revisions and source/output
hashes, 717 original archive files, learning materials and executed notebooks.
Its teaching demo adds 12 bounded checks; it is not another production model.
