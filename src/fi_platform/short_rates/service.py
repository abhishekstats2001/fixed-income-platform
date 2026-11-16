"""Reproducible synthetic Phase 1 comparison; numeric JSON/CSV, no pickle."""
import csv,hashlib,json,subprocess
from datetime import datetime,timezone
from importlib.metadata import version
from pathlib import Path
import numpy as np
from . import Vasicek,CIR,HullWhite,SmoothDiscountCurve
from .estimation import estimate
from .calibration import calibrate


def models(config):
    required={'schema_version','model_version','parameter_source','data_label','measure','time_unit','rate_unit','seed','paths','steps','horizon','initial_rate','vasicek','cir','hull_white','curve'}
    if not isinstance(config,dict) or set(config)!=required:raise ValueError('Unknown or missing study fields')
    if type(config['schema_version']) is not int or config['schema_version']!=1 or config['model_version']!='1.0.0' or config['data_label']!='synthetic' or config['measure']!='Q':raise ValueError('Supported contract: version 1, model 1.0.0, synthetic Q study')
    if config['time_unit']!='years' or config['rate_unit']!='decimal_continuous' or not isinstance(config['parameter_source'],str) or not config['parameter_source'].startswith('synthetic://'):raise ValueError('Explicit synthetic provenance and financial units required')
    if type(config['steps']) is not int or not 2<=config['steps']<=2048:raise ValueError('Steps must be integer in [2,2048]')
    if not np.isfinite(config['horizon']) or not 0<config['horizon']<=30:raise ValueError('Horizon must lie in (0,30]')
    c=config['curve']
    if set(c)!={'times','zero_rates'}:raise ValueError('Curve requires times and zero_rates')
    times=np.asarray(c['times'],dtype=float);zeros=np.asarray(c['zero_rates'],dtype=float)
    if times.shape!=zeros.shape:raise ValueError('Curve time/rate shape mismatch')
    curve=SmoothDiscountCurve(times,np.exp(-times*zeros),config['parameter_source']+'/curve')
    return {'vasicek':Vasicek(**config['vasicek'],measure='Q'),'cir':CIR(**config['cir'],measure='Q'),'hull_white':HullWhite(**config['hull_white'],curve=curve,measure='Q')}


def run_request(request,output):
    request=Path(request);output=Path(output)
    if output.exists():raise ValueError('Choose a new output directory; evidence is immutable')
    raw=request.read_bytes();config=json.loads(raw);objects=models(config)
    times=np.linspace(0,config['horizon'],config['steps']+1);seed=config['seed'];rate=config['initial_rate']
    # Validate all simulation domains before creating an output folder.
    from .contracts import simulation_inputs
    simulation_inputs(times,config['paths'],seed,rate)
    if rate<0:raise ValueError('Comparison includes CIR and requires nonnegative initial rate')
    if config['horizon']>objects['hull_white'].curve.max_time or objects['hull_white'].curve.max_time<10:raise ValueError('Curve must cover study horizon and calibration instruments through year 10')
    output.mkdir(parents=True,exist_ok=False)
    rows=[];calibrations={};estimates={};simulations={};sensitivities=[]
    maturities=np.array([.25,.5,1.,2.,3.,5.,7.,10.])
    for name,model in objects.items():
        r0=float(model.shift(0)) if name=='hull_white' else rate
        sim=model.simulate(r0,times,config['paths'],seed)
        summary=sim.discount_summary();summary['analytic_price']=model.bond(0,config['horizon'],r0)
        summary['error']=summary['price']-summary['analytic_price']
        summary['initial_rate']=r0;simulations[name]=summary
        if name=='cir':summary['feller_inequality_satisfied']=model.feller
        for t in maturities:
            rows.append({'model':name,'maturity':float(t),'price':model.bond(0,float(t),r0),'zero_rate':float(-np.log(model.bond(0,float(t),r0))/t)})
        p=config[name]
        for key,value in p.items():
            bump=max(abs(value)*1e-3,1e-6);up=dict(p);down=dict(p);up[key]+=bump;down[key]-=bump
            if down[key]<0 and key!='theta':continue
            cls=type(model);extra={'curve':model.curve} if name=='hull_white' else {}
            # For HW use a conditional bond: at time zero curve fit erases a/sigma sensitivity.
            t0=1. if name=='hull_white' else 0.
            derivative=(cls(**up,measure='Q',**extra).bond(t0,5.,r0)-cls(**down,measure='Q',**extra).bond(t0,5.,r0))/(2*bump)
            sensitivities.append({'model':name,'parameter':key,'bump':bump,'valuation_time':t0,'fixed_rate':r0,'maturity':5.,'dP_dparameter':derivative})
        if name=='hull_white':
            instruments=np.array([[s,s+tenor,.8] for s in (.5,1.,2.,3.) for tenor in (2.,5.)])
            quotes=[model.bond_option(*i) for i in instruments]
            calibrations[name]=calibrate(name,instruments,quotes,[[.1,.01],[.5,.025]],curve=model.curve)
        else:
            cls=type(model);physical=cls(**p,measure='P')
            historical_times=np.linspace(0,80,2081)
            sample=physical.simulate(rate,historical_times,2,seed+1).rates[0]
            estimates[name]=estimate(name,sample,historical_times)
            np.savetxt(output/(name+'_synthetic_history.csv'),np.column_stack((historical_times,sample)),delimiter=',',header='time_years,instantaneous_short_rate',comments='')
            quotes=[model.bond(0,t,rate) for t in maturities]
            starts=[[.2,.03,.02],[1.,.06,.1],[.8,.03,.01]] if name=='vasicek' else [[.2,.03,.08],[1.,.06,.2]]
            calibrations[name]=calibrate(name,maturities,quotes,starts,rate=rate)
        np.savetxt(output/(name+'_paths.csv'),np.column_stack((times,sim.rates[:8].T)),delimiter=',',header='time,'+','.join('path_'+str(i) for i in range(min(8,config['paths']))),comments='')
    def write_csv(name,records):
        with (output/name).open('w',newline='',encoding='utf-8') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
    write_csv('model_curves.csv',rows);write_csv('parameter_sensitivities.csv',sensitivities)
    root=Path(__file__).resolve().parents[3]
    try:
        revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True,stderr=subprocess.DEVNULL).strip()
        dirty=bool(subprocess.check_output(['git','status','--porcelain'],cwd=root,text=True))
    except (OSError,subprocess.CalledProcessError):revision=None;dirty=None
    sources={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(__file__).parent.glob('*.py'))}
    status='completed' if all(v['status']=='completed' for v in [*estimates.values(),*calibrations.values()]) else 'review_required'
    report={'schema_version':1,'model_version':'1.0.0','status':status,'created_at_utc':datetime.now(timezone.utc).isoformat(),
            'config':config,'config_sha256':hashlib.sha256(raw).hexdigest(),'source_revision':revision,'working_tree_dirty':dirty,'source_hashes':sources,
            'versions':{x:version(x) for x in ('numpy','scipy','QuantLib')},'rng':'NumPy PCG64','time_unit':'years','rate_unit':'decimal_continuous',
            'input_curve_identity':objects['hull_white'].curve.identity,'curve_interpolation':'natural C2 cubic spline of log discounts including origin; no extrapolation',
            'simulation':simulations,'historical_P_estimation':estimates,'pricing_Q_calibration':calibrations,
            'curve_fit_max_error':float(max(abs(objects['hull_white'].bond(0,t,objects['hull_white'].shift(0))-objects['hull_white'].curve.discount(t)) for t in np.linspace(0,10,101))),
            'warnings':['All curves, paths and calibration quotes are synthetic, not live market evidence.',
                        'CIR discounts use trapezoidal integration: confidence intervals exclude integration bias.',
                        'Historical sample is an 80-year synthetic identification experiment, not available market coverage.',
                        'Technical validation is not independent human approval or production authorization.']}
    report['artifact_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(output.iterdir())}
    (output/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    return report
