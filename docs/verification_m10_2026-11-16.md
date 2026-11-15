# M10 verification - 16 November 2026 IST

Release 0.12.0 completes original credit-risk Module 10 in its documented research
scope. Every credit record and outcome is synthetic. The methodology, exact
formulas, chronology, results and remaining integration work are documented in
[M10 credit risk](m10_credit_risk.md).

| Executed check | Result |
|---|---|
| Cumulative tests | 481 passed, zero skipped; 48 new M10 tests versus M9's 433 |
| Outcome chronology | Training/validation/test maturity gates and future feature rejection; three negative controls reject deliberately immature cutoffs |
| Numerical checks | Eight study checks: manual logistic probabilities, JSON roundtrip, rank-sum AUC, ranking preservation, score inversion, EL product, stress ordering and stochastic/absorbing transitions |
| Edge cases | PD/LGD boundaries, invalid exposures, missing bins, tied scores, one-class samples, Wilson endpoints, duplicate/mislabelled data, inconsistent loss/rating data, unsupported horizons and output protection |
| Synthetic reproduction | Seeded generator reproduces all 17,280 archived rows within declared floating-point tolerance |
| Backtesting | 24 monthly held-out cohorts; six sensitivity scenarios; 108 migration projection entries |
| Notebook | Fresh kernel, 14 executed code cells, 10 figures, zero errors; saved notebook/HTML hashes |
| Existing modules | Full suite includes actual PostgreSQL checks from earlier modules; M10 itself adds no new database tables |
| Input preservation | Historical Treasury database, audited CSV and synthetic credit CSV unchanged |

Saved local evidence is `artifacts/m10_credit/test-results.xml`,
`artifacts/m10_credit/verification.json` and the notebook execution receipt.
The test command is `scripts/run_local_checks.py --output
artifacts/m10_credit/test-results.xml`; benchmark is `scripts/verify_credit.py`.
The model's five findings remain recorded, including the held-out calibration
and loss gaps. Passing implementation tests does not imply perfect forecasting.

Synthetic CSV SHA-256:
`b5d6b3de1593df115ada6ec76c978130d757e55aa5fbaddb6abd3d63a2733251`.
Treasury CSV SHA-256:
`4951e634c484432433967972bb853294fcc437c6786e661ee1a58d83697db1c5`.
Historical SQLite SHA-256:
`30616b6a6090350eaa2ef4735579d4ad60447a14fb8c6588aa9d99f34921fa7a`.

The hosted workflow checks the full suite, PostgreSQL/Compose, M3-M10 benchmarks
and all nine notebooks. Delivery is gated on successful CI for the pushed
revision. Exact run/job/step evidence is saved with the package in
`github_run_verification.json`, avoiding a future run ID inside the tested commit.

Private release: [m10-complete-2026-11-16](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/m10-complete-2026-11-16).
Final folder and ZIP: `Fixed_Income_Platform_M10_Complete_2026-11-16`, under the
user's corporate OneDrive root. The package includes complete tracked source,
public Treasury and synthetic credit data, tests, SQL, reports, notebooks and
CI evidence. A manifest records each payload file hash; ZIP and remote release
asset digests are verified. Credentials, runtimes and virtual environments remain
excluded. Local save does not prove OneDrive cloud synchronization.

The daily 13:00 IST cloud ingestion and separate operations-data branch are
preserved. There is no new live credit workflow or actual lending deployment.
The unified application/API, dashboard and final integration phase remain.
