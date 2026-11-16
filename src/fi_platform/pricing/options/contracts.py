"""Option domains and explicit Greek units; decimal rates/vols, time in years."""
import numpy as np
from fi_platform.short_rates.contracts import finite


def option_inputs(underlying,strike,expiry,volatility,kind):
    finite(underlying,strike,expiry,volatility)
    if min(underlying,strike,expiry,volatility)<0 or kind not in ('call','put'):
        raise ValueError('Nonnegative underlying, strike, expiry, volatility; call/put required')
    return 1 if kind=='call' else -1


def discount(rate,time):
    finite(rate,time)
    value=float(np.exp(-rate*time))
    if not np.isfinite(value) or value<=0:raise ValueError('Discount outside numerical range')
    return value


def valid_price(value):
    if not np.isfinite(value) or value<0:raise ValueError('Option price outside numerical range')
    return float(value)


GREEK_UNITS={'delta':'price per underlying unit','gamma':'price per squared underlying unit',
             'vega':'price per 1.0 absolute volatility (divide by 100 for one vol point)',
             'theta':'calendar-time decay per year, not per day',
             'rho':'price per 1.0 continuously compounded rate (divide by 10000 for 1bp)'}
