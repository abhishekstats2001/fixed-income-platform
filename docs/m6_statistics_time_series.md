# M6: statistics and time-series research

> Historical milestone methodology and results. All M1-M10 modules and the integrated application were subsequently implemented. For current original-scope acceptance, see [the evidence map](original_scope_acceptance.md). Current repaired ML/validation evidence is under `artifacts/remediation_v2/`; historical counts and future-work statements below describe the original milestone.

Release 0.8.0 completes the original M6 scope on audited public Treasury data.
This is a reproducible statistical research study, not a live trading model.
M1-M5 remain intact. M7 machine learning is the next milestone.

## Requirements and implemented evidence

| Original requirement | Implementation and evidence |
|---|---|
| Descriptive statistics | Count, mean, sample standard deviation, quantiles, extremes, unbiased skewness and excess kurtosis for all ten tenors |
| Correlation | Ten-tenor training-only yield-level and change correlation matrices |
| Covariance | Sample covariance matrices, explicitly percent-squared or bp-squared |
| Linear regression | Six lagged features, training-only scaling, OLS with HAC coefficient inference |
| Logistic regression | Probability of a positive next change, HAC inference, convergence and separation checks |
| Hypothesis testing | Mean-change test, coefficient tests, residual Ljung-Box/ARCH-LM/Jarque-Bera diagnostics, held-out loss-difference test |
| Confidence intervals | 95% HAC coefficient/mean intervals, ACF/PACF pointwise intervals and model-based prediction intervals |
| Stationarity | Training-only level-versus-change analysis, explicit assumptions and conflicting-test interpretation |
| ADF | Constant regression, AIC lag selection, maximum 20 lags |
| KPSS | Constant stationarity null, automatic bandwidth, bounded p-value warnings retained |
| ACF | Changes, squared changes and fitted residuals |
| PACF | Yule-Walker MLE convention; pointwise intervals |
| AR | AR(1) and AR(5) on yield changes |
| MA | MA(1) and MA(2) on yield changes |
| ARIMA | ARIMA(1,1,1) with drift on yield levels in bp |
| GARCH | Zero-mean GARCH(1,1), normal and standardized Student-t innovations |
| Rolling volatility and forecast evaluation | 20/60/252-observation rolling standard deviation; chronological validation/test, baselines and target-specific scores |

Source is in `src/fi_platform/timeseries/`; `tests/test_timeseries.py` covers the
numerical contracts and temporal behavior. The executed notebook has 12 code
cells and eight figures. Full JSON/CSV results are in `artifacts/m6_statistics/`.

## Inputs, units and three forecast targets

The input is the selected, audited 2010-2025 public Treasury history at ten
tenors: 3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y, 10Y, 20Y and 30Y. CSV SHA-256 is
`4951e634c484432433967972bb853294fcc437c6786e661ee1a58d83697db1c5`.
Annual vintage selection, calendar alignment, duplicates and missing vectors
are checked. Missing dates are not imputed or compressed out of the sequence.
The default study begins in 2011, after the documented empty 2010-10-11 vector.
Earlier observations provide feature warm-up only.

M6 models the **observed 10Y par yield directly**. It does not use the M5
par-change-to-zero-rate pricing proxy. Decimal yields are converted to bp by
multiplying by 10,000; one bp is 0.01 percentage point.

1. Mean: next observed 10Y yield change, in bp.
2. Direction: probability that this change is strictly positive; zero is not-up.
3. Variance: conditional variance of this change in bp-squared. Its squared
   realization is a noisy zero-mean variance proxy, not observed latent volatility.

The horizon is the next observation/publication interval, which can span a
weekend or holiday. These are not guaranteed 24-hour forecasts.

## Chronological research protocol

| Split | Target dates | Target observations | Use |
|---|---|---:|---|
| Train | 2011-01-03 to 2022-12-30 | 3,001 | Initial fitting, scaling and inferential diagnostics |
| Validation | 2023-01-03 to 2023-12-29 | 250 | Select a model in each target category |
| Test | 2024-01-02 to 2025-12-31 | 499 | Final held-out evaluation after identities are frozen |

Features available at the forecast origin are the most recent change, the
second and fifth lagged changes, previous 10Y level, previous 10Y-minus-2Y slope,
and sample standard deviation of the preceding 20 changes. Every feature date
precedes its target date. Scaling centers and population standard deviations
are fitted on the training partition only. Constant/rank-deficient regressors,
invalid inputs, failed convergence and separated logistic fits are rejected.

Candidate specifications are fixed before validation. Selection minimizes RMSE
for mean, log loss for direction and QLIKE for variance, with lexical tie-breaking.
After selection, parameters/scalers are refitted on train plus validation. During
test their values stay fixed; features and filtered states can incorporate only
outcomes already observed before the next target. ARIMA uses predicted Kalman
states, not smoothed states. GARCH records each forecast before ingesting that
target's realization. Prefix-invariance tests perturb later outcomes and verify
that earlier forecasts remain unchanged.

All predeclared candidates also receive descriptive test scores, but test
rankings do not change the selected model. If a selected final refit fails,
the report records review-required without an automatic replacement.
Archived selected vintages are not point-in-time revision history: the temporal
protocol prevents within-study look-ahead, but does not remove revision bias.

## Models, formulas and diagnostics

There are 17 candidate forecast series per stage: nine mean, two direction and
six variance series. Mean baselines predict zero, the training mean or the last
observed change. The other mean candidates are linear regression and the five
AR/MA/ARIMA specifications above. Direction compares logistic regression with
the training positive-change frequency. Variance compares training mean-square,
trailing 20/60 mean-square, EWMA with decay 0.94, and both GARCH specifications.

OLS coefficient covariance uses Newey-West HAC with five lags and asymptotic
normal inference. Logistic coefficients are in log-odds per training standard
deviation. Association is not a causal effect. Linear prediction variance adds
the estimated residual variance to the HAC coefficient uncertainty term; it is
an approximate model interval, not a calibrated conditional-volatility model.

GARCH follows `h[t+1] = omega + alpha * change[t]^2 + beta * h[t]` with nonnegative
coefficients and persistence at most one (within numerical tolerance).
An unconditional variance is reported only when persistence is below one.
Robust parameter inference and optimizer convergence are recorded. Student-t
innovations have an estimated degrees-of-freedom parameter. Mean-square baselines
use an explicit numerical floor of 1e-12 bp-squared. Rolling plotted volatility
uses sample standard deviation, so it is intentionally distinct from the
zero-mean rolling mean-square forecast. Annualization by sqrt(252) is only a
labelled display convention, not a multi-day risk forecast.

ADF's null is a unit root; KPSS's null is constant stationarity. Rejecting one
null or failing to reject another is not proof. P-values beyond KPSS tables are
labelled as bounds. ACF/PACF intervals are pointwise, not simultaneous bands.
Ljung-Box checks residual dependence, ARCH-LM checks conditional variance
dependence, and Jarque-Bera checks normality. Diagnostics are exploratory;
p-values are not adjusted for multiple comparisons or model selection.

Mean metrics include MAE/RMSE in bp, bias, R-squared relative to zero change,
sign accuracy and approximate 95% prediction interval coverage/width. Direction
metrics include log loss, Brier score, accuracy, rank-based AUC, confusion counts
and five calibration bins. Variance uses QLIKE `mean(log(h) + change^2 / h)` and
MSE against squared changes in bp-to-the-fourth. QLIKE omits a common
observation-only term and is compared only across the same target sample/units.
Machine-epsilon clipping is used solely for logarithms of probabilities.

## Observed findings: retain weak and negative results

| Validation-selected model | Test metric | Test baseline | Interpretation |
|---|---:|---:|---|
| Linear regression | RMSE 5.324693 bp | Zero change: 5.338258 bp | About 0.25% lower RMSE; economically small |
| Logistic regression | Log loss 0.694204 | Training up-rate: 0.690358 | Worse than the simple baseline |
| Rolling 60 mean-square | QLIKE 4.327104 | Constant variance: 4.350197 | Lower loss on this test sample |

The linear model's held-out squared-error improvement has HAC mean 0.144636
bp-squared, 95% interval [-0.090697, 0.379970] and p=0.228359. This does not
establish statistically convincing improvement. It is a HAC mean-loss-difference
check, not a claim of a fully adjusted model-comparison or trading-profit test.
GARCH-normal has slightly lower test QLIKE (4.325247), but rolling60 remains the
validation-selected model. The test result is not used to retune selection.

Training 10Y levels have ADF p=0.48315 and KPSS p=0.01486; changes have ADF p
numerically zero and KPSS p=0.09286. At 5%, these are consistent with differencing
being useful in this sample. They do not guarantee stability across future regimes.

## Reproduce and inspect

Use Python 3.12 and the pinned dependencies. From the project root:

```powershell
.\.venv\Scripts\python.exe -m fi_platform statistics --request config/timeseries/study.json --output .tmp/my_m6_study
.\.venv\Scripts\python.exe scripts/verify_statistics.py --output .tmp/my_m6_verification
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 05_M6_Statistics_Time_Series_Walkthrough.ipynb --minimum-plots 8 --output-dir .tmp/my_m6_notebook
```

Choose fresh output directories. The CLI rejects an existing destination and
exits unsuccessfully if any candidate requires review. Outputs include the full
report, dated features, rolling volatility, forecasts, model comparison and
coefficient tables. Hash receipts verify that archived inputs were preserved.
The notebook uses the same engine and editable chronological split controls.
Its HTML copy can be read in a browser without executing Python.

## Acceptance and remaining scope

All M6 requirements above have executable implementations, observed results,
tests and presentation. The [verification record](verification_m6_2026-11-16.md)
records 314 passing tests (28 new), 19 numerical checks, 4,250 validation rows
and 8,483 test forecast rows. The pipeline covers one tenor and one-step targets;
regime breaks, model misspecification, revision history and selection uncertainty
remain limitations, not hidden claims of live approval. Full parameter/selection
uncertainty is not represented by the displayed prediction intervals.

M7 machine learning, M8 broader validation/monitoring, M9 exception workflow,
M10 credit, and final API/dashboard integration remain in the original scope.
The 13:00 IST daily cloud ingestion remains unchanged.

## Primary methodology references

- [statsmodels ADF](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.adfuller.html): null, regression and lag-selection conventions.
- [statsmodels KPSS](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.kpss.html): opposite null and tabulated p-value limitations.
- [statsmodels ARIMA](https://www.statsmodels.org/stable/generated/statsmodels.tsa.arima.model.ARIMA.html): order and deterministic-trend specification.
- [arch forecasting](https://arch.readthedocs.io/en/stable/univariate/forecasting.html): conditional variance recursion and forecast alignment.

Recorded implementation versions are statsmodels 0.15.0 and arch 8.0.0.
Library comparison checks share some numerical primitives; they are supplemented
with direct matrix formulas and causal perturbation checks, not described as
wholly independent economic validation.
