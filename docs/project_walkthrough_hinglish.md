# Poora project: samajhne aur interview mein explain karne ka walkthrough

Yeh public Treasury data ko curve, bond price, risk aur model-validation results
mein convert karne wala research platform hai. Credit module separately labelled
synthetic data use karta hai. Isse live trading ya lending approval nahi milta.

## 1. Project kholna aur output dekhna

GitHub repository ke README mein dashboard launch link hai. Existing Codespace ko
resume karna; har baar naya create karna zaroori nahi. Port 8501 Private rehna
chahiye. Laptop par configured environment ho to repository root mein:

```powershell
.\.venv\Scripts\python.exe scripts/start_platform.py --ensure
```

Browser mein `http://127.0.0.1:8501` kholo. Local server ke liye laptop running
chahiye. GitHub daily ingestion isse alag workflow hai. Codespace bhi on-demand
session hai, permanent always-on website nahi.

Jupyter outputs `notebooks/` mein hain: M1/M2 combined notebook aur M3 se M10 tak
eight aur notebooks. Executed tables/graphs saved hain; corresponding HTML reading
copies bhi hain. Current repaired ML evidence `artifacts/remediation_v2/` mein hai;
older M7/M8 notebook results legacy historical research hain.

## 2. Data se result tak flow

`Treasury XML -> quality checks -> versioned SQL -> selected history -> curve ->
pricing -> rate risk -> market risk -> API/dashboard`.

Usi selected history se statistics, ML, model validation aur exception analysis
hote hain. Credit ka synthetic dataset separate hai. Har result ko source/date/
units se link karna zaroori hai: 2026 operational data automatically historical
training set mein mix nahi hota.

## 3. M1: data engine aur SQL

2010-2025 selected history mein 40,020 rows hain; 40,010 usable values hain.
Ek nonpublication placeholder date ki ten values null hain. Archive mein multiple
versions ho sakte hain; sab versions ko pool karna duplicate history banayega.

Dashboard Market data page par dates/tenors select karke missing/stale flags dekho.
SQL mein dataset version filter ke saath `LAG(rate)` use karke daily change nikalta
hai. `1 bp = 0.0001` decimal rate. Source mein 4.25 percent ko engine mein 0.0425
rakhna hai; 4.25 rakhoge to result wrong units mein hoga.

Explain karo: missing value ko zero kyun nahi fill kiya, repeated quote aur missing
publication alag kyun hain, aur source hash economic correctness kyun prove nahi karta.

## 4. M2: yield curve

Government par yields input hain. Idealized coupon instruments ke assumptions se
discount curve construct hoti hai. Linear/cubic interpolation aur NS/NSS comparison
available hai. Continuously compounded zero rate ke liye `D(t)=exp(-z(t)*t)`.

Worked synthetic example: constant zero rate 4%, maturity 2 years:
`D(2)=exp(-0.04*2)=0.92311635`. Rs 100 zero bond ka today PV approximately
Rs 92.311635 hai. Yeh continuous compounding example hai; next section annual
compounding use karti hai, isliye discount factor different hoga.

Curve page par eligible date/method compare karo; 2022-12-30 rejection inspect karo.
Rejection ka matlab engine result manufacture nahi karega. Treasury constant-maturity
curve ko OIS discount curve bolna incorrect hoga.

## 5. M3: bond aur swap pricing

Dirty price future cash flows ka discounted sum hai. Clean price = dirty minus
accrued. YTM woh single rate hai jo given price reproduce kare; curve pricing
different maturities par different discount factors use kar sakti hai.

Hand example, synthetic two-year bond, face 100, annual coupon 5, yield 4%,
settlement exactly coupon boundary and annual compounding:

`P = 5/1.04 + 105/(1.04^2) = 101.88609467`.

Accrued zero hone se clean aur dirty same hain. Beech coupon period mein settlement
karoge to accrual aur day count explicitly matter karenge. Dashboard Pricing page
mein saved example se start karo; coupon/yield change karke clean/dirty/cash flows
dekho. Basic swap mein receive-floating PV minus pay-fixed PV payer swap NPV hai.

## 6. M4: duration, convexity aur DV01

Usi two-year example ka Macaulay duration:
`[1*(5/1.04) + 2*(105/1.04^2)] / P`, approximately 1.952813 years.
Modified duration = Macaulay / 1.04, approximately 1.877705 years.
Positive-duration DV01 approximately `P * modified_duration * 0.0001`, yani
0.019131 currency units per 100 face. Yield 1 bp badhne par price approximately
utna girta hai; exact repricing mein convexity correction bhi hota hai.

Key-rate risk mein different maturity buckets bump hote hain. Dashboard par total
parallel DV01 ke saath bucket chart dekho. Explain karo ki current implementation
zero-node risk hai, market par-quote hedge calibration nahi.

## 7. M5: VaR, ES aur stress

VaR selected loss quantile hai; ES us tail ka expected loss hai. Confidence, holding
period, lookback aur distribution assumptions bataye bina number incomplete hai.
Historical/parametric/Monte Carlo methods compare karo. Hypothetical risk P&L ko
actual strategy returns mat bolo: valuation date frozen hai, carry/roll/fees nahi.

Market risk page mein confidence change karo. ES normally VaR se kam nahi honi
chahiye under the same loss/tail definition. Backtest exception model threshold
exceedance hai; har breach automatically data error nahi hota.

## 8. M6: statistical forecasting

Targets: next observed 10Y yield change (bp), up/down probability, aur next squared
change (bp squared). Train -> validation -> test chronological order mein hain.
Scaling/features future data dekhkar fit nahi hone chahiye.

AR past observations, MA past innovations, ARIMA differencing aur dependence,
GARCH conditional variance model karta hai. Stationarity tests proof nahi hain.
New validation compares five AR/MA/ARIMA forecast specifications against separately
written scalar equations with fixed parameters; optimizer abhi library ka hai.

## 9. M7: machine learning aur honest results

Linear/logistic, trees, forest, XGBoost/LightGBM; PCA, clustering aur Isolation
Forest available hain. Baseline comparison essential hai. Current selected XGBoost
mean model ka test RMSE approximately 5.4561 bp hai; zero-change baseline 5.3383 bp.
Lower RMSE better hai: selected model baseline ko beat nahi karta.

Interview mein yeh bolo: comparative research, validation-only selection aur
limitations demonstrate kiye; alpha establish nahi hua. SHAP feature contribution
hai, causal economic explanation nahi. Synthetic anomaly detection metrics ko
real market labelled anomaly performance mat bolo.

## 10. M8: validation kya extra karti hai

Development implementation ko separate formula/reference se challenge karte hain.
Example: tiny feature arithmetic difference ne legacy LightGBM ki 61 predictions
change ki, maximum about 0.879522 bp. Versioned `bp-8dp-v2` repair ke baad measured
feature reconstruction/prediction discrepancy zero hua; selected XGBoost reference
adapter bhi add hua. Old evidence overwrite nahi ki gayi.

Current detailed registry five models ka hai; wider 54-entry inventory ko 54
independently approved models mat bolo. Data drift, conditional-change proxies,
performance aur parameter/behavior monitoring inspect karo. Technical checks pass
hone se `live_approved` true nahi hota. Same author ke references external reviewer
ke signoff ke equivalent nahi hain.

## 11. M9: exception investigate karna

Exceptions page mein tenor, previous/current, change, threshold aur history dekho.
Learning exercise ke liye **synthetic case** choose karo. Evidence note ke saath
review karo; stale version update reject hona expected concurrency control hai.
Public candidates ko demo ke liye resolve mat karo. Flag ka matlab investigate
karna hai, automatically bad data announce karna nahi.

## 12. M10: credit extension

Hand example: PD 2%, LGD 40%, EAD 100,000 -> `EL=.02*.40*100000=800`.
Nominal expected loss hai; lifetime IFRS9 ECL nahi. AUC ranking measure karta hai;
calibration predicted probabilities aur observed default frequency ka match hai.
Achha ranking score automatically calibrated probabilities nahi deta.

Credit page par synthetic label, scorecard points, calibration, migration aur
observed-versus-expected losses dekho. No real lending-suitability claim.

## 13. Architecture aur reproducibility ko defend karna

API/UI numerical formula duplicate nahi karte; shared service engines ko call karta
hai. SQL database provenance/versioning preserve karta hai. Tests invalid requests,
authentication, numerical contracts, integration aur rejection states cover karte
hain. Docker/CI clean hosted environment mein checks run karte hain. Private
credentials `.runtime` mein hain; GitHub/source archive mein nahi.

README setup instructions follow karke fresh run, notebook execution aur one
source-to-result trace perform karo. `docs/specification/acceptance.json` requirement
map hai; `scripts/verify_original_scope.py` actual JUnit aur benchmark receipts
check karta hai. Passing map exhaustive financial correctness ka proof nahi.

## 14. Rehearsal: kaam jo personally karna hai

1. Bina notes two-year bond PV aur DV01 explain/reproduce karo.
2. Ek API/dashboard output ko engine aur source dataset tak trace karo.
3. Rejected curve, missing fixing aur invalid request ka reason explain karo.
4. Baseline underperformance aur already-inspected holdout honestly explain karo.
5. Synthetic exception review aur credit EL example perform karo.
6. `docs/interview_guide.md` ke questions ko apne words mein answer karo.

Yeh material prepared hai; personal mastery ya interview success ka certificate nahi.
Apna answer share karoge to mathematical/technical mistakes identify karke practice
ki ja sakti hai. User rehearsal ko software bug ya imaginary missing module nahi
count karte.
