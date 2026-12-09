# Automatic Treasury retraining and research forecasts

Daily public-data ingestion now feeds a separate `Automatic Treasury research`
workflow. The ingestion schedule has a primary run at 23:37 UTC (05:07 IST) and a recovery slot at 05:37 UTC (11:07 IST). Both are after the U.S. 18:00 New York cutoff; the recovery slot skips after a recent fresh success. GitHub may still delay or drop scheduled events.
The new workflow starts after successful ingestion, reads the durable annual
snapshot, and skips retraining when the verified input, code and protocol match
the last successful research run. A code or annual-vintage revision can therefore
cause a new run even if the last observation date did not change.

## What updates

The existing M6 statistical catalogue and nine M7 ML specifications are compared
for next-observed-publication 10Y change (bp), direction probability and squared
change (bp squared). The latter is a noisy conditional second-moment proxy, not
observed latent variance. This adds orchestration, not a new financial model.

For each changed snapshot the run:

1. Requires the latest ingestion attempt to be fresh and currently due. Verifies
   observations, findings, metadata and raw-response checksums and public Treasury
   origin. Synthetic inputs are rejected.
2. Combines the frozen 2011-2025 inputs with one selected annual operations
   vintage. An entire overlapping year is replaced explicitly; annual vintages
   are never appended on top of each other. Missing dates/tenors/invalid rates
   block training; no forward fill or gap compression.
3. Reuses `bp-8dp-v2` causal features and fixed seed/model specifications. Three
   63-observation validation blocks precede a 63-observation holdout. Each fold
   reserves 126 mature prior observations for optional probability calibration;
   training requires at least 1,000 earlier targets.
4. Reuses the existing promotion rule: at least 1% pooled gain, wins in at least
   two of three validation folds, at most 10% worst-fold deterioration; near ties
   prefer simplicity. No eligible challenger means the declared baseline.
5. Checks separate scoring arithmetic for ML candidates and every selected
   statistical model. Holdout loss may not deteriorate over its baseline by more
   than the predeclared 10% absolute-baseline-loss scale. Holdout outcomes cannot
   select another winner. Failed checks retain the last successful research
   version; no silent alternate-model substitution.
6. Refits each selected identity on all currently mature data (with a disjoint
   trailing calibration block for sigmoid variants), verifies its final forecast,
   and emits a next-observed-publication forecast. No unknown target is fitted or
   scored. The final ARIMA reference uses an unobserved sentinel only after
   constructing its prior forecast; it never enters training or published data.
7. Saves input observations, request, evaluation predictions, final forecasts,
   numeric fitted parameters, versions, selected model identities, failures and
   hashes under `operations-data/research/runs/<run-id>/`. No executable pickle.

Reports are not a general serialized model-serving API. They provide frozen
forecasts and numeric fit evidence reproducible from saved data/code/environment.
The source branch's historical studies and notebooks remain unchanged.

## Dashboard: exact location

Open **Workspace -> Walk-forward research -> Latest automatic Treasury research**.
Click **Refresh automatic research from GitHub** to fetch operations-data and
verify all registered artifact bytes. The page shows the successful input date,
latest attempt, model identities, forecast origin/units, checks and failures. The
historical Phase 5 comparison remains below it.

Refresh requires the application server's Git origin to be this private project
and its Git credentials to have read access. API routes require configured bearer
authentication. A running Codespace needs the new source revision and a service
restart before it can show the new controls. It is not an always-on hosted site.
Container deployments without a Git checkout/credentials retain historical pages
and report automatic refresh unavailable; they do not receive credentials in the
image. A failed refresh retains the last verified runtime cache and is labelled.

The dashboard refresh button downloads results; it does not trigger training.
Cloud training runs with the laptop closed and does not require the dashboard.
Until Refresh is clicked, an already open dashboard can show its older cache.

## Automation and persistence

`automatic-research.yml` uses `workflow_run` for successful `Daily Treasury
ingestion` runs on main, explicit manual dispatch, and scoped main-branch pushes to
the research workflow/orchestrator. The push trigger lets recovered fresh data be
researched after a failed ingestion run is rerun; GitHub does not emit a new
`workflow_run` event for that rerun. Both workflows share the
`treasury-daily-ingestion` concurrency group, so they cannot write the data branch
at the same time. GitHub concurrency can coalesce queued work: the surviving run
uses the latest verified snapshot. This is not a guaranteed execution per event.

The research publisher stages only `research/`, refuses unrelated staged changes,
commits normally and never force-pushes. The existing ingestion publisher retains
its own path allowlist. Failure receipts and last-success pointers are distinct.
A successful research result can be older than the newest ingestion if a later
training run fails or requires review. Always inspect dates and latest status.

GitHub: **Actions -> Automatic Treasury research** for logs, and **Code -> branch
selector -> operations-data -> research** for permanent reports. Run artifacts
are retained for 30 days; the data branch is the durable result store.

## Scope and limits

No Treasury-only automatic training is attempted for synthetic borrower credit,
PCA/clusters/anomaly research, option volatility calibration or Q short-rate
calibration. Treasury 10Y yields are not direct short-rate observations. Existing
pricing/risk calculators remain explicit calculations. Repeated rolling holdouts
are retrospective and annual revisions are not point-in-time data; automated
promotion is research status, not an approval to trade/lend or evidence of alpha.

The previous read-only audit's optional PDF-tool vulnerabilities and release-label
findings are not repaired by this task. It introduces no new application dependency.

## Verification

`pytest tests/test_automatic_research.py` checks the final adapters, causal feature
alignment, temporal folds, last-good retention, duplicate skip, invalid/synthetic
inputs, API authentication, cloud checksum rejection and cached fallback. A fresh
real public-snapshot run and the exact published commit's existing CI provide the
integration evidence recorded in the delivery report.
