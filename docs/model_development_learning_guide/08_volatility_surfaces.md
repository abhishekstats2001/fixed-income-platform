# A research volatility surface with inspectable diagnostics

## 1. Intuition

A volatility surface turns a rectangular grid of strike/expiry quotes into prices
between quoted points. A smooth-looking picture is not evidence of absence of
arbitrage. Quote conventions and the underlying must be defined before interpolation.

## 2. Assumptions

The implemented surface describes one common positive flat-forward martingale
underlying F and a deterministic discount rate. It is not a calendar comparison
between unrelated futures contracts and is not a three-axis swaption cube. Inputs
are positive increasing maturities/strikes and nonnegative finite Black volatilities.

## 3. Equations

At quote (T,K), total variance is `w(T,K)=sigma(T,K)^2*T`. Strike coordinate is
`x=log(K/F)`. Interpolate w, then return `sigma=sqrt(w/T)`. Pricing uses
`Black(F,K,T,sigma,exp(-rT))`. Calendar diagnostics compare **undiscounted** calls
at a fixed strike for this stated common martingale; raw discounted calls need not
increase with maturity when deterministic discounting changes.

## 4. Why the diagnostics follow from payoff properties

For each T, a call payoff decreases and is convex in K. Positive expectation
preserves those properties. Therefore call prices decrease with strike and adjacent
strike slopes must increase. Undiscounted call slope lies in [-1,0]. Price bounds
are max(F-K,0)<=C/D<=F. For a common martingale underlying, conditional Jensen
implies the undiscounted convex payoff expectation cannot decrease with maturity.
These arguments require the same underlying/carry assumptions across the compared
quotes; they cannot be transferred blindly to different deliverables or forwards.

## 5. Input interpretation

Volatility is an implied quote, not directly a realized-volatility estimate. The
surface's flat forward and discount rate are explicit. A label records provenance;
the generated study labels all quotes synthetic. Mutable input arrays are copied
and exposed read-only so later edits do not silently change an existing surface.

## 6. Interpolation and extrapolation

The baseline is bilinear interpolation of total variance in (T,log(K/F)). The
challenger uses shape-preserving PCHIP first across log strike, then maturity.
They reproduce quoted nodes but neither construction promises global option-price
convexity. Diagnostics run on the original quote grid and a denser query grid.

Default extrapolation is rejected. Explicit `flat_vol` clamps to boundary
volatility, retaining the actual query strike/time in pricing. This is a scenario
assumption, not fabricated market quotes or a global-arbitrage guarantee.

## 7. Python walkthrough

```python
import numpy as np
from fi_platform.pricing.volatility_surface import VolatilitySurface
s=VolatilitySurface([.25,1,2],[80,100,120],np.full((3,3),.2),
                    forward=100,discount_rate=.03,label='synthetic://flat')
print(s.volatility(.75,105),s.price(.75,105))
print(s.diagnostics('linear'))
```

The executed notebook additionally displays a nonflat synthetic mixture smile,
both interpolators, their differences and a deliberately inconsistent quote set.

## 8. Quote generation/calibration

The study generates calls as equal-weight mixtures of Black prices with .15 and
.30 volatilities, then inverts each price to implied volatility. A latent volatility
chosen at time zero gives a mixture of martingale GBMs, so the source quote family
has consistent payoff-based bounds/convexity. This does not prove that a subsequent
interpolator preserves those properties everywhere. Inversion residuals and the
chosen interpolation are separate parts of the evidence.

## 9. Validation

Tests check flat-surface node/interior recovery, both interpolators, positive
domains, read-only arrays and explicit extrapolation. Deliberately decreasing
calendar total variance and a spiked strike-volatility row must fail diagnostics.
The study compares interpolated prices/vols across a dense grid and reports each
method's finite-grid status. Failed diagnostics remain visible rather than being
renamed successful after smoothing.

## 10. Limitations/use cases

Finite-grid sanity checks are not a global proof. There is no SVI/SABR calibration,
full swaption cube, production extrapolation policy or liquid-market quote cleaning
claim. This is the requested two-dimensional research foundation and interpolation
sensitivity study. Additional market conventions require explicit extensions.

## 11. Interview questions and answers

**Why total variance?** It expresses accumulated diffusion variance and makes
calendar structure easier to inspect; it does not automatically enforce all arbitrage constraints.

**Can positive volatilities still imply arbitrage?** Yes: strike convexity or
calendar consistency can fail even when every individual volatility is positive.

**Why remove discounting in the calendar check?** The convex-payoff martingale
argument concerns expectations; changing deterministic discount factors can obscure it.

**Does PCHIP guarantee arbitrage-free prices?** No. Shape preservation in variance
coordinates is different from all required option-price inequalities.

## 12. Exercises

1. Build a flat .20 surface and reproduce every quoted and interior volatility.
2. Increase only the ATM quote sharply and identify the failed price inequality.
3. Compare linear and PCHIP at the same off-grid points; plot price differences.
4. Request an out-of-grid point under both policies and explain the resulting assumption.
5. Explain why a calendar check across two unrelated futures maturities is invalid
   without specifying a common underlying process and pricing convention.
