# M1 | Public data, quality checks aur SQL lineage

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [01_M1_M2_Interactive_Walkthrough.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/01_M1_M2_Interactive_Walkthrough.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

Sabse pehle reliable input chahiye. M1 Treasury ke public nominal par-yield XML ko parse karke ten selected tenors, decimal units, quality flags aur dataset versions mein organise karta hai. Missing quote ko zero banana ya revised downloads ko ek dataset mein concatenate karna baad ke saare analytics ko distort kar sakta hai.

Notebook ingestion pipeline ko live download karke nahi chalata: woh selected historical CSV, saved audit aur read-only database se M1 evidence samjhata hai. Source deep dive mein actual parser aur immutable-write routine bhi diya hai, isliye notebook ke read-only display aur original data engineering ka difference clear rahega.

## 2. Input se output tak flow

Public XML -> raw SHA256 -> parser/rules/version -> observations + findings -> selected annual versions -> historical CSV/audit -> M2 curve inputs.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### Units

Source ka 4.25 percent, storage mein 0.0425 hai. Decimal rate difference ko 10,000 se multiply karne par bp milta hai. Rate ko 100 se multiply karne par display percent milta hai.

### Missing versus zero

0% valid economic quote ho sakta hai; NULL ka matlab usable published value nahi hai. Inko mix karne se artificial jumps aur wrong curve banti hai.

### Versioning

Raw bytes, source, parser version aur rules dataset identity ka hissa hain. Same input replay duplicate observations create nahi karta; revised input naya version banata hai.

### Quality versus truth

Large jump ya repeated quote investigation candidate hai. Market genuine move kar sakta hai; flag ko confirmed bad data mat bolo.

### SQL transaction

Related database changes transaction mein commit hote hain. Failure par rollback partial ingestion ko rokta hai. Raw immutable archive database se alag evidence layer hai.

### Calendar

Expected publication day aur calendar day alag hain. Weekend/holiday absent hone ko missing trading observation nahi ginna chahiye.

## 4. Actual recorded results: kya conclude kar sakte hain

Saved selected 2010-2025 history: 40,020 rows, 40,010 non-null rates, 10 missing rates. 2010-10-11 ki ten null entries retained hain; woh calendar holiday tha.

40,010 comparable Treasury/FRED pairs mein saved reconciliation zero value mismatches dikhata hai. Yeh archived comparison hai, aaj ka fresh vendor reconciliation nahi.

Calendar audit mein 4,001 expected usable dates, zero missing aur zero unexpected dates hain. Rule-calendar comparison formal Treasury certification nahi hai.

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

### Cell 8: 3. M1 — data actually kya hai?

Cell ka kaam / result ka meaning: Assertions selected versions and unique date/tenor keys verify karte hain. Saved 40020 total mein 40010 valid rates hain; missing 10 ko zero values nahi maana gaya. FRED reconciliation historical evidence hai.

## 3. M1 — data actually kya hai?

Rows below are the **selected historical versions**, one dataset per year. Database totals can be
larger because prior revisions are preserved. Rates are stored as decimals: `0.04 = 4%`.
The reference reconciliation is an archived Treasury/FRED comparison, not a newly downloaded check.

```python
001 | coverage = read_json('artifacts/history_audit/coverage_report.json')
002 | history = pd.read_csv(ROOT/'artifacts/history_audit/history_observations.csv', parse_dates=['observed_on'])
003 | assert len(history) == coverage['observations']
004 | assert set(history['dataset_id']) == set(coverage['selected_dataset_ids'])
005 | assert not history.duplicated(['observed_on', 'tenor_months']).any()
006 | metrics = pd.DataFrame({'Metric': ['Selected rows', 'Valid rates', 'Missing/quarantined rates',
007 |                                   'Compared against FRED', 'Reference value mismatches', 'Largest reference difference (bp)'],
008 |                         'Value': [len(history), int(history['rate'].notna().sum()), int(history['rate'].isna().sum()),
009 |                                   coverage['comparable_pairs'], coverage['value_mismatches'], coverage['max_absolute_difference_bps']]})
010 | display(metrics.set_index('Metric'))
011 | preview = history[['observed_on', 'tenor_months', 'rate', 'quality_status']].head(10).copy()
012 | preview['yield_percent'] = preview['rate']*100
013 | display(preview)
```

#### Line-by-line explanation

**L001:** coverage mein result store karta hai: read_json: project-relative saved JSON evidence read/decode karta hai

**L002:** history mein result store karta hai: pd.read_csv: saved CSV ko read karta hai; is call se model fit ya live download nahi hota

**L003:** Condition len(history) == coverage['observations'] true hona required hai; false par AssertionError se cell/check stop hota hai

**L004:** Condition set(history['dataset_id']) == set(coverage['selected_dataset_ids']) true hona required hai; false par AssertionError se cell/check stop hota hai

**L005:** Condition not history.duplicated(['observed_on', 'tenor_months']).any() true hona required hai; false par AssertionError se cell/check stop hota hai

**L006:** metrics mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L007:** literal value 'Largest reference difference (bp)' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**L008:** Ordered values/grouping [len(history), int(history['rate'].notna().sum()), int(history['rate'].isna().sum()), coverage['comparable_pairs'], coverage['value_mismatches'], coverage['max_absolute_difference_bps']] construct karta hai; previous multiline statement ka continued part

**L009:** coverage se index/key/mask ['max_absolute_difference_bps'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L010:** display: already computed object ko notebook output mein render karta hai

**L011:** preview mein result store karta hai: history[['observed_on', 'tenor_months', 'rate', 'quality_status']].head(10).copy: separate data copy banata hai so subsequent display edits parent ko alter na karein

**L012:** preview['yield_percent'] mein result store karta hai: preview['rate'] aur 100 par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L013:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                                     Value
Metric
Selected rows                      40020.0
Valid rates                        40010.0
Missing/quarantined rates             10.0
Compared against FRED              40010.0
Reference value mismatches             0.0
Largest reference difference (bp)      0.0
```

```text
  observed_on  tenor_months    rate quality_status  yield_percent
0  2010-01-04             3  0.0008          valid           0.08
1  2010-01-04             6  0.0018          valid           0.18
2  2010-01-04            12  0.0045          valid           0.45
3  2010-01-04            24  0.0109          valid           1.09
4  2010-01-04            36  0.0166          valid           1.66
5  2010-01-04            60  0.0265          valid           2.65
6  2010-01-04            84  0.0336          valid           3.36
7  2010-01-04           120  0.0385          valid           3.85
8  2010-01-04           240  0.0460          valid           4.60
9  2010-01-04           360  0.0465          valid           4.65
```

> Interpretation / interview mein bolne layak: Assertions selected versions and unique date/tenor keys verify karte hain. Saved 40020 total mein 40010 valid rates hain; missing 10 ko zero values nahi maana gaya. FRED reconciliation historical evidence hai.

### Cell 10: Quality ko hide nahi karna

Cell ka kaam / result ka meaning: Null observations table aur calendar audit different questions answer karte hain. Holiday placeholder visible reh sakta hai even when expected publication calendar has zero missing dates.

### Quality ko hide nahi karna

The dated source row on 2010-10-11 has ten null rates. It remains visible in the stored data.
It was a calendar holiday, so it is not a missing expected publication day. Never silently replace
missing values with zero or carry the last quote forward just to make a graph continuous.

```python
001 | display(history.loc[history['rate'].isna(), ['observed_on', 'tenor_months', 'quality_status']])
002 | calendar_audit = read_json('artifacts/completion/calendar/audit.json')
003 | display(pd.DataFrame([{'Calendar': calendar_audit['calendar'],
004 |                        'Expected usable dates': calendar_audit['expected_dates'],
005 |                        'Missing dates': len(calendar_audit['missing']),
006 |                        'Unexpected dates': len(calendar_audit['unexpected'])}]))
007 | print('Independent rule-calendar audit; not formal Treasury calendar certification.')
```

#### Line-by-line explanation

**L001:** display: already computed object ko notebook output mein render karta hai

**L002:** calendar_audit mein result store karta hai: read_json: project-relative saved JSON evidence read/decode karta hai

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** calendar_audit se index/key/mask ['expected_dates'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L005:** len: items/rows ki count leta hai; previous multiline statement ka continued part

**L006:** len: items/rows ki count leta hai; previous multiline statement ka continued part

**L007:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
     observed_on  tenor_months quality_status
1950  2010-10-11             3        missing
1951  2010-10-11             6        missing
1952  2010-10-11            12        missing
1953  2010-10-11            24        missing
1954  2010-10-11            36        missing
1955  2010-10-11            60        missing
1956  2010-10-11            84        missing
1957  2010-10-11           120        missing
1958  2010-10-11           240        missing
1959  2010-10-11           360        missing
```

```text
                          Calendar  Expected usable dates  Missing dates  \
0  QuantLib-1.44-US-GovernmentBond                   4001              0

   Unexpected dates
0                 0
```

```text
Independent rule-calendar audit; not formal Treasury calendar certification.
```

> Interpretation / interview mein bolne layak: Null observations table aur calendar audit different questions answer karte hain. Holiday placeholder visible reh sakta hai even when expected publication calendar has zero missing dates.

### Cell 12: 4. Historical yields ka graph

Cell ka kaam / result ka meaning: 2Y/10Y/30Y series rate regimes aur curve relation dikhati hain; percent scale decimal storage se 100x hai. Historical graph future forecast nahi.

## 4. Historical yields ka graph

Three maturity series below show how rate levels and curve shape changed through time.
The vertical axis is **percent**, not decimal rates. This is a historical plot, not a forecast.

```python
001 | wide = history.pivot(index='observed_on', columns='tenor_months', values='rate')
002 | fig, ax = plt.subplots(figsize=(12, 4))
003 | for tenor, label in [(24, '2Y'), (120, '10Y'), (360, '30Y')]:
004 |     ax.plot(wide.index, wide[tenor]*100, label=label, linewidth=1.1)
005 | ax.set(title='Treasury par yields | selected 2010–2025 history', ylabel='Yield (%)', xlabel='Observation date')
006 | ax.legend(ncol=3)
007 | plt.show()
```

#### Line-by-line explanation

**L001:** wide mein result store karta hai: history.pivot: unique index/column pairs ko wide table banata hai; duplicates par error possible

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har [(24, '2Y'), (120, '10Y'), (360, '30Y')] item ko (tenor, label) assign karke indented body repeat karta hai

**L004:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L006:** ax.legend: series labels show karta hai

**L007:** plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M1 / cell12 / original saved PNG](assets/01_M1_M2_Interactive_Walkthrough_cell12_output00.png)

> Interpretation / interview mein bolne layak: 2Y/10Y/30Y series rate regimes aur curve relation dikhati hain; percent scale decimal storage se 100x hai. Historical graph future forecast nahi.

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

![M1 / cell14 / original saved PNG](assets/01_M1_M2_Interactive_Walkthrough_cell14_output02.png)

> Interpretation / interview mein bolne layak: Read-only SQLite URI prevents accidental writes. load_curve_inputs chosen version/tenors/quality checks karta hai; invalid date par output manufacture nahi hota. This shared cell M1 input lineage aur M2 calibration handoff hai.

Shared M1/M2 setup appears in both separate guides. Their union covers all code cells of the original combined notebook; deliberate shared-cell duplication makes each guide usable independently.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### parse_xml

> Algorithm ko samjho: Pehle safe XML/schema/year validate; phir date-tenor observations parse. Percent Decimal/100 se normalize; missing/invalid/out-of-range values quarantine. Duplicate conflicting quotes ko usable value nahi milti. Calendar/jump/repeated-value findings retain; parser interpolation nahi karta.

Source: [src/fi_platform/treasury.py#L45](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/treasury.py#L45). Exact source lines 45-158.

```python
0045 | def parse_xml(payload: bytes, rules: QualityRules, expected_year: int | None = None,
0046 |               expected_dates: set[date] | None = None) -> ParseResult:
0047 |     """Normalise ten selected tenors; quarantine conflicts and retain nulls.
0048 |
0049 |     Unselected source fields remain in immutable raw XML. Repeated values are
0050 |     investigation candidates, not proof of stale data. No interpolation/filling.
0051 |     """
0052 |     if len(payload) > 20_000_000:
0053 |         raise DataError("XML exceeds the 20 MB limit")
0054 |     try:
0055 |         root = ElementTree.fromstring(payload)
0056 |     except Exception as exc:
0057 |         raise DataError("Invalid or unsafe Treasury XML") from exc
0058 |     if root.tag != f"{{{ATOM}}}feed":
0059 |         raise DataError("Expected Treasury Atom feed; received another document")
0060 |     if any(link.get("rel") == "next" for link in root.findall(f"{{{ATOM}}}link")):
0061 |         raise DataError("Paginated response: use the annual endpoint; partial data rejected")
0062 |     entries = root.findall(f"{{{ATOM}}}entry")
0063 |     if not entries:
0064 |         raise DataError("Treasury feed contains no observations")
0065 |     # Validate the schema at feed level: historical feeds can contain dated rows
0066 |     # with no yields (e.g. a non-publication placeholder). Retain those as nulls.
0067 |     if not any(root.find(f".//{{{DATA}}}{field}") is not None for field in TENORS):
0068 |         raise DataError("Source contains none of the selected nominal par-yield fields")
0069 |     candidates: dict[tuple[date, int], list[Observation]] = defaultdict(list)
0070 |     findings: list[Finding] = []
0071 |     for row_number, entry in enumerate(entries, start=1):
0072 |         props = entry.find(f".//{{{META}}}properties")
0073 |         if props is None:
0074 |             raise DataError(f"Row {row_number}: missing properties; unexpected source schema")
0075 |         date_element = props.find(f"{{{DATA}}}NEW_DATE")
0076 |         raw_date = date_element.text if date_element is not None else None
0077 |         try:
0078 |             if raw_date is None or not re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:T.*)?", raw_date):
0079 |                 raise ValueError("invalid ISO date")
0080 |             observed_on = date.fromisoformat(raw_date[:10])
0081 |         except ValueError:
0082 |             findings.append(Finding("invalid_date", "error", f"Rejected date: {raw_date!r}", row_number))
0083 |             continue
0084 |         if expected_year is not None and observed_on.year != expected_year:
0085 |             raise DataError(f"Date {observed_on} lies outside requested year {expected_year}")
0086 |         if not any(props.find(f"{{{DATA}}}{field}") is not None for field in TENORS):
0087 |             findings.append(Finding("empty_curve_row", "warning", "Dated source row contains no selected yields; preserved as NULL", row_number, observed_on))
0088 |         if observed_on.weekday() >= 5:
0089 |             findings.append(Finding("unexpected_weekend", "warning", "Publication date falls on a weekend", row_number, observed_on))
0090 |         for field, months in TENORS.items():
0091 |             elements = props.findall(f"{{{DATA}}}{field}")
0092 |             if len(elements) > 1:
0093 |                 raise DataError(f"Row {row_number}: duplicate XML element {field}")
0094 |             element = elements[0] if elements else None
0095 |             raw_value = element.text.strip() if element is not None and element.text else None
0096 |             if element is not None and element.get(f"{{{META}}}null") == "true":
0097 |                 raw_value = None
0098 |             rate: float | None = None
0099 |             status = "valid"
0100 |             if not raw_value or raw_value.upper() in {"N/A", "NA", "NULL"}:
0101 |                 status = "missing"
0102 |                 findings.append(Finding("missing_value", "warning", "No published value; retained as NULL", row_number, observed_on, months))
0103 |             else:
0104 |                 try:
0105 |                     value = Decimal(raw_value) / Decimal(100)
0106 |                     if not value.is_finite():
0107 |                         raise InvalidOperation
0108 |                     rate = float(value)
0109 |                     if not math.isfinite(rate):
0110 |                         raise InvalidOperation
0111 |                 except (InvalidOperation, ValueError, OverflowError):
0112 |                     status, rate = "invalid", None
0113 |                     findings.append(Finding("invalid_numeric", "error", f"Rejected numeric value: {raw_value!r}", row_number, observed_on, months))
0114 |                 else:
0115 |                     if not rules.min_rate <= rate <= rules.max_rate:
0116 |                         status = "out_of_range"
0117 |                         findings.append(Finding("out_of_range", "error", f"Rate {rate} outside [{rules.min_rate}, {rules.max_rate}]; quarantined", row_number, observed_on, months))
0118 |                         rate = None
0119 |             candidates[(observed_on, months)].append(Observation(observed_on, months, raw_value, rate, status, row_number))
0120 |     observations: list[Observation] = []
0121 |     for key, group in sorted(candidates.items()):
0122 |         first = group[0]
0123 |         if len(group) > 1:
0124 |             signatures = {(o.rate, o.quality_status, o.raw_value if o.rate is None else None) for o in group}
0125 |             if len(signatures) > 1:
0126 |                 first = replace(first, rate=None, quality_status="conflict")
0127 |                 findings.append(Finding("conflicting_duplicate", "error", "Different values for the same date/tenor; candidates quarantined in raw source", first.source_row, *key))
0128 |             else:
0129 |                 findings.append(Finding("duplicate", "warning", f"Collapsed {len(group)} equivalent observations", first.source_row, *key))
0130 |         observations.append(first)
0131 |     if not observations:
0132 |         raise DataError("No records with valid observation dates")
0133 |     if expected_dates is not None:
0134 |         if not expected_dates or any(type(day) is not date for day in expected_dates):
0135 |             raise ValueError("Expected publication dates must be a non-empty set of dates")
0136 |         if expected_year is not None and any(day.year != expected_year for day in expected_dates):
0137 |             raise ValueError("Publication calendar contains dates outside the requested year")
0138 |         observed_dates = {o.observed_on for o in observations}
0139 |         for absent in sorted(expected_dates - observed_dates):
0140 |             findings.append(Finding("missing_date", "warning", "Expected publication date absent from source; no synthetic row created", observed_on=absent))
0141 |     for months in TENORS.values():
0142 |         previous: Observation | None = None
0143 |         streak = 0
0144 |         for current in (o for o in observations if o.tenor_months == months):
0145 |             if current.rate is None:
0146 |                 previous, streak = None, 0
0147 |                 continue
0148 |             if previous is not None:
0149 |                 change_bps = (current.rate - previous.rate) * 10_000
0150 |                 if abs(change_bps) > rules.jump_bps and not math.isclose(abs(change_bps), rules.jump_bps, abs_tol=1e-9):
0151 |                     findings.append(Finding("large_change", "warning", f"Change since {previous.observed_on}: {change_bps:.6f} bp", current.source_row, current.observed_on, months))
0152 |                 streak = streak + 1 if current.rate == previous.rate else 1
0153 |             else:
0154 |                 streak = 1
0155 |             if streak == rules.stale_run_length:
0156 |                 findings.append(Finding("stale_candidate", "warning", f"Unchanged for {streak} consecutive available observations; investigate, not a confirmed error", current.source_row, current.observed_on, months))
0157 |             previous = current
0158 |     return ParseResult(observations, findings, len(entries))
```

**Source L45:** Function parse_xml(payload: bytes, rules: QualityRules, expected_year: int | None=None, expected_dates: set[date] | None=None) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L46:** set[date] aur None par element-wise OR operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L47:** literal value 'Normalise ten selected tenors; quarantine conflicts and retain nulls.\n\n    Unselected source fields remain in immutable raw XML. Repeated values are\n    investigation candidates, not proof of stale data. No interpolation/filling.\n    ' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L49:** Line 47 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L50:** Line 47 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L51:** Line 47 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L52:** Condition len(payload) > 20000000 true ho toh indented branch execute; otherwise else/next statement

**Source L53:** DataError('XML exceeds the 20 MB limit') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L54:** Potentially failing work ko exception-handling block mein start karta hai

**Source L55:** root mein result store karta hai: ElementTree.fromstring ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L56:** Exception handler; error ko stated recovery/rethrow path deta hai

**Source L57:** DataError('Invalid or unsafe Treasury XML') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L58:** Condition root.tag != f'{{{ATOM}}}feed' true ho toh indented branch execute; otherwise else/next statement

**Source L59:** DataError('Expected Treasury Atom feed; received another document') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L60:** Condition any((link.get('rel') == 'next' for link in root.findall(f'{{{ATOM}}}link'))) true ho toh indented branch execute; otherwise else/next statement

**Source L61:** DataError('Paginated response: use the annual endpoint; partial data rejected') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L62:** entries mein result store karta hai: root.findall ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L63:** Condition not entries true ho toh indented branch execute; otherwise else/next statement

**Source L64:** DataError('Treasury feed contains no observations') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L65:** Comment: Validate the schema at feed level: historical feeds can contain dated rows. Yeh explanation hai, executable statement nahi

**Source L66:** Comment: with no yields (e.g. a non-publication placeholder). Retain those as nulls.. Yeh explanation hai, executable statement nahi

**Source L67:** Condition not any((root.find(f'.//{{{DATA}}}{field}') is not None for field in TENORS)) true ho toh indented branch execute; otherwise else/next statement

**Source L68:** DataError('Source contains none of the selected nominal par-yield fields') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L69:** candidates mein result store karta hai: defaultdict ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L70:** findings mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L71:** Har enumerate(entries, start=1) item ko (row_number, entry) assign karke indented body repeat karta hai

**Source L72:** props mein result store karta hai: entry.find ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L73:** Condition props is None true ho toh indented branch execute; otherwise else/next statement

**Source L74:** DataError(f'Row {row_number}: missing properties; unexpected source schema') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L75:** date_element mein result store karta hai: props.find ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L76:** raw_date mein result store karta hai: date_element is not None true ho toh date_element.text, otherwise None choose karta hai

**Source L77:** Potentially failing work ko exception-handling block mein start karta hai

**Source L78:** Condition raw_date is None or not re.fullmatch('\\d{4}-\\d{2}-\\d{2}(?:T.*)?', raw_date) true ho toh indented branch execute; otherwise else/next statement

**Source L79:** ValueError('invalid ISO date') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L80:** observed_on mein result store karta hai: date.fromisoformat: ISO YYYY-MM-DD string ko date object mein parse karta hai

**Source L81:** ValueError handler; error ko stated recovery/rethrow path deta hai

**Source L82:** findings.append: one item list mein add karta hai

**Source L83:** Current loop iteration ke remaining statements skip; next item par jaata hai

**Source L84:** Condition expected_year is not None and observed_on.year != expected_year true ho toh indented branch execute; otherwise else/next statement

**Source L85:** DataError(f'Date {observed_on} lies outside requested year {expected_year}') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L86:** Condition not any((props.find(f'{{{DATA}}}{field}') is not None for field in TENORS)) true ho toh indented branch execute; otherwise else/next statement

**Source L87:** findings.append: one item list mein add karta hai

**Source L88:** Condition observed_on.weekday() >= 5 true ho toh indented branch execute; otherwise else/next statement

**Source L89:** findings.append: one item list mein add karta hai

**Source L90:** Har TENORS.items() item ko (field, months) assign karke indented body repeat karta hai

**Source L91:** elements mein result store karta hai: props.findall ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L92:** Condition len(elements) > 1 true ho toh indented branch execute; otherwise else/next statement

**Source L93:** DataError(f'Row {row_number}: duplicate XML element {field}') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L94:** element mein result store karta hai: elements true ho toh elements[0], otherwise None choose karta hai

**Source L95:** raw_value mein result store karta hai: element is not None and element.text true ho toh element.text.strip(), otherwise None choose karta hai

**Source L96:** Condition element is not None and element.get(f'{{{META}}}null') == 'true' true ho toh indented branch execute; otherwise else/next statement

**Source L97:** raw_value mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L98:** rate mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L99:** status mein result store karta hai: literal value 'valid' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L100:** Condition not raw_value or raw_value.upper() in {'N/A', 'NA', 'NULL'} true ho toh indented branch execute; otherwise else/next statement

**Source L101:** status mein result store karta hai: literal value 'missing' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L102:** findings.append: one item list mein add karta hai

**Source L103:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L104:** Potentially failing work ko exception-handling block mein start karta hai

**Source L105:** value mein result store karta hai: Decimal(raw_value) aur Decimal(100) par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L106:** Condition not value.is_finite() true ho toh indented branch execute; otherwise else/next statement

**Source L107:** InvalidOperation raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L108:** rate mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L109:** Condition not math.isfinite(rate) true ho toh indented branch execute; otherwise else/next statement

**Source L110:** InvalidOperation raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L111:** (InvalidOperation, ValueError, OverflowError) handler; error ko stated recovery/rethrow path deta hai

**Source L112:** (status, rate) mein result store karta hai: Ordered values/grouping ('invalid', None) construct karta hai

**Source L113:** findings.append: one item list mein add karta hai

**Source L114:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L115:** Condition not rules.min_rate <= rate <= rules.max_rate true ho toh indented branch execute; otherwise else/next statement

**Source L116:** status mein result store karta hai: literal value 'out_of_range' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L117:** findings.append: one item list mein add karta hai

**Source L118:** rate mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L119:** candidates[observed_on, months].append: one item list mein add karta hai

**Source L120:** observations mein result store karta hai: Ordered values/grouping [] construct karta hai

**Source L121:** Har sorted(candidates.items()) item ko (key, group) assign karke indented body repeat karta hai

**Source L122:** first mein result store karta hai: group se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta

**Source L123:** Condition len(group) > 1 true ho toh indented branch execute; otherwise else/next statement

**Source L124:** signatures mein result store karta hai: Comprehension: o ko group se iterate; har retained item se (o.rate, o.quality_status, o.raw_value if o.rate is None else None) banata hai

**Source L125:** Condition len(signatures) > 1 true ho toh indented branch execute; otherwise else/next statement

**Source L126:** first mein result store karta hai: replace: existing dataclass ki specified fields badal kar new instance banata hai

**Source L127:** findings.append: one item list mein add karta hai

**Source L128:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L129:** findings.append: one item list mein add karta hai

**Source L130:** observations.append: one item list mein add karta hai

**Source L131:** Condition not observations true ho toh indented branch execute; otherwise else/next statement

**Source L132:** DataError('No records with valid observation dates') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L133:** Condition expected_dates is not None true ho toh indented branch execute; otherwise else/next statement

**Source L134:** Condition not expected_dates or any((type(day) is not date for day in expected_dates)) true ho toh indented branch execute; otherwise else/next statement

**Source L135:** ValueError('Expected publication dates must be a non-empty set of dates') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L136:** Condition expected_year is not None and any((day.year != expected_year for day in expected_dates)) true ho toh indented branch execute; otherwise else/next statement

**Source L137:** ValueError('Publication calendar contains dates outside the requested year') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L138:** observed_dates mein result store karta hai: Comprehension: o ko observations se iterate; har retained item se o.observed_on banata hai

**Source L139:** Har sorted(expected_dates - observed_dates) item ko absent assign karke indented body repeat karta hai

**Source L140:** findings.append: one item list mein add karta hai

**Source L141:** Har TENORS.values() item ko months assign karke indented body repeat karta hai

**Source L142:** previous mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L143:** streak mein result store karta hai: literal value 0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L144:** Har (o for o in observations if o.tenor_months == months) item ko current assign karke indented body repeat karta hai

**Source L145:** Condition current.rate is None true ho toh indented branch execute; otherwise else/next statement

**Source L146:** (previous, streak) mein result store karta hai: Ordered values/grouping (None, 0) construct karta hai

**Source L147:** Current loop iteration ke remaining statements skip; next item par jaata hai

**Source L148:** Condition previous is not None true ho toh indented branch execute; otherwise else/next statement

**Source L149:** change_bps mein result store karta hai: current.rate - previous.rate aur 10000 par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L150:** Condition abs(change_bps) > rules.jump_bps and (not math.isclose(abs(change_bps), rules.jump_bps, abs_tol=1e-09)) true ho toh indented branch execute; otherwise else/next statement

**Source L151:** findings.append: one item list mein add karta hai

**Source L152:** streak mein result store karta hai: current.rate == previous.rate true ho toh streak + 1, otherwise 1 choose karta hai

**Source L153:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L154:** streak mein result store karta hai: literal value 1 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L155:** Condition streak == rules.stale_run_length true ho toh indented branch execute; otherwise else/next statement

**Source L156:** findings.append: one item list mein add karta hai

**Source L157:** previous mein result store karta hai: existing variable current ki value reuse karta hai; new model fitting imply nahi hoti

**Source L158:** Caller ko return deta hai: ParseResult ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

### immutable_write

> Algorithm ko samjho: Exclusive xb create existing file overwrite ko rokta hai. Same bytes already present ho toh harmless replay; different bytes same path par integrity error. Filesystem atomicity full distributed storage guarantee nahi.

Source: [src/fi_platform/pipeline.py#L27](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pipeline.py#L27). Exact source lines 27-34.

```python
0027 | def immutable_write(path: Path, payload: bytes) -> None:
0028 |     path.parent.mkdir(parents=True, exist_ok=True)
0029 |     try:
0030 |         with path.open("xb") as file:
0031 |             file.write(payload)
0032 |     except FileExistsError:
0033 |         if path.read_bytes() != payload:
0034 |             raise ValueError(f"Immutable artifact has changed: {path}")
```

**Source L27:** Function immutable_write(path: Path, payload: bytes) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L28:** path.parent.mkdir ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L29:** Potentially failing work ko exception-handling block mein start karta hai

**Source L30:** Context-managed resource: path.open('xb') as file; exit/error par context cleanup semantics apply

**Source L31:** file.write ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L32:** FileExistsError handler; error ko stated recovery/rethrow path deta hai

**Source L33:** Condition path.read_bytes() != payload true ho toh indented branch execute; otherwise else/next statement

**Source L34:** ValueError(f'Immutable artifact has changed: {path}') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

### ingest

> Algorithm ko samjho: Raw SHA + source/parser/rules/year ka canonical identity hash dataset_id deta hai. Raw payload/manifest pehle immutable save; SQL transaction new source/series/dataset/observations/findings writes. Existing identity replay detects; failed transaction rollback/error run status se traceable hai.

Source: [src/fi_platform/pipeline.py#L37](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pipeline.py#L37). Exact source lines 37-111.

```python
0037 | def ingest(engine: Engine, payload: bytes, source_url: str, artifact_root: Path,
0038 |            rules: QualityRules | None = None, expected_year: int | None = None,
0039 |            synthetic: bool = False, expected_dates: set[date] | None = None) -> dict:
0040 |     """Single-writer ingestion. Revisions and rule changes get new dataset IDs.
0041 |
0042 |     Constraints reject concurrent conflicting inserts. Retry an aborted run;
0043 |     this increment does not implement a distributed ingestion scheduler.
0044 |     """
0045 |     rules = rules or QualityRules()
0046 |     started, run_id = utc_now(), str(uuid4())
0047 |     sha = hashlib.sha256(payload).hexdigest()
0048 |     source_id = "synthetic_treasury_fixture" if synthetic else "us_treasury_par"
0049 |     processing_config = rules.to_dict()
0050 |     if expected_dates is not None:
0051 |         processing_config["expected_dates"] = sorted(str(day) for day in expected_dates)
0052 |     rules_json = json.dumps(processing_config, sort_keys=True)
0053 |     identity = json.dumps({"sha": sha, "source": source_id, "url": source_url,
0054 |                            "parser": PARSER_VERSION, "rules": processing_config,
0055 |                            "year": expected_year}, sort_keys=True)
0056 |     dataset_id = hashlib.sha256(identity.encode()).hexdigest()
0057 |     raw_relative = Path("raw") / f"{sha}.xml"
0058 |     immutable_write(artifact_root / raw_relative, payload)
0059 |     manifest = {"run_id": run_id, "dataset_id": dataset_id, "raw_sha256": sha,
0060 |                 "source_url": source_url, "retrieved_or_imported_at": started.isoformat(),
0061 |                 "timestamp_semantics": "pipeline receipt/import time, not historical publication time",
0062 |                 "is_synthetic": synthetic, "parser_version": PARSER_VERSION,
0063 |                 "rules": processing_config, "raw_path": raw_relative.as_posix()}
0064 |     immutable_write(artifact_root / "manifests" / f"{run_id}.json",
0065 |                     json.dumps(manifest, indent=2).encode())
0066 |     run_base = {"run_id": run_id, "started_at": started, "source_url": source_url, "raw_sha256": sha}
0067 |     try:
0068 |         parsed = parse_xml(payload, rules, expected_year, expected_dates)
0069 |         with engine.begin() as conn:
0070 |             exists = conn.execute(select(db.datasets.c.dataset_id).where(db.datasets.c.dataset_id == dataset_id)).scalar_one_or_none()
0071 |             if exists is None:
0072 |                 if conn.execute(select(db.sources.c.source_id).where(db.sources.c.source_id == source_id)).scalar_one_or_none() is None:
0073 |                     conn.execute(db.sources.insert(), {"source_id": source_id, "name": "Synthetic test fixtures" if synthetic else "U.S. Treasury par yields", "methodology_url": METHOD_URL})
0074 |                 for field, months in TENORS.items():
0075 |                     series_id = f"{source_id}:{field}"
0076 |                     if conn.execute(select(db.series.c.series_id).where(db.series.c.series_id == series_id)).scalar_one_or_none() is None:
0077 |                         conn.execute(db.series.insert(), {"series_id": series_id, "source_id": source_id,
0078 |                             "source_field": field, "tenor_months": months, "currency": "USD",
0079 |                             "quote_type": "par_yield", "raw_unit": "percent", "normalised_unit": "decimal"})
0080 |                 conn.execute(db.datasets.insert(), {"dataset_id": dataset_id, "source_id": source_id,
0081 |                     "raw_sha256": sha, "raw_path": raw_relative.as_posix(), "source_url": source_url,
0082 |                     "retrieved_at": started, "parser_version": PARSER_VERSION, "rules_json": rules_json,
0083 |                     "is_synthetic": synthetic, "expected_year": expected_year, "source_rows": parsed.source_rows})
0084 |                 fields = {months: field for field, months in TENORS.items()}
0085 |                 conn.execute(db.observations.insert(), [{"dataset_id": dataset_id,
0086 |                     "series_id": f"{source_id}:{fields[o.tenor_months]}", "observed_on": o.observed_on,
0087 |                     "rate": o.rate, "raw_value": o.raw_value, "quality_status": o.quality_status,
0088 |                     "source_row": o.source_row} for o in parsed.observations])
0089 |                 if parsed.findings:
0090 |                     conn.execute(db.findings.insert(), [{"dataset_id": dataset_id, "finding_number": i,
0091 |                         **asdict(f)} for i, f in enumerate(parsed.findings, 1)])
0092 |             status = "replayed" if exists else "completed"
0093 |             conn.execute(db.runs.insert(), {**run_base, "dataset_id": dataset_id, "finished_at": utc_now(),
0094 |                 "status": status, "message": f"{len(parsed.observations)} observations; {len(parsed.findings)} findings"})
0095 |     except Exception as exc:
0096 |         try:
0097 |             with engine.begin() as conn:
0098 |                 conn.execute(db.runs.insert(), {**run_base, "dataset_id": None, "finished_at": utc_now(),
0099 |                     "status": "failed", "message": f"{type(exc).__name__}: ingestion rejected; see application log"})
0100 |         except Exception:
0101 |             LOG.error("Could not persist failed-run record; run_id=%s", run_id)
0102 |         LOG.error("Ingestion failed; run_id=%s; error_type=%s", run_id, type(exc).__name__)
0103 |         raise
0104 |     dates = [o.observed_on for o in parsed.observations]
0105 |     result = {"run_id": run_id, "dataset_id": dataset_id, "status": status,
0106 |         "source_rows": parsed.source_rows, "observations": len(parsed.observations),
0107 |         "valid_observations": sum(o.rate is not None for o in parsed.observations),
0108 |         "start_date": str(min(dates)), "end_date": str(max(dates)),
0109 |         "findings": dict(Counter(f.category for f in parsed.findings)), "synthetic": synthetic}
0110 |     LOG.info("Ingestion %s: %s observations, dataset %s", status, len(parsed.observations), dataset_id[:12])
0111 |     return result
```

**Source L37:** Function ingest(engine: Engine, payload: bytes, source_url: str, artifact_root: Path, rules: QualityRules | None=None, expected_year: int | None=None, synthetic: bool=False, expected_dates: set[date] | None=None) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L38:** QualityRules aur None par element-wise OR operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L39:** set[date] aur None par element-wise OR operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L40:** literal value 'Single-writer ingestion. Revisions and rule changes get new dataset IDs.\n\n    Constraints reject concurrent conflicting inserts. Retry an aborted run;\n    this increment does not implement a distributed ingestion scheduler.\n    ' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L42:** Line 40 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L43:** Line 40 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L44:** Line 40 ke Expr statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**Source L45:** rules mein result store karta hai: rules or QualityRules() logical conditions combine karta hai; and/or short-circuit scalar logic hai

**Source L46:** (started, run_id) mein result store karta hai: Ordered values/grouping (utc_now(), str(uuid4())) construct karta hai

**Source L47:** sha mein result store karta hai: hashlib.sha256(payload).hexdigest: digest ka hexadecimal text deta hai

**Source L48:** source_id mein result store karta hai: synthetic true ho toh 'synthetic_treasury_fixture', otherwise 'us_treasury_par' choose karta hai

**Source L49:** processing_config mein result store karta hai: rules.to_dict: table/series ko dictionary/records mein convert karta hai

**Source L50:** Condition expected_dates is not None true ho toh indented branch execute; otherwise else/next statement

**Source L51:** processing_config['expected_dates'] mein result store karta hai: sorted: declared key/order ke according sequence sort karta hai

**Source L52:** rules_json mein result store karta hai: json.dumps: Python object ko readable JSON text mein serialise karta hai

**Source L53:** identity mein result store karta hai: json.dumps: Python object ko readable JSON text mein serialise karta hai

**Source L54:** existing variable processing_config ki value reuse karta hai; new model fitting imply nahi hoti; previous multiline statement ka continued part

**Source L55:** Argument sort_keys: literal value True set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L56:** dataset_id mein result store karta hai: hashlib.sha256(identity.encode()).hexdigest: digest ka hexadecimal text deta hai

**Source L57:** raw_relative mein result store karta hai: Path('raw') aur f'{sha}.xml' par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L58:** immutable_write ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L59:** manifest mein result store karta hai: Named fields ka dictionary banata hai: 'run_id', 'dataset_id', 'raw_sha256', 'source_url', 'retrieved_or_imported_at', 'timestamp_semantics', 'is_synthetic', 'parser_version', 'rules', 'raw_path'

**Source L60:** literal value 'retrieved_or_imported_at' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L61:** literal value 'pipeline receipt/import time, not historical publication time' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L62:** literal value 'parser_version' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L63:** raw_relative.as_posix ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; previous multiline statement ka continued part

**Source L64:** immutable_write ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L65:** Argument indent: literal value 2 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L66:** run_base mein result store karta hai: Named fields ka dictionary banata hai: 'run_id', 'started_at', 'source_url', 'raw_sha256'

**Source L67:** Potentially failing work ko exception-handling block mein start karta hai

**Source L68:** parsed mein result store karta hai: parse_xml ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L69:** Context-managed resource: engine.begin() as conn; exit/error par context cleanup semantics apply

**Source L70:** exists mein result store karta hai: conn.execute(select(db.datasets.c.dataset_id).where(db.datasets.c.dataset_id == dataset_id)).scalar_one_or_none ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L71:** Condition exists is None true ho toh indented branch execute; otherwise else/next statement

**Source L72:** Condition conn.execute(select(db.sources.c.source_id).where(db.sources.c.source_id == source_id)).scalar_one_or_none() is None true ho toh indented branch execute; otherwise else/next statement

**Source L73:** conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L74:** Har TENORS.items() item ko (field, months) assign karke indented body repeat karta hai

**Source L75:** series_id mein result store karta hai: f-string mein braces ke expressions substitute karke labelled message/path banata hai; formatting calculation precision ko tabhi badalti hai jab value overwrite ho

**Source L76:** Condition conn.execute(select(db.series.c.series_id).where(db.series.c.series_id == series_id)).scalar_one_or_none() is None true ho toh indented branch execute; otherwise else/next statement

**Source L77:** conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L78:** literal value 'source_field' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L79:** literal value 'normalised_unit' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L80:** conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L81:** raw_relative.as_posix ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; previous multiline statement ka continued part

**Source L82:** literal value 'parser_version' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L83:** parsed ka attribute source_rows read karta hai; previous multiline statement ka continued part

**Source L84:** fields mein result store karta hai: Comprehension: (field, months) ko TENORS.items() se iterate; har retained item se months: field mapping entry banata hai

**Source L85:** conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L86:** f-string mein braces ke expressions substitute karke labelled message/path banata hai; formatting calculation precision ko tabhi badalti hai jab value overwrite ho; previous multiline statement ka continued part

**Source L87:** literal value 'quality_status' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L88:** parsed ka attribute observations read karta hai; previous multiline statement ka continued part

**Source L89:** Condition parsed.findings true ho toh indented branch execute; otherwise else/next statement

**Source L90:** conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L91:** enumerate: items ke saath position index deta hai; previous multiline statement ka continued part

**Source L92:** status mein result store karta hai: exists true ho toh 'replayed', otherwise 'completed' choose karta hai

**Source L93:** conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L94:** f-string mein braces ke expressions substitute karke labelled message/path banata hai; formatting calculation precision ko tabhi badalti hai jab value overwrite ho; previous multiline statement ka continued part

**Source L95:** Exception handler; error ko stated recovery/rethrow path deta hai

**Source L96:** Potentially failing work ko exception-handling block mein start karta hai

**Source L97:** Context-managed resource: engine.begin() as conn; exit/error par context cleanup semantics apply

**Source L98:** conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L99:** f-string mein braces ke expressions substitute karke labelled message/path banata hai; formatting calculation precision ko tabhi badalti hai jab value overwrite ho; previous multiline statement ka continued part

**Source L100:** Exception handler; error ko stated recovery/rethrow path deta hai

**Source L101:** LOG.error ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L102:** LOG.error ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L103:** current exception raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L104:** dates mein result store karta hai: Comprehension: o ko parsed.observations se iterate; har retained item se o.observed_on banata hai

**Source L105:** result mein result store karta hai: Named fields ka dictionary banata hai: 'run_id', 'dataset_id', 'status', 'source_rows', 'observations', 'valid_observations', 'start_date', 'end_date', 'findings', 'synthetic'

**Source L106:** len: items/rows ki count leta hai; previous multiline statement ka continued part

**Source L107:** sum: terms add karta hai; previous multiline statement ka continued part

**Source L108:** str: text representation banata hai; previous multiline statement ka continued part

**Source L109:** dict: dictionary banata/copy karta hai; previous multiline statement ka continued part

**Source L110:** LOG.info ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L111:** Caller ko return deta hai: existing variable result ki value reuse karta hai; new model fitting imply nahi hoti

## 7. Interview questions aur suggested answers

### 1. Missing data fill kyun nahi ki?

Missing ko NULL + quality finding ke saath retain kiya. Zero/forward fill original observation nahi hota aur return distribution/curve fit badal sakta hai.

### 2. Hash kya prove karta hai?

Same bytes ki identity/integrity. Hash alone economic correctness, original publication time ya externally signed provenance prove nahi karta.

### 3. Database rows CSV se zyada kyun?

Database prior versions retain karta hai. Research extraction explicitly one selected annual version use karti hai; versions pool karna double counting hoga.

### 4. Par yield aur spot rate same hain?

Nahi. Par yield coupon bond ko par par price karne wala coupon hai. Zero rate ek single payment ki discounting describe karta hai; conversion M2 karta hai.

### 5. Daily job aur notebook mein difference?

Daily GitHub workflow public ingestion run karta hai. Notebook saved historical research inputs read karta hai. Dashboard availability bhi separate Codespace lifecycle hai.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: 0.0425 ko percent aur bp mein likho.

Pehle khud solve karo. Checkpoint: 4.25%; level 425 bp. 0.0425 se 0.0430 move +5 bp hai.

### Exercise 2: Tenor/date duplicate assertion hata do toh kya risk?

Pehle khud solve karo. Checkpoint: Equivalent/revised rows silently aggregate ho sakti hain. Assertion ka purpose unique research panel preserve karna hai.

### Exercise 3: NULL ko zero fill kiye bina missing rows count karo.

Pehle khud solve karo. Checkpoint: history.rate.isna().sum(); saved baseline 10. Valid count notna().sum() = 40,010.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 01_M1_M2_Interactive_Walkthrough.ipynb --minimum-plots 7 --output-dir .tmp/learning-rerun-m1
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/m1_data_engine.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m1_data_engine.md)

[artifacts/history_audit/coverage_report.json](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/history_audit/coverage_report.json)

[docs/history_backfill.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/history_backfill.md)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
