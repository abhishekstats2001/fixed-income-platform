# Vasicek: from OU dynamics to a bond price

## 1. Financial intuition

Rates fluctuate around a long-run level. When r is above theta, drift is downward;
below theta, upward. Gaussian shocks permit negative rates. This is a tractable
research model, not an explanation of every feature of observed yield curves.

## 2. Assumptions

One Markov state, constant parameters, continuous paths, Brownian noise and a
specified measure. Pricing uses Q. Rates are continuously compounded, time is in
years, and there are no jumps, default, liquidity premium or stochastic basis.

## 3. Notation and equations

    dr = k(theta-r)dt + sigma dW
    B(k,h) = (1-exp(-kh))/k, with B(0,h)=h
    E[r(t+h)|r(t)=r] = theta + (r-theta)exp(-kh)
    Var[r(t+h)|r] = sigma^2 B(2k,h).

The implementation allows k=0: drift then vanishes and theta is unidentifiable.
For k>0, the long-run variance is sigma^2/(2k).

## 4. Derivation

Multiply the SDE by exp(kt) and integrate:

    r(t+h)=theta+(r-theta)e^(-kh)
           +sigma integral_0^h exp(-k(h-u))dW(u).

Ito isometry gives the conditional variance. Integrating r again gives a normal
random variable I=integral_t^(t+h) r(s)ds with

    mI = theta*h+(r-theta)B(k,h)
    vI = sigma^2 integral_0^h B(k,u)^2 du
       = sigma^2/k^2 [h-2B(k,h)+B(2k,h)] for k>0.

The Gaussian moment-generating function yields P(t,t+h)=exp(-mI+vI/2).
Equivalently log A=-theta*(h-B)+vI/2 and P=A*exp(-B*r).
At k=0 this becomes exp(-r*h+sigma^2*h^3/6). At sigma=0 it is the discount of
the deterministic mean-reverting path.

The critical joint covariance is Cov(r(t+h),I)=sigma^2*B(k,h)^2/2.
Using independent standard normals Z1,Z2, draw the endpoint with sqrt(vr)*Z1 and
the integral noise with cov/sqrt(vr)*Z1+sqrt(vI-cov^2/vr)*Z2.

## 5. Parameter meaning and units

k has units inverse years and mean-reversion half-life log(2)/k. theta is a decimal
annual rate; sigma has rate-per-square-root-year units. A 1bp initial-rate move is
.0001. Holding Q parameters fixed, dP/dr=-B*P and d2P/dr2=B^2*P. The reported
`dv01_down` is the first-order price increase for a 1bp rate decrease, unit notional.

Continuous zero yield is -log(P)/h (r at h=0). Instantaneous forward is

    f(t,t+h)=theta+(r-theta)e^(-kh)-sigma^2*B(k,h)^2/2.

Finite-interval forwards are available through the existing `Curve` adapter.

## 6. Numerical method

`short_rates/contracts.py` uses expm1 for B and stable integration of the squared
kernel when kh<.1. This avoids cancellation in the closed variance expression.
The endpoint and integral are exact Gaussian draws in `Vasicek.simulate(...,
method='exact')`. `method='euler'` deliberately uses Euler state steps and left
rectangle discounting; its bias is labelled and tested for convergence.

## 7. Python walkthrough

```python
import numpy as np
from fi_platform.short_rates import Vasicek
m = Vasicek(kappa=.6, theta=.04, sigma=.015, measure='Q')
price = m.bond(0., 5., .03)
sim = m.simulate(.03, np.linspace(0, 5, 129), 12000, 20261116)
print(price, sim.discount_summary())
print(m.rate_sensitivities(0., 5., .03))
```

The executed notebook plots paths, model curves, sampling uncertainty and
calibration evidence. `ModelCurve` exposes model discounts to the existing
`DatedCurve`; calendar/day-count handling stays in the original pricing module.

## 8. Estimation and calibration

Physical estimation maximizes the conditional normal transition likelihood using
the actual time intervals. With conditional means m_i and variances v_i derived
above, `log L = -.5 sum[log(2*pi*v_i)+(r_(i+1)-m_i)^2/v_i]`.
The conditional likelihood treats the first observation as given; it does not add
a stationary-density assumption for that first point.
Three declared initial guesses, bounds and all solver
outcomes are retained. Observed-information delta-method standard errors are
reported only if the Hessian is positive definite and the fit is away from bounds.
This local asymptotic approximation is unreliable with short spans or near k=0.

Q calibration minimizes weighted squared bond-price residuals. It fixes r0 and
uses a maturity cross-section. Multiple starting points matter: the validation
exercise found an apparently successful local minimum with residuals around
1.2e-5, exceeding the declared 1e-7 price tolerance. `poor_fit` is returned for
such a result. A well-fitted curve still may not identify k and sigma robustly;
Jacobian singular values and starting-point outcomes must be inspected.

## 9. Validation evidence

Tests compare the own formula with independent Riccati integration, numerical
Gaussian-kernel quadrature and installed QuantLib. They cover k=0, tiny k,
sigma=0, negative rates, identity P(t,t)=1, mean/variance and finite-difference
state Greeks. Fixed seeds 13,29,71 report actual MC 95% coverage; a wider 5-SE
regression gate avoids pretending that every legitimate 95% interval must contain
the truth. Parameter recovery uses uncertainty, not exact equality to generating
parameters in a noisy sample.

## 10. Limitations and appropriate uses

Useful for derivation, model risk comparisons and Gaussian-rate experiments.
It cannot fit every initial curve or volatility surface; it can produce negative
rates and discounts above one. Calibration data here is synthetic. No claim of
live-market suitability or production approval is made.

## 11. Interview questions and answers

**Why does volatility increase this bond price, with other parameters fixed?**
The normal integral variance contributes +vI/2 in log price (convexity).

**Why are exact rates insufficient for exact discounting?** Discounting depends on
the entire integral between observed endpoints. The joint Gaussian draw addresses it.

**Does high mean reversion guarantee a well-estimated k?** No. Sample duration,
observation spacing and signal-to-noise govern identification.

**Can fitted historical parameters be priced directly?** The API rejects this;
state Q assumptions/calibration explicitly.

## 12. Independent exercises

1. Set sigma=0 and derive the five-year price by integrating the deterministic
   rate; compare with `bond`. At k=0,r=.03 it must be exp(-.15).
2. Derive covariance(r(t+h),I) using Ito isometry; do not copy the code formula.
3. Verify mean-reversion half-life: k=.6 implies approximately 1.155 years.
4. Compute central finite differences for dP/dr with h=1e-3,1e-4,1e-5 and explain
   truncation versus floating-point error; compare with -B*P.
5. Fit only repeated copies of one maturity quote and explain the deficient
   Jacobian rank. An optimizer success is not three identified parameters.
