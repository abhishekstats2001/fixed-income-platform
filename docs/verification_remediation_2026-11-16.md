# Remediation verification — 16 November 2026

Release 0.13.0 adds the application and addresses the audit's reproducible
engineering defects while retaining genuine research limitations.

## Executed local checks

| Check | Observed result |
|---|---|
| Full regression suite | **525 passed**, zero failed/skipped, 140.53 seconds; 44 added tests versus the original 481 |
| Coverage | **83.7129% combined statement/branch coverage**; full counts in `artifacts/remediation/coverage.json`; CI minimum 80% |
| Feature arithmetic repair | Raw-v1 reproduced 61 changed predictions / 0.879522133 bp maximum; bp-8dp-v2 had zero changed predictions / 0 bp |
| Current model validation | Five records, 18 numerical checks, 60 sensitivities and 120 monthly reviews; both tree reference paths agree |
| UI tests | All eleven workspaces render; interactive bond price calculation verified |
| Real local HTTP | Eight acceptance checks, including authenticated access, pricing, rejected curves, synthetic investigation and dashboard health |
| Browser | Headless Microsoft Edge rendered the actual overview; screenshot and receipt preserved |
| Stress notebook | Fresh March 2020 / −25 bp execution separately preserved with notebook, HTML and hashes |
| Dependency consistency | `pip check` passed |
| Dependency advisory audit | No known vulnerabilities returned by the executed audit; source snapshot in JSON; not a future guarantee |
| Git-history heuristic scan | 767 reachable blobs / 114,549,254 bytes and 73 nested ZIP entries scanned before commit; no pattern matches; working-tree additions also inspected |
| Historical preservation | Treasury DB/selected CSV, credit CSV, original M7/M8 reports and original M9 ledger hashes unchanged |

Source evidence: `artifacts/remediation/test-results-final.xml`, `coverage.json`,
`http-local.json`, `browser-verification.json`, `dashboard_overview.png`,
`dependency-audit.json`, `security-review.json`, `supply_chain.json` and
`artifacts/remediation_v2/verification.json`.

The 525 suite mixes engine unit/component, financial, SQL/CLI, API and UI integration
tests. The PostgreSQL marker still identifies the existing two selected database
tests; container acceptance separately verifies the application's PostgreSQL ledger.
Do not add selected reruns to the unique pytest test count. One upstream Starlette
HTTPX deprecation warning is recorded; it does not represent a failed test.

## Failed attempts and corrections

- The first sandboxed application-test attempt could not use Windows temporary
  directories. The authorized rerun with proper temp access passed.
- Initial Streamlit process startup encountered its first-run email prompt. Explicit
  headless mode removed that interaction; subsequent health/HTTP checks passed.
- Initial browser verification expected data-grid cell text in `innerText`. Streamlit
  renders that grid on canvas; the corrected check verifies the grid element plus
  visible overview text and saves the actual screenshot.
- The new feature contract changed validation model selection. Rather than omit the
  new selected mean model, an independent XGBoost reference and fifth model review
  were added, followed by a full regression rerun.

## Hosted evidence and external conditions

The final delivery includes `github_run_verification.json` for the exact pushed
revision, including test, notebook, application-container and security jobs. Hosted
success is asserted only after those actual jobs complete; local Docker execution
is not claimed on this laptop. The release's operations evidence records manual
versus `schedule` events explicitly. The 13:00 IST Monday–Sunday configuration is
preserved; absence of an observed schedule event is not converted into a success.

No live model approval, organizationally independent signoff, untouched prospective
performance, real-credit validation or completed human investigation of all public
cases is claimed. Baseline failures and rejection gates remain visible.
