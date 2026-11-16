# Hull-White: fitting the initial curve without confusing it with volatility

## 1. Intuition

Vasicek has a restrictive initial yield-curve family. Hull-White introduces a
time-dependent deterministic drift so the model reproduces a supplied discount
curve while retaining Gaussian-state tractability.

## 2. Assumptions

One Gaussian factor, constant a>=0 and sigma>=0, deterministic initial curve,
money-market Q measure, continuous rates, no default/basis/jumps. Negative rates
are allowed. Current implementation deliberately accepts a smooth log-discount
curve, not every existing interpolation method without a derivative contract.

## 3. Convention and notation

    dr = [theta(t)-a*r]dt + sigma*dW
    r(t)=x(t)+alpha(t),  dx=-a*x*dt+sigma*dW,  x(0)=0
    f0(t)=-d log P0(t)/dt
    B(a,t)=(1-exp(-at))/a
    alpha(t)=f0(t)+(sigma^2/2)B(a,t)^2
    theta(t)=f0'(t)+a*f0(t)+sigma^2*B(2a,t).

Some literature writes a[theta_bar(t)-r]dt. That theta_bar differs by a factor a;
the implementation uses the first convention explicitly, including a=0.

## 4. Derivation

The integrated zero-mean OU factor has variance V(t)=sigma^2 integral_0^t B(a,u)^2du.
For x0=0, discount expectation is exp(-integral alpha+V/2). Requiring this equal
P0(t) gives integral_0^t alpha=-log P0(t)+V(t)/2. Differentiate to obtain alpha,
then theta=alpha'+a*alpha. The identity B*exp(-at)+a*B^2/2=B(2a,t) produces the
stated theta expression.

At time t with observed r, the conditional OU state is x=r-alpha(t). Therefore

    P(t,T)=exp[-B(a,T-t)*x - integral_t^T alpha(u)du + V(T-t)/2].

Using integral_t^T alpha=log(P0(t)/P0(T))+[V(T)-V(t)]/2 makes this a stable direct
formula. With t=0 and r=alpha(0), the V terms cancel and P(0,T)=P0(T).

## 5. Meaning of parameters

a sets the speed of reversion of the OU factor and sigma its volatility. Changing
them while refitting alpha leaves today's initial discount curve unchanged.
Consequently initial-curve fitting alone cannot calibrate them. Conditional bond
prices, bond options and future rate distributions are sensitive to a/sigma.

## 6. Numerical treatment of curves and simulation

`SmoothDiscountCurve` fits a natural C2 cubic spline to log discounts including
(0,1). f0 and f0' are analytic spline derivatives. Input nodes are reproduced and
extrapolation is disabled. The natural endpoint condition is a modelling choice;
positive discounts do not guarantee sensible monotone forwards. Inspect the curve.
Linear-zero knots/short-end joins from older adapters are not silently differentiated.

Simulate the OU state and its integral jointly and add the deterministic shift
integral. This is exact for the supported model up to floating-point evaluation.
At nonzero x0 the curve describes the base shift; exact initial fit requires x0=0.

## 7. Python walkthrough

```python
import numpy as np
from fi_platform.short_rates import SmoothDiscountCurve, HullWhite
t = np.array([0., 1., 5., 10.])
curve = SmoothDiscountCurve(t, np.exp(-.03*t), 'synthetic://flat')
m = HullWhite(.2, .012, curve, 'Q')
print(m.bond(0, 5, m.shift(0)), curve.discount(5))
print(m.bond_option(2., 7., .8))
```

The first pair equals exp(-.15) to numerical precision. The bond option is a call
at time zero, exercisable at year 2, on a unit-notional discount bond maturing at
year 7, with strike .8 paid at option expiry.

## 8. Option foundation and calibration

Under the expiry-bond forward measure, P(S,T) is lognormal with total log-volatility

    v = sigma*B(a,T-S)*sqrt(B(2a,S)).

This follows by integrating the squared difference of bond return volatilities
through expiry. Write p=P0(T), q=K*P0(S), h=log(p/q)/v+v/2. The call is
p*N(h)-q*N(h-v), and put follows parity. At zero v use discounted intrinsic value.
This primitive supports later caplet/floorlet transformations and single-factor
swaption decompositions; Phase 1 does not claim complete instrument-level coverage.

Fit a/sigma to synthetic bond-option prices across expiries and underlying tenors.
Report residuals, starts, bounds, solver termination and Jacobian conditioning.
Initial curve-fit error is reported separately. Synthetic options are not market
quotes and a fit is not evidence of a tradable volatility model.

## 9. Validation

Initial fit is checked at nodes and between nodes; time-dependent drift is checked
against a finite difference of alpha; integrated alpha against quadrature.
Conditional prices are compared to a backward pricing-PDE ODE integration.
Flat-curve bond prices and bond options are compared to QuantLib. A discounted
payoff simulation validates the bond option while retaining the correlation of
the discount integral and terminal state. Boundary tests include a=0, tiny a,
sigma=0, option expiry zero, parity and unsupported curve inputs.

## 10. Limitations and uses

Useful as a curve-consistent one-factor research foundation. Constant a/sigma do
not fit arbitrary smiles/skews. No stochastic discount/forward basis, multi-factor
dynamics or production curve policy is claimed. Caplet/swaption date conventions
and instrument-level support belong to Phase 2; SQL/API/UI exposure belongs to
Phase 4. Current model execution is Python/CLI/notebook based.

## 11. Interview questions and answers

**Does exact initial fit imply calibrated volatility?** No; alpha absorbs the
curve while a/sigma require additional option information.

**Why does the curve adapter matter?** theta needs instantaneous-forward
derivatives. A finite-interval forward is not interchangeable with that derivative.

**Why can a one-factor model fit a whole curve?** A deterministic function of time
adds fitting flexibility without adding stochastic factors.

**What happens when a=0?** B(a,t)->t; alpha=f0+sigma^2*t^2/2 and
theta=f0'+sigma^2*t. The implementation evaluates this limit directly.

## 12. Exercises

1. Derive alpha from the initial bond-fit identity, then theta=alpha'+a*alpha.
2. For a flat .03 curve and sigma=0 prove P(0,5)=exp(-.15), for any a.
3. Change sigma while holding the curve fixed: explain why P(0,T) stays fixed but
   the bond-option price changes.
4. Derive put-call parity C-P=P0(T)-K*P0(S).
5. Differentiate a linear-zero curve at a knot and explain why an explicit curve
   policy is necessary before constructing theta.
