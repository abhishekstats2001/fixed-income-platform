# M7 verification - 16 November 2026 (IST)

Release 0.9.0 completes [M7's research requirement mapping](m7_machine_learning.md).
UTC receipts may show 15 November because these runs occurred after midnight IST.

## Checks and artifacts

- Full local suite: **362 passed, zero failed/skipped**, including actual
  PostgreSQL. **48 cases are new in M7**; 314 already existed.
  Evidence: `artifacts/m7_ml/test-results.xml`.
- Full research benchmark: **94 numerical checks passed**. Evidence:
  `artifacts/m7_ml/verification.json` and `numerical_benchmarks.csv`.
- Fresh-kernel notebook: **12 code cells, ten figures, zero execution errors**.
  Evidence: `notebooks/06_M7_Machine_Learning_Walkthrough_execution_receipt.json`.
- Historical database and audited CSV SHA-256 values are unchanged. All source
  data remains public Treasury material; no employer/client datasets are used.

The numerical comparisons cover direct OLS matrix solutions, unpenalized
logistic first-order score, covariance eigenvalues, PCA orthogonality,
Random Forest tree averaging, XGBoost TreeSHAP additivity, rowwise RMSE
reconciliation and precision/recall/F1 against a library reference. Future
feature perturbations preserve earlier predictions across the four tree families.
These comparisons share numerical primitives; they are not independent economic
validation or a guarantee of generalization.

Unit tests cover all 27 supervised model/target combinations, exact tree leaf
means, fit-only scaling, rowwise prediction invariance, undefined classification
denominators, PCA reconstruction, synthetic injection support/nonmutation,
validation-only anomaly thresholds, K-Means center independence from test,
SHAP reconstruction, direct partial-dependence averaging, ordered selection,
invalid inputs and CLI dispatch/exclusive output paths. End-to-end verification
executes the real public-data study, supplementing the isolated CLI fixture.

## Study inventory and findings

Training/validation/test counts are 3,001/250/499. Thirty-three candidate series
per evaluation stage produce **8,250 validation** and **16,467 test forecasts**.
There are 66 overall model-comparison rows, 66 year-wise test metric rows, and
18 synthetic detector/scenario rows (nine designs for each of two detectors).
The default notebook exposes the model settings and editable date partitions.

Validation-selected LightGBM mean forecasts underperform zero change on test
(RMSE 5.426542 versus 5.338258 bp). Logistic direction forecasts underperform
the prior-frequency baseline (log loss 0.694204 versus 0.690358). Selected OLS
squared-change forecasts underperform rolling60 (QLIKE 4.358670 versus 4.327104).
The three PCA components explain 95.52% of pre-test change variation.
Isolation Forest misses most single-tenor injected spikes at its frozen threshold;
synthetic parallel-shift detection is stronger. Negative results are retained.

Chronological test performance is out-of-sample for these fits, but the period
was previously examined in M6. Synthetic anomaly metrics are not real-data
accuracy. Statistical states are not verified macro regime labels. No production
model, future alpha or live deployment approval is implied.

## Hosted verification and delivery

CI runs the full suite, actual PostgreSQL/SQL rollback, Docker Compose,
M3-M7 benchmarks and all six notebooks. Local Docker/WSL remains uninstalled;
Compose evidence is supplied by the hosted job. Final delivery is gated on
all three jobs succeeding for the exact published commit.

The delivery includes `github_run_verification.json` with exact commit/run/step
outcomes, `DELIVERY_MANIFEST.json` with payload hashes, and a ZIP read-back check.
Published asset sizes and GitHub SHA-256 digests are compared with local assets.
The private release is
[m7-complete-2026-11-16](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/m7-complete-2026-11-16).

The complete local folder and ZIP are named
`Fixed_Income_Platform_M7_Complete_2026-11-16` under the user's Hudson OneDrive
directory. Earlier deliveries are preserved. A local save does not verify cloud
synchronization. Daily GitHub ingestion remains 13:00 IST and operations-data
remains a separate durable branch.
