# P2 | Options, numerical pricing aur volatility surfaces

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [11_Phase2_Derivatives.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/11_Phase2_Derivatives.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

Phase 2 spot/forward option formulas, trees, Monte Carlo, supported interest-rate options and volatility interpolation add karta hai. Har engine ke conventions matter karte hain: spot versus forward, discount factor, expiry, exercise style, units and payoff.

Notebook small Black-Scholes examples fresh compute karta hai; larger tree/MC/PDE/calibration studies saved evidence se read hote hain. A deliberately invalid volatility surface ka failed diagnostic successful negative control hai, hidden project failure nahi.

## 2. Input se output tak flow

Payoff/conventions -> analytical BS/Black76 or CRR/MC -> Greeks/IV -> dated caplet/swaption -> surface construction -> independent formula/quadrature/PDE checks.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### Black-Scholes

Call=S e^-qT N(d1)-K e^-rT N(d2), d1=[log(S/K)+(r-q+sigma^2/2)T]/(sigma sqrtT), d2=d1-sigma sqrtT. Boundary limits separately handled.

### Black76

Use discounted forward payoff, not spot carry formula blindly. Unshifted lognormal domain requires compatible positive forward/strike.

### Implied vol

Price bounds validate before bracketed inversion. Zero vega/expiry boundaries can make volatility unidentifiable; returned boundary metadata important.

### CRR

u=exp(sigma sqrt(dt)),d=1/u,risk-neutral p=(exp((r-q)dt)-d)/(u-d). Backward American step compares continuation with exercise.

### MC uncertainty

SE uses effective independent samples; antithetic pair average is one unit. Control-variate pilot cost extra. Nominal 95% interval and 5SE regression tolerance are different.

### Surface

Total variance sigma^2*T interpolated over strike/expiry. Sampled monotonicity/convexity/calendar checks finite-grid diagnostics, not global arbitrage proof.

## 4. Actual recorded results: kya conclude kar sakte hain

Canonical BS call S=K100,T1,r5%,vol 20% is about 10.450584; inverse solver recovers 20%. Separate notebook spot plots use r3%,q1%, so prices intentionally differ.

Saved Phase 2 has 135 numerical checks. MC nominal95% coverage 63/72 retained; not all intervals must cover analytic value, and observed count should not be rewritten as 100%.

Deliberately declining total-variance surface reports failed calendar checks. Valid sample grids have no detected listed violations, which still does not certify all strikes/expiries.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: Phase 2 — Derivatives pricing laboratory

Cell ka kaam / result ka meaning: Saved 135 checks supplemented by fresh canonical BS price and implied vol inversion. Canonical r5% differs from next chart r3%,q1%; prices not comparable without inputs.

# Phase 2 — Derivatives pricing laboratory

Black-Scholes/Black-76, Greeks, implied volatility, exercise trees, Monte Carlo,
dated rate options and a research volatility surface.

**Yahan kya seekhenge:** price ke saath sensitivity aur numerical uncertainty kaise
read karni hai, aur model assumptions badalne se comparison kyun badal sakta hai.
All inputs/quotes are synthetic. This notebook is not a live-market trading screen.

```python
001 | from pathlib import Path
002 | import sys, json
003 | import numpy as np
004 | import pandas as pd
005 | import matplotlib.pyplot as plt
006 | from IPython.display import display
007 | ROOT=Path.cwd()
008 | if not (ROOT/'src/fi_platform').exists(): ROOT=ROOT.parent
009 | sys.path.insert(0,str(ROOT/'src'))
010 | from fi_platform.pricing.options import black_scholes_price as bs, black_scholes_greeks as bg, implied_volatility_bs
011 | from fi_platform.pricing.volatility_surface import VolatilitySurface
012 | EVIDENCE=ROOT/'artifacts/upgrade_phase2_2026-11-16'
013 | report=json.loads((EVIDENCE/'study/report.json').read_text())
014 | verification=json.loads((EVIDENCE/'verification.json').read_text())
015 | assert verification['status']=='passed'
016 | plt.rcParams.update({'figure.figsize':(10,4),'axes.grid':True,'grid.alpha':.2})
017 | display(pd.DataFrame(report['analytical']))
018 | print('Stored independent numerical comparisons:',len(verification['checks']))
019 | print('Fresh canonical call:',bs(100,100,1,.05,.2))
020 | print('Recovered implied volatility:',implied_volatility_bs(bs(100,100,1,.05,.2),100,100,1,.05)['volatility'])
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** sys, json import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L004:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L005:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L006:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L007:** ROOT mein result store karta hai: Path.cwd: current notebook/process directory leta hai

**L008:** Condition not (ROOT / 'src/fi_platform').exists() true ho toh indented branch execute; otherwise else/next statement; ROOT mein result store karta hai: ROOT ka attribute parent read karta hai

**L009:** sys.path.insert: specified index par item insert karta hai

**L010:** fi_platform.pricing.options se black_scholes_price as bs, black_scholes_greeks as bg, implied_volatility_bs import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L011:** fi_platform.pricing.volatility_surface se VolatilitySurface import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L012:** EVIDENCE mein result store karta hai: ROOT aur 'artifacts/upgrade_phase2_2026-11-16' par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L013:** report mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L014:** verification mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L015:** Condition verification['status'] == 'passed' true hona required hai; false par AssertionError se cell/check stop hota hai

**L016:** plt.rcParams.update: named entries supplied values se update karta hai

**L017:** display: already computed object ko notebook output mein render karta hai

**L018:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L019:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L020:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
   kind     price     delta     gamma       vega     theta        rho  \
0  call  8.827321  0.573496  0.019358  38.715175 -4.753690  48.522277
1   put  6.866891 -0.416554  0.019358  38.715175 -2.832403 -48.522277

   dividend_rho
0    -57.349598
1     41.655385
```

```text
Stored independent numerical comparisons: 135
Fresh canonical call: 10.450583572185575
Recovered implied volatility: 0.20000000000002327
```

> Interpretation / interview mein bolne layak: Saved 135 checks supplemented by fresh canonical BS price and implied vol inversion. Canonical r5% differs from next chart r3%,q1%; prices not comparable without inputs.

### Cell 4: 1. Payoff aur price alag cheezein hain

Cell ka kaam / result ka meaning: Call/put value versus spot includes time value. Immediate call intrinsic not same discounted forward lower bound; graph comparison is illustrative.

## 1. Payoff aur price alag cheezein hain
The option price includes time value. Calls/puts below use the same contract,
continuous carry and volatility. Curves are calculated afresh in this kernel.

```python
001 | spots=np.linspace(50,150,151)
002 | fig,ax=plt.subplots()
003 | for kind in ['call','put']:
004 |     ax.plot(spots,[bs(s,100,1,.03,.2,.01,kind) for s in spots],label=kind+' price')
005 | ax.plot(spots,np.maximum(spots-100,0),'--',label='Call immediate intrinsic')
006 | ax.set(title='European price vs spot: K=100, T=1, r=3%, q=1%, vol=20%',xlabel='Spot',ylabel='Price')
007 | ax.legend();plt.show()
```

#### Line-by-line explanation

**L001:** spots mein result store karta hai: np.linspace: start se end tak evenly spaced experiment grid banata hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har ['call', 'put'] item ko kind assign karke indented body repeat karta hai

**L004:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L005:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** ax.legend: series labels show karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P2 / cell4 / original saved PNG](assets/11_Phase2_Derivatives_cell04_output00.png)

> Interpretation / interview mein bolne layak: Call/put value versus spot includes time value. Immediate call intrinsic not same discounted forward lower bound; graph comparison is illustrative.

### Cell 6: 2. Greeks: kis input ko bump kiya?

Cell ka kaam / result ka meaning: Delta/gamma/vega/theta use different derivative units. Vega scaled.01 to one vol point; theta per year, not per day.

## 2. Greeks: kis input ko bump kiya?
Delta/gamma here are spot Greeks. Vega is shown per one volatility percentage point;
theta is annual calendar decay. These are not the same held-fixed conventions as forward Black Greeks.

```python
001 | values=[bg(s,100,1,.03,.2,.01) for s in spots]
002 | fig,axes=plt.subplots(2,2,figsize=(11,7))
003 | for ax,key,scale,label in zip(axes.flat,['delta','gamma','vega','theta'],[1,1,.01,1],['Spot delta','Spot gamma','Vega per vol point','Theta per year']):
004 |     ax.plot(spots,[r[key]*scale for r in values]);ax.set(title=label,xlabel='Spot')
005 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** values mein result store karta hai: Comprehension: s ko spots se iterate; har retained item se bg(s, 100, 1, 0.03, 0.2, 0.01) banata hai

**L002:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har zip(axes.flat, ['delta', 'gamma', 'vega', 'theta'], [1, 1, 0.01, 1], ['Spot delta', 'Spot gamma', 'Vega per vol point', 'Theta per year']) item ko (ax, key, scale, label) assign karke indented body repeat karta hai

**L004:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain; ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P2 / cell6 / original saved PNG](assets/11_Phase2_Derivatives_cell06_output00.png)

> Interpretation / interview mein bolne layak: Delta/gamma/vega/theta use different derivative units. Vega scaled.01 to one vol point; theta per year, not per day.

### Cell 8: 3. CRR convergence aur American exercise

Cell ka kaam / result ka meaning: European tree tends toward analytic benchmark with oscillatory finite-step error. American value includes optional early exercise; compare same kind/conventions.

## 3. CRR convergence aur American exercise
Odd/even grids can oscillate; do not demand monotone convergence. American put value
includes its early-exercise opportunity. The reference line is the European analytic price.

```python
001 | tree=pd.read_csv(EVIDENCE/'study/tree_convergence.csv')
002 | fig,axes=plt.subplots(1,2,figsize=(12,4))
003 | for ax,kind in zip(axes,['call','put']):
004 |     for style,rows in tree[tree.kind==kind].groupby('exercise'):
005 |         ax.plot(rows.steps,rows.price,marker='.',label=style)
006 |     reference=tree[tree.kind==kind].european_analytic.iloc[0]
007 |     ax.axhline(reference,color='black',linestyle='--',label='European analytic')
008 |     ax.set(title=kind,xlabel='Steps',ylabel='Price');ax.legend()
009 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** tree mein result store karta hai: pd.read_csv: saved CSV ko read karta hai; is call se model fit ya live download nahi hota

**L002:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har zip(axes, ['call', 'put']) item ko (ax, kind) assign karke indented body repeat karta hai

**L004:** Har tree[tree.kind == kind].groupby('exercise') item ko (style, rows) assign karke indented body repeat karta hai

**L005:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L006:** reference mein result store karta hai: tree[tree.kind == kind].european_analytic.iloc se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**L007:** ax.axhline: horizontal benchmark/threshold line draw karta hai

**L008:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; ax.legend: series labels show karta hai

**L009:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P2 / cell8 / original saved PNG](assets/11_Phase2_Derivatives_cell08_output00.png)

> Interpretation / interview mein bolne layak: European tree tends toward analytic benchmark with oscillatory finite-step error. American value includes optional early exercise; compare same kind/conventions.

### Cell 10: 4. Monte Carlo cost aur sampling uncertainty

Cell ka kaam / result ka meaning: SE depends on effective independent units. Antithetic pairs count jointly; control variate pilot overhead explicitly reported.

## 4. Monte Carlo cost aur sampling uncertainty
The plot fixes seed 17 and varies main path count. Control methods also use a separate
4,000-path pilot; antithetic confidence intervals use pair means as independent units.

```python
001 | mc=pd.DataFrame(report['monte_carlo'])
002 | fig,ax=plt.subplots()
003 | subset=mc[(mc.kind=='call')&(mc.seed==17)]
004 | for method,rows in subset.groupby('method'):
005 |     ax.loglog(rows.paths,rows.standard_error,marker='o',label=method)
006 | ax.set(title='European call: SE vs main path budget',xlabel='Main paths (pilot cost additional)',ylabel='Sampling SE')
007 | ax.legend();plt.show()
008 | display(subset[['method','paths','effective_independent_units','pilot_paths','control_variance_ratio']])
```

#### Line-by-line explanation

**L001:** mc mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** subset mein result store karta hai: mc se index/key/mask [(mc.kind == 'call') & (mc.seed == 17)] select karta hai; parent object ko yahan change nahi karta

**L004:** Har subset.groupby('method') item ko (method, rows) assign karke indented body repeat karta hai

**L005:** ax.loglog: both axes log-scale par values plot karta hai

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** ax.legend: series labels show karta hai; plt.show: prepared figure notebook output mein display karta hai

**L008:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P2 / cell10 / original saved PNG](assets/11_Phase2_Derivatives_cell10_output00.png)

```text
                method  paths  effective_independent_units  pilot_paths  \
0                plain   4000                         4000            0
1           antithetic   4000                         2000            0
2              control   4000                         4000         4000
3   antithetic_control   4000                         2000         4000
4                plain  16000                        16000            0
5           antithetic  16000                         8000            0
6              control  16000                        16000         4000
7   antithetic_control  16000                         8000         4000
8                plain  64000                        64000            0
9           antithetic  64000                        32000            0
10             control  64000                        64000         4000
11  antithetic_control  64000                        32000         4000

    control_variance_ratio
0                 1.000000
1                 1.000000
2                 5.401464
3                12.742860
4                 1.000000
5                 1.000000
6                 5.574297
7                13.001882
8                 1.000000
9                 1.000000
10                5.607487
11               12.894975
```

> Interpretation / interview mein bolne layak: SE depends on effective independent units. Antithetic pairs count jointly; control variate pilot overhead explicitly reported.

### Cell 12: 5. Confidence interval misses ko hide nahi karna

Cell ka kaam / result ka meaning: Actual 95% coverage 63/72 is retained. Sampling miss is possible; declared wider test tolerance not re-labelled 95% confidence.

## 5. Confidence interval misses ko hide nahi karna
All fixed-seed experiments remain in the report. The study observed 63/72 displayed
95% intervals covering the analytical value. These are correlated experiments across
nested sample sizes/methods/call-put payoffs, not 72 independent coverage trials.
The separate regression gate uses 5 SE and does not certify nominal 95% coverage.

```python
001 | sample=mc[(mc.kind=='call')&(mc.paths==64000)].reset_index(drop=True)
002 | fig,ax=plt.subplots(figsize=(12,5))
003 | ax.errorbar(np.arange(len(sample)),sample.price-sample.analytic,yerr=1.959964*sample.standard_error,fmt='o',capsize=4)
004 | ax.axhline(0,color='black');ax.set_xticks(np.arange(len(sample)),[r.method+' / '+str(r.seed) for r in sample.itertuples()],rotation=40,ha='right',fontsize=8)
005 | ax.set(title='Call MC minus analytical price: 64,000 paths, 95% sampling intervals',ylabel='Price error')
006 | plt.tight_layout();plt.show()
007 | coverage=pd.DataFrame(verification['monte_carlo_coverage'])
008 | print('Actual coverage count:',int(coverage.covered_95.sum()),'/',len(coverage))
```

#### Line-by-line explanation

**L001:** sample mein result store karta hai: mc[(mc.kind == 'call') & (mc.paths == 64000)].reset_index: index ko reset/column banata hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** ax.errorbar: point estimate ke around supplied error widths plot karta hai; interval definition guide mein dekho

**L004:** ax.axhline: horizontal benchmark/threshold line draw karta hai; ax.set_xticks: x tick locations and optional labels set karta hai

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L006:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L007:** coverage mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L008:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

![P2 / cell12 / original saved PNG](assets/11_Phase2_Derivatives_cell12_output00.png)

```text
Actual coverage count: 63 / 72
```

> Interpretation / interview mein bolne layak: Actual 95% coverage 63/72 is retained. Sampling miss is possible; declared wider test tolerance not re-labelled 95% confidence.

### Cell 14: 6. Dated rate options

Cell ka kaam / result ka meaning: Rate-option MC uses model discounting and supported payoffs. CIR analytic column missing means no closed-form baseline used there, not zero price.

## 6. Dated rate options
The Gaussian analytic/MC comparisons use identical fixing, accrual and payment dates.
CIR has a separate PDE reference below. Rates/parameters differ by model, so this is
not a ranking of model quality. All prices here are per unit notional.

```python
001 | rates=pd.DataFrame(report['rate_options'])
002 | fig,ax=plt.subplots()
003 | positions=np.arange(len(rates))
004 | ax.errorbar(positions,rates.price,yerr=1.96*rates.standard_error,fmt='o',capsize=4,label='Conditional MC')
005 | valid=rates.analytic.notna()
006 | ax.scatter(positions[valid],rates.loc[valid,'analytic'],marker='x',s=70,label='Gaussian analytic')
007 | ax.set_xticks(positions,[r.model+' / '+r.instrument for r in rates.itertuples()],rotation=25,ha='right',fontsize=8)
008 | ax.set(title='Rate-option pricing and sampling error',ylabel='Price per unit notional');ax.legend()
009 | plt.tight_layout();plt.show()
010 | display(rates[['model','instrument','analytic','price','standard_error','integration']])
```

#### Line-by-line explanation

**L001:** rates mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** positions mein result store karta hai: np.arange: specified numerical/index sequence banata hai

**L004:** ax.errorbar: point estimate ke around supplied error widths plot karta hai; interval definition guide mein dekho

**L005:** valid mein result store karta hai: rates.analytic.notna: nonmissing entries ka boolean mask banata hai

**L006:** ax.scatter: paired values ke points draw karta hai

**L007:** ax.set_xticks: x tick locations and optional labels set karta hai

**L008:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; ax.legend: series labels show karta hai

**L009:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L010:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P2 / cell14 / original saved PNG](assets/11_Phase2_Derivatives_cell14_output00.png)

```text
        model instrument  analytic     price  standard_error  \
0     vasicek     caplet  0.003694  0.003723        0.000050
1     vasicek   swaption  0.015929  0.016061        0.000159
2         cir     caplet       NaN  0.004889        0.000073
3         cir   swaption       NaN  0.017585        0.000181
4  hull_white     caplet  0.001909  0.001916        0.000036
5  hull_white   swaption  0.005178  0.005184        0.000106

            integration
0  exact_joint_gaussian
1  exact_joint_gaussian
2      trapezoid_biased
3      trapezoid_biased
4  exact_joint_gaussian
5  exact_joint_gaussian
```

> Interpretation / interview mein bolne layak: Rate-option MC uses model discounting and supported payoffs. CIR analytic column missing means no closed-form baseline used there, not zero price.

### Cell 16: 7. CIR numerical reference: resolution matters

Cell ka kaam / result ka meaning: PDE grid refinement is independent numerical comparison for CIR. Grid error and Monte Carlo SE separate uncertainty sources.

## 7. CIR numerical reference: resolution matters
The independent backward PDE grid uses upwind drift and a reflecting remote boundary.
Finer grids reduce spatial error; the finest reference is still approximate. The
MC interval excludes its own discount-integration bias.

```python
001 | fig,axes=plt.subplots(1,2,figsize=(12,4))
002 | for ax,(name,study) in zip(axes,verification['cir_pde_studies'].items()):
003 |     rows=pd.DataFrame(study['refinement']);ax.plot(rows.grid_points,rows.price,marker='o',label='PDE refinement')
004 |     ref=study['monte_carlo'];ax.axhline(ref['price'],color='tab:orange',label='MC mean')
005 |     ax.axhspan(*ref['ci95'],color='tab:orange',alpha=.15,label='MC 95% sampling interval')
006 |     ax.set(title=name+' (fixing/exercise at year 1)',xlabel='Rate grid points',ylabel='Price');ax.legend(fontsize=8)
007 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** Har zip(axes, verification['cir_pde_studies'].items()) item ko (ax, (name, study)) assign karke indented body repeat karta hai

**L003:** rows mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L004:** ref mein result store karta hai: study se index/key/mask ['monte_carlo'] select karta hai; parent object ko yahan change nahi karta; ax.axhline: horizontal benchmark/threshold line draw karta hai

**L005:** ax.axhspan: specified horizontal band shade karta hai

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai; ax.legend: series labels show karta hai

**L007:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P2 / cell16 / original saved PNG](assets/11_Phase2_Derivatives_cell16_output00.png)

> Interpretation / interview mein bolne layak: PDE grid refinement is independent numerical comparison for CIR. Grid error and Monte Carlo SE separate uncertainty sources.

### Cell 18: 8. Volatility surface aur interpolation sensitivity

Cell ka kaam / result ka meaning: Linear/PCHIP interpolation differences show model choice sensitivity between quotes. Zero sampled violations finite grid only, not global proof.

## 8. Volatility surface aur interpolation sensitivity
Quotes come from a synthetic two-lognormal mixture with a common flat forward 100.
Both interpolators use total variance; their differences remain visible. Finite-grid
diagnostics passed for this data, which is not a global arbitrage-free certificate.

```python
001 | surface=pd.read_csv(EVIDENCE/'study/surface_comparison.csv')
002 | base=surface.pivot(index='maturity',columns='strike',values='linear_vol')
003 | other=surface.pivot(index='maturity',columns='strike',values='pchip_vol')
004 | fig,axes=plt.subplots(1,2,figsize=(12,4))
005 | for ax,values,title in [(axes[0],100*base.values,'Linear total-variance implied vol (%)'),(axes[1],100*(other-base).values,'PCHIP minus linear (vol percentage points)')]:
006 |     mesh=ax.pcolormesh(base.columns,base.index,values,shading='auto',cmap='viridis');fig.colorbar(mesh,ax=ax)
007 |     ax.set(title=title,xlabel='Strike',ylabel='Expiry (years)')
008 | plt.tight_layout();plt.show()
009 | display(pd.DataFrame({k:v['interpolation_grid'] for k,v in report['surface_diagnostics'].items()}))
```

#### Line-by-line explanation

**L001:** surface mein result store karta hai: pd.read_csv: saved CSV ko read karta hai; is call se model fit ya live download nahi hota

**L002:** base mein result store karta hai: surface.pivot: unique index/column pairs ko wide table banata hai; duplicates par error possible

**L003:** other mein result store karta hai: surface.pivot: unique index/column pairs ko wide table banata hai; duplicates par error possible

**L004:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L005:** Har [(axes[0], 100 * base.values, 'Linear total-variance implied vol (%)'), (axes[1], 100 * (other - base).values, 'PCHIP minus linear (vol percentage points)')] item ko (ax, values, title) assign karke indented body repeat karta hai

**L006:** mesh mein result store karta hai: ax.pcolormesh: strike/expiry grid values ka coloured mesh banata hai; fig.colorbar: colour scale ki value legend add karta hai

**L007:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L008:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L009:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P2 / cell18 / original saved PNG](assets/11_Phase2_Derivatives_cell18_output00.png)

```text
                                  linear  pchip
lower_bound_violations                 0      0
upper_bound_violations                 0      0
strike_monotonicity_violations         0      0
vertical_spread_bound_violations       0      0
strike_convexity_violations            0      0
calendar_violations                    0      0
```

> Interpretation / interview mein bolne layak: Linear/PCHIP interpolation differences show model choice sensitivity between quotes. Zero sampled violations finite grid only, not global proof.

### Cell 20: 9. Bad quotes must stay visibly bad

Cell ka kaam / result ka meaning: Deliberately bad surface fails calendar consistency. assert failed verifies negative control; fixing it to pass would defeat the test.

## 9. Bad quotes must stay visibly bad
Positive volatilities alone are insufficient. The intentionally inconsistent grid
below has falling undiscounted calls across maturity at the same strike.

```python
001 | bad=VolatilitySurface([.5,1,2],[80,100,120],[[.4,.4,.4],[.2,.2,.2],[.1,.1,.1]],100,label='synthetic://negative-calendar-control')
002 | diagnostic=bad.diagnostics()
003 | assert diagnostic['status']=='failed'
004 | fig,ax=plt.subplots()
005 | for t in bad.maturities:ax.plot(bad.strikes,[bad.price(t,k) for k in bad.strikes],marker='o',label=str(t)+' years')
006 | ax.set(title='Deliberately failing calendar-consistency example',xlabel='Strike',ylabel='Undiscounted call price')
007 | ax.legend();plt.show();display(diagnostic)
```

#### Line-by-line explanation

**L001:** bad mein result store karta hai: VolatilitySurface: declared expiry/strike quotes par research total-variance interpolator banata hai

**L002:** diagnostic mein result store karta hai: bad.diagnostics: surface inequalities/shape checks ka report banata hai

**L003:** Condition diagnostic['status'] == 'failed' true hona required hai; false par AssertionError se cell/check stop hota hai

**L004:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L005:** Har bad.maturities item ko t assign karke indented body repeat karta hai; ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** ax.legend: series labels show karta hai; plt.show: prepared figure notebook output mein display karta hai; display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P2 / cell20 / original saved PNG](assets/11_Phase2_Derivatives_cell20_output00.png)

```text
{'status': 'failed',
 'quotes': {'lower_bound_violations': 0,
  'upper_bound_violations': 0,
  'strike_monotonicity_violations': 0,
  'vertical_spread_bound_violations': 0,
  'strike_convexity_violations': 0,
  'calendar_violations': 6},
 'interpolation_grid': {'lower_bound_violations': 0,
  'upper_bound_violations': 0,
  'strike_monotonicity_violations': 0,
  'vertical_spread_bound_violations': 0,
  'strike_convexity_violations': 0,
  'calendar_violations': 1640},
 'method': 'linear',
 'grid_size': 41,
 'tolerance': 1e-08,
 'convention': 'Common flat-forward underlying; total variance interpolation; undiscounted calendar comparison',
 'limitations': ['Finite-grid sanity checks, not global no-arbitrage proof.',
  'No unrelated-futures calendar inference or swaption cube.',
  'Explicit flat-vol extrapolation is a scenario assumption, not observed quotes.']}
```

> Interpretation / interview mein bolne layak: Deliberately bad surface fails calendar consistency. assert failed verifies negative control; fixing it to pass would defeat the test.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### price

> Algorithm ko samjho: Spot/dividend/rate inputs se forward F=S*exp((r-q)T) aur discount D=exp(-rT); common Black76 price helper use hota hai. Wrapper is not separate independent validator; underlying Black76 body below covered hai.

Source: [src/fi_platform/pricing/options/black_scholes.py#L16](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/options/black_scholes.py#L16). Exact source lines 16-18.

```python
0016 | def price(spot,strike,expiry,rate,volatility,dividend=0.,kind='call'):
0017 |     forward,df,_=forward_inputs(spot,strike,expiry,rate,dividend,volatility,kind)
0018 |     return forward_price(forward,strike,expiry,volatility,df,kind)
```

**Source L16:** Function price(spot, strike, expiry, rate, volatility, dividend=0.0, kind='call') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L17:** (forward, df, _) mein result store karta hai: forward_inputs ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L18:** Caller ko return deta hai: forward_price ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

### crr

> Algorithm ko samjho: Terminal lattice payoff rolls backward risk-neutral expectation discounted each dt. American branch max(continuation,intrinsic); first layer difference estimates delta. Invalid p outside [0,1] rejected instead of clipped.

Source: [src/fi_platform/pricing/options/binomial.py#L6](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/options/binomial.py#L6). Exact source lines 6-30.

```python
0006 | def crr(spot,strike,expiry,rate,volatility,dividend=0.,kind='call',steps=400,exercise='european'):
0007 |     sign=option_inputs(spot,strike,expiry,volatility,kind);finite(rate,dividend)
0008 |     if type(steps) is not int or not 2<=steps<=4000 or exercise not in ('european','american'):raise ValueError('CRR needs 2..4000 integer steps and european/american exercise')
0009 |     if expiry==0:return {'price':float(max(sign*(spot-strike),0.)),'delta':None,'early_exercise_nodes':0,'steps':steps,'status':'expired'}
0010 |     if volatility==0 or spot==0:
0011 |         grid=np.linspace(0,expiry,steps+1) if exercise=='american' else np.array([expiry])
0012 |         pv=np.exp(-rate*grid)*np.maximum(sign*(spot*np.exp((rate-dividend)*grid)-strike),0.)
0013 |         idx=int(np.argmax(pv));time=grid[idx];terminal=spot*np.exp((rate-dividend)*time)
0014 |         delta=None if terminal==strike else (sign*np.exp(-dividend*time) if sign*(terminal-strike)>0 else 0.)
0015 |         return {'price':valid_price(pv[idx]),'delta':delta,'early_exercise_nodes':int(time<expiry and pv[idx]>0),'steps':steps,'status':'deterministic_grid_exercise'}
0016 |     dt=expiry/steps;v=volatility*np.sqrt(dt);u=np.exp(v);d=np.exp(-v)
0017 |     probability=(np.exp((rate-dividend)*dt)-d)/(u-d)
0018 |     if not np.isfinite(probability) or not 0<=probability<=1:raise ValueError('Invalid CRR probability; refine grid or change parameter domain')
0019 |     df=discount(rate,dt);stocks=spot*np.exp((2*np.arange(steps+1)-steps)*v)
0020 |     if not np.all(np.isfinite(stocks)):raise ValueError('CRR terminal grid overflow')
0021 |     values=np.maximum(sign*(stocks-strike),0.);early=0;delta=None
0022 |     for level in range(steps-1,-1,-1):
0023 |         continuation=df*((1-probability)*values[:-1]+probability*values[1:])
0024 |         if exercise=='american':
0025 |             state=spot*np.exp((2*np.arange(level+1)-level)*v);intrinsic=np.maximum(sign*(state-strike),0.)
0026 |             early+=int(np.sum(intrinsic>continuation+1e-12));values=np.maximum(continuation,intrinsic)
0027 |         else:values=continuation
0028 |         if level==1:delta=float((values[1]-values[0])/(spot*(u-d)))
0029 |     return {'price':valid_price(values[0]),'delta':delta,'early_exercise_nodes':early,'steps':steps,'probability_up':float(probability),
0030 |             'exercise':exercise,'status':'completed','delta_convention':'first-layer continuation/exercise values across up/down spot nodes'}
```

**Source L6:** Function crr(spot, strike, expiry, rate, volatility, dividend=0.0, kind='call', steps=400, exercise='european') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L7:** sign mein result store karta hai: option_inputs ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L8:** Condition type(steps) is not int or not 2 <= steps <= 4000 or exercise not in ('european', 'american') true ho toh indented branch execute; otherwise else/next statement; ValueError('CRR needs 2..4000 integer steps and european/american exercise') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L9:** Condition expiry == 0 true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: Named fields ka dictionary banata hai: 'price', 'delta', 'early_exercise_nodes', 'steps', 'status'

**Source L10:** Condition volatility == 0 or spot == 0 true ho toh indented branch execute; otherwise else/next statement

**Source L11:** grid mein result store karta hai: exercise == 'american' true ho toh np.linspace(0, expiry, steps + 1), otherwise np.array([expiry]) choose karta hai

**Source L12:** pv mein result store karta hai: np.exp(-rate * grid) aur np.maximum(sign * (spot * np.exp((rate - dividend) * grid) - strike), 0.0) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L13:** idx mein result store karta hai: int: integer conversion karta hai; time mein result store karta hai: grid se index/key/mask [idx] select karta hai; parent object ko yahan change nahi karta; terminal mein result store karta hai: spot aur np.exp((rate - dividend) * time) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L14:** delta mein result store karta hai: terminal == strike true ho toh None, otherwise sign * np.exp(-dividend * time) if sign * (terminal - strike) > 0 else 0.0 choose karta hai

**Source L15:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'price', 'delta', 'early_exercise_nodes', 'steps', 'status'

**Source L16:** dt mein result store karta hai: expiry aur steps par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; v mein result store karta hai: volatility aur np.sqrt(dt) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; u mein result store karta hai: np.exp: exponential calculate karta hai; d mein result store karta hai: np.exp: exponential calculate karta hai

**Source L17:** probability mein result store karta hai: np.exp((rate - dividend) * dt) - d aur u - d par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L18:** Condition not np.isfinite(probability) or not 0 <= probability <= 1 true ho toh indented branch execute; otherwise else/next statement; ValueError('Invalid CRR probability; refine grid or change parameter domain') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L19:** df mein result store karta hai: discount: maturity ka model/curve discount factor calculate karta hai; stocks mein result store karta hai: spot aur np.exp((2 * np.arange(steps + 1) - steps) * v) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L20:** Condition not np.all(np.isfinite(stocks)) true ho toh indented branch execute; otherwise else/next statement; ValueError('CRR terminal grid overflow') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L21:** values mein result store karta hai: np.maximum: element-wise larger value choose karta hai; payoff floor/display floor ka purpose context se dekho; early mein result store karta hai: literal value 0 set/use karta hai; iski units aur role controls/cell context mein defined hain; delta mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L22:** Har range(steps - 1, -1, -1) item ko level assign karke indented body repeat karta hai

**Source L23:** continuation mein result store karta hai: df aur (1 - probability) * values[:-1] + probability * values[1:] par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L24:** Condition exercise == 'american' true ho toh indented branch execute; otherwise else/next statement

**Source L25:** state mein result store karta hai: spot aur np.exp((2 * np.arange(level + 1) - level) * v) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; intrinsic mein result store karta hai: np.maximum: element-wise larger value choose karta hai; payoff floor/display floor ka purpose context se dekho

**Source L26:** early ko existing value aur int(np.sum(intrinsic > continuation + 1e-12)) ke add se update karta hai; values mein result store karta hai: np.maximum: element-wise larger value choose karta hai; payoff floor/display floor ka purpose context se dekho

**Source L27:** values mein result store karta hai: existing variable continuation ki value reuse karta hai; new model fitting imply nahi hoti

**Source L28:** Condition level == 1 true ho toh indented branch execute; otherwise else/next statement; delta mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L29:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'price', 'delta', 'early_exercise_nodes', 'steps', 'probability_up', 'exercise', 'status', 'delta_convention'

**Source L30:** literal value 'first-layer continuation/exercise values across up/down spot nodes' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

### lognormal_payoff_integral

> Algorithm ko samjho: Numerically integrate discounted option payoff against standard normal density after lognormal terminal mapping. Distinct integration route supplements parity/QuantLib, while conventions and normal law shared.

Source: [src/fi_platform/validation/options_reference.py#L7](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/validation/options_reference.py#L7). Exact source lines 7-15.

```python
0007 | def lognormal_payoff_integral(forward,strike,expiry,volatility,discount_factor=1.,kind='call'):
0008 |     sign=1 if kind=='call' else -1
0009 |     if expiry==0 or volatility==0:return float(discount_factor*max(sign*(forward-strike),0.))
0010 |     v=volatility*np.sqrt(expiry)
0011 |     threshold=(np.log(strike/forward)+.5*v*v)/v
0012 |     lower,upper=(max(-12.,threshold),12.) if sign==1 else (-12.,min(12.,threshold))
0013 |     if lower>=upper:return 0.
0014 |     integral=quad(lambda z:max(sign*(forward*np.exp(-.5*v*v+v*z)-strike),0.)*norm.pdf(z),lower,upper,epsabs=1e-10,epsrel=1e-10)[0]
0015 |     return float(discount_factor*integral)
```

**Source L7:** Function lognormal_payoff_integral(forward, strike, expiry, volatility, discount_factor=1.0, kind='call') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L8:** sign mein result store karta hai: kind == 'call' true ho toh 1, otherwise -1 choose karta hai

**Source L9:** Condition expiry == 0 or volatility == 0 true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: float: scalar ko floating-point number mein convert karta hai

**Source L10:** v mein result store karta hai: volatility aur np.sqrt(expiry) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L11:** threshold mein result store karta hai: np.log(strike / forward) + 0.5 * v * v aur v par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L12:** (lower, upper) mein result store karta hai: sign == 1 true ho toh (max(-12.0, threshold), 12.0), otherwise (-12.0, min(12.0, threshold)) choose karta hai

**Source L13:** Condition lower >= upper true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: literal value 0.0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L14:** integral mein result store karta hai: quad(lambda z: max(sign * (forward * np.exp(-0.5 * v * v + v * z) - strike), 0.0) * norm.pdf(z), lower, upper, epsabs=1e-10, epsrel=1e-10) se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**Source L15:** Caller ko return deta hai: float: scalar ko floating-point number mein convert karta hai

### greeks

> Algorithm ko samjho: Differentiate smooth Black formula with spot/rate/dividend/vol/expiry held fixed as named. At expiry/ATM zero-vol kink some derivatives undefined and returned unavailable. Vega per decimal vol, theta per year distinguish unit conversion.

Source: [src/fi_platform/pricing/options/black_scholes.py#L21](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/options/black_scholes.py#L21). Exact source lines 21-39.

```python
0021 | def greeks(spot,strike,expiry,rate,volatility,dividend=0.,kind='call'):
0022 |     forward,df,dq=forward_inputs(spot,strike,expiry,rate,dividend,volatility,kind)
0023 |     value=forward_price(forward,strike,expiry,volatility,df,kind);sign=1 if kind=='call' else -1
0024 |     active=sign*(forward-strike)>0;kink=forward==strike
0025 |     if min(spot,strike,expiry,volatility)==0:
0026 |         delta=None if kink else (sign*dq if active else 0.);gamma=None if kink else 0.
0027 |         vega=spot*dq*np.sqrt(expiry)/np.sqrt(2*np.pi) if kink else 0.
0028 |         rho=None if kink else (sign*expiry*strike*df if active else 0.)
0029 |         q_rho=None if kink else (-sign*expiry*spot*dq if active else 0.)
0030 |         theta=None if expiry==0 or kink else (sign*(dividend*spot*dq-rate*strike*df) if active else 0.)
0031 |         status='boundary; kink Greeks unavailable; ATM zero-vol vega is right-sided'
0032 |     else:
0033 |         root=np.sqrt(expiry);d1=(np.log(spot)-np.log(strike)+(rate-dividend+.5*volatility**2)*expiry)/(volatility*root);d2=d1-volatility*root
0034 |         phi=np.exp(-.5*d1*d1)/np.sqrt(2*np.pi)
0035 |         delta=sign*dq*ndtr(sign*d1);gamma=dq*phi/(spot*volatility*root);vega=spot*dq*phi*root
0036 |         theta=-spot*dq*phi*volatility/(2*root)+sign*(dividend*spot*dq*ndtr(sign*d1)-rate*strike*df*ndtr(sign*d2))
0037 |         rho=sign*strike*expiry*df*ndtr(sign*d2);q_rho=-sign*spot*expiry*dq*ndtr(sign*d1);status='smooth'
0038 |     return {'price':value,'delta':delta,'gamma':gamma,'vega':float(vega),'theta':theta,'rho':rho,'dividend_rho':q_rho,
0039 |             'status':status,'units':GREEK_UNITS,'held_fixed':'spot, strike, continuous rate, dividend yield and volatility; bump only the named input; theta=-dP/d remaining expiry'}
```

**Source L21:** Function greeks(spot, strike, expiry, rate, volatility, dividend=0.0, kind='call') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L22:** (forward, df, dq) mein result store karta hai: forward_inputs ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L23:** value mein result store karta hai: forward_price ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; sign mein result store karta hai: kind == 'call' true ho toh 1, otherwise -1 choose karta hai

**Source L24:** active mein result store karta hai: Comparison sign * (forward - strike) > 0 ka boolean/mask result calculate karta hai; kink mein result store karta hai: Comparison forward == strike ka boolean/mask result calculate karta hai

**Source L25:** Condition min(spot, strike, expiry, volatility) == 0 true ho toh indented branch execute; otherwise else/next statement

**Source L26:** delta mein result store karta hai: kink true ho toh None, otherwise sign * dq if active else 0.0 choose karta hai; gamma mein result store karta hai: kink true ho toh None, otherwise 0.0 choose karta hai

**Source L27:** vega mein result store karta hai: kink true ho toh spot * dq * np.sqrt(expiry) / np.sqrt(2 * np.pi), otherwise 0.0 choose karta hai

**Source L28:** rho mein result store karta hai: kink true ho toh None, otherwise sign * expiry * strike * df if active else 0.0 choose karta hai

**Source L29:** q_rho mein result store karta hai: kink true ho toh None, otherwise -sign * expiry * spot * dq if active else 0.0 choose karta hai

**Source L30:** theta mein result store karta hai: expiry == 0 or kink true ho toh None, otherwise sign * (dividend * spot * dq - rate * strike * df) if active else 0.0 choose karta hai

**Source L31:** status mein result store karta hai: literal value 'boundary; kink Greeks unavailable; ATM zero-vol vega is right-sided' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L32:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L33:** root mein result store karta hai: np.sqrt: square root leta hai; variance se standard-deviation units mein aane ke liye use hota hai; d1 mein result store karta hai: np.log(spot) - np.log(strike) + (rate - dividend + 0.5 * volatility ** 2) * expiry aur volatility * root par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; d2 mein result store karta hai: d1 aur volatility * root par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L34:** phi mein result store karta hai: np.exp(-0.5 * d1 * d1) aur np.sqrt(2 * np.pi) par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L35:** delta mein result store karta hai: sign * dq aur ndtr(sign * d1) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; gamma mein result store karta hai: dq * phi aur spot * volatility * root par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; vega mein result store karta hai: spot * dq * phi aur root par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L36:** theta mein result store karta hai: -spot * dq * phi * volatility / (2 * root) aur sign * (dividend * spot * dq * ndtr(sign * d1) - rate * strike * df * ndtr(sign * d2)) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L37:** rho mein result store karta hai: sign * strike * expiry * df aur ndtr(sign * d2) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; q_rho mein result store karta hai: -sign * spot * expiry * dq aur ndtr(sign * d1) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; status mein result store karta hai: literal value 'smooth' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L38:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'price', 'delta', 'gamma', 'vega', 'theta', 'rho', 'dividend_rho', 'status', 'units', 'held_fixed'

**Source L39:** literal value 'spot, strike, continuous rate, dividend yield and volatility; bump only the named input; theta=-dP/d remaining expiry' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

### price

> Algorithm ko samjho: Discounted payoff bounds and zero-vol/expiry limits handle first; logforward/logstrike and standardnormal tails se stable call/put calculate. Parity uses D*(F-K); extreme tails avoid subtracting near-equal large numbers where possible.

Source: [src/fi_platform/pricing/options/black76.py#L7](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/options/black76.py#L7). Exact source lines 7-31.

```python
0007 | def price(forward,strike,expiry,volatility,discount_factor=1.,kind='call'):
0008 |     sign=option_inputs(forward,strike,expiry,volatility,kind);finite(discount_factor)
0009 |     if discount_factor<=0:raise ValueError('Positive discount factor required')
0010 |     if expiry==0 or volatility==0 or forward==0 or strike==0:
0011 |         return valid_price(discount_factor*max(sign*(forward-strike),0.))
0012 |     v=volatility*np.sqrt(expiry);d1=(np.log(forward)-np.log(strike))/v+.5*v;d2=d1-v
0013 |     if forward==strike:
0014 |         factor=erf(v/(2*np.sqrt(2)))
0015 |         return valid_price(np.exp(np.log(discount_factor)+np.log(forward)+np.log(factor)) if factor>0 else 0.)
0016 |     # Calculate the out-of-money leg with a log difference, then recover the ITM leg.
0017 |     if forward<=strike:
0018 |         first=np.log(forward)+log_ndtr(d1);second=np.log(strike)+log_ndtr(d2)
0019 |         intrinsic=0. if sign==1 else strike-forward
0020 |     else:
0021 |         first=np.log(strike)+log_ndtr(-d2);second=np.log(forward)+log_ndtr(-d1)
0022 |         intrinsic=forward-strike if sign==1 else 0.
0023 |     # An underflowed OTM tail is zero at floating-point resolution; do not
0024 |     # subtract huge negative logs and misclassify cancellation as an invalid price.
0025 |     if np.log(discount_factor)+first < np.log(np.nextafter(0.,1.)):
0026 |         return valid_price(discount_factor*intrinsic)
0027 |     difference=second-first
0028 |     if difference>1e-10:raise ValueError('Unstable tail difference outside supported range')
0029 |     factor=-np.expm1(min(difference,0.))
0030 |     otm=np.exp(np.log(discount_factor)+first+np.log(factor)) if factor>0 else 0.
0031 |     return valid_price(otm+discount_factor*intrinsic)
```

**Source L7:** Function price(forward, strike, expiry, volatility, discount_factor=1.0, kind='call') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L8:** sign mein result store karta hai: option_inputs ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L9:** Condition discount_factor <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Positive discount factor required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L10:** Condition expiry == 0 or volatility == 0 or forward == 0 or (strike == 0) true ho toh indented branch execute; otherwise else/next statement

**Source L11:** Caller ko return deta hai: valid_price ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L12:** v mein result store karta hai: volatility aur np.sqrt(expiry) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; d1 mein result store karta hai: (np.log(forward) - np.log(strike)) / v aur 0.5 * v par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain; d2 mein result store karta hai: d1 aur v par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L13:** Condition forward == strike true ho toh indented branch execute; otherwise else/next statement

**Source L14:** factor mein result store karta hai: erf ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L15:** Caller ko return deta hai: valid_price ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L16:** Comment: Calculate the out-of-money leg with a log difference, then recover the ITM leg.. Yeh explanation hai, executable statement nahi

**Source L17:** Condition forward <= strike true ho toh indented branch execute; otherwise else/next statement

**Source L18:** first mein result store karta hai: np.log(forward) aur log_ndtr(d1) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain; second mein result store karta hai: np.log(strike) aur log_ndtr(d2) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L19:** intrinsic mein result store karta hai: sign == 1 true ho toh 0.0, otherwise strike - forward choose karta hai

**Source L20:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L21:** first mein result store karta hai: np.log(strike) aur log_ndtr(-d2) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain; second mein result store karta hai: np.log(forward) aur log_ndtr(-d1) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L22:** intrinsic mein result store karta hai: sign == 1 true ho toh forward - strike, otherwise 0.0 choose karta hai

**Source L23:** Comment: An underflowed OTM tail is zero at floating-point resolution; do not. Yeh explanation hai, executable statement nahi

**Source L24:** Comment: subtract huge negative logs and misclassify cancellation as an invalid price.. Yeh explanation hai, executable statement nahi

**Source L25:** Condition np.log(discount_factor) + first < np.log(np.nextafter(0.0, 1.0)) true ho toh indented branch execute; otherwise else/next statement

**Source L26:** Caller ko return deta hai: valid_price ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L27:** difference mein result store karta hai: second aur first par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L28:** Condition difference > 1e-10 true ho toh indented branch execute; otherwise else/next statement; ValueError('Unstable tail difference outside supported range') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L29:** factor mein result store karta hai: -np.expm1(min(difference, 0.0)) unary operation; ~ boolean mask invert, - sign reverse, not logical negation hota hai

**Source L30:** otm mein result store karta hai: factor > 0 true ho toh np.exp(np.log(discount_factor) + first + np.log(factor)), otherwise 0.0 choose karta hai

**Source L31:** Caller ko return deta hai: valid_price ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

### implied_volatility

> Algorithm ko samjho: Validate forward/strike/expiry/discount and no-arbitrage price bounds; intrinsic/expiry cases distinguish boundary/unidentifiable result; bracket volatility and solve monotonically, never fake convergence.

Source: [src/fi_platform/pricing/options/implied_vol.py#L9](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/options/implied_vol.py#L9). Exact source lines 9-25.

```python
0009 | def implied_volatility(target,forward,strike,expiry,discount_factor=1.,kind='call',max_vol=8.,price_tolerance=1e-10):
0010 |     lower=price(forward,strike,expiry,0.,discount_factor,kind);finite(target,max_vol,price_tolerance)
0011 |     if max_vol<=0 or price_tolerance<=0:raise ValueError('Positive solver bounds/tolerance required')
0012 |     upper=discount_factor*(forward if kind=='call' else strike)
0013 |     if target<lower or target>upper:raise ValueError('Option price outside no-arbitrage bounds')
0014 |     base={'bounds':[lower,upper],'price_tolerance':price_tolerance,'max_vol':max_vol,'volatility':None}
0015 |     if expiry==0 or forward==0 or strike==0:return {**base,'status':'not_identifiable','reason':'Price independent of volatility'}
0016 |     if target==upper:return {**base,'status':'no_finite_solution','reason':'Upper bound is infinite-volatility limit'}
0017 |     if target==lower:return {**base,'status':'zero_volatility_limit','volatility':0.,'residual':0.,'warning':'Finite price resolution can hide positive volatility in deep tails'}
0018 |     if min(target-lower,upper-target)<price_tolerance:return {**base,'status':'below_price_resolution','reason':'Quote too close to a bound for declared tolerance'}
0019 |     if price(forward,strike,expiry,max_vol,discount_factor,kind)<target:return {**base,'status':'unbracketed','reason':'No root within declared max_vol'}
0020 |     vol=brentq(lambda x:price(forward,strike,expiry,x,discount_factor,kind)-target,0.,max_vol,xtol=1e-12,rtol=1e-12)
0021 |     residual=price(forward,strike,expiry,vol,discount_factor,kind)-target
0022 |     vega=greeks(forward,strike,expiry,vol,discount_factor,kind)['vega']
0023 |     return {**base,'status':'completed' if abs(residual)<=price_tolerance else 'poor_fit','volatility':float(vol),
0024 |             'residual':float(residual),'vega':vega,'vol_uncertainty_per_price_tolerance':price_tolerance/vega if vega>0 else None,
0025 |             'weak_identification':bool(vega<=price_tolerance*1e4)}
```

**Source L9:** Function implied_volatility(target, forward, strike, expiry, discount_factor=1.0, kind='call', max_vol=8.0, price_tolerance=1e-10) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L10:** lower mein result store karta hai: price ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L11:** Condition max_vol <= 0 or price_tolerance <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Positive solver bounds/tolerance required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L12:** upper mein result store karta hai: discount_factor aur forward if kind == 'call' else strike par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L13:** Condition target < lower or target > upper true ho toh indented branch execute; otherwise else/next statement; ValueError('Option price outside no-arbitrage bounds') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L14:** base mein result store karta hai: Named fields ka dictionary banata hai: 'bounds', 'price_tolerance', 'max_vol', 'volatility'

**Source L15:** Condition expiry == 0 or forward == 0 or strike == 0 true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: Named fields ka dictionary banata hai: **expanded mapping, 'status', 'reason'

**Source L16:** Condition target == upper true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: Named fields ka dictionary banata hai: **expanded mapping, 'status', 'reason'

**Source L17:** Condition target == lower true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: Named fields ka dictionary banata hai: **expanded mapping, 'status', 'volatility', 'residual', 'warning'

**Source L18:** Condition min(target - lower, upper - target) < price_tolerance true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: Named fields ka dictionary banata hai: **expanded mapping, 'status', 'reason'

**Source L19:** Condition price(forward, strike, expiry, max_vol, discount_factor, kind) < target true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: Named fields ka dictionary banata hai: **expanded mapping, 'status', 'reason'

**Source L20:** vol mein result store karta hai: brentq ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L21:** residual mein result store karta hai: price(forward, strike, expiry, vol, discount_factor, kind) aur target par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L22:** vega mein result store karta hai: greeks(forward, strike, expiry, vol, discount_factor, kind) se index/key/mask ['vega'] select karta hai; parent object ko yahan change nahi karta

**Source L23:** Caller ko return deta hai: Named fields ka dictionary banata hai: **expanded mapping, 'status', 'volatility', 'residual', 'vega', 'vol_uncertainty_per_price_tolerance', 'weak_identification'

**Source L24:** vega > 0 true ho toh price_tolerance / vega, otherwise None choose karta hai; previous multiline statement ka continued part

**Source L25:** bool ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; previous multiline statement ka continued part

### european_mc

> Algorithm ko samjho: Terminal GBM sample generates lognormal payoff; discounted mean estimate. Antithetic pair average is independent unit; separate pilot estimates control variate coefficient. Main sample SE from actual independent units and confidence interval explicit.

Source: [src/fi_platform/pricing/options/monte_carlo.py#L6](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/options/monte_carlo.py#L6). Exact source lines 6-34.

```python
0006 | def european_mc(spot,strike,expiry,rate,volatility,dividend=0.,kind='call',paths=20000,seed=17,method='plain',pilot_paths=4000):
0007 |     _,df,dq=forward_inputs(spot,strike,expiry,rate,dividend,volatility,kind)
0008 |     if method not in ('plain','antithetic','control','antithetic_control'):raise ValueError('Unsupported Monte Carlo method')
0009 |     if type(paths) is not int or not 4<=paths<=2_000_000 or type(pilot_paths) is not int or not 100<=pilot_paths<=100000:raise ValueError('Bounded integer main/pilot sizes required')
0010 |     if type(seed) is not int or not 0<=seed<2**63:raise ValueError('Explicit nonnegative integer seed required')
0011 |     anti=method in ('antithetic','antithetic_control');control=method in ('control','antithetic_control')
0012 |     if anti and (paths%2 or pilot_paths%2):raise ValueError('Antithetic main/pilot sizes must be even')
0013 |     streams=np.random.SeedSequence(seed).spawn(2);main=np.random.Generator(np.random.PCG64(streams[0]));pilot=np.random.Generator(np.random.PCG64(streams[1]))
0014 |     sign=1 if kind=='call' else -1
0015 |     def draw(rng,n):
0016 |         z=rng.standard_normal(n//2 if anti else n)
0017 |         if anti:z=np.column_stack((z,-z))
0018 |         terminal=spot*np.exp((rate-dividend-.5*volatility**2)*expiry+volatility*np.sqrt(expiry)*z)
0019 |         y=df*np.maximum(sign*(terminal-strike),0.);x=df*terminal
0020 |         if not np.all(np.isfinite(y)) or not np.all(np.isfinite(x)):raise ValueError('Monte Carlo overflow')
0021 |         return (y.mean(axis=1),x.mean(axis=1)) if anti else (y,x)
0022 |     beta=0.
0023 |     if control:
0024 |         py,px=draw(pilot,pilot_paths);variance=np.var(px,ddof=1)
0025 |         if variance>1e-25:beta=float(np.cov(py,px,ddof=1)[0,1]/variance)
0026 |     raw,x=draw(main,paths);adjusted=raw-beta*(x-spot*dq);n=len(adjusted)
0027 |     mean=float(np.mean(adjusted));variance=float(np.var(adjusted,ddof=1));raw_variance=float(np.var(raw,ddof=1));se=float(np.sqrt(variance/n))
0028 |     return {'price':mean,'standard_error':se,'ci95':[mean-1.959963984540054*se,mean+1.959963984540054*se],
0029 |             'paths':paths,'effective_independent_units':n,'sampling_unit':'antithetic_pair_average' if anti else 'path',
0030 |             'method':method,'seed':seed,'rng':'PCG64; independent SeedSequence child streams for main and pilot',
0031 |             'pilot_paths':pilot_paths if control else 0,'control_beta':beta,'control_expected_value':spot*dq,
0032 |             'raw_estimator_variance':raw_variance/n,'adjusted_estimator_variance':variance/n,
0033 |             'control_variance_ratio':raw_variance/variance if variance>0 else None,
0034 |             'warnings':['Normal-approximation sampling CI; extreme rare payoffs can be poorly sampled.','A control-variate estimate may be negative within sampling noise; no clipping is applied.']}
```

**Source L6:** Function european_mc(spot, strike, expiry, rate, volatility, dividend=0.0, kind='call', paths=20000, seed=17, method='plain', pilot_paths=4000) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L7:** (_, df, dq) mein result store karta hai: forward_inputs ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L8:** Condition method not in ('plain', 'antithetic', 'control', 'antithetic_control') true ho toh indented branch execute; otherwise else/next statement; ValueError('Unsupported Monte Carlo method') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L9:** Condition type(paths) is not int or not 4 <= paths <= 2000000 or type(pilot_paths) is not int or (not 100 <= pilot_paths <= 100000) true ho toh indented branch execute; otherwise else/next statement; ValueError('Bounded integer main/pilot sizes required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L10:** Condition type(seed) is not int or not 0 <= seed < 2 ** 63 true ho toh indented branch execute; otherwise else/next statement; ValueError('Explicit nonnegative integer seed required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L11:** anti mein result store karta hai: Comparison method in ('antithetic', 'antithetic_control') ka boolean/mask result calculate karta hai; control mein result store karta hai: Comparison method in ('control', 'antithetic_control') ka boolean/mask result calculate karta hai

**Source L12:** Condition anti and (paths % 2 or pilot_paths % 2) true ho toh indented branch execute; otherwise else/next statement; ValueError('Antithetic main/pilot sizes must be even') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L13:** streams mein result store karta hai: np.random.SeedSequence(seed).spawn numerical operation evaluate karta hai; inputs 2 hain; main mein result store karta hai: np.random.Generator numerical operation evaluate karta hai; inputs np.random.PCG64(streams[0]) hain; pilot mein result store karta hai: np.random.Generator numerical operation evaluate karta hai; inputs np.random.PCG64(streams[1]) hain

**Source L14:** sign mein result store karta hai: kind == 'call' true ho toh 1, otherwise -1 choose karta hai

**Source L15:** Function draw(rng, n) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L16:** z mein result store karta hai: rng.standard_normal ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L17:** Condition anti true ho toh indented branch execute; otherwise else/next statement; z mein result store karta hai: np.column_stack numerical operation evaluate karta hai; inputs (z, -z) hain

**Source L18:** terminal mein result store karta hai: spot aur np.exp((rate - dividend - 0.5 * volatility ** 2) * expiry + volatility * np.sqrt(expiry) * z) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L19:** y mein result store karta hai: df aur np.maximum(sign * (terminal - strike), 0.0) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; x mein result store karta hai: df aur terminal par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L20:** Condition not np.all(np.isfinite(y)) or not np.all(np.isfinite(x)) true ho toh indented branch execute; otherwise else/next statement; ValueError('Monte Carlo overflow') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L21:** Caller ko return deta hai: anti true ho toh (y.mean(axis=1), x.mean(axis=1)), otherwise (y, x) choose karta hai

**Source L22:** beta mein result store karta hai: literal value 0.0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L23:** Condition control true ho toh indented branch execute; otherwise else/next statement

**Source L24:** (py, px) mein result store karta hai: draw ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; variance mein result store karta hai: np.var numerical operation evaluate karta hai; inputs px hain

**Source L25:** Condition variance > 1e-25 true ho toh indented branch execute; otherwise else/next statement; beta mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L26:** (raw, x) mein result store karta hai: draw ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; adjusted mein result store karta hai: raw aur beta * (x - spot * dq) par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain; n mein result store karta hai: len: items/rows ki count leta hai

**Source L27:** mean mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; variance mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; raw_variance mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; se mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L28:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'price', 'standard_error', 'ci95', 'paths', 'effective_independent_units', 'sampling_unit', 'method', 'seed', 'rng', 'pilot_paths', 'control_beta', 'control_expected_value', 'raw_estimator_variance', 'adjusted_estimator_variance', 'control_variance_ratio', 'warnings'

**Source L29:** anti true ho toh 'antithetic_pair_average', otherwise 'path' choose karta hai; previous multiline statement ka continued part

**Source L30:** literal value 'PCG64; independent SeedSequence child streams for main and pilot' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L31:** control true ho toh pilot_paths, otherwise 0 choose karta hai; previous multiline statement ka continued part

**Source L32:** literal value 'adjusted_estimator_variance' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L33:** variance > 0 true ho toh raw_variance / variance, otherwise None choose karta hai; previous multiline statement ka continued part

**Source L34:** Ordered values/grouping ['Normal-approximation sampling CI; extreme rare payoffs can be poorly sampled.', 'A control-variate estimate may be negative within sampling noise; no clipping is applied.'] construct karta hai; previous multiline statement ka continued part

### model_price

> Algorithm ko samjho: Dispatch instrument and model through declared support matrix. Gaussian caplet bond-exchange/Jamshidian cases analytic; supported conditional MC returns SE/integration details. Invalid conventions/unsupported product rejected. CIR MC needs discount integration control.

Source: [src/fi_platform/pricing/rate_options.py#L135](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/rate_options.py#L135). Exact source lines 135-187.

```python
0135 | def model_price(instrument,today,model,rate,method='analytic',paths=20000,steps=128,seed=17,fixings=None):
0136 |     _model(model,rate);qdate(today)
0137 |     if method not in ('analytic','conditional_mc'):raise ValueError('Use analytic or conditional_mc')
0138 |     cap=isinstance(instrument,Caplet)
0139 |     if not cap and not isinstance(instrument,EuropeanSwaption):raise ValueError('Unsupported rate option instrument')
0140 |     if cap:
0141 |         known=_fixed_caplet(instrument,today,lambda day:model.bond(0,_time(today,day),rate),fixings)
0142 |         if known:return known
0143 |         expiry=_time(today,instrument.fixing);start=_time(today,instrument.start);end=_time(today,instrument.end);payment=_time(today,instrument.payment)
0144 |     else:
0145 |         expiry=_time(today,instrument.expiry);start,end,payments,accruals=_swap_terms(instrument,today)
0146 |         if expiry<0:raise ValueError('Past exercise requires exercise history')
0147 |     if method=='analytic':
0148 |         if not isinstance(model,(Vasicek,HullWhite)):raise ValueError('CIR rate options support conditional_mc, not Gaussian analytic')
0149 |         if cap:
0150 |             if payment!=end:raise ValueError('Analytic caplet requires payment at accrual end; use conditional_mc for payment lag')
0151 |             strike=1+instrument.accrual*instrument.strike
0152 |             value=instrument.notional*gaussian_exchange(model,rate,expiry,start,end,strike,'call' if instrument.kind=='caplet' else 'put')
0153 |             return {'price':value,'status':'completed','method':'Gaussian bond exchange','curve_basis':'single model curve'}
0154 |         if instrument.swap.fixed_rate<0 or abs(payments[-1]-end)>1e-12:raise ValueError('Jamshidian requires nonnegative coupons and final fixed payment at floating maturity')
0155 |         coefficients=instrument.swap.fixed_rate*accruals;coefficients[-1]+=1.
0156 |         def objective(state):return sum(c*model.bond(expiry,t,state) for c,t in zip(coefficients,payments))/model.bond(expiry,start,state)-1
0157 |         low,high=-.1,.1
0158 |         for _ in range(12):
0159 |             if objective(low)*objective(high)<=0:break
0160 |             low*=2;high*=2
0161 |         else:raise ValueError('Jamshidian root not bracketed in bounded search')
0162 |         root=brentq(objective,low,high,xtol=1e-13)
0163 |         strikes=[model.bond(expiry,t,root)/model.bond(expiry,start,root) for t in payments]
0164 |         kind='put' if instrument.swap.pay_fixed else 'call'
0165 |         value=instrument.swap.notional*sum(c*gaussian_exchange(model,rate,expiry,t,start,k,kind) for c,t,k in zip(coefficients,payments,strikes))
0166 |         return {'price':float(value),'status':'completed','method':'Jamshidian Gaussian bond-exchange decomposition','root_rate':root,
0167 |                 'root_residual':float(objective(root)),'bond_strikes':strikes,'curve_basis':'single model curve; zero spread; European physical settlement'}
0168 |     if type(steps) is not int or not 1<=steps<=4096:raise ValueError('Integer integration steps in [1,4096] required')
0169 |     if expiry==0:
0170 |         states=np.array([rate,rate]);integrals=np.zeros(2);integration='no_time_elapsed'
0171 |     else:
0172 |         sim=model.simulate(rate,np.linspace(0,expiry,steps+1),paths,seed);states=sim.rates[:,-1];integrals=sim.integrals[:,-1];integration=sim.integration
0173 |     if cap:
0174 |         ps,pe,pp=_bond_values(model,expiry,[start,end,payment],states)
0175 |         forward=(ps/pe-1)/instrument.accrual;sign=1 if instrument.kind=='caplet' else -1
0176 |         payoff=instrument.notional*instrument.accrual*pp*np.maximum(sign*(forward-instrument.strike),0.)
0177 |     else:
0178 |         ps,pe=_bond_values(model,expiry,[start,end],states);fixed=accruals@_bond_values(model,expiry,payments,states)
0179 |         sign=1 if instrument.swap.pay_fixed else -1
0180 |         payoff=instrument.swap.notional*np.maximum(sign*(ps-pe-instrument.swap.fixed_rate*fixed),0.)
0181 |     discounted=np.exp(-integrals)*payoff
0182 |     if not np.all(np.isfinite(discounted)):raise ValueError('Rate option MC overflow')
0183 |     mean=float(np.mean(discounted));se=float(np.std(discounted,ddof=1)/np.sqrt(len(discounted)))
0184 |     return {'price':mean,'standard_error':se,'ci95':[mean-1.959963984540054*se,mean+1.959963984540054*se],
0185 |             'status':'completed','method':'conditional_mc','paths':len(discounted),'seed':seed,'steps':steps,'integration':integration,
0186 |             'positive_payoffs':int(np.sum(payoff>0)),
0187 |             'curve_basis':'single model curve','warning':'Sampling interval excludes CIR discount-integration bias; zero payoff hits do not prove zero price; no calibrated stochastic basis'}
```

**Source L135:** Function model_price(instrument, today, model, rate, method='analytic', paths=20000, steps=128, seed=17, fixings=None) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L136:** _model ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; qdate ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L137:** Condition method not in ('analytic', 'conditional_mc') true ho toh indented branch execute; otherwise else/next statement; ValueError('Use analytic or conditional_mc') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L138:** cap mein result store karta hai: isinstance ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L139:** Condition not cap and (not isinstance(instrument, EuropeanSwaption)) true ho toh indented branch execute; otherwise else/next statement; ValueError('Unsupported rate option instrument') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L140:** Condition cap true ho toh indented branch execute; otherwise else/next statement

**Source L141:** known mein result store karta hai: _fixed_caplet ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L142:** Condition known true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: existing variable known ki value reuse karta hai; new model fitting imply nahi hoti

**Source L143:** expiry mein result store karta hai: _time ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; start mein result store karta hai: _time ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; end mein result store karta hai: _time ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; payment mein result store karta hai: _time ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L144:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L145:** expiry mein result store karta hai: _time ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; (start, end, payments, accruals) mein result store karta hai: _swap_terms ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L146:** Condition expiry < 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Past exercise requires exercise history') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L147:** Condition method == 'analytic' true ho toh indented branch execute; otherwise else/next statement

**Source L148:** Condition not isinstance(model, (Vasicek, HullWhite)) true ho toh indented branch execute; otherwise else/next statement; ValueError('CIR rate options support conditional_mc, not Gaussian analytic') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L149:** Condition cap true ho toh indented branch execute; otherwise else/next statement

**Source L150:** Condition payment != end true ho toh indented branch execute; otherwise else/next statement; ValueError('Analytic caplet requires payment at accrual end; use conditional_mc for payment lag') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L151:** strike mein result store karta hai: 1 aur instrument.accrual * instrument.strike par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L152:** value mein result store karta hai: instrument.notional aur gaussian_exchange(model, rate, expiry, start, end, strike, 'call' if instrument.kind == 'caplet' else 'put') par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L153:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'price', 'status', 'method', 'curve_basis'

**Source L154:** Condition instrument.swap.fixed_rate < 0 or abs(payments[-1] - end) > 1e-12 true ho toh indented branch execute; otherwise else/next statement; ValueError('Jamshidian requires nonnegative coupons and final fixed payment at floating maturity') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L155:** coefficients mein result store karta hai: instrument.swap.fixed_rate aur accruals par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; coefficients[-1] ko existing value aur 1.0 ke add se update karta hai

**Source L156:** Function objective(state) define karta hai; indented body abhi execute nahi, call par chalegi; Caller ko return deta hai: sum((c * model.bond(expiry, t, state) for c, t in zip(coefficients, payments))) / model.bond(expiry, start, state) aur 1 par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L157:** (low, high) mein result store karta hai: Ordered values/grouping (-0.1, 0.1) construct karta hai

**Source L158:** Har range(12) item ko _ assign karke indented body repeat karta hai

**Source L159:** Condition objective(low) * objective(high) <= 0 true ho toh indented branch execute; otherwise else/next statement; Innermost loop terminate karta hai

**Source L160:** low ko existing value aur 2 ke multiply se update karta hai; high ko existing value aur 2 ke multiply se update karta hai

**Source L161:** ValueError('Jamshidian root not bracketed in bounded search') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L162:** root mein result store karta hai: brentq ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L163:** strikes mein result store karta hai: Comprehension: t ko payments se iterate; har retained item se model.bond(expiry, t, root) / model.bond(expiry, start, root) banata hai

**Source L164:** kind mein result store karta hai: instrument.swap.pay_fixed true ho toh 'put', otherwise 'call' choose karta hai

**Source L165:** value mein result store karta hai: instrument.swap.notional aur sum((c * gaussian_exchange(model, rate, expiry, t, start, k, kind) for c, t, k in zip(coefficients, payments, strikes))) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L166:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'price', 'status', 'method', 'root_rate', 'root_residual', 'bond_strikes', 'curve_basis'

**Source L167:** literal value 'single model curve; zero spread; European physical settlement' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L168:** Condition type(steps) is not int or not 1 <= steps <= 4096 true ho toh indented branch execute; otherwise else/next statement; ValueError('Integer integration steps in [1,4096] required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L169:** Condition expiry == 0 true ho toh indented branch execute; otherwise else/next statement

**Source L170:** states mein result store karta hai: np.array: values ko numerical array banata hai; integrals mein result store karta hai: np.zeros: zero-filled array banata hai; integration mein result store karta hai: literal value 'no_time_elapsed' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L171:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L172:** sim mein result store karta hai: model.simulate: supplied initial state, grid, paths and seed se short-rate paths/discount integrals simulate karta hai; states mein result store karta hai: sim.rates se index/key/mask [(:, -1)] select karta hai; parent object ko yahan change nahi karta; integrals mein result store karta hai: sim.integrals se index/key/mask [(:, -1)] select karta hai; parent object ko yahan change nahi karta; integration mein result store karta hai: sim ka attribute integration read karta hai

**Source L173:** Condition cap true ho toh indented branch execute; otherwise else/next statement

**Source L174:** (ps, pe, pp) mein result store karta hai: _bond_values ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L175:** forward mein result store karta hai: ps / pe - 1 aur instrument.accrual par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; sign mein result store karta hai: instrument.kind == 'caplet' true ho toh 1, otherwise -1 choose karta hai

**Source L176:** payoff mein result store karta hai: instrument.notional * instrument.accrual * pp aur np.maximum(sign * (forward - instrument.strike), 0.0) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L177:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L178:** (ps, pe) mein result store karta hai: _bond_values ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; fixed mein result store karta hai: accruals aur _bond_values(model, expiry, payments, states) par matrix/dot product operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L179:** sign mein result store karta hai: instrument.swap.pay_fixed true ho toh 1, otherwise -1 choose karta hai

**Source L180:** payoff mein result store karta hai: instrument.swap.notional aur np.maximum(sign * (ps - pe - instrument.swap.fixed_rate * fixed), 0.0) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L181:** discounted mein result store karta hai: np.exp(-integrals) aur payoff par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L182:** Condition not np.all(np.isfinite(discounted)) true ho toh indented branch execute; otherwise else/next statement; ValueError('Rate option MC overflow') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L183:** mean mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; se mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L184:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'price', 'standard_error', 'ci95', 'status', 'method', 'paths', 'seed', 'steps', 'integration', 'positive_payoffs', 'curve_basis', 'warning'

**Source L185:** literal value 'conditional_mc' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L186:** int: integer conversion karta hai; previous multiline statement ka continued part

**Source L187:** literal value 'Sampling interval excludes CIR discount-integration bias; zero payoff hits do not prove zero price; no calibrated stochastic basis' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

### VolatilitySurface

> Algorithm ko samjho: Validate rectangular strike/expiry dimensions and positive vol; interpolate total variance with linear/PCHIP. Extrapolation policy explicit. Sample call price inequalities compare bounds,monotonicity,convexity and calendar; finite grid checks not global arbitrage construction.

Source: [src/fi_platform/pricing/volatility_surface.py#L8](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/volatility_surface.py#L8). Exact source lines 8-58.

```python
0008 | class VolatilitySurface:
0009 |     """Strike x expiry quotes; constant forward F, deterministic discount rate.
0010 |
0011 |     Calendar checks compare undiscounted calls at fixed strike for this common
0012 |     martingale underlying. This is not a surface for unrelated futures contracts.
0013 |     """
0014 |     def __init__(self,maturities,strikes,volatilities,forward,discount_rate=0.,label=''):
0015 |         t=np.array(maturities,dtype=float,copy=True);k=np.array(strikes,dtype=float,copy=True);v=np.array(volatilities,dtype=float,copy=True)
0016 |         finite(forward,discount_rate)
0017 |         if not isinstance(label,str) or not label.strip():raise ValueError('Surface provenance label required')
0018 |         if t.ndim!=1 or k.ndim!=1 or min(len(t),len(k))<3 or v.shape!=(len(t),len(k)):raise ValueError('At least 3x3 rectangular quote grid required')
0019 |         if not all(np.all(np.isfinite(a)) for a in (t,k,v)) or np.any(t<=0) or np.any(k<=0) or np.any(v<0) or np.any(np.diff(t)<=0) or np.any(np.diff(k)<=0) or forward<=0:
0020 |             raise ValueError('Increasing positive axes, positive forward and nonnegative finite vols required')
0021 |         self.maturities,self.strikes,self.vols=t,k,v;self.forward=float(forward);self.discount_rate=float(discount_rate);self.label=label
0022 |         self.variance=v*v*t[:,None];self._linear=RegularGridInterpolator((t,np.log(k/forward)),self.variance,bounds_error=True)
0023 |         self._strike=PchipInterpolator(np.log(k/forward),self.variance,axis=1,extrapolate=False)
0024 |         for a in (t,k,v,self.variance):a.setflags(write=False)
0025 |
0026 |     def volatility(self,maturity,strike,method='linear',extrapolation='reject'):
0027 |         finite(maturity,strike)
0028 |         if maturity<=0 or strike<=0 or method not in ('linear','pchip') or extrapolation not in ('reject','flat_vol'):raise ValueError('Positive query and explicit supported interpolation/extrapolation policy required')
0029 |         inside=self.maturities[0]<=maturity<=self.maturities[-1] and self.strikes[0]<=strike<=self.strikes[-1]
0030 |         if not inside and extrapolation=='reject':raise ValueError('Surface extrapolation disabled')
0031 |         t=float(np.clip(maturity,self.maturities[0],self.maturities[-1]));k=float(np.clip(strike,self.strikes[0],self.strikes[-1]));x=np.log(k/self.forward)
0032 |         if method=='linear':variance=float(self._linear([[t,x]])[0])
0033 |         else:variance=float(PchipInterpolator(self.maturities,self._strike(x),extrapolate=False)(t))
0034 |         if variance<0:raise ValueError('Negative interpolated total variance')
0035 |         return float(np.sqrt(variance/t))
0036 |
0037 |     def price(self,maturity,strike,kind='call',method='linear',extrapolation='reject'):
0038 |         return black_price(self.forward,strike,maturity,self.volatility(maturity,strike,method,extrapolation),discount(self.discount_rate,maturity),kind)
0039 |
0040 |     def diagnostics(self,method='linear',grid_size=41,tolerance=1e-8):
0041 |         if type(grid_size) is not int or not 5<=grid_size<=201:raise ValueError('Diagnostic grid size must be 5..201')
0042 |         finite(tolerance)
0043 |         if tolerance<=0:raise ValueError('Positive diagnostic tolerance required')
0044 |         def inspect(times,strikes,vol_function):
0045 |             # Undiscounted calls: remove the deterministic discount before calendar checks.
0046 |             calls=np.array([[black_price(self.forward,k,t,vol_function(t,k),1.) for k in strikes] for t in times])
0047 |             slopes=np.diff(calls,axis=1)/np.diff(strikes)
0048 |             return {'lower_bound_violations':int(np.sum(calls<np.maximum(self.forward-strikes,0)-tolerance)),
0049 |                     'upper_bound_violations':int(np.sum(calls>self.forward+tolerance)),
0050 |                     'strike_monotonicity_violations':int(np.sum(slopes>tolerance)),
0051 |                     'vertical_spread_bound_violations':int(np.sum(slopes<-1-tolerance)),
0052 |                     'strike_convexity_violations':int(np.sum(np.diff(slopes,axis=1)<-tolerance)),
0053 |                     'calendar_violations':int(np.sum(np.diff(calls,axis=0)<-tolerance))}
0054 |         quotes=inspect(self.maturities,self.strikes,lambda t,k:self.vols[np.searchsorted(self.maturities,t),np.searchsorted(self.strikes,k)])
0055 |         dense=inspect(np.linspace(self.maturities[0],self.maturities[-1],grid_size),np.linspace(self.strikes[0],self.strikes[-1],grid_size),lambda t,k:self.volatility(t,k,method))
0056 |         return {'status':'passed' if not any([*quotes.values(),*dense.values()]) else 'failed','quotes':quotes,'interpolation_grid':dense,
0057 |                 'method':method,'grid_size':grid_size,'tolerance':tolerance,'convention':'Common flat-forward underlying; total variance interpolation; undiscounted calendar comparison',
0058 |                 'limitations':['Finite-grid sanity checks, not global no-arbitrage proof.','No unrelated-futures calendar inference or swaption cube.','Explicit flat-vol extrapolation is a scenario assumption, not observed quotes.']}
```

**Source L8:** Class VolatilitySurface define karta hai; methods/validated fields neeche hain

**Source L9:** literal value 'Strike x expiry quotes; constant forward F, deterministic discount rate.\n\n    Calendar checks compare undiscounted calls at fixed strike for this common\n    martingale underlying. This is not a surface for unrelated futures contracts.\n    ' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L11:** Line 9 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L12:** Line 9 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L13:** Line 9 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L14:** Function __init__(self, maturities, strikes, volatilities, forward, discount_rate=0.0, label='') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L15:** t mein result store karta hai: np.array: values ko numerical array banata hai; k mein result store karta hai: np.array: values ko numerical array banata hai; v mein result store karta hai: np.array: values ko numerical array banata hai

**Source L16:** finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L17:** Condition not isinstance(label, str) or not label.strip() true ho toh indented branch execute; otherwise else/next statement; ValueError('Surface provenance label required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L18:** Condition t.ndim != 1 or k.ndim != 1 or min(len(t), len(k)) < 3 or (v.shape != (len(t), len(k))) true ho toh indented branch execute; otherwise else/next statement; ValueError('At least 3x3 rectangular quote grid required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L19:** Condition not all((np.all(np.isfinite(a)) for a in (t, k, v))) or np.any(t <= 0) or np.any(k <= 0) or np.any(v < 0) or np.any(np.diff(t) <= 0) or np.any(np.diff(k) <= 0) or (forward <= 0) true ho toh indented branch execute; otherwise else/next statement

**Source L20:** ValueError('Increasing positive axes, positive forward and nonnegative finite vols required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L21:** (self.maturities, self.strikes, self.vols) mein result store karta hai: Ordered values/grouping (t, k, v) construct karta hai; self.forward mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; self.discount_rate mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; self.label mein result store karta hai: existing variable label ki value reuse karta hai; new model fitting imply nahi hoti

**Source L22:** self.variance mein result store karta hai: v * v aur t[:, None] par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; self._linear mein result store karta hai: RegularGridInterpolator ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L23:** self._strike mein result store karta hai: PchipInterpolator ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L24:** Har (t, k, v, self.variance) item ko a assign karke indented body repeat karta hai; a.setflags ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L26:** Function volatility(self, maturity, strike, method='linear', extrapolation='reject') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L27:** finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L28:** Condition maturity <= 0 or strike <= 0 or method not in ('linear', 'pchip') or (extrapolation not in ('reject', 'flat_vol')) true ho toh indented branch execute; otherwise else/next statement; ValueError('Positive query and explicit supported interpolation/extrapolation policy required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L29:** inside mein result store karta hai: self.maturities[0] <= maturity <= self.maturities[-1] and self.strikes[0] <= strike <= self.strikes[-1] logical conditions combine karta hai; and/or short-circuit scalar logic hai

**Source L30:** Condition not inside and extrapolation == 'reject' true ho toh indented branch execute; otherwise else/next statement; ValueError('Surface extrapolation disabled') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L31:** t mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; k mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; x mein result store karta hai: np.log: natural logarithm calculate karta hai

**Source L32:** Condition method == 'linear' true ho toh indented branch execute; otherwise else/next statement; variance mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L33:** variance mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L34:** Condition variance < 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Negative interpolated total variance') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L35:** Caller ko return deta hai: float: scalar ko floating-point number mein convert karta hai

**Source L37:** Function price(self, maturity, strike, kind='call', method='linear', extrapolation='reject') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L38:** Caller ko return deta hai: black_price ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L40:** Function diagnostics(self, method='linear', grid_size=41, tolerance=1e-08) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L41:** Condition type(grid_size) is not int or not 5 <= grid_size <= 201 true ho toh indented branch execute; otherwise else/next statement; ValueError('Diagnostic grid size must be 5..201') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L42:** finite ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L43:** Condition tolerance <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Positive diagnostic tolerance required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L44:** Function inspect(times, strikes, vol_function) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L45:** Comment: Undiscounted calls: remove the deterministic discount before calendar checks.. Yeh explanation hai, executable statement nahi

**Source L46:** calls mein result store karta hai: np.array: values ko numerical array banata hai

**Source L47:** slopes mein result store karta hai: np.diff(calls, axis=1) aur np.diff(strikes) par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L48:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'lower_bound_violations', 'upper_bound_violations', 'strike_monotonicity_violations', 'vertical_spread_bound_violations', 'strike_convexity_violations', 'calendar_violations'

**Source L49:** int: integer conversion karta hai; previous multiline statement ka continued part

**Source L50:** literal value 'strike_monotonicity_violations' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L51:** literal value 'vertical_spread_bound_violations' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L52:** Argument axis: literal value 1 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L53:** Argument axis: literal value 0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L54:** quotes mein result store karta hai: inspect ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L55:** dense mein result store karta hai: inspect ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L56:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'status', 'quotes', 'interpolation_grid', 'method', 'grid_size', 'tolerance', 'convention', 'limitations'

**Source L57:** literal value 'Common flat-forward underlying; total variance interpolation; undiscounted calendar comparison' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L58:** Ordered values/grouping ['Finite-grid sanity checks, not global no-arbitrage proof.', 'No unrelated-futures calendar inference or swaption cube.', 'Explicit flat-vol extrapolation is a scenario assumption, not observed quotes.'] construct karta hai; previous multiline statement ka continued part

## 7. Interview questions aur suggested answers

### 1. Vega units?

Analytical vega per 1.0 decimal volatility; multiply.01 for one percentage point. Rate bp and vol point not same unit.

### 2. American call vs European?

For standard non-dividend positive-rate case early exercise generally not optimal; dividend/negative-rate assumptions need separate analysis.

### 3. CI missed true price means bug?

Not necessarily: nominal95% sampling coverage allows misses. Systematic bias, SE definition and discretisation must also be checked.

### 4. Antithetic path count?

2 payoffs share underlying random pair; SE treating them independent would be wrong.

### 5. Swaption scope?

Supported European physically settled configurations; no blanket Bermudan/cash-settled/exotic claim.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: Put-call parity write karo.

Pehle khud solve karo. Checkpoint: BS:C-P=S exp(-qT)-K exp(-rT); Black76:C-P=D(F-K).

### Exercise 2: N paths 4x karo SE kya expected?

Pehle khud solve karo. Checkpoint: Approximately half under iid finite variance; path-independent bias unchanged.

### Exercise 3: Short expiry high vol, long expiry very low vol?

Pehle khud solve karo. Checkpoint: Total variance can decrease and violate calendar sanity under common underlying conventions; diagnostic inspect karo.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 11_Phase2_Derivatives.ipynb --minimum-plots 9 --output-dir .tmp/learning-rerun-p2
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/upgrade_phase2_report.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_phase2_report.md)

[docs/model_development_learning_guide/05_black_scholes_black76.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/model_development_learning_guide/05_black_scholes_black76.md)

[docs/model_development_learning_guide/06_trees_and_monte_carlo.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/model_development_learning_guide/06_trees_and_monte_carlo.md)

[docs/model_development_learning_guide/07_rate_options.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/model_development_learning_guide/07_rate_options.md)

[docs/model_development_learning_guide/08_volatility_surfaces.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/model_development_learning_guide/08_volatility_surfaces.md)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
