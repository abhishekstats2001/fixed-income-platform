import numpy as np
import pytest
import QuantLib as ql
from fi_platform.pricing.options import black_scholes_price as bs,black_scholes_greeks as bg,black76_price as black,black76_greeks as fg,implied_volatility,implied_volatility_bs,crr,european_mc
from fi_platform.validation.options_reference import lognormal_payoff_integral


@pytest.mark.parametrize('kind',['call','put'])
@pytest.mark.parametrize('strike,expiry,vol',[(80,.25,.15),(100,1.,.2),(130,3.,.4),(100,.001,.05)])
def test_formulas_quantlib_quadrature_and_parity(kind,strike,expiry,vol):
    s=100.;r=.03;q=.01;f=s*np.exp((r-q)*expiry);df=np.exp(-r*expiry)
    own=bs(s,strike,expiry,r,vol,q,kind)
    reference=ql.blackFormula(ql.Option.Call if kind=='call' else ql.Option.Put,strike,f,vol*np.sqrt(expiry),df)
    assert own==pytest.approx(reference,abs=2e-12)
    assert own==pytest.approx(lognormal_payoff_integral(f,strike,expiry,vol,df,kind),abs=3e-10)
    assert bs(s,strike,expiry,r,vol,q)-bs(s,strike,expiry,r,vol,q,'put')==pytest.approx(s*np.exp(-q*expiry)-strike*df,abs=2e-12)


@pytest.mark.parametrize('kind',['call','put'])
def test_bs_greek_bump_ladder(kind):
    s,k,t,r,v,q=103.,100.,1.7,.03,.24,.015;g=bg(s,k,t,r,v,q,kind)
    for h in [1e-3,3e-4,1e-4]:
        delta=(bs(s+h,k,t,r,v,q,kind)-bs(s-h,k,t,r,v,q,kind))/(2*h)
        gamma=(bs(s+h,k,t,r,v,q,kind)-2*g['price']+bs(s-h,k,t,r,v,q,kind))/h**2
        assert delta==pytest.approx(g['delta'],abs=1e-8)
        assert gamma==pytest.approx(g['gamma'],abs=8e-6)
        for name,axis in [('vega',4),('theta',2),('rho',3),('dividend_rho',5)]:
            up=[s,k,t,r,v,q,kind];down=up.copy();up[axis]+=h;down[axis]-=h
            fd=(bs(*up)-bs(*down))/(2*h)*(-1 if name=='theta' else 1)
            assert fd==pytest.approx(g[name],rel=3e-5,abs=1e-7)


@pytest.mark.parametrize('kind',['call','put'])
def test_black_greek_conventions(kind):
    f,k,t,v,pay,r=100.,105.,1.5,.2,2.,.03;df=np.exp(-r*pay);g=fg(f,k,t,v,df,kind,discount_time=pay);h=1e-4
    assert (black(f+h,k,t,v,df,kind)-black(f-h,k,t,v,df,kind))/(2*h)==pytest.approx(g['delta'],abs=1e-8)
    assert (black(f+h,k,t,v,df,kind)-2*g['price']+black(f-h,k,t,v,df,kind))/h**2==pytest.approx(g['gamma'],abs=8e-6)
    assert (black(f,k,t,v+h,df,kind)-black(f,k,t,v-h,df,kind))/(2*h)==pytest.approx(g['vega'],rel=1e-6)
    theta=(black(f,k,t-h,v,np.exp(-r*(pay-h)),kind)-black(f,k,t+h,v,np.exp(-r*(pay+h)),kind))/(2*h)
    assert theta==pytest.approx(g['theta'],rel=1e-6)
    rho=(black(f,k,t,v,np.exp(-(r+h)*pay),kind)-black(f,k,t,v,np.exp(-(r-h)*pay),kind))/(2*h)
    assert rho==pytest.approx(g['rho'],rel=1e-7)


@pytest.mark.parametrize('kind',['call','put'])
@pytest.mark.parametrize('s,k,t,v',[(100,100,0,.2),(0,100,1,.2),(100,0,1,.2),(100,100,1,0)])
def test_boundaries(kind,s,k,t,v):
    expected=np.exp(-.03*t)*max((1 if kind=='call' else -1)*(s*np.exp(.02*t)-k),0.)
    assert bs(s,k,t,.03,v,.01,kind)==pytest.approx(expected)
    g=bg(s,k,t,.03,v,.01,kind);assert g['status'].startswith('boundary')
    if t==0 and s==k:assert g['delta'] is None and g['theta'] is None


@pytest.mark.parametrize('vol',[.05,.2,.8,2.])
@pytest.mark.parametrize('kind',['call','put'])
def test_implied_vol_round_trip(vol,kind):
    target=bs(100,105,2,.03,vol,.01,kind)
    iv=implied_volatility_bs(target,100,105,2,.03,.01,kind)
    assert iv['status']=='completed';assert iv['volatility']==pytest.approx(vol,abs=1e-9)
    assert abs(iv['residual'])<=iv['price_tolerance']


def test_iv_bounds_and_unidentifiable_cases():
    with pytest.raises(ValueError):implied_volatility(-1,100,100,1)
    with pytest.raises(ValueError):implied_volatility(101,100,100,1)
    assert implied_volatility(0,100,100,0)['status']=='not_identifiable'
    assert implied_volatility(100,100,100,1)['status']=='no_finite_solution'
    assert implied_volatility(0,100,100,1)['volatility']==0
    assert implied_volatility(1e-12,100,100,1)['status']=='below_price_resolution'
    assert implied_volatility(50,100,100,1,max_vol=.01)['status']=='unbracketed'
    with pytest.raises(ValueError):black(-.01,.02,1,.2)
    with pytest.raises(ValueError):bs(100,100,1,np.nan,.2)
    with pytest.raises(ValueError):black(100,100,1,.2,0)


@pytest.mark.parametrize('kind',['call','put'])
def test_crr_convergence_delta_and_american(kind):
    truth=bs(100,100,1,.03,.2,.01,kind);result=crr(100,100,1,.03,.2,.01,kind,steps=1600)
    assert abs(result['price']-truth)<.003
    assert result['delta']==pytest.approx(bg(100,100,1,.03,.2,.01,kind)['delta'],abs=.0005)
    am=crr(100,100,1,.03,.2,.01,kind,steps=800,exercise='american')
    eu=crr(100,100,1,.03,.2,.01,kind,steps=800)
    assert am['price']>=eu['price']-1e-12


def test_tree_hand_two_step_and_exercise_conditions():
    # S=100, u=1.2, d=1/1.2, r=q=0 => p=5/11, terminal call payoffs 44,0,0.
    result=crr(100,100,2,0,np.log(1.2),steps=2)
    assert result['price']==pytest.approx(44*(5/11)**2)
    eu=crr(100,100,1,.05,.2,steps=500);am=crr(100,100,1,.05,.2,steps=500,exercise='american')
    assert am['price']==pytest.approx(eu['price'],abs=1e-12);assert am['early_exercise_nodes']==0
    put=crr(50,100,1,.1,.2,kind='put',steps=500,exercise='american');assert put['price']==pytest.approx(50)
    dividend=crr(150,100,1,.01,.2,dividend=.2,steps=500,exercise='american');assert dividend['early_exercise_nodes']>0
    deterministic=crr(50,100,1,.1,0.,kind='put',exercise='american');assert deterministic['price']==50
    with pytest.raises(ValueError):crr(100,100,1,1.,.01,steps=2)
    with pytest.raises(ValueError):crr(100,100,1,.03,.2,steps=True)


@pytest.mark.parametrize('seed',[17,29,71])
@pytest.mark.parametrize('method',['plain','antithetic','control','antithetic_control'])
def test_mc_fixed_seeds_and_variance_reduction(seed,method):
    result=european_mc(100,100,1,.03,.2,.01,paths=30000,seed=seed,method=method)
    assert abs(result['price']-bs(100,100,1,.03,.2,.01))<5*result['standard_error']
    assert result['effective_independent_units']==(15000 if 'antithetic' in method else 30000)
    if 'control' in method:assert result['control_variance_ratio']>3
    assert result==european_mc(100,100,1,.03,.2,.01,paths=30000,seed=seed,method=method)


def test_antithetic_se_uses_pairs_and_invalid_mc():
    from scipy.stats import sem
    rng=np.random.Generator(np.random.PCG64(np.random.SeedSequence(19).spawn(2)[0]));z=rng.standard_normal(2000)
    pairs=np.exp(-.03)*np.maximum(100*np.exp(.03-.5*.2**2+.2*np.column_stack((z,-z)))-100,0.)
    result=european_mc(100,100,1,.03,.2,paths=4000,seed=19,method='antithetic')
    assert result['price']==pytest.approx(np.mean(pairs))
    assert result['standard_error']==pytest.approx(sem(pairs.mean(axis=1)))
    assert result['standard_error']!=pytest.approx(sem(pairs.ravel()),rel=.05)
    with pytest.raises(ValueError):european_mc(100,100,1,.03,.2,paths=101,method='antithetic')
    with pytest.raises(ValueError):european_mc(100,100,1,.03,.2,seed=-1)


def test_tiny_vol_atm_and_underflow_tails_preserve_bounds_and_parity():
    for forward in [.001,.01,.5,.99,1.,1.01,2.,100.,1000.]:
        for vol in [1e-8,1e-5,.01,.2,2.,8.]:
            call=black(forward,1,1,vol);put=black(forward,1,1,vol,kind='put')
            assert 0<=call<=forward and 0<=put<=1
            assert call-put==pytest.approx(forward-1,abs=1e-12)
    assert black(1,1,1,1e-16)==pytest.approx(1e-16/np.sqrt(2*np.pi),rel=1e-12,abs=0.)
