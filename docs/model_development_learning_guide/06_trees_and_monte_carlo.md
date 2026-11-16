# CRR trees and variance-reduced Monte Carlo

## 1. Intuition

A tree makes future exercise choices explicit; Monte Carlo estimates an expected
payoff from independent random scenarios. A European payoff can be priced from an
exact GBM terminal draw. American exercise requires a conditional decision rule;
the implemented American engine is the tree, not a naive terminal-payoff MC.

## 2. Assumptions

The same constant-volatility, deterministic continuous-carry GBM assumptions as
the analytical chapter. CRR has a finite exercise grid. MC prices European calls
and puts; it is not a barrier, Asian or American option engine.

## 3. Equations

For step h=T/n, define u=exp(s*sqrt(h)), d=1/u and
`p=[exp((r-q)h)-d]/(u-d)`. Backward continuation is
`V=exp(-rh)[p V_up+(1-p)V_down]`. American nodes take `max(continuation,intrinsic)`.

Terminal Monte Carlo uses `S_T=S exp((r-q-s^2/2)T+s*sqrt(T)Z)`.
For independent discounted payoffs Y_i, price estimate is their mean,
SE=sample_sd(Y)/sqrt(n), and an approximate 95% interval is mean +/- 1.959964*SE.

## 4. Derivations

Matching the one-step expected growth `p*u+(1-p)*d=exp((r-q)h)` yields p. With two
future stock outcomes, replication determines the same risk-neutral valuation.
The tree delta uses `(V_up-V_down)/(S*u-S*d)` at the first layer. The Snell-envelope
recursion explains why American exercise takes a maximum at every permitted node.

For a control X with known mean mu_X, use `Y_c=Y-beta*(X-mu_X)`. Its variance is
`Var(Y)+beta^2 Var(X)-2beta Cov(Y,X)`, minimized by beta*=Cov(Y,X)/Var(X).
Here X is the discounted terminal asset, with mean S exp(-qT). Estimate beta on an
independent pilot sample. Conditional on the pilot, the main estimator remains
unbiased; fitting beta on the same sample introduces a different finite-sample issue.

Antithetic simulation pairs Z and -Z. The independent observations are pair means,
not the individual correlated path payoffs. For m pairs, SE is sd(pair means)/sqrt(m).
When combining antithetic and control methods, fit/apply the control to pair means.

## 5. Numerical controls and interpretation

Tree step count changes both time and exercise discretization. CRR convergence
often oscillates with odd/even n; monotone error reduction is not an acceptance
requirement. Invalid p outside [0,1] is rejected rather than clipped. Zero-volatility
American valuation searches the deterministic exercise grid. Terminal overflow is
rejected; step count is bounded at 4,000.

MC uses PCG64 with SeedSequence child streams for main and pilot, records both
sample counts, and requires even sizes for antithetic methods. The variance ratio
compares raw and controlled estimators using the same independent-unit definition.
It does not silently compare paths to pairs. Negative control estimates are retained
with their uncertainty rather than clipped into an apparently unbiased price.

## 6. Algorithms and complexity

The recombining tree stores one layer: O(n) memory and O(n^2) work. Terminal GBM
MC is O(N) in time/memory and has no time-discretization bias for this payoff.
Antithetic pairs halve the number of independent sampling units for a fixed path
budget. Control methods also incur pilot work; a smaller SE is not free computation.

## 7. Python walkthrough

```python
from fi_platform.pricing.options import crr, european_mc
print(crr(100,100,1,.05,.2,kind='put',steps=800,exercise='american'))
print(european_mc(100,100,1,.03,.2,dividend=.01,
                 paths=64000,seed=17,method='antithetic_control'))
```

Methods are `plain`, `antithetic`, `control`, `antithetic_control`. Returned records
include SE, CI, beta, pilot count and effective independent-unit count.

## 8. Calibration and convergence studies

These numerical methods price a supplied model; they do not independently identify
volatility. Use analytical/market quote calibration separately, then vary tree
steps or MC budget. The study retains odd/even tree grids and fixed seeds 17,29,71
at 4,000,16,000,64,000 paths. No seed is rerolled to obtain desirable coverage.

## 9. Validation

A two-step hand tree with S=K=100,u=1.2,d=1/1.2,r=q=0 has p=5/11 and call price
`44*(5/11)^2`. High-step European trees are compared to analytical prices and delta.
American tests cover immediate put exercise, dividends and the no-early-exercise
call condition when q=0,r>=0. That condition is not asserted for negative rates or
dividend-paying assets.

MC is compared to analytical prices, using a fixed 5-SE regression gate while
reporting actual 95% interval coverage. The final study has 63 covered intervals
out of 72 displayed experiments; nine misses are retained. These experiments reuse
seeds, nested sample sizes, call/put payoffs and methods, so they are correlated
and do not form 72 independent coverage trials. Neither 63/72 nor passing a 5-SE
gate certifies general nominal coverage. Larger independent-seed coverage research
would be a distinct statistical study.

## 10. Limitations/use cases

CRR is an exercise/convergence benchmark, not an optimal engine for every payoff.
MC normal intervals can be unreliable for rare-event payoffs or small samples.
No payoff hits do not prove zero true value. Variance reduction is payoff-dependent
and must be measured, not assumed. Integration/model error is absent only for the
specified exact-terminal GBM example, not for every rate simulation.

## 11. Interview questions and answers

**Why can a tree error oscillate?** Strike alignment changes with grid parity.

**Why is the antithetic SE not computed on 2m raw payoffs?** The two payoffs in
each pair are dependent; treating them as independent gives the wrong variance.

**Why a pilot?** It separates coefficient estimation from the pricing sample and
makes the conditional-unbiasedness argument straightforward.

**Is every 95% interval expected to contain the truth?** No. For a correctly
calibrated procedure, misses are part of repeated-sampling behaviour; correlated
experiments complicate empirical coverage interpretation further.

## 12. Exercises

1. Derive the hand tree above and compute its first-layer delta.
2. Compare n=100 and n=101, then n=800 and n=801; plot signed price errors.
3. Derive the antithetic estimator variance including covariance between Z/-Z payoffs.
4. Recompute SE once on pairs and once incorrectly on raw payoffs; explain the gap.
5. Double N and measure SE change over fixed seeds; explain why one realization
   need not scale by exactly 1/sqrt(2).
