# M2 verification — 15 November 2026

> Historical execution record. Its test counts and pending items describe that
> increment, not the current project status. See the
> [M1/M2 closure checklist](m1_m2_closure_2026-11-15.md) for the final
> SQL coverage, hosted verification and curve findings dispositions.

Version 0.3.0. Numerical execution: Python 3.12.15, NumPy 2.5.4, SciPy 1.18.1,
Matplotlib 3.11.2. Historical inputs come from the previously audited local SQLite
database; no employer/client data is used.

## Automated verification

**90 tests passed; one PostgreSQL integration test skipped.**
Evidence: `artifacts/test-results-m2-2026-11-15.xml`.

The 28 additional curve cases include:

- Flat continuous-zero discount/forward identities.
- Flat par-coupon bootstrap versus an analytical discount sequence.
- Bootstrap versus an independently assembled and solved cash-flow matrix.
- Scalar NS/NSS discount and par calculations independent of production helpers.
- Synthetic NS/NSS quote and discount recovery (fit RMSE below 0.00001 bp).
- Negative rates, discounts above one, small-time loading limits and final stubs.
- Wrong units, duplicate/unsorted maturities, missing anchors, nonpositive
  bootstrap discounts, invalid forwards and extrapolation rejection.
- Nonconvergence rejection and explicit database date/version selection.
- Missing/quarantined source yields rejected at the curve boundary.

## Executed historical comparisons

All four methods were calibrated for three preselected illustrative dates.
The numbers below are in-sample par-quote RMSE, in basis points:

| Date | Linear zero interpolation | Natural cubic zero interpolation | NS | NSS |
|---|---:|---:|---:|---:|
| 16 March 2020 | < 1e-8 | < 1e-8 | 2.2433 | 2.1804 |
| 30 December 2022 | < 1e-8 | < 1e-8 | 8.3352 | 5.1494 |
| 31 December 2025 | < 1e-8 | < 1e-8 | 3.7723 | 2.8238 |

Linear/cubic exact node fit follows their construction. It does not establish
better between-node economics or out-of-sample performance. NSS has more degrees
of freedom; a smaller in-sample error is not sufficient to prefer it.

## Findings requiring model review

- 16 March 2020: NS has a poorly conditioned parameter fit. NSS reaches a
  parameter bound and has negative sampled implied forwards. Review the detailed
  report, including the distinction between the region below 3M and the quoted
  maturity range; do not interpret these outputs as observed market forward rates.
- 31 December 2025: NSS has a poorly conditioned parameter fit even though its
  quote-fit error is relatively small.
- Linear/cubic forwards show sharp changes around some sparse quote maturities.
  The 31 December 2025 plot makes the effect around 20Y visible. Smoother par
  curves do not necessarily imply smooth or economically convincing forwards.

These findings are disclosed in JSON/CLI results. No method has been approved for
live pricing. Curve validity, parameter stability and institutional validation
are not established by solver convergence alone.

## Artifacts and limitations

`artifacts/curve_demo_m2_2026-11-15/` contains a summary and, for each date:

- `curve_nodes.csv`: 120 quarterly points per method (480 rows), with units and
  compounding specified in the companion report. The final 30Y point has no
  next-3M forward because extrapolation is disabled.
- `quote_repricing.csv`: 40 input/model comparisons per date.
- `calibration_report.json`: inputs, source lineage, conventions, parameters,
  solver diagnostics, sampled curve properties and review flags.
- `curve_comparison.png` and `.pdf`: par, zero, discount and forward panels.

This is a synthetic-instrument reconstruction of published par yields. Actual
settlement/day-count rules, security-level market prices and OIS/swap quotes are
not included. Full-history fitting, held-out-tenor studies, parameter sensitivity
and external instrument benchmarks remain pending. PostgreSQL/Docker and hosted
CI also remain unverified. The pure numerical tests ran successfully without
those infrastructure components.
