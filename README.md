# Daily Treasury data — cloud operation

Schedule: **23:37 UTC daily (05:07 IST); 05:37 UTC (11:07 IST) is the recovery slot**. Both are after the 18:00 New York cutoff in EST and EDT. The recovery slot skips after a recent fresh success. GitHub-hosted runner; no laptop needed.

| Check | Latest run |
|---|---|
| Status | **fresh** |
| Checked at (UTC) | 2026-12-30T13:09:03.169675+00:00 |
| Expected latest publication | 2026-12-29 |
| Latest complete publication in this run | 2026-12-29 |
| Missing due dates | 0 |
| Code revision | `aede18b5f5100129db30c43f498bb27752e74305` |

[Latest run details](latest_run.json). Workflow run: https://github.com/abhishekstats2001/fixed-income-platform/actions/runs/52756447932.

Last successful snapshot: [snapshots/02717299022b5311cb69705fb4f5721862914fe0a3b9cc34ff7db502fe49a94b/observations.csv](snapshots/02717299022b5311cb69705fb4f5721862914fe0a3b9cc34ff7db502fe49a94b/observations.csv)

Last-success publication date: 2026-12-29.
If the latest run failed or needs review, this link deliberately remains on the
last successful snapshot; it is not evidence that the failed run was fresh.

`archive/` preserves public raw responses, import manifests and attempt/monitor
receipts. `snapshots/` preserves validated annual CSV versions and source metadata.
The runner's SQLite database is downloadable in its seven-day run artifact and
can be rebuilt from archived raw XML and the recorded source/rules/code revision.
It is not a permanent hosted database service. No passwords or employer data
belong here. Project code, historical research and notebooks remain on `main`.

Current snapshot covers the expected publication year's ten selected maturities.
The 2010–2025 research database remains separately on `main`. Weekend/holiday
runs need not receive a new observation. Scheduled starts may be delayed by GitHub.
