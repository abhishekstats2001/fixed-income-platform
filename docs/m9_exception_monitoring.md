# M9 market-data exceptions and investigation workflow

Release 0.11.0 completes original Module 9 within the research scope. It adds a
configurable detector, portable historical study, labelled synthetic controls,
transactional investigation ledger, read-only searchable HTML desk and an executed
Jupyter walkthrough. M1 ingestion quality rules and M8 model monitoring remain
separate and unchanged. M10 credit and final application/API integration remain.

## Requirement coverage

| Original requirement | Implementation and acceptance evidence |
|---|---|
| Day-over-day yield movements | Absolute change in decimal yields times 10,000; default strictly greater than 25 bp |
| Z-score breaches | Current change minus mean of prior changes, divided by floored sample standard deviation; absolute score greater than 4 |
| Abnormal yield changes | Robust score using prior median and 1.4826 times MAD; absolute score greater than 4.5 |
| Curve slope changes | Change in 10Y minus 2Y slope, strictly above 20 bp in magnitude; inversion alone is not an error |
| Missing observations | Absent expected date/tenor and null source values; explicit reference publication calendar |
| Stale market-data candidates | Ten consecutive expected observations with changes no larger than 0.000001 bp; one flag at the first threshold crossing per episode |
| Duplicate observations | Multiple records for the same date/tenor; equivalent records collapse only for calculations; conflicting values are quarantined |
| Maturity-wise inconsistencies | Interior yield more than 75 bp from the line between adjacent tenors; shape candidate, not a monotonicity or no-arbitrage rule |
| Configurable thresholds | Validated immutable `Policy` and JSON request; policy/version and source fingerprints in every run |
| Required exception fields | Tenor/instrument, previous/current observations, signed/absolute change, standardized change, threshold/units, category, UTC detection time and investigation status |
| Investigation history | Persistent SQLite/PostgreSQL ledger, state transitions, actor/note, resolution, optimistic version and event hash chain |
| Controlled synthetic datasets | Ten exported datasets and calendar/policy; known target detections checked by tests and benchmark |

Additional rules quarantine invalid/out-of-range values and flag dates outside
the supplied publication calendar. Values use decimal annual par yields. The
10 selected maturities are 3, 6, 12, 24, 36, 60, 84, 120, 240 and 360 months.

## Calculation and chronology

For tenor j, change is `(yield[t,j] - yield[t-1,j]) * 10000`, where the prior row
must be the immediately preceding expected publication date with a valid value.
The default rolling window contains at most 60 previous changes and requires at
least 40. The current change is appended only after its scores are computed:

```
z = (current_change - prior_mean) / max(prior_sample_std, 1 bp)
robust_z = (current_change - prior_median) / max(1.4826 * prior_MAD, 1 bp)
```

Missing, invalid or conflicting observations reset the affected tenor's temporal
history and stale streak. There is no imputation, forward fill or comparison
across an unknown expected observation. Missing slope components reset slope
comparisons. Holidays/weekends come from the explicit reference calendar, not
weekday guessing. An unexpected source date does not alter the expected-date
baselines. Earlier observations may warm up a later requested start date.

Exact thresholds do not breach; floating-point differences within 1e-9 of the
threshold are treated as equal. Rate bounds default to -5% through 30%; those
bounds and all rule thresholds are research configuration, not market standards.
Maturity residuals use month-distance linear interpolation between neighboring
tenors. Curve curvature, inversion, volatile markets and rounded repeated quotes
can all be genuine. This detector does not decide whether a market is correct.

`standardized_change` is null during warmup or when a rule is not a temporal
standardized test (for example duplicates, slope and cross-sectional shape).
Missing observations have null current values and null change; these are not
zero changes. Original source values, record identities and quality statuses are
retained inside current observation evidence, including quarantined duplicates.
Maturity residuals live in `details`; the main change fields describe the tenor's
daily yield move. For slope cases the observation/change fields are slope values.

## Historical study and interpretation

The checked CSV contains **40,020 rows** over 2010-2025, ten tenors and one
selected annual vintage. It has 40,010 valid values across **4,001 expected
publication dates**. SHA-256 verification precedes loading. Annual reference
calendar hashes, source hash, request hash and policy identity are recorded.

| Historical category | Flags |
|---|---:|
| Robust abnormal change | 247 |
| Conventional z-score | 160 |
| Absolute daily movement | 49 |
| Null/missing observation | 10 |
| Repeated-quote candidate | 10 |
| Slope change | 1 |
| Unexpected source date | 1 |
| Duplicate / maturity / invalid-value flags | 0 |
| **Total flags** | **478** |

Counts overlap: a single date/tenor can trigger several rules. All 478 historical
cases remain **open**. The ten null values occur on **2010-10-11**, a source date
outside the publication calendar, yielding one additional date-level flag. They
are not ten invented missing expected publication observations.

Normalized historical inputs cannot reconstruct duplicates already collapsed
upstream. A zero duplicate count therefore does not establish original-source
uniqueness; original M1 raw evidence remains available. Likewise, no maturity
flags at the default threshold is not proof of perfect curve quality.

Ten synthetic scenarios exercise all eight required families, including a whole
missing date and equivalent/conflicting duplicates. They yield 49 rule flags.
All ten expected date/instrument/category targets are detected. These controlled
checks are not real-world precision/recall estimates and do not represent actual
institutional events. The ledger contains **527 cases and 532 events**: 478
historical plus 49 synthetic cases, and five review events for one synthetic
case in addition to its initial detection event.

## Investigation ledger

The separate `exception_batches`, `exception_cases` and `exception_events` tables
work on SQLite and PostgreSQL through SQLAlchemy. They do not modify M1 tables.
Import and review operations use database transactions. A conditional update on
case ID and expected version prevents stale concurrent edits; failure to insert
the accompanying event rolls back the status update.

```
open --start_review--> in_review --resolve--> resolved
                           ^                   |
                           +------reopen-------+
```

Comments append events without changing status. Every review action requires
actor and investigation note; resolution requires a classification. Available
classifications are `confirmed_data_error`, `valid_market_move`, `false_positive`
and `confirmed_synthetic_injection`. Synthetic classification is forbidden for
public history; synthetic data cannot be labelled a confirmed real data error.

Batch identity includes detector/policy/source identities, date scope and source
type. Case identity includes the same scope plus date, instrument and category.
Rerunning the same batch verifies evidence and adds no cases, preserving reviews.
An overlapping date range, changed source vintage or changed policy is a separate
batch; cross-batch case reconciliation is not automatic. Changed evidence or case
sets under an existing identity are rejected. Original detection timestamps are
preserved on replay; recomputed detection timestamps alone do not create cases.

Evidence and event hashes are verified before export/review. Events include the
previous event hash and original evidence hash. The application appends events;
this is not database administrator-proof storage, a digital signature or a
regulatory audit system. Actor labels are user-supplied, not authenticated human
identities. No independent human investigation has been performed automatically.

The saved example resolves, reopens and resolves **only a synthetic injected
jump**. Six events demonstrate the full history. Public cases remain open for
actual investigation; closing them automatically would misrepresent the evidence.

## Run and inspect

From the project root, with the existing Python 3.12 environment:

```powershell
.\.venv\Scripts\python.exe -m fi_platform exceptions --request config/exceptions/study.json --output .tmp/my_m9_study
.\.venv\Scripts\python.exe scripts/verify_exceptions.py --output .tmp/my_m9_verification
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 08_M9_Exception_Monitoring_Walkthrough.ipynb --minimum-plots 8 --output-dir .tmp/my_m9_notebook
```

On Windows with Microsoft Edge installed, `scripts/verify_exception_desk.py`
checks the default saved desk in an isolated headless browser profile. It is an
optional local UI smoke check; the cross-platform CI uses the Python tests.

Choose new output directories; existing evidence is never silently overwritten.
Edit a copy of the JSON request for policy experiments, retaining correct relative
paths or using absolute source paths. The synthetic acceptance suite always uses
its separate default policy so experiments do not silently redefine controls.

Open `artifacts/m9_exceptions/study/desk/exception_desk.html` locally. Filter by
source, category or status; search date/tenor/case ID; page through 50 rows; click a
case to read its evidence and events. HTML uses embedded data, no external scripts
or telemetry, and renders text safely. It is a **read-only exported snapshot**,
so it will not save edits or refresh itself when the database changes. GitHub
shows HTML source; download the file or use the delivered local copy.

Use a working copy of the delivered ledger so benchmark evidence stays intact:

```powershell
Copy-Item artifacts/m9_exceptions/study/investigations.db .tmp/my_investigations.db
# Replace CASE_ID with an open case ID from the desk and use its current version.
.\.venv\Scripts\python.exe -m fi_platform exception-review --ledger .tmp/my_investigations.db --case-id CASE_ID --expected-version 0 --action start_review --actor researcher --note "Review started; checking original source"
.\.venv\Scripts\python.exe -m fi_platform exception-export --ledger .tmp/my_investigations.db --output .tmp/my_review_snapshot
```

Each successful action returns the new version. Reload that version before the
next command. Resolve only after investigating, with `--action resolve` and the
appropriate `--resolution`. `comment` and `reopen` also require actor/note. The
CLI targets portable SQLite files. Python API `initialize`, `import_run`, `review`
and `export_ledger` accept the project's SQLite or PostgreSQL engine; PostgreSQL
rollback, replay and stale-version behavior is exercised on an actual server.

## Files and verification

- `src/fi_platform/exceptions/`: detector, fixture generators, ledger, service, desk.
- `config/exceptions/study.json`: default historical input and policy.
- `artifacts/m9_exceptions/verification.json`: executable acceptance receipt.
- `artifacts/m9_exceptions/study/`: report, metrics, SQLite ledger, synthetic CSVs,
  fixture calendar/policy, expected target table and desk JSON/CSV/HTML exports.
- `tests/test_exceptions.py`: numerical, temporal, negative, ledger and CLI tests.
- `notebooks/08_M9_Exception_Monitoring_Walkthrough.ipynb`: 12 code cells, eight
  figures, editable controls, threshold comparison and in-memory synthetic review.
- `docs/verification_m9_2026-11-16.md`: verification and delivery record.

The M9 milestone itself was a batch/replay workflow on versioned inputs. The
subsequent 0.13.0 application added authenticated owner review and integrated
dashboard/API access; see [application contracts](application.md). It did not add
scheduled live exception alerts or email notifications. The separate 13:00 IST
Treasury ingestion configuration and `operations-data` branch remain unchanged.
M10 credit has also subsequently been implemented within its synthetic scope.

Implementation references: SQLAlchemy's [transaction handling](https://docs.sqlalchemy.org/en/20/core/connections.html)
and [conditional updates / row counts](https://docs.sqlalchemy.org/en/20/tutorial/data_update.html).
