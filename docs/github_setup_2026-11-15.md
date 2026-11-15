# GitHub setup — 15 November 2026

Later same-day update: the user requested the remaining project deliverables
on GitHub. Historical data and evidence are now versioned, and earlier ZIPs are
release assets. See [the archive inventory](project_archive_2026-11-15.md).
The source-only delivery descriptions below record the initial setup snapshot.

Private repository: https://github.com/abhishekstats2001/fixed-income-platform

Default branch: `main`. This project has its own Git repository inside
`C:\Users\Akumar\source\git-practice\fixed-income-platform`. Its parent workspace
is not the source of this remote. Local commits use the account's GitHub noreply
address.

## Verified hosted test run

[Initial successful GitHub Actions run](https://github.com/abhishekstats2001/fixed-income-platform/actions/runs/43707109639)
tested commit `d9f71aad9b7350404b6de5383211052c1268a52a`: **111 passed in 1.63 seconds**,
with no skipped tests. The Ubuntu runner used Python 3.12 and a PostgreSQL 17
service container. This includes actual PostgreSQL ingestion, replay and SQL
query checks, rather than an SQLite-only run.

## Workflow and subsequent execution

Each push and pull request triggers `.github/workflows/ci.yml` with two jobs:

1. `test`: installs the locked dependencies, starts PostgreSQL 17 through GitHub
   service containers and runs the complete suite.
2. `compose-smoke`: starts the actual supplied `compose.yaml` with a disposable
   CI password, waits for database health, runs the PostgreSQL integration test
   (ingestion, replay and all shipped SQL queries), and removes its temporary
   container and volume afterwards.

[Latest workflow runs](https://github.com/abhishekstats2001/fixed-income-platform/actions)
show the execution result for each commit. The separate delivery receipt records
the final run ID and both job outcomes. Native Docker/WSL installation on the
laptop is not required to run these hosted jobs and has not been performed.

Workflow permissions are read-only for repository contents. The test-database
passwords in CI are disposable test configuration, not credentials for the local
database or any shared service. Local runtime files, passwords, environment
files, databases and generated artifacts are excluded from version control.
The public source XML is marked `-text` in `.gitattributes` to preserve its byte
hash across platforms.

The Git checkout contains source, tests, docs and one public Treasury sample.
The full 2010–2025 database and generated validation evidence remain in the
OneDrive milestone release. References to those generated artifacts in older
reports refer to that full release, not files committed to this repository.

## Daily ingestion is a separate task

Windows Task Scheduler runs public-data ingestion every day at **13:00 IST**,
subject to user login, machine availability and network access. GitHub Actions
checks code on pushes/pull requests; it does not replace or run that local
daily ingestion task.

For future development, edit the working project directory above, commit the
intended files, and push `main`. Edits in older OneDrive milestone folders do not
automatically update this repository. Keep those earlier releases as snapshots.
