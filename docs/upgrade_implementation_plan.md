# Upgrade implementation plan - Phase 0

**Status update, 2026-11-17:** this remains the original Phase 0 plan below.
Phases 1–4 have delivered their versioned research/application scope. Phase 5
now has [chronological evaluation evidence](upgrade_phase5_report.md), a notebook,
dashboard workspace and learning chapter. [Phase 6 consolidated acceptance](upgrade_phase6_report.md)
now supplies the capability/limitations matrix, interview route, final regression
and exact-revision release evidence. Research restrictions remain explicit.
The original prospective wording below is historical planning context, not the
current implementation status.

This is the proposed extension of release 0.13.0, based on the
[source-backed gap assessment](upgrade_gap_assessment.md). The audited revision is
`7bda31cd690f3c7341f9b2ec1373400275c4b27a`. **Phase 0 produces an audit, baseline and
plan; the new models and architecture below are not implemented yet.**

The user's requested ordering is retained: present the audit before architectural
changes, then deliver controlled phases. Each phase includes its mathematics,
code, tests, independent numerical checks, examples, documentation and an honest
completion report. GitHub publication and a dated Hudson OneDrive delivery remain
part of each completed phase. No additional approval requirement is invented here.

## Design decisions established before coding

1. **Extend existing packages.** Keep `curves`, `pricing`, `risk`, `market_risk`,
   `timeseries`, `ml`, `credit`, `validation` and `application`. Add a small
   `short_rates` package and option-specific pricing modules. Avoid a second
   platform, registry, web framework, database or logging framework.
2. **Separate probability measures.** Historical estimation is under a stated
   physical-measure assumption; derivative valuation requires stated risk-neutral
   parameters/dynamics. A fitted historical mean-reversion coefficient is not
   automatically a market-calibrated pricing parameter. Carry measure, parameter
   source, input version and units in every relevant result; reject an incompatible
   pricing request rather than silently switch measures.
3. **Reuse existing financial conventions.** Use `ScheduleSpec`, dated cash flows,
   day counts, `DatedCurve`, curve horizons and existing rejection gates. Numerical
   model time is explicitly measured in years. Decimal rates, volatility units,
   notionals and Greek scaling are part of the request/output contract.
4. **Initial-curve fit is not volatility calibration.** Hull-White's curve-fitting
   shift and its mean-reversion/volatility calibration are separately reported.
   A curve alone does not provide sufficient option-volatility observations.
5. **Begin with transparent synthetic model-development data.** Persist the
   generator/seed/true parameters and distinguish rate paths, curves and option
   quotes. Do not overwrite historical Treasury data or claim their 10Y changes
   are an observed instantaneous short rate. No invented market quotes.
6. **Preserve legacy research.** Keep `raw-v1` and old reports/notebooks for
   reproduction; use `bp-8dp-v2` for new ML studies. The examined 2024-2025 holdout
   is retrospective evidence. Future prospective validation needs outcomes not
   already observed and a genuinely predeclared protocol.
7. **Keep execution simple.** Bounded synchronous calculations and immutable
   JSON/CSV artifacts first. Add SQL run metadata in Phase 4. Do not introduce
   queues, distributed simulation, a feature store or a generic plugin system
   without a demonstrated requirement.

## Proposed file map

Names under `short_rates/`, `pricing/options/` and the new validation/test groups
are **planned additions**. Existing filenames are extension points, not rewrite
targets. Small helper modules may be combined when separate files add no clarity.

| Phase | Planned additions | Existing files to extend/reuse | Acceptance output |
|---|---|---|---|
| 0 | These two documents; audit matrix and baseline evidence; learning curriculum | README navigation only | Audited capabilities, limitations, baseline and proposed plan |
| 1 | `src/fi_platform/short_rates/{contracts,vasicek,cir,hull_white,initial_curve,estimation,calibration,service}.py`; `validation/short_rates_reference.py`; `tests/test_short_rates_*.py`; `scripts/verify_short_rates.py`; `config/short_rates/*.json` | `curves/models.py`, `pricing/curves.py`, date helpers, CLI dispatch, current report/hash conventions | Three models, synthetic studies, technical references, comparison, learning chapters and executable walkthrough |
| 2 | `pricing/options/{contracts,black_scholes,black76,implied_vol,binomial,monte_carlo}.py`; `pricing/rate_options.py`; `pricing/volatility_surface.py`; `validation/options_reference.py`; corresponding tests, configs and verification scripts | `pricing/service.py`, `pricing/dates.py`, `pricing/swaps.py`, new short-rate adapters, CLI | Formula/tree/MC prices, rate options, surface diagnostics and convention/support matrix |
| 3 | Model/option risk benchmark reports and targeted new tests | `risk/{bonds,shocks,portfolio,service}.py`; `market_risk/{pricing,models,service}.py`; `validation/{governance,monitoring,service}.py` | Numerical validation, sensitivities and supported portfolio/risk integration |
| 4 | Small run-storage adapter and typed new-model API contracts; migration tests | `database.py`, `migrations.py`, `sql/schema.sql`, `application/{api,service,client,dashboard}.py`, launcher/configuration, CI and Compose where required | Persistent versioned runs, authenticated bounded endpoints, UI, transactional migrations and actual container execution |
| 5 | `timeseries/walk_forward.py`; walk-forward configs/results/tests | `timeseries/{data,study,service,evaluation}.py`; `ml/{study,service,models}.py`; `validation/{monitoring,service}.py`; `credit/{scorecard,metrics,service}.py` only where justified | Repeated temporal evaluation, baseline promotion policy, calibration/stability diagnostics; preserved existing credit metrics |
| 6 | Final upgrade acceptance report, capability/limitations matrix, evidence manifest and release | README, architecture, numerical register, model inventory, notebooks, tests and existing CI | Reproducible source/data/example release with exact-revision validation and GitHub/OneDrive checksums |

## Phase 1 - stochastic interest-rate models

Deliver in the order Vasicek -> CIR -> Hull-White -> comparison. Each model must
have its validation and learning chapter before being labelled complete.

### Shared minimum contract

Model configuration includes `schema_version`, `model_id`, `model_version`,
`measure`, `parameter_source`, `parameters`, time/compounding conventions, input
data/curve identity and synthetic/public label. Simulation adds seed, RNG family,
time grid, path count and discretization method. Calibration adds instruments,
objective/weights, constraints, starts, termination status and residuals. Results
include status, input/config hashes, numerical-library versions, source revision
and any warnings/restrictions. No arbitrary deserialization or executable pickle
is required for these numeric parameter models.

Differentiate path simulation, historical estimation and pricing calibration in
both interfaces and documentation. Invalid domains or failed optimizations produce
explicit unsuccessful results; an optimizer's successful termination is not alone
an acceptable fit or proof of identifiable parameters.

### Vasicek

- Derive the Ornstein-Uhlenbeck solution, conditional moments and affine
  zero-coupon price; explain mean reversion, negative-rate support and assumptions.
- Implement exact state transitions and Euler-Maruyama with comparable grids and
  controlled random inputs. Include stable near-zero mean-reversion evaluations
  and deterministic zero-volatility limits rather than cancellation-prone formulas.
- Estimate historical parameters from the transition likelihood, with interval
  handling and constraints documented. Separately calibrate Q parameters to
  labelled synthetic bond/curve prices; report residuals and weak identification.
- For MC discounting, validate the integral of the short rate as well as the rate
  endpoint. Exact endpoint simulation alone does not remove discount-integration
  bias. Use joint Gaussian state/integral sampling where appropriate and an
  independently checked quadrature/grid alternative.
- Return conditional bond prices, zero yields and finite/instantaneous forwards
  with clear domains. Compare own formulas, a separate reference, MC uncertainty
  and QuantLib under aligned pricing conventions.

### CIR

- Derive the square-root dynamics, affine price, transition law and Feller
  classification. Failure of the strict-positivity condition is not by itself
  proof that an exact CIR transition must produce negative rates.
- Use the noncentral-chi-square transition for supported nondegenerate parameters;
  handle deterministic/zero-state and limiting cases explicitly. Do not use
  silent clipping of a negative Euler result as a validated model.
- Separate historical transition-likelihood estimation from pricing calibration.
  Report constraints/Feller policy, optimizer status, residuals and sensitivity to
  starts. Inspect near-boundary likelihood numerics instead of replacing nonfinite
  values with an unexplained constant.
- Validate conditional moments/nonnegativity, boundary regimes and analytical
  bond prices. MC discounting must expose time-integration bias and show grid
  convergence; a confidence interval addresses sampling error, not that bias.

### Hull-White one-factor

- Use the prompt's drift convention `dr=[theta(t)-a*r]dt+sigma*dW`, not an
  undisclosed rescaling of theta. Derive the deterministic shift plus OU state
  representation and its relation to the initial discount curve.
- Existing `Curve.forward_rate(start,end)` is a finite-interval rate. Introduce
  a tested adapter for the instantaneous forward/derivative information actually
  required. Begin with smooth synthetic curves; explicitly support/reject knots,
  short-end joins and extrapolation. Do not blindly differentiate linear-zero data.
- Validate `P_model(0,T)=P_input(0,T)` on and between input nodes, conditional
  bond prices, simulated moments/integrated discount factors, and a/sigma
  sensitivities. Prepare the zero-coupon bond-option pricing foundation.
- Fit a/sigma to explicit synthetic option-price examples when those pricing
  primitives are validated; record missing market quotes and distinguish that
  calibration from fitting the initial curve. Instrument-level caplet/swaption
  coverage is completed in Phase 2.

The comparison report covers all A4 properties, model-dependent invalid inputs,
cost/accuracy and use cases. Tests must include parameter-recovery uncertainty and
identifiability; do not require every noisy finite sample to recover the truth
exactly. Preserve the original market datasets and all old benchmark hashes.

## Phase 2 - derivatives and numerical methods

1. **Analytical formulas and IV:** implement Black-Scholes with explicit carry and
   Black-76 with explicit forward/discount factor; calls/puts, Greeks, parity,
   boundaries and monotone bracketed IV solving. Declare theta/rho held-fixed
   variables and vega units. Check price bounds before solving; zero expiry,
   intrinsic-boundary prices and negligible vega may make IV nonunique/unidentifiable.
2. **CRR tree:** own risk-neutral backward induction and early exercise. Reject
   invalid transition probabilities rather than clip them. Use step sequences
   recognizing lattice oscillation; do not falsely require monotone convergence.
   Verify European analytic limits and American exercise examples under the
   correct dividend/rate assumptions.
3. **Option MC:** exact GBM transition, discounted payoffs, deterministic seeds,
   mean/SE/CI and sample-size studies. Treat antithetic pair averages as independent
   sampling units. Use an independently fitted/pilot or otherwise justified
   control coefficient; report effective sample count and actual variance ratio.
   Repeat across predeclared seeds; do not reroll seeds until a CI contains the truth.
4. **Rate options:** reuse schedules, fixing rules and curve discounting. Start
   with caplet/floorlet Black-76 and bond-option transforms, and European swaption
   benchmarks. Implement model-based valuation under Phase 1 Q dynamics. The
   proposed first analytic swaption route is one-factor Hull-White decomposition
   where its assumptions hold; appropriate conditional MC/numerical references
   cover other supported models. Explicitly record each model/instrument/method
   combination; unsupported combinations raise an error. Existing dual-curve
   deterministic swaps do not imply calibrated stochastic basis dynamics.
5. **Surface:** define underlying/quote convention before interpolation. Use a
   transparent bounded interpolation baseline and a documented challenger; inspect
   bounds, strike monotonicity/convexity and calendar consistency under appropriate
   common-underlying/carry assumptions. Reject inconsistent quote sets or report
   them as failed diagnostics; never silently fabricate missing quotes. A two-axis
   surface does not promise a full three-axis swaption cube or global arbitrage proof.

## Phase 3 - independent validation and risk

Validation is developed with each Phase 1/2 feature, then integrated here. Critical
reference formulas must not call the production formula being checked. Shared
NumPy/SciPy primitives and common project ownership remain disclosed. QuantLib
comparison supplements hand identities, separate equations and numerical methods.

Use finite-difference bump ladders for Greeks, sensible absolute/relative tolerances
near zero, convergence plots, calibration residual and parameter/starting-point
sensitivity, boundary cases, regression fixtures and explicit model restrictions.
Freeze units, benchmarks and tolerances before accepting outputs; investigate
failures rather than simply widening limits. Numerical budgets are model-specific:
analytical price/Greek errors, stochastic sampling errors and discretization bias
must be reported separately, not collapsed into one global tolerance.

Extend risk by invoking validated new product pricers. Do not insert nonlinear
option terms into the current fixed-cash-flow exponential compiler. Preserve the
existing fast path and compare any new generic revaluation adapter on old
instruments before adding options. State whether a curve shock freezes or refits
calibration parameters; those are different risk measures. Physical scenario
generation and risk-neutral valuation within scenarios remain separate.

## Phase 4 - model engineering and application integration

- Extend API/service/client/dashboard with typed, bounded model requests and
  results. Retain existing endpoints and research/approval flags. Test explicit
  authenticated deployment settings, not accidental authentication from an
  environment variable that might be absent.
- Persist configuration/version, input hashes, parameter values, calibration
  timestamp/objective/residuals, run status and artifact hashes. Propose an additive
  schema version only after the actual row/transaction requirements are known;
  verify both SQLite and PostgreSQL upgrades and rollback/failure behavior.
- Retain expensive paths/results as bounded artifacts rather than putting giant
  arrays in SQL rows or logs. Log structured IDs/stages/status without secrets.
- Exercise HTTP -> service -> model -> reference/persistence -> dashboard flows
  using synthetic fixtures and rejection cases. Verify a fresh container with
  supplied configuration. No HA, enterprise SSO or throughput certification is
  implied by these engineering controls.

## Phase 5 - forecasting, ML and credit

Implement one reusable chronological fold builder for M6/M7. Specify expanding or
rolling training windows, validation blocks, refit dates, minimum observations and
target horizon. Fit feature transformations, tuning and any probability calibrator
inside the permitted information set for each fold. For overlapping targets,
derive the necessary gap/embargo from their information times rather than using an
arbitrary number of days. Preserve final-test isolation and failed-fold evidence.

Use multiple predeclared validation folds to assess baseline-relative performance
and complexity. Distinguish a research candidate from a promoted forecast. A model
that fails the predeclared baseline-consistency policy remains a challenger; report
the decision explicitly. A policy-based baseline choice is not an undocumented
fallback after a failed fit. Do not relabel the already inspected holdout as fresh.

Extend per-fold RMSE/MAE/probability/variance losses, residual and regime diagnostics,
feature/seed stability and calibration summaries. Keep SHAP/PDP where useful and
retain noncausal explanations. A negative result remains valid research evidence.

Credit Brier, AUC, KS, calibration, LGD/EAD/EL and synthetic labels are already
implemented. Preserve them. Evaluate temporal separation/cross-fitting of selection
and calibration only within available mature training/validation cohorts. Document
any real-data adapter separately; obtaining borrower data is not assumed. No
test-set recalibration or actual lending-performance claim.

## Learning documentation and Phase 6 release

The [learning-guide curriculum](model_development_learning_guide/README.md) orders
Brownian motion, Ito, SDEs, model pricing, numerical methods, Greeks, calibration
and validation. Every major model chapter must contain all twelve requested
elements: intuition, assumptions, notation/equations, derivation, parameter meaning,
numerics, Python walkthrough, calibration, validation, limitations/use cases,
interview Q&A and independent exercises. Deliver worked chapters with their model,
not as a final documentation backlog. The Phase 0 curriculum is not a claim those
chapters are already written.

Final release acceptance requires:

- Old regression baseline preserved; all new unit, identity, domain, boundary,
  numerical/reference and integration checks executed. Report failures, errors,
  skips, coverage and measured runtime honestly.
- Cross-model comparison, calibration and validation artifacts plus reproducible
  examples/notebooks; all synthetic/public provenance explicit.
- Updated architecture, README, model inventory, assumptions/limitations and
  requirement-to-evidence coverage for the **upgrade**, separate from old scope.
- Actual dependency/security/container/CI results on the exact published commit;
  preserved historical hashes and secret-free source/delivery archives.
- Final states explicitly separate implemented, tested, technically reference-
  validated, partial, not implemented and not suitable for production use.
- Private GitHub delivery and a new dated Hudson OneDrive folder, with file hashes
  and verified remote revision/assets; local copy is not claimed as cloud sync.

## Sequencing and unresolved external conditions

The immediate next implementation is **Phase 1 / Vasicek**, together with the
minimal contracts, P/Q explanation and independent validation. CIR follows its
accepted pattern; Hull-White follows explicit curve adapter decisions. Phase 2
builds on those foundations. Phase 3 strengthens/integrates existing risk rather
than rebuilding it. Phase 4 exposes/persists the validated new models; Phase 5
changes forecasting protocols only after their audit findings are documented.

No exact duration or new-test count is promised before actual execution. Rate-model
identifiability, curve smoothness, MC numerical budgets and availability of real
option quotes are technical constraints to resolve with evidence. The unobserved
daily GitHub scheduled event and branch-protection plan restriction remain separate
operational conditions; do not change the daily 13:00 IST schedule or publicize the
private repository to make an upgrade acceptance table look complete.
