# M6 verification - 16 November 2026 (IST)

Release 0.8.0 implements the complete statistics/time-series research scope in
[the M6 methodology](m6_statistics_time_series.md). UTC timestamps in execution
receipts are on 15 November; these executions occurred after midnight IST.

## Local execution

- Full suite: **314 passed, zero failed, zero skipped**, including real local
  PostgreSQL integration; 28 cases are new in M6, 286 were already present.
  JUnit evidence: `artifacts/m6_statistics/test-results.xml`.
- Numerical study: **19 benchmarks passed**, all candidate fits converged.
  `artifacts/m6_statistics/verification.json` records versions, thresholds,
  source hashes, selection and findings. Individual comparisons are in
  `numerical_benchmarks.csv`.
- Fresh-kernel notebook: **12 executed code cells, eight embedded figures,
  zero errors**. Receipt:
  `notebooks/05_M6_Statistics_Time_Series_Walkthrough_execution_receipt.json`.
- Historical database and audited CSV hashes remained unchanged in both
  benchmark and notebook runs. No ingestion or daily-schedule changes occurred.

## What the checks establish

ADF/KPSS level/change statistics are compared with arch unit-root implementations
at matched lag settings (absolute tolerance 1e-7). OLS coefficients are checked
by direct matrix calculations (1e-9); HAC covariance by direct Newey-West
calculation (1e-8); logistic likelihood score by its first-order condition (1e-6).
Five AR/MA/ARIMA forecast prefixes remain unchanged under future perturbation
(1e-9). GARCH normal/t recursion agrees with arch's first one-step forecast
(relative 1e-10) and passes future-perturbation checks. These checks use some
shared numerical dependencies and do not establish universal model correctness.

Unit tests additionally verify exact lag alignment, training-only scaling,
no imputation, missing-calendar rejection, sample covariance, rolling volatility,
hand-calculated scores, invalid-input rejection, GARCH recursion, interval
construction, validation-only selection, and CLI output/dispatch behavior.
The end-to-end benchmark executes the real study rather than a mocked CLI.

## Reproducible study results

Training has 3,001 targets, validation 250 and test 499. All 17 candidate series
produce predictions in each evaluation stage: **4,250 validation rows** and
**8,483 test rows**, with 34 model-comparison rows across both stages.
Forecast origins and parameter-training endpoints precede their targets.
Saved RMSE values reconcile with the row-level errors to tolerance 1e-10.

Validation selects linear regression, logistic regression and rolling60.
Held-out linear RMSE is 5.324693 bp versus 5.338258 for zero change; the HAC
loss-improvement interval crosses zero (p=0.228359). Logistic log loss is
0.694204 versus 0.690358 for the prior-frequency baseline, so it underperforms.
Rolling60 QLIKE is 4.327104 versus constant variance 4.350197. Slightly better
GARCH test scores do not change the frozen selection. No trading-alpha claim.

## Hosted verification and delivery evidence

The CI workflow now runs the M6 numerical benchmark and M6 notebook alongside
all earlier benchmarks/notebooks, the full PostgreSQL test suite, SQL rollback
checks and Docker Compose integration. Local Docker/WSL is not installed;
Compose evidence must come from the hosted job.

The final delivery's `github_run_verification.json` records the exact commit,
run URL, and all three job/step outcomes. Delivery is gated on a successful run
for that exact revision. `DELIVERY_MANIFEST.json` hashes all payload files;
the ZIP is read back and checked before publishing. Release asset sizes and
GitHub-reported SHA-256 digests are compared with local files.

The GitHub release is
[m6-complete-2026-11-16](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/m6-complete-2026-11-16).
Final local folder and ZIP use `Fixed_Income_Platform_M6_Complete_2026-11-16`
under the user's Hudson OneDrive directory. Local saving does not establish
cloud synchronization. The operations-data branch remains separate and the
daily 13:00 IST cloud ingestion is preserved.
