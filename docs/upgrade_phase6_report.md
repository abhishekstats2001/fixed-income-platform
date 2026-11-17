# Phase 6: consolidated upgrade acceptance and release

This closes the documentation, evidence, regression and release phase of the
model-development upgrade. It preserves the original M1–M10 acceptance and all
prior model evidence. The [capability matrix](upgrade_capability_matrix.md) maps
23 research capability groups to exact source files, named tests, learning chapters
and numerical receipts. It does not count 23 newly independent models.

## Final state definitions

| State | Meaning and current disposition |
|---|---|
| Implemented | Each mapped capability exists within its stated mathematical/product/data domain |
| Tested | Named tests must actually execute and pass in the final JUnit receipt; source existence alone does not pass |
| Technically reference-validated | Separate numerical methods or scoring arithmetic as specified per capability; no blanket optimizer independence claim |
| Independently approved by an organization | Not established; same-project authorship is explicit |
| Partially implemented | Broader production engineering, unrestricted product coverage and global surface guarantees extend beyond the bounded research implementation |
| Not implemented | Real borrower adapter, live quote calibration, Bermudan/cash-settled swaptions, normal/shifted Black, CIR option portfolio VaR, distributed execution/enterprise SSO |
| Production-ready | No; operational certification, governed real inputs and independent approval are absent |

The [limitations register](upgrade_limitations.md) records exact supported and
unsupported boundaries. No failing accepted numerical formula is knowingly hidden
behind a green workflow. Test success is still limited to executed cases.

## Phase 6 deliverables

- Machine-readable acceptance registry and 717-file immutable archive baseline.
- Fail-closed verification of the specification hash, capability/test mappings,
  executed regression baseline, benchmark success/counts/revision/source hashes,
  notebook execution/digests and learning chapter structure.
- Updated architecture, capability/validation register and assumptions/limits.
- Completed twelve-element walk-forward learning chapter; major chapters 02–12
  all provide intuition through interview answers and independent exercises.
- Interview walkthrough with a 60-second introduction, timed demo, derivations,
  hard questions, actual numerical findings and a personal-practice rubric.
- `scripts/interview_demo.py` and notebook 15: from-scratch OU integral, derivative,
  Black payoff integration, MC error interpretation and baseline discipline.
- Authenticated **Project evidence** dashboard workspace and registered report.
- Fresh full regression, all five upgrade benchmark families, notebook/container/
  dependency/security CI and a private GitHub release with OneDrive delivery hashes.

## Evidence and reproducibility

The archived snapshot records the original 38/135/60 financial comparisons,
28 application checks and 287 local Phase 5 acceptance checks. These are different
types of evidence, not an additive measure of model correctness. Fresh Phase 5
reproduction adds three cross-platform checks, giving 290.

Final current-revision counts, failures/errors/skips, measured runtime and coverage
are in `artifacts/upgrade_phase6_2026-11-17/local_acceptance.json` and the release's
`delivery_summary.json`. Exact-commit hosted receipts include full refits, all
container jobs and dependency/security results. The snapshot itself explicitly
does not claim those hosted jobs ran merely because it exists.

The new acceptance gate rejects failed/skipped or unexecuted required tests,
incorrect source revisions, empty/failed benchmark receipts, archive changes,
missing documentation and altered notebook hashes. Tests exercise these rejection
paths. Structural checks prove documentation is present, not that the user has
learned the mathematics. Use the independent-practice rubric to assess that.

Follow [reproduction commands](upgrade_reproduction.md). Earlier notebooks and
archived reports remain unchanged. The daily 13:00 IST workflow and operations
branch are not modified. Codespace availability remains distinct from scheduled
GitHub ingestion and from the user's personal browser authentication.

## Executed local results

Final full suite: **841 passed**, including **17 new Phase 6 cases**, with zero failures, errors and skips and real PostgreSQL integration. JUnit elapsed time: **236.96 seconds**. Combined statement/branch coverage: **86.1377%**. All **20 consolidated acceptance checks**, five fresh benchmark families (38/135/60/28/290), and the twelve interview-demo checks passed. Notebook 15 has **8 executed code cells, 4 plots and zero errors**.

Final review identified a Windows CRLF versus Linux LF documentation-hash mismatch risk. Learning documents now use an explicit normalized-text contract with a regression test; the 717 prior archived files still use exact bytes. Hosted exact-revision checks remain separately recorded in the release.

## Actual automation and repository observations

The audit retrieved [scheduled run 43916587217](https://github.com/abhishekstats2001/fixed-income-platform/actions/runs/43916587217),
with `event=schedule` and successful completion. Its ingestion result is `fresh`,
with 218 public source rows and latest complete date 2026-11-13 matching its
expected date. Export CSV and canonical metadata hashes match its run receipt.
The event was created at **2026-11-16 22:46:13 IST**, so this evidence does not
establish punctual 13:00 execution. No November 17 scheduled event was returned at
the recorded audit time. Configuration remains daily 13:00 IST; scheduling is
GitHub-hosted and independent of the laptop. The operations branch was read only.

The private main branch was reported unprotected. Its protection endpoint returned
403 with a private-repository plan restriction; no public visibility change or
protection bypass was performed. These external operating conditions remain
documented in `automation_status.json`, rather than being relabelled as completed
production controls.

## Completion boundary and remaining work

The six implementation phases and initial audit deliver the defined research
upgrade, its evidence and learning materials. No additional implementation phase
is silently left labelled complete. Remaining work is personal study/practice,
the explicitly unsupported products, and any separately scoped real-data or
production programme listed in the limitations register. Dependency deprecation
and external hosting/branch-plan constraints remain visible maintenance conditions.
