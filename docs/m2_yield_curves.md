# M2 — Yield-curve mathematics and implementation

Version 0.3.0, 15 November 2026. This increment constructs research curves from
published Treasury par yields using explicit synthetic instruments. It does not
bootstrap from individual traded bond prices or OIS/swap term quotes.

## Inputs and financial conventions

Inputs are the ten selected par-yield quotes at 3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y, 10Y,
20Y and 30Y for one observation date and one dataset version. Missing/quarantined
rates fail the curve request; no silent filling of missing input tenors occurs.
Input data-quality findings are retained in the report.

Time is idealised years, computed as tenor months divided by 12. Synthetic
instruments have unit principal, unit par price, semiannual coupons and a final
stub if required. At maturities of six months or less, there is a single payment
with accrual fraction equal to maturity. No actual settlement date, holiday
calendar, Actual/Actual calculation or ex-coupon rule is represented. These
conventions are modelling assumptions, not a claim to reproduce Treasury's own
underlying bond universe or curve methodology.

The published data are par yields. They cannot be inserted directly into
zero-rate discount formulas. The [Treasury methodology](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology)
describes the official curve. Our synthetic reconstruction is a separate model.

## Notation and shared calculations

- `t`, `T`: idealised times in years.
- `D(t)`: discount factor to time `t`, with `D(0)=1`.
- `z(t)`: continuously compounded zero rate (also called a spot rate).
- `alpha_i`: accrual fraction for coupon period `i`.
- `c(T)`: annual par coupon rate of a synthetic instrument maturing at `T`.
- `f(a,b)`: continuously compounded forward rate over `[a,b]`.
- All stored/exported rates are decimal; figures display percentage yields.

Discount and zero-rate relationship:

```text
D(t) = exp(-z(t) * t)
z(t) = -log(D(t)) / t, for t > 0
```

Synthetic par instrument with unit principal:

```text
1 = c(T) * sum_i(alpha_i * D(t_i)) + D(T)
c(T) = (1 - D(T)) / sum_i(alpha_i * D(t_i))
```

Forward and equivalent nominal semiannual spot rates:

```text
f(a,b) = [log(D(a)) - log(D(b))] / (b-a), where b > a
spot_semiannual(t) = 2 * [exp(z(t)/2) - 1]
```

The semiannual spot field is another quotation of the same zero rate, not a
different economic rate. The reported three-month forward is a finite-interval
rate, not an instantaneous forward. Maturity zero is allowed for discount and
zero-rate limits; a zero-maturity par yield or zero-length forward is rejected.

## Synthetic par bootstrap

First linearly interpolate the supplied par quotes onto 0.5Y, 1Y, 1.5Y, ..., 30Y.
This creates *assumed* par coupons at missing semiannual maturities; it does not
create observed market quotes. For each semiannual maturity `t_n`, solve:

```text
D(t_n) = [1 - (c_n/2) * sum_{i<n} D(t_i)] / [1 + c_n/2]
```

For the separate 3M single-payment synthetic instrument:

```text
D(0.25) = 1 / [1 + 0.25 * c(0.25)]
```

The 3M discount does not enter instruments whose coupons start at 6M. A
nonpositive numerator/denominator is rejected. Negative input rates are allowed
when the resulting discounts remain valid; discount factors above one can be
consistent with negative rates and are not automatically an error.

## Linear and cubic methods

Convert the bootstrapped discount nodes to continuous zero rates. Linear
interpolation joins these zero nodes by straight lines. Natural cubic spline
interpolation fits a twice-differentiable piecewise polynomial with second
derivative zero at the first and last positive-time nodes. The boundary choice is
explicit in the code; see [SciPy CubicSpline](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.CubicSpline.html).

For times before the first 3M node, both methods hold its zero rate constant.
Queries after the final maturity fail. Cubic interpolation can overshoot, and
forward rates can show much more variation than par or zero yields. Neither
method is automatically certified arbitrage-free.

Both methods reprice the original input maturities almost exactly because all
their synthetic coupon payment dates are bootstrap nodes. Near-zero in-sample
error is a construction property, not evidence of forecasting superiority or
correctness of unobserved between-node forward rates.

## Nelson-Siegel and Nelson-Siegel-Svensson

For positive decay time `tau`, define:

```text
A(t,tau) = [1 - exp(-t/tau)] / (t/tau)
B(t,tau) = A(t,tau) - exp(-t/tau)
A(0,tau) = 1; B(0,tau) = 0

NS:  z(t) = beta0 + beta1*A(t,tau1) + beta2*B(t,tau1)
NSS: z(t) = beta0 + beta1*A(t,tau1) + beta2*B(t,tau1)
                + beta3*B(t,tau2)
```

The implementation uses `expm1` for stable small-time evaluation. Decay times
must be positive. NS has four parameters; NSS has six. The
[Federal Reserve's nominal curve documentation](https://www.federalreserve.gov/data/nominal-yield-curve.htm)
describes use of these model families; our calibration inputs and conventions
are different from that research dataset.

For each trial parameter set, compute its discount factors and resulting
synthetic par yields. Fit those par yields directly to the ten original quotes:

```text
minimise sum_j [10,000 * (model_par(T_j) - input_par(T_j))]^2
```

All input quotes receive equal weights in basis points. Do not fit the NS/NSS
zero-rate formula directly to par rates and then label the result a zero curve.
We use bounded local least squares, five deterministic starting points for NS
and eight for NSS, and select the smallest residual sum among successful runs.
The solver is [SciPy least_squares](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html).
Nonconvergence across all starts is an error, not a successful model output.

Bounds are beta0 in [-0.1,0.3], other betas in [-0.5,0.5], and decay times in
[0.05,40] years. These are disclosed research constraints. A global minimum is
not guaranteed. Results near bounds receive a review flag. Reports contain
per-start errors, solver messages, parameter order, bounds and evaluation counts.

## Diagnostics and acceptance limits

The numerical layer checks finite inputs, ordered/unique maturities, valid
discount factors, forward interval ordering and unsupported extrapolation.
Tests use analytical flat curves, a separately solved cash-flow matrix, scalar
NS/NSS formulas and synthetic calibration recovery. Synthetic quote recovery is
judged by quote error and discount factors; exact parameter recovery is not
required because different parameters can represent very similar curves.

Reports sample 1,200 forward intervals over 0-30Y and separately show the minimum
forward inside the observed tenor range. Negative forwards require contextual
review; they are not automatically an arbitrage violation. Positivity sampled
on a grid is not a complete arbitrage proof.

A Jacobian condition number above 1e8 raises a parameter-conditioning flag. This
is a local heuristic dependent on parameter scaling (betas in decimals, tau in
years), not proof of model instability. It motivates sensitivity analysis and
additional constraints/validation before adopting a curve. Bound and negative-
forward flags are also retained. A report can complete with flags; that does not
grant model approval. Every report has `approved_for_live_pricing=false`.

## Implementation and integration

- `curves/models.py`: curve interface, discounts, zero/spot/par/forward functions,
  interpolation and NS/NSS formulas. No database or UI dependency.
- `curves/calibration.py`: quote validation, synthetic bootstrap and fitting.
- `curves/service.py`: explicit dataset/date selection, comparisons, CSV/JSON and
  standalone PNG/PDF figures.
- `scripts/run_curve_demo.py`: reproducible three-date study from included data.
- CLI `curve-report`: one requested observation date and a new output directory.

Outputs retain input values, dataset/raw hashes, methodology version, package and
numerical-library versions, conventions and review flags. The package's release
manifest fingerprints the source files. Existing output directories are not
silently overwritten.

## M2 closure and retained limitations

The subsequent 65-date study, held-out 5Y validation, quote/solver sensitivity,
research selection policy and one dated Treasury/QuantLib instrument benchmark
are complete. Follow-up investigation of all four unselected dates is complete
with rejection retained. See [the current closure report](m1_m2_closure_2026-11-15.md)
for measured reasons, including the cubic short-end join and additional NSS
sensitivity findings. No gate was relaxed to manufacture approval.

General actual-security schedules and pricing belong to M3. Suitable traded
instrument quotes would be needed for a market bootstrap; Treasury par data alone
do not provide a market OIS discount/projection system. These are documented
boundaries of the delivered M2 research study, not claims of live suitability.
