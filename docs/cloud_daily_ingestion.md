# Daily Treasury ingestion on GitHub

The `Daily Treasury ingestion` workflow starts at **23:37 UTC daily (05:07
IST)** and retries hourly at **00:37–03:37 UTC (06:07–09:07 IST)**. All slots
are after the U.S. 18:00 New York operational cutoff in standard and daylight
time. Recovery checks skip only after a fresh successful snapshot was checked
after 18:00 New York time on the current New York date; a pre-cutoff snapshot
cannot suppress that day's fetch. Skipped ingestion events also skip model
research, so retries do not repeatedly reinstall/retrain models. The workflow
runs on a GitHub-hosted Ubuntu runner; no laptop login, running browser, local
PostgreSQL or employer system connection is needed. A manual **Run workflow**
button is also available on the workflow's Actions page.

## Data and failure handling

Project code stays on `main`. The separate `operations-data` branch holds:

- `README.md`: latest run status, publication dates and last-success CSV link.
- `latest_run.json`: the most recent attempt, including failures/review findings.
- `latest_success.json`: pointer and checksums for the last successful snapshot.
- `archive/raw/`: immutable original public source responses by SHA-256.
- `archive/manifests/`, `fetch_attempts/`, `monitoring/`: lineage and audit history.
- `snapshots/<dataset-id>/`: validated observations CSV, quality-findings CSV and
  source/parser/rules metadata. Repeated identical data reuses the snapshot.

Every run reconstructs a small local SQLite database for the expected publication
year. A growing binary database is not repeatedly committed to Git. Durable raw
data/CSV/metadata survive runners and artifact expiry. The current 2010–2025
research database and notebooks on `main` remain historical research snapshots;
this workflow does not silently overwrite or rerun them.

On success, a complete immutable snapshot is written before updating the
last-success pointer. On failed download, invalid/incomplete data or export
failure, the prior successful snapshot stays selected. Failure receipts are still
committed when the runner and GitHub API remain available; the Actions run is red.
The status page explicitly distinguishes last-success data from the latest attempt.

The downloadable `treasury-run-<run-id>-<attempt>` artifact contains the working
SQLite DB, exports, run report and newly generated archive files. Retention is
seven days. This is also a recovery copy if the state push fails. A stopped or
unavailable runner cannot guarantee receipt publication; Actions logs show the
workflow failure. The data branch is durable independently of artifact retention.

Workflow concurrency prevents overlapping scheduled/manual writes. The publisher
checks the branch name and stages only known data paths; it never force-pushes.
Only the ingestion job receives repository `contents: write`, using GitHub's
temporary `GITHUB_TOKEN`. No personal access token or database password is needed.
The workflow is restricted to `main` and does not run on pull requests.

## What fresh means

The existing calendar and freshness rules still apply. The job looks for all ten
valid tenors on expected publication dates through the last due date, based on
the project's 18:00 New York internal cutoff. That is not a Treasury publication
guarantee. Repeated yields or weekends do not by themselves mean late publication.
Numerical/stale/jump findings remain separately visible in the exported findings.
Calendar coverage is reviewed through 2027; extending beyond it requires review.

## Running and recovery

Open the repository → **Actions → Daily Treasury ingestion → Run workflow** to
request an extra run. Open the `operations-data` branch to read the latest status
and CSV without running anything on a laptop. Cloud publication does not
automatically copy the updated data into a local OneDrive folder or local notebook.

For local reproduction with new output directories:

```powershell
python scripts/cloud_ingestion.py --state-dir .tmp/cloud-state --output-dir .tmp/cloud-run
```

To recover a database from a retained snapshot, use its `dataset.json` to find
the archived XML, original source URL, expected year, parser version and rules.
Check out the recorded code revision and install its dependency lock, then ingest
that raw XML into a new database with the recorded rules and expected year.
Verify the resulting dataset ID against the snapshot metadata. The unit tests
exercise this recovery and exact ID/observation preservation.

The first hosted run and durable-state checks passed on 15 November 2026:
[run 43738102389](https://github.com/abhishekstats2001/fixed-income-platform/actions/runs/43738102389)
reported 2,180 observations, latest/expected publication 2026-11-13, status fresh.
CSV and raw-source checksums were verified directly from the data branch.
The [second hosted run](https://github.com/abhishekstats2001/fixed-income-platform/actions/runs/43738355520)
also passed and reused the same snapshot/checksums while retaining both monitor
receipts. The first run's downloadable SQLite database passed `integrity_check`,
contained 2,180 observations and included the verified raw source in its recovery
package. Evidence is in `artifacts/cloud_automation/`.
The old Windows task was then **disabled, not deleted**. Its definition remains
in Windows; action/schedule details and the re-enable command are recorded in
`artifacts/cloud_automation/windows_task_cutover.json`. No credentials or principal
SID were exported. Old schedule receipts and dated OneDrive folders are historical.

The full local regression suite passes 191 tests with zero skipped, including six
cloud tests for persistence, repeated data, recovery, last-good preservation and
corruption rejection. The first hosted run is a manually dispatched execution;
the cron schedule is active, but its next scheduled tick has not yet been observed.

## Scheduling and usage limits

GitHub scheduled runs can be delayed or dropped and are not an exact-time execution SLA.
This repository's Actions connection can read/write GitHub files but cannot provision
an independent scheduler or dispatch workflows manually. To avoid relying on the
GitHub cron service, configure an external scheduler to POST
`{"event_type":"treasury-ingestion"}` to:

```text
https://api.github.com/repos/abhishekstats2001/fixed-income-platform/dispatches
```

Use a fine-grained token restricted to this repository with **Contents: write**, store
it as a secret in the scheduler, and send `Accept: application/vnd.github+json`,
`Authorization: Bearer <secret>` and `Content-Type: application/json` headers.
The workflow accepts this `repository_dispatch` event and the successful ingestion
automatically starts research. Do not put the token in this repository. Until an
external scheduler is configured, the GitHub cron plus recovery slot remains
best-effort, not guaranteed.

Private-repository compute, artifacts and cache usage count against the account's
plan. This setup uses standard runners and short artifact retention; it does not
change billing settings or enable a paid runner. Durable Git history also grows
with new public-data vintages and should be reviewed as the dataset expands.

- [GitHub scheduled workflow behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- [Workflow token permissions](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token)
- [Actions usage and billing](https://docs.github.com/en/actions/concepts/billing-and-usage)
