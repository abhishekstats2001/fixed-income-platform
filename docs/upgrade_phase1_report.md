# Phase 1: stochastic interest-rate model development

This extends the Phase 0 audited baseline `e17830e` with research implementations
of Vasicek, CIR and Hull-White. Original M1-M10 datasets, models and evidence remain
preserved. The new models are available through Python, the `short-rates` CLI and
an executed notebook. New-model API/dashboard/SQL integration remains Phase 4.

## What was built

| Module | Delivered functionality |
|---|---|
| `short_rates/contracts.py` | Explicit P/Q pricing restriction, bounded path grids, PCG64 seeds, stable OU loadings, joint state/integral draws, sampling statistics |
| `short_rates/vasicek.py` | Exact and Euler simulation, moments, Gaussian-integral affine bond prices, zero yields, instantaneous forwards, state Greeks |
| `short_rates/cir.py` | Exact noncentral-chi-square states, explicit zero-df atom, deterministic limit, Feller diagnostic, affine bond prices and state Greeks |
| `short_rates/initial_curve.py` | C2 log-discount curve with origin, forward derivatives and no extrapolation; model-curve adapter compatible with existing dated pricing |
| `short_rates/hull_white.py` | Time-dependent drift, initial-curve fit, exact shifted-OU simulation/integrals, conditional bonds, moments/Greeks and zero-coupon bond options |
| `short_rates/estimation.py` | Vasicek/CIR physical transition MLE, nonuniform intervals, multistart/bounds, residuals, local observed-information uncertainty and failure reporting |
| `short_rates/calibration.py` | Risk-neutral bond/option price fits, weights, bounds, starts, residual acceptance, rank/conditioning and weak-identification diagnostics |
| `short_rates/service.py` | Synthetic comparative study, provenance/config/source hashes, versions, seeds, CSV paths/curves/sensitivities and immutable result directories |
| `validation/short_rates_reference.py` | Separate Riccati/PDE integrations and Gaussian quadrature references, independent of the production affine-price formulas |
| `scripts/verify_short_rates.py` | Reproducible references, fixed-seed MC, CIR coupled-grid study, parameter recovery and negative identification control |

No additional dependencies were installed. The model version is 1.0.0 inside the
new contracts; the existing application remains release 0.13.0.

## Results and evidence

The final full local regression ran **603 tests, all passed, no failures/errors/
skips**: the original 550 plus **53 new tests**. Combined statement/branch coverage
was **84.6570%** (statement coverage 88.8207%, branch coverage 73.9858%). One existing
Starlette/HTTPX deprecation warning remains. Local acceptance checks also verified
that **610 baseline archived files remain byte-for-byte unchanged** and source,
configuration, numerical-evidence and notebook hashes match their receipts.
The published exact-revision CI execution receipt is supplied with the private
release, rather than claiming an unobserved hosted result in this document.

The [numerical verification](../artifacts/upgrade_phase1_2026-11-16/verification.json)
contains **38 passing numerical comparisons**, separate from pytest case counts.
The six fixed-seed Gaussian MC intervals happened to cover their analytical price
in this execution; that is not a guarantee or a coverage certification. Independent
checks include QuantLib, numerical Riccati/PDE integration, Gaussian-integral
quadrature, finite differences and simulated moments.

Example five-year discounts per unit notional, from the declared synthetic study:

| Model | Analytic price | MC estimate | Sampling SE | Integration method |
|---|---:|---:|---:|---|
| Vasicek | 0.832492845 | 0.832147182 | 0.000309981 | Exact joint Gaussian |
| CIR | 0.833351314 | 0.834112897 | 0.000454743 | Exact states, trapezoidal integral |
| Hull-White | 0.831104284 | 0.830660084 | 0.000417050 | Exact shifted Gaussian |

These are different model assumptions/parameters, not a performance ranking.
Vasicek/CIR start at .03; Hull-White starts at the curve-implied instantaneous rate
approximately .030613735. All model/Q-calibration inputs are synthetic.

All three synthetic calibration examples fitted their target prices to about
1.1e-16 maximum absolute residual in this run. That near-exact fit is expected for
noiseless same-model generated quotes. It is not live-market accuracy or evidence
of globally unique parameters. Local Jacobian condition numbers were approximately
5,107 (Vasicek), 19,003 (CIR), and 288 (Hull-White). The implemented warning threshold
is 1e6, or deficient numerical rank, or an active parameter bound; being below it
does not prove well-identified economic parameters. All starting-point outcomes are
retained, including unsuccessful/poor fits.

The CIR coupled grid study reduced the mean coarse-minus-finest price difference
from about 2.01e-4 (8 steps) to 6.69e-6 (128 steps), using 256 steps as the comparison
grid. The finest grid remains approximate. Sampling uncertainty, paired differences
and the declared regression bias allowance are all in the receipt.

The [executed notebook](../notebooks/10_Phase1_Short_Rate_Models.ipynb) has **7 code
cells, 8 embedded graphs, zero execution errors**, verified in a fresh kernel.
Download/open [standalone HTML](../notebooks/10_Phase1_Short_Rate_Models.html) to see
the plots without running Python. Archived Treasury inputs were hash-checked before
and after notebook execution and remained unchanged.

## Requirement-to-evidence map

| Requirement | Implementation / test / evidence |
|---|---|
| A1 OU derivation/assumptions | [Vasicek chapter](model_development_learning_guide/02_vasicek.md), sections 1-5 |
| A1 exact/Euler and mean reversion | `Vasicek.simulate`, `moments`; `test_joint_gaussian_mc_prices_and_moments`, `test_euler_deterministic_convergence_and_reproducibility`, `test_euler_stochastic_discrete_moments_and_joint_integral_covariance` |
| A1 estimation and Q calibration | `estimate`, `calibrate`; `test_physical_likelihood_recovery_with_uncertainty`, `test_synthetic_bond_calibration_and_poor_fit`; study JSON |
| A1 pricing/yields/forwards | `bond`, `yield_rate`, `instantaneous_forward`, `ModelCurve.forward_rate`; independent prices/limits and dated-curve tests |
| A1 sensitivity/MC | State Greeks/finite differences; parameter CSV; three fixed-seed Gaussian MC comparisons and independent quadrature |
| A2 derivation/Feller | [CIR chapter](model_development_learning_guide/03_cir.md), sections 3-6 |
| A2 nonnegative simulation/boundaries | Exact ncx2 and zero-df Poisson mixture; `test_cir_boundaries_and_riccati`, invalid-state tests |
| A2 estimation/calibration | Strictly positive observed-state MLE with explicit unsupported zero-observation policy; synthetic bond calibration/recovery receipts |
| A2 pricing/MC stability | Riccati/QuantLib comparison, sigma=0/tiny sigma/zero-state tests; coupled integration-grid study |
| A3 drift/curve | `HullWhite.theta`, `SmoothDiscountCurve`; `test_hull_white_initial_fit_pde_and_drift` |
| A3 conditional bonds/simulation | Backward PDE/QuantLib, exact state/integral moments, fixed-seed discounted MC |
| A3 sensitivities | State finite differences and fixed-state a/sigma parameter sensitivities in CSV |
| A3 rate-option foundation | Bond-call/put primitive, parity, zero volatility/expiry, QuantLib and discounted MC tests; instrument-level caplets/swaptions reserved for Phase 2 |
| A3 curve fit/calibration diagnostics | Nodes/between-node fit and separately calibrated synthetic bond-option cross-section; rank/starts/residuals |
| A4 comparison | Table below, study CSV/JSON, executed notebook and this limitations register |
| Learning | [Foundations](model_development_learning_guide/01_stochastic_foundations.md) and three model chapters, each with the requested twelve elements |
| Reproducibility | Numeric config, PCG64 seed, version/source/input hashes, immutable outputs, fresh-kernel receipt, CI and release manifest |

Test selectors reside in `tests/test_short_rates_models.py` and
`tests/test_short_rates_estimation.py`. The original 200-row scope map remains
separate; it is not relabelled as acceptance for this upgrade.

## Model comparison

| Property | Vasicek | CIR | Hull-White |
|---|---|---|---|
| Dynamics | Constant-volatility OU | Square-root diffusion | OU factor plus deterministic shift |
| Rate behaviour | Gaussian, possibly negative | Nonnegative, boundary regime explicit | Gaussian, possibly negative |
| Mean reversion | Toward constant theta | Toward constant theta | OU factor mean reversion; fitted time-dependent level |
| Analytical tractability | Gaussian moments/integral; affine bonds | ncx2 states; affine bonds | Gaussian moments/integral, affine bonds, bond options |
| Initial-curve flexibility | Restricted family | Restricted family | Exact fit to supported initial spline |
| Calibration | Historical P and synthetic Q bonds | Historical P and synthetic Q bonds | Initial curve plus distinct Q option calibration |
| Numerical issues | Small-k cancellation, weak k/sigma identification | Boundary/likelihood numerics, integrated discount bias | Curve derivatives, convention mismatch, weak option information |
| Computational trade-off | Normal draws plus exact integral | ncx2 draws; refining discount grid increases work | Gaussian draws plus curve/shift evaluations |
| Suitable research use | Derivation, Gaussian comparisons | Positive-rate/boundary studies | Curve-consistent rate-option foundation |

Each implemented simulator is O(paths*steps) in time and stored-path memory;
maximum accepted workload is five million path/grid cells. Full path storage uses
both rates and integrals. Analytical pricing avoids that cost. Runtime rankings
depend on grid, machine and numerical library; no universal speed claim is made.

## Limitations, defects encountered and completion boundary

- Development found a QuantLib Python binding argument mismatch and a notebook
  label-string syntax error; both were corrected and the relevant executions
  passed. The first hosted notebook run also exposed reliance on the local editable
  package installation; its bootstrap now explicitly locates the repository `src`
  directory, matching the existing notebooks, so a fresh checkout is supported.
  A curve-knot derivative comparison needed a smaller finite-difference
  step because spline smoothness changes the truncation behaviour at knots.
- Vasicek local optimization can terminate successfully at an unacceptable fit.
  This is retained as a negative test and rejected by residual acceptance; it is
  not hidden by treating solver termination as model completion.
- MLE uses bounded parameter domains. Standard errors are asymptotic/local;
  unidentifiable or boundary fits do not receive invented uncertainty estimates.
  The six recovery experiments are synthetic diagnostics, not coverage validation.
- CIR integral simulation is approximate; extreme sampler noncentralities and
  rounded-zero likelihoods are outside the supported estimation/numerical domain.
- The C2 log-discount interpolation is an explicit research convention; it does
  not prove global arbitrage-free or economically reasonable forwards for every input.
- New models have technical reference validation, not independent human approval,
  production operating evidence, real option quote calibration or trading results.
- Broader portfolio risk integration remains Phase 3. New SQL model-run storage,
  typed HTTP model endpoints and dashboard controls remain Phase 4. Phase 5 temporal
  studies and Phase 6 final upgrade acceptance remain outstanding.
- The existing daily workflow, operations-data branch and cloud-running application
  are not migrated or restarted by this model-library delivery. Hosted CI checks
  the container builds; it does not imply a continuously running deployment.

## Reproduction and review

```text
python -m pytest tests/test_short_rates_models.py tests/test_short_rates_estimation.py -q
python scripts/verify_short_rates.py --output artifacts/my_phase1_validation
fi-data short-rates --request config/short_rates/synthetic_study.json --output artifacts/my_phase1_study
python scripts/execute_walkthrough.py --notebook 10_Phase1_Short_Rate_Models.ipynb --minimum-plots 8 --output-dir artifacts/my_phase1_notebook
```

Use fresh output directories. Local development evidence accurately records its
base revision plus `working_tree_dirty=true` and numerical source hashes; it must
not be presented as a clean final-commit run. The release includes independently
downloaded CI artifacts for the exact published commit. Uploaded asset hashes and
the local OneDrive copy are verified separately; local copying is not proof of
OneDrive cloud synchronization.

Primary implementation/reference material: [QuantLib Vasicek source](https://github.com/lballabio/QuantLib/blob/master/ql/models/shortrate/onefactormodels/vasicek.cpp),
[CIR source](https://github.com/lballabio/QuantLib/blob/master/ql/models/shortrate/onefactormodels/coxingersollross.cpp),
[Hull-White source](https://github.com/lballabio/QuantLib/blob/master/ql/models/shortrate/onefactormodels/hullwhite.cpp),
and [SciPy noncentral chi-square documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ncx2.html).
These live design-reference links are distinct from the installed-library version
and numerical results recorded in evidence. The production financial formulas are
implemented locally; they do not call QuantLib wrappers for their answers.
