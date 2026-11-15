# M1/M2 pending-work completion report

> Historical execution record. Its test counts and pending items describe that
> increment, not the current project status. See the
> [M1/M2 closure checklist](m1_m2_closure_2026-11-15.md) for the final
> SQL coverage, hosted verification and curve findings dispositions.

Later same-day update: the Windows task is now scheduled for **13:00 IST**.
GitHub account/repository setup is complete and hosted CI passed 111 tests.
See [the GitHub setup record](github_setup_2026-11-15.md). The schedule and
external blockers recorded below describe the earlier verification snapshot.

Release 0.4.0, verified locally on 15 November 2026. This report supersedes the
pending-work lists in earlier milestone reports. Scope is the follow-up work on
the existing data and curve modules, not the entire ten-module platform.

## Executed results

| Previously pending | Result and evidence |
|---|---|
| Actual PostgreSQL run | PostgreSQL 17.12, password authentication, loopback-only port 55432. Sixteen annual datasets, 40,020 observations exactly equal to the explicitly selected SQLite versions. `artifacts/completion/postgres/verification.json` |
| Migrations | Ordered, transactional v1 baseline and v2 monitoring/index migration. A fresh PostgreSQL database was populated at v1 before upgrade to v2; counts preserved. Legacy SQLite adoption, rollback, repeated upgrade and unknown-version rejection tested. |
| Query performance | All four shipped SQL queries executed on PostgreSQL, returning 10 / 2,490 / 1 / 2,450 rows. Actual `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)` saved. Dataset/date lookup uses the new index; transaction-local sequential-plan comparison recorded. |
| Daily ingestion | Windows task `FixedIncomePlatform-DailyTreasury` registered at 07:00 India time. First scheduler-triggered run finished with result 0 on 15 November. Next trigger recorded as 16 November, 07:00. `artifacts/completion/scheduler.json` |
| Publication freshness | First task run ingested 2,180 valid 2026 observations. Expected and latest complete date both 13 November; no missing due dates. `data/operations/monitoring/` |
| Independent calendar | QuantLib 1.44 US GovernmentBond calendar generated without using source observations. All 4,001 usable publication dates in 2010–2025 match; zero missing/unexpected. Version-tagged calendar source and checksum archived. `artifacts/completion/calendar/` |
| Broader curve history | 64 quarter-end dates from 2010–2025 plus 16 March 2020: 65 dates, all four methods. `artifacts/completion/curves/` |
| Held-out quotes | 5Y quote removed before interpolation, bootstrap and calibration on all 65 dates, then compared with the retained actual quote. |
| Sensitivity/stability | Three regimes: 2020-03-16, 2022-12-30, 2025-12-31. Parallel and 10Y-only ±1bp shocks; alternative tau starts at 0.5x/2x with 3,000 evaluation limit. Curve and parameter changes retained. |
| Acceptance/selection | Explicit research gates applied to every date, with no forced selection if every method needs review. Four dates have no eligible model. |
| Real-instrument benchmark | Treasury CUSIP 91282CPL9: auction price and accrued interest reproduced at published precision. All four dated-curve prices independently match QuantLib within 1e-9 per $100. `artifacts/completion/bond_benchmark/` |
| Regression/dependencies | **111 tests passed, zero skipped**, including PostgreSQL and all shipped SQL queries. `artifacts/completion/test-results.xml`. `pip check`: no broken requirements. |

The original `TRAILING` CTE name worked on SQLite but failed on PostgreSQL because
it is reserved there. It is now `trailing_window`, with a PostgreSQL regression
check covering every shipped query. This is why actual backend execution matters.

## How the daily job works

The task downloads a fresh annual public Treasury feed, archives bytes and a fetch
receipt, ingests a version transactionally, and checks whether all ten core tenors
are present on each expected date through the latest due publication day. It uses
the source's latest due year at the January boundary. Unchanged quotes do not
count as publication lateness; repeated-value quality findings remain separate.

The operational cutoff is **18:00 America/New_York**, with daylight saving handled
by timezone data. This is a project monitoring SLA, not a claim about a guaranteed
Treasury release time. The 07:00 India trigger falls after the prior US evening
cutoff in both EST and EDT. Weekends, holidays, year transitions and missing
interior dates are tested. Calendar rules are reviewed through 2027; extension
beyond that range fails explicitly until reviewed.

The registered task runs from the workspace Python environment and uses
`data/operations/monitor.db` (SQLite) for self-contained scheduled operation.
PostgreSQL integration is separately verified; to schedule against PostgreSQL,
set `FI_DATABASE_URL` for the task's execution environment and provide an available
server. No database password is stored in the scheduled-task arguments.

This is a per-user interactive Windows task: the machine must be available, the
user logged on and the network reachable. Missed triggers run when available;
overlapping scheduled instances are ignored. It is not an always-on hosted job.
The workspace is the active execution location; the OneDrive folder is the saved
release snapshot. Changing the snapshot does not change the registered job.

Calendar validation is independent of both the Treasury and FRED observations,
but it is **not a formally Treasury-certified historical publication calendar**.
Unexpected future closures still need review. The 2010-10-11 empty source row is
a holiday, remains preserved as null, and is not a missing usable trading day.

## Curve-study interpretation

| Method | Held-out 5Y RMSE (bp) | Maximum held-out error (bp) | Research eligible / 65 |
|---|---:|---:|---:|
| Linear zero interpolation | 6.8976 | 14.5000 | 3 |
| Natural cubic zero interpolation | 6.8976 | 14.5000 | 58 |
| Nelson–Siegel | 4.0948 | 11.5206 | 40 |
| Nelson–Siegel–Svensson | 3.2770 | 10.2484 | 29 |

Linear and cubic have the same held-out 5Y errors because both first fill the
missing par node using the same linear par interpolation and then reprice that
bootstrap node. This test does not distinguish their between-node curve shapes.
These are cross-sectional holdouts, not future-return forecasting results.

The declared research policy uses a 15bp maximum in-sample error, 25bp held-out
error, 25bp maximum adjacent forward change on the 1,200-interval grid, and
review gates for boundary/weakly identified parameters and negative forwards.
Negative forwards trigger contextual review, not a claim of automatic arbitrage.
Stress-date gates additionally allow at most a 10bp zero-rate response to a 1bp
quote shock and a 1bp curve change from solver-setting perturbations. Thresholds
are declared research tolerances, not industry or regulatory standards.

When several methods pass, preference is NS, NSS, linear, cubic. Selection counts
are NS 40, NSS 7, linear 1, cubic 13, none 4. No method passes all gates on
2015-12-31, 2022-06-30, 2022-09-30 or 2022-12-30. Those dates remain explicitly
unselected; a low fitting error does not override stability/shape concerns.

Quote shocks produce at most 2.1657bp sampled zero-rate movement across the three
stress dates. NSS changes by up to 7.6766bp under alternative solver starts in
December 2022, despite a small response to quote shocks. The latter is a solver
stability finding, and the policy catches it. Parameter changes are also saved;
small curve moves must not be presented as stable individual NSS coefficients.

Sensitivity is sampled on three dates, not every historical day. The broader
study samples quarter ends, not all 4,001 days. Curves retain synthetic par-coupon
assumptions, sparse inputs and bounded local optimization. Findings are now
measured and governed; they have not been concealed by relabeling every fit safe.
No curve in this release is approved for live pricing.

![Validation summary](../artifacts/completion/curves/validation_summary.png)

## Actual instrument and convention check

The [24 November 2025 Treasury auction result](https://www.treasurydirect.gov/instit/annceresult/press/preanre/2025/R_20251124_3.pdf)
reports CUSIP 91282CPL9, coupon 3.375%, yield 3.489%, dated date 30 November 2025,
settlement/issue 1 December 2025 and maturity 30 November 2027. Published clean
price is 99.781736 per $100, and accrued interest is 0.09272 per $1,000.

Our Treasury-convention price is **99.7817361713**, matching the published price
at its precision. Accrued interest is **0.0927197802 per $1,000**, also matching.
The first fractional coupon period uses simple discounting under the
[Treasury pricing formulas, Appendix B](https://www.ecfr.gov/current/title-31/subtitle-B/chapter-II/subchapter-A/part-356/appendix-Appendix%20B%20to%20Part%20356).
QuantLib's `Compounded` convention instead uses a fractional power and gives
99.7818172571. Our separate compounded implementation matches that value; the
small convention difference is explicitly recorded, not treated as numerical error.

Four curve-based valuations additionally use actual dates, semiannual end-of-month
coupons, Actual/Actual coupon accrual, following business-day payments, explicit
issue settlement, and Actual/365 Fixed mapping to research curve time. QuantLib
independently generates cashflows and discounts the same supplied node values.
Maximum library difference is about 4.3e-14 per $100. This verifies dated pricing
mechanics, not independent agreement about the economics of the estimated curve.

Curve prices differ from the auction price by approximately 0.036–0.066 per $100.
Auction yields and closing constant-maturity par yields are different inputs;
zero market-price residual is not expected. One real instrument does not replace
the future full security-master, general pricing or OIS/swap modules.

## Reproduction and operations

From the project directory, after installing `requirements-lock.txt` and the
editable package, use the isolated Python interpreter:

```powershell
.\.venv\Scripts\python.exe -m fi_platform --data-dir data/history migrate
.\.venv\Scripts\python.exe scripts/verify_calendar.py
.\.venv\Scripts\python.exe scripts/validate_curves.py
.\.venv\Scripts\python.exe scripts/verify_bond_benchmark.py
.\.venv\Scripts\python.exe scripts/daily_ingestion.py
.\.venv\Scripts\python.exe scripts/run_local_checks.py
```

The curve study resumes saved date checkpoints. To deliberately recompute after
changing methodology, archive/rename its output folder first; do not mix old
checkpoints with changed methods. The auction PDF is downloaded only when absent
and thereafter checked against its receipt. Calendar/source receipts are retained.

`scripts/verify_postgres.py` runs against `FI_TEST_DATABASE_URL`, which must name a
dedicated validation database; it compares the full selected history and expects
no unrelated observations. On this machine it can use the isolated portable
cluster. `scripts/start_local_postgres.ps1` restarts that local cluster if needed.
The runtime binaries, local cluster and password are intentionally not in the
release or Git. A new machine should supply PostgreSQL directly or via
`compose.yaml`; it cannot use the omitted machine-local runtime automatically.

Migrations are forward-only; no destructive down migration is offered. Legacy
adoption checks the baseline table/column set before recording its version.
The SQL schema file is a DDL reference; use the CLI migration runner to create or
upgrade a database and record its version history.

## Two external execution checks still blocked

1. **Hosted GitHub CI:** workflow is supplied, but `gh auth status` reports no
   authenticated host and this checkout has no configured remote. Local execution
   of the complete tests passed. A user-owned repository and authenticated account
   are needed before a hosted run can be performed; no code was published.
2. **Docker execution:** Docker Desktop/CLI is absent and `wsl --status` reports
   WSL is not installed. The PostgreSQL service was exercised directly on Windows,
   not inside a container. Docker installation/backend setup remains an environment
   prerequisite; container startup is not claimed as verified.

These two checks do not negate the executed database, ingestion or numerical
results. No automatic approval rejection caused these blockers. Later platform
modules remain in the original scope and have not been represented as completed.

## Source references

- [Official PostgreSQL Windows distribution](https://www.postgresql.org/download/windows/)
  and [EDB binaries](https://www.enterprisedb.com/download-postgresql-binaries).
  Downloaded archive: `postgresql-17.12-1-windows-x64-binaries.zip`, SHA-256
  `a2cd8a774389347b70be7748ac4a37ef43cb6ee539c5fc3e85ae264b15e4a04c`.
- [QuantLib v1.44 US calendar implementation](https://github.com/lballabio/QuantLib/blob/v1.44/ql/time/calendars/unitedstates.cpp)
  and [SIFMA holiday schedule](https://www.sifma.org/resources/general/holiday-schedule).
- [Treasury interest-rate statistics](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/)
  for the published par-yield input context.
