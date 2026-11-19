# P6 | Final evidence, independent demo aur interview defence

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [15_Phase6_Interview_and_Evidence.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/15_Phase6_Interview_and_Evidence.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

Phase 6 whole upgrade ko traceable release mein consolidate karta hai. Capability registry source, named tests, learning chapters and archived benchmarks connect karti hai. Fail-closed gate requires actual executed evidence; README text ya existing code alone complete proof nahi.

Notebook independent teaching calculations derive karta hai and archived capability snapshot inspect karta hai. Archived dirty working-tree receipts historical development evidence hain; exact committed SHA ke clean hosted release receipts separate hain. Is documentation edition mein financial results rerun hone ka claim nahi.

## 2. Input se output tak flow

Spec hash ->23 capability groups -> source/named tests -> JUnit and fresh benchmark receipts -> archive preservation -> notebook evidence -> release/CI -> bounded research claim.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### OU derivation

Integrate conditional Gaussian mean and diffusion loading variance, then exp(-mean+variance/2). This reference route independently challenges closed-form bond code.

### Finite difference

Central derivative uses P(r+h)-P(r-h) over 2h. h ladder separates truncation and floating cancellation.

### Black expectation

Discounted lognormal payoff can be integrated numerically; parity and analytical formula give distinct checks.

### CI versus gate

Nominal 95% interval is sampling uncertainty display. Declared 5SE regression gate has different width/purpose; do not call 5SE a 95% interval.

### Archive integrity

717 earlier files exact-byte hashes retained. Learning text normalizes CRLF/LF explicitly; data/numeric archive bytes not silently normalized.

### Evidence states

Implemented,tested,technical reference-validated,partial,unsupported and production-approved distinct categories. Structural chapter check does not prove personal learning.

## 4. Actual recorded results: kya conclude kar sakte hain

Phase 6 release baseline 841 tests passed,17 new cases,zero failures/errors/skips; hosted coverage 86.1581%. These are2026-11-17 financial release counts, not claimed new tests added for this PDF edition.

20 consolidated acceptance checks and 12 interview-demo checks passed. Notebook8 code cells/4 plots; registry23 capability groups, not 23 independent models.

OU unit bond examples1y .968065,3y .899634,5y .832493,10y .683159. Black76 call 10.960965,put 8.092973; difference2.867992 matches discounted forward parity.

MC main budgets1000/5000/20000 have SE.557911/.245479/.122754 in saved demo. Reduced SE expected; no trading-profit inference.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: Phase 6: interview derivations and the evidence trail

Cell ka kaam / result ka meaning: Source-backed snapshot equality and 12 demo checks run. Snapshot archival family receipts not substitutes for exact commit hosted CI.

# Phase 6: interview derivations and the evidence trail

Is notebook ka purpose hai ki tum models ko derive, reproduce aur defend kar sako.
Synthetic examples and archived public/synthetic evidence only. Technical checks
are not independent organizational approval or proof of personal mastery.

```python
001 | from pathlib import Path
002 | import sys,json,math
003 | ROOT=next(p for p in [Path.cwd(),*Path.cwd().parents] if (p/'src/fi_platform').is_dir())
004 | sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
005 | import numpy as np
006 | import pandas as pd
007 | import matplotlib.pyplot as plt
008 | from scipy.integrate import quad
009 | from IPython.display import display
010 | from interview_demo import run_demo
011 | from fi_platform.validation.upgrade_acceptance import build_snapshot
012 | snapshot=build_snapshot(ROOT)
013 | assert snapshot==json.loads((ROOT/'artifacts/upgrade_phase6_2026-11-17/capability_snapshot.json').read_bytes())
014 | demo=run_demo()
015 | assert demo['status']=='passed' and all(c['passed'] for c in demo['checks'])
016 | plt.rcParams.update({'figure.figsize':(10,4),'axes.grid':True,'grid.alpha':.2})
017 | display(pd.DataFrame(demo['checks']))
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** sys, json, math import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** ROOT mein result store karta hai: next: generator ka pehla matching item leta hai; default na ho aur match absent ho toh StopIteration

**L004:** sys.path[:0] mein result store karta hai: Ordered values/grouping [str(ROOT / 'src'), str(ROOT / 'scripts')] construct karta hai

**L005:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L006:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L007:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L008:** scipy.integrate se quad import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L009:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L010:** interview_demo se run_demo import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L011:** fi_platform.validation.upgrade_acceptance se build_snapshot import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L012:** snapshot mein result store karta hai: build_snapshot: registry, archived evidence and documentation inventory ka source-backed snapshot banata hai

**L013:** Condition snapshot == json.loads((ROOT / 'artifacts/upgrade_phase6_2026-11-17/capability_snapshot.json').read_bytes()) true hona required hai; false par AssertionError se cell/check stop hota hai

**L014:** demo mein result store karta hai: run_demo: independent numerical teaching calculations aur12 demo checks run karta hai

**L015:** Condition demo['status'] == 'passed' and all((c['passed'] for c in demo['checks'])) true hona required hai; false par AssertionError se cell/check stop hota hai

**L016:** plt.rcParams.update: named entries supplied values se update karta hai

**L017:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                                         check     actual  reference  \
0                         OU integral bond 1.0   0.968065   0.968065
1                         OU integral bond 3.0   0.899634   0.899634
2                         OU integral bond 5.0   0.832493   0.832493
3                        OU integral bond 10.0   0.683159   0.683159
4                          OU state derivative  -1.318409  -1.318409
5           Black76 direct expectation formula  10.960965  10.960965
6            Black76 discounted forward parity   2.867992   2.867992
7          Black76 Gaussian payoff integration  10.960965  10.960965
8             Declared 5-SE sampling gate 1000  11.398304  10.960965
9             Declared 5-SE sampling gate 5000  11.094201  10.960965
10           Declared 5-SE sampling gate 20000  11.008173  10.960965
11  Underperforming challenger is not promoted   3.000000   3.000000

    absolute_error     tolerance  passed
0     0.000000e+00  1.000000e-11    True
1     1.110223e-16  1.000000e-11    True
2     0.000000e+00  1.000000e-11    True
3     1.110223e-16  1.000000e-11    True
4     5.646905e-11  1.000000e-08    True
5     1.776357e-14  1.000000e-11    True
6     8.881784e-16  1.000000e-11    True
7     2.309264e-14  1.000000e-09    True
8     4.373391e-01  2.789556e+00    True
9     1.332359e-01  1.227394e+00    True
10    4.720783e-02  6.137689e-01    True
11    0.000000e+00  0.000000e+00    True
```

> Interpretation / interview mein bolne layak: Source-backed snapshot equality and 12 demo checks run. Snapshot archival family receipts not substitutes for exact commit hosted CI.

### Cell 4: Derive an OU bond without calling its formula helper

Cell ka kaam / result ka meaning: OU mean and variance numerically integrated separately; exp(-mean+variance/2) compared with analytical engine. Overlapping curves show numerical agreement in this grid.

## Derive an OU bond without calling its formula helper

The integrating-factor solution makes the short rate Gaussian. The accumulated
rate I is also Gaussian: bond value is exp(-E[I]+Var[I]/2). We integrate its mean
and stochastic kernel directly, then compare with the model implementation.
Historical P estimation and Q pricing are different assumptions.

```python
001 | from fi_platform.short_rates.vasicek import Vasicek
002 | k,theta,sigma,r0=.6,.04,.015,.03
003 | model=Vasicek(k,theta,sigma,'Q');rows=[]
004 | for T in np.linspace(.1,10,60):
005 |     mean=quad(lambda u:theta+(r0-theta)*math.exp(-k*u),0,T)[0]
006 |     variance=quad(lambda u:(sigma*(1-math.exp(-k*(T-u)))/k)**2,0,T)[0]
007 |     derived=math.exp(-mean+.5*variance)
008 |     actual=model.bond(0,T,r0)
009 |     assert abs(derived-actual)<1e-10
010 |     rows.append({'maturity':T,'derived':derived,'engine':actual})
011 | curve=pd.DataFrame(rows)
012 | ax=curve.plot(x='maturity',y=['derived','engine'],style=['-','--'],title='OU discount curve: derivation versus engine')
013 | ax.set_ylabel('Discount factor');plt.show()
```

#### Line-by-line explanation

**L001:** fi_platform.short_rates.vasicek se Vasicek import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** (k, theta, sigma, r0) mein result store karta hai: Ordered values/grouping (0.6, 0.04, 0.015, 0.03) construct karta hai

**L003:** model mein result store karta hai: Vasicek: declared kappa/theta/sigma/measure ka Gaussian mean-reverting model banata hai; rows mein result store karta hai: Ordered values/grouping [] construct karta hai

**L004:** Har np.linspace(0.1, 10, 60) item ko T assign karke indented body repeat karta hai

**L005:** mean mein result store karta hai: quad(lambda u: theta + (r0 - theta) * math.exp(-k * u), 0, T) se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**L006:** variance mein result store karta hai: quad(lambda u: (sigma * (1 - math.exp(-k * (T - u))) / k) ** 2, 0, T) se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**L007:** derived mein result store karta hai: math.exp numerical operation evaluate karta hai; inputs -mean + 0.5 * variance hain

**L008:** actual mein result store karta hai: model.bond: given state/time/maturity ka analytical zero-coupon bond price deta hai

**L009:** Condition abs(derived - actual) < 1e-10 true hona required hai; false par AssertionError se cell/check stop hota hai

**L010:** rows.append: one item list mein add karta hai

**L011:** curve mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L012:** ax mein result store karta hai: curve.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L013:** ax.set_ylabel: y-axis label/units set karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P6 / cell4 / original saved PNG](assets/15_Phase6_Interview_and_Evidence_cell04_output00.png)

> Interpretation / interview mein bolne layak: OU mean and variance numerically integrated separately; exp(-mean+variance/2) compared with analytical engine. Overlapping curves show numerical agreement in this grid.

### Cell 6: Check a derivative, and distinguish numerical errors

Cell ka kaam / result ka meaning: Derivative error decreases then roundoff limits. Very small h not automatically most trustworthy; central and analytic formulas independent routes.

## Check a derivative, and distinguish numerical errors

With B(T)=(1-exp(-kT))/k, state delta is -B(T)P. A central difference trades
truncation error against floating-point cancellation. This is state sensitivity;
curve-refit risk is a different object.

```python
001 | T=5.;B=(1-math.exp(-k*T))/k;reference=-B*model.bond(0,T,r0)
002 | bumps=np.logspace(-2,-7,6);errors=[]
003 | for h in bumps:
004 |     fd=(model.bond(0,T,r0+h)-model.bond(0,T,r0-h))/(2*h)
005 |     errors.append(abs(fd-reference))
006 | fig,ax=plt.subplots();ax.loglog(bumps,errors,'o-');ax.set_xlabel('State bump in decimal rate');ax.set_ylabel('Absolute delta error');ax.set_title('Finite-difference bump ladder');plt.show()
007 | display(pd.DataFrame({'bump':bumps,'absolute_error':errors}))
```

#### Line-by-line explanation

**L001:** T mein result store karta hai: literal value 5.0 set/use karta hai; iski units aur role controls/cell context mein defined hain; B mein result store karta hai: 1 - math.exp(-k * T) aur k par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; reference mein result store karta hai: -B aur model.bond(0, T, r0) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L002:** bumps mein result store karta hai: np.logspace numerical operation evaluate karta hai; inputs -2, -7, 6 hain; errors mein result store karta hai: Ordered values/grouping [] construct karta hai

**L003:** Har bumps item ko h assign karke indented body repeat karta hai

**L004:** fd mein result store karta hai: model.bond(0, T, r0 + h) - model.bond(0, T, r0 - h) aur 2 * h par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L005:** errors.append: one item list mein add karta hai

**L006:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta; ax.loglog: both axes log-scale par values plot karta hai; ax.set_xlabel: x-axis label/units set karta hai; ax.set_ylabel: y-axis label/units set karta hai; ax.set_title: plot title set karta hai; plt.show: prepared figure notebook output mein display karta hai

**L007:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P6 / cell6 / original saved PNG](assets/15_Phase6_Interview_and_Evidence_cell06_output00.png)

```text
           bump  absolute_error
0  1.000000e-02    5.511169e-05
1  1.000000e-03    5.511101e-07
2  1.000000e-04    5.510995e-09
3  1.000000e-05    5.646905e-11
4  1.000000e-06    4.345102e-11
5  1.000000e-07    1.206013e-11
```

> Interpretation / interview mein bolne layak: Derivative error decreases then roundoff limits. Very small h not automatically most trustworthy; central and analytic formulas independent routes.

### Cell 8: Price an option and report sampling uncertainty honestly

Cell ka kaam / result ka meaning: Black76 parity and MC intervals example separate from BS canonical pricing. Nominal 95% intervals and 5SE acceptance criterion explicitly different.

## Price an option and report sampling uncertainty honestly

The demo uses both the Black forward expectation formula and a separate Gaussian
payoff integral. MC confidence intervals describe sampling uncertainty; they do
not include model error. A nominal 95% interval can legitimately miss. The 5-SE
regression check is separately declared and is not a 95% interval.

```python
001 | display(pd.Series(demo['black76']))
002 | mc=pd.DataFrame(demo['monte_carlo']);display(mc)
003 | fig,ax=plt.subplots();ax.errorbar(mc.paths,mc.estimate,yerr=1.96*mc.standard_error,fmt='o',capsize=5,label='Estimate and nominal 95% interval')
004 | ax.axhline(mc.analytical.iloc[0],color='darkred',label='Analytical value');ax.set_xscale('log');ax.set_xlabel('Independent paths');ax.set_ylabel('Synthetic option value');ax.set_title('Monte Carlo uncertainty');ax.legend();plt.show()
```

#### Line-by-line explanation

**L001:** display: already computed object ko notebook output mein render karta hai

**L002:** mc mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; display: already computed object ko notebook output mein render karta hai

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta; ax.errorbar: point estimate ke around supplied error widths plot karta hai; interval definition guide mein dekho

**L004:** ax.axhline: horizontal benchmark/threshold line draw karta hai; ax.set_xscale: x-axis scale set karta hai; ax.set_xlabel: x-axis label/units set karta hai; ax.set_ylabel: y-axis label/units set karta hai; ax.set_title: plot title set karta hai; ax.legend: series labels show karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
call          10.960965
put            8.092973
parity_rhs     2.867992
dtype: float64
```

```text
   paths   estimate  standard_error    lower95   upper95  analytical  covers95
0   1000  11.398304        0.557911  10.304798  12.49181   10.960965      True
1   5000  11.094201        0.245479  10.613062  11.57534   10.960965      True
2  20000  11.008173        0.122754  10.767576  11.24877   10.960965      True
```

![P6 / cell8 / original saved PNG](assets/15_Phase6_Interview_and_Evidence_cell08_output02.png)

> Interpretation / interview mein bolne layak: Black76 parity and MC intervals example separate from BS canonical pricing. Nominal 95% intervals and 5SE acceptance criterion explicitly different.

### Cell 10: Defend a negative forecasting result

Cell ka kaam / result ka meaning: Toy promotion and actual Phase 5 selection agree on baselines, but toy losses are not actual historical loss estimates. test_previously_inspected remains True.

## Defend a negative forecasting result

A toy challenger has loss 1.05 against a baseline loss 1 in every fold. It should
not be promoted simply because it is more complex. The actual Phase 5 study also
retained baselines, using its predeclared multi-fold policy and real archived
Treasury observations. Do not confuse the toy losses below with actual results.

```python
001 | display(pd.DataFrame([{'target':k,'selected':v['selected_model'],'decision':v['disposition']} for k,v in demo['promotion'].items()]))
002 | actual=json.loads((ROOT/'artifacts/upgrade_phase5_2026-11-17/study/report.json').read_bytes())
003 | display(pd.DataFrame([{'target':k,'actual_selected':v['selected_model'],'decision':v['disposition']} for k,v in actual['selection'].items()]))
004 | assert actual['protocol']['test_previously_inspected']
005 | print('Previously inspected history: retrospective evaluation, not a new untouched holdout.')
```

#### Line-by-line explanation

**L001:** display: already computed object ko notebook output mein render karta hai

**L002:** actual mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** Condition actual['protocol']['test_previously_inspected'] true hona required hai; false par AssertionError se cell/check stop hota hai

**L005:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
      target          selected         decision
0       mean       zero_change  policy_baseline
1  direction  training_up_rate  policy_baseline
2   variance         rolling60  policy_baseline
```

```text
      target   actual_selected         decision
0       mean       zero_change  policy_baseline
1  direction  training_up_rate  policy_baseline
2   variance         rolling60  policy_baseline
```

```text
Previously inspected history: retrospective evaluation, not a new untouched holdout.
```

> Interpretation / interview mein bolne layak: Toy promotion and actual Phase 5 selection agree on baselines, but toy losses are not actual historical loss estimates. test_previously_inspected remains True.

### Cell 12: Reproduce the overlap-purge learning exercise

Cell ka kaam / result ka meaning: Five-day toy label purge removes four overlapping rows. Train 142/calibration 30/evaluation 40; synthetic daily calendar differs from Treasury publishing calendar.

## Reproduce the overlap-purge learning exercise

Five-day label maturity requires four overlapping rows to be purged at the boundary
under this synthetic daily calendar. Actual study folds use observed Treasury dates.

```python
001 | from datetime import date,timedelta
002 | from fi_platform.timeseries.walk_forward import build_folds
003 | origins=[date(2020,1,1)+timedelta(days=i) for i in range(220)]
004 | outcomes=[d+timedelta(days=5) for d in origins]
005 | blocks=[{'name':'exercise','stage':'validation','start':str(outcomes[180]),'end':str(outcomes[219])}]
006 | fold=build_folds(origins,outcomes,blocks,min_train=100,calibration_size=30,min_evaluation=20)[0]
007 | assert outcomes[fold.train[-1]]<=origins[fold.calibration[0]]
008 | assert outcomes[fold.calibration[-1]]<=origins[fold.evaluation[0]]
009 | assert fold.purged_before_evaluation==4
010 | display(pd.Series({'training_rows':len(fold.train),'calibration_rows':len(fold.calibration),'evaluation_rows':len(fold.evaluation),'purged_before_evaluation':fold.purged_before_evaluation}))
```

#### Line-by-line explanation

**L001:** datetime se date, timedelta import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** fi_platform.timeseries.walk_forward se build_folds import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** origins mein result store karta hai: Comprehension: i ko range(220) se iterate; har retained item se date(2020, 1, 1) + timedelta(days=i) banata hai

**L004:** outcomes mein result store karta hai: Comprehension: d ko origins se iterate; har retained item se d + timedelta(days=5) banata hai

**L005:** blocks mein result store karta hai: Ordered values/grouping [{'name': 'exercise', 'stage': 'validation', 'start': str(outcomes[180]), 'end': str(outcomes[219])}] construct karta hai

**L006:** fold mein result store karta hai: build_folds(origins, outcomes, blocks, min_train=100, calibration_size=30, min_evaluation=20) se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**L007:** Condition outcomes[fold.train[-1]] <= origins[fold.calibration[0]] true hona required hai; false par AssertionError se cell/check stop hota hai

**L008:** Condition outcomes[fold.calibration[-1]] <= origins[fold.evaluation[0]] true hona required hai; false par AssertionError se cell/check stop hota hai

**L009:** Condition fold.purged_before_evaluation == 4 true hona required hai; false par AssertionError se cell/check stop hota hai

**L010:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
training_rows               142
calibration_rows             30
evaluation_rows              40
purged_before_evaluation      4
dtype: int64
```

> Interpretation / interview mein bolne layak: Five-day toy label purge removes four overlapping rows. Train 142/calibration 30/evaluation 40; synthetic daily calendar differs from Treasury publishing calendar.

### Cell 14: Follow each claim to evidence

Cell ka kaam / result ka meaning: 23 capability groups count requirement categories; bar height neither model count nor completion percentage. production/organizational approval flags False.

## Follow each claim to evidence

The graph counts mapped capability groups, not independent models or completion
percentages. Each row points to exact source, named tests, a learning chapter and
technical numerical evidence. Production and organizational-approval flags remain false.

```python
001 | cap=pd.DataFrame(snapshot['capabilities'])
002 | display(cap[['id','capability','phase','supported_scope','technical_validation','production_ready']])
003 | ax=cap.groupby('phase').size().plot.bar(title='Mapped research capability groups by implementation phase',rot=0)
004 | ax.set_ylabel('Capability groups, not approved models');plt.show()
005 | assert not cap.production_ready.any() and not cap.organizational_independence.any()
```

#### Line-by-line explanation

**L001:** cap mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** ax mein result store karta hai: cap.groupby('phase').size().plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L004:** ax.set_ylabel: y-axis label/units set karta hai; plt.show: prepared figure notebook output mein display karta hai

**L005:** Condition not cap.production_ready.any() and (not cap.organizational_independence.any()) true hona required hai; false par AssertionError se cell/check stop hota hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
      id                                         capability  phase  \
0   A1.1  Vasicek exact/Euler simulation and bond/yield/...      1
1   A1.2       Vasicek parameter estimation and calibration      1
2   A2.1  CIR positivity, exact states, bonds and discou...      1
3   A2.2           CIR estimation/calibration and stability      1
4     A3  Hull-White initial curve, drift, simulation an...      1
5     A4             Three-model comparison and sensitivity      1
6     B1  Black-Scholes price, Greeks, parity, IV and bo...      2
7     B2   Black-76 forward price, Greeks and stable limits      2
8     B3     CRR European/American tree, delta and exercise      2
9     B4  GBM Monte Carlo, confidence intervals and vari...      2
10  B5.1  Dated Black caplets/floorlets and European swa...      2
11  B5.2           Model-based rate options and sensitivity      2
12    B6                Research implied-volatility surface      2
13    C1  Integrated model/option portfolio Greeks and s...      3
14    C2   VaR/ES, stress, replay and exception diagnostics      3
15    C3      Calibration, numerical budgets and governance      3
16    D1  Typed interfaces, bounded execution and authen...      4
17    D2  Persisted runs, migrations and reproducible ar...      4
18    D3  Failures, locks, interruption and structured l...      4
19    E1  Chronological folds, overlap purge and forecas...      5
20    E2   Baseline promotion and hyperparameter discipline      5
21    E3  Residual/regime, feature/seed, calibration and...      5
22    E4  Credit selection/calibration, discrimination a...      5

                                      supported_scope  \
0   Gaussian rates; exact joint rate/integral; Eul...
1   Separate P transition likelihood and Q price f...
2   Noncentral chi-square states, zero-df atom, no...
3   Strictly positive observed states for likeliho...
4   Supported smooth initial discount curves; curv...
5   Assumptions, positivity, tractability, calibra...
6   European spot calls/puts; continuous determini...
7   Unshifted nonnegative forward/strike; explicit...
8   Constant r/q/vol; bounded grid and valid Q pro...
9   European terminal payoff; antithetic and indep...
10  Separate projection/discount curves for Black;...
11  Vasicek/HW analytic under support gates; three...
12  Strike/expiry rectangular total variance; line...
13  Existing DV01/duration/convexity preserved; su...
14  P-factor scenarios and Q valuation; strictly l...
15  Model cards, retained findings and explicit no...
16  Existing FastAPI/Streamlit, three bounded stud...
17  Schema v3 small SQL metadata plus bounded immu...
18            Shared-volume synchronous run lifecycle
19  One-step full study; expanding/rolling fold bu...
20  Three predeclared validation folds and two ret...
21  RMSE/MAE/Brier/logloss/QLIKE, regimes, two for...
22  Mature disjoint synthetic cohorts; PD/LGD/CCF/...

                                 technical_validation  production_ready
0   Riccati integration, Gaussian quadrature, Quan...             False
1   Synthetic recovery, residual and rank/starting...             False
2   Riccati and QuantLib price references; boundar...             False
3   Synthetic parameter recovery and calibration r...             False
4   Backward PDE, independent integration, QuantLi...             False
5   Executed comparison CSV and the separate model...             False
6   Lognormal payoff integration, QuantLib and fin...             False
7   Payoff integration, parity and Greek finite di...             False
8   Hand two-step tree, analytical convergence and...             False
9   Analytical prices, fixed-seed sampling gates, ...             False
10       QuantLib, dated payoff and parity references             False
11  Separate Gaussian integration, CIR PDE and MC;...             False
12  Quote reproduction and finite-grid financial i...             False
13  Independent payoff integrals and bump ladders;...             False
14  Tail metrics, accounting and future-mutation t...             False
15  Separate price, derivative, sampling, discreti...             False
16  HTTP execution and rejection checks, not finan...             False
17  SQLite/PostgreSQL migration, transaction and h...             False
18       Failure injection and store isolation checks             False
19         Information-time and future-mutation tests             False
20  Validation-only gates; duplicate/test score an...             False
21  Separate fitted-parameter scoring and Kalman a...             False
22  Label mutation, score/rank and financial ident...             False
```

![P6 / cell14 / original saved PNG](assets/15_Phase6_Interview_and_Evidence_cell14_output01.png)

> Interpretation / interview mein bolne layak: 23 capability groups count requirement categories; bar height neither model count nor completion percentage. production/organizational approval flags False.

### Cell 16: What to show, and what not to claim

Cell ka kaam / result ka meaning: Old local receipts show dirty True at development time; final clean SHA CI receipts separately release-linked.717 files preserved and 12 chapter elements are structural checks, not personal mastery certification.

## What to show, and what not to claim

Open the Project evidence dashboard page and the final release receipts for current
CI/deployment evidence. Show a derivation, a passed identity, a failure case and a
limitation. Explain shared-component technical validation honestly. Use the
interview guide's exercises to assess personal readiness; software cannot certify it.

```python
001 | display(pd.DataFrame(snapshot['benchmarks'])[['family','checks','source_revision','working_tree_dirty']])
002 | display(pd.DataFrame(snapshot['learning'])[['chapter','sections','assessment']])
003 | print('Prior archived files preserved:',snapshot['archive_preservation']['preserved_files'])
004 | print(snapshot['release_evidence'])
005 | print('Interview route: docs/upgrade_interview_walkthrough.md')
006 | print('Remaining restrictions: docs/upgrade_limitations.md')
```

#### Line-by-line explanation

**L001:** display: already computed object ko notebook output mein render karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L004:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L005:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L006:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
        family  checks                           source_revision  \
0        rates      38  e17830eb06fcf7de462edc6220b88c01cf1b3093
1  derivatives     135  cad8704bfc4c38aeea3e09e7c3b6c9a00956936c
2         risk      60  55e032d85aa3fb1271e1470852f863148c6a59aa
3  application      28  9c6c889ba7e550eebfee2e900f845bf375b11371
4     temporal     287  29d5f2f8c107816cf92ee7f260c0a452139611bc

   working_tree_dirty
0                True
1                True
2                True
3                True
4                True
```

```text
                                      chapter  sections  \
0                               02_vasicek.md        12
1                                   03_cir.md        12
2                            04_hull_white.md        12
3                 05_black_scholes_black76.md        12
4                 06_trees_and_monte_carlo.md        12
5                          07_rate_options.md        12
6                   08_volatility_surfaces.md        12
7        09_portfolio_revaluation_and_risk.md        12
8   10_numerical_validation_and_governance.md        12
9         11_model_application_engineering.md        12
10  12_walk_forward_and_credit_calibration.md        12

                                           assessment
0   Structural evidence only; learner understandin...
1   Structural evidence only; learner understandin...
2   Structural evidence only; learner understandin...
3   Structural evidence only; learner understandin...
4   Structural evidence only; learner understandin...
5   Structural evidence only; learner understandin...
6   Structural evidence only; learner understandin...
7   Structural evidence only; learner understandin...
8   Structural evidence only; learner understandin...
9   Structural evidence only; learner understandin...
10  Structural evidence only; learner understandin...
```

```text
Prior archived files preserved: 717
Final exact-revision tests, security/container CI and publication receipts are in the Phase 6 release; this inventory does not claim those jobs ran merely because it exists.
Interview route: docs/upgrade_interview_walkthrough.md
Remaining restrictions: docs/upgrade_limitations.md
```

> Interpretation / interview mein bolne layak: Old local receipts show dirty True at development time; final clean SHA CI receipts separately release-linked.717 files preserved and 12 chapter elements are structural checks, not personal mastery certification.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### check_receipt

> Algorithm ko samjho: Check status,count,boolean pass flags,revision and clean working tree when required. Empty or stale successful-looking receipts rejected. This checks evidence contract, not recomputing finance inside receipt.

Source: [src/fi_platform/validation/upgrade_acceptance.py#L52](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/validation/upgrade_acceptance.py#L52). Exact source lines 52-60.

```python
0052 | def check_receipt(receipt,expected_count,*,revision=None,require_clean=False):
0053 |     checks=receipt.get('checks',[])
0054 |     if receipt.get('status')!='passed' or len(checks)!=expected_count or not checks:
0055 |         raise ValueError('Missing, incomplete or failed benchmark receipt')
0056 |     if not all(c.get('passed',c.get('status')=='pass') is True for c in checks):
0057 |         raise ValueError('Benchmark contains failed/nonboolean check')
0058 |     if revision is not None and receipt.get('source_revision')!=revision:raise ValueError('Benchmark revision mismatch')
0059 |     if require_clean and receipt.get('working_tree_dirty') is not False:raise ValueError('Dirty or unknown benchmark checkout')
0060 |     return len(checks)
```

**Source L52:** Function check_receipt(receipt, expected_count, *, revision=None, require_clean=False) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L53:** checks mein result store karta hai: receipt.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai

**Source L54:** Condition receipt.get('status') != 'passed' or len(checks) != expected_count or (not checks) true ho toh indented branch execute; otherwise else/next statement

**Source L55:** ValueError('Missing, incomplete or failed benchmark receipt') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L56:** Condition not all((c.get('passed', c.get('status') == 'pass') is True for c in checks)) true ho toh indented branch execute; otherwise else/next statement

**Source L57:** ValueError('Benchmark contains failed/nonboolean check') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L58:** Condition revision is not None and receipt.get('source_revision') != revision true ho toh indented branch execute; otherwise else/next statement; ValueError('Benchmark revision mismatch') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L59:** Condition require_clean and receipt.get('working_tree_dirty') is not False true ho toh indented branch execute; otherwise else/next statement; ValueError('Dirty or unknown benchmark checkout') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L60:** Caller ko return deta hai: len: items/rows ki count leta hai

### verify_archives

> Algorithm ko samjho: Read 717-file baseline mapping, resolve contained paths, compare raw bytes SHA. Failure identifies changed/missing historical file; no normalization silently repairs archive.

Source: [src/fi_platform/validation/upgrade_acceptance.py#L84](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/validation/upgrade_acceptance.py#L84). Exact source lines 84-89.

```python
0084 | def verify_archives(root):
0085 |     manifest=json.loads(contained(root,'config/validation/upgrade_archive_baseline.json').read_bytes())
0086 |     if not manifest['files']:raise ValueError('Empty preserved archive baseline')
0087 |     for name,sha in manifest['files'].items():
0088 |         if digest(contained(root,name))!=sha:raise ValueError('Archived bytes changed: '+name)
0089 |     return {'baseline_revision':manifest['revision'],'preserved_files':len(manifest['files'])}
```

**Source L84:** Function verify_archives(root) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L85:** manifest mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**Source L86:** Condition not manifest['files'] true ho toh indented branch execute; otherwise else/next statement; ValueError('Empty preserved archive baseline') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L87:** Har manifest['files'].items() item ko (name, sha) assign karke indented body repeat karta hai

**Source L88:** Condition digest(contained(root, name)) != sha true ho toh indented branch execute; otherwise else/next statement; ValueError('Archived bytes changed: ' + name) raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L89:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'baseline_revision', 'preserved_files'

### run_demo

> Algorithm ko samjho: Independent OU Gaussian integral and Black payoff quadrature/parity,finite-difference derivative,seeded MC convergence and toy baseline promotion run. Twelve checks numerical teaching evidence; no claim of borrower/trading outcome or human mastery.

Source: [scripts/interview_demo.py#L11](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/scripts/interview_demo.py#L11). Exact source lines 11-54.

```python
0011 | def run_demo():
0012 |     from fi_platform.short_rates.vasicek import Vasicek
0013 |     from fi_platform.pricing.options.black76 import price
0014 |     checks=[]
0015 |     def check(name,actual,expected,tolerance):
0016 |         error=abs(float(actual)-float(expected));passed=error<=tolerance
0017 |         checks.append({'check':name,'actual':float(actual),'reference':float(expected),'absolute_error':error,'tolerance':tolerance,'passed':passed})
0018 |         if not passed:raise AssertionError(name)
0019 |     k,theta,sigma,rate=.6,.04,.015,.03;model=Vasicek(k,theta,sigma,'Q');curves=[]
0020 |     # Solve the OU process on paper first. Then integrate the deterministic mean
0021 |     # and stochastic integral kernel, independently of production bond helpers.
0022 |     for maturity in (1.,3.,5.,10.):
0023 |         mean=quad(lambda u:theta+(rate-theta)*math.exp(-k*u),0,maturity,epsabs=1e-12)[0]
0024 |         variance=quad(lambda u:(sigma*(1-math.exp(-k*(maturity-u)))/k)**2,0,maturity,epsabs=1e-12)[0]
0025 |         derived=math.exp(-mean+.5*variance);actual=model.bond(0,maturity,rate)
0026 |         check('OU integral bond '+str(maturity),actual,derived,1e-11)
0027 |         curves.append({'maturity':maturity,'derived_price':derived,'engine_price':actual,'mean_integral':mean,'variance_integral':variance})
0028 |     h=1e-5;maturity=5.;b=(1-math.exp(-k*maturity))/k
0029 |     finite_delta=(model.bond(0,maturity,rate+h)-model.bond(0,maturity,rate-h))/(2*h)
0030 |     check('OU state derivative',finite_delta,-b*model.bond(0,maturity,rate),1e-8)
0031 |     f,strike,t,vol,df=103.,100.,1.5,.2,math.exp(-.03*1.5)
0032 |     d1=(math.log(f/strike)+.5*vol*vol*t)/(vol*math.sqrt(t));d2=d1-vol*math.sqrt(t)
0033 |     hand=df*(f*ndtr(d1)-strike*ndtr(d2));call=price(f,strike,t,vol,df,'call');put=price(f,strike,t,vol,df,'put')
0034 |     check('Black76 direct expectation formula',call,hand,1e-11)
0035 |     check('Black76 discounted forward parity',call-put,df*(f-strike),1e-11)
0036 |     # This simple exercise integrates the payoff directly; it is not the platform
0037 |     # reference adapter and makes no claim of organizational independence.
0038 |     kink=(math.log(strike/f)+.5*vol*vol*t)/(vol*math.sqrt(t))
0039 |     integrated=df*quad(lambda z:(f*math.exp(-.5*vol*vol*t+vol*math.sqrt(t)*z)-strike)*math.exp(-z*z/2)/math.sqrt(2*math.pi),kink,12,epsabs=1e-11)[0]
0040 |     check('Black76 Gaussian payoff integration',call,integrated,1e-9)
0041 |     rng=np.random.default_rng(20261117);convergence=[]
0042 |     for n in (1000,5000,20000):
0043 |         z=rng.normal(size=n);payoff=df*np.maximum(f*np.exp(-.5*vol*vol*t+vol*math.sqrt(t)*z)-strike,0)
0044 |         estimate=float(payoff.mean());se=float(payoff.std(ddof=1)/math.sqrt(n))
0045 |         convergence.append({'paths':n,'estimate':estimate,'standard_error':se,'lower95':estimate-1.96*se,'upper95':estimate+1.96*se,'analytical':call,'covers95':abs(estimate-call)<=1.96*se})
0046 |         check('Declared 5-SE sampling gate '+str(n),estimate,call,5*se)
0047 |     from fi_platform.ml.promotion import promote,BASELINES
0048 |     rows=[{'fold':str(i),'stage':'validation','category':c,'model':name,'loss':loss,'observations':100}
0049 |           for c,base in BASELINES.items() for i in range(3) for name,loss in [(base,1.),('complex_challenger',1.05)]]
0050 |     selection=promote(rows,['0','1','2'])
0051 |     check('Underperforming challenger is not promoted',sum(s['selected_model']==BASELINES[c] for c,s in selection.items()),3,0)
0052 |     return {'status':'passed','checks':checks,'curves':curves,'monte_carlo':convergence,
0053 |         'black76':{'call':call,'put':put,'parity_rhs':df*(f-strike)},'promotion':selection,
0054 |         'limitations':'Teaching exercise on synthetic inputs. 95% coverage is reported, not forced; 5-SE is a separate fixed-seed regression gate. Same project authorship; no human independent approval.'}
```

**Source L11:** Function run_demo() define karta hai; indented body abhi execute nahi, call par chalegi

**Source L12:** fi_platform.short_rates.vasicek se Vasicek import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**Source L13:** fi_platform.pricing.options.black76 se price import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**Source L14:** checks mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L15:** Function check(name, actual, expected, tolerance) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L16:** error mein result store karta hai: abs: absolute magnitude leta hai; passed mein result store karta hai: Comparison error <= tolerance ka boolean/mask result calculate karta hai

**Source L17:** checks.append: one item list mein add karta hai

**Source L18:** Condition not passed true ho toh indented branch execute; otherwise else/next statement; AssertionError(name) raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L19:** (k, theta, sigma, rate) mein result store karta hai: Ordered values/grouping (0.6, 0.04, 0.015, 0.03) construct karta hai; model mein result store karta hai: Vasicek: declared kappa/theta/sigma/measure ka Gaussian mean-reverting model banata hai; curves mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L20:** Comment: Solve the OU process on paper first. Then integrate the deterministic mean. Yeh explanation hai, executable statement nahi

**Source L21:** Comment: and stochastic integral kernel, independently of production bond helpers.. Yeh explanation hai, executable statement nahi

**Source L22:** Har (1.0, 3.0, 5.0, 10.0) item ko maturity assign karke indented body repeat karta hai

**Source L23:** mean mein result store karta hai: quad(lambda u: theta + (rate - theta) * math.exp(-k * u), 0, maturity, epsabs=1e-12) se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**Source L24:** variance mein result store karta hai: quad(lambda u: (sigma * (1 - math.exp(-k * (maturity - u))) / k) ** 2, 0, maturity, epsabs=1e-12) se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**Source L25:** derived mein result store karta hai: math.exp numerical operation evaluate karta hai; inputs -mean + 0.5 * variance hain; actual mein result store karta hai: model.bond: given state/time/maturity ka analytical zero-coupon bond price deta hai

**Source L26:** check ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L27:** curves.append: one item list mein add karta hai

**Source L28:** h mein result store karta hai: literal value 1e-05 set/use karta hai; iski units aur role controls/cell context mein defined hain; maturity mein result store karta hai: literal value 5.0 set/use karta hai; iski units aur role controls/cell context mein defined hain; b mein result store karta hai: 1 - math.exp(-k * maturity) aur k par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L29:** finite_delta mein result store karta hai: model.bond(0, maturity, rate + h) - model.bond(0, maturity, rate - h) aur 2 * h par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L30:** check ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L31:** (f, strike, t, vol, df) mein result store karta hai: Ordered values/grouping (103.0, 100.0, 1.5, 0.2, math.exp(-0.03 * 1.5)) construct karta hai

**Source L32:** d1 mein result store karta hai: math.log(f / strike) + 0.5 * vol * vol * t aur vol * math.sqrt(t) par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; d2 mein result store karta hai: d1 aur vol * math.sqrt(t) par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L33:** hand mein result store karta hai: df aur f * ndtr(d1) - strike * ndtr(d2) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; call mein result store karta hai: price ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; put mein result store karta hai: price ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L34:** check ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L35:** check ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L36:** Comment: This simple exercise integrates the payoff directly; it is not the platform. Yeh explanation hai, executable statement nahi

**Source L37:** Comment: reference adapter and makes no claim of organizational independence.. Yeh explanation hai, executable statement nahi

**Source L38:** kink mein result store karta hai: math.log(strike / f) + 0.5 * vol * vol * t aur vol * math.sqrt(t) par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L39:** integrated mein result store karta hai: df aur quad(lambda z: (f * math.exp(-0.5 * vol * vol * t + vol * math.sqrt(t) * z) - strike) * math.exp(-z * z / 2) / math.sqrt(2 * math.pi), kink, 12, epsabs=1e-11)[0] par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L40:** check ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L41:** rng mein result store karta hai: np.random.default_rng numerical operation evaluate karta hai; inputs 20261117 hain; convergence mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L42:** Har (1000, 5000, 20000) item ko n assign karke indented body repeat karta hai

**Source L43:** z mein result store karta hai: rng.normal ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; payoff mein result store karta hai: df aur np.maximum(f * np.exp(-0.5 * vol * vol * t + vol * math.sqrt(t) * z) - strike, 0) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L44:** estimate mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; se mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L45:** convergence.append: one item list mein add karta hai

**Source L46:** check ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L47:** fi_platform.ml.promotion se promote, BASELINES import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**Source L48:** rows mein result store karta hai: Comprehension: (c, base) ko BASELINES.items() se iterate; i ko range(3) se iterate; (name, loss) ko [(base, 1.0), ('complex_challenger', 1.05)] se iterate; har retained item se {'fold': str(i), 'stage': 'validation', 'category': c, 'model': name, 'loss': loss, 'observations': 100} banata hai

**Source L49:** Ordered values/grouping [(base, 1.0), ('complex_challenger', 1.05)] construct karta hai; previous multiline statement ka continued part

**Source L50:** selection mein result store karta hai: promote: sirf declared validation folds par pooled gain/consistency/deterioration gates apply karta hai

**Source L51:** check ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L52:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'status', 'checks', 'curves', 'monte_carlo', 'black76', 'promotion', 'limitations'

**Source L53:** Named fields ka dictionary banata hai: 'call', 'put', 'parity_rhs'; previous multiline statement ka continued part

**Source L54:** literal value 'Teaching exercise on synthetic inputs. 95% coverage is reported, not forced; 5-SE is a separate fixed-seed regression gate. Same project authorship; no human independent approval.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

## 7. Interview questions aur suggested answers

### 1. Project pitch60seconds?

Public Treasury provenance se curves/pricing/risk build kiya; stochastic rate/options models with numerical references add kiye; chronological ML baselines and synthetic credit honest limitations ke saath evaluated; API/dashboard reproducible evidence expose karta hai.

### 2. Independent validation claim defend?

Specific distinct numerical routes and shared-dependency limits name karunga; external organizational approval claim nahi.

### 3. 841 tests means bug-free?

No. Executed cases pass. Product coverage, data validity, extreme inputs and production operational conditions still bounded.

### 4. What did you personally build?

Accurately state AI-assisted implementation and own study/reproduction contributions; code ko independently derive/explain karne ki ability demonstrate karo, unperformed authorship claim nahi.

### 5. Weakest findings?

Synthetic credit underestimation, complex ML nonpromotion, inspected holdout, finite-grid surface diagnostics and production limitations clearly retain hain.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: OU bond expectation without closed form derive karo.

Pehle khud solve karo. Checkpoint: Gaussian integral mean/variance compute; normal MGF at-1 gives exp(-m+v/2).

### Exercise 2: Claim->source->test->receipt one example trace karo.

Pehle khud solve karo. Checkpoint: A1.1 Vasicek -> short_rates/vasicek.py -> named short-rate test -> Phase 1 receipt; current release CI separately check.

### Exercise 3: 10minute demo plan?

Pehle khud solve karo. Checkpoint: 1min data/provenance,2min curves/pricing,2min stochastic/options,2min risk/validation,2min ML/credit negative findings,1min limits/reproduction.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 15_Phase6_Interview_and_Evidence.ipynb --minimum-plots 4 --output-dir .tmp/learning-rerun-p6
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/upgrade_phase6_report.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_phase6_report.md)

[docs/upgrade_interview_walkthrough.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_interview_walkthrough.md)

[docs/upgrade_capability_matrix.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_capability_matrix.md)

[docs/upgrade_limitations.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
