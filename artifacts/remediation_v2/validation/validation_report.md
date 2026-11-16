# Model validation report - M8

Execution status: completed. Research disposition: research_only_with_restrictions.

Separate reference code provides technical challenge. The same project/developer supplies both roles; no external independent validator or human approval is claimed.

## Model purpose and development records

### M7-MEAN-LGB7

- **Objective:** Forecast next observed 10Y Treasury par-yield change in bp.
- **Conceptual Framework:** Fixed pre-test fit using six causal features; validation chooses model identity. Boosted numerical regression trees.
- **Mathematical Assumptions:** Archived observations represent the declared research sample; temporal relationships may shift. Squared-error objective; no causal or economic-return interpretation.
- **Data Selection:** Audited public Treasury ten-tenor archive; study 2011-2025. Train to 2022, validation 2023, test 2024-2025.
- **Feature Engineering:** Previous first/second/fifth changes, previous 10Y level, previous 10Y-2Y slope and previous 20-change sample volatility; no target-date inputs. Apply bp-8dp-v2 precision before training and prediction.
- **Parameter Estimation:** M7 estimator implementation; fit train for validation, refit train+validation for final evaluation. Separate validator QR/Newton/tree traversal challenge.
- **Calibration:** Frozen M7 validation identity; no M8 model reselection. Monitoring policy is a retrospective research policy, not historically approved thresholds.
- **Implementation:** src/fi_platform/ml/models.py; separate references in src/fi_platform/validation/reference.py
- **Outputs:** Dated predictions, target-specific loss, numerical comparisons, sensitivities, residuals, findings and monitoring signals.
- **Intended Use:** Reproducible model-risk research and education.
- **Prohibited Use:** Live trading, regulatory capital, production risk approval or unreviewed automatic model replacement.
- **Limitations:** M6/M7 already examined final period; not project-wide pristine holdout. Archived revisions are not point-in-time data. Historical empirical findings do not establish prospective suitability.
- **Development Role:** development implementation
- **Validation Role:** separate technical challenge within the same project

### M7-MEAN-OLS

- **Objective:** Forecast next observed 10Y Treasury par-yield change in bp.
- **Conceptual Framework:** Fixed pre-test fit using six causal features; validation chooses model identity. Linear conditional association.
- **Mathematical Assumptions:** Archived observations represent the declared research sample; temporal relationships may shift. Squared-error objective; no causal or economic-return interpretation.
- **Data Selection:** Audited public Treasury ten-tenor archive; study 2011-2025. Train to 2022, validation 2023, test 2024-2025.
- **Feature Engineering:** Previous first/second/fifth changes, previous 10Y level, previous 10Y-2Y slope and previous 20-change sample volatility; no target-date inputs. Apply bp-8dp-v2 precision before training and prediction.
- **Parameter Estimation:** M7 estimator implementation; fit train for validation, refit train+validation for final evaluation. Separate validator QR/Newton/tree traversal challenge.
- **Calibration:** Frozen M7 validation identity; no M8 model reselection. Monitoring policy is a retrospective research policy, not historically approved thresholds.
- **Implementation:** src/fi_platform/ml/models.py; separate references in src/fi_platform/validation/reference.py
- **Outputs:** Dated predictions, target-specific loss, numerical comparisons, sensitivities, residuals, findings and monitoring signals.
- **Intended Use:** Reproducible model-risk research and education.
- **Prohibited Use:** Live trading, regulatory capital, production risk approval or unreviewed automatic model replacement.
- **Limitations:** M6/M7 already examined final period; not project-wide pristine holdout. Archived revisions are not point-in-time data. Historical empirical findings do not establish prospective suitability.
- **Development Role:** development implementation
- **Validation Role:** separate technical challenge within the same project

### M7-DIRECTION-LOGIT

- **Objective:** Estimate probability of next positive 10Y change; ties not-up.
- **Conceptual Framework:** Fixed pre-test fit using six causal features; validation chooses model identity. Logistic link and Bernoulli probability.
- **Mathematical Assumptions:** Archived observations represent the declared research sample; temporal relationships may shift. Probability calibration is sample-dependent; unpenalized finite fit required.
- **Data Selection:** Audited public Treasury ten-tenor archive; study 2011-2025. Train to 2022, validation 2023, test 2024-2025.
- **Feature Engineering:** Previous first/second/fifth changes, previous 10Y level, previous 10Y-2Y slope and previous 20-change sample volatility; no target-date inputs. Apply bp-8dp-v2 precision before training and prediction.
- **Parameter Estimation:** M7 estimator implementation; fit train for validation, refit train+validation for final evaluation. Separate validator QR/Newton/tree traversal challenge.
- **Calibration:** Frozen M7 validation identity; no M8 model reselection. Monitoring policy is a retrospective research policy, not historically approved thresholds.
- **Implementation:** src/fi_platform/ml/models.py; separate references in src/fi_platform/validation/reference.py
- **Outputs:** Dated predictions, target-specific loss, numerical comparisons, sensitivities, residuals, findings and monitoring signals.
- **Intended Use:** Reproducible model-risk research and education.
- **Prohibited Use:** Live trading, regulatory capital, production risk approval or unreviewed automatic model replacement.
- **Limitations:** M6/M7 already examined final period; not project-wide pristine holdout. Archived revisions are not point-in-time data. Historical empirical findings do not establish prospective suitability.
- **Development Role:** development implementation
- **Validation Role:** separate technical challenge within the same project

### M7-VARIANCE-OLS

- **Objective:** Forecast next squared 10Y change in bp^2 as noisy second-moment proxy.
- **Conceptual Framework:** Fixed pre-test fit using six causal features; validation chooses model identity. Linear conditional association.
- **Mathematical Assumptions:** Archived observations represent the declared research sample; temporal relationships may shift. Squared change approximates variance only for negligible conditional mean; prediction floor 0.01 bp^2.
- **Data Selection:** Audited public Treasury ten-tenor archive; study 2011-2025. Train to 2022, validation 2023, test 2024-2025.
- **Feature Engineering:** Previous first/second/fifth changes, previous 10Y level, previous 10Y-2Y slope and previous 20-change sample volatility; no target-date inputs. Apply bp-8dp-v2 precision before training and prediction.
- **Parameter Estimation:** M7 estimator implementation; fit train for validation, refit train+validation for final evaluation. Separate validator QR/Newton/tree traversal challenge.
- **Calibration:** Frozen M7 validation identity; no M8 model reselection. Monitoring policy is a retrospective research policy, not historically approved thresholds.
- **Implementation:** src/fi_platform/ml/models.py; separate references in src/fi_platform/validation/reference.py
- **Outputs:** Dated predictions, target-specific loss, numerical comparisons, sensitivities, residuals, findings and monitoring signals.
- **Intended Use:** Reproducible model-risk research and education.
- **Prohibited Use:** Live trading, regulatory capital, production risk approval or unreviewed automatic model replacement.
- **Limitations:** M6/M7 already examined final period; not project-wide pristine holdout. Archived revisions are not point-in-time data. Historical empirical findings do not establish prospective suitability.
- **Development Role:** development implementation
- **Validation Role:** separate technical challenge within the same project

### M7-MEAN-XGBOOST_D3

- **Objective:** Forecast next observed 10Y Treasury par-yield change in bp.
- **Conceptual Framework:** Frozen validation-selected xgboost_d3 with versioned causal features.
- **Mathematical Assumptions:** Archived observations represent the declared research sample; temporal relationships may shift. Squared-error objective; no causal or economic-return interpretation.
- **Data Selection:** Audited public Treasury ten-tenor archive; study 2011-2025. Train to 2022, validation 2023, test 2024-2025.
- **Feature Engineering:** Previous first/second/fifth changes, previous 10Y level, previous 10Y-2Y slope and previous 20-change sample volatility; no target-date inputs. Apply bp-8dp-v2 precision before training and prediction.
- **Parameter Estimation:** Train/validation selection; frozen final refit. Separate exported-tree traversal.
- **Calibration:** Frozen M7 validation identity; no M8 model reselection. Monitoring policy is a retrospective research policy, not historically approved thresholds.
- **Implementation:** src/fi_platform/ml/models.py; separate references in src/fi_platform/validation/reference.py
- **Outputs:** Dated predictions, target-specific loss, numerical comparisons, sensitivities, residuals, findings and monitoring signals.
- **Intended Use:** Reproducible model-risk research and education.
- **Prohibited Use:** Live trading, regulatory capital, production risk approval or unreviewed automatic model replacement.
- **Limitations:** M6/M7 already examined final period; not project-wide pristine holdout. Archived revisions are not point-in-time data. Historical empirical findings do not establish prospective suitability.
- **Development Role:** development implementation
- **Validation Role:** separate technical challenge within the same project

## Testing methodology

Separate QR/Newton equations, independent raw-history feature reconstruction and exported-tree traversal challenge development predictions. Shared libraries/data and same project ownership remain; this is technical validation, not an external independent signoff.

## Numerical verification

| Check | Error | Tolerance | Status |
|---|---:|---:|---|
| separate_feature_builder | 0 | 1e-08 | pass |
| separate_target_builder | 0 | 1e-08 | pass |
| forecast_chronology | 0 | 0 | pass |
| development_reproduction | 0 | 1e-05 | pass |
| independent_prediction | 0 | 1e-05 | pass |
| independent_loss | 0 | 1e-08 | pass |
| development_reproduction | 0 | 1e-05 | pass |
| independent_prediction | 2.88658e-15 | 1e-05 | pass |
| independent_loss | 0 | 1e-08 | pass |
| development_reproduction | 0 | 1e-05 | pass |
| independent_prediction | 2.96573e-10 | 1e-05 | pass |
| independent_loss | 0 | 1e-08 | pass |
| development_reproduction | 0 | 1e-05 | pass |
| independent_prediction | 6.39488e-14 | 1e-05 | pass |
| independent_loss | 0 | 1e-08 | pass |
| development_reproduction | 0 | 1e-05 | pass |
| independent_prediction | 0 | 1e-05 | pass |
| independent_loss | 0 | 1e-08 | pass |

## Validation findings and recommendations

- **M8-982dd3bc1789 / high / M7-MEAN-LGB7**: Final evaluation underperforms its declared baseline.
  Evidence: outcomes.csv. Recommendation: Retain research-only use; require prospective evidence before deployment.
- **M8-3ffab14190bb / high / M7-DIRECTION-LOGIT**: Final evaluation underperforms its declared baseline.
  Evidence: outcomes.csv. Recommendation: Retain research-only use; require prospective evidence before deployment.
- **M8-d7f0443996aa / high / M7-VARIANCE-OLS**: Final evaluation underperforms its declared baseline.
  Evidence: outcomes.csv. Recommendation: Retain research-only use; require prospective evidence before deployment.
- **M8-fea5248602ec / high / M7-MEAN-XGBOOST_D3**: Final evaluation underperforms its declared baseline.
  Evidence: outcomes.csv. Recommendation: Retain research-only use; require prospective evidence before deployment.
- **M8-95a0ec19aa36 / medium / M7-MEAN-LGB7**: Historical surveillance triggers one or more configured review signals.
  Evidence: monitoring.csv; drift.csv. Recommendation: Review flagged windows; do not confuse covariate drift with proven concept drift or automatically replace the model.
- **M8-85c5f16114cf / medium / M7-MEAN-OLS**: Historical surveillance triggers one or more configured review signals.
  Evidence: monitoring.csv; drift.csv. Recommendation: Review flagged windows; do not confuse covariate drift with proven concept drift or automatically replace the model.
- **M8-41d912542c5f / medium / M7-DIRECTION-LOGIT**: Historical surveillance triggers one or more configured review signals.
  Evidence: monitoring.csv; drift.csv. Recommendation: Review flagged windows; do not confuse covariate drift with proven concept drift or automatically replace the model.
- **M8-2739861d9fbf / medium / M7-VARIANCE-OLS**: Historical surveillance triggers one or more configured review signals.
  Evidence: monitoring.csv; drift.csv. Recommendation: Review flagged windows; do not confuse covariate drift with proven concept drift or automatically replace the model.
- **M8-1b51133232db / medium / M7-MEAN-XGBOOST_D3**: Historical surveillance triggers one or more configured review signals.
  Evidence: monitoring.csv; drift.csv. Recommendation: Review flagged windows; do not confuse covariate drift with proven concept drift or automatically replace the model.
- **M8-9e420d68ecfb / high / framework**: Technical code separation does not establish organizational independence.
  Evidence: registry; evidence hashes; M7 protocol. Recommendation: Retain research restriction; an actual deployment requires a separate independent review and prospective evidence.
- **M8-2d56c231b0fa / high / framework**: Archived data is not point-in-time revision history.
  Evidence: registry; evidence hashes; M7 protocol. Recommendation: Retain research restriction; an actual deployment requires a separate independent review and prospective evidence.
- **M8-aba75d9ac7d6 / high / framework**: M6/M7 already examined the final evaluation period.
  Evidence: registry; evidence hashes; M7 protocol. Recommendation: Retain research restriction; an actual deployment requires a separate independent review and prospective evidence.

## Monitoring

120 model/month records; thresholds and detailed signals are in monitoring.csv and report.json.
Monitoring is a historical replay, not a live alert delivery service. Insufficient-data windows are explicit.

## Limitations

- Same project/developer provides development and technical challenge; organizational independence is not established.
- Validation of four registered M7 forecasts is demonstrated; earlier curve/pricing/risk numerical evidence is retained but is not rebranded as a fresh independent full-platform review.
- Final period was previously examined; archived source vintages retain revision bias.
- PSI and effect-size thresholds are configurable research heuristics. KS and residual p-values are exploratory under dependence and repeated monitoring.
- Conditional residual-moment shifts are concept-drift proxies; input shifts and misspecification confound attribution.
- Sensitivity perturbs correlated features marginally and may create off-support combinations; coefficients/gain are not causal explanations.
- Monthly windows overlap and shadow refits are retrospective diagnostics. Historical replay does not send live notifications or change the daily ingestion schedule.
- Material findings remain recorded restrictions; software completion does not grant live approval.
