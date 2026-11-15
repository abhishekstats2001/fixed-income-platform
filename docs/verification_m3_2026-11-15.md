# M3 verification — 15 November 2026

Release 0.5.0 closes the original M3 research acceptance checklist in
[m3_pricing.md](m3_pricing.md). The full local suite passed **185 tests, zero
failures/errors/skips**, including actual PostgreSQL. M3 adds 74 cases to the
111-test M1/M2 suite. Evidence: `artifacts/m3_pricing/test-results.xml`.

The seven bond benchmarks cover regular, short/long first, short/long final and
leap/EOM schedules, plus a nonflat M2 research curve. Maximum absolute clean-price
difference versus QuantLib is **8.53e-14 per 100**, within the predeclared 1e-9
tolerance. Three single/dual-curve swap benchmark cases differ by at most
**5.24e-10 currency units on 1 million notional**, within 1e-7. A separate test
compares a seasoned swap with an actual supplied fixing against QuantLib.

Additional tests cover analytical zero-bond formulas, exact schedule/day-fraction
fixtures, coupon/payment-date entitlement, face scaling, positive/zero/negative
YTM round trips, compounding conventions, missing fixings, payer/receiver signs,
fair-rate zero NPV, invalid inputs, curve horizons, output protection and rejection
of ineligible M2 curves. The JSON CLI was executed separately with a swap request.

The new M3 notebook executed **10 code cells and four embedded plots with zero
errors** in a fresh kernel. Historical database/CSV checksums were unchanged.
The earlier M1/M2 notebook also passed a fresh regression run: **16 code cells,
seven plots, zero errors**. Its canonical historical saved outputs are preserved.

Reproduction evidence is in `artifacts/m3_pricing/verification.json`,
`artifacts/m3_pricing/local_verification.json` and
`notebooks/02_M3_Pricing_Walkthrough_execution_receipt.json`. Full JSON examples,
cash-flow CSV and price/yield CSV accompany the report. The CI workflow runs the
complete tests, controlled PostgreSQL SQL exercise, M3 numerical benchmarks,
Docker Compose integration and both notebooks.

Calendar/day-count calculations share QuantLib with the library benchmark;
independent literal schedules, hand fractions and analytical identities check
that shared dependency. Our bond PV, YTM and swap valuation implementations are
separate from QuantLib's pricing engines. No organizationally independent
validation or live-pricing approval is implied.

No unfinished item remains in the stated M3 plain-bond/basic-swap scope.
M4 rate-risk analytics, later statistical/ML/credit modules and the final app/API
remain future work in the unchanged overall project specification.
