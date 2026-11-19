# P5 | Walk-forward selection aur separated credit calibration

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [14_Phase5_Walk_Forward.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/14_Phase5_Walk_Forward.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

Phase 5 one lucky validation split se methodology improve karta hai. Three chronological validation blocks and two retrospective test blocks evaluate the same candidate family. Complex model tabhi promote hota hai jab aggregate gain, fold wins and worst-fold deterioration gates pass hon. No candidate pass ho toh baseline deliberately retained.

Credit regularisation selection and probability calibration disjoint cohorts use karte hain. Saved study read-only notebook promotion decision recompute karta hai; it does not secretly refit all models on every chart. Full expensive refit has separate CLI/CI evidence.

## 2. Input se output tak flow

Mature labelled rows -> fold train/calibration/evaluation -> causal fit/scoring -> validation-only promotion -> frozen retrospective test -> all-candidate scoring references -> separate credit selection/calibration.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### Temporal information

Origin is forecast information time; target_end label maturity. Training/calibration observations must end before evaluation origin; overlapping future labels purged.

### Promotion gates

Minimum pooled relative gain 1%, wins at least 2/3 validation folds, maximum relative deterioration 10%; near ties prefer simpler model. Multiple gates jointly matter.

### Frozen selection

Test scores not accepted by promotion input. Future test ranking cannot replace predeclared selection.

### Stable features

bp-8dp-v2 quantizes arithmetic reproducibly before discontinuous tree splits. Cross-platform references compare same declared contract.

### Credit separation

Selection cohort chooses regularisation; later disjoint calibration cohort fits sigmoid. Test labels affect neither.

### Retrospective scope

Previously inspected history not untouched holdout. Full statistical study one-step; rolling/overlap mechanics additionally tested synthetically.

## 4. Actual recorded results: kya conclude kar sakte hain

Five folds,270 model/target/fold score rows and 107946 forecasts. Validation blocks 2018-19,2020-21,2022-23; tests 2024 and 2025. Counts are scores/forecasts, not separate independent models.

Final selected models:mean zero_change;direction training_up_rate;variance rolling60. Complex candidates failed declared promotion; this is defensible negative research result.

Credit train 7680, selection 960, calibration 960, test3840. Calibrated logloss.248714 improves prevalence.273613; Brier.067254 worsens raw.067156. Ranking AUC.724917 unchanged.

Mean PD 6.1143% versus default7.6823%; predicted defaults 234.79 versus 295 actual synthetic. Underestimation remains restriction.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: Phase 5: walk-forward forecasting and separate credit calibration

Cell ka kaam / result ka meaning: Verifies full saved study manifest and all reference flags before plotting. Counts are folds/scores, not independent research approvals.

# Phase 5: walk-forward forecasting and separate credit calibration

Har model ko multiple chronological periods mein evaluate karte hain. Better
code does not guarantee a better forecast: this study retains the baselines.
Previously inspected Treasury history and synthetic credit only. No live approval.

This notebook verifies archived evidence and plots actual results; reproduce the
full estimator study with `fi-data walk-forward` and the versioned JSON config.

```python
001 | from pathlib import Path
002 | import json, hashlib, sys
003 | ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p/'src/fi_platform').is_dir())
004 | sys.path.insert(0,str(ROOT/'src'))
005 | import numpy as np
006 | import pandas as pd
007 | import matplotlib.pyplot as plt
008 | from IPython.display import display
009 | OUT=ROOT/'artifacts/upgrade_phase5_2026-11-17/study'
010 | for name,digest in json.loads((OUT/'manifest.json').read_bytes()).items():
011 |     assert hashlib.sha256((OUT/name).read_bytes()).hexdigest()==digest,name
012 | report=json.loads((OUT/'report.json').read_bytes())
013 | assert report['status']=='completed'
014 | assert all(c['passed'] for c in report['references']+report['selected_reference_checks'])
015 | scores=pd.DataFrame(report['scores'])
016 | plt.rcParams.update({'figure.figsize':(11,4),'axes.grid':True,'grid.alpha':.2})
017 | display(pd.DataFrame([{k:f[k] for k in ('name','train_observations','calibration_observations','evaluation_observations','refit_date')} for f in report['folds']]))
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** json, hashlib, sys import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** ROOT mein result store karta hai: next: generator ka pehla matching item leta hai; default na ho aur match absent ho toh StopIteration

**L004:** sys.path.insert: specified index par item insert karta hai

**L005:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L006:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L007:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L008:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L009:** OUT mein result store karta hai: ROOT aur 'artifacts/upgrade_phase5_2026-11-17/study' par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L010:** Har json.loads((OUT / 'manifest.json').read_bytes()).items() item ko (name, digest) assign karke indented body repeat karta hai

**L011:** Condition hashlib.sha256((OUT / name).read_bytes()).hexdigest() == digest true hona required hai; false par AssertionError se cell/check stop hota hai. Message: name

**L012:** report mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L013:** Condition report['status'] == 'completed' true hona required hai; false par AssertionError se cell/check stop hota hai

**L014:** Condition all((c['passed'] for c in report['references'] + report['selected_reference_checks'])) true hona required hai; false par AssertionError se cell/check stop hota hai

**L015:** scores mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L016:** plt.rcParams.update: named entries supplied values se update karta hai

**L017:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                   name  train_observations  calibration_observations  \
0  validation_2018_2019                1625                       126
1  validation_2020_2021                2124                       126
2  validation_2022_2023                2626                       126
3             test_2024                3125                       126
4             test_2025                3375                       126

   evaluation_observations  refit_date
0                      499  2017-12-29
1                      502  2019-12-31
2                      499  2021-12-31
3                      250  2023-12-29
4                      249  2024-12-31
```

> Interpretation / interview mein bolne layak: Verifies full saved study manifest and all reference flags before plotting. Counts are folds/scores, not independent research approvals.

### Cell 4: Information available at each refit

Cell ka kaam / result ka meaning: Training/calibration/evaluation timeline makes information boundaries visible. Rows use actual dates, not invented equally spaced market days.

## Information available at each refit

Training labels mature before calibration begins. Calibration labels mature before
evaluation begins. A label overlapping a boundary is purged using its actual
availability date. The main study is expanding; rolling and overlapping-horizon
semantics have separate tests. 2025 refitting can use mature 2024 observations.

```python
001 | fig,ax=plt.subplots()
002 | for i,f in enumerate(report['folds']):
003 |     for start,end,label,color in [('train_start','train_end','Training','#526d82'),('calibration_start','calibration_end','Calibration','#d7a22a'),('evaluation_start','evaluation_end','Evaluation','#309b89')]:
004 |         a,b=pd.to_datetime(f[start]),pd.to_datetime(f[end])
005 |         ax.barh(i,b-a,left=a,color=color,label=label if i==0 else None)
006 | ax.set_yticks(range(len(report['folds'])),[f['name'] for f in report['folds']])
007 | ax.set_title('Chronological information sets');ax.legend();fig.autofmt_xdate();plt.show()
```

#### Line-by-line explanation

**L001:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har enumerate(report['folds']) item ko (i, f) assign karke indented body repeat karta hai

**L003:** Har [('train_start', 'train_end', 'Training', '#526d82'), ('calibration_start', 'calibration_end', 'Calibration', '#d7a22a'), ('evaluation_start', 'evaluation_end', 'Evaluation', '#309b89')] item ko (start, end, label, color) assign karke indented body repeat karta hai

**L004:** (a, b) mein result store karta hai: Ordered values/grouping (pd.to_datetime(f[start]), pd.to_datetime(f[end])) construct karta hai

**L005:** ax.barh: horizontal bar chart banata hai

**L006:** ax.set_yticks: y tick locations and optional labels set karta hai

**L007:** ax.set_title: plot title set karta hai; ax.legend: series labels show karta hai; fig.autofmt_xdate: date-axis labels readable rotate karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P5 / cell4 / original saved PNG](assets/14_Phase5_Walk_Forward_cell04_output00.png)

> Interpretation / interview mein bolne layak: Training/calibration/evaluation timeline makes information boundaries visible. Rows use actual dates, not invented equally spaced market days.

### Cell 6: Mean, direction and variance forecasts

Cell ka kaam / result ka meaning: RMSE by fold reveals regime variation; same candidate can win 2025 and lose earlier folds. Test table does not drive promotion.

## Mean, direction and variance forecasts

RMSE/MAE measure yield-change errors in bp. Log loss and Brier assess direction
probabilities. QLIKE scores positive conditional-second-moment forecasts against
noisy squared yield changes. Lower is better. Model identity is selected using
the first three blocks only, with predefined baseline-relative gates.

```python
001 | category='mean';metric='rmse_bp'
002 | frame=scores[(scores.category==category)&scores.model.isin(['zero_change', 'AR1', 'linear', 'forest_d4', 'xgboost_d2'])]
003 | pivot=frame.pivot(index='fold',columns='model',values=metric).reindex([f['name'] for f in report['folds']])
004 | display(pivot)
005 | ax=pivot.plot(marker='o',title='Mean change: RMSE (bp)');ax.set_ylabel(metric);ax.tick_params(axis='x',rotation=20);plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** category mein result store karta hai: literal value 'mean' set/use karta hai; iski units aur role controls/cell context mein defined hain; metric mein result store karta hai: literal value 'rmse_bp' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** frame mein result store karta hai: scores se index/key/mask [(scores.category == category) & scores.model.isin(['zero_change', 'AR1', 'linear', 'forest_d4', 'xgboost_d2'])] select karta hai; parent object ko yahan change nahi karta

**L003:** pivot mein result store karta hai: frame.pivot(index='fold', columns='model', values=metric).reindex: specified order/index align karta hai; absent entries missing ho sakti hain

**L004:** display: already computed object ko notebook output mein render karta hai

**L005:** ax mein result store karta hai: pivot.plot: x/y values plot karta hai; labels/units supplied arguments mein hain; ax.set_ylabel: y-axis label/units set karta hai; ax.tick_params: tick label rotation/appearance set karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
model                      AR1  forest_d4    linear  xgboost_d2  zero_change
fold
validation_2018_2019  3.941816   3.943109  3.974960    3.938107     3.944505
validation_2020_2021  4.927797   4.963142  5.031436    5.050055     4.925743
validation_2022_2023  7.650677   7.713823  7.726070    7.723708     7.646236
test_2024             5.749502   5.849310  5.740591    5.908217     5.750130
test_2025             4.893693   4.884376  4.867577    4.886423     4.889954
```

![P5 / cell6 / original saved PNG](assets/14_Phase5_Walk_Forward_cell06_output01.png)

> Interpretation / interview mein bolne layak: RMSE by fold reveals regime variation; same candidate can win 2025 and lose earlier folds. Test table does not drive promotion.

### Cell 7

Cell ka kaam / result ka meaning: Direction logloss compare baseline with raw/calibrated variants. Sigmoid calibration can worsen out-of-period probabilities.

```python
001 | category='direction';metric='log_loss'
002 | frame=scores[(scores.category==category)&scores.model.isin(['training_up_rate', 'linear', 'linear_sigmoid', 'forest_d4_sigmoid'])]
003 | pivot=frame.pivot(index='fold',columns='model',values=metric).reindex([f['name'] for f in report['folds']])
004 | display(pivot)
005 | ax=pivot.plot(marker='o',title='Direction: log loss');ax.set_ylabel(metric);ax.tick_params(axis='x',rotation=20);plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** category mein result store karta hai: literal value 'direction' set/use karta hai; iski units aur role controls/cell context mein defined hain; metric mein result store karta hai: literal value 'log_loss' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** frame mein result store karta hai: scores se index/key/mask [(scores.category == category) & scores.model.isin(['training_up_rate', 'linear', 'linear_sigmoid', 'forest_d4_sigmoid'])] select karta hai; parent object ko yahan change nahi karta

**L003:** pivot mein result store karta hai: frame.pivot(index='fold', columns='model', values=metric).reindex: specified order/index align karta hai; absent entries missing ho sakti hain

**L004:** display: already computed object ko notebook output mein render karta hai

**L005:** ax mein result store karta hai: pivot.plot: x/y values plot karta hai; labels/units supplied arguments mein hain; ax.set_ylabel: y-axis label/units set karta hai; ax.tick_params: tick label rotation/appearance set karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
model                 forest_d4_sigmoid    linear  linear_sigmoid  \
fold
validation_2018_2019           0.694100  0.684477        0.713989
validation_2020_2021           0.684227  0.693001        0.697223
validation_2022_2023           0.743873  0.734754        0.907965
test_2024                      0.690595  0.694393        0.696512
test_2025                      0.690093  0.692874        0.690285

model                 training_up_rate
fold
validation_2018_2019          0.681751
validation_2020_2021          0.687583
validation_2022_2023          0.706036
test_2024                     0.690204
test_2025                     0.690527
```

![P5 / cell7 / original saved PNG](assets/14_Phase5_Walk_Forward_cell07_output01.png)

> Interpretation / interview mein bolne layak: Direction logloss compare baseline with raw/calibrated variants. Sigmoid calibration can worsen out-of-period probabilities.

### Cell 8

Cell ka kaam / result ka meaning: Variance linear loss98.389352 in one early fold is preserved; instability matters even if another fold looks competitive.

```python
001 | category='variance';metric='qlike'
002 | frame=scores[(scores.category==category)&scores.model.isin(['rolling60', 'GARCH11_normal', 'linear', 'lightgbm_l7'])]
003 | pivot=frame.pivot(index='fold',columns='model',values=metric).reindex([f['name'] for f in report['folds']])
004 | display(pivot)
005 | ax=pivot.plot(marker='o',title='Conditional second moment: QLIKE');ax.set_ylabel(metric);ax.tick_params(axis='x',rotation=20);plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** category mein result store karta hai: literal value 'variance' set/use karta hai; iski units aur role controls/cell context mein defined hain; metric mein result store karta hai: literal value 'qlike' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** frame mein result store karta hai: scores se index/key/mask [(scores.category == category) & scores.model.isin(['rolling60', 'GARCH11_normal', 'linear', 'lightgbm_l7'])] select karta hai; parent object ko yahan change nahi karta

**L003:** pivot mein result store karta hai: frame.pivot(index='fold', columns='model', values=metric).reindex: specified order/index align karta hai; absent entries missing ho sakti hain

**L004:** display: already computed object ko notebook output mein render karta hai

**L005:** ax mein result store karta hai: pivot.plot: x/y values plot karta hai; labels/units supplied arguments mein hain; ax.set_ylabel: y-axis label/units set karta hai; ax.tick_params: tick label rotation/appearance set karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
model                 GARCH11_normal  lightgbm_l7     linear  rolling60
fold
validation_2018_2019        3.735221     3.753572  98.389352   3.741529
validation_2020_2021        4.023198     4.062887   4.021867   4.123270
validation_2022_2023        5.152082     5.250966   5.268865   5.100525
test_2024                   4.536295     4.756189   4.535214   4.538079
test_2025                   4.113895     4.124896   4.167842   4.115281
```

![P5 / cell8 / original saved PNG](assets/14_Phase5_Walk_Forward_cell08_output01.png)

> Interpretation / interview mein bolne layak: Variance linear loss98.389352 in one early fold is preserved; instability matters even if another fold looks competitive.

### Cell 10: Promotion is a policy decision, not a leaderboard

Cell ka kaam / result ka meaning: Recompute promotion using validation only and assert match. Baselines retained because candidates fail joint gates; top gain chart alone insufficient.

## Promotion is a policy decision, not a leaderboard

Require all validation folds, at least 1% pooled improvement, wins in at least
two of three folds and no more than 10% deterioration in the worst fold. Complexity
breaks near ties. No challenger passed all gates; the selected baselines remain
zero change, training up-rate and rolling60. A later failed fit gets a failure
record, not an after-the-fact replacement chosen using test results.

```python
001 | from fi_platform.ml.promotion import promote
002 | valid=[s for s in report['scores'] if s['stage']=='validation']
003 | recomputed=promote(valid,[f['name'] for f in report['folds'] if f['stage']=='validation'],report['input']['promotion'])
004 | assert recomputed==report['selection']
005 | decisions=pd.DataFrame([{'category':k,'model':v['selected_model'],'disposition':v['disposition']} for k,v in recomputed.items()])
006 | display(decisions)
007 | gains=pd.DataFrame([{'category':k,**c} for k,v in recomputed.items() for c in v['candidates'] if c['complete_folds']])
008 | top=gains.sort_values('relative_gain',ascending=False).groupby('category').head(3)
009 | fig,ax=plt.subplots();ax.barh(top.category+': '+top.model,top.relative_gain*100,color='#526d82')
010 | ax.axvline(1,color='darkred',linestyle='--',label='1% pooled gate (other gates also required)')
011 | ax.set_xlabel('Pooled improvement relative to baseline (%)');ax.legend();plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** fi_platform.ml.promotion se promote import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** valid mein result store karta hai: Comprehension: s ko report['scores'] se iterate aur s['stage'] == 'validation' filter; har retained item se s banata hai

**L003:** recomputed mein result store karta hai: promote: sirf declared validation folds par pooled gain/consistency/deterioration gates apply karta hai

**L004:** Condition recomputed == report['selection'] true hona required hai; false par AssertionError se cell/check stop hota hai

**L005:** decisions mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L006:** display: already computed object ko notebook output mein render karta hai

**L007:** gains mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L008:** top mein result store karta hai: gains.sort_values('relative_gain', ascending=False).groupby('category').head: first requested rows inspect karta hai

**L009:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta; ax.barh: horizontal bar chart banata hai

**L010:** ax.axvline: vertical benchmark/threshold line draw karta hai

**L011:** ax.set_xlabel: x-axis label/units set karta hai; ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
    category             model      disposition
0       mean       zero_change  policy_baseline
1  direction  training_up_rate  policy_baseline
2   variance         rolling60  policy_baseline
```

![P5 / cell10 / original saved PNG](assets/14_Phase5_Walk_Forward_cell10_output01.png)

> Interpretation / interview mein bolne layak: Recompute promotion using validation only and assert match. Baselines retained because candidates fail joint gates; top gain chart alone insufficient.

### Cell 12: Feature and seed stability

Cell ka kaam / result ka meaning: Two forest seeds and fold importance compare limited stability. Impurity importance is model-specific and not causal; two seeds not exhaustive robustness.

## Feature and seed stability

Importance is descriptive and noncausal. Two fixed forest seeds provide a bounded
sensitivity check, not confidence intervals. Every fold also stores fixed XGBoost
challenger SHAP, blocked permutation and partial dependence, plus residual and
training-defined volatility-regime diagnostics.

```python
001 | stability=pd.DataFrame([{'fold':f['name'],**s} for f in report['folds'] for s in f['stability'] if s['model']=='forest_d4'])
002 | display(stability[['fold','category','seed_primary','seed_alternate','seed_prediction_mean_absolute_difference','alternate_loss']])
003 | mean=stability[stability.category=='mean']
004 | importance=pd.DataFrame(mean.coefficients_or_impurity_importance.tolist(),index=mean.fold,columns=report['folds'][0]['stability'][0]['feature_names'])
005 | ax=importance.plot(kind='bar',stacked=True,title='Mean forest impurity importance across folds');ax.set_ylabel('Importance');ax.tick_params(axis='x',rotation=20);plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** stability mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** mean mein result store karta hai: stability se index/key/mask [stability.category == 'mean'] select karta hai; parent object ko yahan change nahi karta

**L004:** importance mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L005:** ax mein result store karta hai: importance.plot: x/y values plot karta hai; labels/units supplied arguments mein hain; ax.set_ylabel: y-axis label/units set karta hai; ax.tick_params: tick label rotation/appearance set karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                    fold   category  seed_primary  seed_alternate  \
0   validation_2018_2019       mean      20261116        20261117
1   validation_2018_2019  direction      20261116        20261117
2   validation_2018_2019   variance      20261116        20261117
3   validation_2020_2021       mean      20261116        20261117
4   validation_2020_2021  direction      20261116        20261117
5   validation_2020_2021   variance      20261116        20261117
6   validation_2022_2023       mean      20261116        20261117
7   validation_2022_2023  direction      20261116        20261117
8   validation_2022_2023   variance      20261116        20261117
9              test_2024       mean      20261116        20261117
10             test_2024  direction      20261116        20261117
11             test_2024   variance      20261116        20261117
12             test_2025       mean      20261116        20261117
13             test_2025  direction      20261116        20261117
14             test_2025   variance      20261116        20261117

    seed_prediction_mean_absolute_difference  alternate_loss
0                                   0.108706       15.584261
1                                   0.012986        0.680148
2                                   0.703107        3.762743
3                                   0.092987       24.665959
4                                   0.011676        0.683725
5                                   0.616115        4.073336
6                                   0.137214       59.279423
7                                   0.012460        0.726810
8                                   2.229109        5.170021
9                                   0.221692       33.712097
10                                  0.011149        0.707261
11                                  1.294067        4.628181
12                                  0.148595       23.657705
13                                  0.009585        0.695839
14                                  0.856293        4.124645
```

![P5 / cell12 / original saved PNG](assets/14_Phase5_Walk_Forward_cell12_output01.png)

> Interpretation / interview mein bolne layak: Two forest seeds and fold importance compare limited stability. Impurity importance is model-specific and not causal; two seeds not exhaustive robustness.

### Cell 14: Synthetic credit: selection and calibration use different borrowers

Cell ka kaam / result ka meaning: Credit selection 960/calibration 960 disjoint. Calibrated logloss improves baseline but Brier worsens raw; AUC unchanged because ranking preserved.

## Synthetic credit: selection and calibration use different borrowers

2016–2019 fits bins and all C candidates. January–June 2021 selects C;
July–December 2021 calibrates. All labels mature before the 2022-12-31 freeze.
2023–2024 is retrospective test. A fixed 0.10 classification threshold avoids
reusing calibration to optimize F1. LGD, CCF, EAD and expected-loss identities remain.
These are generated loans, not borrower or lending validation.

```python
001 | credit=report['credit'];display(pd.Series(credit['temporal_protocol']['counts'],name='rows'))
002 | held=pd.DataFrame([r for r in credit['metrics'] if r['stage']=='test']).set_index('model')
003 | display(held[['log_loss','brier','roc_auc','ks','mean_pd','default_rate']])
004 | fig,axs=plt.subplots(1,2,figsize=(12,4))
005 | held.log_loss.plot.bar(ax=axs[0],title='Synthetic test log loss',rot=20)
006 | held.brier.plot.bar(ax=axs[1],title='Synthetic test Brier',rot=20)
007 | plt.tight_layout();plt.show()
008 | assert all(c['passed'] for c in credit['checks'])
```

#### Line-by-line explanation

**L001:** credit mein result store karta hai: report se index/key/mask ['credit'] select karta hai; parent object ko yahan change nahi karta; display: already computed object ko notebook output mein render karta hai

**L002:** held mein result store karta hai: pd.DataFrame([r for r in credit['metrics'] if r['stage'] == 'test']).set_index: chosen column ko row index banata hai

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** (fig, axs) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L005:** held.log_loss.plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L006:** held.brier.plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L007:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L008:** Condition all((c['passed'] for c in credit['checks'])) true hona required hai; false par AssertionError se cell/check stop hota hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
train          7680
selection       960
calibration     960
test           3840
Name: rows, dtype: int64
```

```text
                      log_loss     brier   roc_auc        ks   mean_pd  \
model
scorecard_raw         0.248767  0.067156  0.724917  0.345925  0.059578
scorecard_calibrated  0.248714  0.067254  0.724917  0.345925  0.061143
training_prevalence   0.273613  0.071244  0.500000  0.000000  0.058854

                      default_rate
model
scorecard_raw             0.076823
scorecard_calibrated      0.076823
training_prevalence       0.076823
```

![P5 / cell14 / original saved PNG](assets/14_Phase5_Walk_Forward_cell14_output02.png)

> Interpretation / interview mein bolne layak: Credit selection 960/calibration 960 disjoint. Calibrated logloss improves baseline but Brier worsens raw; AUC unchanged because ranking preserved.

### Cell 16: Calibration limits remain visible

Cell ka kaam / result ka meaning: PD 6.1143% under observed 7.6823%;EL under realised synthetic loss retained. End message about Phase 6 is historical notebook text; Phase 6 now delivered.

## Calibration limits remain visible

Calibrated log loss slightly improves over raw, but Brier slightly worsens.
Average PD still understates observed synthetic default frequency. We retain
this result and do not recalibrate on test outcomes. Separate scoring references
are technical challenge by the same project, not independent organizational review.

```python
001 | calibration=pd.DataFrame(credit['calibration'])
002 | heldcal=calibration[(calibration.stage=='test')&(calibration.observations>0)]
003 | fig,ax=plt.subplots()
004 | for model,part in heldcal.groupby('model'):
005 |     ax.plot(part.mean_pd,part.observed_rate,marker='o',label=model)
006 | ax.plot([0,1],[0,1],'--',color='grey');ax.set_xlabel('Mean predicted PD');ax.set_ylabel('Observed synthetic default rate');ax.set_title('Retrospective test reliability');ax.legend();plt.show()
007 | display(pd.DataFrame(credit['portfolio_totals']))
008 | display(pd.DataFrame(credit['findings']))
009 | print('No live trading/lending approval. Phase 6 upgrade-wide consolidation remains.')
```

#### Line-by-line explanation

**L001:** calibration mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** heldcal mein result store karta hai: calibration se index/key/mask [(calibration.stage == 'test') & (calibration.observations > 0)] select karta hai; parent object ko yahan change nahi karta

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** Har heldcal.groupby('model') item ko (model, part) assign karke indented body repeat karta hai

**L005:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L006:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain; ax.set_xlabel: x-axis label/units set karta hai; ax.set_ylabel: y-axis label/units set karta hai; ax.set_title: plot title set karta hai; ax.legend: series labels show karta hai; plt.show: prepared figure notebook output mein display karta hai

**L007:** display: already computed object ko notebook output mein render karta hai

**L008:** display: already computed object ko notebook output mein render karta hai

**L009:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

![P5 / cell16 / original saved PNG](assets/14_Phase5_Walk_Forward_cell16_output00.png)

```text
        stage  observations  default_count  predicted_defaults       ead_usd  \
0       train          7680            452          464.298298  1.690871e+08
1  validation          1920            129          116.521038  4.223461e+07
2        test          3840            295          234.789620  8.074723e+07

   expected_loss_usd  realized_loss_usd  realized_to_expected_loss
0       5.038937e+06       4.647446e+06                   0.922307
1       1.296879e+06       1.292424e+06                   0.996565
2       2.434347e+06       3.014024e+06                   1.238124
```

```text
          id     severity                                            finding
0  CREDIT-01  restriction  Synthetic cohorts only; no external borrower v...
1  CREDIT-02  restriction  LGD and CCF are pooled training estimates. Ind...
2  CREDIT-04  restriction  Migration powers assume time-homogeneous Marko...
3  CREDIT-10  observation  Held-out mean PD 6.114313% versus default rate...
4  CREDIT-03  restriction  Retrospective mature cohorts: all base candida...
5  CREDIT-11      warning  Calibration worsens retrospective test Brier s...
```

```text
No live trading/lending approval. Phase 6 upgrade-wide consolidation remains.
```

> Interpretation / interview mein bolne layak: PD 6.1143% under observed 7.6823%;EL under realised synthetic loss retained. End message about Phase 6 is historical notebook text; Phase 6 now delivered.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### build_folds

> Algorithm ko samjho: Evaluation target dates select block; earlier labels eligible only if matured by evaluation origin. Reserve last calibration size matured rows; training labels also mature before calibration origin. Purged boundary counts explicit; test blocks ordered after validation.

Source: [src/fi_platform/timeseries/walk_forward.py#L23](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/timeseries/walk_forward.py#L23). Exact source lines 23-61.

```python
0023 | def build_folds(origins, outcomes, blocks, *, window='expanding', train_size=None,
0024 |                 min_train=1000, calibration_size=126, min_evaluation=20):
0025 |     origins=tuple(date.fromisoformat(str(x)) for x in origins)
0026 |     outcomes=tuple(date.fromisoformat(str(x)) for x in outcomes)
0027 |     if not origins or len(origins)!=len(outcomes):
0028 |         raise ValueError('Aligned nonempty information dates required')
0029 |     if any(a>=b for a,b in zip(origins,origins[1:])) or any(a>=b for a,b in zip(outcomes,outcomes[1:])):
0030 |         raise ValueError('Strictly increasing unique information dates required')
0031 |     if any(a>=b for a,b in zip(origins,outcomes)):
0032 |         raise ValueError('Every label must mature after its feature origin')
0033 |     if window not in ('expanding','rolling') or any(type(x) is not int or x<1 for x in (min_train,calibration_size,min_evaluation)):
0034 |         raise ValueError('Valid window and positive integer observation counts required')
0035 |     if window=='rolling' and (type(train_size) is not int or train_size<min_train):
0036 |         raise ValueError('Rolling training size must meet minimum observations')
0037 |     if window=='expanding' and train_size is not None:
0038 |         raise ValueError('Expanding window does not accept a rolling size')
0039 |     folds=[];last_end=None;names=set();test_started=False
0040 |     for block in blocks:
0041 |         start,end=(date.fromisoformat(block[k]) for k in ('start','end'))
0042 |         name=block['name'];stage=block['stage']
0043 |         if not isinstance(name,str) or not name or name in names or stage not in ('validation','test'):
0044 |             raise ValueError('Unique fold names and validation/test stage required')
0045 |         if start>end or (last_end is not None and start<=last_end) or (test_started and stage!='test'):
0046 |             raise ValueError('Ordered disjoint validation blocks must precede test blocks')
0047 |         names.add(name);last_end=end;test_started |= stage=='test'
0048 |         ev=[i for i,d in enumerate(outcomes) if start<=d<=end]
0049 |         if len(ev)<min_evaluation:raise ValueError('Insufficient evaluation observations')
0050 |         # Features and targets cannot straddle the evaluation origin boundary.
0051 |         before=[i for i in range(ev[0]) if outcomes[i]<=origins[ev[0]]]
0052 |         if len(before)<calibration_size:raise ValueError('Insufficient mature calibration observations')
0053 |         cal=before[-calibration_size:]
0054 |         eligible=[i for i in range(cal[0]) if outcomes[i]<=origins[cal[0]]]
0055 |         purged_train=cal[0]-len(eligible)
0056 |         tr=eligible[-train_size:] if window=='rolling' else eligible
0057 |         if len(tr)<min_train:raise ValueError('Insufficient mature training observations')
0058 |         folds.append(Fold(name,stage,tuple(tr),tuple(cal),tuple(ev),str(origins[ev[0]]),
0059 |                           purged_train,ev[0]-len(before)))
0060 |     if not folds:raise ValueError('At least one fold required')
0061 |     return folds
```

**Source L23:** Function build_folds(origins, outcomes, blocks, *, window='expanding', train_size=None, min_train=1000, calibration_size=126, min_evaluation=20) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L24:** literal value 1000 set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L25:** origins mein result store karta hai: tuple ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L26:** outcomes mein result store karta hai: tuple ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L27:** Condition not origins or len(origins) != len(outcomes) true ho toh indented branch execute; otherwise else/next statement

**Source L28:** ValueError('Aligned nonempty information dates required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L29:** Condition any((a >= b for a, b in zip(origins, origins[1:]))) or any((a >= b for a, b in zip(outcomes, outcomes[1:]))) true ho toh indented branch execute; otherwise else/next statement

**Source L30:** ValueError('Strictly increasing unique information dates required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L31:** Condition any((a >= b for a, b in zip(origins, outcomes))) true ho toh indented branch execute; otherwise else/next statement

**Source L32:** ValueError('Every label must mature after its feature origin') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L33:** Condition window not in ('expanding', 'rolling') or any((type(x) is not int or x < 1 for x in (min_train, calibration_size, min_evaluation))) true ho toh indented branch execute; otherwise else/next statement

**Source L34:** ValueError('Valid window and positive integer observation counts required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L35:** Condition window == 'rolling' and (type(train_size) is not int or train_size < min_train) true ho toh indented branch execute; otherwise else/next statement

**Source L36:** ValueError('Rolling training size must meet minimum observations') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L37:** Condition window == 'expanding' and train_size is not None true ho toh indented branch execute; otherwise else/next statement

**Source L38:** ValueError('Expanding window does not accept a rolling size') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L39:** folds mein result store karta hai: Ordered values/grouping [] construct karta hai; last_end mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain; names mein result store karta hai: set: unique values ka set banata hai; test_started mein result store karta hai: literal value False set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L40:** Har blocks item ko block assign karke indented body repeat karta hai

**Source L41:** (start, end) mein result store karta hai: Comprehension: k ko ('start', 'end') se iterate; har retained item se date.fromisoformat(block[k]) banata hai

**Source L42:** name mein result store karta hai: block se index/key/mask ['name'] select karta hai; parent object ko yahan change nahi karta; stage mein result store karta hai: block se index/key/mask ['stage'] select karta hai; parent object ko yahan change nahi karta

**Source L43:** Condition not isinstance(name, str) or not name or name in names or (stage not in ('validation', 'test')) true ho toh indented branch execute; otherwise else/next statement

**Source L44:** ValueError('Unique fold names and validation/test stage required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L45:** Condition start > end or (last_end is not None and start <= last_end) or (test_started and stage != 'test') true ho toh indented branch execute; otherwise else/next statement

**Source L46:** ValueError('Ordered disjoint validation blocks must precede test blocks') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L47:** names.add ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; last_end mein result store karta hai: existing variable end ki value reuse karta hai; new model fitting imply nahi hoti; test_started ko existing value aur stage == 'test' ke element-wise OR se update karta hai

**Source L48:** ev mein result store karta hai: Comprehension: (i, d) ko enumerate(outcomes) se iterate aur start <= d <= end filter; har retained item se i banata hai

**Source L49:** Condition len(ev) < min_evaluation true ho toh indented branch execute; otherwise else/next statement; ValueError('Insufficient evaluation observations') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L50:** Comment: Features and targets cannot straddle the evaluation origin boundary.. Yeh explanation hai, executable statement nahi

**Source L51:** before mein result store karta hai: Comprehension: i ko range(ev[0]) se iterate aur outcomes[i] <= origins[ev[0]] filter; har retained item se i banata hai

**Source L52:** Condition len(before) < calibration_size true ho toh indented branch execute; otherwise else/next statement; ValueError('Insufficient mature calibration observations') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L53:** cal mein result store karta hai: before se index/key/mask [-calibration_size:] select karta hai; parent object ko yahan change nahi karta

**Source L54:** eligible mein result store karta hai: Comprehension: i ko range(cal[0]) se iterate aur outcomes[i] <= origins[cal[0]] filter; har retained item se i banata hai

**Source L55:** purged_train mein result store karta hai: cal[0] aur len(eligible) par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L56:** tr mein result store karta hai: window == 'rolling' true ho toh eligible[-train_size:], otherwise eligible choose karta hai

**Source L57:** Condition len(tr) < min_train true ho toh indented branch execute; otherwise else/next statement; ValueError('Insufficient mature training observations') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L58:** folds.append: one item list mein add karta hai

**Source L59:** ev[0] aur len(before) par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L60:** Condition not folds true ho toh indented branch execute; otherwise else/next statement; ValueError('At least one fold required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L61:** Caller ko return deta hai: existing variable folds ki value reuse karta hai; new model fitting imply nahi hoti

### promote

> Algorithm ko samjho: Reject non-validation/duplicate/invalid scores. Weighted pooled loss compares against complete baseline folds; require gain,winning fraction and worst fold gates. Eligible near-ties prefer lower complexity; no eligible candidate means baseline, not error.

Source: [src/fi_platform/ml/promotion.py#L17](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/ml/promotion.py#L17). Exact source lines 17-58.

```python
0017 | def promote(rows, fold_names, policy=None):
0018 |     policy=DEFAULT_POLICY if policy is None else policy
0019 |     if set(policy)!=set(DEFAULT_POLICY) or any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in policy.values()):
0020 |         raise ValueError('Finite nonnegative promotion policy required')
0021 |     if policy['minimum_win_fraction']>1:raise ValueError('Win fraction must not exceed one')
0022 |     if len(fold_names)<2 or len(set(fold_names))!=len(fold_names):raise ValueError('Multiple distinct validation folds required')
0023 |     if any(r['stage']!='validation' or r['fold'] not in fold_names for r in rows):
0024 |         raise ValueError('Only declared validation folds may select models')
0025 |     keys=[(r['category'],r['model'],r['fold']) for r in rows]
0026 |     if len(set(keys))!=len(keys):raise ValueError('Duplicate fold scores')
0027 |     if any(not math.isfinite(r['loss']) or type(r['observations']) is not int or r['observations']<=0 for r in rows):
0028 |         raise ValueError('Finite losses and positive observation counts required')
0029 |     result={}
0030 |     for category,baseline in BASELINES.items():
0031 |         subset=[r for r in rows if r['category']==category]
0032 |         base={r['fold']:r for r in subset if r['model']==baseline}
0033 |         if set(base)!=set(fold_names):raise ValueError('Baseline required in every validation fold')
0034 |         total=sum(r['observations'] for r in base.values())
0035 |         base_loss=sum(r['loss']*r['observations'] for r in base.values())/total
0036 |         candidates=[]
0037 |         for name in sorted({r['model'] for r in subset} - {baseline}):
0038 |             scores={r['fold']:r for r in subset if r['model']==name}
0039 |             complete=set(scores)==set(fold_names) and all(scores[f]['observations']==base[f]['observations'] for f in scores)
0040 |             row={'model':name,'complete_folds':complete,'eligible':False,'complexity':complexity(name)}
0041 |             if complete:
0042 |                 loss=sum(r['loss']*r['observations'] for r in scores.values())/total
0043 |                 gain=(base_loss-loss)/max(abs(base_loss),1e-12)
0044 |                 wins=sum(scores[f]['loss']<base[f]['loss'] for f in fold_names)
0045 |                 worst=max((scores[f]['loss']-base[f]['loss'])/max(abs(base[f]['loss']),1e-12) for f in fold_names)
0046 |                 row.update(loss=loss,relative_gain=gain,winning_folds=wins,worst_relative_deterioration=worst,
0047 |                     eligible=gain>=policy['minimum_relative_gain'] and wins/len(fold_names)>=policy['minimum_win_fraction'] and worst<=policy['maximum_fold_deterioration'])
0048 |             candidates.append(row)
0049 |         eligible=[r for r in candidates if r['eligible']]
0050 |         if eligible:
0051 |             best=min(r['loss'] for r in eligible)
0052 |             tied=[r for r in eligible if r['loss']<=best+policy['near_tie_tolerance']*max(abs(base_loss),1e-12)]
0053 |             selected=min(tied,key=lambda r:(r['complexity'],r['model']))['model']
0054 |         else:selected=baseline
0055 |         result[category]={'selected_model':selected,'baseline':baseline,'baseline_loss':base_loss,
0056 |             'disposition':'promoted_research_forecast' if eligible else 'policy_baseline',
0057 |             'candidates':candidates,'policy':dict(policy),'production_approved':False}
0058 |     return result
```

**Source L17:** Function promote(rows, fold_names, policy=None) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L18:** policy mein result store karta hai: policy is None true ho toh DEFAULT_POLICY, otherwise policy choose karta hai

**Source L19:** Condition set(policy) != set(DEFAULT_POLICY) or any((type(v) not in (int, float) or not math.isfinite(v) or v < 0 for v in policy.values())) true ho toh indented branch execute; otherwise else/next statement

**Source L20:** ValueError('Finite nonnegative promotion policy required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L21:** Condition policy['minimum_win_fraction'] > 1 true ho toh indented branch execute; otherwise else/next statement; ValueError('Win fraction must not exceed one') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L22:** Condition len(fold_names) < 2 or len(set(fold_names)) != len(fold_names) true ho toh indented branch execute; otherwise else/next statement; ValueError('Multiple distinct validation folds required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L23:** Condition any((r['stage'] != 'validation' or r['fold'] not in fold_names for r in rows)) true ho toh indented branch execute; otherwise else/next statement

**Source L24:** ValueError('Only declared validation folds may select models') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L25:** keys mein result store karta hai: Comprehension: r ko rows se iterate; har retained item se (r['category'], r['model'], r['fold']) banata hai

**Source L26:** Condition len(set(keys)) != len(keys) true ho toh indented branch execute; otherwise else/next statement; ValueError('Duplicate fold scores') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L27:** Condition any((not math.isfinite(r['loss']) or type(r['observations']) is not int or r['observations'] <= 0 for r in rows)) true ho toh indented branch execute; otherwise else/next statement

**Source L28:** ValueError('Finite losses and positive observation counts required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L29:** result mein result store karta hai: Named fields ka dictionary banata hai:

**Source L30:** Har BASELINES.items() item ko (category, baseline) assign karke indented body repeat karta hai

**Source L31:** subset mein result store karta hai: Comprehension: r ko rows se iterate aur r['category'] == category filter; har retained item se r banata hai

**Source L32:** base mein result store karta hai: Comprehension: r ko subset se iterate aur r['model'] == baseline filter; har retained item se r['fold']: r mapping entry banata hai

**Source L33:** Condition set(base) != set(fold_names) true ho toh indented branch execute; otherwise else/next statement; ValueError('Baseline required in every validation fold') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L34:** total mein result store karta hai: sum: terms add karta hai

**Source L35:** base_loss mein result store karta hai: sum((r['loss'] * r['observations'] for r in base.values())) aur total par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L36:** candidates mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L37:** Har sorted({r['model'] for r in subset} - {baseline}) item ko name assign karke indented body repeat karta hai

**Source L38:** scores mein result store karta hai: Comprehension: r ko subset se iterate aur r['model'] == name filter; har retained item se r['fold']: r mapping entry banata hai

**Source L39:** complete mein result store karta hai: set(scores) == set(fold_names) and all((scores[f]['observations'] == base[f]['observations'] for f in scores)) logical conditions combine karta hai; and/or short-circuit scalar logic hai

**Source L40:** row mein result store karta hai: Named fields ka dictionary banata hai: 'model', 'complete_folds', 'eligible', 'complexity'

**Source L41:** Condition complete true ho toh indented branch execute; otherwise else/next statement

**Source L42:** loss mein result store karta hai: sum((r['loss'] * r['observations'] for r in scores.values())) aur total par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L43:** gain mein result store karta hai: base_loss - loss aur max(abs(base_loss), 1e-12) par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L44:** wins mein result store karta hai: sum: terms add karta hai

**Source L45:** worst mein result store karta hai: max: maximum leta hai

**Source L46:** row.update: named entries supplied values se update karta hai

**Source L47:** Argument eligible: gain >= policy['minimum_relative_gain'] and wins / len(fold_names) >= policy['minimum_win_fraction'] and (worst <= policy['maximum_fold_deterioration']) logical conditions combine karta hai; and/or short-circuit scalar logic hai

**Source L48:** candidates.append: one item list mein add karta hai

**Source L49:** eligible mein result store karta hai: Comprehension: r ko candidates se iterate aur r['eligible'] filter; har retained item se r banata hai

**Source L50:** Condition eligible true ho toh indented branch execute; otherwise else/next statement

**Source L51:** best mein result store karta hai: min: minimum leta hai

**Source L52:** tied mein result store karta hai: Comprehension: r ko eligible se iterate aur r['loss'] <= best + policy['near_tie_tolerance'] * max(abs(base_loss), 1e-12) filter; har retained item se r banata hai

**Source L53:** selected mein result store karta hai: min(tied, key=lambda r: (r['complexity'], r['model'])) se index/key/mask ['model'] select karta hai; parent object ko yahan change nahi karta

**Source L54:** selected mein result store karta hai: existing variable baseline ki value reuse karta hai; new model fitting imply nahi hoti

**Source L55:** result[category] mein result store karta hai: Named fields ka dictionary banata hai: 'selected_model', 'baseline', 'baseline_loss', 'disposition', 'candidates', 'policy', 'production_approved'

**Source L56:** eligible true ho toh 'promoted_research_forecast', otherwise 'policy_baseline' choose karta hai; previous multiline statement ka continued part

**Source L57:** literal value 'production_approved' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L58:** Caller ko return deta hai: existing variable result ki value reuse karta hai; new model fitting imply nahi hoti

### fit_temporal

> Algorithm ko samjho: Mature validation split at 2021-06-30 into selection and calibration. Training bins frozen;C chosen only selection log loss; calibration sigmoid fits later disjoint labels. Test outcomes cannot modify card; protocol records counts and previous inspection.

Source: [src/fi_platform/credit/temporal.py#L10](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/credit/temporal.py#L10). Exact source lines 10-42.

```python
0010 | def fit_temporal(frame, request, selection_end='2021-06-30'):
0011 |     parts=split_cohorts(frame,request['splits']);train=parts['train'];valid=parts['validation']
0012 |     selection=valid.loc[valid.origin_date<=selection_end]
0013 |     calibration=valid.loc[valid.origin_date>selection_end]
0014 |     for part in (selection,calibration):
0015 |         if len(part)<100 or set(part.default_12m.unique())!={0,1}:
0016 |             raise ValueError('Separate selection and calibration cohorts need >=100 rows and both classes')
0017 |     if set(selection.borrower_id)&set(calibration.borrower_id):raise ValueError('Overlapping borrower cohorts')
0018 |     policy=ScorePolicy(**request['scorecard']);bins=fit_bins(train,train.default_12m,policy)
0019 |     x=transform(train,bins);xs=transform(selection,bins);xc=transform(calibration,bins)
0020 |     models=[];candidates=[]
0021 |     for c in policy.candidates:
0022 |         model=LogisticRegression(C=c,solver='lbfgs',max_iter=2000,tol=1e-9).fit(x,train.default_12m)
0023 |         if model.n_iter_[0]>=model.max_iter:raise ValueError('PD estimator did not converge')
0024 |         models.append(model)
0025 |         candidates.append({'C':float(c),'selection_log_loss':float(log_loss(selection.default_12m,model.predict_proba(xs)[:,1]))})
0026 |     best=min(range(len(models)),key=lambda i:(candidates[i]['selection_log_loss'],candidates[i]['C']))
0027 |     model=models[best]
0028 |     for i,row in enumerate(candidates):row['selected']=i==best
0029 |     card={'version':'phase5-temporal-credit-v1','features':list(FEATURES),'bins':bins,'policy':asdict(policy),
0030 |         'intercept':float(model.intercept_[0]),'coefficients':model.coef_[0].tolist(),'selected_C':candidates[best]['C'],
0031 |         'calibration':calibrate(model.decision_function(xc),calibration.default_12m),
0032 |         'training_end':str(train.origin_date.max()),'training_outcomes_through':str(train.outcome_date.max()),
0033 |         'selection_end':str(selection.origin_date.max()),'selection_outcomes_through':str(selection.outcome_date.max()),
0034 |         'calibration_end':str(calibration.origin_date.max()),'calibration_outcomes_through':str(calibration.outcome_date.max()),
0035 |         'classification_threshold':.10,'threshold_policy':'Fixed research threshold, declared before evaluation; not F1 optimized',
0036 |         'class_weight':None,'live_lending_approved':False}
0037 |     card['manual_prediction_max_error']=float(np.max(np.abs(score(calibration,card).raw_pd-model.predict_proba(xc)[:,1])))
0038 |     protocol={'selection_end':selection_end,'counts':{'train':len(train),'selection':len(selection),'calibration':len(calibration),'test':len(parts['test'])},
0039 |         'freeze_date':request['splits']['freeze_date'],'selection_and_calibration_disjoint':True,
0040 |         'interpretation':'Retrospective mature cohorts: all base candidates fit before validation origins; selection and calibration outcomes mature before test freeze. Calibration-cohort scores are not independent performance estimates.',
0041 |         'threshold':.10,'test_previously_inspected':True,'synthetic_only':True}
0042 |     return card,candidates,protocol
```

**Source L10:** Function fit_temporal(frame, request, selection_end='2021-06-30') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L11:** parts mein result store karta hai: split_cohorts ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; train mein result store karta hai: parts se index/key/mask ['train'] select karta hai; parent object ko yahan change nahi karta; valid mein result store karta hai: parts se index/key/mask ['validation'] select karta hai; parent object ko yahan change nahi karta

**Source L12:** selection mein result store karta hai: valid.loc se index/key/mask [valid.origin_date <= selection_end] select karta hai; parent object ko yahan change nahi karta

**Source L13:** calibration mein result store karta hai: valid.loc se index/key/mask [valid.origin_date > selection_end] select karta hai; parent object ko yahan change nahi karta

**Source L14:** Har (selection, calibration) item ko part assign karke indented body repeat karta hai

**Source L15:** Condition len(part) < 100 or set(part.default_12m.unique()) != {0, 1} true ho toh indented branch execute; otherwise else/next statement

**Source L16:** ValueError('Separate selection and calibration cohorts need >=100 rows and both classes') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L17:** Condition set(selection.borrower_id) & set(calibration.borrower_id) true ho toh indented branch execute; otherwise else/next statement; ValueError('Overlapping borrower cohorts') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L18:** policy mein result store karta hai: ScorePolicy ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; bins mein result store karta hai: fit_bins ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L19:** x mein result store karta hai: transform ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; xs mein result store karta hai: transform ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; xc mein result store karta hai: transform ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L20:** models mein result store karta hai: Ordered values/grouping [] construct karta hai; candidates mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L21:** Har policy.candidates item ko c assign karke indented body repeat karta hai

**Source L22:** model mein result store karta hai: LogisticRegression(C=c, solver='lbfgs', max_iter=2000, tol=1e-09).fit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L23:** Condition model.n_iter_[0] >= model.max_iter true ho toh indented branch execute; otherwise else/next statement; ValueError('PD estimator did not converge') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L24:** models.append: one item list mein add karta hai

**Source L25:** candidates.append: one item list mein add karta hai

**Source L26:** best mein result store karta hai: min: minimum leta hai

**Source L27:** model mein result store karta hai: models se index/key/mask [best] select karta hai; parent object ko yahan change nahi karta

**Source L28:** Har enumerate(candidates) item ko (i, row) assign karke indented body repeat karta hai; row['selected'] mein result store karta hai: Comparison i == best ka boolean/mask result calculate karta hai

**Source L29:** card mein result store karta hai: Named fields ka dictionary banata hai: 'version', 'features', 'bins', 'policy', 'intercept', 'coefficients', 'selected_C', 'calibration', 'training_end', 'training_outcomes_through', 'selection_end', 'selection_outcomes_through', 'calibration_end', 'calibration_outcomes_through', 'classification_threshold', 'threshold_policy', 'class_weight', 'live_lending_approved'

**Source L30:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L31:** calibrate ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; previous multiline statement ka continued part

**Source L32:** str: text representation banata hai; previous multiline statement ka continued part

**Source L33:** str: text representation banata hai; previous multiline statement ka continued part

**Source L34:** str: text representation banata hai; previous multiline statement ka continued part

**Source L35:** literal value 'Fixed research threshold, declared before evaluation; not F1 optimized' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L36:** literal value 'live_lending_approved' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L37:** card['manual_prediction_max_error'] mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L38:** protocol mein result store karta hai: Named fields ka dictionary banata hai: 'selection_end', 'counts', 'freeze_date', 'selection_and_calibration_disjoint', 'interpretation', 'threshold', 'test_previously_inspected', 'synthetic_only'

**Source L39:** literal value 'selection_and_calibration_disjoint' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L40:** literal value 'Retrospective mature cohorts: all base candidates fit before validation origins; selection and calibration outcomes mature before test freeze. Calibration-cohort scores are not independent performance estimates.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L41:** literal value 'test_previously_inspected' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L42:** Caller ko return deta hai: Ordered values/grouping (card, candidates, protocol) construct karta hai

## 7. Interview questions aur suggested answers

### 1. Walk-forward automatically leak-free?

No. Feature timestamps, label maturity, calibration overlap and hyperparameter selection also need checks.

### 2. No complex winner means failure?

No. A sound baseline retention policy prevents claiming edge without evidence.

### 3. Recalibration worse Brier?

Calibration fit optimises a specific criterion on separate period; regime shift and objective differences can worsen another test metric.

### 4. Reference independently validates fitting?

Separate scoring/Kalman arithmetic covers predictions; shared fitted parameters do not independently establish every optimizer.

### 5. Why test2025 train includes2024?

Predeclared scheduled refit can use now-mature past outcomes. Model-selection policy stays fixed; future target still excluded.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: Relative gain formula?

Pehle khud solve karo. Checkpoint: (baseline pooled loss-candidate pooled loss)/abs(baseline pooled loss), guarded near zero.

### Exercise 2: Candidate wins1/3 folds with 2% pooled gain?

Pehle khud solve karo. Checkpoint: Fails2/3 consistency gate even if pooled gain exceeds1%.

### Exercise 3: Move calibration labels into regularisation selection?

Pehle khud solve karo. Checkpoint: Breaks disjoint protocol; label-mutation tests designed to detect forbidden dependency.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 14_Phase5_Walk_Forward.ipynb --minimum-plots 8 --output-dir .tmp/learning-rerun-p5
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/upgrade_phase5_report.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_phase5_report.md)

[docs/model_development_learning_guide/12_walk_forward_and_credit_calibration.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/model_development_learning_guide/12_walk_forward_and_credit_calibration.md)

[artifacts/upgrade_phase5_2026-11-17/acceptance/verification.json](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/upgrade_phase5_2026-11-17/acceptance/verification.json)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
