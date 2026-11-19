# M2 | Par yields se research yield curves

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [01_M1_M2_Interactive_Walkthrough.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/01_M1_M2_Interactive_Walkthrough.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

M2 ka question hai: observed par quotes se har cash-flow maturity ka discount factor kaise mile? Ten observed maturities ke beech missing semiannual par nodes interpolate hote hain; phir coupon equations sequentially solve karke discount factors nikalte hain. Linear/cubic zero interpolation aur NS/NSS parametric fitting compare hote hain.

Low in-sample error akela model selection nahi hai. Forward shape, held-out 5Y quote, optimizer-start sensitivity aur parameter identification bhi review hote hain. Original combined notebook ka setup M1 ke saath shared hai; is separate M2 guide mein setup aur curve cells include hain.

## 2. Input se output tak flow

Selected date/version -> ten par quotes -> assumed coupon grid -> bootstrap D(t) -> linear/cubic or NS/NSS -> fit/holdout/shape/stability gates -> accepted research curve or explicit rejection.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### Discount factor

D(t) aaj ek unit future payment ki value multiplier hai. Continuous zero z(t)=-log(D(t))/t; is convention mein D(t)=exp(-z(t)*t).

### Bootstrap

Par equation 1 = c*sum(alpha_i*D_i)+D_T ko last unknown D_T ke liye solve karte hain. Prior coupon discount factors already available hone chahiye.

### Interpolation

Ten quotes se 61 nodes banna 61 observed instruments nahi hai. Inserted semiannual nodes modelling assumptions hain.

### NS/NSS

Beta loadings level/slope/curvature aur tau decay scales control karte hain. Flexible NSS weak identification aur alternate optimizer solutions ka risk badha sakta hai.

### Held-out

5Y quote ko bootstrap aur fit se pehle remove karte hain. Iska error cross-sectional interpolation assess karta hai; future-time forecast performance nahi.

### Scenario definition

Input par quotes shock karke curves refit karna directly zero nodes bump karne se different hai. Shock units aur recalibration convention specify karo.

## 4. Actual recorded results: kya conclude kar sakte hain

2025-12-31 saved fit: NS RMSE 3.772299 bp; NSS 2.823810 bp. LINEAR/CUBIC node RMSE approximately 1.59e-12 bp construction ki wajah se hai, universal superiority nahi.

Same date held-out 5Y errors: linear/cubic +1.5 bp, NS -2.449298 bp, NSS -1.136295 bp. Saved selected research method NS tha; NSS weak parameter identification ke liye review-required tha.

A hypothetical $100 payment in 10 years ka LINEAR PV 65.691015 tha; +25 bp input-par shock/refit ke baad 64.075758, loss 1.615257. Yeh coupon Treasury ka market quote nahi.

65-date saved study mein several models/dates review-required rahe. Closure review ne four problematic dates ka rejection retain kiya. Treasury benchmark clean price 99.781736 per 100 aur accrued 0.092720 per 1000 matching quote conventions par reconcile hote hain.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 4: 1. Project connect karo

Cell ka kaam / result ka meaning: Setup actual project copy import karta hai. Wrong installed package use hone se saved result aur recomputation mismatch ho sakte hain; package-root guard us confusion ko block karta hai. Plot style/table precision only presentation hain.

# Fixed Income Platform — M1/M2 Interactive Walkthrough

**Data dekho → calculation chalao → graph samjho → assumptions badal kar result compare karo.**

This notebook has executed tables and graphs saved inside it. Open and scroll to see them immediately.
To recalculate, select the project Python kernel and use **Restart Kernel → Run All**.
In VS Code, **Shift+Enter** runs one cell. The matching HTML is a reading copy; edit/run cells in this `.ipynb`.

**Learning route:** historical Treasury data → quality/coverage → four curve methods → fit/holdout →
rate-shock experiment → 65-date validation → actual Treasury auction benchmark.

Scope: public Treasury research data and synthetic par-coupon curves. Saved evidence is a historical
snapshot, not a live market screen. No data download, database write, Git push or scheduled-task change
is performed by these cells. The full general pricing/risk modules are later milestones.

## M1/M2 closure — latest status

**M1/M2 research scope complete hai.** Final SQL exercises PostgreSQL par verify
ho gaye hain; real historical data unchanged hai. [Complete checklist and review](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m1_m2_closure_2026-11-15.md).

Four dates (2015-12-31, 2022-06-30, 2022-09-30, 2022-12-30) ki detailed review
complete hai: **rejection retained**, no automatic fallback. Thresholds unchanged
hain. September 2022 NSS follow-up mein ~20 bp quote/solver sensitivity mili.
Research investigation complete hone ka matlab har curve approved hona nahi hai.

Neeche 65-date tables original study ko reproduce karte hain. Supplementary
[four-date findings CSV](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/m2_closure/curve_review/findings.csv) aur
[SQL verification](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/m2_closure/sql_verification.json) latest closure
evidence hain. General pricing engine M3 ka next kaam hai.


## 1. Project connect karo

Keep this notebook inside the supplied project folder. The code below finds `src/`, `data/` and
`artifacts/` beside it. It imports the same calculation functions tested in the project.
If you copied only the notebook somewhere else, set `PROJECT_ROOT` to the full project folder.

```python
001 | from pathlib import Path
002 | from datetime import date
003 | import sys, json, sqlite3, hashlib
004 | import numpy as np
005 | import pandas as pd
006 | import matplotlib.pyplot as plt
007 | from IPython.display import display, Markdown
008 | from sqlalchemy import create_engine
009 |
010 | PROJECT_ROOT = None  # Example: Path(r'C:\path\to\fixed-income-platform')
011 | candidates = [Path(PROJECT_ROOT)] if PROJECT_ROOT else [Path.cwd(), *Path.cwd().parents]
012 | ROOT = next((p.resolve() for p in candidates
013 |              if (p/'src/fi_platform').is_dir() and (p/'data/history/demo.db').is_file()), None)
014 | if ROOT is None:
015 |     raise FileNotFoundError('Full project folder nahi mila. Set PROJECT_ROOT to the extracted project directory.')
016 | sys.path.insert(0, str(ROOT/'src'))
017 | import fi_platform
018 | if not Path(fi_platform.__file__).resolve().is_relative_to(ROOT/'src'):
019 |     raise RuntimeError('Restart the kernel to load this project copy, then Run All.')
020 | from fi_platform.curves.service import load_curve_inputs, comparison
021 | from fi_platform.curves.calibration import bootstrap_par
022 | from fi_platform.curves.bonds import quote_price
023 |
024 | %matplotlib inline
025 | plt.rcParams.update({'figure.figsize': (11, 4), 'axes.grid': True, 'grid.alpha': 0.2,
026 |                      'axes.spines.top': False, 'axes.spines.right': False})
027 | pd.set_option('display.max_columns', 12)
028 | pd.set_option('display.max_rows', 20)
029 | pd.set_option('display.precision', 6)
030 | COLORS = {'linear': '#1874a5', 'cubic': '#b06010', 'ns': '#16816a', 'nss': '#7046ad'}
031 | def read_json(relative):
032 |     return json.loads((ROOT/relative).read_text(encoding='utf-8-sig'))
033 | display(Markdown(f'**Project ready.** Package `{fi_platform.__version__}`; calculations use the supplied source code.'))
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** datetime se date import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** sys, json, sqlite3, hashlib import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L004:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L005:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L006:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L007:** IPython.display se display, Markdown import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L008:** sqlalchemy se create_engine import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L010:** PROJECT_ROOT mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain

**L011:** candidates mein result store karta hai: PROJECT_ROOT true ho toh [Path(PROJECT_ROOT)], otherwise [Path.cwd(), *Path.cwd().parents] choose karta hai

**L012:** ROOT mein result store karta hai: next: generator ka pehla matching item leta hai; default na ho aur match absent ho toh StopIteration

**L013:** (p / 'src/fi_platform').is_dir() and (p / 'data/history/demo.db').is_file() logical conditions combine karta hai; and/or short-circuit scalar logic hai; previous multiline statement ka continued part

**L014:** Condition ROOT is None true ho toh indented branch execute; otherwise else/next statement

**L015:** FileNotFoundError('Full project folder nahi mila. Set PROJECT_ROOT to the extracted project directory.') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**L016:** sys.path.insert: specified index par item insert karta hai

**L017:** fi_platform import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L018:** Condition not Path(fi_platform.__file__).resolve().is_relative_to(ROOT / 'src') true ho toh indented branch execute; otherwise else/next statement

**L019:** RuntimeError('Restart the kernel to load this project copy, then Run All.') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**L020:** fi_platform.curves.service se load_curve_inputs, comparison import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L021:** fi_platform.curves.calibration se bootstrap_par import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L022:** fi_platform.curves.bonds se quote_price import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L024:** Jupyter magic: figures ko notebook ke andar render karne ka backend set karta hai

**L025:** plt.rcParams.update: named entries supplied values se update karta hai

**L026:** literal value 'axes.spines.right' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**L027:** pd.set_option: table display setting configure karta hai

**L028:** pd.set_option: table display setting configure karta hai

**L029:** pd.set_option: table display setting configure karta hai

**L030:** COLORS mein result store karta hai: Named fields ka dictionary banata hai: 'linear', 'cubic', 'ns', 'nss'

**L031:** Function read_json(relative) define karta hai; indented body abhi execute nahi, call par chalegi

**L032:** Caller ko return deta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L033:** display: already computed object ko notebook output mein render karta hai

Blank numbered lines above: readability only; no calculation or state change.

#### Saved notebook outputs (not recomputed by this PDF build)

**Project ready.** Package `0.4.0`; calculations use the supplied source code.

> Interpretation / interview mein bolne layak: Setup actual project copy import karta hai. Wrong installed package use hone se saved result aur recomputation mismatch ho sakte hain; package-root guard us confusion ko block karta hai. Plot style/table precision only presentation hain.

### Cell 6: 2. Tumhare controls

Cell ka kaam / result ka meaning: Date and shock controls later fresh calculations ko affect karte hain. Saved 65-date study and fixed Treasury benchmark in controls se automatically change nahi hote.

## 2. Tumhare controls

Change the date or shock below and **Run All**. Use a published day between 2010 and 2025.
Start with `2025-12-31`, then try `2020-03-16` or `2022-12-30`.

**1 basis point (bp) = 0.01 percentage point = 0.0001 in decimal rates.**
`25` means +0.25 percentage point; it does not mean +25%.
`None` shocks every quoted tenor; `10.0` shocks only the 10Y input quote.

```python
001 | SELECTED_DATE = '2025-12-31'
002 | SHOCK_BPS = 25.0
003 | SHOCK_TENOR_YEARS = None  # None = parallel; or one input tenor, e.g. 10.0
```

#### Line-by-line explanation

**L001:** SELECTED_DATE mein result store karta hai: literal value '2025-12-31' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** SHOCK_BPS mein result store karta hai: literal value 25.0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L003:** SHOCK_TENOR_YEARS mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain

#### Saved notebook outputs (not recomputed by this PDF build)

Is cell ka saved visible output nahi; imports/controls/variables later cells ko state supply karte hain. No output does not mean no execution.

> Interpretation / interview mein bolne layak: Date and shock controls later fresh calculations ko affect karte hain. Saved 65-date study and fixed Treasury benchmark in controls se automatically change nahi hote.

### Cell 14: 5. Ek date ke actual inputs database se lo

Cell ka kaam / result ka meaning: Read-only SQLite URI prevents accidental writes. load_curve_inputs chosen version/tenors/quality checks karta hai; invalid date par output manufacture nahi hota. This shared cell M1 input lineage aur M2 calibration handoff hai.

## 5. Ek date ke actual inputs database se lo

The database is opened **read-only**. The existing service checks the selected year/version,
all ten required tenors, units and quality status. A holiday or unusable day is rejected explicitly.

```python
001 | selected_day = date.fromisoformat(SELECTED_DATE)
002 | valid_dates = set(history.loc[history['quality_status'].eq('valid'), 'observed_on'].dt.date)
003 | if selected_day not in valid_dates:
004 |     raise ValueError('Choose a published date in 2010–2025; try 2025-12-31 or 2020-03-16.')
005 | replay = read_json('artifacts/history_audit/replay_verification.json')
006 | selection_path = ROOT/replay['history_report'].replace('\\', '/')
007 | database_uri = (ROOT/'data/history/demo.db').resolve().as_uri() + '?mode=ro'
008 | engine = create_engine('sqlite://', creator=lambda: sqlite3.connect(database_uri, uri=True))
009 | try:
010 |     inputs = load_curve_inputs(engine, selection_path, selected_day)
011 | finally:
012 |     engine.dispose()
013 | times, rates = np.array(inputs['times']), np.array(inputs['par_rates'])
014 | input_table = pd.DataFrame({'Maturity (years)': times, 'Par yield (%)': rates*100})
015 | display(input_table)
016 | print('Date:', inputs['date'])
017 | print('Dataset ID:', inputs['dataset_id'])
018 | fig, ax = plt.subplots()
019 | ax.plot(times, rates*100, 'o-', color='#1874a5')
020 | ax.set(title=f'Observed par-yield inputs | {SELECTED_DATE}', xlabel='Maturity (years)', ylabel='Par yield (%)')
021 | plt.show()
```

#### Line-by-line explanation

**L001:** selected_day mein result store karta hai: date.fromisoformat: ISO YYYY-MM-DD string ko date object mein parse karta hai

**L002:** valid_dates mein result store karta hai: set: unique values ka set banata hai

**L003:** Condition selected_day not in valid_dates true ho toh indented branch execute; otherwise else/next statement

**L004:** ValueError('Choose a published date in 2010–2025; try 2025-12-31 or 2020-03-16.') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**L005:** replay mein result store karta hai: read_json: project-relative saved JSON evidence read/decode karta hai

**L006:** selection_path mein result store karta hai: ROOT aur replay['history_report'].replace('\\', '/') par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L007:** database_uri mein result store karta hai: (ROOT / 'data/history/demo.db').resolve().as_uri() aur '?mode=ro' par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L008:** engine mein result store karta hai: create_engine ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L009:** Potentially failing work ko exception-handling block mein start karta hai

**L010:** inputs mein result store karta hai: load_curve_inputs: selected historical version, quality aur ten tenors validate karke dated par inputs load karta hai

**L011:** Success ya failure dono par cleanup body execute hogi

**L012:** engine.dispose: SQL engine connection resources release karta hai

**L013:** (times, rates) mein result store karta hai: Ordered values/grouping (np.array(inputs['times']), np.array(inputs['par_rates'])) construct karta hai

**L014:** input_table mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L015:** display: already computed object ko notebook output mein render karta hai

**L016:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L017:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L018:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L019:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L020:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L021:** plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
   Maturity (years)  Par yield (%)
0              0.25           3.67
1              0.50           3.59
2              1.00           3.48
3              2.00           3.47
4              3.00           3.55
5              5.00           3.73
6              7.00           3.94
7             10.00           4.18
8             20.00           4.79
9             30.00           4.84
```

```text
Date: 2025-12-31
Dataset ID: 4315ec17009d3c852855a5fbb0937a67ccaf8fe60e545ab5591c735541d3897a
```

![M2 / cell14 / original saved PNG](assets/01_M1_M2_Interactive_Walkthrough_cell14_output02.png)

> Interpretation / interview mein bolne layak: Read-only SQLite URI prevents accidental writes. load_curve_inputs chosen version/tenors/quality checks karta hai; invalid date par output manufacture nahi hota. This shared cell M1 input lineage aur M2 calibration handoff hai.

### Cell 16: 6. Bootstrap — par quotes se discount factors

Cell ka kaam / result ka meaning: Ten real quotes 61 discount nodes mein map hoti hain because semiannual gaps conventionally filled hain. Node count extra observed market information nahi. D(0.25) near.990908 makes short cash flow near par.

## 6. Bootstrap — par quotes se discount factors

`bootstrap_par` fills missing semiannual par maturities by linear interpolation, then solves
idealised coupon cashflows sequentially. Those filled maturities are **assumptions**, not additional
observed quotes. The 3M input is treated as a separate short instrument.

`DF(t)` tells us today's value of one unit paid at time `t`, under the curve's assumptions.
The continuous zero rate is `z(t) = -log(DF(t)) / t`.

```python
001 | boot = bootstrap_par(times, rates)
002 | bootstrap_table = pd.DataFrame({'Maturity (years)': boot.times, 'Discount factor': boot.discounts,
003 |                                'Continuous zero (%)': -np.log(boot.discounts)/boot.times*100})
004 | display(bootstrap_table.head(12))
005 | print(f'{len(times)} observed quotes -> {len(boot.times)} discount nodes under the documented gap-fill convention.')
```

#### Line-by-line explanation

**L001:** boot mein result store karta hai: bootstrap_par: assumed coupon grid par sequential par equations se discount factors nikalta hai

**L002:** bootstrap_table mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L003:** -np.log(boot.discounts) / boot.times aur 100 par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**L004:** display: already computed object ko notebook output mein render karta hai

**L005:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
    Maturity (years)  Discount factor  Continuous zero (%)
0               0.25         0.990908             3.653266
1               0.50         0.982367             3.558160
2               1.00         0.966097             3.449131
3               1.50         0.949645             3.444444
4               2.00         0.933521             3.439579
5               2.50         0.916667             3.480424
6               3.00         0.899747             3.521381
7               3.50         0.882611             3.567720
8               4.00         0.865392             3.614319
9               4.50         0.848102             3.661220
10              5.00         0.830753             3.708454
11              5.50         0.812995             3.764185
```

```text
10 observed quotes -> 61 discount nodes under the documented gap-fill convention.
```

> Interpretation / interview mein bolne layak: Ten real quotes 61 discount nodes mein map hoti hain because semiannual gaps conventionally filled hain. Node count extra observed market information nahi. D(0.25) near.990908 makes short cash flow near par.

### Cell 18: 7. Four models fit karo

Cell ka kaam / result ka meaning: Fit RMSE and parameter diagnostics jointly read karo. NSS smaller fit error ke saath weak identification dikhata hai; optimizer parameter table stability evidence ka substitute nahi.

## 7. Four models fit karo

- **LINEAR / CUBIC:** interpolation of bootstrapped continuous zero rates.
- **NS / NSS:** parsimonious parameterised curves fitted to the original par quotes.

RMSE is a fitting error in bp. Near-zero LINEAR/CUBIC error at supplied quote nodes follows
construction; it does not establish better predictions or more realistic forwards.

```python
001 | curves, diagnostics = comparison(times, rates)
002 | fit_table = pd.DataFrame([{'Method': m.upper(), 'RMSE (bp)': d['rmse_bps'],
003 |                           'Max error (bp)': d['max_abs_error_bps'],
004 |                           'Parameter at bound': d.get('parameter_at_bound', False),
005 |                           'Weak identification': d.get('weak_identification_warning', False)}
006 |                          for m, d in diagnostics.items()]).set_index('Method')
007 | display(fit_table)
008 | parameter_rows = [{'Method': m.upper(), 'Parameter': name, 'Value': value,
009 |                    'Unit': 'years' if name.startswith('tau') else 'decimal rate'}
010 |                   for m in ['ns', 'nss'] for name, value in
011 |                   zip(diagnostics[m]['parameter_order'], diagnostics[m]['parameters'])]
012 | display(pd.DataFrame(parameter_rows))
```

#### Line-by-line explanation

**L001:** (curves, diagnostics) mein result store karta hai: comparison: linear/cubic/NS/NSS curves aur fit diagnostics calculate karta hai

**L002:** fit_table mein result store karta hai: pd.DataFrame([{'Method': m.upper(), 'RMSE (bp)': d['rmse_bps'], 'Max error (bp)': d['max_abs_error_bps'], 'Parameter at bound': d.get('parameter_at_bound', False), 'Weak identification': d.get('weak_identification_warning', False)} for m, d in diagnostics.items()]).set_index: chosen column ko row index banata hai

**L003:** d se index/key/mask ['max_abs_error_bps'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L004:** d.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai; previous multiline statement ka continued part

**L005:** d.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai; previous multiline statement ka continued part

**L006:** diagnostics.items: mapping ke key/value pairs iterate karta hai; previous multiline statement ka continued part

**L007:** display: already computed object ko notebook output mein render karta hai

**L008:** parameter_rows mein result store karta hai: Comprehension: m ko ['ns', 'nss'] se iterate; (name, value) ko zip(diagnostics[m]['parameter_order'], diagnostics[m]['parameters']) se iterate; har retained item se {'Method': m.upper(), 'Parameter': name, 'Value': value, 'Unit': 'years' if name.startswith('tau') else 'decimal rate'} banata hai

**L009:** name.startswith('tau') true ho toh 'years', otherwise 'decimal rate' choose karta hai; previous multiline statement ka continued part

**L010:** Ordered values/grouping ['ns', 'nss'] construct karta hai; previous multiline statement ka continued part

**L011:** zip: corresponding items ko pair karta hai; shortest input par rukta hai; previous multiline statement ka continued part

**L012:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
           RMSE (bp)  Max error (bp)  Parameter at bound  Weak identification
Method
NS      3.772299e+00    7.249306e+00               False                False
NSS     2.823810e+00    5.744471e+00               False                 True
LINEAR  1.593681e-12    4.579670e-12               False                False
CUBIC   1.593681e-12    4.579670e-12               False                False
```

```text
  Method Parameter         Value          Unit
0     NS     beta0  5.561718e-02  decimal rate
1     NS     beta1 -1.872867e-02  decimal rate
2     NS     beta2 -3.453063e-02  decimal rate
3     NS      tau1  2.643487e+00         years
4    NSS     beta0  2.494995e-02  decimal rate
5    NSS     beta1  1.242811e-02  decimal rate
6    NSS     beta2 -5.504563e-08  decimal rate
7    NSS     beta3  8.467506e-02  decimal rate
8    NSS      tau1  9.004468e-01         years
9    NSS      tau2  1.783213e+01         years
```

> Interpretation / interview mein bolne layak: Fit RMSE and parameter diagnostics jointly read karo. NSS smaller fit error ke saath weak identification dikhata hai; optimizer parameter table stability evidence ka substitute nahi.

### Cell 20: 8. Chaar graph ek saath

Cell ka kaam / result ka meaning: Four panels same curve ke par/zero/discount/forward views hain. Smooth zero curve visually plausible ho sakti hai while derivatives/forward rough; four panels is distinction ko expose karte hain.

## 8. Chaar graph ek saath

**Par yield:** coupon rate that makes a synthetic bond worth par. **Zero rate:** rate for one
future payment. **Discount factor:** present-value multiplier. **3M forward:** implied rate over
a future three-month interval; it is not a prediction of realised future rates.

The plots start at the first observed maturity (3M). Diagnostics also check the unobserved 0–3M
anchor region. Forwards can reveal roughness that is hard to notice in the yield curves.

```python
001 | grid = np.linspace(0.25, 30, 241)
002 | forward_starts = grid[grid <= 29.75]
003 | fig, axes = plt.subplots(2, 2, figsize=(13, 8), constrained_layout=True)
004 | for m, curve in curves.items():
005 |     label, color = m.upper(), COLORS[m]
006 |     axes[0, 0].plot(grid, [curve.par_yield(float(t))*100 for t in grid], label=label, color=color)
007 |     axes[0, 1].plot(grid, curve.zero_rate(grid)*100, label=label, color=color)
008 |     axes[1, 0].plot(grid, curve.discount(grid), label=label, color=color)
009 |     axes[1, 1].plot(forward_starts, curve.forward_rate(forward_starts, forward_starts+0.25)*100,
010 |                     label=label, color=color)
011 | axes[0, 0].scatter(times, rates*100, c='#1e293b', s=22, label='Observed par quotes', zorder=4)
012 | for ax, title, unit in zip(axes.flat,
013 |                          ['Par yield', 'Continuous zero rate', 'Discount factor', '3M continuous forward'],
014 |                          ['Yield (%)', 'Zero rate (%)', 'Discount factor', 'Forward (%)']):
015 |     ax.set(title=title, xlabel='Maturity / forward start (years)', ylabel=unit)
016 |     ax.legend(fontsize=8)
017 | fig.suptitle(f'Four research curves | {SELECTED_DATE} | synthetic coupon conventions')
018 | plt.show()
```

#### Line-by-line explanation

**L001:** grid mein result store karta hai: np.linspace: start se end tak evenly spaced experiment grid banata hai

**L002:** forward_starts mein result store karta hai: grid se index/key/mask [grid <= 29.75] select karta hai; parent object ko yahan change nahi karta

**L003:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** Har curves.items() item ko (m, curve) assign karke indented body repeat karta hai

**L005:** (label, color) mein result store karta hai: Ordered values/grouping (m.upper(), COLORS[m]) construct karta hai

**L006:** axes[0, 0].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L007:** axes[0, 1].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L008:** axes[1, 0].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L009:** axes[1, 1].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L010:** Argument label: existing variable label ki value reuse karta hai; new model fitting imply nahi hoti; Argument color: existing variable color ki value reuse karta hai; new model fitting imply nahi hoti

**L011:** axes[0, 0].scatter: paired values ke points draw karta hai

**L012:** Har zip(axes.flat, ['Par yield', 'Continuous zero rate', 'Discount factor', '3M continuous forward'], ['Yield (%)', 'Zero rate (%)', 'Discount factor', 'Forward (%)']) item ko (ax, title, unit) assign karke indented body repeat karta hai

**L013:** Ordered values/grouping ['Par yield', 'Continuous zero rate', 'Discount factor', '3M continuous forward'] construct karta hai; previous multiline statement ka continued part

**L014:** Ordered values/grouping ['Yield (%)', 'Zero rate (%)', 'Discount factor', 'Forward (%)'] construct karta hai; previous multiline statement ka continued part

**L015:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L016:** ax.legend: series labels show karta hai

**L017:** fig.suptitle: whole figure title set karta hai

**L018:** plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M2 / cell20 / original saved PNG](assets/01_M1_M2_Interactive_Walkthrough_cell20_output00.png)

> Interpretation / interview mein bolne layak: Four panels same curve ke par/zero/discount/forward views hain. Smooth zero curve visually plausible ho sakti hai while derivatives/forward rough; four panels is distinction ko expose karte hain.

### Cell 22: 9. Numerical results bhi dekho

Cell ka kaam / result ka meaning: 100*D(10) single zero payoff PV hai. LINEAR65.691015 versusNS65.282667 methodology sensitivity hai; coupon-bearing Treasury market price comparison nahi.

## 9. Numerical results bhi dekho

The final column values a **hypothetical single $100 payment in 10 years**: `PV = 100 × DF(10)`.
It is not the price of a coupon-paying Treasury note. This connects the plotted discount factor
to a concrete amount without changing instrument conventions.

```python
001 | node_rows = []
002 | for m, curve in curves.items():
003 |     for t in [0.25, 1.0, 5.0, 10.0, 30.0]:
004 |         node_rows.append({'Method': m.upper(), 'Maturity (years)': t, 'DF': curve.discount(t),
005 |                           'Zero (%)': curve.zero_rate(t)*100, 'Par (%)': curve.par_yield(t)*100})
006 | display(pd.DataFrame(node_rows))
007 | display(pd.DataFrame([{'Method': m.upper(), 'PV of $100 paid in 10 years': 100*c.discount(10)}
008 |                       for m, c in curves.items()]).set_index('Method'))
```

#### Line-by-line explanation

**L001:** node_rows mein result store karta hai: Ordered values/grouping [] construct karta hai

**L002:** Har curves.items() item ko (m, curve) assign karke indented body repeat karta hai

**L003:** Har [0.25, 1.0, 5.0, 10.0, 30.0] item ko t assign karke indented body repeat karta hai

**L004:** node_rows.append: one item list mein add karta hai

**L005:** curve.zero_rate(t) aur 100 par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**L006:** display: already computed object ko notebook output mein render karta hai

**L007:** display: already computed object ko notebook output mein render karta hai

**L008:** curves.items: mapping ke key/value pairs iterate karta hai; previous multiline statement ka continued part

#### Saved notebook outputs (not recomputed by this PDF build)

```text
    Method  Maturity (years)        DF  Zero (%)   Par (%)
0   LINEAR              0.25  0.990908  3.653266  3.670000
1   LINEAR              1.00  0.966097  3.449131  3.480000
2   LINEAR              5.00  0.830753  3.708454  3.730000
3   LINEAR             10.00  0.656910  4.202080  4.180000
4   LINEAR             30.00  0.222607  5.007825  4.840000
5    CUBIC              0.25  0.990908  3.653266  3.670000
6    CUBIC              1.00  0.966097  3.449131  3.480000
7    CUBIC              5.00  0.830753  3.708454  3.730000
8    CUBIC             10.00  0.656910  4.202080  4.180000
9    CUBIC             30.00  0.222607  5.007825  4.840000
10      NS              0.25  0.990988  3.621341  3.637783
11      NS              1.00  0.965675  3.492752  3.524089
12      NS              5.00  0.831454  3.691598  3.712530
13      NS             10.00  0.652827  4.264436  4.232639
14      NS             30.00  0.217026  5.092463  4.881227
15     NSS              0.25  0.990944  3.639000  3.655603
16     NSS              1.00  0.965854  3.474211  3.505366
17     NSS              5.00  0.830903  3.704837  3.725152
18     NSS             10.00  0.653428  4.255227  4.225405
19     NSS             30.00  0.219467  5.055177  4.868451
```

```text
        PV of $100 paid in 10 years
Method
LINEAR                    65.691015
CUBIC                     65.691015
NS                        65.282667
NSS                       65.342815
```

> Interpretation / interview mein bolne layak: 100*D(10) single zero payoff PV hai. LINEAR65.691015 versusNS65.282667 methodology sensitivity hai; coupon-bearing Treasury market price comparison nahi.

### Cell 24: 10. Held-out test — 5Y quote pehle hatao

Cell ka kaam / result ka meaning: 5Y quote removal model construction se pehle hoti hai. Linear/cubic+1.5bp andNS-2.449298bp signed errors; abs error magnitude compare karo. Future forecast claim allowed nahi.

## 10. Held-out test — 5Y quote pehle hatao

Remove 5Y **before** interpolation, bootstrapping and calibration; then predict that removed quote.
This tests cross-sectional interpolation. It does not test next-day forecasting.
LINEAR/CUBIC share the same filled 5Y par node, so their held-out results can be identical.

```python
001 | keep = times != 5.0
002 | held_curves, _ = comparison(times[keep], rates[keep])
003 | observed_5y = float(rates[~keep][0])
004 | held_table = pd.DataFrame([{'Method': m.upper(), 'Observed 5Y (%)': observed_5y*100,
005 |                            'Held-out estimate (%)': c.par_yield(5.0)*100,
006 |                            'Error (bp)': (c.par_yield(5.0)-observed_5y)*10000}
007 |                           for m, c in held_curves.items()]).set_index('Method')
008 | display(held_table)
009 | fig, ax = plt.subplots(figsize=(9, 3.5))
010 | ax.bar(held_table.index, held_table['Error (bp)'], color=[COLORS[m.lower()] for m in held_table.index])
011 | ax.axhline(0, color='black', linewidth=0.8)
012 | ax.set(title=f'Held-out 5Y error | {SELECTED_DATE}', ylabel='Model minus observed (bp)')
013 | plt.show()
```

#### Line-by-line explanation

**L001:** keep mein result store karta hai: Comparison times != 5.0 ka boolean/mask result calculate karta hai

**L002:** (held_curves, _) mein result store karta hai: comparison: linear/cubic/NS/NSS curves aur fit diagnostics calculate karta hai

**L003:** observed_5y mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**L004:** held_table mein result store karta hai: pd.DataFrame([{'Method': m.upper(), 'Observed 5Y (%)': observed_5y * 100, 'Held-out estimate (%)': c.par_yield(5.0) * 100, 'Error (bp)': (c.par_yield(5.0) - observed_5y) * 10000} for m, c in held_curves.items()]).set_index: chosen column ko row index banata hai

**L005:** literal value 'Held-out estimate (%)' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**L006:** c.par_yield(5.0) - observed_5y aur 10000 par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**L007:** held_curves.items: mapping ke key/value pairs iterate karta hai; previous multiline statement ka continued part

**L008:** display: already computed object ko notebook output mein render karta hai

**L009:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L010:** ax.bar: categorical/numeric heights ka vertical bar chart banata hai

**L011:** ax.axhline: horizontal benchmark/threshold line draw karta hai

**L012:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L013:** plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
        Observed 5Y (%)  Held-out estimate (%)  Error (bp)
Method
LINEAR             3.73               3.745000    1.500000
CUBIC              3.73               3.745000    1.500000
NS                 3.73               3.705507   -2.449298
NSS                3.73               3.718637   -1.136295
```

![M2 / cell24 / original saved PNG](assets/01_M1_M2_Interactive_Walkthrough_cell24_output01.png)

> Interpretation / interview mein bolne layak: 5Y quote removal model construction se pehle hoti hai. Linear/cubic+1.5bp andNS-2.449298bp signed errors; abs error magnitude compare karo. Future forecast claim allowed nahi.

### Cell 26: 11. Experiment — rates ko shock do

Cell ka kaam / result ka meaning: Input par shock converted by/10000 and all curves refitted. +25bp rates par positive future payment PV falls; zero shift need not be 25bp everywhere. Chosen shock controls only this fresh scenario.

## 11. Experiment — rates ko shock do

Here `SHOCK_BPS` changes the **input par quotes** and recalibrates all four curves. This is a
controlled scenario, not an observed market move. A par-quote shift need not produce an identical
zero-rate shift at every maturity. Try `+25`, `-25`, or a 10Y-only shock using the controls above.

```python
001 | if not np.isfinite(SHOCK_BPS) or abs(SHOCK_BPS) > 1000:
002 |     raise ValueError('Use a finite research shock between -1000 and +1000 bp.')
003 | mask = np.ones(len(times), dtype=bool) if SHOCK_TENOR_YEARS is None else np.isclose(times, SHOCK_TENOR_YEARS)
004 | if not mask.any():
005 |     raise ValueError('SHOCK_TENOR_YEARS must match an observed maturity, or use None.')
006 | shocked_rates = rates + mask*SHOCK_BPS/10000
007 | shocked_curves, shocked_diagnostics = comparison(times, shocked_rates)
008 | shock_label = 'all quoted maturities' if SHOCK_TENOR_YEARS is None else f'{SHOCK_TENOR_YEARS:g}Y quote only'
009 | fig, axes = plt.subplots(1, 2, figsize=(13, 4), constrained_layout=True)
010 | for m, base in curves.items():
011 |     shocked = shocked_curves[m]
012 |     axes[0].plot(grid, (shocked.zero_rate(grid)-base.zero_rate(grid))*10000, label=m.upper(), color=COLORS[m])
013 |     axes[1].plot(grid, (shocked.discount(grid)-base.discount(grid))*100, label=m.upper(), color=COLORS[m])
014 | axes[0].set(title='Recalibrated zero-rate change', xlabel='Maturity (years)', ylabel='Change (bp)')
015 | axes[1].set(title='PV change for a hypothetical $100 payment', xlabel='Payment time (years)', ylabel='Change in PV ($)')
016 | for ax in axes: ax.axhline(0, color='black', linewidth=0.8); ax.legend()
017 | fig.suptitle(f'Scenario: {SHOCK_BPS:+g} bp to {shock_label} | {SELECTED_DATE}')
018 | plt.show()
019 | display(pd.DataFrame([{'Method': m.upper(), 'Base 10Y PV ($)': 100*curves[m].discount(10),
020 |                        'Shocked 10Y PV ($)': 100*shocked_curves[m].discount(10),
021 |                        'PV change ($)': 100*(shocked_curves[m].discount(10)-curves[m].discount(10)),
022 |                        'Scenario fit RMSE (bp)': shocked_diagnostics[m]['rmse_bps']}
023 |                       for m in curves]).set_index('Method'))
```

#### Line-by-line explanation

**L001:** Condition not np.isfinite(SHOCK_BPS) or abs(SHOCK_BPS) > 1000 true ho toh indented branch execute; otherwise else/next statement

**L002:** ValueError('Use a finite research shock between -1000 and +1000 bp.') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**L003:** mask mein result store karta hai: SHOCK_TENOR_YEARS is None true ho toh np.ones(len(times), dtype=bool), otherwise np.isclose(times, SHOCK_TENOR_YEARS) choose karta hai

**L004:** Condition not mask.any() true ho toh indented branch execute; otherwise else/next statement

**L005:** ValueError('SHOCK_TENOR_YEARS must match an observed maturity, or use None.') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**L006:** shocked_rates mein result store karta hai: rates aur mask * SHOCK_BPS / 10000 par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L007:** (shocked_curves, shocked_diagnostics) mein result store karta hai: comparison: linear/cubic/NS/NSS curves aur fit diagnostics calculate karta hai

**L008:** shock_label mein result store karta hai: SHOCK_TENOR_YEARS is None true ho toh 'all quoted maturities', otherwise f'{SHOCK_TENOR_YEARS:g}Y quote only' choose karta hai

**L009:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L010:** Har curves.items() item ko (m, base) assign karke indented body repeat karta hai

**L011:** shocked mein result store karta hai: shocked_curves se index/key/mask [m] select karta hai; parent object ko yahan change nahi karta

**L012:** axes[0].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L013:** axes[1].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L014:** axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L015:** axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L016:** Har axes item ko ax assign karke indented body repeat karta hai; ax.axhline: horizontal benchmark/threshold line draw karta hai; ax.legend: series labels show karta hai

**L017:** fig.suptitle: whole figure title set karta hai

**L018:** plt.show: prepared figure notebook output mein display karta hai

**L019:** display: already computed object ko notebook output mein render karta hai

**L020:** 100 aur shocked_curves[m].discount(10) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**L021:** 100 aur shocked_curves[m].discount(10) - curves[m].discount(10) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**L022:** shocked_diagnostics[m] se index/key/mask ['rmse_bps'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L023:** literal value 'Method' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

#### Saved notebook outputs (not recomputed by this PDF build)

![M2 / cell26 / original saved PNG](assets/01_M1_M2_Interactive_Walkthrough_cell26_output00.png)

```text
        Base 10Y PV ($)  Shocked 10Y PV ($)  PV change ($)  \
Method
LINEAR        65.691015           64.075758      -1.615257
CUBIC         65.691015           64.075758      -1.615257
NS            65.282667           63.670475      -1.612193
NSS           65.342815           63.735335      -1.607480

        Scenario fit RMSE (bp)
Method
LINEAR            1.313084e-12
CUBIC             1.313084e-12
NS                3.782997e+00
NSS               2.851525e+00
```

> Interpretation / interview mein bolne layak: Input par shock converted by/10000 and all curves refitted. +25bp rates par positive future payment PV falls; zero shift need not be 25bp everywhere. Chosen shock controls only this fresh scenario.

### Cell 28: 12. Saved 65-date validation study

Cell ka kaam / result ka meaning: Read-only archived 65-date summaries compare holdout errors and gate decisions. Lower aggregate NSS error does not erase weak identification/rejected dates. NONE means no method accepted, not missing software.

## 12. Saved 65-date validation study

**This section reads saved study results; it does not silently rerun all 65 dates.** The study
covers 64 quarter ends in 2010–2025 plus 16 March 2020. Every date has a held-out 5Y check.
The three stress dates also have ±1bp quote shocks and alternative optimizer-start tests.

These fixed ±1bp tests are separate from the editable shock experiment above.

```python
001 | study = read_json('artifacts/completion/curves/summary.json')
002 | study_table = pd.DataFrame([{'Method': m.upper(), 'Held-out 5Y RMSE (bp)': d['held_out_5y_rmse_bps'],
003 |                             'Worst absolute error (bp)': d['held_out_5y_max_abs_bps'],
004 |                             'Research eligible dates': d['decision_counts'].get('research_eligible', 0),
005 |                             'Review-required dates': d['decision_counts'].get('review_required', 0)}
006 |                            for m, d in study['metrics'].items()]).set_index('Method')
007 | display(study_table)
008 | fig, axes = plt.subplots(1, 2, figsize=(13, 4), constrained_layout=True)
009 | axes[0].bar(study_table.index, study_table['Held-out 5Y RMSE (bp)'], color=[COLORS[m.lower()] for m in study_table.index])
010 | axes[0].set(title=f'Historical held-out error | {study["dates"]} dates', ylabel='RMSE (bp)')
011 | counts = study['selection_counts']
012 | axes[1].bar([m.upper() for m in counts], list(counts.values()), color='#384f70')
013 | axes[1].set(title='Selected research method; NONE = no method passes', ylabel='Dates')
014 | plt.show()
```

#### Line-by-line explanation

**L001:** study mein result store karta hai: read_json: project-relative saved JSON evidence read/decode karta hai

**L002:** study_table mein result store karta hai: pd.DataFrame([{'Method': m.upper(), 'Held-out 5Y RMSE (bp)': d['held_out_5y_rmse_bps'], 'Worst absolute error (bp)': d['held_out_5y_max_abs_bps'], 'Research eligible dates': d['decision_counts'].get('research_eligible', 0), 'Review-required dates': d['decision_counts'].get('review_required', 0)} for m, d in study['metrics'].items()]).set_index: chosen column ko row index banata hai

**L003:** d se index/key/mask ['held_out_5y_max_abs_bps'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L004:** d['decision_counts'].get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai; previous multiline statement ka continued part

**L005:** d['decision_counts'].get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai; previous multiline statement ka continued part

**L006:** study['metrics'].items: mapping ke key/value pairs iterate karta hai; previous multiline statement ka continued part

**L007:** display: already computed object ko notebook output mein render karta hai

**L008:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L009:** axes[0].bar: categorical/numeric heights ka vertical bar chart banata hai

**L010:** axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L011:** counts mein result store karta hai: study se index/key/mask ['selection_counts'] select karta hai; parent object ko yahan change nahi karta

**L012:** axes[1].bar: categorical/numeric heights ka vertical bar chart banata hai

**L013:** axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L014:** plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
        Held-out 5Y RMSE (bp)  Worst absolute error (bp)  \
Method
LINEAR               6.897603                  14.500000
CUBIC                6.897603                  14.500000
NS                   4.094756                  11.520552
NSS                  3.276970                  10.248396

        Research eligible dates  Review-required dates
Method
LINEAR                        3                     62
CUBIC                        58                      7
NS                           40                     25
NSS                          29                     36
```

![M2 / cell28 / original saved PNG](assets/01_M1_M2_Interactive_Walkthrough_cell28_output01.png)

> Interpretation / interview mein bolne layak: Read-only archived 65-date summaries compare holdout errors and gate decisions. Lower aggregate NSS error does not erase weak identification/rejected dates. NONE means no method accepted, not missing software.

### Cell 30: Stable quotes aur stable parameters alag cheezein hain

Cell ka kaam / result ka meaning: Quote sensitivity and solver-start sensitivity separate columns hain. Small input-price move can coexist with materially unstable parameter/curve solution; threshold crossing retain karna correct research behavior hai.

### Stable quotes aur stable parameters alag cheezein hain

A model may respond mildly to a quote bump yet move more when optimizer starting values change.
The archived NSS results illustrate this. A smaller fitting error alone does not settle model choice.

```python
001 | stress_rows = []
002 | for day in study['stress_dates']:
003 |     report = read_json(f'artifacts/completion/curves/{day}.json')
004 |     for m, s in report['sensitivity'].items():
005 |         stress_rows.append({'Date': day, 'Method': m.upper(),
006 |                             'Max zero move after 1bp quote shock (bp)': s['quote_zero_change_bps'],
007 |                             'Max zero move after solver changes (bp)': s['settings_zero_change_bps']})
008 | stress_table = pd.DataFrame(stress_rows)
009 | display(stress_table)
010 | fig, ax = plt.subplots(figsize=(10, 4))
011 | for m in ['NS', 'NSS']:
012 |     subset = stress_table.loc[stress_table['Method'].eq(m)]
013 |     ax.plot(subset['Date'], subset['Max zero move after solver changes (bp)'], 'o-', label=m, color=COLORS[m.lower()])
014 | ax.axhline(study['policy']['max_zero_change_solver_settings_bps'], linestyle='--', color='#b91c1c', label='Research review threshold')
015 | ax.set(title='Saved solver-start sensitivity', ylabel='Largest sampled zero-rate change (bp)')
016 | ax.legend()
017 | plt.show()
```

#### Line-by-line explanation

**L001:** stress_rows mein result store karta hai: Ordered values/grouping [] construct karta hai

**L002:** Har study['stress_dates'] item ko day assign karke indented body repeat karta hai

**L003:** report mein result store karta hai: read_json: project-relative saved JSON evidence read/decode karta hai

**L004:** Har report['sensitivity'].items() item ko (m, s) assign karke indented body repeat karta hai

**L005:** stress_rows.append: one item list mein add karta hai

**L006:** literal value 'Max zero move after 1bp quote shock (bp)' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**L007:** literal value 'Max zero move after solver changes (bp)' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**L008:** stress_table mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L009:** display: already computed object ko notebook output mein render karta hai

**L010:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L011:** Har ['NS', 'NSS'] item ko m assign karke indented body repeat karta hai

**L012:** subset mein result store karta hai: stress_table.loc se index/key/mask [stress_table['Method'].eq(m)] select karta hai; parent object ko yahan change nahi karta

**L013:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L014:** ax.axhline: horizontal benchmark/threshold line draw karta hai

**L015:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L016:** ax.legend: series labels show karta hai

**L017:** plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
          Date  Method  Max zero move after 1bp quote shock (bp)  \
0   2020-03-16  LINEAR                                  1.046103
1   2020-03-16   CUBIC                                  1.046103
2   2020-03-16      NS                                  1.042631
3   2020-03-16     NSS                                  2.165657
4   2022-12-30  LINEAR                                  1.126497
5   2022-12-30   CUBIC                                  1.126497
6   2022-12-30      NS                                  0.988903
7   2022-12-30     NSS                                  0.988627
8   2025-12-31  LINEAR                                  1.169142
9   2025-12-31   CUBIC                                  1.169142
10  2025-12-31      NS                                  1.045014
11  2025-12-31     NSS                                  1.054269

    Max zero move after solver changes (bp)
0                                  0.000000
1                                  0.000000
2                                  0.000001
3                                  1.648126
4                                  0.000000
5                                  0.000000
6                                  0.000029
7                                  7.676636
8                                  0.000000
9                                  0.000000
10                                 0.000005
11                                 0.000031
```

![M2 / cell30 / original saved PNG](assets/01_M1_M2_Interactive_Walkthrough_cell30_output01.png)

> Interpretation / interview mein bolne layak: Quote sensitivity and solver-start sensitivity separate columns hain. Small input-price move can coexist with materially unstable parameter/curve solution; threshold crossing retain karna correct research behavior hai.

### Cell 32: Research decision aur review reasons

Cell ka kaam / result ka meaning: Decision only saved study dates par available hai. 2025-12-31 NS selected; outside-study date ko unstated approval assign nahi kiya jata.

### Research decision aur review reasons

The table is an **archived decision** for the chosen date, if that date belongs to the saved study.
It uses declared research tolerances, including fit, held-out error, shape and parameter checks.
Negative forwards require contextual review; they do not automatically prove arbitrage.
`research_eligible` is not live-trading approval.

```python
001 | decision_path = ROOT/f'artifacts/completion/curves/{SELECTED_DATE}.json'
002 | if decision_path.exists():
003 |     archived = json.loads(decision_path.read_text(encoding='utf-8'))
004 |     display(pd.DataFrame([{'Method': m.upper(), 'Archived decision': d['status'],
005 |                            'Reasons': ', '.join(d['reasons']) or 'No gate breached',
006 |                            'Stability tested on this date': d['stability_tested_on_this_date']}
007 |                           for m, d in archived['decisions'].items()]).set_index('Method'))
008 |     print('Archived selected research method:', archived['selected_research_method'] or 'NONE')
009 | else:
010 |     print('This date is outside the saved 65-date study. No archived acceptance decision is assigned.')
```

#### Line-by-line explanation

**L001:** decision_path mein result store karta hai: ROOT aur f'artifacts/completion/curves/{SELECTED_DATE}.json' par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L002:** Condition decision_path.exists() true ho toh indented branch execute; otherwise else/next statement

**L003:** archived mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L004:** display: already computed object ko notebook output mein render karta hai

**L005:** ', '.join(d['reasons']) or 'No gate breached' logical conditions combine karta hai; and/or short-circuit scalar logic hai; previous multiline statement ka continued part

**L006:** d se index/key/mask ['stability_tested_on_this_date'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L007:** archived['decisions'].items: mapping ke key/value pairs iterate karta hai; previous multiline statement ka continued part

**L008:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L009:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**L010:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
        Archived decision                        Reasons  \
Method
LINEAR    review_required              forward_roughness
CUBIC   research_eligible               No gate breached
NS      research_eligible               No gate breached
NSS       review_required  weak_parameter_identification

        Stability tested on this date
Method
LINEAR                           True
CUBIC                            True
NS                               True
NSS                              True
```

```text
Archived selected research method: ns
```

> Interpretation / interview mein bolne layak: Decision only saved study dates par available hai. 2025-12-31 NS selected; outside-study date ko unstated approval assign nahi kiya jata.

### Cell 34: 13. Real Treasury note — clean price aur accrued interest

Cell ka kaam / result ka meaning: Fixed real Treasury note matching conventions par compare hota hai. Published accrued per 1000 needs own per 100 accrued*10; QuantLib compounded first-period quote and Treasury fractional quote intentionally separate hain.

## 13. Real Treasury note — clean price aur accrued interest

Fixed benchmark: CUSIP **91282CPL9**, auction 24 November 2025, coupon **3.375%**, auction yield
**3.489%**, settlement **1 December 2025**, maturity **30 November 2027**.
This section stays on that benchmark even if you change `SELECTED_DATE` above.

**Dirty price = clean price + accrued interest.** Treasury's fractional-period quote convention and
QuantLib's `Compounded` convention differ slightly; compare each against the matching convention.
Sources: [official auction result](https://www.treasurydirect.gov/instit/annceresult/press/preanre/2025/R_20251124_3.pdf)
and [Treasury pricing formulas](https://www.ecfr.gov/current/title-31/subtitle-B/chapter-II/subchapter-A/part-356/appendix-Appendix%20B%20to%20Part%20356).

```python
001 | import QuantLib as ql
002 | benchmark = read_json('artifacts/completion/bond_benchmark/verification.json')
003 | dated, maturity, settlement = [date.fromisoformat(benchmark[k]) for k in ['dated_date', 'maturity', 'settlement']]
004 | args = (dated, maturity, settlement, benchmark['coupon'], benchmark['auction_yield'])
005 | treasury_quote = quote_price(*args)
006 | compound_quote = quote_price(*args, first_period='compound')
007 | qd = lambda d: ql.Date(d.day, d.month, d.year)
008 | schedule = ql.Schedule(qd(dated), qd(maturity), ql.Period(6, ql.Months), ql.NullCalendar(),
009 |                        ql.Unadjusted, ql.Unadjusted, ql.DateGeneration.Backward, True)
010 | day_count = ql.ActualActual(ql.ActualActual.Bond, schedule)
011 | ql_bond = ql.FixedRateBond(0, 100, schedule, [benchmark['coupon']], day_count,
012 |                            ql.Unadjusted, 100, qd(dated), ql.NullCalendar())
013 | ql_clean = ql_bond.cleanPrice(benchmark['auction_yield'], day_count, ql.Compounded, ql.Semiannual, qd(settlement))
014 | assert abs(treasury_quote['clean']-benchmark['published_clean_per_100']) < 0.0000005
015 | assert abs(treasury_quote['accrued']*10-benchmark['published_accrued_per_1000']) < 0.000005
016 | assert abs(compound_quote['clean']-ql_clean) < 1e-9
017 | display(pd.DataFrame([
018 |     {'Check': 'Treasury clean price per $100', 'Calculated': treasury_quote['clean'], 'Reference': benchmark['published_clean_per_100']},
019 |     {'Check': 'Accrued interest per $1,000', 'Calculated': treasury_quote['accrued']*10, 'Reference': benchmark['published_accrued_per_1000']},
020 |     {'Check': 'Compound clean price vs QuantLib', 'Calculated': compound_quote['clean'], 'Reference': ql_clean}
021 | ]).set_index('Check'))
022 | print(f"Treasury dirty price per $100 = {treasury_quote['dirty']:.9f}")
023 | display(pd.DataFrame({'Scheduled coupon date': treasury_quote['coupon_dates']}))
```

#### Line-by-line explanation

**L001:** QuantLib as ql import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** benchmark mein result store karta hai: read_json: project-relative saved JSON evidence read/decode karta hai

**L003:** (dated, maturity, settlement) mein result store karta hai: Comprehension: k ko ['dated_date', 'maturity', 'settlement'] se iterate; har retained item se date.fromisoformat(benchmark[k]) banata hai

**L004:** args mein result store karta hai: Ordered values/grouping (dated, maturity, settlement, benchmark['coupon'], benchmark['auction_yield']) construct karta hai

**L005:** treasury_quote mein result store karta hai: quote_price: dated Treasury quote conventions ke under clean/dirty/accrued calculate karta hai

**L006:** compound_quote mein result store karta hai: quote_price: dated Treasury quote conventions ke under clean/dirty/accrued calculate karta hai

**L007:** qd mein result store karta hai: Anonymous function define karta hai: d -> ql.Date(d.day, d.month, d.year); call hone par body evaluate hogi

**L008:** schedule mein result store karta hai: ql.Schedule ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L009:** ql.DateGeneration ka attribute Backward read karta hai; previous multiline statement ka continued part

**L010:** day_count mein result store karta hai: ql.ActualActual ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L011:** ql_bond mein result store karta hai: ql.FixedRateBond ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L012:** ql.NullCalendar ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; previous multiline statement ka continued part

**L013:** ql_clean mein result store karta hai: ql_bond.cleanPrice ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L014:** Condition abs(treasury_quote['clean'] - benchmark['published_clean_per_100']) < 5e-07 true hona required hai; false par AssertionError se cell/check stop hota hai

**L015:** Condition abs(treasury_quote['accrued'] * 10 - benchmark['published_accrued_per_1000']) < 5e-06 true hona required hai; false par AssertionError se cell/check stop hota hai

**L016:** Condition abs(compound_quote['clean'] - ql_clean) < 1e-09 true hona required hai; false par AssertionError se cell/check stop hota hai

**L017:** display: already computed object ko notebook output mein render karta hai

**L018:** Named fields ka dictionary banata hai: 'Check', 'Calculated', 'Reference'; previous multiline statement ka continued part

**L019:** Named fields ka dictionary banata hai: 'Check', 'Calculated', 'Reference'; previous multiline statement ka continued part

**L020:** Named fields ka dictionary banata hai: 'Check', 'Calculated', 'Reference'; previous multiline statement ka continued part

**L021:** literal value 'Check' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**L022:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L023:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                                  Calculated  Reference
Check
Treasury clean price per $100      99.781736  99.781736
Accrued interest per $1,000         0.092720   0.092720
Compound clean price vs QuantLib   99.781817  99.781817
```

```text
Treasury dirty price per $100 = 99.791008149
```

```text
  Scheduled coupon date
0            2026-05-31
1            2026-11-30
2            2027-05-31
3            2027-11-30
```

> Interpretation / interview mein bolne layak: Fixed real Treasury note matching conventions par compare hota hai. Published accrued per 1000 needs own per 100 accrued*10; QuantLib compounded first-period quote and Treasury fractional quote intentionally separate hain.

Shared M1/M2 setup appears in both separate guides. Their union covers all code cells of the original combined notebook; deliberate shared-cell duplication makes each guide usable independently.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### bootstrap_par

> Algorithm ko samjho: For each coupon maturity T, par price equation c*sum(alpha_i*D_i)+D_T=1 solve karo. Earlier coupons ka PV known; D_T=(1-prior_coupon_PV)/(1+c*alpha_T). Missing quoted grid points linear par interpolation assumption hain. Nonpositive discount factor reject hota hai.

Source: [src/fi_platform/curves/calibration.py#L31](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/curves/calibration.py#L31). Exact source lines 31-62.

```python
0031 | def bootstrap_par(times, rates) -> BootstrapResult:
0032 |     """Construct idealised par instruments; do not claim actual Treasury repricing.
0033 |
0034 |     Sparse par quotes are linearly filled on a semiannual maturity grid. The 3M
0035 |     quote is a separate single-payment instrument. All coupons use idealised year
0036 |     fractions; semiannual instruments have coupon = par_rate / 2 and unit par.
0037 |     """
0038 |     times, rates = validate_quotes(times, rates)
0039 |     if not np.isclose(times[0], 0.25) or not np.any(np.isclose(times, 0.5)):
0040 |         raise ValueError("Bootstrap requires explicit 3M and 6M anchor quotes")
0041 |     if not np.isclose(times[-1] * 2, round(times[-1] * 2)) or times[-1] < 1:
0042 |         raise ValueError("Last maturity must be >= 1Y and a multiple of half a year")
0043 |     if any(not np.isclose(t * 2, round(t * 2)) for t in times[1:]):
0044 |         raise ValueError("Quoted maturities beyond 3M must lie on the semiannual grid")
0045 |     grid = np.arange(0.5, times[-1] + 0.25, 0.5)
0046 |     par = np.interp(grid, times, rates)
0047 |     dfs, prior_sum = [], 0.0
0048 |     for coupon in par:
0049 |         denominator = 1 + coupon * 0.5
0050 |         numerator = 1 - coupon * 0.5 * prior_sum
0051 |         if denominator <= 0 or numerator <= 0:
0052 |             raise ValueError("Par inputs imply nonpositive discount factors under bootstrap assumptions")
0053 |         discount = numerator / denominator
0054 |         dfs.append(discount)
0055 |         prior_sum += discount
0056 |     short_denominator = 1 + rates[0] * 0.25
0057 |     if short_denominator <= 0:
0058 |         raise ValueError("Invalid short-end par quote")
0059 |     arrays = (np.append(0.25, grid), np.append(1 / short_denominator, dfs), grid, par)
0060 |     for values in arrays:
0061 |         values.setflags(write=False)
0062 |     return BootstrapResult(*arrays)
```

**Source L31:** Function bootstrap_par(times, rates) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L32:** literal value 'Construct idealised par instruments; do not claim actual Treasury repricing.\n\n    Sparse par quotes are linearly filled on a semiannual maturity grid. The 3M\n    quote is a separate single-payment instrument. All coupons use idealised year\n    fractions; semiannual instruments have coupon = par_rate / 2 and unit par.\n    ' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L34:** Line 32 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L35:** Line 32 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L36:** Line 32 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L37:** Line 32 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L38:** (times, rates) mein result store karta hai: validate_quotes ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L39:** Condition not np.isclose(times[0], 0.25) or not np.any(np.isclose(times, 0.5)) true ho toh indented branch execute; otherwise else/next statement

**Source L40:** ValueError('Bootstrap requires explicit 3M and 6M anchor quotes') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L41:** Condition not np.isclose(times[-1] * 2, round(times[-1] * 2)) or times[-1] < 1 true ho toh indented branch execute; otherwise else/next statement

**Source L42:** ValueError('Last maturity must be >= 1Y and a multiple of half a year') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L43:** Condition any((not np.isclose(t * 2, round(t * 2)) for t in times[1:])) true ho toh indented branch execute; otherwise else/next statement

**Source L44:** ValueError('Quoted maturities beyond 3M must lie on the semiannual grid') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L45:** grid mein result store karta hai: np.arange: specified numerical/index sequence banata hai

**Source L46:** par mein result store karta hai: np.interp numerical operation evaluate karta hai; inputs grid, times, rates hain

**Source L47:** (dfs, prior_sum) mein result store karta hai: Ordered values/grouping ([], 0.0) construct karta hai

**Source L48:** Har par item ko coupon assign karke indented body repeat karta hai

**Source L49:** denominator mein result store karta hai: 1 aur coupon * 0.5 par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L50:** numerator mein result store karta hai: 1 aur coupon * 0.5 * prior_sum par subtract operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L51:** Condition denominator <= 0 or numerator <= 0 true ho toh indented branch execute; otherwise else/next statement

**Source L52:** ValueError('Par inputs imply nonpositive discount factors under bootstrap assumptions') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L53:** discount mein result store karta hai: numerator aur denominator par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L54:** dfs.append: one item list mein add karta hai

**Source L55:** prior_sum ko existing value aur discount ke add se update karta hai

**Source L56:** short_denominator mein result store karta hai: 1 aur rates[0] * 0.25 par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L57:** Condition short_denominator <= 0 true ho toh indented branch execute; otherwise else/next statement

**Source L58:** ValueError('Invalid short-end par quote') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L59:** arrays mein result store karta hai: Ordered values/grouping (np.append(0.25, grid), np.append(1 / short_denominator, dfs), grid, par) construct karta hai

**Source L60:** Har arrays item ko values assign karke indented body repeat karta hai

**Source L61:** values.setflags ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L62:** Caller ko return deta hai: BootstrapResult ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

### loadings

> Algorithm ko samjho: NS slope loading (1-exp(-x))/x near x=0 unstable direct cancellation de sakta hai. Stable expm1/limit handling use hoti hai. Curvature=slope-exp(-x); x=t/tau. NSS second curvature adds second tau.

Source: [src/fi_platform/curves/models.py#L90](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/curves/models.py#L90). Exact source lines 90-97.

```python
0090 | def loadings(time, tau: float) -> tuple[np.ndarray, np.ndarray]:
0091 |     if not np.isfinite(tau) or tau <= 0:
0092 |         raise ValueError("Decay parameter tau must be positive and finite")
0093 |     x = np.asarray(time, dtype=float) / tau
0094 |     # Stable at t=0: (1-exp(-x))/x -> 1, and its curvature loading -> 0.
0095 |     first = np.ones_like(x)
0096 |     np.divide(-np.expm1(-x), x, out=first, where=x != 0)
0097 |     return first, first - np.exp(-x)
```

**Source L90:** Function loadings(time, tau: float) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L91:** Condition not np.isfinite(tau) or tau <= 0 true ho toh indented branch execute; otherwise else/next statement

**Source L92:** ValueError('Decay parameter tau must be positive and finite') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L93:** x mein result store karta hai: np.asarray(time, dtype=float) aur tau par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L94:** Comment: Stable at t=0: (1-exp(-x))/x -> 1, and its curvature loading -> 0.. Yeh explanation hai, executable statement nahi

**Source L95:** first mein result store karta hai: np.ones_like numerical operation evaluate karta hai; inputs x hain

**Source L96:** np.divide numerical operation evaluate karta hai; inputs -np.expm1(-x), x hain

**Source L97:** Caller ko return deta hai: Ordered values/grouping (first, first - np.exp(-x)) construct karta hai

### assess

> Algorithm ko samjho: Fit residual, held-out error, forward shape and identification flags declared research thresholds se compare hote hain. Failure reasons list evidence hai. Research-eligible disposition live-use approval nahi.

Source: [src/fi_platform/curves/policy.py#L11](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/curves/policy.py#L11). Exact source lines 11-36.

```python
0011 | def assess(details, held_out_error_bps, sensitivity=None):
0012 |     reasons = []
0013 |     if not isfinite(held_out_error_bps):
0014 |         reasons.append("invalid_held_out_result")
0015 |     if not details.get("all_sampled_discounts_positive"):
0016 |         reasons.append("invalid_discount_factors")
0017 |     if details["max_abs_error_bps"] > POLICY["max_in_sample_error_bps"]:
0018 |         reasons.append("in_sample_error_above_limit")
0019 |     if abs(held_out_error_bps) > POLICY["max_held_out_error_bps"]:
0020 |         reasons.append("held_out_error_above_limit")
0021 |     if details.get("parameter_at_bound"):
0022 |         reasons.append("parameter_bound")
0023 |     if details.get("weak_identification_warning"):
0024 |         reasons.append("weak_parameter_identification")
0025 |     if details["minimum_sampled_forward_cc"] < -1e-10:
0026 |         reasons.append("negative_forward_needs_contextual_review")
0027 |     if details["maximum_adjacent_forward_change_bps"] > POLICY["max_adjacent_forward_change_bps"]:
0028 |         reasons.append("forward_roughness")
0029 |     if sensitivity is not None:
0030 |         if sensitivity["quote_zero_change_bps"] > POLICY["max_zero_change_for_1bp_quote_bump_bps"]:
0031 |             reasons.append("quote_sensitivity_above_limit")
0032 |         if sensitivity["settings_zero_change_bps"] > POLICY["max_zero_change_solver_settings_bps"]:
0033 |             reasons.append("solver_settings_sensitivity")
0034 |     return {"status": "review_required" if reasons else "research_eligible",
0035 |             "reasons": reasons, "stability_tested_on_this_date": sensitivity is not None,
0036 |             "live_pricing_approved": False}
```

**Source L11:** Function assess(details, held_out_error_bps, sensitivity=None) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L12:** reasons mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L13:** Condition not isfinite(held_out_error_bps) true ho toh indented branch execute; otherwise else/next statement

**Source L14:** reasons.append: one item list mein add karta hai

**Source L15:** Condition not details.get('all_sampled_discounts_positive') true ho toh indented branch execute; otherwise else/next statement

**Source L16:** reasons.append: one item list mein add karta hai

**Source L17:** Condition details['max_abs_error_bps'] > POLICY['max_in_sample_error_bps'] true ho toh indented branch execute; otherwise else/next statement

**Source L18:** reasons.append: one item list mein add karta hai

**Source L19:** Condition abs(held_out_error_bps) > POLICY['max_held_out_error_bps'] true ho toh indented branch execute; otherwise else/next statement

**Source L20:** reasons.append: one item list mein add karta hai

**Source L21:** Condition details.get('parameter_at_bound') true ho toh indented branch execute; otherwise else/next statement

**Source L22:** reasons.append: one item list mein add karta hai

**Source L23:** Condition details.get('weak_identification_warning') true ho toh indented branch execute; otherwise else/next statement

**Source L24:** reasons.append: one item list mein add karta hai

**Source L25:** Condition details['minimum_sampled_forward_cc'] < -1e-10 true ho toh indented branch execute; otherwise else/next statement

**Source L26:** reasons.append: one item list mein add karta hai

**Source L27:** Condition details['maximum_adjacent_forward_change_bps'] > POLICY['max_adjacent_forward_change_bps'] true ho toh indented branch execute; otherwise else/next statement

**Source L28:** reasons.append: one item list mein add karta hai

**Source L29:** Condition sensitivity is not None true ho toh indented branch execute; otherwise else/next statement

**Source L30:** Condition sensitivity['quote_zero_change_bps'] > POLICY['max_zero_change_for_1bp_quote_bump_bps'] true ho toh indented branch execute; otherwise else/next statement

**Source L31:** reasons.append: one item list mein add karta hai

**Source L32:** Condition sensitivity['settings_zero_change_bps'] > POLICY['max_zero_change_solver_settings_bps'] true ho toh indented branch execute; otherwise else/next statement

**Source L33:** reasons.append: one item list mein add karta hai

**Source L34:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'status', 'reasons', 'stability_tested_on_this_date', 'live_pricing_approved'

**Source L35:** literal value 'stability_tested_on_this_date' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L36:** literal value 'live_pricing_approved' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

### fit_parametric

> Algorithm ko samjho: Positive tau/bounded beta configuration aur multiple optimizer starts use karke original par quote residuals minimize hote hain. Jacobian singular values/condition and bound proximity inspect karna optimizer success se separate identification check hai.

Source: [src/fi_platform/curves/calibration.py#L71](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/curves/calibration.py#L71). Exact source lines 71-133.

```python
0071 | def fit_parametric(times, rates, family: str = "ns", max_evaluations: int = 1500, tau_start_scale: float = 1.0) -> FitResult:
0072 |     times, rates = validate_quotes(times, rates)
0073 |     n_parameters = {"ns": 4, "nss": 6}.get(family)
0074 |     if n_parameters is None or len(times) < n_parameters:
0075 |         raise ValueError("Too few quotes or unsupported curve family")
0076 |     if type(max_evaluations) is not int or max_evaluations < 1:
0077 |         raise ValueError("max_evaluations must be a positive integer")
0078 |     if not np.isfinite(tau_start_scale) or tau_start_scale <= 0:
0079 |         raise ValueError("tau_start_scale must be positive and finite")
0080 |     # Shared time grid and coupon-weight matrix avoid building schedules per evaluation.
0081 |     schedules = [coupon_schedule(float(time)) for time in times]
0082 |     grid = np.unique(np.concatenate([schedule[0] for schedule in schedules]))
0083 |     weights = np.zeros((len(times), len(grid)))
0084 |     for index, (payment_times, accruals) in enumerate(schedules):
0085 |         weights[index, np.searchsorted(grid, payment_times)] = accruals
0086 |     maturity_indices = np.searchsorted(grid, times)
0087 |
0088 |     def residuals(parameters):
0089 |         # Work in bounded physical tau coordinates; keep parameters interpretable.
0090 |         tau1 = parameters[3] if family == "ns" else parameters[4]
0091 |         level, curvature = loadings(grid, tau1)
0092 |         zeros = parameters[0] + parameters[1] * level + parameters[2] * curvature
0093 |         if family == "nss":
0094 |             zeros += parameters[3] * loadings(grid, parameters[5])[1]
0095 |         discounts = np.exp(-zeros * grid)
0096 |         model_par = (1 - discounts[maturity_indices]) / (weights @ discounts)
0097 |         return (model_par - rates) * 10000  # Equal weights in basis points.
0098 |
0099 |     b0 = float(np.clip(rates[-1], -0.08, 0.25))
0100 |     b1 = float(np.clip(rates[0] - rates[-1], -0.4, 0.4))
0101 |     if family == "ns":
0102 |         lower, upper = [-0.1, -0.5, -0.5, 0.05], [0.3, 0.5, 0.5, 40]
0103 |         starts = [[b0, b1, 0.01, tau] for tau in (0.3, 1, 3, 7, 15)]
0104 |     else:
0105 |         lower, upper = [-0.1, -0.5, -0.5, -0.5, 0.05, 0.05], [0.3, 0.5, 0.5, 0.5, 40, 40]
0106 |         starts = [[b0, b1, 0.01, -0.01, t1, t2] for t1, t2 in
0107 |                   ((0.3, 2), (1, 5), (2, 10), (5, 1), (7, 15), (15, 3), (0.5, 15), (10, 20))]
0108 |     outcomes = []
0109 |     for start in starts:
0110 |         start = list(start)
0111 |         for i in range(3 if family == "ns" else 4, len(start)):
0112 |             start[i] = float(np.clip(start[i] * tau_start_scale, 0.051, 39.999))
0113 |         outcome = least_squares(residuals, start, bounds=(lower, upper), x_scale="jac",
0114 |                                 max_nfev=max_evaluations, ftol=1e-10, xtol=1e-10, gtol=1e-10)
0115 |         outcomes.append(outcome)
0116 |     converged = [outcome for outcome in outcomes if outcome.success and np.all(np.isfinite(outcome.fun))]
0117 |     if not converged:
0118 |         raise ValueError(f"No {family.upper()} calibration start converged within the evaluation limit")
0119 |     best = min(converged, key=lambda outcome: float(np.dot(outcome.fun, outcome.fun)))
0120 |     condition = float(np.linalg.cond(best.jac))
0121 |     fitted = ParametricCurve(best.x, family, float(times[-1]))
0122 |     boundary = bool(np.any(np.isclose(best.x, lower, atol=1e-5)) or np.any(np.isclose(best.x, upper, atol=1e-5)))
0123 |     diagnostics = {"family": family, "objective": "equal-weight par-quote residuals in basis points",
0124 |         "parameters": best.x.tolist(), "parameter_order": ["beta0", "beta1", "beta2", "tau1"] if family == "ns" else ["beta0", "beta1", "beta2", "beta3", "tau1", "tau2"],
0125 |         "rmse_bps": float(np.sqrt(np.mean(best.fun ** 2))), "max_abs_error_bps": float(np.max(np.abs(best.fun))),
0126 |         "successful_starts": len(converged), "total_starts": len(outcomes),
0127 |         "successful_start_rmse_bps": [float(np.sqrt(np.mean(outcome.fun ** 2))) for outcome in converged],
0128 |         "best_nfev": int(best.nfev), "solver_message": str(best.message), "parameter_at_bound": boundary,
0129 |         "jacobian_condition_number": condition if np.isfinite(condition) else None,
0130 |         "weak_identification_warning": not np.isfinite(condition) or condition > 1e8,
0131 |         "bounds_lower": lower, "bounds_upper": upper,
0132 |         "global_optimum_guaranteed": False}
0133 |     return FitResult(fitted, diagnostics)
```

**Source L71:** Function fit_parametric(times, rates, family: str='ns', max_evaluations: int=1500, tau_start_scale: float=1.0) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L72:** (times, rates) mein result store karta hai: validate_quotes ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L73:** n_parameters mein result store karta hai: {'ns': 4, 'nss': 6}.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai

**Source L74:** Condition n_parameters is None or len(times) < n_parameters true ho toh indented branch execute; otherwise else/next statement

**Source L75:** ValueError('Too few quotes or unsupported curve family') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L76:** Condition type(max_evaluations) is not int or max_evaluations < 1 true ho toh indented branch execute; otherwise else/next statement

**Source L77:** ValueError('max_evaluations must be a positive integer') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L78:** Condition not np.isfinite(tau_start_scale) or tau_start_scale <= 0 true ho toh indented branch execute; otherwise else/next statement

**Source L79:** ValueError('tau_start_scale must be positive and finite') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L80:** Comment: Shared time grid and coupon-weight matrix avoid building schedules per evaluation.. Yeh explanation hai, executable statement nahi

**Source L81:** schedules mein result store karta hai: Comprehension: time ko times se iterate; har retained item se coupon_schedule(float(time)) banata hai

**Source L82:** grid mein result store karta hai: np.unique numerical operation evaluate karta hai; inputs np.concatenate([schedule[0] for schedule in schedules]) hain

**Source L83:** weights mein result store karta hai: np.zeros: zero-filled array banata hai

**Source L84:** Har enumerate(schedules) item ko (index, (payment_times, accruals)) assign karke indented body repeat karta hai

**Source L85:** weights[index, np.searchsorted(grid, payment_times)] mein result store karta hai: existing variable accruals ki value reuse karta hai; new model fitting imply nahi hoti

**Source L86:** maturity_indices mein result store karta hai: np.searchsorted numerical operation evaluate karta hai; inputs grid, times hain

**Source L88:** Function residuals(parameters) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L89:** Comment: Work in bounded physical tau coordinates; keep parameters interpretable.. Yeh explanation hai, executable statement nahi

**Source L90:** tau1 mein result store karta hai: family == 'ns' true ho toh parameters[3], otherwise parameters[4] choose karta hai

**Source L91:** (level, curvature) mein result store karta hai: loadings ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L92:** zeros mein result store karta hai: parameters[0] + parameters[1] * level aur parameters[2] * curvature par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L93:** Condition family == 'nss' true ho toh indented branch execute; otherwise else/next statement

**Source L94:** zeros ko existing value aur parameters[3] * loadings(grid, parameters[5])[1] ke add se update karta hai

**Source L95:** discounts mein result store karta hai: np.exp: exponential calculate karta hai

**Source L96:** model_par mein result store karta hai: 1 - discounts[maturity_indices] aur weights @ discounts par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L97:** Caller ko return deta hai: model_par - rates aur 10000 par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L99:** b0 mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L100:** b1 mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L101:** Condition family == 'ns' true ho toh indented branch execute; otherwise else/next statement

**Source L102:** (lower, upper) mein result store karta hai: Ordered values/grouping ([-0.1, -0.5, -0.5, 0.05], [0.3, 0.5, 0.5, 40]) construct karta hai

**Source L103:** starts mein result store karta hai: Comprehension: tau ko (0.3, 1, 3, 7, 15) se iterate; har retained item se [b0, b1, 0.01, tau] banata hai

**Source L104:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L105:** (lower, upper) mein result store karta hai: Ordered values/grouping ([-0.1, -0.5, -0.5, -0.5, 0.05, 0.05], [0.3, 0.5, 0.5, 0.5, 40, 40]) construct karta hai

**Source L106:** starts mein result store karta hai: Comprehension: (t1, t2) ko ((0.3, 2), (1, 5), (2, 10), (5, 1), (7, 15), (15, 3), (0.5, 15), (10, 20)) se iterate; har retained item se [b0, b1, 0.01, -0.01, t1, t2] banata hai

**Source L107:** Ordered values/grouping ((0.3, 2), (1, 5), (2, 10), (5, 1), (7, 15), (15, 3), (0.5, 15), (10, 20)) construct karta hai; previous multiline statement ka continued part

**Source L108:** outcomes mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L109:** Har starts item ko start assign karke indented body repeat karta hai

**Source L110:** start mein result store karta hai: list: iterable ko list banata hai

**Source L111:** Har range(3 if family == 'ns' else 4, len(start)) item ko i assign karke indented body repeat karta hai

**Source L112:** start[i] mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L113:** outcome mein result store karta hai: least_squares ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L114:** Argument max_nfev: existing variable max_evaluations ki value reuse karta hai; new model fitting imply nahi hoti; Argument ftol: literal value 1e-10 set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument xtol: literal value 1e-10 set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument gtol: literal value 1e-10 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L115:** outcomes.append: one item list mein add karta hai

**Source L116:** converged mein result store karta hai: Comprehension: outcome ko outcomes se iterate aur outcome.success and np.all(np.isfinite(outcome.fun)) filter; har retained item se outcome banata hai

**Source L117:** Condition not converged true ho toh indented branch execute; otherwise else/next statement

**Source L118:** ValueError(f'No {family.upper()} calibration start converged within the evaluation limit') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L119:** best mein result store karta hai: min: minimum leta hai

**Source L120:** condition mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L121:** fitted mein result store karta hai: ParametricCurve ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L122:** boundary mein result store karta hai: bool ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L123:** diagnostics mein result store karta hai: Named fields ka dictionary banata hai: 'family', 'objective', 'parameters', 'parameter_order', 'rmse_bps', 'max_abs_error_bps', 'successful_starts', 'total_starts', 'successful_start_rmse_bps', 'best_nfev', 'solver_message', 'parameter_at_bound', 'jacobian_condition_number', 'weak_identification_warning', 'bounds_lower', 'bounds_upper', 'global_optimum_guaranteed'

**Source L124:** family == 'ns' true ho toh ['beta0', 'beta1', 'beta2', 'tau1'], otherwise ['beta0', 'beta1', 'beta2', 'beta3', 'tau1', 'tau2'] choose karta hai; previous multiline statement ka continued part

**Source L125:** float: scalar ko floating-point number mein convert karta hai; previous multiline statement ka continued part

**Source L126:** literal value 'successful_starts' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L127:** Comprehension: outcome ko converged se iterate; har retained item se float(np.sqrt(np.mean(outcome.fun ** 2))) banata hai; previous multiline statement ka continued part

**Source L128:** literal value 'parameter_at_bound' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L129:** np.isfinite(condition) true ho toh condition, otherwise None choose karta hai; previous multiline statement ka continued part

**Source L130:** not np.isfinite(condition) or condition > 100000000.0 logical conditions combine karta hai; and/or short-circuit scalar logic hai; previous multiline statement ka continued part

**Source L131:** literal value 'bounds_lower' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L132:** literal value 'global_optimum_guaranteed' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L133:** Caller ko return deta hai: FitResult ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

## 7. Interview questions aur suggested answers

### 1. Zero RMSE wale model ko choose kyun nahi kiya?

Node interpolation by construction fit karti hai; held-out prediction, forward roughness aur stability alag quality criteria hain.

### 2. Forward rate forecast hai?

Curve-implied discount-ratio rate hai. Risk premia aur future state uncertainty ki wajah se realised future rate ka guaranteed forecast nahi.

### 3. NS vs NSS mein kya tradeoff?

NSS extra curvature flexibility deta hai, lekin weakly identified parameters, local optima aur shock instability ka risk bhi badhta hai.

### 4. Negative forward arbitrage hai?

Automatically nahi. Negative rates possible hain; conventions, discount positivity aur instrument-price inequalities context mein assess karte hain.

### 5. Rejected curve par fallback?

Research eligibility fail hone par error/review retain hota hai. Silent alternate method se successful-looking price manufacture nahi karte.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: D(2)=exp(-0.04*2) compute karo.

Pehle khud solve karo. Checkpoint: 0.92311635; 100-unit zero payoff ka PV 92.311635, continuous compounding assumption.

### Exercise 2: SHOCK_BPS=-25 karo.

Pehle khud solve karo. Checkpoint: Ordinary positive cash flows ka PV usually increase hoga; par-refit response maturity-wise identical zero shift zaroori nahi.

### Exercise 3: 5Y held-out procedure notebook dekhe bina likho.

Pehle khud solve karo. Checkpoint: Mask 5Y; comparison on remaining quotes; model par_yield(5); subtract observed omitted quote; multiply difference by 10000.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 01_M1_M2_Interactive_Walkthrough.ipynb --minimum-plots 7 --output-dir .tmp/learning-rerun-m2
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/m2_yield_curves.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m2_yield_curves.md)

[docs/m1_m2_closure_2026-11-15.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m1_m2_closure_2026-11-15.md)

[artifacts/completion/curves/summary.json](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/completion/curves/summary.json)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
