# Original specification: requirement and evidence map

The original user specification is preserved byte-for-byte in [the source text](specification/original_master_specification.txt). Its SHA-256 is checked by the acceptance verifier.

This map groups the mandatory requirements into 200 traceable rows and separately lists the 20 original final-deliverable categories. Row granularity is our bookkeeping convention, not 200 equally weighted original requirements or a completion percentage.

Each requirement has implementation paths, exact pytest function selectors, a methodology document, a stated validation method and a boundary in [the machine-readable map](specification/acceptance.json). CI checks path existence, the original-source hash, execution of every mapped test, all-test success without skips, SQL rollback and M3-M10/current-repair benchmark receipts. It retains the results as `original-scope-acceptance.json` in the regression artifact.

**A passing evidence map proves traceability and successful mapped checks. It does not prove exhaustive test coverage, the suitability of every model, organizational independence or production approval.** The [calculation register](numerical_validation_register.md) explains the strength and limits of each technical reference.

Final exact-revision execution and outstanding external conditions are recorded in [the closure report](original_scope_closure_2026-11-16.md). The [Hinglish walkthrough](project_walkthrough_hinglish.md) provides worked examples and rehearsal exercises.

## M1

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| M1-01 | Retrieve public government yields | [Method](m1_data_engine.md); [implementation](../src/fi_platform/treasury.py) |
| M1-02 | Historical time-series support | [Method](m1_data_engine.md); [implementation](../src/fi_platform/treasury.py) |
| M1-03 | Automated ingestion pipeline | [Method](m1_data_engine.md); [implementation](../src/fi_platform/treasury.py) |
| M1-04 | Reproducible cleaning | [Method](m1_data_engine.md); [implementation](../src/fi_platform/treasury.py) |
| M1-05 | Data quality logs | [Method](m1_data_engine.md); [implementation](../src/fi_platform/treasury.py) |
| M1-06 | Missing observations | [Method](m1_data_engine.md); [implementation](../src/fi_platform/treasury.py) |
| M1-07 | Duplicate records | [Method](m1_data_engine.md); [implementation](../src/fi_platform/treasury.py) |
| M1-08 | Stale observations | [Method](m1_data_engine.md); [implementation](../src/fi_platform/treasury.py) |
| M1-09 | Data types and numerical ranges | [Method](m1_data_engine.md); [implementation](../src/fi_platform/treasury.py) |
| M1-10 | Relational database schema and relationships | [Method](m1_m2_closure_2026-11-15.md); [implementation](../src/fi_platform/database.py) |
| M1-11 | SELECT/INSERT/UPDATE/DELETE | [Method](m1_m2_closure_2026-11-15.md); [implementation](../src/fi_platform/database.py) |
| M1-12 | INNER and LEFT joins | [Method](m1_m2_closure_2026-11-15.md); [implementation](../src/fi_platform/database.py) |
| M1-13 | GROUP BY and HAVING | [Method](m1_m2_closure_2026-11-15.md); [implementation](../src/fi_platform/database.py) |
| M1-14 | Subqueries | [Method](m1_m2_closure_2026-11-15.md); [implementation](../src/fi_platform/database.py) |
| M1-15 | CTEs | [Method](m1_m2_closure_2026-11-15.md); [implementation](../src/fi_platform/database.py) |
| M1-16 | Window functions | [Method](m1_m2_closure_2026-11-15.md); [implementation](../src/fi_platform/database.py) |
| M1-17 | Aggregations | [Method](m1_m2_closure_2026-11-15.md); [implementation](../src/fi_platform/database.py) |
| M1-18 | Indexes and query optimization | [Method](m1_m2_closure_2026-11-15.md); [implementation](../src/fi_platform/database.py) |
| M1-19 | Document sources and limitations | [Method](history_backfill.md); [implementation](../docs/history_backfill.md) |
| M1-20 | Public or labelled synthetic data only; no employer/client data | [Method](history_backfill.md); [implementation](../docs/history_backfill.md) |

## M2

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| M2-01 | Linear interpolation | [Method](m2_yield_curves.md); [implementation](../src/fi_platform/curves/models.py) |
| M2-02 | Cubic spline interpolation | [Method](m2_yield_curves.md); [implementation](../src/fi_platform/curves/models.py) |
| M2-03 | Nelson-Siegel | [Method](m2_yield_curves.md); [implementation](../src/fi_platform/curves/models.py) |
| M2-04 | Nelson-Siegel-Svensson | [Method](m2_yield_curves.md); [implementation](../src/fi_platform/curves/models.py) |
| M2-05 | Compare curve methods | [Method](m2_yield_curves.md); [implementation](../src/fi_platform/curves/models.py) |
| M2-06 | Investigate suitable instrument bootstrapping | [Method](m2_yield_curves.md); [implementation](../src/fi_platform/curves/models.py) |
| M2-07 | Zero-coupon and spot yields | [Method](m2_yield_curves.md); [implementation](../src/fi_platform/curves/models.py) |
| M2-08 | Discount factors | [Method](m2_yield_curves.md); [implementation](../src/fi_platform/curves/models.py) |
| M2-09 | Forward rates | [Method](m2_yield_curves.md); [implementation](../src/fi_platform/curves/models.py) |
| M2-10 | Par yields | [Method](m2_yield_curves.md); [implementation](../src/fi_platform/curves/models.py) |
| M2-11 | Explain mathematics, assumptions and limitations | [Method](m2_yield_curves.md); [implementation](../docs/m2_yield_curves.md) |
| M2-12 | Do not equate Treasury interpolation with arbitrage-free OIS/swap calibration | [Method](m2_yield_curves.md); [implementation](../docs/m2_yield_curves.md) |

## M3

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| M3-01 | Bond cash-flow generation | [Method](m3_pricing.md); [implementation](../src/fi_platform/pricing/bonds.py) |
| M3-02 | Zero-coupon bond pricing | [Method](m3_pricing.md); [implementation](../src/fi_platform/pricing/bonds.py) |
| M3-03 | Coupon bond pricing | [Method](m3_pricing.md); [implementation](../src/fi_platform/pricing/bonds.py) |
| M3-04 | Clean price | [Method](m3_pricing.md); [implementation](../src/fi_platform/pricing/bonds.py) |
| M3-05 | Dirty price | [Method](m3_pricing.md); [implementation](../src/fi_platform/pricing/bonds.py) |
| M3-06 | Accrued interest | [Method](m3_pricing.md); [implementation](../src/fi_platform/pricing/bonds.py) |
| M3-07 | Yield to maturity | [Method](m3_pricing.md); [implementation](../src/fi_platform/pricing/bonds.py) |
| M3-08 | Discount factors | [Method](m3_pricing.md); [implementation](../src/fi_platform/pricing/bonds.py) |
| M3-09 | Basic fixed-for-floating swap valuation | [Method](m3_pricing.md); [implementation](../src/fi_platform/pricing/bonds.py) |
| M3-10 | Independent numerical/library benchmarks | [Method](m3_pricing.md); [implementation](../src/fi_platform/pricing/bonds.py) |
| M3-11 | Edge-case testing | [Method](m3_pricing.md); [implementation](../src/fi_platform/pricing/bonds.py) |

## M4

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| M4-01 | Macaulay duration | [Method](m4_interest_rate_risk.md); [implementation](../src/fi_platform/risk/bonds.py) |
| M4-02 | Modified duration | [Method](m4_interest_rate_risk.md); [implementation](../src/fi_platform/risk/bonds.py) |
| M4-03 | Convexity | [Method](m4_interest_rate_risk.md); [implementation](../src/fi_platform/risk/bonds.py) |
| M4-04 | DV01/PV01 | [Method](m4_interest_rate_risk.md); [implementation](../src/fi_platform/risk/bonds.py) |
| M4-05 | Key Rate Duration | [Method](m4_interest_rate_risk.md); [implementation](../src/fi_platform/risk/bonds.py) |
| M4-06 | Parallel shifts | [Method](m4_interest_rate_risk.md); [implementation](../src/fi_platform/risk/bonds.py) |
| M4-07 | Steepener scenarios | [Method](m4_interest_rate_risk.md); [implementation](../src/fi_platform/risk/bonds.py) |
| M4-08 | Flattener scenarios | [Method](m4_interest_rate_risk.md); [implementation](../src/fi_platform/risk/bonds.py) |
| M4-09 | Portfolio sensitivities | [Method](m4_interest_rate_risk.md); [implementation](../src/fi_platform/risk/bonds.py) |
| M4-10 | Analytical versus finite differences | [Method](m4_interest_rate_risk.md); [implementation](../src/fi_platform/risk/bonds.py) |
| M4-11 | Mathematical interpretation | [Method](m4_interest_rate_risk.md); [implementation](../src/fi_platform/risk/bonds.py) |

## M5

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| M5-01 | Historical VaR | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-02 | Parametric VaR | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-03 | Monte Carlo VaR | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-04 | Expected Shortfall | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-05 | Historical stress | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-06 | Hypothetical stress | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-07 | Portfolio aggregation | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-08 | Backtesting | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-09 | Confidence levels | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-10 | Holding-period assumptions | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-11 | Distribution assumptions | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-12 | Rolling estimates | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-13 | Exception analysis | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-14 | Model comparison | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |
| M5-15 | Statistical interpretation and limitations | [Method](m5_market_risk.md); [implementation](../src/fi_platform/market_risk/metrics.py) |

## M6

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| M6-01 | Descriptive statistics | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/diagnostics.py) |
| M6-02 | Correlation | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/diagnostics.py) |
| M6-03 | Covariance | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/diagnostics.py) |
| M6-04 | Linear regression | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/diagnostics.py) |
| M6-05 | Logistic regression | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/diagnostics.py) |
| M6-06 | Hypothesis testing | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/diagnostics.py) |
| M6-07 | Confidence intervals | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/diagnostics.py) |
| M6-08 | Stationarity ADF and KPSS | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/diagnostics.py) |
| M6-09 | Autocorrelation and partial autocorrelation | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/diagnostics.py) |
| M6-10 | AR models | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/models.py) |
| M6-11 | MA models | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/models.py) |
| M6-12 | ARIMA | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/models.py) |
| M6-13 | GARCH | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/models.py) |
| M6-14 | Rolling volatility | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/models.py) |
| M6-15 | Forecast evaluation | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/models.py) |
| M6-16 | Defined financial targets | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/models.py) |
| M6-17 | Time-aware splits | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/models.py) |
| M6-18 | No future-data leakage | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/models.py) |
| M6-19 | Out-of-sample metrics | [Method](m6_statistics_time_series.md); [implementation](../src/fi_platform/timeseries/models.py) |

## M7

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| M7-01 | Linear Regression | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/models.py) |
| M7-02 | Logistic Regression | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/models.py) |
| M7-03 | Decision Trees | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/models.py) |
| M7-04 | Random Forest | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/models.py) |
| M7-05 | XGBoost | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/models.py) |
| M7-06 | LightGBM | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/models.py) |
| M7-07 | K-Means | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |
| M7-08 | PCA | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |
| M7-09 | Isolation Forest | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |
| M7-10 | Compare traditional and ML anomaly methods | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |
| M7-11 | Precision | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |
| M7-12 | Recall | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |
| M7-13 | F1 | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |
| M7-14 | False-positive and false-negative rates | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |
| M7-15 | Stability | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |
| M7-16 | Out-of-sample performance | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |
| M7-17 | Feature importance | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |
| M7-18 | SHAP | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |
| M7-19 | Partial dependence where appropriate | [Method](m7_machine_learning.md); [implementation](../src/fi_platform/ml/unsupervised.py) |

## M8

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| M8-01 | Model objective | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-02 | Conceptual framework | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-03 | Mathematical assumptions | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-04 | Data selection | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-05 | Feature engineering | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-06 | Parameter estimation | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-07 | Calibration | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-08 | Implementation and outputs | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-09 | Conceptual soundness | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-10 | Independent benchmark implementation | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-11 | Numerical verification | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-12 | Sensitivity | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-13 | Stability | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-14 | Out-of-sample validation | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-15 | Backtesting | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-16 | Residual diagnostics | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-17 | Overfitting assessment | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-18 | Leakage detection | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-19 | Limitations | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-20 | Explainability | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/service.py) |
| M8-21 | Data drift | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/monitoring.py) |
| M8-22 | Concept drift diagnostics | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/monitoring.py) |
| M8-23 | Performance deterioration | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/monitoring.py) |
| M8-24 | Parameter stability | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/monitoring.py) |
| M8-25 | Exception thresholds | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/monitoring.py) |
| M8-26 | Monitoring reports | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/monitoring.py) |
| M8-27 | Validation report template: purpose/method/data/assumptions/tests/findings/limitations/recommendations | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/monitoring.py) |
| M8-28 | Distinguish validation from development | [Method](m8_model_validation.md); [implementation](../src/fi_platform/validation/monitoring.py) |

## M9

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| M9-01 | Day-over-day moves | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/detector.py) |
| M9-02 | Z-score breaches | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/detector.py) |
| M9-03 | Abnormal yield changes | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/detector.py) |
| M9-04 | Curve slopes | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/detector.py) |
| M9-05 | Missing observations | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/detector.py) |
| M9-06 | Stale data | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/detector.py) |
| M9-07 | Duplicates | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/detector.py) |
| M9-08 | Maturity-wise inconsistency | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/detector.py) |
| M9-09 | Configurable thresholds | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/detector.py) |
| M9-10 | Controlled synthetic tests | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/detector.py) |
| M9-11 | Exception instrument/tenor | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/ledger.py) |
| M9-12 | Previous/current values | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/ledger.py) |
| M9-13 | Absolute/standardized change | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/ledger.py) |
| M9-14 | Threshold/category/timestamp | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/ledger.py) |
| M9-15 | Investigation status and history | [Method](m9_exception_monitoring.md); [implementation](../src/fi_platform/exceptions/ledger.py) |

## M10

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| M10-01 | PD | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-02 | LGD | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-03 | EAD | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-04 | Expected Loss | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-05 | Logistic scorecard | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-06 | Credit classification | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-07 | Rating migration | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-08 | ROC-AUC | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-09 | Gini | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-10 | KS | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-11 | Calibration | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-12 | Backtesting | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-13 | Class imbalance and assumptions | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |
| M10-14 | Labelled public/synthetic data and limitations | [Method](m10_credit_risk.md); [implementation](../src/fi_platform/credit/scorecard.py) |

## APP

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| APP-01 | Market history/data quality/curve visualization | [Method](application.md); [implementation](../src/fi_platform/application/dashboard.py) |
| APP-02 | Bond and YTM calculators | [Method](application.md); [implementation](../src/fi_platform/application/dashboard.py) |
| APP-03 | Discount factors and forwards | [Method](application.md); [implementation](../src/fi_platform/application/dashboard.py) |
| APP-04 | Duration/convexity/DV01/key-rate charts | [Method](application.md); [implementation](../src/fi_platform/application/dashboard.py) |
| APP-05 | VaR/ES/stress controls | [Method](application.md); [implementation](../src/fi_platform/application/dashboard.py) |
| APP-06 | Volatility/correlation/time-series/forecast evaluation | [Method](application.md); [implementation](../src/fi_platform/application/dashboard.py) |
| APP-07 | Anomaly/model comparison/importance/SHAP | [Method](application.md); [implementation](../src/fi_platform/application/dashboard.py) |
| APP-08 | Benchmarks/validation/stability/performance monitoring | [Method](application.md); [implementation](../src/fi_platform/application/dashboard.py) |
| APP-09 | Exception table/history/configurable thresholds | [Method](application.md); [implementation](../src/fi_platform/application/dashboard.py) |
| APP-10 | Export reports and results | [Method](application.md); [implementation](../src/fi_platform/application/dashboard.py) |
| APP-11 | Professional navigable interface | [Method](application.md); [implementation](../src/fi_platform/application/dashboard.py) |
| APP-12 | API layer and integrated provenance | [Method](application.md); [implementation](../src/fi_platform/application/dashboard.py) |

## ENG

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| ENG-01 | Separate ingestion/processing/database/analytics/models/validation/API/UI/testing/docs | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-02 | Appropriate OOP and reusable functions | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-03 | Type hints | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-04 | Exception handling | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-05 | Logging | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-06 | Separate configuration | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-07 | Input validation | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-08 | Unit tests | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-09 | Integration tests | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-10 | Git version control | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-11 | Documented dependencies | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-12 | Reproducible setup | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-13 | Docker | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-14 | Basic CI | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-15 | Performance checks | [Method](technical_report.md); [implementation](../docs/architecture.md) |
| ENG-16 | Data consistency and numerical integration | [Method](technical_report.md); [implementation](../docs/architecture.md) |

## QUANT

| ID | Original requirement | Methodology / implementation |
|---|---|---|
| QUANT-01 | Mathematics and notation | [Method](numerical_validation_register.md); [implementation](../docs/numerical_validation_register.md) |
| QUANT-02 | Assumptions | [Method](numerical_validation_register.md); [implementation](../docs/numerical_validation_register.md) |
| QUANT-03 | Numerical methods | [Method](numerical_validation_register.md); [implementation](../docs/numerical_validation_register.md) |
| QUANT-04 | Independent technical validation | [Method](numerical_validation_register.md); [implementation](../docs/numerical_validation_register.md) |
| QUANT-05 | Edge cases | [Method](numerical_validation_register.md); [implementation](../docs/numerical_validation_register.md) |
| QUANT-06 | Limitations | [Method](numerical_validation_register.md); [implementation](../docs/numerical_validation_register.md) |
| QUANT-07 | Compounding/day-count/payment frequency/annualization/yield/discount conventions | [Method](numerical_validation_register.md); [implementation](../docs/numerical_validation_register.md) |
| QUANT-08 | No fabricated empirical performance | [Method](numerical_validation_register.md); [implementation](../docs/numerical_validation_register.md) |

## Original final deliverables

| ID | Deliverable | Evidence |
|---|---|---|
| D01 | Complete Python source | [src/fi_platform/__init__.py](../src/fi_platform/__init__.py) |
| D02 | SQL schema | [sql/schema.sql](../sql/schema.sql) |
| D03 | Ingestion pipeline | [src/fi_platform/pipeline.py](../src/fi_platform/pipeline.py) |
| D04 | Pricing engine | [src/fi_platform/pricing/bonds.py](../src/fi_platform/pricing/bonds.py) |
| D05 | Interest-rate risk | [src/fi_platform/risk/bonds.py](../src/fi_platform/risk/bonds.py) |
| D06 | Market risk | [src/fi_platform/market_risk/service.py](../src/fi_platform/market_risk/service.py) |
| D07 | Statistical/time-series models | [src/fi_platform/timeseries/models.py](../src/fi_platform/timeseries/models.py) |
| D08 | ML implementations | [src/fi_platform/ml/models.py](../src/fi_platform/ml/models.py) |
| D09 | Validation framework | [src/fi_platform/validation/service.py](../src/fi_platform/validation/service.py) |
| D10 | Credit extension | [src/fi_platform/credit/service.py](../src/fi_platform/credit/service.py) |
| D11 | Interactive dashboard | [src/fi_platform/application/dashboard.py](../src/fi_platform/application/dashboard.py) |
| D12 | API | [src/fi_platform/application/api.py](../src/fi_platform/application/api.py) |
| D13 | Unit/integration tests | [tests/test_application.py](../tests/test_application.py) |
| D14 | Docker configuration | [compose.app.yaml](../compose.app.yaml) |
| D15 | GitHub README | [README.md](../README.md) |
| D16 | Architecture diagram | [docs/architecture.md](../docs/architecture.md) |
| D17 | Mathematical methodology | [docs/numerical_validation_register.md](../docs/numerical_validation_register.md) |
| D18 | Validation report | [artifacts/remediation_v2/validation/validation_report.md](../artifacts/remediation_v2/validation/validation_report.md) |
| D19 | Technical project report | [docs/technical_report.md](../docs/technical_report.md) |
| D20 | Demo data and reproducible instructions | [docs/application.md](../docs/application.md) |

Presence is checked for these categories; execution is assessed through their associated requirement tests and hosted jobs. Source, tests, datasets and diagrams are different types of evidence.

## Workflow and scope boundaries

- Architecture/planning is preserved in `docs/deliveries/Fixed_Income_Platform_Phase_1_Plan_2026-11-12.md`; milestone reports record sequential development. The acceptance map does not manufacture a new user approval.
- Integration/QA uses the full regression, actual PostgreSQL, numerical benchmarks, fresh-kernel notebooks and private HTTP/container checks.
- README, installation, architecture, mathematics, validation, technical reporting, limitations and interview questions are supplied. Personal understanding still requires the owner to perform the walkthrough.
- Hosted ingestion is configured for 13:00 IST every day. Only an actual GitHub `schedule` event closes OPS-01; a successful manual run cannot.
- The original Codespace upgrade and branch protection were later operational additions. Their blockers are recorded separately, not inflated into missing core modules.
- Optional deep learning, enterprise SSO/HA, profitable forecasts, real borrower data and automatic closure of all public exceptions are not mandatory original deliverables.
- A separately implemented numerical reference is distinguished from organizationally independent human review. The latter is not claimed.
