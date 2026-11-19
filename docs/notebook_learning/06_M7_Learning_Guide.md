# M7 | Machine learning, baseline discipline aur explainability

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [06_M7_Machine_Learning_Walkthrough.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/06_M7_Machine_Learning_Walkthrough.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

> VINTAGE NOTE: preserved legacy raw-v1 notebook. Current new-research configuration is config/ml/study_stable.json (bp-8dp-v2); repaired evidence artifacts/remediation_v2; multi-fold final policy in Phase5. Do not mix these results.

## 1. Is milestone/phase mein kya banaya aur kyun

M7 linear/statistical benchmark ke against tree, forest aur boosting candidates compare karta hai. PCA risk-factor compression, K-Means empirical state grouping aur anomaly detection separate tasks hain. SHAP/importance model behavior explain karte hain, causal economic effects nahi.

IMPORTANT VINTAGE: yeh preserved notebook config/ml/study.json ka legacy raw-v1 study reproduce karta hai. New research ke liye config/ml/study_stable.json aur bp-8dp-v2 contract use hota hai; current repaired evidence artifacts/remediation_v2 mein hai. Phase 5 ne multi-fold selection discipline add ki. Old notebook winners ko current deployed/promoted winners mat bolo.

## 2. Input se output tak flow

Lagged features -> train-only preprocessing -> declared estimators -> validation ranking -> fixed test comparison -> annual/seed stability -> PCA/states/anomaly/explanation studies.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### Bias/variance

Depth/leaves/regularisation capacity control karte hain. More training fit future generalisation prove nahi karta.

### Selection

Validation selects; test evaluates frozen choice. Test table mein best row dekhkar model change karna reported holdout ko selection data bana deta hai.

### Floating arithmetic

Tiny feature rounding difference tree split ke side ko change kar sakti hai. Stable bp-8dp-v2 contract quantizes explicitly; old raw-v1 archive overwritten nahi.

### PCA

Covariance eigenvectors ten-tenor change variation compress karte hain. Explained variance forecasting skill nahi.

### Anomaly labels

Real public observations ke true error labels nahi. Synthetic spike/twist precision/recall sirf injection experiment par valid hai.

### SHAP/PDP

TreeSHAP additive attribution raw prediction reconstruct karta hai. Correlated features aur marginal PDP combinations causal interpretation limit karte hain.

## 4. Actual recorded results: kya conclude kar sakte hain

Legacy notebook selected mean lightgbm_l7 test RMSE5.426542 versus zero-change5.338258; direction linear logloss.694204 versus.690358; variance linearQLIKE4.358670 versus rolling60 4.327104. Teeno legacy selected candidates baseline se worse hain.

Legacy PCA first 3 components cumulative95.5170% pre-test variance explain karte hain; held-out reconstruction RMSE.923876bp. Compression success ko return prediction success nahi bolna.

Phase 5 current policy retained zero_change, training_up_rate and rolling60; complex challengers promote nahi hue. Negative result valid research finding hai.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: M7 — Machine learning for fixed-income risk

Cell ka kaam / result ka meaning: Source imports current code but legacy config in next cell controls the research contract. Saved local-path print is provenance, not data dependency outside repo.

# M7 — Machine learning for fixed-income risk

This notebook executes the tested project engine on public Treasury data.
It covers linear/logistic models, decision trees, Random Forest, XGBoost,
LightGBM, PCA, K-Means and Isolation Forest. Ten figures show actual results,
including failures to beat simple baselines. No deep learning is added.

**Research boundary:** one-step 10Y forecasts; descriptive curve states/factors;
same-date anomaly diagnosis. Synthetic error labels are not real market truth.
The 2024–2025 evaluation period was already examined in M6, so it is not an
untouched project-wide holdout. See `docs/m7_machine_learning.md`.

```python
001 | from pathlib import Path
002 | import sys,json
003 | import numpy as np
004 | import pandas as pd
005 | import matplotlib.pyplot as plt
006 | from IPython.display import display
007 | PROJECT_ROOT=next(p for p in [Path.cwd(),*Path.cwd().parents] if (p/'src/fi_platform').exists())
008 | sys.path.insert(0,str(PROJECT_ROOT/'src'))
009 | from fi_platform.ml.service import ml_request,load_data
010 | plt.rcParams.update({'figure.figsize':(11,4),'axes.grid':True,'grid.alpha':.25})
011 | pd.set_option('display.max_columns',15)
012 | print('Project:',PROJECT_ROOT)
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** sys, json import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L004:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L005:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L006:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L007:** PROJECT_ROOT mein result store karta hai: next: generator ka pehla matching item leta hai; default na ho aur match absent ho toh StopIteration

**L008:** sys.path.insert: specified index par item insert karta hai

**L009:** fi_platform.ml.service se ml_request, load_data import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L010:** plt.rcParams.update: named entries supplied values se update karta hai

**L011:** pd.set_option: table display setting configure karta hai

**L012:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
Project: <PROJECT_ROOT>
```

> Interpretation / interview mein bolne layak: Source imports current code but legacy config in next cell controls the research contract. Saved local-path print is provenance, not data dependency outside repo.

### Cell 4: Editable chronological controls

Cell ka kaam / result ka meaning: This cell explicitly uses config/ml/study.json raw-v1. Three frozen legacy winners differ from later stable/Phase 5 policy; never present both as one current selection.

## Editable chronological controls

No random train/test split. Features precede the next-observation target.
Candidate settings are predeclared in code; validation chooses identities.
Final parameters are fitted before test, with no test early stopping.

```python
001 | STUDY_START='2011-01-03'
002 | TRAIN_END='2022-12-30'
003 | VALIDATION_END='2023-12-29'
004 | TEST_END='2025-12-31'
005 | request_path=PROJECT_ROOT/'config/ml/study.json'
006 | request=json.loads(request_path.read_text())
007 | request.update(study_start=STUDY_START,train_end=TRAIN_END,validation_end=VALIDATION_END,test_end=TEST_END)
008 | report,tables=ml_request(request,request_path.parent)
009 | assert report['status']=='completed'
010 | panel,data,masks=load_data(request,request_path.parent)
011 | test=data.subset(masks['test'])
012 | dates=pd.to_datetime(test.dates)
013 | comparison=pd.DataFrame(report['validation']['scores']+report['test']['scores'])
014 | forecasts=pd.DataFrame(report['test']['predictions'])
015 | display(pd.DataFrame(report['splits']).T)
016 | display(pd.DataFrame(report['heldout_findings']['selected_models']))
```

#### Line-by-line explanation

**L001:** STUDY_START mein result store karta hai: literal value '2011-01-03' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** TRAIN_END mein result store karta hai: literal value '2022-12-30' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L003:** VALIDATION_END mein result store karta hai: literal value '2023-12-29' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L004:** TEST_END mein result store karta hai: literal value '2025-12-31' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L005:** request_path mein result store karta hai: PROJECT_ROOT aur 'config/ml/study.json' par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L006:** request mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L007:** request.update: named entries supplied values se update karta hai

**L008:** (report, tables) mein result store karta hai: ml_request: declared ML candidates, split selection and diagnostic tables run karta hai; config vintage matter karta hai

**L009:** Condition report['status'] == 'completed' true hona required hai; false par AssertionError se cell/check stop hota hai

**L010:** (panel, data, masks) mein result store karta hai: load_data: configuration ke declared data/feature contract ko load karta hai; module import determines exact implementation

**L011:** test mein result store karta hai: data.subset ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L012:** dates mein result store karta hai: pd.to_datetime: date values ko pandas datetime axis/filter ke liye convert karta hai

**L013:** comparison mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L014:** forecasts mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L015:** display: already computed object ko notebook output mein render karta hai

**L016:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                 start         end targets
train       2011-01-03  2022-12-30    3001
validation  2023-01-03  2023-12-29     250
test        2024-01-02  2025-12-31     499
```

```text
    category        model    metric  validation_score selection_date  \
0       mean  lightgbm_l7   rmse_bp          7.414951     2023-12-29
1  direction       linear  log_loss          0.691501     2023-12-29
2   variance       linear     qlike          5.031566     2023-12-29

   test_score          baseline  baseline_test_score
0    5.426542       zero_change             5.338258
1    0.694204  training_up_rate             0.690358
2    4.358670         rolling60             4.327104
```

> Interpretation / interview mein bolne layak: This cell explicitly uses config/ml/study.json raw-v1. Three frozen legacy winners differ from later stable/Phase 5 policy; never present both as one current selection.

### Cell 6: Mean forecasts: complexity must earn its place

Cell ka kaam / result ka meaning: Legacy selected LightGBM test RMSE5.426542 is worse thanzero5.338258. Orange bar marks prior validation choice, not best test performer; no post-test reselection.

## Mean forecasts: complexity must earn its place

RMSE measures error in basis points. Zero change is a strong benchmark.
Blue bars are final chronological test scores; the selected model is marked.
The same six causal features are supplied to all supervised candidates.

```python
001 | mean=comparison.query("stage=='test' and category=='mean'").sort_values('rmse_bp')
002 | selected=report['selection']['mean']['model']
003 | fig,ax=plt.subplots(figsize=(11,5))
004 | ax.barh(mean.model,mean.rmse_bp,color=['#c45b29' if n==selected else '#286b9e' for n in mean.model])
005 | ax.axvline(float(mean.loc[mean.model=='zero_change','rmse_bp'].iloc[0]),color='black',ls='--',label='Zero change')
006 | ax.set(xlabel='Held-out RMSE (bp; lower is better)',title='Mean forecast comparison; orange = validation-selected')
007 | ax.legend();fig.tight_layout();plt.show()
008 | display(comparison.query("category=='mean'")[['stage','model','rmse_bp','mae_bp','in_sample_rmse_bp']])
```

#### Line-by-line explanation

**L001:** mean mein result store karta hai: comparison.query("stage=='test' and category=='mean'").sort_values: specified value(s) ke according rows order karta hai

**L002:** selected mein result store karta hai: report['selection']['mean'] se index/key/mask ['model'] select karta hai; parent object ko yahan change nahi karta

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** ax.barh: horizontal bar chart banata hai

**L005:** ax.axvline: vertical benchmark/threshold line draw karta hai

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** ax.legend: series labels show karta hai; fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L008:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M7 / cell6 / original saved PNG](assets/06_M7_Machine_Learning_Walkthrough_cell06_output00.png)

```text
         stage         model   rmse_bp    mae_bp  in_sample_rmse_bp
0   validation   zero_change  7.460831  6.056000                NaN
4   validation           AR1  7.461782  6.057189                NaN
6   validation        linear  7.449514  6.047514           5.031459
7   validation       tree_d3  7.655738  6.089822           5.006226
8   validation       tree_d5  7.661054  6.097309           4.995875
9   validation     forest_d4  7.481885  6.009090           4.949639
10  validation     forest_d8  7.500386  6.016654           4.842337
11  validation    xgboost_d2  7.437038  5.988463           4.962967
12  validation    xgboost_d3  7.420896  5.944515           4.903301
13  validation   lightgbm_l7  7.414951  5.879052           4.849897
14  validation  lightgbm_l15  7.516289  5.967237           4.661487
33        test   zero_change  5.338258  4.212425                NaN
37        test           AR1  5.340627  4.218867                NaN
39        test        linear  5.324693  4.210139           5.256363
40        test       tree_d3  5.333535  4.234814           5.241878
41        test       tree_d5  5.353074  4.229662           5.213974
42        test     forest_d4  5.358127  4.226391           5.177034
43        test     forest_d8  5.383605  4.245697           5.062640
44        test    xgboost_d2  5.391210  4.245657           5.186301
45        test    xgboost_d3  5.456111  4.293704           5.127163
46        test   lightgbm_l7  5.426542  4.276682           5.070017
47        test  lightgbm_l15  5.505685  4.320856           4.876732
```

> Interpretation / interview mein bolne layak: Legacy selected LightGBM test RMSE5.426542 is worse thanzero5.338258. Orange bar marks prior validation choice, not best test performer; no post-test reselection.

### Cell 8: Direction probabilities and classification errors

Cell ka kaam / result ka meaning: Probability logloss and five-bin calibration assess different aspects. Classification precision/recall at fixed threshold can be weak even if accuracy near 50%; prevalence matters.

## Direction probabilities and classification errors

The target is change > 0; a zero change is not-up. Log loss evaluates
probabilities. Precision, recall, F1, FPR and FNR use a fixed 0.5 decision
threshold. These labels are observed directions, not anomaly labels.

```python
001 | direction=comparison.query("stage=='test' and category=='direction'").sort_values('log_loss')
002 | fig,axes=plt.subplots(1,2,figsize=(13,4))
003 | axes[0].barh(direction.model,direction.log_loss,color='#286b9e')
004 | axes[0].set(xlabel='Log loss (lower is better)',title='Direction probability scores')
005 | selected=report['selection']['direction']['model']
006 | row=next(r for r in report['test']['scores'] if r['category']=='direction' and r['model']==selected)
007 | bins=[b for b in row['calibration_bins'] if b['count']>0]
008 | axes[1].plot([b['mean_probability'] for b in bins],[b['observed_up_rate'] for b in bins],'o-',label=selected)
009 | axes[1].plot([0,1],[0,1],'k--',alpha=.5)
010 | axes[1].set(xlabel='Predicted probability',ylabel='Observed up frequency',title='Five-bin calibration',xlim=(0,1),ylim=(0,1));axes[1].legend()
011 | fig.tight_layout();plt.show()
012 | display(direction[['model','log_loss','brier_score','precision','recall','f1','false_positive_rate','false_negative_rate']])
```

#### Line-by-line explanation

**L001:** direction mein result store karta hai: comparison.query("stage=='test' and category=='direction'").sort_values: specified value(s) ke according rows order karta hai

**L002:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** axes[0].barh: horizontal bar chart banata hai

**L004:** axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** selected mein result store karta hai: report['selection']['direction'] se index/key/mask ['model'] select karta hai; parent object ko yahan change nahi karta

**L006:** row mein result store karta hai: next: generator ka pehla matching item leta hai; default na ho aur match absent ho toh StopIteration

**L007:** bins mein result store karta hai: Comprehension: b ko row['calibration_bins'] se iterate aur b['count'] > 0 filter; har retained item se b banata hai

**L008:** axes[1].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L009:** axes[1].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L010:** axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; axes[1].legend: series labels show karta hai

**L011:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L012:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M7 / cell8 / original saved PNG](assets/06_M7_Machine_Learning_Walkthrough_cell08_output00.png)

```text
               model  log_loss  brier_score  precision    recall        f1  \
34  training_up_rate  0.690358     0.248606        NaN  0.000000  0.000000
48            linear  0.694204     0.250507   0.250000  0.004348  0.008547
53        xgboost_d2  0.696371     0.251566   0.350000  0.030435  0.056000
55       lightgbm_l7  0.697079     0.251832   0.500000  0.082609  0.141791
51         forest_d4  0.698124     0.252403   0.418605  0.078261  0.131868
50           tree_d5  0.699789     0.253363   0.444444  0.121739  0.191126
49           tree_d3  0.700532     0.253695   0.411765  0.213043  0.280802
54        xgboost_d3  0.701436     0.253925   0.405405  0.065217  0.112360
52         forest_d8  0.701605     0.254006   0.456140  0.113043  0.181185
56      lightgbm_l15  0.703394     0.254726   0.524590  0.139130  0.219931

    false_positive_rate  false_negative_rate
34             0.000000             1.000000
48             0.011152             0.995652
53             0.048327             0.969565
55             0.070632             0.917391
51             0.092937             0.921739
50             0.130112             0.878261
49             0.260223             0.786957
54             0.081784             0.934783
52             0.115242             0.886957
56             0.107807             0.860870
```

> Interpretation / interview mein bolne layak: Probability logloss and five-bin calibration assess different aspects. Classification precision/recall at fixed threshold can be weak even if accuracy near 50%; prevalence matters.

### Cell 10: Volatility forecasts

Cell ka kaam / result ka meaning: VarianceQLIKE may improve/worsen independently of mean/direction. Square root forecast reports second-moment scale; it is not always de-meaned conditional volatility.

## Volatility forecasts

Regressors target squared next yield changes, a noisy second-moment proxy.
Their predictions are floored at 0.01 bp². Linear predictions can require this
floor and perform poorly. QLIKE compares the same observations/units; lower wins.
Rolling60 and GARCH provide statistical benchmarks.

```python
001 | variance=comparison.query("stage=='test' and category=='variance'").sort_values('qlike')
002 | fig,axes=plt.subplots(1,2,figsize=(14,4))
003 | axes[0].barh(variance.model,variance.qlike,color='#39886b');axes[0].set(xlabel='QLIKE',title='Variance forecast losses')
004 | for name in [report['selection']['variance']['model'],'rolling60','GARCH11_normal']:
005 |  part=forecasts.query("category=='variance' and model==@name")
006 |  axes[1].plot(pd.to_datetime(part.target_date),np.sqrt(part.forecast),label=name,lw=1)
007 | axes[1].set(ylabel='Forecast sqrt(second moment), bp',title='Selected model and statistical benchmarks');axes[1].legend()
008 | fig.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** variance mein result store karta hai: comparison.query("stage=='test' and category=='variance'").sort_values: specified value(s) ke according rows order karta hai

**L002:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** axes[0].barh: horizontal bar chart banata hai; axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L004:** Har [report['selection']['variance']['model'], 'rolling60', 'GARCH11_normal'] item ko name assign karke indented body repeat karta hai

**L005:** part mein result store karta hai: forecasts.query: expression se table rows filter karta hai; @name local variable ko reference karta hai

**L006:** axes[1].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L007:** axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; axes[1].legend: series labels show karta hai

**L008:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M7 / cell10 / original saved PNG](assets/06_M7_Machine_Learning_Walkthrough_cell10_output00.png)

> Interpretation / interview mein bolne layak: VarianceQLIKE may improve/worsen independently of mean/direction. Square root forecast reports second-moment scale; it is not always de-meaned conditional volatility.

### Cell 12: Stability across calendar years and random seeds

Cell ka kaam / result ka meaning: Positive selected-minus-baseline loss means worse year-specific score. Two forest seeds are limited stability evidence, not comprehensive seed robustness.

## Stability across calendar years and random seeds

A model's average can hide deterioration. These year-wise results are diagnostic;
they do not authorize replacing the validation winner. Seed comparisons use
predeclared Random Forest settings. Positive relative loss means worse baseline performance.

```python
001 | annual=pd.DataFrame(report['heldout_findings']['annual_metrics'])
002 | fig,axes=plt.subplots(1,3,figsize=(13,4))
003 | for ax,(category,choice) in zip(axes,report['selection'].items()):
004 |  baseline={'mean':'zero_change','direction':'training_up_rate','variance':'rolling60'}[category]
005 |  a=annual[(annual.category==category)&(annual.model==choice['model'])]
006 |  b=annual[(annual.category==category)&(annual.model==baseline)].set_index('year')
007 |  delta=[float(row[choice['metric']]-b.loc[row['year'],choice['metric']]) for _,row in a.iterrows()]
008 |  ax.bar(a.year,delta,color=['#c45b29' if d>0 else '#39886b' for d in delta]);ax.axhline(0,color='black',lw=1)
009 |  ax.set(title=category+': '+choice['model'],ylabel='Selected minus baseline '+choice['metric'])
010 | fig.tight_layout();plt.show()
011 | display(pd.DataFrame(report['seed_stability']))
```

#### Line-by-line explanation

**L001:** annual mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har zip(axes, report['selection'].items()) item ko (ax, (category, choice)) assign karke indented body repeat karta hai

**L004:** baseline mein result store karta hai: {'mean': 'zero_change', 'direction': 'training_up_rate', 'variance': 'rolling60'} se index/key/mask [category] select karta hai; parent object ko yahan change nahi karta

**L005:** a mein result store karta hai: annual se index/key/mask [(annual.category == category) & (annual.model == choice['model'])] select karta hai; parent object ko yahan change nahi karta

**L006:** b mein result store karta hai: annual[(annual.category == category) & (annual.model == baseline)].set_index: chosen column ko row index banata hai

**L007:** delta mein result store karta hai: Comprehension: (_, row) ko a.iterrows() se iterate; har retained item se float(row[choice['metric']] - b.loc[row['year'], choice['metric']]) banata hai

**L008:** ax.bar: categorical/numeric heights ka vertical bar chart banata hai; ax.axhline: horizontal benchmark/threshold line draw karta hai

**L009:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L010:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L011:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M7 / cell12 / original saved PNG](assets/06_M7_Machine_Learning_Walkthrough_cell12_output00.png)

```text
    category      model    seed_a    seed_b  \
0       mean  forest_d4  20261116  20261117
1  direction  forest_d4  20261116  20261117
2   variance  forest_d4  20261116  20261117

   mean_absolute_prediction_difference    metric   score_a   score_b
0                             0.098890   rmse_bp  5.358127  5.364316
1                             0.009159  log_loss  0.698124  0.695601
2                             2.063541     qlike  4.376214  4.381105
```

> Interpretation / interview mein bolne layak: Positive selected-minus-baseline loss means worse year-specific score. Two forest seeds are limited stability evidence, not comprehensive seed robustness.

### Cell 14: PCA: empirical risk-factor compression

Cell ka kaam / result ka meaning: PCA 95.517% explained variance describes compression of training covariance. Loadings shape can suggest level/slope but labels must follow actual shape, not assumption.

## PCA: empirical risk-factor compression

PCA fits the covariance of ten-tenor changes in bp using pre-test data only.
No per-tenor variance normalization is applied. Loadings need not be labelled
level/slope/curvature if their shapes do not support that interpretation.

```python
001 | pca=report['pca'];tenors=['3M','6M','1Y','2Y','3Y','5Y','7Y','10Y','20Y','30Y']
002 | fig,axes=plt.subplots(1,2,figsize=(12,4))
003 | axes[0].bar(['PC1','PC2','PC3'],np.array(pca['explained_variance_ratio'])*100,color='#286b9e')
004 | axes[0].set(ylabel='Pre-test variation explained (%)',title='Three retained factors')
005 | for i,loading in enumerate(pca['loadings']):axes[1].plot(tenors,loading,'o-',label=f'PC{i+1}')
006 | axes[1].set(ylabel='Loading',title='Covariance factor loadings');axes[1].legend()
007 | fig.tight_layout();plt.show()
008 | print('Cumulative explained fraction:',sum(pca['explained_variance_ratio']))
009 | print('Held-out reconstruction RMSE, bp:',pca['test_reconstruction_rmse_bp'])
```

#### Line-by-line explanation

**L001:** pca mein result store karta hai: report se index/key/mask ['pca'] select karta hai; parent object ko yahan change nahi karta; tenors mein result store karta hai: Ordered values/grouping ['3M', '6M', '1Y', '2Y', '3Y', '5Y', '7Y', '10Y', '20Y', '30Y'] construct karta hai

**L002:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** axes[0].bar: categorical/numeric heights ka vertical bar chart banata hai

**L004:** axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** Har enumerate(pca['loadings']) item ko (i, loading) assign karke indented body repeat karta hai; axes[1].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L006:** axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; axes[1].legend: series labels show karta hai

**L007:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L008:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L009:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

![M7 / cell14 / original saved PNG](assets/06_M7_Machine_Learning_Walkthrough_cell14_output00.png)

```text
Cumulative explained fraction: 0.9551702891231876
Held-out reconstruction RMSE, bp: 0.92387606049147
```

> Interpretation / interview mein bolne layak: PCA 95.517% explained variance describes compression of training covariance. Loadings shape can suggest level/slope but labels must follow actual shape, not assumption.

### Cell 16: K-Means: statistical market states

Cell ka kaam / result ka meaning: Cluster names ordered by centroid yield. KMeans statistical states are not certified recession regimes; held-out assigned using fixed pre-test scaling/centres.

## K-Means: statistical market states

Three groups use the prior 10Y level, prior 10Y–2Y slope and trailing volatility.
Training-only scaling and centers remain fixed during test. Names are ordered
by centroid yield, not economic recession or verified regime labels.

```python
001 | states=report['states'];labels=np.array(states['test_labels'])
002 | fig,ax=plt.subplots(figsize=(12,4))
003 | for i,name in enumerate(states['names']):
004 |  mask=labels==i;ax.scatter(dates[mask],test.features[mask,3]/100,s=13,label=name)
005 | ax.set(ylabel='10Y yield at forecast origin (%)',title='Pre-test-fitted states assigned to held-out origins');ax.legend()
006 | fig.tight_layout();plt.show()
007 | display(pd.DataFrame(states['centers'],index=states['names'],columns=states['feature_names']))
008 | print('Seed ARI:',states['seed_stability_adjusted_rand'],'Refit ARI:',states['refit_stability_adjusted_rand'])
```

#### Line-by-line explanation

**L001:** states mein result store karta hai: report se index/key/mask ['states'] select karta hai; parent object ko yahan change nahi karta; labels mein result store karta hai: np.array: values ko numerical array banata hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har enumerate(states['names']) item ko (i, name) assign karke indented body repeat karta hai

**L004:** mask mein result store karta hai: Comparison labels == i ka boolean/mask result calculate karta hai; ax.scatter: paired values ke points draw karta hai

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; ax.legend: series labels show karta hai

**L006:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L007:** display: already computed object ko notebook output mein render karta hai

**L008:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

![M7 / cell16 / original saved PNG](assets/06_M7_Machine_Learning_Walkthrough_cell16_output00.png)

```text
                    level_10y_bp  slope_10y_2y_bp  past_20_std_bp
lower-yield state     190.963676        82.334067        3.961313
middle-yield state    249.375391       200.919708        5.320317
higher-yield state    348.690526       -38.090526        7.917416
```

```text
Seed ARI: 0.995695410757494 Refit ARI: 0.9337822669124922
```

> Interpretation / interview mein bolne layak: Cluster names ordered by centroid yield. KMeans statistical states are not certified recession regimes; held-out assigned using fixed pre-test scaling/centres.

### Cell 18: Real observations: alerts without invented truth labels

Cell ka kaam / result ka meaning: Real data scores have no truth labels. Alert rate is percentage flagged, not false-positive rate; genuine large market moves may trigger.

## Real observations: alerts without invented truth labels

Z-score and Isolation Forest fit 2011–2022; thresholds are the 99th percentile
of 2023 scores. An alert is a statistically unusual vector, not a proven bad
quote. These scores use the current observed curve change, so this is diagnosis
after observation, not next-day anomaly prediction.

```python
001 | fig,axes=plt.subplots(2,1,figsize=(12,6),sharex=True)
002 | for ax,(name,result) in zip(axes,report['anomalies']['real_unlabelled'].items()):
003 |  ax.plot(dates,result['scores'],lw=.8,label=name)
004 |  ax.axhline(result['threshold'],color='#c45b29',ls='--',label='Validation threshold')
005 |  ax.set(ylabel='Anomaly score',title=f"{name}: test alert rate {result['test_alert_rate']:.2%}");ax.legend()
006 | fig.tight_layout();plt.show()
007 | print(report['anomalies']['limitations'])
```

#### Line-by-line explanation

**L001:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har zip(axes, report['anomalies']['real_unlabelled'].items()) item ko (ax, (name, result)) assign karke indented body repeat karta hai

**L003:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L004:** ax.axhline: horizontal benchmark/threshold line draw karta hai

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; ax.legend: series labels show karta hai

**L006:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L007:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

![M7 / cell18 / original saved PNG](assets/06_M7_Machine_Learning_Walkthrough_cell18_output00.png)

```text
No real anomaly ground truth. Precision/recall/FPR/FNR apply only to paired unmodified controls and injected copies at 50% synthetic prevalence. Genuine market moves may trigger controls; these are not established real false positives. Large innovations are not necessarily data errors.
```

> Interpretation / interview mein bolne layak: Real data scores have no truth labels. Alert rate is percentage flagged, not false-positive rate; genuine large market moves may trigger.

### Cell 20: Controlled synthetic anomaly benchmark

Cell ka kaam / result ka meaning: Recall heatmap applies paired synthetic spikes/twists and artificial 50% prevalence. It cannot estimate real-world anomaly precision.

## Controlled synthetic anomaly benchmark

Each held-out vector is copied and modified by a single-tenor spike, parallel
shift or twist at 25/50/100 bp. Each scenario pairs 499 unmodified controls with
499 altered copies by default. Labels and 50% prevalence are artificial.
Results measure this injection design, not real-world anomaly accuracy.

```python
001 | synthetic=pd.DataFrame(report['anomalies']['synthetic_benchmarks'])
002 | heat=synthetic.pivot(index=['model','injection'],columns='magnitude_bp',values='recall')
003 | fig,ax=plt.subplots(figsize=(10,5));im=ax.imshow(heat.values,vmin=0,vmax=1,cmap='YlGnBu',aspect='auto')
004 | ax.set_xticks(range(len(heat.columns)),[str(int(v))+' bp' for v in heat.columns])
005 | ax.set_yticks(range(len(heat)),[a+' / '+b for a,b in heat.index]);ax.set_title('Synthetic injection recall')
006 | for i in range(len(heat)):
007 |  for j in range(len(heat.columns)):ax.text(j,i,f'{heat.iloc[i,j]:.1%}',ha='center',va='center',color='white' if heat.iloc[i,j]>.6 else 'black')
008 | fig.colorbar(im,ax=ax,label='Recall');fig.tight_layout();plt.show()
009 | display(synthetic[['model','injection','magnitude_bp','precision','recall','f1','false_positive_rate','false_negative_rate']])
```

#### Line-by-line explanation

**L001:** synthetic mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** heat mein result store karta hai: synthetic.pivot: unique index/column pairs ko wide table banata hai; duplicates par error possible

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta; im mein result store karta hai: ax.imshow: matrix ko colour-coded image/heatmap banata hai

**L004:** ax.set_xticks: x tick locations and optional labels set karta hai

**L005:** ax.set_yticks: y tick locations and optional labels set karta hai; ax.set_title: plot title set karta hai

**L006:** Har range(len(heat)) item ko i assign karke indented body repeat karta hai

**L007:** Har range(len(heat.columns)) item ko j assign karke indented body repeat karta hai; ax.text: plot ke chosen coordinates par annotation deta hai

**L008:** fig.colorbar: colour scale ki value legend add karta hai; fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L009:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M7 / cell20 / original saved PNG](assets/06_M7_Machine_Learning_Walkthrough_cell20_output00.png)

```text
               model     injection  magnitude_bp  precision    recall  \
0          max_abs_z  single_tenor          25.0   1.000000  0.022044
1          max_abs_z  single_tenor          50.0   1.000000  0.470942
2          max_abs_z  single_tenor         100.0   1.000000  1.000000
3          max_abs_z      parallel          25.0   1.000000  0.120240
4          max_abs_z      parallel          50.0   1.000000  1.000000
5          max_abs_z      parallel         100.0   1.000000  1.000000
6          max_abs_z         twist          25.0   1.000000  0.038076
7          max_abs_z         twist          50.0   1.000000  1.000000
8          max_abs_z         twist         100.0   1.000000  1.000000
9   isolation_forest  single_tenor          25.0   0.500000  0.002004
10  isolation_forest  single_tenor          50.0   0.500000  0.002004
11  isolation_forest  single_tenor         100.0   0.500000  0.002004
12  isolation_forest      parallel          25.0   0.997930  0.965932
13  isolation_forest      parallel          50.0   0.998000  1.000000
14  isolation_forest      parallel         100.0   0.998000  1.000000
15  isolation_forest         twist          25.0   0.857143  0.012024
16  isolation_forest         twist          50.0   0.995305  0.424850
17  isolation_forest         twist         100.0   0.996491  0.569138

          f1  false_positive_rate  false_negative_rate
0   0.043137             0.000000             0.977956
1   0.640327             0.000000             0.529058
2   1.000000             0.000000             0.000000
3   0.214669             0.000000             0.879760
4   1.000000             0.000000             0.000000
5   1.000000             0.000000             0.000000
6   0.073359             0.000000             0.961924
7   1.000000             0.000000             0.000000
8   1.000000             0.000000             0.000000
9   0.003992             0.002004             0.997996
10  0.003992             0.002004             0.997996
11  0.003992             0.002004             0.997996
12  0.981670             0.002004             0.034068
13  0.998999             0.002004             0.000000
14  0.998999             0.002004             0.000000
15  0.023715             0.002004             0.987976
16  0.595506             0.002004             0.575150
17  0.724490             0.002004             0.430862
```

> Interpretation / interview mein bolne layak: Recall heatmap applies paired synthetic spikes/twists and artificial 50% prevalence. It cannot estimate real-world anomaly precision.

### Cell 22: Explainability: feature importance and SHAP

Cell ka kaam / result ka meaning: Gain,TreeSHAP and blocked permutation are different importance definitions. Additivity checks reconstruct model output, not economic causality.

## Explainability: feature importance and SHAP

The explained XGBoost variant is chosen on validation among XGBoost mean
models, whether or not it wins overall. Exact native TreeSHAP contributions
plus the bias reconstruct each raw forecast. Gain and blocked-permutation
importance provide different views. None establishes a causal effect.

```python
001 | explanation=report['explainability'];names=report['feature_names'];perm=pd.DataFrame(explanation['blocked_permutation']).set_index('feature')
002 | fig,axes=plt.subplots(1,3,figsize=(15,5))
003 | axes[0].barh(names,[explanation['split_gain_importance'][n] for n in names]);axes[0].set(xlabel='Normalized split gain',title=explanation['model'])
004 | axes[1].barh(names,[explanation['mean_absolute_shap_bp'][n] for n in names]);axes[1].set(xlabel='Mean absolute SHAP (bp)',title='TreeSHAP attribution')
005 | axes[2].barh(names,perm.loc[names,'mse_increase_bp2'],xerr=perm.loc[names,'repeat_std_bp2']);axes[2].axvline(0,color='black');axes[2].set(xlabel='MSE increase (bp squared)',title='20-row block permutation')
006 | fig.tight_layout();plt.show()
007 | print('Maximum SHAP additivity error, bp:',explanation['shap_additivity_max_error_bp'])
```

#### Line-by-line explanation

**L001:** explanation mein result store karta hai: report se index/key/mask ['explainability'] select karta hai; parent object ko yahan change nahi karta; names mein result store karta hai: report se index/key/mask ['feature_names'] select karta hai; parent object ko yahan change nahi karta; perm mein result store karta hai: pd.DataFrame(explanation['blocked_permutation']).set_index: chosen column ko row index banata hai

**L002:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** axes[0].barh: horizontal bar chart banata hai; axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L004:** axes[1].barh: horizontal bar chart banata hai; axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** axes[2].barh: horizontal bar chart banata hai; axes[2].axvline: vertical benchmark/threshold line draw karta hai; axes[2].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L006:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L007:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

![M7 / cell22 / original saved PNG](assets/06_M7_Machine_Learning_Walkthrough_cell22_output00.png)

```text
Maximum SHAP additivity error, bp: 7.152557373046875e-07
```

> Interpretation / interview mein bolne layak: Gain,TreeSHAP and blocked permutation are different importance definitions. Additivity checks reconstruct model output, not economic causality.

### Cell 24: Partial dependence

Cell ka kaam / result ka meaning: Marginal PDP can move correlated features into unrealistic combinations. Saved findings retain underperformance; current selection policy is in Phase 5.

## Partial dependence

Each feature is varied over its pre-test 5th–95th percentile while averaging
over 128 pre-test background rows. Correlated features can make these hypothetical
combinations unrealistic. Curves describe model behavior, not intervention effects.

```python
001 | pdp=pd.DataFrame(explanation['partial_dependence']);fig,axes=plt.subplots(2,3,figsize=(13,7))
002 | for ax,name in zip(axes.flat,names):
003 |  part=pdp[pdp.feature==name];ax.plot(part.feature_value,part.mean_prediction_bp);ax.set(xlabel=name,ylabel='Mean prediction (bp)')
004 | fig.suptitle('Marginal partial dependence of explained XGBoost model');fig.tight_layout();plt.show()
005 | display(pd.DataFrame(report['heldout_findings']['selected_models']))
006 | for limitation in report['limitations']:print('- '+limitation)
007 | print('All calculations are research outputs; live approval:',report['live_approved'])
```

#### Line-by-line explanation

**L001:** pdp mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har zip(axes.flat, names) item ko (ax, name) assign karke indented body repeat karta hai

**L003:** part mein result store karta hai: pdp se index/key/mask [pdp.feature == name] select karta hai; parent object ko yahan change nahi karta; ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain; ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L004:** fig.suptitle: whole figure title set karta hai; fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L005:** display: already computed object ko notebook output mein render karta hai

**L006:** Har report['limitations'] item ko limitation assign karke indented body repeat karta hai; print: values/message stdout mein dikhata hai; printing independent verification nahi

**L007:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

![M7 / cell24 / original saved PNG](assets/06_M7_Machine_Learning_Walkthrough_cell24_output00.png)

```text
    category        model    metric  validation_score selection_date  \
0       mean  lightgbm_l7   rmse_bp          7.414951     2023-12-29
1  direction       linear  log_loss          0.691501     2023-12-29
2   variance       linear     qlike          5.031566     2023-12-29

   test_score          baseline  baseline_test_score
0    5.426542       zero_change             5.338258
1    0.694204  training_up_rate             0.690358
2    4.358670         rolling60             4.327104
```

```text
- Selected archived vintages are not point-in-time revision histories; chronological splitting cannot eliminate revision bias.
- The test period was previously studied in M6; prospective performance requires new data and a separately governed protocol.
- Synthetic anomaly labels are controlled probes, not verified historical errors. Metrics depend on injection design and artificial prevalence.
- KMeans states have no recession/regime ground truth. PCA factors and SHAP/PDP are descriptive, not causal.
- One-step one-tenor forecasts; squared changes are noisy volatility targets. Clipped linear variance forecasts can perform badly.
- Small fixed model catalogue, no claims of exhaustive tuning or guaranteed alpha. Seeds and year-wise results are diagnostics, not model reselection.
- Correlated predictors complicate attribution; marginal perturbations can be off-support. No deep learning or live trading approval.
All calculations are research outputs; live approval: False
```

> Interpretation / interview mein bolne layak: Marginal PDP can move correlated features into unrealistic combinations. Saved findings retain underperformance; current selection policy is in Phase 5.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### canonical_features

> Algorithm ko samjho: raw-v1 retains legacy arithmetic; bp-8dp-v2 rounds bp features explicitly to 8 decimal places for cross-platform stability. Contract name recorded; changing it changes model inputs and requires consistent reference adapter, not silent archive rewrite.

Source: [src/fi_platform/timeseries/data.py#L11](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/timeseries/data.py#L11). Exact source lines 11-23.

```python
0011 | def canonical_features(values, contract='bp-8dp-v2'):
0012 |     """Versioned basis-point feature precision, applied before fit AND inference.
0013 |
0014 |     Eight decimals in bp is far below the public quote resolution. This removes
0015 |     measured arithmetic noise, not genuine changes or all possible split edges.
0016 |     Historical raw-v1 studies remain reproducible and explicitly restricted.
0017 |     """
0018 |     if contract not in FEATURE_CONTRACTS:
0019 |         raise ValueError('Unknown feature contract')
0020 |     values = np.asarray(values, dtype=float)
0021 |     if values.ndim != 2 or not np.isfinite(values).all():
0022 |         raise ValueError('Finite feature matrix required')
0023 |     return np.around(values, 8) if contract == 'bp-8dp-v2' else values.copy()
```

**Source L11:** Function canonical_features(values, contract='bp-8dp-v2') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L12:** literal value 'Versioned basis-point feature precision, applied before fit AND inference.\n\n    Eight decimals in bp is far below the public quote resolution. This removes\n    measured arithmetic noise, not genuine changes or all possible split edges.\n    Historical raw-v1 studies remain reproducible and explicitly restricted.\n    ' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L14:** Line 12 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L15:** Line 12 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L16:** Line 12 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L17:** Line 12 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L18:** Condition contract not in FEATURE_CONTRACTS true ho toh indented branch execute; otherwise else/next statement

**Source L19:** ValueError('Unknown feature contract') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L20:** values mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L21:** Condition values.ndim != 2 or not np.isfinite(values).all() true ho toh indented branch execute; otherwise else/next statement

**Source L22:** ValueError('Finite feature matrix required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L23:** Caller ko return deta hai: contract == 'bp-8dp-v2' true ho toh np.around(values, 8), otherwise values.copy() choose karta hai

### fit_model

> Algorithm ko samjho: Choose estimator and target transformation, fit declared training input; preprocessing learned on training only. Calibrated variants and target scales must match predictor contract. Selection is handled separately, not by training loss alone.

Source: [src/fi_platform/ml/models.py#L49](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/ml/models.py#L49). Exact source lines 49-62.

```python
0049 | def fit_model(name, category, x, changes, seed=SEED, feature_contract='raw-v1'):
0050 |     x = np.asarray(x, dtype=float); y = np.asarray(changes, dtype=float)
0051 |     if x.ndim != 2 or len(x) < 100 or y.shape != (len(x),) or not np.isfinite(x).all() or not np.isfinite(y).all():
0052 |         raise ValueError('Need finite aligned training data and >=100 observations')
0053 |     target = (y > 0).astype(int) if category == 'direction' else y*y if category == 'variance' else y
0054 |     if category == 'direction' and len(np.unique(target)) != 2:
0055 |         raise ValueError('Direction training needs both classes')
0056 |     model = estimator(name, category, seed)
0057 |     x = canonical_features(x, feature_contract)
0058 |     model.fi_feature_contract_ = feature_contract
0059 |     with warnings.catch_warnings():
0060 |         warnings.simplefilter('error', ConvergenceWarning)
0061 |         model.fit(x, target)
0062 |     return model
```

**Source L49:** Function fit_model(name, category, x, changes, seed=SEED, feature_contract='raw-v1') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L50:** x mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai; y mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L51:** Condition x.ndim != 2 or len(x) < 100 or y.shape != (len(x),) or (not np.isfinite(x).all()) or (not np.isfinite(y).all()) true ho toh indented branch execute; otherwise else/next statement

**Source L52:** ValueError('Need finite aligned training data and >=100 observations') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L53:** target mein result store karta hai: category == 'direction' true ho toh (y > 0).astype(int), otherwise y * y if category == 'variance' else y choose karta hai

**Source L54:** Condition category == 'direction' and len(np.unique(target)) != 2 true ho toh indented branch execute; otherwise else/next statement

**Source L55:** ValueError('Direction training needs both classes') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L56:** model mein result store karta hai: estimator ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L57:** x mein result store karta hai: canonical_features ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L58:** model.fi_feature_contract_ mein result store karta hai: existing variable feature_contract ki value reuse karta hai; new model fitting imply nahi hoti

**Source L59:** Context-managed resource: warnings.catch_warnings(); exit/error par context cleanup semantics apply

**Source L60:** warnings.simplefilter ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L61:** model.fit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L62:** Caller ko return deta hai: existing variable model ki value reuse karta hai; new model fitting imply nahi hoti

### select

> Algorithm ko samjho: Validation candidate loss rows grouped by target; deterministic ranking/tiebreak chooses model. This original single-validation selection differs from stronger Phase 5 multi-fold promotion policy.

Source: [src/fi_platform/ml/study.py#L54](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/ml/study.py#L54). Exact source lines 54-61.

```python
0054 | def select(validation):
0055 |     if validation['stage'] != 'validation': raise ValueError('Selection requires validation, never test')
0056 |     chosen = {}
0057 |     for category, metric in METRICS.items():
0058 |         best = min((s for s in validation['scores'] if s['category']==category),key=lambda s:(s[metric],s['model']))
0059 |         chosen[category] = {'model':best['model'],'metric':metric,'validation_score':best[metric],
0060 |                             'selection_date':validation['forecast_end']}
0061 |     return chosen
```

**Source L54:** Function select(validation) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L55:** Condition validation['stage'] != 'validation' true ho toh indented branch execute; otherwise else/next statement; ValueError('Selection requires validation, never test') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L56:** chosen mein result store karta hai: Named fields ka dictionary banata hai:

**Source L57:** Har METRICS.items() item ko (category, metric) assign karke indented body repeat karta hai

**Source L58:** best mein result store karta hai: min: minimum leta hai

**Source L59:** chosen[category] mein result store karta hai: Named fields ka dictionary banata hai: 'model', 'metric', 'validation_score', 'selection_date'

**Source L60:** validation se index/key/mask ['forecast_end'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**Source L61:** Caller ko return deta hai: existing variable chosen ki value reuse karta hai; new model fitting imply nahi hoti

### tree_shap

> Algorithm ko samjho: Native contribution output includes feature contributions and bias. Sum must reconstruct raw forecast within tolerance. This verifies attribution arithmetic; dependence and causal interpretation remain unsupported.

Source: [src/fi_platform/ml/models.py#L99](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/ml/models.py#L99). Exact source lines 99-106.

```python
0099 | def tree_shap(model, x):
0100 |     """Native exact TreeSHAP for XGBoost raw regression outputs, bias last."""
0101 |     if not isinstance(model, XGBRegressor): raise ValueError('XGBoost regressor required')
0102 |     contribution = model.get_booster().predict(DMatrix(x), pred_contribs=True, approx_contribs=False)
0103 |     raw = model.get_booster().predict(DMatrix(x), output_margin=True)
0104 |     error = float(np.max(np.abs(contribution.sum(axis=1)-raw)))
0105 |     if error > 1e-4: raise ValueError('SHAP additivity check failed')
0106 |     return contribution, error
```

**Source L99:** Function tree_shap(model, x) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L100:** literal value 'Native exact TreeSHAP for XGBoost raw regression outputs, bias last.' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L101:** Condition not isinstance(model, XGBRegressor) true ho toh indented branch execute; otherwise else/next statement; ValueError('XGBoost regressor required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L102:** contribution mein result store karta hai: model.get_booster().predict ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L103:** raw mein result store karta hai: model.get_booster().predict ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L104:** error mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L105:** Condition error > 0.0001 true ho toh indented branch execute; otherwise else/next statement; ValueError('SHAP additivity check failed') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L106:** Caller ko return deta hai: Ordered values/grouping (contribution, error) construct karta hai

### estimator

> Algorithm ko samjho: Declared specification maps to regression/classification algorithms and bounded hyperparameters. Target category determines objective; seed controls stochastic estimators. No search across test outcomes happens here.

Source: [src/fi_platform/ml/models.py#L23](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/ml/models.py#L23). Exact source lines 23-46.

```python
0023 | def estimator(name, category, seed=SEED):
0024 |     if name not in SPECS or category not in ('mean', 'direction', 'variance'):
0025 |         raise ValueError('Unknown model/target')
0026 |     classification = category == 'direction'; spec = SPECS[name]
0027 |     if name == 'linear':
0028 |         model = LogisticRegression(C=np.inf, max_iter=2000, tol=1e-9) if classification else LinearRegression()
0029 |         return make_pipeline(StandardScaler(), model)
0030 |     if name.startswith('tree'):
0031 |         cls = DecisionTreeClassifier if classification else DecisionTreeRegressor
0032 |         return cls(max_depth=spec['depth'], min_samples_leaf=40, random_state=seed)
0033 |     if name.startswith('forest'):
0034 |         cls = RandomForestClassifier if classification else RandomForestRegressor
0035 |         return cls(n_estimators=120, max_depth=spec['depth'], min_samples_leaf=30,
0036 |                    max_features=1.0, random_state=seed, n_jobs=1)
0037 |     if name.startswith('xgboost'):
0038 |         cls = XGBClassifier if classification else XGBRegressor
0039 |         return cls(n_estimators=100, max_depth=spec['depth'], learning_rate=.04,
0040 |                    min_child_weight=30, reg_lambda=5, subsample=1, colsample_bytree=1,
0041 |                    tree_method='hist', n_jobs=1, random_state=seed,
0042 |                    objective='binary:logistic' if classification else 'reg:squarederror')
0043 |     cls = LGBMClassifier if classification else LGBMRegressor
0044 |     return cls(n_estimators=100, num_leaves=spec['leaves'], learning_rate=.04,
0045 |                min_child_samples=40, reg_lambda=5, random_state=seed, n_jobs=1,
0046 |                deterministic=True, force_col_wise=True, verbosity=-1)
```

**Source L23:** Function estimator(name, category, seed=SEED) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L24:** Condition name not in SPECS or category not in ('mean', 'direction', 'variance') true ho toh indented branch execute; otherwise else/next statement

**Source L25:** ValueError('Unknown model/target') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L26:** classification mein result store karta hai: Comparison category == 'direction' ka boolean/mask result calculate karta hai; spec mein result store karta hai: SPECS se index/key/mask [name] select karta hai; parent object ko yahan change nahi karta

**Source L27:** Condition name == 'linear' true ho toh indented branch execute; otherwise else/next statement

**Source L28:** model mein result store karta hai: classification true ho toh LogisticRegression(C=np.inf, max_iter=2000, tol=1e-09), otherwise LinearRegression() choose karta hai

**Source L29:** Caller ko return deta hai: make_pipeline ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L30:** Condition name.startswith('tree') true ho toh indented branch execute; otherwise else/next statement

**Source L31:** cls mein result store karta hai: classification true ho toh DecisionTreeClassifier, otherwise DecisionTreeRegressor choose karta hai

**Source L32:** Caller ko return deta hai: cls ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L33:** Condition name.startswith('forest') true ho toh indented branch execute; otherwise else/next statement

**Source L34:** cls mein result store karta hai: classification true ho toh RandomForestClassifier, otherwise RandomForestRegressor choose karta hai

**Source L35:** Caller ko return deta hai: cls ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L36:** Argument max_features: literal value 1.0 set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument random_state: existing variable seed ki value reuse karta hai; new model fitting imply nahi hoti; Argument n_jobs: literal value 1 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L37:** Condition name.startswith('xgboost') true ho toh indented branch execute; otherwise else/next statement

**Source L38:** cls mein result store karta hai: classification true ho toh XGBClassifier, otherwise XGBRegressor choose karta hai

**Source L39:** Caller ko return deta hai: cls ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L40:** Argument min_child_weight: literal value 30 set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument reg_lambda: literal value 5 set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument subsample: literal value 1 set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument colsample_bytree: literal value 1 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L41:** Argument tree_method: literal value 'hist' set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument n_jobs: literal value 1 set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument random_state: existing variable seed ki value reuse karta hai; new model fitting imply nahi hoti

**Source L42:** Argument objective: classification true ho toh 'binary:logistic', otherwise 'reg:squarederror' choose karta hai

**Source L43:** cls mein result store karta hai: classification true ho toh LGBMClassifier, otherwise LGBMRegressor choose karta hai

**Source L44:** Caller ko return deta hai: cls ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L45:** Argument min_child_samples: literal value 40 set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument reg_lambda: literal value 5 set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument random_state: existing variable seed ki value reuse karta hai; new model fitting imply nahi hoti; Argument n_jobs: literal value 1 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L46:** Argument deterministic: literal value True set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument force_col_wise: literal value True set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument verbosity: -1 unary operation; ~ boolean mask invert, - sign reverse, not logical negation hota hai

### risk_factors

> Algorithm ko samjho: PCA fit pre-test covariance of tenor changes (not arbitrary test scaling), retain three components; test reconstructed by inverse projection. Eigenvector sign arbitrary, explained variance descriptive.

Source: [src/fi_platform/ml/unsupervised.py#L17](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/ml/unsupervised.py#L17). Exact source lines 17-33.

```python
0017 | def risk_factors(train, test):
0018 |     train, test = finite_matrix(train), finite_matrix(test)
0019 |     pca = PCA(n_components=3, svd_solver='full').fit(train)
0020 |     # Resolve arbitrary sign for reproducible presentation only.
0021 |     for row in pca.components_:
0022 |         if row[np.argmax(np.abs(row))] < 0: row *= -1
0023 |     transformed = pca.transform(test); reconstructed = pca.inverse_transform(transformed)
0024 |     covariance = np.cov(train, rowvar=False, ddof=1)
0025 |     eigenvalues = np.linalg.eigvalsh(covariance)[::-1]
0026 |     return {'training_center_bp': pca.mean_.tolist(), 'loadings': pca.components_.tolist(),
0027 |             'explained_variance_ratio': pca.explained_variance_ratio_.tolist(),
0028 |             'eigenvalues_bp2': pca.explained_variance_.tolist(),
0029 |             'eigenvalue_reference_max_error': float(np.max(np.abs(eigenvalues[:3]-pca.explained_variance_))),
0030 |             'orthogonality_error': float(np.max(np.abs(pca.components_@pca.components_.T-np.eye(3)))),
0031 |             'test_reconstruction_rmse_bp': float(np.sqrt(np.mean((test-reconstructed)**2))),
0032 |             'test_scores_bp': transformed.tolist(),
0033 |             'interpretation': 'Unscaled ten-tenor changes in bp; empirical covariance factors, not causal economic factors.'}
```

**Source L17:** Function risk_factors(train, test) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L18:** (train, test) mein result store karta hai: Ordered values/grouping (finite_matrix(train), finite_matrix(test)) construct karta hai

**Source L19:** pca mein result store karta hai: PCA(n_components=3, svd_solver='full').fit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L20:** Comment: Resolve arbitrary sign for reproducible presentation only.. Yeh explanation hai, executable statement nahi

**Source L21:** Har pca.components_ item ko row assign karke indented body repeat karta hai

**Source L22:** Condition row[np.argmax(np.abs(row))] < 0 true ho toh indented branch execute; otherwise else/next statement; row ko existing value aur -1 ke multiply se update karta hai

**Source L23:** transformed mein result store karta hai: pca.transform ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; reconstructed mein result store karta hai: pca.inverse_transform ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L24:** covariance mein result store karta hai: np.cov numerical operation evaluate karta hai; inputs train hain

**Source L25:** eigenvalues mein result store karta hai: np.linalg.eigvalsh(covariance) se index/key/mask [::-1] select karta hai; parent object ko yahan change nahi karta

**Source L26:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'training_center_bp', 'loadings', 'explained_variance_ratio', 'eigenvalues_bp2', 'eigenvalue_reference_max_error', 'orthogonality_error', 'test_reconstruction_rmse_bp', 'test_scores_bp', 'interpretation'

**Source L27:** pca.explained_variance_ratio_.tolist: array/series ko Python list banata hai; previous multiline statement ka continued part

**Source L28:** pca.explained_variance_.tolist: array/series ko Python list banata hai; previous multiline statement ka continued part

**Source L29:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L30:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L31:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L32:** transformed.tolist: array/series ko Python list banata hai; previous multiline statement ka continued part

**Source L33:** literal value 'Unscaled ten-tenor changes in bp; empirical covariance factors, not causal economic factors.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

## 7. Interview questions aur suggested answers

### 1. XGBoost use karne ka justification?

Nonlinear challenger as a predeclared comparison. It earns promotion only with consistent validation benefit, not library reputation.

### 2. Best test model deploy kyun nahi?

Holdout selection leakage ho jayegi; future separately designed validation required hai.

### 3. Feature importance causal hai?

Nahi. It explains model response to observed/constructed feature changes; intervention claim unsupported.

### 4. PCA 95% means 95% accuracy?

No, it is fraction of covariance variance represented, not classification accuracy or forecast skill.

### 5. Raw-v1 repair kya tha?

Feature arithmetic/tree boundary sensitivity ke liye explicit stable feature contract and reference adapters added; original evidence preserved for traceability.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: Legacy selected versus baseline loss difference nikalo.

Pehle khud solve karo. Checkpoint: 5.426542-5.338258=.088284bp RMSE worse; positive model-minus-baseline means deterioration.

### Exercise 2: Dataset randomly split kar do toh?

Pehle khud solve karo. Checkpoint: Time dependence/regimes and future information mixing methodological problem banega.

### Exercise 3: PDP ko policy effect bolna correct?

Pehle khud solve karo. Checkpoint: No. Holding other correlated features fixed can generate unrealistic combinations.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 06_M7_Machine_Learning_Walkthrough.ipynb --minimum-plots 10 --output-dir .tmp/learning-rerun-m7
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/m7_machine_learning.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m7_machine_learning.md)

[docs/verification_remediation_2026-11-16.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/verification_remediation_2026-11-16.md)

[config/ml/study_stable.json](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/config/ml/study_stable.json)

[artifacts/remediation_v2/validation/validation_report.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/remediation_v2/validation/validation_report.md)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
