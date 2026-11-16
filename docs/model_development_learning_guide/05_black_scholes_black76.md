# Black-Scholes, Black-76 and implied volatility

## 1. Intuition

A call buys upside above a strike; a put buys downside protection. The option value
is a discounted expectation under a specified pricing measure. Black-Scholes uses
a spot asset with carry. Black-76 uses a positive forward and a discount factor.
Neither formula is an empirical guarantee that real prices follow lognormal paths.

## 2. Assumptions

European exercise, constant volatility, deterministic continuous rates/dividend
yield, no jumps/default/transaction costs, lognormal underlying. Inputs are price
units, decimal annual rates/volatility and years. Unshifted Black does not accept
negative forwards/strikes; normal or shifted models would be separate capabilities.

## 3. Equations and notation

For spot S, strike K, remaining time T, rate r, dividend yield q and volatility s:

    dS=(r-q)S dt+sS dW under Q
    F=S exp((r-q)T), D=exp(-rT)
    d1=[log(F/K)+s^2*T/2]/(s*sqrt(T)); d2=d1-s*sqrt(T)
    C=D[F N(d1)-K N(d2)]
    P=D[K N(-d2)-F N(-d1)].

Black-76 takes F and D directly. Black-Scholes computes them from S,r,q,T.

## 4. Derivation and parity

Ito applied to log S gives `d log S=(r-q-s^2/2)dt+s dW`, hence
`S_T=F exp(-s^2*T/2+s*sqrt(T)*Z)`, with standard normal Z. Integrate the call payoff
over `Z>[log(K/F)+s^2*T/2]/(s*sqrt(T))`. Completing the square in the exponential
times normal density shifts the lower limit by s*sqrt(T), producing N(d1) for the
asset term and N(d2) for the cash term. The put follows the complementary regions.
Subtracting payoffs yields C-P=D(F-K), independent of volatility.

For Black-Scholes, differentiation at fixed other inputs gives:

    delta_call=exp(-qT)N(d1); delta_put=exp(-qT)[N(d1)-1]
    gamma=exp(-qT)phi(d1)/(S*s*sqrt(T))
    vega=S exp(-qT)phi(d1)*sqrt(T)
    theta_call=-S exp(-qT)phi(d1)s/(2sqrt(T))
               +qS exp(-qT)N(d1)-rK exp(-rT)N(d2)
    rho_call=KT exp(-rT)N(d2).

Put theta/rho use the corresponding negative-tail terms. In differentiating the
price, the d1/d2 derivative terms cancel using `F phi(d1)=K phi(d2)`. This identity
is useful to derive delta and vega yourself rather than memorize every formula.

## 5. Parameter and Greek interpretation

Vega is per 1.0 absolute volatility: divide by 100 for one percentage point. Rho is
per 1.0 rate: divide by 10,000 for 1bp. Theta is calendar decay per year, `-dP/dT`,
not daily decay. Black-76 delta/gamma bump F, not spot. Its discount rho freezes F
and shifts D over an explicit `discount_time`, which may differ from option expiry.
Black theta freezes F and discount rate while both expiry and payment horizon
decrease; `theta_discount_fixed` is separately supplied. Do not mix these conventions.

## 6. Numerical method and boundaries

The implementation evaluates the out-of-money leg with log-normal-CDF differences
and reconstructs the in-the-money leg by parity. At F=K an erf expression preserves
tiny-volatility prices without subtracting nearly equal CDF values. Underflowed
tails are zero at floating-point resolution, not proof of zero economic probability.

T=0 and s=0 use intrinsic/deterministic limits. S/F=0 and K=0 have explicit limits.
At a payoff kink, unavailable Greeks are `None`, never invented zeros. The ATM
zero-volatility vega is a one-sided limit; expiry theta is not reported as smooth.

## 7. Python walkthrough

```python
from fi_platform.pricing.options import black_scholes_price, black_scholes_greeks
from fi_platform.pricing.options import black76_price, implied_volatility_bs
price = black_scholes_price(100,100,1,.05,.2)
print(price)  # about 10.4505835722
print(black_scholes_greeks(100,100,1,.05,.2))
print(implied_volatility_bs(price,100,100,1,.05))
```

The main study also uses r=.03,q=.01; its different example price is intentional.

## 8. Calibration: implied volatility

For a fixed contract, option price is monotone in s, with positive vega in the
smooth domain. The solver first checks lower intrinsic and upper price bounds,
then uses a bracketed Brent solve over an explicit maximum volatility. It returns
residuals, vega and price-resolution sensitivity. Upper-bound quotes have no finite
solution; expiry/zero-underlying cases can be nonidentifiable. A quote too close to
a bound is reported below price resolution. No root inside max_vol is `unbracketed`,
not a silently capped volatility. This is inversion, not proof of a market model.

## 9. Validation

Prices are compared with separate normal-payoff quadrature, QuantLib and a canonical
numerical fixture. Finite-difference ladders challenge delta/gamma/vega/theta/rho
and dividend sensitivity. Parity and price bounds are tested across deep tails and
tiny volatilities. IV round trips include calls/puts and high vol; invalid and
nonunique limits are tested explicitly. Date-based rate-option benchmarks use
their own expiry/payment conventions rather than reusing equity rho mechanically.

## 10. Limitations/use cases

Useful analytical benchmark and quote convention. No stochastic volatility,
discrete dividends, early exercise or negative-forward normal model is claimed.
Precision is limited near intrinsic/upper bounds, where IV can be economically
unidentifiable despite a small pricing residual.

## 11. Interview questions and answers

**Why does Black delta differ from spot delta?** Spot changes the forward through
carry; Black's named delta differentiates the forward directly.

**Why is IV difficult for deep OTM options?** Small vega magnifies price precision
errors; underflow/rounding can hide many possible volatility values.

**Does parity validate volatility?** No; parity is an accounting identity satisfied
by many models. It is an important but insufficient check.

**Why not Newton without a bracket?** Near-zero vega can create huge steps and
invalid volatilities. The bracket makes solver failure explicit.

## 12. Exercises

1. Derive the log-price SDE using Ito and reproduce the truncated-normal integral.
2. Verify the 10.4505835722 call fixture and derive its put from parity.
3. Bump s by .0001 and explain why the difference divided by .0001 is not vega
   per one percentage point until the stated unit conversion is applied.
4. Compare theta by shrinking T while also updating D, then while freezing D.
5. Create a quote above D*F and show that IV inversion rejects it before solving.
