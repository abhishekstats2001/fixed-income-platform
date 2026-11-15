# Complete project deliverables archive — 15 November 2026

The user requested the remaining locally saved Fixed Income Platform material
in the private GitHub repository. The archive includes project deliverables and
public-data snapshots; it excludes credentials, installed dependencies, native
database runtime directories, Git internals and temporary test/cache files.

## Repository contents

| Location | Contents |
|---|---|
| `data/history/` | Full versioned SQLite history, annual raw Treasury feeds, fetch/ingestion receipts, cached year selections and backfill reports |
| `data/reference/` | FRED reference CSV and provenance receipt |
| `data/operations/` | Current-year daily-ingestion SQLite snapshot, raw input, monitoring results and receipts |
| `data/demo.db`, `data/raw/`, `data/manifests/` where present | Earlier project demonstration data and lineage |
| `data/postgres_snapshots/` | Logical SQL dumps of `fi_validation` and `fi_migration_verification`, without ownership/privilege commands or role passwords |
| `artifacts/` | All locally generated project evidence: PNG/PDF charts, CSV outputs, JSON audits, JUnit results, earlier demo databases, calendar/auction benchmarks, PostgreSQL query plans and GitHub results |
| `docs/deliveries/` | Original phase-one plan, schedule-change receipts and first GitHub delivery notes |
| `docs/archive_manifest_2026-11-15.json` | Byte counts and SHA-256 values for archived data, evidence and copied delivery documents |

The history database preserves revisions; its total stored rows are not the same
as the selected 40,020-observation research vintage. Use the existing history
selection receipts to reproduce a particular result. Old failed/intermediate
runs are retained as audit history, not asserted to be current failures.

SQLite snapshots passed `PRAGMA quick_check` before upload. PostgreSQL exports
are ordinary portable SQL data/schema dumps. Restore a dump into an empty,
disposable PostgreSQL database, using a PostgreSQL 17-compatible client/server;
they do not include the original machine's login credentials or server binaries.

Raw/evidence files have Git text conversion disabled so recorded hashes survive
cloning on another operating system. These are snapshots as of this upload;
later scheduled ingestion can change local files but does not automatically
commit or push them.

## Earlier releases and source snapshots

[Download the archived release assets](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/project-archive-2026-11-15):

- `Fixed_Income_Platform_M1_2026-11-13.zip`
- `Fixed_Income_Platform_M1_2026-11-15.zip`
- `Fixed_Income_Platform_M2_2026-11-15.zip`
- `Fixed_Income_Platform_M1_M2_Validated_2026-11-15.zip`
- `Fixed_Income_Platform_GitHub_2026-11-15.zip`
- `Fixed_Income_Platform_GitHub_Setup_2026-11-15.zip`
- `release_assets_manifest.json`

Each existing OneDrive milestone directory was compared byte-for-byte with its
matching ZIP; all files matched. The GitHub setup directory was additionally
archived as a whole, including its original source ZIP and evidence. Keeping
those archives in Releases preserves historical deliveries without checking in
multiple duplicated copies of the current source/data tree.

The phase-one plan is retained as historical project context; its original
timeline was withdrawn. The current daily task is 13:00 IST, as recorded in the
latest schedule receipt. Earlier schedule receipts are retained for history.

## What remains local

`.runtime/`, `.venv/`, `.git/`, temporary tests/caches and actual environment
credentials remain local. PostgreSQL data is provided through the logical
exports above, not through its password-bearing native cluster directory.
Dependencies are reproducible from `requirements-lock.txt`. Other Hudson,
Databricks, employer/client work and unrelated projects are outside this archive.

The repository and its release are private. Prior source-only documentation
describes earlier snapshots; this inventory describes the expanded archive.
