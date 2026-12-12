# Daily Treasury data — cloud operation

Schedule: **23:37 UTC daily (05:07 IST); 05:37 UTC (11:07 IST) is the recovery slot**. Both are after the 18:00 New York cutoff in EST and EDT. The recovery slot skips after a recent fresh success. GitHub-hosted runner; no laptop needed.

| Check | Latest run |
|---|---|
| Status | **fresh** |
| Checked at (UTC) | 2026-12-12T12:28:07.852131+00:00 |
| Expected latest publication | 2026-12-11 |
| Latest complete publication in this run | 2026-12-11 |
| Missing due dates | 0 |
| Code revision | `2b5a9d50d4f47751571c804f8ad152defb96159a` |

[Latest run details](latest_run.json). Workflow run: https://github.com/abhishekstats2001/fixed-income-platform/actions/runs/48974132261.

Last successful snapshot: [snapshots/e75e2c6371f2f61405e57472b708ad170803d0ea82d88ce0288f724c6f2239c1/observations.csv](snapshots/e75e2c6371f2f61405e57472b708ad170803d0ea82d88ce0288f724c6f2239c1/observations.csv)

Last-success publication date: 2026-12-11.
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
