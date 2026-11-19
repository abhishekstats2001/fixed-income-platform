# M3 | Dated bonds, clean/dirty price, YTM aur swaps

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [02_M3_Pricing_Walkthrough.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/02_M3_Pricing_Walkthrough.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

M3 curve ko contractual instrument cash flows ke saath connect karta hai. Schedule, accrual convention, payment calendar aur settlement decide karte hain ki kaunsa cash flow buyer ko milega. Engine apne pricing formulas use karta hai; QuantLib calendars/day-count aur separate valuation comparisons provide karta hai.

Notebook synthetic bond/swap example ko freshly calculate karta hai aur saved Treasury research curve ka separately labelled example dikhata hai. Curve price aur quoted YTM price dono legitimate conventions hain; inke inputs same nahi hain.

## 2. Input se output tak flow

Instrument + schedule -> coupon/principal cash flows -> settlement entitlement -> curve or yield discounting -> dirty -> accrued subtraction -> clean -> inverse YTM; swaps use projection plus discount curves.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### Settlement discounting

PV at settlement = sum(CF_i*D(payment_i)/D(settlement)). Curve reference date ko settlement samajhne se systematic timing error aayega.

### Clean/dirty

Dirty buyer ka full value hai. Clean=dirty-accrued. Cash settlement comparison mein quoted per 100 aur face-scaled currency distinguish karo.

### YTM inverse problem

YTM root solver woh single yield dhundhta hai jo supplied clean price reproduce kare. Day count, frequency aur compounding fix karke hi round trip meaningful hai.

### Stub periods

Irregular first/last coupon mein actual reference periods matter karte hain. Har coupon ko blindly face*coupon/2 rakhna wrong ho sakta hai.

### Swap legs

Payer NPV=PV(float)-PV(fixed), no principal exchange. Forward simple rate projection discount factors se; payment PV discount curve se.

### Fixings

Already-reset floating coupons explicit historical fixing maangte hain. Missing fixing ko current forward se replace karna hindsight introduce karega.

## 4. Actual recorded results: kya conclude kar sakte hain

Synthetic 1m bond: curve dirty 1,027,712.74; clean 1,019,756.93; accrued 7,955.80 currency. Quoted-YTM clean 101.276066 per 100 different discount input se aata hai.

4.2% input YTM inverse solver se 4.2% recover hota hai. Yeh numerical inversion check hai, quoted market yield ki independent discovery nahi.

Synthetic payer swap NPV +31,132.552011, fair fixed rate approximately 4.6907%. Fair coupon par repricing NPV approximately zero. Archived M2-linked bond uses NS and keeps live_pricing_approved=False.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: M3 — Bond aur swap pricing walkthrough

Cell ka kaam / result ka meaning: Pricing imports dated instruments, curves and own engine. Saved package0.5.0 output historical execution vintage hai; current repository version different ho sakta hai without changing archived result.

# M3 — Bond aur swap pricing walkthrough

Is notebook mein dated cash flows, clean/dirty prices, accrued interest, YTM aur
fixed/floating swap valuation calculate hote hain. **All instruments and flat
rates below are synthetic examples.** One separate section explicitly uses the
archived M2 Treasury research curve. No employer/client data is used.

Date/day-count conventions are supplied by QuantLib; pricing and YTM formulas
run in our own engine. [Methodology and acceptance checklist](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m3_pricing.md).
Saved outputs are visible immediately; rerun using Python 3.12 and the notebook dependencies.

```python
001 | from pathlib import Path
002 | import sys, json
003 | from datetime import date
004 | from dataclasses import replace, asdict
005 | import numpy as np
006 | import pandas as pd
007 | import matplotlib.pyplot as plt
008 | from IPython.display import display
009 |
010 | PROJECT_ROOT = None  # Override only when the notebook is outside the full project.
011 | ROOT = Path(PROJECT_ROOT).resolve() if PROJECT_ROOT else next(
012 |     p for p in [Path.cwd(), *Path.cwd().parents] if (p/'src/fi_platform/pricing').is_dir())
013 | sys.path.insert(0, str(ROOT/'src'))
014 | import fi_platform
015 | assert Path(fi_platform.__file__).resolve().is_relative_to(ROOT/'src')
016 | from fi_platform.pricing import (ScheduleSpec, FixedRateBond, ZeroCouponBond,
017 |     FlatCurve, DatedCurve, price_bond, price_from_yield, yield_to_maturity,
018 |     VanillaSwap, price_swap)
019 | from fi_platform.pricing.service import price_request
020 | D = date.fromisoformat
021 | plt.style.use('seaborn-v0_8-whitegrid')
022 | print('Pricing engine', fi_platform.__version__)
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** sys, json import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** datetime se date import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L004:** dataclasses se replace, asdict import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L005:** numpy as np import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L006:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L007:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L008:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L010:** PROJECT_ROOT mein result store karta hai: literal value None set/use karta hai; iski units aur role controls/cell context mein defined hain

**L011:** ROOT mein result store karta hai: PROJECT_ROOT true ho toh Path(PROJECT_ROOT).resolve(), otherwise next((p for p in [Path.cwd(), *Path.cwd().parents] if (p / 'src/fi_platform/pricing').is_dir())) choose karta hai

**L012:** (p / 'src/fi_platform/pricing').is_dir: directory check karta hai; previous multiline statement ka continued part

**L013:** sys.path.insert: specified index par item insert karta hai

**L014:** fi_platform import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L015:** Condition Path(fi_platform.__file__).resolve().is_relative_to(ROOT / 'src') true hona required hai; false par AssertionError se cell/check stop hota hai

**L016:** fi_platform.pricing se ScheduleSpec, FixedRateBond, ZeroCouponBond, FlatCurve, DatedCurve, price_bond, price_from_yield, yield_to_maturity, VanillaSwap, price_swap import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L017:** Line 16 ke ImportFrom statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**L018:** Line 16 ke ImportFrom statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi

**L019:** fi_platform.pricing.service se price_request import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L020:** D mein result store karta hai: date ka attribute fromisoformat read karta hai

**L021:** plt.style.use: plot appearance preset set karta hai

**L022:** print: values/message stdout mein dikhata hai; printing independent verification nahi

Blank numbered lines above: readability only; no calculation or state change.

#### Saved notebook outputs (not recomputed by this PDF build)

```text
Pricing engine 0.5.0
```

> Interpretation / interview mein bolne layak: Pricing imports dated instruments, curves and own engine. Saved package0.5.0 output historical execution vintage hai; current repository version different ho sakta hai without changing archived result.

### Cell 4: Controls

Cell ka kaam / result ka meaning: FACE 1m currency versus prices per 100 distinguish karo. Coupon 4.5%,YTM4.2%,flatzero4% are different inputs, so later prices need not match.

## Controls

Rates decimal form mein hain: `0.045` means 4.5%. `FACE` bond ka actual principal
hai; quoted clean/dirty prices per 100 bhi show honge. `YIELD_RATE` nominal
semiannual YTM on ACT/365F hai; coupon accrual ACT/ACT-ICMA hai. Ye deliberately
separate conventions hain, Treasury auction-yield quote nahi.

```python
001 | FACE = 1_000_000.0
002 | COUPON = 0.045
003 | YIELD_RATE = 0.042
004 | FLAT_ZERO_RATE = 0.04
005 | FIXED_SWAP_RATE = 0.04
006 | PROJECTION_RATE = 0.045
007 | SETTLEMENT = D('2025-03-20')
008 |
009 | spec = ScheduleSpec(D('2025-01-15'), D('2030-01-15'), 6,
010 |                     'us_government_bond', 'following')
011 | bond = FixedRateBond(spec, COUPON, FACE)
012 | curve = DatedCurve(D('2025-03-17'), FlatCurve(FLAT_ZERO_RATE), 'synthetic flat curve')
```

#### Line-by-line explanation

**L001:** FACE mein result store karta hai: literal value 1000000.0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** COUPON mein result store karta hai: literal value 0.045 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L003:** YIELD_RATE mein result store karta hai: literal value 0.042 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L004:** FLAT_ZERO_RATE mein result store karta hai: literal value 0.04 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L005:** FIXED_SWAP_RATE mein result store karta hai: literal value 0.04 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L006:** PROJECTION_RATE mein result store karta hai: literal value 0.045 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L007:** SETTLEMENT mein result store karta hai: D ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L009:** spec mein result store karta hai: ScheduleSpec ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L010:** literal value 'us_government_bond' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**L011:** bond mein result store karta hai: FixedRateBond ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L012:** curve mein result store karta hai: DatedCurve ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

Blank numbered lines above: readability only; no calculation or state change.

#### Saved notebook outputs (not recomputed by this PDF build)

Is cell ka saved visible output nahi; imports/controls/variables later cells ko state supply karte hain. No output does not mean no execution.

> Interpretation / interview mein bolne layak: FACE 1m currency versus prices per 100 distinguish karo. Coupon 4.5%,YTM4.2%,flatzero4% are different inputs, so later prices need not match.

### Cell 6: 1. Contractual cash flows

Cell ka kaam / result ka meaning: Coupon 22500 every regular half-year and terminal 1m principal separate rows hain. Weekend/holiday adjustment changes payment date without blindly changing contractual accrual interval.

## 1. Contractual cash flows

Coupon accrual dates aur holiday-adjusted payment dates alag ho sakte hain.
Coupon amount = face × coupon rate × accrual fraction. Last date par principal
repayment separately add hota hai.

```python
001 | cashflows = pd.DataFrame([asdict(f) for f in bond.cashflows()])
002 | display(cashflows)
003 | fig, axes = plt.subplots(1, 2, figsize=(12, 3.5))
004 | coupons = cashflows[cashflows.kind == 'coupon']
005 | principal = cashflows[cashflows.kind == 'principal']
006 | axes[0].bar(pd.to_datetime(coupons.payment), coupons.amount, width=65, color='#167d9a')
007 | axes[1].bar(pd.to_datetime(principal.payment), principal.amount, width=65, color='#db8c35')
008 | axes[0].set_title('Coupon payments'); axes[1].set_title('Principal repayment')
009 | for ax in axes: ax.set_ylabel('Currency units'); ax.tick_params(axis='x', rotation=25)
010 | fig.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** cashflows mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** (fig, axes) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** coupons mein result store karta hai: cashflows se index/key/mask [cashflows.kind == 'coupon'] select karta hai; parent object ko yahan change nahi karta

**L005:** principal mein result store karta hai: cashflows se index/key/mask [cashflows.kind == 'principal'] select karta hai; parent object ko yahan change nahi karta

**L006:** axes[0].bar: categorical/numeric heights ka vertical bar chart banata hai

**L007:** axes[1].bar: categorical/numeric heights ka vertical bar chart banata hai

**L008:** axes[0].set_title: plot title set karta hai; axes[1].set_title: plot title set karta hai

**L009:** Har axes item ko ax assign karke indented body repeat karta hai; ax.set_ylabel: y-axis label/units set karta hai; ax.tick_params: tick label rotation/appearance set karta hai

**L010:** fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
       payment     amount       kind accrual_start accrual_end  \
0   2025-07-15    22500.0     coupon    2025-01-15  2025-07-15
1   2026-01-15    22500.0     coupon    2025-07-15  2026-01-15
2   2026-07-15    22500.0     coupon    2026-01-15  2026-07-15
3   2027-01-15    22500.0     coupon    2026-07-15  2027-01-15
4   2027-07-15    22500.0     coupon    2027-01-15  2027-07-15
5   2028-01-18    22500.0     coupon    2027-07-15  2028-01-15
6   2028-07-17    22500.0     coupon    2028-01-15  2028-07-15
7   2029-01-16    22500.0     coupon    2028-07-15  2029-01-15
8   2029-07-16    22500.0     coupon    2029-01-15  2029-07-15
9   2030-01-15    22500.0     coupon    2029-07-15  2030-01-15
10  2030-01-15  1000000.0  principal          None        None

    accrual_fraction
0                0.5
1                0.5
2                0.5
3                0.5
4                0.5
5                0.5
6                0.5
7                0.5
8                0.5
9                0.5
10               0.0
```

![M3 / cell6 / original saved PNG](assets/02_M3_Pricing_Walkthrough_cell06_output01.png)

> Interpretation / interview mein bolne layak: Coupon 22500 every regular half-year and terminal 1m principal separate rows hain. Weekend/holiday adjustment changes payment date without blindly changing contractual accrual interval.

### Cell 8: 2. Curve pricing versus a quoted yield

Cell ka kaam / result ka meaning: Curve PV and YTM PV use different discount inputs. Recovered 4.2% proves price/yield round trip; it does not independently validate curve calibration. Zero bond has no accrued coupon.

## 2. Curve pricing versus a quoted yield

Dirty price = sum of future cash flow × D(payment)/D(settlement).
Clean price = dirty price − accrued interest. Cash flows paid on settlement
date are excluded. The curve price and the quoted-YTM price need not match:
they use different specified discounting inputs.

```python
001 | pv = price_bond(bond, SETTLEMENT, curve)
002 | yp = price_from_yield(bond, SETTLEMENT, YIELD_RATE)
003 | recovered = yield_to_maturity(bond, SETTLEMENT, yp.clean_per_100)
004 | display(pd.DataFrame([{'method': 'Curve PV', **asdict(pv)},
005 |                       {'method': 'Quoted-YTM PV', **asdict(yp)}]))
006 | print(f'Input YTM: {YIELD_RATE:.10%}; recovered from clean price: {recovered:.10%}')
007 | assert abs(recovered-YIELD_RATE) < 1e-10
008 | zero = ZeroCouponBond(spec.start, spec.end, FACE)
009 | display(pd.DataFrame([asdict(price_bond(zero, SETTLEMENT, curve))], index=['Zero-coupon bond']))
```

#### Line-by-line explanation

**L001:** pv mein result store karta hai: price_bond: entitled future cash flows ko settlement-relative curve discount factors se value karta hai

**L002:** yp mein result store karta hai: price_from_yield: specified compounding/day-count YTM se cash flows discount karta hai

**L003:** recovered mein result store karta hai: yield_to_maturity: clean price reproduce karne wala yield numerical root solve karta hai

**L004:** display: already computed object ko notebook output mein render karta hai

**L005:** Named fields ka dictionary banata hai: 'method', **expanded mapping; previous multiline statement ka continued part

**L006:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L007:** Condition abs(recovered - YIELD_RATE) < 1e-10 true hona required hai; false par AssertionError se cell/check stop hota hai

**L008:** zero mein result store karta hai: ZeroCouponBond ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L009:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
          method  settlement         dirty      accrued         clean  \
0       Curve PV  2025-03-20  1.027713e+06  7955.801105  1.019757e+06
1  Quoted-YTM PV  2025-03-20  1.020716e+06  7955.801105  1.012761e+06

   dirty_per_100  clean_per_100
0     102.771274     101.975693
1     102.071646     101.276066
```

```text
Input YTM: 4.2000000000%; recovered from clean price: 4.2000000000%
```

```text
                  settlement          dirty  accrued          clean  \
Zero-coupon bond  2025-03-20  824402.918014      0.0  824402.918014

                  dirty_per_100  clean_per_100
Zero-coupon bond      82.440292      82.440292
```

> Interpretation / interview mein bolne layak: Curve PV and YTM PV use different discount inputs. Recovered 4.2% proves price/yield round trip; it does not independently validate curve calibration. Zero bond has no accrued coupon.

### Cell 10: 3. Price–yield relationship

Cell ka kaam / result ka meaning: Positive fixed flows show inverse price-yield relation. Selected dot is one input point, not fitted market observation. Curvature motivates M4 convexity.

## 3. Price–yield relationship

Positive fixed cash flows ke liye yield badhne par price girti hai. Ye M3 pricing
demonstration hai; analytical duration, convexity aur DV01 ka full engine M4 hai.

```python
001 | yields = np.linspace(-0.01, 0.10, 90)
002 | prices = [price_from_yield(bond, SETTLEMENT, float(y)).clean_per_100 for y in yields]
003 | fig, ax = plt.subplots(figsize=(8, 4))
004 | ax.plot(yields*100, prices, color='#167d9a')
005 | ax.scatter([YIELD_RATE*100], [yp.clean_per_100], color='#c5543b', label='Selected YTM')
006 | ax.set(xlabel='Nominal semiannual YTM (%) — ACT/365F', ylabel='Clean price per 100', title='Synthetic fixed-rate bond')
007 | ax.legend(); fig.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** yields mein result store karta hai: np.linspace: start se end tak evenly spaced experiment grid banata hai

**L002:** prices mein result store karta hai: Comprehension: y ko yields se iterate; har retained item se price_from_yield(bond, SETTLEMENT, float(y)).clean_per_100 banata hai

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L005:** ax.scatter: paired values ke points draw karta hai

**L006:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L007:** ax.legend: series labels show karta hai; fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M3 / cell10 / original saved PNG](assets/02_M3_Pricing_Walkthrough_cell10_output00.png)

> Interpretation / interview mein bolne layak: Positive fixed flows show inverse price-yield relation. Selected dot is one input point, not fitted market observation. Curvature motivates M4 convexity.

### Cell 12: 4. Stub coupons and leap years

Cell ka kaam / result ka meaning: Short first coupon 2.022099 and long first 4.5 per 100 reflect different accrual fractions. Regular semiannual coupon formula cannot replace stub convention.

## 4. Stub coupons and leap years

Short/long first coupons aur short/long final periods supported hain. ACT/ACT-ICMA
quasi-coupon reference periods use karta hai; arbitrary `days/365` coupon accrual
substitute nahi hota. Neeche examples synthetic hain.

```python
001 | short = ScheduleSpec(D('2025-03-01'), D('2026-01-01'), 6, 'null', 'unadjusted')
002 | long = replace(short, start=D('2024-10-01'), first_coupon=D('2025-07-01'))
003 | rows = []
004 | for label, schedule in [('short first', short), ('long first', long)]:
005 |     b = FixedRateBond(schedule, .06, 100)
006 |     rows.append({'case': label, **asdict(b.cashflows()[0])})
007 | display(pd.DataFrame(rows))
```

#### Line-by-line explanation

**L001:** short mein result store karta hai: ScheduleSpec ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L002:** long mein result store karta hai: replace: existing dataclass ki specified fields badal kar new instance banata hai

**L003:** rows mein result store karta hai: Ordered values/grouping [] construct karta hai

**L004:** Har [('short first', short), ('long first', long)] item ko (label, schedule) assign karke indented body repeat karta hai

**L005:** b mein result store karta hai: FixedRateBond ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L006:** rows.append: one item list mein add karta hai

**L007:** display: already computed object ko notebook output mein render karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
          case     payment    amount    kind accrual_start accrual_end  \
0  short first  2025-07-01  2.022099  coupon    2025-03-01  2025-07-01
1   long first  2025-07-01  4.500000  coupon    2024-10-01  2025-07-01

   accrual_fraction
0          0.337017
1          0.750000
```

> Interpretation / interview mein bolne layak: Short first coupon 2.022099 and long first 4.5 per 100 reflect different accrual fractions. Regular semiannual coupon formula cannot replace stub convention.

### Cell 14: 5. M2 → M3 integration

Cell ka kaam / result ka meaning: NS curve is archived research-qualified input. live_pricing_approved=False is deliberate; synthetic bond on Treasury curve is not an actual traded bond price.

## 5. M2 → M3 integration

This synthetic bond uses the archived **2025-12-31 Treasury research curve**.
Its selected method must pass the saved and recomputed research gates. A rejected
date/method is blocked. Dated cash flows are mapped to the M2 curve using ACT/365F;
M2's synthetic calibration limitations remain. This is not a market-price claim.

```python
001 | request_path = ROOT/'config/pricing/treasury_research_bond.json'
002 | request = json.loads(request_path.read_text())
003 | research = price_request(request, request_path.parent)
004 | display(pd.DataFrame([research['result']['curve_price']]))
005 | print('Selected method:', research['discount_provenance']['method'])
006 | print('Live pricing approved:', research['live_pricing_approved'])
```

#### Line-by-line explanation

**L001:** request_path mein result store karta hai: ROOT aur 'config/pricing/treasury_research_bond.json' par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L002:** request mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L003:** research mein result store karta hai: price_request: validated request se curve/instrument pricing service dispatch karta hai

**L004:** display: already computed object ko notebook output mein render karta hai

**L005:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L006:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
   settlement          dirty      accrued          clean  dirty_per_100  \
0  2026-01-02  993776.533179  3173.076923  990603.456256      99.377653

   clean_per_100
0      99.060346
```

```text
Selected method: ns
Live pricing approved: False
```

> Interpretation / interview mein bolne layak: NS curve is archived research-qualified input. live_pricing_approved=False is deliberate; synthetic bond on Treasury curve is not an actual traded bond price.

### Cell 16: 6. Fixed-for-floating swap

Cell ka kaam / result ka meaning: Pay-fixed swap has positiveNPV 31132.552011 because projected floating cash flows exceed fixed leg under these curves. Signed chart pays fixed negative and receives float positive.

## 6. Fixed-for-floating swap

Pay-fixed NPV = PV(receive floating) − PV(pay fixed). No principal exchange.
Floating forward = [P(start)/P(end) − 1] / accrual fraction, using the **projection**
curve; each cash flow is valued with the **discount** curve. These can differ.
Past reset dates need explicit historical fixings; missing fixings raise an error.
This is a basic term-rate swap, not compounded-overnight SOFR/OIS pricing.

```python
001 | swap = VanillaSwap(D('2025-01-06'), D('2030-01-06'), FACE, FIXED_SWAP_RATE, spread=.001)
002 | discount = DatedCurve(D('2025-01-02'), FlatCurve(.035), 'synthetic discount curve')
003 | projection = DatedCurve(D('2025-01-02'), FlatCurve(PROJECTION_RATE), 'synthetic term projection curve')
004 | sr = price_swap(swap, discount, projection)
005 | display(pd.DataFrame([{k: sr[k] for k in ['fixed_leg_pv','floating_leg_pv','npv','fair_fixed_rate']}]))
006 | fixed = pd.DataFrame(sr['fixed_flows']); floating = pd.DataFrame(sr['floating_flows'])
007 | display(floating.head())
008 | fig, ax = plt.subplots(figsize=(10, 4))
009 | ax.bar(pd.to_datetime(fixed.payment), -fixed.amount, width=30, label='Pay fixed', color='#c5543b')
010 | ax.bar(pd.to_datetime(floating.payment), floating.amount, width=18, label='Receive floating', color='#167d9a')
011 | ax.set(ylabel='Signed cash flow (currency)', title='Synthetic payer swap cash flows')
012 | ax.legend(); fig.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** swap mein result store karta hai: VanillaSwap ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L002:** discount mein result store karta hai: DatedCurve ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L003:** projection mein result store karta hai: DatedCurve ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L004:** sr mein result store karta hai: price_swap: projected floating and fixed leg PV aur payer NPV/fair coupon calculate karta hai

**L005:** display: already computed object ko notebook output mein render karta hai

**L006:** fixed mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai; floating mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L007:** display: already computed object ko notebook output mein render karta hai

**L008:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L009:** ax.bar: categorical/numeric heights ka vertical bar chart banata hai

**L010:** ax.bar: categorical/numeric heights ka vertical bar chart banata hai

**L011:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L012:** ax.legend: series labels show karta hai; fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
   fixed_leg_pv  floating_leg_pv           npv  fair_fixed_rate
0  180299.83008    211432.382091  31132.552011         0.046907
```

```text
        start         end     payment fixing_date               rate_source  \
0  2025-01-06  2025-04-07  2025-04-07  2025-01-02  projected_simple_forward
1  2025-04-07  2025-07-07  2025-07-07  2025-04-03  projected_simple_forward
2  2025-07-07  2025-10-06  2025-10-06  2025-07-03  projected_simple_forward
3  2025-10-06  2026-01-06  2026-01-06  2025-10-02  projected_simple_forward
4  2026-01-06  2026-04-07  2026-04-07  2026-01-02  projected_simple_forward

   index_rate  spread   accrual        amount  discount_factor            pv
0    0.044633   0.001  0.252778  11535.126860         0.990932  11430.523763
1    0.044633   0.001  0.252778  11535.126860         0.982322  11331.214617
2    0.044633   0.001  0.252778  11535.126860         0.973788  11232.768275
3    0.044636   0.001  0.255556  11662.590969         0.965235  11257.142371
4    0.044633   0.001  0.252778  11535.126860         0.956849  11037.375657
```

![M3 / cell16 / original saved PNG](assets/02_M3_Pricing_Walkthrough_cell16_output02.png)

> Interpretation / interview mein bolne layak: Pay-fixed swap has positiveNPV 31132.552011 because projected floating cash flows exceed fixed leg under these curves. Signed chart pays fixed negative and receives float positive.

### Cell 18: 7. Par swap rate

Cell ka kaam / result ka meaning: Fair coupon approximately 4.6907% sets NPV to 0 under unchanged curves. Increasing paid fixed coupon lowers payer value; no new projection calibration is performed.

## 7. Par swap rate

Fair fixed rate wahi rate hai jahan dono legs ki PV equal aur net NPV zero hai.
Given projection/discount curves ko fixed rakh kar rate vary kar rahe hain.

```python
001 | fixed_rates = np.linspace(.01,.08,60)
002 | npvs = [price_swap(replace(swap,fixed_rate=float(r)),discount,projection)['npv'] for r in fixed_rates]
003 | par = price_swap(replace(swap,fixed_rate=sr['fair_fixed_rate']),discount,projection)
004 | assert abs(par['npv']) < 1e-7
005 | fig, ax = plt.subplots(figsize=(8,4))
006 | ax.plot(fixed_rates*100,npvs,color='#167d9a'); ax.axhline(0,color='grey',linewidth=1)
007 | ax.scatter([sr['fair_fixed_rate']*100],[par['npv']],color='#c5543b',label='Fair fixed rate')
008 | ax.set(xlabel='Fixed coupon rate (%)',ylabel='Payer NPV (currency)',title='Swap value and fixed coupon')
009 | ax.legend(); fig.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** fixed_rates mein result store karta hai: np.linspace: start se end tak evenly spaced experiment grid banata hai

**L002:** npvs mein result store karta hai: Comprehension: r ko fixed_rates se iterate; har retained item se price_swap(replace(swap, fixed_rate=float(r)), discount, projection)['npv'] banata hai

**L003:** par mein result store karta hai: price_swap: projected floating and fixed leg PV aur payer NPV/fair coupon calculate karta hai

**L004:** Condition abs(par['npv']) < 1e-07 true hona required hai; false par AssertionError se cell/check stop hota hai

**L005:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L006:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain; ax.axhline: horizontal benchmark/threshold line draw karta hai

**L007:** ax.scatter: paired values ke points draw karta hai

**L008:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L009:** ax.legend: series labels show karta hai; fig.tight_layout: figure spacing adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![M3 / cell18 / original saved PNG](assets/02_M3_Pricing_Walkthrough_cell18_output00.png)

> Interpretation / interview mein bolne layak: Fair coupon approximately 4.6907% sets NPV to 0 under unchanged curves. Increasing paid fixed coupon lowers payer value; no new projection calibration is performed.

### Cell 20: 8. Saved independent pricing comparisons

Cell ka kaam / result ka meaning: Saved QuantLib comparisons include regular/stub/leap schedules and negative-rate swap projection. Independent valuation formulas share calendar/day-count library; matching figures are bounded technical validation.

## 8. Saved independent pricing comparisons

The following table is saved benchmark evidence, separate from calculations above.
QuantLib pricing engines are independent valuation implementations; the calendar
and day-count provider is shared. Literal date/day-fraction tests supplement that
shared layer. Tight numerical agreement does not prove market model suitability.

```python
001 | verification = json.loads((ROOT/'artifacts/m3_pricing/verification.json').read_text())
002 | display(pd.DataFrame(verification['bond_benchmarks']))
003 | display(pd.DataFrame(verification['swap_benchmarks']))
004 | print('Verification status:', verification['status'])
005 | print('Archived database unchanged:', verification['archived_database_unchanged'])
006 | print('Next milestone: M4 interest-rate risk engine.')
```

#### Line-by-line explanation

**L001:** verification mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** display: already computed object ko notebook output mein render karta hai

**L004:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L005:** print: values/message stdout mein dikhata hai; printing independent verification nahi

**L006:** print: values/message stdout mein dikhata hai; printing independent verification nahi

#### Saved notebook outputs (not recomputed by this PDF build)

```text
                         case  curve_clean  quantlib_curve_clean  \
0                     regular   103.036461            103.036461
1                 short_first   103.039337            103.039337
2                  long_first   102.999496            102.999496
3                  short_last   102.951215            102.951215
4                   long_last   103.004680            103.004680
5                    leap_eom   102.515193            102.515193
6  dated_M2_Treasury_research    99.060346             99.060346

   curve_error_per_100  yield_price_error_per_100  recovered_yield   accrued
0         4.263256e-14               7.105427e-14            0.047  1.471154
1         2.842171e-14               1.278977e-13            0.047  0.934066
2         0.000000e+00               9.947598e-14            0.047  1.471154
3         0.000000e+00               8.526513e-14            0.047  1.471154
4         2.842171e-14               9.947598e-14            0.047  1.471154
5        -1.421085e-14               1.421085e-13            0.047  0.935462
6        -8.526513e-14                        NaN              NaN  0.317308
```

```text
   projection_rate        own_npv   quantlib_npv         error  fair_rate  \
0            0.035  -15024.328185  -15024.328185  2.037268e-10   0.036667
1            0.045   31132.552011   31132.552011  5.238689e-10   0.046907
2           -0.005 -198500.895815 -198500.895815  1.746230e-10  -0.004038

   npv_at_fair_rate
0               0.0
1               0.0
2               0.0
```

```text
Verification status: passed
Archived database unchanged: True
Next milestone: M4 interest-rate risk engine.
```

> Interpretation / interview mein bolne layak: Saved QuantLib comparisons include regular/stub/leap schedules and negative-rate swap projection. Independent valuation formulas share calendar/day-count library; matching figures are bounded technical validation.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### price_bond

> Algorithm ko samjho: future_flows entitled payment dates choose karta hai. Each amount*D(payment)/D(settlement) sum dirty value; result helper accrued subtract karke clean and per 100 return karta hai. Curve reference date incorrectly settlement assume nahi hoti.

Source: [src/fi_platform/pricing/bonds.py#L106](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/bonds.py#L106). Exact source lines 106-109.

```python
0106 | def price_bond(bond: Bond, settlement: date, curve: DatedCurve) -> BondPrice:
0107 |     flows = future_flows(bond,settlement)
0108 |     dirty = sum(f.amount*curve.relative_discount(settlement,f.payment) for f in flows)
0109 |     return result(bond,settlement,dirty)
```

**Source L106:** Function price_bond(bond: Bond, settlement: date, curve: DatedCurve) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L107:** flows mein result store karta hai: future_flows ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L108:** dirty mein result store karta hai: sum: terms add karta hai

**Source L109:** Caller ko return deta hai: result ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

### yield_to_maturity

> Algorithm ko samjho: Quoted clean price ko accrued add karke target dirty banao. Valid monotonic yield domain bracket find karo; objective price difference/root solve; unsupported range/inversion failure explicitly raise. Finite result returns decimal yield under supplied convention.

Source: [src/fi_platform/pricing/bonds.py#L144](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/bonds.py#L144). Exact source lines 144-166.

```python
0144 | def yield_to_maturity(bond: Bond, settlement: date, price_per_100: float, *,
0145 |                       price_type: str = 'clean', frequency: int = 2,
0146 |                       compounding: str = 'periodic', basis: str = 'ACT/365F') -> float:
0147 |     positive(price_per_100,'Quoted price per 100')
0148 |     if price_type not in ('clean','dirty'): raise ValueError('Price type must be clean or dirty')
0149 |     amounts,times = yield_inputs(bond,settlement,basis,frequency,compounding)
0150 |     dirty = price_per_100*bond.face/100+(bond.accrued(settlement) if price_type == 'clean' else 0)
0151 |     target = log(dirty)
0152 |     if compounding == 'periodic':
0153 |         # Solve in q=log(1+y/f); log-sum-exp avoids overflow near y=-f.
0154 |         objective = lambda q: float(logsumexp(np.log(amounts)-frequency*times*q))-target
0155 |         root = brentq(objective,-30.,30.,xtol=1e-14)
0156 |         rate = frequency*expm1(root)
0157 |     else:
0158 |         objective = lambda y: log_price(amounts,times,y,frequency,compounding)-target
0159 |         lo = -1000. if compounding == 'continuous' else (-1+1e-12)/max(times)
0160 |         hi = 1.
0161 |         while objective(hi) > 0 and hi < 1e12: hi *= 10
0162 |         rate = brentq(objective,lo,hi,xtol=1e-14)
0163 |     # Reject a numerically unrepresentable root, rather than report false success.
0164 |     if abs(log_price(amounts,times,rate,frequency,compounding)-target) > 1e-8:
0165 |         raise ValueError('Yield solution cannot reproduce the price within tolerance')
0166 |     return float(rate)
```

**Source L144:** Function yield_to_maturity(bond: Bond, settlement: date, price_per_100: float, *, price_type: str='clean', frequency: int=2, compounding: str='periodic', basis: str='ACT/365F') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L145:** literal value 'clean' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L146:** literal value 'periodic' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L147:** positive ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L148:** Condition price_type not in ('clean', 'dirty') true ho toh indented branch execute; otherwise else/next statement; ValueError('Price type must be clean or dirty') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L149:** (amounts, times) mein result store karta hai: yield_inputs ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L150:** dirty mein result store karta hai: price_per_100 * bond.face / 100 aur bond.accrued(settlement) if price_type == 'clean' else 0 par add operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L151:** target mein result store karta hai: log ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L152:** Condition compounding == 'periodic' true ho toh indented branch execute; otherwise else/next statement

**Source L153:** Comment: Solve in q=log(1+y/f); log-sum-exp avoids overflow near y=-f.. Yeh explanation hai, executable statement nahi

**Source L154:** objective mein result store karta hai: Anonymous function define karta hai: q -> float(logsumexp(np.log(amounts) - frequency * times * q)) - target; call hone par body evaluate hogi

**Source L155:** root mein result store karta hai: brentq ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L156:** rate mein result store karta hai: frequency aur expm1(root) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L157:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L158:** objective mein result store karta hai: Anonymous function define karta hai: y -> log_price(amounts, times, y, frequency, compounding) - target; call hone par body evaluate hogi

**Source L159:** lo mein result store karta hai: compounding == 'continuous' true ho toh -1000.0, otherwise (-1 + 1e-12) / max(times) choose karta hai

**Source L160:** hi mein result store karta hai: literal value 1.0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L161:** Jab tak objective(hi) > 0 and hi < 1000000000000.0 true hai body repeat; bounds/exit condition source mein inspect karo; hi ko existing value aur 10 ke multiply se update karta hai

**Source L162:** rate mein result store karta hai: brentq ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L163:** Comment: Reject a numerically unrepresentable root, rather than report false success.. Yeh explanation hai, executable statement nahi

**Source L164:** Condition abs(log_price(amounts, times, rate, frequency, compounding) - target) > 1e-08 true ho toh indented branch execute; otherwise else/next statement

**Source L165:** ValueError('Yield solution cannot reproduce the price within tolerance') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L166:** Caller ko return deta hai: float: scalar ko floating-point number mein convert karta hai

### price_swap

> Algorithm ko samjho: Fixed coupons schedule/day fraction se; floating reset past ho toh historical fixing mandatory, future ho toh projection ratio forward. Payment discounting separate curve se. Floating PV minus fixed PV payer NPV; annuity se fair fixed coupon solve.

Source: [src/fi_platform/pricing/swaps.py#L44](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/swaps.py#L44). Exact source lines 44-93.

```python
0044 | def price_swap(swap: VanillaSwap, discount: DatedCurve, projection: DatedCurve | None = None,
0045 |                fixings: dict[date,float] | None = None) -> dict:
0046 |     projection = projection or discount
0047 |     if projection.reference_date != discount.reference_date:
0048 |         raise ValueError('Discount and projection curves need the same valuation date')
0049 |     today = discount.reference_date
0050 |     fixings = dict(fixings or {})
0051 |     for day, rate in fixings.items():
0052 |         qdate(day)
0053 |         if day > today or not isfinite(rate): raise ValueError('Fixings must be finite and not future-dated')
0054 |     fixed_flows, floating_flows = [], []
0055 |     annuity = 0.
0056 |     cal = calendar(swap.calendar)
0057 |     for p in build_schedule(swap.schedule(True)):
0058 |         if p.payment <= today: continue
0059 |         alpha = year_fraction(p.start,p.end,swap.fixed_day_count)
0060 |         if alpha <= 0: raise ValueError('Fixed accrual fraction must be positive')
0061 |         df = discount.discount(p.payment)
0062 |         annuity += alpha*df
0063 |         amount = swap.notional*swap.fixed_rate*alpha
0064 |         fixed_flows.append(dict(start=str(p.start),end=str(p.end),payment=str(p.payment),accrual=alpha,
0065 |             amount=amount,discount_factor=df,pv=amount*df))
0066 |     for p in build_schedule(swap.schedule(False)):
0067 |         if p.payment <= today: continue
0068 |         alpha = year_fraction(p.start,p.end,swap.floating_day_count)
0069 |         if alpha <= 0: raise ValueError('Floating accrual fraction must be positive')
0070 |         fixing_date = pydate(cal.advance(qdate(p.start),-swap.fixing_lag,ql.Days))
0071 |         if fixing_date in fixings:
0072 |             rate, source = fixings[fixing_date], 'supplied_fixing'
0073 |         elif fixing_date < today:
0074 |             raise ValueError(f'Missing historical fixing for {fixing_date}')
0075 |         else:
0076 |             rate = (projection.discount(p.start)/projection.discount(p.end)-1)/alpha
0077 |             source = 'projected_simple_forward'
0078 |         amount = swap.notional*(rate+swap.spread)*alpha
0079 |         df = discount.discount(p.payment)
0080 |         floating_flows.append(dict(start=str(p.start),end=str(p.end),payment=str(p.payment),
0081 |             fixing_date=str(fixing_date),rate_source=source,index_rate=rate,spread=swap.spread,
0082 |             accrual=alpha,amount=amount,discount_factor=df,pv=amount*df))
0083 |     fixed_pv = sum(f['pv'] for f in fixed_flows)
0084 |     floating_pv = sum(f['pv'] for f in floating_flows)
0085 |     if not all(isfinite(v) for v in (fixed_pv,floating_pv,annuity,floating_pv-fixed_pv)):
0086 |         raise ValueError('Swap valuation overflowed the supported numerical range')
0087 |     return {'valuation_date':str(today),'pay_fixed':swap.pay_fixed,'notional':swap.notional,
0088 |         'fixed_leg_pv':fixed_pv,'floating_leg_pv':floating_pv,
0089 |         'npv':(floating_pv-fixed_pv)*(1 if swap.pay_fixed else -1),
0090 |         'fair_fixed_rate':floating_pv/(swap.notional*annuity) if annuity else None,
0091 |         'fixed_annuity':annuity,'fixed_flows':fixed_flows,'floating_flows':floating_flows,
0092 |         'conventions':'Term-rate simple forwards; no principal exchange; payments on valuation date excluded',
0093 |         'discount_curve':discount.label,'projection_curve':projection.label}
```

**Source L44:** Function price_swap(swap: VanillaSwap, discount: DatedCurve, projection: DatedCurve | None=None, fixings: dict[date, float] | None=None) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L45:** dict[date, float] aur None par element-wise OR operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L46:** projection mein result store karta hai: projection or discount logical conditions combine karta hai; and/or short-circuit scalar logic hai

**Source L47:** Condition projection.reference_date != discount.reference_date true ho toh indented branch execute; otherwise else/next statement

**Source L48:** ValueError('Discount and projection curves need the same valuation date') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L49:** today mein result store karta hai: discount ka attribute reference_date read karta hai

**Source L50:** fixings mein result store karta hai: dict: dictionary banata/copy karta hai

**Source L51:** Har fixings.items() item ko (day, rate) assign karke indented body repeat karta hai

**Source L52:** qdate ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L53:** Condition day > today or not isfinite(rate) true ho toh indented branch execute; otherwise else/next statement; ValueError('Fixings must be finite and not future-dated') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L54:** (fixed_flows, floating_flows) mein result store karta hai: Ordered values/grouping ([], []) construct karta hai

**Source L55:** annuity mein result store karta hai: literal value 0.0 set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L56:** cal mein result store karta hai: calendar ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L57:** Har build_schedule(swap.schedule(True)) item ko p assign karke indented body repeat karta hai

**Source L58:** Condition p.payment <= today true ho toh indented branch execute; otherwise else/next statement; Current loop iteration ke remaining statements skip; next item par jaata hai

**Source L59:** alpha mein result store karta hai: year_fraction ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L60:** Condition alpha <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Fixed accrual fraction must be positive') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L61:** df mein result store karta hai: discount.discount: maturity ka model/curve discount factor calculate karta hai

**Source L62:** annuity ko existing value aur alpha * df ke add se update karta hai

**Source L63:** amount mein result store karta hai: swap.notional * swap.fixed_rate aur alpha par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L64:** fixed_flows.append: one item list mein add karta hai

**Source L65:** Argument amount: existing variable amount ki value reuse karta hai; new model fitting imply nahi hoti; Argument discount_factor: existing variable df ki value reuse karta hai; new model fitting imply nahi hoti; Argument pv: amount aur df par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L66:** Har build_schedule(swap.schedule(False)) item ko p assign karke indented body repeat karta hai

**Source L67:** Condition p.payment <= today true ho toh indented branch execute; otherwise else/next statement; Current loop iteration ke remaining statements skip; next item par jaata hai

**Source L68:** alpha mein result store karta hai: year_fraction ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L69:** Condition alpha <= 0 true ho toh indented branch execute; otherwise else/next statement; ValueError('Floating accrual fraction must be positive') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L70:** fixing_date mein result store karta hai: pydate ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L71:** Condition fixing_date in fixings true ho toh indented branch execute; otherwise else/next statement

**Source L72:** (rate, source) mein result store karta hai: Ordered values/grouping (fixings[fixing_date], 'supplied_fixing') construct karta hai

**Source L73:** Condition fixing_date < today true ho toh indented branch execute; otherwise else/next statement

**Source L74:** ValueError(f'Missing historical fixing for {fixing_date}') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L75:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L76:** rate mein result store karta hai: projection.discount(p.start) / projection.discount(p.end) - 1 aur alpha par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L77:** source mein result store karta hai: literal value 'projected_simple_forward' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L78:** amount mein result store karta hai: swap.notional * (rate + swap.spread) aur alpha par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L79:** df mein result store karta hai: discount.discount: maturity ka model/curve discount factor calculate karta hai

**Source L80:** floating_flows.append: one item list mein add karta hai

**Source L81:** Argument fixing_date: str: text representation banata hai; Argument rate_source: existing variable source ki value reuse karta hai; new model fitting imply nahi hoti; Argument index_rate: existing variable rate ki value reuse karta hai; new model fitting imply nahi hoti; Argument spread: swap ka attribute spread read karta hai

**Source L82:** Argument accrual: existing variable alpha ki value reuse karta hai; new model fitting imply nahi hoti; Argument amount: existing variable amount ki value reuse karta hai; new model fitting imply nahi hoti; Argument discount_factor: existing variable df ki value reuse karta hai; new model fitting imply nahi hoti; Argument pv: amount aur df par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L83:** fixed_pv mein result store karta hai: sum: terms add karta hai

**Source L84:** floating_pv mein result store karta hai: sum: terms add karta hai

**Source L85:** Condition not all((isfinite(v) for v in (fixed_pv, floating_pv, annuity, floating_pv - fixed_pv))) true ho toh indented branch execute; otherwise else/next statement

**Source L86:** ValueError('Swap valuation overflowed the supported numerical range') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L87:** Caller ko return deta hai: Named fields ka dictionary banata hai: 'valuation_date', 'pay_fixed', 'notional', 'fixed_leg_pv', 'floating_leg_pv', 'npv', 'fair_fixed_rate', 'fixed_annuity', 'fixed_flows', 'floating_flows', 'conventions', 'discount_curve', 'projection_curve'

**Source L88:** literal value 'floating_leg_pv' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L89:** floating_pv - fixed_pv aur 1 if swap.pay_fixed else -1 par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain; previous multiline statement ka continued part

**Source L90:** annuity true ho toh floating_pv / (swap.notional * annuity), otherwise None choose karta hai; previous multiline statement ka continued part

**Source L91:** literal value 'floating_flows' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L92:** literal value 'Term-rate simple forwards; no principal exchange; payments on valuation date excluded' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L93:** literal value 'projection_curve' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

### log_price

> Algorithm ko samjho: Periodic discount (1+y/f)^(-f*t), continuous exp(-y*t), simple 1/(1+y*t) conventions alag formulas hain. Log1p/log-sum-exp style arithmetic supported yield ranges mein cancellation/overflow manage karti hai.

Source: [src/fi_platform/pricing/bonds.py#L123](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/bonds.py#L123). Exact source lines 123-133.

```python
0123 | def log_price(amounts, times, rate, frequency, compounding):
0124 |     if not isfinite(rate): raise ValueError('Yield must be finite')
0125 |     if compounding == 'periodic':
0126 |         if rate <= -frequency: raise ValueError('Periodic yield must exceed minus compounding frequency')
0127 |         exponents = -frequency*times*log1p(rate/frequency)
0128 |     elif compounding == 'simple':
0129 |         if np.any(1+rate*times <= 0): raise ValueError('Simple yield produces a nonpositive denominator')
0130 |         exponents = -np.log1p(rate*times)
0131 |     else:
0132 |         exponents = -rate*times
0133 |     return float(logsumexp(np.log(amounts)+exponents))
```

**Source L123:** Function log_price(amounts, times, rate, frequency, compounding) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L124:** Condition not isfinite(rate) true ho toh indented branch execute; otherwise else/next statement; ValueError('Yield must be finite') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L125:** Condition compounding == 'periodic' true ho toh indented branch execute; otherwise else/next statement

**Source L126:** Condition rate <= -frequency true ho toh indented branch execute; otherwise else/next statement; ValueError('Periodic yield must exceed minus compounding frequency') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L127:** exponents mein result store karta hai: -frequency * times aur log1p(rate / frequency) par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L128:** Condition compounding == 'simple' true ho toh indented branch execute; otherwise else/next statement

**Source L129:** Condition np.any(1 + rate * times <= 0) true ho toh indented branch execute; otherwise else/next statement; ValueError('Simple yield produces a nonpositive denominator') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L130:** exponents mein result store karta hai: -np.log1p(rate * times) unary operation; ~ boolean mask invert, - sign reverse, not logical negation hota hai

**Source L131:** Previous condition false hone par yeh branch; enclosed function/loop context dekho

**Source L132:** exponents mein result store karta hai: -rate aur times par multiply operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**Source L133:** Caller ko return deta hai: float: scalar ko floating-point number mein convert karta hai

### price_from_yield

> Algorithm ko samjho: Conventions and positive discount domain validate; log price exponentiate karke dirty PV; same accrued/clean conversion use hota hai. This price engine is inverse-yield solver ka objective, independent benchmark nahi.

Source: [src/fi_platform/pricing/bonds.py#L136](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/pricing/bonds.py#L136). Exact source lines 136-141.

```python
0136 | def price_from_yield(bond: Bond, settlement: date, yield_rate: float, *,
0137 |                      frequency: int = 2, compounding: str = 'periodic', basis: str = 'ACT/365F') -> BondPrice:
0138 |     amounts,times = yield_inputs(bond,settlement,basis,frequency,compounding)
0139 |     value = log_price(amounts,times,yield_rate,frequency,compounding)
0140 |     if value > 700 or value < -700: raise ValueError('Price outside supported floating-point range')
0141 |     return result(bond,settlement,exp(value))
```

**Source L136:** Function price_from_yield(bond: Bond, settlement: date, yield_rate: float, *, frequency: int=2, compounding: str='periodic', basis: str='ACT/365F') define karta hai; indented body abhi execute nahi, call par chalegi

**Source L137:** literal value 'periodic' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L138:** (amounts, times) mein result store karta hai: yield_inputs ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L139:** value mein result store karta hai: log_price ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L140:** Condition value > 700 or value < -700 true ho toh indented branch execute; otherwise else/next statement; ValueError('Price outside supported floating-point range') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L141:** Caller ko return deta hai: result ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

## 7. Interview questions aur suggested answers

### 1. Clean aur dirty mein kaunsa risk denominator?

Instrument/metric convention state karunga; M4 analytical yield duration dirty PV denominator use karti hai aur accrued/entitlement fixed rakhti hai.

### 2. Price-yield curve downward kyun?

Positive fixed future flows ka discount factor yield badhne par ghatta hai; coupons/entitlement fixed hone par PV girta hai.

### 3. Two curves kyun?

Projection floating cash flows estimate karti hai; discount curve un cash flows ko today value deti hai. Identical honi compulsory nahi.

### 4. QuantLib comparison truly independent?

Valuation formula path separate hai, lekin calendar/day-count provider shared hai. Literal schedule/date tests shared-convention risk supplement karte hain.

### 5. OIS support?

Is example ko basic term-rate vanilla swap kahunga; compounded overnight SOFR/OIS support ka claim nahi karunga.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: Annual coupon 5, face100, 2y yield4% ka price nikalo.

Pehle khud solve karo. Checkpoint: 5/1.04 +105/1.04^2 =101.88609467. Coupon-boundary settlement, annual compounding, no accrual.

### Exercise 2: Swap fixed rate fair rate se badhao.

Pehle khud solve karo. Checkpoint: Payer pays more fixed; projection and discount fixed rakhne par NPV decreases.

### Exercise 3: Face double karo.

Pehle khud solve karo. Checkpoint: Unchanged conventions/rates par currency price and accrued double, per 100 quote unchanged.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 02_M3_Pricing_Walkthrough.ipynb --minimum-plots 4 --output-dir .tmp/learning-rerun-m3
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/m3_pricing.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/m3_pricing.md)

[artifacts/m3_pricing/verification.json](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/artifacts/m3_pricing/verification.json)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
