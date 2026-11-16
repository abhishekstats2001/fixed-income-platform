from datetime import date,timedelta
import numpy as np
import pytest
import QuantLib as ql
from scipy.integrate import quad
from fi_platform.short_rates import Vasicek,CIR,HullWhite,SmoothDiscountCurve,ModelCurve
from fi_platform.short_rates.contracts import loading,ou_integral_variance
from fi_platform.validation.short_rates_reference import riccati_bond,gaussian_integral_bond,hull_white_pde_bond
from fi_platform.pricing.curves import DatedCurve,FlatCurve


def curve():
    t=np.array([0.,.5,1.,2.,5.,10.,30.])
    return SmoothDiscountCurve(t,np.exp(-t*(.03+.001*t)),'synthetic://test')


@pytest.mark.parametrize('k',[0.,1e-10,1e-4,.3,4.])
@pytest.mark.parametrize('sigma',[0.,.015])
def test_vasicek_independent_prices_and_limits(k,sigma):
    m=Vasicek(k,.04,sigma,'Q')
    for t in [0.,1e-6,1.,10.]:
        price=m.bond(0,t,-.01)
        assert price==pytest.approx(riccati_bond('vasicek',k,.04,sigma,t,-.01),abs=2e-10)
        assert price==pytest.approx(gaussian_integral_bond(k,.04,sigma,t,-.01),abs=2e-11)
    if k==0:assert m.bond(0,3,.03)==pytest.approx(np.exp(-.09+sigma**2*27/6))


@pytest.mark.parametrize('theta,sigma',[(.04,.12),(.01,.3),(0.,.12),(.04,0.),(.04,1e-8)])
def test_cir_boundaries_and_riccati(theta,sigma):
    m=CIR(.3,theta,sigma,'Q')
    for t in [0.,1e-7,1.,30.]:
        for r in [0.,.03]:
            assert m.bond(0,t,r)==pytest.approx(riccati_bond('cir',.3,theta,sigma,t,r),abs=2e-10)
    s=m.simulate(0.,[0,.1,1.],10000,4)
    assert np.min(s.rates)>=0
    mean,var=m.moments(0.,1.)
    assert abs(np.mean(s.rates[:,-1])-mean)<5*np.sqrt(var/10000)+1e-12
    if theta==0:assert np.all(s.rates==0)
    if sigma==0:assert s.discount_summary()['price']==pytest.approx(m.bond(0,1.,0.))


@pytest.mark.parametrize('model',[Vasicek(.4,.05,.02,'Q'),CIR(.4,.05,.12,'Q')])
def test_quantlib_bond_reference(model):
    if isinstance(model,Vasicek):ref=ql.Vasicek(.03,model.kappa,model.theta,model.sigma,0.)
    else:ref=ql.CoxIngersollRoss(.03,model.theta,model.kappa,model.sigma)
    for t in [.1,1.,10.,30.]:assert model.bond(0,t,.03)==pytest.approx(ref.discountBond(0,t,.03),abs=1e-11)


def test_cir_zero_df_atom_from_positive_initial_state():
    m=CIR(.3,0.,.12,'Q');s=m.simulate(.03,[0.,1.],50000,92)
    scale=m.sigma**2*loading(m.kappa,1.)/4
    atom=np.exp(-.03*np.exp(-m.kappa)/(2*scale))
    observed=np.mean(s.rates[:,-1]==0)
    assert abs(observed-atom)<5*np.sqrt(atom*(1-atom)/50000)
    mean,var=m.moments(.03,1.)
    assert abs(np.mean(s.rates[:,-1])-mean)<5*np.sqrt(var/50000)
    assert np.var(s.rates[:,-1])==pytest.approx(var,rel=.04)


@pytest.mark.parametrize('a,sigma',[(0.,.012),(1e-9,.012),(.2,0.),(.2,.012),(2.,.1)])
def test_hull_white_initial_fit_pde_and_drift(a,sigma):
    c=curve();m=HullWhite(a,sigma,c,'Q')
    for t in np.linspace(0,30,47):assert m.bond(0,t,m.shift(0))==pytest.approx(c.discount(t),abs=1e-12)
    assert m.bond(1,7,.02)==pytest.approx(hull_white_pde_bond(m,1,7,.02),abs=3e-9)
    for t in [.2,.5,1.,3.,6.]:
        h=1e-6
        derivative=(m.shift(t+h)-m.shift(t-h))/(2*h)
        assert derivative+a*m.shift(t)==pytest.approx(m.theta(t),abs=1e-8)
    assert m.shift_integral(.3,4.)==pytest.approx(quad(m.shift,.3,4.,points=[.5,1.,2.])[0],abs=1e-9)


def test_hull_white_quantlib_flat_curve_and_options():
    c=SmoothDiscountCurve([0,5,30],np.exp(-.03*np.array([0,5,30])),'synthetic://flat')
    m=HullWhite(.2,.012,c,'Q')
    refdate=ql.Date(16,11,2026)
    handle=ql.YieldTermStructureHandle(ql.FlatForward(refdate,.03,ql.Actual365Fixed()))
    reference=ql.HullWhite(handle,.2,.012)
    for t,T in [(0.,5.),(1.,10.),(3.,7.)]:assert m.bond(t,T,.04)==pytest.approx(reference.discountBond(t,T,.04),abs=2e-9)
    for kind,code in [('call',ql.Option.Call),('put',ql.Option.Put)]:
        assert m.bond_option(2,7,.8,kind)==pytest.approx(reference.discountBondOption(code,.8,2,7),abs=1e-12)
    assert m.bond_option(2,7,.8)-m.bond_option(2,7,.8,'put')==pytest.approx(c.discount(7)-.8*c.discount(2))
    assert m.bond_option(0,5,.8)==pytest.approx(max(c.discount(5)-.8,0.))
    assert HullWhite(.2,0.,c,'Q').bond_option(2,7,.8)==pytest.approx(max(c.discount(7)-.8*c.discount(2),0.))


@pytest.mark.parametrize('seed',[13,29,71])
def test_joint_gaussian_mc_prices_and_moments(seed):
    for m,r0 in [(Vasicek(.3,.04,.02,'Q'),.03),(HullWhite(.2,.012,curve(),'Q'),curve().instantaneous_forward(0))]:
        s=m.simulate(r0,[0,2.],60000,seed);summary=s.discount_summary()
        assert abs(summary['price']-m.bond(0,2,r0))<5*summary['standard_error']
        mean,var=m.moments(r0,2.) if isinstance(m,Vasicek) else m.moments(0,r0,2.)
        assert abs(np.mean(s.rates[:,-1])-mean)<5*np.sqrt(var/60000)
        assert np.var(s.rates[:,-1])==pytest.approx(var,rel=.035)


def test_hull_white_bond_option_joint_discount_mc():
    m=HullWhite(.2,.02,curve(),'Q');s=m.simulate(m.shift(0),[0,2],100000,91)
    prices=np.array([m.bond(2,7,r) for r in s.rates[:,-1]])
    payoffs=np.exp(-s.integrals[:,-1])*np.maximum(prices-.8,0)
    se=np.std(payoffs,ddof=1)/np.sqrt(len(payoffs))
    assert abs(np.mean(payoffs)-m.bond_option(2,7,.8))<5*se


def test_euler_deterministic_convergence_and_reproducibility():
    m=Vasicek(.6,.04,0.,'Q');truth=m.bond(0,5,.03);errors=[]
    for steps in [8,32,128]:
        s=m.simulate(.03,np.linspace(0,5,steps+1),2,4,'euler')
        errors.append(abs(s.discount_summary()['price']-truth))
    assert errors[2]<errors[1]<errors[0]
    m=Vasicek(.4,.05,.02,'Q')
    assert np.array_equal(m.simulate(.03,[0,.2,1],5,4).rates,m.simulate(.03,[0,.2,1],5,4).rates)
    assert m.instantaneous_forward(0,5,.03)==pytest.approx(-(np.log(m.bond(0,5.0001,.03))-np.log(m.bond(0,4.9999,.03)))/.0002,abs=1e-10)
    assert m.yield_rate(0,0,.03)==.03
    assert np.exp(-5*m.yield_rate(0,5,.03))==pytest.approx(m.bond(0,5,.03))


def test_euler_stochastic_discrete_moments_and_joint_integral_covariance():
    m=Vasicek(.6,.04,.02,'Q');h=.25;n=8;paths=80000
    sim=m.simulate(.03,np.arange(n+1)*h,paths,523,'euler')
    decay=1-m.kappa*h
    mean=m.theta+(.03-m.theta)*decay**n
    variance=m.sigma**2*h*sum(decay**(2*j) for j in range(n))
    assert abs(np.mean(sim.rates[:,-1])-mean)<5*np.sqrt(variance/paths)
    assert np.var(sim.rates[:,-1])==pytest.approx(variance,rel=.025)
    exact=m.simulate(.03,[0.,2.],paths,523)
    covariance=np.cov(exact.rates[:,-1],exact.integrals[:,-1],ddof=1)[0,1]
    # Independent kernel covariance quadrature, not the production .5*sigma^2*B^2 expression.
    reference=quad(lambda u:m.sigma**2*np.exp(-m.kappa*u)*(1-np.exp(-m.kappa*u))/m.kappa,0,2.)[0]
    assert covariance==pytest.approx(reference,rel=.025)
    assert np.var(exact.integrals[:,-1])==pytest.approx(ou_integral_variance(m.kappa,m.sigma,2.),rel=.025)


@pytest.mark.parametrize('model',[Vasicek(.3,.04,.02,'Q'),CIR(.3,.04,.12,'Q'),HullWhite(.2,.012,curve(),'Q')])
def test_state_greeks_and_existing_dated_curve_integration(model):
    r=.03;h=1e-5;t=1.;T=5.;p=model.bond(t,T,r);g=model.rate_sensitivities(t,T,r)
    assert (model.bond(t,T,r+h)-model.bond(t,T,r-h))/(2*h)==pytest.approx(g['dP_dr'],rel=1e-8)
    assert (model.bond(t,T,r+h)-2*p+model.bond(t,T,r-h))/h**2==pytest.approx(g['d2P_dr2'],rel=3e-6)
    c=ModelCurve(model,r,10);dated=DatedCurve(date(2026,1,1),c)
    assert dated.discount(date(2026,1,1)+timedelta(days=365*5))==pytest.approx(model.bond(0,5,r))
    assert c.zero_rate(0)==r
    assert np.shape(c.zero_rate([1,2]))==(2,)
    assert c.forward_rate(1,2)==pytest.approx(np.log(model.bond(0,1,r)/model.bond(0,2,r)))


@pytest.mark.parametrize('bad',[-1.,float('nan'),float('inf'),True])
def test_invalid_model_parameters(bad):
    with pytest.raises(ValueError):Vasicek(bad,.04,.01,'Q')
    with pytest.raises(ValueError):CIR(.3,.04,bad,'Q')


@pytest.mark.parametrize('grid,paths,seed',[([1,2],10,1),([0,0],10,1),([0,np.nan],10,1),([0,1],1,1),([0,1],10,-1),([0,1],True,1),([0,1],3000000,1)])
def test_simulation_rejects_bad_requests(grid,paths,seed):
    with pytest.raises(ValueError):Vasicek(.3,.04,.01,'Q').simulate(.03,grid,paths,seed)


def test_measure_boundaries_and_invalid_curves():
    for cls in [Vasicek,CIR]:
        m=cls(.3,.04,.01,'P')
        with pytest.raises(ValueError):m.bond(0,1,.03)
        with pytest.raises(ValueError):m.simulate(.03,[0,1],10,1).discount_summary()
        with pytest.raises(ValueError):cls(.3,.04,.01,'historical')
    with pytest.raises(ValueError):CIR(0,.04,.1,'Q')
    with pytest.raises(ValueError):CIR(.3,-.1,.1,'Q')
    with pytest.raises(ValueError):CIR(.3,.04,.1,'Q').simulate(-.01,[0,1],10,1)
    with pytest.raises(ValueError):Vasicek(.3,.04,.01,'Q').bond(2,1,.03)
    with pytest.raises(ValueError):Vasicek(.3,.04,.01,'Q').simulate(.03,[0,1],10,1,'clip')
    with pytest.raises(ValueError):HullWhite(.2,.01,FlatCurve(.03),'Q')
    with pytest.raises(ValueError):HullWhite(.2,.01,curve(),'P')
    for times,dfs in [([1,2,3],[1,.9,.8]),([0,1,1],[1,.9,.8]),([0,1,2],[1,-1,.8]),([0,1,2],[1,np.nan,.8])]:
        with pytest.raises(ValueError):SmoothDiscountCurve(times,dfs,'synthetic')
    c=curve()
    with pytest.raises(ValueError):c.discount(31)
    with pytest.raises(ValueError):c.times[0]=1
    with pytest.raises(ValueError):HullWhite(.2,.01,c,'Q').bond_option(2,1,.8)
