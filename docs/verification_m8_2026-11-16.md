# M8 verification - 16 November 2026 (IST)

Release 0.10.0 delivers the framework and evidence in
[M8 methodology](m8_model_validation.md). UTC receipts may show 15 November
because these runs occurred after midnight IST.

## Local evidence

- Full suite: **389 passed, zero failed/skipped**, including PostgreSQL.
  **27 new M8 tests** supplement the existing 362.
  JUnit: `artifacts/m8_validation/test-results.xml`.
- Full study: **15 numerical comparisons passed**, plus **six negative/positive
  controls** verifying detection and approval boundaries.
  Receipt: `artifacts/m8_validation/verification.json`.
- Fresh-kernel notebook: **11 code cells, nine figures, zero errors**.
  Receipt: `notebooks/07_M8_Model_Validation_Walkthrough_execution_receipt.json`.
- Historical database, audited CSV and saved M7 evidence hashes remain unchanged.

Unit tests exercise QR exact solutions, Newton first-order conditions and
development agreement, hand-calculated losses/PSI, exact tree thresholds and
native/export comparison, separate causal features, injected timestamp/duplicate
breaches, synthetic distribution/conditional failure, insufficient samples,
future-invariant monitoring/shadow refits, threshold/card validation, evidence
tampering rejection and CLI behavior. Numerical test success never grants live
approval. Direct formulas share NumPy/SciPy primitives and do not establish
organizational independence.

## Observed output inventory

- Four versioned development/validation records.
- All 24,717 M7 forecast rows checked for chronology/duplicates.
- 1,996 reviewed-model final prediction rows (four times 499).
- 48 feature sensitivity cases and 32 quarter/model backtest rows.
- 96 monthly model reviews, 92 evaluated outcome windows and four explicit
  insufficient-data windows; all 96 shadow refits executed successfully.
- 552 model/month/feature drift rows.
- Eleven recorded restrictions with evidence and recommendations.
- Populated validation report plus a reusable blank report template.

Three selected forecasts underperform their final baselines. The OLS mean
challenger's small improvement remains statistically inconclusive. Identical-input
LightGBM traversal agrees exactly, but equivalent feature arithmetic can cross
split boundaries (maximum observed prediction change about 0.879522 bp); this
is retained as a numerical robustness finding rather than hidden by a tolerance
change. Monitoring signals are research heuristics, not proven drift events.

The six acceptance controls detect duplicate forecasts, future fitting, target
leakage, a failed numerical gate, improper automatic live approval and an injected
covariate shift. The full study retains `research_only_with_restrictions` and
`live_approved: false` despite successful execution.

## Hosted verification and delivery

CI includes the M8 benchmark and notebook alongside the full suite, actual
PostgreSQL/SQL rollback, Docker Compose, M3-M7 benchmarks and earlier notebooks.
There are seven executed notebooks in the hosted job. Local Docker/WSL remains
uninstalled; Compose evidence is from GitHub.

Final delivery is gated on all three jobs succeeding for the exact published
commit. `github_run_verification.json` records commit/run/step evidence, and
`DELIVERY_MANIFEST.json` records payload hashes. The ZIP is read back and its
contents checked. Published asset sizes and GitHub SHA-256 digests are compared
with local files.

Release:
[m8-complete-2026-11-16](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/m8-complete-2026-11-16).
The complete local folder/ZIP is named
`Fixed_Income_Platform_M8_Complete_2026-11-16` under the user's Hudson OneDrive
directory. Previous snapshots are retained. A local save does not establish
cloud synchronization. The daily 13:00 IST workflow and operations-data branch
remain preserved.
