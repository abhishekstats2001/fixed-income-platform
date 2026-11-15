# M1: Financial market data engine — implementation notes

This document describes the first increment. The 15 November extension adds
historical backfill, HTTP-attempt auditing and combined-history checks; see
[history design](history_backfill.md) for current behaviour. Parser v2 preserves
dated rows with no selected yields as NULLs rather than rejecting the whole file.

## Purpose and mathematics

Provide auditable observations for future curve, pricing and risk engines.
The only financial transformations in this increment are percent-to-decimal
conversion and basis-point differences:

- `decimal_rate = source_percentage / 100`.
- `change_bps = (current_decimal_rate - previous_decimal_rate) * 10000`.

No interpolation, estimated yield, forward filling, pricing or market-risk
calculation is performed. Treasury par rates must not be used as zero rates.
The [Treasury methodology](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology)
describes the published curve. The
[developer notice](https://home.treasury.gov/developer-notice-xml-changes)
documents the annual XML endpoint, additional fields and omitted null elements.

## Data dictionary and relationships

| Table | Keys and meaning |
|---|---|
| data_sources | source_id PK; real Treasury and synthetic fixtures have separate source identifiers |
| market_series | series_id PK; source_id FK; source field, maturity months, USD, par_yield, percent/decimal units |
| dataset_versions | dataset_id PK; source_id FK; raw hash/path, original URL, receipt/import timestamp, parser version, rules, synthetic flag, requested year, raw row count |
| observations | composite PK(dataset_id, series_id, observed_on); rate, raw_value, quality_status, source_row |
| quality_findings | composite PK(dataset_id, finding_number); category/severity/message, optional date/tenor/source row |
| ingestion_runs | run_id PK; nullable dataset_id FK; timestamps, completed/replayed/failed status, source URL/hash and message |

Rate values are decimal floating-point values for downstream numerical modelling;
raw text is retained. Percent conversion first uses Decimal to avoid a premature
binary conversion. Null means unavailable or quarantined, never zero.

Status meanings: `valid`, `missing`, `invalid`, `out_of_range`, `conflict`.
Source rows refer to one-based XML entry numbers, not file line numbers.
Dataset and source identifiers must travel with exported observations.

PostgreSQL stores timezone-aware timestamps; SQLite is only the portable demo
backend and its timestamp rendering may omit the timezone offset. All timestamps
are created in UTC, and manifests use explicit UTC offsets.

## Cleaning and quality rules

1. Reject malformed/unsafe XML, non-Atom responses, paginated feeds and unexpected
   property schemas. Do not ingest an HTML error page as an empty successful run.
2. Parse observation dates. Invalid-date rows are excluded with an error finding;
   a file with no usable dates is rejected. A wrong requested year is rejected.
3. Select ten core tenors. Omitted or explicitly null values remain null.
4. Reject non-numeric and non-finite values. Preserve the original text.
5. Quarantine rates outside the configurable decimal range (default -0.05 to
   0.30). This is a sanity threshold, not a universal financial law. Negative
   rates inside the range are allowed.
6. Collapse equivalent date/tenor duplicates. Conflicting duplicate values are
   quarantined as null; all source candidates remain in raw XML.
7. Sort observations by date before temporal checks. Flag absolute changes above
   the configured threshold (default 50 bp); numerical equality at the threshold
   is not a breach. A known missing value breaks the comparison chain.
8. Flag the first point reaching five unchanged available observations by default.
   Rounded official rates can legitimately repeat. No data is discarded for this
   reason. Repeated-value checks run inside one imported batch, not across years.
9. Weekend observations are flagged, not dropped. Missing *entire* publication
   dates require an explicit calendar; weekdays alone are not a verified market
   calendar. Use `--calendar path/to/calendar.json` with a JSON list of ISO dates.
   The supplied calendar is versioned with the processing configuration. No
   full-year calendar was supplied for the real demonstration.

Sample calendar format (illustrative, not a certified market calendar):

```json
["2025-01-02", "2025-01-03", "2025-01-06"]
```

## Reproducibility and revisions

Raw bytes are content-addressed by SHA-256 and never intentionally overwritten.
Dataset identity covers bytes, source identity/URL, requested year, parser version
and quality settings (including an explicit calendar if supplied). Re-importing
the same identity inserts no new observations or findings and logs a replay.
Changed source bytes or changed processing settings create a separate version.
Changing only the URL also creates a version; use canonical source URLs when
replaying offline files. An export always names one dataset ID.

The stored timestamp is when the pipeline receives/imports bytes, not their
historical first publication time. The source feed's update timestamp is retained
in the XML. This archive does not establish point-in-time historical vintages.

The database transaction contains source/series creation, dataset metadata,
observations, findings and a successful run record. A failed transaction rolls
back those changes; the pipeline then attempts a separate failed-run record.
Raw archive and manifest creation precede parsing, so rejected input can be
investigated. Filesystem failures before DB processing and HTTP fetch failures
return errors but may not have a DB run record. The raw archive/DB are not one
atomic cross-system transaction.

The initial ingestion command assumes one writer. Unique keys prevent duplicate
data, but parallel conflicting imports may fail and need retry. The later daily scheduler is documented in the closure report;
distributed ingestion locking is not claimed.

## Validation and edge cases

Tests cover conversion and negative rates, null attributes and absent fields,
invalid/non-finite/extreme values, exact and conflicting duplicates, schema errors,
unsafe XML, date/year checks, explicit missing-date calendars, ordered temporal
checks, stale streak resets, threshold equality, idempotency, preserved revisions,
failed parses, injected transaction failure/rollback, raw-file tampering,
dataset-specific exports, CLI failures and PostgreSQL DDL rendering.

SQLite tests verify the common pipeline but cannot establish PostgreSQL driver
and server behaviour. A dedicated opt-in PostgreSQL test and CI service are
provided. They must execute before PostgreSQL integration is called verified.

## M1 closure status

PostgreSQL integration, populated migrations, measured query plans, independent
QuantLib calendar audit, 2010–2025 backfill/FRED comparison, temporal checks,
HTTP failure auditing and daily publication freshness are verified. The daily
Windows task runs at 13:00 IST Monday–Sunday when the logged-in laptop is available.
Controlled INSERT/UPDATE/DELETE and correlated subquery exercises now run on a
temporary synthetic table, with rollback and archived-observation digest checks.
See [the current requirement checklist](m1_m2_closure_2026-11-15.md).

The calendar is an explicitly reviewed research calendar, not formal Treasury
certification. Raw observations remain immutable; examples of SQL mutation do
not change the historical source archive.

## How this connects to the next module

The curve engine will select one data version and one observation date, load
usable tenor/rate pairs and inspect associated findings. It must identify these
as par yields and use a documented par-to-discount calibration method. It must
not directly discount bond cash flows using the stored par rates.
