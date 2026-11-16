# Project delivery instructions

For future work on this fixed-income project, publish completed code, tests,
documentation, public-data evidence and deliverables to the user's existing
private GitHub repository, `abhishekstats2001/fixed-income-platform`, and verify
the pushed revision and applicable CI. This is the user's standing instruction.
Do not include passwords, tokens, private keys, `.env`, `.runtime`, virtual
environments or employer/client data. Preserve unrelated user changes.

Also save final deliverables under
`C:\Users\Akumar\OneDrive - Hudson Bay Capital Management LP`.
Use a new dated delivery folder when updating an earlier snapshot, so that open
notebooks and previous evidence remain intact. Report the actual local path;
a successful copy does not prove OneDrive cloud synchronization.

Daily Treasury ingestion now runs on GitHub-hosted runners at 13:00 IST every
day. Preserve the `daily-ingestion.yml` workflow and the separate `operations-data`
branch for durable raw data/snapshots/receipts. The former Windows task is disabled;
do not re-enable duplicate local scheduling unless the user requests a switch.
Never overwrite or force-push the data branch while publishing code on `main`.

After completing each milestone, proactively explain the work in detail in
accessible Hinglish; the user should not need to ask again. Cover the milestone's
purpose, each implemented capability, how it works, concrete results/examples,
what was built and where to open it, verification evidence, assumptions and
limitations, remaining scope and the next milestone. Distinguish new tests from
the cumulative suite and research demonstrations from actual trading results.
Confirm GitHub/OneDrive delivery status with verified links and actual paths.

Release 0.13.0 provides the API/Streamlit application. For new ML research use
`config/ml/study_stable.json` and its `bp-8dp-v2` feature contract. The old
`config/ml/study.json` and original M7/M8 reports remain legacy reproduction
evidence; do not silently overwrite or present raw-v1 as the current repaired
pipeline. If validation selection changes, extend the reference adapters/cards to
cover every selected model. Current application reports use
`artifacts/remediation_v2/`. Preserve original archive hashes.

Local application credentials, process receipts and investigation state are under
`.runtime/application` and must remain excluded from GitHub/deliveries. The launcher
can stop only its recorded project processes with `--stop`. Public exception
candidates must not be bulk-resolved without evidence; automated checks resolve
explicitly synthetic cases only. Never describe technical reference code as
organizationally independent human approval.

Inspect current GitHub branch protection before future publication. If required
checks are enabled, push a work branch, verify its checks, and use the permitted
PR/fast-forward workflow; do not bypass protection or force-push.
