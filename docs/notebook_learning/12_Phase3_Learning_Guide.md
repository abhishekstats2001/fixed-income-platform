# P3 | Nonlinear option portfolios, P/Q risk aur model challenge

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [12_Phase3_Portfolio_Risk.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/12_Phase3_Portfolio_Risk.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

Phase 3 existing bond/swap risk ko option-containing portfolio tak extend karta hai. Q-pricing gives each shocked market-state value, while P-factor history/simulation supplies scenario probabilities. Yeh distinction Q dynamics ko historical risk frequency samajhne se rokta hai.

Notebook saved studies dikhata hai plus editable +25bp rates/+5vol-point preview freshly reprice karta hai. Some scenarios synthetic, sparse six-date replay aur CIR restrictions explicitly present hain. Full risk deployment certification claim nahi.

## 2. Input se output tak flow

Signed cash/option positions -> P factor scenarios -> Q full valuation -> rate/vol delta and Hessian -> nonlinear losses -> VaR/ES -> lagged replay -> reference bump/PDE and calibration review.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### Nonlinearity

Options gamma/vega create shock-dependent response. Linear delta-normal and full repricing same factor distribution par bhi differ kar sakte hain.

### Cross derivatives

Second-order expansion includes rate-vol and cross-key Hessian terms; separate diagonal gammas sum sufficient nahi.

### P/Q split

Risk scenarios real-world P modeling; conditional instrument valuation Q. Measures have different jobs.

### Risk definition

Hull-White initial curve bump+shift refit differs from initial short-rate state bump with frozen shift/parameters.

### Common randomness

MC finite-bump sensitivity paired shocks/random draws use kar sakti hai to reduce difference noise. SE belongs to difference estimator.

### Calibration diagnostics

Residual acceptance, optimizer starts, bounds and Jacobian identification separately report. Tiny residual does not close all model risk.

## 4. Actual recorded results: kya conclude kar sakte hain

Saved Phase 3 has 60 numerical checks and six-position synthetic portfolio including caplet, short floorlet and payer swaption.

+25bp scenario exact P&L1544.264021, linear1490.816597, quadratic1548.035608. Combined stress quadratic error 96.712110 shows second order still imperfect.

Historical95% VaR 503.420439/ES614.071888; MC 95%464.551313/570.925533. Both scenario law and pricing approximation explain differences; no method universally true.

Six forecast dates too few for strong backtest conclusions. CIR state-risk example covers cash instruments; CIR option-portfolio VaR remains unsupported.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: Phase 3: portfolio revaluation, risk and validation

Cell ka kaam / result ka meaning: Archived 60 checks support bounded synthetic research. Scenario measure P, valuation Q and restricted disposition explicitly shown.

# Phase 3: portfolio revaluation, risk and validation

Executed synthetic research walkthrough. Phase 1 models and Phase 2 rate options
are now connected to portfolio risk, physical-factor VaR/ES and validation.
**These are not trading returns or production-approved models.** New-model dashboard
controls are still Phase 4. The current application continues to expose M1–M10.

Change the parameter cell and rerun the preview cell to inspect a different
curve/volatility scenario. Saved benchmark evidence remains unchanged.

```python
001 | from pathlib import Path
002 | import sys, json
003 | ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / 'src/fi_platform').is_dir())
004 | sys.path.insert(0, str(ROOT / 'src'))
005 | import numpy as np
006 | import pandas as pd
007 | import matplotlib.pyplot as plt
008 | from IPython.display import display
009 | from fi_platform.risk.upgrade import example_market
010 | from fi_platform.risk.revaluation import CurveRevaluationPricer
011 | OUT = ROOT / 'artifacts/upgrade_phase3_2026-11-17'
012 | report = json.loads((OUT / 'study/report.json').read_text())
013 | verification = json.loads((OUT / 'verification.json').read_text())
014 | assert verification['status'] == 'passed'
015 | plt.rcParams.update({'figure.figsize': (11, 4.5), 'axes.grid': True, 'grid.alpha': .2})
016 | display(pd.DataFrame([{'status':verification['status'], 'numerical_checks':len(verification['checks']),
017 |                       'data':'synthetic', 'valuation_measure':'Q', 'scenario_measure':'P',
018 |                       'approval':report['validation']['decision']['research_disposition']}]))
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** sys, json import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** ROOT mein result store karta hai: next: generator ka pehla matching item leta hai; default na ho aur match absent ho toh StopIteration

**L004:** sys.path.insert: specified index par item insert karta hai

**L005:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L006:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L007:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L008:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L009:** fi_platform.risk.upgrade se example_market import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L010:** fi_platform.risk.revaluation se CurveRevaluationPricer import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L011:** OUT mein result store karta hai: ROOT aur 'artifacts/upgrade_phase3_2026-11-17' par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L012:** report mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L013:** verification mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L014:** Condition verification['status'] == 'passed' true hona required hai; false par AssertionError se cell/check stop hota hai

**L015:** plt.rcParams.update: named entries supplied values se update karta hai

**L016:** display: already computed object ko notebook output mein render karta hai

**L017:** literal value 'valuation_measure' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**L018:** report['validation']['decision'] se index/key/mask ['research_disposition'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

#### Saved notebook outputs (not recomputed by this PDF build)

```text
   status  numerical_checks       data valuation_measure scenario_measure  \
0  passed                60  synthetic                 Q                P

                          approval
0  research_only_with_restrictions
```

> Interpretation / interview mein bolne layak: Archived 60 checks support bounded synthetic research. Scenario measure P, valuation Q and restricted disposition explicitly shown.

### Cell 3

Cell ka kaam / result ka meaning: Rate bp and vol points are different units. Controls affect fresh preview, not saved stress/backtest tables.

```python
001 | CURVE_SHOCK_BPS = 25.0
002 | VOL_SHOCK_POINTS = 5.0
```

#### Line-by-line explanation

**L001:** CURVE_SHOCK_BPS mein result store karta hai: literal value 25.0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** VOL_SHOCK_POINTS mein result store karta hai: literal value 5.0 set/use karta hai; iski units aur role controls/cell context mein defined hain

#### Saved notebook outputs (not recomputed by this PDF build)

Is cell ka saved visible output nahi; imports/controls/variables later cells ko state supply karte hain. No output does not mean no execution.

> Interpretation / interview mein bolne layak: Rate bp and vol points are different units. Controls affect fresh preview, not saved stress/backtest tables.

### Cell 5: Signed portfolio and units

Cell ka kaam / result ka meaning: Base values signed: short zero and short floorlet negative. Position value signs are ownership, not losses.

## Signed portfolio and units

Prices and losses use the same currency. A short position has a negative signed
value; we do not divide risk by a near-zero portfolio or swap NPV. The portfolio
contains a bond, swap, short zero, caplet, short floorlet and payer swaption.

```python
001 | positions = pd.DataFrame(report['curve_risk']['positions'])
002 | display(positions[['name', 'base_value']])
003 | fig, ax = plt.subplots()
004 | ax.bar(positions['name'], positions['base_value'], color=['#196b9a' if x >= 0 else '#b24c40' for x in positions['base_value']])
005 | ax.axhline(0, color='black', linewidth=.7)
006 | ax.set(ylabel='Signed value (currency)', title='Synthetic portfolio: base values')
007 | ax.tick_params(axis='x', rotation=20)
008 | plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** positions mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** ax.bar: categorical/numeric heights ka vertical bar chart banata hai

**L005:** ax.axhline: horizontal benchmark/threshold line draw karta hai

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** ax.tick_params: tick label rotation/appearance set karta hai

**L008:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
             name     base_value
0      fixed_bond  104506.332398
1      payer_swap     272.684588
2      short_zero  -40522.550510
3          caplet     340.336111
4  short_floorlet    -163.780407
5  payer_swaption    1698.630692
```

![P3 / cell5 / original saved PNG](assets/12_Phase3_Portfolio_Risk_cell05_output01.png)

> Interpretation / interview mein bolne layak: Base values signed: short zero and short floorlet negative. Position value signs are ownership, not losses.

### Cell 6

Cell ka kaam / result ka meaning: Key DV01 and quoted vol vega require separate axes units. A vol point=.01; a rate bp=.0001.

```python
001 | risk = report['curve_risk']
002 | fig, axes = plt.subplots(1, 2, figsize=(12, 4))
003 | buckets = risk['rate_dv01_down']
004 | axes[0].bar([x.replace('joint_zero_', '') for x in buckets], list(buckets.values()))
005 | axes[0].set(title='Joint curve key-rate DV01', ylabel='Currency per 1 bp down')
006 | axes[1].bar(['Black quote volatility'], [risk['vega_per_vol_point']], color='#e69532')
007 | axes[1].set(title='Common volatility sensitivity', ylabel='Currency per +1 percentage point')
008 | plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** risk mein result store karta hai: report se index/key/mask ['curve_risk'] select karta hai; parent object ko yahan change nahi karta

**L002:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** buckets mein result store karta hai: risk se index/key/mask ['rate_dv01_down'] select karta hai; parent object ko yahan change nahi karta

**L004:** axes[0].bar: categorical/numeric heights ka vertical bar chart banata hai

**L005:** axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L006:** axes[1].bar: categorical/numeric heights ka vertical bar chart banata hai

**L007:** axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L008:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P3 / cell6 / original saved PNG](assets/12_Phase3_Portfolio_Risk_cell06_output00.png)

> Interpretation / interview mein bolne layak: Key DV01 and quoted vol vega require separate axes units. A vol point=.01; a rate bp=.0001.

### Cell 8: Full repricing and approximations

Cell ka kaam / result ka meaning: Exact/linear/quadratic comparisons expose option nonlinearity. Quadratic helps many small scenarios yet combined stress still~96.71 error.

## Full repricing and approximations

The Hessian includes rate/volatility cross terms. Full repricing is primary;
linear/quadratic approximations can break down for large shocks or payoff kinks.

```python
001 | stress = pd.DataFrame(risk['scenarios'])
002 | display(stress[['name', 'exact_pnl', 'linear_pnl', 'quadratic_pnl', 'linear_error', 'quadratic_error']])
003 | fig, ax = plt.subplots(figsize=(12, 5))
004 | stress.set_index('name')[['exact_pnl', 'linear_pnl', 'quadratic_pnl']].plot.bar(ax=ax)
005 | ax.set(ylabel='Frozen-date P&L (currency)', title='Stress scenarios: nonlinear repricing versus Taylor approximations')
006 | ax.tick_params(axis='x', rotation=25)
007 | plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** stress mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** stress.set_index('name')[['exact_pnl', 'linear_pnl', 'quadratic_pnl']].plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L006:** ax.tick_params: tick label rotation/appearance set karta hai

**L007:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                 name    exact_pnl   linear_pnl  quadratic_pnl  linear_error  \
0    parallel_up_25bp  1544.264021  1490.816597    1548.035608    -53.447424
1  parallel_down_25bp -1430.501296 -1490.816597   -1433.597586    -60.315301
2           steepener  1525.821863  1489.634629    1527.601226    -36.187234
3     vol_up_5_points   342.092753   342.537639     342.153125      0.444886
4      combined_small   334.676994   332.417083     334.758439     -2.259911
5     combined_stress  3808.622463  3666.708471    3905.334573   -141.913992

   quadratic_error
0         3.771587
1        -3.096290
2         1.779363
3         0.060372
4         0.081445
5        96.712110
```

![P3 / cell8 / original saved PNG](assets/12_Phase3_Portfolio_Risk_cell08_output01.png)

> Interpretation / interview mein bolne layak: Exact/linear/quadratic comparisons expose option nonlinearity. Quadratic helps many small scenarios yet combined stress still~96.71 error.

### Cell 9

Cell ka kaam / result ka meaning: Fresh preview creates factor vector rates*.0001 plus vol*.01 and fully revalues each position. It does not rewrite archived baseline.

```python
001 | today, discount, projection, cash, options, models = example_market(report['config'])
002 | preview = CurveRevaluationPricer(cash + options, discount, projection,
003 |     keys=report['config']['key_tenors_years'], volatility_factor=True)
004 | shock = np.array([CURVE_SHOCK_BPS * 1e-4] * len(preview.keys) + [VOL_SHOCK_POINTS * .01])
005 | pnl = preview.pnl(shock[None, :])[0]
006 | display(pd.DataFrame({'position':preview.names, 'scenario_pnl':pnl}))
007 | fig, ax = plt.subplots()
008 | ax.bar(preview.names, pnl, color='#457f68')
009 | ax.axhline(0, color='black', linewidth=.7)
010 | ax.set(title=f'Editable preview: rates {CURVE_SHOCK_BPS:g} bp; vol {VOL_SHOCK_POINTS:g} points', ylabel='Full-repricing P&L')
011 | ax.tick_params(axis='x', rotation=20)
012 | plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** (today, discount, projection, cash, options, models) mein result store karta hai: example_market: explicit synthetic positions/curves/model objects construct karta hai

**L002:** preview mein result store karta hai: CurveRevaluationPricer: cash and supported rate-option portfolio ko curve/volatility-factor repricing adapter deta hai

**L003:** Argument keys: report['config'] se index/key/mask ['key_tenors_years'] select karta hai; parent object ko yahan change nahi karta; Argument volatility_factor: literal value True set/use karta hai; iski units aur role controls/cell context mein defined hain

**L004:** shock mein result store karta hai: np.array: values ko numerical array banata hai

**L005:** pnl mein result store karta hai: preview.pnl(shock[None, :]) se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**L006:** display: already computed object ko notebook output mein render karta hai

**L007:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L008:** ax.bar: categorical/numeric heights ka vertical bar chart banata hai

**L009:** ax.axhline: horizontal benchmark/threshold line draw karta hai

**L010:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L011:** ax.tick_params: tick label rotation/appearance set karta hai

**L012:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
         position  scenario_pnl
0      fixed_bond  -1193.156091
1      payer_swap   1136.187253
2      short_zero    703.521126
3          caplet    212.951412
4  short_floorlet     15.262080
5  payer_swaption   1004.074225
```

![P3 / cell9 / original saved PNG](assets/12_Phase3_Portfolio_Risk_cell09_output01.png)

> Interpretation / interview mein bolne layak: Fresh preview creates factor vector rates*.0001 plus vol*.01 and fully revalues each position. It does not rewrite archived baseline.

### Cell 11: Physical scenarios, Q valuation and tail risk

Cell ka kaam / result ka meaning: Compare method within same confidence. Synthetic historical95%VaR 503.42 versusMC464.55 reflects scenario/approximation differences, not certified true value.

## Physical scenarios, Q valuation and tail risk

The factor generator is explicitly synthetic and physical-measure labelled. It is
not the Q model's pricing simulation. Historical and Gaussian-MC losses use full
repricing; delta-normal uses the local gradient. ES contributions use portfolio
tail weights, and can differ from standalone risk. Sparse tails remain flagged.

```python
001 | forecasts = pd.DataFrame(report['market_risk']['models'])
002 | display(forecasts[['method', 'confidence', 'var', 'expected_shortfall']])
003 | fig, axes = plt.subplots(1, 2, figsize=(12, 4))
004 | for ax, confidence in zip(axes, [.95, .99]):
005 |     selected = forecasts[forecasts['confidence'] == confidence].set_index('method')
006 |     selected[['var', 'expected_shortfall']].plot.bar(ax=ax)
007 |     ax.set(title=f'{confidence:.0%} synthetic risk estimate', ylabel='Loss-positive currency')
008 |     ax.tick_params(axis='x', rotation=15)
009 | plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** forecasts mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** Har zip(axes, [0.95, 0.99]) item ko (ax, confidence) assign karke indented body repeat karta hai

**L005:** selected mein result store karta hai: forecasts[forecasts['confidence'] == confidence].set_index: chosen column ko row index banata hai

**L006:** selected[['var', 'expected_shortfall']].plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L007:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L008:** ax.tick_params: tick label rotation/appearance set karta hai

**L009:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
        method  confidence         var  expected_shortfall
0   historical        0.95  503.420439          614.071888
1  monte_carlo        0.95  464.551313          570.925533
2   parametric        0.95  472.762615          592.863392
3   historical        0.99  681.605287          688.019933
4  monte_carlo        0.99  652.422023          732.333660
5   parametric        0.99  668.637188          766.033903
```

![P3 / cell11 / original saved PNG](assets/12_Phase3_Portfolio_Risk_cell11_output01.png)

> Interpretation / interview mein bolne layak: Compare method within same confidence. Synthetic historical95%VaR 503.42 versusMC464.55 reflects scenario/approximation differences, not certified true value.

### Cell 12

Cell ka kaam / result ka meaning: Position losses sum per scenario before tail calculation. Histogram density not probability at one point; sparse historical tail remains limitation.

```python
001 | historical = pd.read_csv(OUT / 'study/historical_losses.csv').sum(axis=1)
002 | simulated = pd.read_csv(OUT / 'study/monte_carlo_losses.csv').sum(axis=1)
003 | fig, ax = plt.subplots()
004 | ax.hist(historical, bins=22, density=True, alpha=.5, label=f'Historical synthetic factors (n={len(historical)})')
005 | ax.hist(simulated, bins=35, density=True, alpha=.5, label=f'Gaussian P-factor MC (n={len(simulated)})')
006 | ax.set(xlabel='Loss (currency)', ylabel='Density', title='Full repricing loss distributions under two scenario sets')
007 | ax.legend(); plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** historical mein result store karta hai: pd.read_csv(OUT / 'study/historical_losses.csv').sum: selected entries add/count karta hai; boolean sum True count hota hai

**L002:** simulated mein result store karta hai: pd.read_csv(OUT / 'study/monte_carlo_losses.csv').sum: selected entries add/count karta hai; boolean sum True count hota hai

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** ax.hist: sample distribution histogram banata hai

**L005:** ax.hist: sample distribution histogram banata hai

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P3 / cell12 / original saved PNG](assets/12_Phase3_Portfolio_Risk_cell12_output00.png)

> Interpretation / interview mein bolne layak: Position losses sum per scenario before tail calculation. Histogram density not probability at one point; sparse historical tail remains limitation.

### Cell 14: Strictly lagged factor replay

Cell ka kaam / result ka meaning: Six dates demonstrate training-before-evaluation mechanics. Two exceptions among few observations cannot establish calibrated long-run frequency.

## Strictly lagged factor replay

Each training window ends before its realized factor date. The valuation date and
portfolio stay frozen. The default six forecasts are a demonstration, not coverage
certification; stride-separated observations do not form adjacent exception pairs.

```python
001 | replay = pd.DataFrame(report['backtest']['rows'])
002 | display(replay[['date', 'training_end', 'method', 'var', 'realized_loss', 'exception']])
003 | fig, ax = plt.subplots()
004 | for method, group in replay.groupby('method'):
005 |     ax.plot(pd.to_datetime(group['date']), group['var'], marker='o', label=method + ' VaR')
006 | realized = replay.drop_duplicates('date')
007 | ax.plot(pd.to_datetime(realized['date']), realized['realized_loss'], marker='x', color='black', label='Realized synthetic factor loss')
008 | ax.set(title='Lagged replay on a frozen-date portfolio (six forecasts)', ylabel='Loss-positive currency')
009 | ax.legend(); fig.autofmt_xdate(); plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** replay mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** Har replay.groupby('method') item ko (method, group) assign karke indented body repeat karta hai

**L005:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L006:** realized mein result store karta hai: replay.drop_duplicates: declared keys ke duplicate rows remove karta hai

**L007:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L008:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L009:** ax.legend: series labels show karta hai; fig.autofmt_xdate: date-axis labels readable rotate karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
          date training_end       method         var  realized_loss  exception
0   2024-04-30   2024-04-29   historical  501.400782    -165.456706      False
1   2024-04-30   2024-04-29  monte_carlo  445.666559    -165.456706      False
2   2024-04-30   2024-04-29   parametric  476.144249    -165.456706      False
3   2024-05-10   2024-05-09   historical  554.663868     139.998152      False
4   2024-05-10   2024-05-09  monte_carlo  433.850015     139.998152      False
5   2024-05-10   2024-05-09   parametric  482.214786     139.998152      False
6   2024-05-20   2024-05-19   historical  501.400782    -105.426264      False
7   2024-05-20   2024-05-19  monte_carlo  453.409555    -105.426264      False
8   2024-05-20   2024-05-19   parametric  482.792441    -105.426264      False
9   2024-05-30   2024-05-29   historical  534.480596     503.420439      False
10  2024-05-30   2024-05-29  monte_carlo  487.006510     503.420439       True
11  2024-05-30   2024-05-29   parametric  485.585507     503.420439       True
12  2024-06-09   2024-06-08   historical  534.480596      -1.254073      False
13  2024-06-09   2024-06-08  monte_carlo  504.091100      -1.254073      False
14  2024-06-09   2024-06-08   parametric  503.312624      -1.254073      False
15  2024-06-19   2024-06-18   historical  485.450807      33.682780      False
16  2024-06-19   2024-06-18  monte_carlo  465.355122      33.682780      False
17  2024-06-19   2024-06-18   parametric  481.069048      33.682780      False
```

![P3 / cell14 / original saved PNG](assets/12_Phase3_Portfolio_Risk_cell14_output01.png)

> Interpretation / interview mein bolne layak: Six dates demonstrate training-before-evaluation mechanics. Two exceptions among few observations cannot establish calibrated long-run frequency.

### Cell 16: Curve risk is not short-rate-state risk

Cell ka kaam / result ka meaning: HW curve refit versus state-only shock changes different model inputs. Same 25bp label does not mean same economic scenario.

## Curve risk is not short-rate-state risk

Hull-White curve shocks refit its deterministic shift and freeze a/sigma. State
shocks freeze the shift and change r0. Their discount exposures are T and B(a,T),
respectively. Natural cubic curve-node risk also differs from linear-hat risk.

```python
001 | curve_pnl = report['hull_white_curve_risk']['scenarios'][0]['exact_pnl']
002 | state_pnl = report['state_risks']['hull_white']['scenarios'][0]['exact_pnl']
003 | fig, ax = plt.subplots()
004 | ax.bar(['Parallel initial curve +25 bp\n(refit shift; fixed a/sigma)', 'Initial short rate +25 bp\n(frozen shift/parameters)'], [curve_pnl, state_pnl], color=['#365f91', '#d68938'])
005 | ax.set(title='Same portfolio and shock size, different risk definitions', ylabel='Full-repricing P&L')
006 | plt.tight_layout(); plt.show()
007 | display(pd.DataFrame([{'model':k, 'state_dv01':v['rate_dv01_down']['initial_short_rate'], 'positions':len(v['positions'])}
008 |                       for k,v in report['state_risks'].items()]))
```

#### Line-by-line explanation

**L001:** curve_pnl mein result store karta hai: report['hull_white_curve_risk']['scenarios'][0] se index/key/mask ['exact_pnl'] select karta hai; parent object ko yahan change nahi karta

**L002:** state_pnl mein result store karta hai: report['state_risks']['hull_white']['scenarios'][0] se index/key/mask ['exact_pnl'] select karta hai; parent object ko yahan change nahi karta

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** ax.bar: categorical/numeric heights ka vertical bar chart banata hai

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L006:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L007:** display: already computed object ko notebook output mein render karta hai

**L008:** report['state_risks'].items: mapping ke key/value pairs iterate karta hai; previous multiline statement ka continued part

#### Saved notebook outputs (not recomputed by this PDF build)

![P3 / cell16 / original saved PNG](assets/12_Phase3_Portfolio_Risk_cell16_output00.png)

```text
        model  state_dv01  positions
0     vasicek  -14.007371          6
1         cir    1.287926          3
2  hull_white  -19.935250          6
```

> Interpretation / interview mein bolne layak: HW curve refit versus state-only shock changes different model inputs. Same 25bp label does not mean same economic scenario.

### Cell 17

Cell ka kaam / result ka meaning: Central bump ladder versus quadrature/five-point reference checks numerical derivatives. Log scale display floor1e-14 avoids log 0; it does not change underlying error.

```python
001 | convergence = pd.read_csv(OUT / 'greek_convergence.csv')
002 | fig, ax = plt.subplots()
003 | for name, group in convergence.groupby('instrument'):
004 |     ax.loglog(group['bump'] * 1e4, np.maximum(np.abs(group['error']), 1e-14), 'o-', label=name)
005 | ax.set(xlabel='Central curve bump (bp)', ylabel='Absolute DV01 discrepancy (currency/bp)',
006 |        title='Bump ladder versus separate quadrature/five-point reference')
007 | ax.legend(); plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** convergence mein result store karta hai: pd.read_csv: saved CSV ko read karta hai; is call se model fit ya live download nahi hota

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har convergence.groupby('instrument') item ko (name, group) assign karke indented body repeat karta hai

**L004:** ax.loglog: both axes log-scale par values plot karta hai

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L006:** Argument title: literal value 'Bump ladder versus separate quadrature/five-point reference' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L007:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P3 / cell17 / original saved PNG](assets/12_Phase3_Portfolio_Risk_cell17_output00.png)

> Interpretation / interview mein bolne layak: Central bump ladder versus quadrature/five-point reference checks numerical derivatives. Log scale display floor1e-14 avoids log 0; it does not change underlying error.

### Cell 19: CIR option uncertainty and calibration governance

Cell ka kaam / result ka meaning: CIR finite bump sensitivities compare PDE refinement with MC estimate and SE. Parameter units differ; sampler and grid budget constraints remain.

## CIR option uncertainty and calibration governance

CIR option MC is excluded from deterministic VaR ranks. Its finite-bump sensitivity
reports sampling uncertainty separately from discount integration, finite-bump and
PDE grid errors. The following intervals are sampling-only.

```python
001 | cir = pd.read_csv(OUT / 'cir_sensitivity_reference.csv')
002 | fig, axes = plt.subplots(1, 2, figsize=(12, 4))
003 | for ax, (parameter, group) in zip(axes, cir.groupby('parameter')):
004 |     ax.plot(group['grid_points'], group['finite_bump_reference'], 'o-', label='PDE finite-bump reference')
005 |     row = group.iloc[-1]
006 |     ax.axhline(row['mc_sensitivity'], color='#df9236', label='MC estimate')
007 |     ax.axhspan(row['mc_sensitivity']-1.96*row['mc_standard_error'], row['mc_sensitivity']+1.96*row['mc_standard_error'], alpha=.15, color='#df9236', label='95% sampling interval')
008 |     ax.set(title=parameter, xlabel='PDE rate-grid points', ylabel='Sensitivity per named decimal parameter')
009 |     ax.legend(fontsize=8)
010 | plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** cir mein result store karta hai: pd.read_csv: saved CSV ko read karta hai; is call se model fit ya live download nahi hota

**L002:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har zip(axes, cir.groupby('parameter')) item ko (ax, (parameter, group)) assign karke indented body repeat karta hai

**L004:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L005:** row mein result store karta hai: group.iloc se index/key/mask [-1] select karta hai; parent object ko yahan change nahi karta

**L006:** ax.axhline: horizontal benchmark/threshold line draw karta hai

**L007:** ax.axhspan: specified horizontal band shade karta hai

**L008:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L009:** ax.legend: series labels show karta hai

**L010:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P3 / cell19 / original saved PNG](assets/12_Phase3_Portfolio_Risk_cell19_output00.png)

> Interpretation / interview mein bolne layak: CIR finite bump sensitivities compare PDE refinement with MC estimate and SE. Parameter units differ; sampler and grid budget constraints remain.

### Cell 20

Cell ka kaam / result ka meaning: Residual fit, identification and monitoring separate. Flagged parameter change retained even while synthetic prices fit; numerical acceptance not live approval.

```python
001 | cal = report['validation']['calibration_diagnostics']
002 | monitor = pd.DataFrame(report['validation']['monitoring']['parameters'])
003 | display(pd.DataFrame(cal).T)
004 | display(monitor)
005 | fig, axes = plt.subplots(1, 2, figsize=(12, 4))
006 | axes[0].bar(list(cal), [max(v['residual_max'], 1e-18) for v in cal.values()])
007 | axes[0].set_yscale('log'); axes[0].axhline(1e-7, color='red', linestyle='--', label='Price-fit tolerance')
008 | axes[0].set(title='Synthetic calibration maximum residual', ylabel='Absolute price error'); axes[0].legend()
009 | axes[1].bar(monitor['parameter'], monitor['relative_change']*100)
010 | axes[1].axhline(25, color='red', linestyle='--', label='Review threshold')
011 | axes[1].set(title='Synthetic parameter monitoring: flagged change retained', ylabel='Absolute relative change (%)'); axes[1].legend()
012 | plt.tight_layout(); plt.show()
013 | display(pd.DataFrame(report['validation']['findings'])[['model_id','category','severity','description']])
014 | print(report['validation']['decision'])
```

#### Line-by-line explanation

**L001:** cal mein result store karta hai: report['validation'] se index/key/mask ['calibration_diagnostics'] select karta hai; parent object ko yahan change nahi karta

**L002:** monitor mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** display: already computed object ko notebook output mein render karta hai

**L005:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L006:** axes[0].bar: categorical/numeric heights ka vertical bar chart banata hai

**L007:** axes[0].set_yscale: y-axis scale set karta hai; axes[0].axhline: horizontal benchmark/threshold line draw karta hai

**L008:** axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; axes[0].legend: series labels show karta hai

**L009:** axes[1].bar: categorical/numeric heights ka vertical bar chart banata hai

**L010:** axes[1].axhline: horizontal benchmark/threshold line draw karta hai

**L011:** axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; axes[1].legend: series labels show karta hai

**L012:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L013:** display: already computed object ko notebook output mein render karta hai

**L014:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                           status residual_mean residual_rmse residual_max  \
vasicek     accepted_research_fit          -0.0           0.0          0.0
cir         accepted_research_fit          -0.0           0.0          0.0
hull_white  accepted_research_fit           0.0           0.0          0.0

           acceptance_tolerance successful_starts total_starts  \
vasicek                     0.0                 2            2
cir                         0.0                 2            2
hull_white                  0.0                 2            2

           parameter_range_across_successful_starts weak_identification  \
vasicek                             [0.0, 0.0, 0.0]               False
cir                                 [0.0, 0.0, 0.0]               False
hull_white                               [0.0, 0.0]               False

           at_boundary                                     interpretation
vasicek          False  Residual acceptance and local identification a...
cir              False  Residual acceptance and local identification a...
hull_white       False  Residual acceptance and local identification a...
```

```text
  parameter  previous  current  relative_change  threshold  absolute_floor  \
0         a     0.200    0.205         0.025000       0.25        0.000001
1     sigma     0.012    0.017         0.416667       0.25        0.000001

   alert
0  False
1   True
```

![P3 / cell20 / original saved PNG](assets/12_Phase3_Portfolio_Risk_cell20_output02.png)

```text
           model_id    category severity  \
0  revaluation_risk       scope     high
1               cir   numerical   medium
2        hull_white  monitoring   medium

                                         description
0  No independent human approval or prospective t...
1  CIR option sampling error is separate from int...
2  Synthetic parameter snapshot breached the decl...
```

```text
{'technical_checks': 'passed', 'research_disposition': 'research_only_with_restrictions', 'material_findings': 1, 'live_approved': False, 'organizational_independence': 'not_established', 'reason': 'Separate reference code provides technical challenge. The same project/developer supplies both roles; no external independent validator or human approval is claimed.'}
```

> Interpretation / interview mein bolne layak: Residual fit, identification and monitoring separate. Flagged parameter change retained even while synthetic prices fit; numerical acceptance not live approval.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### revaluation_risk

> Algorithm ko samjho: Scenario adapter supplies position values under rate/vol factors; finite bump gradient and full Hessian assembled, signed positions aggregate. Factor units recorded; exact shock P&L compared with Taylor approximations.

Source: [src/fi_platform/risk/revaluation.py#L227](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/risk/revaluation.py#L227). Exact source lines 227-257.

```python
0227 | def revaluation_risk(pricer, scenarios=()):
0228 |     """Full cross-factor Hessian, bump ladder and exact/approximate stress P&L."""
0229 |     delta, gamma = pricer.derivatives()
0230 |     total_delta, total_gamma = delta.sum(axis=0), gamma.sum(axis=0)
0231 |     ladder = []
0232 |     for scale in (4., 2., 1., .5):
0233 |         d, g = pricer.derivatives(pricer.bumps*scale, hessian=False)
0234 |         ladder.append({'scale':scale, 'bumps':(pricer.bumps*scale).tolist(), 'delta':d.sum(axis=0).tolist(),
0235 |                        'diagonal_gamma':np.diag(g.sum(axis=0)).tolist()})
0236 |     rows = [];names = set()
0237 |     for item in scenarios:
0238 |         if set(item) != {'name', 'shocks'} or not isinstance(item['name'], str) or not item['name'].strip() or item['name'] in names:
0239 |             raise ValueError('Stress scenarios need unique names and explicit shocks')
0240 |         names.add(item['name']);x = pricer._shock(item['shocks']);pnl = pricer.pnl(x[None, :])[0]
0241 |         linear = float(total_delta@x);quadratic = linear+.5*float(x@total_gamma@x)
0242 |         rows.append({'name':item['name'], 'shocks':x.tolist(), 'exact_pnl':float(pnl.sum()),
0243 |                      'linear_pnl':linear, 'quadratic_pnl':quadratic, 'position_pnl':dict(zip(pricer.names, map(float, pnl))),
0244 |                      'linear_error':linear-float(pnl.sum()), 'quadratic_error':quadratic-float(pnl.sum())})
0245 |     positions = []
0246 |     for i, name in enumerate(pricer.names):
0247 |         positions.append({'name':name, 'base_value':float(pricer.base_values[i]), 'delta':delta[i].tolist(), 'hessian':gamma[i].tolist()})
0248 |     return {'valuation_date':str(pricer.valuation_date), 'currency':pricer.currency, 'factor_names':list(pricer.factor_names),
0249 |             'base_value':float(pricer.base_values.sum()), 'gross_absolute_value':float(np.abs(pricer.base_values).sum()),
0250 |             'delta_per_decimal_factor':total_delta.tolist(), 'hessian_per_decimal_factors':total_gamma.tolist(),
0251 |             'rate_dv01_down':{name:float(-total_delta[i]*BP) for i, name in enumerate(pricer.factor_names) if name != 'black_volatility'},
0252 |             'vega_per_vol_point':float(total_delta[-1]*.01) if pricer.factor_names[-1] == 'black_volatility' else None,
0253 |             'positions':positions, 'bump_ladder':ladder, 'scenarios':rows, 'policy':pricer.policy,
0254 |             'limitations':['Frozen valuation date; no theta/carry/settlement or trading P&L.',
0255 |                            'Finite-difference truncation/roundoff and interpolation/model risk remain.',
0256 |                            'Full repricing is primary; Taylor approximations can fail for large shocks or payoff kinks.'],
0257 |             'live_risk_approved':False}
```

**Source L227:** Function revaluation_risk(pricer, scenarios=()) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L228:** literal value 'Full cross-factor Hessian, bump ladder and exact/approximate stress P&L.' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L229:** (delta, gamma) mein result store karta hai: pricer.derivatives ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L230:** (total_delta, total_gamma) mein result store karta hai: Ordered values/grouping (delta.sum(axis=0), gamma.sum(axis=0)) construct karta hai

**Source L231:** ladder mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L232:** Har (4.0, 2.0, 1.0, 0.5) item ko scale assign karke indented body repeat karta hai

**Source L233:** (d, g) mein result store karta hai: pricer.derivatives ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L234:** ladder.append: one item list mein add karta hai

**Source L235:** Argument axis: literal value 0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L236:** rows mein result store karta hai: Ordered values/grouping [] construct karta hai; names mein result store karta hai: set: unique values ka set banata hai

**Source L237:** Har scenarios item ko item assign karke indented body repeat karta hai

**Source L238:** Condition set(item) != {'name', 'shocks'} or not isinstance(item['name'], str) or (not item['name'].strip()) or (item['name'] in names) true ho toh indented branch execute; otherwise else/next statement

**Source L239:** ValueError('Stress scenarios need unique names and explicit shocks') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L240:** names.add ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; x mein result store karta hai: pricer._shock ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; pnl mein result store karta hai: pricer.pnl(x[None, :]) se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**Source L241:** linear mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; quadratic mein result store karta hai: linear aur 0.5 * float(x @ total_gamma @ x) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L242:** rows.append: one item list mein add karta hai

**Source L243:** dict: dictionary banata/copy karta hai; previous multiline statement ka continued part

**Source L244:** quadratic aur float(pnl.sum()) par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L245:** positions mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L246:** Har enumerate(pricer.names) item ko (i, name) assign karke indented body repeat karta hai

**Source L247:** positions.append: one item list mein add karta hai

**Source L248:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'valuation_date', 'currency', 'factor_names', 'base_value', 'gross_absolute_value', 'delta_per_decimal_factor', 'hessian_per_decimal_factors', 'rate_dv01_down', 'vega_per_vol_point', 'positions', 'bump_ladder', 'scenarios', 'policy', 'limitations', 'live_risk_approved'

**Source L249:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L250:** literal value 'hessian_per_decimal_factors' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L251:** Comprehension: (i, name) ko enumerate(pricer.factor_names) se iterate aur name != 'black_volatility' filter; har retained item se name: float(-total_delta[i] * BP) mapping entry banata hai; previous multiline statement ka continued part

**Source L252:** pricer.factor_names[-1] == 'black_volatility' true ho toh float(total_delta[-1] * 0.01), otherwise None choose karta hai; previous multiline statement ka continued part

**Source L253:** literal value 'bump_ladder' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L254:** Ordered values/grouping ['Frozen valuation date; no theta/carry/settlement or trading P&L.', 'Finite-difference truncation/roundoff and interpolation/model risk remain.', 'Full repricing is primary; Taylor approximations can fail for large shocks or payoff kinks.'] construct karta hai; previous multiline statement ka continued part

**Source L255:** literal value 'Finite-difference truncation/roundoff and interpolation/model risk remain.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L256:** literal value 'Full repricing is primary; Taylor approximations can fail for large shocks or payoff kinks.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L257:** literal value 'live_risk_approved' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

### forecast_revaluation

> Algorithm ko samjho: Historical factor shocks or Gaussian draws go through full repricing; loss=-P&L. Parametric path instead uses local delta. Same confidence/horizon required before comparison.

Source: [src/fi_platform/market_risk/revaluation.py#L33](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/market_risk/revaluation.py#L33). Exact source lines 33-47.

```python
0033 | def forecast_revaluation(pricer, history, confidences=(.95, .99), *, simulations=2000, seed=17, horizon=1, mean_policy='zero'):
0034 |     if not isinstance(history, FactorHistory) or tuple(pricer.factor_names) != history.factor_names:
0035 |         raise ValueError('History columns must match named pricing factors in exact order')
0036 |     integer(simulations, 'Simulations', 2);integer(seed, 'Seed', 0);integer(horizon, 'Horizon')
0037 |     if simulations > 10000 or seed >= 2**63 or horizon > 20 or len(history.dates) > 20000:
0038 |         raise ValueError('Bounded research budget: <=10000 draws, <=20 horizon observations, <=20000 history rows')
0039 |     result, losses = forecast(pricer, history.changes, confidences, horizon=horizon, simulations=simulations, seed=seed, mean_policy=mean_policy)
0040 |     result.update(factor_names=list(history.factor_names), scenario_measure='P', valuation_measure='Q',
0041 |                   data_label=history.data_label, source=history.source, pricing_policy=pricer.policy,
0042 |                   history_start=str(history.dates[0]), history_end=str(history.dates[-1]),
0043 |                   factor_contract='Additive decimal curve/state/volatility changes in named order; horizon counts observations, not calendar days.',
0044 |                   scenario_rejection='Any out-of-domain scenario aborts the request; no clipping, fallback model or discarded draws.',
0045 |                   live_risk_approved=False)
0046 |     result['monte_carlo']['distribution'] = 'iid Gaussian physical factor increments; includes curve/state/vol factors as named; not Q pricing paths'
0047 |     return result, losses
```

**Source L33:** Function forecast_revaluation(pricer, history, confidences=(0.95, 0.99), *, simulations=2000, seed=17, horizon=1, mean_policy='zero') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L34:** Condition not isinstance(history, FactorHistory) or tuple(pricer.factor_names) != history.factor_names true ho toh indented branch execute; otherwise else/next statement

**Source L35:** ValueError('History columns must match named pricing factors in exact order') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L36:** integer ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; integer ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; integer ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L37:** Condition simulations > 10000 or seed >= 2 ** 63 or horizon > 20 or (len(history.dates) > 20000) true ho toh indented branch execute; otherwise else/next statement

**Source L38:** ValueError('Bounded research budget: <=10000 draws, <=20 horizon observations, <=20000 history rows') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L39:** (result, losses) mein result store karta hai: forecast ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L40:** result.update: named entries supplied values se update karta hai

**Source L41:** Argument data_label: history ka attribute data_label read karta hai; Argument source: history ka attribute source read karta hai; Argument pricing_policy: pricer ka attribute policy read karta hai

**Source L42:** Argument history_start: str: text representation banata hai; Argument history_end: str: text representation banata hai

**Source L43:** Argument factor_contract: literal value 'Additive decimal curve/state/volatility changes in named order; horizon counts observations, not calendar days.' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L44:** Argument scenario_rejection: literal value 'Any out-of-domain scenario aborts the request; no clipping, fallback model or discarded draws.' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L45:** Argument live_risk_approved: literal value False set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L46:** result['monte_carlo']['distribution'] mein result store karta hai: literal value 'iid Gaussian physical factor increments; includes curve/state/vol factors as named; not Q pricing paths' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L47:** Caller ko return deta hai: Ordered values/grouping (result, losses) construct karta hai

### calibration_diagnostics

> Algorithm ko samjho: Fit residual summary and threshold acceptance separated from multistart parameter dispersion, Jacobian identification and boundary flags. accepted_research_fit label not production approval.

Source: [src/fi_platform/validation/derivatives_risk.py#L23](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/validation/derivatives_risk.py#L23). Exact source lines 23-39.

```python
0023 | def calibration_diagnostics(report):
0024 |     if report.get('measure') != 'Q' or report.get('status') not in ('completed', 'poor_fit'):
0025 |         return {'status':'blocked', 'reason':'Successful Q price fit evidence required'}
0026 |     residuals = np.asarray(report['residuals'], dtype=float)
0027 |     starts = report['starts'];params = np.asarray([s['parameters'] for s in starts if s['optimizer_success']], dtype=float)
0028 |     if residuals.ndim != 1 or not len(residuals) or not np.isfinite(residuals).all() or params.ndim != 2 or not np.isfinite(params).all():
0029 |         raise ValueError('Finite residuals and successful starting-point outcomes required')
0030 |     maximum = float(np.max(np.abs(residuals)))
0031 |     tolerance = report['acceptance_tolerance']
0032 |     if not np.isfinite(tolerance) or tolerance <= 0:raise ValueError('Positive calibration tolerance required')
0033 |     accepted = report['status'] == 'completed' and maximum <= tolerance
0034 |     return {'status':'accepted_research_fit' if accepted else 'blocked', 'residual_mean':float(residuals.mean()),
0035 |             'residual_rmse':float(np.sqrt(np.mean(residuals**2))), 'residual_max':maximum,
0036 |             'acceptance_tolerance':tolerance, 'successful_starts':len(params), 'total_starts':len(starts),
0037 |             'parameter_range_across_successful_starts':np.ptp(params, axis=0).tolist(),
0038 |             'weak_identification':bool(report['weak_identification']), 'at_boundary':bool(report['at_boundary']),
0039 |             'interpretation':'Residual acceptance and local identification are separate. Parameter range includes poor-fit optimizer successes; inspect their residuals before interpreting dispersion.'}
```

**Source L23:** Function calibration_diagnostics(report) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L24:** Condition report.get('measure') != 'Q' or report.get('status') not in ('completed', 'poor_fit') true ho toh indented branch execute; otherwise else/next statement

**Source L25:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'status', 'reason'

**Source L26:** residuals mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L27:** starts mein result store karta hai: report se index/key/mask ['starts'] select karta hai; parent object ko yahan change nahi karta; params mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L28:** Condition residuals.ndim != 1 or not len(residuals) or (not np.isfinite(residuals).all()) or (params.ndim != 2) or (not np.isfinite(params).all()) true ho toh indented branch execute; otherwise else/next statement

**Source L29:** ValueError('Finite residuals and successful starting-point outcomes required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L30:** maximum mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L31:** tolerance mein result store karta hai: report se index/key/mask ['acceptance_tolerance'] select karta hai; parent object ko yahan change nahi karta

**Source L32:** Condition not np.isfinite(tolerance) or tolerance <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Positive calibration tolerance required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L33:** accepted mein result store karta hai: report['status'] == 'completed' and maximum <= tolerance logical conditions combine karta hai; and/or short-circuit scalar logic hai

**Source L34:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'status', 'residual_mean', 'residual_rmse', 'residual_max', 'acceptance_tolerance', 'successful_starts', 'total_starts', 'parameter_range_across_successful_starts', 'weak_identification', 'at_boundary', 'interpretation'

**Source L35:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L36:** literal value 'acceptance_tolerance' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L37:** Argument axis: literal value 0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L38:** bool ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; previous multiline statement ka continued part

**Source L39:** literal value 'Residual acceptance and local identification are separate. Parameter range includes poor-fit optimizer successes; inspect their residuals before interpreting dispersion.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

### rolling_revaluation_backtest

> Algorithm ko samjho: For forecast date only prior factor history enters calibration; next actual factor shock is outcome. Frozen portfolio means no aging/carry. Sparse forecasts restrict statistical claims even when chronology assertion passes.

Source: [src/fi_platform/market_risk/revaluation.py#L50](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/market_risk/revaluation.py#L50). Exact source lines 50-83.

```python
0050 | def rolling_revaluation_backtest(pricer, history, *, lookback=100, stride=5, simulations=512, seed=71, confidences=(.95,)):
0051 |     if not isinstance(history, FactorHistory) or tuple(pricer.factor_names) != history.factor_names:
0052 |         raise ValueError('Matching physical factor history required')
0053 |     integer(lookback, 'Lookback', 20);integer(stride, 'Stride');integer(simulations, 'Simulations', 2)
0054 |     indices = list(range(lookback, len(history.dates), stride))
0055 |     if not 2 <= len(indices) <= 100 or simulations > 2000:
0056 |         raise ValueError('Need 2..100 replay forecasts and <=2000 MC draws per forecast')
0057 |     rows = []
0058 |     for i in indices:
0059 |         training = FactorHistory(history.dates[i-lookback:i], history.changes[i-lookback:i], history.factor_names,
0060 |                                  history.measure, history.source, history.data_label)
0061 |         result, _ = forecast_revaluation(pricer, training, confidences, simulations=simulations, seed=seed+i)
0062 |         loss = float(pricer.losses(history.changes[i:i+1]).sum())
0063 |         for model in result['models']:
0064 |             c, var, es = model['confidence'], model['var'], model['expected_shortfall']
0065 |             rows.append({'date':str(history.dates[i]), 'forecast_as_of':str(training.dates[-1]),
0066 |                          'training_start':str(training.dates[0]), 'training_end':str(training.dates[-1]),
0067 |                          'method':model['method'], 'confidence':c, 'var':var, 'expected_shortfall':es,
0068 |                          'realized_loss':loss, 'exception':loss > var, 'sequence_index':i,
0069 |                          'quantile_loss':float((c-float(loss < var))*(loss-var)),
0070 |                          'es_tail_residual':float((loss-var)*(loss > var)/(1-c)-(es-var))})
0071 |     summaries = []
0072 |     for method in ('historical', 'parametric', 'monte_carlo'):
0073 |         for c in confidences:
0074 |             selected = [r for r in rows if r['method'] == method and r['confidence'] == c]
0075 |             flags = np.array([r['exception'] for r in selected], dtype=bool)
0076 |             summaries.append({'method':method, 'confidence':c,
0077 |                               **coverage_tests(flags, c, np.diff(indices) == 1),
0078 |                               'mean_quantile_loss':float(np.mean([r['quantile_loss'] for r in selected])),
0079 |                               'mean_es_tail_residual':float(np.mean([r['es_tail_residual'] for r in selected]))})
0080 |     return {'rows':rows, 'summaries':summaries, 'lookback':lookback, 'stride':stride,
0081 |             'forecast_count':len(indices), 'valuation_date':str(pricer.valuation_date),
0082 |             'interpretation':'Strictly lagged synthetic/public factor replay on one frozen-date portfolio. No time roll, cash-flow lifecycle or actual trading returns. Nonadjacent forecasts are excluded from transition tests; ES residual is descriptive.',
0083 |             'live_risk_approved':False}
```

**Source L50:** Function rolling_revaluation_backtest(pricer, history, *, lookback=100, stride=5, simulations=512, seed=71, confidences=(0.95,)) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L51:** Condition not isinstance(history, FactorHistory) or tuple(pricer.factor_names) != history.factor_names true ho toh indented branch execute; otherwise else/next statement

**Source L52:** ValueError('Matching physical factor history required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L53:** integer ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; integer ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; integer ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L54:** indices mein result store karta hai: list: iterable ko list banata hai

**Source L55:** Condition not 2 <= len(indices) <= 100 or simulations > 2000 true ho toh indented branch execute; otherwise else/next statement

**Source L56:** ValueError('Need 2..100 replay forecasts and <=2000 MC draws per forecast') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L57:** rows mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L58:** Har indices item ko i assign karke indented body repeat karta hai

**Source L59:** training mein result store karta hai: FactorHistory ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L60:** history ka attribute data_label read karta hai; previous multiline statement ka continued part

**Source L61:** (result, _) mein result store karta hai: forecast_revaluation ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L62:** loss mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L63:** Har result['models'] item ko model assign karke indented body repeat karta hai

**Source L64:** (c, var, es) mein result store karta hai: Ordered values/grouping (model['confidence'], model['var'], model['expected_shortfall']) construct karta hai

**Source L65:** rows.append: one item list mein add karta hai

**Source L66:** str: text representation banata hai; previous multiline statement ka continued part

**Source L67:** literal value 'expected_shortfall' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L68:** literal value 'sequence_index' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L69:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L70:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L71:** summaries mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L72:** Har ('historical', 'parametric', 'monte_carlo') item ko method assign karke indented body repeat karta hai

**Source L73:** Har confidences item ko c assign karke indented body repeat karta hai

**Source L74:** selected mein result store karta hai: Comprehension: r ko rows se iterate aur r['method'] == method and r['confidence'] == c filter; har retained item se r banata hai

**Source L75:** flags mein result store karta hai: np.array: values ko numerical array banata hai

**Source L76:** summaries.append: one item list mein add karta hai

**Source L77:** coverage_tests ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; previous multiline statement ka continued part

**Source L78:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L79:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L80:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'rows', 'summaries', 'lookback', 'stride', 'forecast_count', 'valuation_date', 'interpretation', 'live_risk_approved'

**Source L81:** str: text representation banata hai; previous multiline statement ka continued part

**Source L82:** literal value 'Strictly lagged synthetic/public factor replay on one frozen-date portfolio. No time roll, cash-flow lifecycle or actual trading returns. Nonadjacent forecasts are excluded from transition tests; ES residual is descriptive.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L83:** literal value 'live_risk_approved' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

## 7. Interview questions aur suggested answers

### 1. Q simulation se historical VaR?

Only if explicit transformation/real-world scenario justification. Here P factors and Q valuation separated.

### 2. Why second-order worse under stress sometimes?

Taylor local approximation; higher derivatives and payoff shape matter far from base.

### 3. Same 25bp gives different HW P&L?

State shock versus refitted initial curve shock are different model transformations.

### 4. Portfolio ES hedge contribution negative?

Position offsets portfolio losses on portfolio-tail scenarios; no universal guaranteed hedge.

### 5. Six-date replay validates risk model?

It checks chronological mechanics/accounting, not statistically strong operational performance.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: Rate 25bp and vol 5points decimal?

Pehle khud solve karo. Checkpoint: .0025 and.05, respectively.

### Exercise 2: Double scenario small shock?

Pehle khud solve karo. Checkpoint: Linear term doubles; quadratic term 4x. Full payoff higher-order response can differ.

### Exercise 3: Portfolio sign reverse?

Pehle khud solve karo. Checkpoint: P&L reverses scenario-wise; tail ordering changes, so old ES contributions cannot just be reused.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 12_Phase3_Portfolio_Risk.ipynb --minimum-plots 11 --output-dir .tmp/learning-rerun-p3
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/upgrade_phase3_report.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_phase3_report.md)

[docs/model_development_learning_guide/09_portfolio_revaluation_and_risk.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/model_development_learning_guide/09_portfolio_revaluation_and_risk.md)

[docs/model_development_learning_guide/10_numerical_validation_and_governance.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/model_development_learning_guide/10_numerical_validation_and_governance.md)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
