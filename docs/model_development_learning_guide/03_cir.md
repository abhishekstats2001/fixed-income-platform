# CIR: positive-state dynamics and boundary-aware simulation

## 1. Financial intuition

CIR reduces shock size near zero by using sigma*sqrt(r). It is useful when a
nonnegative short rate is part of the modelling assumption. It cannot represent
negative market short rates without an extension or shift.

## 2. Assumptions

dr=k(theta-r)dt+sigma*sqrt(r)dW, with k>0, theta>=0, sigma>=0 and r0>=0. Pricing
requires Q parameters. One continuous state, no default/jumps/stochastic basis.

## 3. Notation and Feller condition

For positive initial state and theta>0, 2k*theta>=sigma^2 is the usual unattainable
zero-boundary condition. If it fails, the process remains nonnegative but zero is
attainable; this does not justify rejecting all exact transitions. With theta=0,
zero is absorbing. The exposed `feller` flag is an inequality diagnostic; r0=0 and
deterministic degeneracies need the separate interpretation documented here.

    e=exp(-kh), u=1-e
    E[r(t+h)|r]=r*e+theta*u
    Var[r(t+h)|r]=sigma^2/k * [r*e*u+theta*u^2/2].

## 4. Pricing and transition derivation

Insert P=exp(A(h)-B(h)r) in the pricing PDE and match coefficients:

    B'=1-kB-(sigma^2/2)B^2,   A'=-k*theta*B,   A(0)=B(0)=0.

Let gamma=sqrt(k^2+2sigma^2), D=2gamma+(k-gamma)(1-exp(-gamma*h)). Then

    B=2(1-exp(-gamma*h))/D
    A=(2k*theta/sigma^2)*[log(2gamma/D)+(k-gamma)h/2].

This form avoids exp(gamma*h) overflow. The implementation evaluates gamma-k as
2sigma^2/(gamma+k), and uses log1p/expm1 for cancellation control. sigma=0 uses the
deterministic limit instead of division by zero.

The conditional law is c*ChiSquareNoncentral(df,nc), where

    c=sigma^2*(1-exp(-kh))/(4k)
    df=4k*theta/sigma^2
    nc=r*exp(-kh)/c.

To obtain the law, start with squared Bessel dynamics
`dY(u)=delta*du+2*sqrt(Y(u))*dB(u)`, `Y(0)=r0`. Define
`c(t)=sigma^2*(exp(kt)-1)/(4k)` and `r(t)=exp(-kt)*Y(c(t))`.
Ito plus the deterministic time change gives drift
`-k*r+exp(-kt)*delta*c'(t)=-k*r+delta*sigma^2/4` and diffusion
`2*exp(-kt/2)*sqrt(r)*sqrt(c'(t))=sigma*sqrt(r)`.
Choose delta=4k*theta/sigma^2. The squared-Bessel law is
`Y(u)/u ~ noncentral_chi_square(delta,r0/u)`; multiplying by exp(-kt)
gives the c, df and nc stated above (with c now the transition scale).
The noncentral chi-square has mean df+nc and variance 2(df+2nc);
multiplying by c and c^2 recovers the moments above.

## 5. Parameter interpretation

k controls mean reversion; theta is the long-run rate. Instantaneous volatility
is sigma*sqrt(r), so sigma is not directly comparable numerically to Vasicek's
constant rate volatility. Match sigma_CIR*sqrt(reference_rate) when comparing
local noise magnitudes. Rate-price sensitivities remain -B*P and B^2*P.

## 6. Numerical scheme and boundaries

Positive-df transitions use NumPy's noncentral chi-square sampler. At df=0 use
the Poisson-mixture law: N~Poisson(nc/2), draw chi-square(2N) for N>0, and return
zero for N=0. This preserves the atom at zero. Negative states are rejected, never
silently clipped. For sigma=0 both state and integrated rate are deterministic.

For stochastic CIR, exact state transitions are combined with trapezoidal rate
integration. The estimator therefore has integration bias. A coupled grid study
subsamples the same fine paths at 8,32,128,256 steps, reporting paired differences
and their standard errors. Confidence intervals alone do not measure that bias.

## 7. Python walkthrough

```python
import numpy as np
from fi_platform.short_rates import CIR
m = CIR(.6, .04, .12, 'Q')
sim = m.simulate(.03, np.linspace(0, 5, 129), 12000, 20261116)
print(m.feller, sim.rates.min(), m.bond(0, 5, .03))
print(sim.discount_summary())
```

The source is `short_rates/cir.py`; independent Riccati integration lives in the
validation module, not inside the production price calculation.

## 8. Historical estimation and Q calibration

Physical estimation uses the scaled noncentral chi-square log density, including
the -log(c) Jacobian. Nonfinite density candidates have infinite negative-log-
likelihood cost; no unexplained finite penalty is substituted. The estimator
supports strictly positive directly observed rates and positive theta. Rounded
zeros, theta=0 likelihood atoms and measurement noise need an explicit observation
model and are rejected. Simulation/pricing support is broader than estimation.

Q calibration uses synthetic zero-coupon prices, explicit bounds, starting points,
price residuals and Jacobian diagnostics. Feller is reported for historical fits;
it is not silently imposed as a universal positivity requirement.

## 9. Validation

Conditional moments, nonnegativity, theta=0 absorption, zero volatility and tiny
volatility are tested. Prices are compared with independent Riccati ODE integration
and QuantLib in the shared supported domain. Gaussian-model MC machinery is not
reused as an allegedly exact CIR integral. The finest-grid regression uses a
declared 2e-5 price bias allowance plus sampling tolerance; it is not a mathematical
error bound for all possible CIR inputs.

## 10. Limitations/use cases

Useful for nonnegative rate experiments and comparison against Gaussian models.
No negative-rate support, perfect term-structure fit or market-volatility surface
fit is promised. Very extreme transition noncentrality can exceed sampler numeric
limits. Pricing simulation remains grid-dependent; compare several grids before
using a requested accuracy. This is a research implementation.

## 11. Interview questions and answers

**Does failure of Feller mean negative rates?** No; it changes boundary attainment.

**Why not Euler and max(r,0)?** Clipping changes the discretized law and introduces
bias. Exact transitions avoid that particular state-discretization problem.

**Is theta=0 just another positive-df sampler call?** No. Zero df has an atom at
zero and needs explicit handling.

**Why not estimate on rounded zeros?** A continuous positive-state likelihood
cannot account for rounding/censoring without an observation model.

## 12. Exercises

1. For k=.6,theta=.04,sigma=.12 compute 2k*theta=.048 and sigma^2=.0144.
2. Change theta to .001 and check boundary classification and nonnegative paths.
3. Derive the conditional variance from c^2*2(df+2nc).
4. Set theta=0,r0=0 and prove the path remains zero, hence every bond price is one.
5. Compare 8-step versus 256-step discounts on coupled paths and explain why
   increasing path count cannot eliminate trapezoidal integration bias.
