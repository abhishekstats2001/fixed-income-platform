"""Dated European rate options with an explicit single-curve model support matrix."""
from dataclasses import dataclass,replace
from datetime import date
import numpy as np
from scipy.optimize import brentq
import QuantLib as ql
from .dates import ScheduleSpec,build_schedule,year_fraction,calendar,qdate,pydate
from .curves import DatedCurve
from .swaps import VanillaSwap,price_swap
from .options.black76 import price as black_price,greeks as black_greeks
from .options.contracts import finite
from fi_platform.short_rates import Vasicek,CIR,HullWhite
from fi_platform.short_rates.contracts import loading


@dataclass(frozen=True)
class Caplet:
    fixing: date
    start: date
    end: date
    payment: date
    strike: float
    notional: float=1.
    day_count: str='ACT/360'
    kind: str='caplet'

    def __post_init__(self):
        for d in (self.fixing,self.start,self.end,self.payment):qdate(d)
        finite(self.strike,self.notional)
        if not self.fixing<=self.start<self.end<=self.payment or self.notional<=0 or self.kind not in ('caplet','floorlet'):
            raise ValueError('Require fixing<=start<end<=payment, positive notional, caplet/floorlet')
        if self.day_count not in ('ACT/360','ACT/365F','30E/360'):raise ValueError('Unsupported accrual basis')

    @property
    def accrual(self):return year_fraction(self.start,self.end,self.day_count)


def caplets_from_schedule(schedule:ScheduleSpec,strike,notional=1.,fixing_lag=2,day_count='ACT/360',kind='caplet'):
    if type(fixing_lag) is not int or not 0<=fixing_lag<=10:raise ValueError('Fixing lag must be 0..10 business days')
    cal=calendar(schedule.calendar)
    return [Caplet(pydate(cal.advance(qdate(p.start),-fixing_lag,ql.Days)),p.start,p.end,p.payment,strike,notional,day_count,kind) for p in build_schedule(schedule)]


@dataclass(frozen=True)
class EuropeanSwaption:
    expiry: date
    swap: VanillaSwap

    def __post_init__(self):
        qdate(self.expiry)
        if not isinstance(self.swap,VanillaSwap) or self.swap.spread!=0:raise ValueError('Zero-spread vanilla underlying required')
        floating=build_schedule(self.swap.schedule(False));cal=calendar(self.swap.calendar)
        first_fix=pydate(cal.advance(qdate(floating[0].start),-self.swap.fixing_lag,ql.Days))
        if self.expiry>first_fix:raise ValueError('Exercise after first floating fixing needs a different payoff model')
        if any(p.payment!=p.end for p in floating):raise ValueError('Model swaption requires end-paid floating coupons')


def _time(today,day):
    qdate(today);qdate(day)
    return (day-today).days/365.


def _fixed_caplet(instrument,today,discount_fn,fixings):
    if instrument.payment<=today:return {'price':0.,'status':'expired'}
    if instrument.fixing<=today:
        if not fixings or instrument.fixing not in fixings:raise ValueError('Observed fixing required on or before valuation date')
        rate=fixings[instrument.fixing];finite(rate)
        sign=1 if instrument.kind=='caplet' else -1
        return {'price':instrument.notional*instrument.accrual*discount_fn(instrument.payment)*max(sign*(rate-instrument.strike),0.),'status':'known_fixing'}
    return None


def caplet_black(instrument:Caplet,discount:DatedCurve,volatility,projection=None,fixings=None):
    projection=projection or discount;today=discount.reference_date
    if projection.reference_date!=today:raise ValueError('Discount/projection valuation dates must match')
    finite(volatility)
    if volatility<0:raise ValueError('Nonnegative Black volatility required')
    known=_fixed_caplet(instrument,today,discount.discount,fixings)
    if known:return known
    forward=(projection.discount(instrument.start)/projection.discount(instrument.end)-1)/instrument.accrual
    expiry=_time(today,instrument.fixing);payment=_time(today,instrument.payment);kind='call' if instrument.kind=='caplet' else 'put'
    result=black_greeks(forward,instrument.strike,expiry,volatility,discount.discount(instrument.payment),kind,discount_time=payment)
    scale=instrument.notional*instrument.accrual
    return {'price':scale*result['price'],'forward':forward,'accrual':instrument.accrual,'expiry_years':expiry,
            'vega':scale*result['vega'],'forward_delta':None if result['delta'] is None else scale*result['delta'],
            'status':'completed','convention':'Unshifted Black term-rate; explicit projection/discount curves; fixing-date expiry, payment-date discount'}


def swaption_black(instrument:EuropeanSwaption,discount:DatedCurve,volatility,projection=None):
    t=_time(discount.reference_date,instrument.expiry)
    if t<0:raise ValueError('Past swaption exercise cannot be inferred')
    swap=price_swap(instrument.swap,discount,projection);annuity=swap['fixed_annuity'];forward=swap['fair_fixed_rate']
    if annuity<=0 or forward is None:raise ValueError('Positive forward swap annuity required')
    kind='call' if instrument.swap.pay_fixed else 'put'
    # Annuity is the numeraire price, not an expiry discount factor.
    value=black_greeks(forward,instrument.swap.fixed_rate,t,volatility,annuity,kind)
    return {'price':instrument.swap.notional*value['price'],'annuity':annuity,'forward_swap_rate':forward,
            'vega':instrument.swap.notional*value['vega'],'forward_delta':None if value['delta'] is None else instrument.swap.notional*value['delta'],
            'status':'completed','convention':'European physical settlement; lognormal forward swap rate under annuity measure; annuity/curves frozen for forward delta and vega'}


def _model(model,rate):
    if not isinstance(model,(Vasicek,CIR,HullWhite)) or model.measure!='Q':raise ValueError('Supported Phase 1 Q model required')
    model.bond(0,0,rate)


def gaussian_exchange(model,rate,expiry,first,second,strike,kind='call'):
    """Option at expiry on P(expiry,first)-strike*P(expiry,second)."""
    _model(model,rate);finite(expiry,first,second,strike)
    if not isinstance(model,(Vasicek,HullWhite)):raise ValueError('Gaussian exchange analytic supports Vasicek/Hull-White only')
    if not 0<=expiry<=min(first,second) or strike<0:raise ValueError('Invalid Gaussian bond exchange dates/strike')
    k=model.kappa if isinstance(model,Vasicek) else model.a
    total=model.sigma*abs(loading(k,first-expiry)-loading(k,second-expiry))*np.sqrt(loading(2*k,expiry))
    p1=model.bond(0,first,rate);p2=model.bond(0,second,rate)
    return black_price(p1/p2,strike,expiry,total/np.sqrt(expiry) if expiry>0 else 0.,p2,kind)


def _swap_terms(instrument,today):
    periods=build_schedule(instrument.swap.schedule(True))
    payments=np.array([_time(today,p.payment) for p in periods]);accruals=np.array([year_fraction(p.start,p.end,instrument.swap.fixed_day_count) for p in periods])
    floating=build_schedule(instrument.swap.schedule(False))
    start=_time(today,floating[0].start);end=_time(today,floating[-1].end)
    # Jamshidian needs redemption at final fixed payment. Keep off-cycle schedules explicit.
    return start,end,payments,accruals


def _bond_values(model,time,maturities,states):
    values=[]
    for maturity in maturities:
        p0=model.bond(time,float(maturity),0.);b=-model.rate_sensitivities(time,float(maturity),0.)['dP_dr']/p0
        values.append(p0*np.exp(-b*states))
    return np.array(values)


def model_price(instrument,today,model,rate,method='analytic',paths=20000,steps=128,seed=17,fixings=None):
    _model(model,rate);qdate(today)
    if method not in ('analytic','conditional_mc'):raise ValueError('Use analytic or conditional_mc')
    cap=isinstance(instrument,Caplet)
    if not cap and not isinstance(instrument,EuropeanSwaption):raise ValueError('Unsupported rate option instrument')
    if cap:
        known=_fixed_caplet(instrument,today,lambda day:model.bond(0,_time(today,day),rate),fixings)
        if known:return known
        expiry=_time(today,instrument.fixing);start=_time(today,instrument.start);end=_time(today,instrument.end);payment=_time(today,instrument.payment)
    else:
        expiry=_time(today,instrument.expiry);start,end,payments,accruals=_swap_terms(instrument,today)
        if expiry<0:raise ValueError('Past exercise requires exercise history')
    if method=='analytic':
        if not isinstance(model,(Vasicek,HullWhite)):raise ValueError('CIR rate options support conditional_mc, not Gaussian analytic')
        if cap:
            if payment!=end:raise ValueError('Analytic caplet requires payment at accrual end; use conditional_mc for payment lag')
            strike=1+instrument.accrual*instrument.strike
            value=instrument.notional*gaussian_exchange(model,rate,expiry,start,end,strike,'call' if instrument.kind=='caplet' else 'put')
            return {'price':value,'status':'completed','method':'Gaussian bond exchange','curve_basis':'single model curve'}
        if instrument.swap.fixed_rate<0 or abs(payments[-1]-end)>1e-12:raise ValueError('Jamshidian requires nonnegative coupons and final fixed payment at floating maturity')
        coefficients=instrument.swap.fixed_rate*accruals;coefficients[-1]+=1.
        def objective(state):return sum(c*model.bond(expiry,t,state) for c,t in zip(coefficients,payments))/model.bond(expiry,start,state)-1
        low,high=-.1,.1
        for _ in range(12):
            if objective(low)*objective(high)<=0:break
            low*=2;high*=2
        else:raise ValueError('Jamshidian root not bracketed in bounded search')
        root=brentq(objective,low,high,xtol=1e-13)
        strikes=[model.bond(expiry,t,root)/model.bond(expiry,start,root) for t in payments]
        kind='put' if instrument.swap.pay_fixed else 'call'
        value=instrument.swap.notional*sum(c*gaussian_exchange(model,rate,expiry,t,start,k,kind) for c,t,k in zip(coefficients,payments,strikes))
        return {'price':float(value),'status':'completed','method':'Jamshidian Gaussian bond-exchange decomposition','root_rate':root,
                'root_residual':float(objective(root)),'bond_strikes':strikes,'curve_basis':'single model curve; zero spread; European physical settlement'}
    if type(steps) is not int or not 1<=steps<=4096:raise ValueError('Integer integration steps in [1,4096] required')
    if expiry==0:
        states=np.array([rate,rate]);integrals=np.zeros(2);integration='no_time_elapsed'
    else:
        sim=model.simulate(rate,np.linspace(0,expiry,steps+1),paths,seed);states=sim.rates[:,-1];integrals=sim.integrals[:,-1];integration=sim.integration
    if cap:
        ps,pe,pp=_bond_values(model,expiry,[start,end,payment],states)
        forward=(ps/pe-1)/instrument.accrual;sign=1 if instrument.kind=='caplet' else -1
        payoff=instrument.notional*instrument.accrual*pp*np.maximum(sign*(forward-instrument.strike),0.)
    else:
        ps,pe=_bond_values(model,expiry,[start,end],states);fixed=accruals@_bond_values(model,expiry,payments,states)
        sign=1 if instrument.swap.pay_fixed else -1
        payoff=instrument.swap.notional*np.maximum(sign*(ps-pe-instrument.swap.fixed_rate*fixed),0.)
    discounted=np.exp(-integrals)*payoff
    if not np.all(np.isfinite(discounted)):raise ValueError('Rate option MC overflow')
    mean=float(np.mean(discounted));se=float(np.std(discounted,ddof=1)/np.sqrt(len(discounted)))
    return {'price':mean,'standard_error':se,'ci95':[mean-1.959963984540054*se,mean+1.959963984540054*se],
            'status':'completed','method':'conditional_mc','paths':len(discounted),'seed':seed,'steps':steps,'integration':integration,
            'positive_payoffs':int(np.sum(payoff>0)),
            'curve_basis':'single model curve','warning':'Sampling interval excludes CIR discount-integration bias; zero payoff hits do not prove zero price; no calibrated stochastic basis'}


def model_sensitivities(instrument,today,model,rate,bump=1e-5):
    finite(bump)
    if bump<=0 or not isinstance(model,(Vasicek,HullWhite)):raise ValueError('Positive bump; deterministic analytic sensitivities support Gaussian models only')
    base=model_price(instrument,today,model,rate)['price']
    up=model_price(instrument,today,model,rate+bump)['price'];down=model_price(instrument,today,model,rate-bump)['price']
    result={'dP_dr0':(up-down)/(2*bump),'d2P_dr02':(up-2*base+down)/bump**2,'dv01_down':(down-up)/2/bump*1e-4,
            'bump':bump,'held_fixed':'Initial state bumps freeze Q parameters and deterministic HW shift; parameter bumps refit HW shift to the same initial curve'}
    for parameter in (('kappa','theta','sigma') if isinstance(model,Vasicek) else ('a','sigma')):
        value=getattr(model,parameter);h=max(abs(value)*1e-3,1e-6)
        if value-h<0 and parameter!='theta':
            result['dP_d'+parameter]=None;continue
        plus=replace(model,**{parameter:value+h});minus=replace(model,**{parameter:value-h})
        # At-time-zero HW curve refit requires the corresponding initial state.
        rup=plus.shift(0) if isinstance(model,HullWhite) else rate;rdown=minus.shift(0) if isinstance(model,HullWhite) else rate
        result['dP_d'+parameter]=(model_price(instrument,today,plus,rup)['price']-model_price(instrument,today,minus,rdown)['price'])/(2*h)
    return result


def model_mc_sensitivity(instrument,today,model,rate,parameter,bump,paths=12000,steps=128,seed=17):
    """Finite-bump sensitivity with independent up/down MC estimates and explicit SE."""
    _model(model,rate);finite(bump)
    if bump<=0 or type(seed) is not int or not 0<=seed<2**63-1:raise ValueError('Positive bump and bounded integer seed required')
    allowed=('initial_rate','a','sigma') if isinstance(model,HullWhite) else ('initial_rate','kappa','theta','sigma')
    if parameter not in allowed:raise ValueError('Unsupported model sensitivity parameter')
    plus=minus=model;up_rate=down_rate=rate
    if parameter=='initial_rate':up_rate+=bump;down_rate-=bump
    else:
        value=getattr(model,parameter);plus=replace(model,**{parameter:value+bump});minus=replace(model,**{parameter:value-bump})
        if isinstance(model,HullWhite):up_rate=plus.shift(0);down_rate=minus.shift(0)
    up=model_price(instrument,today,plus,up_rate,'conditional_mc',paths,steps,seed)
    down=model_price(instrument,today,minus,down_rate,'conditional_mc',paths,steps,seed+1)
    value=(up['price']-down['price'])/(2*bump)
    se=np.sqrt(up.get('standard_error',0.)**2+down.get('standard_error',0.)**2)/(2*bump)
    return {'parameter':parameter,'bump':bump,'sensitivity':float(value),'standard_error':float(se),
            'ci95':[float(value-1.959963984540054*se),float(value+1.959963984540054*se)],'independent_seeds':[seed,seed+1],
            'up_price':up['price'],'down_price':down['price'],'paths_per_side':paths,
            'definition':'Central finite-bump derivative; independent up/down streams; HW parameter bumps refit the same initial curve',
            'warning':'CI includes sampling error only, excluding finite-difference truncation, CIR integration bias and model error'}
