# Verification record — 13 November 2026

> Historical execution record. Its test counts and pending items describe that
> increment, not the current project status. See the
> [M1/M2 closure checklist](m1_m2_closure_2026-11-15.md) for the final
> SQL coverage, hosted verification and curve findings dispositions.

Environment: Python 3.12.15 on Windows; SQLAlchemy 2.0.57; SQLite local storage.
Exact installed dependency versions are recorded in `requirements-lock.txt`.

## Results

- `python -m pytest -q`: **41 passed, 1 skipped**. The skipped test needs a
  PostgreSQL server. It is not counted as a pass.
- `python -m pip check`: no broken requirements.
- Editable package installation succeeded, validating the documented package
  structure and CLI entry point.
- Offline real-data demonstration: 249 source dates, ten selected tenors,
  2,490 usable observations; first import completed and the second was replayed.
- Replay left one dataset version, 2,490 observations, two findings and two
  ingestion-run records in the demonstration database.
- Live CLI `fetch --year 2025` also completed successfully against Treasury's
  public annual endpoint: 249 rows and 2,490 usable observations.
- PostgreSQL DDL rendered successfully from the shared schema. Rendering is not
  equivalent to executing SQL against PostgreSQL.

Two 3-month repeated-value candidates were raised: 25 March 2025 and 10 July
2025. Each marks the fifth equal value in consecutive available observations.
This is a configured review rule, not evidence of an actual erroneous quote.

Evidence:

- `artifacts/test-results.xml`
- `artifacts/demo_1b67386c/verification.json`
- `artifacts/demo_1b67386c/exports/`
- `artifacts/live_fetch/` (database, raw file and receipt manifest)

## Limits

PostgreSQL server integration, Docker execution and hosted GitHub CI have not
been executed in this environment. Whole-date coverage has not been certified
against an independently verified Treasury publication calendar. The project
does not yet price bonds or calculate market risk.

The first sandboxed pytest run hit a Windows temporary-directory permission
error. The same project tests then ran successfully with the required temporary
directory access. This infrastructure error was not suppressed or converted
into a test pass.
