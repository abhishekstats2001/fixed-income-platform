# Numerical validation, calibration challenge and governance

## 1. Intuition

Code execution is only the first layer. Validation asks whether the financial
definition, conventions, numerical approximation and evidence support the intended
use. A passing test is neither a real-market calibration nor a human approval.

## 2. Assumptions

Phase 3 uses explicit synthetic parameters, instruments, quotes and physical
scenario generators. Benchmarks align measure, dates, discounting, payoff and units.
Separate reference algorithms are maintained by this same project: technical
independence does not establish organizational independence.

## 3. Equations and notation

For value x and reference r, a deterministic gate is

    |x-r| <= absolute_tolerance + relative_tolerance*|r|.

For calibration prices p_i(theta), targets q_i and weights w_i:

    minimize sum_i [w_i*(p_i(theta)-q_i)]^2
    residual_i = p_i(theta)-q_i
    RMSE = sqrt(mean(residual_i^2)).

Price fit, optimizer convergence, parameter uniqueness and economic plausibility
are distinct questions. A small residual can coexist with weak identification.

## 4. Derivation of error budgets

Central finite differences have truncation error and amplify price error roughly
as error_price/h for delta and error_price/h^2 for gamma. Reducing h indefinitely
can therefore make the answer worse. Compare a bump ladder with an independent
five-point reference, using an absolute budget near zero.

For independent up/down MC estimates, the central finite-bump sensitivity has
SE=sqrt(SE_up^2+SE_down^2)/(2h). That interval addresses sampling only. It excludes
finite-bump truncation, CIR discount-integral bias and PDE reference error.
Phase 3 checks PDE sensitivity refinement separately before the sampling gate.

## 5. Parameters and interpretation

Vasicek/CIR use kappa, theta, sigma; HW uses a, sigma and an initial curve.
Curve fitting is not option volatility calibration. The calibration study retains
all starts, objective, residuals, bounds, Jacobian diagnostics and successful-start
parameter ranges. Ranges include optimizer successes that can still fit poorly;
inspect their residuals before interpreting dispersion as identification evidence.

Parameter monitoring uses |new-old|/max(|old|, floor). The absolute floor makes a
near-zero denominator explicit. The example sigma shift .012 to .017 exceeds a
25% threshold and remains a recorded review finding, not an automatic deployment.

## 6. Numerical methods

- Legacy compiler versus full revaluation checks adapter consistency.
- Black option values are challenged by direct normal-payoff quadrature.
- Gaussian model options are challenged by state-density and conditional-discount
  integration, avoiding the production exchange/Jamshidian formulas.
- CIR sensitivity is challenged by a backward PDE on successively refined grids,
  plus separately reported Monte Carlo uncertainty.
- Five-point reference differences and central production differences have distinct
  truncation behavior; both still inherit their underlying pricing errors.

References share schedules, curve inputs and previously validated bond functions.
That dependency is disclosed; a reference that calls the production option price
would not independently challenge that option formula.

## 7. Python walkthrough

```python
from fi_platform.validation.derivatives_risk import numerical_check, parameter_monitor

check = numerical_check('price', 1.00000001, 1., 1e-7,
                        budget='deterministic_price')
monitor = parameter_monitor({'a':.2, 'sigma':.012},
                            {'a':.205, 'sigma':.017})
print(check['status'], monitor['status'])  # pass, review_required
```

Run `python scripts/verify_model_risk.py --output artifacts/my_model_risk_validation`
in a fresh directory. Inspect every check's budget, actual/reference, error and
tolerance. A failed run retains its evidence and exits unsuccessfully.

## 8. Calibration challenge

Repeat calibration from multiple declared starts. Report residual mean/RMSE/max,
successful and failed start counts, rank/conditioning and boundary status. A fit
that exceeds the declared price tolerance blocks numerical acceptance even when
the optimizer says success. Local Jacobian rank cannot establish global uniqueness.

The Phase 3 study repeats synthetic Vasicek/CIR bond-price fits and HW bond-option
fits. Earlier Phase 1/2 evidence remains preserved; the current hosted commit
re-executes those benchmark scripts as well as the new risk validation.

## 9. Evidence mapping and decision

Eight upgrade cards cover Vasicek, CIR, HW, Black formulas, CRR, option MC,
volatility surface and revaluation risk. They reuse existing M8 card, finding and
decision contracts. Any failed technical check yields `blocked_numerical_review`.
Passing checks yield `research_only_with_restrictions`; `live_approved` remains false.

Artifacts record configuration/source hashes, seed, versions, valuation policy,
factor names and numerical budgets. Local development receipts retain their dirty
base revision honestly. Release evidence separately records successful exact-SHA
hosted execution. Downloaded source archives can reproduce without Git metadata;
file hashes remain available, while revision/dirty fields become null.

## 10. Limitations and use cases

Research diagnostics do not establish model performance on real market quotes,
prospective coverage, continuous alerting, external signoff or production capacity.
Sampled surface sanity checks do not prove global arbitrage freedom. CIR grids and
sampling intervals retain separate limitations. API/SQL/UI integration follows in
Phase 4; temporal ML evaluation follows in Phase 5.

## 11. Interview questions with answers

- **Can successful optimization still be a failed calibration?** Yes: check price
  residuals, constraints and whether the fitted parameters are identifiable.
- **Why separate budgets?** Analytical rounding, finite differences, MC sampling
  and grid bias behave differently; one generic tolerance hides those mechanisms.
- **Are two code files independent validation?** Only if their mathematical or
  numerical paths provide a real challenge, with shared dependencies disclosed.
- **Does a drift flag close automatically after tests pass?** No. Findings preserve
  their owner/recommendation and human-approval boundary.
- **What does reproduction prove?** The supplied inputs/methods recover documented
  research results within stated budgets, not that assumptions fit future markets.

## 12. Exercises and reference calculations

1. If up/down price SEs are .001 and .002 with h=.01, derivative SE is
   sqrt(.001^2+.002^2)/.02=0.1118034. A smaller bump increases sampling amplification.
2. Residuals [1e-5,-1e-5] have zero mean but RMSE=1e-5. Mean residual alone hides error.
3. Sigma .012 to .017 changes by .005/.012=41.6667%; the 25% monitoring threshold
   flags review. It does not prove model failure or authorize recalibration.
4. Intentionally perturb a benchmark reference beyond its declared tolerance and
   verify that the governance decision blocks numerical acceptance.
