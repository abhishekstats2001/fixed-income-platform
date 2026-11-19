# M10 | Synthetic credit scorecard, PD/LGD/EAD aur migration

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [09_M10_Credit_Risk_Walkthrough.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/09_M10_Credit_Risk_Walkthrough.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

M10 deliberately synthetic borrower cohorts use karta hai. Scorecard probability of default estimate karta hai; pooled training LGD and credit conversion factor EAD/expected loss supply karte hain. Discrimination, probability calibration and financial loss separate criteria hain.

Original notebook M10 historical protocol demonstrate karta hai. Phase 5 ne candidate selection aur calibration ke liye disjoint cohorts add kiye; current stronger protocol ko Phase 5 guide mein padho. Synthetic performance actual bank borrower/lending performance nahi hai.

## 2. Input se output tak flow

Synthetic labelled cohorts -> mature chronological splits -> bins/scorecard fitting -> PD calibration -> frozen threshold -> expected loss and reliability -> monthly backtests -> rating transitions.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### PD

Defined horizon mein default probability. AUC ranking assesses; mean PD/reliability absolute probability assess. Good ranking does not ensure calibration.

### EL

Expected loss=PD*LGD*EAD. EAD=drawn balance+CCF*undrawn commitment. Units are probability, fraction and currency.

### Score

Higher project score lower fitted PD indicate karta hai. Additive points relative contributions hain; universal credit bureau score nahi.

### Maturity gaps

12-month outcomes prediction date par matured hone chahiye. Immature future labels training mein include nahi karte.

### Threshold

Decision threshold validation par fixed; precision/recall depend on prevalence and threshold. Accuracy rare defaults mein misleading ho sakti hai.

### Migration

One-year rating transition rows sum 1. P^3/P^5 time-homogeneous Markov scenario hai; independently validated multi-year PD forecast nahi.

## 4. Actual recorded results: kya conclude kar sakte hain

Notebook test has 3840 synthetic borrowers; per-borrower table PD, score, EAD, LGD, EL and realised synthetic loss connects model to economics.

Calibration/raw/baseline discrimination and Brier/logloss shown separately. Changing bin count reruns the experiment; original saved outcomes remain historical evidence.

Updated Phase 5 result: calibrated mean PD 6.1143% versus observed default7.6823%; EL2.434m versus realised synthetic3.014m. Underestimation retained, not hidden by passing numerical checks.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: M10 - Credit scorecard, expected loss and rating migration

Cell ka kaam / result ka meaning: Imports synthetic credit data and records all input hashes. FEATURES intentionally excludes default outcome and hidden generator PD.

# M10 - Credit scorecard, expected loss and rating migration

**Every borrower, rating, default and recovery in this notebook is synthetic.**
This is a reproducible research demonstration, not a lending approval model.
It recalculates PD, LGD, EAD, expected loss, an additive logistic scorecard,
held-out performance and annual rating migration. Higher score means lower PD.
The score is project-specific, not a commercial credit bureau score.


```python
001 | from pathlib import Path
002 | import sys, json, hashlib
003 | import numpy as np
004 | import pandas as pd
005 | import matplotlib.pyplot as plt
006 | from IPython.display import display
007 | from sklearn.metrics import roc_curve, precision_recall_curve
008 | ROOT=Path.cwd()
009 | if not (ROOT/'src/fi_platform').exists(): ROOT=ROOT.parent
010 | sys.path.insert(0,str(ROOT/'src'))
011 | from fi_platform.credit.data import load_data, FEATURES, RATINGS
012 | from fi_platform.credit.service import study
013 | from fi_platform.credit.metrics import loss_components
014 | plt.rcParams.update({'figure.figsize':(11,4.5),'axes.spines.top':False,'axes.spines.right':False})
015 | inputs=[ROOT/'data/history/demo.db',ROOT/'artifacts/history_audit/history_observations.csv',ROOT/'data/credit/synthetic_loans.csv']
016 | before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** sys, json, hashlib import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L004:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L005:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L006:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L007:** sklearn.metrics se roc_curve, precision_recall_curve import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L008:** ROOT mein result store karta hai: Path.cwd: current notebook/process directory leta hai

**L009:** Condition not (ROOT / 'src/fi_platform').exists() true ho toh indented branch execute; otherwise else/next statement; ROOT mein result store karta hai: ROOT ka attribute parent read karta hai

**L010:** sys.path.insert: specified index par item insert karta hai

**L011:** fi_platform.credit.data se load_data, FEATURES, RATINGS import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L012:** fi_platform.credit.service se study import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L013:** fi_platform.credit.metrics se loss_components import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L014:** plt.rcParams.update: named entries supplied values se update karta hai

**L015:** inputs mein result store karta hai: Ordered values/grouping [ROOT / 'data/history/demo.db', ROOT / 'artifacts/history_audit/history_observations.csv', ROOT / 'data/credit/synthetic_loans.csv'] construct karta hai

**L016:** before mein result store karta hai: Comprehension: p ko inputs se iterate; har retained item se p.name: hashlib.sha256(p.read_bytes()).hexdigest() mapping entry banata hai

#### Saved notebook outputs (not recomputed by this PDF build)

Is cell ka saved visible output nahi; imports/controls/variables later cells ko state supply karte hain. No output does not mean no execution.

> Interpretation / interview mein bolne layak: Imports synthetic credit data and records all input hashes. FEATURES intentionally excludes default outcome and hidden generator PD.

### Cell 4: Controls and time-aware study

Cell ka kaam / result ka meaning: Test row 42 is positional synthetic borrower selection. Bins 6 change fitted scorecard experiment; holdout and maturity-gap counts explicit.

## Controls and time-aware study
Training origins: 2016-2019, with outcomes matured by 2020-12-31. Validation
origins: 2021, matured by 2022-12-31. Frozen test origins: 2023-2024, evaluated
after all twelve-month outcomes are available by 2025-12-31. Gap years prevent
using future default outcomes. Validation selects regularization, calibration and
the classification threshold; it is not an independent performance sample.


```python
001 | SELECTED_TEST_ROW=42  # choose a synthetic borrower position, 0 to 3839
002 | SCORECARD_BINS=6       # editable research experiment; default 6
003 | request=json.loads((ROOT/'config/credit/study.json').read_text())
004 | request['scorecard']['bins']=SCORECARD_BINS
005 | frame=load_data(request['data'],ROOT/'config/credit')
006 | result=study(frame,request); report=result['report']; pred=result['predictions']
007 | test=pred.loc[pred.stage=='test'].reset_index(drop=True)
008 | metrics=pd.DataFrame(report['metrics']);monthly=pd.DataFrame(report['monthly_backtests'])
009 | monthly['date']=pd.to_datetime(monthly.cohort_month)
010 | display(pd.DataFrame(report['portfolio_totals']))
011 | print('Excluded maturity-gap rows:',report['excluded_gap_rows'])
012 | print('Frozen classification threshold:',report['scorecard']['classification_threshold'])
```

#### Line-by-line explanation

**L001:** SELECTED_TEST_ROW mein result store karta hai: literal value 42 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** SCORECARD_BINS mein result store karta hai: literal value 6 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L003:** request mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L004:** request['scorecard']['bins'] mein result store karta hai: existing variable SCORECARD_BINS ki value reuse karta hai; new model fitting imply nahi hoti

**L005:** frame mein result store karta hai: load_data: configuration ke declared data/feature contract ko load karta hai; module import determines exact implementation

**L006:** result mein result store karta hai: study: synthetic credit modelling/evaluation pipeline execute karta hai; report mein result store karta hai: result se index/key/mask ['report'] select karta hai; parent object ko yahan change nahi karta; pred mein result store karta hai: result se index/key/mask ['predictions'] select karta hai; parent object ko yahan change nahi karta

**L007:** test mein result store karta hai: pred.loc[pred.stage == 'test'].reset_index: index ko reset/column banata hai

**L008:** metrics mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; monthly mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L009:** monthly['date'] mein result store karta hai: pd.to_datetime: date values ko pandas datetime axis/filter ke liye convert karta hai

**L010:** display: already computed object ko notebook output mein render karta hai

**L011:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L012:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
        stage  observations  default_count  predicted_defaults       ead_usd  \
0       train          7680            452          513.991493  1.690871e+08
1  validation          1920            129          129.000001  4.223461e+07
2        test          3840            295          260.122687  8.074723e+07

   expected_loss_usd  realized_loss_usd  realized_to_expected_loss
0       5.582189e+06       4.647446e+06                   0.832549
1       1.440224e+06       1.292424e+06                   0.897377
2       2.698971e+06       3.014024e+06                   1.116731
```

```text
Excluded maturity-gap rows: 3840
Frozen classification threshold: 0.11
```

> Interpretation / interview mein bolne layak: Test row 42 is positional synthetic borrower selection. Bins 6 change fitted scorecard experiment; holdout and maturity-gap counts explicit.

### Cell 5

Cell ka kaam / result ka meaning: AUC/KS discrimination separate from logloss/Brier calibration. Candidate scores and pooled loss terms expose assumptions; none is actual borrower lending validation.

```python
001 | display(metrics.loc[metrics.stage=='test',['model','observations','defaults','roc_auc','gini','ks','average_precision','log_loss','brier','f1','precision','recall','accuracy']])
002 | display(pd.DataFrame(report['candidates']))
003 | display(pd.DataFrame([report['loss_components']]))
004 | print('No outcome or latent generator PD is a fitted predictor:',list(FEATURES))
```

#### Line-by-line explanation

**L001:** display: already computed object ko notebook output mein render karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                  model  observations  defaults   roc_auc      gini        ks  \
6         scorecard_raw          3840       295  0.724917  0.449835  0.345925
7  scorecard_calibrated          3840       295  0.724917  0.449835  0.345925
8   training_prevalence          3840       295  0.500000  0.000000  0.000000

   average_precision  log_loss     brier        f1  precision    recall  \
6           0.219867  0.248767  0.067156  0.251588   0.201220  0.335593
7           0.219867  0.246852  0.066746  0.261682   0.188623  0.427119
8           0.076823  0.273613  0.071244  0.000000   0.000000  0.000000

   accuracy
6  0.846615
7  0.814844
8  0.923177
```

```text
      C  validation_log_loss  selected
0   0.1             0.228800     False
1   1.0             0.228744      True
2  10.0             0.228816     False
```

```text
        lgd       ccf  training_defaults  \
0  0.486058  0.391843                452

                                              method
0  pooled default-exposure-weighted LGD and undra...
```

```text
No outcome or latent generator PD is a fitted predictor: ['debt_to_income', 'utilization', 'annual_income', 'delinquencies', 'credit_age_years']
```

> Interpretation / interview mein bolne layak: AUC/KS discrimination separate from logloss/Brier calibration. Candidate scores and pooled loss terms expose assumptions; none is actual borrower lending validation.

### Cell 7: Discrimination and class imbalance

Cell ka kaam / result ka meaning: ROC threshold curve independent of one chosen cutoff; PR depends strongly on default prevalence. Dashed prevalence line is baseline, not performance guarantee.

## Discrimination and class imbalance
ROC-AUC measures ranking; Gini is 2*AUC-1; KS is the largest absolute separation
between default/nondefault cumulative score distributions, grouping tied scores.
PR average precision is useful with an imbalanced default class. Always predicting
nondefault can have high accuracy while missing every default. No resampling or
balanced class weights were used to distort the probability scale.


```python
001 | fig,axes=plt.subplots(1,2,figsize=(12,4.5))
002 | fpr,tpr,_=roc_curve(test.default_12m,test['pd']);precision,recall,_=precision_recall_curve(test.default_12m,test['pd'])
003 | axes[0].plot(fpr,tpr,color='#277f8e',label='Frozen scorecard');axes[0].plot([0,1],[0,1],'--',color='gray')
004 | axes[0].set(xlabel='False positive rate',ylabel='True positive rate',title='Synthetic held-out ROC')
005 | axes[1].plot(recall,precision,color='#245b80');axes[1].axhline(test.default_12m.mean(),ls='--',color='#c17c2d',label='Test prevalence')
006 | axes[1].set(xlabel='Recall',ylabel='Precision',title='Synthetic precision-recall curve');axes[1].legend()
007 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** (fpr, tpr, _) mein result store karta hai: roc_curve: observed labels aur scores se threshold-wise false/true positive rates calculate karta hai; (precision, recall, _) mein result store karta hai: precision_recall_curve: labels/scores se threshold-wise precision and recall calculate karta hai

**L003:** axes[0].plot: x/y values plot karta hai; labels/units supplied arguments mein hain; axes[0].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L004:** axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** axes[1].plot: x/y values plot karta hai; labels/units supplied arguments mein hain; axes[1].axhline: horizontal benchmark/threshold line draw karta hai

**L006:** axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; axes[1].legend: series labels show karta hai

**L007:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M10 / cell7 / original saved PNG](assets/09_M10_Credit_Risk_Walkthrough_cell07_output00.png)

> Interpretation / interview mein bolne layak: ROC threshold curve independent of one chosen cutoff; PR depends strongly on default prevalence. Dashed prevalence line is baseline, not performance guarantee.

### Cell 9: Calibration

Cell ka kaam / result ka meaning: Reliability bins compare mean PD to observed rate with Wilson uncertainty. Sparse bins wide intervals; calibrated curve not automatically better on test.

## Calibration
Validation sigmoid calibration maps raw log odds to `a + b*log_odds`, with
positive bounded slope. It preserves ranking but can change probability accuracy.
The test population contains a deliberate synthetic shift. Error bars are Wilson
intervals for observed bin default rates, not confidence intervals for model PD.


```python
001 | cal=pd.DataFrame(report['calibration']);fig,ax=plt.subplots(figsize=(8,5))
002 | for model,color in [('scorecard_raw','#c17c2d'),('scorecard_calibrated','#277f8e')]:
003 |     sub=cal.loc[(cal.stage=='test')&(cal.model==model)]
004 |     errors=np.array([sub.observed_rate-sub.wilson_lower,sub.wilson_upper-sub.observed_rate])
005 |     ax.errorbar(sub.mean_pd,sub.observed_rate,yerr=errors,fmt='o-',capsize=3,label=model,color=color)
006 | ax.plot([0,.65],[0,.65],'--',color='gray');ax.set(xlabel='Mean predicted PD',ylabel='Observed default rate',title='Frozen test calibration - synthetic cohorts')
007 | ax.legend();plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** cal mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har [('scorecard_raw', '#c17c2d'), ('scorecard_calibrated', '#277f8e')] item ko (model, color) assign karke indented body repeat karta hai

**L003:** sub mein result store karta hai: cal.loc se index/key/mask [(cal.stage == 'test') & (cal.model == model)] select karta hai; parent object ko yahan change nahi karta

**L004:** errors mein result store karta hai: np.array: values ko numerical array banata hai

**L005:** ax.errorbar: point estimate ke around supplied error widths plot karta hai; interval definition guide mein dekho

**L006:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain; ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M10 / cell9 / original saved PNG](assets/09_M10_Credit_Risk_Walkthrough_cell09_output00.png)

> Interpretation / interview mein bolne layak: Reliability bins compare mean PD to observed rate with Wilson uncertainty. Sparse bins wide intervals; calibrated curve not automatically better on test.

### Cell 10

Cell ka kaam / result ka meaning: Higher score lower fitted PD. Confusion matrix reflects frozen selected threshold; high accuracy with rare defaults alone weak evidence.

```python
001 | fig,axes=plt.subplots(1,2,figsize=(12,4))
002 | for label,color in [(0,'#277f8e'),(1,'#c17c2d')]:
003 |     axes[0].hist(test.loc[test.default_12m==label,'score'],bins=25,density=True,alpha=.55,label=f'Default={label}',color=color)
004 | axes[0].set(xlabel='Project score (higher = lower PD)',ylabel='Density',title='Held-out score distributions');axes[0].legend()
005 | m=metrics.loc[(metrics.stage=='test')&(metrics.model=='scorecard_calibrated')].iloc[0]
006 | matrix=np.array([[m.true_negative,m.false_positive],[m.false_negative,m.true_positive]],dtype=int)
007 | axes[1].imshow(matrix,cmap='Blues')
008 | for (i,j),value in np.ndenumerate(matrix):axes[1].text(j,i,str(value),ha='center',va='center',color='white' if value>matrix.max()/2 else 'black')
009 | axes[1].set(xticks=[0,1],yticks=[0,1],xlabel='Predicted default',ylabel='Observed default',title='Validation-selected threshold on frozen test')
010 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har [(0, '#277f8e'), (1, '#c17c2d')] item ko (label, color) assign karke indented body repeat karta hai

**L003:** axes[0].hist: sample distribution histogram banata hai

**L004:** axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; axes[0].legend: series labels show karta hai

**L005:** m mein result store karta hai: metrics.loc[(metrics.stage == 'test') & (metrics.model == 'scorecard_calibrated')].iloc se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**L006:** matrix mein result store karta hai: np.array: values ko numerical array banata hai

**L007:** axes[1].imshow: matrix ko colour-coded image/heatmap banata hai

**L008:** Har np.ndenumerate(matrix) item ko ((i, j), value) assign karke indented body repeat karta hai; axes[1].text: plot ke chosen coordinates par annotation deta hai

**L009:** axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L010:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M10 / cell10 / original saved PNG](assets/09_M10_Credit_Risk_Walkthrough_cell10_output00.png)

> Interpretation / interview mein bolne layak: Higher score lower fitted PD. Confusion matrix reflects frozen selected threshold; high accuracy with rare defaults alone weak evidence.

### Cell 12: Explain one score and its expected loss

Cell ka kaam / result ka meaning: One borrower ties model to finance: EAD,LGD and PD multiply to EL; additive points reconstruct score. Realised default/loss shown for evaluation only, never predictor.

## Explain one score and its expected loss
Score = 600 + (20/ln(2))*ln(good:bad odds / 50). A 20-point increase doubles
good:bad odds. Binned WoE features contribute exact additive points after sigmoid
calibration. Contributions explain this model's score, not causal effects or a
credit approval decision. PD x LGD x EAD is nominal one-year expected loss.


```python
001 | chosen=test.iloc[SELECTED_TEST_ROW]
002 | display(chosen[['borrower_id','source_kind','origin_date','pd','score','risk_band','drawn_balance','undrawn_commitment','ccf','ead','lgd','expected_loss','default_12m','realized_loss']].to_frame('value'))
003 | points=chosen[['points_'+f for f in FEATURES]].astype(float)
004 | ax=points.rename(index=lambda s:s.replace('points_','')).plot.barh(color=['#277f8e' if v>=0 else '#c17c2d' for v in points])
005 | ax.axvline(0,color='gray');ax.set(xlabel='Additive score contribution',title=f'Synthetic borrower {chosen.borrower_id}: intercept {chosen.score_intercept:.2f}')
006 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** chosen mein result store karta hai: test.iloc se index/key/mask [SELECTED_TEST_ROW] select karta hai; parent object ko yahan change nahi karta

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** points mein result store karta hai: chosen[['points_' + f for f in FEATURES]].astype: requested dtype mein convert karta hai

**L004:** ax mein result store karta hai: points.rename(index=lambda s: s.replace('points_', '')).plot.barh: horizontal bar chart banata hai

**L005:** ax.axvline: vertical benchmark/threshold line draw karta hai; ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L006:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                              value
borrower_id         SYN-202301-0042
source_kind               synthetic
origin_date              2023-01-31
pd                         0.046257
score                    574.440176
risk_band                  moderate
drawn_balance           3404.951785
undrawn_commitment      3944.287326
ccf                        0.391843
ead                     4950.491951
lgd                        0.486058
expected_loss            111.304204
default_12m                       0
realized_loss                   0.0
```

![M10 / cell12 / original saved PNG](assets/09_M10_Credit_Risk_Walkthrough_cell12_output01.png)

> Interpretation / interview mein bolne layak: One borrower ties model to finance: EAD,LGD and PD multiply to EL; additive points reconstruct score. Realised default/loss shown for evaluation only, never predictor.

### Cell 13

Cell ka kaam / result ka meaning: PD bands are research categories. Aggregate EL vs realised loss differences can reveal underestimation and sampling variation; ranking good alone insufficient.

```python
001 | groups=test.groupby('risk_band').agg(borrowers=('borrower_id','size'),mean_pd=('pd','mean'),expected_loss=('expected_loss','sum'),realized_loss=('realized_loss','sum')).reindex(['low','moderate','high','very_high']).dropna()
002 | display(groups)
003 | fig,axes=plt.subplots(1,2,figsize=(12,4))
004 | groups.borrowers.plot.bar(ax=axes[0],color='#245b80');axes[0].set(title='Synthetic risk classes',ylabel='Borrowers',xlabel='PD band')
005 | (groups[['expected_loss','realized_loss']]/1e6).plot.bar(ax=axes[1],color=['#277f8e','#c17c2d'])
006 | axes[1].set(title='One-year loss by PD band',ylabel='USD millions',xlabel='PD band')
007 | for ax in axes:ax.tick_params(axis='x',rotation=20)
008 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** groups mein result store karta hai: test.groupby('risk_band').agg(borrowers=('borrower_id', 'size'), mean_pd=('pd', 'mean'), expected_loss=('expected_loss', 'sum'), realized_loss=('realized_loss', 'sum')).reindex(['low', 'moderate', 'high', 'very_high']).dropna: specified missing rows/columns remove karta hai; original raw data tabhi changes jab explicit mutation ho

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** groups.borrowers.plot.bar: categorical/numeric heights ka vertical bar chart banata hai; axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** (groups[['expected_loss', 'realized_loss']] / 1000000.0).plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L006:** axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** Har axes item ko ax assign karke indented body repeat karta hai; ax.tick_params: tick label rotation/appearance set karta hai

**L008:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
           borrowers   mean_pd  expected_loss  realized_loss
risk_band
low              940  0.019632   1.794088e+05   2.051917e+05
moderate        2110  0.058416   1.283430e+06   1.441117e+06
high             689  0.135315   9.961217e+05   1.050870e+06
very_high        101  0.249302   2.400104e+05   3.168457e+05
```

![M10 / cell13 / original saved PNG](assets/09_M10_Credit_Risk_Walkthrough_cell13_output01.png)

> Interpretation / interview mein bolne layak: PD bands are research categories. Aggregate EL vs realised loss differences can reveal underestimation and sampling variation; ranking good alone insufficient.

### Cell 15: Outcome-matured backtests

Cell ka kaam / result ka meaning: 24 monthly cohorts reveal temporal miscalibration hidden in averages. Wilson bands refer realised default rates, not full model-parameter uncertainty.

## Outcome-matured backtests
The model stays frozen across 24 monthly test cohorts. Each dot is evaluated only
after the full twelve-month outcome window. Confidence intervals describe observed
default frequencies under independent synthetic borrowers; they do not include
model estimation or shared macroeconomic uncertainty.


```python
001 | fig,ax=plt.subplots(figsize=(12,4.5))
002 | ax.plot(monthly.date,monthly.mean_pd*100,'o-',label='Mean frozen PD',color='#277f8e')
003 | ax.plot(monthly.date,monthly.default_rate*100,'o-',label='Observed synthetic default rate',color='#c17c2d')
004 | ax.fill_between(monthly.date,monthly.observed_default_rate_lower*100,monthly.observed_default_rate_upper*100,alpha=.15,color='#c17c2d',label='Observed-rate 95% Wilson interval')
005 | ax.set(ylabel='Default rate (%)',title='Twenty-four monthly held-out cohorts');ax.legend();plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L003:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L004:** ax.fill_between: two curves/bounds ke beech shaded region banata hai

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M10 / cell15 / original saved PNG](assets/09_M10_Credit_Risk_Walkthrough_cell15_output00.png)

> Interpretation / interview mein bolne layak: 24 monthly cohorts reveal temporal miscalibration hidden in averages. Wilson bands refer realised default rates, not full model-parameter uncertainty.

### Cell 16

Cell ka kaam / result ka meaning: Loss chart separates expected currency from realised synthetic currency. Pooled LGD/CCF assumptions limit individual-loss interpretation.

```python
001 | fig,ax=plt.subplots(figsize=(12,4))
002 | ax.plot(monthly.date,monthly.expected_loss_usd/1000,'o-',label='Expected',color='#277f8e')
003 | ax.plot(monthly.date,monthly.realized_loss_usd/1000,'o-',label='Realized synthetic',color='#c17c2d')
004 | ax.set(ylabel='USD thousands',title='Frozen one-year expected loss versus realized synthetic loss');ax.legend()
005 | plt.tight_layout();plt.show()
006 | display(pd.DataFrame(report['loss_diagnostics']))
```

#### Line-by-line explanation

**L001:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L003:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L004:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; ax.legend: series labels show karta hai

**L005:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L006:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M10 / cell16 / original saved PNG](assets/09_M10_Credit_Risk_Walkthrough_cell16_output00.png)

```text
        stage  defaults   lgd_mae  ead_mae_usd  \
0       train       452  0.136292  1869.750100
1  validation       129  0.156599  1909.700097
2        test       295  0.135698  1837.139682

   observed_exposure_weighted_lgd  observed_undrawn_weighted_ccf
0                        0.486058                       0.391843
1                        0.463903                       0.354136
2                        0.489861                       0.414759
```

> Interpretation / interview mein bolne layak: Loss chart separates expected currency from realised synthetic currency. Pooled LGD/CCF assumptions limit individual-loss interpretation.

### Cell 18: Rating migration

Cell ka kaam / result ka meaning: Transition rows must sum 1; absorbing default row is imposed assumption. One-year empirical migration test not proof of long-horizon stationarity.

## Rating migration
Synthetic origin ratings are generated from latent credit quality. They are not
agency ratings and are excluded from the PD scorecard. The transition matrix is
estimated on training pairs only, with 0.5 pseudocount per destination. The D row
is assumed absorbing; no already-defaulted origin cohort supplies empirical data.


```python
001 | matrix=np.asarray(report['migration']['matrix'])
002 | fig,ax=plt.subplots(figsize=(8,6));im=ax.imshow(matrix,cmap='Blues',vmin=0,vmax=1)
003 | for (i,j),value in np.ndenumerate(matrix):ax.text(j,i,f'{value:.1%}',ha='center',va='center',color='white' if value>.5 else 'black',fontsize=9)
004 | ax.set(xticks=range(6),xticklabels=RATINGS,yticks=range(6),yticklabels=RATINGS,xlabel='Rating after one year',ylabel='Origin rating',title='Synthetic training migration; D row is an assumption')
005 | fig.colorbar(im,ax=ax,label='Transition probability');plt.tight_layout();plt.show()
006 | display(pd.DataFrame([report['migration_backtest']]))
```

#### Line-by-line explanation

**L001:** matrix mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta; im mein result store karta hai: ax.imshow: matrix ko colour-coded image/heatmap banata hai

**L003:** Har np.ndenumerate(matrix) item ko ((i, j), value) assign karke indented body repeat karta hai; ax.text: plot ke chosen coordinates par annotation deta hai

**L004:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** fig.colorbar: colour scale ki value legend add karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L006:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M10 / cell18 / original saved PNG](assets/09_M10_Credit_Risk_Walkthrough_cell18_output00.png)

```text
   observations  multiclass_log_loss  multiclass_brier  \
0          3840             1.112266          0.565571

   mean_rating_implied_pd  observed_default_rate
0                 0.07756               0.076823
```

> Interpretation / interview mein bolne layak: Transition rows must sum 1; absorbing default row is imposed assumption. One-year empirical migration test not proof of long-horizon stationarity.

### Cell 19

Cell ka kaam / result ka meaning: Matrix powers 1/3/5 years are stationary Markov scenarios. Do not call them validated lifetime ECL or actual multi-year performance.

```python
001 | projection=pd.DataFrame(report['migration_projections'])
002 | fig,ax=plt.subplots(figsize=(10,4.5))
003 | for rating in RATINGS[:-1]:
004 |     rows=projection.loc[(projection.rating_start==rating)&(projection.rating_end=='D')]
005 |     ax.plot(rows.years,rows.probability*100,'o-',label=rating)
006 | ax.set(xticks=[1,3,5],xlabel='Years',ylabel='Cumulative default probability (%)',title='Stationary Markov scenarios - not validated multi-year forecasts')
007 | ax.legend(title='Origin rating');plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** projection mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har RATINGS[:-1] item ko rating assign karke indented body repeat karta hai

**L004:** rows mein result store karta hai: projection.loc se index/key/mask [(projection.rating_start == rating) & (projection.rating_end == 'D')] select karta hai; parent object ko yahan change nahi karta

**L005:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M10 / cell19 / original saved PNG](assets/09_M10_Credit_Risk_Walkthrough_cell19_output00.png)

> Interpretation / interview mein bolne layak: Matrix powers 1/3/5 years are stationary Markov scenarios. Do not call them validated lifetime ECL or actual multi-year performance.

### Cell 20

Cell ka kaam / result ka meaning: PD/LGD/CCF stresses hold other dimensions fixed; nonlinear dependence and macro scenarios not automatically covered.

```python
001 | sensitivity=pd.DataFrame(report['sensitivities']);display(sensitivity)
002 | ax=(sensitivity.set_index('scenario').expected_loss_usd/1e6).plot.bar(color='#277f8e')
003 | ax.set(ylabel='Expected loss (USD millions)',xlabel='',title='Synthetic test portfolio: PD/LGD/CCF sensitivity')
004 | plt.xticks(rotation=25,ha='right');plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** sensitivity mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; display: already computed object ko notebook output mein render karta hai

**L002:** ax mein result store karta hai: (sensitivity.set_index('scenario').expected_loss_usd / 1000000.0).plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L003:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L004:** plt.xticks ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
        scenario  expected_loss_usd       ead_usd  pd_odds_multiplier  \
0           base       2.698971e+06  8.074723e+07                 1.0
1   pd_odds_x1.5       3.846796e+06  8.074723e+07                 1.5
2     pd_odds_x2       4.893098e+06  8.074723e+07                 2.0
3  lgd_plus_10pp       3.254248e+06  8.074723e+07                 1.0
4  ccf_plus_10pp       2.856348e+06  8.699133e+07                 1.0
5       combined       6.250824e+06  8.699133e+07                 2.0

   lgd_shift  ccf_shift
0        0.0        0.0
1        0.0        0.0
2        0.0        0.0
3        0.1        0.0
4        0.0        0.1
5        0.1        0.1
```

![M10 / cell20 / original saved PNG](assets/09_M10_Credit_Risk_Walkthrough_cell20_output01.png)

> Interpretation / interview mein bolne layak: PD/LGD/CCF stresses hold other dimensions fixed; nonlinear dependence and macro scenarios not automatically covered.

### Cell 21

Cell ka kaam / result ka meaning: Hash and numerical check assertions protect evidence; retained findings and no-live flag remain even if all financial identities pass.

```python
001 | assert before=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
002 | assert all(c['passed'] for c in report['checks']) and not report['live_lending_approved']
003 | display(pd.DataFrame(report['checks']))
004 | display(pd.DataFrame(report['findings']))
005 | print('Inputs unchanged. All numerical checks passed. No live lending approval.')
006 | print('Methodology: docs/m10_credit_risk.md')
007 | print('Saved model and evidence: artifacts/m10_credit/study/')
```

#### Line-by-line explanation

**L001:** Condition before == {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs} true hona required hai; false par AssertionError se cell/check stop hota hai

**L002:** Condition all((c['passed'] for c in report['checks'])) and (not report['live_lending_approved']) true hona required hai; false par AssertionError se cell/check stop hota hai

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** display: already computed object ko notebook output mein render karta hai

**L005:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L006:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L007:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                                          check  passed  max_error     status
0                manual logistic versus sklearn    True        0.0        NaN
1                  JSON model scoring roundtrip    True        NaN        NaN
2                        rank-sum AUC reference    True        NaN  evaluated
3        positive calibration preserves ranking    True        NaN  evaluated
4                           score to PD inverse    True        NaN        NaN
5              EL equals PD times LGD times EAD    True        NaN        NaN
6                 stressed EL is not below base    True        NaN        NaN
7  absorbing default and stochastic transitions    True        NaN        NaN
```

```text
          id     severity                                            finding
0  CREDIT-01  restriction  Synthetic cohorts only; no external borrower v...
1  CREDIT-02  restriction  LGD and CCF are pooled training estimates. Ind...
2  CREDIT-03  restriction  Validation selects regularization, calibration...
3  CREDIT-04  restriction  Migration powers assume time-homogeneous Marko...
4  CREDIT-10  observation  Held-out mean PD 6.774028% versus default rate...
```

```text
Inputs unchanged. All numerical checks passed. No live lending approval.
Methodology: docs/m10_credit_risk.md
Saved model and evidence: artifacts/m10_credit/study/
```

> Interpretation / interview mein bolne layak: Hash and numerical check assertions protect evidence; retained findings and no-live flag remain even if all financial identities pass.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### loss_components

> Algorithm ko samjho: Use drawn+CCF*undrawn as EAD; LGD and CCF fitted only from designated training outcomes. EL later PD*LGD*EAD. Clipped/bounded economic fractions and observed exposure consistency checked.

Source: [src/fi_platform/credit/metrics.py#L71](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/credit/metrics.py#L71). Exact source lines 71-78.

```python
0071 | def loss_components(pd,lgd,drawn,undrawn,ccf):
0072 |     pd,lgd,drawn,undrawn,ccf=np.broadcast_arrays(*[np.asarray(x,dtype=float) for x in (pd,lgd,drawn,undrawn,ccf)])
0073 |     if not all(np.isfinite(x).all() for x in (pd,lgd,drawn,undrawn,ccf)):
0074 |         raise ValueError('Finite credit components required')
0075 |     if any(((x<0)|(x>1)).any() for x in (pd,lgd,ccf)) or (drawn<0).any() or (undrawn<0).any():
0076 |         raise ValueError('Probabilities/LGD/CCF must be in [0,1]; exposures nonnegative')
0077 |     ead=drawn+ccf*undrawn
0078 |     return ead,pd*lgd*ead
```

**Source L71:** Function loss_components(pd, lgd, drawn, undrawn, ccf) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L72:** (pd, lgd, drawn, undrawn, ccf) mein result store karta hai: np.broadcast_arrays numerical operation evaluate karta hai; inputs *[np.asarray(x, dtype=float) for x in (pd, lgd, drawn, undrawn, ccf)] hain

**Source L73:** Condition not all((np.isfinite(x).all() for x in (pd, lgd, drawn, undrawn, ccf))) true ho toh indented branch execute; otherwise else/next statement

**Source L74:** ValueError('Finite credit components required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L75:** Condition any((((x < 0) | (x > 1)).any() for x in (pd, lgd, ccf))) or (drawn < 0).any() or (undrawn < 0).any() true ho toh indented branch execute; otherwise else/next statement

**Source L76:** ValueError('Probabilities/LGD/CCF must be in [0,1]; exposures nonnegative') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L77:** ead mein result store karta hai: drawn aur ccf * undrawn par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L78:** Caller ko return deta hai: Ordered values/grouping (ead, pd * lgd * ead) construct karta hai

### reliability

> Algorithm ko samjho: Partition predicted PD into declared bins; count observations/defaults, mean PD and empirical rate; Wilson interval addresses binomial rate uncertainty. Does not encompass all model/selection uncertainty.

Source: [src/fi_platform/credit/metrics.py#L39](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/credit/metrics.py#L39). Exact source lines 39-49.

```python
0039 | def reliability(y,p,bins:int=10):
0040 |     y,p=checked(y,p)
0041 |     if type(bins) is not int or bins<2:raise ValueError('At least two calibration bins required')
0042 |     indices=np.minimum((p*bins).astype(int),bins-1);rows=[]
0043 |     for b in range(bins):
0044 |         keep=indices==b;n=int(keep.sum())
0045 |         if n:
0046 |             defaults=int(y[keep].sum());lo,hi=wilson(defaults,n)
0047 |             rows.append({'bin':b,'lower':b/bins,'upper':(b+1)/bins,'observations':n,'defaults':defaults,
0048 |                          'mean_pd':float(p[keep].mean()),'observed_rate':defaults/n,'wilson_lower':lo,'wilson_upper':hi})
0049 |     return rows
```

**Source L39:** Function reliability(y, p, bins: int=10) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L40:** (y, p) mein result store karta hai: checked ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L41:** Condition type(bins) is not int or bins < 2 true ho toh indented branch execute; otherwise else/next statement; ValueError('At least two calibration bins required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L42:** indices mein result store karta hai: np.minimum numerical operation evaluate karta hai; inputs (p * bins).astype(int), bins - 1 hain; rows mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L43:** Har range(bins) item ko b assign karke indented body repeat karta hai

**Source L44:** keep mein result store karta hai: Comparison indices == b ka boolean/mask result calculate karta hai; n mein result store karta hai: int: integer conversion karta hai

**Source L45:** Condition n true ho toh indented branch execute; otherwise else/next statement

**Source L46:** defaults mein result store karta hai: int: integer conversion karta hai; (lo, hi) mein result store karta hai: wilson ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L47:** rows.append: one item list mein add karta hai

**Source L48:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L49:** Caller ko return deta hai: existing variable rows ki value reuse karta hai; new model fitting imply nahi hoti

### score

> Algorithm ko samjho: Transform features through frozen bins/coefficients; logistic raw PD and sigmoid calibration; score/points map log odds with declared scaling. Higher score lower PD; outcome labels unnecessary at prediction.

Source: [src/fi_platform/credit/scorecard.py#L78](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/credit/scorecard.py#L78). Exact source lines 78-94.

```python
0078 | def score(frame: pd.DataFrame, card: dict) -> pd.DataFrame:
0079 |     x = transform(frame,card['bins'])
0080 |     coef = np.asarray(card['coefficients'])
0081 |     raw = card['intercept']+x@coef
0082 |     a,b = card['calibration']['intercept'],card['calibration']['slope']
0083 |     eta = a+b*raw
0084 |     settings = card['policy']; factor = settings['points_to_double_odds']/np.log(2.)
0085 |     offset = settings['base_score']-factor*np.log(settings['base_good_bad_odds'])-factor*(a+b*card['intercept'])
0086 |     points = -factor*b*x*coef
0087 |     result = pd.DataFrame({'raw_pd':expit(raw),'pd':expit(eta),'score':offset+points.sum(axis=1),
0088 |                            'score_intercept':offset},index=frame.index)
0089 |     for i,name in enumerate(FEATURES):
0090 |         result['points_'+name] = points[:,i]
0091 |     result['risk_band'] = pd.cut(result['pd'],[-np.inf,.03,.10,.20,np.inf],labels=['low','moderate','high','very_high'],right=False).astype(str)
0092 |     if 'classification_threshold' in card:
0093 |         result['predicted_default'] = (result['pd'] >= card['classification_threshold']).astype(int)
0094 |     return result
```

**Source L78:** Function score(frame: pd.DataFrame, card: dict) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L79:** x mein result store karta hai: transform ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L80:** coef mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L81:** raw mein result store karta hai: card['intercept'] aur x @ coef par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L82:** (a, b) mein result store karta hai: Ordered values/grouping (card['calibration']['intercept'], card['calibration']['slope']) construct karta hai

**Source L83:** eta mein result store karta hai: a aur b * raw par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L84:** settings mein result store karta hai: card se index/key/mask ['policy'] select karta hai; parent object ko yahan change nahi karta; factor mein result store karta hai: settings['points_to_double_odds'] aur np.log(2.0) par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L85:** offset mein result store karta hai: settings['base_score'] - factor * np.log(settings['base_good_bad_odds']) aur factor * (a + b * card['intercept']) par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L86:** points mein result store karta hai: -factor * b * x aur coef par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L87:** result mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**Source L88:** Argument index: frame ka attribute index read karta hai

**Source L89:** Har enumerate(FEATURES) item ko (i, name) assign karke indented body repeat karta hai

**Source L90:** result['points_' + name] mein result store karta hai: points se index/key/mask [(:, i)] select karta hai; parent object ko yahan change nahi karta

**Source L91:** result['risk_band'] mein result store karta hai: pd.cut(result['pd'], [-np.inf, 0.03, 0.1, 0.2, np.inf], labels=['low', 'moderate', 'high', 'very_high'], right=False).astype: requested dtype mein convert karta hai

**Source L92:** Condition 'classification_threshold' in card true ho toh indented branch execute; otherwise else/next statement

**Source L93:** result['predicted_default'] mein result store karta hai: (result['pd'] >= card['classification_threshold']).astype: requested dtype mein convert karta hai

**Source L94:** Caller ko return deta hai: existing variable result ki value reuse karta hai; new model fitting imply nahi hoti

### project

> Algorithm ko samjho: P^years multiplies rating distribution under time-homogeneous Markov assumption. Rows stochastic, default absorbing as specified. Multiyear projection is scenario, not empirically validated lifetime loss model.

Source: [src/fi_platform/credit/migration.py#L24](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/credit/migration.py#L24). Exact source lines 24-29.

```python
0024 | def project(matrix,years:int):
0025 |     x=np.asarray(matrix,dtype=float)
0026 |     if x.ndim!=2 or x.shape[0]!=x.shape[1] or not np.isfinite(x).all() or (x<0).any() or not np.allclose(x.sum(axis=1),1):
0027 |         raise ValueError('Row-stochastic transition matrix required')
0028 |     if type(years) is not int or years<1:raise ValueError('Positive integer horizon required')
0029 |     return np.linalg.matrix_power(x,years)
```

**Source L24:** Function project(matrix, years: int) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L25:** x mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L26:** Condition x.ndim != 2 or x.shape[0] != x.shape[1] or (not np.isfinite(x).all()) or (x < 0).any() or (not np.allclose(x.sum(axis=1), 1)) true ho toh indented branch execute; otherwise else/next statement

**Source L27:** ValueError('Row-stochastic transition matrix required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L28:** Condition type(years) is not int or years < 1 true ho toh indented branch execute; otherwise else/next statement; ValueError('Positive integer horizon required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L29:** Caller ko return deta hai: np.linalg.matrix_power numerical operation evaluate karta hai; inputs x, years hain

### fit_scorecard

> Algorithm ko samjho: Training-only binning and logistic candidates; original validation cohort selects regularisation and calibration protocol. Phase 5 fit_temporal supersedes shared-cohort selection/calibration with disjoint portions. Keep original notebook historical.

Source: [src/fi_platform/credit/scorecard.py#L97](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/credit/scorecard.py#L97). Exact source lines 97-124.

```python
0097 | def fit_scorecard(train: pd.DataFrame, validation: pd.DataFrame, policy: ScorePolicy) -> tuple[dict,list]:
0098 |     bins = fit_bins(train,train.default_12m,policy)
0099 |     xtrain, xvalid = transform(train,bins), transform(validation,bins)
0100 |     candidates=[]; models=[]
0101 |     for c in policy.candidates:
0102 |         model = LogisticRegression(C=c,solver='lbfgs',max_iter=2000,tol=1e-9)
0103 |         model.fit(xtrain,train.default_12m)
0104 |         if model.n_iter_[0] >= model.max_iter:
0105 |             raise ValueError('PD estimator did not converge')
0106 |         models.append(model)
0107 |         candidates.append({'C':float(c),'validation_log_loss':float(log_loss(validation.default_12m,model.predict_proba(xvalid)[:,1]))})
0108 |     selected = int(np.argmin([r['validation_log_loss'] for r in candidates])); model=models[selected]
0109 |     for i,row in enumerate(candidates): row['selected'] = i == selected
0110 |     card = {'version':'m10-scorecard-v1','features':list(FEATURES),'bins':bins,'policy':asdict(policy),
0111 |             'intercept':float(model.intercept_[0]),'coefficients':model.coef_[0].tolist(),'selected_C':candidates[selected]['C'],
0112 |             'calibration':calibrate(model.decision_function(xvalid),validation.default_12m),
0113 |             'training_end':str(train.origin_date.max()),'training_outcomes_through':str(train.outcome_date.max()),
0114 |             'calibration_end':str(validation.origin_date.max()),'calibration_outcomes_through':str(validation.outcome_date.max()),
0115 |             'class_weight':None,'live_lending_approved':False}
0116 |     predicted = score(validation,card)
0117 |     errors = np.abs(predicted.raw_pd.to_numpy()-model.predict_proba(xvalid)[:,1])
0118 |     card['manual_prediction_max_error'] = float(errors.max())
0119 |     # A fixed, declared research grid; optimize only on validation, never test.
0120 |     grid=np.arange(.01,.501,.01)
0121 |     f1=[f1_score(validation.default_12m,predicted['pd']>=t,zero_division=0) for t in grid]
0122 |     best=int(np.argmax(f1))
0123 |     card['classification_threshold']=float(grid[best]);card['validation_threshold_f1']=float(f1[best])
0124 |     return card,candidates
```

**Source L97:** Function fit_scorecard(train: pd.DataFrame, validation: pd.DataFrame, policy: ScorePolicy) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L98:** bins mein result store karta hai: fit_bins ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L99:** (xtrain, xvalid) mein result store karta hai: Ordered values/grouping (transform(train, bins), transform(validation, bins)) construct karta hai

**Source L100:** candidates mein result store karta hai: Ordered values/grouping [] construct karta hai; models mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L101:** Har policy.candidates item ko c assign karke indented body repeat karta hai

**Source L102:** model mein result store karta hai: LogisticRegression ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L103:** model.fit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L104:** Condition model.n_iter_[0] >= model.max_iter true ho toh indented branch execute; otherwise else/next statement

**Source L105:** ValueError('PD estimator did not converge') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L106:** models.append: one item list mein add karta hai

**Source L107:** candidates.append: one item list mein add karta hai

**Source L108:** selected mein result store karta hai: int: integer conversion karta hai; model mein result store karta hai: models se index/key/mask [selected] select karta hai; parent object ko yahan change nahi karta

**Source L109:** Har enumerate(candidates) item ko (i, row) assign karke indented body repeat karta hai; row['selected'] mein result store karta hai: Comparison i == selected ka boolean/mask result calculate karta hai

**Source L110:** card mein result store karta hai: Named fields ka dictionary banata hai: 'version', 'features', 'bins', 'policy', 'intercept', 'coefficients', 'selected_C', 'calibration', 'training_end', 'training_outcomes_through', 'calibration_end', 'calibration_outcomes_through', 'class_weight', 'live_lending_approved'

**Source L111:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L112:** calibrate ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; previous multiline statement ka continued part

**Source L113:** str: text representation banata hai; previous multiline statement ka continued part

**Source L114:** str: text representation banata hai; previous multiline statement ka continued part

**Source L115:** literal value 'live_lending_approved' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L116:** predicted mein result store karta hai: score ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L117:** errors mein result store karta hai: np.abs numerical operation evaluate karta hai; inputs predicted.raw_pd.to_numpy() - model.predict_proba(xvalid)[:, 1] hain

**Source L118:** card['manual_prediction_max_error'] mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L119:** Comment: A fixed, declared research grid; optimize only on validation, never test.. Yeh explanation hai, executable statement nahi

**Source L120:** grid mein result store karta hai: np.arange: specified numerical/index sequence banata hai

**Source L121:** f1 mein result store karta hai: Comprehension: t ko grid se iterate; har retained item se f1_score(validation.default_12m, predicted['pd'] >= t, zero_division=0) banata hai

**Source L122:** best mein result store karta hai: int: integer conversion karta hai

**Source L123:** card['classification_threshold'] mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; card['validation_threshold_f1'] mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L124:** Caller ko return deta hai: Ordered values/grouping (card, candidates) construct karta hai

## 7. Interview questions aur suggested answers

### 1. AUC high means lending-ready?

No. Calibration, cohort representativeness, legal/governance, stability and real-world validation missing ho sakte hain.

### 2. LGD estimated kaise?

This research uses pooled training loss estimates, not borrower-specific econometric LGD model. Assumption explicit hai.

### 3. EL actual realised loss se equal kyun nahi?

Expected value vs one realised sample; estimation error, miscalibration and random defaults create differences.

### 4. Calibration ranking badalti hai?

Monotone sigmoid calibration typically ranks preserve karti hai while probabilities change; AUC unchanged but Brier/logloss can change.

### 5. Default row absorbing kyun?

This synthetic Markov model D->D=1 assumption rakhta hai; cures/restructuring model nahi.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: PD.02 LGD.45 EAD100000 ka EL?

Pehle khud solve karo. Checkpoint: 900 currency. It is expected loss, maximum loss or provision approval nahi.

### Exercise 2: Drawn50000 undrawn20000 CCF.5 ka EAD?

Pehle khud solve karo. Checkpoint: 60000. CCF sensitivity EL directly affect karegi holding PD/LGD fixed.

### Exercise 3: AUC same, Brier worse after calibration?

Pehle khud solve karo. Checkpoint: Ranking maintained; absolute probabilities changed and may fit held-out outcomes worse. Report both honestly.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 09_M10_Credit_Risk_Walkthrough.ipynb --minimum-plots 10 --output-dir .tmp/learning-rerun-m10
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/m10_credit_risk.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m10_credit_risk.md)

[artifacts/m10_credit/verification.json](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/m10_credit/verification.json)

[docs/upgrade_phase5_report.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_phase5_report.md)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
