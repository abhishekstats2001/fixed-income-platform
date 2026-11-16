# Brownian motion, Ito calculus and probability measures

This chapter supports the implemented Phase 1 models. All example rates are
synthetic instantaneous short rates, in decimal per year. A Treasury 10Y yield is
not an observation of this state variable.

## Start with the random increment

Brownian motion W starts at zero, has continuous paths and independent Gaussian
increments: W(t+h)-W(t) has mean zero and variance h. Consequently its standard
deviation is sqrt(h), not h. In simulation draw Z~N(0,1) and use sqrt(h)*Z.
Independent increments do not mean that successive levels W(t) are independent.
Information available at t is the filtration; an adapted strategy uses that
information rather than future shocks.

For dr=mu(t,r)dt+v(t,r)dW, the drift contributes order h and the random shock order
sqrt(h). For a twice differentiable function F(t,r), Ito's lemma gives

    dF = [F_t + mu F_r + (v^2/2) F_rr]dt + v F_r dW.

The additional second-derivative term comes from quadratic variation: (dW)^2=dt
in the Ito calculation, while dt*dW and dt^2 vanish at this order. For F=r^2,
dr^2=(2r*mu+v^2)dt+2r*v*dW. Omitting v^2 produces the wrong second moment.

## Why pricing and historical estimation are different

Under physical measure P, fit the observed dynamics conditional on an observation
model. Under the money-market risk-neutral measure Q, the bond price is

    P(t,T) = E^Q[exp(-integral_t^T r(s) ds) | information at t].

Changing measure changes the drift through a market price of risk; it is not
achieved by changing a label on historically estimated parameters. The platform
requires explicit P/Q labels and rejects pricing on P model instances. Synthetic
Q parameters and historical P simulations may have the same numeric values for a
controlled exercise; this does not assert equality in a market.

Applying Ito and discounting to a bond gives the backward pricing PDE:

    P_t + mu_Q P_r + (v^2/2)P_rr - rP = 0,    P(T,T)=1.

The affine guess exp(A(t,T)-B(t,T)r) reduces this PDE to coefficient ODEs.
Production model formulas are challenged by an independently integrated Riccati
ODE in `validation/short_rates_reference.py`.

## Three sources of numerical error

1. State approximation: Euler uses drift/diffusion frozen at the start of a step.
2. Discount integration: exact states at a grid do not give the exact integral
   between the states. CIR currently uses a trapezoidal approximation.
3. Sampling error: a finite number of independent paths gives standard error
   sample_standard_deviation/sqrt(N). A reported 95% interval is an approximate
   sampling interval; it does not cover integration or model error automatically.

For Gaussian OU models the state endpoint and rate integral are jointly normal.
Sampling that joint distribution removes both state and integration approximation
for the supported constant-parameter/shifted models. Floating-point error and
finite-sample uncertainty remain.

## Small calculations to do yourself

- With h=1/252 and volatility .02, the one-step Brownian shock standard deviation
  is .02/sqrt(252), approximately .001260, or 12.60 basis points.
- For a constant deterministic rate .03 over five years, the unit-notional
  discount is exp(-.15), approximately .860708.
- If simulated discounted payoff standard deviation is .04 and N=10,000, SE is
  .0004. Doubling N reduces SE by sqrt(2), not by 2.
- Derive d(exp(r)) using Ito. The drift contains exp(r)*(mu+v^2/2), not exp(r)*mu.
- Explain why E[exp(-I)] generally differs from exp(-E[I]). For normal I with
  mean m and variance v, the former equals exp(-m+v/2).

## Interview checks

**Why use sqrt(dt)?** Brownian increment variance equals dt.

**Does a seed make a model correct?** No. It makes a specified computational
experiment reproducible within its recorded RNG/library environment.

**Why reject P pricing?** Historical drift is insufficient to specify the pricing
measure; a market price of risk or Q calibration is needed.

**What does a passed numerical comparison establish?** Agreement for the tested
domain and conventions. It does not establish market realism, deployment safety,
human validation approval or trading profitability.
