# Quantitative model-development interview walkthrough

This guide covers the extension, alongside the original [M1–M10 interview guide](interview_guide.md).
Use the [capability matrix](upgrade_capability_matrix.md) to tie each claim to code,
tests and executed evidence. State that all added calibration studies are synthetic,
Treasury observations are public, and no employer/client data is included.

## A defensible 60-second introduction

“I extended a fixed-income research platform with Vasicek, CIR and Hull-White
models, option pricing, model-based portfolio revaluation and chronological
forecast evaluation. I implemented mathematical formulas and numerical methods,
then challenged them using separate integration/PDE methods, QuantLib, identities,
finite differences and simulation error budgets. The application retains typed
inputs, calibration metadata and hashed outputs. The forecasting study retained
simple baselines because no complex challenger met all promotion gates. This is
reproducible research with stated restrictions, not a live trading system.”

Do not imply organizationally independent validation, production ownership or
real portfolio/lending performance that this project did not establish. Explain
which parts you have personally derived and reproduced; possessing generated
code or passing tests does not prove personal mastery.

## Ten-minute live route

| Time | Demonstrate | Evidence to open | What to explain |
|---|---|---|---|
| 0–1 min | Architecture and data boundaries | `docs/architecture.md` | Public Treasury vs synthetic rates/options/loans; P scenarios vs Q prices |
| 1–3 min | Derive and reproduce an OU bond | Notebook 15, first exercise; `short_rates/vasicek.py` | Gaussian integral mean/variance, convexity adjustment, exact states vs exact discounting |
| 3–4 min | Model choice | Learning chapters 02–04 | CIR boundary/Feller vs Gaussian negative rates; initial curve fit vs volatility calibration |
| 4–6 min | Price and challenge an option | Notebook 15 payoff/MC exercises; notebook 11 | Forward discount convention, parity, independent integration, SE vs discretization |
| 6–7 min | Risk aggregation | Notebook 12; `risk/revaluation.py` | Signed exposures, nonlinear repricing, frozen versus refitted curve policy |
| 7–8 min | Negative ML result | Walk-forward research page; notebook 14 | Mature information times, frozen promotion, retained baselines |
| 8–9 min | Engineering evidence | Model study page: run/save/reopen | Input/config hashes, SQL metadata, artifact retrieval, failure handling |
| 9–10 min | Limitations and proof | Project evidence page; release receipts | Separate tested/technical-reference/production claims; discuss a real limitation |

## Mathematics to derive on a whiteboard

For OU `dr = k(theta-r)dt + sigma dW`, solve by the integrating factor:
`r_T = theta+(r_0-theta)e^(-kT)+sigma*integral_0^T e^(-k(T-u))dW_u`.
Thus `E[r_T]=theta+(r_0-theta)e^(-kT)` and
`Var[r_T]=sigma^2(1-e^(-2kT))/(2k)`.
Integrate the SDE solution once more: with `B(T)=(1-e^(-kT))/k`,
`E[I_T]=theta*T+(r_0-theta)B(T)` and
`Var[I_T]=integral_0^T [sigma*(1-e^(-k(T-u)))/k]^2 du`.
Since I is normal under the stated Q model, `P(0,T)=exp(-E[I_T]+Var[I_T]/2)`.
`dP/dr_0=-B(T)P`. Show the k→0 limit separately; avoid subtracting nearly equal
exponentials naively in code. Notebook 15 integrates the kernel independently.

For Black-76, `F_T=F_0 exp(-sigma^2 T/2 + sigma sqrt(T) Z)` under its forward
pricing measure. Splitting the normal integral at the exercise threshold gives
`C=D[F_0 N(d1)-K N(d2)]`, with
`d1=(log(F_0/K)+sigma^2 T/2)/(sigma sqrt(T))`, `d2=d1-sigma sqrt(T)`.
Put-call parity is `C-P=D(F_0-K)`. The expiry in the distribution and payment
discount horizon are different inputs for a dated rate option.

## Questions with evidence-based answers

**Why not price with historically estimated parameters?** Historical estimation
describes P dynamics. Pricing assumes Q/forward-measure dynamics and a risk-premium
or calibration choice. The model contracts reject using P-labelled objects for Q
pricing; a synthetic Q calibration does not establish real-market parameters.

**What does the Feller condition establish?** For strictly positive initial CIR
state, `2*k*theta >= sigma^2` makes zero inaccessible in the usual nondegenerate
regime. Violating it does not license negative rates; zero can become attainable.
Exact transition sampling and explicit boundary atoms differ from clipping an
Euler path. The supported likelihood deliberately rejects observed zero states.

**Does a successful optimizer prove calibration?** No. Check price residuals,
multiple starts, parameter bounds and Jacobian rank. A repeated-maturity dataset
can fit prices while failing to identify several parameters. Negative fixtures
retain that distinction rather than suppressing a convergence warning.

**Why did some 95% Monte Carlo intervals miss?** Coverage is a sampling property,
not an instruction to change seeds. The archived derivative study has 63/72
nominal intervals covering the analytical value. Correlated experiments do not
form an independent coverage estimate. A separately declared 5-SE regression gate
is wider and must not be called a 95% confidence interval.

**What was a concrete numerical defect?** The initial Phase 3 caplet derivative
reference missed a payoff-kink contribution during quadrature. Splitting at the
exercise root fixed the reference without widening acceptance budgets. Show
`artifacts/upgrade_phase3_2026-11-17/development_findings.json` and the kink tests.

**What makes a validation reference independent?** A different numerical route
can challenge formula arithmetic: Gaussian integration, Riccati integration or a
backward PDE. Some adapters still share bond functions, fitted parameters or data.
ML exported-tree traversal checks scoring, not the training optimizer. Same
project authorship means none constitutes external organizational approval.

**Why keep baselines when XGBoost exists?** Model complexity must earn its place
through predeclared validation criteria. Phase 5 required a pooled gain, consistency
and bounded worst-fold deterioration. No complex candidate passed all gates.
Test results were not used to redefine those gates. State the negative result.

**How is leakage prevented?** Compare actual label maturity against forecast
origins; purge overlapping labels. Fit transforms on training and probability
calibration on a disjoint preceding block. Future-mutation tests protect earlier
predictions. Later prequential refits can use already mature earlier test history;
that is different from test-driven model selection.

**Why can calibration improve log loss but worsen Brier?** The losses weight
probability errors differently. The synthetic credit example does exactly this.
It also underpredicts average test defaults. Do not recalibrate on those test
outcomes or call synthetic discrimination real borrower performance.

**What fails after a process crash?** The running SQL record and partial files
remain; a later shared-store lock holder can mark the run interrupted. It is not
called complete or silently replaced. Hash retrieval, transactional status updates
and coordinated backups address different failure modes; no HA claim follows.

## Independent practice and readiness rubric

1. Implement the OU conditional mean/variance and integral-price calculation in a
   blank notebook; compare 1/3/5/10-year values with `scripts/interview_demo.py`.
2. Reproduce the Black payoff integral without calling the platform pricer, then
   add zero-expiry/zero-volatility cases. Explain why the demo alone is not a
   domain-complete replacement for the engine.
3. Run three MC budgets, report estimates/SE/95% intervals, and explain a miss.
   Derive why antithetic SE uses pair means, not individual correlated payoffs.
4. Introduce a future-label change and show which earlier forecasts must stay
   identical. Explain which later refits may legitimately change.
5. Choose one unsupported product from the limitations register. Explain the
   additional mathematics, data and validation needed before implementing it.

You are ready to defend a component when you can derive it, reproduce a small
case without copying the implementation, interpret a failed check, and name its
limits. The project supplies evidence and exercises; it cannot certify your
personal interview readiness automatically.
