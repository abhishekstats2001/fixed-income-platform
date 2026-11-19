# M9 | Market-data exceptions aur investigation history

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [08_M9_Exception_Monitoring_Walkthrough.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/08_M9_Exception_Monitoring_Walkthrough.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

M9 real market observation ko statistically unusual flag se distinguish karta hai. Rules absolute jumps, lagged z/robust-z, repeated quotes, missing data aur curve shape changes detect karte hain. Rule hit allegation nahi; investigation candidate hai.

Notebook public historical cases ko open rakhta hai. Resolve/reopen demonstration explicitly synthetic fixture aur disposable in-memory ledger par hota hai. Version checks and hash-linked events history overwrite ko detect karte hain.

## 2. Input se output tak flow

Versioned quotes/calendar -> lagged rule metrics -> deterministic case identity -> open candidates -> controlled review transitions -> append-only event evidence -> integrity export.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### Lagged standardisation

Current change ko prior-window mean/std se compare karte hain. Current outlier ko own denominator mein include karna detection dilute karega.

### Robust z

Median and MAD-based scale outliers se less sensitive ho sakta hai. Zero historical scale ko explicit boundary treatment chahiye.

### Stale candidate

Repeated quote genuine quiet/low-rate market mein possible hai. First threshold crossing per episode count, every following day new error nahi.

### Rule overlap

One date/tenor can trigger multiple categories; category counts distinct erroneous quotes ka count nahi.

### Optimistic concurrency

Expected event version match karna stale reviewer update block karta hai. Version conflict par overwrite forbidden.

### Integrity

Hash-linked ledger edits detect karta hai under recorded trusted hashes; administrator-controlled full rewrite ke against independent signatures nahi.

## 4. Actual recorded results: kya conclude kar sakte hain

Notebook thresholds default jump 25bp and z4.0; policy sensitivity15/25/40bp compares daily-move flags only, all-rule accuracy nahi.

Synthetic demonstration import -> start_review -> comment -> resolve -> reopen -> resolve produces6 events including initial event. Reimport inserted0 proves idempotent case import.

Final assertions preserve historical input hashes, require synthetic targets detected and keep all public investigation statuses open. No bulk public-case resolution performed.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: M9 - Market-data exceptions and investigation history

Cell ka kaam / result ka meaning: Input byte hashes taken before study; later equality proves notebook did not mutate selected inputs. This is integrity evidence, not economic validity proof.

# M9 - Market-data exceptions and investigation history

This walkthrough recalculates configurable rules on the public Treasury archive,
then demonstrates investigations **only on labelled synthetic fixtures**.
An alert is a review candidate, not a confirmed data error. Multiple rules may
flag the same observation. The saved HTML desk is read-only; the CLI updates its
separate investigation database. All earlier milestone limitations remain.


```python
001 | from pathlib import Path
002 | import sys, json, hashlib, copy
003 | from dataclasses import replace
004 | import numpy as np
005 | import pandas as pd
006 | import matplotlib.pyplot as plt
007 | from IPython.display import display
008 | ROOT = Path.cwd()
009 | if not (ROOT/'src/fi_platform').exists(): ROOT = ROOT.parent
010 | sys.path.insert(0, str(ROOT/'src'))
011 | from fi_platform.exceptions.detector import Policy, detect
012 | from fi_platform.exceptions.service import study_request, load_history
013 | from fi_platform.exceptions.ledger import initialize, import_run, review, export_ledger
014 | from fi_platform.database import make_engine
015 | plt.rcParams.update({'figure.figsize':(11,4.5), 'axes.spines.top':False, 'axes.spines.right':False})
016 | INPUTS = [ROOT/'data/history/demo.db', ROOT/'artifacts/history_audit/history_observations.csv']
017 | before = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in INPUTS}
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** sys, json, hashlib, copy import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** dataclasses se replace import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L004:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L005:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L006:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L007:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L008:** ROOT mein result store karta hai: Path.cwd: current notebook/process directory leta hai

**L009:** Condition not (ROOT / 'src/fi_platform').exists() true ho toh indented branch execute; otherwise else/next statement; ROOT mein result store karta hai: ROOT ka attribute parent read karta hai

**L010:** sys.path.insert: specified index par item insert karta hai

**L011:** fi_platform.exceptions.detector se Policy, detect import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L012:** fi_platform.exceptions.service se study_request, load_history import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L013:** fi_platform.exceptions.ledger se initialize, import_run, review, export_ledger import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L014:** fi_platform.database se make_engine import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L015:** plt.rcParams.update: named entries supplied values se update karta hai

**L016:** INPUTS mein result store karta hai: Ordered values/grouping [ROOT / 'data/history/demo.db', ROOT / 'artifacts/history_audit/history_observations.csv'] construct karta hai

**L017:** before mein result store karta hai: Comprehension: p ko INPUTS se iterate; har retained item se p.name: hashlib.sha256(p.read_bytes()).hexdigest() mapping entry banata hai

#### Saved notebook outputs (not recomputed by this PDF build)

Is cell ka saved visible output nahi; imports/controls/variables later cells ko state supply karte hain. No output does not mean no execution.

> Interpretation / interview mein bolne layak: Input byte hashes taken before study; later equality proves notebook did not mutate selected inputs. This is integrity evidence, not economic validity proof.

### Cell 4: Editable controls

Cell ka kaam / result ka meaning: SELECTED_TENOR120 means 10Y, not 120 years. Absolute jump 25bp and z4 are policy heuristics, not universal legal data limits.

## Editable controls
Rates are decimal annual yields; changes are basis points. 25 bp is 0.25 percentage
point. Keep dates inside the audited archive. Lookback and minimum-history settings
apply to prior contiguous valid changes; missing/conflicting data restarts them.

```python
001 | SELECTED_TENOR = 120  # months; try 24, 60 or 360
002 | JUMP_BPS = 25.0
003 | Z_THRESHOLD = 4.0
004 | request = json.loads((ROOT/'config/exceptions/study.json').read_text())
005 | request['policy'].update(jump_bps=JUMP_BPS, z_threshold=Z_THRESHOLD)
006 | policy = Policy(**request['policy'])
```

#### Line-by-line explanation

**L001:** SELECTED_TENOR mein result store karta hai: literal value 120 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** JUMP_BPS mein result store karta hai: literal value 25.0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L003:** Z_THRESHOLD mein result store karta hai: literal value 4.0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L004:** request mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L005:** request['policy'].update: named entries supplied values se update karta hai

**L006:** policy mein result store karta hai: Policy ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

#### Saved notebook outputs (not recomputed by this PDF build)

Is cell ka saved visible output nahi; imports/controls/variables later cells ko state supply karte hain. No output does not mean no execution.

> Interpretation / interview mein bolne layak: SELECTED_TENOR120 means 10Y, not 120 years. Absolute jump 25bp and z4 are policy heuristics, not universal legal data limits.

### Cell 5

Cell ka kaam / result ka meaning: Public study and synthetic fixtures separate outputs. Initial rows show open candidates and threshold provenance, not confirmed market-data errors.

```python
001 | public, fixtures, provenance = study_request(request, ROOT/'config/exceptions')
002 | cases = pd.DataFrame(public['cases'])
003 | metrics = pd.DataFrame(public['metrics'])
004 | metrics['date'] = pd.to_datetime(metrics['observed_on'])
005 | selected = metrics[metrics.tenor_months == SELECTED_TENOR].copy()
006 | display(pd.DataFrame([{'input_rows':provenance['input_rows'], 'expected_dates':provenance['expected_calendar_dates'],
007 |                        'historical_alerts':len(cases), 'synthetic_scenarios':len(fixtures)}]))
008 | display(cases[['observed_on','instrument','category','absolute_change_bps','standardized_change','threshold','investigation_status']].head(12))
```

#### Line-by-line explanation

**L001:** (public, fixtures, provenance) mein result store karta hai: study_request: exception policy ko public history aur separately synthetic fixtures par run karta hai

**L002:** cases mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L003:** metrics mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L004:** metrics['date'] mein result store karta hai: pd.to_datetime: date values ko pandas datetime axis/filter ke liye convert karta hai

**L005:** selected mein result store karta hai: metrics[metrics.tenor_months == SELECTED_TENOR].copy: separate data copy banata hai so subsequent display edits parent ko alter na karein

**L006:** display: already computed object ko notebook output mein render karta hai

**L007:** literal value 'synthetic_scenarios' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**L008:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
   input_rows  expected_dates  historical_alerts  synthetic_scenarios
0       40020            4001                478                   10
```

```text
   observed_on instrument             category  absolute_change_bps  \
0   2010-05-06        240        zscore_breach                 20.0
1   2010-05-06          3        zscore_breach                  4.0
2   2010-05-06        360        zscore_breach                 20.0
3   2010-05-06          6        zscore_breach                  6.0
4   2010-10-11         12  missing_observation                  NaN
5   2010-10-11        120  missing_observation                  NaN
6   2010-10-11         24  missing_observation                  NaN
7   2010-10-11        240  missing_observation                  NaN
8   2010-10-11          3  missing_observation                  NaN
9   2010-10-11         36  missing_observation                  NaN
10  2010-10-11        360  missing_observation                  NaN
11  2010-10-11          6  missing_observation                  NaN

    standardized_change  threshold investigation_status
0             -4.037284        4.0                 open
1             -4.050000        4.0                 open
2             -4.220988        4.0                 open
3             -5.747557        4.0                 open
4                   NaN        0.0                 open
5                   NaN        0.0                 open
6                   NaN        0.0                 open
7                   NaN        0.0                 open
8                   NaN        0.0                 open
9                   NaN        0.0                 open
10                  NaN        0.0                 open
11                  NaN        0.0                 open
```

> Interpretation / interview mein bolne layak: Public study and synthetic fixtures separate outputs. Initial rows show open candidates and threshold provenance, not confirmed market-data errors.

### Cell 7: Historical candidates

Cell ka kaam / result ka meaning: Overlapping rules may flag same observation; total bars not number of unique bad quotes.

## Historical candidates
The normalized archive cannot reveal duplicates already collapsed upstream.
Zero duplicate flags therefore do not certify original-source uniqueness. The ten
null observations on 2010-10-11 are on a date outside the reference publication
calendar; the date is flagged separately, without inventing a missing expected day.

```python
001 | counts = cases.category.value_counts().sort_values()
002 | ax = counts.plot.barh(color='#277f8e')
003 | ax.set(title='Historical rule flags - overlapping candidates, not confirmed errors', xlabel='Number of flags')
004 | plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** counts mein result store karta hai: cases.category.value_counts().sort_values: specified value(s) ke according rows order karta hai

**L002:** ax mein result store karta hai: counts.plot.barh: horizontal bar chart banata hai

**L003:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L004:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M9 / cell7 / original saved PNG](assets/08_M9_Exception_Monitoring_Walkthrough_cell07_output00.png)

> Interpretation / interview mein bolne layak: Overlapping rules may flag same observation; total bars not number of unique bad quotes.

### Cell 8

Cell ka kaam / result ka meaning: Year heatmap reflects regimes and rule triggers, not comparable institutional error frequency without context.

```python
001 | yearly = pd.crosstab(cases.observed_on.str[:4], cases.category)
002 | fig, ax = plt.subplots(figsize=(12,5))
003 | im = ax.imshow(yearly.to_numpy(), aspect='auto', cmap='YlGnBu')
004 | ax.set_xticks(range(len(yearly.columns)), yearly.columns, rotation=40, ha='right')
005 | ax.set_yticks(range(len(yearly.index)), yearly.index)
006 | ax.set_title('Flag counts by year and rule')
007 | fig.colorbar(im, ax=ax, label='Flags'); plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** yearly mein result store karta hai: pd.crosstab ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** im mein result store karta hai: ax.imshow: matrix ko colour-coded image/heatmap banata hai

**L004:** ax.set_xticks: x tick locations and optional labels set karta hai

**L005:** ax.set_yticks: y tick locations and optional labels set karta hai

**L006:** ax.set_title: plot title set karta hai

**L007:** fig.colorbar: colour scale ki value legend add karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M9 / cell8 / original saved PNG](assets/08_M9_Exception_Monitoring_Walkthrough_cell08_output00.png)

> Interpretation / interview mein bolne layak: Year heatmap reflects regimes and rule triggers, not comparable institutional error frequency without context.

### Cell 9

Cell ka kaam / result ka meaning: Yieldpercent and changebp axes have different scaling. Threshold lines show absolute move policy; genuine events can cross them.

```python
001 | fig, axes = plt.subplots(2,1,figsize=(12,6),sharex=True)
002 | axes[0].plot(selected.date, selected.rate_decimal*100, color='#245b80', linewidth=.8)
003 | axes[0].set(ylabel='Yield (%)',title=f'{SELECTED_TENOR}M public Treasury yield and contiguous daily moves')
004 | axes[1].plot(selected.date, selected.change_bps, color='#277f8e', linewidth=.65)
005 | for value in (-JUMP_BPS,JUMP_BPS): axes[1].axhline(value,color='#bc4b3d',ls='--')
006 | axes[1].set_ylabel('Change (bp)'); plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** axes[0].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L003:** axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L004:** axes[1].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L005:** Har (-JUMP_BPS, JUMP_BPS) item ko value assign karke indented body repeat karta hai; axes[1].axhline: horizontal benchmark/threshold line draw karta hai

**L006:** axes[1].set_ylabel: y-axis label/units set karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M9 / cell9 / original saved PNG](assets/08_M9_Exception_Monitoring_Walkthrough_cell09_output00.png)

> Interpretation / interview mein bolne layak: Yieldpercent and changebp axes have different scaling. Threshold lines show absolute move policy; genuine events can cross them.

### Cell 11: Causal standardized changes and curve slope

Cell ka kaam / result ka meaning: Conventional/robust z respond differently to prior outliers. Repeated-quote episodes require investigation; stale-candidate bars are not proven failures.

## Causal standardized changes and curve slope
Both scales use only the preceding valid changes, never the current move. The
conventional score uses sample standard deviation; the robust score uses
1.4826 times median absolute deviation. A 1 bp scale floor prevents division by
zero. The 10Y-2Y rule flags changes in slope, not inversion itself.

```python
001 | fig, axes = plt.subplots(1,2,figsize=(12,4))
002 | axes[0].scatter(selected.z_score,selected.robust_z,s=6,alpha=.35,color='#277f8e')
003 | axes[0].set(xlabel='Lagged conventional z',ylabel='Lagged robust z',title=f'{SELECTED_TENOR}M standardized moves')
004 | stale = cases[cases.category == 'stale_candidate'].groupby('instrument').size()
005 | stale.plot.bar(ax=axes[1],color='#d49a35')
006 | axes[1].set(title='Repeated-quote episodes: candidates only',xlabel='Tenor (months)',ylabel='First threshold crossing per episode')
007 | plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L002:** axes[0].scatter: paired values ke points draw karta hai

**L003:** axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L004:** stale mein result store karta hai: cases[cases.category == 'stale_candidate'].groupby('instrument').size ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L005:** stale.plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L006:** axes[1].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M9 / cell11 / original saved PNG](assets/08_M9_Exception_Monitoring_Walkthrough_cell11_output00.png)

> Interpretation / interview mein bolne layak: Conventional/robust z respond differently to prior outliers. Repeated-quote episodes require investigation; stale-candidate bars are not proven failures.

### Cell 12

Cell ka kaam / result ka meaning: 10Y-2Y negative slope is inversion, not an error by itself. Slope-change rule targets sudden shape movement, with temporal gaps separately controlled.

```python
001 | wide = metrics.pivot(index='date',columns='tenor_months',values='rate_decimal')
002 | slope = (wide[120]-wide[24])*10000
003 | fig, axes = plt.subplots(2,1,figsize=(12,6),sharex=True)
004 | axes[0].plot(slope.index,slope,color='#245b80'); axes[0].axhline(0,color='gray',ls=':')
005 | axes[0].set(title='10Y minus 2Y slope: inversion alone is not a data error',ylabel='Slope (bp)')
006 | axes[1].plot(slope.index,slope.diff(),color='#277f8e',linewidth=.7)
007 | for value in (-policy.slope_change_bps,policy.slope_change_bps): axes[1].axhline(value,color='#bc4b3d',ls='--')
008 | axes[1].set_ylabel('Slope change (bp)'); plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** wide mein result store karta hai: metrics.pivot: unique index/column pairs ko wide table banata hai; duplicates par error possible

**L002:** slope mein result store karta hai: wide[120] - wide[24] aur 10000 par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L003:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** axes[0].plot: x/y values plot karta hai; labels/units supplied arguments mein hain; axes[0].axhline: horizontal benchmark/threshold line draw karta hai

**L005:** axes[0].set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L006:** axes[1].plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L007:** Har (-policy.slope_change_bps, policy.slope_change_bps) item ko value assign karke indented body repeat karta hai; axes[1].axhline: horizontal benchmark/threshold line draw karta hai

**L008:** axes[1].set_ylabel: y-axis label/units set karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M9 / cell12 / original saved PNG](assets/08_M9_Exception_Monitoring_Walkthrough_cell12_output00.png)

> Interpretation / interview mein bolne layak: 10Y-2Y negative slope is inversion, not an error by itself. Slope-change rule targets sudden shape movement, with temporal gaps separately controlled.

### Cell 14: Controlled detection and investigation

Cell ka kaam / result ka meaning: Each synthetic scenario has explicit expected category/date. Detection success tests designed rule behavior, not real-data accuracy.

## Controlled detection and investigation
Ten deliberately injected scenarios exercise all eight required rule families,
including missing whole dates and both equivalent/conflicting duplicates. Passing
these tests is not a measured precision/recall result on real error labels.

```python
001 | bench = pd.DataFrame([{k:f[k] for k in ('name','expected_category','expected_date','detected')} for f in fixtures])
002 | display(bench)
003 | ax = bench.set_index('name').detected.astype(int).plot.bar(color='#277f8e')
004 | ax.set(ylim=(0,1.2),yticks=[0,1],ylabel='Expected target rule detected',title='Synthetic acceptance scenarios - not actual institutional events')
005 | plt.xticks(rotation=35,ha='right'); plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** bench mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** ax mein result store karta hai: bench.set_index('name').detected.astype(int).plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L004:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** plt.xticks ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
            name       expected_category expected_date  detected
0           jump       day_over_day_move    2024-05-21      True
1         zscore           zscore_breach    2024-05-21      True
2         robust         abnormal_change    2024-05-21      True
3          slope      curve_slope_change    2024-05-21      True
4  missing_quote     missing_observation    2024-05-21      True
5   missing_date     missing_observation    2024-05-21      True
6          stale         stale_candidate    2024-06-03      True
7      duplicate   duplicate_observation    2024-05-21      True
8       conflict   duplicate_observation    2024-05-21      True
9       maturity  maturity_inconsistency    2024-05-21      True
```

![M9 / cell14 / original saved PNG](assets/08_M9_Exception_Monitoring_Walkthrough_cell14_output01.png)

> Interpretation / interview mein bolne layak: Each synthetic scenario has explicit expected category/date. Detection success tests designed rule behavior, not real-data accuracy.

### Cell 15

Cell ka kaam / result ka meaning: All review mutations use disposable sqlite:// and a synthetic case. Six events preserve resolve/reopen history; idempotent reimport adds zero duplicates.

```python
001 | engine = make_engine('sqlite://')  # disposable in-memory demonstration only
002 | initialize(engine)
003 | fixture = fixtures[0]; cid = fixture['matched_case_id']
004 | import_run(engine,fixture['report'])
005 | actions = [('start_review',None),('comment',None),('resolve','confirmed_synthetic_injection'),('reopen',None),('resolve','confirmed_synthetic_injection')]
006 | for version,(action,resolution) in enumerate(actions):
007 |     review(engine,cid,version,action,'notebook_synthetic_demo','Controlled injected jump; demonstration only.',resolution)
008 | assert import_run(engine,fixture['report'])['inserted'] == 0
009 | snapshot = export_ledger(engine); engine.dispose()
010 | history = pd.DataFrame([e for e in snapshot['events'] if e['case_id'] == cid])
011 | display(history[['version','action','status','actor','resolution']])
012 | levels = {'open':0,'in_review':1,'resolved':2}
013 | fig, ax = plt.subplots(figsize=(11,4))
014 | ax.plot(history.version,history.status.map(levels),marker='o',color='#277f8e')
015 | ax.set(yticks=[0,1,2],yticklabels=['open','in_review','resolved'],xlabel='Event version',title='Synthetic investigation: append history, resolve and reopen')
016 | ax.set_xticks(history.version,history.action,rotation=25,ha='right')
017 | plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** engine mein result store karta hai: make_engine: configured SQLAlchemy database connection engine banata hai

**L002:** initialize: disposable/current supplied ledger schema initialise karta hai

**L003:** fixture mein result store karta hai: fixtures se index/key/mask [0] select karta hai; parent object ko yahan change nahi karta; cid mein result store karta hai: fixture se index/key/mask ['matched_case_id'] select karta hai; parent object ko yahan change nahi karta

**L004:** import_run: run/case evidence idempotently ledger mein imports karta hai

**L005:** actions mein result store karta hai: Ordered values/grouping [('start_review', None), ('comment', None), ('resolve', 'confirmed_synthetic_injection'), ('reopen', None), ('resolve', 'confirmed_synthetic_injection')] construct karta hai

**L006:** Har enumerate(actions) item ko (version, (action, resolution)) assign karke indented body repeat karta hai

**L007:** review: expected-version checked investigation action append karta hai

**L008:** Condition import_run(engine, fixture['report'])['inserted'] == 0 true hona required hai; false par AssertionError se cell/check stop hota hai

**L009:** snapshot mein result store karta hai: export_ledger: event-chain integrity verify karke ledger snapshot deta hai; engine.dispose: SQL engine connection resources release karta hai

**L010:** history mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L011:** display: already computed object ko notebook output mein render karta hai

**L012:** levels mein result store karta hai: Named fields ka dictionary banata hai: 'open', 'in_review', 'resolved'

**L013:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L014:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L015:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L016:** ax.set_xticks: x tick locations and optional labels set karta hai

**L017:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
   version        action     status                    actor  \
0        0      detected       open                   system
1        1  start_review  in_review  notebook_synthetic_demo
2        2       comment  in_review  notebook_synthetic_demo
3        3       resolve   resolved  notebook_synthetic_demo
4        4        reopen  in_review  notebook_synthetic_demo
5        5       resolve   resolved  notebook_synthetic_demo

                      resolution
0                            NaN
1                            NaN
2                            NaN
3  confirmed_synthetic_injection
4                            NaN
5  confirmed_synthetic_injection
```

![M9 / cell15 / original saved PNG](assets/08_M9_Exception_Monitoring_Walkthrough_cell15_output01.png)

> Interpretation / interview mein bolne layak: All review mutations use disposable sqlite:// and a synthetic case. Six events preserve resolve/reopen history; idempotent reimport adds zero duplicates.

### Cell 17: Threshold sensitivity

Cell ka kaam / result ka meaning: Only jump threshold varies; lowered threshold produces more absolute-move flags. Other controls unchanged, so cannot interpret this as full-policy accuracy curve.

## Threshold sensitivity
This is a retrospective policy illustration, not optimized calibration. Changing
the policy creates a distinct versioned batch. Reviews on previous batches remain
preserved; repeated imports of the same batch do not reset investigations.

```python
001 | quotes, calendar, _ = load_history(request,ROOT/'config/exceptions')
002 | from datetime import date
003 | comparison=[]
004 | for threshold in [15.,25.,40.]:
005 |     result = detect(quotes,calendar,replace(policy,jump_bps=threshold),date.fromisoformat(request['start']),
006 |                     date.fromisoformat(request['end']),public['snapshot_id'])
007 |     comparison.append({'threshold_bp':threshold,'daily_move_flags':sum(c['category']=='day_over_day_move' for c in result['cases'])})
008 | comparison = pd.DataFrame(comparison)
009 | display(comparison)
010 | ax = comparison.set_index('threshold_bp').daily_move_flags.plot.bar(color='#245b80')
011 | ax.set(xlabel='Absolute daily-move threshold (bp)',ylabel='Flags',title='Policy sensitivity: daily-move rule only')
012 | plt.xticks(rotation=0); plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** (quotes, calendar, _) mein result store karta hai: load_history ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L002:** datetime se date import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** comparison mein result store karta hai: Ordered values/grouping [] construct karta hai

**L004:** Har [15.0, 25.0, 40.0] item ko threshold assign karke indented body repeat karta hai

**L005:** result mein result store karta hai: detect: lagged threshold rules se investigation candidates aur metrics banata hai

**L006:** date.fromisoformat: ISO YYYY-MM-DD string ko date object mein parse karta hai; previous multiline statement ka continued part

**L007:** comparison.append: one item list mein add karta hai

**L008:** comparison mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L009:** display: already computed object ko notebook output mein render karta hai

**L010:** ax mein result store karta hai: comparison.set_index('threshold_bp').daily_move_flags.plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L011:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L012:** plt.xticks ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
   threshold_bp  daily_move_flags
0          15.0               437
1          25.0                49
2          40.0                 3
```

![M9 / cell17 / original saved PNG](assets/08_M9_Exception_Monitoring_Walkthrough_cell17_output01.png)

> Interpretation / interview mein bolne layak: Only jump threshold varies; lowered threshold produces more absolute-move flags. Other controls unchanged, so cannot interpret this as full-policy accuracy curve.

### Cell 18

Cell ka kaam / result ka meaning: Final assertions verify unchanged hashes, synthetic detections, public cases still open and valid ledger history. No real unresolved public case was silently closed.

```python
001 | assert before == {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in INPUTS}
002 | assert all(f['detected'] for f in fixtures)
003 | assert all(c['investigation_status']=='open' for c in public['cases'])
004 | assert snapshot['integrity_verified'] and len(history)==6
005 | print('Verified: inputs unchanged; all synthetic controls detected; historical cases remain open.')
006 | print('Read-only desk: artifacts/m9_exceptions/study/desk/exception_desk.html')
007 | print('Persistent study ledger: artifacts/m9_exceptions/study/investigations.db')
008 | print('Investigation CLI instructions: docs/m9_exception_monitoring.md')
```

#### Line-by-line explanation

**L001:** Condition before == {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in INPUTS} true hona required hai; false par AssertionError se cell/check stop hota hai

**L002:** Condition all((f['detected'] for f in fixtures)) true hona required hai; false par AssertionError se cell/check stop hota hai

**L003:** Condition all((c['investigation_status'] == 'open' for c in public['cases'])) true hona required hai; false par AssertionError se cell/check stop hota hai

**L004:** Condition snapshot['integrity_verified'] and len(history) == 6 true hona required hai; false par AssertionError se cell/check stop hota hai

**L005:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L006:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L007:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L008:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
Verified: inputs unchanged; all synthetic controls detected; historical cases remain open.
Read-only desk: artifacts/m9_exceptions/study/desk/exception_desk.html
Persistent study ledger: artifacts/m9_exceptions/study/investigations.db
Investigation CLI instructions: docs/m9_exception_monitoring.md
```

> Interpretation / interview mein bolne layak: Final assertions verify unchanged hashes, synthetic detections, public cases still open and valid ledger history. No real unresolved public case was silently closed.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### standardized

> Algorithm ko samjho: Prior window sample mean/SD and median/MAD define conventional and robust innovation scores. Zero scale boundary handled explicitly; current candidate does not inflate prior baseline.

Source: [src/fi_platform/exceptions/detector.py#L53](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/exceptions/detector.py#L53). Exact source lines 53-60.

```python
0053 | def standardized(change,history,policy):
0054 |     if len(history)<policy.minimum_history:return None,None,None
0055 |     x=np.asarray(history,dtype=float);mean=float(x.mean());sd=float(x.std(ddof=1));median=float(np.median(x))
0056 |     robust_scale=1.4826*float(np.median(np.abs(x-median)))
0057 |     return ((change-mean)/max(sd,policy.scale_floor_bps),
0058 |             (change-median)/max(robust_scale,policy.scale_floor_bps),
0059 |             {'observations':len(x),'mean_change_bps':mean,'sample_std_bps':sd,'median_change_bps':median,
0060 |              'mad_scaled_bps':robust_scale,'scale_floor_bps':policy.scale_floor_bps})
```

**Source L53:** Function standardized(change, history, policy) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L54:** Condition len(history) < policy.minimum_history true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: Ordered values/grouping (None, None, None) construct karta hai

**Source L55:** x mein result store karta hai: np.asarray: input ko numerical array view/copy mein convert karta hai; mean mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; sd mein result store karta hai: float: scalar ko floating-point number mein convert karta hai; median mein result store karta hai: float: scalar ko floating-point number mein convert karta hai

**Source L56:** robust_scale mein result store karta hai: 1.4826 aur float(np.median(np.abs(x - median))) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L57:** Caller ko return deta hai: Ordered values/grouping ((change - mean) / max(sd, policy.scale_floor_bps), (change - median) / max(robust_scale, policy.scale_floor_bps), {'observations': len(x), 'mean_change_bps': mean, 'sample_std_bps': sd, 'median_change_bps': median, 'mad_scaled_bps': robust_scale, 'scale_floor_bps': policy.scale_floor_bps}) construct karta hai

**Source L58:** change - median aur max(robust_scale, policy.scale_floor_bps) par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L59:** Named fields ka dictionary banata hai: 'observations', 'mean_change_bps', 'sample_std_bps', 'median_change_bps', 'mad_scaled_bps', 'scale_floor_bps'; previous multiline statement ka continued part

**Source L60:** policy ka attribute scale_floor_bps read karta hai; previous multiline statement ka continued part

### review

> Algorithm ko samjho: Load and verify current case/event chain; expected version guards concurrent updates. Legal state transition and evidence/resolution requirements enforced. New event appended and case state updated transactionally; prior event not deleted.

Source: [src/fi_platform/exceptions/ledger.py#L93](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/exceptions/ledger.py#L93). Exact source lines 93-120.

```python
0093 | def review(engine,case_id,expected_version,action,actor,note,resolution=None):
0094 |     if type(expected_version) is not int or expected_version<0:raise ValueError('Expected version must be a nonnegative integer')
0095 |     if not isinstance(actor,str) or not actor.strip() or not isinstance(note,str) or not note.strip():raise ValueError('Actor and investigation note required')
0096 |     if action not in ('start_review','comment','resolve','reopen'):raise ValueError('Unknown review action')
0097 |     allowed_resolutions=('confirmed_data_error','valid_market_move','false_positive','confirmed_synthetic_injection')
0098 |     if (action=='resolve' and resolution not in allowed_resolutions) or (action!='resolve' and resolution is not None):raise ValueError('Invalid resolution/action')
0099 |     with engine.begin() as conn:
0100 |         case,evidence,history=_verified(conn,case_id)
0101 |         if case['version']!=expected_version:raise ValueError('Stale case version; reload before reviewing')
0102 |         status=case['status']
0103 |         if action=='start_review':
0104 |             if status!='open':raise ValueError('Only an open case can start review')
0105 |             status='in_review'
0106 |         elif action=='resolve':
0107 |             if status!='in_review':raise ValueError('Resolve requires an active investigation')
0108 |             if resolution=='confirmed_synthetic_injection' and not case['is_synthetic']:raise ValueError('Synthetic resolution forbidden for public history')
0109 |             if case['is_synthetic'] and resolution=='confirmed_data_error':raise ValueError('Use explicit synthetic resolution for synthetic evidence')
0110 |             status='resolved'
0111 |         elif action=='reopen':
0112 |             if status!='resolved':raise ValueError('Only a resolved case can reopen')
0113 |             status='in_review'
0114 |         version=expected_version+1
0115 |         event=event_payload(case_id,version,action,actor.strip(),note.strip(),status,resolution,case['last_hash'],case['evidence_hash'],now())
0116 |         h=digest(event)
0117 |         result=conn.execute(update(cases).where(cases.c.case_id==case_id,cases.c.version==expected_version).values(status=status,version=version,last_hash=h))
0118 |         if result.rowcount!=1:raise ValueError('Concurrent review conflict; reload case')
0119 |         conn.execute(insert(events).values(case_id=case_id,version=version,event_json=canonical(event),event_hash=h))
0120 |     return event
```

**Source L93:** Function review(engine, case_id, expected_version, action, actor, note, resolution=None) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L94:** Condition type(expected_version) is not int or expected_version < 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Expected version must be a nonnegative integer') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L95:** Condition not isinstance(actor, str) or not actor.strip() or (not isinstance(note, str)) or (not note.strip()) true ho toh indented branch execute; otherwise else/next statement; ValueError('Actor and investigation note required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L96:** Condition action not in ('start_review', 'comment', 'resolve', 'reopen') true ho toh indented branch execute; otherwise else/next statement; ValueError('Unknown review action') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L97:** allowed_resolutions mein result store karta hai: Ordered values/grouping ('confirmed_data_error', 'valid_market_move', 'false_positive', 'confirmed_synthetic_injection') construct karta hai

**Source L98:** Condition action == 'resolve' and resolution not in allowed_resolutions or (action != 'resolve' and resolution is not None) true ho toh indented branch execute; otherwise else/next statement; ValueError('Invalid resolution/action') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L99:** Context-managed resource: engine.begin() as conn; exit/error par context cleanup semantics apply

**Source L100:** (case, evidence, history) mein result store karta hai: _verified ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L101:** Condition case['version'] != expected_version true ho toh indented branch execute; otherwise else/next statement; ValueError('Stale case version; reload before reviewing') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L102:** status mein result store karta hai: case se index/key/mask ['status'] select karta hai; parent object ko yahan change nahi karta

**Source L103:** Condition action == 'start_review' true ho toh indented branch execute; otherwise else/next statement

**Source L104:** Condition status != 'open' true ho toh indented branch execute; otherwise else/next statement; ValueError('Only an open case can start review') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L105:** status mein result store karta hai: literal value 'in_review' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L106:** Condition action == 'resolve' true ho toh indented branch execute; otherwise else/next statement

**Source L107:** Condition status != 'in_review' true ho toh indented branch execute; otherwise else/next statement; ValueError('Resolve requires an active investigation') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L108:** Condition resolution == 'confirmed_synthetic_injection' and (not case['is_synthetic']) true ho toh indented branch execute; otherwise else/next statement; ValueError('Synthetic resolution forbidden for public history') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L109:** Condition case['is_synthetic'] and resolution == 'confirmed_data_error' true ho toh indented branch execute; otherwise else/next statement; ValueError('Use explicit synthetic resolution for synthetic evidence') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L110:** status mein result store karta hai: literal value 'resolved' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L111:** Condition action == 'reopen' true ho toh indented branch execute; otherwise else/next statement

**Source L112:** Condition status != 'resolved' true ho toh indented branch execute; otherwise else/next statement; ValueError('Only a resolved case can reopen') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L113:** status mein result store karta hai: literal value 'in_review' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L114:** version mein result store karta hai: expected_version aur 1 par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L115:** event mein result store karta hai: event_payload ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L116:** h mein result store karta hai: digest ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L117:** result mein result store karta hai: conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L118:** Condition result.rowcount != 1 true ho toh indented branch execute; otherwise else/next statement; ValueError('Concurrent review conflict; reload case') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L119:** conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L120:** Caller ko return deta hai: existing variable event ki value reuse karta hai; new model fitting imply nahi hoti

### detect

> Algorithm ko samjho: Expected calendar and unique quote map align observations; compute contiguous changes and lagged standards. Absolute jump,robust z,stale episode,missing/date/slope rules create deterministic evidence cases. One observation can have overlapping flags; unresolved real cases remain candidates.

Source: [src/fi_platform/exceptions/detector.py#L63](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/exceptions/detector.py#L63). Exact source lines 63-156.

```python
0063 | def detect(quotes,calendar,policy,start,end,snapshot_id,is_synthetic=False,checked_at=None):
0064 |     if type(is_synthetic) is not bool or not start<=end or not snapshot_id:raise ValueError('Invalid run identity/date scope')
0065 |     calendar=list(calendar)
0066 |     if not calendar or any(type(d) is not date for d in calendar):raise ValueError('Explicit publication calendar required')
0067 |     expected=sorted(set(calendar))
0068 |     if not any(start<=d<=end for d in expected):raise ValueError('No expected dates in requested scope')
0069 |     checked_at=checked_at or datetime.now(timezone.utc)
0070 |     if checked_at.tzinfo is None:raise ValueError('Aware detection timestamp required')
0071 |     groups=defaultdict(list);ids=set()
0072 |     for q in quotes:
0073 |         if type(q.day) is not date or q.tenor not in TENORS or not q.record_id or q.record_id in ids:raise ValueError('Invalid quote key/duplicate record identity')
0074 |         ids.add(q.record_id)
0075 |         if q.day<=end:groups[q.day,q.tenor].append(q)
0076 |     dates=sorted({d for d in expected if d<=end}|{d for d,_ in groups});expected_set=set(expected)
0077 |     policy_id=digest({'version':VERSION,**asdict(policy)})
0078 |     cases=[];metrics=[];previous={};histories={t:deque(maxlen=policy.lookback) for t in TENORS};streaks={t:0 for t in TENORS}
0079 |     previous_slope=None
0080 |     def emit(day,tenor,category,previous_value,current_value,change,standard,threshold,units,details,severity='warning'):
0081 |         if not start<=day<=end:return
0082 |         identity={'snapshot_id':snapshot_id,'policy_id':policy_id,'start':str(start),'end':str(end),'day':str(day),'instrument':str(tenor),'category':category,'is_synthetic':is_synthetic}
0083 |         cases.append({'case_id':digest(identity),'snapshot_id':snapshot_id,'policy_id':policy_id,'source_kind':'synthetic' if is_synthetic else 'public_history',
0084 |                       'is_synthetic':is_synthetic,'observed_on':str(day),'instrument':str(tenor),
0085 |                       'previous_observation':previous_value,'current_observation':current_value,
0086 |                       'signed_change_bps':change,'absolute_change_bps':abs(change) if change is not None else None,
0087 |                       'standardized_change':standard,'threshold':threshold,'threshold_units':units,
0088 |                       'category':category,'severity':severity,'timestamp':checked_at.astimezone(timezone.utc).isoformat(),
0089 |                       'investigation_status':'open','details':details})
0090 |     for day in dates:
0091 |         scheduled=day in expected_set;current={};day_previous=previous.copy()
0092 |         if not scheduled:emit(day,'curve','unexpected_date',None,None,None,None,0,'unexpected records',{'reason':'Source date is outside the supplied publication calendar; not automatically an error.'})
0093 |         for tenor in TENORS:
0094 |             group=groups.get((day,tenor),[])
0095 |             if not group and not scheduled:continue
0096 |             prev=previous.get(tenor);prior=None if prev is None else {'date':str(prev[0]),'rate_decimal':prev[1]}
0097 |             valid=[q for q in group if q.rate is not None and isinstance(q.rate,(float,int)) and not isinstance(q.rate,bool) and math.isfinite(q.rate) and policy.min_rate<=q.rate<=policy.max_rate and q.quality_status=='valid']
0098 |             signatures={(q.rate if q.rate is None or (isinstance(q.rate,(float,int)) and math.isfinite(q.rate)) else 'nonfinite',q.quality_status) for q in group}
0099 |             conflict=len(signatures)>1
0100 |             value=valid[0].rate if valid and len(valid)==len(group) and not conflict else None
0101 |             now={'date':str(day),'rate_decimal':value,'record_ids':[q.record_id for q in group],
0102 |                  'source_observations':[{'record_id':q.record_id,'rate':q.rate if q.rate is None or isinstance(q.rate,(int,float)) and math.isfinite(q.rate) else str(q.rate),
0103 |                                          'quality_status':q.quality_status} for q in group]}
0104 |             if len(group)>1:
0105 |                 emit(day,tenor,'duplicate_observation',prior,now,None,None,1,'records per date/tenor',
0106 |                      {'count':len(group),'conflicting':conflict,'handling':'quarantined' if conflict else 'equivalent records collapsed for calculation'},'error' if conflict else 'warning')
0107 |             if value is None:
0108 |                 category='missing_observation' if not group or all(q.rate is None for q in group) else 'invalid_observation'
0109 |                 reason='absent_expected_record' if not group else 'conflicting_duplicate' if conflict else 'null_source_value' if all(q.rate is None for q in group) else 'invalid_or_quarantined_value'
0110 |                 emit(day,tenor,category,prior,now,None,None,0,'missing/invalid values',{'reason':reason,'expected_publication_date':scheduled},'error')
0111 |                 if scheduled:previous.pop(tenor,None);histories[tenor].clear();streaks[tenor]=0
0112 |                 continue
0113 |             current[tenor]=value
0114 |             if not scheduled:continue
0115 |             change=None if prev is None else (value-prev[1])*10000
0116 |             z=robust=baseline=None
0117 |             if change is not None:
0118 |                 z,robust,baseline=standardized(change,histories[tenor],policy)
0119 |                 detail={'previous_date':str(prev[0]),'baseline':baseline,'history_excludes_current_change':True}
0120 |                 if breach(change,policy.jump_bps):emit(day,tenor,'day_over_day_move',prior,now,change,z,policy.jump_bps,'bp',detail)
0121 |                 if z is not None and breach(z,policy.z_threshold):emit(day,tenor,'zscore_breach',prior,now,change,z,policy.z_threshold,'standard deviations',detail)
0122 |                 if robust is not None and breach(robust,policy.robust_z_threshold):emit(day,tenor,'abnormal_change',prior,now,change,robust,policy.robust_z_threshold,'robust standardized deviations',detail)
0123 |                 streaks[tenor]=streaks[tenor]+1 if abs(change)<=policy.stale_tolerance_bps else 1
0124 |             else:streaks[tenor]=1
0125 |             if streaks[tenor]==policy.stale_observations:
0126 |                 emit(day,tenor,'stale_candidate',prior,now,change,z,policy.stale_observations,'consecutive expected observations',
0127 |                      {'streak':streaks[tenor],'tolerance_bps':policy.stale_tolerance_bps,'meaning':'Repeated quotes may be genuine or rounded; not proven stale or late publication.'})
0128 |             if start<=day<=end:metrics.append({'observed_on':str(day),'tenor_months':tenor,'rate_decimal':value,'change_bps':change,
0129 |                                               'z_score':z,'robust_z':robust,'prior_changes':len(histories[tenor]),'stale_streak':streaks[tenor]})
0130 |             if change is not None:histories[tenor].append(change)
0131 |             previous[tenor]=(day,value)
0132 |         if not scheduled:continue
0133 |         slope=(current[120]-current[24])*10000 if 120 in current and 24 in current else None
0134 |         if slope is not None and previous_slope is not None and breach(slope-previous_slope[1],policy.slope_change_bps):
0135 |             emit(day,'120M-24M','curve_slope_change',{'date':str(previous_slope[0]),'slope_bps':previous_slope[1]},
0136 |                  {'date':str(day),'slope_bps':slope},slope-previous_slope[1],None,policy.slope_change_bps,'bp of 10Y-2Y slope',{'inversion_alone_is_not_an_error':True})
0137 |         previous_slope=(day,slope) if slope is not None else None
0138 |         for left,mid,right in zip(TENORS,TENORS[1:],TENORS[2:]):
0139 |             if all(t in current for t in (left,mid,right)):
0140 |                 interpolated=current[left]+(current[right]-current[left])*(mid-left)/(right-left)
0141 |                 deviation=(current[mid]-interpolated)*10000
0142 |                 if breach(deviation,policy.maturity_residual_bps):
0143 |                     prev=day_previous.get(mid)
0144 |                     prior={'date':str(prev[0]),'rate_decimal':prev[1]} if prev else None
0145 |                     change=(current[mid]-prev[1])*10000 if prev else None
0146 |                     emit(day,mid,'maturity_inconsistency',prior,{'date':str(day),'rate_decimal':current[mid]},change,None,
0147 |                          policy.maturity_residual_bps,'bp versus adjacent-tenor straight line',
0148 |                          {'left_months':left,'right_months':right,'reference_rate_decimal':interpolated,'signed_residual_bps':deviation,
0149 |                           'absolute_residual_bps':abs(deviation),'meaning':'Curve-shape candidate, not a monotonicity/no-arbitrage test or confirmed error.'})
0150 |     cases.sort(key=lambda c:(c['observed_on'],c['instrument'],c['category']))
0151 |     return {'detector_version':VERSION,'policy':asdict(policy),'policy_id':policy_id,'snapshot_id':snapshot_id,'is_synthetic':is_synthetic,
0152 |             'start':str(start),'end':str(end),'checked_at':checked_at.astimezone(timezone.utc).isoformat(),'cases':cases,'metrics':metrics,
0153 |             'limitations':['Calendar is explicit; no missing-weekday guessing. Source dates outside it are separately flagged.',
0154 |                            'Temporal baselines use only earlier contiguous expected observations and reset on missing/conflicted data.',
0155 |                            'Large moves, repeated values and curve curvature may be genuine. No historical alert is automatically confirmed.',
0156 |                            'Selected normalized historical vintages cannot reconstruct duplicates already collapsed upstream; original M1 raw evidence remains available.']}
```

**Source L63:** Function detect(quotes, calendar, policy, start, end, snapshot_id, is_synthetic=False, checked_at=None) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L64:** Condition type(is_synthetic) is not bool or not start <= end or (not snapshot_id) true ho toh indented branch execute; otherwise else/next statement; ValueError('Invalid run identity/date scope') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L65:** calendar mein result store karta hai: list: iterable ko list banata hai

**Source L66:** Condition not calendar or any((type(d) is not date for d in calendar)) true ho toh indented branch execute; otherwise else/next statement; ValueError('Explicit publication calendar required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L67:** expected mein result store karta hai: sorted: declared key/order ke according sequence sort karta hai

**Source L68:** Condition not any((start <= d <= end for d in expected)) true ho toh indented branch execute; otherwise else/next statement; ValueError('No expected dates in requested scope') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L69:** checked_at mein result store karta hai: checked_at or datetime.now(timezone.utc) logical conditions combine karta hai; and/or short-circuit scalar logic hai

**Source L70:** Condition checked_at.tzinfo is None true ho toh indented branch execute; otherwise else/next statement; ValueError('Aware detection timestamp required') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L71:** groups mein result store karta hai: defaultdict ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; ids mein result store karta hai: set: unique values ka set banata hai

**Source L72:** Har quotes item ko q assign karke indented body repeat karta hai

**Source L73:** Condition type(q.day) is not date or q.tenor not in TENORS or (not q.record_id) or (q.record_id in ids) true ho toh indented branch execute; otherwise else/next statement; ValueError('Invalid quote key/duplicate record identity') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L74:** ids.add ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L75:** Condition q.day <= end true ho toh indented branch execute; otherwise else/next statement; groups[q.day, q.tenor].append: one item list mein add karta hai

**Source L76:** dates mein result store karta hai: sorted: declared key/order ke according sequence sort karta hai; expected_set mein result store karta hai: set: unique values ka set banata hai

**Source L77:** policy_id mein result store karta hai: digest ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L78:** cases mein result store karta hai: Ordered values/grouping [] construct karta hai; metrics mein result store karta hai: Ordered values/grouping [] construct karta hai; previous mein result store karta hai: Named fields ka dictionary banata hai: ; histories mein result store karta hai: Comprehension: t ko TENORS se iterate; har retained item se t: deque(maxlen=policy.lookback) mapping entry banata hai; streaks mein result store karta hai: Comprehension: t ko TENORS se iterate; har retained item se t: 0 mapping entry banata hai

**Source L79:** previous_slope mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L80:** Function emit(day, tenor, category, previous_value, current_value, change, standard, threshold, units, details, severity='warning') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L81:** Condition not start <= day <= end true ho toh indented branch execute; otherwise else/next statement; Caller ko return deta hai: None

**Source L82:** identity mein result store karta hai: Named fields ka dictionary banata hai: 'snapshot_id', 'policy_id', 'start', 'end', 'day', 'instrument', 'category', 'is_synthetic'

**Source L83:** cases.append: one item list mein add karta hai

**Source L84:** literal value 'is_synthetic' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L85:** literal value 'previous_observation' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L86:** change is not None true ho toh abs(change), otherwise None choose karta hai; previous multiline statement ka continued part

**Source L87:** literal value 'standardized_change' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L88:** checked_at.astimezone(timezone.utc).isoformat ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; previous multiline statement ka continued part

**Source L89:** literal value 'investigation_status' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L90:** Har dates item ko day assign karke indented body repeat karta hai

**Source L91:** scheduled mein result store karta hai: Comparison day in expected_set ka boolean/mask result calculate karta hai; current mein result store karta hai: Named fields ka dictionary banata hai: ; day_previous mein result store karta hai: previous.copy: separate data copy banata hai so subsequent display edits parent ko alter na karein

**Source L92:** Condition not scheduled true ho toh indented branch execute; otherwise else/next statement; emit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L93:** Har TENORS item ko tenor assign karke indented body repeat karta hai

**Source L94:** group mein result store karta hai: groups.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai

**Source L95:** Condition not group and (not scheduled) true ho toh indented branch execute; otherwise else/next statement; Current loop iteration ke remaining statements skip; next item par jaata hai

**Source L96:** prev mein result store karta hai: previous.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai; prior mein result store karta hai: prev is None true ho toh None, otherwise {'date': str(prev[0]), 'rate_decimal': prev[1]} choose karta hai

**Source L97:** valid mein result store karta hai: Comprehension: q ko group se iterate aur q.rate is not None and isinstance(q.rate, (float, int)) and (not isinstance(q.rate, bool)) and math.isfinite(q.rate) and (policy.min_rate <= q.rate <= policy.max_rate) and (q.quality_status == 'valid') filter; har retained item se q banata hai

**Source L98:** signatures mein result store karta hai: Comprehension: q ko group se iterate; har retained item se (q.rate if q.rate is None or (isinstance(q.rate, (float, int)) and math.isfinite(q.rate)) else 'nonfinite', q.quality_status) banata hai

**Source L99:** conflict mein result store karta hai: Comparison len(signatures) > 1 ka boolean/mask result calculate karta hai

**Source L100:** value mein result store karta hai: valid and len(valid) == len(group) and (not conflict) true ho toh valid[0].rate, otherwise None choose karta hai

**Source L101:** now mein result store karta hai: Named fields ka dictionary banata hai: 'date', 'rate_decimal', 'record_ids', 'source_observations'

**Source L102:** Comprehension: q ko group se iterate; har retained item se {'record_id': q.record_id, 'rate': q.rate if q.rate is None or (isinstance(q.rate, (int, float)) and math.isfinite(q.rate)) else str(q.rate), 'quality_status': q.quality_status} banata hai; previous multiline statement ka continued part

**Source L103:** literal value 'quality_status' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L104:** Condition len(group) > 1 true ho toh indented branch execute; otherwise else/next statement

**Source L105:** emit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L106:** Named fields ka dictionary banata hai: 'count', 'conflicting', 'handling'; previous multiline statement ka continued part

**Source L107:** Condition value is None true ho toh indented branch execute; otherwise else/next statement

**Source L108:** category mein result store karta hai: not group or all((q.rate is None for q in group)) true ho toh 'missing_observation', otherwise 'invalid_observation' choose karta hai

**Source L109:** reason mein result store karta hai: not group true ho toh 'absent_expected_record', otherwise 'conflicting_duplicate' if conflict else 'null_source_value' if all((q.rate is None for q in group)) else 'invalid_or_quarantined_value' choose karta hai

**Source L110:** emit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L111:** Condition scheduled true ho toh indented branch execute; otherwise else/next statement; previous.pop ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; histories[tenor].clear ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; streaks[tenor] mein result store karta hai: literal value 0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L112:** Current loop iteration ke remaining statements skip; next item par jaata hai

**Source L113:** current[tenor] mein result store karta hai: existing variable value ki value reuse karta hai; new model fitting imply nahi hoti

**Source L114:** Condition not scheduled true ho toh indented branch execute; otherwise else/next statement; Current loop iteration ke remaining statements skip; next item par jaata hai

**Source L115:** change mein result store karta hai: prev is None true ho toh None, otherwise (value - prev[1]) * 10000 choose karta hai

**Source L116:** z, robust, baseline mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L117:** Condition change is not None true ho toh indented branch execute; otherwise else/next statement

**Source L118:** (z, robust, baseline) mein result store karta hai: standardized ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L119:** detail mein result store karta hai: Named fields ka dictionary banata hai: 'previous_date', 'baseline', 'history_excludes_current_change'

**Source L120:** Condition breach(change, policy.jump_bps) true ho toh indented branch execute; otherwise else/next statement; emit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L121:** Condition z is not None and breach(z, policy.z_threshold) true ho toh indented branch execute; otherwise else/next statement; emit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L122:** Condition robust is not None and breach(robust, policy.robust_z_threshold) true ho toh indented branch execute; otherwise else/next statement; emit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L123:** streaks[tenor] mein result store karta hai: abs(change) <= policy.stale_tolerance_bps true ho toh streaks[tenor] + 1, otherwise 1 choose karta hai

**Source L124:** streaks[tenor] mein result store karta hai: literal value 1 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L125:** Condition streaks[tenor] == policy.stale_observations true ho toh indented branch execute; otherwise else/next statement

**Source L126:** emit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L127:** Named fields ka dictionary banata hai: 'streak', 'tolerance_bps', 'meaning'; previous multiline statement ka continued part

**Source L128:** Condition start <= day <= end true ho toh indented branch execute; otherwise else/next statement; metrics.append: one item list mein add karta hai

**Source L129:** len: items/rows ki count leta hai; previous multiline statement ka continued part

**Source L130:** Condition change is not None true ho toh indented branch execute; otherwise else/next statement; histories[tenor].append: one item list mein add karta hai

**Source L131:** previous[tenor] mein result store karta hai: Ordered values/grouping (day, value) construct karta hai

**Source L132:** Condition not scheduled true ho toh indented branch execute; otherwise else/next statement; Current loop iteration ke remaining statements skip; next item par jaata hai

**Source L133:** slope mein result store karta hai: 120 in current and 24 in current true ho toh (current[120] - current[24]) * 10000, otherwise None choose karta hai

**Source L134:** Condition slope is not None and previous_slope is not None and breach(slope - previous_slope[1], policy.slope_change_bps) true ho toh indented branch execute; otherwise else/next statement

**Source L135:** emit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L136:** Named fields ka dictionary banata hai: 'inversion_alone_is_not_an_error'; previous multiline statement ka continued part

**Source L137:** previous_slope mein result store karta hai: slope is not None true ho toh (day, slope), otherwise None choose karta hai

**Source L138:** Har zip(TENORS, TENORS[1:], TENORS[2:]) item ko (left, mid, right) assign karke indented body repeat karta hai

**Source L139:** Condition all((t in current for t in (left, mid, right))) true ho toh indented branch execute; otherwise else/next statement

**Source L140:** interpolated mein result store karta hai: current[left] aur (current[right] - current[left]) * (mid - left) / (right - left) par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L141:** deviation mein result store karta hai: current[mid] - interpolated aur 10000 par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L142:** Condition breach(deviation, policy.maturity_residual_bps) true ho toh indented branch execute; otherwise else/next statement

**Source L143:** prev mein result store karta hai: day_previous.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai

**Source L144:** prior mein result store karta hai: prev true ho toh {'date': str(prev[0]), 'rate_decimal': prev[1]}, otherwise None choose karta hai

**Source L145:** change mein result store karta hai: prev true ho toh (current[mid] - prev[1]) * 10000, otherwise None choose karta hai

**Source L146:** emit ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L147:** literal value 'bp versus adjacent-tenor straight line' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L148:** Named fields ka dictionary banata hai: 'left_months', 'right_months', 'reference_rate_decimal', 'signed_residual_bps', 'absolute_residual_bps', 'meaning'; previous multiline statement ka continued part

**Source L149:** literal value 'Curve-shape candidate, not a monotonicity/no-arbitrage test or confirmed error.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L150:** cases.sort ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L151:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'detector_version', 'policy', 'policy_id', 'snapshot_id', 'is_synthetic', 'start', 'end', 'checked_at', 'cases', 'metrics', 'limitations'

**Source L152:** checked_at.astimezone(timezone.utc).isoformat ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; previous multiline statement ka continued part

**Source L153:** Ordered values/grouping ['Calendar is explicit; no missing-weekday guessing. Source dates outside it are separately flagged.', 'Temporal baselines use only earlier contiguous expected observations and reset on missing/conflicted data.', 'Large moves, repeated values and curve curvature may be genuine. No historical alert is automatically confirmed.', 'Selected normalized historical vintages cannot reconstruct duplicates already collapsed upstream; original M1 raw evidence remains available.'] construct karta hai; previous multiline statement ka continued part

**Source L154:** literal value 'Temporal baselines use only earlier contiguous expected observations and reset on missing/conflicted data.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L155:** literal value 'Large moves, repeated values and curve curvature may be genuine. No historical alert is automatically confirmed.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L156:** literal value 'Selected normalized historical vintages cannot reconstruct duplicates already collapsed upstream; original M1 raw evidence remains available.' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

## 7. Interview questions aur suggested answers

### 1. Inverted curve data error?

No. Negative10Y-2Y slope genuine market state ho sakta hai; shape-change thresholds investigate, automatic correction nahi.

### 2. Precision/recall real data par?

True anomaly labels absent hain; real precision/recall claim nahi karunga. Synthetic fixtures only controlled detection coverage show karte hain.

### 3. Why reopen?

New evidence may invalidate earlier disposition. Append event preserves prior reasoning rather than deleting it.

### 4. Concurrent reviews kaise?

Expected version guard; one succeeds, stale request rejected and user reloads evidence.

### 5. Unchanged quote ko correct karoge?

Independent source/context evidence ke bina no. Flag retained and reviewed.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: Threshold25 se 40bp badhao.

Pehle khud solve karo. Checkpoint: Daily absolute-jump flags should not increase for unchanged inputs; other rule categories may remain unchanged.

### Exercise 2: Same fixture twice import karo.

Pehle khud solve karo. Checkpoint: Second import inserted0; no duplicate investigation case.

### Exercise 3: Synthetic resolution public case par copy karo?

Pehle khud solve karo. Checkpoint: Invalid: evidence belongs to controlled injected data, not public observation.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 08_M9_Exception_Monitoring_Walkthrough.ipynb --minimum-plots 8 --output-dir .tmp/learning-rerun-m9
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/m9_exception_monitoring.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m9_exception_monitoring.md)

[artifacts/m9_exceptions/verification.json](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/m9_exceptions/verification.json)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
