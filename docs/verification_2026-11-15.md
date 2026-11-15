# M1 history verification — 15 November 2026

> Historical execution record. Its test counts and pending items describe that
> increment, not the current project status. See the
> [M1/M2 closure checklist](m1_m2_closure_2026-11-15.md) for the final
> SQL coverage, hosted verification and curve findings dispositions.

Release 0.2.0; Python 3.12.15 on Windows; SQLite local execution.
User-facing date follows Asia/Calcutta; raw receipts and run records use UTC.

## Executed and verified

| Check | Result |
|---|---|
| Public Treasury annual backfill | All 16 years, 2010-2025, processed successfully |
| Selected observations | 40,020 date/tenor records |
| Usable yields | 40,010 |
| Preserved NULLs | 10, in the empty dated source row for 11 October 2010 |
| FRED comparable pairs | 40,010 |
| Yield mismatches | 0 |
| Maximum absolute difference | 0 basis points |
| Usable reference observations absent/unusable in Treasury | 0 |
| Usable Treasury observations absent from reference | 0 |
| Combined temporal review signals | 233 repeated-value candidates; 2 large-change candidates |
| Signals crossing year boundaries | 3 |
| Automated tests | 62 passed, 1 PostgreSQL test skipped |
| Dependency consistency | `pip check` reported no broken requirements |
| Offline full-history replay | All 16 years replayed from checksum-verified cache |

The 233 repeated-value candidates are not 233 confirmed stale-data incidents.
Thresholds are five unchanged available/reference-contiguous observations and
strictly more than 50 bp movement. Small short-term yields can legitimately repeat.

The initial backfill rejected 2010 because an individual date had no selected
yield fields. The regression was fixed and tested; parser v2 retained ten NULLs
and preserved the raw entry. The original failed-run record and prior parser
versions remain in the archive.

Consequently, the physical history database contains **31 processed versions and
77,520 rows**, including earlier v1 processing of 15 years. These are not 77,520
distinct market observations. The successful history report explicitly selects
one v2 dataset per year, giving **40,020 selected records**.

Offline replay left database versions at 31 and rows at 77,520. Only ingestion-run
records increased, from 32 to 48. No network was used by that verification script.

## Evidence files

- `artifacts/test-results-2026-11-15.xml`: current automated test results.
- `artifacts/history_audit/coverage_report.json`: source receipts, selected
  datasets, per-year coverage and comparison results.
- `artifacts/history_audit/replay_verification.json`: before/after replay counts.
- `artifacts/history_audit/history_observations.csv`: selected observations.
- `artifacts/history_audit/discrepancies.json`: empty list for this snapshot.
- `artifacts/history_audit/temporal_findings.json`: review candidates.
- `data/history/raw/`, `manifests/`, `fetch_attempts/` and `annual_cache/`:
  preserved sources, import/download records and reproducible cache.
- `data/reference/fred_2010_2025.csv` and `.json`: reference bytes and receipt.

## Practical limits

FRED distributes related underlying Treasury/Federal Reserve data. Agreement
checks transport, parsing, unit conversion and cross-source consistency; it is
not independent economic validation. A date missing from both feeds will not be
detected. No certified publication calendar or point-in-time historical database
is claimed. The reference endpoint returned broader history, which the audit
explicitly filtered to 2010-2025.

PostgreSQL/Docker remain unavailable locally. Their configuration and optional
tests are supplied, but actual server execution, migrations and query-plan
performance checks remain pending. Hosted CI and scheduled ingestion have not
been run. Curve construction, bond pricing and risk calculations have not begun.
