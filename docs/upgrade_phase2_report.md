# Phase 2: derivatives pricing and numerical methods

This extends the Phase 1 baseline `cad8704bfc4c38aeea3e09e7c3b6c9a00956936c`.
It implements the agreed research scope B1-B6 with an explicit instrument/model/
method support matrix. Existing models, data archives, dashboard and daily workflow
are preserved. New capabilities are available through Python, CLI and notebooks;
portfolio integration is Phase 3 and new-model SQL/API/UI integration is Phase 4.

## Implemented modules

| Exact module | Functionality |
|---|---|
| `pricing/options/contracts.py` | Numeric domains, discount validation, price checks and Greek units |
| `pricing/options/black76.py` | Forward calls/puts, stable tail/ATM calculations, forward Greeks, separate discount/time conventions |
| `pricing/options/black_scholes.py` | Spot calls/puts with continuous dividends; delta/gamma/vega/theta/rho/dividend rho and explicit limits |
| `pricing/options/implied_vol.py` | Bounded Brent inversion, no-arbitrage bounds, residual/vega diagnostics and nonidentifiable/unbracketed statuses |
| `pricing/options/binomial.py` | Own CRR backward induction, European/American exercise, first-layer delta, invalid-probability rejection |
| `pricing/options/monte_carlo.py` | Exact-terminal GBM, plain/antithetic/control/combined estimators, independent pilot, pair-level SE/CI |
| `pricing/rate_options.py` | Dated caplet/floorlet and European swaption contracts, existing schedules/curves, Black pricing, Gaussian exchange/Jamshidian, three-model conditional MC and finite-bump sensitivities |
| `pricing/volatility_surface.py` | Rectangular total-variance surface, linear/PCHIP comparison, explicit extrapolation, quote/interpolation diagnostics |
| `pricing/options/service.py` | Versioned synthetic study with reproducibility metadata and CSV/JSON reports |
| `validation/options_reference.py` | Separate lognormal/Gaussian conditional-payoff integration and bounded CIR backward PDE reference |
| `scripts/verify_derivatives.py` | Executed analytical/Greek/MC/tree/rate-option/PDE/surface numerical evidence |

The pricing formulas are own implementations. QuantLib provides existing financial
calendars and separate test/benchmark engines; production pricing does not wrap its
option pricing engine. Conditional rate-option references reuse already-validated
Phase 1 bond prices; their option integration/PDE/sampling approaches differ. This
is technical challenge, not a claim of separate organizational ownership.

## Supported instrument/model/method combinations

| Instrument | Method/model | Supported assumptions |
|---|---|---|
| European spot call/put | Black-Scholes | Continuous deterministic r/q, nonnegative spot/strike; explicit zero limits |
| European forward call/put | Unshifted Black-76 | Nonnegative forward/strike, positive discount; forward held fixed for named forward Greeks |
| European/American call/put | CRR | Constant r/q/vol, bounded grid, valid risk-neutral probabilities |
| European spot call/put | GBM MC | Exact terminal draw; no early exercise or path-dependent payoff claim |
| Caplet/floorlet | Black-76 | Projection/discount curves may differ; fixing expiry and payment discount distinct; known fixing mandatory on/before valuation |
| Payer/receiver swaption | Black-76 | European physical settlement, zero-spread vanilla underlying, explicit annuity; exercise no later than first floating fixing |
| Caplet/floorlet | Vasicek/Hull-White analytic | Gaussian bond exchange, fixing<=start, payment=end, nonnegative transformed bond strike |
| Payer/receiver swaption | Vasicek/Hull-White analytic | Positive-coefficient Jamshidian decomposition, nonnegative fixed coupon, final fixed payment at floating maturity |
| Caplet/floorlet/swaption | Vasicek/CIR/Hull-White conditional MC | Single model curve, Q dynamics; caplet payment lag supported; stated vanilla swap restrictions remain |
| Model option sensitivities | Gaussian analytic finite difference | Explicit state/parameter bumps; HW parameter bumps refit same initial curve |
| Model option sensitivities | Three-model finite-bump MC | Independent up/down streams and sampling SE; CIR boundary and parameter domains enforced |
| Strike-expiry surface | Linear/PCHIP total variance | One common flat-forward underlying, deterministic discount, bounded rectangular quote domain |

Unsupported methods raise errors. This delivery does not claim Bermudan/cash-settled
swaption pricing, arbitrary negative-coupon analytic decomposition, shifted/normal
Black, stochastic dual-curve basis dynamics, exotic/path-dependent options or a
full swaption volatility cube. These are not silently substituted by another model.

## Executed results

- **669 tests passed; zero failures, errors or skips.** This includes the existing
  603 and **66 new Phase 2 cases**, including real PostgreSQL integration in the
  full suite. One pre-existing Starlette/HTTPX deprecation warning remains.
- Combined line/branch coverage **85.3263%**; statement coverage 89.6360%, branch
  coverage 74.3613%. These are coverage measures, not correctness probabilities.
- **135 separate numerical comparisons passed**, recorded in
  [verification.json](../artifacts/upgrade_phase2_2026-11-16/verification.json) and
  [numerical_benchmarks.csv](../artifacts/upgrade_phase2_2026-11-16/numerical_benchmarks.csv).
- The new [notebook](../notebooks/11_Phase2_Derivatives.ipynb) executed **10 code
  cells and 9 plots with zero errors** in a fresh kernel; [standalone HTML](../notebooks/11_Phase2_Derivatives.html)
  is available without running Python.
- **626 baseline archived files remained byte-for-byte unchanged**; source/config/
  report/notebook hashes and dependency consistency were checked. The
  [local acceptance receipt](../artifacts/upgrade_phase2_2026-11-16/local_acceptance.json)
  records the actual local result. Exact published-revision CI receipts are supplied
  with the release; their success is not inferred from local tests.

For the declared synthetic S=K=100,T=1,r=.03,q=.01,vol=.20 example:

| Output | Call | Put |
|---|---:|---:|
| Price | 8.827321225 | 6.866891205 |
| Spot delta | 0.573495979 | -0.416553855 |
| Gamma | 0.019357588 | 0.019357588 |
| Vega per one percentage point | 0.387151754 | 0.387151754 |

IV inversion recovers the supplied .20 volatility. The separate canonical r=.05,
q=0 call fixture is 10.4505835722; the two examples have intentionally different carry.

MC study: 72 displayed combinations of call/put, three fixed seeds, three sample
sizes and four methods. **63/72 nominal 95% intervals covered the analytical
price; nine misses remain visible.** They are correlated experiments using nested
samples/common seeds and related payoffs, so this is not an independent coverage
certification. The predeclared regression gate is 5 SE, not a guarantee that every
95% interval covers. No seed was changed to force coverage.

CIR PDE reference refinement used 801/1601/3201 rate points. Final caplet and payer
swaption references were approximately .005069111 and .018009792 per unit notional;
last-grid changes were about 5.13e-6 and 1.22e-5, below the retained 2e-5 budget.
Changing the remote boundary from .5 to .6 at equal spacing did not change these
reported values at printed precision. This is evidence for the tested cases, not
a universal PDE error bound. CIR MC discount-integration error is separately studied.

The synthetic mixture surface passed quote and 41x41 interpolation-grid bounds,
strike monotonicity/convexity and normalized calendar checks for both methods.
Deliberately inconsistent quote fixtures failed, as required. These checks do not
prove global absence of arbitrage between sampled points or outside the domain.

## Requirement-to-evidence map

| Requirement | Primary implementation / executed challenge |
|---|---|
| B1 calls/puts/parity | Own BS/Black formula; `test_formulas_quantlib_quadrature_and_parity`; canonical fixture |
| B1 Greeks | `test_bs_greek_bump_ladder`; signed theta/rho/carry definitions and multiple bump sizes |
| B1 IV and limits | `test_implied_vol_round_trip`, `test_iv_bounds_and_unidentifiable_cases`, `test_boundaries` |
| B2 forward prices/Greeks | `test_black_greek_conventions`; explicit payment horizon and frozen-forward conventions |
| B2 numerical stability | `test_tiny_vol_atm_and_underflow_tails_preserve_bounds_and_parity`; log/erf implementation |
| B3 tree/early exercise/delta | `test_crr_convergence_delta_and_american`, `test_tree_hand_two_step_and_exercise_conditions`; odd/even convergence CSV |
| B4 GBM/SE/CI | `test_mc_fixed_seeds_and_variance_reduction`; exact terminal law and 72 retained experiments |
| B4 variance reduction | `test_antithetic_se_uses_pairs_and_invalid_mc`; independent pilot and reported effective units/beta/variance ratios |
| B5 dated cap/floor | `test_dated_black_parity_fixings_and_dual_curves`, `test_caplet_quantlib_engines`; explicit fixing/payment semantics |
| B5 Gaussian model valuation | `test_gaussian_caplet_exchange_against_integrated_payoff`, `test_jamshidian_mc_and_parity` |
| B5 swaption references | `test_dated_swaption_quantlib_black_and_hull_white`; propagated library root-precision budget |
| B5 CIR valuation | `test_cir_pde_reference_semigroup_and_grid_convergence`; separate backward PDE, grid/boundary studies and MC comparison |
| B5 sensitivities/support | `model_sensitivities`, `model_mc_sensitivity`, `test_mc_finite_bump_sensitivity_reports_sampling_error`; unsupported-combination tests |
| B6 surface | `test_surface_reproduction_and_diagnostics`, `test_surface_reports_bad_quotes_and_rejects_domains`; surface comparison CSV |
| Engineering/reproduction | `test_derivatives_cli_service_and_report_provenance`; immutable output, units, source/config hashes and versions |
| Learning/interview | Worked chapters [05](model_development_learning_guide/05_black_scholes_black76.md), [06](model_development_learning_guide/06_trees_and_monte_carlo.md), [07](model_development_learning_guide/07_rate_options.md), [08](model_development_learning_guide/08_volatility_surfaces.md), with derivations/Q&A/exercises |

Selectors live in `tests/test_options.py` and `tests/test_rate_options_surface.py`.
The original specification's acceptance map remains separate from this upgrade map.

## Findings resolved and limitations retained

1. Deep OTM/tiny-volatility calculations could subtract huge negative log-CDF
   values and incorrectly reject a valid underflowed price. Log-scaled underflow
   handling and an ATM erf expression fixed this; regression tests cover tails/parity.
2. The first CIR PDE grids failed the declared accuracy budget. They were refined,
   not accepted by widening the budget. Initial failed checks and resolution are in
   [development_findings.json](../artifacts/upgrade_phase2_2026-11-16/development_findings.json).
3. A cap-engine comparison initially mixed fixing and accrual-start expiry. Tests
   now align the library's assumption and independently validate the lagged payoff.
4. QuantLib's Jamshidian root tolerance propagates into a measurable price error.
   The benchmark derives that error budget; tighter own root/parity/integration
   checks remain. Matching a library without aligning conventions is insufficient.
5. CIR discount integration, bounded PDE grids, finite-difference truncation and
   MC sampling error remain distinct numerical limitations. Sparse/rare payoff
   samples can make normal CIs unreliable; zero hits do not prove zero true value.
6. All new quotes/history/instruments are synthetic. No live-market calibration,
   independent human approval, production operating history or profitability is claimed.
7. No dependencies were added/upgraded. The daily GitHub ingestion schedule and
   operations-data branch are unchanged. Container CI is not a claim that a running
   Codespace has been upgraded or that the new models already have dashboard pages.

## Reproduce and inspect

```text
fi-data derivatives --request config/options/synthetic_study.json --output artifacts/my_derivatives_study
python scripts/verify_derivatives.py --output artifacts/my_derivatives_validation
python -m pytest tests/test_options.py tests/test_rate_options_surface.py -q
python scripts/execute_walkthrough.py --notebook 11_Phase2_Derivatives.ipynb --minimum-plots 9 --output-dir artifacts/my_derivatives_notebook
```

Choose fresh output directories. Local development evidence reports its base SHA,
dirty state and exact source hashes honestly. Hosted clean-commit evidence is
downloaded separately for release packaging. GitHub asset and local OneDrive file
hashes are verified; local copying does not prove cloud synchronization.

Primary convention/precision references: [QuantLib Black formula](https://github.com/lballabio/QuantLib/blob/master/ql/pricingengines/blackformula.cpp),
[analytic cap/floor engine](https://github.com/lballabio/QuantLib/blob/master/ql/pricingengines/capfloor/analyticcapfloorengine.cpp),
[Jamshidian engine](https://github.com/lballabio/QuantLib/blob/master/ql/pricingengines/swaption/jamshidianswaptionengine.cpp),
and [Hull-White bond-option source](https://github.com/lballabio/QuantLib/blob/master/ql/models/shortrate/onefactormodels/hullwhite.cpp).
These live source links are design references; executed evidence records the
installed numerical-library versions. No production formula delegates its answer
to those reference pricing engines.
