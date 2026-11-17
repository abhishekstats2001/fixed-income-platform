# Upgrade capability and evidence matrix

This is the current upgrade inventory. Original M1?M10 inventory endpoints remain versioned separately. Each row is a capability group, not an independently approved model.

All rows are implemented and tested within the stated scope. The final verifier requires the named tests to pass; numerical method independence is stated individually. Organizational independence and production readiness are **false for every row**.

| ID / capability | Implemented scope | Technical challenge | Limitations |
|---|---|---|---|
| A1.1 Vasicek exact/Euler simulation and bond/yield/forward pricing | Gaussian rates; exact joint rate/integral; Euler comparison | Riccati integration, Gaussian quadrature, QuantLib, moments, finite differences | Negative rates possible; Synthetic Q inputs; no market calibration claim |
| A1.2 Vasicek parameter estimation and calibration | Separate P transition likelihood and Q price fitting | Synthetic recovery, residual and rank/starting-point diagnostics | Local uncertainty; weak identification remains possible |
| A2.1 CIR positivity, exact states, bonds and discount-integration convergence | Noncentral chi-square states, zero-df atom, nonnegative state domains | Riccati and QuantLib price references; boundary and grid studies | Integrated discount is approximate; Extreme sampling domains rejected |
| A2.2 CIR estimation/calibration and stability | Strictly positive observed states for likelihood estimation | Synthetic parameter recovery and calibration residual gates | Observed-zero likelihood estimation not implemented; Synthetic calibration only |
| A3 Hull-White initial curve, drift, simulation and option calibration | Supported smooth initial discount curves; curve fit separate from option-volatility fit | Backward PDE, independent integration, QuantLib and MC | Gaussian negative rates; Curve extrapolation/domain restrictions |
| A4 Three-model comparison and sensitivity | Assumptions, positivity, tractability, calibration, numerical tradeoffs | Executed comparison CSV and the separate model benchmarks | No universal speed or live-market superiority claim |
| B1 Black-Scholes price, Greeks, parity, IV and boundaries | European spot calls/puts; continuous deterministic carry | Lognormal payoff integration, QuantLib and finite-difference ladders | No stochastic volatility or exotic payoff claim |
| B2 Black-76 forward price, Greeks and stable limits | Unshifted nonnegative forward/strike; explicit discount horizon | Payoff integration, parity and Greek finite differences | Normal/shifted Black not implemented |
| B3 CRR European/American tree, delta and exercise | Constant r/q/vol; bounded grid and valid Q probabilities | Hand two-step tree, analytical convergence and exercise identities | No path-dependent or Bermudan rate-option model |
| B4 GBM Monte Carlo, confidence intervals and variance reduction | European terminal payoff; antithetic and independent-pilot controls | Analytical prices, fixed-seed sampling gates, estimator unit checks | Nine of 72 archived nominal 95% intervals miss; retained; No path-dependent/early-exercise MC |
| B5.1 Dated Black caplets/floorlets and European swaptions | Separate projection/discount curves for Black; required known fixings | QuantLib, dated payoff and parity references | Cash-settled/Bermudan swaptions not implemented |
| B5.2 Model-based rate options and sensitivity | Vasicek/HW analytic under support gates; three-model conditional MC | Separate Gaussian integration, CIR PDE and MC; shared validated bond prices | Single model curve for model valuation; Positive-coefficient Jamshidian restrictions; CIR finite-domain/grid and sampling errors |
| B6 Research implied-volatility surface | Strike/expiry rectangular total variance; linear/PCHIP comparison | Quote reproduction and finite-grid financial inequalities | Finite-grid checks are not a global arbitrage certificate; No live quote calibration or swaption cube |
| C1 Integrated model/option portfolio Greeks and scenarios | Existing DV01/duration/convexity preserved; supported nonlinear full repricing | Independent payoff integrals and bump ladders; legacy reconciliation | Frozen versus refitted curve risk differ; CIR option portfolio VaR unsupported |
| C2 VaR/ES, stress, replay and exception diagnostics | P-factor scenarios and Q valuation; strictly lagged synthetic replay | Tail metrics, accounting and future-mutation tests | Sparse replay not a full operational backtest; No actual trading P&L |
| C3 Calibration, numerical budgets and governance | Model cards, retained findings and explicit no-live-approval decision | Separate price, derivative, sampling, discretization and fit budgets | Technical references share some inputs/functions and authorship |
| D1 Typed interfaces, bounded execution and authentication | Existing FastAPI/Streamlit, three bounded study engines | HTTP execution and rejection checks, not financial benchmark independence | No enterprise SSO/RBAC or throughput certification |
| D2 Persisted runs, migrations and reproducible artifacts | Schema v3 small SQL metadata plus bounded immutable artifacts | SQLite/PostgreSQL migration, transaction and hash tests | Coordinated metadata/artifact backup required; Hashes not administrator-proof signatures |
| D3 Failures, locks, interruption and structured logging | Shared-volume synchronous run lifecycle | Failure injection and store isolation checks | No distributed worker queue, HA or automatic recovery approval |
| E1 Chronological folds, overlap purge and forecast isolation | One-step full study; expanding/rolling fold builder; overlapping direct-target tests | Information-time and future-mutation tests | Previously inspected test period; Full multistep ARIMA/GARCH study not implemented |
| E2 Baseline promotion and hyperparameter discipline | Three predeclared validation folds and two retrospective test blocks | Validation-only gates; duplicate/test score and failure rejection | All complex candidates remain challengers in archived run |
| E3 Residual/regime, feature/seed, calibration and explanations | RMSE/MAE/Brier/logloss/QLIKE, regimes, two forest seeds, SHAP/PDP | Separate fitted-parameter scoring and Kalman arithmetic | Scoring reference is not independent optimizer validation; Noncausal, bounded explanation samples |
| E4 Credit selection/calibration, discrimination and financial loss | Mature disjoint synthetic cohorts; PD/LGD/CCF/EAD/EL and migration | Label mutation, score/rank and financial identities | Synthetic borrowers only; PD underestimation and worsened calibrated Brier retained |

## Exact evidence mapping

### A1.1 ? Vasicek exact/Euler simulation and bond/yield/forward pricing

Source: [src/fi_platform/short_rates/vasicek.py](../src/fi_platform/short_rates/vasicek.py), [src/fi_platform/short_rates/contracts.py](../src/fi_platform/short_rates/contracts.py).

Tests: `tests/test_short_rates_models.py::test_vasicek_independent_prices_and_limits`, `tests/test_short_rates_models.py::test_joint_gaussian_mc_prices_and_moments`, `tests/test_short_rates_models.py::test_euler_stochastic_discrete_moments_and_joint_integral_covariance`, `tests/test_short_rates_models.py::test_state_greeks_and_existing_dated_curve_integration`.

Learning: [02_vasicek.md](../docs/model_development_learning_guide/02_vasicek.md).

Numerical receipt: [rates](../artifacts/upgrade_phase1_2026-11-16/verification.json).

### A1.2 ? Vasicek parameter estimation and calibration

Source: [src/fi_platform/short_rates/estimation.py](../src/fi_platform/short_rates/estimation.py), [src/fi_platform/short_rates/calibration.py](../src/fi_platform/short_rates/calibration.py).

Tests: `tests/test_short_rates_estimation.py::test_physical_likelihood_recovery_with_uncertainty`, `tests/test_short_rates_estimation.py::test_synthetic_bond_calibration_and_poor_fit`, `tests/test_short_rates_estimation.py::test_optimizer_success_is_not_price_acceptance_and_repeated_quotes_not_identification`.

Learning: [02_vasicek.md](../docs/model_development_learning_guide/02_vasicek.md).

Numerical receipt: [rates](../artifacts/upgrade_phase1_2026-11-16/verification.json).

### A2.1 ? CIR positivity, exact states, bonds and discount-integration convergence

Source: [src/fi_platform/short_rates/cir.py](../src/fi_platform/short_rates/cir.py).

Tests: `tests/test_short_rates_models.py::test_cir_boundaries_and_riccati`, `tests/test_short_rates_models.py::test_cir_zero_df_atom_from_positive_initial_state`, `tests/test_short_rates_models.py::test_quantlib_bond_reference`.

Learning: [03_cir.md](../docs/model_development_learning_guide/03_cir.md).

Numerical receipt: [rates](../artifacts/upgrade_phase1_2026-11-16/verification.json).

### A2.2 ? CIR estimation/calibration and stability

Source: [src/fi_platform/short_rates/estimation.py](../src/fi_platform/short_rates/estimation.py), [src/fi_platform/short_rates/calibration.py](../src/fi_platform/short_rates/calibration.py).

Tests: `tests/test_short_rates_estimation.py::test_physical_likelihood_recovery_with_uncertainty`, `tests/test_short_rates_estimation.py::test_synthetic_bond_calibration_and_poor_fit`, `tests/test_short_rates_estimation.py::test_invalid_estimation_and_calibration`.

Learning: [03_cir.md](../docs/model_development_learning_guide/03_cir.md).

Numerical receipt: [rates](../artifacts/upgrade_phase1_2026-11-16/verification.json).

### A3 ? Hull-White initial curve, drift, simulation and option calibration

Source: [src/fi_platform/short_rates/hull_white.py](../src/fi_platform/short_rates/hull_white.py), [src/fi_platform/short_rates/initial_curve.py](../src/fi_platform/short_rates/initial_curve.py), [src/fi_platform/short_rates/calibration.py](../src/fi_platform/short_rates/calibration.py).

Tests: `tests/test_short_rates_models.py::test_hull_white_initial_fit_pde_and_drift`, `tests/test_short_rates_models.py::test_hull_white_quantlib_flat_curve_and_options`, `tests/test_short_rates_models.py::test_hull_white_bond_option_joint_discount_mc`.

Learning: [04_hull_white.md](../docs/model_development_learning_guide/04_hull_white.md).

Numerical receipt: [rates](../artifacts/upgrade_phase1_2026-11-16/verification.json).

### A4 ? Three-model comparison and sensitivity

Source: [src/fi_platform/short_rates/service.py](../src/fi_platform/short_rates/service.py).

Tests: `tests/test_short_rates_estimation.py::test_study_contract_cli_and_immutable_output`.

Learning: [04_hull_white.md](../docs/model_development_learning_guide/04_hull_white.md).

Numerical receipt: [rates](../artifacts/upgrade_phase1_2026-11-16/verification.json).

### B1 ? Black-Scholes price, Greeks, parity, IV and boundaries

Source: [src/fi_platform/pricing/options/black_scholes.py](../src/fi_platform/pricing/options/black_scholes.py), [src/fi_platform/pricing/options/implied_vol.py](../src/fi_platform/pricing/options/implied_vol.py).

Tests: `tests/test_options.py::test_formulas_quantlib_quadrature_and_parity`, `tests/test_options.py::test_bs_greek_bump_ladder`, `tests/test_options.py::test_implied_vol_round_trip`, `tests/test_options.py::test_iv_bounds_and_unidentifiable_cases`.

Learning: [05_black_scholes_black76.md](../docs/model_development_learning_guide/05_black_scholes_black76.md).

Numerical receipt: [derivatives](../artifacts/upgrade_phase2_2026-11-16/verification.json).

### B2 ? Black-76 forward price, Greeks and stable limits

Source: [src/fi_platform/pricing/options/black76.py](../src/fi_platform/pricing/options/black76.py), [src/fi_platform/pricing/options/contracts.py](../src/fi_platform/pricing/options/contracts.py).

Tests: `tests/test_options.py::test_black_greek_conventions`, `tests/test_options.py::test_tiny_vol_atm_and_underflow_tails_preserve_bounds_and_parity`.

Learning: [05_black_scholes_black76.md](../docs/model_development_learning_guide/05_black_scholes_black76.md).

Numerical receipt: [derivatives](../artifacts/upgrade_phase2_2026-11-16/verification.json).

### B3 ? CRR European/American tree, delta and exercise

Source: [src/fi_platform/pricing/options/binomial.py](../src/fi_platform/pricing/options/binomial.py).

Tests: `tests/test_options.py::test_crr_convergence_delta_and_american`, `tests/test_options.py::test_tree_hand_two_step_and_exercise_conditions`.

Learning: [06_trees_and_monte_carlo.md](../docs/model_development_learning_guide/06_trees_and_monte_carlo.md).

Numerical receipt: [derivatives](../artifacts/upgrade_phase2_2026-11-16/verification.json).

### B4 ? GBM Monte Carlo, confidence intervals and variance reduction

Source: [src/fi_platform/pricing/options/monte_carlo.py](../src/fi_platform/pricing/options/monte_carlo.py).

Tests: `tests/test_options.py::test_mc_fixed_seeds_and_variance_reduction`, `tests/test_options.py::test_antithetic_se_uses_pairs_and_invalid_mc`.

Learning: [06_trees_and_monte_carlo.md](../docs/model_development_learning_guide/06_trees_and_monte_carlo.md).

Numerical receipt: [derivatives](../artifacts/upgrade_phase2_2026-11-16/verification.json).

### B5.1 ? Dated Black caplets/floorlets and European swaptions

Source: [src/fi_platform/pricing/rate_options.py](../src/fi_platform/pricing/rate_options.py).

Tests: `tests/test_rate_options_surface.py::test_dated_black_parity_fixings_and_dual_curves`, `tests/test_rate_options_surface.py::test_caplet_quantlib_engines`, `tests/test_rate_options_surface.py::test_dated_swaption_quantlib_black_and_hull_white`.

Learning: [07_rate_options.md](../docs/model_development_learning_guide/07_rate_options.md).

Numerical receipt: [derivatives](../artifacts/upgrade_phase2_2026-11-16/verification.json).

### B5.2 ? Model-based rate options and sensitivity

Source: [src/fi_platform/pricing/rate_options.py](../src/fi_platform/pricing/rate_options.py), [src/fi_platform/validation/options_reference.py](../src/fi_platform/validation/options_reference.py).

Tests: `tests/test_rate_options_surface.py::test_gaussian_caplet_exchange_against_integrated_payoff`, `tests/test_rate_options_surface.py::test_jamshidian_mc_and_parity`, `tests/test_rate_options_surface.py::test_cir_pde_reference_semigroup_and_grid_convergence`, `tests/test_rate_options_surface.py::test_mc_finite_bump_sensitivity_reports_sampling_error`.

Learning: [07_rate_options.md](../docs/model_development_learning_guide/07_rate_options.md).

Numerical receipt: [derivatives](../artifacts/upgrade_phase2_2026-11-16/verification.json).

### B6 ? Research implied-volatility surface

Source: [src/fi_platform/pricing/volatility_surface.py](../src/fi_platform/pricing/volatility_surface.py).

Tests: `tests/test_rate_options_surface.py::test_surface_reproduction_and_diagnostics`, `tests/test_rate_options_surface.py::test_surface_reports_bad_quotes_and_rejects_domains`.

Learning: [08_volatility_surfaces.md](../docs/model_development_learning_guide/08_volatility_surfaces.md).

Numerical receipt: [derivatives](../artifacts/upgrade_phase2_2026-11-16/verification.json).

### C1 ? Integrated model/option portfolio Greeks and scenarios

Source: [src/fi_platform/risk/revaluation.py](../src/fi_platform/risk/revaluation.py).

Tests: `tests/test_revaluation_risk.py::test_generic_adapter_reconciles_legacy_compiler_and_m4`, `tests/test_revaluation_risk.py::test_signed_option_hedge_hessian_and_taylor_error`, `tests/test_revaluation_risk.py::test_hw_curve_refit_is_distinct_from_frozen_shift_state`.

Learning: [09_portfolio_revaluation_and_risk.md](../docs/model_development_learning_guide/09_portfolio_revaluation_and_risk.md).

Numerical receipt: [risk](../artifacts/upgrade_phase3_2026-11-17/verification.json).

### C2 ? VaR/ES, stress, replay and exception diagnostics

Source: [src/fi_platform/market_risk/revaluation.py](../src/fi_platform/market_risk/revaluation.py).

Tests: `tests/test_model_risk_validation.py::test_factor_forecast_reuses_loss_positive_tail_metrics`, `tests/test_model_risk_validation.py::test_full_revaluation_var_exposes_option_nonlinearity_and_attribution`, `tests/test_model_risk_validation.py::test_replay_is_strictly_lagged_and_future_mutation_cannot_change_forecasts`.

Learning: [09_portfolio_revaluation_and_risk.md](../docs/model_development_learning_guide/09_portfolio_revaluation_and_risk.md).

Numerical receipt: [risk](../artifacts/upgrade_phase3_2026-11-17/verification.json).

### C3 ? Calibration, numerical budgets and governance

Source: [src/fi_platform/validation/derivatives_risk.py](../src/fi_platform/validation/derivatives_risk.py), [src/fi_platform/validation/revaluation_reference.py](../src/fi_platform/validation/revaluation_reference.py).

Tests: `tests/test_model_risk_validation.py::test_calibration_residual_acceptance_is_separate_from_identification`.

Learning: [10_numerical_validation_and_governance.md](../docs/model_development_learning_guide/10_numerical_validation_and_governance.md).

Numerical receipt: [risk](../artifacts/upgrade_phase3_2026-11-17/verification.json).

### D1 ? Typed interfaces, bounded execution and authentication

Source: [src/fi_platform/application/model_contracts.py](../src/fi_platform/application/model_contracts.py), [src/fi_platform/application/model_service.py](../src/fi_platform/application/model_service.py), [src/fi_platform/application/api.py](../src/fi_platform/application/api.py).

Tests: `tests/test_model_application.py::test_strict_domain_and_resource_contracts`, `tests/test_model_application.py::test_api_authentication_is_required_even_without_environment_token`, `tests/test_model_application.py::test_http_retrieval_and_download_use_same_persisted_run`.

Learning: [11_model_application_engineering.md](../docs/model_development_learning_guide/11_model_application_engineering.md).

Numerical receipt: [application](../artifacts/upgrade_phase4_2026-11-17/verification.json).

### D2 ? Persisted runs, migrations and reproducible artifacts

Source: [src/fi_platform/model_storage.py](../src/fi_platform/model_storage.py), [src/fi_platform/migrations.py](../src/fi_platform/migrations.py), [src/fi_platform/application/model_service.py](../src/fi_platform/application/model_service.py).

Tests: `tests/test_model_application.py::test_real_engine_run_is_persisted_and_reopened`, `tests/test_model_application.py::test_sqlite_upgrade_transaction_and_rollback`, `tests/test_model_application.py::test_postgres_upgrade_rollback_and_model_persistence`, `tests/test_model_application.py::test_artifact_tampering_and_unregistered_names_rejected`.

Learning: [11_model_application_engineering.md](../docs/model_development_learning_guide/11_model_application_engineering.md).

Numerical receipt: [application](../artifacts/upgrade_phase4_2026-11-17/verification.json).

### D3 ? Failures, locks, interruption and structured logging

Source: [src/fi_platform/application/model_service.py](../src/fi_platform/application/model_service.py).

Tests: `tests/test_model_application.py::test_failure_is_durable_and_does_not_expose_exception`, `tests/test_model_application.py::test_lock_and_crash_recovery_do_not_claim_success`, `tests/test_model_application.py::test_separate_artifact_stores_cannot_recover_each_others_runs`.

Learning: [11_model_application_engineering.md](../docs/model_development_learning_guide/11_model_application_engineering.md).

Numerical receipt: [application](../artifacts/upgrade_phase4_2026-11-17/verification.json).

### E1 ? Chronological folds, overlap purge and forecast isolation

Source: [src/fi_platform/timeseries/walk_forward.py](../src/fi_platform/timeseries/walk_forward.py), [src/fi_platform/ml/walk_forward.py](../src/fi_platform/ml/walk_forward.py).

Tests: `tests/test_walk_forward.py::test_information_time_purge_and_rolling`, `tests/test_walk_forward.py::test_fold_predictions_do_not_see_future_targets_and_fit_failures_are_retained`.

Learning: [12_walk_forward_and_credit_calibration.md](../docs/model_development_learning_guide/12_walk_forward_and_credit_calibration.md).

Numerical receipt: [temporal](../artifacts/upgrade_phase5_2026-11-17/acceptance/verification.json).

### E2 ? Baseline promotion and hyperparameter discipline

Source: [src/fi_platform/ml/promotion.py](../src/fi_platform/ml/promotion.py).

Tests: `tests/test_walk_forward.py::test_promotion_consistency_not_single_winning_fold`, `tests/test_walk_forward.py::test_selection_rejects_contaminated_scores`, `tests/test_walk_forward.py::test_promotion_failed_fold_not_fallback_and_complexity_tie`.

Learning: [12_walk_forward_and_credit_calibration.md](../docs/model_development_learning_guide/12_walk_forward_and_credit_calibration.md).

Numerical receipt: [temporal](../artifacts/upgrade_phase5_2026-11-17/acceptance/verification.json).

### E3 ? Residual/regime, feature/seed, calibration and explanations

Source: [src/fi_platform/ml/walk_forward.py](../src/fi_platform/ml/walk_forward.py), [src/fi_platform/validation/walk_forward.py](../src/fi_platform/validation/walk_forward.py).

Tests: `tests/test_walk_forward.py::test_every_ml_candidate_has_independent_scoring_adapter`, `tests/test_walk_forward.py::test_arima_manual_filter_and_future_outcome_mutation`.

Learning: [12_walk_forward_and_credit_calibration.md](../docs/model_development_learning_guide/12_walk_forward_and_credit_calibration.md).

Numerical receipt: [temporal](../artifacts/upgrade_phase5_2026-11-17/acceptance/verification.json).

### E4 ? Credit selection/calibration, discrimination and financial loss

Source: [src/fi_platform/credit/temporal.py](../src/fi_platform/credit/temporal.py), [src/fi_platform/credit/service.py](../src/fi_platform/credit/service.py).

Tests: `tests/test_walk_forward.py::test_credit_calibration_labels_cannot_select_regularization`, `tests/test_walk_forward.py::test_credit_test_labels_cannot_change_frozen_card`, `tests/test_walk_forward.py::test_credit_preserves_financial_and_scoring_checks`.

Learning: [12_walk_forward_and_credit_calibration.md](../docs/model_development_learning_guide/12_walk_forward_and_credit_calibration.md).

Numerical receipt: [temporal](../artifacts/upgrade_phase5_2026-11-17/acceptance/verification.json).

## Cross-cutting specification coverage

- Audit before extension: gap assessment, Phase 0 baseline and original implementation plan.
- Priorities A/B/C/D/E: capability groups above; D security, Docker and CI also require exact-revision hosted release gates.
- Mathematical/educational requirement: chapters 02?12 and foundations chapter 01; notebook 15 and interview demo.
- Independent-verification requirement: each technical method above, plus shared-component limitations; no human external approval.
- Final deliverables: architecture, source/tests/CI, this inventory, limitations, reproduction and Phase 6 report.
- Professional/data boundary: public Treasury and synthetic studies only; preserve original raw-v1 and current bp-8dp-v2 evidence.

See [final state definitions](upgrade_phase6_report.md), [limitations](upgrade_limitations.md) and [interview route](upgrade_interview_walkthrough.md).
