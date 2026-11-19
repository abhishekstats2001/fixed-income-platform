"""Authored Hinglish teaching content. Used only by the PDF documentation builder."""

SOURCE_REVISION = '586e1a37b34731b63170f885308bdbc9ddf7e885'
DATE = '2026-11-19'
GUIDES = []


def guide(key, title, notebook, purpose, flow, concepts, findings, qa, exercises, sources, references, cells=None):
    GUIDES.append(dict(key=key, title=title, notebook=notebook, purpose=purpose, flow=flow,
        concepts=concepts, findings=findings, qa=qa, exercises=exercises, sources=sources,
        references=references, cells=cells))


guide('M1', 'Public data, quality checks aur SQL lineage', '01_M1_M2_Interactive_Walkthrough.ipynb',
'''Sabse pehle reliable input chahiye. M1 Treasury ke public nominal par-yield XML ko parse karke ten selected tenors, decimal units, quality flags aur dataset versions mein organise karta hai. Missing quote ko zero banana ya revised downloads ko ek dataset mein concatenate karna baad ke saare analytics ko distort kar sakta hai.

Notebook ingestion pipeline ko live download karke nahi chalata: woh selected historical CSV, saved audit aur read-only database se M1 evidence samjhata hai. Source deep dive mein actual parser aur immutable-write routine bhi diya hai, isliye notebook ke read-only display aur original data engineering ka difference clear rahega.''',
'Public XML -> raw SHA256 -> parser/rules/version -> observations + findings -> selected annual versions -> historical CSV/audit -> M2 curve inputs.',
[
('Units', 'Source ka 4.25 percent, storage mein 0.0425 hai. Decimal rate difference ko 10,000 se multiply karne par bp milta hai. Rate ko 100 se multiply karne par display percent milta hai.'),
('Missing versus zero', '0% valid economic quote ho sakta hai; NULL ka matlab usable published value nahi hai. Inko mix karne se artificial jumps aur wrong curve banti hai.'),
('Versioning', 'Raw bytes, source, parser version aur rules dataset identity ka hissa hain. Same input replay duplicate observations create nahi karta; revised input naya version banata hai.'),
('Quality versus truth', 'Large jump ya repeated quote investigation candidate hai. Market genuine move kar sakta hai; flag ko confirmed bad data mat bolo.'),
('SQL transaction', 'Related database changes transaction mein commit hote hain. Failure par rollback partial ingestion ko rokta hai. Raw immutable archive database se alag evidence layer hai.'),
('Calendar', 'Expected publication day aur calendar day alag hain. Weekend/holiday absent hone ko missing trading observation nahi ginna chahiye.')],
[
'Saved selected 2010-2025 history: 40,020 rows, 40,010 non-null rates, 10 missing rates. 2010-10-11 ki ten null entries retained hain; woh calendar holiday tha.',
'40,010 comparable Treasury/FRED pairs mein saved reconciliation zero value mismatches dikhata hai. Yeh archived comparison hai, aaj ka fresh vendor reconciliation nahi.',
'Calendar audit mein 4,001 expected usable dates, zero missing aur zero unexpected dates hain. Rule-calendar comparison formal Treasury certification nahi hai.'],
[
('Missing data fill kyun nahi ki?', 'Missing ko NULL + quality finding ke saath retain kiya. Zero/forward fill original observation nahi hota aur return distribution/curve fit badal sakta hai.'),
('Hash kya prove karta hai?', 'Same bytes ki identity/integrity. Hash alone economic correctness, original publication time ya externally signed provenance prove nahi karta.'),
('Database rows CSV se zyada kyun?', 'Database prior versions retain karta hai. Research extraction explicitly one selected annual version use karti hai; versions pool karna double counting hoga.'),
('Par yield aur spot rate same hain?', 'Nahi. Par yield coupon bond ko par par price karne wala coupon hai. Zero rate ek single payment ki discounting describe karta hai; conversion M2 karta hai.'),
('Daily job aur notebook mein difference?', 'Daily GitHub workflow public ingestion run karta hai. Notebook saved historical research inputs read karta hai. Dashboard availability bhi separate Codespace lifecycle hai.')],
[
('0.0425 ko percent aur bp mein likho.', '4.25%; level 425 bp. 0.0425 se 0.0430 move +5 bp hai.'),
('Tenor/date duplicate assertion hata do toh kya risk?', 'Equivalent/revised rows silently aggregate ho sakti hain. Assertion ka purpose unique research panel preserve karna hai.'),
('NULL ko zero fill kiye bina missing rows count karo.', 'history.rate.isna().sum(); saved baseline 10. Valid count notna().sum() = 40,010.')],
[('src/fi_platform/treasury.py','parse_xml'),('src/fi_platform/pipeline.py','immutable_write')],
['docs/m1_data_engine.md','artifacts/history_audit/coverage_report.json','docs/history_backfill.md'],
[4,6,8,10,12,14])

guide('M2', 'Par yields se research yield curves', '01_M1_M2_Interactive_Walkthrough.ipynb',
'''M2 ka question hai: observed par quotes se har cash-flow maturity ka discount factor kaise mile? Ten observed maturities ke beech missing semiannual par nodes interpolate hote hain; phir coupon equations sequentially solve karke discount factors nikalte hain. Linear/cubic zero interpolation aur NS/NSS parametric fitting compare hote hain.

Low in-sample error akela model selection nahi hai. Forward shape, held-out 5Y quote, optimizer-start sensitivity aur parameter identification bhi review hote hain. Original combined notebook ka setup M1 ke saath shared hai; is separate M2 guide mein setup aur curve cells include hain.''',
'Selected date/version -> ten par quotes -> assumed coupon grid -> bootstrap D(t) -> linear/cubic or NS/NSS -> fit/holdout/shape/stability gates -> accepted research curve or explicit rejection.',
[
('Discount factor', 'D(t) aaj ek unit future payment ki value multiplier hai. Continuous zero z(t)=-log(D(t))/t; is convention mein D(t)=exp(-z(t)*t).'),
('Bootstrap', 'Par equation 1 = c*sum(alpha_i*D_i)+D_T ko last unknown D_T ke liye solve karte hain. Prior coupon discount factors already available hone chahiye.'),
('Interpolation', 'Ten quotes se 61 nodes banna 61 observed instruments nahi hai. Inserted semiannual nodes modelling assumptions hain.'),
('NS/NSS', 'Beta loadings level/slope/curvature aur tau decay scales control karte hain. Flexible NSS weak identification aur alternate optimizer solutions ka risk badha sakta hai.'),
('Held-out', '5Y quote ko bootstrap aur fit se pehle remove karte hain. Iska error cross-sectional interpolation assess karta hai; future-time forecast performance nahi.'),
('Scenario definition', 'Input par quotes shock karke curves refit karna directly zero nodes bump karne se different hai. Shock units aur recalibration convention specify karo.')],
[
'2025-12-31 saved fit: NS RMSE 3.772299 bp; NSS 2.823810 bp. LINEAR/CUBIC node RMSE approximately 1.59e-12 bp construction ki wajah se hai, universal superiority nahi.',
'Same date held-out 5Y errors: linear/cubic +1.5 bp, NS -2.449298 bp, NSS -1.136295 bp. Saved selected research method NS tha; NSS weak parameter identification ke liye review-required tha.',
'A hypothetical $100 payment in 10 years ka LINEAR PV 65.691015 tha; +25 bp input-par shock/refit ke baad 64.075758, loss 1.615257. Yeh coupon Treasury ka market quote nahi.',
'65-date saved study mein several models/dates review-required rahe. Closure review ne four problematic dates ka rejection retain kiya. Treasury benchmark clean price 99.781736 per 100 aur accrued 0.092720 per 1000 matching quote conventions par reconcile hote hain.'],
[
('Zero RMSE wale model ko choose kyun nahi kiya?', 'Node interpolation by construction fit karti hai; held-out prediction, forward roughness aur stability alag quality criteria hain.'),
('Forward rate forecast hai?', 'Curve-implied discount-ratio rate hai. Risk premia aur future state uncertainty ki wajah se realised future rate ka guaranteed forecast nahi.'),
('NS vs NSS mein kya tradeoff?', 'NSS extra curvature flexibility deta hai, lekin weakly identified parameters, local optima aur shock instability ka risk bhi badhta hai.'),
('Negative forward arbitrage hai?', 'Automatically nahi. Negative rates possible hain; conventions, discount positivity aur instrument-price inequalities context mein assess karte hain.'),
('Rejected curve par fallback?', 'Research eligibility fail hone par error/review retain hota hai. Silent alternate method se successful-looking price manufacture nahi karte.')],
[
('D(2)=exp(-0.04*2) compute karo.', '0.92311635; 100-unit zero payoff ka PV 92.311635, continuous compounding assumption.'),
('SHOCK_BPS=-25 karo.', 'Ordinary positive cash flows ka PV usually increase hoga; par-refit response maturity-wise identical zero shift zaroori nahi.'),
('5Y held-out procedure notebook dekhe bina likho.', 'Mask 5Y; comparison on remaining quotes; model par_yield(5); subtract observed omitted quote; multiply difference by 10000.')],
[('src/fi_platform/curves/calibration.py','bootstrap_par'),('src/fi_platform/curves/models.py','loadings'),('src/fi_platform/curves/policy.py','assess')],
['docs/m2_yield_curves.md','docs/m1_m2_closure_2026-11-15.md','artifacts/completion/curves/summary.json'],
[4,6,14,16,18,20,22,24,26,28,30,32,34])

guide('M3', 'Dated bonds, clean/dirty price, YTM aur swaps', '02_M3_Pricing_Walkthrough.ipynb',
'''M3 curve ko contractual instrument cash flows ke saath connect karta hai. Schedule, accrual convention, payment calendar aur settlement decide karte hain ki kaunsa cash flow buyer ko milega. Engine apne pricing formulas use karta hai; QuantLib calendars/day-count aur separate valuation comparisons provide karta hai.

Notebook synthetic bond/swap example ko freshly calculate karta hai aur saved Treasury research curve ka separately labelled example dikhata hai. Curve price aur quoted YTM price dono legitimate conventions hain; inke inputs same nahi hain.''',
'Instrument + schedule -> coupon/principal cash flows -> settlement entitlement -> curve or yield discounting -> dirty -> accrued subtraction -> clean -> inverse YTM; swaps use projection plus discount curves.',
[
('Settlement discounting', 'PV at settlement = sum(CF_i*D(payment_i)/D(settlement)). Curve reference date ko settlement samajhne se systematic timing error aayega.'),
('Clean/dirty', 'Dirty buyer ka full value hai. Clean=dirty-accrued. Cash settlement comparison mein quoted per 100 aur face-scaled currency distinguish karo.'),
('YTM inverse problem', 'YTM root solver woh single yield dhundhta hai jo supplied clean price reproduce kare. Day count, frequency aur compounding fix karke hi round trip meaningful hai.'),
('Stub periods', 'Irregular first/last coupon mein actual reference periods matter karte hain. Har coupon ko blindly face*coupon/2 rakhna wrong ho sakta hai.'),
('Swap legs', 'Payer NPV=PV(float)-PV(fixed), no principal exchange. Forward simple rate projection discount factors se; payment PV discount curve se.'),
('Fixings', 'Already-reset floating coupons explicit historical fixing maangte hain. Missing fixing ko current forward se replace karna hindsight introduce karega.')],
[
'Synthetic 1m bond: curve dirty 1,027,712.74; clean 1,019,756.93; accrued 7,955.80 currency. Quoted-YTM clean 101.276066 per 100 different discount input se aata hai.',
'4.2% input YTM inverse solver se 4.2% recover hota hai. Yeh numerical inversion check hai, quoted market yield ki independent discovery nahi.',
'Synthetic payer swap NPV +31,132.552011, fair fixed rate approximately 4.6907%. Fair coupon par repricing NPV approximately zero. Archived M2-linked bond uses NS and keeps live_pricing_approved=False.'],
[
('Clean aur dirty mein kaunsa risk denominator?', 'Instrument/metric convention state karunga; M4 analytical yield duration dirty PV denominator use karti hai aur accrued/entitlement fixed rakhti hai.'),
('Price-yield curve downward kyun?', 'Positive fixed future flows ka discount factor yield badhne par ghatta hai; coupons/entitlement fixed hone par PV girta hai.'),
('Two curves kyun?', 'Projection floating cash flows estimate karti hai; discount curve un cash flows ko today value deti hai. Identical honi compulsory nahi.'),
('QuantLib comparison truly independent?', 'Valuation formula path separate hai, lekin calendar/day-count provider shared hai. Literal schedule/date tests shared-convention risk supplement karte hain.'),
('OIS support?', 'Is example ko basic term-rate vanilla swap kahunga; compounded overnight SOFR/OIS support ka claim nahi karunga.')],
[
('Annual coupon 5, face100, 2y yield4% ka price nikalo.', '5/1.04 +105/1.04^2 =101.88609467. Coupon-boundary settlement, annual compounding, no accrual.'),
('Swap fixed rate fair rate se badhao.', 'Payer pays more fixed; projection and discount fixed rakhne par NPV decreases.'),
('Face double karo.', 'Unchanged conventions/rates par currency price and accrued double, per 100 quote unchanged.')],
[('src/fi_platform/pricing/bonds.py','price_bond'),('src/fi_platform/pricing/bonds.py','yield_to_maturity'),('src/fi_platform/pricing/swaps.py','price_swap')],
['docs/m3_pricing.md','artifacts/m3_pricing/verification.json'])

guide('M4', 'Duration, convexity, DV01 aur portfolio shocks', '03_M4_Interest_Rate_Risk_Walkthrough.ipynb',
'''M3 ka price function ab differentiate hota hai: rates badlein toh value kitni badlegi? M4 analytical yield derivatives, curve/key-rate bumps, full scenario repricing aur signed portfolio aggregation banata hai. Greek local approximation hai; large stress ka exact repricing separately available hai.

One-currency bond, payer swap aur short zero portfolio mein positive/negative exposures add hote hain. Near-zero net portfolio value se divide karke unstable percentage duration nikalne ke bajay currency risk report kiya jata hai.''',
'Price function -> analytical delta/gamma -> central finite difference -> tenor-specific zero shocks -> full Hessian scenario -> signed position/portfolio totals.',
[
('DV01 sign', 'DV01=-dPV/dr*0.0001. Ordinary long bond ka positive DV01 rate-rise loss indicate karta hai. Signed PV01 opposite sign use karta hai.'),
('Duration', 'Macaulay PV-weighted cash-flow time; modified duration proportional price derivative. Compounding convention change ho toh formula/interpretation bhi change hoti hai.'),
('Taylor expansion', 'Delta P approximately -P*Dmod*delta y +0.5*P*C*(delta y)^2. Convexity correction local second order hai, exact guarantee nahi.'),
('Key risk', 'Piecewise-linear hat shocks continuous zero rates par lagte hain. Hat weights sum one; analytical key DV01 total parallel DV01 se reconcile hota hai.'),
('Numerical bump', 'Large h truncation error, tiny h cancellation error. Bump ladder derivative stability assess karta hai; smallest h automatically best nahi.'),
('Channels', 'Joint, discount-only aur projection-only sensitivities different questions hain. Historical fixings unchanged rehte hain.')],
[
'Saved synthetic bond modified duration 4.273818, convexity 21.58538, yield DV01 436.235636 currency/bp. Exact +1bp P&L -436.1255 approximately; convexity ki wajah se -DV01 se small difference.',
'Curve parallel DV01 448.654733, analytical key-sum error approximately 5.68e-14. Yield DV01 se difference expected hai: curve versus YTM shocks different hain.',
'+25bp curve shock exact P&L -11,151.328273; first order -11,216.368322; second order -11,151.071034. Quadratic approximation is case mein much closer hai.',
'Portfolio joint DV01 -159.274971 hai: payer swap/short bond long bond ko offset karte hain. Isse har stress mein profit guaranteed nahi.'],
[
('DV01 aur exact 1bp loss equal?', 'First derivative local estimate hai. Exact repricing mein higher-order terms hain; definitions aur finite bump distinguish karunga.'),
('Key-rate sum reconcile kyun?', 'Shock basis partition of unity hai. Analytical derivatives linear direction sum follow karte hain; finite bumps mein numerical/higher-order differences ho sakte hain.'),
('Bond ka short key negative kyun aa sakta hai?', 'Settlement-date discount-ratio exposure bhi included hai. Har isolated zero-node sensitivity ka sign total parallel duration jaisa compulsory nahi.'),
('Parallel hedge sufficient?', 'Nahi; curve twists, projection basis aur nonlinear exposures bach sakte hain. Key/channel view required hai.'),
('Large shocks par kya use karoge?', 'Full repricing ko scenario answer; Taylor errors ko diagnostic. Small-shock accuracy se stress accuracy infer nahi karunga.')],
[
('DV01=436.235636, +25bp ka first-order yield loss?', '-10,905.8909 currency. Notebook curve scenario se compare karte waqt risk factor difference yaad rakho.'),
('Bump 10,5,1,0.1bp compare karo.', 'DV01 error initially falls; convexity tiny bumps par cancellation dikha sakti hai.'),
('Portfolio position sign reverse karo.', 'Its PV and currency sensitivities sign flip; portfolio net risk reaggregate hoga.')],
[('src/fi_platform/risk/bonds.py','yield_risk'),('src/fi_platform/risk/shocks.py','central_risk'),('src/fi_platform/risk/bonds.py','bond_curve_scenario')],
['docs/m4_interest_rate_risk.md','artifacts/m4_risk/verification.json'])

guide('M5', 'Loss distributions, VaR, Expected Shortfall aur backtesting', '04_M5_Market_Risk_Walkthrough.ipynb',
'''M4 deterministic shock ka answer deta tha. M5 many shocks ki distribution se tail loss summarize karta hai. Historical full repricing, Gaussian delta-normal aur Gaussian full-repricing Monte Carlo alag approximations compare karte hain. Public Treasury par changes ko zero-rate proxy shocks mapping explicitly labelled hai.

Portfolio valuation date frozen hai: yeh risk-only replay hai, carry, cash settlements, aging, position changes ya real trading returns nahi. Scenario loss positive convention use hoti hai; gains negative losses hain.''',
'Selected history -> contiguous tenor changes -> lagged lookback -> correlated shocks -> position repricing -> aggregate loss -> VaR/ES + tail attribution -> next-observation exception tests.',
[
('VaR', 'Confidence alpha par loss distribution ka quantile. Maximum possible loss nahi; horizon, currency aur calibration window saath batana zaroori.'),
('ES', 'Worst 1-alpha probability mass ka average loss. Fractional boundary/ties ko weight karke exactly selected tail mass integrate hota hai.'),
('Aggregation', 'Same shock har position par apply karke P&L add karte hain, phir portfolio quantile. Individual VaRs directly sum karna dependence ignore karta hai.'),
('Gaussian model', 'Mean horizon h se, covariance h se scale hoti hai under iid increments. Square-root time scaling universal rule nahi.'),
('Backtest', 'Calibration uses preceding observations only. Realized next shock se exception indicator banta hai. Kupiec rate, Christoffersen clustering investigate karte hain.'),
('Stress', 'Historical endpoint or hypothetical vector ka full repricing, assigned probability ke bina. A crisis-rate proxy full liquidity/credit crisis nahi.')],
[
'Saved rolling study: 248 forecast dates; historical 95% model mein 12 exceptions vs12.4 expected, 99% mein 1 vs2.48 expected. High p-value especially sparse99% tail mein proof of correctness nahi.',
'Eight explicit stress scenarios retained hain. Parallel down100bp synthetic portfolio loss16,811.05; parallel up200bp gain 28,660.46. Signed hedge composition sign explain karti hai.',
'Separate exact zero-bond benchmark VaR 28,089.10086 and ES32,090.90982 ke against MC seed/sample comparisons hain; individual seed error monotonic decrease zaroori nahi.',
'Saved verification has 207 scenario comparisons,12 MC analytic cases and 1488 model/confidence forecast rows. Yeh unit-test total se different evidence counts hain.'],
[
('VaR 99% ka meaning?', 'Specified horizon par model ke under roughly1% outcomes VaR se worse ho sakte hain; worst-case bound nahi.'),
('MC zyada paths means correct risk?', 'Sampling noise kam hota hai; wrong Gaussian tail, factor mapping ya parameter assumptions correct nahi hote.'),
('ES contributions sum kaise?', 'Same portfolio-tail weights position losses par apply hote hain; un contributions ka sum portfolio ES reproduce karta hai.'),
('Zero exceptions good?', 'Sample size aur expected exception count dekhenge. Too-conservative model bhi zero exceptions de sakta hai; small samples weak evidence hain.'),
('Point-in-time data?', 'Selected archive contains later revisions possible; chronological split original publication-vintage database nahi banata.')],
[
('100 losses, alpha=.975 par ES tail mass?', '2.5 observations equivalent: worst two full +boundary half, ties proportionally shared.'),
('VaR se portfolio expected average loss pata chalta hai?', 'Nahi; quantile and unconditional mean different summaries hain.'),
('Lookback 250 se 500 karo.', 'Estimate stability/adaptation tradeoff examine karo; larger history automatically most relevant regime nahi.')],
[('src/fi_platform/market_risk/metrics.py','empirical_tail'),('src/fi_platform/market_risk/metrics.py','gaussian_portfolio'),('src/fi_platform/market_risk/backtest.py','coverage_tests')],
['docs/m5_market_risk.md','artifacts/m5_market_risk/verification.json'])
