# Upgrade Phase 5: chronological forecasting and credit evaluation

Phase 5 replaces reliance on one validation split with a reproducible multi-fold
research protocol. It adds a new versioned study; previous reports and original
raw-v1 archives remain preserved. Completion evidence is in
`artifacts/upgrade_phase5_2026-11-17/` and exact-revision hosted receipts accompany
the release. This is research software and technical numerical validation, not
production or independently approved trading/lending infrastructure.

## What was built

| Component | Implemented behavior | Evidence |
|---|---|---|
| Shared chronological fold engine | Expanding/rolling windows, explicit minimums, refit dates, mature-label purging | `timeseries/walk_forward.py`; information-time tests |
| Forecast comparison | Five blocks; 54 model/target variants per block; train-only transforms, separately calibrated probability variants, retained failures | `ml/walk_forward.py`; `study/fold_scores.csv` |
| Baseline promotion | Three validation folds, 1% pooled gain, at least two fold wins, max 10% fold deterioration, deterministic complexity ties | `ml/promotion.py`; `study/report.json` selection |
| Model diagnostics | RMSE/MAE, log-loss/Brier, QLIKE, residual autocorrelation, training-defined volatility regimes, feature coefficients/importances, two-seed forest sensitivity | Per-fold report |
| Explainability | Fixed XGBoost challenger SHAP, blocked permutation and PDP on bounded evaluation samples; noncausal | Per-fold explainability |
| Technical references | All nine ML estimators and three targets; sigmoid variants; manual ARIMA filtering; selected statistical/baseline adapters and dynamically complete cards | `validation/walk_forward.py`; reference tests/checks |
| Credit separation | 2016–2019 fitting; H1 2021 C-selection; H2 2021 sigmoid calibration; fixed threshold; mature 2023–2024 retrospective test | `credit/temporal.py`; credit protocol and mutation tests |
| Financial preservation | Brier/AUC/KS/reliability, LGD/CCF/EAD/EL, monthly default cohorts and migration checks retained | Credit report, predictions and eight financial checks |
| Application | Authenticated saved-report endpoint and **Walk-forward research** page with interactive comparisons | API/AppTest and deployed Codespace checks |
| Learning | Executed notebook/HTML and twelve-section explanatory chapter | Notebook 14; learning chapter 12 |

## Actual research result

No complex candidate satisfied all promotion criteria. The explicitly retained
baselines are **zero_change**, **training_up_rate**, and **rolling60**. Failed
baseline-relative promotion is not the same as a failed model fit. The archived
run contains no estimator/calibration failures, and all 180 ML candidate scoring
checks plus 15 selected-model/fold checks pass. Test scores are descriptive;
selection does not change after seeing them.

Credit test log loss is approximately 0.248714 against 0.273613 for training
prevalence, with ROC-AUC 0.724917 on 3,840 synthetic borrowers. Calibration slightly
improves log loss but worsens Brier relative to the raw scorecard. Mean PD 6.11%
underestimates the 7.68% synthetic test default rate. These are retained findings,
not repaired using test outcomes.

## Reproduce and inspect

Local acceptance: **824 tests passed**, including **64 new tests**, with zero
failures/errors/skips and real PostgreSQL integration. Combined statement/branch
coverage is **86.319%** (statement 90.351%, branch 75.825%). The separate local
acceptance verifier passed **287 checks** over **107,946 forecast rows** and
270 model/target/fold scores. Notebook execution produced **9 code cells and 8
plots**, with no errors. Headless Edge rendered the new page and both charts.
All **701 prior archived files** match the Phase 4 baseline bytes. See
`local_acceptance.json`, the JUnit/coverage files and browser receipt for details.
Hosted CI additionally refits all estimators and checks cross-platform loss
reproduction; its exact-commit receipts are delivered separately with the release.

Known dependency warning: Starlette's existing `httpx` TestClient path is
deprecated. It is not a failing test; dependency migration remains tracked
technical maintenance rather than a claim that every dependency warning vanished.

```powershell
fi-data walk-forward --request config/walk_forward/study.json --output .tmp/my-phase5-study
python scripts/verify_walk_forward.py --output .tmp/my-phase5-verification
python scripts/execute_walkthrough.py --notebook 14_Phase5_Walk_Forward.ipynb --minimum-plots 6 --output-dir .tmp/my-phase5-notebook
```

Use the pinned app/notebook environments. Output directories must be new. Data
are the existing hash-verified Treasury history and synthetic loan CSV; no employer
or client records are required. The daily 13:00 IST ingestion workflow and its
`operations-data` branch are unaffected by this manually reproducible research.

## Scope and evidence boundaries

- One observed-day statistical/ML study; actual-information-time purging also
  tested at longer overlapping direct-target horizons. Full multi-step ARIMA/GARCH
  forecast studies are not claimed.
- Main historical evidence uses expanding windows; rolling-window semantics are
  tested. This is not an exhaustive choice-of-window optimization.
- 2024–2025 was previously inspected. Model identity is fixed before the test
  blocks, but later parameter refits can use earlier mature test history.
- Credit cohort separation is retrospective and fully matured before final test;
  it is not a claim of prospective calibrated scoring during 2021.
- References challenge arithmetic with shared fitted parameters/data. External
  independent human validation and production approval remain outside this work.
- Existing legacy credit scoring remains versioned; the new card is exposed as
  research evidence in the new workspace, not silently substituted into M10.

## Remaining upgrade work

Phase 6 remains: consolidate upgrade-wide specification/evidence mapping, learning
guide acceptance, final reproducibility review and interview walkthrough. It does
not erase the research limitations above or create live-use approval.
