"""Published auction price and independent dated-cashflow QuantLib benchmarks."""
from datetime import date
import hashlib,json
from pathlib import Path
import requests
import QuantLib as ql
import numpy as np
from fi_platform.curves.bonds import quote_price,regular_coupon_dates
from fi_platform.curves.service import load_curve_inputs,comparison
from fi_platform.database import make_engine
from fi_platform.history import write_json
from fi_platform.pipeline import utc_now


def qdate(d):return ql.Date(d.day,d.month,d.year)


def main():
    root=Path(__file__).resolve().parents[1]
    out=root/'artifacts/completion/bond_benchmark'
    out.mkdir(parents=True,exist_ok=True)
    url='https://www.treasurydirect.gov/instit/annceresult/press/preanre/2025/R_20251124_3.pdf'
    pdf=out/'Treasury_auction_91282CPL9.pdf'
    if not pdf.exists():
        response=requests.get(url,timeout=(15,45));response.raise_for_status();pdf.write_bytes(response.content)
        write_json(out/'source_receipt.json',{'url':url,'retrieved_at':utc_now().isoformat(),'sha256':hashlib.sha256(pdf.read_bytes()).hexdigest()})
    receipt=json.loads((out/'source_receipt.json').read_text())
    assert receipt['sha256']==hashlib.sha256(pdf.read_bytes()).hexdigest()
    dated,maturity,settlement,asof=date(2025,11,30),date(2027,11,30),date(2025,12,1),date(2025,11,24)
    coupon,yield_rate=0.03375,0.03489
    own=quote_price(dated,maturity,settlement,coupon,yield_rate)
    compound=quote_price(dated,maturity,settlement,coupon,yield_rate,first_period='compound')
    schedule=ql.Schedule(qdate(dated),qdate(maturity),ql.Period(6,ql.Months),ql.NullCalendar(),ql.Unadjusted,ql.Unadjusted,ql.DateGeneration.Backward,True)
    dc=ql.ActualActual(ql.ActualActual.Bond,schedule)
    ql.Settings.instance().evaluationDate=qdate(asof)
    unadjusted=ql.FixedRateBond(0,100,schedule,[coupon],dc,ql.Unadjusted,100,qdate(dated),ql.NullCalendar())
    qclean=unadjusted.cleanPrice(yield_rate,dc,ql.Compounded,ql.Semiannual,qdate(settlement))
    qai=unadjusted.accruedAmount(qdate(settlement))
    assert abs(own['clean']-99.781736)<0.0000005
    assert abs(own['accrued']*10-0.09272)<0.000005
    assert abs(compound['clean']-qclean)<1e-9 and abs(own['accrued']-qai)<1e-9
    replay=json.loads((root/'artifacts/history_audit/replay_verification.json').read_text())
    history=root/replay['history_report'].replace('\\','/')
    engine=make_engine('sqlite:///'+(root/'data/history/demo.db').as_posix())
    inputs=load_curve_inputs(engine,history,asof)
    curves,_=comparison(np.array(inputs['times']),np.array(inputs['par_rates']))
    calendar=ql.UnitedStates(ql.UnitedStates.GovernmentBond)
    bond=ql.FixedRateBond(0,100,schedule,[coupon],dc,ql.Following,100,qdate(dated),calendar)
    # Use supplied settlement, not an inferred trade settlement lag.
    payments=[calendar.adjust(qdate(d),ql.Following) for d in regular_coupon_dates(dated,maturity)[1:]]
    qsettle=qdate(settlement)
    nodes=sorted(set([qdate(asof),qsettle]+payments))
    times=np.array([(d-qdate(asof))/365 for d in nodes])
    cashflows=[100*coupon/2+(100 if i==len(payments)-1 else 0) for i in range(len(payments))]
    curve_prices={}
    for method,curve in curves.items():
        discounts=curve.discount(times)
        qcurve=ql.DiscountCurve(nodes,list(discounts),ql.Actual365Fixed(),calendar)
        bond.setPricingEngine(ql.DiscountingBondEngine(ql.YieldTermStructureHandle(qcurve)))
        # BondFunctions uses the explicit settlement and discounts each dated cash flow.
        quantlib_clean=ql.BondFunctions.cleanPrice(bond,qcurve,qsettle)
        dirty=sum(cf*curve.discount((d-qdate(asof))/365) for d,cf in zip(payments,cashflows))/curve.discount((qsettle-qdate(asof))/365)
        clean=dirty-own['accrued']
        assert abs(clean-quantlib_clean)<1e-9
        curve_prices[method]={'clean':clean,'quantlib_clean':quantlib_clean,'library_error':clean-quantlib_clean,
                              'difference_from_auction_price':clean-99.781736}
    report={'cusip':'91282CPL9','source_url':url,'source_sha256':receipt['sha256'],'quantlib_version':ql.__version__,
            'dated_date':str(dated),'settlement':str(settlement),'maturity':str(maturity),'coupon':coupon,'auction_yield':yield_rate,
            'published_clean_per_100':99.781736,'published_accrued_per_1000':0.09272,'own_quote_price':own,
            'quantlib_compound_clean':qclean,'own_compound_clean':compound['clean'],'quantlib_accrued':qai,'status':'passed',
            'fractional_period_note':'Treasury auction uses simple first-fraction discounting; QuantLib Compounded uses fractional powers. Matched under their respective conventions.',
            'dated_curve_prices':curve_prices,'curve_input':inputs,
            'scope':'One real auction instrument; quote formula and four dated-curve valuations independently checked.',
            'limitations':['Auction yield and closing par curves are different observations; residuals are not required to vanish.',
                           'No OIS/swap calibration or general odd-coupon/security master implementation is claimed.']}
    write_json(out/'verification.json',report)
    print(json.dumps({'status':'passed','clean':own['clean'],'quantlib_clean':qclean,'curve_prices':curve_prices},indent=2))


if __name__=='__main__':main()
