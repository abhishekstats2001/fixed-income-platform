# M6 | Statistics, chronological forecasts aur conditional volatility

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [05_M6_Statistics_Time_Series_Walkthrough.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/05_M6_Statistics_Time_Series_Walkthrough.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

M6 historical yields ko prediction problem mein convert karta hai. Level, change aur squared change different targets hain. Feature vector sirf forecast origin par known information se banta hai; training, validation aur test chronological hain. Diagnostic tests assumptions challenge karte hain, model success certify nahi.

Notebook default study fresh recalculate karta hai. Mean regression/ARIMA, direction logistic aur variance GARCH/baselines compare hote hain. Parameters frozen hone ke baad lagged states causally update ho sakte hain: state update ko future-data parameter refit samajhna galat hoga.

## 2. Input se output tak flow

Historical panel -> lagged six features -> train/validation/test -> diagnostics and fitted candidates -> validation selection -> frozen test scoring/residuals.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### ADF/KPSS

ADF null unit root hai; KPSS null stationarity. Opposite nulls ki wajah se same p-value ko same conclusion nahi dena.

### ACF/PACF

ACF lag dependence; PACF intermediate lags control karke partial linear dependence. Squared-change dependence volatility clustering suggest kar sakti hai.

### HAC

Newey-West standard errors serial correlation/heteroskedasticity ki specified allowance dete hain; causal identification ya arbitrary nonstationarity ka cure nahi.

### Regression

Features fitting-sample scale par normalize hote hain. Train scaler test par reuse hota hai; test statistics fit karna leakage hoga.

### GARCH

h_t=omega+alpha*epsilon_(t-1)^2+beta*h_(t-1). Persistence alpha+beta near 1 shock decay slow banati hai. Squared return noisy variance proxy hai.

### Metrics

Mean RMSE/MAE in bp; direction logloss/Brier probabilities ko score; QLIKE variance/second moment ka target-specific loss. Different targets ke scores directly compare nahi.

## 4. Actual recorded results: kya conclude kar sakte hain

Saved split:3001 train,250 validation,499 test targets. Level ADF p=.483150 and KPSS p=.014864; change ADF approximately 0 and KPSS .092862. Evidence level nonstationarity aur more stable changes se consistent hai, theorem nahi.

Mean selected linear regression test RMSE5.324693bp versus zero-change5.338258bp. Improvement small; HAC loss-difference p=.228359 does not establish reliable advantage.

Direction logistic test logloss.694204 versus baseline.690358: lower is better, so logistic worse. Variance rolling60 chosen on validation; test winner dekhkar selection replace nahi karna.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: M6: Statistics, time series and forecasts that can disappoint

Cell ka kaam / result ka meaning: Environment imports statistics pipeline and feature builder. No network/DB mutation; derived arrays follow selected research history.

# M6: Statistics, time series and forecasts that can disappoint

**Question:** Treasury yields ka behavior kya hai, aur past information se next change, direction ya volatility kitni predict hoti hai?

This notebook runs the M6 engine on audited public Treasury **par yields directly**. It covers descriptive statistics, covariance/correlation, regression, hypothesis tests, confidence intervals, ADF/KPSS, ACF/PACF, AR/MA/ARIMA, GARCH, rolling volatility and held-out forecast evaluation.

Saved outputs are visible immediately. Models may fail to outperform simple baselines: that finding is preserved. See `docs/m6_statistics_time_series.md`. No trading profitability or live-model approval is claimed.

```python
001 | from pathlib import Path
002 | import sys,json
003 | from datetime import date
004 | PROJECT_ROOT=Path.cwd()
005 | if not (PROJECT_ROOT/'src/fi_platform').exists(): PROJECT_ROOT=PROJECT_ROOT.parent
006 | assert (PROJECT_ROOT/'src/fi_platform').exists(), 'Set PROJECT_ROOT to the complete project folder'
007 | sys.path.insert(0,str(PROJECT_ROOT/'src'))
008 | import numpy as np
009 | import pandas as pd
010 | import matplotlib.pyplot as plt
011 | from IPython.display import display
012 | from fi_platform.timeseries.service import statistics_request
013 | from fi_platform.market_risk.history import load_history
014 | from fi_platform.timeseries import make_features
015 | plt.style.use('seaborn-v0_8-whitegrid')
016 | pd.set_option('display.max_columns',12)
017 | print('M6 engine loaded; no network download or database write needed.')
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** sys, json import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** datetime se date import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L004:** PROJECT_ROOT mein result store karta hai: Path.cwd: current notebook/process directory leta hai

**L005:** Condition not (PROJECT_ROOT / 'src/fi_platform').exists() true ho toh indented branch execute; otherwise else/next statement; PROJECT_ROOT mein result store karta hai: PROJECT_ROOT ka attribute parent read karta hai

**L006:** Condition (PROJECT_ROOT / 'src/fi_platform').exists() true hona required hai; false par AssertionError se cell/check stop hota hai. Message: 'Set PROJECT_ROOT to the complete project folder'

**L007:** sys.path.insert: specified index par item insert karta hai

**L008:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L009:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L010:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L011:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L012:** fi_platform.timeseries.service se statistics_request import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L013:** fi_platform.market_risk.history se load_history import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L014:** fi_platform.timeseries se make_features import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L015:** plt.style.use: plot appearance preset set karta hai

**L016:** pd.set_option: table display setting configure karta hai

**L017:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
M6 engine loaded; no network download or database write needed.
```

> Interpretation / interview mein bolne layak: Environment imports statistics pipeline and feature builder. No network/DB mutation; derived arrays follow selected research history.

### Cell 4: Chronological protocol and targets

Cell ka kaam / result ka meaning: 3001 train/250 validation/499 test targets enforce chronological separation. Fit failure arrays empty for saved run; failure handling must not substitute winning-looking forecasts.

## Chronological protocol and targets

The default split is train 2011–2022, validation 2023, final test 2024–2025. Features for target date t use only observations through t-1. Selection uses validation RMSE, direction log loss and variance QLIKE. The chosen identities are frozen before final test; all predeclared models are refitted through the validation end and compared on the test dates.

Targets are next-observation **10Y yield change in bp**, **probability of an increase** (zero change is not-up), and **conditional variance in bp²**. One interval can span weekends/holidays. Archived selected vintages are not a point-in-time revision database.

```python
001 | STUDY_START='2011-01-03'
002 | TRAIN_END='2022-12-30'
003 | VALIDATION_END='2023-12-29'
004 | TEST_END='2025-12-31'
005 | request=json.loads((PROJECT_ROOT/'config/timeseries/study.json').read_text())
006 | request.update(study_start=STUDY_START,train_end=TRAIN_END,validation_end=VALIDATION_END,test_end=TEST_END)
007 | report,tables=statistics_request(request,PROJECT_ROOT/'config/timeseries')
008 | display(pd.DataFrame(report['splits']).T)
009 | print('Study status:',report['status'])
010 | print('Features:',', '.join(report['feature_names']))
011 | print('Fit failures:',report['validation']['failures'],report['test']['failures'])
```

#### Line-by-line explanation

**L001:** STUDY_START mein result store karta hai: literal value '2011-01-03' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** TRAIN_END mein result store karta hai: literal value '2022-12-30' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L003:** VALIDATION_END mein result store karta hai: literal value '2023-12-29' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L004:** TEST_END mein result store karta hai: literal value '2025-12-31' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L005:** request mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L006:** request.update: named entries supplied values se update karta hai

**L007:** (report, tables) mein result store karta hai: statistics_request: chronological statistical model study/diagnostics and result tables calculate karta hai

**L008:** display: already computed object ko notebook output mein render karta hai

**L009:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L010:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L011:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                 start         end targets
train       2011-01-03  2022-12-30    3001
validation  2023-01-03  2023-12-29     250
test        2024-01-02  2025-12-31     499
```

```text
Study status: completed
Features: last_change_bp, change_lag2_bp, change_lag5_bp, level_10y_bp, slope_10y_2y_bp, past_20_std_bp
Fit failures: [] []
```

> Interpretation / interview mein bolne layak: 3001 train/250 validation/499 test targets enforce chronological separation. Fit failure arrays empty for saved run; failure handling must not substitute winning-looking forecasts.

### Cell 5

Cell ka kaam / result ka meaning: Raw yield levels shown in percent, changes in bp. Shaded windows mark validation/test; level persistence alone not evidence of forecastable changes.

```python
001 | history=request['history'];base=PROJECT_ROOT/'config/timeseries'
002 | panel=load_history(base/history['csv'],(.25,.5,1,2,3,5,7,10,20,30),expected_sha256=history['sha256'],calendar_dir=base/history['calendar_dir'])
003 | data=make_features(panel,date.fromisoformat(STUDY_START),date.fromisoformat(TEST_END))
004 | dates=pd.to_datetime(data.dates)
005 | fig,axes=plt.subplots(2,1,figsize=(12,6),sharex=True)
006 | axes[0].plot(dates,data.levels/100,color='#2563eb');axes[0].set(ylabel='10Y par yield (%)',title='Observed Treasury level and next-observation changes')
007 | axes[1].plot(dates,data.changes,color='#475569',linewidth=.7);axes[1].set(ylabel='Change (bp)')
008 | for ax in axes:
009 |     ax.axvspan(pd.Timestamp(VALIDATION_END)+pd.Timedelta(days=1),pd.Timestamp(TEST_END),alpha=.12,color='orange',label='Final test')
010 |     ax.axvspan(pd.Timestamp(TRAIN_END)+pd.Timedelta(days=1),pd.Timestamp(VALIDATION_END),alpha=.12,color='green',label='Validation')
011 | axes[0].legend();plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** history mein result store karta hai: request se index/key/mask ['history'] select karta hai; parent object ko yahan change nahi karta; base mein result store karta hai: PROJECT_ROOT aur 'config/timeseries' par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L002:** panel mein result store karta hai: load_history ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L003:** data mein result store karta hai: make_features: forecast-origin available history se lagged predictors aur next-target metadata banata hai

**L004:** dates mein result store karta hai: pd.to_datetime: date values ko pandas datetime axis/filter ke liye convert karta hai

**L005:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L006:** axes[0].plot: x/y values plot karta hai; labels/units supplied arguments mein hain; axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** axes[1].plot: x/y values plot karta hai; labels/units supplied arguments mein hain; axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L008:** Har axes item ko ax assign karke indented body repeat karta hai

**L009:** ax.axvspan: specified time/x band shade karta hai

**L010:** ax.axvspan: specified time/x band shade karta hai

**L011:** axes[0].legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M6 / cell5 / original saved PNG](assets/05_M6_Statistics_Time_Series_Walkthrough_cell05_output00.png)

> Interpretation / interview mein bolne layak: Raw yield levels shown in percent, changes in bp. Shaded windows mark validation/test; level persistence alone not evidence of forecastable changes.

### Cell 7: Descriptive statistics, covariance and correlation

Cell ka kaam / result ka meaning: Training-only moments/covariance avoid fitting diagnostics on test distribution. Correlation heatmap and covariance units differ; covariance of bp changes has bp squared units.

## Descriptive statistics, covariance and correlation

The tables and heatmap below use **initial training data only**. Levels are percentages; changes are basis points; change covariance is bp². Correlation is standardized dependence, not causality. Missing observations fail the study instead of silently compressing time or filling future values.

```python
001 | display(pd.DataFrame(report['diagnostics']['levels_percent']['statistics']).round(4))
002 | display(pd.DataFrame(report['diagnostics']['changes_bp']['statistics']).round(3))
003 | correlation=np.array(report['diagnostics']['changes_bp']['correlation'],dtype=float)
004 | labels=['3M','6M','1Y','2Y','3Y','5Y','7Y','10Y','20Y','30Y']
005 | display(pd.DataFrame(report['diagnostics']['changes_bp']['covariance'],index=labels,columns=labels).round(2))
006 | fig,ax=plt.subplots(figsize=(8,6))
007 | im=ax.imshow(correlation,vmin=-1,vmax=1,cmap='coolwarm')
008 | ax.set_xticks(range(10),labels);ax.set_yticks(range(10),labels)
009 | ax.set_title('Training-only correlation of daily yield changes')
010 | fig.colorbar(im,ax=ax,label='Correlation');plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** display: already computed object ko notebook output mein render karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** correlation mein result store karta hai: np.array: values ko numerical array banata hai

**L004:** labels mein result store karta hai: Ordered values/grouping ['3M', '6M', '1Y', '2Y', '3Y', '5Y', '7Y', '10Y', '20Y', '30Y'] construct karta hai

**L005:** display: already computed object ko notebook output mein render karta hai

**L006:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L007:** im mein result store karta hai: ax.imshow: matrix ko colour-coded image/heatmap banata hai

**L008:** ax.set_xticks: x tick locations and optional labels set karta hai; ax.set_yticks: y tick locations and optional labels set karta hai

**L009:** ax.set_title: plot title set karta hai

**L010:** fig.colorbar: colour scale ki value legend add karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
    name  count    mean  std_ddof1  minimum   q05  median   q95  maximum  \
0   0.25   3001  0.6752     0.9655     0.00  0.01    0.11  2.44     4.46
1   0.50   3001  0.7719     1.0258     0.02  0.05    0.15  2.53     4.78
2   1.00   3001  0.8651     1.0445     0.04  0.08    0.26  2.70     4.80
3   2.00   3001  1.0442     0.9910     0.09  0.16    0.65  2.87     4.72
4   3.00   3001  1.2210     0.9308     0.10  0.21    0.96  2.95     4.66
5   5.00   3001  1.5788     0.8037     0.19  0.38    1.55  2.98     4.45
6   7.00   3001  1.8958     0.7313     0.36  0.63    1.92  3.04     4.36
7  10.00   3001  2.1754     0.6924     0.52  0.82    2.18  3.34     4.25
8  20.00   3001  2.6504     0.7022     0.87  1.34    2.65  3.98     4.59
9  30.00   3001  2.8627     0.6920     0.99  1.56    2.94  4.17     4.76

   skew_unbiased  excess_kurtosis_unbiased
0         1.6487                    2.2517
1         1.6618                    2.4465
2         1.5777                    2.1156
3         1.4067                    1.4626
4         1.2540                    1.2296
5         0.7508                    0.5969
6         0.3281                    0.1947
7        -0.0281                    0.0348
8         0.1287                    0.2765
9        -0.0195                    0.2942
```

```text
    name  count   mean  std_ddof1  minimum  q05  median  q95  maximum  \
0   0.25   3001  0.143      2.447    -23.0 -3.0     0.0  3.0     34.0
1   0.50   3001  0.152      2.311    -22.0 -2.0     0.0  3.0     27.0
2   1.00   3001  0.148      2.691    -22.0 -3.0     0.0  4.0     31.0
3   2.00   3001  0.127      3.662    -27.0 -5.0     0.0  5.0     34.0
4   3.00   3001  0.107      4.184    -32.0 -6.0     0.0  6.0     35.0
5   5.00   3001  0.066      4.823    -32.0 -7.0     0.0  8.0     31.0
6   7.00   3001  0.042      5.128    -31.0 -8.0     0.0  8.0     29.0
7  10.00   3001  0.019      5.038    -30.0 -8.0     0.0  8.0     29.0
8  20.00   3001  0.000      5.103    -26.0 -8.0     0.0  8.0     35.0
9  30.00   3001 -0.012      5.050    -31.0 -8.0     0.0  8.0     29.0

   skew_unbiased  excess_kurtosis_unbiased
0          1.441                    29.267
1          1.158                    23.391
2          1.297                    22.631
3          0.074                     9.495
4         -0.015                     6.640
5         -0.097                     3.381
6         -0.061                     2.573
7          0.008                     2.248
8          0.121                     2.739
9         -0.007                     3.083
```

```text
       3M    6M    1Y     2Y     3Y     5Y     7Y    10Y    20Y    30Y
3M   5.99  3.92  3.03   2.71   2.79   2.57   2.44   2.33   2.10   1.97
6M   3.92  5.34  4.22   4.30   4.41   4.31   4.13   3.78   3.24   3.00
1Y   3.03  4.22  7.24   7.18   7.61   7.48   7.16   6.37   5.17   4.79
2Y   2.71  4.30  7.18  13.41  14.08  14.86  14.46  12.94  10.81   9.91
3Y   2.79  4.41  7.61  14.08  17.51  18.89  18.86  17.13  14.70  13.56
5Y   2.57  4.31  7.48  14.86  18.89  23.26  23.97  22.45  20.24  18.93
7Y   2.44  4.13  7.16  14.46  18.86  23.97  26.30  25.13  23.55  22.33
10Y  2.33  3.78  6.37  12.94  17.13  22.45  25.13  25.39  24.54  23.64
20Y  2.10  3.24  5.17  10.81  14.70  20.24  23.55  24.54  26.04  25.22
30Y  1.97  3.00  4.79   9.91  13.56  18.93  22.33  23.64  25.22  25.50
```

![M6 / cell7 / original saved PNG](assets/05_M6_Statistics_Time_Series_Walkthrough_cell07_output03.png)

> Interpretation / interview mein bolne layak: Training-only moments/covariance avoid fitting diagnostics on test distribution. Correlation heatmap and covariance units differ; covariance of bp changes has bp squared units.

### Cell 9: Stationarity, hypotheses and confidence intervals

Cell ka kaam / result ka meaning: ADF and KPSS opposite nulls; level results suggest nonstationarity and change tests greater stability. ARCH-LM and Jarque-Bera challenge constant variance/Gaussian assumptions, not automatic model selection.

## Stationarity, hypotheses and confidence intervals

ADF's null is a unit root; KPSS's null is level stationarity. Their opposite nulls help distinguish evidence, but failing to reject either null is not proof. Constant terms, lag choices and any table-bound p-values are recorded. Structural breaks and low power matter.

The mean-change test uses Newey–West/HAC standard errors and a 95% confidence interval. ACF/PACF bands are pointwise; exploratory p-values across this notebook are not multiple-testing adjusted.

```python
001 | stationarity_rows=[]
002 | for label,key in [('yield level','target_level_stationarity'),('yield change','target_change_stationarity')]:
003 |     for method in ['adf','kpss']:
004 |         r=report['diagnostics'][key][method]
005 |         stationarity_rows.append({'series':label,'test':method.upper(),'null':r['null'],'statistic':r['statistic'],
006 |             'p_value':r['p_value'],'lags':r['lags'],'p_value_note':r.get('p_value_interpretation','MacKinnon approximation')})
007 | display(pd.DataFrame(stationarity_rows))
008 | display(pd.DataFrame([report['diagnostics']['mean_change_hac_test']]))
009 | display(pd.DataFrame(report['diagnostics']['target_change_dependence']['ljung_box']))
010 | print('ARCH-LM:',report['diagnostics']['target_change_dependence']['arch_lm'])
011 | print('Jarque-Bera:',report['diagnostics']['target_change_dependence']['jarque_bera'])
```

#### Line-by-line explanation

**L001:** stationarity_rows mein result store karta hai: Ordered values/grouping [] construct karta hai

**L002:** Har [('yield level', 'target_level_stationarity'), ('yield change', 'target_change_stationarity')] item ko (label, key) assign karke indented body repeat karta hai

**L003:** Har ['adf', 'kpss'] item ko method assign karke indented body repeat karta hai

**L004:** r mein result store karta hai: report['diagnostics'][key] se index/key/mask [method] select karta hai; parent object ko yahan change nahi karta

**L005:** stationarity_rows.append: one item list mein add karta hai

**L006:** r.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai; previous multiline statement ka continued part

**L007:** display: already computed object ko notebook output mein render karta hai

**L008:** display: already computed object ko notebook output mein render karta hai

**L009:** display: already computed object ko notebook output mein render karta hai

**L010:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L011:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
         series  test                null  statistic   p_value  lags  \
0   yield level   ADF           unit root  -1.600883  0.483150     0
1   yield level  KPSS  level stationarity   0.685497  0.014864    32
2  yield change   ADF           unit root -54.659434  0.000000     0
3  yield change  KPSS  level stationarity   0.363559  0.092862     8

              p_value_note
0  MacKinnon approximation
1       table_interpolated
2  MacKinnon approximation
3       table_interpolated
```

```text
                  null      mean  hac_standard_error  z_statistic   p_value  \
0  population mean = 0  0.019327            0.089588     0.215732  0.829197

  confidence_interval_95  hac_lags  \
0  [-0.156262, 0.194916]         5

                                      interpretation
0  Asymptotic Newey-West inference; stationarity/...
```

```text
   lag  statistic   p_value
0   10   18.07154  0.053769
1   20   30.18929  0.066844
```

```text
ARCH-LM: {'lags': 5, 'statistic': 307.11886290180064, 'p_value': 2.951210226276539e-64}
Jarque-Bera: {'statistic': 628.6495812549376, 'p_value': 3.093697918334512e-137, 'null': 'normality'}
```

> Interpretation / interview mein bolne layak: ADF and KPSS opposite nulls; level results suggest nonstationarity and change tests greater stability. ARCH-LM and Jarque-Bera challenge constant variance/Gaussian assumptions, not automatic model selection.

### Cell 10

Cell ka kaam / result ka meaning: Change ACF and squared-change ACF ask mean versus volatility dependence. Confidence bands are approximations; multiple lags and dependence require care.

```python
001 | fig,axes=plt.subplots(2,2,figsize=(12,6))
002 | for row,key,label in [(0,'target_change_dependence','Changes'),(1,'squared_change_dependence','Squared changes')]:
003 |     r=report['diagnostics'][key];lags=np.array(r['lags'])
004 |     for col,metric in enumerate(['acf','pacf']):
005 |         values=np.array(r[metric]);intervals=np.array(r[metric+'_95_intervals'])
006 |         axes[row,col].stem(lags[1:],values[1:])
007 |         axes[row,col].fill_between(lags[1:],intervals[1:,0]-values[1:],intervals[1:,1]-values[1:],alpha=.2)
008 |         axes[row,col].set(title=label+' '+metric.upper(),xlabel='Observation lag',ylabel='Correlation')
009 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har [(0, 'target_change_dependence', 'Changes'), (1, 'squared_change_dependence', 'Squared changes')] item ko (row, key, label) assign karke indented body repeat karta hai

**L003:** r mein result store karta hai: report['diagnostics'] se index/key/mask [key] select karta hai; parent object ko yahan change nahi karta; lags mein result store karta hai: np.array: values ko numerical array banata hai

**L004:** Har enumerate(['acf', 'pacf']) item ko (col, metric) assign karke indented body repeat karta hai

**L005:** values mein result store karta hai: np.array: values ko numerical array banata hai; intervals mein result store karta hai: np.array: values ko numerical array banata hai

**L006:** axes[row, col].stem: lag/correlation values ke discrete stems plot karta hai

**L007:** axes[row, col].fill_between: two curves/bounds ke beech shaded region banata hai

**L008:** axes[row, col].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L009:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M6 / cell10 / original saved PNG](assets/05_M6_Statistics_Time_Series_Walkthrough_cell10_output00.png)

> Interpretation / interview mein bolne layak: Change ACF and squared-change ACF ask mean versus volatility dependence. Confidence bands are approximations; multiple lags and dependence require care.

### Cell 12: Linear and logistic regression

Cell ka kaam / result ka meaning: Coefficients standardized by fitting sample SD; HAC intervals crossing 0 mean evidence of that conditional linear effect weak under specified inference. Not causal effects.

## Linear and logistic regression

Features are last change, second/fifth lag changes, latest 10Y level, 10Y–2Y slope and trailing 20-observation volatility. They are standardized using fitting-sample means/scales only. Linear regression predicts the next change; logistic regression predicts P(change > 0).

The linear coefficient below is bp per one **training standard deviation** of the feature. Logistic coefficients are log-odds per training SD, not probability changes. Both use HAC covariance for asymptotic inference. Conditional association does not establish causality.

```python
001 | linear=report['test']['fits']['linear_regression']
002 | logistic=report['test']['fits']['logistic_regression']
003 | display(pd.DataFrame(linear['coefficients']))
004 | display(pd.DataFrame(logistic['coefficients']))
005 | terms=[r for r in linear['coefficients'] if r['term']!='intercept']
006 | est=np.array([r['estimate'] for r in terms]);ci=np.array([r['confidence_interval_95'] for r in terms])
007 | fig,ax=plt.subplots(figsize=(10,4.5))
008 | ax.errorbar(est,range(len(terms)),xerr=[est-ci[:,0],ci[:,1]-est],fmt='o',capsize=4)
009 | ax.axvline(0,color='black',linewidth=.8);ax.set_yticks(range(len(terms)),[r['term'] for r in terms])
010 | ax.set(xlabel='Next-change bp per fitting-sample SD, with 95% HAC interval',title='Final pre-test linear fit: coefficients and uncertainty')
011 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** linear mein result store karta hai: report['test']['fits'] se index/key/mask ['linear_regression'] select karta hai; parent object ko yahan change nahi karta

**L002:** logistic mein result store karta hai: report['test']['fits'] se index/key/mask ['logistic_regression'] select karta hai; parent object ko yahan change nahi karta

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** display: already computed object ko notebook output mein render karta hai

**L005:** terms mein result store karta hai: Comprehension: r ko linear['coefficients'] se iterate aur r['term'] != 'intercept' filter; har retained item se r banata hai

**L006:** est mein result store karta hai: np.array: values ko numerical array banata hai; ci mein result store karta hai: np.array: values ko numerical array banata hai

**L007:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L008:** ax.errorbar: point estimate ke around supplied error widths plot karta hai; interval definition guide mein dekho

**L009:** ax.axvline: vertical benchmark/threshold line draw karta hai; ax.set_yticks: y tick locations and optional labels set karta hai

**L010:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L011:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
              term  estimate  standard_error   p_value confidence_interval_95
0        intercept  0.017841        0.091743  0.845812  [-0.161971, 0.197653]
1   last_change_bp -0.044701        0.109784  0.683885  [-0.259874, 0.170473]
2   change_lag2_bp -0.145416        0.117759  0.216883   [-0.37622, 0.085388]
3   change_lag5_bp -0.023999        0.127047  0.850172  [-0.273006, 0.225008]
4     level_10y_bp -0.171812        0.112008  0.125047  [-0.391344, 0.047719]
5  slope_10y_2y_bp -0.190119        0.108245  0.079023  [-0.402274, 0.022036]
6   past_20_std_bp -0.006007        0.120444  0.960225  [-0.242073, 0.230059]
```

```text
              term  estimate  standard_error       p_value  \
0        intercept -0.203617        0.033946  1.994770e-09
1   last_change_bp -0.065161        0.034757  6.082623e-02
2   change_lag2_bp  0.000002        0.034750  9.999608e-01
3   change_lag5_bp -0.021872        0.034968  5.316591e-01
4     level_10y_bp -0.031946        0.036784  3.851249e-01
5  slope_10y_2y_bp -0.054878        0.035599  1.231785e-01
6   past_20_std_bp  0.067873        0.037904  7.335180e-02

   confidence_interval_95
0  [-0.270151, -0.137084]
1   [-0.133283, 0.002962]
2   [-0.068108, 0.068111]
3   [-0.090407, 0.046664]
4   [-0.104042, 0.040149]
5   [-0.124651, 0.014894]
6   [-0.006418, 0.142163]
```

![M6 / cell12 / original saved PNG](assets/05_M6_Statistics_Time_Series_Walkthrough_cell12_output02.png)

> Interpretation / interview mein bolne layak: Coefficients standardized by fitting sample SD; HAC intervals crossing 0 mean evidence of that conditional linear effect weak under specified inference. Not causal effects.

### Cell 14: AR, MA and ARIMA versus simple baselines

Cell ka kaam / result ka meaning: Model selection came from validation. Final test RMSE regression 5.32469 vs zero5.33826 small gain; do not replace chosen model by retrospectively best test row.

## AR, MA and ARIMA versus simple baselines

AR(1)/AR(5) and MA(1)/MA(2) fit changes. MA is a model of lagged innovations, not a rolling average of yield levels. ARIMA(1,1,1) fits levels in bp with one difference and a drift term. The orders were predeclared; no test-period order search is performed.

Parameters are frozen within each evaluation segment. Kalman **one-step predicted** states update from already observed outcomes; future observations and smoothed states are not used for earlier forecasts. Zero-change, training-mean and last-change forecasts remain visible baselines.

```python
001 | scores=pd.DataFrame(report['validation']['scores']+report['test']['scores'])
002 | display(scores[scores.category=='mean'][['stage','model','mae_bp','rmse_bp','r2_vs_zero_change','prediction_interval_95_coverage']].round(5))
003 | display(pd.DataFrame(report['selection']).T)
004 | mean_test=scores[(scores.stage=='test')&(scores.category=='mean')].sort_values('rmse_bp')
005 | fig,ax=plt.subplots(figsize=(10,4.5))
006 | ax.bar(mean_test.model,mean_test.rmse_bp,color='#2563eb')
007 | baseline=float(mean_test.loc[mean_test.model=='zero_change','rmse_bp'].iloc[0])
008 | ax.axhline(baseline,color='#dc2626',linestyle='--',label='Zero-change baseline')
009 | ax.set(ylabel='Held-out RMSE (bp)',title='All predeclared mean models on the same test dates')
010 | ax.tick_params(axis='x',rotation=25);ax.legend();plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** scores mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** mean_test mein result store karta hai: scores[(scores.stage == 'test') & (scores.category == 'mean')].sort_values: specified value(s) ke according rows order karta hai

**L005:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L006:** ax.bar: categorical/numeric heights ka vertical bar chart banata hai

**L007:** baseline mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**L008:** ax.axhline: horizontal benchmark/threshold line draw karta hai

**L009:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L010:** ax.tick_params: tick label rotation/appearance set karta hai; ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
         stage              model   mae_bp   rmse_bp  r2_vs_zero_change  \
0   validation        zero_change  6.05600   7.46083            0.00000
1   validation      training_mean  6.05631   7.46086           -0.00001
2   validation        last_change  8.69200  10.89642           -1.13301
3   validation  linear_regression  6.04751   7.44951            0.00303
4   validation                AR1  6.05719   7.46178           -0.00025
5   validation                AR5  6.06055   7.46028            0.00015
6   validation                MA1  6.05720   7.46180           -0.00026
7   validation                MA2  6.05856   7.45340            0.00199
8   validation           ARIMA111  6.05064   7.45355            0.00195
17        test        zero_change  4.21242   5.33826            0.00000
18        test      training_mean  4.21382   5.33809            0.00006
19        test        last_change  5.74749   7.35583           -0.89873
20        test  linear_regression  4.21014   5.32469            0.00508
21        test                AR1  4.21887   5.34063           -0.00089
22        test                AR5  4.21873   5.32873            0.00357
23        test                MA1  4.21924   5.34076           -0.00094
24        test                MA2  4.21502   5.32614            0.00453
25        test           ARIMA111  4.22400   5.33699            0.00048

    prediction_interval_95_coverage
0                           0.78000
1                           0.78000
2                           0.76800
3                           0.82000
4                           0.78000
5                           0.80800
6                           0.78000
7                           0.79600
8                           0.79200
17                          0.94790
18                          0.94790
19                          0.96192
20                          0.94589
21                          0.94790
22                          0.94790
23                          0.94790
24                          0.94790
25                          0.94790
```

```text
                selected_model selection_metric validation_score  \
mean         linear_regression          rmse_bp         7.449514
direction  logistic_regression         log_loss         0.691501
variance             rolling60            qlike         5.042441

                          tie_break selection_date
mean       lexicographic model name     2023-12-29
direction  lexicographic model name     2023-12-29
variance   lexicographic model name     2023-12-29
```

![M6 / cell14 / original saved PNG](assets/05_M6_Statistics_Time_Series_Walkthrough_cell14_output02.png)

> Interpretation / interview mein bolne layak: Model selection came from validation. Final test RMSE regression 5.32469 vs zero5.33826 small gain; do not replace chosen model by retrospectively best test row.

### Cell 16: Direction forecasts and calibration

Cell ka kaam / result ka meaning: Logloss/Brier lower is better, accuracy threshold-dependent. Logistic test logloss.69420 worse than baseline.69036 despite calibration plot looking near diagonal.

## Direction forecasts and calibration

Accuracy alone can mislead when up/down frequencies differ. We also report log loss, Brier score, ROC AUC, confusion counts and probability-bin calibration. The training up-rate is a baseline. AUC is undefined if an evaluation sample has only one class. Probability clipping is only machine epsilon for numerical log scoring.

```python
001 | direction=scores[scores.category=='direction']
002 | display(direction[['stage','model','log_loss','brier_score','accuracy','roc_auc']].round(5))
003 | fig,ax=plt.subplots(figsize=(7,5))
004 | ax.plot([0,1],[0,1],'--',color='gray',label='Perfect calibration reference')
005 | for r in report['test']['scores']:
006 |     if r['category']=='direction':
007 |         bins=[b for b in r['calibration_bins'] if b['count']]
008 |         ax.plot([b['mean_probability'] for b in bins],[b['observed_up_rate'] for b in bins],'o-',label=r['model'])
009 | ax.set(xlim=(0,1),ylim=(0,1),xlabel='Mean forecast probability',ylabel='Observed up frequency',title='Held-out probability calibration (bin counts in report)')
010 | ax.legend();plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** direction mein result store karta hai: scores se index/key/mask [scores.category == 'direction'] select karta hai; parent object ko yahan change nahi karta

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L005:** Har report['test']['scores'] item ko r assign karke indented body repeat karta hai

**L006:** Condition r['category'] == 'direction' true ho toh indented branch execute; otherwise else/next statement

**L007:** bins mein result store karta hai: Comprehension: b ko r['calibration_bins'] se iterate aur b['count'] filter; har retained item se b banata hai

**L008:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L009:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L010:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
         stage                model  log_loss  brier_score  accuracy  roc_auc
9   validation     training_up_rate   0.69731      0.25207   0.50800  0.50000
10  validation  logistic_regression   0.69150      0.24919   0.48000  0.53691
26        test     training_up_rate   0.69036      0.24861   0.53908  0.50000
27        test  logistic_regression   0.69420      0.25051   0.53507  0.46653
```

![M6 / cell16 / original saved PNG](assets/05_M6_Statistics_Time_Series_Walkthrough_cell16_output01.png)

> Interpretation / interview mein bolne layak: Logloss/Brier lower is better, accuracy threshold-dependent. Logistic test logloss.69420 worse than baseline.69036 despite calibration plot looking near diagonal.

### Cell 18: Rolling volatility and GARCH

Cell ka kaam / result ka meaning: Trailing20/60/252 observations trade adaptation and smoothness. GARCH persistence~.989/.991 implies slow decay; near-unit persistence makes long-run variance sensitive.

## Rolling volatility and GARCH

Rolling historical volatility is the trailing sample standard deviation of yield changes. Windows are 20, 60 and 252 observations. Annualized display uses sqrt(252), an explicit convention that does not itself justify multi-day forecasts.

GARCH(1,1) updates conditional variance as `omega + alpha*last_change² + beta*last_variance`, with zero mean and either normal or standardized Student-t innovations. Rolling variance baselines use past mean squared changes; EWMA uses decay 0.94. Parameters are fit only before each evaluation segment.

```python
001 | rolling=pd.DataFrame(tables['rolling_volatility'])
002 | fig,ax=plt.subplots(figsize=(12,4.5))
003 | for window in [20,60,252]:ax.plot(pd.to_datetime(rolling.date),rolling[f'vol_{window}_bp'],label=f'{window} observations',linewidth=1)
004 | ax.set(ylabel='Trailing standard deviation (bp)',title='Realized trailing yield-change volatility')
005 | ax.legend();plt.tight_layout();plt.show()
006 | display(pd.DataFrame([{'model':name,'parameters':fit['parameters'],'persistence':fit['persistence'],
007 |     'unconditional_variance_bp2':fit['unconditional_variance_bp2']} for name,fit in report['test']['fits'].items() if name.startswith('GARCH')]))
```

#### Line-by-line explanation

**L001:** rolling mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har [20, 60, 252] item ko window assign karke indented body repeat karta hai; ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L004:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L006:** display: already computed object ko notebook output mein render karta hai

**L007:** fit se index/key/mask ['unconditional_variance_bp2'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

#### Saved notebook outputs (not recomputed by this PDF build)

![M6 / cell18 / original saved PNG](assets/05_M6_Statistics_Time_Series_Walkthrough_cell18_output00.png)

```text
            model                                         parameters  \
0  GARCH11_normal  {'omega': 0.30434764010995125, 'alpha[1]': 0.0...
1       GARCH11_t  {'omega': 0.2577397387029289, 'alpha[1]': 0.05...

   persistence  unconditional_variance_bp2
0     0.988658                   26.832795
1     0.990670                   27.626288
```

> Interpretation / interview mein bolne layak: Trailing20/60/252 observations trade adaptation and smoothness. GARCH persistence~.989/.991 implies slow decay; near-unit persistence makes long-run variance sensitive.

### Cell 19

Cell ka kaam / result ka meaning: GARCH parameters fixed pre-test but states update using newly available past outcomes. Absolute observed change is noisy scale proxy, not true conditional SD.

```python
001 | display(scores[scores.category=='variance'][['stage','model','qlike','mse_squared_change_proxy_bp4','mean_forecast_variance_bp2','mean_squared_change_bp2']].round(4))
002 | predictions=pd.DataFrame(report['test']['predictions'])
003 | fig,ax=plt.subplots(figsize=(12,4.5))
004 | actual=predictions[(predictions.category=='variance')&(predictions.model=='rolling60')]
005 | ax.plot(pd.to_datetime(actual.target_date),actual.actual_change_bp.abs(),color='gray',alpha=.25,label='Absolute observed change (noisy proxy)')
006 | for name in ['rolling60','GARCH11_normal','GARCH11_t']:
007 |     part=predictions[(predictions.category=='variance')&(predictions.model==name)]
008 |     ax.plot(pd.to_datetime(part.target_date),np.sqrt(part.forecast),label=name,linewidth=1)
009 | ax.set(ylabel='Forecast conditional standard deviation (bp)',title='Held-out volatility forecasts; parameters fixed, states updated causally')
010 | ax.legend();plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** display: already computed object ko notebook output mein render karta hai

**L002:** predictions mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** actual mein result store karta hai: predictions se index/key/mask [(predictions.category == 'variance') & (predictions.model == 'rolling60')] select karta hai; parent object ko yahan change nahi karta

**L005:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L006:** Har ['rolling60', 'GARCH11_normal', 'GARCH11_t'] item ko name assign karke indented body repeat karta hai

**L007:** part mein result store karta hai: predictions se index/key/mask [(predictions.category == 'variance') & (predictions.model == name)] select karta hai; parent object ko yahan change nahi karta

**L008:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L009:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L010:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
         stage              model   qlike  mse_squared_change_proxy_bp4  \
11  validation  constant_variance  5.4273                     6055.8683
12  validation          rolling20  5.0802                     5467.6868
13  validation          rolling60  5.0424                     5284.4305
14  validation            EWMA094  5.0472                     5276.9548
15  validation     GARCH11_normal  5.0601                     5269.4317
16  validation          GARCH11_t  5.0568                     5263.2520
28        test  constant_variance  4.3502                     2035.5993
29        test          rolling20  4.3784                     2131.8546
30        test          rolling60  4.3271                     2043.3531
31        test            EWMA094  4.3298                     2040.0056
32        test     GARCH11_normal  4.3252                     2020.8819
33        test          GARCH11_t  4.3253                     2023.1571

    mean_forecast_variance_bp2  mean_squared_change_bp2
11                     25.3782                   55.664
12                     55.7726                   55.664
13                     56.1775                   55.664
14                     55.9868                   55.664
15                     48.6971                   55.664
16                     49.4778                   55.664
28                     27.7072                   28.497
29                     29.2099                   28.497
30                     31.4036                   28.497
31                     29.8897                   28.497
32                     29.2835                   28.497
33                     29.5272                   28.497
```

![M6 / cell19 / original saved PNG](assets/05_M6_Statistics_Time_Series_Walkthrough_cell19_output01.png)

> Interpretation / interview mein bolne layak: GARCH parameters fixed pre-test but states update using newly available past outcomes. Absolute observed change is noisy scale proxy, not true conditional SD.

### Cell 21

Cell ka kaam / result ka meaning: HAC loss improvement p=.228359 does not establish robust mean forecasting edge. Preserved limitations and selected-model table belong together in interview explanation.

QLIKE evaluates variance forecasts using squared daily changes, a noisy proxy rather than observed latent variance. Lower scores are better on the same observations. The validation-selected variance model remains selected even if another model happens to score better on the test period.

```python
001 | display(pd.DataFrame(report['heldout_findings']['selected_models']))
002 | display(pd.DataFrame([report['heldout_findings']['mean_model_squared_error_improvement_hac']]))
003 | print('Interpretation:',report['heldout_findings']['interpretation'])
004 | evidence=json.loads((PROJECT_ROOT/'artifacts/m6_statistics/verification.json').read_text())
005 | display(pd.DataFrame([{'Verification':k,'Saved default-study evidence':str(evidence[k])} for k in
006 |     ['status','numerical_benchmarks','candidate_series_per_stage','validation_forecast_rows','test_forecast_rows','all_fits_converged','archived_inputs_unchanged']]))
007 | for limitation in report['limitations']: print('-',limitation)
```

#### Line-by-line explanation

**L001:** display: already computed object ko notebook output mein render karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L004:** evidence mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L005:** display: already computed object ko notebook output mein render karta hai

**L006:** Ordered values/grouping ['status', 'numerical_benchmarks', 'candidate_series_per_stage', 'validation_forecast_rows', 'test_forecast_rows', 'all_fits_converged', 'archived_inputs_unchanged'] construct karta hai; previous multiline statement ka continued part

**L007:** Har report['limitations'] item ko limitation assign karke indented body repeat karta hai; print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
    category       selected_model selection_metric  validation_score  \
0       mean    linear_regression          rmse_bp          7.449514
1  direction  logistic_regression         log_loss          0.691501
2   variance            rolling60            qlike          5.042441

                  tie_break selection_date     status  test_score  \
0  lexicographic model name     2023-12-29  evaluated    5.324693
1  lexicographic model name     2023-12-29  evaluated    0.694204
2  lexicographic model name     2023-12-29  evaluated    4.327104

      baseline_model  baseline_test_score  improves_baseline_on_test
0        zero_change             5.338258                       True
1   training_up_rate             0.690358                      False
2  constant_variance             4.350197                       True
```

```text
                  null      mean  hac_standard_error  z_statistic   p_value  \
0  population mean = 0  0.144636             0.12007     1.204596  0.228359

  confidence_interval_95  hac_lags  \
0   [-0.090697, 0.37997]         5

                                      interpretation
0  Asymptotic Newey-West inference; stationarity/...
```

```text
Interpretation: Selection frozen before test. Test model rankings are descriptive; no retuning or claim of tradable alpha. Positive loss difference favors the selected mean model.
```

```text
                 Verification Saved default-study evidence
0                      status                       passed
1        numerical_benchmarks                           19
2  candidate_series_per_stage                           17
3    validation_forecast_rows                         4250
4          test_forecast_rows                         8483
5          all_fits_converged                         True
6   archived_inputs_unchanged                         True
```

```text
- Observed publication intervals can span weekends/holidays; no fixed-calendar-day horizon claim.
- Selected archived vintages are not point-in-time revision history; chronological splits do not remove revision bias.
- One tenor/one-step targets; results do not establish causality, trading profitability or universal stationarity.
- ARIMA/linear prediction intervals assume model innovation behavior and omit full model-selection/parameter uncertainty.
- GARCH uses zero-mean normal or standardized Student-t innovations; regime breaks can invalidate estimates.
- Squared daily change is a noisy volatility proxy; diagnostics are exploratory and p-values are not multiple-testing adjusted.
- Annualized rolling volatility uses sqrt(252) only as an explicit display convention, not a multi-day forecast.
```

> Interpretation / interview mein bolne layak: HAC loss improvement p=.228359 does not establish robust mean forecasting edge. Preserved limitations and selected-model table belong together in interview explanation.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### make_features

> Algorithm ko samjho: Forecast target row i uses lagged prior changes/level/slope/trailing 20 SD from available origin. Source index continuity checks avoid bridging missing observations. Features and target date metadata separate; label not included among predictors.

Source: [src/fi_platform/timeseries/data.py#L44](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/timeseries/data.py#L44). Exact source lines 44-62.

```python
0044 | def make_features(panel,start,end,feature_contract='raw-v1'):
0045 |     if not start<=end:raise ValueError('Study dates must be ordered')
0046 |     keys=list(panel.keys)
0047 |     if 10. not in keys or 2. not in keys:raise ValueError('Study requires 10Y and 2Y observations')
0048 |     j,k=keys.index(10.),keys.index(2.);changes=np.diff(panel.levels[:,j])*10000
0049 |     dates=[];origins=[];x=[];y=[];levels=[];indices=[];missing=[]
0050 |     for i,d in enumerate(panel.dates):
0051 |         if not start<=d<=end:continue
0052 |         # Target is observed at i; every input uses information available at i-1.
0053 |         if i<21 or not np.isfinite(panel.levels[i-21:i+1]).all():
0054 |             missing.append(str(d));continue
0055 |         past=changes[i-21:i-1]
0056 |         x.append([changes[i-2],changes[i-3],changes[i-6],panel.levels[i-1,j]*10000,
0057 |             (panel.levels[i-1,j]-panel.levels[i-1,k])*10000,np.std(past,ddof=1)])
0058 |         y.append(changes[i-1]);levels.append(panel.levels[i,j]*10000)
0059 |         dates.append(d);origins.append(panel.dates[i-1]);indices.append(i)
0060 |     if missing:raise ValueError(f'Study crosses insufficient/missing feature or target history: {missing[:5]}; no filling or gap compression')
0061 |     if len(dates)<40:raise ValueError('Study requires at least 40 target observations')
0062 |     return ForecastData(tuple(dates),tuple(origins),canonical_features(x,feature_contract),np.asarray(y),np.asarray(levels),np.asarray(indices),feature_contract=feature_contract)
```

**Source L44:** Function make_features(panel, start, end, feature_contract='raw-v1') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L45:** Condition not start <= end true ho toh indented branch execute; otherwise else/next statement; ValueError('Study dates must be ordered') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L46:** keys mein result store karta hai: list: iterable ko list banata hai

**Source L47:** Condition 10.0 not in keys or 2.0 not in keys true ho toh indented branch execute; otherwise else/next statement; ValueError('Study requires 10Y and 2Y observations') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L48:** (j, k) mein result store karta hai: Ordered values/grouping (keys.index(10.0), keys.index(2.0)) construct karta hai; changes mein result store karta hai: np.diff(panel.levels[:, j]) aur 10000 par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L49:** dates mein result store karta hai: Ordered values/grouping [] construct karta hai; origins mein result store karta hai: Ordered values/grouping [] construct karta hai; x mein result store karta hai: Ordered values/grouping [] construct karta hai; y mein result store karta hai: Ordered values/grouping [] construct karta hai; levels mein result store karta hai: Ordered values/grouping [] construct karta hai; indices mein result store karta hai: Ordered values/grouping [] construct karta hai; missing mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L50:** Har enumerate(panel.dates) item ko (i, d) assign karke indented body repeat karta hai

**Source L51:** Condition not start <= d <= end true ho toh indented branch execute; otherwise else/next statement; Current loop iteration ke remaining statements skip; next item par jaata hai

**Source L52:** Comment: Target is observed at i; every input uses information available at i-1.. Yeh explanation hai, executable statement nahi

**Source L53:** Condition i < 21 or not np.isfinite(panel.levels[i - 21:i + 1]).all() true ho toh indented branch execute; otherwise else/next statement

**Source L54:** missing.append: one item list mein add karta hai; Current loop iteration ke remaining statements skip; next item par jaata hai

**Source L55:** past mein result store karta hai: changes se index/key/mask [i - 21:i - 1] select karta hai; parent object ko yahan change nahi karta

**Source L56:** x.append: one item list mein add karta hai

**Source L57:** Argument ddof: literal value 1 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L58:** y.append: one item list mein add karta hai; levels.append: one item list mein add karta hai

**Source L59:** dates.append: one item list mein add karta hai; origins.append: one item list mein add karta hai; indices.append: one item list mein add karta hai

**Source L60:** Condition missing true ho toh indented branch execute; otherwise else/next statement; ValueError(f'Study crosses insufficient/missing feature or target history: {missing[:5]}; no filling or gap compression') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L61:** Condition len(dates) < 40 true ho toh indented branch execute; otherwise else/next statement; ValueError('Study requires at least 40 target observations') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L62:** Caller ko return deta hai: ForecastData ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

### split_masks

> Algorithm ko samjho: Date cutoffs ordered and nonoverlapping; train/validation/test masks based on target dates. Each split needs sufficient observations. This fixed-split helper alone is not multi-fold walk-forward.

Source: [src/fi_platform/timeseries/data.py#L65](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/timeseries/data.py#L65). Exact source lines 65-73.

```python
0065 | def split_masks(data,train_end,validation_end,test_end):
0066 |     if not data.dates[0]<train_end<validation_end<test_end:raise ValueError('Require ordered nonoverlapping train/validation/test dates')
0067 |     if test_end>data.dates[-1]:raise ValueError('Test end exceeds available observations')
0068 |     dates=np.array(data.dates,dtype=object)
0069 |     masks={'train':dates<=train_end,'validation':(dates>train_end)&(dates<=validation_end),
0070 |         'test':(dates>validation_end)&(dates<=test_end)}
0071 |     if masks['train'].sum()<100 or any(masks[s].sum()<20 for s in ('validation','test')):
0072 |         raise ValueError('Need >=100 train and >=20 validation/test targets')
0073 |     return masks
```

**Source L65:** Function split_masks(data, train_end, validation_end, test_end) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L66:** Condition not data.dates[0] < train_end < validation_end < test_end true ho toh indented branch execute; otherwise else/next statement; ValueError('Require ordered nonoverlapping train/validation/test dates') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L67:** Condition test_end > data.dates[-1] true ho toh indented branch execute; otherwise else/next statement; ValueError('Test end exceeds available observations') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L68:** dates mein result store karta hai: np.array: values ko numerical array banata hai

**Source L69:** masks mein result store karta hai: Named fields ka dictionary banata hai: 'train', 'validation', 'test'

**Source L70:** dates > validation_end aur dates <= test_end par element-wise AND operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L71:** Condition masks['train'].sum() < 100 or any((masks[s].sum() < 20 for s in ('validation', 'test'))) true ho toh indented branch execute; otherwise else/next statement

**Source L72:** ValueError('Need >=100 train and >=20 validation/test targets') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L73:** Caller ko return deta hai: existing variable masks ki value reuse karta hai; new model fitting imply nahi hoti

### garch_recursion

> Algorithm ko samjho: Forecast h first from prior variance/observed residual; score current squared innovation only after prediction available. Update omega+alpha*epsilon^2+beta*h recursively. Fixed parameters with causal state update avoids future target leakage.

Source: [src/fi_platform/timeseries/models.py#L66](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/timeseries/models.py#L66). Exact source lines 66-76.

```python
0066 | def garch_recursion(omega,alpha,beta,last_residual,last_variance,future):
0067 |     future=np.asarray(future,dtype=float)
0068 |     if future.ndim!=1 or not len(future) or not np.isfinite(future).all():raise ValueError('Finite future observations required')
0069 |     if not np.isfinite([omega,alpha,beta,last_residual,last_variance]).all() or omega<=0 or min(alpha,beta)<0 or alpha+beta>1+1e-7 or last_variance<=0:
0070 |         raise ValueError('Invalid GARCH state/parameters')
0071 |     predictions=[];residual=float(last_residual);variance=float(last_variance)
0072 |     for observed in future:
0073 |         variance=omega+alpha*residual**2+beta*variance
0074 |         if not np.isfinite(variance) or variance<=0:raise ValueError('GARCH variance overflow')
0075 |         predictions.append(variance);residual=float(observed)
0076 |     return np.asarray(predictions)
```

**Source L66:** Function garch_recursion(omega, alpha, beta, last_residual, last_variance, future) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L67:** future mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L68:** Condition future.ndim != 1 or not len(future) or (not np.isfinite(future).all()) true ho toh indented branch execute; otherwise else/next statement; ValueError('Finite future observations required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L69:** Condition not np.isfinite([omega, alpha, beta, last_residual, last_variance]).all() or omega <= 0 or min(alpha, beta) < 0 or (alpha + beta > 1 + 1e-07) or (last_variance <= 0) true ho toh indented branch execute; otherwise else/next statement

**Source L70:** ValueError('Invalid GARCH state/parameters') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L71:** predictions mein result store karta hai: Ordered values/grouping [] construct karta hai; residual mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; variance mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L72:** Har future item ko observed assign karke indented body repeat karta hai

**Source L73:** variance mein result store karta hai: omega + alpha * residual ** 2 aur beta * variance par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L74:** Condition not np.isfinite(variance) or variance <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('GARCH variance overflow') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L75:** predictions.append: one item list mein add karta hai; residual mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L76:** Caller ko return deta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

### fit_regression

> Algorithm ko samjho: Fit-sample mean/scale computed once; intercept and standardised predictors enter linear/logistic likelihood. HAC covariance for mean model adjusts declared serial dependence. Predicted test features must reuse fitted scale; no test normalisation refit.

Source: [src/fi_platform/timeseries/regression.py#L32](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/timeseries/regression.py#L32). Exact source lines 32-60.

```python
0032 | def fit_regression(features,target,names,kind='linear',hac_lags=5):
0033 |     x=matrix(features,'Regression features',20);y=np.asarray(target,dtype=float);integer(hac_lags,'HAC lags',0)
0034 |     if y.shape!=(len(x),) or not np.isfinite(y).all() or len(names)!=x.shape[1]:raise ValueError('Invalid target/features')
0035 |     if len(x)<=x.shape[1]+2 or hac_lags>=len(x):raise ValueError('Insufficient regression degrees of freedom')
0036 |     center=x.mean(axis=0);scale=x.std(axis=0,ddof=0)
0037 |     if np.any(scale<=np.finfo(float).eps):raise ValueError('Constant feature cannot be standardized')
0038 |     design=np.column_stack([np.ones(len(x)),(x-center)/scale])
0039 |     if np.linalg.matrix_rank(design)<design.shape[1]:raise ValueError('Rank-deficient regression design')
0040 |     with warnings.catch_warnings(record=True) as captured:
0041 |         warnings.simplefilter('always')
0042 |         if kind=='linear':result=sm.OLS(y,design).fit(cov_type='HAC',cov_kwds={'maxlags':hac_lags},use_t=False)
0043 |         elif kind=='logistic':
0044 |             if not np.isin(y,[0,1]).all() or len(np.unique(y))!=2:raise ValueError('Logistic target needs both binary classes')
0045 |             result=sm.Logit(y,design).fit(disp=False,maxiter=200,cov_type='HAC',cov_kwds={'maxlags':hac_lags})
0046 |             if not result.mle_retvals.get('converged',False):raise ValueError('Logistic fit did not converge')
0047 |         else:raise ValueError('Regression kind must be linear or logistic')
0048 |     if any(issubclass(w.category,(PerfectSeparationWarning,ConvergenceWarning)) for w in captured):
0049 |         raise ValueError('Regression separation/convergence warning; fit not accepted')
0050 |     if (not np.isfinite(result.params).all() or not np.isfinite(result.cov_params()).all()
0051 |         or not np.isfinite(result.bse).all() or not np.isfinite(result.pvalues).all()):
0052 |         raise ValueError('Nonfinite regression fit or inference')
0053 |     terms=('intercept',)+tuple(names);ci=result.conf_int(alpha=.05)
0054 |     metadata={'kind':kind,'training_observations':len(y),'scaler_center':center.tolist(),'scaler_scale':scale.tolist(),
0055 |         'covariance':'HAC Newey-West','hac_lags':hac_lags,'converged':True,'warnings':[str(w.message) for w in captured],
0056 |         'coefficients':[{'term':name,'estimate':float(result.params[i]),'standard_error':float(result.bse[i]),
0057 |             'p_value':float(result.pvalues[i]),'confidence_interval_95':ci[i].tolist()} for i,name in enumerate(terms)],
0058 |         'coefficient_units':'Target bp per training SD of feature' if kind=='linear' else 'Log-odds per training SD of feature',
0059 |         'interpretation':'Conditional associations, not causal effects; HAC asymptotic inference and exploratory multiple testing.'}
0060 |     return RegressionFit(kind,tuple(names),center,scale,result,metadata)
```

**Source L32:** Function fit_regression(features, target, names, kind='linear', hac_lags=5) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L33:** x mein result store karta hai: matrix ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; y mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai; integer ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L34:** Condition y.shape != (len(x),) or not np.isfinite(y).all() or len(names) != x.shape[1] true ho toh indented branch execute; otherwise else/next statement; ValueError('Invalid target/features') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L35:** Condition len(x) <= x.shape[1] + 2 or hac_lags >= len(x) true ho toh indented branch execute; otherwise else/next statement; ValueError('Insufficient regression degrees of freedom') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L36:** center mein result store karta hai: x.mean: arithmetic average leta hai; scale mein result store karta hai: x.std: sample standard deviation given ddof ke saath calculate karta hai

**Source L37:** Condition np.any(scale <= np.finfo(float).eps) true ho toh indented branch execute; otherwise else/next statement; ValueError('Constant feature cannot be standardized') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L38:** design mein result store karta hai: np.column_stack numerical operation evaluate karta hai; inputs [np.ones(len(x)), (x - center) / scale] hain

**Source L39:** Condition np.linalg.matrix_rank(design) < design.shape[1] true ho toh indented branch execute; otherwise else/next statement; ValueError('Rank-deficient regression design') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L40:** Context-managed resource: warnings.catch_warnings(record=True) as captured; exit/error par context cleanup semantics apply

**Source L41:** warnings.simplefilter ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L42:** Condition kind == 'linear' true ho toh indented branch execute; otherwise else/next statement; result mein result store karta hai: sm.OLS(y, design).fit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L43:** Condition kind == 'logistic' true ho toh indented branch execute; otherwise else/next statement

**Source L44:** Condition not np.isin(y, [0, 1]).all() or len(np.unique(y)) != 2 true ho toh indented branch execute; otherwise else/next statement; ValueError('Logistic target needs both binary classes') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L45:** result mein result store karta hai: sm.Logit(y, design).fit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L46:** Condition not result.mle_retvals.get('converged', False) true ho toh indented branch execute; otherwise else/next statement; ValueError('Logistic fit did not converge') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L47:** ValueError('Regression kind must be linear or logistic') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L48:** Condition any((issubclass(w.category, (PerfectSeparationWarning, ConvergenceWarning)) for w in captured)) true ho toh indented branch execute; otherwise else/next statement

**Source L49:** ValueError('Regression separation/convergence warning; fit not accepted') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L50:** Condition not np.isfinite(result.params).all() or not np.isfinite(result.cov_params()).all() or (not np.isfinite(result.bse).all()) or (not np.isfinite(result.pvalues).all()) true ho toh indented branch execute; otherwise else/next statement

**Source L51:** not np.isfinite(result.pvalues).all() unary operation; ~ boolean mask invert, - sign reverse, not logical negation hota hai; previous multiline statement ka continued part

**Source L52:** ValueError('Nonfinite regression fit or inference') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L53:** terms mein result store karta hai: ('intercept',) aur tuple(names) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain; ci mein result store karta hai: result.conf_int ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L54:** metadata mein result store karta hai: Named fields ka dictionary banata hai: 'kind', 'training_observations', 'scaler_center', 'scaler_scale', 'covariance', 'hac_lags', 'converged', 'warnings', 'coefficients', 'coefficient_units', 'interpretation'

**Source L55:** Comprehension: w ko captured se iterate; har retained item se str(w.message) banata hai; previous multiline statement ka continued part

**Source L56:** Comprehension: (i, name) ko enumerate(terms) se iterate; har retained item se {'term': name, 'estimate': float(result.params[i]), 'standard_error': float(result.bse[i]), 'p_value': float(result.pvalues[i]), 'confidence_interval_95': ci[i].tolist()} banata hai; previous multiline statement ka continued part

**Source L57:** literal value 'confidence_interval_95' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L58:** kind == 'linear' true ho toh 'Target bp per training SD of feature', otherwise 'Log-odds per training SD of feature' choose karta hai; previous multiline statement ka continued part

**Source L59:** literal value 'Conditional associations, not causal effects; HAC asymptotic inference and exploratory multiple testing.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L60:** Caller ko return deta hai: RegressionFit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

### predict_arima

> Algorithm ko samjho: One-step forecast from prefit state before observing target; then append available actual observation without parameter refit. This is sequential filtering, not training optimizer on future outcomes. Retained exceptions must not be disguised as baseline predictions.

Source: [src/fi_platform/timeseries/models.py#L30](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/timeseries/models.py#L30). Exact source lines 30-44.

```python
0030 | def predict_arima(result,training,future):
0031 |     train=np.asarray(training,dtype=float);future=np.asarray(future,dtype=float)
0032 |     if train.ndim!=1 or future.ndim!=1 or not len(future) or not np.isfinite(np.r_[train,future]).all():raise ValueError('Invalid sequential observations')
0033 |     if len(train)!=result.nobs or not np.array_equal(np.asarray(result.model.endog).reshape(-1),train):
0034 |         raise ValueError('Training values must match fitted ARIMA history')
0035 |     # Kalman one-step predicted state uses only earlier observations. No smoother
0036 |     # or parameter refit on the evaluation data; prefix-invariance tests enforce this.
0037 |     model=ARIMA(np.r_[train,future],order=result.model.order,trend=result.model.trend,
0038 |         enforce_stationarity=True,enforce_invertibility=True)
0039 |     filtered=model.filter(result.params)
0040 |     prediction=filtered.get_prediction(start=len(train),end=len(train)+len(future)-1,information_set='predicted')
0041 |     mean=np.asarray(prediction.predicted_mean,dtype=float);variance=np.asarray(prediction.var_pred_mean,dtype=float)
0042 |     if not np.isfinite(mean).all() or not np.isfinite(variance).all() or np.any(variance<=0):raise ValueError('Invalid ARIMA forecast')
0043 |     if result.model.order[1]:mean=mean-np.r_[train[-1],future[:-1]]
0044 |     return mean,variance
```

**Source L30:** Function predict_arima(result, training, future) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L31:** train mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai; future mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L32:** Condition train.ndim != 1 or future.ndim != 1 or (not len(future)) or (not np.isfinite(np.r_[train, future]).all()) true ho toh indented branch execute; otherwise else/next statement; ValueError('Invalid sequential observations') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L33:** Condition len(train) != result.nobs or not np.array_equal(np.asarray(result.model.endog).reshape(-1), train) true ho toh indented branch execute; otherwise else/next statement

**Source L34:** ValueError('Training values must match fitted ARIMA history') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L35:** Comment: Kalman one-step predicted state uses only earlier observations. No smoother. Yeh explanation hai, executable statement nahi

**Source L36:** Comment: or parameter refit on the evaluation data; prefix-invariance tests enforce this.. Yeh explanation hai, executable statement nahi

**Source L37:** model mein result store karta hai: ARIMA ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L38:** Argument enforce_stationarity: literal value True set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument enforce_invertibility: literal value True set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L39:** filtered mein result store karta hai: model.filter ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L40:** prediction mein result store karta hai: filtered.get_prediction ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L41:** mean mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai; variance mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L42:** Condition not np.isfinite(mean).all() or not np.isfinite(variance).all() or np.any(variance <= 0) true ho toh indented branch execute; otherwise else/next statement; ValueError('Invalid ARIMA forecast') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L43:** Condition result.model.order[1] true ho toh indented branch execute; otherwise else/next statement; mean mein result store karta hai: mean aur np.r_[train[-1], future[:-1]] par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L44:** Caller ko return deta hai: Ordered values/grouping (mean, variance) construct karta hai

## 7. Interview questions aur suggested answers

### 1. High R-squared kyun target nahi?

Persistent levels predict karna easy-looking ho sakta hai. Financial target, baseline, leakage controls aur held-out loss matter karte hain.

### 2. Stationary prove ki?

Finite sample hypothesis-test evidence diya; failure to reject proof nahi.

### 3. ARIMA test state update leakage?

Next forecast banne se pehle available past observed outcome se state update allowed; current target read before prediction forbidden.

### 4. Low RMSE improvement significant?

Paired error differences aur dependence-adjusted uncertainty dekhenge; small numerical gain alone robust edge nahi.

### 5. Forecast volatility realised volatility hai?

Conditional forecast aur single realised squared change different random quantities hain; proxy noise explicitly retain hai.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: ADF aur KPSS nulls likho.

Pehle khud solve karo. Checkpoint: Unit root versus stationarity; p-value comparison null-specific karo.

### Exercise 2: Past20 standard deviation mein current target include karoge?

Pehle khud solve karo. Checkpoint: Nahi. Forecast-origin information only; source make_features indexing inspect karo.

### Exercise 3: RMSE5.324693 se 5.338258 gain percentage?

Pehle khud solve karo. Checkpoint: Approximately0.254%; economically/trading significant bolne ke liye costs and prospective evidence missing hain.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 05_M6_Statistics_Time_Series_Walkthrough.ipynb --minimum-plots 8 --output-dir .tmp/learning-rerun-m6
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/m6_statistics_time_series.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m6_statistics_time_series.md)

[artifacts/m6_statistics/verification.json](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/m6_statistics/verification.json)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
