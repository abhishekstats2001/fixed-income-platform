# M10 credit-risk research extension

Release 0.12.0 completes original Module 10 within its documented research scope.
The extension supplies PD, LGD, EAD, nominal expected loss, a logistic scorecard,
classification, rating migration, ROC-AUC/Gini/KS, calibration and backtesting.
**All borrower records, ratings, defaults and recoveries are synthetic. No actual
lending approval, regulatory compliance or real-world model suitability is claimed.**

## Requirement coverage

| Requirement | Delivered capability |
|---|---|
| Probability of default | Twelve-month logistic PD from five origination features; raw and calibrated predictions |
| Loss given default | Training-default-only exposure-weighted pooled LGD; held-out recovery-error diagnostics |
| Exposure at default | Drawn balance plus estimated CCF times undrawn commitment; training-only CCF fit |
| Expected loss | Borrower and portfolio PD x LGD x EAD, compared with realized synthetic loss |
| Logistic scorecard | Training-only quantile WoE bins, L2 logistic fit, exact additive points and JSON model persistence |
| Credit classification | Frozen validation-selected binary threshold and declared PD risk bands |
| Rating migration | Training annual transition counts, empirical/smoothed matrices, held-out transition metrics and 1/3/5-year scenarios |
| ROC-AUC, Gini, KS | Scikit-learn AUC plus separate rank-sum reference; tied-score absolute KS; explicit one-class handling |
| Calibration | Validation-only sigmoid fit, reliability bins/Wilson intervals, Brier, log loss and ECE |
| Backtesting | Twenty-four frozen monthly test cohorts with mature outcomes, discrimination, calibration and expected/realized losses |
| Assumptions and limitations | Synthetic manifest, model card, validation report, findings and notebook |

## Data and information availability

`data/credit/synthetic_loans.csv` contains **17,280 unique synthetic borrowers**:
160 per monthly cohort from January 2016 through December 2024. Seed 10026 and
the generator are saved. Every row is labelled `source_kind=synthetic`, with USD
amounts and an exactly twelve-month outcome date. There are no employer/client
records, real personal identities or agency ratings.

Five features are available at origination: debt-to-income, credit utilization,
annual income, prior delinquencies and years of credit history (not personal age).
Missingness is independently generated at 1.5% per feature. The generator uses a
declared latent logistic equation, with deliberate synthetic shifts in 2021 and
2023-2024, then Bernoulli default draws. `generator_pd_diagnostic_only` is excluded
from fitting, as are default labels, end ratings, recovery, realized loss and
observed default exposure. The feature allowlist is fixed in code.

Realized drawdown fractions are beta(2.5,3.5); realized LGDs are beta(4,4).
Recovery equals default exposure times (1-LGD), with zero collection costs and no
discounting. Every generated outcome is fully resolved at the outcome date.
These simplifications do not reproduce real default recognition, recovery delays,
censoring, amortization, interest accrual, collateral or collections processes.

| Split | Origination cohorts | Rows | Outcomes available by | Use |
|---|---|---:|---|---|
| Training | 2016-2019 | 7,680 | 2020-12-31 | Bins, WoE, coefficients, LGD/CCF, migration |
| Validation | 2021 | 1,920 | 2022-12-31 | Regularization choice, calibration, threshold |
| Test | 2023-2024 | 3,840 | 2025-12-31 | Frozen evaluation only |
| Maturity gaps | 2020 and 2022 | 3,840 | Excluded | Avoid overlapping future-label use |

The implementation rejects future feature timestamps, noncanonical dates,
incorrect outcome horizons, overlapping splits, immature labels, duplicate IDs,
unlabelled/non-synthetic sources and inconsistent losses/ratings/exposures.
There is no random train/test split or repeated borrower across cohorts.

## PD scorecard and points mathematics

Each feature has up to six training quantile bins plus a separate missing bin.
Repeated quantile edges are deduplicated; ranges are lower-inclusive and
upper-exclusive, with outer bounds covering valid extreme values. Bins need not
be monotonic and may be sparse; their stability on real populations is unproven.

For bin b, default/nondefault counts are d_b/g_b, totals D/G and K is the number
of bins including missing. Additive smoothing alpha=0.5 gives:

```
bad_share_b  = (d_b + alpha) / (D + K*alpha)
good_share_b = (g_b + alpha) / (G + K*alpha)
WoE_b       = ln(bad_share_b / good_share_b)
raw_logit   = beta_0 + sum(beta_j * WoE_j)
raw_PD      = sigmoid(raw_logit)
```

This project uses **bad-over-good WoE**; other implementations may reverse its
sign. Information value is saved as a descriptive training statistic, not used
for post-hoc feature screening. Outcome-informed bins/WoE use training labels
only; training performance is descriptive and can be optimistic.

L2 logistic candidates C={0.1,1,10} are fit on training data. Validation log loss
selects C=1 in the default study. No oversampling, synthetic minority generation
or balanced class weights are used. Class prevalence and ranking, probability
and classification metrics are reported together.

Validation then fits `calibrated_logit = a + b*raw_logit`, minimizing log loss
with intercept bounds [-10,10] and slope bounds [0.05,5]. The positive slope
preserves score ordering. Bounds are research settings and boundary solutions
are flagged. Model training and calibration samples are disjoint; however,
validation is reused for selection/calibration/threshold choice, so validation
metrics are not independent performance evidence. Test outcomes never refit the
model. See [scikit-learn probability calibration](https://scikit-learn.org/stable/modules/calibration.html)
for calibration principles; this implementation uses an explicit bounded fit.

For good:bad odds O=(1-PD)/PD, the project-specific points convention is:

```
factor = 20 / ln(2)
score  = 600 + factor * ln(O / 50)
       = offset + sum(feature_bin_points)
offset = 600 - factor*ln(50) - factor*(a + b*beta_0)
feature_bin_points_j = -factor*b*beta_j*WoE_j
```

Higher points mean lower PD; +20 points doubles good:bad odds. This is not a
commercial bureau score or an approval cutoff. `scorecard_points.csv` contains
readable bin boundaries, counts, WoE, coefficients and exact points. JSON stores
the complete model without executable pickle objects. Roundtrip predictions,
additivity and inverse score-to-PD calculations are verified.

The binary threshold maximizes validation F1 on the predeclared 0.01-0.50 grid;
the default selected threshold is **0.11**, held fixed during testing. It is a
research classification choice, not a lending-cost or approval policy. Risk
bands are low PD<3%, moderate 3%-10%, high 10%-20% and very high >=20%.

## LGD, EAD and expected loss

On training defaults only:

```
pooled_LGD = sum(realized_loss) / sum(observed_default_EAD)
pooled_CCF = sum(observed_default_EAD - drawn) / sum(undrawn)
predicted_EAD_i = drawn_i + pooled_CCF * undrawn_i
expected_loss_i = PD_i * pooled_LGD * predicted_EAD_i
portfolio_EL = sum(expected_loss_i)
```

The default fit uses 452 training defaults: **LGD 48.6058%**, **CCF 39.1843%**.
LGD is exposure-weighted and CCF is undrawn-commitment-weighted, rather than a
simple borrower average. Parameters remain frozen in validation/test. EAD and
loss amounts are USD; all rates are fractions. Example: PD=2%, LGD=40%, drawn
80,000, undrawn 20,000 and CCF=50% give EAD=90,000 and EL=720.

The product is a simplified conditional-default loss approximation with pooled
severity/drawdown assumptions. It is not a claim that arbitrary real PD, LGD and
EAD dependencies factorize. Portfolio expected values add without asserting that
losses are independent; correlated portfolio loss distributions/capital are not
estimated here. No regulatory floors, capital charges, lifetime ECL, staging,
discounted recoveries or accounting provisions are implemented.

## Evaluation and actual synthetic results

ROC-AUC measures ranking. Gini=2*AUC-1, as documented in the
[scikit-learn AUC reference](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html). KS is the maximum **absolute** difference
between default and nondefault score CDFs, evaluated at grouped ties; its size
alone does not establish the correct score direction. Rank-sum AUC uses average
ranks for ties as a separate numerical reference. One-class samples return null
ranking metrics and an explicit insufficient-classes status.

Reliability uses ten fixed probability intervals; empty bins are omitted, and
PD=1 belongs to the final bin. ECE weights absolute bin calibration gaps by bin
size and is bin-dependent. Wilson 95% intervals describe observed proportions
under a binomial approximation; they omit model/parameter/macro uncertainty.
Brier and log loss reflect both probability calibration and discrimination.

| Frozen test measure | Calibrated scorecard | Training-prevalence benchmark |
|---|---:|---:|
| ROC-AUC | 0.724917 | 0.500000 |
| Gini | 0.449835 | 0.000000 |
| KS | 0.345925 | 0.000000 |
| PR average precision | 0.219867 | 0.076823 |
| Log loss | 0.246852 | 0.273613 |
| Brier | 0.066746 | 0.071244 |
| F1 at frozen threshold | 0.261682 | 0.000000 |
| Recall | 42.7119% | 0% |
| Precision | 18.8623% | 0% |
| Accuracy | 81.4844% | 92.3177% |

High baseline accuracy comes from predicting no defaults in an imbalanced sample;
it misses all 295 defaults. The scorecard still misses 169 defaults and creates
542 false positives at its chosen threshold. Its discrimination is imperfect.
Calibration improves held-out log loss versus raw scorecard 0.248767, but does
not remove errors: mean predicted PD is **6.7740%**, observed rate **7.6823%**.
Sparse high-risk bins retain substantial uncertainty and underprediction.

On the 3,840 test borrowers, predicted defaults total **260.123**, versus **295**
realized synthetic defaults. Expected loss is **USD 2,698,970.59**, versus
**USD 3,014,024.32** realized synthetic loss: realized loss is 11.67% above EL.
Finding CREDIT-10 records this gap without recalibrating on test outcomes.
An expected loss is not a prediction of an exact realized loss.

Twenty-four monthly backtests retain default counts, frozen probabilities,
discrimination, calibration and loss comparisons. Six sensitivity scenarios cover
base, PD-odds x1.5/x2, LGD +10 percentage points, CCF +10 points and their combined
stress. Combined expected loss is **USD 6,250,824.48**. These are hypothetical
parameter shocks, not empirically calibrated macroeconomic stress forecasts.

## Rating migration

Five performing synthetic ratings A/BBB/BB/B/CCC are assigned from generator
origination quality; D is the default destination. End ratings are generated
using explicit migration draws and defaults. They are separate from the fitted
PD scorecard and do not represent any agency's criteria.

Training counts N_ij define empirical rows N_ij/sum_j N_ij. The estimated matrix
uses `(N_ij+0.5)/(sum_j N_ij+6*0.5)` for each performing row. Unobserved origin
rows use only the declared prior and are flagged, rather than reported as
empirical evidence. D->D=1 is an explicit absorbing assumption; the dataset has
no defaulted origin population from which to estimate that row.

The held-out transition log loss is **1.112266**, multiclass Brier **0.565571**.
Rating-implied mean one-year PD is **7.7560%** versus observed **7.6823%**; these
ratings inherit latent synthetic credit quality and are not an independent
external benchmark. Matrix powers P, P^3 and P^5 produce 108 probability rows.
Three-/five-year outputs assume time-homogeneous Markov transitions and are
scenario projections, not validated long-horizon forecasts.

## Integration, running and deliverables

The credit package is separate from Treasury numerical analytics, integrated
through the common CLI, dependency environment, tests, CI and JSON/CSV artifacts.
It does not mix credit loss with frozen-date Treasury market-risk P&L or change
M1 database tables. The existing daily 13:00 IST cloud ingestion remains unchanged.

```powershell
.\.venv\Scripts\python.exe -m fi_platform credit --request config/credit/study.json --output .tmp/my_credit_study
.\.venv\Scripts\python.exe scripts/verify_credit.py --output .tmp/my_credit_verification
.\.venv\Scripts\python.exe scripts/generate_credit_demo.py --output .tmp/regenerated_credit_data
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 09_M10_Credit_Risk_Walkthrough.ipynb --minimum-plots 10 --output-dir .tmp/my_credit_notebook
```

Choose new output directories. JSON requests reject unknown top-level fields;
data checksums and synthetic source labels are mandatory. Existing output is not
silently overwritten. Model scoring API:

```python
import json
from pathlib import Path
from fi_platform.credit.scorecard import score
card = json.loads(Path('artifacts/m10_credit/study/scorecard.json').read_text())
predictions = score(synthetic_origination_features, card)
```

`synthetic_origination_features` is a DataFrame containing the five documented
feature columns; score() ignores outcome/diagnostic columns. It returns raw and
calibrated PD, points, feature contributions, risk band and binary classification.
There is no public lending endpoint or authenticated application in this milestone.

`artifacts/m10_credit/study/` contains the full report, populated validation
report, model card, scorecard JSON, scorecard points, borrower predictions, model
metrics, calibration tables, monthly backtests, loss diagnostics, portfolio
totals, sensitivities and migration matrices/projections. The executed notebook
has **14 code cells and 10 figures**, plus an embedded HTML reading copy.

The cumulative suite passes **481 tests, zero skipped**, including **48 new M10
tests**. Eight study numerical checks, three immature-outcome negative controls
and generator reproduction pass. Saved data hashes remain unchanged. See
[M10 verification](verification_m10_2026-11-16.md) for evidence and delivery.

## Remaining work and limitations

All ten original research modules have implementations; the full application
is not finished. The original integration phase still requires the unified
Streamlit dashboard, FastAPI layer, end-to-end application/deployment checks and
final platform-wide documentation/demo packaging. M10 supplies module integration
and research artifacts, not those later deployment deliverables.

The model has no real-borrower validation, fairness assessment, external reviewer
signoff or live lending approval. Five findings retain synthetic-data scope,
pooled severity/drawdown limits, reused validation, migration assumptions and
held-out errors. Separate numerical checks are not organizational independence.
All earlier milestone restrictions remain in force.
