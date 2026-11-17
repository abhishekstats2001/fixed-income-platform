"""Small from-scratch derivation exercises with declared, bounded comparisons."""
import argparse,json,math
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))


def run_demo():
    from fi_platform.short_rates.vasicek import Vasicek
    from fi_platform.pricing.options.black76 import price
    checks=[]
    def check(name,actual,expected,tolerance):
        error=abs(float(actual)-float(expected));passed=error<=tolerance
        checks.append({'check':name,'actual':float(actual),'reference':float(expected),'absolute_error':error,'tolerance':tolerance,'passed':passed})
        if not passed:raise AssertionError(name)
    k,theta,sigma,rate=.6,.04,.015,.03;model=Vasicek(k,theta,sigma,'Q');curves=[]
    # Solve the OU process on paper first. Then integrate the deterministic mean
    # and stochastic integral kernel, independently of production bond helpers.
    for maturity in (1.,3.,5.,10.):
        mean=quad(lambda u:theta+(rate-theta)*math.exp(-k*u),0,maturity,epsabs=1e-12)[0]
        variance=quad(lambda u:(sigma*(1-math.exp(-k*(maturity-u)))/k)**2,0,maturity,epsabs=1e-12)[0]
        derived=math.exp(-mean+.5*variance);actual=model.bond(0,maturity,rate)
        check('OU integral bond '+str(maturity),actual,derived,1e-11)
        curves.append({'maturity':maturity,'derived_price':derived,'engine_price':actual,'mean_integral':mean,'variance_integral':variance})
    h=1e-5;maturity=5.;b=(1-math.exp(-k*maturity))/k
    finite_delta=(model.bond(0,maturity,rate+h)-model.bond(0,maturity,rate-h))/(2*h)
    check('OU state derivative',finite_delta,-b*model.bond(0,maturity,rate),1e-8)
    f,strike,t,vol,df=103.,100.,1.5,.2,math.exp(-.03*1.5)
    d1=(math.log(f/strike)+.5*vol*vol*t)/(vol*math.sqrt(t));d2=d1-vol*math.sqrt(t)
    hand=df*(f*ndtr(d1)-strike*ndtr(d2));call=price(f,strike,t,vol,df,'call');put=price(f,strike,t,vol,df,'put')
    check('Black76 direct expectation formula',call,hand,1e-11)
    check('Black76 discounted forward parity',call-put,df*(f-strike),1e-11)
    # This simple exercise integrates the payoff directly; it is not the platform
    # reference adapter and makes no claim of organizational independence.
    kink=(math.log(strike/f)+.5*vol*vol*t)/(vol*math.sqrt(t))
    integrated=df*quad(lambda z:(f*math.exp(-.5*vol*vol*t+vol*math.sqrt(t)*z)-strike)*math.exp(-z*z/2)/math.sqrt(2*math.pi),kink,12,epsabs=1e-11)[0]
    check('Black76 Gaussian payoff integration',call,integrated,1e-9)
    rng=np.random.default_rng(20261117);convergence=[]
    for n in (1000,5000,20000):
        z=rng.normal(size=n);payoff=df*np.maximum(f*np.exp(-.5*vol*vol*t+vol*math.sqrt(t)*z)-strike,0)
        estimate=float(payoff.mean());se=float(payoff.std(ddof=1)/math.sqrt(n))
        convergence.append({'paths':n,'estimate':estimate,'standard_error':se,'lower95':estimate-1.96*se,'upper95':estimate+1.96*se,'analytical':call,'covers95':abs(estimate-call)<=1.96*se})
        check('Declared 5-SE sampling gate '+str(n),estimate,call,5*se)
    from fi_platform.ml.promotion import promote,BASELINES
    rows=[{'fold':str(i),'stage':'validation','category':c,'model':name,'loss':loss,'observations':100}
          for c,base in BASELINES.items() for i in range(3) for name,loss in [(base,1.),('complex_challenger',1.05)]]
    selection=promote(rows,['0','1','2'])
    check('Underperforming challenger is not promoted',sum(s['selected_model']==BASELINES[c] for c,s in selection.items()),3,0)
    return {'status':'passed','checks':checks,'curves':curves,'monte_carlo':convergence,
        'black76':{'call':call,'put':put,'parity_rhs':df*(f-strike)},'promotion':selection,
        'limitations':'Teaching exercise on synthetic inputs. 95% coverage is reported, not forced; 5-SE is a separate fixed-seed regression gate. Same project authorship; no human independent approval.'}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    if args.output.exists():raise ValueError('Choose a new interview output file')
    result=run_demo();args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'status':'passed','checks':len(result['checks']),'output':str(args.output)}))
