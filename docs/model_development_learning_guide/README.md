# Model-development learning guide: curriculum

**Phases 1–3: foundations, short-rate models, derivatives, risk and validation chapters are delivered.**
Read [Brownian motion, Ito and measures](01_stochastic_foundations.md),
[Vasicek](02_vasicek.md), [CIR](03_cir.md), and [Hull-White](04_hull_white.md).
The [executed Phase 1 notebook](../../notebooks/10_Phase1_Short_Rate_Models.ipynb)
contains visible simulation, pricing, calibration and uncertainty plots.
Continue with [Black-Scholes/Black-76 and IV](05_black_scholes_black76.md),
[trees and Monte Carlo](06_trees_and_monte_carlo.md), [rate options](07_rate_options.md)
and [volatility surfaces](08_volatility_surfaces.md). The
[Phase 2 notebook](../../notebooks/11_Phase2_Derivatives.ipynb) adds nine executed plots.
Continue with [portfolio revaluation and risk](09_portfolio_revaluation_and_risk.md)
and [numerical validation and governance](10_numerical_validation_and_governance.md).
The [Phase 3 notebook](../../notebooks/12_Phase3_Portfolio_Risk.ipynb) adds eleven plots
and an editable rate/volatility scenario preview. Phase 4 adds the
[application engineering chapter](11_model_application_engineering.md),
[executed notebook](../../notebooks/13_Phase4_Model_Application.ipynb), persistent
model runs and three dashboard workspaces.
Phase 5 adds [walk-forward and credit calibration](12_walk_forward_and_credit_calibration.md)
and the [executed eight-plot notebook](../../notebooks/14_Phase5_Walk_Forward.ipynb).
Phase 6 adds the [interview route and readiness rubric](../upgrade_interview_walkthrough.md),
[independent exercise notebook](../../notebooks/15_Phase6_Interview_and_Evidence.ipynb)
and [upgrade evidence matrix](../upgrade_capability_matrix.md). Major chapters 02–12
contain the twelve requested elements. Structural acceptance and executed examples
do not certify personal mathematical mastery; complete the independent exercises.
The existing [Hinglish platform walkthrough](../project_walkthrough_hinglish.md)
and [interview guide](../interview_guide.md) remain the guide to the current M1-M10
application. They do not claim to teach newly unimplemented models.

| Order | Topic / planned chapter | What the learner must be able to do | Delivery phase |
|---|---|---|---|
| 1 | Brownian motion and probability measures | Simulate increments, explain scaling/filtration and distinguish physical estimates from pricing assumptions | 1 |
| 2 | Ito's lemma and SDEs | Apply Ito to a stated function, identify drift/diffusion and explain why ordinary chain rules are insufficient | 1 |
| 3 | Vasicek | Derive OU moments and affine bond price; implement transitions/Euler, estimate parameters and reconcile MC discounting | 1 |
| 4 | CIR | Explain positivity/boundary regimes, transition law, likelihood and bond pricing; diagnose invalid simulations | 1 |
| 5 | Hull-White | Derive the curve-fitting shift, separate curve fit from volatility calibration and explain supported curve smoothness | 1 |
| 6 | Numerical pricing and Black formulas | Derive discounted payoffs, Black-Scholes/Black-76, parity, Greeks and robust implied-volatility inversion | 2 |
| 7 | Trees and Monte Carlo | Implement backward induction, early exercise, SE/CI, antithetic/control estimators and convergence studies | 2 |
| 8 | Rate options and volatility surfaces | Trace fixing/expiry/payment dates, transform payoffs, explain interpolation and sanity-check limitations | 2 |
| 9 | Calibration and model validation | Distinguish estimation, curve fit, price fit, identifiability and independent numerical challenge; interpret residuals | 1-3 |
| 10 | Risk and engineering | Trace model inputs through Greeks, portfolio repricing, persisted run metadata, API and dashboard | 3-4 |
| 11 | Temporal ML/credit evaluation | Build leakage-free walk-forward folds, defend baseline choices and separate ranking from PD calibration | 5 |
| 12 | Interview demonstration | Reproduce a small model from scratch, defend assumptions and show both successful checks and limitations | 6 |

Each major model chapter will have: financial intuition; assumptions; full
notation/equations; derivation; parameter interpretation; numerical method; Python
walkthrough; calibration; validation; limitations/use cases; interview questions
with answers; and exercises with small reference calculations.

Exercises must include independent work, not only copying library calls. Saved
outputs identify seeds, configurations, inputs and versions. A diagram or simulation
plot is an aid to understanding, not evidence of correct pricing by itself.

The implementation order and acceptance requirements are in the
[upgrade plan](../upgrade_implementation_plan.md). Personal understanding is assessed
by performing/explaining exercises, not certified by a generated file or test count.
