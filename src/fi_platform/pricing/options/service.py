"""Bounded synthetic derivatives study with immutable numeric evidence."""
import csv,hashlib,json,subprocess
from pathlib import Path
from datetime import date,timedelta,datetime,timezone
from importlib.metadata import version
import numpy as np
from . import black_scholes_price,black_scholes_greeks,black76_price,implied_volatility,implied_volatility_bs,crr,european_mc
from ..rate_options import Caplet,EuropeanSwaption,model_price,model_sensitivities,model_mc_sensitivity,caplet_black,swaption_black
from ..swaps import VanillaSwap
from ..curves import FlatCurve,DatedCurve
from ..volatility_surface import VolatilitySurface
from fi_platform.short_rates import Vasicek,CIR,HullWhite,SmoothDiscountCurve


def write_csv(path,rows):
    with Path(path).open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def run_request(request,output):
    request=Path(request);output=Path(output)
    if output.exists():raise ValueError('Choose a new output directory')
    raw=request.read_bytes();config=json.loads(raw)
    fields={'schema_version','model_version','data_label','parameter_source','seed','paths','spot','strike','expiry','rate','dividend','volatility'}
    if not isinstance(config,dict) or set(config)!=fields:raise ValueError('Unknown/missing derivatives study fields')
    if type(config['schema_version']) is not int or config['schema_version']!=1 or config['model_version']!='1.0.0' or config['data_label']!='synthetic' or not isinstance(config['parameter_source'],str) or not config['parameter_source'].startswith('synthetic://'):raise ValueError('Versioned synthetic contract required')
    if type(config['paths']) is not int or not 100<=config['paths']<=30000 or config['paths']%2:raise ValueError('Study uses even 100..30000 paths for bounded CIR grids')
    args={k:config[k] for k in ('spot','strike','expiry','rate','dividend','volatility')}
    # Validate all general requests before writing artifacts.
    call=black_scholes_greeks(**args);european_mc(**args,paths=4,seed=config['seed'])
    output.mkdir(parents=True,exist_ok=False)
    analytics=[];trees=[];mc=[];ivs=[]
    for kind in ('call','put'):
        result=black_scholes_greeks(**args,kind=kind)
        analytics.append({'kind':kind,**{k:result[k] for k in ('price','delta','gamma','vega','theta','rho','dividend_rho')}})
        iv=implied_volatility_bs(result['price'],config['spot'],config['strike'],config['expiry'],config['rate'],config['dividend'],kind)
        ivs.append({'kind':kind,**iv})
        for steps in (50,51,100,101,200,201,400,401,800,801):
            for exercise in ('european','american'):
                tree=crr(**args,kind=kind,steps=steps,exercise=exercise)
                trees.append({'kind':kind,'exercise':exercise,'steps':steps,'price':tree['price'],'delta':tree['delta'],'early_exercise_nodes':tree['early_exercise_nodes'],'european_analytic':result['price']})
        for seed in (17,29,71):
            for paths in (4000,16000,64000):
                for method in ('plain','antithetic','control','antithetic_control'):
                    estimate=european_mc(**args,kind=kind,paths=paths,seed=seed,method=method)
                    mc.append({'kind':kind,'analytic':result['price'],**estimate})
    t=np.array([.25,.5,1.,2.,3.]);k=np.array([70.,80.,90.,100.,110.,120.,130.]);vols=np.empty((len(t),len(k)));quotes=[]
    for i,time in enumerate(t):
        for j,strike in enumerate(k):
            value=.5*black76_price(100,strike,time,.15)+.5*black76_price(100,strike,time,.30)
            inv=implied_volatility(value,100,strike,time)
            if inv['status']!='completed':raise ValueError('Synthetic mixture quote inversion failed')
            vols[i,j]=inv['volatility'];quotes.append({'maturity':time,'strike':strike,'undiscounted_call':value,'implied_vol':vols[i,j]})
    surface=VolatilitySurface(t,k,vols,100,.03,'synthetic://two-lognormal-mixture-common-forward')
    diagnostics={method:surface.diagnostics(method) for method in ('linear','pchip')};surface_rows=[]
    for time in np.linspace(.25,3,15):
        for strike in np.linspace(70,130,25):
            surface_rows.append({'maturity':time,'strike':strike,'linear_vol':surface.volatility(time,strike),'pchip_vol':surface.volatility(time,strike,'pchip'),
                                 'linear_call':surface.price(time,strike),'pchip_call':surface.price(time,strike,method='pchip')})
    today=date(2026,11,16);start=today+timedelta(days=365);end=today+timedelta(days=730)
    curve=SmoothDiscountCurve([0,5,30],np.exp(-.03*np.array([0,5,30])),'synthetic://flat');dated=DatedCurve(today,FlatCurve(.03))
    objects={'vasicek':Vasicek(.4,.04,.015,'Q'),'cir':CIR(.6,.04,.12,'Q'),'hull_white':HullWhite(.2,.012,curve,'Q')}
    cap=Caplet(start-timedelta(days=2),start,end,end,.035)
    swap=VanillaSwap(start,today+timedelta(days=365*6),1.,.035,floating_months=6,calendar='null',roll='unadjusted',fixing_lag=0)
    swaption=EuropeanSwaption(start,swap);rate_rows=[];risks={}
    for name,model in objects.items():
        for label,instrument in [('caplet',cap),('swaption',swaption)]:
            estimate=model_price(instrument,today,model,.03,'conditional_mc',paths=config['paths'],steps=128 if name=='cir' else 1,seed=config['seed'])
            analytic=model_price(instrument,today,model,.03)['price'] if name!='cir' else None
            rate_rows.append({'model':name,'instrument':label,'analytic':analytic,**estimate})
            if name!='cir':risks[name+'_'+label]=model_sensitivities(instrument,today,model,.03)
            else:risks[name+'_'+label]={parameter:model_mc_sensitivity(instrument,today,model,.03,parameter,bump,paths=config['paths'],seed=config['seed']+10) for parameter,bump in [('initial_rate',.002),('sigma',.006)]}
    write_csv(output/'analytical_greeks.csv',analytics);write_csv(output/'tree_convergence.csv',trees);write_csv(output/'surface_quotes.csv',quotes);write_csv(output/'surface_comparison.csv',surface_rows)
    write_csv(output/'monte_carlo.csv',[{k:r[k] for k in ('kind','method','seed','paths','effective_independent_units','price','analytic','standard_error','control_beta','control_variance_ratio')} for r in mc])
    write_csv(output/'rate_options.csv',[{k:r[k] for k in ('model','instrument','analytic','price','standard_error','paths','steps','integration')} for r in rate_rows])
    root=Path(__file__).resolve().parents[4]
    try:
        revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True,stderr=subprocess.DEVNULL).strip();dirty=bool(subprocess.check_output(['git','status','--porcelain'],cwd=root,text=True))
    except (OSError,subprocess.CalledProcessError):revision=None;dirty=None
    sources=list(Path(__file__).parent.glob('*.py'))+[root/'src/fi_platform/pricing/rate_options.py',root/'src/fi_platform/pricing/volatility_surface.py']
    report={'schema_version':1,'model_version':'1.0.0','status':'completed' if all(d['status']=='passed' for d in diagnostics.values()) else 'review_required',
            'created_at_utc':datetime.now(timezone.utc).isoformat(),'source_revision':revision,'working_tree_dirty':dirty,
            'config':config,'config_sha256':hashlib.sha256(raw).hexdigest(),'source_hashes':{p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
            'versions':{p:version(p) for p in ('numpy','scipy','QuantLib')},'analytical':analytics,'implied_volatility':ivs,'monte_carlo':mc,
            'rate_options':rate_rows,'rate_option_sensitivities':risks,'black_rate_options':{'caplet':caplet_black(cap,dated,.2),'swaption':swaption_black(swaption,dated,.2)},
            'surface_diagnostics':diagnostics,'surface_generation':{'forward':100.,'discount_rate':.03,'mixture_vols':[.15,.30],'mixture_weights':[.5,.5],'synthetic':True},
            'warnings':['Synthetic examples, not traded quotes.','CIR rate-option MC includes discount-integration bias.','Surface finite-grid diagnostics do not prove global absence of arbitrage.','Gaussian sensitivities use deterministic finite differences; CIR finite-bump sensitivities report independent-sampling uncertainty; portfolio integration remains Phase 3.']}
    report['artifact_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(output.iterdir()) if p.is_file()}
    (output/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    return report
