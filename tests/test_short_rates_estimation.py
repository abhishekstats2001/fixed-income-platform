import json
from pathlib import Path
import numpy as np
import pytest
from fi_platform.short_rates import Vasicek,CIR,HullWhite,SmoothDiscountCurve
from fi_platform.short_rates.estimation import estimate
from fi_platform.short_rates.calibration import calibrate
from fi_platform.short_rates.service import models,run_request
from fi_platform.cli import main


@pytest.mark.parametrize('name,cls,sigma',[('vasicek',Vasicek,.02),('cir',CIR,.12)])
def test_physical_likelihood_recovery_with_uncertainty(name,cls,sigma):
    m=cls(.6,.04,sigma,'P');t=np.linspace(0,100,2601);r=m.simulate(.03,t,2,76).rates[0]
    fit=estimate(name,r,t)
    assert fit['status']=='completed' and fit['measure']=='P'
    assert fit['parameters']['sigma']==pytest.approx(sigma,rel=.07)
    assert abs(fit['residual_mean'])<.05
    assert fit['residual_std']==pytest.approx(1,abs=.06)
    assert fit['uncertainty'] is not None
    for value,true,se in zip(fit['parameters'].values(),[.6,.04,sigma],fit['uncertainty']['standard_errors']):
        assert abs(value-true)<5*se
    irregular=t.copy();irregular[1::2]+=.005
    fit2=estimate(name,r,irregular)
    assert fit2['status']=='completed'


@pytest.mark.parametrize('name,cls,sigma',[('vasicek',Vasicek,.02),('cir',CIR,.12)])
def test_synthetic_bond_calibration_and_poor_fit(name,cls,sigma):
    m=cls(.6,.04,sigma,'Q');t=[.25,.5,1,2,3,5,10,20];prices=[m.bond(0,x,.03) for x in t]
    fit=calibrate(name,t,prices,[[.2,.03,.03],[1.,.05,.2],[.8,.03,.01]],rate=.03)
    assert fit['status']=='completed' and fit['measure']=='Q'
    assert fit['max_price_error']<1e-7
    assert fit['jacobian_rank']==3
    assert fit['parameters']['kappa']==pytest.approx(.6,rel=.02)
    assert fit['parameters']['sigma']==pytest.approx(sigma,rel=.02)
    broken=prices.copy();broken[2]*=1.2
    bad=calibrate(name,t,broken,[[.2,.03,.03]],rate=.03)
    assert bad['status']=='poor_fit'


def test_hull_white_calibration_uses_option_quotes_not_initial_curve():
    curve=SmoothDiscountCurve([0,5,30],np.exp(-.03*np.array([0,5,30])),'synthetic')
    m=HullWhite(.2,.012,curve,'Q')
    instruments=[[e,e+d,.8] for e in [.5,1,2,3] for d in [2,5]]
    quotes=[m.bond_option(*x) for x in instruments]
    fit=calibrate('hull_white',instruments,quotes,[[.1,.01],[.5,.03]],curve=curve)
    assert fit['status']=='completed' and not fit['weak_identification']
    assert fit['parameters']['a']==pytest.approx(.2,rel=1e-3)
    assert fit['parameters']['sigma']==pytest.approx(.012,rel=1e-3)


def test_invalid_estimation_and_calibration():
    t=np.arange(25);r=np.linspace(.01,.05,25)
    for name,rs,ts in [('bad',r,t),('vasicek',r[:3],t[:3]),('vasicek',np.ones(25),t),('cir',r-1,t),('cir',r,t[::-1])]:
        with pytest.raises(ValueError):estimate(name,rs,ts)
    with pytest.raises(ValueError):estimate('vasicek',r,t,starts=[[-1,.04,.02]])
    with pytest.raises(ValueError):calibrate('vasicek',[1,2],[.9,.8],[[.3,.04,.02]],rate=.03)
    with pytest.raises(ValueError):calibrate('vasicek',[1,2,3,4],[.9,.8,.7,.6],[[.3,.04,.02]],rate=.03,weights=[0]*4)
    with pytest.raises(ValueError):calibrate('cir',[1,2,3,4],[.9,.8,.7,.6],[[-1,.04,.02]],rate=.03)
    assert estimate('vasicek',r,t,starts=[])['status']=='failed'
    assert calibrate('vasicek',[1,2,3,4],[.9,.8,.7,.6],[],rate=.03)['status']=='failed'


def test_optimizer_success_is_not_price_acceptance_and_repeated_quotes_not_identification():
    model=Vasicek(.6,.04,.02,'Q');times=[.25,.5,1,2,3,5,10,20]
    fit=calibrate('vasicek',times,[model.bond(0,t,.03) for t in times],[[.2,.03,.03]],rate=.03)
    assert fit['starts'][0]['optimizer_success'] and fit['status']=='poor_fit'
    duplicate=model.bond(0,5,.03)
    weak=calibrate('vasicek',[5.]*4,[duplicate]*4,[[.2,.03,.02]],rate=.03)
    assert weak['weak_identification'] and weak['jacobian_rank']<3


def test_study_contract_cli_and_immutable_output(tmp_path):
    path=Path('config/short_rates/synthetic_study.json');config=json.loads(path.read_text())
    config['paths']=200;config['steps']=8
    request=tmp_path/'input.json';request.write_text(json.dumps(config));out=tmp_path/'study'
    assert main(['short-rates','--request',str(request),'--output',str(out)])==0
    report=json.loads((out/'report.json').read_text())
    assert report['curve_fit_max_error']<1e-12
    assert report['source_hashes'] and report['rng']=='NumPy PCG64'
    assert set(report['simulation'])=={'vasicek','cir','hull_white'}
    assert main(['short-rates','--request',str(request),'--output',str(out)])==1
    config['measure']='P'
    with pytest.raises(ValueError):models(config)
    config['measure']='Q';config['unexpected']=True
    with pytest.raises(ValueError):models(config)
    del config['unexpected'];config['schema_version']=True
    with pytest.raises(ValueError):models(config)
    config['schema_version']=1;config['parameter_source']=123
    with pytest.raises(ValueError):models(config)
