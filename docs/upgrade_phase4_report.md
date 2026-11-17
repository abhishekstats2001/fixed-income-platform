# Phase 4: persistent model studies and interactive application

This extends Phase 3 revision `9c6c889ba7e550eebfee2e900f845bf375b11371`.
The three model-development phases now have application workspaces, typed HTTP
requests, persistent run metadata and integrity-checked evidence downloads.
Existing M1–M10 pricing, data, monitoring, exceptions and credit routes are retained.

## Where to use it

Open the existing private Codespace using the README workspace button, then port
8501. The dashboard sidebar contains **Short-rate models**, **Derivatives lab**
and **Model portfolio risk**. Each opens a saved phase baseline immediately.
Change controls, select **Run and save study**, and use **Result to display** to
reopen that run in a later session. Each successful run has a UUID, creation time,
status, graphs, complete report and registered artifact downloads.

The archive baseline and a newly computed run are explicitly labelled. Old phase
reports retain historical future-work notes; this document records the new
application integration. The baseline numerical receipt describes its own inputs,
not a new independent validation of every user-selected parameter combination.

## Implemented modules

| Module | Responsibility |
|---|---|
| `application/model_contracts.py` | Strict discriminated requests; typed run, list, baseline and artifact responses; finite values, bounds and replay-budget validation |
| `application/model_service.py` | Registered study/config resolution; actual Phase 1/2/3 engines; synchronous run lifecycle, shared-store execution lock, quotas, hashing, reopening, baseline evidence and downloads |
| `model_storage.py` | Schema-v3 `model_runs` table: store/run IDs, timestamps, configuration/hash, model version, calibration summary, status and artifact hashes |
| `migrations.py` | Additive version 2 → 3 migration; no silent adoption of colliding unversioned tables; transactional rollback and upgrade serialization |
| `application/api.py` | Authenticated model endpoints, typed schemas and HTTP error contracts; disposal on application shutdown |
| `application/service.py` | Per-instance, thread-safe model-service ownership and database cleanup |
| `application/client.py` | Matching local-service and authenticated HTTP routes |
| `application/model_dashboard.py` | Three workspaces with controls, charts, history selection, provenance and downloads |
| `application/dashboard.py` | Sidebar and overview integration; local database cleanup after rendering |
| `scripts/verify_model_application.py` | 28 actual HTTP/model/persistence/restart/artifact acceptance checks with saved request/result evidence |
| `scripts/verify_http_application.py` | Actual network/container smoke extended to new models, persisted calibration, downloads and rejection/authentication checks |

No second database framework, distributed queue, generic plugin registry or new
dependency was introduced. SQLAlchemy, FastAPI, Streamlit and the existing engines
remain the implementation stack.

## Workspaces and parameter meaning

**Short-rate models:** compare Vasicek, CIR and Hull–White curves, sample paths,
discount estimates, calibration residuals and separate synthetic P estimation.
Controls include initial rate, horizon, path count, time grid and an initial-curve
shift. Advanced JSON exposes bounded model parameters. Hull–White's initial state
comes from its curve; it does not silently use the other models' initial rate.

**Derivatives lab:** Black–Scholes Greeks/IV, CRR convergence, MC uncertainty,
rate-option benchmarks and a synthetic volatility surface. Equity controls apply
to the equity example. The rate-option and surface examples deliberately retain
their fixed Phase 2 configuration; their graph is not represented as an equity
spot/volatility recalibration. The path-count control affects rate-option MC.

**Model portfolio risk:** the Phase 3 six-position synthetic book, discount and
projection curves, Black volatility, full-repricing VaR/ES, stress approximations,
lagged replay, model-state sensitivities, calibration and monitoring findings.
CIR option MC remains separate sensitivity evidence, not portfolio option VaR.

## HTTP contract

| Method and route | Result |
|---|---|
| GET `/v1/model-studies` | Registered kinds, typed parameter schemas, defaults and limits |
| GET `/v1/model-studies/{kind}` | Archived baseline and clearly scoped numerical-reference receipt |
| GET `/v1/model-studies/{kind}/artifacts/{name}` | Registered, hash-checked baseline evidence |
| POST `/v1/model-runs` | Synchronous bounded computation and persisted typed run result |
| GET `/v1/model-runs?limit=20` | Latest runs for this artifact store; maximum 100 |
| GET `/v1/model-runs/{run_id}` | Persisted status and verified report |
| GET `/v1/model-runs/{run_id}/artifacts/{name}` | Registered UTF-8 JSON/CSV artifact and SHA256 |

New routes require an explicitly configured API token. Without one they return
503; with a configured token, missing/incorrect bearer credentials return 401.
Legacy endpoints retain their prior behavior. Local in-process Python use remains
local service access, not an authenticated HTTP deployment. Neither API tokens
nor database passwords are included in run reports or logs.

Malformed requests return 422, unknown runs/artifacts 404, concurrent execution or
integrity failures 409, and retention/storage quota failures 429. The existing
1-MB body limit returns 413. A calculation that started but failed has a durable
`failed` run and sanitized error code; it never receives a successful report.

## Persistence, transactions and recovery

`model_runs` is additive schema version 3. SQL stores configuration/version,
config SHA256, UTC timestamps, status, calibration parameters/objective/residuals
and artifact hashes. Numeric arrays and full reports stay under the private
runtime `model_runs/<uuid>/output/` folder. The configuration copy is retained
alongside it. Containers use the supplied persistent `/state` volume and the
existing PostgreSQL service; local use defaults to a separate runtime SQLite DB.

A stable artifact-store UUID scopes rows when multiple installations share a
database. Shared-state workers serialize computation with a file lock. A new
submission holding that lock marks abandoned `running` rows for its own store
`interrupted`; it does not resume calculations or change another store's rows.
Completed metadata is committed only after output hashes and input/report
consistency checks pass. Failed metadata finalization cannot leave an accepted
report. Partial files are retained as private diagnostic evidence, not downloads.

Back up the SQL metadata, `model-store.json` and entire artifact directory together.
SHA256 detects ordinary modification against the recorded digest; it cannot stop
an administrator rewriting both the artifact and database. There is no automatic
deletion or runtime-upload job. Runtime configurations/results remain private;
committed/released evidence is explicitly synthetic verification material.

Resource guards: one computation per shared state, 500 retained runs, 500 MB total
artifact budget with 25 MB reserved per run, 25 MB/run, 5 MB/file. Request limits
include 4,000 short-rate paths × 256 steps; 2,000 rate-option MC paths; 512 risk
draws; 2–12 replay forecasts. Some fixed baseline comparisons have their own
pre-existing budgets. These are admission guards, not a measured latency SLA.

## Verification and observed fixes

The local API acceptance receipt records **28 passed checks** and three actual
completed studies. It includes request/config hashes, calibration evidence,
reopening after service restart and artifact-download checks. See
[verification.json](../artifacts/upgrade_phase4_2026-11-17/verification.json).

The final local suite passed **760 tests**, including **35 new cases**, with zero
failures/errors/skips and real PostgreSQL integration. Combined coverage is
**86.4883%** (statements 90.6408%, branches 75.6800%). **660 archived files** from
the Phase 3 baseline remain byte-for-byte unchanged. The executed notebook has
**8 code cells, 5 plots and zero errors**. The three new workspaces each rendered
two verified charts in the browser. These results are recorded in
`local_acceptance.json`; exact published-commit CI
receipts are delivered with the release. Tests exercise SQLite and a disposable
PostgreSQL schema, rollback after DDL failure, preservation of pre-upgrade rows,
metadata transaction failure, store isolation, input limits, authentication,
tampering, interruption, quotas and real Streamlit submit/reopen behavior.

Initial verification exposed a shared method-cache lifecycle issue: reopening a
second Platform could evict the first cached service and leave its original SQL
pool alive. Per-instance locking/ownership, API shutdown disposal and dashboard
cleanup fix it. A regression check verifies that Windows can rename both closed
database files. The initial failed acceptance attempt was retained during
development; it is not presented as a successful run.

The existing HTTPX/Starlette deprecation warning remains. One initial legacy
monitoring test hit a Windows workspace-temporary-folder permission error; it
passed using the normal temporary-directory configuration without modifying its
financial or monitoring logic.

Visual inspection also exposed a confidence-level chart issue: continuous colour
grouping put both VaR observations into a single trace. Confidence is now a
categorical 95%/99% grouping with a regression check on the actual bar values.
The screenshot verifier waits for each workspace's own chart titles rather than
capturing a transient previous-page plot. A stopped local PostgreSQL runtime was
restored before final integration verification; the local runner now checks its
connection with a five-second timeout instead of repeating long connection waits.

## Limits and remaining upgrade scope

This is a bounded, single-owner/shared-volume research application. No HA,
enterprise SSO, multi-tenant isolation, distributed job recovery, rate-limit
infrastructure, load certification or independent human model signoff is claimed.
If a client times out, reopen run history before resubmitting; computation may have
continued server-side. The running row becomes interrupted on a later admitted
submission after a process crash, rather than through a background recovery job.

Real option quotes and market calibration, statistical certification of sparse
replay, unsupported instrument/model combinations and original model assumptions
remain limitations. Application integration does not resolve them. Phase 5 is
chronological walk-forward forecasting/ML evaluation; Phase 6 is final consolidated
upgrade acceptance and evidence mapping. Daily 13:00 IST Treasury automation is
unchanged.

## Reproduction

```text
python scripts/run_local_checks.py --output .tmp/phase4-tests/test-results.xml --coverage
python scripts/verify_model_application.py --output .tmp/phase4-model-application
python scripts/start_platform.py --ensure
python scripts/verify_dashboard_browser.py --models --output .tmp/phase4-browser
```

Use fresh evidence directories. Real container checks are defined in `ci.yml` and
use the supplied Compose/devcontainer configuration. They verify the application
runtime, not a user's personal browser authentication or Codespace availability.
