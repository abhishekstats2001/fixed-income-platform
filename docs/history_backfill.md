# Historical data extension — 15 November 2026

## What changed

`history.py` downloads one year at a time, persists an audit record before HTTP
starts, ingests the response through the shared pipeline, and caches its raw-file
checksum. A restart uses validated cached bytes and still applies the current
parser/rules. If one year fails, the others continue and the report is marked
`partial_failure`; the CLI returns a nonzero exit code. Failed years can be retried
without duplicating completed years.

A download attempt is `started`, `downloaded` or `failed`. Downloaded does not
mean parsed or ingested successfully. The ingestion log records those outcomes
separately. Only exception class names are stored for HTTP failures; arbitrary
exception messages may contain sensitive connection information. An interrupted
attempt can remain `started`, making an unfinished request visible.

Annual cache records are in `data/history/annual_cache/`. Every replay checks the
source URL, year, checksum format and actual raw-file SHA-256. Tampered cache is
not silently trusted or replaced. `--refresh` explicitly requests new source
bytes; old raw files and database versions remain available. The single-writer
restriction remains; distributed scheduling/locking is not implemented.

## Historical empty-row regression

The 2010 feed contains a dated entry for 11 October 2010 with no selected yields.
The original parser rejected an annual file when an individual row contained no
selected fields. Parser v2 checks that the feed has a recognised yield schema,
then preserves an empty dated row as ten NULL observations plus quality findings.
A whole file with no recognised yield fields is still rejected.

Parser version was incremented, so existing v1 outputs were preserved and the
selected annual history was processed with v2. The database therefore contains
older and current processed versions. Use the explicit dataset IDs from a
successful backfill report; never sum or combine all stored versions as if they
were distinct dates.

## Coverage reference and provenance

The audit compares Treasury par-yield observations with these FRED daily series:
DGS3MO, DGS6MO, DGS1, DGS2, DGS3, DGS5, DGS7, DGS10, DGS20 and DGS30.
[FRED's DGS10 documentation](https://fred.stlouisfed.org/series/DGS10) identifies
the daily percent units and H.15 source. [H.15](https://www.federalreserve.gov/releases/h15/)
explains that its release is not posted on holidays or Board closures.

The reference CSV and retrieval/checksum receipt are in `data/reference/`.
The endpoint returned a broader history despite the requested date bounds; the
parser explicitly filters to 1 January 2010 through 31 December 2025. Blank and
dot values mean unavailable, not zero. It rejects malformed values, duplicate
dates and years/tenors with no usable reference data.

For each selected date/tenor, the audit distinguishes:

- Both values present: compare after percentage-to-decimal conversion.
- Reference value present, Treasury unavailable: missing/unusable Treasury issue.
- Treasury value present, reference unavailable: reference discrepancy.
- Both unavailable: no value match is claimed.

Numerical comparison tolerance is 0.000001 basis point, for floating-point noise,
not to excuse an economically meaningful difference. Actual maximum difference
for this snapshot was zero. A report with discrepancies is `review_required` and
the CLI returns nonzero. No values are automatically changed to match FRED.

Reference observed dates are exported per year for inspection. They are not a
certified market calendar. A date absent from both sources is not detected by
this check. The providers share underlying information; agreement does not prove
independent market-price correctness. Retrieval timestamps are UTC; the release
date in this documentation follows the user's Asia/Calcutta timezone.

## Combined temporal checks

The selected history is sorted by date and tenor. Rate jumps and equal-value
streaks are evaluated across annual file boundaries. A missing usable value or a
gap relative to reference observed dates breaks continuity. Flags identify when
the relevant comparison or streak crosses a year boundary.

Thresholds remain configurable through `QualityRules`: more than 50 bp change,
and five unchanged consecutive available/reference-contiguous observations by
default. These are review signals. In low-rate periods, rounded short yields can
legitimately remain unchanged. No claim of confirmed stale market data is made.

## Reproduction and artifacts

`scripts/verify_history.py` performs an offline cached replay of all sixteen
years, asserts that version/observation counts do not change, and regenerates the
coverage audit. It must have the included history database/cache and reference
files; it deliberately does not download missing data.

`artifacts/history_audit/` contains:

- `coverage_report.json`: selected datasets, annual counts, reference provenance,
  discrepancy counts, maximum error and limitations.
- `history_observations.csv`: one selected vintage per year, with explicit units.
- `discrepancies.json`: missing/different values requiring review.
- `temporal_findings.json`: combined-history review flags.
- `reference_observed_dates/`: date lists, explicitly not a certified calendar.
- `replay_verification.json`: before/after database counts and replay evidence.

Subsequent work verified PostgreSQL integration, schema migrations, query plans
and scheduled execution separately from this backfill. M2 research curves are
also delivered. See [the current M1/M2 closure report](m1_m2_closure_2026-11-15.md)
for the complete evidence mapping; general pricing remains M3 work.
