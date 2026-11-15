# M10 credit research validation report

**Synthetic data only. No live lending approval.**

Split counts: {'train': 7680, 'validation': 1920, 'test': 3840}; gap rows excluded: 3840.
Held-out ROC-AUC 0.7249174057517153, Gini 0.4498348115034305, KS 0.3459252707322321 (null means insufficient classes).
Held-out Brier 0.066746, log loss 0.246852, F1 0.261682.
Expected loss USD 2698970.59; realized synthetic loss USD 3014024.32.

## Method and validation

Train-only quantile bins with additive-smoothed default/nondefault WoE; L2 logistic PD.
Validation selects C, fits monotone sigmoid calibration and selects a fixed-grid F1 threshold.
Test outcomes never participate in fitting or selection. Twelve-month maturity gaps are explicit.
Training-default-only pooled LGD and CCF produce EAD and nominal PD x LGD x EAD loss.
The score is an exact additive good/bad-odds transformation; higher points imply lower PD.
Annual rating migration has explicit smoothing and absorbing default; longer horizons are scenarios.

## Numerical checks

- manual logistic versus sklearn: PASS.
- JSON model scoring roundtrip: PASS.
- rank-sum AUC reference: PASS.
- positive calibration preserves ranking: PASS.
- score to PD inverse: PASS.
- EL equals PD times LGD times EAD: PASS.
- stressed EL is not below base: PASS.
- absorbing default and stochastic transitions: PASS.

## Findings and recommendations

- CREDIT-01 (restriction): Synthetic cohorts only; no external borrower validation or lending suitability established.
- CREDIT-02 (restriction): LGD and CCF are pooled training estimates. Individual recovery and drawdown uncertainty is not modelled.
- CREDIT-03 (restriction): Validation selects regularization, calibration and threshold; validation metrics are not independent performance evidence.
- CREDIT-04 (restriction): Migration powers assume time-homogeneous Markov transitions and absorbing default; multi-year predictions are unvalidated scenarios.
- CREDIT-10 (observation): Held-out mean PD 6.774028% versus default rate 7.682292%; expected loss USD 2698970.59 versus realized synthetic loss USD 3014024.32. These gaps remain recorded; no test-set recalibration is performed.

Before any real use, obtain suitable governed borrower/default/recovery data, reassess target
definitions, fairness and legal requirements, validate independent vintages and stress scenarios,
and establish independent review, monitoring and deployment controls. This report supplies no such approval.

## Artifacts

See report.json for model card, exact split/freeze dates, calibration, backtests and findings;
scorecard.json for portable coefficients/bins/points settings; predictions.csv for synthetic
borrower-level outputs; and the associated CSV files for reproducible analysis.
Technical benchmark separation does not constitute organizational independence.
