# M4 | Duration, convexity, DV01 aur portfolio shocks

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [03_M4_Interest_Rate_Risk_Walkthrough.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/03_M4_Interest_Rate_Risk_Walkthrough.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

M3 ka price function ab differentiate hota hai: rates badlein toh value kitni badlegi? M4 analytical yield derivatives, curve/key-rate bumps, full scenario repricing aur signed portfolio aggregation banata hai. Greek local approximation hai; large stress ka exact repricing separately available hai.

One-currency bond, payer swap aur short zero portfolio mein positive/negative exposures add hote hain. Near-zero net portfolio value se divide karke unstable percentage duration nikalne ke bajay currency risk report kiya jata hai.

## 2. Input se output tak flow

Price function -> analytical delta/gamma -> central finite difference -> tenor-specific zero shocks -> full Hessian scenario -> signed position/portfolio totals.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### DV01 sign

DV01=-dPV/dr*0.0001. Ordinary long bond ka positive DV01 rate-rise loss indicate karta hai. Signed PV01 opposite sign use karta hai.

### Duration

Macaulay PV-weighted cash-flow time; modified duration proportional price derivative. Compounding convention change ho toh formula/interpretation bhi change hoti hai.

### Taylor expansion

Delta P approximately -P*Dmod*delta y +0.5*P*C*(delta y)^2. Convexity correction local second order hai, exact guarantee nahi.

### Key risk

Piecewise-linear hat shocks continuous zero rates par lagte hain. Hat weights sum one; analytical key DV01 total parallel DV01 se reconcile hota hai.

### Numerical bump

Large h truncation error, tiny h cancellation error. Bump ladder derivative stability assess karta hai; smallest h automatically best nahi.

### Channels

Joint, discount-only aur projection-only sensitivities different questions hain. Historical fixings unchanged rehte hain.

## 4. Actual recorded results: kya conclude kar sakte hain

Saved synthetic bond modified duration 4.273818, convexity 21.58538, yield DV01 436.235636 currency/bp. Exact +1bp P&L -436.1255 approximately; convexity ki wajah se -DV01 se small difference.

Curve parallel DV01 448.654733, analytical key-sum error approximately 5.68e-14. Yield DV01 se difference expected hai: curve versus YTM shocks different hain.

+25bp curve shock exact P&L -11,151.328273; first order -11,216.368322; second order -11,151.071034. Quadratic approximation is case mein much closer hai.

Portfolio joint DV01 -159.274971 hai: payer swap/short bond long bond ko offset karte hain. Isse har stress mein profit guaranteed nahi.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: M4: Interest-rate risk, from one bond to a portfolio

Cell ka kaam / result ka meaning: Source root/import setup only; no historical database writes or live data download required for this calculation.

# M4: Interest-rate risk, from one bond to a portfolio

**Question:** agar rates badal jaayein, price aur portfolio P&L kitna badlega?

M1 supplied auditable data, M2 fitted research curves, and M3 priced dated cash flows. M4 differentiates those prices and reprices explicit shocks. This notebook calls the tested project engine. All instruments and rates below are synthetic illustrations; the archived M2 example is labelled separately. Amounts use the configured currency, with no FX conversion.

Saved outputs are visible immediately. To experiment, edit the controls and **Restart Kernel / Run All**. The HTML is a reading copy. See `docs/m4_interest_rate_risk.md` for formulas, acceptance evidence and boundaries.

```python
001 | from pathlib import Path
002 | import sys, json
003 | PROJECT_ROOT = Path.cwd()
004 | if not (PROJECT_ROOT / 'src/fi_platform').exists():
005 |     PROJECT_ROOT = PROJECT_ROOT.parent
006 | assert (PROJECT_ROOT / 'src/fi_platform').exists(), 'Set PROJECT_ROOT to the full extracted project folder'
007 | sys.path.insert(0, str(PROJECT_ROOT / 'src'))
008 | import numpy as np
009 | import pandas as pd
010 | import matplotlib.pyplot as plt
011 | from datetime import date
012 | from IPython.display import display
013 | from fi_platform.pricing import price_from_yield
014 | from fi_platform.pricing.service import parse_bond
015 | from fi_platform.risk import yield_risk, yield_scenario, scenario_shifts
016 | from fi_platform.risk.service import risk_request
017 | plt.style.use('seaborn-v0_8-whitegrid')
018 | pd.set_option('display.max_columns', 12)
019 | print('M4 engine loaded; calculations are independent of the database and network.')
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** sys, json import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** PROJECT_ROOT mein result store karta hai: Path.cwd: current notebook/process directory leta hai

**L004:** Condition not (PROJECT_ROOT / 'src/fi_platform').exists() true ho toh indented branch execute; otherwise else/next statement

**L005:** PROJECT_ROOT mein result store karta hai: PROJECT_ROOT ka attribute parent read karta hai

**L006:** Condition (PROJECT_ROOT / 'src/fi_platform').exists() true hona required hai; false par AssertionError se cell/check stop hota hai. Message: 'Set PROJECT_ROOT to the full extracted project folder'

**L007:** sys.path.insert: specified index par item insert karta hai

**L008:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L009:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L010:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L011:** datetime se date import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L012:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L013:** fi_platform.pricing se price_from_yield import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L014:** fi_platform.pricing.service se parse_bond import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L015:** fi_platform.risk se yield_risk, yield_scenario, scenario_shifts import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L016:** fi_platform.risk.service se risk_request import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L017:** plt.style.use: plot appearance preset set karta hai

**L018:** pd.set_option: table display setting configure karta hai

**L019:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
M4 engine loaded; calculations are independent of the database and network.
```

> Interpretation / interview mein bolne layak: Source root/import setup only; no historical database writes or live data download required for this calculation.

### Cell 4: Controls and units

Cell ka kaam / result ka meaning: Request values set YTM and finite-difference/scenario bumps explicitly. Scenario magnitude and numerical derivative step are different roles despite both using bp.

## Controls and units

Rates in JSON/Python are decimal: `0.042 = 4.2%`. One basis point is `0.0001`, so a 25bp shock is 0.25 percentage point. `DV01 = -dPV/dr × 0.0001`; ordinary long bonds have positive DV01, and a rate rise normally loses money. Signed PV01 uses the opposite sign. Exact +1bp P&L includes convexity and is reported separately.

Yield sensitivity changes the single quoted YTM. Curve sensitivity changes continuous zero rates. Their numerical values need not coincide.

```python
001 | YIELD_RATE = 0.042
002 | SCENARIO_BPS = 25.0
003 | FD_BUMP_BPS = 1.0
004 | request = json.loads((PROJECT_ROOT/'config/risk/bond.json').read_text())
005 | request['yield_rate'] = YIELD_RATE
006 | request['bump_bps'] = FD_BUMP_BPS
007 | for s in request['scenarios']:
008 |     s['magnitude_bps'] = (-1 if 'down' in s['name'] else 1)*SCENARIO_BPS
009 |     s['name'] = s['shape'] + (' down' if 'down' in s['name'] else ' up' if s['shape']=='parallel' else '')
010 | bond = parse_bond(request['instrument'])
011 | settlement = date.fromisoformat(request['settlement'])
012 | report = risk_request(request, PROJECT_ROOT/'config/risk')['result']
013 | print('Synthetic bond face:', f'{bond.face:,.0f}', '| Settlement:', settlement)
014 | print('Yield and curve scenarios are separate calculations.')
```

#### Line-by-line explanation

**L001:** YIELD_RATE mein result store karta hai: literal value 0.042 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** SCENARIO_BPS mein result store karta hai: literal value 25.0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L003:** FD_BUMP_BPS mein result store karta hai: literal value 1.0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L004:** request mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L005:** request['yield_rate'] mein result store karta hai: existing variable YIELD_RATE ki value reuse karta hai; new model fitting imply nahi hoti

**L006:** request['bump_bps'] mein result store karta hai: existing variable FD_BUMP_BPS ki value reuse karta hai; new model fitting imply nahi hoti

**L007:** Har request['scenarios'] item ko s assign karke indented body repeat karta hai

**L008:** s['magnitude_bps'] mein result store karta hai: -1 if 'down' in s['name'] else 1 aur SCENARIO_BPS par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L009:** s['name'] mein result store karta hai: s['shape'] aur ' down' if 'down' in s['name'] else ' up' if s['shape'] == 'parallel' else '' par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L010:** bond mein result store karta hai: parse_bond ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L011:** settlement mein result store karta hai: date.fromisoformat: ISO YYYY-MM-DD string ko date object mein parse karta hai

**L012:** report mein result store karta hai: risk_request(request, PROJECT_ROOT / 'config/risk') se index/key/mask ['result'] select karta hai; parent object ko yahan change nahi karta

**L013:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L014:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
Synthetic bond face: 1,000,000 | Settlement: 2025-03-20
Yield and curve scenarios are separate calculations.
```

> Interpretation / interview mein bolne layak: Request values set YTM and finite-difference/scenario bumps explicitly. Scenario magnitude and numerical derivative step are different roles despite both using bp.

### Cell 5

Cell ka kaam / result ka meaning: Yield DV01~436.24 means approximate 436 currency loss per+1bp. Exact loss differs slightly because derivative and finite scenario are not identical.

```python
001 | yr = report['yield']
002 | display(pd.DataFrame([{'Metric': k, 'Value': yr[k]} for k in
003 |     ['dirty_value','clean_value','accrued','macaulay_duration_years','modified_duration','convexity','dv01','pv01_signed','exact_up_1bp_pnl']]))
004 | print('DV01 finite-difference error:', yr['dv01_fd_error'])
```

#### Line-by-line explanation

**L001:** yr mein result store karta hai: report se index/key/mask ['yield'] select karta hai; parent object ko yahan change nahi karta

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** Ordered values/grouping ['dirty_value', 'clean_value', 'accrued', 'macaulay_duration_years', 'modified_duration', 'convexity', 'dv01', 'pv01_signed', 'exact_up_1bp_pnl'] construct karta hai; previous multiline statement ka continued part

**L004:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                    Metric         Value
0              dirty_value  1.020716e+06
1              clean_value  1.012761e+06
2                  accrued  7.955801e+03
3  macaulay_duration_years  4.363568e+00
4        modified_duration  4.273818e+00
5                convexity  2.158538e+01
6                     dv01  4.362356e+02
7              pv01_signed -4.362356e+02
8         exact_up_1bp_pnl -4.361255e+02
```

```text
DV01 finite-difference error: 2.0619207703020948e-05
```

> Interpretation / interview mein bolne layak: Yield DV01~436.24 means approximate 436 currency loss per+1bp. Exact loss differs slightly because derivative and finite scenario are not identical.

### Cell 7: Duration and convexity: local approximation versus repricing

Cell ka kaam / result ka meaning: Exact,linear,quadratic curves on +/-200bp grid show approximation error growing with shock. Price scaled per 100 for comparability; computation uses full face.

## Duration and convexity: local approximation versus repricing

Macaulay duration is the PV-weighted average time for periodic yield compounding. Modified duration measures proportional price change per decimal yield change. Convexity supplies the quadratic correction:

`ΔP ≈ -P × Dmod × Δy + 0.5 × P × C × Δy²`.

Dirty price is the denominator; accrued interest and cash-flow entitlement stay fixed. Large shocks should use actual repricing. The plot shows where the local approximation starts to diverge.

```python
001 | shocks = np.linspace(-200, 200, 81)
002 | prices = np.array([price_from_yield(bond,settlement,YIELD_RATE+x/10000).dirty for x in shocks])
003 | linear = yr['dirty_value'] - yr['dirty_value']*yr['modified_duration']*shocks/10000
004 | quadratic = linear + .5*yr['dirty_value']*yr['convexity']*(shocks/10000)**2
005 | fig, ax = plt.subplots(figsize=(9,4.5))
006 | ax.plot(shocks, prices/bond.face*100, label='Full repricing', linewidth=2)
007 | ax.plot(shocks, linear/bond.face*100, '--', label='Duration only')
008 | ax.plot(shocks, quadratic/bond.face*100, ':', label='Duration + convexity', linewidth=2)
009 | ax.set(xlabel='YTM shock (bp)', ylabel='Dirty price per 100', title='Synthetic bond: local risk versus exact price')
010 | ax.legend(); plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** shocks mein result store karta hai: np.linspace: start se end tak evenly spaced experiment grid banata hai

**L002:** prices mein result store karta hai: np.array: values ko numerical array banata hai

**L003:** linear mein result store karta hai: yr['dirty_value'] aur yr['dirty_value'] * yr['modified_duration'] * shocks / 10000 par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L004:** quadratic mein result store karta hai: linear aur 0.5 * yr['dirty_value'] * yr['convexity'] * (shocks / 10000) ** 2 par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L005:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L006:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L007:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L008:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L009:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L010:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M4 / cell7 / original saved PNG](assets/03_M4_Interest_Rate_Risk_Walkthrough_cell07_output00.png)

> Interpretation / interview mein bolne layak: Exact,linear,quadratic curves on +/-200bp grid show approximation error growing with shock. Price scaled per 100 for comparability; computation uses full face.

### Cell 9: Finite-difference convergence

Cell ka kaam / result ka meaning: DV01 bump error falls as h shrinks over this ladder; convexity error rises at.1bp versus.5bp because second differences suffer cancellation. Smallest bump not automatically best.

## Finite-difference convergence

The central difference uses prices at `y+h` and `y-h`. Smaller bumps initially reduce truncation error; extremely small bumps eventually amplify floating-point cancellation. The production example uses 1bp, and the acceptance report checks convergence from 10 to 5 to 1bp. Convexity is more sensitive to cancellation than DV01.

```python
001 | rows=[]
002 | for bump in [10,5,1,.5,.1]:
003 |     result=yield_risk(bond,settlement,YIELD_RATE,bump_bps=bump)
004 |     rows.append({'Bump (bp)':bump,'Analytical DV01':result['dv01'],
005 |         'Repriced DV01':result['finite_difference']['dv01'],
006 |         'Absolute DV01 error':abs(result['dv01_fd_error']),
007 |         'Convexity error':result['convexity_fd_error']})
008 | convergence=pd.DataFrame(rows)
009 | display(convergence)
010 | fig, ax=plt.subplots(figsize=(8,4))
011 | ax.loglog(convergence['Bump (bp)'],convergence['Absolute DV01 error'],'o-')
012 | ax.set(xlabel='Central bump (bp)',ylabel='Absolute DV01 error',title='Convergence toward the analytical derivative')
013 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** rows mein result store karta hai: Ordered values/grouping [] construct karta hai

**L002:** Har [10, 5, 1, 0.5, 0.1] item ko bump assign karke indented body repeat karta hai

**L003:** result mein result store karta hai: yield_risk: analytical yield derivatives aur finite-bump comparison calculate karta hai

**L004:** rows.append: one item list mein add karta hai

**L005:** result['finite_difference'] se index/key/mask ['dv01'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L006:** abs: absolute magnitude leta hai; previous multiline statement ka continued part

**L007:** result se index/key/mask ['convexity_fd_error'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L008:** convergence mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L009:** display: already computed object ko notebook output mein render karta hai

**L010:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L011:** ax.loglog: both axes log-scale par values plot karta hai

**L012:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L013:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
   Bump (bp)  Analytical DV01  Repriced DV01  Absolute DV01 error  \
0       10.0       436.235636     436.237698         2.061934e-03
1        5.0       436.235636     436.236152         5.154828e-04
2        1.0       436.235636     436.235657         2.061921e-05
3        0.5       436.235636     436.235642         5.153898e-06
4        0.1       436.235636     436.235637         2.070616e-07

   Convexity error
0     6.198506e-05
1     1.549975e-05
2     5.625121e-07
3     1.291124e-07
4     1.308548e-05
```

![M4 / cell9 / original saved PNG](assets/03_M4_Interest_Rate_Risk_Walkthrough_cell09_output01.png)

> Interpretation / interview mein bolne layak: DV01 bump error falls as h shrinks over this ladder; convexity error rises at.1bp versus.5bp because second differences suffer cancellation. Smallest bump not automatically best.

### Cell 11: Key-rate risk: where on the curve is the exposure?

Cell ka kaam / result ka meaning: Key DV01 concentration near 5Y follows cash-flow exposure. Tiny negative first key comes from settlement-relative discount ratio; total analytical keys reconcile to 448.654733.

## Key-rate risk: where on the curve is the exposure?

Each key uses a piecewise-linear hat shock, constant before the first key and after the last key. The hats sum to one, so analytical bond key DV01 sums to analytical parallel DV01. Finite-bump estimates only match approximately. These are **zero-rate shocks**, not recalibrated market par-quote shocks. Settlement uses a discount-factor ratio, including its own exposure.

```python
001 | kr=pd.DataFrame(report['curve']['key_rates'])
002 | display(kr)
003 | print('Analytical parallel DV01:',report['curve']['parallel']['dv01'])
004 | print('Analytical key-sum error:',report['curve']['analytic_key_dv01_sum_error'])
005 | fig, ax=plt.subplots(figsize=(9,4))
006 | ax.bar(kr['tenor_years'].astype(str),kr['dv01'],color='#2563eb')
007 | ax.set(xlabel='Continuous-zero key tenor (years)',ylabel='Currency DV01',title='Bond exposure by curve tenor')
008 | plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** kr mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L004:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L005:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L006:** ax.bar: categorical/numeric heights ka vertical bar chart banata hai

**L007:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L008:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
   tenor_years  key_rate_duration        dv01  pv01_signed  \
0         0.25          -0.003352   -0.344489     0.344489
1         0.50           0.008136    0.836139    -0.836139
2         1.00           0.036502    3.751372    -3.751372
3         2.00           0.080155    8.237626    -8.237626
4         3.00           0.509602   52.372433   -52.372433
5         5.00           3.734523  383.801651  -383.801651
6         7.00           0.000000    0.000000    -0.000000
7        10.00           0.000000    0.000000    -0.000000
8        20.00           0.000000    0.000000    -0.000000
9        30.00           0.000000    0.000000    -0.000000

   finite_difference_dv01  dv01_fd_error
0               -0.344489   3.824779e-11
1                0.836139   6.823575e-11
2                3.751372   3.271520e-09
3                8.237626   2.606679e-08
4               52.372433   1.712102e-07
5              383.801663   1.237211e-05
6               -0.000000  -0.000000e+00
7               -0.000000  -0.000000e+00
8               -0.000000  -0.000000e+00
9               -0.000000  -0.000000e+00
```

```text
Analytical parallel DV01: 448.65473288329775
Analytical key-sum error: 5.684341886080802e-14
```

![M4 / cell11 / original saved PNG](assets/03_M4_Interest_Rate_Risk_Walkthrough_cell11_output02.png)

> Interpretation / interview mein bolne layak: Key DV01 concentration near 5Y follows cash-flow exposure. Tiny negative first key comes from settlement-relative discount ratio; total analytical keys reconcile to 448.654733.

### Cell 13: Parallel shifts, steepeners and flatteners

Cell ka kaam / result ka meaning: Scenario vectors define exactly what steepener/flattener means. Quadratic uses cross-bucket Hessian; +25bp exact loss11151.33 vs quadratic11151.07 illustrates local correction.

## Parallel shifts, steepeners and flatteners

For a positive steepener magnitude, the shortest key falls and the longest key rises by that magnitude; intermediate shocks interpolate by actual tenor years. A flattener reverses that vector. Inspect the full vector below: “25bp steepener” is otherwise ambiguous.

Bond second-order scenario estimates use the full key-rate Hessian, including cross-bucket terms. Full repricing remains the scenario result.

```python
001 | scenario_table=pd.DataFrame([{k:s[k] for k in ['name','exact_pnl','first_order_pnl','second_order_pnl','second_order_error']} for s in report['scenarios']])
002 | display(scenario_table)
003 | display(pd.DataFrame({s['name']:s['shifts_bps'] for s in report['scenarios']},index=report['curve']['key_tenors_years']).rename_axis('Key years'))
004 | fig, ax=plt.subplots(figsize=(9,4.5))
005 | scenario_table.set_index('name')[['exact_pnl','first_order_pnl','second_order_pnl']].plot.bar(ax=ax)
006 | ax.set(ylabel='Currency P&L',xlabel='',title='Bond curve scenarios: repricing and Taylor approximations')
007 | ax.tick_params(axis='x',rotation=15);plt.tight_layout();plt.show()
```

#### Line-by-line explanation

**L001:** scenario_table mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L005:** scenario_table.set_index('name')[['exact_pnl', 'first_order_pnl', 'second_order_pnl']].plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** ax.tick_params: tick label rotation/appearance set karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
            name     exact_pnl  first_order_pnl  second_order_pnl  \
0    parallel up -11151.328273    -11216.368322     -11151.071034
1  parallel down  11281.924388     11216.368322      11281.665610
2      steepener   7912.894493      7881.039849       7912.807614
3      flattener  -7849.358606     -7881.039849      -7849.272084

   second_order_error
0            0.257238
1           -0.258779
2           -0.086879
3            0.086522
```

```text
           parallel up  parallel down  steepener  flattener
Key years
0.25              25.0          -25.0 -25.000000  25.000000
0.50              25.0          -25.0 -24.579832  24.579832
1.00              25.0          -25.0 -23.739496  23.739496
2.00              25.0          -25.0 -22.058824  22.058824
3.00              25.0          -25.0 -20.378151  20.378151
5.00              25.0          -25.0 -17.016807  17.016807
7.00              25.0          -25.0 -13.655462  13.655462
10.00             25.0          -25.0  -8.613445   8.613445
20.00             25.0          -25.0   8.193277  -8.193277
30.00             25.0          -25.0  25.000000 -25.000000
```

![M4 / cell13 / original saved PNG](assets/03_M4_Interest_Rate_Risk_Walkthrough_cell13_output02.png)

> Interpretation / interview mein bolne layak: Scenario vectors define exactly what steepener/flattener means. Quadratic uses cross-bucket Hessian; +25bp exact loss11151.33 vs quadratic11151.07 illustrates local correction.

### Cell 15: Signed bond–swap portfolio

Cell ka kaam / result ka meaning: Signed positions include long bond,payer swap,short zero. Joint DV01 sum can be negative even though one bond has positive duration; net/gross values are distinct.

## Signed bond–swap portfolio

The example holds a 1m fixed bond, a payer swap with 1m notional, and a short 250k zero bond. It requires one currency and valuation date. A payer swap can offset some bond exposure, but this example is not an optimized hedge.

Joint risk bumps discount and projection curves together. Discount-only risk holds the projection curve fixed; projection-only risk holds the discount curve fixed. Supplied historical floating fixings remain fixed. We report currency risk without dividing by a potentially near-zero swap or net portfolio NPV.

```python
001 | portfolio_request=json.loads((PROJECT_ROOT/'config/risk/portfolio.json').read_text())
002 | portfolio_request['bump_bps']=FD_BUMP_BPS
003 | for s in portfolio_request['scenarios']:
004 |     s['magnitude_bps']=(-1 if 'down' in s['name'] else 1)*SCENARIO_BPS
005 |     s['name']=s.get('channel','joint')+' '+s['shape']+(' down' if s['magnitude_bps']<0 else ' up')
006 | portfolio=risk_request(portfolio_request,PROJECT_ROOT/'config/risk')['result']
007 | positions=pd.DataFrame([{'Position':p['name'],'Value':p['base_value'],
008 |     **{c:p['channels'][c]['parallel']['dv01'] for c in ['joint','discount','projection']}} for p in portfolio['positions']])
009 | display(positions)
010 | print('Currency:',portfolio['currency'],'| Net value:',portfolio['net_value'],'| Gross absolute value:',portfolio['gross_absolute_value'])
```

#### Line-by-line explanation

**L001:** portfolio_request mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L002:** portfolio_request['bump_bps'] mein result store karta hai: existing variable FD_BUMP_BPS ki value reuse karta hai; new model fitting imply nahi hoti

**L003:** Har portfolio_request['scenarios'] item ko s assign karke indented body repeat karta hai

**L004:** s['magnitude_bps'] mein result store karta hai: -1 if 'down' in s['name'] else 1 aur SCENARIO_BPS par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L005:** s['name'] mein result store karta hai: s.get('channel', 'joint') + ' ' + s['shape'] aur ' down' if s['magnitude_bps'] < 0 else ' up' par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L006:** portfolio mein result store karta hai: risk_request(portfolio_request, PROJECT_ROOT / 'config/risk') se index/key/mask ['result'] select karta hai; parent object ko yahan change nahi karta

**L007:** positions mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L008:** Comprehension: c ko ['joint', 'discount', 'projection'] se iterate; har retained item se c: p['channels'][c]['parallel']['dv01'] mapping entry banata hai; previous multiline statement ka continued part

**L009:** display: already computed object ko notebook output mein render karta hai

**L010:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
          Position         Value       joint    discount  projection
0    fixed_bond_1m  1.065154e+06  477.925241  477.925241   -0.000000
1    payer_swap_1m  3.113255e+04 -460.965429    1.181272 -462.146683
2  short_zero_250k -1.761382e+05 -176.234783 -176.234783   -0.000000
```

```text
Currency: USD | Net value: 920147.8241954132 | Gross absolute value: 1272424.302703421
```

> Interpretation / interview mein bolne layak: Signed positions include long bond,payer swap,short zero. Joint DV01 sum can be negative even though one bond has positive duration; net/gross values are distinct.

### Cell 16

Cell ka kaam / result ka meaning: Channel totals reconcile position sums to numerical tolerance. Projection-only swap risk differs from discount-only; NaN unsupported second-order scenario field is not zero effect.

```python
001 | fig, ax=plt.subplots(figsize=(10,4.5))
002 | positions.set_index('Position')[['joint','discount','projection']].plot.bar(ax=ax)
003 | ax.axhline(0,color='black',linewidth=.8)
004 | ax.set(ylabel='Signed currency DV01',xlabel='',title='Portfolio positions: discount and projection exposure')
005 | ax.tick_params(axis='x',rotation=12);plt.tight_layout();plt.show()
006 | display(pd.DataFrame([{'Channel':c,'Total DV01':v['parallel']['dv01'],
007 |     'Sum of positions':v['sum_position_dv01'],'Aggregation error':v['aggregation_error'],
008 |     'Finite-bump key sum error':v['finite_bump_key_sum_error']} for c,v in portfolio['channels'].items()]))
009 | display(pd.DataFrame([{k:s[k] for k in ['name','exact_pnl','first_order_pnl','second_order_parallel_pnl']} for s in portfolio['scenarios']]))
```

#### Line-by-line explanation

**L001:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** positions.set_index('Position')[['joint', 'discount', 'projection']].plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L003:** ax.axhline: horizontal benchmark/threshold line draw karta hai

**L004:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** ax.tick_params: tick label rotation/appearance set karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

**L006:** display: already computed object ko notebook output mein render karta hai

**L007:** v se index/key/mask ['sum_position_dv01'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L008:** v se index/key/mask ['finite_bump_key_sum_error'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L009:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M4 / cell16 / original saved PNG](assets/03_M4_Interest_Rate_Risk_Walkthrough_cell16_output00.png)

```text
      Channel  Total DV01  Sum of positions  Aggregation error  \
0       joint -159.274971       -159.274971       1.455192e-11
1    discount  302.871730        302.871730      -2.910383e-11
2  projection -462.146683       -462.146683      -1.449507e-11

   Finite-bump key sum error
0              -8.344068e-07
1              -1.653912e-06
2              -4.927278e-07
```

```text
                     name     exact_pnl  first_order_pnl  \
0       joint parallel up   3928.960285      3981.874304
1     joint parallel down  -4035.692968     -3981.874304
2      joint steepener up  -1184.918362     -1179.297011
3      joint flattener up   1173.708326      1179.297011
4  projection parallel up  11557.282589     11553.667079

   second_order_parallel_pnl
0                3928.510812
1               -4035.237797
2                        NaN
3                        NaN
4               11557.281848
```

> Interpretation / interview mein bolne layak: Channel totals reconcile position sums to numerical tolerance. Projection-only swap risk differs from discount-only; NaN unsupported second-order scenario field is not zero effect.

### Cell 18: Archived Treasury integration and acceptance evidence

Cell ka kaam / result ka meaning: Archived evidence 12 yield,60 key and 33 swap comparisons is separate from fresh notebook controls. Stored Treasury risk retains no-live approval and unchanged input hash.

## Archived Treasury integration and acceptance evidence

The same request service can load an archived M2 Treasury curve. It reruns the research eligibility gates and rejects unselected dates; no automatic fallback or live-use approval. Below is a **saved benchmark result**, with its source provenance. Reproduce it using `scripts/verify_risk.py --output NEW_EMPTY_DIRECTORY`.

The benchmark compares 12 yield-Greek cases, 60 bond key-rate repricings and 33 swap channel/bucket repricings against QuantLib. Its schedule/day-count library is shared; closed-form and hand-fixture tests supplement the comparison.

```python
001 | evidence=json.loads((PROJECT_ROOT/'artifacts/m4_risk/verification.json').read_text())
002 | research=json.loads((PROJECT_ROOT/'artifacts/m4_risk/treasury_research_bond.json').read_text())
003 | display(pd.DataFrame([{'Benchmark':name,'Cases':len(evidence[name])} for name in ['bond_yield_benchmarks','bond_bucket_benchmarks','swap_benchmarks']]))
004 | display(pd.DataFrame([{'Metric':'Archived M2 bond curve DV01','Value':research['result']['curve']['parallel']['dv01']}]))
005 | print('Source dataset:',research['discount_provenance']['dataset_id'])
006 | print('Live risk approved:',research['live_risk_approved'])
007 | print('Archived inputs unchanged during benchmark:',evidence['archived_inputs_unchanged'])
```

#### Line-by-line explanation

**L001:** evidence mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L002:** research mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** display: already computed object ko notebook output mein render karta hai

**L005:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L006:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L007:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                Benchmark  Cases
0   bond_yield_benchmarks     12
1  bond_bucket_benchmarks     60
2         swap_benchmarks     33
```

```text
                        Metric       Value
0  Archived M2 bond curve DV01  451.547634
```

```text
Source dataset: 4315ec17009d3c852855a5fbb0937a67ccaf8fe60e545ab5591c735541d3897a
Live risk approved: False
Archived inputs unchanged during benchmark: True
```

> Interpretation / interview mein bolne layak: Archived evidence 12 yield,60 key and 33 swap comparisons is separate from fresh notebook controls. Stored Treasury risk retains no-live approval and unchanged input hash.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### yield_risk

> Algorithm ko samjho: Cash-flow PV weights w_i=PV_i/P. Periodic Dmod=sum(w_i*t_i/(1+y/f)); convexity=sum(w_i*t_i*(t_i+1/f)/(1+y/f)^2). Delta=-P*Dmod, gamma=P*C. Analytical derivatives ko central repricing and exact 1bp move challenge karte hain.

Source: [src/fi_platform/risk/bonds.py#L9](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/risk/bonds.py#L9). Exact source lines 9-42.

```python
0009 | def yield_risk(bond: Bond,settlement,yield_rate: float,*,frequency=2,compounding='periodic',
0010 |                basis='ACT/365F',bump_bps=1.) -> dict:
0011 |     price=price_from_yield(bond,settlement,yield_rate,frequency=frequency,compounding=compounding,basis=basis)
0012 |     if not isfinite(price.dirty) or price.dirty<=0:raise ValueError('Yield risk needs a positive finite dirty value')
0013 |     amounts,t=yield_inputs(bond,settlement,basis,frequency,compounding)
0014 |     if compounding=='periodic':
0015 |         q=1+yield_rate/frequency
0016 |         df=np.exp(-frequency*t*log1p(yield_rate/frequency))
0017 |         first=t/q;second=t*(t+1/frequency)/(q*q)
0018 |     elif compounding=='continuous':
0019 |         df=np.exp(-yield_rate*t);first=t;second=t*t
0020 |     else:
0021 |         q=1+yield_rate*t
0022 |         df=1/q;first=t/q;second=2*t*t/(q*q)
0023 |     pv=amounts*df;w=pv/price.dirty
0024 |     weighted_time=float(w@t)
0025 |     duration=float(w@first);convexity=float(w@second)
0026 |     delta=-price.dirty*duration;gamma=price.dirty*convexity
0027 |     if not all(isfinite(x) for x in (weighted_time,duration,convexity,delta,gamma)):
0028 |         raise ValueError('Yield sensitivity outside supported numerical range')
0029 |     fd=central_risk(lambda shift:price_from_yield(bond,settlement,yield_rate+shift,
0030 |         frequency=frequency,compounding=compounding,basis=basis).dirty,bump_bps)
0031 |     exact_up=price_from_yield(bond,settlement,yield_rate+BP,frequency=frequency,compounding=compounding,basis=basis).dirty-price.dirty
0032 |     return {'yield_rate':yield_rate,'frequency':frequency,'compounding':compounding,'basis':basis,
0033 |         'dirty_value':price.dirty,'clean_value':price.clean,'accrued':price.accrued,
0034 |         'pv_weighted_time_years':weighted_time,
0035 |         'macaulay_duration_years':weighted_time if compounding=='periodic' else None,
0036 |         'modified_duration':duration,'convexity':convexity,
0037 |         'delta_per_decimal_yield':delta,'gamma_per_decimal_yield_squared':gamma,
0038 |         'dv01':-delta*BP,'pv01_signed':delta*BP,'dv01_per_100':-delta*BP/bond.face*100,
0039 |         'exact_up_1bp_pnl':exact_up,'finite_difference':fd,
0040 |         'dv01_fd_error':fd['dv01']+delta*BP,
0041 |         'convexity_fd_error':fd['gamma_per_decimal_rate_squared']/price.dirty-convexity,
0042 |         'convention':'Dirty-PV denominator. DV01=-dPV/dy*1bp; signed PV01=dPV/dy*1bp. Cash flows and accrued interest frozen.'}
```

**Source L9:** Function yield_risk(bond: Bond, settlement, yield_rate: float, *, frequency=2, compounding='periodic', basis='ACT/365F', bump_bps=1.0) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L10:** literal value 'ACT/365F' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L11:** price mein result store karta hai: price_from_yield: specified compounding/day-count YTM se cash flows discount karta hai

**Source L12:** Condition not isfinite(price.dirty) or price.dirty <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Yield risk needs a positive finite dirty value') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L13:** (amounts, t) mein result store karta hai: yield_inputs ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L14:** Condition compounding == 'periodic' true ho toh indented branch execute; otherwise else/next statement

**Source L15:** q mein result store karta hai: 1 aur yield_rate / frequency par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L16:** df mein result store karta hai: np.exp: exponential calculate karta hai

**Source L17:** first mein result store karta hai: t aur q par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; second mein result store karta hai: t * (t + 1 / frequency) aur q * q par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L18:** Condition compounding == 'continuous' true ho toh indented branch execute; otherwise else/next statement

**Source L19:** df mein result store karta hai: np.exp: exponential calculate karta hai; first mein result store karta hai: existing variable t ki value reuse karta hai; new model fitting imply nahi hoti; second mein result store karta hai: t aur t par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L20:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L21:** q mein result store karta hai: 1 aur yield_rate * t par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L22:** df mein result store karta hai: 1 aur q par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; first mein result store karta hai: t aur q par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; second mein result store karta hai: 2 * t * t aur q * q par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L23:** pv mein result store karta hai: amounts aur df par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; w mein result store karta hai: pv aur price.dirty par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L24:** weighted_time mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L25:** duration mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; convexity mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L26:** delta mein result store karta hai: -price.dirty aur duration par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; gamma mein result store karta hai: price.dirty aur convexity par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L27:** Condition not all((isfinite(x) for x in (weighted_time, duration, convexity, delta, gamma))) true ho toh indented branch execute; otherwise else/next statement

**Source L28:** ValueError('Yield sensitivity outside supported numerical range') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L29:** fd mein result store karta hai: central_risk ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L30:** Argument frequency: existing variable frequency ki value reuse karta hai; new model fitting imply nahi hoti; Argument compounding: existing variable compounding ki value reuse karta hai; new model fitting imply nahi hoti; Argument basis: existing variable basis ki value reuse karta hai; new model fitting imply nahi hoti

**Source L31:** exact_up mein result store karta hai: price_from_yield(bond, settlement, yield_rate + BP, frequency=frequency, compounding=compounding, basis=basis).dirty aur price.dirty par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L32:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'yield_rate', 'frequency', 'compounding', 'basis', 'dirty_value', 'clean_value', 'accrued', 'pv_weighted_time_years', 'macaulay_duration_years', 'modified_duration', 'convexity', 'delta_per_decimal_yield', 'gamma_per_decimal_yield_squared', 'dv01', 'pv01_signed', 'dv01_per_100', 'exact_up_1bp_pnl', 'finite_difference', 'dv01_fd_error', 'convexity_fd_error', 'convention'

**Source L33:** literal value 'dirty_value' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L34:** literal value 'pv_weighted_time_years' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L35:** compounding == 'periodic' true ho toh weighted_time, otherwise None choose karta hai; previous multiline statement ka continued part

**Source L36:** literal value 'modified_duration' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L37:** literal value 'gamma_per_decimal_yield_squared' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L38:** -delta * BP / bond.face aur 100 par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L39:** literal value 'finite_difference' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L40:** fd['dv01'] aur delta * BP par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L41:** fd['gamma_per_decimal_rate_squared'] / price.dirty aur convexity par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L42:** literal value 'Dirty-PV denominator. DV01=-dPV/dy*1bp; signed PV01=dPV/dy*1bp. Cash flows and accrued interest frozen.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

### central_risk

> Algorithm ko samjho: Base P(0), up P(h), down P(-h) evaluate. Delta=(up-down)/(2h), gamma=(up-2base+down)/h^2. h is bump_bps*.0001; DV01=-delta*.0001. Finite result and bump checks numerical misuse reject karte hain.

Source: [src/fi_platform/risk/shocks.py#L57](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/risk/shocks.py#L57). Exact source lines 57-70.

```python
0057 | def central_risk(value,bump_bps: float=1.) -> dict:
0058 |     """value accepts a rate shift in DECIMAL units, not basis points."""
0059 |     if not isfinite(bump_bps) or bump_bps<=0:raise ValueError('Bump must be positive and finite')
0060 |     h=bump_bps*BP
0061 |     if h==0 or h*h==0 or not isfinite(h*h):raise ValueError('Bump is numerically unsupported')
0062 |     base,up,down=map(float,(value(0.),value(h),value(-h)))
0063 |     if not all(isfinite(x) for x in (base,up,down)):raise ValueError('Nonfinite bumped valuation')
0064 |     delta=(up-down)/(2*h)
0065 |     gamma=(up+down-2*base)/(h*h)
0066 |     if not all(isfinite(x) for x in (delta,gamma)):raise ValueError('Bump is numerically unsupported')
0067 |     return {'bump_bps':bump_bps,'base_value':base,'up_value':up,'down_value':down,
0068 |         'delta_per_decimal_rate':delta,'gamma_per_decimal_rate_squared':gamma,
0069 |         'dv01':-delta*BP,'pv01_signed':delta*BP,
0070 |         'up_bump_pnl':up-base,'down_bump_pnl':down-base}
```

**Source L57:** Function central_risk(value, bump_bps: float=1.0) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L58:** literal value 'value accepts a rate shift in DECIMAL units, not basis points.' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L59:** Condition not isfinite(bump_bps) or bump_bps <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Bump must be positive and finite') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L60:** h mein result store karta hai: bump_bps aur BP par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L61:** Condition h == 0 or h * h == 0 or (not isfinite(h * h)) true ho toh indented branch execute; otherwise else/next statement; ValueError('Bump is numerically unsupported') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L62:** (base, up, down) mein result store karta hai: map ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L63:** Condition not all((isfinite(x) for x in (base, up, down))) true ho toh indented branch execute; otherwise else/next statement; ValueError('Nonfinite bumped valuation') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L64:** delta mein result store karta hai: up - down aur 2 * h par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L65:** gamma mein result store karta hai: up + down - 2 * base aur h * h par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L66:** Condition not all((isfinite(x) for x in (delta, gamma))) true ho toh indented branch execute; otherwise else/next statement; ValueError('Bump is numerically unsupported') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L67:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'bump_bps', 'base_value', 'up_value', 'down_value', 'delta_per_decimal_rate', 'gamma_per_decimal_rate_squared', 'dv01', 'pv01_signed', 'up_bump_pnl', 'down_bump_pnl'

**Source L68:** literal value 'gamma_per_decimal_rate_squared' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L69:** literal value 'pv01_signed' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L70:** literal value 'down_bump_pnl' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

### bond_curve_scenario

> Algorithm ko samjho: bp vector decimal convert; exact shocked curve repricing; linear delta dot moves; quadratic adds 0.5*moves^T*Hessian*moves. Exact minus approximate discrepancy output mein retained.

Source: [src/fi_platform/risk/bonds.py#L92](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/risk/bonds.py#L92). Exact source lines 92-101.

```python
0092 | def bond_curve_scenario(bond,settlement,curve,keys,shifts_bps):
0093 |     r=bond_curve_risk(bond,settlement,curve,keys=keys)
0094 |     base=price_bond(bond,settlement,curve).dirty
0095 |     bumped=price_bond(bond,settlement,shifted(curve,keys,shifts_bps)).dirty
0096 |     moves=np.asarray(shifts_bps)*BP
0097 |     linear=float(np.asarray(r['key_rate_delta'])@moves)
0098 |     quadratic=linear+.5*float(moves@np.asarray(r['key_rate_hessian'])@moves)
0099 |     return {'shifts_bps':list(map(float,shifts_bps)),'base_value':base,'shocked_value':bumped,
0100 |         'exact_pnl':bumped-base,'first_order_pnl':linear,'second_order_pnl':quadratic,
0101 |         'second_order_error':quadratic-(bumped-base)}
```

**Source L92:** Function bond_curve_scenario(bond, settlement, curve, keys, shifts_bps) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L93:** r mein result store karta hai: bond_curve_risk ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L94:** base mein result store karta hai: price_bond(bond, settlement, curve) ka attribute dirty read karta hai

**Source L95:** bumped mein result store karta hai: price_bond(bond, settlement, shifted(curve, keys, shifts_bps)) ka attribute dirty read karta hai

**Source L96:** moves mein result store karta hai: np.asarray(shifts_bps) aur BP par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L97:** linear mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L98:** quadratic mein result store karta hai: linear aur 0.5 * float(moves @ np.asarray(r['key_rate_hessian']) @ moves) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L99:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'shifts_bps', 'base_value', 'shocked_value', 'exact_pnl', 'first_order_pnl', 'second_order_pnl', 'second_order_error'

**Source L100:** literal value 'second_order_pnl' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L101:** quadratic aur bumped - base par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

### bond_curve_risk

> Algorithm ko samjho: Payment and settlement dates dono hat-shock weights carry karte hain. a_i=t_payment*w_payment-t_settlement*w_settlement; delta=-sum(PV_i*a_i); Hessian=sum(PV_i*a_i*a_i^T). This captures settlement discount denominator and cross-key risk.

Source: [src/fi_platform/risk/bonds.py#L56](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/risk/bonds.py#L56). Exact source lines 56-89.

```python
0056 | def bond_curve_risk(bond: Bond,settlement,curve: DatedCurve,*,keys=DEFAULT_KEYS,bump_bps=1.) -> dict:
0057 |     keys=keys_array(keys)
0058 |     # Validate all shock dimensions/horizon even for zero sensitivities.
0059 |     shifted(curve,keys,np.zeros(len(keys)))
0060 |     base=price_bond(bond,settlement,curve).dirty
0061 |     if not isfinite(base) or base<=0:raise ValueError('Bond risk needs a positive finite dirty value')
0062 |     flows=future_flows(bond,settlement)
0063 |     tp=np.array([(f.payment-curve.reference_date).days/365 for f in flows])
0064 |     ts=(settlement-curve.reference_date).days/365
0065 |     pv=np.array([f.amount*curve.relative_discount(settlement,f.payment) for f in flows])
0066 |     a=tp[:,None]*weights(tp,keys)-ts*weights(ts,keys)
0067 |     delta=-(pv@a)
0068 |     hessian=a.T@(pv[:,None]*a)
0069 |     if np.any(~np.isfinite(delta)) or np.any(~np.isfinite(hessian)):raise ValueError('Curve sensitivity outside supported numerical range')
0070 |     horizon=tp-ts
0071 |     parallel_delta=-float(pv@horizon)
0072 |     parallel_gamma=float(pv@(horizon*horizon))
0073 |     parallel_fd=central_risk(lambda x:price_bond(bond,settlement,shifted(curve,keys,np.full(len(keys),x/BP))).dirty,bump_bps)
0074 |     key_rows=[]
0075 |     for i,key in enumerate(keys):
0076 |         direction=np.eye(len(keys))[i]
0077 |         fd=central_risk(lambda x:price_bond(bond,settlement,shifted(curve,keys,direction*x/BP)).dirty,bump_bps)
0078 |         key_rows.append({'tenor_years':float(key),'key_rate_duration':float(-delta[i]/base),
0079 |             'dv01':float(-delta[i]*BP),'pv01_signed':float(delta[i]*BP),
0080 |             'finite_difference_dv01':fd['dv01'],'dv01_fd_error':float(fd['dv01']+delta[i]*BP)})
0081 |     return {'risk_factor':'additive continuous-zero rates; ACT/365F; no par-quote recalibration',
0082 |         'base_dirty_value':base,'key_tenors_years':keys.tolist(),'key_rates':key_rows,
0083 |         'parallel':{'duration_years':-parallel_delta/base,'convexity_years_squared':parallel_gamma/base,
0084 |             'dv01':-parallel_delta*BP,'pv01_signed':parallel_delta*BP,
0085 |             'delta_per_decimal_rate':parallel_delta,'gamma_per_decimal_rate_squared':parallel_gamma,
0086 |             'finite_difference':parallel_fd},
0087 |         'key_rate_delta':delta.tolist(),'key_rate_hessian':hessian.tolist(),
0088 |         'analytic_key_dv01_sum_error':float(sum(r['dv01'] for r in key_rows)+parallel_delta*BP),
0089 |         'endpoint_rule':'Flat shock before first/after last key; hat weights partition unity.'}
```

**Source L56:** Function bond_curve_risk(bond: Bond, settlement, curve: DatedCurve, *, keys=DEFAULT_KEYS, bump_bps=1.0) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L57:** keys mein result store karta hai: keys_array ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L58:** Comment: Validate all shock dimensions/horizon even for zero sensitivities.. Yeh explanation hai, executable statement nahi

**Source L59:** shifted ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L60:** base mein result store karta hai: price_bond(bond, settlement, curve) ka attribute dirty read karta hai

**Source L61:** Condition not isfinite(base) or base <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Bond risk needs a positive finite dirty value') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L62:** flows mein result store karta hai: future_flows ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L63:** tp mein result store karta hai: np.array: values ko numerical array banata hai

**Source L64:** ts mein result store karta hai: (settlement - curve.reference_date).days aur 365 par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L65:** pv mein result store karta hai: np.array: values ko numerical array banata hai

**Source L66:** a mein result store karta hai: tp[:, None] * weights(tp, keys) aur ts * weights(ts, keys) par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L67:** delta mein result store karta hai: -(pv @ a) unary operation; ~ boolean mask invert, - sign reverse, not logical negation hota hai

**Source L68:** hessian mein result store karta hai: a.T aur pv[:, None] * a par matrix/dot product operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L69:** Condition np.any(~np.isfinite(delta)) or np.any(~np.isfinite(hessian)) true ho toh indented branch execute; otherwise else/next statement; ValueError('Curve sensitivity outside supported numerical range') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L70:** horizon mein result store karta hai: tp aur ts par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L71:** parallel_delta mein result store karta hai: -float(pv @ horizon) unary operation; ~ boolean mask invert, - sign reverse, not logical negation hota hai

**Source L72:** parallel_gamma mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L73:** parallel_fd mein result store karta hai: central_risk ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L74:** key_rows mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L75:** Har enumerate(keys) item ko (i, key) assign karke indented body repeat karta hai

**Source L76:** direction mein result store karta hai: np.eye(len(keys)) se index/key/mask [i] select karta hai; parent object ko yahan change nahi karta

**Source L77:** fd mein result store karta hai: central_risk ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L78:** key_rows.append: one item list mein add karta hai

**Source L79:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L80:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L81:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'risk_factor', 'base_dirty_value', 'key_tenors_years', 'key_rates', 'parallel', 'key_rate_delta', 'key_rate_hessian', 'analytic_key_dv01_sum_error', 'endpoint_rule'

**Source L82:** literal value 'base_dirty_value' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L83:** Named fields ka dictionary banata hai: 'duration_years', 'convexity_years_squared', 'dv01', 'pv01_signed', 'delta_per_decimal_rate', 'gamma_per_decimal_rate_squared', 'finite_difference'; previous multiline statement ka continued part

**Source L84:** -parallel_delta aur BP par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L85:** literal value 'gamma_per_decimal_rate_squared' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L86:** literal value 'finite_difference' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L87:** literal value 'key_rate_hessian' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L88:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L89:** literal value 'Flat shock before first/after last key; hat weights partition unity.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

## 7. Interview questions aur suggested answers

### 1. DV01 aur exact 1bp loss equal?

First derivative local estimate hai. Exact repricing mein higher-order terms hain; definitions aur finite bump distinguish karunga.

### 2. Key-rate sum reconcile kyun?

Shock basis partition of unity hai. Analytical derivatives linear direction sum follow karte hain; finite bumps mein numerical/higher-order differences ho sakte hain.

### 3. Bond ka short key negative kyun aa sakta hai?

Settlement-date discount-ratio exposure bhi included hai. Har isolated zero-node sensitivity ka sign total parallel duration jaisa compulsory nahi.

### 4. Parallel hedge sufficient?

Nahi; curve twists, projection basis aur nonlinear exposures bach sakte hain. Key/channel view required hai.

### 5. Large shocks par kya use karoge?

Full repricing ko scenario answer; Taylor errors ko diagnostic. Small-shock accuracy se stress accuracy infer nahi karunga.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: DV01=436.235636, +25bp ka first-order yield loss?

Pehle khud solve karo. Checkpoint: -10,905.8909 currency. Notebook curve scenario se compare karte waqt risk factor difference yaad rakho.

### Exercise 2: Bump 10,5,1,0.1bp compare karo.

Pehle khud solve karo. Checkpoint: DV01 error initially falls; convexity tiny bumps par cancellation dikha sakti hai.

### Exercise 3: Portfolio position sign reverse karo.

Pehle khud solve karo. Checkpoint: Its PV and currency sensitivities sign flip; portfolio net risk reaggregate hoga.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 03_M4_Interest_Rate_Risk_Walkthrough.ipynb --minimum-plots 5 --output-dir .tmp/learning-rerun-m4
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/m4_interest_rate_risk.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m4_interest_rate_risk.md)

[artifacts/m4_risk/verification.json](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/m4_risk/verification.json)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
