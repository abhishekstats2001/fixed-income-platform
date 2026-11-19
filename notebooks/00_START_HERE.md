# Project learning library: yahan se shuru karo

Har original notebook ke **neeche** uski separate learning PDF ka link hai.
Read order: M1 -> M10 -> Phase 0 -> Phase 6. Phase 0 explains why the upgrade
was needed after the original milestones. M1/M2 share one original notebook but
have separate guides; repeated setup in their PDFs is intentional.

## Ek guide kaise padhna hai

1. Objective, data flow and units padho; one-sentence problem statement likho.
2. Recorded findings padho: what improved, what failed, and which claims are unsupported.
3. Notebook cell ke numbered code ko PDF ki line explanation se match karo.
4. Saved output/chart dekho and interpretation box khud explain karo.
5. Source deep dive mein mathematical calculation follow karo; whole repository ke helpers/tests line-by-line included nahi hain.
6. Interview answers cover karke apna answer bolo; then exercises solve karo.
7. Full pinned environment mein notebook Restart Kernel / Run All karke independently reproduce karo. New output directory use karo.

**These PDFs/HTMLs preserve saved notebook outputs.** Documentation build does not
rerun financial studies. Original notebooks and 717-file archive baseline are
unchanged. Old "next milestone" comments describe their historical creation time.
M7/M8 notebook uses legacy raw-v1; stable new research uses bp-8dp-v2 and current
Phase 5 policy retains the simple baselines.

PDF GitHub par click karke preview/download kar sakte ho. HTML ko download karke
browser mein kholo; usmein images embedded hain. Neither reading format needs
Codespaces running. Private repository access still needs your GitHub account.

## Separate guides

### M1: Public data, quality checks aur SQL lineage

[01_M1_M2_Interactive_Walkthrough.ipynb](01_M1_M2_Interactive_Walkthrough.ipynb)

**Uske saath padho:** [Learning PDF](01_M1_Learning_Guide.pdf) | [HTML download](01_M1_Learning_Guide.html) | [Read online](../docs/notebook_learning/01_M1_Learning_Guide.md)

### M2: Par yields se research yield curves

[01_M1_M2_Interactive_Walkthrough.ipynb](01_M1_M2_Interactive_Walkthrough.ipynb)

**Uske saath padho:** [Learning PDF](01_M2_Learning_Guide.pdf) | [HTML download](01_M2_Learning_Guide.html) | [Read online](../docs/notebook_learning/01_M2_Learning_Guide.md)

### M3: Dated bonds, clean/dirty price, YTM aur swaps

[02_M3_Pricing_Walkthrough.ipynb](02_M3_Pricing_Walkthrough.ipynb)

**Uske saath padho:** [Learning PDF](02_M3_Learning_Guide.pdf) | [HTML download](02_M3_Learning_Guide.html) | [Read online](../docs/notebook_learning/02_M3_Learning_Guide.md)

### M4: Duration, convexity, DV01 aur portfolio shocks

[03_M4_Interest_Rate_Risk_Walkthrough.ipynb](03_M4_Interest_Rate_Risk_Walkthrough.ipynb)

**Uske saath padho:** [Learning PDF](03_M4_Learning_Guide.pdf) | [HTML download](03_M4_Learning_Guide.html) | [Read online](../docs/notebook_learning/03_M4_Learning_Guide.md)

### M5: Loss distributions, VaR, Expected Shortfall aur backtesting

[04_M5_Market_Risk_Walkthrough.ipynb](04_M5_Market_Risk_Walkthrough.ipynb)

**Uske saath padho:** [Learning PDF](04_M5_Learning_Guide.pdf) | [HTML download](04_M5_Learning_Guide.html) | [Read online](../docs/notebook_learning/04_M5_Learning_Guide.md)

### M6: Statistics, chronological forecasts aur conditional volatility

[05_M6_Statistics_Time_Series_Walkthrough.ipynb](05_M6_Statistics_Time_Series_Walkthrough.ipynb)

**Uske saath padho:** [Learning PDF](05_M6_Learning_Guide.pdf) | [HTML download](05_M6_Learning_Guide.html) | [Read online](../docs/notebook_learning/05_M6_Learning_Guide.md)

### M7: Machine learning, baseline discipline aur explainability

[06_M7_Machine_Learning_Walkthrough.ipynb](06_M7_Machine_Learning_Walkthrough.ipynb)

**Uske saath padho:** [Learning PDF](06_M7_Learning_Guide.pdf) | [HTML download](06_M7_Learning_Guide.html) | [Read online](../docs/notebook_learning/06_M7_Learning_Guide.md)

### M8: Model challenge, residuals, drift aur governance

[07_M8_Model_Validation_Walkthrough.ipynb](07_M8_Model_Validation_Walkthrough.ipynb)

**Uske saath padho:** [Learning PDF](07_M8_Learning_Guide.pdf) | [HTML download](07_M8_Learning_Guide.html) | [Read online](../docs/notebook_learning/07_M8_Learning_Guide.md)

### M9: Market-data exceptions aur investigation history

[08_M9_Exception_Monitoring_Walkthrough.ipynb](08_M9_Exception_Monitoring_Walkthrough.ipynb)

**Uske saath padho:** [Learning PDF](08_M9_Learning_Guide.pdf) | [HTML download](08_M9_Learning_Guide.html) | [Read online](../docs/notebook_learning/08_M9_Learning_Guide.md)

### M10: Synthetic credit scorecard, PD/LGD/EAD aur migration

[09_M10_Credit_Risk_Walkthrough.ipynb](09_M10_Credit_Risk_Walkthrough.ipynb)

**Uske saath padho:** [Learning PDF](09_M10_Learning_Guide.pdf) | [HTML download](09_M10_Learning_Guide.html) | [Read online](../docs/notebook_learning/09_M10_Learning_Guide.md)

### Phase 0: Existing repository audit aur upgrade design

[Phase 0 audit](../docs/upgrade_gap_assessment.md)

**Uske saath padho:** [Learning PDF](00_Phase0_Learning_Guide.pdf) | [HTML download](00_Phase0_Learning_Guide.html) | [Read online](../docs/notebook_learning/00_Phase0_Learning_Guide.md)

### Phase 1: Vasicek, CIR aur Hull-White short-rate models

[10_Phase1_Short_Rate_Models.ipynb](10_Phase1_Short_Rate_Models.ipynb)

**Uske saath padho:** [Learning PDF](10_Phase1_Learning_Guide.pdf) | [HTML download](10_Phase1_Learning_Guide.html) | [Read online](../docs/notebook_learning/10_Phase1_Learning_Guide.md)

### Phase 2: Options, numerical pricing aur volatility surfaces

[11_Phase2_Derivatives.ipynb](11_Phase2_Derivatives.ipynb)

**Uske saath padho:** [Learning PDF](11_Phase2_Learning_Guide.pdf) | [HTML download](11_Phase2_Learning_Guide.html) | [Read online](../docs/notebook_learning/11_Phase2_Learning_Guide.md)

### Phase 3: Nonlinear option portfolios, P/Q risk aur model challenge

[12_Phase3_Portfolio_Risk.ipynb](12_Phase3_Portfolio_Risk.ipynb)

**Uske saath padho:** [Learning PDF](12_Phase3_Learning_Guide.pdf) | [HTML download](12_Phase3_Learning_Guide.html) | [Read online](../docs/notebook_learning/12_Phase3_Learning_Guide.md)

### Phase 4: API, dashboard, persisted runs aur reproducible execution

[13_Phase4_Model_Application.ipynb](13_Phase4_Model_Application.ipynb)

**Uske saath padho:** [Learning PDF](13_Phase4_Learning_Guide.pdf) | [HTML download](13_Phase4_Learning_Guide.html) | [Read online](../docs/notebook_learning/13_Phase4_Learning_Guide.md)

### Phase 5: Walk-forward selection aur separated credit calibration

[14_Phase5_Walk_Forward.ipynb](14_Phase5_Walk_Forward.ipynb)

**Uske saath padho:** [Learning PDF](14_Phase5_Learning_Guide.pdf) | [HTML download](14_Phase5_Learning_Guide.html) | [Read online](../docs/notebook_learning/14_Phase5_Learning_Guide.md)

### Phase 6: Final evidence, independent demo aur interview defence

[15_Phase6_Interview_and_Evidence.ipynb](15_Phase6_Interview_and_Evidence.ipynb)

**Uske saath padho:** [Learning PDF](15_Phase6_Learning_Guide.pdf) | [HTML download](15_Phase6_Learning_Guide.html) | [Read online](../docs/notebook_learning/15_Phase6_Learning_Guide.md)

## Scope and evidence

- [Coverage/hash/layout verification](../docs/notebook_learning/verification.json)
- [Build and verification instructions](../docs/notebook_learning/README.md)
- [Detailed line/source/output manifest](../docs/notebook_learning/manifest.json)
- [Final model limitations](../docs/upgrade_limitations.md)

The guides help you study; they do not certify personal interview mastery,
organizational independent validation or live trading/lending readiness.
