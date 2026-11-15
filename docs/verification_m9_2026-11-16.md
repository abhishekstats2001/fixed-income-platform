# M9 verification - 16 November 2026 IST

Release 0.11.0 completes the original market-data exception module within the
documented research scope. Requirements and operating instructions are in
[M9 methodology](m9_exception_monitoring.md). Earlier M1-M8 evidence is preserved.

## Executed local evidence

| Check | Result / evidence |
|---|---|
| Cumulative tests | **433 passed, zero skipped**, 32.69 seconds; `artifacts/m9_exceptions/test-results.xml` |
| New M9 tests | **44** (earlier M8 total 389); `tests/test_exceptions.py` |
| Actual PostgreSQL | Transactional event-insert rollback, replay preserving review status and stale-version rejection passed on local PostgreSQL; included in cumulative suite |
| Numerical and chronology | Hand-reference z/MAD/scale floor, exact thresholds, lag-only baseline, future perturbation, gap/conflict reset, duplicate equivalence, inverted linear curve, stale episode and invalid-rate quarantine passed |
| Ledger and CLI | Resolve/reopen lifecycle, replay identity/evidence, source-specific resolutions, required notes, illegal transitions, tamper detection, CLI export/review, HTML payload escaping and output protection passed |
| Original eight rule families | Ten labelled synthetic scenarios detected all expected date/instrument/category targets; `artifacts/m9_exceptions/study/synthetic_benchmarks.csv` |
| Historical replay | 40,020 input rows, 4,001 expected dates, 478 open candidate flags; report and public metrics saved |
| Durable SQLite readback | 527 cases, 532 events, verified event chains, replay inserts zero; six-event synthetic lifecycle |
| Notebook | Fresh kernel, **12 code cells, 8 embedded figures, zero errors**; notebook/HTML hashes and execution receipt saved |
| Local HTML desk | Headless Microsoft Edge passed count, pagination, source/status/category filters, search and six-event case-history checks; `artifacts/m9_exceptions/browser-verification.json` |
| Input preservation | Historical SQLite and audited CSV SHA-256 unchanged after benchmark and notebook |

The cumulative tests were run with `scripts/run_local_checks.py`, which supplies
the existing local PostgreSQL connection without writing credentials to evidence.
The benchmark command was `scripts/verify_exceptions.py --output artifacts/m9_exceptions`.
Notebook execution used `scripts/execute_walkthrough.py --notebook
08_M9_Exception_Monitoring_Walkthrough.ipynb --minimum-plots 8`.

Source CSV SHA-256:
`4951e634c484432433967972bb853294fcc437c6786e661ee1a58d83697db1c5`.
Historical SQLite SHA-256:
`30616b6a6090350eaa2ef4735579d4ad60447a14fb8c6588aa9d99f34921fa7a`.

## Hosted checks and delivery

The CI workflow includes the full test suite, actual PostgreSQL and a separate
Docker Compose integration job, M3-M9 executable benchmarks and fresh execution
of all eight notebooks. Exact revision/run/job/step verification accompanies the
final package as `github_run_verification.json`; this avoids embedding a future
run ID in the commit being tested.

Delivery is gated on successful CI for the pushed revision. The private release
is [m9-complete-2026-11-16](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/m9-complete-2026-11-16).
The full source/data/evidence snapshot, notebook, HTML desk and checksum manifest
are saved in the new `Fixed_Income_Platform_M9_Complete_2026-11-16` folder and ZIP
under the user's corporate OneDrive root. `DELIVERY_MANIFEST.json` and the ZIP
checksum record exact local content; release asset digests are verified against
local SHA-256. Local save verification does not prove OneDrive cloud sync.

## Interpretation and remaining platform scope

The 478 historical flags overlap across rules and remain open. The ten null values
on 2010-10-11 are an off-calendar source row, not a missing expected publication
date. No historical case is auto-confirmed or resolved. Synthetic outcomes are
explicitly labelled; no institutional event or actual reviewer signoff is claimed.

The ledger has application-level append-only events and tamper checks; actor
labels are not authenticated identities and a database administrator can rewrite
the entire hash chain. The HTML desk is a read-only snapshot; CLI/API changes need
a fresh export. Normalized historical data cannot reconstruct upstream duplicates.
Thresholds are research settings, not formally calibrated production policy.

M9 is an explicit batch/replay workflow. The existing daily 13:00 IST GitHub
ingestion and separate operations-data branch remain unchanged; no new live
notification or authenticated reviewer service is deployed. M10 credit and final
API/application integration remain. Earlier limitations, including M8 research
findings and lack of organizational independence/live approval, still apply.
