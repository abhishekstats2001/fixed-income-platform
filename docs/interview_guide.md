# Interview demonstration and technical defense

Use the current application and validated research evidence. Say **public-data
research platform**, not production trading/lending system or independently approved
institutional model. Do not claim positive predictive performance where baselines win.

## A 15-minute demonstration

1. **0–2 minutes:** Explain source data, tenors, selected annual vintages, raw hashes
   and the difference between 40,020 selected observations and 77,520 archived rows.
2. **2–4 minutes:** Compare an eligible curve and rejected 2022-12-30 curve. Explain
   why constant-maturity par yields are not OIS discount factors.
3. **4–6 minutes:** Price a bond, show accrued/clean/dirty values and solve YTM. Change
   the yield by 1 bp; explain the sign/units of DV01 and key-rate risk.
4. **6–8 minutes:** Change VaR confidence/horizon. Explain the frozen-date hypothetical
   P&L, Gaussian assumptions, ES and backtest exception interpretation.
5. **8–11 minutes:** Show ML baselines and negative results. Explain chronological
   training, reused holdout and why a passing numerical check is not forecasting alpha.
6. **11–13 minutes:** Demonstrate the reproduced LightGBM arithmetic issue and its
   versioned repair. Show separate tree traversal and retained no-live-approval status.
7. **13–15 minutes:** Review a synthetic exception with an evidence note, demonstrate a
   stale-version conflict, and show the explicitly synthetic credit calibration gap.

## Questions to defend without reading generated answers

| Question | What a defensible answer must cover |
|---|---|
| Why is a Treasury par curve not an OIS curve? | Instrument cash flows, coupon bootstrap, collateral/discounting, executable quotes versus constant-maturity estimates. |
| Clean versus dirty price? | Accrual convention, settlement, coupon schedule; dirty = clean + accrued with consistent normalization. |
| YTM versus curve discounting? | Single internal rate versus maturity-dependent discount factors; coupon reinvestment assumptions. |
| DV01 sign and units? | Currency change for one bp; positive duration bond price falls when yield rises; distinguish signed PV01 from positive DV01 conventions. |
| Key rates versus market-quote risk? | Continuous-zero node shocks here; a full quote hedge requires rebootstrap/recalibration and a quote-to-curve Jacobian. |
| Why not force an eligible curve on every date? | Numerical/financial gates can correctly reject inappropriate model behavior. Availability is not correctness. |
| VaR versus ES? | Quantile versus tail mean, distribution/horizon and sparse-tail uncertainty; no automatic regulatory compliance. |
| What is the backtest P&L? | Hypothetical risk-only repricing at frozen valuation date, not actual trading returns with carry/roll/fees. |
| What did ML achieve? | Comparative research, including baseline failures; no claimed alpha. Explain validation selection before final outcome scoring. |
| Was the test set untouched? | Chronological within a fit, but already examined across milestones; new prospective evidence is still needed. |
| Why did 1e-14 arithmetic differences matter? | Discontinuous tree splits; reproducible preprocessing contract, separate reconstruction and negative controls—not wider comparison tolerances. |
| Is rounding universally harmless? | No. Precision is a versioned modeling assumption; boundary cases remain possible and models must be refit/revalidated. |
| What does independent validation mean? | Separate formulas challenge code, but same developer/libraries are not organizational independence or human signoff. |
| Can all 478 exceptions be closed automatically? | No. Breaches are candidates; classification requires evidence and authenticated review. Synthetic cases must remain labelled. |
| How does concurrent case review work? | Expected version, atomic conditional update, event insert in one transaction; stale writer rejected, reload required. |
| Why synthetic credit? | Original specification permits it; transparent mechanism/cohort maturity, useful implementation checks, no real lending suitability. |
| How are LGD/EAD modeled? | Pooled training defaults; CCF on undrawn exposure; nominal PD × LGD × EAD; no individual recovery uncertainty/lifetime ECL claim. |
| What survives laptop shutdown? | GitHub-hosted configured ingestion and operations branch; local UI/processes stop. Configured schedule versus observed event history must be distinguished. |
| What does a hash prove? | Equality/integrity against a specified version, not economic truth, trustworthy author or immunity to an administrator rewriting everything. |

## Practical exercises

- Reproduce a price from cash flows and explain the QuantLib comparison convention.
- Use a CTE/window query to find each tenor's largest daily move, selecting one
  dataset version per year. Explain why pooling retained parser versions is wrong.
- Change a curve method/date and demonstrate an explicit rejection without a fallback.
- Reproduce raw-v1 versus bp-8dp-v2 prediction differences and inspect one tree split.
- Calculate PD × LGD × EAD for a synthetic case and reconcile aggregate loss.
- Trace one dashboard result through API/service/engine/source hashes.
- Diagnose a deliberately invalid request and an unauthenticated/stale investigation.

Interview readiness also depends on personally performing and explaining these
exercises. Test success and generated documentation cannot certify that understanding.
