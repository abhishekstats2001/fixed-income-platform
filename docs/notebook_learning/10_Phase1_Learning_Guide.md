# P1 | Vasicek, CIR aur Hull-White short-rate models

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [10_Phase1_Short_Rate_Models.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/10_Phase1_Short_Rate_Models.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

Phase 1 deterministic yield-curve interpolation se stochastic model development ki taraf badhta hai. Short rate r(t) random process hai; bond price Q measure mein expected exp(-integral r ds) hai. Historical P estimation aur pricing Q calibration ka purpose separate hai.

Notebook saved calibration/reference evidence read karta hai, aur100 paths with 128 steps fresh simulate karta hai. Conditional mean line theoretical expectation hai, ek realised sample path nahi. Synthetic initial curve and synthetic rate histories explicitly labelled hain.

## 2. Input se output tak flow

Model parameters/measure -> exact state or controlled scheme -> integrated short rate -> discount payoff -> analytical bond comparison -> P estimation/Q calibration -> residual/identification diagnostics.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### Vasicek

dr=kappa(theta-r)dt+sigma dW. Conditional mean theta+(r0-theta)e^(-kappa t); variance sigma^2(1-e^(-2kappa t))/(2kappa). Gaussian permits negative rates.

### Exact versus Euler

Exact transition avoids state-discretisation bias for this SDE. Euler is comparison; neither exact states alone nor fine grid automatically makes CIR discount integral exact.

### CIR

dr=kappa(theta-r)dt+sigma sqrt(r)dW. Noncentral chi-square transition nonnegative; Feller 2*kappa*theta>=sigma^2 controls boundary attainability, not blanket validity.

### Hull-White

Time-dependent shift fits supported smooth initial discount curve. Gaussian OU factor plus deterministic shift; initial curve fit does not independently identify option volatility.

### Pricing expectation

If integrated Vasicek rate I Gaussian(mean m,var v), E[e^-I]=exp(-m+v/2). Using exp(-E[I]) ignores convexity adjustment.

### Measures

P fits historical dynamics; Q calibrates valuation instruments. Synthetic Q bond fit not evidence that historical theta equals pricing theta.

## 4. Actual recorded results: kya conclude kar sakte hain

Stored Phase 1 validation 38 numerical checks. Hull-White initial-curve error, Q-fit residuals and P-estimation residuals are separate displayed quantities.

Fresh paths may show negative Vasicek/Hull-White rates; that is model property. CIR states nonnegative, but discount integration convergence still assessed.

Parameter recovery ratio around 1 and uncertainty bars assess synthetic identification. Repeated-one-quote control deliberately weak identification flag retain karta hai; optimizer success alone sufficient nahi.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: Phase 1 — Stochastic interest-rate model laboratory

Cell ka kaam / result ka meaning: Loads saved synthetic calibration/validation and rebuilds model objects. Simulation table prices and SE are archived; next cell runs fresh smaller path demo.

# Phase 1 — Stochastic interest-rate model laboratory

Vasicek, CIR and Hull–White: synthetic simulations, pricing, calibration and technical validation.

**Yahan kya dekhenge:** rate paths ka behaviour, model yield curves, Monte Carlo uncertainty,
calibration residuals aur CIR integration bias. All data is synthetic. This is not a live trading dashboard.
The saved study and numerical receipt are separate from fresh computations below.


```python
001 | from pathlib import Path
002 | import json, sys
003 | from time import perf_counter
004 | import numpy as np
005 | import pandas as pd
006 | import matplotlib.pyplot as plt
007 | from IPython.display import display
008 | ROOT = Path.cwd()
009 | if not (ROOT / 'src/fi_platform').exists(): ROOT = ROOT.parent
010 | sys.path.insert(0, str(ROOT / 'src'))
011 | from fi_platform.short_rates import Vasicek, CIR, HullWhite, SmoothDiscountCurve
012 | from fi_platform.short_rates.service import models
013 | EVIDENCE = ROOT / 'artifacts/upgrade_phase1_2026-11-16'
014 | report = json.loads((EVIDENCE / 'study/report.json').read_text())
015 | verification = json.loads((EVIDENCE / 'verification.json').read_text())
016 | assert verification['status'] == 'passed'
017 | objects = models(report['config'])
018 | plt.rcParams.update({'figure.figsize': (10, 4), 'axes.grid': True, 'grid.alpha': .2})
019 | display(pd.DataFrame(report['simulation']).T[['price', 'analytic_price', 'standard_error', 'integration']])
020 | print('Synthetic data only; stored numerical checks:', len(verification['checks']))
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** json, sys import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** time se perf_counter import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L004:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L005:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L006:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L007:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L008:** ROOT mein result store karta hai: Path.cwd: current notebook/process directory leta hai

**L009:** Condition not (ROOT / 'src/fi_platform').exists() true ho toh indented branch execute; otherwise else/next statement; ROOT mein result store karta hai: ROOT ka attribute parent read karta hai

**L010:** sys.path.insert: specified index par item insert karta hai

**L011:** fi_platform.short_rates se Vasicek, CIR, HullWhite, SmoothDiscountCurve import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L012:** fi_platform.short_rates.service se models import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L013:** EVIDENCE mein result store karta hai: ROOT aur 'artifacts/upgrade_phase1_2026-11-16' par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L014:** report mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L015:** verification mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L016:** Condition verification['status'] == 'passed' true hona required hai; false par AssertionError se cell/check stop hota hai

**L017:** objects mein result store karta hai: models: validated short-rate configuration se Vasicek/CIR/Hull-White objects construct karta hai

**L018:** plt.rcParams.update: named entries supplied values se update karta hai

**L019:** display: already computed object ko notebook output mein render karta hai

**L020:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
               price analytic_price standard_error           integration
vasicek     0.832147       0.832493        0.00031  exact_joint_gaussian
cir         0.834113       0.833351       0.000455      trapezoid_biased
hull_white   0.83066       0.831104       0.000417  exact_joint_gaussian
```

```text
Synthetic data only; stored numerical checks: 38
```

> Interpretation / interview mein bolne layak: Loads saved synthetic calibration/validation and rebuilds model objects. Simulation table prices and SE are archived; next cell runs fresh smaller path demo.

### Cell 4: 1. Rates kaise move hote hain?

Cell ka kaam / result ka meaning: 100 paths x 128 steps freshly simulated at fixed seed. Dashed conditional mean is expectation; first 8 paths are illustrative, not enough alone for price calibration inference.

## 1. Rates kaise move hote hain?
Seed and parameters explicit hain. Vasicek/Hull–White can be negative; CIR remains nonnegative.
The dashed line shows the conditional mean, not a forecast fitted to market observations.

```python
001 | grid = np.linspace(0, 5, 129)
002 | for name, model in objects.items():
003 |     r0 = model.shift(0) if name == 'hull_white' else .03
004 |     started = perf_counter()
005 |     sim = model.simulate(r0, grid, 100, 20261116)
006 |     print(name, '100 paths x 128 steps; elapsed simulation seconds:', round(perf_counter()-started, 6))
007 |     mean = [model.moments(0, r0, t)[0] if name == 'hull_white' else model.moments(r0, t)[0] for t in grid]
008 |     fig, ax = plt.subplots()
009 |     ax.plot(grid, 100 * sim.rates[:8].T, alpha=.65)
010 |     ax.plot(grid, 100 * np.array(mean), 'k--', linewidth=2, label='Conditional mean')
011 |     ax.set(title=name + ' — fresh synthetic paths', xlabel='Years', ylabel='Short rate (%)')
012 |     ax.legend(); plt.show()
```

#### Line-by-line explanation

**L001:** grid mein result store karta hai: np.linspace: start se end tak evenly spaced experiment grid banata hai

**L002:** Har objects.items() item ko (name, model) assign karke indented body repeat karta hai

**L003:** r0 mein result store karta hai: name == 'hull_white' true ho toh model.shift(0), otherwise 0.03 choose karta hai

**L004:** started mein result store karta hai: perf_counter: elapsed runtime measurement ke liye monotonic counter leta hai

**L005:** sim mein result store karta hai: model.simulate: supplied initial state, grid, paths and seed se short-rate paths/discount integrals simulate karta hai

**L006:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L007:** mean mein result store karta hai: Comprehension: t ko grid se iterate; har retained item se model.moments(0, r0, t)[0] if name == 'hull_white' else model.moments(r0, t)[0] banata hai

**L008:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L009:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L010:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L011:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L012:** ax.legend: series labels show karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
vasicek 100 paths x 128 steps; elapsed simulation seconds: 0.003476
```

![P1 / cell4 / original saved PNG](assets/10_Phase1_Short_Rate_Models_cell04_output01.png)

```text
cir 100 paths x 128 steps; elapsed simulation seconds: 0.010881
```

![P1 / cell4 / original saved PNG](assets/10_Phase1_Short_Rate_Models_cell04_output03.png)

```text
hull_white 100 paths x 128 steps; elapsed simulation seconds: 0.021503
```

![P1 / cell4 / original saved PNG](assets/10_Phase1_Short_Rate_Models_cell04_output05.png)

> Interpretation / interview mein bolne layak: 100 paths x 128 steps freshly simulated at fixed seed. Dashed conditional mean is expectation; first 8 paths are illustrative, not enough alone for price calibration inference.

### Cell 6: 2. Model bond prices aur yield curves

Cell ka kaam / result ka meaning: Model zero curves differ due assumptions/parameters. HW initial discount fit metric addresses initial curve only, not option volatility identification.

## 2. Model bond prices aur yield curves
These models use different parameters, so this is a behaviour comparison rather than a ranking.
Hull–White fits the supplied smooth synthetic curve. Initial-curve fit does not identify volatility.

```python
001 | curves = pd.read_csv(EVIDENCE / 'study/model_curves.csv')
002 | fig, ax = plt.subplots()
003 | for name, rows in curves.groupby('model'):
004 |     ax.plot(rows.maturity, 100 * rows.zero_rate, marker='o', label=name)
005 | ax.set(title='Synthetic model zero curves', xlabel='Maturity (years)', ylabel='Continuous zero rate (%)')
006 | ax.legend(); plt.show()
007 | print('Hull–White initial-curve max absolute discount error:', report['curve_fit_max_error'])
```

#### Line-by-line explanation

**L001:** curves mein result store karta hai: pd.read_csv: saved CSV ko read karta hai; is call se model fit ya live download nahi hota

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har curves.groupby('model') item ko (name, rows) assign karke indented body repeat karta hai

**L004:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L006:** ax.legend: series labels show karta hai; plt.show: prepared figure notebook output mein display karta hai

**L007:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

![P1 / cell6 / original saved PNG](assets/10_Phase1_Short_Rate_Models_cell06_output00.png)

```text
Hull–White initial-curve max absolute discount error: 1.1102230246251565e-16
```

> Interpretation / interview mein bolne layak: Model zero curves differ due assumptions/parameters. HW initial discount fit metric addresses initial curve only, not option volatility identification.

### Cell 8: 3. Monte Carlo price exact formula ke kitna paas hai?

Cell ka kaam / result ka meaning: MC-minus-analytic errors with 1.96SE visualize nominal 95% uncertainty. Individual misses possible; CIR discretisation bias not included in pure sampling SE.

## 3. Monte Carlo price exact formula ke kitna paas hai?
Error bars show 95% sampling intervals for exact Gaussian-integral estimators.
Every interval need not contain the truth. Fixed seeds are retained; none is rerolled to force coverage.

```python
001 | mc = pd.DataFrame(verification['monte_carlo'])
002 | fig, ax = plt.subplots()
003 | ax.errorbar(np.arange(len(mc)), mc.price-mc.analytic, yerr=1.96*mc.standard_error, fmt='o', capsize=4)
004 | ax.axhline(0, color='black', linewidth=1)
005 | ax.set_xticks(np.arange(len(mc)), [f'{m}: {s}' for m,s in zip(mc.model,mc.seed)], fontsize=8, rotation=15)
006 | ax.set(title='MC minus analytic price, unit notional', ylabel='Price error')
007 | plt.show()
008 | display(mc[['model','seed','price','analytic','standard_error','covered_95']])
```

#### Line-by-line explanation

**L001:** mc mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** ax.errorbar: point estimate ke around supplied error widths plot karta hai; interval definition guide mein dekho

**L004:** ax.axhline: horizontal benchmark/threshold line draw karta hai

**L005:** ax.set_xticks: x tick locations and optional labels set karta hai

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** plt.show: prepared figure notebook output mein display karta hai

**L008:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P1 / cell8 / original saved PNG](assets/10_Phase1_Short_Rate_Models_cell08_output00.png)

```text
        model  seed     price  analytic  standard_error  covered_95
0     vasicek    13  0.832473  0.832493        0.000140        True
1  hull_white    13  0.831113  0.831104        0.000188        True
2     vasicek    29  0.832411  0.832493        0.000139        True
3  hull_white    29  0.830946  0.831104        0.000186        True
4     vasicek    71  0.832619  0.832493        0.000139        True
5  hull_white    71  0.831255  0.831104        0.000187        True
```

> Interpretation / interview mein bolne layak: MC-minus-analytic errors with 1.96SE visualize nominal 95% uncertainty. Individual misses possible; CIR discretisation bias not included in pure sampling SE.

### Cell 10: 4. Calibration: optimizer success se aage

Cell ka kaam / result ka meaning: Q price residuals and P history residuals answer different estimation problems. Small max price error does not override weak Jacobian identification or parameter bounds.

## 4. Calibration: optimizer success se aage
Physical historical estimation and Q price calibration are separately labelled.
The synthetic history spans 80 model years to study identification; it is not a claim of 80 years of market coverage.
Inspect residuals, failed starting points and local identification before interpreting parameters.

```python
001 | fig, ax = plt.subplots()
002 | for name, fit in report['pricing_Q_calibration'].items():
003 |     ax.plot(np.arange(len(fit['residuals'])), fit['residuals'], marker='o', label=name)
004 | ax.set(title='Synthetic Q calibration residuals', xlabel='Instrument index', ylabel='Fitted minus target price')
005 | ax.legend(); plt.show()
006 | display(pd.DataFrame([{ 'model': name, **fit['parameters'], 'max_price_error': fit['max_price_error'],
007 |                        'jacobian_condition': fit['jacobian_condition'], 'weak_identification': fit['weak_identification'] }
008 |                       for name, fit in report['pricing_Q_calibration'].items()]))
009 | display(pd.DataFrame([{ 'model': name, **fit['parameters'], 'measure': fit['measure'],
010 |                        'residual_std': fit['residual_std'] }
011 |                      for name, fit in report['historical_P_estimation'].items()]))
```

#### Line-by-line explanation

**L001:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har report['pricing_Q_calibration'].items() item ko (name, fit) assign karke indented body repeat karta hai

**L003:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L004:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** ax.legend: series labels show karta hai; plt.show: prepared figure notebook output mein display karta hai

**L006:** display: already computed object ko notebook output mein render karta hai

**L007:** fit se index/key/mask ['weak_identification'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L008:** report['pricing_Q_calibration'].items: mapping ke key/value pairs iterate karta hai; previous multiline statement ka continued part

**L009:** display: already computed object ko notebook output mein render karta hai

**L010:** fit se index/key/mask ['residual_std'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L011:** report['historical_P_estimation'].items: mapping ke key/value pairs iterate karta hai; previous multiline statement ka continued part

#### Saved notebook outputs (not recomputed by this PDF build)

![P1 / cell10 / original saved PNG](assets/10_Phase1_Short_Rate_Models_cell10_output00.png)

```text
        model  kappa  theta  sigma  max_price_error  jacobian_condition  \
0     vasicek    0.6   0.04  0.015     1.110223e-16         5106.840556
1         cir    0.6   0.04  0.120     1.110223e-16        19002.742612
2  hull_white    NaN    NaN  0.012     1.110223e-16          287.785475

   weak_identification    a
0                False  NaN
1                False  NaN
2                False  0.2
```

```text
     model     kappa     theta     sigma measure  residual_std
0  vasicek  0.811573  0.048841  0.014985       P      1.000241
1      cir  0.673454  0.043263  0.120825       P      1.000813
```

> Interpretation / interview mein bolne layak: Q price residuals and P history residuals answer different estimation problems. Small max price error does not override weak Jacobian identification or parameter bounds.

### Cell 12: 5. CIR: exact state transition, approximate integral

Cell ka kaam / result ka meaning: Coupled coarse-minus-finest CIR integration prices isolate grid sensitivity. Finest-grid result is numerical reference, not mathematical exact integral.

## 5. CIR: exact state transition, approximate integral
The fine paths are subsampled to form coupled coarse grids. Paired differences reduce Monte Carlo noise
when studying integration bias. The finest grid itself is not asserted to be exact.

```python
001 | convergence = pd.DataFrame(verification['cir_grid_convergence'])
002 | fig, ax = plt.subplots()
003 | ax.errorbar(convergence.steps, convergence.paired_difference_from_finest,
004 |             yerr=1.96*convergence.paired_difference_se, marker='o', capsize=4)
005 | ax.axhline(0,color='black',linewidth=1); ax.set_xscale('log',base=2)
006 | ax.set(title='CIR coupled integration-grid comparison', xlabel='Steps over five years', ylabel='Price minus finest-grid price')
007 | plt.show(); display(convergence)
```

#### Line-by-line explanation

**L001:** convergence mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** ax.errorbar: point estimate ke around supplied error widths plot karta hai; interval definition guide mein dekho

**L004:** Argument yerr: 1.96 aur convergence.paired_difference_se par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; Argument marker: literal value 'o' set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument capsize: literal value 4 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L005:** ax.axhline: horizontal benchmark/threshold line draw karta hai; ax.set_xscale: x-axis scale set karta hai

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** plt.show: prepared figure notebook output mein display karta hai; display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P1 / cell12 / original saved PNG](assets/10_Phase1_Short_Rate_Models_cell12_output00.png)

```text
   steps     price  analytic  standard_error  paired_difference_from_finest  \
0      8  0.832666  0.833351        0.000466                   2.006735e-04
1     32  0.832480  0.833351        0.000467                   1.432277e-05
2    128  0.832472  0.833351        0.000467                   6.685004e-06
3    256  0.832466  0.833351        0.000467                  -3.793262e-19

   paired_difference_se
0          6.929454e-05
1          1.723802e-05
2          3.767583e-06
3          7.509072e-19
```

> Interpretation / interview mein bolne layak: Coupled coarse-minus-finest CIR integration prices isolate grid sensitivity. Finest-grid result is numerical reference, not mathematical exact integral.

### Cell 14: 6. Parameter recovery: noise aur uncertainty

Cell ka kaam / result ka meaning: Recovery estimate/truth near 1 is desirable; intervals show finite-sample uncertainty. Near-boundary or weak identification makes naive estimates unreliable; repeated quote control must warn.

## 6. Parameter recovery: noise aur uncertainty
Three fixed synthetic seeds per model provide a diagnostic, not a coverage certification.
Mean reversion is particularly difficult to estimate from a short time span.
Axis prefixes `vas` and `cir` identify the models; the number is the recorded seed.

```python
001 | recovery = verification['parameter_recovery']
002 | fig, axes = plt.subplots(1, 3, figsize=(13, 4))
003 | for ax, parameter in zip(axes, ['kappa','theta','sigma']):
004 |     index = ['kappa','theta','sigma'].index(parameter)
005 |     values = [r['estimated'][parameter]/r['truth'][parameter] for r in recovery]
006 |     errors = [1.96*r['uncertainty']['standard_errors'][index]/r['truth'][parameter] if r['uncertainty'] else 0 for r in recovery]
007 |     ax.errorbar(range(len(values)),values,yerr=errors,fmt='o',capsize=3)
008 |     ax.axhline(1,color='black'); ax.set(title=parameter, xlabel='Fixed seed experiment', ylabel='Estimate / true parameter')
009 |     ax.set_xticks(range(len(values)), [r['model'][:3]+'-'+str(r['seed']) for r in recovery], rotation=40, fontsize=8)
010 | plt.tight_layout(); plt.show()
011 | print('Repeated-one-quote identification control:', verification['weak_identification_control']['weak_identification'])
```

#### Line-by-line explanation

**L001:** recovery mein result store karta hai: verification se index/key/mask ['parameter_recovery'] select karta hai; parent object ko yahan change nahi karta

**L002:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har zip(axes, ['kappa', 'theta', 'sigma']) item ko (ax, parameter) assign karke indented body repeat karta hai

**L004:** index mein result store karta hai: ['kappa', 'theta', 'sigma'].index ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L005:** values mein result store karta hai: Comprehension: r ko recovery se iterate; har retained item se r['estimated'][parameter] / r['truth'][parameter] banata hai

**L006:** errors mein result store karta hai: Comprehension: r ko recovery se iterate; har retained item se 1.96 * r['uncertainty']['standard_errors'][index] / r['truth'][parameter] if r['uncertainty'] else 0 banata hai

**L007:** ax.errorbar: point estimate ke around supplied error widths plot karta hai; interval definition guide mein dekho

**L008:** ax.axhline: horizontal benchmark/threshold line draw karta hai; ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L009:** ax.set_xticks: x tick locations and optional labels set karta hai

**L010:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L011:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

![P1 / cell14 / original saved PNG](assets/10_Phase1_Short_Rate_Models_cell14_output00.png)

```text
Repeated-one-quote identification control: True
```

> Interpretation / interview mein bolne layak: Recovery estimate/truth near 1 is desirable; intervals show finite-sample uncertainty. Near-boundary or weak identification makes naive estimates unreliable; repeated quote control must warn.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### Vasicek

> Algorithm ko samjho: Frozen model parameters validated once. Conditional moments exact OU; bond from Gaussian integral MGF; yield/forward/state derivatives analytical. Exact simulation jointly draws endpoint and integrated rate to preserve covariance; Euler left rectangle deliberately labelled biased.

Source: [src/fi_platform/short_rates/vasicek.py#L8](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/short_rates/vasicek.py#L8). Exact source lines 8-56.

```python
0008 | @dataclass(frozen=True)
0009 | class Vasicek:
0010 |     kappa: float
0011 |     theta: float
0012 |     sigma: float
0013 |     measure: str
0014 |
0015 |     def __post_init__(self):
0016 |         validate_model(self.kappa,self.theta,self.sigma,self.measure)
0017 |
0018 |     def moments(self, rate, dt):
0019 |         finite(rate,dt)
0020 |         if dt < 0: raise ValueError('Nonnegative interval required')
0021 |         return (float(rate+(self.theta-rate)*(-np.expm1(-self.kappa*dt))),
0022 |                 float(self.sigma**2*loading(2*self.kappa,dt)))
0023 |
0024 |     def bond(self, time, maturity, rate):
0025 |         tau = pricing(self.measure,time,maturity,rate)
0026 |         mean = self.theta*tau+(rate-self.theta)*loading(self.kappa,tau)
0027 |         result = np.exp(-mean+.5*ou_integral_variance(self.kappa,self.sigma,tau))
0028 |         if not np.isfinite(result) or result <= 0: raise ValueError('Bond price outside numerical range')
0029 |         return float(result)
0030 |
0031 |     def yield_rate(self,time,maturity,rate):
0032 |         tau = pricing(self.measure,time,maturity,rate)
0033 |         return rate if tau == 0 else -np.log(self.bond(time,maturity,rate))/tau
0034 |
0035 |     def instantaneous_forward(self,time,maturity,rate):
0036 |         tau = pricing(self.measure,time,maturity,rate)
0037 |         b = loading(self.kappa,tau)
0038 |         return float(self.theta+(rate-self.theta)*np.exp(-self.kappa*tau)-.5*self.sigma**2*b*b)
0039 |
0040 |     def rate_sensitivities(self,time,maturity,rate):
0041 |         price = self.bond(time,maturity,rate); b = loading(self.kappa,maturity-time)
0042 |         return {'dP_dr':-b*price,'d2P_dr2':b*b*price,'dv01_down':b*price*1e-4}
0043 |
0044 |     def simulate(self,rate,times,paths,seed,method='exact'):
0045 |         grid,rng = simulation_inputs(times,paths,seed,rate)
0046 |         if method not in ('exact','euler'): raise ValueError('Use exact or euler')
0047 |         rates=np.empty((paths,len(grid))); integrals=np.zeros_like(rates);rates[:,0]=rate
0048 |         for i,dt in enumerate(np.diff(grid)):
0049 |             z1,z2=rng.standard_normal((2,paths))
0050 |             if method == 'exact':
0051 |                 rates[:,i+1],increment=ou_step(self.kappa,self.theta,self.sigma,rates[:,i],dt,z1,z2)
0052 |             else:
0053 |                 increment=rates[:,i]*dt
0054 |                 rates[:,i+1]=rates[:,i]+self.kappa*(self.theta-rates[:,i])*dt+self.sigma*np.sqrt(dt)*z1
0055 |             integrals[:,i+1]=integrals[:,i]+increment
0056 |         return Simulation(grid,rates,integrals,self.measure,method,'exact_joint_gaussian' if method=='exact' else 'left_rectangle_biased',seed)
```

**Source L8:** Decorator next class/function ki behavior/metadata configure karta hai: @dataclass(frozen=True)

**Source L9:** Class Vasicek define karta hai; methods/validated fields neeche hain

**Source L10:** kappa mein result store karta hai: type annotation only; value assignment nahi

**Source L11:** theta mein result store karta hai: type annotation only; value assignment nahi

**Source L12:** sigma mein result store karta hai: type annotation only; value assignment nahi

**Source L13:** measure mein result store karta hai: type annotation only; value assignment nahi

**Source L15:** Function __post_init__(self) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L16:** validate_model ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L18:** Function moments(self, rate, dt) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L19:** finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L20:** Condition dt < 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Nonnegative interval required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L21:** Caller ko return deta hai: Ordered values/grouping (float(rate + (self.theta - rate) * -np.expm1(-self.kappa * dt)), float(self.sigma ** 2 * loading(2 * self.kappa, dt))) construct karta hai

**Source L22:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L24:** Function bond(self, time, maturity, rate) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L25:** tau mein result store karta hai: pricing ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L26:** mean mein result store karta hai: self.theta * tau aur (rate - self.theta) * loading(self.kappa, tau) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L27:** result mein result store karta hai: np.exp: exponential calculate karta hai

**Source L28:** Condition not np.isfinite(result) or result <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Bond price outside numerical range') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L29:** Caller ko return deta hai: float: scalar ko floating-point number mein convert karta hai

**Source L31:** Function yield_rate(self, time, maturity, rate) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L32:** tau mein result store karta hai: pricing ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L33:** Caller ko return deta hai: tau == 0 true ho toh rate, otherwise -np.log(self.bond(time, maturity, rate)) / tau choose karta hai

**Source L35:** Function instantaneous_forward(self, time, maturity, rate) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L36:** tau mein result store karta hai: pricing ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L37:** b mein result store karta hai: loading ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L38:** Caller ko return deta hai: float: scalar ko floating-point number mein convert karta hai

**Source L40:** Function rate_sensitivities(self, time, maturity, rate) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L41:** price mein result store karta hai: self.bond: given state/time/maturity ka analytical zero-coupon bond price deta hai; b mein result store karta hai: loading ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L42:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'dP_dr', 'd2P_dr2', 'dv01_down'

**Source L44:** Function simulate(self, rate, times, paths, seed, method='exact') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L45:** (grid, rng) mein result store karta hai: simulation_inputs ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L46:** Condition method not in ('exact', 'euler') true ho toh indented branch execute; otherwise else/next statement; ValueError('Use exact or euler') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L47:** rates mein result store karta hai: np.empty numerical operation evaluate karta hai; inputs (paths, len(grid)) hain; integrals mein result store karta hai: np.zeros_like numerical operation evaluate karta hai; inputs rates hain; rates[:, 0] mein result store karta hai: existing variable rate ki value reuse karta hai; new model fitting imply nahi hoti

**Source L48:** Har enumerate(np.diff(grid)) item ko (i, dt) assign karke indented body repeat karta hai

**Source L49:** (z1, z2) mein result store karta hai: rng.standard_normal ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L50:** Condition method == 'exact' true ho toh indented branch execute; otherwise else/next statement

**Source L51:** (rates[:, i + 1], increment) mein result store karta hai: ou_step ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L52:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L53:** increment mein result store karta hai: rates[:, i] aur dt par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L54:** rates[:, i + 1] mein result store karta hai: rates[:, i] + self.kappa * (self.theta - rates[:, i]) * dt aur self.sigma * np.sqrt(dt) * z1 par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L55:** integrals[:, i + 1] mein result store karta hai: integrals[:, i] aur increment par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L56:** Caller ko return deta hai: Simulation ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

### CIR

> Algorithm ko samjho: Model disallows negative initial state; exact noncentral chi-square transition handles nonattainable/attainable zero boundary. Zero degrees-of-freedom uses Poisson/gamma atom at zero. Affine bond uses stable logA,B; simulation discount integral trapezoid remains biased at finite grid.

Source: [src/fi_platform/short_rates/cir.py#L7](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/short_rates/cir.py#L7). Exact source lines 7-75.

```python
0007 | @dataclass(frozen=True)
0008 | class CIR:
0009 |     kappa: float
0010 |     theta: float
0011 |     sigma: float
0012 |     measure: str
0013 |
0014 |     def __post_init__(self):
0015 |         validate_model(self.kappa,self.theta,self.sigma,self.measure)
0016 |         if self.kappa <= 0 or self.theta < 0: raise ValueError('CIR requires kappa>0 and theta>=0')
0017 |
0018 |     @property
0019 |     def feller(self):
0020 |         return bool(2*self.kappa*self.theta >= self.sigma**2)
0021 |
0022 |     def moments(self,rate,dt):
0023 |         finite(rate,dt)
0024 |         if rate < 0 or dt < 0: raise ValueError('CIR state and interval must be nonnegative')
0025 |         e=np.exp(-self.kappa*dt); u=-np.expm1(-self.kappa*dt)
0026 |         return float(rate*e+self.theta*u),float(self.sigma**2/self.kappa*(rate*e*u+.5*self.theta*u*u))
0027 |
0028 |     def coefficients(self,tau):
0029 |         finite(tau)
0030 |         if tau < 0:raise ValueError('Nonnegative maturity required')
0031 |         if self.sigma==0:
0032 |             b=loading(self.kappa,tau)
0033 |             return -self.theta*(tau-b),b
0034 |         gamma=np.hypot(self.kappa,np.sqrt(2)*self.sigma)
0035 |         u=-np.expm1(-gamma*tau)
0036 |         denominator=2*gamma+(self.kappa-gamma)*u
0037 |         b=2*u/denominator
0038 |         # gamma-kappa evaluated without cancellation; log1p preserves short maturities.
0039 |         delta=2*self.sigma**2/(gamma+self.kappa)
0040 |         log_a=2*self.kappa*self.theta/self.sigma**2*(-delta*tau/2-np.log1p(-delta*u/(2*gamma)))
0041 |         return float(log_a),float(b)
0042 |
0043 |     def bond(self,time,maturity,rate):
0044 |         tau=pricing(self.measure,time,maturity,rate)
0045 |         if rate < 0:raise ValueError('CIR rate cannot be negative')
0046 |         a,b=self.coefficients(tau);value=np.exp(a-b*rate)
0047 |         if not np.isfinite(value) or value <= 0:raise ValueError('Bond price outside numerical range')
0048 |         return float(value)
0049 |
0050 |     def rate_sensitivities(self,time,maturity,rate):
0051 |         price=self.bond(time,maturity,rate);_,b=self.coefficients(maturity-time)
0052 |         return {'dP_dr':-b*price,'d2P_dr2':b*b*price,'dv01_down':b*price*1e-4}
0053 |
0054 |     def simulate(self,rate,times,paths,seed):
0055 |         grid,rng=simulation_inputs(times,paths,seed,rate)
0056 |         if rate<0:raise ValueError('CIR rate cannot be negative')
0057 |         rates=np.empty((paths,len(grid))); integrals=np.zeros_like(rates);rates[:,0]=rate
0058 |         for i,dt in enumerate(np.diff(grid)):
0059 |             e=np.exp(-self.kappa*dt)
0060 |             if self.sigma==0:
0061 |                 rates[:,i+1]=self.theta+(rates[:,i]-self.theta)*e
0062 |                 inc=self.theta*dt+(rates[:,i]-self.theta)*loading(self.kappa,dt)
0063 |             else:
0064 |                 scale=self.sigma**2*loading(self.kappa,dt)/4
0065 |                 df=4*self.kappa*self.theta/self.sigma**2
0066 |                 nc=rates[:,i]*e/scale
0067 |                 if df==0:
0068 |                     # Noncentral chi-square with zero df has an atom at zero.
0069 |                     n=rng.poisson(nc/2); draw=np.zeros(paths); positive=n>0
0070 |                     draw[positive]=rng.gamma(n[positive],2.)
0071 |                 else:draw=rng.noncentral_chisquare(df,nc)
0072 |                 rates[:,i+1]=scale*draw
0073 |                 inc=.5*(rates[:,i]+rates[:,i+1])*dt
0074 |             integrals[:,i+1]=integrals[:,i]+inc
0075 |         return Simulation(grid,rates,integrals,self.measure,'exact_ncx2','exact_deterministic' if self.sigma==0 else 'trapezoid_biased',seed)
```

**Source L7:** Decorator next class/function ki behavior/metadata configure karta hai: @dataclass(frozen=True)

**Source L8:** Class CIR define karta hai; methods/validated fields neeche hain

**Source L9:** kappa mein result store karta hai: type annotation only; value assignment nahi

**Source L10:** theta mein result store karta hai: type annotation only; value assignment nahi

**Source L11:** sigma mein result store karta hai: type annotation only; value assignment nahi

**Source L12:** measure mein result store karta hai: type annotation only; value assignment nahi

**Source L14:** Function __post_init__(self) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L15:** validate_model ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L16:** Condition self.kappa <= 0 or self.theta < 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('CIR requires kappa>0 and theta>=0') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L18:** Decorator next class/function ki behavior/metadata configure karta hai: @property

**Source L19:** Function feller(self) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L20:** Caller ko return deta hai: bool ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L22:** Function moments(self, rate, dt) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L23:** finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L24:** Condition rate < 0 or dt < 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('CIR state and interval must be nonnegative') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L25:** e mein result store karta hai: np.exp: exponential calculate karta hai; u mein result store karta hai: -np.expm1(-self.kappa * dt) unary operation; ~ boolean mask invert, - sign reverse, not logical negation hota hai

**Source L26:** Caller ko return deta hai: Ordered values/grouping (float(rate * e + self.theta * u), float(self.sigma ** 2 / self.kappa * (rate * e * u + 0.5 * self.theta * u * u))) construct karta hai

**Source L28:** Function coefficients(self, tau) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L29:** finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L30:** Condition tau < 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Nonnegative maturity required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L31:** Condition self.sigma == 0 true ho toh indented branch execute; otherwise else/next statement

**Source L32:** b mein result store karta hai: loading ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L33:** Caller ko return deta hai: Ordered values/grouping (-self.theta * (tau - b), b) construct karta hai

**Source L34:** gamma mein result store karta hai: np.hypot numerical operation evaluate karta hai; inputs self.kappa, np.sqrt(2) * self.sigma hain

**Source L35:** u mein result store karta hai: -np.expm1(-gamma * tau) unary operation; ~ boolean mask invert, - sign reverse, not logical negation hota hai

**Source L36:** denominator mein result store karta hai: 2 * gamma aur (self.kappa - gamma) * u par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L37:** b mein result store karta hai: 2 * u aur denominator par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L38:** Comment: gamma-kappa evaluated without cancellation; log1p preserves short maturities.. Yeh explanation hai, executable statement nahi

**Source L39:** delta mein result store karta hai: 2 * self.sigma ** 2 aur gamma + self.kappa par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L40:** log_a mein result store karta hai: 2 * self.kappa * self.theta / self.sigma ** 2 aur -delta * tau / 2 - np.log1p(-delta * u / (2 * gamma)) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L41:** Caller ko return deta hai: Ordered values/grouping (float(log_a), float(b)) construct karta hai

**Source L43:** Function bond(self, time, maturity, rate) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L44:** tau mein result store karta hai: pricing ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L45:** Condition rate < 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('CIR rate cannot be negative') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L46:** (a, b) mein result store karta hai: self.coefficients ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; value mein result store karta hai: np.exp: exponential calculate karta hai

**Source L47:** Condition not np.isfinite(value) or value <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Bond price outside numerical range') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L48:** Caller ko return deta hai: float: scalar ko floating-point number mein convert karta hai

**Source L50:** Function rate_sensitivities(self, time, maturity, rate) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L51:** price mein result store karta hai: self.bond: given state/time/maturity ka analytical zero-coupon bond price deta hai; (_, b) mein result store karta hai: self.coefficients ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L52:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'dP_dr', 'd2P_dr2', 'dv01_down'

**Source L54:** Function simulate(self, rate, times, paths, seed) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L55:** (grid, rng) mein result store karta hai: simulation_inputs ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L56:** Condition rate < 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('CIR rate cannot be negative') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L57:** rates mein result store karta hai: np.empty numerical operation evaluate karta hai; inputs (paths, len(grid)) hain; integrals mein result store karta hai: np.zeros_like numerical operation evaluate karta hai; inputs rates hain; rates[:, 0] mein result store karta hai: existing variable rate ki value reuse karta hai; new model fitting imply nahi hoti

**Source L58:** Har enumerate(np.diff(grid)) item ko (i, dt) assign karke indented body repeat karta hai

**Source L59:** e mein result store karta hai: np.exp: exponential calculate karta hai

**Source L60:** Condition self.sigma == 0 true ho toh indented branch execute; otherwise else/next statement

**Source L61:** rates[:, i + 1] mein result store karta hai: self.theta aur (rates[:, i] - self.theta) * e par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L62:** inc mein result store karta hai: self.theta * dt aur (rates[:, i] - self.theta) * loading(self.kappa, dt) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L63:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L64:** scale mein result store karta hai: self.sigma ** 2 * loading(self.kappa, dt) aur 4 par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L65:** df mein result store karta hai: 4 * self.kappa * self.theta aur self.sigma ** 2 par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L66:** nc mein result store karta hai: rates[:, i] * e aur scale par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L67:** Condition df == 0 true ho toh indented branch execute; otherwise else/next statement

**Source L68:** Comment: Noncentral chi-square with zero df has an atom at zero.. Yeh explanation hai, executable statement nahi

**Source L69:** n mein result store karta hai: rng.poisson ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; draw mein result store karta hai: np.zeros: zero-filled array banata hai; positive mein result store karta hai: Comparison n > 0 ka boolean/mask result calculate karta hai

**Source L70:** draw[positive] mein result store karta hai: rng.gamma ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L71:** draw mein result store karta hai: rng.noncentral_chisquare ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L72:** rates[:, i + 1] mein result store karta hai: scale aur draw par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L73:** inc mein result store karta hai: 0.5 * (rates[:, i] + rates[:, i + 1]) aur dt par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L74:** integrals[:, i + 1] mein result store karta hai: integrals[:, i] aur inc par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L75:** Caller ko return deta hai: Simulation ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

### HullWhite

> Algorithm ko samjho: Short rate =OU state+deterministic shift fitted to initial curve. Shift integral from log discount ratio and variance correction; exact jointly Gaussian factor integral plus deterministic integral prices bonds/options. Only supported smooth curve and Q measure accepted.

Source: [src/fi_platform/short_rates/hull_white.py#L9](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/short_rates/hull_white.py#L9). Exact source lines 9-68.

```python
0009 | @dataclass(frozen=True)
0010 | class HullWhite:
0011 |     a: float
0012 |     sigma: float
0013 |     curve: SmoothDiscountCurve
0014 |     measure: str
0015 |
0016 |     def __post_init__(self):
0017 |         validate_model(self.a,0.,self.sigma,self.measure)
0018 |         if self.measure!='Q':raise ValueError('Curve-fitted Hull-White currently supports Q only')
0019 |         if not isinstance(self.curve,SmoothDiscountCurve):raise ValueError('Explicit smooth log-discount curve required')
0020 |
0021 |     def shift(self,time):
0022 |         self.curve._times(time)
0023 |         return self.curve.instantaneous_forward(time)+.5*self.sigma**2*loading(self.a,time)**2
0024 |
0025 |     def theta(self,time):
0026 |         return self.curve.forward_derivative(time)+self.a*self.curve.instantaneous_forward(time)+self.sigma**2*loading(2*self.a,time)
0027 |
0028 |     def shift_integral(self,start,end):
0029 |         self.curve._times([start,end])
0030 |         if end<start:raise ValueError('Increasing integration limits required')
0031 |         return (np.log(self.curve.discount(start)/self.curve.discount(end))+
0032 |                 .5*(ou_integral_variance(self.a,self.sigma,end)-ou_integral_variance(self.a,self.sigma,start)))
0033 |
0034 |     def bond(self,time,maturity,rate):
0035 |         tau=pricing(self.measure,time,maturity,rate)
0036 |         value=np.exp(-loading(self.a,tau)*(rate-self.shift(time))-self.shift_integral(time,maturity)+.5*ou_integral_variance(self.a,self.sigma,tau))
0037 |         if not np.isfinite(value) or value<=0:raise ValueError('Bond price outside numerical range')
0038 |         return float(value)
0039 |
0040 |     def moments(self,time,rate,dt):
0041 |         finite(time,rate,dt)
0042 |         if dt<0:raise ValueError('Nonnegative interval required')
0043 |         return float(self.shift(time+dt)+(rate-self.shift(time))*np.exp(-self.a*dt)),float(self.sigma**2*loading(2*self.a,dt))
0044 |
0045 |     def rate_sensitivities(self,time,maturity,rate):
0046 |         price=self.bond(time,maturity,rate);b=loading(self.a,maturity-time)
0047 |         return {'dP_dr':-b*price,'d2P_dr2':b*b*price,'dv01_down':b*price*1e-4}
0048 |
0049 |     def bond_option(self,expiry,maturity,strike,kind='call'):
0050 |         finite(expiry,maturity,strike)
0051 |         self.curve._times([expiry,maturity])
0052 |         if maturity<expiry or strike<=0 or kind not in ('call','put'):raise ValueError('Invalid bond option')
0053 |         p=self.curve.discount(maturity);q=strike*self.curve.discount(expiry)
0054 |         vol=self.sigma*loading(self.a,maturity-expiry)*np.sqrt(loading(2*self.a,expiry))
0055 |         sign=1 if kind=='call' else -1
0056 |         if vol==0:return float(max(sign*(p-q),0.))
0057 |         h=np.log(p/q)/vol+.5*vol
0058 |         return float(sign*(p*ndtr(sign*h)-q*ndtr(sign*(h-vol))))
0059 |
0060 |     def simulate(self,rate,times,paths,seed):
0061 |         grid,rng=simulation_inputs(times,paths,seed,rate);self.curve._times(grid)
0062 |         rates=np.empty((paths,len(grid)));integrals=np.zeros_like(rates);rates[:,0]=rate
0063 |         for i,dt in enumerate(np.diff(grid)):
0064 |             z1,z2=rng.standard_normal((2,paths))
0065 |             state,inc=ou_step(self.a,0.,self.sigma,rates[:,i]-self.shift(grid[i]),dt,z1,z2)
0066 |             rates[:,i+1]=state+self.shift(grid[i+1])
0067 |             integrals[:,i+1]=integrals[:,i]+inc+self.shift_integral(grid[i],grid[i+1])
0068 |         return Simulation(grid,rates,integrals,self.measure,'exact_shifted_ou','exact_joint_gaussian',seed)
```

**Source L9:** Decorator next class/function ki behavior/metadata configure karta hai: @dataclass(frozen=True)

**Source L10:** Class HullWhite define karta hai; methods/validated fields neeche hain

**Source L11:** a mein result store karta hai: type annotation only; value assignment nahi

**Source L12:** sigma mein result store karta hai: type annotation only; value assignment nahi

**Source L13:** curve mein result store karta hai: type annotation only; value assignment nahi

**Source L14:** measure mein result store karta hai: type annotation only; value assignment nahi

**Source L16:** Function __post_init__(self) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L17:** validate_model ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L18:** Condition self.measure != 'Q' true ho toh indented branch execute; otherwise else/next statement; ValueError('Curve-fitted Hull-White currently supports Q only') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L19:** Condition not isinstance(self.curve, SmoothDiscountCurve) true ho toh indented branch execute; otherwise else/next statement; ValueError('Explicit smooth log-discount curve required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L21:** Function shift(self, time) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L22:** self.curve._times ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L23:** Caller ko return deta hai: self.curve.instantaneous_forward(time) aur 0.5 * self.sigma ** 2 * loading(self.a, time) ** 2 par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L25:** Function theta(self, time) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L26:** Caller ko return deta hai: self.curve.forward_derivative(time) + self.a * self.curve.instantaneous_forward(time) aur self.sigma ** 2 * loading(2 * self.a, time) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L28:** Function shift_integral(self, start, end) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L29:** self.curve._times ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L30:** Condition end < start true ho toh indented branch execute; otherwise else/next statement; ValueError('Increasing integration limits required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L31:** Caller ko return deta hai: np.log(self.curve.discount(start) / self.curve.discount(end)) aur 0.5 * (ou_integral_variance(self.a, self.sigma, end) - ou_integral_variance(self.a, self.sigma, start)) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L32:** 0.5 aur ou_integral_variance(self.a, self.sigma, end) - ou_integral_variance(self.a, self.sigma, start) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L34:** Function bond(self, time, maturity, rate) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L35:** tau mein result store karta hai: pricing ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L36:** value mein result store karta hai: np.exp: exponential calculate karta hai

**Source L37:** Condition not np.isfinite(value) or value <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Bond price outside numerical range') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L38:** Caller ko return deta hai: float: scalar ko floating-point number mein convert karta hai

**Source L40:** Function moments(self, time, rate, dt) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L41:** finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L42:** Condition dt < 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Nonnegative interval required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L43:** Caller ko return deta hai: Ordered values/grouping (float(self.shift(time + dt) + (rate - self.shift(time)) * np.exp(-self.a * dt)), float(self.sigma ** 2 * loading(2 * self.a, dt))) construct karta hai

**Source L45:** Function rate_sensitivities(self, time, maturity, rate) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L46:** price mein result store karta hai: self.bond: given state/time/maturity ka analytical zero-coupon bond price deta hai; b mein result store karta hai: loading ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L47:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'dP_dr', 'd2P_dr2', 'dv01_down'

**Source L49:** Function bond_option(self, expiry, maturity, strike, kind='call') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L50:** finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L51:** self.curve._times ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L52:** Condition maturity < expiry or strike <= 0 or kind not in ('call', 'put') true ho toh indented branch execute; otherwise else/next statement; ValueError('Invalid bond option') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L53:** p mein result store karta hai: self.curve.discount: maturity ka model/curve discount factor calculate karta hai; q mein result store karta hai: strike aur self.curve.discount(expiry) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L54:** vol mein result store karta hai: self.sigma * loading(self.a, maturity - expiry) aur np.sqrt(loading(2 * self.a, expiry)) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L55:** sign mein result store karta hai: kind == 'call' true ho toh 1, otherwise -1 choose karta hai

**Source L56:** Condition vol == 0 true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: float: scalar ko floating-point number mein convert karta hai

**Source L57:** h mein result store karta hai: np.log(p / q) / vol aur 0.5 * vol par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L58:** Caller ko return deta hai: float: scalar ko floating-point number mein convert karta hai

**Source L60:** Function simulate(self, rate, times, paths, seed) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L61:** (grid, rng) mein result store karta hai: simulation_inputs ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; self.curve._times ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L62:** rates mein result store karta hai: np.empty numerical operation evaluate karta hai; inputs (paths, len(grid)) hain; integrals mein result store karta hai: np.zeros_like numerical operation evaluate karta hai; inputs rates hain; rates[:, 0] mein result store karta hai: existing variable rate ki value reuse karta hai; new model fitting imply nahi hoti

**Source L63:** Har enumerate(np.diff(grid)) item ko (i, dt) assign karke indented body repeat karta hai

**Source L64:** (z1, z2) mein result store karta hai: rng.standard_normal ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L65:** (state, inc) mein result store karta hai: ou_step ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L66:** rates[:, i + 1] mein result store karta hai: state aur self.shift(grid[i + 1]) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L67:** integrals[:, i + 1] mein result store karta hai: integrals[:, i] + inc aur self.shift_integral(grid[i], grid[i + 1]) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L68:** Caller ko return deta hai: Simulation ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

### ou_step

> Algorithm ko samjho: Endpoint noise and integrated-rate noise correlated. Compute their variances/covariance; construct two Gaussian draws with matching covariance, then add conditional means. Independent noise draws for both without covariance would misprice discounted payoffs.

Source: [src/fi_platform/short_rates/contracts.py#L58](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/short_rates/contracts.py#L58). Exact source lines 58-72.

```python
0058 | def ou_step(kappa, theta, sigma, state, dt, z1, z2):
0059 |     """Joint exact state and integrated-rate draw using two independent normals."""
0060 |     b = loading(kappa, dt)
0061 |     variance = sigma**2*loading(2*kappa, dt)
0062 |     integral_variance = ou_integral_variance(kappa, sigma, dt)
0063 |     covariance = .5*sigma**2*b*b
0064 |     next_mean = state + (theta-state)*(-np.expm1(-kappa*dt))
0065 |     integral_mean = theta*dt+(state-theta)*b
0066 |     if variance == 0:
0067 |         return next_mean, integral_mean
0068 |     root = np.sqrt(variance)
0069 |     conditional = integral_variance-covariance**2/variance
0070 |     if conditional < -1e-12*integral_variance:
0071 |         raise ValueError('Invalid joint OU covariance')
0072 |     return next_mean+root*z1, integral_mean+covariance/root*z1+np.sqrt(max(0.,conditional))*z2
```

**Source L58:** Function ou_step(kappa, theta, sigma, state, dt, z1, z2) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L59:** literal value 'Joint exact state and integrated-rate draw using two independent normals.' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L60:** b mein result store karta hai: loading ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L61:** variance mein result store karta hai: sigma ** 2 aur loading(2 * kappa, dt) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L62:** integral_variance mein result store karta hai: ou_integral_variance ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L63:** covariance mein result store karta hai: 0.5 * sigma ** 2 * b aur b par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L64:** next_mean mein result store karta hai: state aur (theta - state) * -np.expm1(-kappa * dt) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L65:** integral_mean mein result store karta hai: theta * dt aur (state - theta) * b par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L66:** Condition variance == 0 true ho toh indented branch execute; otherwise else/next statement

**Source L67:** Caller ko return deta hai: Ordered values/grouping (next_mean, integral_mean) construct karta hai

**Source L68:** root mein result store karta hai: np.sqrt: square root leta hai; variance se standard-deviation units mein aane ke liye use hota hai

**Source L69:** conditional mein result store karta hai: integral_variance aur covariance ** 2 / variance par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L70:** Condition conditional < -1e-12 * integral_variance true ho toh indented branch execute; otherwise else/next statement

**Source L71:** ValueError('Invalid joint OU covariance') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L72:** Caller ko return deta hai: Ordered values/grouping (next_mean + root * z1, integral_mean + covariance / root * z1 + np.sqrt(max(0.0, conditional)) * z2) construct karta hai

### estimate

> Algorithm ko samjho: Historical P likelihood uses model transition density, valid observed states and bounded parameterisation. Optimisation convergence, residual moments and local uncertainty recorded; historical theta/sigma not silently reused as Q calibration.

Source: [src/fi_platform/short_rates/estimation.py#L7](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/short_rates/estimation.py#L7). Exact source lines 7-67.

```python
0007 | def estimate(model,rates,times,starts=None):
0008 |     rates=np.asarray(rates,dtype=float);times=np.asarray(times,dtype=float)
0009 |     if model not in ('vasicek','cir'):raise ValueError('Historical MLE supports vasicek/cir')
0010 |     if rates.ndim!=1 or rates.shape!=times.shape or len(rates)<21 or not np.all(np.isfinite(rates)) or not np.all(np.isfinite(times)) or times[0]<0 or np.any(np.diff(times)<=0):
0011 |         raise ValueError('At least 20 finite transitions on an increasing nonnegative grid required')
0012 |     if np.std(rates)<1e-10:raise ValueError('Constant data cannot identify stochastic parameters')
0013 |     if model=='cir' and np.any(rates<=0):raise ValueError('CIR MLE requires strictly positive observations; zero/rounded observations need an explicit observation model')
0014 |     x,y=rates[:-1],rates[1:];dt=np.diff(times)
0015 |     bounds=[(np.log(1e-5),np.log(20.)),((-0.5) if model=='vasicek' else 1e-6,.5),(np.log(1e-5),np.log(1.))]
0016 |     def unpack(p):return np.array([np.exp(p[0]),p[1],np.exp(p[2])])
0017 |     def objective(p):
0018 |         k,theta,sigma=unpack(p);e=np.exp(-k*dt);u=-np.expm1(-k*dt)
0019 |         if model=='vasicek':
0020 |             var=sigma*sigma*(-np.expm1(-2*k*dt))/(2*k)
0021 |             ll=-.5*(np.log(2*np.pi*var)+(y-x*e-theta*u)**2/var)
0022 |         else:
0023 |             scale=sigma*sigma*u/(4*k);df=4*k*theta/(sigma*sigma)
0024 |             ll=ncx2.logpdf(y/scale,df,x*e/scale)-np.log(scale)
0025 |         # Infinite likelihood cost explicitly rejects an undefined density candidate.
0026 |         return float(-np.mean(ll)) if np.all(np.isfinite(ll)) else float('inf')
0027 |     if starts is None:
0028 |         theta=float(np.clip(np.mean(rates),bounds[1][0]+1e-5,bounds[1][1]-1e-5))
0029 |         scale=np.sqrt(np.mean(np.diff(rates)**2/dt))
0030 |         if model=='cir':scale/=np.sqrt(np.mean(rates))
0031 |         starts=[[k,theta,float(np.clip(scale,2e-5,.8))] for k in (.1,.5,2.)]
0032 |     fits=[];solutions=[]
0033 |     for start in starts:
0034 |         p=np.asarray(start,dtype=float)
0035 |         if p.shape!=(3,) or not np.all(np.isfinite(p)) or p[0]<=0 or p[2]<=0:raise ValueError('Each start needs positive kappa/sigma and finite theta')
0036 |         z=np.array([np.log(p[0]),p[1],np.log(p[2])])
0037 |         if any(v<lo or v>hi for v,(lo,hi) in zip(z,bounds)):raise ValueError('Start outside documented estimation bounds')
0038 |         fit=minimize(objective,z,method='L-BFGS-B',bounds=bounds,options={'maxiter':1200,'ftol':1e-13,'gtol':1e-6})
0039 |         valid=bool(fit.success and np.isfinite(fit.fun))
0040 |         fits.append({'start':p.tolist(),'success':valid,'message':str(fit.message),'mean_negative_log_likelihood':float(fit.fun) if np.isfinite(fit.fun) else None,'parameters':unpack(fit.x).tolist()})
0041 |         if valid:solutions.append(fit)
0042 |     if not solutions:return {'status':'failed','measure':'P','starts':fits,'reason':'No converged finite likelihood optimum'}
0043 |     best=min(solutions,key=lambda f:f.fun);pars=unpack(best.x)
0044 |     # Observed information in transformed coordinates, then delta-method covariance.
0045 |     h=1e-4;z=best.x;f0=objective(z);H=np.empty((3,3))
0046 |     for i in range(3):
0047 |         ei=np.eye(3)[i]*h
0048 |         H[i,i]=(objective(z+ei)-2*f0+objective(z-ei))/h**2
0049 |         for j in range(i):
0050 |             ej=np.eye(3)[j]*h
0051 |             H[i,j]=H[j,i]=(objective(z+ei+ej)-objective(z+ei-ej)-objective(z-ei+ej)+objective(z-ei-ej))/(4*h*h)
0052 |     warnings=['Conditional likelihood assumes directly observed short rates; this is not a fit to Treasury 10Y yields.',
0053 |               'Asymptotic uncertainty is local, not a finite-sample recovery guarantee.']
0054 |     uncertainty=None
0055 |     near_bound=any(min(v-lo,hi-v)<1e-3 for v,(lo,hi) in zip(z,bounds))
0056 |     if np.all(np.isfinite(H)) and np.min(np.linalg.eigvalsh(H))>1e-7 and not near_bound:
0057 |         D=np.diag([pars[0],1.,pars[2]]);cov=D@np.linalg.inv(H)/len(x)@D
0058 |         se=np.sqrt(np.diag(cov));uncertainty={'standard_errors':se.tolist(),'ci95_local':np.column_stack((pars-1.96*se,pars+1.96*se)).tolist(),'method':'observed_information_delta_method'}
0059 |     else:warnings.append('Boundary or weak local information: uncertainty unavailable; do not claim identification.')
0060 |     k,theta,sigma=pars;e=np.exp(-k*dt);u=-np.expm1(-k*dt)
0061 |     var=sigma*sigma*(-np.expm1(-2*k*dt))/(2*k) if model=='vasicek' else sigma*sigma/k*(x*e*u+.5*theta*u*u)
0062 |     residuals=(y-x*e-theta*u)/np.sqrt(var)
0063 |     return {'status':'completed','measure':'P','model_id':model,'parameters':dict(zip(('kappa','theta','sigma'),map(float,pars))),
0064 |             'transitions':len(x),'starts':fits,'bounds':{'kappa':[1e-5,20.],'theta':list(bounds[1]),'sigma':[1e-5,1.]},
0065 |             'negative_log_likelihood':float(best.fun*len(x)),'uncertainty':uncertainty,'at_boundary':near_bound,
0066 |             'standardized_residuals':residuals.tolist(),'residual_mean':float(np.mean(residuals)),'residual_std':float(np.std(residuals,ddof=1)),
0067 |             'feller':bool(2*k*theta>=sigma*sigma) if model=='cir' else None,'warnings':warnings}
```

**Source L7:** Function estimate(model, rates, times, starts=None) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L8:** rates mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai; times mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L9:** Condition model not in ('vasicek', 'cir') true ho toh indented branch execute; otherwise else/next statement; ValueError('Historical MLE supports vasicek/cir') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L10:** Condition rates.ndim != 1 or rates.shape != times.shape or len(rates) < 21 or (not np.all(np.isfinite(rates))) or (not np.all(np.isfinite(times))) or (times[0] < 0) or np.any(np.diff(times) <= 0) true ho toh indented branch execute; otherwise else/next statement

**Source L11:** ValueError('At least 20 finite transitions on an increasing nonnegative grid required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L12:** Condition np.std(rates) < 1e-10 true ho toh indented branch execute; otherwise else/next statement; ValueError('Constant data cannot identify stochastic parameters') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L13:** Condition model == 'cir' and np.any(rates <= 0) true ho toh indented branch execute; otherwise else/next statement; ValueError('CIR MLE requires strictly positive observations; zero/rounded observations need an explicit observation model') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L14:** (x, y) mein result store karta hai: Ordered values/grouping (rates[:-1], rates[1:]) construct karta hai; dt mein result store karta hai: np.diff numerical operation evaluate karta hai; inputs times hain

**Source L15:** bounds mein result store karta hai: Ordered values/grouping [(np.log(1e-05), np.log(20.0)), (-0.5 if model == 'vasicek' else 1e-06, 0.5), (np.log(1e-05), np.log(1.0))] construct karta hai

**Source L16:** Function unpack(p) define karta hai; indented body abhi execute nahi, call par chalegi; Caller ko return deta hai: np.array: values ko numerical array banata hai

**Source L17:** Function objective(p) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L18:** (k, theta, sigma) mein result store karta hai: unpack ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; e mein result store karta hai: np.exp: exponential calculate karta hai; u mein result store karta hai: -np.expm1(-k * dt) unary operation; ~ boolean mask invert, - sign reverse, not logical negation hota hai

**Source L19:** Condition model == 'vasicek' true ho toh indented branch execute; otherwise else/next statement

**Source L20:** var mein result store karta hai: sigma * sigma * -np.expm1(-2 * k * dt) aur 2 * k par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L21:** ll mein result store karta hai: -0.5 aur np.log(2 * np.pi * var) + (y - x * e - theta * u) ** 2 / var par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L22:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L23:** scale mein result store karta hai: sigma * sigma * u aur 4 * k par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; df mein result store karta hai: 4 * k * theta aur sigma * sigma par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L24:** ll mein result store karta hai: ncx2.logpdf(y / scale, df, x * e / scale) aur np.log(scale) par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L25:** Comment: Infinite likelihood cost explicitly rejects an undefined density candidate.. Yeh explanation hai, executable statement nahi

**Source L26:** Caller ko return deta hai: np.all(np.isfinite(ll)) true ho toh float(-np.mean(ll)), otherwise float('inf') choose karta hai

**Source L27:** Condition starts is None true ho toh indented branch execute; otherwise else/next statement

**Source L28:** theta mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L29:** scale mein result store karta hai: np.sqrt: square root leta hai; variance se standard-deviation units mein aane ke liye use hota hai

**Source L30:** Condition model == 'cir' true ho toh indented branch execute; otherwise else/next statement; scale ko existing value aur np.sqrt(np.mean(rates)) ke divide se update karta hai

**Source L31:** starts mein result store karta hai: Comprehension: k ko (0.1, 0.5, 2.0) se iterate; har retained item se [k, theta, float(np.clip(scale, 2e-05, 0.8))] banata hai

**Source L32:** fits mein result store karta hai: Ordered values/grouping [] construct karta hai; solutions mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L33:** Har starts item ko start assign karke indented body repeat karta hai

**Source L34:** p mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L35:** Condition p.shape != (3,) or not np.all(np.isfinite(p)) or p[0] <= 0 or (p[2] <= 0) true ho toh indented branch execute; otherwise else/next statement; ValueError('Each start needs positive kappa/sigma and finite theta') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L36:** z mein result store karta hai: np.array: values ko numerical array banata hai

**Source L37:** Condition any((v < lo or v > hi for v, (lo, hi) in zip(z, bounds))) true ho toh indented branch execute; otherwise else/next statement; ValueError('Start outside documented estimation bounds') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L38:** fit mein result store karta hai: minimize ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L39:** valid mein result store karta hai: bool ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L40:** fits.append: one item list mein add karta hai

**Source L41:** Condition valid true ho toh indented branch execute; otherwise else/next statement; solutions.append: one item list mein add karta hai

**Source L42:** Condition not solutions true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: Named fields ka dictionary banata hai: 'status', 'measure', 'starts', 'reason'

**Source L43:** best mein result store karta hai: min: minimum leta hai; pars mein result store karta hai: unpack ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L44:** Comment: Observed information in transformed coordinates, then delta-method covariance.. Yeh explanation hai, executable statement nahi

**Source L45:** h mein result store karta hai: literal value 0.0001 set/use karta hai; iski units aur role controls/cell context mein defined hain; z mein result store karta hai: best ka attribute x read karta hai; f0 mein result store karta hai: objective ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; H mein result store karta hai: np.empty numerical operation evaluate karta hai; inputs (3, 3) hain

**Source L46:** Har range(3) item ko i assign karke indented body repeat karta hai

**Source L47:** ei mein result store karta hai: np.eye(3)[i] aur h par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L48:** H[i, i] mein result store karta hai: objective(z + ei) - 2 * f0 + objective(z - ei) aur h ** 2 par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L49:** Har range(i) item ko j assign karke indented body repeat karta hai

**Source L50:** ej mein result store karta hai: np.eye(3)[j] aur h par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L51:** H[i, j], H[j, i] mein result store karta hai: objective(z + ei + ej) - objective(z + ei - ej) - objective(z - ei + ej) + objective(z - ei - ej) aur 4 * h * h par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L52:** warnings mein result store karta hai: Ordered values/grouping ['Conditional likelihood assumes directly observed short rates; this is not a fit to Treasury 10Y yields.', 'Asymptotic uncertainty is local, not a finite-sample recovery guarantee.'] construct karta hai

**Source L53:** literal value 'Asymptotic uncertainty is local, not a finite-sample recovery guarantee.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L54:** uncertainty mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L55:** near_bound mein result store karta hai: any: kam-se-kam ek condition true hai ya nahi check karta hai

**Source L56:** Condition np.all(np.isfinite(H)) and np.min(np.linalg.eigvalsh(H)) > 1e-07 and (not near_bound) true ho toh indented branch execute; otherwise else/next statement

**Source L57:** D mein result store karta hai: np.diag numerical operation evaluate karta hai; inputs [pars[0], 1.0, pars[2]] hain; cov mein result store karta hai: D @ np.linalg.inv(H) / len(x) aur D par matrix/dot product operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L58:** se mein result store karta hai: np.sqrt: square root leta hai; variance se standard-deviation units mein aane ke liye use hota hai; uncertainty mein result store karta hai: Named fields ka dictionary banata hai: 'standard_errors', 'ci95_local', 'method'

**Source L59:** warnings.append: one item list mein add karta hai

**Source L60:** (k, theta, sigma) mein result store karta hai: existing variable pars ki value reuse karta hai; new model fitting imply nahi hoti; e mein result store karta hai: np.exp: exponential calculate karta hai; u mein result store karta hai: -np.expm1(-k * dt) unary operation; ~ boolean mask invert, - sign reverse, not logical negation hota hai

**Source L61:** var mein result store karta hai: model == 'vasicek' true ho toh sigma * sigma * -np.expm1(-2 * k * dt) / (2 * k), otherwise sigma * sigma / k * (x * e * u + 0.5 * theta * u * u) choose karta hai

**Source L62:** residuals mein result store karta hai: y - x * e - theta * u aur np.sqrt(var) par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L63:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'status', 'measure', 'model_id', 'parameters', 'transitions', 'starts', 'bounds', 'negative_log_likelihood', 'uncertainty', 'at_boundary', 'standardized_residuals', 'residual_mean', 'residual_std', 'feller', 'warnings'

**Source L64:** Named fields ka dictionary banata hai: 'kappa', 'theta', 'sigma'; previous multiline statement ka continued part

**Source L65:** literal value 'negative_log_likelihood' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L66:** Argument ddof: literal value 1 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L67:** model == 'cir' true ho toh bool(2 * k * theta >= sigma * sigma), otherwise None choose karta hai; previous multiline statement ka continued part

### calibrate

> Algorithm ko samjho: Synthetic Q instrument price targets matched by bounded multistart least squares. Best residual, acceptable fits, Jacobian condition and bounds retained. Repeated/insufficient quotes can fit well but not identify parameters.

Source: [src/fi_platform/short_rates/calibration.py#L9](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/short_rates/calibration.py#L9). Exact source lines 9-48.

```python
0009 | def calibrate(model,instruments,prices,starts,*,rate=None,curve=None,weights=None,tolerance=1e-7):
0010 |     if model not in ('vasicek','cir','hull_white'):raise ValueError('Unsupported calibration model')
0011 |     targets=np.asarray(prices,dtype=float);inputs=np.asarray(instruments,dtype=float)
0012 |     n=2 if model=='hull_white' else 3
0013 |     if targets.ndim!=1 or len(targets)<n+1 or not np.all(np.isfinite(targets)) or np.any(targets<=0):raise ValueError('Positive finite overdetermined price vector required')
0014 |     if inputs.shape!=((len(targets),3) if model=='hull_white' else (len(targets),)) or not np.all(np.isfinite(inputs)):raise ValueError('Bond maturities or [expiry,maturity,strike] rows required')
0015 |     if model!='hull_white' and (np.any(inputs<=0) or rate is None):raise ValueError('Positive maturities and fixed initial short rate required')
0016 |     w=np.ones_like(targets) if weights is None else np.asarray(weights,dtype=float)
0017 |     if w.shape!=targets.shape or not np.all(np.isfinite(w)) or np.any(w<=0):raise ValueError('Positive finite residual weights required')
0018 |     if not np.isfinite(tolerance) or tolerance<=0:raise ValueError('Positive price acceptance tolerance required')
0019 |     low=[1e-5,1e-5] if n==2 else [1e-5,-.5 if model=='vasicek' else 1e-6,1e-5]
0020 |     high=[10.,1.] if n==2 else [10.,.5,1.]
0021 |     def predict(p):
0022 |         if model=='hull_white':
0023 |             obj=HullWhite(*p,curve,'Q')
0024 |             return np.array([obj.bond_option(*row) for row in inputs])
0025 |         obj=(Vasicek if model=='vasicek' else CIR)(*p,'Q')
0026 |         return np.array([obj.bond(0.,t,rate) for t in inputs])
0027 |     def residual(p):return (predict(p)-targets)*w
0028 |     outcomes=[];solutions=[]
0029 |     for start in starts:
0030 |         start=np.asarray(start,dtype=float)
0031 |         if start.shape!=(n,) or not np.all(np.isfinite(start)) or np.any(start<low) or np.any(start>high):raise ValueError('Calibration start outside bounds')
0032 |         fit=least_squares(residual,start,bounds=(low,high),x_scale='jac',ftol=1e-12,xtol=1e-12,gtol=1e-12,max_nfev=2000)
0033 |         raw=predict(fit.x)-targets;error=float(np.max(np.abs(raw)))
0034 |         outcomes.append({'start':start.tolist(),'optimizer_success':bool(fit.success),'message':fit.message,'parameters':fit.x.tolist(),'max_price_error':error,'evaluations':fit.nfev})
0035 |         if fit.success and np.all(np.isfinite(raw)):solutions.append(fit)
0036 |     if not solutions:return {'status':'failed','measure':'Q','starts':outcomes,'reason':'No successful finite optimization'}
0037 |     best=min(solutions,key=lambda f:np.dot(f.fun,f.fun));raw=predict(best.x)-targets
0038 |     singular=np.linalg.svd(best.jac,compute_uv=False);rank=int(np.sum(singular>singular[0]*1e-8))
0039 |     condition=float(singular[0]/singular[-1]) if singular[-1]>0 else None
0040 |     names=('a','sigma') if n==2 else ('kappa','theta','sigma')
0041 |     at_boundary=bool(np.any(best.active_mask!=0));accepted=bool(np.max(np.abs(raw))<=tolerance)
0042 |     return {'status':'completed' if accepted else 'poor_fit','measure':'Q','model_id':model,'parameters':dict(zip(names,map(float,best.x))),
0043 |             'instruments':inputs.tolist(),'observed_prices':targets.tolist(),'fitted_prices':predict(best.x).tolist(),'residuals':raw.tolist(),
0044 |             'weights':w.tolist(),'objective':'sum((weight * price_residual)^2)','bounds':[low,high],'starts':outcomes,
0045 |             'max_price_error':float(np.max(np.abs(raw))),'acceptance_tolerance':tolerance,'jacobian_rank':rank,
0046 |             'jacobian_singular_values':singular.tolist(),'jacobian_condition':condition,'at_boundary':at_boundary,
0047 |             'weak_identification':bool(rank<n or condition is None or condition>1e6 or at_boundary),
0048 |             'warnings':['Synthetic examples are not market calibration.','Fit tolerance and local Jacobian diagnostics do not establish global identification.']}
```

**Source L9:** Function calibrate(model, instruments, prices, starts, *, rate=None, curve=None, weights=None, tolerance=1e-07) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L10:** Condition model not in ('vasicek', 'cir', 'hull_white') true ho toh indented branch execute; otherwise else/next statement; ValueError('Unsupported calibration model') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L11:** targets mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai; inputs mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L12:** n mein result store karta hai: model == 'hull_white' true ho toh 2, otherwise 3 choose karta hai

**Source L13:** Condition targets.ndim != 1 or len(targets) < n + 1 or (not np.all(np.isfinite(targets))) or np.any(targets <= 0) true ho toh indented branch execute; otherwise else/next statement; ValueError('Positive finite overdetermined price vector required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L14:** Condition inputs.shape != ((len(targets), 3) if model == 'hull_white' else (len(targets),)) or not np.all(np.isfinite(inputs)) true ho toh indented branch execute; otherwise else/next statement; ValueError('Bond maturities or [expiry,maturity,strike] rows required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L15:** Condition model != 'hull_white' and (np.any(inputs <= 0) or rate is None) true ho toh indented branch execute; otherwise else/next statement; ValueError('Positive maturities and fixed initial short rate required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L16:** w mein result store karta hai: weights is None true ho toh np.ones_like(targets), otherwise np.asarray(weights, dtype=float) choose karta hai

**Source L17:** Condition w.shape != targets.shape or not np.all(np.isfinite(w)) or np.any(w <= 0) true ho toh indented branch execute; otherwise else/next statement; ValueError('Positive finite residual weights required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L18:** Condition not np.isfinite(tolerance) or tolerance <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Positive price acceptance tolerance required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L19:** low mein result store karta hai: n == 2 true ho toh [1e-05, 1e-05], otherwise [1e-05, -0.5 if model == 'vasicek' else 1e-06, 1e-05] choose karta hai

**Source L20:** high mein result store karta hai: n == 2 true ho toh [10.0, 1.0], otherwise [10.0, 0.5, 1.0] choose karta hai

**Source L21:** Function predict(p) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L22:** Condition model == 'hull_white' true ho toh indented branch execute; otherwise else/next statement

**Source L23:** obj mein result store karta hai: HullWhite: initial-curve-aware one-factor Gaussian model banata hai

**Source L24:** Caller ko return deta hai: np.array: values ko numerical array banata hai

**Source L25:** obj mein result store karta hai: Vasicek if model == 'vasicek' else CIR ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L26:** Caller ko return deta hai: np.array: values ko numerical array banata hai

**Source L27:** Function residual(p) define karta hai; indented body abhi execute nahi, call par chalegi; Caller ko return deta hai: predict(p) - targets aur w par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L28:** outcomes mein result store karta hai: Ordered values/grouping [] construct karta hai; solutions mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L29:** Har starts item ko start assign karke indented body repeat karta hai

**Source L30:** start mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai

**Source L31:** Condition start.shape != (n,) or not np.all(np.isfinite(start)) or np.any(start < low) or np.any(start > high) true ho toh indented branch execute; otherwise else/next statement; ValueError('Calibration start outside bounds') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L32:** fit mein result store karta hai: least_squares ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L33:** raw mein result store karta hai: predict(fit.x) aur targets par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain; error mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L34:** outcomes.append: one item list mein add karta hai

**Source L35:** Condition fit.success and np.all(np.isfinite(raw)) true ho toh indented branch execute; otherwise else/next statement; solutions.append: one item list mein add karta hai

**Source L36:** Condition not solutions true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: Named fields ka dictionary banata hai: 'status', 'measure', 'starts', 'reason'

**Source L37:** best mein result store karta hai: min: minimum leta hai; raw mein result store karta hai: predict(best.x) aur targets par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L38:** singular mein result store karta hai: np.linalg.svd numerical operation evaluate karta hai; inputs best.jac hain; rank mein result store karta hai: int: integer conversion karta hai

**Source L39:** condition mein result store karta hai: singular[-1] > 0 true ho toh float(singular[0] / singular[-1]), otherwise None choose karta hai

**Source L40:** names mein result store karta hai: n == 2 true ho toh ('a', 'sigma'), otherwise ('kappa', 'theta', 'sigma') choose karta hai

**Source L41:** at_boundary mein result store karta hai: bool ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; accepted mein result store karta hai: bool ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L42:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'status', 'measure', 'model_id', 'parameters', 'instruments', 'observed_prices', 'fitted_prices', 'residuals', 'weights', 'objective', 'bounds', 'starts', 'max_price_error', 'acceptance_tolerance', 'jacobian_rank', 'jacobian_singular_values', 'jacobian_condition', 'at_boundary', 'weak_identification', 'warnings'

**Source L43:** predict(best.x).tolist: array/series ko Python list banata hai; previous multiline statement ka continued part

**Source L44:** literal value 'sum((weight * price_residual)^2)' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L45:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L46:** literal value 'jacobian_singular_values' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L47:** bool ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; previous multiline statement ka continued part

**Source L48:** Ordered values/grouping ['Synthetic examples are not market calibration.', 'Fit tolerance and local Jacobian diagnostics do not establish global identification.'] construct karta hai; previous multiline statement ka continued part

## 7. Interview questions aur suggested answers

### 1. Feller violated toh negative states?

Exact CIR transition still nonnegative; zero boundary may become attainable. Euler can go negative, so scheme and boundary must be explicit.

### 2. Exact simulation means exact price?

State law exact ho sakti hai; discount integral numerical scheme adds bias. Sampling error also remains.

### 3. Hull-White curve perfect fit means correct model?

Only initial-curve matching. Volatility, dynamics and optionality need separate calibration/validation.

### 4. P/Q why separate?

Historical likelihood and risk-neutral instrument values different probability measures; market price of risk relates them, not silently assumed equal.

### 5. Weak identification ka matlab?

Different parameters nearly same prices produce karte hain; residual small but parameter uncertainty/stability poor ho sakti hai.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: Vasicek t->infinity mean?

Pehle khud solve karo. Checkpoint: Theta; variance approaches sigma^2/(2*kappa) for kappa>0.

### Exercise 2: BondT=0 sanity?

Pehle khud solve karo. Checkpoint: Price 1 per unit at same date; future discount factor positivity required.

### Exercise 3: CIR steps double while same randomness?

Pehle khud solve karo. Checkpoint: Coupled grid differences reduce sampling noise in discretisation comparison; bias not zero by declaration.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 10_Phase1_Short_Rate_Models.ipynb --minimum-plots 8 --output-dir .tmp/learning-rerun-p1
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/upgrade_phase1_report.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_phase1_report.md)

[docs/model_development_learning_guide/02_vasicek.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/model_development_learning_guide/02_vasicek.md)

[docs/model_development_learning_guide/03_cir.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/model_development_learning_guide/03_cir.md)

[docs/model_development_learning_guide/04_hull_white.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/model_development_learning_guide/04_hull_white.md)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
