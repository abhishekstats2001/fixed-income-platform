# Audit remediation and acceptance matrix — 16 November 2026

This release addresses the completion audit against original commit
`5fbfdf6557a20019a2d14cb13faaa2fcda405beb`. Original evidence and the audit remain
historical records. Current numerical revalidation is in `artifacts/remediation_v2/`;
application/security/test evidence is in `artifacts/remediation/`. Release metadata
records the final pushed revision and its actual hosted execution.

## Milestone disposition

| Area | Action / acceptance | Remaining honest boundary |
|---|---|---|
| M1 | Preserve selected-vintage/hash checks; stream-limit Treasury downloads before full buffering; retain daily cloud schedule and durable operations state; inspect actual event history | Snapshots are not historical point-in-time vintages; first scheduled execution must be evidenced rather than inferred |
| M2 | Expose eligible/rejected date/method results; reject pricing on failed curves; integration-test rejection and a successful curve → price → risk path | Four dates remain rejected by unchanged gates; not OIS/market-quote calibration |
| M3 | Expose tested pricing/YTM/cash-flow calculations through API and interactive controls | Plain instruments/basic term swaps; no unsupported product claims |
| M4 | Expose sensitivities, key-rate charts and portfolio scenarios with units/provenance | Continuous-zero shocks, not quote-calibrated hedge sensitivities |
| M5 | Add bounded interactive confidence/horizon/simulation controls and explicit frozen-date P&L label | Research proxy risk and documented distribution/tail limitations remain |
| M6 | Expose chronological comparisons, correlation, rolling volatility and stationarity diagnostics; document prospective protocol | Cannot reverse prior holdout inspection or guarantee improved forecasting |
| M7 | Reproduce 0.879522 bp defect; repair with bp-8dp-v2; refit/evaluate; add perturbation checks and preserve old artifacts | All selected models still lose to baselines; no alpha claim; quantization is versioned, not universally harmless |
| M8 | Add independent XGBoost JSON traversal; validate all current selected models plus challengers; expose 54-entry model inventory with explicit review levels | Five detailed reference reviews; no organizational independence or automatic live approval |
| M9 | Add authenticated owner reviews, durable private SQLite/PostgreSQL state, optimistic conflict handling, actual concurrent-write test, schema version tracking and threshold preview | Public cases remain open until evidence-based review; original actor labels remain unauthenticated; no administrator-proof ledger |
| M10 | Expose synthetic credit/scoring/calibration/migration evidence with immutable labels and retained loss gap | No real borrower validation; pooled LGD/CCF and migration assumptions remain |

## Original application and engineering requirements

| Requirement | Implemented evidence |
|---|---|
| FastAPI layer | `application/api.py`; authenticated routes, error/provenance contracts, registered data/report IDs, bounded inputs; API tests |
| Streamlit dashboard | Eleven workspaces in `application/dashboard.py`; AppTest checks every page and an interactive price calculation |
| Integration | Shared service; same selected data/curve provenance across pricing and risk; API/local clients; HTTP acceptance script |
| Application Docker | Non-root image, API/dashboard/PostgreSQL Compose stack; health dependencies; hosted container acceptance job |
| Data/security controls | Source/response checks, owner identity, no credentials in reports, full-history heuristic scan, dependency audit workflow |
| Reproducibility | Hash-locked application packages, pinned official image digests/Action commits, immutable earlier datasets/results |
| Numerical correction | `verify_remediation.py`, full before/after source reconstruction and separate reference tree calculations |
| Documentation | As-built architecture, application/API/operations guide, technical report, acceptance matrix and interview guide |
| Evidence retention | Current coverage/test/security artifacts, exact hosted run metadata, separate stress notebook output, final delivery manifest |

An implemented item is declared tested only when its relevant execution succeeds.
The release's final verification report lists local and hosted results, including
any failed attempts and subsequent fixes. No feature is declared production-ready.

## Scope restrictions retained rather than falsely closed

1. **Independent review:** same-project formulas are technical challenges. External
   organizationally independent validation/signoff remains unavailable.
2. **Prospective evaluation:** freeze the current contracts/model selection before
   observing future outcomes. Use a new post-freeze period, keep a dated evidence
   manifest and avoid retroactive tuning. Retrospective 2024–2025 results stay labelled.
3. **Public investigations:** a flag is not a confirmed error. An authorized reviewer
   must examine the observation/source/context and record a defensible resolution.
   Automated acceptance tests resolve synthetic cases only.
4. **Real-credit suitability:** synthetic data is allowed by the original research
   specification; actual lending requires separate real-data validation and governance.
5. **Scheduling:** configured cron, manual execution and actual scheduled execution
   are distinct states. Preserve the 13:00 IST Monday–Sunday schedule and report the
   actual available history without manufacturing a scheduled event.
6. **Production operations:** no guaranteed uptime, multi-user SSO/RBAC, administrator-
   proof audit trail, high availability, regulatory compliance or load/soak certification.
7. **Interview readiness:** the application and technical materials are demonstrable;
   personal understanding/rehearsal must be established by the user, not a test count.

These are visible acceptance boundaries and external conditions, not concealed
implementation TODOs. See the original audit for why they matter.
