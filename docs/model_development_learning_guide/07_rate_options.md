# Caplets, floorlets and European swaptions

## 1. Intuition

A caplet pays when a period's fixed interest rate exceeds its strike; a floorlet
pays when it falls below. A payer swaption grants the right to enter a pay-fixed
swap; a receiver swaption grants the opposite. Dates, accrual and settlement are
part of the payoff definition, not cosmetic labels.

## 2. Assumptions and support

Dated Black caplets use an explicit projection curve and payment discount curve.
Black swaptions use a forward swap rate and its fixed-leg annuity. Model-based
valuation uses one Phase 1 Q curve/dynamics; it does not infer a stochastic basis
from the existing deterministic dual-curve swap pricer. Swaptions are European,
physically settled, zero spread, constant notional, and exercised no later than the
first floating fixing. Floating coupons pay at accrual end.

## 3. Notation

Let f be fixing, S accrual start, E accrual end, P payment, delta accrual fraction,
K strike and N notional. A caplet pays `N*delta*max(L_f-K,0)` at P. In the
single-curve model, `L_f=[P(f,S)/P(f,E)-1]/delta`. Floorlet uses the opposite payoff.
Numerical model times use ACT/365F from the valuation date; coupon accrual reuses
the requested ACT/360, ACT/365F or 30E/360 convention.

## 4. Derivations

For P=E, conditional value at fixing is

    N*max[P(f,S)-(1+delta*K)P(f,E),0].

This is a bond-exchange option. In Gaussian one-factor models, the ratio
P(f,S)/P(f,E) is lognormal under the E-bond forward measure. Its total log-vol is

    v=sigma*abs[B(k,S-f)-B(k,E-f)]*sqrt(B(2k,f)).

Price the ratio using initial forward P(0,S)/P(0,E), discount P(0,E), and strike
1+delta*K. This handles a fixing before accrual start. Payment lag changes the
numeraire/payoff relation; current analytic caplets reject P!=E and conditional MC
handles them with P(f,P) multiplying the known fixed payoff.

At swaption exercise f<=S, the payer's underlying swap value per unit notional is
`P(f,S)-P(f,E)-K*sum(delta_i*P(f,T_i))`. Add redemption to the final fixed cashflow,
giving positive coefficients c_i for nonnegative K. Solve

    sum(c_i*P(f,T_i;r*)) / P(f,S;r*) = 1.

Each bond ratio decreases with the one-factor rate. Consequently the payoff can
be decomposed at the same critical rate r* into a weighted sum of puts on bond
ratios, with strikes `K_i=P(f,T_i;r*)/P(f,S;r*)`. Receiver uses calls. This is the
Jamshidian decomposition. Negative coupons can invalidate the monotonicity/root
argument, so the analytic route rejects them; conditional MC supports the stated
vanilla payoff without that decomposition.

## 5. Parameters and sensitivities

Black rate-option vega is scaled by notional and accrual/annuity. Its forward delta
freezes curves/annuity. Gaussian model state Greeks use central finite differences
with Q parameters/shift frozen. Parameter bumps refit Hull-White's shift to the
same initial curve and reset its corresponding initial state. CIR finite-bump
sensitivities use independent up/down MC streams: SE of the difference is
sqrt(SE_up^2+SE_down^2)/(2h). Their CI excludes finite-difference truncation and CIR
discount-integration bias. No falsely precise common-random-number assumption is made.

## 6. Numerical schemes

Conditional MC simulates only through exercise/fixing. At that time it values the
future bonds conditional on the state, rather than adding unnecessary nested paths.
The simulated integral discounts the conditional payoff to today. Gaussian models
use the exact state/integral machinery; CIR uses exact states and a trapezoidal
integral. Existing calendars/schedules are reused; missing known fixings are errors.
Payment on/before valuation is excluded consistently with the existing pricing layer.

The independent CIR reference solves a backward pricing equation on a rate grid.
It uses positive upwind drift transitions, central diffusion, the inward CIR drift
at zero, and a reflecting approximation at a remote upper boundary. Two implicit
half-steps smooth the payoff kink before Crank-Nicolson stepping. Spatial/time and
upper-boundary refinement are recorded; a finite grid is never called exact.

## 7. Python walkthrough

```python
from datetime import date
from fi_platform.pricing.rate_options import Caplet, model_price
from fi_platform.short_rates import Vasicek
today=date(2026,11,16)
cap=Caplet(date(2027,11,14),date(2027,11,16),date(2028,11,16),date(2028,11,16),.035)
model=Vasicek(.4,.04,.015,'Q')
print(model_price(cap,today,model,.03))
print(model_price(cap,today,model,.03,'conditional_mc',paths=20000,steps=1,seed=29))
```

For real schedules use `caplets_from_schedule` with an explicit calendar/fixing lag;
the literal dates above illustrate the payoff contract, not a market convention.

## 8. Calibration inputs

Black volatilities are explicit synthetic quotes in this phase. Model a/k/sigma
come from explicit Phase 1 Q assumptions, not from relabelling P estimates.
Instrument-level market calibration is not claimed without actual quotes. Report
curve identity, initial state, day counts and volatility convention with any fit.

## 9. Validation and convention findings

Gaussian exchange/decomposition prices are challenged by separate conditional
Gaussian integration and simulated discounted payoffs. QuantLib checks use aligned
dated Black and Hull-White instruments. QuantLib's analytic cap engine uses accrual
start as bond-option expiry; zero fixing lag is therefore used for that particular
comparison. Two-day lag is validated independently, not forced to match a different
payoff assumption.

QuantLib Jamshidian uses a 1e-8 root-rate tolerance. The test propagates this through
the bond strikes: a conservative first-order price budget is
`P0(S)*sum(c_i*K_i*(B_i-B_S))*1e-8`, plus floating-point allowance. Own root residuals,
parity and conditional integration remain separate tighter checks. A library is a
reference with conventions/precision limits, not an unquestionable oracle.

CIR MC is compared with 801/1601/3201-point PDE grids and an upper boundary shifted
from .5 to .6 at the same grid spacing. The original coarser grid failed the 2e-5
budget and was refined; the tolerance was not increased. Coupled MC grids separately
measure discount integration differences.

## 10. Limitations/use cases

No Bermudan exercise, cash-settled swaption convention, negative-forward shifted
Black, stochastic basis, amortization or market-calibrated smile is claimed.
Gaussian analytic negative-coupon swaption combinations are rejected. CIR analytic
Gaussian formulas are rejected; CIR uses conditional MC with a numerical reference.
Portfolio scenario integration belongs to Phase 3; model API/UI integration to Phase 4.

## 11. Interview questions and answers

**Why is fixing different from payment?** The rate can become known before the
cashflow is paid; uncertainty ends at fixing while discounting continues to payment.

**Why can a caplet be a bond put?** At fixing=start and payment=end, multiply the
rate payoff by the end-bond discount and rearrange the algebra above.

**Why does Jamshidian need one factor and appropriate coefficients?** A common
monotone state makes all bond-option exercise boundaries share the same r*.

**Why not use a Gaussian bond option for CIR?** Its state/forward-measure law differs;
the shared affine bond form does not make the option distribution Gaussian.

## 12. Exercises

1. Derive cap-floor parity `N*delta*D(P)*(F-K)` under the Black convention.
2. Derive the single-curve exchange payoff and identify the correct expiry.
3. Verify payer-minus-receiver swaption value equals the underlying swap PV.
4. Move fixing two days earlier and explain why the option volatility changes.
5. Halve a finite-difference bump and explain why MC derivative noise can increase.
