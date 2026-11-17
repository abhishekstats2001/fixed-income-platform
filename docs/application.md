# Running the complete research application

Release 0.13.0 joins M1–M10 through a FastAPI service, a Streamlit workstation and
shared provenance-aware Python services. It is a research application; no live
trading, regulatory or lending approval is claimed.

## Local installation and launch

Use Python 3.12 from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements-app-lock.txt
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps -e .
.\.venv\Scripts\python.exe scripts/start_platform.py
```

Open **http://127.0.0.1:8501**. The API is at **http://127.0.0.1:8000** and its
OpenAPI description at `/openapi.json`. The launcher starts hidden local processes,
waits for both health endpoints, and refuses to replace occupied ports. It disables
Streamlit's first-run email prompt and usage telemetry.

Use `python scripts/start_platform.py --ensure` for safe repeated startup. A lock
serializes startup/stop calls; healthy owned services are reused, partial startup
is recovered, and PID creation time/workspace/module are checked before stopping
anything. POSIX processes are detached from the lifecycle shell. Codespaces waits
for this startup and repeats the health check when the editor attaches.

The launcher generates separate API and owner-review credentials in the ignored
`.runtime/application/local_credentials.json`. Do not commit, email or publish
that file. The dashboard passes the API credential server-side; the review form
requires the owner-review credential. No credential is embedded in exported reports.
Process identifiers and logs are in `.runtime/application/`. This is single-owner
local authentication, not enterprise SSO or a multi-user authorization system.
Use `python scripts/start_platform.py --stop` to stop only the recorded project
processes. PID identity, command and working directory are checked before stopping.

For a read-only/local Python demonstration without the API process:

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard.py --server.address=127.0.0.1 --server.headless=true --browser.gatherUsageStats=false
```

Without `FI_API_URL`, the dashboard uses the same in-process service. Review writes
are disabled unless `FI_REVIEW_TOKEN` is configured. In HTTP mode `FI_API_URL`
identifies the API, and `FI_API_TOKEN` authenticates requests. Never expose an
unauthenticated API beyond the local host.

## Container deployment for a private demonstration

Docker is not installed on the development laptop; the supplied container is
validated by the GitHub `application-container` job, not claimed as locally run.
Set three distinct private shell environment variables: `POSTGRES_PASSWORD`,
`FI_API_TOKEN`, `FI_REVIEW_TOKEN`. Then run:

```text
docker compose -f compose.yaml -f compose.app.yaml up -d --build --wait
docker compose -f compose.yaml -f compose.app.yaml down
```

Compose starts PostgreSQL, the API and dashboard, bound to loopback ports
5432/8000/8501. The API runs as a non-root user and seeds its PostgreSQL investigation
ledger from immutable archived evidence. Existing investigations are not overwritten
on restart. Do not use `down --volumes` on a database whose investigations must be
retained. That destructive option is used only against disposable CI services.

Docker images are pinned by manifest digest, Actions by commit, and the full
application dependency lock includes PyPI distribution hashes. Those measures pin
inputs; they do not replace dependency review or prove absence of vulnerabilities.

## Workstation pages

| Page | Workflow |
|---|---|
| Overview | Dataset summary, module scope and approval limitations |
| Market data | Historical date/tenor selection, yield charts, quality summary, CSV/JSON export |
| Yield curves | Choose a validated date/method; inspect zero/par/forward/discount results and gates |
| Pricing | Edit bond/swap inputs, coupon/yield/rates, price or solve YTM; inspect cash flows |
| Interest-rate risk | Duration/convexity/DV01, key-rate chart, scenarios and portfolio specification |
| Market risk | Confidence, horizon, lookback, Monte Carlo controls; VaR/ES/stress and saved backtest |
| Statistics | Forecast comparison, target charts, correlation, rolling volatility, regression/stationarity diagnostics |
| Machine learning | Candidate comparisons, baseline findings, SHAP, permutation importance/PDP and anomaly probes |
| Validation | Five detailed model reviews, numerical checks, findings/monitoring and broader model inventory |
| Exceptions | Filter cases, inspect event history, authenticate owner review, preview configurable thresholds |
| Credit risk | Synthetic discrimination/calibration/loss/migration evidence and scenario score calculator |

Pricing/risk are new calculations. Statistics/ML/validation/credit studies are
explicitly labelled frozen retrospective evidence. Viewing a report does not refit
a model or create a fresh holdout. The market-risk calculator uses the documented
example portfolio and valuation date, which remain visible in every response.

## API contract

Every analytical response includes `package_version`, `use`, `live_approved`,
`dataset`, `as_of`, `evidence` and `result`. Rates are decimal unless explicitly
labelled percent or bp. Date-based curves use ACT/365F mapping; M2's synthetic
instrument assumptions remain visible. One selected historical vintage per year
is enforced and the canonical history hash is verified.

| Route | Purpose |
|---|---|
| `GET /health` | Process health; requires API credential when configured |
| `GET /v1/catalog` | Registered datasets, examples and validated curve dates |
| `GET /v1/modules`, `/v1/models` | Module scope and candidate-level review inventory |
| `GET /v1/market-data?start=...&end=...` | Selected historical observations/quality |
| `GET /v1/curves/{date}?method=...` | Eligible curve values or explicit rejection |
| `GET /v1/examples/{name}` | Registered calculation request template |
| `POST /v1/pricing`, `/v1/interest-risk` | Body `{"request": {...}}`; existing engine contracts |
| `POST /v1/market-risk` | Bounded confidence/horizon/lookback/simulation configuration |
| `GET /v1/reports/{name}` | Registered, hashed retrospective report |
| `GET /v1/exceptions` | Current durable investigation state and verified event history |
| `POST /v1/exceptions/preview` | Threshold experiment; does not mutate saved investigations |
| `POST /v1/exceptions/{id}/review` | Owner-authenticated version-checked transition |
| `POST /v1/credit/score` | 1–100 labelled synthetic-model borrower scenarios |

Authentication uses `Authorization: Bearer ...`. Case reviews additionally require
`X-Review-Token`; the recorded actor comes from server configuration, not request
text. Stale investigation versions return 409, invalid inputs 422, authentication
failures 401/403, unavailable evidence 503. Requests exceeding 1 MB are rejected.
Caller-supplied report/filesystem paths are not accepted. M2 pricing requests use
`{"kind":"m2_study","date":"2025-12-31","method":"..."}` with a registered
date/method. A rejected curve never silently falls back to a flat curve.

## Persistence, backup and recovery

The selected 2010–2025 database/CSV and old study results remain immutable.
Local owner reviews use `.runtime/application/investigations.db`; Compose uses
PostgreSQL. The original 478 public cases are not automatically adjudicated.
The application adds a forward-only exception schema version and rejects unknown
versions. Existing legacy actor labels remain labelled unauthenticated.

Back up the local ledger when both app processes are stopped, or use SQLite's
backup API. For Compose, use a normal PostgreSQL logical backup including the
exception tables/schema version, restore into a fresh database, and compare
`GET /v1/exceptions` counts/event-integrity status before resuming reviews. Keep
credentials separate. A production recovery-time objective/HA exercise is not
claimed by the research smoke tests.

## Verification and troubleshooting

```text
python scripts/run_local_checks.py --coverage --output .tmp/review/test-results.xml
python scripts/verify_remediation.py --output .tmp/fresh-remediation
python scripts/verify_http_application.py --output .tmp/http-verification.json
```

For a new ML study use `fi-data machine-learning --request config/ml/study_stable.json --output .tmp/new-ml-study`
with a fresh output directory. The original `study.json` is
retained for legacy raw-v1 reproduction, not the active repaired application.

The last command requires a running API/dashboard and the two credential environment
variables. It updates **only synthetic** investigation cases. Original archives are
not modified. Keep verification output directories fresh; earlier evidence is not
silently overwritten. The historical M1/M2 stress notebook can be reproduced with
`scripts/execute_walkthrough.py` into a distinct output directory; see the final
verification receipt for the preserved stress run.

If a service fails, inspect its runtime log. If the API returns 503, verify the
tracked study artifacts and selected data hashes; do not substitute another file.
If a curve is rejected, inspect its findings; do not disable its gate. If a review
returns 409, reload the case and reassess against its latest version.

Implementation references: [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/),
[Streamlit AppTest](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest).
# Phase 4 model-study extension

The original routes above remain supported. New model workspaces are
**Short-rate models**, **Derivatives lab** and **Model portfolio risk**. Their
controls execute the Phase 1–3 synthetic studies, save each run separately and
provide verified report/CSV downloads. See the complete
[typed routes, limits, persistence, recovery and support matrix](upgrade_phase4_report.md).

The `/v1/model-studies` and `/v1/model-runs` routes require an explicitly configured
`FI_API_TOKEN`; they fail closed with 503 when it is absent. Existing launcher and
Compose credentials satisfy this requirement. Runtime results are private local
or volume data; publication contains explicitly synthetic acceptance evidence.
