# M5 | Loss distributions, VaR, Expected Shortfall aur backtesting

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [04_M5_Market_Risk_Walkthrough.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/04_M5_Market_Risk_Walkthrough.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

M4 deterministic shock ka answer deta tha. M5 many shocks ki distribution se tail loss summarize karta hai. Historical full repricing, Gaussian delta-normal aur Gaussian full-repricing Monte Carlo alag approximations compare karte hain. Public Treasury par changes ko zero-rate proxy shocks mapping explicitly labelled hai.

Portfolio valuation date frozen hai: yeh risk-only replay hai, carry, cash settlements, aging, position changes ya real trading returns nahi. Scenario loss positive convention use hoti hai; gains negative losses hain.

## 2. Input se output tak flow

Selected history -> contiguous tenor changes -> lagged lookback -> correlated shocks -> position repricing -> aggregate loss -> VaR/ES + tail attribution -> next-observation exception tests.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### VaR

Confidence alpha par loss distribution ka quantile. Maximum possible loss nahi; horizon, currency aur calibration window saath batana zaroori.

### ES

Worst 1-alpha probability mass ka average loss. Fractional boundary/ties ko weight karke exactly selected tail mass integrate hota hai.

### Aggregation

Same shock har position par apply karke P&L add karte hain, phir portfolio quantile. Individual VaRs directly sum karna dependence ignore karta hai.

### Gaussian model

Mean horizon h se, covariance h se scale hoti hai under iid increments. Square-root time scaling universal rule nahi.

### Backtest

Calibration uses preceding observations only. Realized next shock se exception indicator banta hai. Kupiec rate, Christoffersen clustering investigate karte hain.

### Stress

Historical endpoint or hypothetical vector ka full repricing, assigned probability ke bina. A crisis-rate proxy full liquidity/credit crisis nahi.

## 4. Actual recorded results: kya conclude kar sakte hain

Saved rolling study: 248 forecast dates; historical 95% model mein 12 exceptions vs12.4 expected, 99% mein 1 vs2.48 expected. High p-value especially sparse99% tail mein proof of correctness nahi.

Eight explicit stress scenarios retained hain. Parallel down100bp synthetic portfolio loss16,811.05; parallel up200bp gain 28,660.46. Signed hedge composition sign explain karti hai.

Separate exact zero-bond benchmark VaR 28,089.10086 and ES32,090.90982 ke against MC seed/sample comparisons hain; individual seed error monotonic decrease zaroori nahi.

Saved verification has 207 scenario comparisons,12 MC analytic cases and 1488 model/confidence forecast rows. Yeh unit-test total se different evidence counts hain.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: M5: Market risk, loss tails and honest backtesting

Cell ka kaam / result ka meaning: Import market-risk service from project and configure plots; calculation uses archived inputs, not fresh network data.

# M5: Market risk, loss tails and honest backtesting

**Question:** portfolio ko kitna loss ho sakta hai, kis confidence/horizon par, aur past forecasts kitni baar fail hue?

This notebook runs Historical, Parametric and Monte Carlo VaR/Expected Shortfall, stress replay and rolling backtests. The instruments/base curves are synthetic. Audited public Treasury **par-yield changes** are explicitly mapped to **zero-rate proxy shocks**. This is a research illustration, not calibrated swap-market or actual trading P&L.

Saved outputs are readable immediately. Edit the controls and Restart Kernel / Run All to recalculate. See `docs/m5_market_risk.md` for formulas, dates, assumptions and acceptance evidence.

```python
001 | from pathlib import Path
002 | import sys,json
003 | PROJECT_ROOT=Path.cwd()
004 | if not (PROJECT_ROOT/'src/fi_platform').exists(): PROJECT_ROOT=PROJECT_ROOT.parent
005 | assert (PROJECT_ROOT/'src/fi_platform').exists(), 'Set PROJECT_ROOT to the extracted project folder'
006 | sys.path.insert(0,str(PROJECT_ROOT/'src'))
007 | import numpy as np
008 | import pandas as pd
009 | import matplotlib.pyplot as plt
010 | from IPython.display import display
011 | from fi_platform.market_risk.service import market_request
012 | plt.style.use('seaborn-v0_8-whitegrid')
013 | pd.set_option('display.max_columns',14)
014 | print('M5 engine loaded. No network download or database write is needed.')
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** sys, json import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** PROJECT_ROOT mein result store karta hai: Path.cwd: current notebook/process directory leta hai

**L004:** Condition not (PROJECT_ROOT / 'src/fi_platform').exists() true ho toh indented branch execute; otherwise else/next statement; PROJECT_ROOT mein result store karta hai: PROJECT_ROOT ka attribute parent read karta hai

**L005:** Condition (PROJECT_ROOT / 'src/fi_platform').exists() true hona required hai; false par AssertionError se cell/check stop hota hai. Message: 'Set PROJECT_ROOT to the extracted project folder'

**L006:** sys.path.insert: specified index par item insert karta hai

**L007:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L008:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L009:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L010:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L011:** fi_platform.market_risk.service se market_request import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L012:** plt.style.use: plot appearance preset set karta hai

**L013:** pd.set_option: table display setting configure karta hai

**L014:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
M5 engine loaded. No network download or database write is needed.
```

> Interpretation / interview mein bolne layak: Import market-risk service from project and configure plots; calculation uses archived inputs, not fresh network data.

### Cell 4: Controls and what is being forecast

Cell ka kaam / result ka meaning: Lookback 250,confidence 95/99%,horizons 1/10 and seeds specify experiment. Static calibration and rolling backtests have their own simulation budgets; no hidden horizon convention.

## Controls and what is being forecast

Loss is positive; a gain is a negative loss. VaR is a loss quantile, **not maximum possible loss**. ES averages the worst tail mass beyond that confidence level, sharing ties and fractional boundary observations correctly.

One horizon step is one interval between expected publication observations, including intervening weekends/holidays. Historical h-step shocks use actual overlapping h-step changes. Gaussian models assume iid daily changes and scale the mean by h and covariance by h. Every scenario freezes valuation date, positions, accrued interest and known fixings: there is no carry, aging or cash settlement P&L.

```python
001 | LOOKBACK=250
002 | CONFIDENCES=[0.95,0.99]
003 | DISPLAY_CONFIDENCE=0.99
004 | HORIZONS=[1,10]
005 | SIMULATIONS=20000
006 | SEED=20261115
007 | ROLLING_SIMULATIONS=4000
008 | BACKTEST_END='2025-12-31'
009 | assert DISPLAY_CONFIDENCE in CONFIDENCES and 1 in HORIZONS
010 | request=json.loads((PROJECT_ROOT/'config/market_risk/study.json').read_text())
011 | request.update(lookback=LOOKBACK,confidences=CONFIDENCES,horizons=HORIZONS,simulations=SIMULATIONS,seed=SEED)
012 | request['backtest'].update(end=BACKTEST_END,simulations=ROLLING_SIMULATIONS)
013 | report,distribution=market_request(request,PROJECT_ROOT/'config/market_risk')
014 | print('Frozen valuation date:',report['valuation_date'],'| Currency:',report['currency'])
015 | print('Static calibration window:',report['calibration_window'])
016 | print('Rolling forecast dates:',report['backtest']['forecast_count'])
```

#### Line-by-line explanation

**L001:** LOOKBACK mein result store karta hai: literal value 250 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** CONFIDENCES mein result store karta hai: Ordered values/grouping [0.95, 0.99] construct karta hai

**L003:** DISPLAY_CONFIDENCE mein result store karta hai: literal value 0.99 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L004:** HORIZONS mein result store karta hai: Ordered values/grouping [1, 10] construct karta hai

**L005:** SIMULATIONS mein result store karta hai: literal value 20000 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L006:** SEED mein result store karta hai: literal value 20261115 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L007:** ROLLING_SIMULATIONS mein result store karta hai: literal value 4000 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L008:** BACKTEST_END mein result store karta hai: literal value '2025-12-31' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L009:** Condition DISPLAY_CONFIDENCE in CONFIDENCES and 1 in HORIZONS true hona required hai; false par AssertionError se cell/check stop hota hai

**L010:** request mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L011:** request.update: named entries supplied values se update karta hai

**L012:** request['backtest'].update: named entries supplied values se update karta hai

**L013:** (report, distribution) mein result store karta hai: market_request: lagged history se VaR/ES, stress and backtest study calculate karta hai

**L014:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L015:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L016:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
Frozen valuation date: 2025-01-02 | Currency: USD
Static calibration window: {'start': '2024-01-02', 'end': '2025-01-02', 'observations': 250}
Rolling forecast dates: 248
```

> Interpretation / interview mein bolne layak: Lookback 250,confidence 95/99%,horizons 1/10 and seeds specify experiment. Static calibration and rolling backtests have their own simulation budgets; no hidden horizon convention.

### Cell 5

Cell ka kaam / result ka meaning: Provenance identifies source date coverage, incomplete vector and par-change-to-zero-shock proxy. Missing vector is not interpolated/bridged merely to maintain continuous returns.

```python
001 | display(pd.DataFrame(report['portfolio_positions']))
002 | provenance=report['history_provenance']
003 | display(pd.DataFrame([{'Item':k,'Value':str(provenance[k])} for k in
004 |     ['first_date','last_date','date_rows','complete_vectors','incomplete_dates','factor_mapping','vintage_limit']]))
005 | print('One incomplete vector is retained as a gap, never filled or bridged.')
006 | print('Historical stresses use dates before the frozen valuation date; static forecasts use no later observations.')
```

#### Line-by-line explanation

**L001:** display: already computed object ko notebook output mein render karta hai

**L002:** provenance mein result store karta hai: report se index/key/mask ['history_provenance'] select karta hai; parent object ko yahan change nahi karta

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** Ordered values/grouping ['first_date', 'last_date', 'date_rows', 'complete_vectors', 'incomplete_dates', 'factor_mapping', 'vintage_limit'] construct karta hai; previous multiline statement ka continued part

**L005:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L006:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
              name         value
0    fixed_bond_1m  1.065154e+06
1    payer_swap_1m  3.113255e+04
2  short_zero_250k -1.761382e+05
```

```text
               Item                                              Value
0        first_date                                         2010-01-04
1         last_date                                         2025-12-31
2         date_rows                                               4002
3  complete_vectors                                               4001
4  incomplete_dates                                     ['2010-10-11']
5    factor_mapping  Treasury par-yield changes applied as joint ad...
6     vintage_limit  Archived selected vintages, not a point-in-tim...
```

```text
One incomplete vector is retained as a gap, never filled or bridged.
Historical stresses use dates before the frozen valuation date; static forecasts use no later observations.
```

> Interpretation / interview mein bolne layak: Provenance identifies source date coverage, incomplete vector and par-change-to-zero-shock proxy. Missing vector is not interpolated/bridged merely to maintain continuous returns.

### Cell 7: Three models, with two different approximations

Cell ka kaam / result ka meaning: Compare methods within same confidence/horizon. Historical and MC full reprice; parametric delta-normal adds pricing linearization. A lower VaR does not imply better calibration.

## Three models, with two different approximations

**Historical:** replay observed multi-tenor changes, retaining their observed dependence; reprice the portfolio fully.

**Parametric:** estimate covariance, assume Gaussian changes and approximate P&L with current factor deltas. Default daily mean is explicitly zero.

**Monte Carlo:** draw correlated Gaussian changes using a fixed seed and reprice the portfolio fully. It retains nonlinear instrument response but still assumes a Gaussian factor distribution. More simulations reduce sampling noise; they do not fix an incorrect distribution assumption.

```python
001 | models=[m for f in report['forecasts'] for m in f['models']]
002 | comparison=pd.DataFrame([{k:m[k] for k in ['method','confidence','horizon_observations','var','expected_shortfall']} for m in models])
003 | display(comparison.round(2))
004 | selected=comparison[comparison.confidence==DISPLAY_CONFIDENCE]
005 | fig,axes=plt.subplots(1,len(HORIZONS),figsize=(12,4),squeeze=False)
006 | for ax,h in zip(axes[0],HORIZONS):
007 |     selected[selected.horizon_observations==h].set_index('method')[['var','expected_shortfall']].plot.bar(ax=ax)
008 |     ax.set(title=f'{DISPLAY_CONFIDENCE:.0%} risk, {h} observation interval(s)',ylabel='USD loss',xlabel='')
009 |     ax.tick_params(axis='x',rotation=15)
010 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** models mein result store karta hai: Comprehension: f ko report['forecasts'] se iterate; m ko f['models'] se iterate; har retained item se m banata hai

**L002:** comparison mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** selected mein result store karta hai: comparison se index/key/mask [comparison.confidence == DISPLAY_CONFIDENCE] select karta hai; parent object ko yahan change nahi karta

**L005:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L006:** Har zip(axes[0], HORIZONS) item ko (ax, h) assign karke indented body repeat karta hai

**L007:** selected[selected.horizon_observations == h].set_index('method')[['var', 'expected_shortfall']].plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L008:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L009:** ax.tick_params: tick label rotation/appearance set karta hai

**L010:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
         method  confidence  horizon_observations      var  expected_shortfall
0    historical        0.95                     1  1296.23             1697.43
1   monte_carlo        0.95                     1  1522.64             1916.45
2    parametric        0.95                     1  1532.84             1922.24
3    historical        0.99                     1  1991.46             2510.98
4   monte_carlo        0.99                     1  2169.22             2491.88
5    parametric        0.99                     1  2167.92             2483.71
6    historical        0.95                    10  4438.48             5358.12
7   monte_carlo        0.95                    10  4901.42             6130.30
8    parametric        0.95                    10  4847.26             6078.66
9    historical        0.99                    10  5592.77             7179.02
10  monte_carlo        0.99                    10  6824.36             7899.53
11   parametric        0.99                    10  6855.58             7854.19
```

![M5 / cell7 / original saved PNG](assets/04_M5_Market_Risk_Walkthrough_cell07_output01.png)

> Interpretation / interview mein bolne layak: Compare methods within same confidence/horizon. Historical and MC full reprice; parametric delta-normal adds pricing linearization. A lower VaR does not imply better calibration.

### Cell 8

Cell ka kaam / result ka meaning: Density shows central shape and tail thresholds. Sparse tail count warns that 99% historical estimate may rely on very few effective observations.

```python
001 | losses=pd.DataFrame(distribution)
002 | fig,ax=plt.subplots(figsize=(10,4.5))
003 | for method,color in [('historical','#2563eb'),('monte_carlo','#f59e0b')]:
004 |     values=losses[(losses.method==method)&(losses.horizon_observations==1)].loss
005 |     ax.hist(values,bins=45,density=True,alpha=.45,label=method,color=color)
006 |     row=selected[(selected.method==method)&(selected.horizon_observations==1)].iloc[0]
007 |     ax.axvline(row['var'],color=color,linestyle='--',label=f'{method} VaR')
008 | ax.set(xlabel='One-interval hypothetical loss (USD)',ylabel='Density',title='Loss distributions: tail shape matters')
009 | ax.legend();plt.tight_layout();plt.show()
010 | display(pd.DataFrame([{'method':m['method'],'confidence':m['confidence'],'horizon':m['horizon_observations'],
011 |     'tail_observations':m['effective_tail_observations'],'sparse_tail':m['sparse_tail']}
012 |     for m in models if m['method']!='parametric']))
```

#### Line-by-line explanation

**L001:** losses mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har [('historical', '#2563eb'), ('monte_carlo', '#f59e0b')] item ko (method, color) assign karke indented body repeat karta hai

**L004:** values mein result store karta hai: losses[(losses.method == method) & (losses.horizon_observations == 1)] ka attribute loss read karta hai

**L005:** ax.hist: sample distribution histogram banata hai

**L006:** row mein result store karta hai: selected[(selected.method == method) & (selected.horizon_observations == 1)].iloc se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**L007:** ax.axvline: vertical benchmark/threshold line draw karta hai

**L008:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L009:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L010:** display: already computed object ko notebook output mein render karta hai

**L011:** m se index/key/mask ['effective_tail_observations'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L012:** Comparison m['method'] != 'parametric' ka boolean/mask result calculate karta hai; previous multiline statement ka continued part

#### Saved notebook outputs (not recomputed by this PDF build)

![M5 / cell8 / original saved PNG](assets/04_M5_Market_Risk_Walkthrough_cell08_output00.png)

```text
        method  confidence  horizon  tail_observations  sparse_tail
0   historical        0.95        1              12.50         True
1  monte_carlo        0.95        1            1000.00        False
2   historical        0.99        1               2.50         True
3  monte_carlo        0.99        1             200.00        False
4   historical        0.95       10              12.05         True
5  monte_carlo        0.95       10            1000.00        False
6   historical        0.99       10               2.41         True
7  monte_carlo        0.99       10             200.00        False
```

> Interpretation / interview mein bolne layak: Density shows central shape and tail thresholds. Sparse tail count warns that 99% historical estimate may rely on very few effective observations.

### Cell 10: Portfolio aggregation and ES contribution

Cell ka kaam / result ka meaning: Portfolio-tail ES contributions add to portfolio ES. Negative fixed-bond contribution here offsets losses in the portfolio tail; standalone VaRs are not additive.

## Portfolio aggregation and ES contribution

Every scenario uses the same correlated shock across all positions. Position P&Ls add before the portfolio tail is calculated. Standalone VaRs must not simply be added to obtain portfolio VaR.

Historical/MC ES contributions use the portfolio's own tail weights, so their sum equals portfolio ES. Gaussian contributions use the Euler covariance allocation. Negative contributions indicate offsets in this particular portfolio and model; they are not guaranteed hedges.

```python
001 | allocations=[]
002 | for m in models:
003 |     if m['confidence']==DISPLAY_CONFIDENCE and m['horizon_observations']==1:
004 |         for p in m['positions']:
005 |             allocations.append({'method':m['method'],'position':p['name'],
006 |                 'ES contribution':p.get('portfolio_es_contribution',p.get('es_contribution'))})
007 | allocation=pd.DataFrame(allocations)
008 | display(allocation.pivot(index='position',columns='method',values='ES contribution').round(2))
009 | fig,ax=plt.subplots(figsize=(10,4.5))
010 | allocation.pivot(index='position',columns='method',values='ES contribution').plot.bar(ax=ax)
011 | ax.axhline(0,color='black',linewidth=.8)
012 | ax.set(ylabel='USD contribution to portfolio ES',xlabel='',title='Risk contributions, including signed offsets')
013 | ax.tick_params(axis='x',rotation=12);plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** allocations mein result store karta hai: Ordered values/grouping [] construct karta hai

**L002:** Har models item ko m assign karke indented body repeat karta hai

**L003:** Condition m['confidence'] == DISPLAY_CONFIDENCE and m['horizon_observations'] == 1 true ho toh indented branch execute; otherwise else/next statement

**L004:** Har m['positions'] item ko p assign karke indented body repeat karta hai

**L005:** allocations.append: one item list mein add karta hai

**L006:** p.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai; previous multiline statement ka continued part

**L007:** allocation mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L008:** display: already computed object ko notebook output mein render karta hai

**L009:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L010:** allocation.pivot(index='position', columns='method', values='ES contribution').plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L011:** ax.axhline: horizontal benchmark/threshold line draw karta hai

**L012:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L013:** ax.tick_params: tick label rotation/appearance set karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
method           historical  monte_carlo  parametric
position
fixed_bond_1m      -7793.54     -7367.60    -7337.20
payer_swap_1m       7533.05      7157.51     7127.23
short_zero_250k     2771.47      2701.97     2693.69
```

![M5 / cell10 / original saved PNG](assets/04_M5_Market_Risk_Walkthrough_cell10_output01.png)

> Interpretation / interview mein bolne layak: Portfolio-tail ES contributions add to portfolio ES. Negative fixed-bond contribution here offsets losses in the portfolio tail; standalone VaRs are not additive.

### Cell 12: Historical and hypothetical stress testing

Cell ka kaam / result ka meaning: Eight stress losses have no assigned probabilities. Negative loss is gain; 2022-rate replay is interest-rate proxy only, not full credit/liquidity crisis.

## Historical and hypothetical stress testing

Historical events replay endpoint rate changes from the 2013 taper episode, the 2020 pandemic rate move and the 2022 rate rise. These are **interest-rate proxy moves only**, not the full credit/liquidity effects of those crises. Endpoint replay does not represent the worst intraperiod path.

Hypothetical scenarios include parallel up/down moves, steepener/flattener and projection-only moves. A positive steepener lowers the shortest key and raises the longest, interpolating by actual tenor years. The report retains every key shock. Scenario P&L is full repricing and has no assigned probability.

```python
001 | stress=pd.DataFrame([{k:s[k] for k in ['name','kind','channel','pnl','loss']} for s in report['stresses']])
002 | display(stress.round(2))
003 | display(pd.DataFrame({s['name']:s['shifts_bps'] for s in report['stresses']},index=report['key_tenors_years']).rename_axis('Key years').round(1))
004 | fig,ax=plt.subplots(figsize=(10,5))
005 | colors=['#dc2626' if v>0 else '#059669' for v in stress.loss]
006 | ax.barh(stress.name,stress.loss,color=colors)
007 | ax.axvline(0,color='black',linewidth=.8)
008 | ax.set(xlabel='USD loss (negative = gain)',title='Eight explicit stress scenarios')
009 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** stress mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L005:** colors mein result store karta hai: Comprehension: v ko stress.loss se iterate; har retained item se '#dc2626' if v > 0 else '#059669' banata hai

**L006:** ax.barh: horizontal bar chart banata hai

**L007:** ax.axvline: vertical benchmark/threshold line draw karta hai

**L008:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L009:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                       name          kind     channel       pnl      loss
0        2013_taper_episode    historical       joint  20742.56 -20742.56
1   2020_pandemic_rate_move    historical       joint  -5414.48   5414.48
2            2022_rate_rise    historical       joint  34966.13 -34966.13
3         parallel_up_200bp  hypothetical       joint  28660.46 -28660.46
4       parallel_down_100bp  hypothetical       joint -16811.05  16811.05
5           steepener_100bp  hypothetical       joint  -4807.94   4807.94
6           flattener_100bp  hypothetical       joint   4628.56  -4628.56
7  projection_only_up_100bp  hypothetical  projection  46272.55 -46272.55
```

```text
           2013_taper_episode  2020_pandemic_rate_move  2022_rate_rise  \
Key years
0.25                     -4.0                   -156.0           408.0
0.50                     -2.0                   -148.0           430.0
1.00                      5.0                   -126.0           421.0
2.00                     32.0                    -88.0           372.0
3.00                     67.0                    -73.0           348.0
5.00                    120.0                    -62.0           299.0
7.00                    138.0                    -42.0           276.0
10.00                   132.0                    -38.0           262.0
20.00                   120.0                    -26.0           254.0
30.00                   105.0                    -24.0           239.0

           parallel_up_200bp  parallel_down_100bp  steepener_100bp  \
Key years
0.25                     200                 -100           -100.0
0.50                     200                 -100            -98.3
1.00                     200                 -100            -95.0
2.00                     200                 -100            -88.2
3.00                     200                 -100            -81.5
5.00                     200                 -100            -68.1
7.00                     200                 -100            -54.6
10.00                    200                 -100            -34.5
20.00                    200                 -100             32.8
30.00                    200                 -100            100.0

           flattener_100bp  projection_only_up_100bp
Key years
0.25                 100.0                       100
0.50                  98.3                       100
1.00                  95.0                       100
2.00                  88.2                       100
3.00                  81.5                       100
5.00                  68.1                       100
7.00                  54.6                       100
10.00                 34.5                       100
20.00                -32.8                       100
30.00               -100.0                       100
```

![M5 / cell12 / original saved PNG](assets/04_M5_Market_Risk_Walkthrough_cell12_output02.png)

> Interpretation / interview mein bolne layak: Eight stress losses have no assigned probabilities. Negative loss is gain; 2022-rate replay is interest-rate proxy only, not full credit/liquidity crisis.

### Cell 14: Rolling backtesting without future observations in calibration

Cell ka kaam / result ka meaning: Assertion training_end<date is a visible chronology check. Exceptions are loss>VaR; plotted realised loss is frozen-portfolio hypothetical shock P&L, not traded returns.

## Rolling backtesting without future observations in calibration

For each forecast date, the model uses only the preceding lookback window. The next observed change is excluded from calibration and becomes the outcome. Exposure remains frozen at 2025-01-02, making this a **risk-only out-of-sample replay**, not a trading strategy or a daily aged-portfolio valuation.

The selected archival data vintages can contain revisions published later; chronological splitting does not make them point-in-time vintages. This limitation is recorded in the provenance. Multi-day overlapping forecasts are not fed into the one-day independence test.

```python
001 | rolling=pd.DataFrame(report['backtest']['rows'])
002 | assert (rolling.training_end<rolling.date).all()
003 | view=rolling[rolling.confidence==DISPLAY_CONFIDENCE]
004 | actual=view[view.method=='historical'].copy()
005 | fig,ax=plt.subplots(figsize=(12,4.5))
006 | ax.plot(pd.to_datetime(actual.date),actual.realized_loss,color='gray',alpha=.55,label='Observed-shock hypothetical loss')
007 | for method in ['historical','parametric','monte_carlo']:
008 |     part=view[view.method==method]
009 |     ax.plot(pd.to_datetime(part.date),part['var'],label=f'{method} VaR',linewidth=1.2)
010 | exceptions=actual[actual.exception]
011 | ax.scatter(pd.to_datetime(exceptions.date),exceptions.realized_loss,color='red',s=35,label='Historical-model exceptions',zorder=5)
012 | ax.set(ylabel='USD loss / VaR',title=f'Rolling {DISPLAY_CONFIDENCE:.0%} one-interval forecasts')
013 | ax.legend(loc='upper left',fontsize=8);plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** rolling mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** Condition (rolling.training_end < rolling.date).all() true hona required hai; false par AssertionError se cell/check stop hota hai

**L003:** view mein result store karta hai: rolling se index/key/mask [rolling.confidence == DISPLAY_CONFIDENCE] select karta hai; parent object ko yahan change nahi karta

**L004:** actual mein result store karta hai: view[view.method == 'historical'].copy: separate data copy banata hai so subsequent display edits parent ko alter na karein

**L005:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L006:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L007:** Har ['historical', 'parametric', 'monte_carlo'] item ko method assign karke indented body repeat karta hai

**L008:** part mein result store karta hai: view se index/key/mask [view.method == method] select karta hai; parent object ko yahan change nahi karta

**L009:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L010:** exceptions mein result store karta hai: actual se index/key/mask [actual.exception] select karta hai; parent object ko yahan change nahi karta

**L011:** ax.scatter: paired values ke points draw karta hai

**L012:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L013:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M5 / cell14 / original saved PNG](assets/04_M5_Market_Risk_Walkthrough_cell14_output00.png)

> Interpretation / interview mein bolne layak: Assertion training_end<date is a visible chronology check. Exceptions are loss>VaR; plotted realised loss is frozen-portfolio hypothetical shock P&L, not traded returns.

### Cell 15

Cell ka kaam / result ka meaning: 248 dates and low 99% expected count limit statistical power. High Kupiec/independence p-values do not certify model; skipped dates list is disclosed rather than silently omitted.

```python
001 | summary=[]
002 | for s in report['backtest']['summaries']:
003 |     summary.append({'method':s['method'],'confidence':s['confidence'],'observations':s['observations'],
004 |         'exceptions':s['exceptions'],'expected_exceptions':s['expected_exceptions'],
005 |         'Kupiec p-value':s['kupiec_unconditional_coverage']['p_value'],
006 |         'Independence p-value':None if s['christoffersen_independence'] is None else s['christoffersen_independence']['p_value'],
007 |         'mean_quantile_loss':s['mean_quantile_loss'],'sparse_test_warning':s['sparse_sample_warning']})
008 | display(pd.DataFrame(summary))
009 | display(rolling[rolling.exception][['date','method','confidence','var','realized_loss','excess_loss']].round(2))
010 | print('Skipped forecast dates:',report['backtest']['skipped_dates'])
```

#### Line-by-line explanation

**L001:** summary mein result store karta hai: Ordered values/grouping [] construct karta hai

**L002:** Har report['backtest']['summaries'] item ko s assign karke indented body repeat karta hai

**L003:** summary.append: one item list mein add karta hai

**L004:** s se index/key/mask ['expected_exceptions'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L005:** s['kupiec_unconditional_coverage'] se index/key/mask ['p_value'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L006:** s['christoffersen_independence'] is None true ho toh None, otherwise s['christoffersen_independence']['p_value'] choose karta hai; previous multiline statement ka continued part

**L007:** s se index/key/mask ['sparse_sample_warning'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L008:** display: already computed object ko notebook output mein render karta hai

**L009:** display: already computed object ko notebook output mein render karta hai

**L010:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
        method  confidence  observations  exceptions  expected_exceptions  \
0   historical        0.95           248          12                12.40
1   historical        0.99           248           1                 2.48
2   parametric        0.95           248          11                12.40
3   parametric        0.99           248           2                 2.48
4  monte_carlo        0.95           248          10                12.40
5  monte_carlo        0.99           248           2                 2.48

   Kupiec p-value  Independence p-value  mean_quantile_loss  \
0        0.906745              0.268174           87.594919
1        0.283050              0.928154           21.714429
2        0.677744              0.311148           83.610962
3        0.751240              0.856601           20.947898
4        0.469931              0.358218           83.686669
5        0.751240              0.856601           21.125361

   sparse_test_warning
0                 True
1                 True
2                 True
3                 True
4                 True
5                 True
```

```text
            date       method  confidence      var  realized_loss  excess_loss
48    2025-01-15   historical        0.95  1296.23        1950.88       654.64
49    2025-01-15  monte_carlo        0.95  1530.53        1950.88       420.35
50    2025-01-15   parametric        0.95  1526.08        1950.88       424.80
90    2025-01-27   historical        0.95  1308.08        1636.51       328.43
91    2025-01-27  monte_carlo        0.95  1546.62        1636.51        89.89
92    2025-01-27   parametric        0.95  1531.51        1636.51       105.00
132   2025-02-05   historical        0.95  1308.08        1504.34       196.26
134   2025-02-05   parametric        0.95  1499.31        1504.34         5.04
168   2025-02-13   historical        0.95  1317.91        1673.74       355.84
169   2025-02-13  monte_carlo        0.95  1416.47        1673.74       257.27
170   2025-02-13   parametric        0.95  1488.03        1673.74       185.71
210   2025-02-25   historical        0.95  1328.75        1644.43       315.68
211   2025-02-25  monte_carlo        0.95  1507.03        1644.43       137.40
212   2025-02-25   parametric        0.95  1488.91        1644.43       155.53
234   2025-03-03   historical        0.95  1336.96        1343.58         6.62
264   2025-03-10   historical        0.95  1336.96        1619.29       282.33
265   2025-03-10  monte_carlo        0.95  1547.61        1619.29        71.68
266   2025-03-10   parametric        0.95  1499.57        1619.29       119.72
348   2025-03-28   historical        0.95  1343.58        1811.85       468.27
349   2025-03-28  monte_carlo        0.95  1449.73        1811.85       362.12
350   2025-03-28   parametric        0.95  1509.80        1811.85       302.05
372   2025-04-03   historical        0.95  1449.74        2193.10       743.35
373   2025-04-03  monte_carlo        0.95  1547.28        2193.10       645.82
374   2025-04-03   parametric        0.95  1508.70        2193.10       684.39
375   2025-04-03   historical        0.99  1950.88        2193.10       242.22
376   2025-04-03  monte_carlo        0.99  2123.36        2193.10        69.73
377   2025-04-03   parametric        0.99  2133.78        2193.10        59.31
414   2025-04-14   historical        0.95  1504.34        1610.78       106.44
415   2025-04-14  monte_carlo        0.95  1566.78        1610.78        44.00
416   2025-04-14   parametric        0.95  1530.68        1610.78        80.10
864   2025-08-01   historical        0.95  1504.34        2149.59       645.24
865   2025-08-01  monte_carlo        0.95  1538.57        2149.59       611.02
866   2025-08-01   parametric        0.95  1501.51        2149.59       648.08
868   2025-08-01  monte_carlo        0.99  2107.32        2149.59        42.27
869   2025-08-01   parametric        0.99  2123.62        2149.59        25.97
1158  2025-10-10   historical        0.95  1467.11        1479.40        12.29
1159  2025-10-10  monte_carlo        0.95  1381.60        1479.40        97.80
1160  2025-10-10   parametric        0.95  1427.71        1479.40        51.70
```

```text
Skipped forecast dates: []
```

> Interpretation / interview mein bolne layak: 248 dates and low 99% expected count limit statistical power. High Kupiec/independence p-values do not certify model; skipped dates list is disclosed rather than silently omitted.

### Cell 18: Monte Carlo sampling error: separate exact-distribution benchmark

Cell ka kaam / result ka meaning: Fixed exact zero-bond tail reference isolates MC sampling error. Multiple seeds can fluctuate nonmonotonically with sample count; average/range patterns matter.

Kupiec checks the exception rate; Christoffersen checks clustering in adjacent exception indicators. Conditional coverage combines the two likelihood ratios. Exact binomial p-values and confidence intervals are in the full report. If a previous-state class is absent, independence is **not estimable**, not an automatic pass.

High p-values do not establish model correctness, especially with only about 2.5 expected exceptions at 99% in this sample. Quantile loss supports model comparison on the same dates. The ES tail residual is descriptive; it is not labelled a formal ES backtest or regulatory validation.

## Monte Carlo sampling error: separate exact-distribution benchmark

The following saved verification study uses a single zero bond under Gaussian rate shocks, whose nonlinear loss VaR/ES can be derived analytically. Three seeds at each simulation count show sampling variation. This is separate from the portfolio controls above. Individual errors need not decrease monotonically as sample size changes.

```python
001 | convergence=pd.read_csv(PROJECT_ROOT/'artifacts/m5_market_risk/monte_carlo_convergence.csv')
002 | display(convergence.round(5))
003 | fig,ax=plt.subplots(figsize=(9,4.5))
004 | for column,label in [('var_relative_error','VaR'),('es_relative_error','ES')]:
005 |     frame=convergence.assign(error=convergence[column].abs()).groupby('simulations').error.agg(['mean','min','max'])
006 |     ax.loglog(frame.index,frame['mean'],'o-',label=f'{label}: mean absolute relative error')
007 |     ax.fill_between(frame.index,frame['min'],frame['max'],alpha=.15)
008 | ax.set(xlabel='Simulation count',ylabel='Absolute relative error',title='Exact zero-bond tail versus Monte Carlo: three seeds')
009 | ax.legend();plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** convergence mein result store karta hai: pd.read_csv: saved CSV ko read karta hai; is call se model fit ya live download nahi hota

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** Har [('var_relative_error', 'VaR'), ('es_relative_error', 'ES')] item ko (column, label) assign karke indented body repeat karta hai

**L005:** frame mein result store karta hai: convergence.assign(error=convergence[column].abs()).groupby('simulations').error.agg: groups/columns ko explicitly named statistics se summarize karta hai

**L006:** ax.loglog: both axes log-scale par values plot karta hai

**L007:** ax.fill_between: two curves/bounds ke beech shaded region banata hai

**L008:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L009:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
    simulations  seed          var  expected_shortfall    exact_var  \
0          1000    19  27223.87348         32130.16601  28089.10086
1          1000    29  28302.99096         32854.33800  28089.10086
2          1000    39  28318.06948         32474.83902  28089.10086
3          5000    19  27805.68886         32477.02927  28089.10086
4          5000    29  27749.13803         32803.66873  28089.10086
5          5000    39  27040.22582         30375.14662  28089.10086
6         20000    19  27491.09081         31796.17864  28089.10086
7         20000    29  28043.94025         32107.59075  28089.10086
8         20000    39  27819.65785         31985.67666  28089.10086
9        100000    19  28012.53344         32066.07420  28089.10086
10       100000    29  28082.11228         32029.36963  28089.10086
11       100000    39  28051.38696         31879.80850  28089.10086

       exact_es  var_relative_error  es_relative_error
0   32090.90982            -0.03080            0.00122
1   32090.90982             0.00761            0.02379
2   32090.90982             0.00815            0.01196
3   32090.90982            -0.01009            0.01203
4   32090.90982            -0.01210            0.02221
5   32090.90982            -0.03734           -0.05347
6   32090.90982            -0.02129           -0.00918
7   32090.90982            -0.00161            0.00052
8   32090.90982            -0.00959           -0.00328
9   32090.90982            -0.00273           -0.00077
10  32090.90982            -0.00025           -0.00192
11  32090.90982            -0.00134           -0.00658
```

![M5 / cell18 / original saved PNG](assets/04_M5_Market_Risk_Walkthrough_cell18_output01.png)

> Interpretation / interview mein bolne layak: Fixed exact zero-bond tail reference isolates MC sampling error. Multiple seeds can fluctuate nonmonotonically with sample count; average/range patterns matter.

### Cell 19

Cell ka kaam / result ka meaning: Saved 207 scenario comparisons and 12 analyticMC cases complement fresh report. Limits explain Gaussian tails, frozen exposures, proxy shocks and non-point-in-time vintages.

```python
001 | evidence=json.loads((PROJECT_ROOT/'artifacts/m5_market_risk/verification.json').read_text())
002 | display(pd.DataFrame([{'Check':k,'Result':evidence[k]} for k in
003 |     ['status','scenario_comparisons','maximum_scenario_pnl_error','monte_carlo_analytic_cases','forecast_dates','forecast_model_confidence_rows','archived_inputs_unchanged']]))
004 | print('Live risk approved:',report['live_risk_approved'])
005 | for limitation in report['limitations']: print('-',limitation)
```

#### Line-by-line explanation

**L001:** evidence mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** Ordered values/grouping ['status', 'scenario_comparisons', 'maximum_scenario_pnl_error', 'monte_carlo_analytic_cases', 'forecast_dates', 'forecast_model_confidence_rows', 'archived_inputs_unchanged'] construct karta hai; previous multiline statement ka continued part

**L004:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L005:** Har report['limitations'] item ko limitation assign karke indented body repeat karta hai; print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                            Check  Result
0                          status  passed
1            scenario_comparisons     207
2      maximum_scenario_pnl_error     0.0
3      monte_carlo_analytic_cases      12
4                  forecast_dates     248
5  forecast_model_confidence_rows    1488
6       archived_inputs_unchanged    True
```

```text
Live risk approved: False
- Synthetic portfolio with Treasury par changes mapped to joint zero-rate proxy shocks; no swap-basis calibration.
- Frozen-date risk-only P&L; no carry, cash settlements, aging, position changes, liquidity, credit or FX.
- Historical tail has few independent observations; overlapping multi-day windows are dependent.
- Gaussian models assume iid changes, constant estimated covariance and thin tails; parameter uncertainty not included.
- Selected archived vintages are not a point-in-time data-revision database.
- VaR exceptions and descriptive ES diagnostics are research evidence, not regulatory compliance or live-model approval.
```

> Interpretation / interview mein bolne layak: Saved 207 scenario comparisons and 12 analyticMC cases complement fresh report. Limits explain Gaussian tails, frozen exposures, proxy shocks and non-point-in-time vintages.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### empirical_tail

> Algorithm ko samjho: Sorted inverse CDF VaR index ceil(alpha*n)-1. ES requires tail mass n*(1-alpha), so strictly-worse points full and boundary ties fractional weights. Weights sum 1; weighted losses and position allocation reconcile. ES not simply losses>=VaR mean when fractional mass/ties present.

Source: [src/fi_platform/market_risk/metrics.py#L24](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/market_risk/metrics.py#L24). Exact source lines 24-42.

```python
0024 | def empirical_tail(losses,confidence):
0025 |     """Inverse empirical CDF VaR; ES integrates exactly the worst 1-alpha mass.
0026 |
0027 |     Fractional boundary observations and ties get equal proportional weight.
0028 |     Negative loss quantiles are retained; no arbitrary floor at zero.
0029 |     """
0030 |     c=confidence_level(confidence);x=np.asarray(losses,dtype=float)
0031 |     if x.ndim!=1 or len(x)<2 or not np.isfinite(x).all():raise ValueError('Need at least two finite losses')
0032 |     n=len(x);ordered=np.sort(x);index=max(0,int(np.ceil(c*n))-1)
0033 |     var=float(ordered[index]);mass=n*(1-c)
0034 |     # Small floating errors at integer boundaries must not change the tail set.
0035 |     if round(mass)>=1 and abs(mass-round(mass))<1e-12:mass=float(round(mass))
0036 |     cutoff=np.sort(x)[-max(1,int(np.ceil(mass)))]
0037 |     weights=np.zeros(n);above=x>cutoff;equal=x==cutoff
0038 |     weights[above]=1;weights[equal]=(mass-above.sum())/equal.sum();weights/=mass
0039 |     es=float(weights@x)
0040 |     return {'var':var,'expected_shortfall':es,'confidence':c,'observations':n,
0041 |         'effective_tail_observations':mass,'sparse_tail':mass<20,
0042 |         'quantile':'inverse empirical CDF; ES fractional tail-mass integral; ties shared'},weights
```

**Source L24:** Function empirical_tail(losses, confidence) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L25:** literal value 'Inverse empirical CDF VaR; ES integrates exactly the worst 1-alpha mass.\n\n    Fractional boundary observations and ties get equal proportional weight.\n    Negative loss quantiles are retained; no arbitrary floor at zero.\n    ' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L27:** Line 25 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L28:** Line 25 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L29:** Line 25 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L30:** c mein result store karta hai: confidence_level ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; x mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L31:** Condition x.ndim != 1 or len(x) < 2 or (not np.isfinite(x).all()) true ho toh indented branch execute; otherwise else/next statement; ValueError('Need at least two finite losses') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L32:** n mein result store karta hai: len: items/rows ki count leta hai; ordered mein result store karta hai: np.sort numerical operation evaluate karta hai; inputs x hain; index mein result store karta hai: max: maximum leta hai

**Source L33:** var mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; mass mein result store karta hai: n aur 1 - c par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L34:** Comment: Small floating errors at integer boundaries must not change the tail set.. Yeh explanation hai, executable statement nahi

**Source L35:** Condition round(mass) >= 1 and abs(mass - round(mass)) < 1e-12 true ho toh indented branch execute; otherwise else/next statement; mass mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L36:** cutoff mein result store karta hai: np.sort(x) se index/key/mask [-max(1, int(np.ceil(mass)))] select karta hai; parent object ko yahan change nahi karta

**Source L37:** weights mein result store karta hai: np.zeros: zero-filled array banata hai; above mein result store karta hai: Comparison x > cutoff ka boolean/mask result calculate karta hai; equal mein result store karta hai: Comparison x == cutoff ka boolean/mask result calculate karta hai

**Source L38:** weights[above] mein result store karta hai: literal value 1 set/use karta hai; iski units aur role controls/cell context mein defined hain; weights[equal] mein result store karta hai: mass - above.sum() aur equal.sum() par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; weights ko existing value aur mass ke divide se update karta hai

**Source L39:** es mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L40:** Caller ko return deta hai: Ordered values/grouping ({'var': var, 'expected_shortfall': es, 'confidence': c, 'observations': n, 'effective_tail_observations': mass, 'sparse_tail': mass < 20, 'quantile': 'inverse empirical CDF; ES fractional tail-mass integral; ties shared'}, weights) construct karta hai

**Source L41:** literal value 'effective_tail_observations' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L42:** literal value 'inverse empirical CDF; ES fractional tail-mass integral; ties shared' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

### gaussian_portfolio

> Algorithm ko samjho: Loss loading=-PV delta; factor covariance root multiplies exposures. Horizon mean*h and volatility*sqrt(h) under iid Gaussian increments. VaR=mu+sigma*z_alpha, ES=mu+sigma*phi(z)/(1-alpha). Euler covariance contributions sum to portfolio risk.

Source: [src/fi_platform/market_risk/metrics.py#L81](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/market_risk/metrics.py#L81). Exact source lines 81-101.

```python
0081 | def gaussian_portfolio(position_pv_delta,mean,covariance,confidence,horizon=1,names=None):
0082 |     c=confidence_level(confidence);integer(horizon,'Horizon')
0083 |     delta=matrix(position_pv_delta,'Position deltas');mean=np.asarray(mean,dtype=float)
0084 |     root,diagnostics=covariance_root(covariance)
0085 |     if mean.shape!=(delta.shape[1],) or root.shape[0]!=delta.shape[1] or not np.isfinite(mean).all():
0086 |         raise ValueError('Factor dimensions do not match')
0087 |     loading=-delta;mu=loading@mean*horizon;factor=loading@root*np.sqrt(horizon)
0088 |     total_factor=factor.sum(axis=0);sigma=float(np.linalg.norm(total_factor));total_mean=float(mu.sum())
0089 |     z=float(norm.ppf(c));es_multiple=float(norm.pdf(z)/(1-c))
0090 |     variance_contrib=factor@total_factor
0091 |     risk_contrib=variance_contrib/sigma if sigma>0 else np.zeros(len(delta))
0092 |     labels=list(names) if names is not None else [str(i) for i in range(len(delta))]
0093 |     if len(labels)!=len(delta):raise ValueError('Position labels do not match deltas')
0094 |     positions=[{'name':label,'var_contribution':float(mu[i]+z*risk_contrib[i]),
0095 |         'es_contribution':float(mu[i]+es_multiple*risk_contrib[i]),
0096 |         'standalone_var':float(mu[i]+z*np.linalg.norm(factor[i])),
0097 |         'standalone_es':float(mu[i]+es_multiple*np.linalg.norm(factor[i]))} for i,label in enumerate(labels)]
0098 |     return {'var':total_mean+sigma*z,'expected_shortfall':total_mean+sigma*es_multiple,'confidence':c,
0099 |         'loss_mean':total_mean,'loss_standard_deviation':sigma,'horizon_observations':horizon,
0100 |         'positions':positions,'covariance_diagnostics':diagnostics,
0101 |         'assumption':'Delta-normal; iid daily Gaussian factor increments; mean scales h, covariance scales h.'}
```

**Source L81:** Function gaussian_portfolio(position_pv_delta, mean, covariance, confidence, horizon=1, names=None) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L82:** c mein result store karta hai: confidence_level ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; integer ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L83:** delta mein result store karta hai: matrix ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; mean mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L84:** (root, diagnostics) mein result store karta hai: covariance_root ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L85:** Condition mean.shape != (delta.shape[1],) or root.shape[0] != delta.shape[1] or (not np.isfinite(mean).all()) true ho toh indented branch execute; otherwise else/next statement

**Source L86:** ValueError('Factor dimensions do not match') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L87:** loading mein result store karta hai: -delta unary operation; ~ boolean mask invert, - sign reverse, not logical negation hota hai; mu mein result store karta hai: loading @ mean aur horizon par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; factor mein result store karta hai: loading @ root aur np.sqrt(horizon) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L88:** total_factor mein result store karta hai: factor.sum: selected entries add/count karta hai; boolean sum True count hota hai; sigma mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; total_mean mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L89:** z mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; es_multiple mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L90:** variance_contrib mein result store karta hai: factor aur total_factor par matrix/dot product operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L91:** risk_contrib mein result store karta hai: sigma > 0 true ho toh variance_contrib / sigma, otherwise np.zeros(len(delta)) choose karta hai

**Source L92:** labels mein result store karta hai: names is not None true ho toh list(names), otherwise [str(i) for i in range(len(delta))] choose karta hai

**Source L93:** Condition len(labels) != len(delta) true ho toh indented branch execute; otherwise else/next statement; ValueError('Position labels do not match deltas') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L94:** positions mein result store karta hai: Comprehension: (i, label) ko enumerate(labels) se iterate; har retained item se {'name': label, 'var_contribution': float(mu[i] + z * risk_contrib[i]), 'es_contribution': float(mu[i] + es_multiple * risk_contrib[i]), 'standalone_var': float(mu[i] + z * np.linalg.norm(factor[i])), 'standalone_es': float(mu[i] + es_multiple * np.linalg.norm(factor[i]))} banata hai

**Source L95:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L96:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L97:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L98:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'var', 'expected_shortfall', 'confidence', 'loss_mean', 'loss_standard_deviation', 'horizon_observations', 'positions', 'covariance_diagnostics', 'assumption'

**Source L99:** literal value 'loss_standard_deviation' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L100:** literal value 'covariance_diagnostics' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L101:** literal value 'Delta-normal; iid daily Gaussian factor increments; mean scales h, covariance scales h.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

### coverage_tests

> Algorithm ko samjho: Observed exceptions versus expected 1-alpha drives binomial/Kupiec likelihood. Adjacent transition counts drive Christoffersen independence; missing transition classes may make test not estimable. Small sample warnings remain even when p-value high.

Source: [src/fi_platform/market_risk/backtest.py#L13](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/market_risk/backtest.py#L13). Exact source lines 13-41.

```python
0013 | def coverage_tests(exceptions,confidence,adjacent=None):
0014 |     c=confidence_level(confidence);flags=np.asarray(exceptions)
0015 |     if flags.ndim!=1 or len(flags)<2 or flags.dtype!=np.bool_:raise ValueError('Need >=2 boolean exception indicators')
0016 |     n=len(flags);x=int(flags.sum());p=1-c
0017 |     lr=max(0.,2*(binomial_log_likelihood(x,n,x/n)-binomial_log_likelihood(x,n,p)))
0018 |     uc={'statistic':lr,'p_value':float(chi2.sf(lr,1)),'degrees_of_freedom':1}
0019 |     exact=binomtest(x,n,p);interval=exact.proportion_ci(confidence_level=.95,method='exact')
0020 |     adjacent=np.ones(n-1,dtype=bool) if adjacent is None else np.asarray(adjacent)
0021 |     if adjacent.shape!=(n-1,) or adjacent.dtype!=np.bool_:raise ValueError('Invalid adjacency mask')
0022 |     transitions=np.zeros((2,2),dtype=int)
0023 |     for a,b,include in zip(flags[:-1],flags[1:],adjacent):
0024 |         if include:transitions[int(a),int(b)]+=1
0025 |     n0,n1=transitions.sum(axis=1);total=n0+n1
0026 |     independence=None;conditional=None
0027 |     if n0>0 and n1>0:
0028 |         n01,n11=transitions[:,1];pooled=(n01+n11)/total
0029 |         null=binomial_log_likelihood(n01+n11,total,pooled)
0030 |         alternative=binomial_log_likelihood(n01,n0,n01/n0)+binomial_log_likelihood(n11,n1,n11/n1)
0031 |         li=max(0.,2*(alternative-null))
0032 |         independence={'statistic':li,'p_value':float(chi2.sf(li,1)),'degrees_of_freedom':1}
0033 |         conditional={'statistic':lr+li,'p_value':float(chi2.sf(lr+li,2)),'degrees_of_freedom':2}
0034 |     return {'observations':n,'exceptions':x,'expected_exceptions':n*p,'exception_rate':x/n,
0035 |         'kupiec_unconditional_coverage':uc,'exact_binomial_p_value':float(exact.pvalue),
0036 |         'exception_rate_95pct_interval':[float(interval.low),float(interval.high)],
0037 |         'christoffersen_independence':independence,'conditional_coverage':conditional,
0038 |         'transition_counts':transitions.tolist(),
0039 |         'independence_status':'estimated' if independence else 'not estimable: one previous-state class has no observations',
0040 |         'sparse_sample_warning':n*p<5 or bool((transitions<5).any()),
0041 |         'interpretation':'Small p-values are evidence against the null; large p-values do not establish model validity. No regulatory approval.'}
```

**Source L13:** Function coverage_tests(exceptions, confidence, adjacent=None) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L14:** c mein result store karta hai: confidence_level ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; flags mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L15:** Condition flags.ndim != 1 or len(flags) < 2 or flags.dtype != np.bool_ true ho toh indented branch execute; otherwise else/next statement; ValueError('Need >=2 boolean exception indicators') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L16:** n mein result store karta hai: len: items/rows ki count leta hai; x mein result store karta hai: int: integer conversion karta hai; p mein result store karta hai: 1 aur c par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L17:** lr mein result store karta hai: max: maximum leta hai

**Source L18:** uc mein result store karta hai: Named fields ka dictionary banata hai: 'statistic', 'p_value', 'degrees_of_freedom'

**Source L19:** exact mein result store karta hai: binomtest ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; interval mein result store karta hai: exact.proportion_ci ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L20:** adjacent mein result store karta hai: adjacent is None true ho toh np.ones(n - 1, dtype=bool), otherwise np.asarray(adjacent) choose karta hai

**Source L21:** Condition adjacent.shape != (n - 1,) or adjacent.dtype != np.bool_ true ho toh indented branch execute; otherwise else/next statement; ValueError('Invalid adjacency mask') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L22:** transitions mein result store karta hai: np.zeros: zero-filled array banata hai

**Source L23:** Har zip(flags[:-1], flags[1:], adjacent) item ko (a, b, include) assign karke indented body repeat karta hai

**Source L24:** Condition include true ho toh indented branch execute; otherwise else/next statement; transitions[int(a), int(b)] ko existing value aur 1 ke add se update karta hai

**Source L25:** (n0, n1) mein result store karta hai: transitions.sum: selected entries add/count karta hai; boolean sum True count hota hai; total mein result store karta hai: n0 aur n1 par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L26:** independence mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain; conditional mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L27:** Condition n0 > 0 and n1 > 0 true ho toh indented branch execute; otherwise else/next statement

**Source L28:** (n01, n11) mein result store karta hai: transitions se index/key/mask [(:, 1)] select karta hai; parent object ko yahan change nahi karta; pooled mein result store karta hai: n01 + n11 aur total par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L29:** null mein result store karta hai: binomial_log_likelihood ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L30:** alternative mein result store karta hai: binomial_log_likelihood(n01, n0, n01 / n0) aur binomial_log_likelihood(n11, n1, n11 / n1) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L31:** li mein result store karta hai: max: maximum leta hai

**Source L32:** independence mein result store karta hai: Named fields ka dictionary banata hai: 'statistic', 'p_value', 'degrees_of_freedom'

**Source L33:** conditional mein result store karta hai: Named fields ka dictionary banata hai: 'statistic', 'p_value', 'degrees_of_freedom'

**Source L34:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'observations', 'exceptions', 'expected_exceptions', 'exception_rate', 'kupiec_unconditional_coverage', 'exact_binomial_p_value', 'exception_rate_95pct_interval', 'christoffersen_independence', 'conditional_coverage', 'transition_counts', 'independence_status', 'sparse_sample_warning', 'interpretation'

**Source L35:** literal value 'kupiec_unconditional_coverage' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L36:** Ordered values/grouping [float(interval.low), float(interval.high)] construct karta hai; previous multiline statement ka continued part

**Source L37:** literal value 'christoffersen_independence' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L38:** transitions.tolist: array/series ko Python list banata hai; previous multiline statement ka continued part

**Source L39:** independence true ho toh 'estimated', otherwise 'not estimable: one previous-state class has no observations' choose karta hai; previous multiline statement ka continued part

**Source L40:** n * p < 5 or bool((transitions < 5).any()) logical conditions combine karta hai; and/or short-circuit scalar logic hai; previous multiline statement ka continued part

**Source L41:** literal value 'Small p-values are evidence against the null; large p-values do not establish model validity. No regulatory approval.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

## 7. Interview questions aur suggested answers

### 1. VaR 99% ka meaning?

Specified horizon par model ke under roughly1% outcomes VaR se worse ho sakte hain; worst-case bound nahi.

### 2. MC zyada paths means correct risk?

Sampling noise kam hota hai; wrong Gaussian tail, factor mapping ya parameter assumptions correct nahi hote.

### 3. ES contributions sum kaise?

Same portfolio-tail weights position losses par apply hote hain; un contributions ka sum portfolio ES reproduce karta hai.

### 4. Zero exceptions good?

Sample size aur expected exception count dekhenge. Too-conservative model bhi zero exceptions de sakta hai; small samples weak evidence hain.

### 5. Point-in-time data?

Selected archive contains later revisions possible; chronological split original publication-vintage database nahi banata.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: 100 losses, alpha=.975 par ES tail mass?

Pehle khud solve karo. Checkpoint: 2.5 observations equivalent: worst two full +boundary half, ties proportionally shared.

### Exercise 2: VaR se portfolio expected average loss pata chalta hai?

Pehle khud solve karo. Checkpoint: Nahi; quantile and unconditional mean different summaries hain.

### Exercise 3: Lookback 250 se 500 karo.

Pehle khud solve karo. Checkpoint: Estimate stability/adaptation tradeoff examine karo; larger history automatically most relevant regime nahi.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 04_M5_Market_Risk_Walkthrough.ipynb --minimum-plots 6 --output-dir .tmp/learning-rerun-m5
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/m5_market_risk.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m5_market_risk.md)

[artifacts/m5_market_risk/verification.json](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/m5_market_risk/verification.json)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
