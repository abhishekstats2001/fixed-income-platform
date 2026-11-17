# Upgrade assumptions, limitations and unresolved conditions

This is the current cross-phase register. Earlier phase reports remain dated
evidence; their statements about future phases describe the state at that time.
The original M1–M10 scope and this model-development upgrade have separate maps.

| Area | Implemented research scope | Partial / unsupported boundary | Consequence |
|---|---|---|---|
| Vasicek | Gaussian OU states, exact integral, bonds, P estimation and synthetic Q fit | Negative rates; limited initial-curve family; weak parameter identification | Mathematical fit is not market suitability |
| CIR | Exact nonnegative states, boundary atom, bonds, synthetic estimation/calibration | Numerical discount integration; observed-zero likelihood unsupported; extreme sampler domain rejected | Separate discretization, sampling and parameter-fit error |
| Hull-White | Supported smooth initial curve, exact Gaussian factor/integral, bonds and options | Gaussian negative rates; curve smoothness/extrapolation restrictions | Initial-curve fit does not identify option volatility |
| Black formulas | BS and unshifted Black-76, Greeks, IV and declared boundaries | No normal/shifted Black, stochastic volatility or exotic payoffs | Reject incompatible forward/strike assumptions |
| Trees / MC | CRR European/American equity-style options; European terminal GBM MC | No early-exercise MC or path-dependent pricing | Do not generalize one payoff demonstration to an exotic engine |
| Rate options | Dated cap/floor and European physical swaption support matrix | No Bermudan/cash-settled swaption, arbitrary negative-coupon Jamshidian, stochastic dual-curve basis | Instrument/model/method gates are part of the model |
| Surface | Rectangular strike/expiry total variance, linear/PCHIP, sampled bounds/convexity/calendar checks | No full swaption cube, live quotes or global no-arbitrage proof | Finite-grid diagnostic success has a finite scope |
| Portfolio risk | Existing linear cash-flow path plus supported nonlinear full repricing | CIR option portfolio VaR unsupported; sparse synthetic replay | Descriptive research risk, not operational risk certification |
| Forecasting | Five chronological blocks; frozen selection; mature prior refits | Previously inspected history; one-step full statistical study; rolling/overlap semantics tested synthetically | No pristine holdout or claimed trading alpha |
| ML | Nine estimator specifications and sigmoid variants; all scoring adapters covered | Fitted-parameter references do not independently validate optimizers; two forest seeds only | All complex candidates failed promotion in the archived study |
| Credit | Mature synthetic cohorts, separate selection/calibration, PD/LGD/CCF/EAD/EL/migration | No real borrower adapter/data, individual LGD model, lifetime ECL or fairness certification | Calibrated Brier worsens; mean PD underestimates synthetic default rate |
| Validation | Separate numerical methods, libraries, identities, mutation and engineering checks | Shared data/conventions/bond functions in some references; same project ownership | No organizationally independent human approval |
| Application | Authenticated bounded studies, schema-v3 metadata, immutable hashed artifacts | Synchronous shared-volume execution; no HA/distributed queue/enterprise SSO | Backups must coordinate database and artifact volume |
| Integrity | Byte hashes and fail-closed retrieval | Administrator can change both artifact and recorded digest | Hashes are not independently held signatures |
| Dependencies | Pinned environments and advisory scans in CI | Existing Starlette/httpx TestClient deprecation; action/runtime notices | Passing tests is not elimination of all future maintenance |
| Hosting | GitHub-hosted CI and scheduled ingestion; private Codespace dashboard | Codespace may stop when idle; schedule delivery can be delayed | Dashboard availability is not 24/7 hosting; ingestion does not need laptop |
| Repository | Private publishing with branch-policy inspection | Current plan may not permit protected private branches | Do not bypass protection or make the repository public |

There are no known failing numerical acceptance checks in the delivered scope.
That statement is bounded by the executed cases; it is not proof that every input
or production failure mode is correct. Exact-current-revision results are separate
from archived receipts, and are checked in the final release gate.

Before any actual trading/lending deployment, priorities are: governed market or
borrower data and valuation conventions; independent validation and risk ownership;
representative prospective evaluation; intended-product support and stress coverage;
then operational controls, access management, backups/recovery, monitoring and
capacity testing. These require a separately authorized production programme.
They are not relabelled as completed research deliverables.
