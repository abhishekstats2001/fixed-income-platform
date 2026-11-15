# M4 verification record — 15 November 2026

Release 0.6.0 completes interest-rate risk on the existing M1–M3 research engine.
The [M4 methodology](m4_interest_rate_risk.md) maps every original requirement
to code and evidence. No earlier milestone data or rejection decision changed.

## Observed local results

- Full suite: **245 passed, zero skipped**, including actual PostgreSQL,
  M1–M3 regression, cloud persistence, and 54 M4 tests.
- Twelve bond yield-Greek benchmark cases (six schedules, positive/negative
  yields) matched QuantLib. Maximum modified-duration error: approximately
  `5.33e-15` years, versus `1e-10` tolerance.
- Sixty bond key-rate central repricings matched QuantLib within `1e-9` currency
  per 100 face.
- Thirty-three swap parallel/bucket comparisons across joint, discount and
  projection channels matched QuantLib. Maximum DV01 difference: approximately
  `2.91e-11` per 1m notional, versus `1e-7` tolerance.
- DV01 and convexity convergence verified for periodic, continuous and simple
  yields; 1bp relative errors below `1e-6`. Smaller-bump roundoff remains visible.
- Signed portfolio aggregation, zero-NPV behavior, historical-fixing freeze,
  scenario repricing, invalid input rejection and M2 rejection gates verified.
- M4 notebook: **10 code cells, five embedded figures, zero errors**, fresh kernel.
- Historical SQLite and selected observations CSV hashes unchanged.

Evidence files: `artifacts/m4_risk/verification.json`,
`finite_difference_convergence.csv`, `test-results.xml`, three full JSON risk
examples, and `notebooks/03_M4_Interest_Rate_Risk_Walkthrough_execution_receipt.json`.
The executed notebook and HTML preserve all displayed tables and graphs.

## Hosted checks and delivery

The updated CI workflow runs all tests against PostgreSQL, the supplied Docker
Compose smoke test, M3/M4 numerical benchmarks and all three notebooks in fresh
kernels. The final delivery's `github_run_verification.json` records the exact
commit, hosted run URL and all job/step conclusions. Release assets and the full
source/data/notebook ZIP are uploaded to the private GitHub repository; its
delivery manifest and ZIP checksum allow verification of the received files.

The standing daily cloud-ingestion workflow is preserved. Its 13:00 IST daily
schedule and independent durable data branch do not depend on this notebook.
Old milestone packages remain historical snapshots. A local OneDrive delivery
does not itself prove cloud synchronization.
