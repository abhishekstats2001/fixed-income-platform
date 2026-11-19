# M8 | Model challenge, residuals, drift aur governance

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [07_M8_Model_Validation_Walkthrough.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/07_M8_Model_Validation_Walkthrough.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

> VINTAGE NOTE: preserved legacy raw-v1 notebook. Current new-research configuration is config/ml/study_stable.json (bp-8dp-v2); repaired evidence artifacts/remediation_v2; multi-fold final policy in Phase5. Do not mix these results.

## 1. Is milestone/phase mein kya banaya aur kyun

M8 ka kaam model develop karna hi nahi, usko challenge karna hai. Registry objective, estimator, role aur assumptions record karti hai. Independent calculation paths numerical outputs compare karte hain; residual, sensitivity aur drift reports statistical restrictions retain karte hain.

Yeh notebook historical M7 selection ka legacy validation walkthrough hai. Repaired current ML validation artifacts/remediation_v2/validation mein hai, aur upgrade Phase 5 scoring references additional models cover karte hain. Numerical reference independence ko external human approval samajhna galat hoga.

## 2. Input se output tak flow

Model cards -> separate arithmetic references -> error/tolerance checks -> outcomes/residuals/sensitivity -> monthly monitoring -> retained findings -> research disposition.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### Reference independence

QR, Newton logistic, tree JSON traversal, raw-history feature reconstruction development code ko technically challenge karte hain. Shared inputs/calendars remain limitations.

### Error/tolerance

Ratio<1 declared case tolerance pass hai. Tiny numerical error poor statistical performance ko fix nahi karta.

### PSI

Sum((current-reference)*log(current/reference)) binned distribution shift indicator; bins reference period mein fixed, smoothing explicit.

### Concept drift proxy

Conditional residual-moment shift could be covariate shift, misspecification or concept change. Alert alone proves none of these uniquely.

### Shadow refit

Review-date past window par diagnostic refit; production/surveillance forecast replacement nahi. Anchor set fixed to compare behavior.

### Disposition

Implemented, numerically tested, research-suitable, live-approved separate states. Software pass findings close nahi karta.

## 4. Actual recorded results: kya conclude kar sakte hain

Legacy checks, test outcomes, quarterly residual diagnostics and monthly drift findings saved notebook mein hain; thresholds retrospective research heuristics hain.

PSI default.25, conditional-shift threshold.5, trailing window63 and minimum40 observations. Insufficient January window ko evaluated-pass nahi label kiya.

Current ML repair and Phase 5 add scoring coverage, but shared fitted parameters mean optimizer training independently reimplemented for every estimator nahi hua. No external organizational signoff.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: M8 — Model development, validation and monitoring

Cell ka kaam / result ka meaning: Validation service uses project implementation; this notebook is preserved legacy M8 evidence. Repaired current reports are separate.

# M8 — Model development, validation and monitoring

Four registered M7 forecast models are reviewed with separate numerical
references, conceptual limitations, sensitivities, backtests, residuals and
historical monitoring. A successful software check is not approval for live use.

**Independence:** reference implementation paths are separate, but the same
project supplies development and technical challenge. No external reviewer,
organizational independence or human signoff is claimed. See
`docs/m8_model_validation.md` and the reusable report template.

```python
001 | from pathlib import Path
002 | import sys,json
003 | import numpy as np
004 | import pandas as pd
005 | import matplotlib.pyplot as plt
006 | from IPython.display import display
007 | PROJECT_ROOT=next(p for p in [Path.cwd(),*Path.cwd().parents] if (p/'src/fi_platform').exists())
008 | sys.path.insert(0,str(PROJECT_ROOT/'src'))
009 | from fi_platform.validation.service import validation_request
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

**L009:** fi_platform.validation.service se validation_request import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L010:** plt.rcParams.update: named entries supplied values se update karta hai

**L011:** pd.set_option: table display setting configure karta hai

**L012:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
Project: <PROJECT_ROOT>
```

> Interpretation / interview mein bolne layak: Validation service uses project implementation; this notebook is preserved legacy M8 evidence. Repaired current reports are separate.

### Cell 4: Editable monitoring policy

Cell ka kaam / result ka meaning: Thresholds.25PSI/.5conditional effect and 63/40 observations control retrospective review flags. Request change does not confer human approval.

## Editable monitoring policy

The policy is retrospective research policy, not historically approved limits.
Changing thresholds changes review signals, never grants deployment approval.
Default trailing window is 63 observations with a minimum of 40. Model identities
remain the frozen M7 selection plus an explicit OLS challenger.

```python
001 | PSI_THRESHOLD=.25
002 | CONDITIONAL_SHIFT_THRESHOLD=.5
003 | WINDOW_OBSERVATIONS=63
004 | MINIMUM_OBSERVATIONS=40
005 | request_path=PROJECT_ROOT/'config/validation/study.json'
006 | request=json.loads(request_path.read_text())
007 | request['thresholds'].update(psi=PSI_THRESHOLD,conditional_moment_shift=CONDITIONAL_SHIFT_THRESHOLD,
008 |                              window_observations=WINDOW_OBSERVATIONS,minimum_observations=MINIMUM_OBSERVATIONS)
009 | report,tables=validation_request(request,request_path.parent)
010 | assert report['status']=='completed'
011 | monitor=pd.DataFrame(tables['monitoring']);monitor['date']=pd.to_datetime(monitor.as_of)
012 | display(pd.DataFrame(report['registry'])[['model_id','category','estimator','role','objective']])
013 | print(json.dumps(report['decision'],indent=2))
```

#### Line-by-line explanation

**L001:** PSI_THRESHOLD mein result store karta hai: literal value 0.25 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** CONDITIONAL_SHIFT_THRESHOLD mein result store karta hai: literal value 0.5 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L003:** WINDOW_OBSERVATIONS mein result store karta hai: literal value 63 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L004:** MINIMUM_OBSERVATIONS mein result store karta hai: literal value 40 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L005:** request_path mein result store karta hai: PROJECT_ROOT aur 'config/validation/study.json' par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L006:** request mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L007:** request['thresholds'].update: named entries supplied values se update karta hai

**L008:** Argument window_observations: existing variable WINDOW_OBSERVATIONS ki value reuse karta hai; new model fitting imply nahi hoti; Argument minimum_observations: existing variable MINIMUM_OBSERVATIONS ki value reuse karta hai; new model fitting imply nahi hoti

**L009:** (report, tables) mein result store karta hai: validation_request: model cards, numerical challenge, residual/drift evidence aur disposition banata hai

**L010:** Condition report['status'] == 'completed' true hona required hai; false par AssertionError se cell/check stop hota hai

**L011:** monitor mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; monitor['date'] mein result store karta hai: pd.to_datetime: date values ko pandas datetime axis/filter ke liye convert karta hai

**L012:** display: already computed object ko notebook output mein render karta hai

**L013:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
             model_id   category    estimator        role  \
0        M7-MEAN-LGB7       mean  lightgbm_l7    selected
1         M7-MEAN-OLS       mean       linear  challenger
2  M7-DIRECTION-LOGIT  direction       linear    selected
3     M7-VARIANCE-OLS   variance       linear    selected

                                           objective
0  Forecast next observed 10Y Treasury par-yield ...
1  Forecast next observed 10Y Treasury par-yield ...
2  Estimate probability of next positive 10Y chan...
3  Forecast next squared 10Y change in bp^2 as no...
```

```text
{
  "technical_checks": "passed",
  "research_disposition": "research_only_with_restrictions",
  "material_findings": 6,
  "live_approved": false,
  "organizational_independence": "not_established",
  "reason": "Separate reference code provides technical challenge. The same project/developer supplies both roles; no external independent validator or human approval is claimed."
}
```

> Interpretation / interview mein bolne layak: Thresholds.25PSI/.5conditional effect and 63/40 observations control retrospective review flags. Request change does not confer human approval.

### Cell 6: Separate numerical challenge

Cell ka kaam / result ka meaning: Error/tolerance chart is numerical implementation check. Reference traversal shares fitted trees; parameter optimisation independence not claimed. Roundoff table explains discrete split sensitivity.

## Separate numerical challenge

QR least squares, a Newton logistic solver, direct raw-history feature
reconstruction and JSON tree traversal challenge the development implementation.
Same-input tree prediction is checked separately from tiny arithmetic changes
that can cross discrete split thresholds.

```python
001 | checks=pd.DataFrame(report['checks'])
002 | fig,ax=plt.subplots(figsize=(12,5))
003 | numeric=checks[checks.tolerance>0].copy();labels=numeric.model_id+' / '+numeric['check']
004 | ratio=numeric.error/numeric.tolerance
005 | ax.barh(labels,np.maximum(ratio,1e-12),color='#286b9e');ax.axvline(1,color='#c45b29',ls='--',label='Acceptance limit')
006 | ax.set(xscale='log',xlabel='Error / tolerance (zero displayed at 1e-12)',title='Numerical comparison results');ax.legend()
007 | fig.tight_layout();plt.show()
008 | display(checks)
009 | display(pd.DataFrame(report['roundoff_sensitivity']))
```

#### Line-by-line explanation

**L001:** checks mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** numeric mein result store karta hai: checks[checks.tolerance > 0].copy: separate data copy banata hai so subsequent display edits parent ko alter na karein; labels mein result store karta hai: numeric.model_id + ' / ' aur numeric['check'] par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L004:** ratio mein result store karta hai: numeric.error aur numeric.tolerance par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L005:** ax.barh: horizontal bar chart banata hai; ax.axvline: vertical benchmark/threshold line draw karta hai

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; ax.legend: series labels show karta hai

**L007:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L008:** display: already computed object ko notebook output mein render karta hai

**L009:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M8 / cell6 / original saved PNG](assets/07_M8_Model_Validation_Walkthrough_cell06_output00.png)

```text
              model_id                     check         error     tolerance  \
0            framework  separate_feature_builder  5.639933e-14  1.000000e-08
1            framework   separate_target_builder  0.000000e+00  1.000000e-08
2            framework       forecast_chronology  0.000000e+00  0.000000e+00
3         M7-MEAN-LGB7  development_reproduction  0.000000e+00  1.000000e-05
4         M7-MEAN-LGB7    independent_prediction  0.000000e+00  1.000000e-05
5         M7-MEAN-LGB7          independent_loss  0.000000e+00  1.000000e-08
6          M7-MEAN-OLS  development_reproduction  0.000000e+00  1.000000e-05
7          M7-MEAN-OLS    independent_prediction  4.718448e-15  1.000000e-05
8          M7-MEAN-OLS          independent_loss  0.000000e+00  1.000000e-08
9   M7-DIRECTION-LOGIT  development_reproduction  0.000000e+00  1.000000e-05
10  M7-DIRECTION-LOGIT    independent_prediction  2.965732e-10  1.000000e-05
11  M7-DIRECTION-LOGIT          independent_loss  0.000000e+00  1.000000e-08
12     M7-VARIANCE-OLS  development_reproduction  0.000000e+00  1.000000e-05
13     M7-VARIANCE-OLS    independent_prediction  1.776357e-13  1.000000e-05
14     M7-VARIANCE-OLS          independent_loss  0.000000e+00  1.000000e-08

   status
0    pass
1    pass
2    pass
3    pass
4    pass
5    pass
6    pass
7    pass
8    pass
9    pass
10   pass
11   pass
12   pass
13   pass
14   pass
```

```text
       model_id  max_feature_difference  max_prediction_difference_bp  \
0  M7-MEAN-LGB7            5.639933e-14                      0.879522

   affected_predictions                                     interpretation
0                    61  Equivalent feature arithmetic can fall on oppo...
```

> Interpretation / interview mein bolne layak: Error/tolerance chart is numerical implementation check. Reference traversal shares fitted trees; parameter optimisation independence not claimed. Roundoff table explains discrete split sensitivity.

### Cell 8: Out-of-sample performance and loss-difference uncertainty

Cell ka kaam / result ka meaning: Model/baseline test loss and HAC difference intervals evaluate statistical usefulness. Correct arithmetic can coexist with poor held-out prediction.

## Out-of-sample performance and loss-difference uncertainty

The selected LightGBM, logistic and variance candidates retain weak results.
The mean OLS challenger is shown separately; a test ranking does not replace
the frozen winner. Positive baseline-minus-model loss favors the model. HAC
intervals are exploratory and do not adjust for all research selection.

```python
001 | outcomes=pd.DataFrame(report['outcomes']);fig,axes=plt.subplots(1,4,figsize=(14,4))
002 | for ax,row in zip(axes,outcomes.to_dict('records')):
003 |  ax.bar(['Model','Baseline'],[row['test_score'],row['baseline_score']],color=['#286b9e','#777777'])
004 |  ax.set(title=row['model_id'].replace('M7-',''),ylabel=row['metric'])
005 | fig.suptitle('Final 2024–2025 performance; lower is better');fig.tight_layout();plt.show()
006 | display(pd.DataFrame([{'model_id':r['model_id'],**r['loss_difference_hac']} for r in report['outcomes']]))
007 | display(pd.DataFrame(report['overfitting']))
```

#### Line-by-line explanation

**L001:** outcomes mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har zip(axes, outcomes.to_dict('records')) item ko (ax, row) assign karke indented body repeat karta hai

**L003:** ax.bar: categorical/numeric heights ka vertical bar chart banata hai

**L004:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** fig.suptitle: whole figure title set karta hai; fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L006:** display: already computed object ko notebook output mein render karta hai

**L007:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M8 / cell8 / original saved PNG](assets/07_M8_Model_Validation_Walkthrough_cell08_output00.png)

```text
             model_id                 null      mean  hac_standard_error  \
0        M7-MEAN-LGB7  population mean = 0 -0.950364            0.482002
1         M7-MEAN-OLS  population mean = 0  0.144636            0.120070
2  M7-DIRECTION-LOGIT  population mean = 0 -0.003847            0.001889
3     M7-VARIANCE-OLS  population mean = 0 -0.031566            0.020938

   z_statistic   p_value  confidence_interval_95  hac_lags  \
0    -1.971702  0.048644   [-1.89507, -0.005658]         5
1     1.204596  0.228359    [-0.090697, 0.37997]         5
2    -2.036484  0.041702  [-0.007549, -0.000145]         5
3    -1.507573  0.131664   [-0.072605, 0.009472]         5

                                      interpretation
0  Asymptotic Newey-West inference; stationarity/...
1  Asymptotic Newey-West inference; stationarity/...
2  Asymptotic Newey-West inference; stationarity/...
3  Asymptotic Newey-West inference; stationarity/...
```

```text
             model_id  pretest_in_sample_metric  test_metric  \
0        M7-MEAN-LGB7                  5.070017     5.426542
1         M7-MEAN-OLS                  5.256363     5.324693
2  M7-DIRECTION-LOGIT                  0.686419     0.694204
3     M7-VARIANCE-OLS                  4.223906     4.358670

   test_relative_gap  original_train_metric  validation_metric  gap_alert  \
0           0.070320               4.849897           7.414951      False
1           0.012999               5.031459           7.449514      False
2           0.011342               0.686032           0.691501      False
3           0.031905               4.166879           5.031566      False

                                      interpretation
0  Generalization gap can reflect regime changes ...
1  Generalization gap can reflect regime changes ...
2  Generalization gap can reflect regime changes ...
3  Generalization gap can reflect regime changes ...
```

> Interpretation / interview mein bolne layak: Model/baseline test loss and HAC difference intervals evaluate statistical usefulness. Correct arithmetic can coexist with poor held-out prediction.

### Cell 10: Backtesting and stability across quarters

Cell ka kaam / result ka meaning: Eight quarters are diagnostic subdivisions of same frozen study, not eight independent selection opportunities. Re-selecting on these test quarters contaminates holdout.

## Backtesting and stability across quarters

The same pre-test fit is evaluated over eight quarters. These are diagnostic
subperiods, not new model-selection windows. Differences in market conditions
can produce generalization gaps even without classical overfitting.

```python
001 | quarter=pd.DataFrame(report['quarterly_backtest']);fig,axes=plt.subplots(2,2,figsize=(13,7))
002 | for ax,(name,part) in zip(axes.flat,quarter.groupby('model_id',sort=False)):
003 |  ax.plot(part.quarter,part.model_metric,'o-',label='Model');ax.plot(part.quarter,part.baseline_metric,'o--',label='Baseline')
004 |  ax.set(title=name,ylabel='Target-specific metric');ax.tick_params(axis='x',rotation=45);ax.legend()
005 | fig.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** quarter mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har zip(axes.flat, quarter.groupby('model_id', sort=False)) item ko (ax, (name, part)) assign karke indented body repeat karta hai

**L003:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain; ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L004:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; ax.tick_params: tick label rotation/appearance set karta hai; ax.legend: series labels show karta hai

**L005:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M8 / cell10 / original saved PNG](assets/07_M8_Model_Validation_Walkthrough_cell10_output00.png)

> Interpretation / interview mein bolne layak: Eight quarters are diagnostic subdivisions of same frozen study, not eight independent selection opportunities. Re-selecting on these test quarters contaminates holdout.

### Cell 12: Residual diagnostics

Cell ka kaam / result ka meaning: Residual ACF/Ljung-Box checks dependence left unexplained. Binary residuals not normal; low/high p-values interpreted under declared assumptions.

## Residual diagnostics

Residuals are yield errors, binary outcome minus probability, or relative
squared-change errors. Their ACF and Ljung-Box results inspect remaining
dependence. Binary residuals are not assumed normal.

```python
001 | fig,axes=plt.subplots(2,2,figsize=(12,6));diagnostic_rows=[]
002 | for ax,(name,result) in zip(axes.flat,report['residual_diagnostics'].items()):
003 |  values=result['acf'][1:];ax.bar(np.arange(1,len(values)+1),values,color='#39886b');ax.axhline(0,color='black',lw=.6)
004 |  ax.set(title=name,xlabel='Lag in observation intervals',ylabel='Error ACF')
005 |  diagnostic_rows.extend({'model_id':name,**row} for row in result['ljung_box'])
006 | fig.tight_layout();plt.show();display(pd.DataFrame(diagnostic_rows))
```

#### Line-by-line explanation

**L001:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta; diagnostic_rows mein result store karta hai: Ordered values/grouping [] construct karta hai

**L002:** Har zip(axes.flat, report['residual_diagnostics'].items()) item ko (ax, (name, result)) assign karke indented body repeat karta hai

**L003:** values mein result store karta hai: result['acf'] se index/key/mask [1:] select karta hai; parent object ko yahan change nahi karta; ax.bar: categorical/numeric heights ka vertical bar chart banata hai; ax.axhline: horizontal benchmark/threshold line draw karta hai

**L004:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** diagnostic_rows.extend: iterable ke items list mein add karta hai

**L006:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai; display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M8 / cell12 / original saved PNG](assets/07_M8_Model_Validation_Walkthrough_cell12_output00.png)

```text
             model_id  lag  statistic   p_value
0        M7-MEAN-LGB7   10  23.678858  0.008500
1        M7-MEAN-LGB7   20  29.380310  0.080537
2         M7-MEAN-OLS   10  20.719515  0.023137
3         M7-MEAN-OLS   20  27.016478  0.134801
4  M7-DIRECTION-LOGIT   10  19.652870  0.032712
5  M7-DIRECTION-LOGIT   20  27.459766  0.122817
6     M7-VARIANCE-OLS   10  21.793947  0.016189
7     M7-VARIANCE-OLS   20  35.662532  0.016847
```

> Interpretation / interview mein bolne layak: Residual ACF/Ljung-Box checks dependence left unexplained. Binary residuals not normal; low/high p-values interpreted under declared assumptions.

### Cell 14: Sensitivity and model explanation

Cell ka kaam / result ka meaning: Feature +/-0.1 pre-test SD perturbations reveal model sensitivity. Correlated inputs mean hypothetical moves may not be economically feasible.

## Sensitivity and model explanation

Each feature is moved by ±0.1 of its pre-test standard deviation. This reports
prediction sensitivity, not causal response: marginal changes can violate
correlated-feature relationships. Linear coefficients and tree gain are saved
alongside the sensitivity evidence.

```python
001 | sensitivity=pd.DataFrame(report['sensitivity']);fig,axes=plt.subplots(2,2,figsize=(13,7))
002 | for ax,(name,part) in zip(axes.flat,sensitivity.groupby('model_id',sort=False)):
003 |  table=part.pivot(index='feature',columns='training_sd_fraction',values='mean_absolute_prediction_change')
004 |  table.plot.barh(ax=ax);ax.set(title=name,xlabel='Mean absolute prediction change (model output units)')
005 | fig.tight_layout();plt.show()
006 | for name,explanation in report['explainability'].items():
007 |  print(name,explanation['type'],explanation['interpretation'])
```

#### Line-by-line explanation

**L001:** sensitivity mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har zip(axes.flat, sensitivity.groupby('model_id', sort=False)) item ko (ax, (name, part)) assign karke indented body repeat karta hai

**L003:** table mein result store karta hai: part.pivot: unique index/column pairs ko wide table banata hai; duplicates par error possible

**L004:** table.plot.barh: horizontal bar chart banata hai; ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L006:** Har report['explainability'].items() item ko (name, explanation) assign karke indented body repeat karta hai

**L007:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

![M8 / cell14 / original saved PNG](assets/07_M8_Model_Validation_Walkthrough_cell14_output00.png)

```text
M7-MEAN-LGB7 split gain Tree split importance is model-specific and biased by correlated predictors; not causal.
M7-MEAN-OLS coefficients per pre-test feature standard deviation Log-odds for direction; bp for mean; bp^2 before flooring for variance. Associations, not causal effects.
M7-DIRECTION-LOGIT coefficients per pre-test feature standard deviation Log-odds for direction; bp for mean; bp^2 before flooring for variance. Associations, not causal effects.
M7-VARIANCE-OLS coefficients per pre-test feature standard deviation Log-odds for direction; bp for mean; bp^2 before flooring for variance. Associations, not causal effects.
```

> Interpretation / interview mein bolne layak: Feature +/-0.1 pre-test SD perturbations reveal model sensitivity. Correlated inputs mean hypothetical moves may not be economically feasible.

### Cell 16: Data drift

Cell ka kaam / result ka meaning: PSI heatmap uses fixed reference bins and smoothed counts. Empty/insufficient windows are not evidence of no drift.

## Data drift

PSI bins are defined using 2023 reference features, including unbounded outer
bins and half-count smoothing. Thresholds are research heuristics. KS p-values
are exploratory because time-series observations are not independent.
The four surveillance models use the same feature windows.

```python
001 | drift=pd.DataFrame(tables['drift']);one=drift[drift.model_id==report['registry'][0]['model_id']]
002 | heat=one.pivot(index='feature',columns='as_of',values='psi')
003 | fig,ax=plt.subplots(figsize=(13,4));im=ax.imshow(heat.values,aspect='auto',cmap='YlOrRd')
004 | ax.set_yticks(range(len(heat)),heat.index);ax.set_xticks(range(len(heat.columns)),[d[:7] for d in heat.columns],rotation=60,ha='right')
005 | ax.set_title('Feature PSI by review month; January lacks the minimum outcome window')
006 | fig.colorbar(im,ax=ax,label='PSI');fig.tight_layout();plt.show()
007 | print('PSI review threshold:',request['thresholds']['psi'])
```

#### Line-by-line explanation

**L001:** drift mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; one mein result store karta hai: drift se index/key/mask [drift.model_id == report['registry'][0]['model_id']] select karta hai; parent object ko yahan change nahi karta

**L002:** heat mein result store karta hai: one.pivot: unique index/column pairs ko wide table banata hai; duplicates par error possible

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta; im mein result store karta hai: ax.imshow: matrix ko colour-coded image/heatmap banata hai

**L004:** ax.set_yticks: y tick locations and optional labels set karta hai; ax.set_xticks: x tick locations and optional labels set karta hai

**L005:** ax.set_title: plot title set karta hai

**L006:** fig.colorbar: colour scale ki value legend add karta hai; fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L007:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

![M8 / cell16 / original saved PNG](assets/07_M8_Model_Validation_Walkthrough_cell16_output00.png)

```text
PSI review threshold: 0.25
```

> Interpretation / interview mein bolne layak: PSI heatmap uses fixed reference bins and smoothed counts. Empty/insufficient windows are not evidence of no drift.

### Cell 18: Performance and possible concept-change signals

Cell ka kaam / result ka meaning: Fixed-vintage surveillance avoids residual comparison across different model fits. Conditional-moment shifts can reflect covariate change, misspecification or concept shift.

## Performance and possible concept-change signals

Surveillance parameters stay frozen at end-2022 for both the 2023 reference and
the 2024–2025 replay. This avoids comparing residuals from different model
vintages. Conditional residual-moment shifts are proxies, not proof that
P(Y|X) changed; covariate shifts and misspecification also affect them.

```python
001 | fig,axes=plt.subplots(2,2,figsize=(13,7))
002 | for ax,(name,part) in zip(axes.flat,monitor.groupby('model_id',sort=False)):
003 |  valid=part[part.status=='evaluated'];ax.plot(valid.date,valid.conditional_shift_max,label='Conditional moment effect')
004 |  ax.axhline(request['thresholds']['conditional_moment_shift'],color='#c45b29',ls='--',label='Review threshold')
005 |  ax.set(title=name,ylabel='Maximum standardized moment shift');ax.legend()
006 | fig.tight_layout();plt.show()
007 | display(monitor.groupby('model_id')[['data_drift_alert','performance_alert','concept_drift_proxy_alert']].sum())
```

#### Line-by-line explanation

**L001:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har zip(axes.flat, monitor.groupby('model_id', sort=False)) item ko (ax, (name, part)) assign karke indented body repeat karta hai

**L003:** valid mein result store karta hai: part se index/key/mask [part.status == 'evaluated'] select karta hai; parent object ko yahan change nahi karta; ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L004:** ax.axhline: horizontal benchmark/threshold line draw karta hai

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; ax.legend: series labels show karta hai

**L006:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L007:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M8 / cell18 / original saved PNG](assets/07_M8_Model_Validation_Walkthrough_cell18_output00.png)

```text
                    data_drift_alert performance_alert  \
model_id
M7-DIRECTION-LOGIT                23                 0
M7-MEAN-LGB7                      23                 0
M7-MEAN-OLS                       23                 0
M7-VARIANCE-OLS                   23                 0

                   concept_drift_proxy_alert
model_id
M7-DIRECTION-LOGIT                         2
M7-MEAN-LGB7                              15
M7-MEAN-OLS                                1
M7-VARIANCE-OLS                            6
```

> Interpretation / interview mein bolne layak: Fixed-vintage surveillance avoids residual comparison across different model fits. Conditional-moment shifts can reflect covariate change, misspecification or concept shift.

### Cell 20: Parameter stability and shadow refits

Cell ka kaam / result ka meaning: Shadow refits use past 252 available outcomes and fixed anchor. They diagnose changing coefficients/behavior without replacing official forecasts.

## Parameter stability and shadow refits

At each review date, a diagnostic model is fit to the preceding 252 available
outcomes. Linear coefficients are compared in fixed initial-training units.
For trees, prediction change on a fixed pre-test anchor is a behavioral proxy.
These shadow models never replace surveillance or final-test forecasts.

```python
001 | fig,axes=plt.subplots(2,2,figsize=(13,7))
002 | for ax,(name,part) in zip(axes.flat,monitor.groupby('model_id',sort=False)):
003 |  ax.plot(part.date,part.parameter_shift,'o-',ms=3,label='Shadow shift')
004 |  ax.plot(part.date,part.parameter_threshold,'--',color='#c45b29',label='Review threshold')
005 |  ax.set(title=name,ylabel='Coefficient / behavioral shift');ax.legend()
006 | fig.tight_layout();plt.show()
007 | assert (monitor.shadow_training_end==monitor.as_of).all()
008 | display(monitor[['model_id','as_of','status','shadow_training_end','parameter_alert']].tail(8))
```

#### Line-by-line explanation

**L001:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har zip(axes.flat, monitor.groupby('model_id', sort=False)) item ko (ax, (name, part)) assign karke indented body repeat karta hai

**L003:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L004:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; ax.legend: series labels show karta hai

**L006:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L007:** Condition (monitor.shadow_training_end == monitor.as_of).all() true hona required hai; false par AssertionError se cell/check stop hota hai

**L008:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M8 / cell20 / original saved PNG](assets/07_M8_Model_Validation_Walkthrough_cell20_output00.png)

```text
           model_id       as_of     status shadow_training_end  \
88  M7-VARIANCE-OLS  2025-05-30  evaluated          2025-05-30
89  M7-VARIANCE-OLS  2025-06-30  evaluated          2025-06-30
90  M7-VARIANCE-OLS  2025-07-31  evaluated          2025-07-31
91  M7-VARIANCE-OLS  2025-08-29  evaluated          2025-08-29
92  M7-VARIANCE-OLS  2025-09-30  evaluated          2025-09-30
93  M7-VARIANCE-OLS  2025-10-31  evaluated          2025-10-31
94  M7-VARIANCE-OLS  2025-11-28  evaluated          2025-11-28
95  M7-VARIANCE-OLS  2025-12-31  evaluated          2025-12-31

    parameter_alert
88             True
89             True
90             True
91             True
92             True
93             True
94             True
95             True
```

> Interpretation / interview mein bolne layak: Shadow refits use past 252 available outcomes and fixed anchor. They diagnose changing coefficients/behavior without replacing official forecasts.

### Cell 22: Findings and disposition

Cell ka kaam / result ka meaning: Findings retained by severity/category; successful check does not remove restriction. live deployment and organizational signoff remain unestablished.

## Findings and disposition

Implementation acceptance, research suitability and live approval are separate.
Material findings remain recorded restrictions. A passing test does not close a
finding or provide a human signoff. M9 will address the broader market-data
exception investigation workflow.

```python
001 | findings=pd.DataFrame(report['findings']);counts=findings.groupby('category').size().sort_values()
002 | fig,ax=plt.subplots(figsize=(11,4));ax.barh(counts.index,counts.values,color='#c45b29')
003 | ax.set(xlabel='Recorded findings',title='Evidence-driven research restrictions');fig.tight_layout();plt.show()
004 | display(findings[['model_id','category','severity','recommendation']])
005 | print(json.dumps(report['decision'],indent=2))
006 | for limitation in report['limitations']:print('- '+limitation)
```

#### Line-by-line explanation

**L001:** findings mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; counts mein result store karta hai: findings.groupby('category').size().sort_values: specified value(s) ke according rows order karta hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta; ax.barh: horizontal bar chart banata hai

**L003:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L004:** display: already computed object ko notebook output mein render karta hai

**L005:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L006:** Har report['limitations'] item ko limitation assign karke indented body repeat karta hai; print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

![M8 / cell22 / original saved PNG](assets/07_M8_Model_Validation_Walkthrough_cell22_output00.png)

```text
              model_id                 category severity  \
0         M7-MEAN-LGB7  floating_point_boundary   medium
1         M7-MEAN-LGB7            out_of_sample     high
2   M7-DIRECTION-LOGIT            out_of_sample     high
3      M7-VARIANCE-OLS            out_of_sample     high
4         M7-MEAN-LGB7               monitoring   medium
5          M7-MEAN-OLS               monitoring   medium
6   M7-DIRECTION-LOGIT               monitoring   medium
7      M7-VARIANCE-OLS               monitoring   medium
8            framework             independence     high
9            framework             data_vintage     high
10           framework            holdout_reuse     high

                                       recommendation
0   Version and preserve feature arithmetic; revie...
1   Retain research-only use; require prospective ...
2   Retain research-only use; require prospective ...
3   Retain research-only use; require prospective ...
4   Review flagged windows; do not confuse covaria...
5   Review flagged windows; do not confuse covaria...
6   Review flagged windows; do not confuse covaria...
7   Review flagged windows; do not confuse covaria...
8   Retain research restriction; an actual deploym...
9   Retain research restriction; an actual deploym...
10  Retain research restriction; an actual deploym...
```

```text
{
  "technical_checks": "passed",
  "research_disposition": "research_only_with_restrictions",
  "material_findings": 6,
  "live_approved": false,
  "organizational_independence": "not_established",
  "reason": "Separate reference code provides technical challenge. The same project/developer supplies both roles; no external independent validator or human approval is claimed."
}
- Same project/developer provides development and technical challenge; organizational independence is not established.
- Validation of four registered M7 forecasts is demonstrated; earlier curve/pricing/risk numerical evidence is retained but is not rebranded as a fresh independent full-platform review.
- Final period was previously examined; archived source vintages retain revision bias.
- PSI and effect-size thresholds are configurable research heuristics. KS and residual p-values are exploratory under dependence and repeated monitoring.
- Conditional residual-moment shifts are concept-drift proxies; input shifts and misspecification confound attribution.
- Sensitivity perturbs correlated features marginally and may create off-support combinations; coefficients/gain are not causal explanations.
- Monthly windows overlap and shadow refits are retrospective diagnostics. Historical replay does not send live notifications or change the daily ingestion schedule.
- Material findings remain recorded restrictions; software completion does not grant live approval.
```

> Interpretation / interview mein bolne layak: Findings retained by severity/category; successful check does not remove restriction. live deployment and organizational signoff remain unestablished.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### qr_fit

> Algorithm ko samjho: Construct standardized design with intercept then QR solve avoids explicitly forming normal-equation inverse. Same observations/conventions but distinct least-squares arithmetic challenge development estimates.

Source: [src/fi_platform/validation/reference.py#L23](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/validation/reference.py#L23). Exact source lines 23-27.

```python
0023 | def qr_fit(x,y):
0024 |     a,center,scale=design(x);y=finite(y,1)
0025 |     if y.shape!=(len(a),) or len(a)<=a.shape[1] or np.linalg.matrix_rank(a)<a.shape[1]:raise ValueError('Invalid/rank-deficient OLS design')
0026 |     q,r=np.linalg.qr(a,mode='reduced');beta=np.linalg.solve(r,q.T@y)
0027 |     return {'beta':beta,'center':center,'scale':scale,'iterations':1}
```

**Source L23:** Function qr_fit(x, y) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L24:** (a, center, scale) mein result store karta hai: design ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; y mein result store karta hai: finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L25:** Condition y.shape != (len(a),) or len(a) <= a.shape[1] or np.linalg.matrix_rank(a) < a.shape[1] true ho toh indented branch execute; otherwise else/next statement; ValueError('Invalid/rank-deficient OLS design') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L26:** (q, r) mein result store karta hai: np.linalg.qr numerical operation evaluate karta hai; inputs a hain; beta mein result store karta hai: np.linalg.solve numerical operation evaluate karta hai; inputs r, q.T @ y hain

**Source L27:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'beta', 'center', 'scale', 'iterations'

### newton_logit

> Algorithm ko samjho: Compute sigmoid probabilities, score gradient and weighted Hessian; damped/iterative Newton update solves logistic likelihood with declared convergence checks. Numerical reference uses same dataset, not separate real-world sample.

Source: [src/fi_platform/validation/reference.py#L30](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/validation/reference.py#L30). Exact source lines 30-47.

```python
0030 | def newton_logit(x,y,max_iter=100,tolerance=1e-8):
0031 |     a,center,scale=design(x);y=finite(y,1)
0032 |     if y.shape!=(len(a),) or not np.isin(y,[0,1]).all() or len(np.unique(y))!=2 or np.linalg.matrix_rank(a)<a.shape[1]:raise ValueError('Invalid binary design')
0033 |     beta=np.zeros(a.shape[1]);objective=lambda b:float(np.sum(np.logaddexp(0,a@b)-y*(a@b)))
0034 |     for iteration in range(max_iter):
0035 |         p=expit(a@beta);gradient=a.T@(p-y)
0036 |         if np.max(np.abs(gradient))<tolerance:
0037 |             return {'beta':beta,'center':center,'scale':scale,'iterations':iteration,'score_max':float(np.max(np.abs(gradient)))}
0038 |         weights=p*(1-p);hessian=(a.T*weights)@a
0039 |         if np.linalg.cond(hessian)>1e12:raise ValueError('Logistic separation or ill conditioning')
0040 |         step=np.linalg.solve(hessian,gradient);factor=1.;old=objective(beta)
0041 |         while factor>1e-10:
0042 |             candidate=beta-factor*step
0043 |             if objective(candidate)<=old-1e-4*factor*float(gradient@step):break
0044 |             factor*=.5
0045 |         if factor<=1e-10:raise ValueError('Logistic line search failed')
0046 |         beta=candidate
0047 |     raise ValueError('Logistic reference failed to converge')
```

**Source L30:** Function newton_logit(x, y, max_iter=100, tolerance=1e-08) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L31:** (a, center, scale) mein result store karta hai: design ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; y mein result store karta hai: finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L32:** Condition y.shape != (len(a),) or not np.isin(y, [0, 1]).all() or len(np.unique(y)) != 2 or (np.linalg.matrix_rank(a) < a.shape[1]) true ho toh indented branch execute; otherwise else/next statement; ValueError('Invalid binary design') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L33:** beta mein result store karta hai: np.zeros: zero-filled array banata hai; objective mein result store karta hai: Anonymous function define karta hai: b -> float(np.sum(np.logaddexp(0, a @ b) - y * (a @ b))); call hone par body evaluate hogi

**Source L34:** Har range(max_iter) item ko iteration assign karke indented body repeat karta hai

**Source L35:** p mein result store karta hai: expit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; gradient mein result store karta hai: a.T aur p - y par matrix/dot product operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L36:** Condition np.max(np.abs(gradient)) < tolerance true ho toh indented branch execute; otherwise else/next statement

**Source L37:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'beta', 'center', 'scale', 'iterations', 'score_max'

**Source L38:** weights mein result store karta hai: p aur 1 - p par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; hessian mein result store karta hai: a.T * weights aur a par matrix/dot product operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L39:** Condition np.linalg.cond(hessian) > 1000000000000.0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Logistic separation or ill conditioning') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L40:** step mein result store karta hai: np.linalg.solve numerical operation evaluate karta hai; inputs hessian, gradient hain; factor mein result store karta hai: literal value 1.0 set/use karta hai; iski units aur role controls/cell context mein defined hain; old mein result store karta hai: objective ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L41:** Jab tak factor > 1e-10 true hai body repeat; bounds/exit condition source mein inspect karo

**Source L42:** candidate mein result store karta hai: beta aur factor * step par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L43:** Condition objective(candidate) <= old - 0.0001 * factor * float(gradient @ step) true ho toh indented branch execute; otherwise else/next statement; Innermost loop terminate karta hai

**Source L44:** factor ko existing value aur 0.5 ke multiply se update karta hai

**Source L45:** Condition factor <= 1e-10 true ho toh indented branch execute; otherwise else/next statement; ValueError('Logistic line search failed') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L46:** beta mein result store karta hai: existing variable candidate ki value reuse karta hai; new model fitting imply nahi hoti

**Source L47:** ValueError('Logistic reference failed to converge') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

### psi

> Algorithm ko samjho: Reference-defined bins include unbounded tails; half-count smoothing prevents log 0. Current/reference proportions yield sum((q-p)*log(q/p)). Heuristic threshold triggers investigation, not proof of changed conditional law.

Source: [src/fi_platform/validation/monitoring.py#L7](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/validation/monitoring.py#L7). Exact source lines 7-17.

```python
0007 | def psi(reference,current,bins=10):
0008 |     a,b=finite(reference,1),finite(current,1)
0009 |     if type(bins) is not int or bins<2:raise ValueError('At least two bins required')
0010 |     internal=np.unique(np.quantile(a,np.arange(1,bins)/bins))
0011 |     edges=np.r_[-np.inf,internal,np.inf]
0012 |     ca=np.histogram(a,edges)[0];cb=np.histogram(b,edges)[0]
0013 |     # Jeffreys half-count smoothing; bins determined by reference only.
0014 |     pa=(ca+.5)/(len(a)+.5*len(ca));pb=(cb+.5)/(len(b)+.5*len(cb))
0015 |     value=float(np.sum((pb-pa)*np.log(pb/pa)))
0016 |     return {'psi':value,'reference_counts':ca.tolist(),'current_counts':cb.tolist(),
0017 |             'internal_edges':internal.tolist(),'smoothing':.5}
```

**Source L7:** Function psi(reference, current, bins=10) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L8:** (a, b) mein result store karta hai: Ordered values/grouping (finite(reference, 1), finite(current, 1)) construct karta hai

**Source L9:** Condition type(bins) is not int or bins < 2 true ho toh indented branch execute; otherwise else/next statement; ValueError('At least two bins required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L10:** internal mein result store karta hai: np.unique numerical operation evaluate karta hai; inputs np.quantile(a, np.arange(1, bins) / bins) hain

**Source L11:** edges mein result store karta hai: np.r_ se index/key/mask [(-np.inf, internal, np.inf)] select karta hai; parent object ko yahan change nahi karta

**Source L12:** ca mein result store karta hai: np.histogram(a, edges) se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta; cb mein result store karta hai: np.histogram(b, edges) se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**Source L13:** Comment: Jeffreys half-count smoothing; bins determined by reference only.. Yeh explanation hai, executable statement nahi

**Source L14:** pa mein result store karta hai: ca + 0.5 aur len(a) + 0.5 * len(ca) par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; pb mein result store karta hai: cb + 0.5 aur len(b) + 0.5 * len(cb) par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L15:** value mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L16:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'psi', 'reference_counts', 'current_counts', 'internal_edges', 'smoothing'

**Source L17:** internal.tolist: array/series ko Python list banata hai; previous multiline statement ka continued part

### decision

> Algorithm ko samjho: Recorded restrictions/failed checks determine implementation/research disposition. live_approved and external organizational signoff remain separate false flags; green software test cannot create human approval.

Source: [src/fi_platform/validation/governance.py#L28](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/validation/governance.py#L28). Exact source lines 28-35.

```python
0028 | def decision(checks,findings):
0029 |     if not checks or any(c['status'] not in ('pass','fail') for c in checks):raise ValueError('Explicit nonempty check results required')
0030 |     failed=any(c['status']=='fail' for c in checks)
0031 |     return {'technical_checks':'failed' if failed else 'passed',
0032 |             'research_disposition':'blocked_numerical_review' if failed else 'research_only_with_restrictions',
0033 |             'material_findings':sum(f['severity'] in ('critical','high') for f in findings),
0034 |             'live_approved':False,'organizational_independence':'not_established',
0035 |             'reason':'Separate reference code provides technical challenge. The same project/developer supplies both roles; no external independent validator or human approval is claimed.'}
```

**Source L28:** Function decision(checks, findings) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L29:** Condition not checks or any((c['status'] not in ('pass', 'fail') for c in checks)) true ho toh indented branch execute; otherwise else/next statement; ValueError('Explicit nonempty check results required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L30:** failed mein result store karta hai: any: kam-se-kam ek condition true hai ya nahi check karta hai

**Source L31:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'technical_checks', 'research_disposition', 'material_findings', 'live_approved', 'organizational_independence', 'reason'

**Source L32:** failed true ho toh 'blocked_numerical_review', otherwise 'research_only_with_restrictions' choose karta hai; previous multiline statement ka continued part

**Source L33:** sum: terms add karta hai; previous multiline statement ka continued part

**Source L34:** literal value 'organizational_independence' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L35:** literal value 'Separate reference code provides technical challenge. The same project/developer supplies both roles; no external independent validator or human approval is claimed.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

### tree_predict

> Algorithm ko samjho: Recursively compare feature to saved split threshold; follow branch and leaf value, aggregate trees under exported objective convention. This validates scoring path, not independently refitting trees.

Source: [src/fi_platform/validation/reference.py#L58](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/validation/reference.py#L58). Exact source lines 58-80.

```python
0058 | def tree_predict(dump,x):
0059 |     """Evaluate exported numerical LightGBM regression trees without LightGBM.
0060 |
0061 |     Deliberately reject categorical trees, missing inputs and other objectives.
0062 |     Leaf values already contain shrinkage/base score in this export format.
0063 |     """
0064 |     x=finite(x,2)
0065 |     contract=dump.get('fi_feature_contract','raw-v1')
0066 |     if contract not in ('raw-v1','bp-8dp-v2'):raise ValueError('Unknown feature contract')
0067 |     if contract=='bp-8dp-v2':x=np.round(x,8)
0068 |     if dump.get('objective') not in ('regression','regression_l2') or dump.get('num_tree_per_iteration')!=1:
0069 |         raise ValueError('Only scalar regression tree dumps supported')
0070 |     if x.shape[1]!=dump['max_feature_idx']+1 or not dump.get('tree_info'):raise ValueError('Tree dimensions mismatch')
0071 |     result=np.zeros(len(x))
0072 |     for info in dump['tree_info']:
0073 |         for i,row in enumerate(x):
0074 |             node=info['tree_structure']
0075 |             while 'leaf_value' not in node:
0076 |                 if node.get('decision_type')!='<=':raise ValueError('Unsupported tree split')
0077 |                 node=node['left_child'] if row[node['split_feature']]<=float(node['threshold']) else node['right_child']
0078 |             result[i]+=float(node['leaf_value'])
0079 |     if not np.isfinite(result).all():raise ValueError('Nonfinite tree result')
0080 |     return result
```

**Source L58:** Function tree_predict(dump, x) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L59:** literal value 'Evaluate exported numerical LightGBM regression trees without LightGBM.\n\n    Deliberately reject categorical trees, missing inputs and other objectives.\n    Leaf values already contain shrinkage/base score in this export format.\n    ' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L61:** Line 59 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L62:** Line 59 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L63:** Line 59 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L64:** x mein result store karta hai: finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L65:** contract mein result store karta hai: dump.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai

**Source L66:** Condition contract not in ('raw-v1', 'bp-8dp-v2') true ho toh indented branch execute; otherwise else/next statement; ValueError('Unknown feature contract') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L67:** Condition contract == 'bp-8dp-v2' true ho toh indented branch execute; otherwise else/next statement; x mein result store karta hai: np.round: display/numerical values round karta hai; is line ke assigned result ka scope dekho

**Source L68:** Condition dump.get('objective') not in ('regression', 'regression_l2') or dump.get('num_tree_per_iteration') != 1 true ho toh indented branch execute; otherwise else/next statement

**Source L69:** ValueError('Only scalar regression tree dumps supported') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L70:** Condition x.shape[1] != dump['max_feature_idx'] + 1 or not dump.get('tree_info') true ho toh indented branch execute; otherwise else/next statement; ValueError('Tree dimensions mismatch') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L71:** result mein result store karta hai: np.zeros: zero-filled array banata hai

**Source L72:** Har dump['tree_info'] item ko info assign karke indented body repeat karta hai

**Source L73:** Har enumerate(x) item ko (i, row) assign karke indented body repeat karta hai

**Source L74:** node mein result store karta hai: info se index/key/mask ['tree_structure'] select karta hai; parent object ko yahan change nahi karta

**Source L75:** Jab tak 'leaf_value' not in node true hai body repeat; bounds/exit condition source mein inspect karo

**Source L76:** Condition node.get('decision_type') != '<=' true ho toh indented branch execute; otherwise else/next statement; ValueError('Unsupported tree split') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L77:** node mein result store karta hai: row[node['split_feature']] <= float(node['threshold']) true ho toh node['left_child'], otherwise node['right_child'] choose karta hai

**Source L78:** result[i] ko existing value aur float(node['leaf_value']) ke add se update karta hai

**Source L79:** Condition not np.isfinite(result).all() true ho toh indented branch execute; otherwise else/next statement; ValueError('Nonfinite tree result') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L80:** Caller ko return deta hai: existing variable result ki value reuse karta hai; new model fitting imply nahi hoti

## 7. Interview questions aur suggested answers

### 1. Validation aur unit test difference?

Unit test implementation case check karta hai. Validation conceptual assumptions, numerical references, performance, sensitivity and intended use jointly assess karti hai.

### 2. PSI>.25 proves failure?

No, heuristic review trigger hai; sample sizes, bins and economic context investigate karenge.

### 3. KS p-value reliable?

Time-series dependence ki wajah se textbook iid interpretation limited; exploratory label retain karunga.

### 4. Reference same fitted tree use karta hai?

Separate traversal scoring arithmetic verify karta hai, tree fitting optimizer ka independence claim nahi.

### 5. Review-required ko complete kaise bolte ho?

Investigation implementation/evidence complete ho sakta hai while model remains restricted; approval outcome separate hai.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: Error .002 tolerance .001 ka ratio?

Pehle khud solve karo. Checkpoint: 2: numerical check fail. Tolerance badha kar silently pass nahi karna.

### Exercise 2: Empty monitoring window?

Pehle khud solve karo. Checkpoint: Insufficient evidence, not no drift.

### Exercise 3: Model test loss baseline se worse, numerical check pass?

Pehle khud solve karo. Checkpoint: Arithmetic can be correct while forecasting usefulness inadequate; both findings record karo.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 07_M8_Model_Validation_Walkthrough.ipynb --minimum-plots 9 --output-dir .tmp/learning-rerun-m8
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/m8_model_validation.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m8_model_validation.md)

[docs/templates/model_validation_report.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/templates/model_validation_report.md)

[artifacts/remediation_v2/validation/validation_report.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/remediation_v2/validation/validation_report.md)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
