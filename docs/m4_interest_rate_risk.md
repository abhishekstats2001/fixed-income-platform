# M4 interest-rate risk: methodology and acceptance

> Historical milestone methodology and results. All M1-M10 modules and the integrated application were subsequently implemented. For current original-scope acceptance, see [the evidence map](original_scope_acceptance.md). Current repaired ML/validation evidence is under `artifacts/remediation_v2/`; historical counts and future-work statements below describe the original milestone.

Release 0.6.0 completes the original M4 research scope on top of M3's dated
fixed/zero bullet bonds and basic term-rate fixed/floating swaps. Start with
`notebooks/03_M4_Interest_Rate_Risk_Walkthrough.ipynb`, or its HTML reading copy.
Ten executed code cells and five figures show the calculations and their limits.

## Requirement-to-evidence checklist

| Original M4 requirement | Delivered implementation | Verification |
|---|---|---|
| Macaulay and modified duration | Own cash-flow derivatives for periodic YTM; continuous/simple sensitivities also supported | Zero-bond closed forms; 12 QuantLib cases; negative yields, frequency/day-count/stub tests |
| Convexity | Analytical second derivative with explicit compounding | QuantLib comparison and central-difference convergence |
| DV01/PV01 | Currency and per-100 yield DV01; signed PV01; exact +1bp yield P&L | Sign, face scaling, negative yields and finite differences |
| Key-rate duration | Analytical bond hat-shock sensitivities and full key Hessian; numerical bond/swap portfolio bucket DV01 | Partition-of-unity check; 60 QuantLib bond bucket repricings |
| Parallel, steepener, flattener shocks | Explicit basis-point vectors, full repricing, Taylor estimates | Shape/endpoints; repricing and small-shock approximation checks |
| Portfolio interest-rate risk | Signed bond/swap quantities; joint, discount and projection channels; per-position and aggregate results | Independent total repricing versus sum; cancellation, zero-NPV swaps; 33 QuantLib swap comparisons |
| Finite-difference convergence | 10, 5, 1, 0.5 and 0.1bp study for three yield conventions | DV01 and convexity converge through 1bp; explicit tolerances and roundoff explanation |
| Mathematical explanation | Formulas, denominators, clocks, shock space and signs below | Executed notebook and reproducible JSON/CSV acceptance evidence |

Evidence is in `artifacts/m4_risk/`. `tests/test_risk.py` adds 54 cases; the
full M1–M4 suite passes 245 tests with no skips on actual local PostgreSQL.
Hosted CI also runs M4 benchmarks and all three notebooks, plus the existing
PostgreSQL and Docker Compose jobs. The delivery includes the exact CI receipt.

## Units, signs and yield risk

Rates are decimal; 1bp = 0.0001. For fixed cash flows `CF_i` and times `t_i`
measured from settlement, dirty value is `P = sum(CF_i * DF_i)`. Coupon accrual
uses the instrument day count. The YTM time clock is separately ACT/365F or
ACT/360, matching the M3 conventions; this is not an assertion that the default
YTM matches every Treasury quoting convention.

For periodic yield `y`, frequency `m`, `q = 1 + y/m`, and weights
`w_i = CF_i * q^(-m*t_i) / P`:

- Macaulay duration: `Dmac = sum(w_i * t_i)`.
- Modified duration: `Dmod = Dmac/q = -(1/P) * dP/dy`.
- Convexity: `C = sum(w_i * t_i*(t_i + 1/m)/q^2) = (1/P) * d²P/dy²`.
- Currency DV01: `-dP/dy * 0.0001 = P * Dmod * 0.0001`.
- Signed PV01: `dP/dy * 0.0001`, the opposite sign under this explicit convention.

The exact +1bp P&L is `P(y+0.0001)-P(y)` and differs from signed PV01 because
the price function is curved. All normalized bond metrics use dirty value;
accrued interest and cash-flow entitlement are frozen under these rate shocks.
Currency DV01 scales with face/quantity; duration and convexity do not.

For continuous compounding, `DF=exp(-y*t)`, the duration contribution is `t`
and convexity contribution `t²`. For simple compounding, `DF=1/(1+y*t)`, those
contributions are `t/(1+y*t)` and `2t²/(1+y*t)²`. We report PV-weighted time for
all conventions but label Macaulay duration only for periodic yield. Invalid
discount domains, nonfinite inputs, matured bonds and unusable bump sizes fail.

`ΔP ≈ -P*Dmod*Δy + 0.5*P*C*Δy²` is a local approximation. Scenario outputs use
full repricing and also show linear/quadratic approximations and their errors.

## Curve risk, settlement normalization and key rates

Curve risk shifts **continuous zero rates**, using ACT/365F times from the
curve reference date. It does not bump par quotes and recalibrate M2 models.
The original curve is wrapped without mutation, and its no-extrapolation
horizon remains enforced. Default keys are 0.25, 0.5, 1, 2, 3, 5, 7, 10, 20, 30Y.

For key `j`, `w_j(t)` is a piecewise-linear hat equal to one at its own key
and zero at other keys. Before the first key and after the last key, the shock
is constant at the nearest endpoint. Hence `sum_j w_j(t)=1` everywhere in the
curve domain. A shock vector `s` in decimal units gives
`z_shocked(t)=z_base(t)+sum_j w_j(t)*s_j`.

A settled bond uses `DF(payment)/DF(settlement)`. Let payment time be `t_i`
and settlement time `t_s`, both relative to the curve reference date. Define
`A_ij=t_i*w_j(t_i)-t_s*w_j(t_s)` and base settled cash-flow PV `PV_i`:

- `dP/ds_j = -sum_i PV_i*A_ij`.
- `H_jk = d²P/(ds_j ds_k) = sum_i PV_i*A_ij*A_ik`.
- `KRD_j = -(dP/ds_j)/P`, and bucket DV01 is `-(dP/ds_j)*0.0001`.
- Parallel duration is `sum_i PV_i*(t_i-t_s)/P`.
- Parallel convexity is `sum_i PV_i*(t_i-t_s)²/P`.

Settlement normalization matters: an early bucket can have negative exposure
even for a long bond. Analytical key DV01 sums to analytical parallel DV01.
The full Hessian includes cross-key terms; bond curve scenario approximation
is `delta @ s + 0.5*s @ H @ s`. This is distinct from YTM convexity.

## Finite differences and reproducibility

For a decimal bump `h`, central delta is `(P(+h)-P(-h))/(2h)` and central gamma
is `(P(+h)+P(-h)-2P(0))/h²`. The default is 1bp. Central derivatives have
truncation error, so numerical key sums and discount/projection channel sums
are not required to equal a joint finite bump exactly. Position aggregation
at identical shock vectors, however, must agree to rounding tolerance.

The study verifies convergence from 10 to 5 to 1bp for both DV01 and convexity
and records 0.5/0.1bp results. Very small bumps can worsen convexity through
subtraction cancellation; smaller is not automatically better. Tolerances are
declared in `scripts/verify_risk.py` and saved in `verification.json`.

QuantLib independently prices the benchmark legs and computes yield Greeks.
Curve benchmark discount factors are supplied at every relevant valuation,
settlement, cash-flow and floating value date, avoiding a mismatched curve
interpolation experiment. The financial calendar/day-count library is shared,
so these comparisons are supplemented by zero-bond closed forms and M3's hand
schedule/day-count fixtures. Relevant API references:
[QuantLib bond analytics](https://quantlib-python-docs.readthedocs.io/en/latest/instruments.html)
and [cash-flow analytics](https://quantlib-python-docs.readthedocs.io/en/latest/cashflows.html).

## Portfolio and scenario contract

Positions have unique names, signed finite quantities and an explicit common
currency. Each instrument's face/notional is multiplied by quantity. Bond
settlement must equal the common curve reference/valuation date for portfolio
aggregation; standalone bond risk may use later settlement. Mixed currencies
or dates fail instead of silently combining incomparable values.

For swaps, three channels are calculated:

1. Joint: shift discount and projection curves together.
2. Discount: shift discount only, freeze projection.
3. Projection: shift projection only, freeze discount.

These semantics hold even when the base curves are the same object. Historical
fixings stay fixed; missing required fixings still fail through the M3 engine.
Pay-fixed/pay-floating signs are preserved. Near-zero swap/portfolio values
are valid; output uses currency DV01/gamma without dividing by net NPV.
Both net value and gross absolute value are reported.

Parallel scenario: every key moves by `m` bp. Steepener: shortest key `-m`,
longest `+m`, intermediate values linear in actual key tenor. Flattener is the
opposite. Custom full vectors and discount/projection-only shocks are also
supported. Reports retain the exact vector and per-position repriced P&L.
Portfolio nonparallel scenarios show full repricing and first-order estimates;
parallel scenarios additionally show a second-order estimate. Full cross-key
swap Hessians are not calculated or implied by these reports.

## Run it

From the project root, use the project Python 3.12 environment:

```powershell
.\.venv\Scripts\python.exe -m fi_platform risk --request config/risk/bond.json --output artifacts/my_bond_risk.json
.\.venv\Scripts\python.exe -m fi_platform risk --request config/risk/portfolio.json --output artifacts/my_portfolio_risk.json
.\.venv\Scripts\python.exe -m fi_platform risk --request config/risk/treasury_research_bond.json --output artifacts/my_treasury_risk.json
.\.venv\Scripts\python.exe scripts/verify_risk.py --output .tmp/new-m4-benchmarks
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 03_M4_Interest_Rate_Risk_Walkthrough.ipynb --minimum-plots 5 --output-dir .tmp/new-m4-notebook
```

Choose new output paths: CLI reports and benchmark directories refuse overwrite.
Requests have strict fields and include input/source hashes. They do not create
a database or modify archived data. The M2 bridge preserves research gates;
rejected curves remain rejected. The standalone notebook has editable yield,
scenario and finite-difference controls and does not need a data download.

## Boundaries and next milestone

The original M4 scope is complete for the supported M3 instruments. No live-risk
approval is claimed. This is zero-curve risk, not market quote, credit-spread,
OIS/SOFR, optionality or FX risk. There is no change to the existing 13:00 IST
daily Treasury ingestion workflow or its `operations-data` branch.

M5 remains next: market-risk distributions, VaR/Expected Shortfall, stress
testing and backtesting. M6–M10, the broader validation/exception workflows,
credit extension and application API/dashboard remain future work. Full scope
is retained; M4 completion does not mean the entire platform is finished.
