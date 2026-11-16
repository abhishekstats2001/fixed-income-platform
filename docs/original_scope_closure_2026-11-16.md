# Original-scope closure: 16 November 2026

This increment finishes the evidence mapping and interview materials requested
after the original-specification review, strengthens a specific forecasting
validation gap, and rechecks the complete existing platform. It adds no new
financial product or unrequested milestone. Release 0.13.0 remains the application
version; exact source revisions identify this verification increment.

## Work completed in this increment

- Preserve the original master specification byte-for-byte, with a checked SHA-256.
- Map mandatory scope into **200 traceability rows**, with **86 distinct mapped
  test functions**, implementation paths, methodology, validation methods and
  explicit limitations. Separately check all **20 original deliverable categories**.
- Add an acceptance verifier to CI. Missing files, changed specification, absent
  test execution, failed/skipped tests or failed benchmark receipts stop acceptance.
- Add **five AR/MA/ARIMA fixed-parameter forecast comparisons** against scalar
  innovation recursions. These check mean/drift/differencing and one-step variance
  after burn-in, beyond the earlier causal-prefix tests. They do not independently
  validate the likelihood optimizer or early diffuse initialization.
- Add **eight evidence-checker tests**, including missing/substituted evidence and
  failure/skip controls. The cumulative suite increases from 537 to **550** tests.
- Provide a calculation-level validation register and a Hinglish walkthrough with
  worked bond, duration/DV01 and credit-loss examples plus practical exercises.
- Label original M3-M8 methodology results as historical so old future-work text
  and four-model counts cannot be mistaken for the current integrated application.
- Retain numerical benchmark receipts in CI artifacts alongside regression,
  coverage and the original-scope acceptance receipt.

## Executed local verification

Evidence is under `artifacts/original_scope_2026-11-16/`.

| Check | Actual result |
|---|---|
| Full suite, including actual PostgreSQL | **550 passed**, zero failures/errors/skips; 160.70 seconds; one pre-existing upstream deprecation warning |
| Statement/branch coverage | **83.7129%** locally; this is code coverage, not project completion |
| Original-scope mapping | 200 rows / 20 deliverable categories; all 86 referenced test functions executed successfully |
| Controlled SQL | PostgreSQL CRUD, savepoint/outer rollback and archive preservation passed |
| M3-M10 financial verification scripts | All eight passed in fresh output folders |
| Repaired current ML/validation study | `bp-8dp-v2` revalidation passed; five detailed reviews and 18 numerical checks; protected originals unchanged |
| Dependency consistency | `pip check` passed |
| Secret-pattern scan | 904 reachable blobs and 73 nested ZIP entries inspected in the precommit scan; no matched patterns |

The first sandboxed focused-test attempt failed because pytest could not access
its temporary directory; five forecast comparisons themselves ran successfully.
The authorized full run with normal temporary-directory permissions subsequently
passed all 550 tests. This was not concealed or converted into a successful first
attempt. The scan is heuristic, not a penetration test or proof of no secrets.

Local receipts record the precommit checkout and `working_tree_dirty: true`
because they tested these changes before commit. The release's hosted receipt
records the **exact pushed revision**, actual CI jobs, notebook/container outcomes
and remote deployment. Do not infer hosted success from the local results above.

## Dashboard delivery

The original Codespace was preserved. Rebuilding it succeeded, but its old checked-
out devcontainer still lacks SSH, so remote maintenance cannot perform its initial
pull. A one-time owner pull was requested; no successful original-instance upgrade
is claimed without its receipt.

A replacement private Codespace has been provisioned from the maintained
configuration: [Fixed Income Platform](https://fixed-income-platform-jj4q7rp7xqpqhq76j.github.dev).
The release's deployment receipt records final-SHA startup, HTTP and browser
checks and its final stopped/running state. Resume it, then open **Ports > 8501 >
Open in Browser**. Retain private port visibility. Codespaces is on demand, with
a 30-minute idle timeout; it is not permanent website hosting. The preserved old
workspace is not needed to use the replacement.

## Remaining external conditions, not fabricated completion

| Item | Disposition / reason |
|---|---|
| Actual 13:00 IST scheduled GitHub execution | The workflow is active on main, with daily `30 7 * * *`. At the latest prepublication inspection, `schedule` event count was zero. Manual execution can verify ingestion/persistence but cannot prove the timer fired. An actual provider-generated event is still required. |
| Main branch protection | GitHub again returned HTTP 403 requiring a supporting plan or public visibility. No billing/visibility change was made; repository stays private. This is a later operational enhancement, not an absent original analytics module. |
| Original Codespace bootstrap | Old workspace preserved; remote SSH unavailable on its old image. Replacement deployment supplies the maintained dashboard. Updating the old workspace itself still requires its initial owner pull. |
| Personal interview understanding | Worked material and exercises supplied. The owner must personally perform/explain them; generated documents cannot certify mastery. |

No additional core module has been discovered missing in this scope review.
Implemented/tested does not mean every library algorithm was independently
reimplemented. See [the numerical register](numerical_validation_register.md) for
the specific technical challenge and residual limitations of each calculation
family. Five detailed reviews are not 54 external model approvals. Negative model
performance, four retained curve rejections, public exception candidates and
synthetic credit remain honest research results/restrictions.

Deep learning, profitable alpha, real borrower data, enterprise SSO/HA and live-use
approval are not silently added to the original mandatory scope. No weighted
completion percentage is asserted from file counts or test coverage.

## Start reading here

1. [Original requirements and evidence](original_scope_acceptance.md)
2. [Calculation-level validation](numerical_validation_register.md)
3. [Worked Hinglish explanation](project_walkthrough_hinglish.md)
4. [Interview questions and demonstration plan](interview_guide.md)
5. [Application installation and API](application.md)

Final source, reports and verification receipts are published in the private
GitHub release `original-scope-closure-2026-11-16`, with a matching local delivery
under the user's Hudson OneDrive folder. Publication is verified by the final
delivery receipt; successful local copying does not prove OneDrive cloud sync.
