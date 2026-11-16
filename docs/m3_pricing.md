# M3 — Dated fixed-income pricing engine

> Historical milestone methodology and results. All M1-M10 modules and the integrated application were subsequently implemented. For current original-scope acceptance, see [the evidence map](original_scope_acceptance.md). Current repaired ML/validation evidence is under `artifacts/remediation_v2/`; historical counts and future-work statements below describe the original milestone.

Release 0.5.0 implements the original M3 research scope: schedules and cash flows,
zero/coupon bond prices, clean/dirty prices, accrued interest, YTM, discounting,
and basic fixed-for-floating swaps. The engine is integrated with explicitly
eligible archived M2 curves and a JSON CLI. A separate executed notebook contains
10 code cells, four figures and visible numerical tables.

## Acceptance mapping

| Original M3 requirement | Implementation | Verification |
|---|---|---|
| Bond cash-flow generation | Fixed bullet principal, annual/semiannual/quarterly/monthly coupons; backward/forward schedules, short/long stubs, EOM and payment adjustment | Literal schedule/leap-year fixtures; hand short/long coupon fractions; cash-flow comparison with QuantLib |
| Zero-coupon pricing | One adjusted redemption payment, arbitrary positive face | Analytical continuous, periodic and simple discounting checks |
| Coupon-bond pricing | Own sum of dated discounted cash flows | Six regular/stub/EOM cases and one nonflat M2 curve versus QuantLib |
| Clean price, dirty price, accrued interest | Explicit settlement entitlement and coupon accrual | Accrual identity; coupon-date/holiday-delayed tests; matched QuantLib accrued amount |
| Yield to maturity | Price from yield and bracketed inverse solver | Positive/zero/negative yields, multiple frequencies and compounding types; QuantLib yield/price benchmarks |
| Discount factors | Dated M2 adapter, ACT/365F time mapping and D(payment)/D(settlement) | Closed-form flat-curve check; settlement different from curve reference |
| Basic fixed/floating swap | Own fixed/floating leg PV, payer/receiver NPV, fair fixed rate; separate discount/projection curves, spread and historical fixings | Single/dual-curve and negative-forward QuantLib comparisons; telescoping identity, par-rate zero NPV and seasoned fixing test |
| Edge cases and integration | Invalid dates/rates/conventions, missing fixings, no extrapolation, expired instruments, unknown JSON fields and protected report outputs | Pricing unit/integration tests, full regression suite and hosted CI |

All items above are delivered. M4 rate-risk analytics and later platform modules
remain separate milestones. The exclusions below define instrument scope; no
unfinished basic M3 calculation is being labelled complete.

## Numerical conventions and mathematics

Dates are actual Gregorian dates. Calendar, schedule and day-count conventions
are provided by the installed QuantLib version. This deliberately avoids writing
an incomplete holiday database. Our pricing and inverse-yield formulas are in
`src/fi_platform/pricing/`; they do not call QuantLib's bond/swap pricing engines.

Supported calendars are US Government Bond, TARGET, weekends-only and null.
Payment adjustments are following, modified following, preceding and unadjusted.
Schedules use forward or backward generation, an explicit end-of-month flag and
optional first/penultimate coupon dates. Contractual bond accrual dates are
unadjusted by default; swap accrual dates are adjusted by default. A calendar
choice must match the instrument being studied; the supplied EUR-style synthetic
swap example is not presented as a USD SOFR contract.

For principal `N`, annual coupon `c` and coupon accrual fraction `alpha_i`:

```text
coupon_i = N * c * alpha_i
final principal payment = N
dirty(S) = sum_{payment_i > S} cashflow_i * D(payment_i) / D(S)
clean(S) = dirty(S) - accrued(S)
quoted price per 100 = currency price / N * 100
```

`S` is the explicitly supplied settlement date; no trade-settlement lag is
silently inferred. Payments on settlement date are excluded. Settlement before
issue or at/after the final payment is rejected for bond pricing/YTM. Accrued
interest uses the earliest unpaid coupon's accrual interval. Between contractual
coupon end and a holiday-delayed payment, that coupon can remain fully accrued.
After payment, accrual belongs to the next coupon. Ex-coupon trading is outside
the plain cum-coupon instrument definition.

Coupon accrual choices are ACT/ACT-ICMA, ACT/365F, ACT/360 and 30E/360 Eurobond.
ACT/ACT-ICMA uses the complete schedule, including quasi-coupon reference periods
for stubs. For a six-month regular period the accrual is 0.5 even across a leap
year. A short coupon gets a proportional fraction, not an automatic half coupon.

The dated curve adapter maps `t=(payment-reference_date).days/365` to M2's
continuous-zero curve, with `D(t)=exp(-z(t)*t)`. Times before reference or past
the supplied horizon are rejected, including a holiday-adjusted payment that
would extend beyond the horizon. This mapping does not change M2's synthetic
calibration assumptions into actual-security market calibration.

## Yield convention and inversion

YTM's clock is explicitly ACT/365F (default) or ACT/360, separate from coupon
accrual. With time `t_i` from settlement and frequency `f`:

```text
periodic:   dirty(y) = sum cashflow_i / (1 + y/f)^(f*t_i), y > -f
continuous: dirty(y) = sum cashflow_i * exp(-y*t_i)
simple:     dirty(y) = sum cashflow_i / (1 + y*t_i), all denominators > 0
```

Supported periodic frequencies are 1, 2, 4 and 12. The input price for inversion
is explicitly clean or dirty **per 100**, independent of face amount. Clean price
is converted to dirty currency value before solving. Positive future cash flows
make this price/yield function strictly decreasing on its valid domain.

Periodic inversion solves in `q=log(1+y/f)` using Brent's method and log-sum-exp,
avoiding overflow near the lower yield bound. The finite bracket is [-30,30] in
q. Other conventions use a domain-aware bracket; a missing bracket or
unrepresentable repricing result is an error. A returned root must reproduce the
target log-price within 1e-8. Reported benchmark tolerances are tighter on the
ordinary test cases. Negative yields are allowed; invalid denominators are not.

This default YTM convention is **not** the Treasury auction's simple-first-
fraction convention. The earlier published Treasury benchmark remains in
`curves/bonds.py` and `artifacts/completion/bond_benchmark/`, with its separate
convention disclosure. The general engine compares prices only under matched
day-count and compounding conventions; it does not silently equate those yields.

## Basic swap valuation

The implemented swap exchanges fixed and term-floating coupons, with constant
notional and no principal exchange. For projection discounts `P`, discounting
discounts `D`, floating accrual `alpha`, fixed accrual `beta` and spread `s`:

```text
L_i = [P(start_i)/P(end_i) - 1] / alpha_i
floating coupon_i = N * (L_i + s) * alpha_i
fixed coupon_j = N * fixed_rate * beta_j
pay-fixed NPV = PV(floating) - PV(fixed)
receive-fixed NPV = -pay-fixed NPV
fair fixed rate = PV(floating) / [N * sum beta_j * D(payment_j)]
```

Projection and discount curves must share a valuation reference date. A single
curve can be explicitly used for both. Fixing dates use the configured calendar
and business-day lag. Past reset dates require supplied finite fixings; they are
never forecast using information after reset. A fixing on valuation date is used
if supplied, otherwise forecast. Future-dated supplied fixings are rejected.
Past and valuation-date payments are excluded. A fully paid swap returns zero
leg values/NPV and no fair rate rather than a divide-by-zero result.

These are simple term-period forwards, including short periods. Compounded
overnight SOFR/OIS conventions, observation shifts, caps/floors, cross-currency
notional exchanges and market curve calibration are not implied.

## Reproduction and visible results

From the complete project folder with its Python 3.12 environment:

```powershell
.\.venv\Scripts\python.exe -m fi_platform price --request config/pricing/fixed_bond.json --output artifacts/my_bond_report.json
.\.venv\Scripts\python.exe -m fi_platform price --request config/pricing/zero_bond.json --output artifacts/my_zero_report.json
.\.venv\Scripts\python.exe -m fi_platform price --request config/pricing/swap.json --output artifacts/my_swap_report.json
.\.venv\Scripts\python.exe -m fi_platform price --request config/pricing/treasury_research_bond.json --output artifacts/my_research_report.json
.\.venv\Scripts\python.exe scripts/verify_pricing.py --output artifacts/my_m3_benchmarks
.\.venv\Scripts\python.exe scripts/run_local_checks.py --output artifacts/my_m3_tests.xml
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 02_M3_Pricing_Walkthrough.ipynb --minimum-plots 4 --output-dir .tmp/m3-rerun
```

Use new output paths; report/benchmark commands protect existing results.
Relative M2 report paths in requests resolve relative to the request file.
`price` runs without initialising or modifying a database. All example flat
curves/instruments are labelled synthetic; the Treasury example separately
identifies its archived M2 data provenance and recalculates research gates.
Rejected M2 dates/methods cannot silently become a pricing curve.

Open `notebooks/02_M3_Pricing_Walkthrough.ipynb` for saved outputs and editable
coupon/yield/curve/swap controls, or its HTML sibling for a reading copy. The
notebook imports the project engine instead of copying the pricing formulas.
The four plots show coupon/principal cash flows, bond price/yield, signed swap
cash flows and payer NPV against the fixed rate.

## Verification results and limits

The benchmark report is `artifacts/m3_pricing/verification.json`. Seven bond
cases match QuantLib to a maximum absolute clean-price difference of about
8.53e-14 per 100; three swap cases differ by at most 5.24e-10 currency units on
1 million notional. Predeclared limits are 1e-9 per 100 for bond prices and 1e-7
currency units for those swaps. Yield, accrual, schedules, fixings and error
handling also have regression tests. See the accompanying full test XML.

QuantLib valuation engines provide an independent pricing implementation, but
calendar/day-count definitions are shared. Hand-calculated schedules, leap/stub
fractions, zero-bond formulas and the single-curve telescoping identity supplement
that shared dependency. The review is developer-led, not organizationally
independent institutional validation.

Supported bonds are nonnegative fixed-coupon or zero-coupon bullet instruments.
Amortization, floating-rate notes, default/recovery, callable/putable securities,
inflation linkage and ex-coupon entitlement are outside this original basic
pricing milestone. No market/live-pricing approval is claimed by passing tests.
M2 model rejections and sparse/synthetic-curve limitations remain in force.

## Technical source references

- [QuantLib-Python dates, schedules and day counters](https://quantlib-python-docs.readthedocs.io/en/latest/dates.html)
- [QuantLib-Python bond and vanilla-swap interfaces](https://quantlib-python-docs.readthedocs.io/en/latest/instruments/fixedincome.html)
- [QuantLib bond pricing engine](https://quantlib-python-docs.readthedocs.io/en/latest/pricing_engines/bonds.html)

The installed QuantLib version and exact numerical environment are recorded in
the benchmark report and dependency lock files.
