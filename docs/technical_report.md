# Technical project report — release 0.13.0

## Objective and implemented system

The project transforms public Treasury observations into reproducible fixed-income
pricing/risk and statistical/model-validation evidence, with a separate explicitly
synthetic credit extension. A shared Python service exposes those engines through
FastAPI and an eleven-page Streamlit workstation. SQL, immutable source evidence,
chronological study design, financial conventions and approval restrictions are
first-class parts of the result, not hidden implementation details.

The project is intended for research and technical interviews. It is not an approved
trading, regulatory-risk or lending system. Some capabilities calculate new results
interactively; extensive model studies remain labelled frozen historical evidence.
See [architecture](architecture.md) and [application guide](application.md) for the
actual boundaries, interfaces, authentication, persistence and startup commands.

## Data and conventions

Ten Treasury par tenors span 3 months to 30 years. One selected dataset version per
year gives 40,020 rows in 2010–2025, including ten null values on a nonpublication
placeholder date. There are 40,010 valid values. The preserved SQLite archive has
additional retained versions: it must not be pooled without a selection policy.
FRED reconciliation corroborates publication/normalization but is not a genuinely
independent market source. Later snapshots are not point-in-time historical vintages.

The 2026 operations branch is a separate cloud ingestion product. It does not silently
enter frozen study training/test sets. No employer/client market data are used.

| Quantity | Convention / interpretation |
|---|---|
| Input yield | Decimal annual Treasury par quote; percent UI input explicitly divided by 100 |
| Basis point | 0.0001 in decimal rate units |
| M2 instrument | Idealized synthetic unit-par semiannual cash flows with explicit stub/gap assumptions |
| Discount factor | `D(t) = exp(-z(t) t)` for continuous zero rate `z` |
| Forward | `[log D(t1) - log D(t2)] / (t2-t1)`; finite interval, not instantaneous forward |
| Bond PV | Sum of cash flow times settlement-relative discount factors |
| Clean price | Dirty price less accrued interest under the stated instrument day count |
| YTM | Root of discounted cash flows under explicit frequency/compounding/time-basis conventions |
| DV01 | Documented positive-duration convention; signed PV01 reported separately |
| Key-rate risk | Continuous-zero curve bucket perturbations; not par-quote hedge calibration |
| VaR / ES | Loss quantile / tail expectation on specified scenarios and observation horizon |
| Mean forecast | Next observed 10Y par-yield change, bp |
| Direction forecast | Probability the next change is positive; ties classified not-up |
| Variance target | Next squared change, bp²; noisy conditional second-moment proxy |
| Credit EL | Nominal PD × LGD × EAD; no lifetime ECL or discounted recovery claim |

Full formulas/edge cases are in the M2–M10 methodology documents. The application
preserves those conventions and rejects incompatible/unsupported inputs. There is
no silent substitute for a rejected curve or missing required dataset.

## Numerical issue: diagnosis, repair and revalidation

M8 found that two mathematically equivalent causal feature builders differed by at
most 5.6399e-14, yet LightGBM changed 61 held-out predictions, by up to 0.879522133 bp.
Discrete split boundaries make tiny input differences potentially consequential.
Identical-input library/tree agreement alone was therefore insufficient.

The repair introduces **bp-8dp-v2**: round the six basis-point features to eight
decimal places before both fitting and inference, retain that contract on the model,
and implement the same stated precision separately in the validator using decimal
quantization. Precision is far below source quote resolution. Raw-v1 remains
available only to reproduce historical studies; old evidence is not rewritten.

The full repaired source feature reconstruction matches exactly. Maximum prediction
difference is 0 bp, with zero affected observations. Positive/negative 1e-12 probes
and separate tree traversal pass. This closes the measured arithmetic defect, not
every mathematically possible rounding or tree-boundary case. A different contract
requires refitting, versioning and revalidation rather than modifying old scores.

Re-running the predeclared validation selection under the new contract selects
**XGBoost d3** for the mean target, so validation was expanded to cover its JSON
tree arrays independently, including float32 strict-threshold and leaf-accumulation
semantics. The prior LightGBM model remains a challenger. The current detailed
registry contains five models, 18 numerical checks, 60 sensitivities and 120
historical monthly reviews. The wider application inventory lists 54 supervised/
baseline/credit model-target entries and explicitly distinguishes candidate testing
from detailed reference validation; it does not relabel every candidate as approved.

## Empirical findings, including negative results

- The repaired selected mean model has test RMSE about **5.456111 bp**, versus
  **5.338258 bp** for zero change. It still loses to its baseline.
- Direction log loss remains approximately **0.694204**, versus **0.690358** for
  the training-frequency baseline.
- Variance QLIKE remains approximately **4.358670**, versus **4.327104** for rolling-60.
- Four historical curve dates remain rejected under unchanged gates. Investigation
  closure means a documented disposition, not that those dates became eligible.
- M5 P&L is hypothetical, frozen-date repricing using Treasury-par changes as zero-rate
  proxies; it is not real trading performance.
- M10's synthetic test AUC is approximately **0.724917**. Average PD **6.7740%** is below
  observed synthetic defaults **7.6823%**; EL **$2.699m** is below synthetic realized
  loss **$3.014m**. The test sample was not recalibrated to conceal this difference.

The validation disposition remains research-only with restrictions. Technical
reference code is not organizationally independent approval. Previously examined
2024–2025 data cannot become an untouched holdout through code changes.

## Testing and reproducibility design

Tests cover numerical/financial edge cases, causal features, negative approval
controls, SQL ingestion/replay, case transitions/concurrency, authenticated API
requests, bounded workloads, UI interactions and rejection states. Separate scripts
run substantial financial benchmark studies. Nine historical notebooks execute in
fresh kernels; the repaired research output is separate from their archived results.

Application tests exercise data → eligible curve → price → risk with matching
dataset provenance and an explicit rejected-date path. Black-box HTTP acceptance
checks authenticate, price a bond, reject a curve, review only a synthetic case,
preserve no-live-approval status and verify dashboard health. Container CI repeats
these checks against PostgreSQL-backed investigations. Request timings are measured
smoke evidence, not a sustained throughput/load/HA certification.

Dependency hashes, official image digests, immutable Action commits, source hashes,
dataset IDs and preserved release artifacts support repeatability. Secrets remain
outside version control. Full reachable-history pattern scanning and dependency
advisory scanning supplement integrity checks; none constitutes a penetration test.

## Decisions and remaining external conditions

The system favors explicit local/private deployment over an unreviewed public
service, selected dataset versions over pooled historical duplicates, and visible
model restrictions over optimistic completion labels. PostgreSQL and local SQLite
investigations share transactional logic. The owner-authenticated application adds
identity checks without claiming a full enterprise authorization system.

Prospective performance requires genuinely future observations and a protocol fixed
before outcomes are inspected. Independent human model validation requires another
qualified reviewer. Real lending use requires governed borrower/default/recovery
data and use-specific validation. Actual scheduled GitHub execution must be observed
as a `schedule` event; a manual trigger is not equivalent. These conditions cannot
be manufactured by adding code or automatically closing cases.
