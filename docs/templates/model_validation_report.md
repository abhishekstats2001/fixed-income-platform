# Model validation report template

## Document control

- Model ID, version and intended use:
- Development owner and validator roles:
- Actual reviewer names/signoffs (leave unclaimed when absent):
- Technical independence and organizational independence, separately:
- Source commit, input hashes, configuration and review date:

## Purpose, methodology and development record

- Objective and measurable target/horizon/units:
- Conceptual framework and mathematical assumptions:
- Data source, vintage, exclusions and quality findings:
- Feature engineering and observation/availability timestamps:
- Parameter estimation, calibration and selection protocol:
- Implementation, model outputs and benchmark:
- Intended and prohibited uses:

## Validation methodology and results

For every check record scope, evidence path/hash, tolerance, result and limitation.

| Area | Evidence | Acceptance rule | Result | Limitation |
|---|---|---|---|---|
| Conceptual soundness | | | | |
| Separate benchmark and numerical verification | | | | |
| Data/feature/selection leakage | | | | |
| Sensitivity and numerical boundaries | | | | |
| Parameter/behavioral stability | | | | |
| Out-of-sample evaluation and backtesting | | | | |
| Residual dependence and calibration | | | | |
| Overfit/generalization gap | | | | |
| Explainability | | | | |

## Monitoring policy

- Frozen model vintage, reference period, outcome availability and as-of dates:
- Data drift, conditional calibration/concept-change proxies and limitations:
- Performance deterioration metrics and parameter stability measures:
- Thresholds, rationale, minimum sample, insufficient-data behavior:
- Replay versus live operation, review owner and response:
- Shadow refits versus approved production model changes:

## Findings, limitations and recommendations

| Finding ID | Severity | Evidence | Recommendation | Owner role | Status |
|---|---|---|---|---|---|

Record weaknesses and negative results. Do not close findings merely because a
software test passes. State shared dependencies, missing organizational
independence, reused holdouts, revision bias and statistical uncertainty.

## Disposition

Separate execution completion, technical checks, research restrictions and
actual live-use approval. Numerical failures block use. A generated report
does not constitute human independent review or regulatory approval.
