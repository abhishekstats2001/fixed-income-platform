# M5 verification record — 15 November 2026

Release 0.7.0 implements the original market-risk research scope. See the
[methodology and requirement mapping](m5_market_risk.md) for assumptions and
limitations; completeness refers to that supported research scope.

Observed local verification:

- **286 tests passed, zero skipped**, including 41 new M5 cases, earlier
  milestones, cloud persistence and actual PostgreSQL.
- **207 scenario/position comparisons** across joint, discount and projection
  channels reconcile the compiled full-repricing engine with M3. Maximum
  difference is about `6.97e-10` currency units, below the `3e-7` tolerance.
- **12 Monte Carlo sampling cases**, using three seeds at four sample sizes,
  compared with an exact nonlinear zero-bond loss VaR/ES formula. At 100,000
  draws, all selected-seed relative errors are below the declared 2% tolerance.
- Empirical fractional-tail/tie handling, Gaussian closed forms, covariance
  singularity, signed cancellation and ES/Euler allocations are verified.
- Coverage statistics match the published MathWorks example within `5e-6`.
  Zero/all-exception and unestimable independence states are explicitly tested.
- Future-outcome perturbation does not change earlier rolling forecasts.
  Invalid/missing data is rejected or reported as skipped without gap bridging.
- The default study includes **248 forecast dates, 1,488 model/confidence rows,
  three historical and five hypothetical stresses**. No dates were skipped.
- M5 notebook: **11 executed code cells, six figures, zero errors**, fresh kernel.
- Historical SQLite and audited CSV checksums unchanged.

Evidence: `artifacts/m5_market_risk/verification.json`, `test-results.xml`,
`repricing_benchmarks.csv`, `monte_carlo_convergence.csv`, and the full `study/`
JSON/CSV reports. The notebook execution receipt contains input/output hashes.

The updated hosted CI verifies all tests, PostgreSQL/Compose, M3/M4/M5 numerical
benchmarks and all four notebooks. The final OneDrive/GitHub release package
includes `github_run_verification.json` with the exact commit, run URL and job
and step results. The delivery manifest and ZIP SHA256 support byte verification.

The notebook calculates frozen-date hypothetical rate-risk P&L, not actual
trading returns. Treasury par changes are explicitly mapped as zero-rate proxy
shocks; selected historical vintages are not point-in-time data. Sparse tail
statistics and Gaussian assumptions remain limitations, not unresolved coding
failures. The results do not imply model or regulatory approval.
