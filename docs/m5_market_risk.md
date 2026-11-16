# M5 market risk: assumptions, methods and acceptance

> Historical milestone methodology and results. All M1-M10 modules and the integrated application were subsequently implemented. For current original-scope acceptance, see [the evidence map](original_scope_acceptance.md). Current repaired ML/validation evidence is under `artifacts/remediation_v2/`; historical counts and future-work statements below describe the original milestone.

Release 0.7.0 implements the original M5 research scope on the M3/M4 instruments.
The main deliverable is a reproducible study, not a production risk limit system.
Open `notebooks/04_M5_Market_Risk_Walkthrough.ipynb` or its HTML reading copy:
11 executed code cells and six figures expose the results, assumptions and limits.

## Original requirements mapped to implementation

| Requirement | Implementation and evidence |
|---|---|
| Historical VaR | Equal-weight observed joint factor shocks, full frozen-date repricing, explicit empirical quantile |
| Parametric VaR | Delta-normal mean/covariance model, signed positions, analytic normal tail |
| Monte Carlo VaR | Seeded correlated Gaussian factor draws and full nonlinear repricing; exact-distribution sampling study |
| Expected Shortfall | Fractional empirical tail-mass integral for historical/MC; analytic Gaussian ES; portfolio contributions |
| Historical stress | Explicit 2013, 2020 and 2022 endpoint moves, source dates and complete key shock vectors |
| Hypothetical stress | Parallel up/down, steepener, flattener, projection-only; full position and portfolio P&L |
| Portfolio risk aggregation | Joint scenario losses before tail calculation; standalone risks and additive ES/Euler contributions |
| Backtesting | Strictly lagged rolling forecasts, exceptions/excess losses, Kupiec, independence/conditional coverage and exact binomial checks |
| Confidence/horizon assumptions | Default 95%/99%, 1/10 observation intervals, named mean/covariance assumptions, one-interval backtests |
| Rolling estimates and model comparison | All three methods on identical dates, VaR/ES series, exception rates and quantile scores |
| Statistical interpretation and limitations | Sparse-tail flags, small-sample cautions, unestimable independence states and boundaries documented below |

Implementation: `src/fi_platform/market_risk/`; configurations:
`config/market_risk/`; tests: `tests/test_market_risk.py`; numerical study:
`scripts/verify_market_risk.py`; evidence: `artifacts/m5_market_risk/`.

## What the data represents

The checksum-pinned M1 selected-vintage CSV contains Treasury par yields in
decimal units, not zero rates. Tenor vectors use 3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y,
10Y, 20Y and 30Y. Expected date lists are taken from the independently audited
reference-observed calendars. Duplicate date/tenor rows, mixed annual vintages,
wrong units and checksum mismatches fail. Missing tenors/expected dates remain
missing: there is no forward fill or interpolation across missing time points.

The archive has 4,002 date rows, of which 4,001 have complete vectors. The
2010-10-11 row is incomplete and retained as a gap. Any calibration window or
stress interval crossing invalid data fails or is explicitly listed as skipped.

The default study deliberately uses a **synthetic USD bond/swap portfolio and
synthetic base curves**, with observed Treasury **par-yield changes mapped to
joint additive zero-rate proxy shocks**. This mapping is required explicitly in
the request. It is not a claim that Treasury par rates are zero rates, that all
swap curves have Treasury volatility, or that projection-basis risk is captured.
There is no market par-quote recalibration in M5. M3's gated M2 curve loader is
reused if an eligible M2 base curve is requested; rejected base curves remain
blocked. Historical proxy shocks do not convert rejected M2 models into approvals.

The selected data vintages were archived later than the observation dates.
**Chronological splitting does not remove historical revision bias.** This is
not a point-in-time revision database. All source, calendar and portfolio hashes
are included in the report.

## Loss, valuation and holding period

Loss is `L = -(V_shocked - V_base)`. A gain is a negative loss. VaR/ES are not
floored at zero. All positions have one currency and valuation date; quantities
may be negative. No FX conversion or cross-date value aggregation is implied.

The compiled scenario pricer expresses supported cash-flow values as
`V(s) = sum_j c_j * exp(a_j @ s)`, with decimal zero-rate shocks `s`. Fixed
payments use discount exposures. A projected simple floating coupon splits into
its projection discount-ratio term and its remaining payment-discount term.
Historical fixings remain fixed. P&L is evaluated with `expm1` to reduce
cancellation; this is full nonlinear repricing for the supported formulas,
not delta-only pricing. Extreme/nonfinite scenarios fail; no draws are silently
discarded or clipped. The implementation is checked against the scalar M3 pricer.

Positions, valuation date, accrued interest and cash-flow entitlement are frozen.
There is **no aging, carry, cash settlement, trading or transaction-cost P&L**.
This is risk-only hypothetical P&L. A one-step holding period is the interval
between consecutive expected publication observations, which can span a weekend
or holiday. Multi-step scenarios aggregate changes and still reprice at the
frozen date. The reported h-step measure is not a complete realized h-day return.

## VaR and Expected Shortfall

VaR is a specified loss quantile; it is not a maximum possible loss. ES measures
the average worst-tail loss. These meanings follow the
[BIS market-risk terminology](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/10/inforce/2023-01-01/published/2020-03-27).
Implementing the measures does not establish regulatory compliance.

For confidence `alpha`, empirical VaR is the left inverse of the empirical CDF:
the sorted observation at `ceil(alpha*N)` using one-based indexing. Empirical ES
integrates exactly the worst `(1-alpha)*N` observations, including a fractional
boundary observation. Ties at that boundary share weight equally. This avoids
the bias of simply averaging every loss greater than or equal to VaR.

The report shows effective tail observations and a descriptive sparse-tail flag
when fewer than 20 are available. This is a reporting heuristic, not a guarantee
of adequate statistical precision. With 250 observations at 99%, only 2.5 tail
observations contribute. Overlapping multi-step changes are additionally dependent.

### Historical model

Replay equal-weight observed factor changes through the scenario pricer. For h
steps, use actual sums of h consecutive daily changes, not square-root scaling.
With 250 increments and h=10, there are 241 overlapping historical scenarios.
Their dependence is explicitly retained; they are not 241 independent tail events.
Historical simulation is limited by the sample and cannot invent unseen regimes.

### Parametric model

Let `G` contain position PV deltas by factor, `mu` the assumed daily factor mean
and `Sigma` the sample covariance (`ddof=1`). For portfolio delta `g=sum(G)`:

`mean_loss = -h*g@mu`

`sigma_loss = sqrt(h*g@Sigma@g)`

`VaR_alpha = mean_loss + sigma_loss*z_alpha`

`ES_alpha = mean_loss + sigma_loss*phi(z_alpha)/(1-alpha)`

The default mean policy is explicitly zero; sample mean is also supported.
This model assumes iid Gaussian daily increments and locally linear P&L. Mean
scales by h, covariance by h; neither is annualized. Covariance is checked for
symmetry and positive semidefiniteness. Only numerical-roundoff negative
eigenvalues are clipped; materially invalid matrices fail. Singular covariance
is supported without an arbitrary ridge adjustment.

### Monte Carlo model

An eigenvalue square root of covariance generates correlated Gaussian h-step
shocks with mean `h*mu` and covariance `h*Sigma`. Each scenario is fully repriced.
The default static study uses 20,000 draws, rolling study 4,000 per date, with
explicit deterministic seeds. Reproducibility is numerical within environment
tolerance; eigensystem orientation can vary across platforms.

Nonlinear repricing does not remove the Gaussian/iid distribution assumptions,
volatility-regime risk or parameter-estimation uncertainty. A separate benchmark
uses an exact zero-bond loss distribution, three seeds and 1,000/5,000/20,000/
100,000 draws. Sampling error need not decrease monotonically for an individual
seed. More simulations do not cure misspecified factor distributions.

For a zero bond with base PV `P`, maturity `t`, and rate shock `sigma*Z`, define
`a=t*sigma` and `z=Phi_inverse(alpha)`. Exact nonlinear loss tails are:

`VaR = P*(1-exp(-a*z))`

`ES = P*(1-exp(a*a/2)*normal_survival(z+a)/(1-alpha))`.

## Aggregation and attribution

Each scenario applies the same factor vector to every position. Position losses
are summed before portfolio VaR/ES are calculated. Standalone VaRs are shown for
comparison but are not added as a substitute for portfolio VaR; empirical VaR
need not be subadditive. Net-zero portfolios remain valid without dividing by NPV.

Historical/MC position ES contributions use the **portfolio** tail weights and
sum exactly to portfolio ES up to rounding. For Gaussian risk, Euler contributions
use position mean loss and `Cov(L_i,L_portfolio)/sigma_portfolio` multiplied by
the appropriate normal VaR/ES coefficient. These signed contributions reconcile
to total risk. If portfolio variance is zero, only mean contributions remain.

## Stress testing

Three historical endpoint moves are replayed: 2013-05-01 to 2013-09-05;
2020-02-19 to 2020-03-18; 2022-01-03 to 2022-10-24. Event endpoints must be observed,
ordered and no later than the portfolio valuation date. Intermediate gaps fail.
These episodes represent rate changes only, not credit/liquidity crisis losses,
and endpoint changes do not measure maximum intraperiod loss.

Five hypothetical stresses are supplied: +200bp parallel, -100bp parallel,
100bp steepener, 100bp flattener and +100bp projection-only. A positive steepener
means shortest key -m and longest +m, with intermediate moves linear in tenor
years; the flattener reverses it. Full vectors and signed position P&Ls are saved.
Stress scenarios have no assigned probability and are distinct from VaR forecasts.

## Rolling backtest and exception analysis

The frozen portfolio is dated 2025-01-02. The default static calibration has 250
increments from 2024-01-02 through 2025-01-02. Rolling one-interval forecasts
cover 248 dates from 2025-01-03 through 2025-12-31, with 1,488 rows across three
methods and two confidence levels. Each forecast uses only preceding increments;
the outcome increment is excluded. Every row saves training dates, forecast
as-of date, outcome date, VaR, ES, loss, exception and excess loss.

An exception is strictly `loss > VaR`; equality is not an exception. Missing
training/outcome observations are reported as skipped, and independence tests
do not create transitions across skipped dates. Multi-step overlapping outcomes
are not fed into the one-step coverage/independence tests.

Kupiec unconditional coverage compares the expected and observed exception
probabilities through a likelihood-ratio statistic. Christoffersen independence
compares pooled versus previous-exception-dependent transition probabilities.
Conditional coverage adds the two statistics. Chi-square reference distributions
have one, one and two degrees of freedom respectively. Implementation and a
published numeric example are checked against
[MathWorks coverage documentation](https://www.mathworks.com/help/risk/varbacktest.cc.html)
and [proportion-of-failures documentation](https://www.mathworks.com/help/risk/varbacktest.pof.html).

Zero/all-exception cases use well-defined binomial likelihood limits. If one
previous-state class has no observations, independence/conditional coverage is
reported as not estimable, not passed. Exact binomial p-values and 95% exception
rate confidence intervals supplement asymptotic tests. Sparse transitions and
small expected exception counts are flagged. A high p-value does not validate
the model; tests can have very low power in a short tail sample.

Mean quantile (pinball) loss provides model comparison on the same dates. An ES
tail residual is also reported descriptively:
`(L-VaR)*I(L>VaR)/(1-alpha) - (ES-VaR)`.
It is **not presented as a formal ES backtest**. Full exception dates, losses and
excesses are in `exceptions.csv`; no model is automatically approved from these
statistics. The default 95% exception counts are 12/11/10 for historical/
parametric/MC, and 99% counts are 1/2/2. These are observations from this study,
not universal model rankings or evidence of regulatory compliance.

## Reproduce and inspect

```powershell
.\.venv\Scripts\python.exe -m fi_platform market-risk --request config/market_risk/study.json --output .tmp/new-m5-study
.\.venv\Scripts\python.exe scripts/verify_market_risk.py --output .tmp/new-m5-verification
.\.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 04_M5_Market_Risk_Walkthrough.ipynb --minimum-plots 6 --output-dir .tmp/new-m5-notebook
```

Output directories must be new. The CLI does not initialize a database. Reports
include complete JSON, forecast comparison CSV, scenario loss distributions,
rolling backtest/exception CSV, Monte Carlo sampling evidence, repricing checks
and checksums. The notebook recalculates the portfolio study from editable
controls and labels the separate saved exact-distribution benchmark as evidence.

## Remaining platform scope

The original M5 research requirements are implemented and verified within these
explicit instrument/data/P&L assumptions. No calibrated swap-basis, credit, FX,
liquidity, carry/aging engine, formal ES validation suite or regulatory approval
is implied. M6 statistics/time-series, M7 ML, the broader M8/M9 validation and
exception workflows, M10 credit and final application integration remain later
milestones. The 13:00 IST daily cloud ingestion and operations-data branch are
preserved; notebook/risk studies are not added to that daily schedule.
