# M7: machine learning for financial risk

> Historical milestone methodology and results. All M1-M10 modules and the integrated application were subsequently implemented. For current original-scope acceptance, see [the evidence map](original_scope_acceptance.md). Current repaired ML/validation evidence is under `artifacts/remediation_v2/`; historical counts and future-work statements below describe the original milestone.

Release 0.9.0 completes the original M7 research scope. It investigates all nine
requested algorithm families and provides forecasting, anomaly detection,
statistical market states, risk factors and model explanations on public data.
It does not establish live trading or production anomaly-detection suitability.
M8 is the next milestone; the full original project scope is retained.

## Requirement coverage

| Original requirement | Implementation |
|---|---|
| Linear regression | Unregularized OLS with training-only scaling for next yield change and squared-change forecasts |
| Logistic regression | Unpenalized logistic direction probability; fixed 0.5 decision threshold |
| Decision trees | Depth 3 and 5, minimum 40 observations per leaf |
| Random Forest | 120 trees, depth 4 and 8, minimum leaf size 30; fixed seeds and single-thread execution |
| XGBoost | 100 rounds, depth 2 and 3, learning rate 0.04, minimum child weight 30, L2 penalty 5 |
| LightGBM | 100 rounds, 7 and 15 leaves, learning rate 0.04, minimum leaf size 40, L2 penalty 5; deterministic CPU settings |
| K-Means | Three pre-test-fitted states on previous yield, slope and trailing volatility; seed/refit stability |
| PCA | Three covariance factors from ten-tenor bp changes; loadings, variance explained and held-out reconstruction |
| Isolation Forest | 200-tree curve-change detector versus maximum absolute standardized Z-score |
| Traditional versus ML | Same forecast inputs/targets; zero-change, frequency, rolling60, AR(1), GARCH and linear/logistic benchmarks |
| Precision, recall, F1, FPR, FNR | Direction classification and controlled labelled anomaly probes; undefined denominators reported as null |
| Stability and out-of-sample performance | Chronological selection/evaluation, year-wise metrics, Random Forest/Isolation Forest seeds, K-Means seed/refit ARI |
| Feature importance | XGBoost normalized split gain and 20-observation block permutation, five repeats |
| SHAP | Native exact XGBoost TreeSHAP, raw mean forecast contributions and additive reconstruction checks |
| Partial dependence | Six marginal feature curves using pre-test background rows and pre-test quantile grids |

The five proposed applications are covered: yield-curve/abnormal-observation
diagnosis by the anomaly study; market-state classification by K-Means; factor
analysis by PCA; and volatility forecasting by supervised squared-change models.
Unsupervised states are not verified economic regime labels. No deep learning
has been added for appearance.

## Data, targets and time protocol

The audited 2010-2025 Treasury CSV and observation calendar are reused. Its
SHA-256 remains `4951e634c484432433967972bb853294fcc437c6786e661ee1a58d83697db1c5`.
Ten maturities range from 3M to 30Y. M7 uses observed par yields directly, not
the M5 pricing-curve shock proxy. Missing vectors are rejected, not imputed or
compressed away. The default feature-ready study starts in 2011.

| Partition | Dates | Target observations |
|---|---|---:|
| Training | 2011-01-03 through 2022-12-30 | 3,001 |
| Validation | 2023-01-03 through 2023-12-29 | 250 |
| Final chronological test | 2024-01-02 through 2025-12-31 | 499 |

The three supervised targets are next observed 10Y yield change in bp, probability
of a positive change, and squared change in bp-squared. Squared change is a noisy
conditional second-moment proxy; calling it variance assumes a negligible mean.
Zero changes belong to the not-up class. The next publication interval can span
weekends or holidays and is not necessarily a 24-hour horizon.

All supervised candidates use the same six M6 features: first/second/fifth lagged
changes, previous 10Y level, previous 10Y-minus-2Y spread and previous 20-change
sample standard deviation. Input dates precede their target. Linear models use
training-only scaling; tree models use original feature units.

Specifications are predeclared. Validation selects by mean RMSE, direction log
loss and variance QLIKE; ties use model-name ordering. The selected identities
are frozen before the test stage. All candidates are refitted on train plus
validation, then parameters remain fixed through test. There is no test early
stopping, model retuning or feature selection. Statistical baseline states update
only from already-observed outcomes. Full candidate test scores and explanations
are diagnostic; they do not replace the selected winner.

**Research reuse disclosure:** 2024-2025 was already examined in M6. It remains
out-of-sample for M7 parameter estimation, but is not a pristine project-wide
untouched holdout. Selected archived annual vintages are not point-in-time
revision history. Prospective deployment claims require genuinely new data and
a separately governed protocol; chronological splitting alone does not resolve
these issues.

There are nine supervised configurations in each target category, plus six
statistical/baseline series: **33 candidate series per stage**. This produces
8,250 validation and 16,467 test forecast rows. Full fit settings are in code
and the report; seeds are 20261116 and the diagnostic alternate 20261117.
Single-thread numerical work avoids excessive nested parallelism. Recorded
versions are scikit-learn 1.9.1, XGBoost 3.4.1 and LightGBM 4.7.0. Linux's
XGBoost distribution also requires a pinned NCCL package; this study uses CPU.

## Forecast metrics and observed findings

Mean scores include RMSE, MAE, bias and R-squared relative to zero change.
Direction scores include log loss, Brier, AUC, calibration, confusion counts,
precision, recall, F1, FPR and FNR at probability 0.5. Variance scores include
QLIKE `mean(log(h) + change^2/h)` and MSE against squared changes. ML variance
predictions are explicitly floored at 0.01 bp-squared, including negative linear
predictions. The floor was fixed before evaluation. This does not make an OLS
variance model correctly specified. In-sample scores expose overfit gaps;
year-wise test tables expose performance instability.

| Validation-selected candidate | Test score | Reference test score | Finding |
|---|---:|---:|---|
| LightGBM, 7 leaves, mean | RMSE 5.426542 bp | Zero change 5.338258 bp | Worse |
| Logistic regression, direction | Log loss 0.694204 | Training frequency 0.690358 | Worse |
| Linear regression, squared change | QLIKE 4.358670 | Rolling60 4.327104 | Worse |

The internal name `linear` means OLS for mean/variance and logistic regression
for direction. The M6-equivalent OLS/logistic outputs reconcile numerically;
the shared features and unpenalized specifications make these useful baselines.
The negative results remain part of the deliverable. No predictive-alpha claim
or test-driven model replacement is made. A successful implementation is not a
successful trading strategy.

## PCA and market states

PCA fits unscaled ten-tenor changes in bp on train plus validation. The first
three components explain **78.94%, 12.10%, and 4.48%**, cumulatively **95.52%**
of pre-test variance. Held-out reconstruction RMSE is **0.923876 bp** per matrix
entry. Signs are normalized for display by making each component's largest
absolute loading positive. An eigenvalue/orthogonality check supplements the
library calculation. Economic names such as level/slope/curvature are not
assumed merely because three components exist.

K-Means fits three groups to pre-test standardized origin features: 10Y level,
10Y-minus-2Y slope and trailing volatility. Centers/scalers remain fixed during
test. Names are ordered by centroid yield: lower, middle and higher-yield state.
The default test counts are 26, 12 and 461. Seed adjusted Rand index is about
0.9957; train-only versus pre-test-refit assignment ARI is about 0.9338. These
quantify clustering stability, not accuracy against recession ground truth.
Current-state assignment uses information at the forecast origin; it is not a
forecast of the next economic regime.

## Anomaly detection: labels and limitations

Both detectors fit the ten-tenor current-change vector on training only.
The Z-score baseline is `max(abs((change - training_mean)/training_std))`.
Isolation Forest uses negative `score_samples`, so larger means more unusual.
Each threshold is the validation 99th percentile with the `higher` quantile
convention; alerts require strict `score > threshold`. Models are not refitted
after threshold calibration. Synthetic probes never set these thresholds.

Real historical observations have no verified anomaly labels. Test alert rates
are 0/499 for Z-score and 1/499 for Isolation Forest. These are alert rates,
not real false-positive rates. A genuine large market move may be unusual
without being a bad observation. This task diagnoses a vector after it arrives,
not a next-day anomaly forecast.

For controlled evaluation, each test vector is paired with an altered copy.
Three designs (single-tenor spike, parallel shift, twist) at 25/50/100 bp give
nine scenarios per detector, **18 detector/scenario metric rows**. Signs alternate
by row; single-tenor locations cycle through all ten maturities. Each row of
metrics uses 499 controls plus 499 injected copies, an artificial 50% prevalence.
Duplicates across scenarios must not be treated as independent market evidence.

Findings include a meaningful weakness: at 100 bp single-tenor injection,
Z-score recall is 100% but Isolation Forest recall is only about 0.20% under
these frozen thresholds. For 25 bp parallel shifts, Isolation Forest recall
is about 96.59% versus Z-score 12.02%. At 25 bp single-tenor shifts both are
weak. Tree isolation scores can saturate outside observed ranges and a
multivariate alert threshold can miss a localized coordinate spike. This is
an interpretation of the observed probes, not a universal claim about the method.
Do not replace basic tenor checks with this Isolation Forest configuration.
All precision/recall/FPR/FNR statements refer to this synthetic construction;
real-world error-detection performance remains unestablished.

## Explainability

The XGBoost mean variant with the best validation RMSE (`xgboost_d3`) is selected
for explanation even though another family wins overall. Native exact TreeSHAP
uses the fitted trees' path-dependent reference and returns six contributions
plus a bias term. They reconstruct each raw regression forecast within about
7.2e-7 bp (acceptance tolerance 1e-4 bp). No separate SHAP package is needed for
XGBoost's native implementation. This is not an interventional causal attribution.

Normalized split gain, mean absolute SHAP and five-repeat block-permutation MSE
increases are saved. Permutations reorder 20-observation blocks of one feature
at a time; the final block may be shorter. Partial dependence uses 15 values
between each feature's pre-test 5th/95th percentiles, averaged over 128 evenly
sampled pre-test rows. Correlated predictors can redistribute attribution and
create unsupported combinations under either perturbation. Explanations describe
model behavior; they do not repair weak test performance.

## Reproduce, inspect and acceptance

```powershell
.\.venv\Scripts\python.exe -m fi_platform machine-learning --request config/ml/study.json --output .tmp/my_m7_study
.\.venv\Scripts\python.exe scripts/verify_ml.py --output .tmp/my_m7_checks
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 06_M7_Machine_Learning_Walkthrough.ipynb --minimum-plots 10 --output-dir .tmp/my_m7_notebook
```

Choose fresh output paths. The engine rejects invalid inputs and propagates
fit failures rather than silently substituting models. Reports serialize only
finite JSON values; all numerical outputs retain units and chronology. Full
CSV outputs include forecasts, features, annual metrics, PCA scores, states,
anomaly scores/probes, SHAP, permutation importance and partial dependence.
The saved notebook contains 12 executed code cells and ten figures; HTML can
be read without a Python kernel. Inputs and the daily schedule are unchanged.

See [verification](verification_m7_2026-11-16.md) for 362 passing cumulative tests
(48 new), 94 numerical checks, hosted verification and delivery details.
M7's requested research work is complete; low predictive performance and the
anomaly detector's weaknesses are recorded findings. M8 validation/monitoring,
M9 exception workflows, M10 credit and final API/dashboard remain future work.

## Primary references

- [scikit-learn chronological splitting](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html): why temporal order matters; this project uses explicit date partitions.
- [PCA](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html) and [Isolation Forest](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html): estimator and score conventions.
- [Permutation importance](https://scikit-learn.org/stable/modules/permutation_importance) and [partial dependence](https://scikit-learn.org/stable/modules/partial_dependence.html): inspection methods and correlated-feature caveats; this project's permutation is explicitly blocked.
- [XGBoost prediction](https://xgboost.readthedocs.io/en/stable/prediction.html) and [Python API](https://xgboost.readthedocs.io/en/stable/python/python_api.html): native contribution predictions and raw-output additivity.
- [LightGBM regressor](https://lightgbm.readthedocs.io/en/stable/pythonapi/lightgbm.LGBMRegressor.html): estimator settings; pinned versions and deterministic settings are recorded in the code.
