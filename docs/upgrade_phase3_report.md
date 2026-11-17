# Phase 3: portfolio revaluation, model risk and validation

This extends baseline `55e032d85aa3fb1271e1470852f863148c6a59aa`. The agreed Phase 3
research scope connects supported Phase 1 models and Phase 2 rate options to
portfolio sensitivities, stress repricing, physical-factor market risk and existing
M8 governance contracts. The original cash-flow compiler and historical artifacts
are preserved. New SQL/API/dashboard controls remain Phase 4.

## Implemented modules and interfaces

| Exact module | Implemented functionality |
|---|---|
| `risk/revaluation.py` | `RateOptionPosition`; `CurveRevaluationPricer`; `SmoothZeroShock`; `HullWhiteCurvePricer`; `ModelStatePricer`; full Hessian/bump-ladder/stress report via `revaluation_risk` |
| `market_risk/revaluation.py` | Immutable labelled `FactorHistory`; `forecast_revaluation` using existing historical/MC/delta-normal VaR/ES; `rolling_revaluation_backtest` with strict information lag |
| `risk/upgrade.py` | Versioned bounded synthetic CLI study, calibration and monitoring studies, source/config/artifact hashes and immutable CSV/JSON output |
| `validation/revaluation_reference.py` | Separate Black payoff integration, exercise-kink-split Gaussian conditional-discount integration and five-point reference derivatives |
| `validation/derivatives_risk.py` | Explicit numerical-budget checks, residual/start diagnostics, parameter monitoring and eight model cards using existing M8 findings/decision contracts |
| `scripts/verify_model_risk.py` | Sixty executed numerical comparisons, Greek convergence and CIR PDE sensitivity refinement evidence |
| `tests/test_revaluation_risk.py`, `tests/test_model_risk_validation.py` | Legacy reconciliation, parity, affine derivatives, curve/state policy, domain gates, loss accounting, future-mutation and governance/CLI tests |

No new dependencies or alternative application framework were introduced. The
existing M4/M5/M8 entry points remain intact; the new CLI entry is `fi-data model-risk`.

## Supported pricing and risk matrix

| Portfolio/model | Pricing | Shock policy / boundaries |
|---|---|---|
| Existing fixed/zero bonds and vanilla swaps | Existing dated pricers | Joint, discount-only or projection-only M4 linear-hat zero-curve shocks |
| Black caplets/floorlets/European swaptions | Validated Phase 2 Black rate-option prices | Explicit discount/projection curves; fixed quote vol or a common additive vol factor |
| Hull-White bonds/swaps/Gaussian-supported rate options | Single Q model curve and analytic model options | Smooth cubic zero-node shocks; refit deterministic shift and initial r; freeze a/sigma |
| Vasicek/Hull-White bonds/swaps/Gaussian-supported rate options | Single Q model curve and analytic model options | Initial short-rate state shocks; freeze Q parameters and HW shift |
| CIR bonds/swaps | Analytic single Q model curve | Initial-state shock with nonnegative-state constraints |
| CIR option sensitivities | Separate Phase 2 conditional MC finite-bump estimates | Independent up/down sampling SE; challenged by PDE sensitivity refinement; excluded from deterministic portfolio VaR |

The analytic caplet/swaption restrictions from Phase 2 still apply. This adapter
does not imply stochastic dual-curve basis calibration, arbitrary negative-forward
Black pricing, a volatility cube, American/exotic portfolio pricing, or full
option-quote recalibration under shocks. Unsupported combinations fail explicitly.
Central derivatives crossing a model boundary are rejected rather than silently
switched to a different definition. Invalid MC risk scenarios abort the request;
no draws are dropped or clipped.

## What the risk numbers mean

All scenario factors are additive decimal inputs, named and ordered. Rate DV01 is
minus the rate derivative times 1e-4. Vega per volatility percentage point is the
vol derivative times .01. Signed quantities are retained; no risk is normalized by
a near-zero swap or portfolio NPV. Full repricing is compared with delta and the
complete cross-factor Hessian approximation.

HW curve-refit risk and frozen-shift state risk are different quantities. A zero's
parallel market-zero exposure is maturity T; its state exposure is B(a,T). The HW
curve adapter uses smooth cubic nodes, whereas the Black/legacy adapter uses the
existing piecewise-linear hats. Their nonparallel buckets are not interchangeable.

Historical and Gaussian-MC risk use full repricing under supplied P-factor changes.
Delta-normal uses the local gradient with the same physical covariance assumption.
Q pricing paths are rejected as P history. This is an explicit input contract, not
proof that a supplied empirical history obeys a true physical model.

Replay trains strictly before each realized factor date. It retains a frozen
valuation date/book and excludes carry, time roll, settlement and trading. The
default study contains **six sampled forecast dates**, so it is a demonstration,
not statistical coverage certification. Nonadjacent forecasts are excluded from
exception transition counts; insufficient independence evidence remains explicit.

## Executed numerical evidence

The final local full suite passed **725 tests**, including **56 new Phase 3
cases**, with zero failures/errors/skips and real PostgreSQL integration. Combined
line/branch coverage was **86.0664%** (statements 90.2238%, branches 75.3807%).
The existing Starlette/HTTPX deprecation warning remains. Dependency consistency
passed; **642 baseline archived files** remained byte-for-byte unchanged.

The final [numerical receipt](../artifacts/upgrade_phase3_2026-11-17/verification.json)
records **60 passed comparisons**, with each actual/reference/error/tolerance and
its deterministic, finite-difference, sampling, discretization, calibration or
accounting budget. Detailed outputs:

- [Numerical benchmarks](../artifacts/upgrade_phase3_2026-11-17/numerical_benchmarks.csv).
- [Greek bump convergence](../artifacts/upgrade_phase3_2026-11-17/greek_convergence.csv).
- [CIR sensitivity references](../artifacts/upgrade_phase3_2026-11-17/cir_sensitivity_reference.csv).
- [Study with model cards, forecasts and findings](../artifacts/upgrade_phase3_2026-11-17/study/report.json).
- [Final local acceptance and regression counts](../artifacts/upgrade_phase3_2026-11-17/local_acceptance.json).

The default synthetic portfolio's net value is approximately **66,131.65** currency
units. Selected frozen-date loss estimates (these are not actual trading losses):

| Method | 95% VaR | 95% ES | 99% VaR | 99% ES |
|---|---:|---:|---:|---:|
| Historical synthetic factors | 503.42 | 614.07 | 681.61 | 688.02 |
| Gaussian physical MC, full repricing | 464.55 | 570.93 | 652.42 | 732.33 |
| Delta-normal | 472.76 | 592.86 | 668.64 | 766.03 |

Differences reflect factor-sample and approximation choices; no method is promoted
solely for producing the smallest risk number. Tail sparsity is retained. Synthetic
Vasicek/CIR/HW calibrations meet the 1e-7 price-fit tolerance from multiple starts;
residual and identification diagnostics are separate. A synthetic HW sigma change
from .012 to .017 breaches the 25% monitoring threshold and remains a review finding.

The [executed notebook](../notebooks/12_Phase3_Portfolio_Risk.ipynb) and
[standalone HTML](../notebooks/12_Phase3_Portfolio_Risk.html) contain 13 code cells,
11 plots and an editable rate/volatility scenario preview. Local counts and hashes
are verified in the receipt; exact published-SHA hosted evidence is delivered with
the release. CI re-executes Phase 1/2 benchmarks and all previous walkthroughs too.

## Requirement-to-evidence map

| Phase 3 requirement | Concrete evidence |
|---|---|
| Preserve and reconcile old pricing path | `test_generic_adapter_reconciles_legacy_compiler_and_m4`, all three shock channels and signed positions |
| Price nonlinear products through validated pricers | `test_caplet_full_revaluation_against_separate_payoff_integration`, cap/floor parity across curve channels |
| Greeks, full Hessian and bump ladders | `test_signed_option_hedge_hessian_and_taylor_error`, `greek_convergence.csv`, five-point reference checks |
| Curve refit/frozen parameter policy | `test_hw_curve_refit_is_distinct_from_frozen_shift_state`, curve fit identity and smooth-forward derivative checks |
| Model-state risk and boundaries | `test_model_state_bond_risk_against_affine_derivatives`, model measure/domain/support rejection cases |
| Separate P scenarios from Q valuation | `FactorHistory`, forecast metadata and Q-history rejection test |
| VaR/ES and attribution | `test_factor_forecast_reuses_loss_positive_tail_metrics`, `test_full_revaluation_var_exposes_option_nonlinearity_and_attribution` |
| Lagged replay / no lookahead | `test_replay_is_strictly_lagged_and_future_mutation_cannot_change_forecasts` |
| Separate numerical error mechanisms | Sixty classified comparisons; CIR sensitivity grid refinement plus independent-sampling gate |
| Calibration / residual / start sensitivity | `calibration_study`, `calibration_diagnostics`, residual acceptance/identification distinction tests |
| Governance and monitoring integration | Eight validated M8-contract cards, retained findings, failed-check blocking and `live_approved=False` |
| Reproduction and training | Immutable CLI output/hash test; notebook; chapters [09](model_development_learning_guide/09_portfolio_revaluation_and_risk.md) and [10](model_development_learning_guide/10_numerical_validation_and_governance.md) |

## Findings resolved and limits retained

1. Initial model-bond test references assumed nominal maturity rather than the
   existing calendar-adjusted payment date. References now use actual cash-flow time.
2. Central differences at cubic knots have a different truncation order for the
   forward derivative. The test derives the leading derivative-jump budget.
3. The first numerical run failed Vasicek caplet state delta/gamma checks. Generic
   price quadrature missed a small exercise-kink contribution that became material
   after differencing. The Phase 3 reference now locates the payoff root and splits
   quadrature at it with tighter integration accuracy. **Acceptance budgets were
   retained.** New regression cases cover the issue; initial failed checks and the
   correction are preserved in `development_findings.json`.
4. Model parameters, factor distributions and option quotes remain synthetic.
   Technical reference code shares conventions/bond functions and project ownership;
   it is not independent organizational signoff.
5. CIR discount integration, finite PDE domains/grids, sampling intervals, payoff
   kinks and finite-difference errors remain declared limitations. Surface diagnostics
   from Phase 2 remain finite-grid checks, not a global arbitrage certificate.
6. Runtime API/dashboard code and the daily 13:00 IST ingestion workflow are unchanged.
   Passing container checks does not mean new Phase 3 model pages exist in the UI.

## Reproduction

```text
fi-data model-risk --request config/model_risk/synthetic_study.json --output artifacts/my_model_risk
python scripts/verify_model_risk.py --output artifacts/my_model_risk_validation
python -m pytest tests/test_revaluation_risk.py tests/test_model_risk_validation.py -q
python scripts/execute_walkthrough.py --notebook 12_Phase3_Portfolio_Risk.ipynb --minimum-plots 11 --output-dir artifacts/my_model_risk_notebook
```

Choose fresh output directories. The study is bounded at 50 positions, 12 curve
keys, 20,000 scenario rows/200,000 position-scenario valuations per call, and
explicitly smaller study/replay budgets. These are resource guards, not throughput
certification. Reproduce with the existing hash-locked dependencies. Source archives
without `.git` retain file hashes and null revision metadata. OneDrive delivery
confirms local file copying/hashes, not cloud synchronization.
