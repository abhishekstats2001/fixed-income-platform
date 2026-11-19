# P4 | API, dashboard, persisted runs aur reproducible execution

End-to-end learning companion | Hinglish | 2026-11-19

Reading edition dated 2026-11-19. Scope: notebook ki har physical code line (blank lines labelled), selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements describe its original milestone, not today's backlog. These are source-backed teaching explanations, not a fresh model validation run.

Frozen financial source revision: 586e1a37b34731b63170f885308bdbc9ddf7e885. Original notebook outputs are read directly from this edition's unchanged .ipynb; no values are invented or silently refreshed.

Notebook: [13_Phase4_Model_Application.ipynb](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/notebooks/13_Phase4_Model_Application.ipynb). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.

## 1. Is milestone/phase mein kya banaya aur kyun

Phase 4 models ko repeatable application workflow mein expose karta hai: typed bounded requests, authenticated endpoints, immutable hashed artifacts and SQL metadata. User same saved run reopen kar sakta hai; result provenance configuration aur model version se linked hai.

Notebook first saved three application runs inspect karta hai; phir disposable temporary state mein real FastAPI TestClient run create/reopen karta hai. It does not need your production token or modify personal investigation state. Visible isolated-notebook-demo string a disposable test credential hai.

## 2. Input se output tak flow

Validated authenticated request -> bounded config -> per-store run lock -> running metadata -> calculation/artifacts -> manifest and status -> GET reopen/download -> hash validation.

Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.

## 3. Financial intuition, equations aur units

### 401/422

401 missing authentication;422 request schema/domain mismatch. paths=True is rejected although bool is Python int subclass.

### Run identity

run_id one execution identify karta hai; config SHA identical parameters identify karta hai. Same config different UUID possible.

### Metadata/artifacts

SQL stores small metadata/status; larger JSON/CSV files immutable folder mein. Coordinated backup necessary.

### Concurrency

Shared state one concurrent model execution bounded; synchronous service distributed queue/HA nahi.

### Failures

Interrupted/failed runs must not present as completed. Error codes public; sensitive exception detail leak nahi.

### Hash scope

Artifact manifest byte integrity checks. Saved baseline reference count user-selected newly changed run ka fresh financial validation nahi.

## 4. Actual recorded results: kya conclude kar sakte hain

Phase 4 saved acceptance28 application checks. Three archived execution timings approximately 1.26s short rates,1.64s derivatives and 11.26s risk; these measured examples throughput SLA nahi.

Notebook unauthenticated GET 401, authenticated study POST 200, invalid boolean request 422, restored response equality and reopen through fresh Platform object verify karta hai.

Stored BS call 8.827321/put 6.866891 reflect that study configuration; Phase 2 canonical call different inputs use karta hai. live_approved remainsFalse.

Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.

## 5. Notebook: har cell, har code line, saved result aur interpretation

PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.

### Cell 2: Phase 4: models in the application

Cell ka kaam / result ka meaning: Saved receipt status and each output SHA checked before reading. All runs listed belong to archived application experiment, not fresh API calls yet.

# Phase 4: models in the application

The Phase 1–3 engines now connect to typed requests, persisted SQL metadata,
hashed artifacts and three dashboard workspaces. This notebook inspects actual
acceptance outputs and executes a small new HTTP/service example in a disposable
runtime. Synthetic research only; application success is not independent model approval.

```python
001 | from pathlib import Path
002 | import sys, json, hashlib
003 | ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p/'src/fi_platform').is_dir())
004 | sys.path.insert(0, str(ROOT/'src'))
005 | import pandas as pd
006 | import matplotlib.pyplot as plt
007 | from IPython.display import display
008 | OUT = ROOT/'artifacts/upgrade_phase4_2026-11-17'
009 | receipt = json.loads((OUT/'verification.json').read_bytes())
010 | assert receipt['status'] == 'passed' and all(c['passed'] for c in receipt['checks'])
011 | for name, sha in receipt['evidence_sha256'].items():
012 |     assert hashlib.sha256((OUT/name).read_bytes()).hexdigest() == sha, name
013 | display(pd.DataFrame(receipt['runs']))
014 | plt.rcParams.update({'figure.figsize':(10,4), 'axes.grid':True, 'grid.alpha':.2})
```

#### Line-by-line explanation

**L001:** pathlib se Path import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** sys, json, hashlib import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** ROOT mein result store karta hai: next: generator ka pehla matching item leta hai; default na ho aur match absent ho toh StopIteration

**L004:** sys.path.insert: specified index par item insert karta hai

**L005:** pandas as pd import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L006:** matplotlib.pyplot as plt import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L007:** IPython.display se display import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L008:** OUT mein result store karta hai: ROOT aur 'artifacts/upgrade_phase4_2026-11-17' par divide operation; parentheses/array broadcasting result ki shape aur units determine karte hain

**L009:** receipt mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L010:** Condition receipt['status'] == 'passed' and all((c['passed'] for c in receipt['checks'])) true hona required hai; false par AssertionError se cell/check stop hota hai

**L011:** Har receipt['evidence_sha256'].items() item ko (name, sha) assign karke indented body repeat karta hai

**L012:** Condition hashlib.sha256((OUT / name).read_bytes()).hexdigest() == sha true hona required hai; false par AssertionError se cell/check stop hota hai. Message: name

**L013:** display: already computed object ko notebook output mein render karta hai

**L014:** plt.rcParams.update: named entries supplied values se update karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
             kind     status                                run_id    seconds  \
0     short_rates  completed  157f1b56-ab34-4d12-855f-535e8b7a66a7   1.258813
1     derivatives  completed  ac80cf57-0e30-45dc-8c67-33eba7b1ca72   1.640810
2  portfolio_risk  completed  b2acd727-22d3-4813-ab85-49cd1bfb3dbc  11.264720

   artifacts                                      config_sha256
0          8  8d3e1244304abdde901e794e9c5cde220c98a943e420b5...
1          7  267ef573b5d33ae45b8d7e289d00ef080a1aee3139e841...
2          7  90fe1e28406648f09d34b783403e3a2a99e8b1143b2d11...
```

> Interpretation / interview mein bolne layak: Saved receipt status and each output SHA checked before reading. All runs listed belong to archived application experiment, not fresh API calls yet.

### Cell 4: The completed request path

Cell ka kaam / result ka meaning: Runtime bars measure recorded configuration/environment; not latency SLA or maximum throughput capacity.

## The completed request path

HTTP authentication → strict request → registered existing engine → immutable
artifacts → transactional metadata → verified retrieval → dashboard graphs.
The timings below are single-machine acceptance observations, not a latency SLA.

```python
001 | runs = pd.DataFrame(receipt['runs'])
002 | fig, ax = plt.subplots()
003 | ax.bar(runs['kind'], runs['seconds'], color=['#167399','#5b65a8','#bf7836'])
004 | ax.set(ylabel='Observed seconds', title='Three executed application studies')
005 | plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** runs mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** ax.bar: categorical/numeric heights ka vertical bar chart banata hai

**L004:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L005:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P4 / cell4 / original saved PNG](assets/13_Phase4_Model_Application_cell04_output00.png)

> Interpretation / interview mein bolne layak: Runtime bars measure recorded configuration/environment; not latency SLA or maximum throughput capacity.

### Cell 6: Short-rate model results

Cell ka kaam / result ka meaning: Curves reopened from saved CSV show persistence through application. Reading artifact is not recalibrating model.

## Short-rate model results

These curves and calibration outputs came from the persisted HTTP study.
Hull–White fits its supplied initial curve; Vasicek/CIR use their stated Q parameters.

```python
001 | curves = pd.read_csv(OUT/'runs/short_rates/output/model_curves.csv')
002 | fig, ax = plt.subplots()
003 | for name, rows in curves.groupby('model'):
004 |     ax.plot(rows['maturity'], 100*rows['zero_rate'], marker='o', label=name)
005 | ax.set(xlabel='Maturity (years)', ylabel='Continuous zero yield (%)', title='Persisted model curves')
006 | ax.legend(); plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** curves mein result store karta hai: pd.read_csv: saved CSV ko read karta hai; is call se model fit ya live download nahi hota

**L002:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L003:** Har curves.groupby('model') item ko (name, rows) assign karke indented body repeat karta hai

**L004:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L006:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

![P4 / cell6 / original saved PNG](assets/13_Phase4_Model_Application_cell06_output00.png)

> Interpretation / interview mein bolne layak: Curves reopened from saved CSV show persistence through application. Reading artifact is not recalibrating model.

### Cell 7

Cell ka kaam / result ka meaning: Residuals near machine precision in synthetic fit do not establish unique parameters or live quote fit. weak identification column read alongside residual.

```python
001 | rates = json.loads((OUT/'runs/short_rates/output/report.json').read_bytes())
002 | calibration = rates['pricing_Q_calibration']
003 | rows = pd.DataFrame([{'model':k, 'fit_status':v['status'], 'max_price_error':v.get('max_price_error'),
004 |                      'weak_identification':v.get('weak_identification')} for k,v in calibration.items()])
005 | display(rows)
006 | fig, ax = plt.subplots()
007 | for name, result in calibration.items():
008 |     ax.plot(range(len(result['residuals'])), result['residuals'], marker='o', label=name)
009 | ax.set(xlabel='Calibration instrument index', ylabel='Price residual', title='Residuals: fit quality is separate from identification')
010 | ax.legend(); plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** rates mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**L002:** calibration mein result store karta hai: rates se index/key/mask ['pricing_Q_calibration'] select karta hai; parent object ko yahan change nahi karta

**L003:** rows mein result store karta hai: pd.DataFrame: records/columns ko labelled two-dimensional table mein organise karta hai

**L004:** v.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai; previous multiline statement ka continued part

**L005:** display: already computed object ko notebook output mein render karta hai

**L006:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L007:** Har calibration.items() item ko (name, result) assign karke indented body repeat karta hai

**L008:** ax.plot: x/y values plot karta hai; labels/units supplied arguments mein hain

**L009:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L010:** ax.legend: series labels show karta hai; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
        model fit_status  max_price_error  weak_identification
0     vasicek  completed     1.110223e-16                False
1         cir  completed     1.110223e-16                False
2  hull_white  completed     1.110223e-16                False
```

![P4 / cell7 / original saved PNG](assets/13_Phase4_Model_Application_cell07_output01.png)

> Interpretation / interview mein bolne layak: Residuals near machine precision in synthetic fit do not establish unique parameters or live quote fit. weak identification column read alongside residual.

### Cell 9: Derivatives and portfolio results

Cell ka kaam / result ka meaning: Persisted BS call/put and Greeks reflect configured example. Compare values only with same S,K,T,r,q,vol inputs.

## Derivatives and portfolio results

The equity controls apply to the equity experiment. The rate-option and volatility
surface studies retain their fixed, labelled synthetic examples. Portfolio loss
forecasts are frozen-date hypothetical research, not actual returns.

```python
001 | greeks = pd.read_csv(OUT/'runs/derivatives/output/analytical_greeks.csv')
002 | display(greeks)
003 | fig, ax = plt.subplots()
004 | ax.bar(greeks['kind'], greeks['price'], color=['#167399','#bf7836'])
005 | ax.set(ylabel='Price (currency)', title='Persisted Black–Scholes call and put')
006 | plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** greeks mein result store karta hai: pd.read_csv: saved CSV ko read karta hai; is call se model fit ya live download nahi hota

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** (fig, ax) mein result store karta hai: plt.subplots: figure aur axes objects banata hai; numerical model result nahi badalta

**L004:** ax.bar: categorical/numeric heights ka vertical bar chart banata hai

**L005:** ax.set: axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai

**L006:** plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
   kind     price     delta     gamma       vega     theta        rho  \
0  call  8.827321  0.573496  0.019358  38.715175 -4.753690  48.522277
1   put  6.866891 -0.416554  0.019358  38.715175 -2.832403 -48.522277

   dividend_rho
0    -57.349598
1     41.655385
```

![P4 / cell9 / original saved PNG](assets/13_Phase4_Model_Application_cell09_output01.png)

> Interpretation / interview mein bolne layak: Persisted BS call/put and Greeks reflect configured example. Compare values only with same S,K,T,r,q,vol inputs.

### Cell 10

Cell ka kaam / result ka meaning: Short application risk budget can produce sparse historical tails where VaR=ES. Equal numbers not universal risk identity.

```python
001 | forecasts = pd.read_csv(OUT/'runs/portfolio_risk/output/risk_forecasts.csv')
002 | display(forecasts)
003 | chosen = forecasts[forecasts['confidence']==.95].set_index('method')
004 | chosen[['var','expected_shortfall']].plot.bar(color=['#167399','#bf7836'])
005 | plt.ylabel('Hypothetical loss (currency)'); plt.title('95% VaR and ES from the saved application run')
006 | plt.xticks(rotation=0); plt.tight_layout(); plt.show()
```

#### Line-by-line explanation

**L001:** forecasts mein result store karta hai: pd.read_csv: saved CSV ko read karta hai; is call se model fit ya live download nahi hota

**L002:** display: already computed object ko notebook output mein render karta hai

**L003:** chosen mein result store karta hai: forecasts[forecasts['confidence'] == 0.95].set_index: chosen column ko row index banata hai

**L004:** chosen[['var', 'expected_shortfall']].plot.bar: categorical/numeric heights ka vertical bar chart banata hai

**L005:** plt.ylabel ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; plt.title ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**L006:** plt.xticks ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; plt.tight_layout: labels overlap kam karne ke liye layout adjust karta hai; plt.show: prepared figure notebook output mein display karta hai

#### Saved notebook outputs (not recomputed by this PDF build)

```text
        method  confidence         var  expected_shortfall
0   historical        0.95  477.299569          703.199368
1  monte_carlo        0.95  520.165687          530.853054
2   parametric        0.95  486.513085          610.107036
3   historical        0.99  741.605243          741.605243
4  monte_carlo        0.99  537.265473          537.265473
5   parametric        0.99  688.084740          788.314273
```

![P4 / cell10 / original saved PNG](assets/13_Phase4_Model_Application_cell10_output01.png)

> Interpretation / interview mein bolne layak: Short application risk budget can produce sparse historical tails where VaR=ES. Equal numbers not universal risk identity.

### Cell 12: Try a bounded request and reopen it

Cell ka kaam / result ka meaning: Bounded fresh request uses initial rate.03,100 paths,16 steps. These controls only subsequent isolated API demonstration.

## Try a bounded request and reopen it

Edit the following parameters and rerun. This example uses FastAPI's in-process
HTTP client with an isolated synthetic test credential. Real deployment uses the
configured private credential; never put it in the notebook. The temporary runtime
is removed after database connections are closed. Original archives are untouched.

```python
001 | INITIAL_RATE = 0.03
002 | PATHS = 100
003 | STEPS = 16
```

#### Line-by-line explanation

**L001:** INITIAL_RATE mein result store karta hai: literal value 0.03 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L002:** PATHS mein result store karta hai: literal value 100 set/use karta hai; iski units aur role controls/cell context mein defined hain

**L003:** STEPS mein result store karta hai: literal value 16 set/use karta hai; iski units aur role controls/cell context mein defined hain

#### Saved notebook outputs (not recomputed by this PDF build)

Is cell ka saved visible output nahi; imports/controls/variables later cells ko state supply karte hain. No output does not mean no execution.

> Interpretation / interview mein bolne layak: Bounded fresh request uses initial rate.03,100 paths,16 steps. These controls only subsequent isolated API demonstration.

### Cell 13

Cell ka kaam / result ka meaning: TestClient exercises401 without auth,200 valid run,422 boolean paths,GET equality and fresh Platform reopen. Temporary test credential is publicly labelled dummy, not your actual secret. Resources close in finally.

```python
001 | from tempfile import TemporaryDirectory
002 | from fastapi.testclient import TestClient
003 | from fi_platform.application.api import create_app
004 | from fi_platform.application.service import Platform
005 | with TemporaryDirectory(prefix='phase4-notebook-') as directory:
006 |     platform = Platform(ROOT, Path(directory)/'state')
007 |     with TestClient(create_app(platform, api_token='isolated-notebook-demo')) as client:
008 |         assert client.get('/v1/model-studies').status_code == 401
009 |         client.headers['Authorization'] = 'Bearer isolated-notebook-demo'
010 |         response = client.post('/v1/model-runs', json={'kind':'short_rates', 'paths':PATHS,
011 |                                'steps':STEPS, 'initial_rate':INITIAL_RATE})
012 |         assert response.status_code == 200, response.text
013 |         run = response.json()
014 |         assert run['status'] in ('completed','review_required'), run
015 |         restored = client.get('/v1/model-runs/'+run['run_id']).json()
016 |         assert restored == run and not run['live_approved']
017 |         rejected = client.post('/v1/model-runs', json={'kind':'short_rates','paths':True})
018 |         assert rejected.status_code == 422
019 |     fresh = Platform(ROOT, platform.state)
020 |     try:
021 |         assert fresh.model_runs().get(run['run_id']) == run
022 |     finally:
023 |         fresh.close_model_runs(); platform.close_model_runs()
024 | display(pd.DataFrame([{'status':run['status'], 'run_id':run['run_id'],
025 |                       'config_sha256':run['config_sha256'], 'reopened':True,
026 |                       'invalid_request_status':rejected.status_code}]))
```

#### Line-by-line explanation

**L001:** tempfile se TemporaryDirectory import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L002:** fastapi.testclient se TestClient import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L003:** fi_platform.application.api se create_app import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L004:** fi_platform.application.service se Platform import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain

**L005:** Context-managed resource: TemporaryDirectory(prefix='phase4-notebook-') as directory; exit/error par context cleanup semantics apply

**L006:** platform mein result store karta hai: Platform: project root aur isolated runtime state ke saath application facade banata hai

**L007:** Context-managed resource: TestClient(create_app(platform, api_token='isolated-notebook-demo')) as client; exit/error par context cleanup semantics apply

**L008:** Condition client.get('/v1/model-studies').status_code == 401 true hona required hai; false par AssertionError se cell/check stop hota hai

**L009:** client.headers['Authorization'] mein result store karta hai: literal value 'Bearer isolated-notebook-demo' set/use karta hai; iski units aur role controls/cell context mein defined hain

**L010:** response mein result store karta hai: client.post: in-process API endpoint ko specified request body bhejta hai

**L011:** literal value 'initial_rate' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**L012:** Condition response.status_code == 200 true hona required hai; false par AssertionError se cell/check stop hota hai. Message: response.text

**L013:** run mein result store karta hai: response.json: HTTP response body JSON decode karta hai

**L014:** Condition run['status'] in ('completed', 'review_required') true hona required hai; false par AssertionError se cell/check stop hota hai. Message: run

**L015:** restored mein result store karta hai: client.get('/v1/model-runs/' + run['run_id']).json: HTTP response body JSON decode karta hai

**L016:** Condition restored == run and (not run['live_approved']) true hona required hai; false par AssertionError se cell/check stop hota hai

**L017:** rejected mein result store karta hai: client.post: in-process API endpoint ko specified request body bhejta hai

**L018:** Condition rejected.status_code == 422 true hona required hai; false par AssertionError se cell/check stop hota hai

**L019:** fresh mein result store karta hai: Platform: project root aur isolated runtime state ke saath application facade banata hai

**L020:** Potentially failing work ko exception-handling block mein start karta hai

**L021:** Condition fresh.model_runs().get(run['run_id']) == run true hona required hai; false par AssertionError se cell/check stop hota hai

**L022:** Success ya failure dono par cleanup body execute hogi

**L023:** fresh.close_model_runs: owned run-store resources close karta hai; platform.close_model_runs: owned run-store resources close karta hai

**L024:** display: already computed object ko notebook output mein render karta hai

**L025:** run se index/key/mask ['config_sha256'] select karta hai; parent object ko yahan change nahi karta; previous multiline statement ka continued part

**L026:** literal value 'invalid_request_status' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

#### Saved notebook outputs (not recomputed by this PDF build)

```text
<PROJECT_ROOT>\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
```

```text
      status                                run_id  \
0  completed  56ceb56f-3efe-4c36-a648-933a840b91bc

                                       config_sha256  reopened  \
0  8d3e1244304abdde901e794e9c5cde220c98a943e420b5...      True

   invalid_request_status
0                     422
```

> Interpretation / interview mein bolne layak: TestClient exercises401 without auth,200 valid run,422 boolean paths,GET equality and fresh Platform reopen. Temporary test credential is publicly labelled dummy, not your actual secret. Resources close in finally.

## 6. Important source functions: engine ke andar kya hota hai

Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.

### ModelRuns.config

> Algorithm ko samjho: Typed request validates bounded controls before allocation. Default versioned synthetic config loaded; permitted user fields update it. Initial curve shift is explicit supported transformation, not arbitrary JSON execution.

Source: [src/fi_platform/application/model_service.py#L84](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/application/model_service.py#L84). Exact source lines 84-93.

```python
0084 |     def config(self, request):
0085 |         request = REQUEST.validate_python(request)
0086 |         values = request.model_dump(); kind = values.pop('kind')
0087 |         raw = (self.root/'config'/REGISTRY[kind][0]/'synthetic_study.json').read_bytes()
0088 |         config = json.loads(raw)
0089 |         if kind == 'short_rates':
0090 |             shift = values.pop('curve_shift')
0091 |             config['curve']['zero_rates'] = [x+shift for x in config['curve']['zero_rates']]
0092 |         config.update(values)
0093 |         return kind, config
```

**Source L84:** Function config(self, request) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L85:** request mein result store karta hai: REQUEST.validate_python ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L86:** values mein result store karta hai: request.model_dump ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; kind mein result store karta hai: values.pop ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L87:** raw mein result store karta hai: (self.root / 'config' / REGISTRY[kind][0] / 'synthetic_study.json').read_bytes: file ke unchanged raw bytes read karta hai

**Source L88:** config mein result store karta hai: json.loads: JSON text/bytes ko Python dict/list/scalars mein decode karta hai

**Source L89:** Condition kind == 'short_rates' true ho toh indented branch execute; otherwise else/next statement

**Source L90:** shift mein result store karta hai: values.pop ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L91:** config['curve']['zero_rates'] mein result store karta hai: Comprehension: x ko config['curve']['zero_rates'] se iterate; har retained item se x + shift banata hai

**Source L92:** config.update: named entries supplied values se update karta hai

**Source L93:** Caller ko return deta hai: Ordered values/grouping (kind, config) construct karta hai

### ModelRuns._read

> Algorithm ko samjho: Only registered basename allowed; resolved path must remain in run output folder. Size and SHA check before decode prevent serving unregistered or altered artifact bytes.

Source: [src/fi_platform/application/model_service.py#L125](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/application/model_service.py#L125). Exact source lines 125-132.

```python
0125 |     def _read(self, folder, name, manifest):
0126 |         if name not in manifest or Path(name).name != name: raise RunMissing('Artifact not registered')
0127 |         path = (folder/name).resolve()
0128 |         if not path.is_relative_to(folder.resolve()): raise EvidenceCorrupt('Artifact location failed integrity check')
0129 |         raw = path.read_bytes()
0130 |         if len(raw) > 5_000_000 or digest(raw) != manifest[name]:
0131 |             raise EvidenceCorrupt('Artifact size or SHA256 integrity check failed')
0132 |         return raw
```

**Source L125:** Function _read(self, folder, name, manifest) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L126:** Condition name not in manifest or Path(name).name != name true ho toh indented branch execute; otherwise else/next statement; RunMissing('Artifact not registered') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L127:** path mein result store karta hai: (folder / name).resolve: absolute normalized filesystem location nikalta hai

**Source L128:** Condition not path.is_relative_to(folder.resolve()) true ho toh indented branch execute; otherwise else/next statement; EvidenceCorrupt('Artifact location failed integrity check') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L129:** raw mein result store karta hai: path.read_bytes: file ke unchanged raw bytes read karta hai

**Source L130:** Condition len(raw) > 5000000 or digest(raw) != manifest[name] true ho toh indented branch execute; otherwise else/next statement

**Source L131:** EvidenceCorrupt('Artifact size or SHA256 integrity check failed') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L132:** Caller ko return deta hai: existing variable raw ki value reuse karta hai; new model fitting imply nahi hoti

### ModelRuns.run

> Algorithm ko samjho: Request validated first; per shared state FileLock acquired nonblocking. Busy returns clear failure; no competing writer silently races through same runtime store.

Source: [src/fi_platform/application/model_service.py#L169](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/application/model_service.py#L169). Exact source lines 169-175.

```python
0169 |     def run(self, request):
0170 |         kind, config = self.config(request)  # Reject before allocating a run or touching study files.
0171 |         try:
0172 |             with FileLock(str(self.state/'model-run.lock'), timeout=0):
0173 |                 return self._run_locked(kind, config)
0174 |         except Timeout as exc:
0175 |             raise RunBusy('Another model study is running; reopen its result before submitting again') from exc
```

**Source L169:** Function run(self, request) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L170:** (kind, config) mein result store karta hai: self.config ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L171:** Potentially failing work ko exception-handling block mein start karta hai

**Source L172:** Context-managed resource: FileLock(str(self.state / 'model-run.lock'), timeout=0); exit/error par context cleanup semantics apply

**Source L173:** Caller ko return deta hai: self._run_locked ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L174:** Timeout handler; error ko stated recovery/rethrow path deta hai

**Source L175:** RunBusy('Another model study is running; reopen its result before submitting again') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

### ModelRuns._run_locked

> Algorithm ko samjho: Under lock, mark abandoned running rows interrupted; enforce storage/retention limits; create UUID/request hash and running metadata. Engine executes to new folder; artifacts enumerated/hashed and final status persisted. Failure remains failed with sanitized error code and no fake successful result.

Source: [src/fi_platform/application/model_service.py#L177](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/src/fi_platform/application/model_service.py#L177). Exact source lines 177-223.

```python
0177 |     def _run_locked(self, kind, config):
0178 |         with self.engine.begin() as conn:
0179 |             if conn.execute(select(func.count()).select_from(model_runs).where(model_runs.c.store_id == self.store_id)).scalar_one() >= 500:
0180 |                 raise RunQuota('Run retention limit reached; archive runtime evidence before more runs')
0181 |             # With the shared-state lock held, prior running rows cannot have an active owner.
0182 |             conn.execute(update(model_runs).where(model_runs.c.status == 'running', model_runs.c.store_id == self.store_id).values(
0183 |                 status='interrupted', finished_at=datetime.now(timezone.utc), error_code='process_interrupted'))
0184 |         if sum(p.stat().st_size for p in self.folder.rglob('*') if p.is_file()) > 475_000_000:
0185 |             raise RunQuota('Artifact storage budget reached; archive runtime evidence before more runs')
0186 |         run_id = str(uuid4()); folder = self._path(run_id); folder.mkdir(exist_ok=False)
0187 |         raw = encoded(config); (folder/'request.json').write_bytes(raw)
0188 |         with self.engine.begin() as conn:
0189 |             conn.execute(model_runs.insert().values(run_id=run_id, store_id=self.store_id, kind=kind, status='running',
0190 |                 created_at=datetime.now(timezone.utc), model_version='1.0.0', config_sha256=digest(raw),
0191 |                 config_json=raw.decode(), calibration_json='{}', artifacts_json='{}'))
0192 |         logger.info('model_run id=%s kind=%s stage=compute status=running', run_id, kind)
0193 |         try:
0194 |             report = run_engine(kind, folder/'request.json', folder/'output')
0195 |             files = sorted((folder/'output').iterdir())
0196 |             if any(not p.is_file() or p.is_symlink() or p.stat().st_size > 5_000_000 for p in files):
0197 |                 raise EvidenceCorrupt('Unsupported artifact or per-file budget exceeded')
0198 |             if sum(p.stat().st_size for p in files) > 25_000_000:
0199 |                 raise EvidenceCorrupt('Per-run artifact budget exceeded')
0200 |             hashes = {p.name: digest(p.read_bytes()) for p in files}
0201 |             if json.loads((folder/'output/report.json').read_bytes()) != report or report['config_sha256'] != digest(raw):
0202 |                 raise EvidenceCorrupt('Engine report or input provenance mismatch')
0203 |             for name, sha in report['artifact_sha256'].items():
0204 |                 if hashes.get(name) != sha: raise EvidenceCorrupt('Engine artifact provenance mismatch')
0205 |             calibration = {'timestamp': report['created_at_utc'], 'models': {}}
0206 |             for name, value in report.get('pricing_Q_calibration', report.get('calibrations', {})).items():
0207 |                 calibration['models'][name] = {key: value.get(key) for key in (
0208 |                     'parameters','objective','status','residuals','max_price_error','weak_identification')}
0209 |             status = report['status']
0210 |             if status not in ('completed','review_required'): raise EvidenceCorrupt('Unexpected engine status')
0211 |             with self.engine.begin() as conn:
0212 |                 conn.execute(update(model_runs).where(model_runs.c.run_id == run_id).values(
0213 |                     status=status, finished_at=datetime.now(timezone.utc),
0214 |                     calibration_json=encoded(calibration).decode(), artifacts_json=encoded(hashes).decode()))
0215 |         except Exception:
0216 |             # No exception text/credentials/paths enter public responses or logs.
0217 |             with self.engine.begin() as conn:
0218 |                 conn.execute(update(model_runs).where(model_runs.c.run_id == run_id).values(
0219 |                     status='failed', finished_at=datetime.now(timezone.utc), error_code='calculation_failed'))
0220 |             logger.warning('model_run id=%s kind=%s stage=compute status=failed', run_id, kind)
0221 |             return self.get(run_id)
0222 |         logger.info('model_run id=%s kind=%s stage=persist status=%s', run_id, kind, status)
0223 |         return self.get(run_id)
```

**Source L177:** Function _run_locked(self, kind, config) define karta hai; indented body abhi execute nahi, call par chalegi

**Source L178:** Context-managed resource: self.engine.begin() as conn; exit/error par context cleanup semantics apply

**Source L179:** Condition conn.execute(select(func.count()).select_from(model_runs).where(model_runs.c.store_id == self.store_id)).scalar_one() >= 500 true ho toh indented branch execute; otherwise else/next statement

**Source L180:** RunQuota('Run retention limit reached; archive runtime evidence before more runs') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L181:** Comment: With the shared-state lock held, prior running rows cannot have an active owner.. Yeh explanation hai, executable statement nahi

**Source L182:** conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L183:** Argument status: literal value 'interrupted' set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument finished_at: datetime.now ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; Argument error_code: literal value 'process_interrupted' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L184:** Condition sum((p.stat().st_size for p in self.folder.rglob('*') if p.is_file())) > 475000000 true ho toh indented branch execute; otherwise else/next statement

**Source L185:** RunQuota('Artifact storage budget reached; archive runtime evidence before more runs') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L186:** run_id mein result store karta hai: str: text representation banata hai; folder mein result store karta hai: self._path ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; folder.mkdir ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L187:** raw mein result store karta hai: encoded ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; (folder / 'request.json').write_bytes ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L188:** Context-managed resource: self.engine.begin() as conn; exit/error par context cleanup semantics apply

**Source L189:** conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L190:** Argument created_at: datetime.now ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; Argument model_version: literal value '1.0.0' set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument config_sha256: digest ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L191:** Argument config_json: raw.decode ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; Argument calibration_json: literal value '{}' set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument artifacts_json: literal value '{}' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L192:** logger.info ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L193:** Potentially failing work ko exception-handling block mein start karta hai

**Source L194:** report mein result store karta hai: run_engine ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L195:** files mein result store karta hai: sorted: declared key/order ke according sequence sort karta hai

**Source L196:** Condition any((not p.is_file() or p.is_symlink() or p.stat().st_size > 5000000 for p in files)) true ho toh indented branch execute; otherwise else/next statement

**Source L197:** EvidenceCorrupt('Unsupported artifact or per-file budget exceeded') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L198:** Condition sum((p.stat().st_size for p in files)) > 25000000 true ho toh indented branch execute; otherwise else/next statement

**Source L199:** EvidenceCorrupt('Per-run artifact budget exceeded') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L200:** hashes mein result store karta hai: Comprehension: p ko files se iterate; har retained item se p.name: digest(p.read_bytes()) mapping entry banata hai

**Source L201:** Condition json.loads((folder / 'output/report.json').read_bytes()) != report or report['config_sha256'] != digest(raw) true ho toh indented branch execute; otherwise else/next statement

**Source L202:** EvidenceCorrupt('Engine report or input provenance mismatch') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L203:** Har report['artifact_sha256'].items() item ko (name, sha) assign karke indented body repeat karta hai

**Source L204:** Condition hashes.get(name) != sha true ho toh indented branch execute; otherwise else/next statement; EvidenceCorrupt('Engine artifact provenance mismatch') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L205:** calibration mein result store karta hai: Named fields ka dictionary banata hai: 'timestamp', 'models'

**Source L206:** Har report.get('pricing_Q_calibration', report.get('calibrations', {})).items() item ko (name, value) assign karke indented body repeat karta hai

**Source L207:** calibration['models'][name] mein result store karta hai: Comprehension: key ko ('parameters', 'objective', 'status', 'residuals', 'max_price_error', 'weak_identification') se iterate; har retained item se key: value.get(key) mapping entry banata hai

**Source L208:** literal value 'weak_identification' set/use karta hai; iski units aur role controls/cell context mein defined hain; previous multiline statement ka continued part

**Source L209:** status mein result store karta hai: report se index/key/mask ['status'] select karta hai; parent object ko yahan change nahi karta

**Source L210:** Condition status not in ('completed', 'review_required') true ho toh indented branch execute; otherwise else/next statement; EvidenceCorrupt('Unexpected engine status') raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi

**Source L211:** Context-managed resource: self.engine.begin() as conn; exit/error par context cleanup semantics apply

**Source L212:** conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L213:** Argument status: existing variable status ki value reuse karta hai; new model fitting imply nahi hoti; Argument finished_at: datetime.now ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L214:** Argument calibration_json: encoded(calibration).decode ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; Argument artifacts_json: encoded(hashes).decode ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L215:** Exception handler; error ko stated recovery/rethrow path deta hai

**Source L216:** Comment: No exception text/credentials/paths enter public responses or logs.. Yeh explanation hai, executable statement nahi

**Source L217:** Context-managed resource: self.engine.begin() as conn; exit/error par context cleanup semantics apply

**Source L218:** conn.execute ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L219:** Argument status: literal value 'failed' set/use karta hai; iski units aur role controls/cell context mein defined hain; Argument finished_at: datetime.now ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho; Argument error_code: literal value 'calculation_failed' set/use karta hai; iski units aur role controls/cell context mein defined hain

**Source L220:** logger.warning ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L221:** Caller ko return deta hai: self.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai

**Source L222:** logger.info ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho

**Source L223:** Caller ko return deta hai: self.get: mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai

## 7. Interview questions aur suggested answers

### 1. Hash aur UUID difference?

UUID execution identity; hash content identity. Dono audit lineage mein useful but financial correctness proof nahi.

### 2. Repeated request caching?

Do not assume config hash means automatic memoization; inspect recorded run semantics.

### 3. Database without artifacts restore?

Metadata alone full run reproduction/retrieval sufficient nahi; both synchronized snapshot needed.

### 4. 401 and 422 prove secure?

They verify specific access/input behaviors, not enterprise security certification.

### 5. Model reference passes, new inputs accepted?

Input validation and saved reference are separate. Different user configuration does not inherit unlimited numerical guarantee.

### Evidence kahan dikhaoge?

Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.

### Limitations kya hain?

Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.

## 8. Khud implement karo: exercises aur answer checkpoints

### Exercise 1: paths=True test kyun?

Pehle khud solve karo. Checkpoint: Strict numeric contract Python bool-as-int trap reject karta hai.

### Exercise 2: Saved output bytes change karo isolated copy mein.

Pehle khud solve karo. Checkpoint: Retrieval integrity rejection expected; original artifacts untouched rakho.

### Exercise 3: Temporary directory scope end?

Pehle khud solve karo. Checkpoint: Disposable files clean up; historical archive unchanged. Runtime services not used by TestClient exercise.

Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.

## 9. Reproduce, navigate aur evidence links

```text
python scripts/execute_walkthrough.py --notebook 13_Phase4_Model_Application.ipynb --minimum-plots 5 --output-dir .tmp/learning-rerun-p4
```

Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.

[docs/upgrade_phase4_report.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_phase4_report.md)

[docs/model_development_learning_guide/11_model_application_engineering.md](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/model_development_learning_guide/11_model_application_engineering.md)

[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations](https://github.com/abhishekstats2001/fixed-income-platform/blob/586e1a37b34731b63170f885308bdbc9ddf7e885/docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.

Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.
