# M8: model development, technical validation and monitoring

> Historical milestone methodology and results. All M1-M10 modules and the integrated application were subsequently implemented. For current original-scope acceptance, see [the evidence map](original_scope_acceptance.md). Current repaired ML/validation evidence is under `artifacts/remediation_v2/`; historical counts and future-work statements below describe the original milestone.

Release 0.10.0 implements the original M8 framework and demonstrates it on four
registered M7 forecast models. It creates complete development records, separate
reference checks, a completed validation report, findings/recommendations and
historical monitoring. M8 software completion is distinct from model suitability.
No human independent signoff, organizational independence or live approval is claimed.

## Original requirements and coverage

| Requirement | Implemented evidence |
|---|---|
| Objective, conceptual framework, mathematical assumptions | Versioned model cards in `config/validation/study.json`; conceptual assessments below |
| Data selection, feature engineering | Audited history/calendar, explicit partitions/units, independent raw-history feature reconstruction |
| Parameter estimation and calibration | Recorded M7 specifications and frozen selection; separate training, validation, final and surveillance vintages |
| Implementation and model outputs | Source paths, model/reference states, dated predictions, metrics and hashes |
| Conceptual soundness | Target/estimator/assumption assessment, prohibited uses, model-specific weaknesses and restrictions |
| Independent benchmark implementation | Separate QR OLS, Newton logistic solver and numerical JSON-tree traversal; no development estimator imports in reference module |
| Numerical verification | 15 comparisons, explicit tolerances, same-input prediction and loss reconciliation |
| Sensitivity analysis | 48 marginal feature perturbations; separate floating-point tree-boundary study |
| Stability analysis | Eight-quarter results, 96 as-of shadow refits, fixed-unit coefficient or tree-behavior comparisons |
| Out-of-sample validation and backtesting | 499 final observations per model, baseline losses, HAC loss-difference intervals, 32 quarter/model rows |
| Residual diagnostics | Error moments, ACF/PACF and Ljung-Box on appropriate target residuals |
| Overfitting assessment | Initial train/validation and pre-test-fit/final gaps with explicit regime-confounding caveats |
| Leakage detection | Forecast chronology/duplicates, checksum-bound evidence, reconstructed causal features and future-perturbation tests |
| Model limitations and explainability | Cards, findings, coefficients, split gain and sensitivity; no causal interpretation |
| Data drift | Reference-bin PSI and exploratory KS diagnostics for six features |
| Concept drift | Fixed-model conditional residual-moment shifts as explicitly limited proxies |
| Performance deterioration | Target-specific reference loss comparisons and configurable review thresholds |
| Parameter stability | 252-observation as-of shadow refits; fixed-anchor coefficient/behavior shifts |
| Exception thresholds and monitoring reports | Typed policy, minimum samples, monthly JSON/CSV reports, review flags and recorded recommendations |
| Report template | `docs/templates/model_validation_report.md` and a populated `validation_report.md` in the study artifacts |

## Registry and conceptual assessment

| Registered model | Role | Conceptual assessment |
|---|---|---|
| M7-MEAN-LGB7 | Frozen validation-selected LightGBM mean model | Squared-error regression is compatible with the declared mean target. Trees have discontinuous boundaries and weak extrapolation; final baseline underperformance limits suitability. |
| M7-MEAN-OLS | Explicit linear mean challenger | Linear associations are interpretable but do not imply economic causality. Small final improvement lacks convincing HAC evidence; it is not substituted for the frozen winner. |
| M7-DIRECTION-LOGIT | Frozen selected direction model | Bernoulli probability is appropriate for `change > 0`; ties are explicitly not-up. Calibration and log loss must be assessed; finite convergence does not establish usefulness. |
| M7-VARIANCE-OLS | Frozen selected squared-change model | Squared change is a noisy second-moment proxy, equivalent to variance only for negligible mean. Unconstrained OLS can produce negative values; the predeclared 0.01 bp-squared floor is a numerical rule, not a principled positive variance model. |

Each card contains objective, assumptions, source selection, features, parameter
estimation, calibration, implementation, output, intended/prohibited uses,
limitations and distinct development/validation role descriptions. The registry
rejects missing fields, duplicate IDs and identical role descriptions. Actual
ownership is the same project; distinct labels do not manufacture independence.

This demonstration reviews four forecasting models. Earlier M2-M7 numerical
evidence remains available but is not represented as a fresh independent review
of every curve, pricing, VaR or unsupervised model. The framework is structured
for extension through explicit reference adapters and cards; unsupported adapters
are rejected rather than silently treated as validated.

## Evidence, chronology and model vintages

The M7 development report is checksum-bound:
`52d5a6f0a1fa785b362668f0ba666b8f16f1660d2a6ced322440504a835a7692`.
The audited history CSV remains
`4951e634c484432433967972bb853294fcc437c6786e661ee1a58d83697db1c5`.
M8 checks that M7's saved input configuration matches the requested development
configuration and selected model names. It does not reselect models on M8 results.

Training has 3,001 observations in 2011-2022, validation 250 in 2023, and final
evaluation 499 in 2024-2025. All 24,717 M7 validation/test forecast rows receive
duplicate and timestamp checks: `parameter_end <= origin < target`. The separate
feature builder reconstructs first/second/fifth lagged changes, prior yield and
spread, and trailing volatility directly from source levels. It does not call
the development feature builder. Missing data and calendar behavior remain the
audited M6/M7 contract; no imputation or gap compression is introduced.

Three vintages are deliberately distinguished:

1. **Final evaluation model:** fit through 2023 and evaluated on 2024-2025.
2. **Surveillance model:** fit only through 2022 and kept fixed for both its
   2023 reference outcomes and the 2024-2025 monitoring replay. Comparing the
   same model vintage avoids an artificial residual break caused by refitting.
3. **Shadow diagnostic fit:** refit at each month end using the last 252 available
   outcomes. It never replaces either model above. Its endpoint equals the
   review date, and future-data perturbation tests preserve earlier reviews.

The final evaluation period was already studied in M6/M7; it is not an untouched
project-wide holdout. Archived revisions are not point-in-time information sets.
M8 monitoring thresholds are retrospective research policy, not limits asserted
to have been historically approved or prospectively calibrated.

## Numerical challenge and boundary sensitivity

The validator reference module does not import the development model estimators.
OLS uses a QR decomposition and triangular solve. Logistic fitting uses a
separate Newton method, stable log likelihood, backtracking and explicit
convergence/conditioning checks. LightGBM's exported numerical regression trees
are traversed directly in Python, summing leaf outputs without invoking LightGBM
prediction. Categorical trees, nonfinite inputs and unsupported objectives are
rejected. The tree export itself comes from development; this verifies prediction
evaluation, not independent retraining of the boosting algorithm.

Feature/target tolerance is 1e-8, same-input prediction tolerance 1e-5, and metric
reconciliation tolerance 1e-8. Chronology allows zero breaches. Failed comparisons
produce critical findings and block numerical acceptance. Tolerances were not
widened to hide the observed boundary effect.

The equivalent independent feature arithmetic differs by about 5.64e-14 in the
default study. Continuous reference models remain consistent. For LightGBM,
tiny differences can cross discrete split boundaries, causing a maximum output
difference of about **0.879522 bp**. Same-input tree traversal agrees exactly.
Both results are retained: correct evaluation on identical inputs and a material
feature-arithmetic robustness finding. Preserve/version the feature pipeline;
no ad hoc rounding or changed historical M7 outputs is applied.

## Performance, backtesting, residuals and sensitivity

| Model | Final metric | Baseline metric | Disposition |
|---|---:|---:|---|
| LightGBM mean | RMSE 5.426542 bp | Zero change 5.338258 bp | Underperforms |
| OLS mean challenger | RMSE 5.324693 bp | Zero change 5.338258 bp | Small improvement, inconclusive evidence |
| Logistic direction | Log loss 0.694204 | Frequency 0.690358 | Underperforms |
| OLS squared change | QLIKE 4.358670 | Rolling60 4.327104 | Underperforms |

HAC tests use baseline loss minus model loss (positive favors the model), five
lags and asymptotic inference. OLS mean's p-value is about 0.228 with an interval
crossing zero. Other reported p-values are exploratory and not adjusted for all
prior model selection/multiple testing; they do not grant approval. Quarter-wise
tables preserve each model's final fixed parameters across eight subperiods.

Residuals are actual minus predicted change, binary outcome minus probability,
or `(change^2 - predicted_second_moment) / predicted_second_moment`. ACF/PACF
and Ljung-Box inspect remaining dependence. Binary residuals are not assumed
normal. Generalization gaps can reflect regimes as well as overfit. Relative
QLIKE gaps are unit-dependent diagnostics, not universal statistical criteria.

Sensitivity varies each of six features by +/-0.1 pre-test standard deviation:
four models times six features times two signs gives 48 cases. Mean, 95th
percentile and maximum absolute prediction changes are saved. Marginal changes
may violate correlated-feature relationships; these are behavioral diagnostics.
Linear coefficient units and tree split gains are explicitly labelled.

## Monitoring rules and observed replay

Reviews occur at each test month end, using at most 63 trailing test outcomes and
at least 40. The first January windows have 21 outcomes, so four model/month
records are marked insufficient-data for distribution/performance checks.
Shadow fits still have enough earlier history and may produce separate signals.
The final replay contains **96 model/month records**, **92 evaluated windows**,
and **552 model/month/feature drift rows**.

| Signal | Default rule | Meaning |
|---|---|---|
| Data drift | PSI > 0.25 | Feature distribution has shifted relative to 2023 |
| Mean performance | RMSE increases >25% | Frozen-model error deterioration versus reference |
| Direction performance | Log loss increases >0.03 | Probability loss deterioration |
| Variance performance | QLIKE increases >0.5 | Second-moment forecast loss deterioration |
| Conditional moment shift | Maximum standardized effect >0.5 | Possible change in conditional calibration, not proof of concept drift |
| Linear parameters | Fixed-unit coefficient relative L2 shift >1.0 | Shadow fit differs from initial frozen parameters |
| Tree behavior | Anchor prediction RMS shift / training target SD >0.25 | Behavioral proxy for a changed tree fit |

PSI uses reference decile cutpoints, merged ties, unbounded outer bins and 0.5
pseudo-count smoothing. KS statistics/p-values are also saved, but p-values do
not drive alerts because serial dependence violates the simple independent-sample
interpretation. PSI limits are heuristics, not regulatory or calibrated guarantees.

For concept-change proxies, residuals are multiplied by an intercept and clipped
standardized features (range -3 to 3). Current/reference means are compared in
reference standard-deviation units. No p-value or causal identification is
claimed. Input shifts, model misspecification and noise can explain alerts.

Shadow linear coefficients are expressed in fixed initial-training units before
comparison, avoiding spurious differences from changed scaling. Tree fits are
compared on 128 fixed training anchor rows. Overlapping windows and weak models
can produce persistent review signals; signals are not independent events.

Default observed flags: **92 data-drift**, **24 conditional-moment proxy**,
**91 parameter/behavior**, and **zero performance-deterioration** flags. All 96
records have at least one signal, including shadow signals in initially small
outcome windows. This does not mean 96 proven failures. Underperforming a baseline
and deteriorating relative to a volatile 2023 reference are different questions.
Synthetic controls verify that the detector can trigger deterioration when it
is deliberately introduced.

## Findings, report and approval boundary

Eleven evidence-linked findings are recorded: three final baseline failures,
four monitoring restrictions, the floating-point boundary weakness and three
framework restrictions (independence, vintage, holdout reuse). Stable IDs, severity,
owner role, evidence and recommendations are saved. They are not automatically
closed by passing tests. No fictitious human reviewer or signature is supplied.

`completed` means the framework ran successfully. `technical_checks: passed`
means its numerical comparisons met declared tolerances. The research disposition
is **research_only_with_restrictions**, with **live_approved: false**. A numerical
failure instead yields `blocked_numerical_review` and an unsuccessful CLI result.
Material restrictions are findings of completed research, not unfinished code.
Real institutional independent review is outside what this single project can
claim to have performed.

## Reproduction and delivery

```powershell
.\.venv\Scripts\python.exe -m fi_platform model-validation --request config/validation/study.json --output .tmp/my_m8_review
.\.venv\Scripts\python.exe scripts/verify_validation.py --output .tmp/my_m8_checks
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 07_M8_Model_Validation_Walkthrough.ipynb --minimum-plots 9 --output-dir .tmp/my_m8_notebook
```

Choose fresh destinations. Full evidence is in `artifacts/m8_validation/`; the
completed report is `study/validation_report.md`. The notebook has 11 executed
code cells and nine figures. The reusable template is
[`docs/templates/model_validation_report.md`](templates/model_validation_report.md).
See [verification](verification_m8_2026-11-16.md) for tests and hosted delivery.

This is a historical monitoring replay, not a new live notification service.
Daily Treasury ingestion remains 13:00 IST. M9 market-data exception workflow,
M10 credit and final API/dashboard integration remain in the original scope.

## Primary references

- [SciPy two-sample KS](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ks_2samp.html): distribution-comparison null and independent-sample assumptions. This replay treats its p-values as exploratory.
- [LightGBM Booster API](https://lightgbm.readthedocs.io/en/stable/pythonapi/lightgbm.Booster.html): JSON model export used as the input to the separate traversal.
- [Earlier M6 methodology](m6_statistics_time_series.md) and [M7 methodology](m7_machine_learning.md): original data, target, loss, selection and interpretation contracts.
