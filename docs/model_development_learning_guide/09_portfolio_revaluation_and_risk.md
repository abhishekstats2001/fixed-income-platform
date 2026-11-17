# Portfolio revaluation, factor sensitivities and market risk

## 1. Financial intuition

A portfolio risk number answers a conditional question: what happens to today's
portfolio value if specified inputs move? An option's payoff bends with its inputs,
so a bond-only cash-flow shortcut cannot represent every option. Phase 3 calls the
validated product pricers again in each scenario and compares approximations with
that full repricing. Positive loss is minus P&L, including signed short positions.

## 2. Assumptions and supported scope

All positions share one currency and valuation date. The calculation freezes time:
no carry, theta passage, coupon settlement, exercise decisions or trading occurs
between scenarios. Existing bonds/swaps and European caplets/floorlets/swaptions
are supported in the documented combinations. Black options use explicit
discount/projection curves and fixed quote volatility unless its factor is moved.
Model options use one Q curve. There is no stochastic basis calibration.

CIR bonds/swaps have deterministic scenario prices; CIR option MC stays outside
the deterministic VaR adapter. Its sampling uncertainty is reported separately.
American equity trees, exotic options and volatility-cube dynamics are not added
to this fixed-income portfolio interface by claiming generic instrument support.

## 3. Notation and units

Let x contain additive decimal factors, V_i(x) signed position value and
V(x)=sum_i V_i(x). Then P&L(x)=V(x)-V(0), loss L(x)=-P&L(x).

    delta_j = dV/dx_j
    H_jk = d^2 V/(dx_j dx_k)
    P&L_Taylor = delta' x + 0.5 x' H x
    curve/state DV01_down = -delta_rate * 0.0001
    vega_per_vol_point = delta_vol * 0.01

A 25 bp rate shock is .0025. A five percentage-point volatility shock is .05,
not .0005 and not a five-percent relative multiplication. The factor order travels
with the history and pricer; dimension matching without name matching is rejected.

## 4. Derivation and aggregation

Taylor-expand V around zero. Summing position expansions gives portfolio delta
and Hessian, including cross terms H_rate,vol*x_rate*x_vol. Omitting cross gamma
can materially distort a joint rate/vol scenario even if diagonal gammas are correct.
With a long and identical short, position values, P&Ls and sensitivities cancel.

M5's existing exponential compiler is exact for its supported fixed cash flows and
simple-forward swap terms. It remains intact. The new adapter first reproduces
that engine under discount, projection and joint curve shocks. Only then are
nonlinear option positions added through their own product pricing functions.

## 5. Parameter interpretation and shock policy

`CurveRevaluationPricer` uses the existing piecewise-linear continuous-zero hat
weights. `HullWhiteCurvePricer` uses natural cubic zero-node shocks so the initial
curve remains sufficiently smooth. It refits the deterministic HW shift and sets
r0=f0(0) after each curve shock while freezing a and sigma. This is **not** a fresh
option-quote calibration. Cubic-node and linear-hat bucket risks differ off node.

`ModelStatePricer` moves r0 with Q parameters and the HW shift frozen. In an affine
model P(0,T)=A exp(-B*r0), a 1 bp state move changes log P by -B*1bp; a parallel
market-zero move changes it by -T*1bp. B generally differs from T. Label the risk
before comparing or hedging it. State DV01 is not market-curve DV01.

## 6. Numerical implementation

Central delta uses [V(h)-V(-h)]/(2h); diagonal gamma uses
[V(h)-2V(0)+V(-h)]/h^2. Cross gamma uses four corners divided by 4 h_j h_k.
The report retains 4h,2h,h,h/2 ladders and full stress errors. Near zero, absolute
tolerances matter. At payoff kinks a smooth local Greek may not exist.

At natural-cubic knots the zero shock is C2, but its forward is only C1. A central
finite difference of the forward derivative can therefore have a leading O(h)
error, not the usual smooth O(h^2) error. The tests use the explicit jump in the
next derivative to budget that error. No volatility/rate-domain failure is clipped.

## 7. Python walkthrough

```python
import json
from pathlib import Path
from fi_platform.risk.upgrade import example_market
from fi_platform.risk.revaluation import CurveRevaluationPricer, revaluation_risk

c = json.loads(Path('config/model_risk/synthetic_study.json').read_text())
today, d, p, cash, options, models = example_market(c)
pricer = CurveRevaluationPricer(cash + options, d, p,
    keys=c['key_tenors_years'], volatility_factor=True)
shocks = [.0025] * len(c['key_tenors_years']) + [.05]
report = revaluation_risk(pricer, [{'name':'rates_and_vol_up', 'shocks':shocks}])
print(report['scenarios'][0])
```

Run `fi-data model-risk --request config/model_risk/synthetic_study.json --output
artifacts/my_model_risk` in a fresh output directory for the complete study.

## 8. Physical scenarios versus pricing calibration

Risk scenarios represent P changes; valuation inside a scenario uses Q pricing
assumptions. A Q short-rate path is not automatically an empirical risk forecast.
`FactorHistory` requires P, ordered dates, named columns and a source/data label.
Labels state the supplied contract; they do not prove an empirical distribution.
The saved generator uses predeclared synthetic level/slope/vol innovations.

Historical VaR uses empirical losses; MC fits a Gaussian physical covariance and
fully reprices each draw. Delta-normal instead maps Gaussian factors linearly.
These are different approximations. Invalid simulated domains abort the request;
silently discarding draws would change the forecast distribution.

## 9. VaR, ES, validation and backtesting

VaR_alpha is the inverse empirical loss CDF. ES integrates the worst 1-alpha mass,
including a fractional boundary observation and equal tie allocation. Portfolio ES
contributions use the same portfolio-tail weights; standalone VaRs need not add.
Delta-normal VaR=mu_L+z_alpha*sigma_L and ES=mu_L+phi(z_alpha)/(1-alpha)*sigma_L.

Replay trains on changes ending strictly before the next realized factor date.
Future-mutation tests enforce this. The portfolio itself remains frozen at its
research valuation date: this is hypothetical factor replay, not a historical
book's trading returns. Nonadjacent sampled forecasts do not form adjacent
Christoffersen transitions. Sparse results explicitly remain not estimable.

## 10. Limitations and use cases

Use this to explain nonlinear risk, signed aggregation, measure separation and
numerical validation. Do not claim hedge effectiveness, realized performance,
regulatory VaR approval, full independent model validation or always-on monitoring.
The six-forecast default replay is a reproducibility demonstration, not coverage
certification. A larger synthetic sample alone would not supply market evidence.

## 11. Interview questions with answers

- **Why two pricers?** Preserve the exact fast legacy path and use explicit product
  valuation for nonlinear options; reconcile overlap before extending scope.
- **Why might delta-normal miss option risk?** Gamma/cross-gamma and nonlinear
  tails are omitted; compare with full repricing under the same factor model.
- **Why not use CIR MC directly in VaR ranks?** Sampling noise can change loss
  ordering and tail risk. Separate uncertainty-aware methods would be needed.
- **Does HW refit mean recalibrating sigma?** Here only the deterministic curve fit
  is updated; a/sigma stay fixed. The policy is persisted in the result.
- **Why is a negative VaR retained?** A loss quantile can be negative; flooring it
  would silently change the statistic.

## 12. Exercises and reference calculations

1. A five-year zero has PV 100 exp(-.03*5)=86.07079764. A parallel 25 bp increase
   gives 100 exp(-.0325*5)=85.00160903, so P&L is about -1.06918861.
2. With delta_rate=-40000, delta_vol=2000, shocks .001 and .02, first-order P&L is
   -40+40=0. A cross derivative 100000 adds 2 through H_rate,vol*x_rate*x_vol.
3. Losses [0,1,2,10] at alpha=.625 have VaR=2 and ES=(10+.5*2)/1.5=7.333333.
4. Change the notebook's curve/vol preview inputs; compare exact, linear and
   quadratic results. Explain why quadratic need not improve every large shock.
