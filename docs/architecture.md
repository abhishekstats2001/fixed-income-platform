# As-built architecture — model-development upgrade

```mermaid
flowchart TD
    Treasury[Public US Treasury XML] --> Ingest[Validated ingestion / immutable raw hash]
    Ingest --> Core[SQLAlchemy core schema: SQLite / PostgreSQL]
    Core --> Selected[Selected annual vintages / audited CSV]
    Selected --> Curves[M2 curve construction and rejection gates]
    Curves --> Pricing[M3 bond / basic swap pricing]
    Pricing --> Rates[M4 sensitivities and scenarios]
    Rates --> MarketRisk[M5 research VaR / ES / backtests]
    Selected --> Research[M6 / M7 chronological studies]
    Research --> Validation[M8 references, findings and monitoring]
    Selected --> Exceptions[M9 configurable detection]
    Exceptions --> Ledger[Private transactional investigation ledger]
    Synthetic[Explicit synthetic credit cohorts] --> Credit[M10 scorecard / loss / migration]
    Curves --> Service[Provenance-aware application service]
    Pricing --> Service
    Rates --> Service
    MarketRisk --> Service
    Research --> Service
    Validation --> Service
    Ledger --> Service
    Credit --> Service
    Service --> API[FastAPI: typed transport / input gates / authentication]
    API --> UI[Streamlit workstation]
    Service --> Local[In-process workstation option]
    UI --> Export[CSV / JSON exports with scope and provenance]
    Actions[23:37 UTC primary + 05:37 UTC recovery] --> Ingest
    Actions --> State[operations-data raw / CSV / receipts]
```

The diagram distinguishes online calculations from frozen research studies.
Public 2026 cloud data do not silently replace the selected 2010–2025 research
vintage. Synthetic credit has separate provenance and cohort maturity rules.

The numerical engines contain no HTTP/UI dependency. `application/service.py`
assembles existing contracts with registered file identifiers, bounded workloads,
source hashes, units/as-of dates and explicit research approval flags. The API and
local dashboard use the same service; the HTTP dashboard client does not duplicate
financial mathematics. Raw filesystem paths cannot be supplied over the API.

Core tables: data_sources, market_series, dataset_versions, observations,
quality_findings, ingestion_runs, schema_migrations, monitor_runs. The preserved
historical SQLite archive remains in its legacy six-table form by design; runtime
migration is distinct from archival evidence preservation. Exception tables:
exception_batches, exception_cases, exception_events, exception_schema_versions.

Local investigations start from a private copy of the archived ledger. Container
investigations use PostgreSQL, with an advisory lock during initial seed and
transactional version checks during review. An authenticated server-side owner
identity records new reviews. Historical imported actor labels are not retroactively
authenticated. There is no administrator-proof ledger or enterprise RBAC claim.

Containers run the API/dashboard as an unprivileged user, with loopback published
ports. Compose health dependencies connect PostgreSQL → API → dashboard. The
ephemeral GitHub ingestion runner persists raw/normalized evidence on the separate
operations branch, not in a managed cloud PostgreSQL service. Source releases,
operations snapshots and local OneDrive deliveries have separate lifecycles.

## Model-development upgrade: Phase 1

`short_rates` adds pure numerical Vasicek, CIR and Hull-White engines with explicit
P/Q contracts. `ModelCurve` implements the existing `Curve` interface, so the dated
pricing layer can reuse model discounts without duplicating financial calendars.
The smooth Hull-White adapter owns its instantaneous-forward derivative contract.
Estimation, Q price calibration and study orchestration remain separate modules.

`short-rates` CLI -> synthetic JSON contract -> own numerical models -> immutable
CSV/JSON evidence. A separate `validation/short_rates_reference.py` and
`scripts/verify_short_rates.py` challenge prices with independent ODE/quadrature and
installed QuantLib references. This path adds no SQL schema or application route.
The [Phase 1 report](upgrade_phase1_report.md) maps implemented features, tests,
learning material and later-phase integration boundaries.

## Model-development upgrade: Phase 2

`pricing/options` provides own analytical/tree/MC option calculations and a
versioned synthetic-study service. `pricing/rate_options.py` reuses existing
`ScheduleSpec`, `VanillaSwap`, `DatedCurve` and Phase 1 Q models; it explicitly
separates deterministic dual-curve Black conventions from single-model stochastic
pricing. `pricing/volatility_surface.py` owns the rectangular quote convention and
finite-grid diagnostics. These additions do not enter the fixed-cashflow portfolio
compiler or add SQL/API/dashboard routes prematurely.

`derivatives` CLI -> bounded synthetic request -> own models -> immutable numeric
artifacts. Separate conditional integration/PDE references, financial benchmarks
and notebook execution run in CI. See the [Phase 2 support/evidence map](upgrade_phase2_report.md).
# Phase 3 research extension

`risk.revaluation` invokes existing dated and Phase 2 option pricers for bounded
frozen-date scenarios. The M5 exponential cash-flow compiler remains intact and is
reconciled on overlapping instruments before nonlinear rate options are added.
`market_risk.revaluation` requires labelled P-factor histories, reuses the existing
VaR/ES routines and evaluates them with Q prices. Separate adapters distinguish
linear-hat Black curve risk, smooth HW curve-refit risk and frozen-shift model-state
risk. `validation.derivatives_risk` reuses M8 governance contracts with separate
payoff/PDE/finite-difference references and explicit numerical budgets. Runs are
immutable JSON/CSV with hashes. No SQL/API/dashboard schema change is made here;
that integration is Phase 4. See [Phase 3 support/evidence](upgrade_phase3_report.md).

## Phase 4 application integration

The existing Streamlit client calls typed `/v1/model-studies` and `/v1/model-runs`
routes, or the same local service. Strict request contracts select one of the
three existing synthetic study engines. A per-instance service owns its SQL pool;
shutdown/render completion releases it. Version-3 migration adds `model_runs`
without changing the earlier data or exception tables.

The execution path is authenticated request -> bounded typed config -> store lock
-> committed running metadata -> existing engine -> immutable files and hashes
-> committed terminal metadata -> verified retrieval -> dashboard plots/downloads.
SQL holds small configuration/calibration/status records; files hold full numeric
reports. Each shared artifact volume has a stable store ID. Isolation, rollback,
failure, interruption and size policies are specified in the
[Phase 4 report](upgrade_phase4_report.md). Existing 13:00 IST data ingestion is
independent of these user-triggered studies.

## Phase 5 chronological research

`timeseries.walk_forward` derives training/calibration boundaries from observation
and label-maturity dates. `ml.walk_forward` reuses M6 statistical and M7 estimator
engines under the `bp-8dp-v2` feature contract. `ml.promotion` freezes model identity
using validation folds; later refits may use already mature history. Model failures,
diagnostics, calibration and prediction evidence remain explicit JSON/CSV artifacts.
`credit.temporal` separates regularization selection from sigmoid calibration on
synthetic mature cohorts; original credit scoring remains versioned separately.

The registered `/v1/reports/walk-forward` route serves saved research through the
existing authenticated service and **Walk-forward research** workspace. It does
not trigger expensive fitting when a browser page loads. Read-only reports have
source hashes; newly executed bounded model studies retain the stronger persisted
run/artifact lifecycle described above.

## Phase 6 evidence and release boundary

```mermaid
flowchart LR
    Spec[Hashed upgrade specification] --> Registry[Capability / source / named-test registry]
    Registry --> Snapshot[Archived capability evidence snapshot]
    Archive[717 preserved archive hashes] --> Gate[Final acceptance verifier]
    Tests[Current executed JUnit and coverage] --> Gate
    Bench[Five fresh benchmark families] --> Gate
    Guide[Learning chapters and executed notebooks] --> Gate
    Registry --> Gate
    Snapshot --> Report[Authenticated Project evidence workspace]
    Gate --> Release[Exact-revision CI and private release receipts]
    Security[Dependency / history scan / container jobs] --> Release
    Release --> Delivery[Source and evidence ZIP / local OneDrive hashes]
```

`validation.upgrade_acceptance` validates artifact paths, receipts, test execution,
archive preservation and notebook hashes. The new snapshot is a versioned research
inventory; it does not pretend that current CI or external approval follows from
its existence. Hosted release checks require matching revision and a clean tree.
`scripts/interview_demo.py` is a bounded teaching example, not a production pricer
or substitute for numerical benchmark adapters. No new database schema, data
provider, web framework or numerical dependency is introduced in Phase 6.

Archive and numeric evidence hashes compare exact bytes. Learning-document
content hashes use an explicit UTF-8/LF text contract so Git's Windows CRLF
checkout convention does not create false content mismatches. Tests challenge
this distinction; archived data are never normalized to make checks pass.
