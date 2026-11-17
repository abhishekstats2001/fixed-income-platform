# 12. Walk-forward forecasting and separate credit calibration

## 1. Intuition

Ek successful year se model reliable prove nahi hota. We repeatedly fit on older
observations, calibrate probabilities on a later but still available block, and
score the next block. The decision is whether a complex challenger consistently
earns promotion over a simple baseline, not which model wins one attractive chart.

## 2. Assumptions

Treasury features are observed par-yield changes, not traded returns or zero rates.
Forecasts are made after the origin observation is available. The joint ARIMA,
GARCH and ML study has a one-observation horizon. Publication-time intraday latency
is not modeled. Historical 2024–2025 outcomes were already examined in this project;
these are retrospective chronological checks, not a newly untouched holdout.
Credit borrowers, defaults, recoveries and migrations are synthetic.

## 3. Equations and notation

Let o_i be feature availability and t_i label maturity. Training labels must obey
`t_i <= first_calibration_origin`; calibration labels must obey
`t_i <= first_evaluation_origin`. Labels overlapping either boundary are purged.
An h-observation target is `y_i(h) = sum(y_i, ..., y_(i+h-1))`; its maturity is the
last actual observed target date, not origin plus h calendar days.

Mean loss is `(y-p)^2`, reported also as RMSE and MAE. Direction loss is
`-u log(p) -(1-u) log(1-p)` with `u = 1[y>0]`; Brier is `(u-p)^2`.
Variance loss is `log(v)+y^2/v`, where squared changes proxy the conditional second
moment. Sigmoid calibration is `p_cal = sigmoid(a+b*logit(p_raw))`, with positive
slope and declared parameter bounds. Endpoint probabilities are clipped to
`[1e-8, 1-1e-8]` for calibration logits; scoring uses its separate machine-epsilon
log-loss convention. Both choices are explicit implementation contracts.

## 4. Derivation and policy

Weight each fold loss by its observation count. Relative improvement is
`(baseline_loss - candidate_loss)/max(abs(baseline_loss),1e-12)`; absolute baseline
loss in the denominator also handles a negative QLIKE. Promotion requires every
fold, at least 1% pooled improvement, wins in at least two of three validation
folds, and no fold deteriorating more than 10%. Within the declared near-tie band,
prefer lower complexity and then lexical model name. If no challenger qualifies,
use the explicitly declared baseline. A selected model that fails a later refit
has a failed result; it is never silently substituted after observing test loss.

## 5. Implementation map

- `timeseries/walk_forward.py`: shared expanding/rolling folds and maturity purge.
- `ml/walk_forward.py`: M6 statistics and M7 ML, train-only transformations,
  disjoint probability calibration, refits, scores, diagnostics and failures.
- `ml/promotion.py`: validation-only promotion and deterministic ties.
- `validation/walk_forward.py`: separate linear/tree/Kalman scoring arithmetic.
- `credit/temporal.py`: mature, disjoint C-selection and calibration cohorts.
- `config/walk_forward/study.json`: frozen dates, horizon, seeds and policy inputs.

Existing M6/M7/raw-v1 evidence is preserved. Phase 5 uses `bp-8dp-v2` exclusively.

## 6. Calibration and estimation

Validation blocks are 2018–2019, 2020–2021 and 2022–2023. Each has expanding
training with at least 1,000 rows and the preceding 126 observations reserved for
probability calibration. Candidate settings are fixed before this run; there is
no test early stopping. The chosen model identity is frozen before 2024.
Parameters and calibrators refit before each 2024 and 2025 block: mature 2024
history may enter the 2025 fit. This is prequential evaluation, not a single
parameter vector frozen for two years. AR/GARCH states update using observed past
values within a block; fitted parameters do not.

Credit fits WoE bins and all logistic candidates on 2016–2019. January–June 2021
selects C, July–December 2021 fits the sigmoid, and a fixed 0.10 threshold replaces
F1 threshold tuning. Both validation cohorts mature before the 2022-12-31 freeze.
This is retrospective cohort separation: selection outcomes need not have matured
before the calibration cohort originated, because all base candidates were fitted
before either cohort and the final test begins only after the freeze. It is not
a claim of prospective calibrated deployment during 2021.

## 7. Validation evidence

`tests/test_walk_forward.py` checks expanding/rolling windows, actual information
times at horizons 1/5/10, failures, future-target mutation, every ML scoring adapter,
every ARIMA filter adapter, credit label isolation, financial identities and UI/API.
`scripts/verify_walk_forward.py` reruns the complete study, recalculates each loss
from CSV predictions, reconstructs promotion, validates selected cards/references,
and compares losses across platforms within a declared 0.1% relative tolerance
(denominator floored at one). It also checks the authenticated report route.
Technical references share fitted model parameters or state representations; they
are not independent optimizer validation or organizational approval.

## 8. Numerical example and results

All three targets retained their declared baseline: zero change, training up-rate
and rolling 60-observation variance. Complex candidates remain visible challengers.
This is a valid negative research result, not an implementation failure. No claimed
trading alpha follows from any candidate ranking.

On 3,840 retrospective synthetic credit test rows, calibrated log loss is about
0.248714 versus 0.273613 for frozen training prevalence. ROC-AUC is about 0.724917.
Calibration slightly improves raw log loss (about 0.248767), but worsens Brier
(about 0.067254 versus 0.067156). Mean PD is about 6.11% versus 7.68% observed
default frequency. The mismatch remains; the test set is not used to repair it.

## 9. Visual interpretation

Notebook `14_Phase5_Walk_Forward.ipynb` shows fold chronology, mean/direction/variance
losses, promotion gains, feature/seed stability and synthetic credit calibration.
The dashboard's **Walk-forward research** workspace provides target and candidate
selectors, policy decisions, exact date boundaries, numerical checks and credit
comparisons. SHAP, permutation and partial-dependence results describe the fixed
`xgboost_d2` challenger, not a promoted trading model. They are noncausal and use
at most 128 evaluation rows per fold for bounded explanation cost.

## 10. Sensitivities and failure cases

Expanding versus rolling windows change the information set; the archived main
study is expanding, while rolling and overlapping-label purging have synthetic
tests. Multi-step statistical forecast generation is explicitly rejected; the
generic horizon helper supports direct-target overlap tests, not a claim of full
multi-horizon GARCH/ARIMA inference. Forest seed sensitivity uses two fixed seeds
on every fold and target; it is not an exhaustive random-seed confidence interval.
Training-only volatility thresholds define descriptive high/low regimes.
Single-class or immature calibration data fail explicitly.

## 11. Limitations and governance

No production forecast promotion, live trades, borrower fairness certification,
enterprise risk approval or external independent review is supplied. Adaptive
research after examining these results would require new evaluation evidence.
Calibration block metrics are fitting diagnostics; final chronological metrics
remain retrospective. The separate legacy Credit risk calculator retains its
versioned original card; this new temporal card is research evidence, not silently
substituted into an older scoring contract. Saved dashboard reports do not launch
an expensive fit on every browser click.

## 12. Interview walkthrough

Start with the problem: one split does not establish robustness. Show the config,
one fold's availability inequalities, a mutation test, promotion thresholds and
the negative result. Explain why choosing the baseline is preferable to claiming
unsupported model value. Then show credit selection/calibration separation and
why lower log loss does not imply every calibration metric improved. Finish with
the versioned report, all selected-model reference coverage and the exact limits
of the research claim. Phase 6 will consolidate the upgrade-wide evidence and
learning acceptance; this chapter supplies the Phase 5 material now.
