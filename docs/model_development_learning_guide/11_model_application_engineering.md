# 11. Turning validated models into a reproducible application

## 1. Intuition

A price in a notebook answers one calculation. An application must also answer:
which inputs produced it, which implementation ran, whether it finished, where
the evidence lives, and whether the result can be retrieved after restarting.
Phase 4 adds those engineering properties to the existing models.

## 2. Assumptions

Inputs and calibration quotes are synthetic. This is a private, bounded,
synchronous application. PostgreSQL metadata and the artifact volume belong to
the same deployment. Local service access assumes the user already controls the
machine; HTTP access requires an explicit token. Technical evidence is not a
human model approval.

## 3. Equations and notation

Let x denote the versioned configuration and f_v the chosen model implementation:

`y = f_v(x); h_x = SHA256(config_bytes); h_i = SHA256(artifact_i_bytes)`.

The recorded tuple is `(run_id, store_id, v, h_x, status, timestamps, {h_i})`.
The digest is a byte identity, not a probability, encryption or digital signature.
Two JSON documents with identical mathematical values can have different byte
hashes. Therefore the exact request bytes used by the engine are retained.

## 4. Derivation of the transaction boundary

The SQL transaction and ordinary filesystem writes do not form one atomic
distributed transaction. A practical state machine is:

`running -> completed | review_required | failed`; abandoned `running` becomes
`interrupted` when a later submission owns the store's execution lock.

Commit `running` before computation; write new immutable artifacts; validate the
input/report identity and each artifact hash; then commit final metadata. A failed
final commit must not expose files as a successful run. Retaining partial files
is acceptable if retrieval gates them on successful persisted status.

## 5. Parameters and interpretation

The API uses decimal rates and volatilities; the dashboard labels percent/basis
point controls and converts them explicitly. The Black–Scholes controls apply to
the equity experiment, while the rate-option and surface baselines have fixed
labelled inputs. Hull–White derives its initial short rate from the fitted curve.

Short-rate path count/time steps, rate-option MC count and portfolio risk draws
have different meanings. A single generic 'accuracy' slider would hide those
differences. All random seeds are integers in a stated bounded range.

## 6. Numerical methods and engineering controls

Phase 4 calls the existing numerical engines. It does not replace their formula,
quadrature, MC, finite-difference or PDE checks with an HTTP 200 response.
The archived numerical reference is explicitly labelled as baseline evidence;
changing the inputs is not automatically an independently validated new model.

Strict request schemas reject booleans pretending to be integer counts,
nonfinite numbers, unknown fields and unsupported domains. Input bounds and a
shared-state execution lock constrain resource use. Oversized calculations fail
before allocating a study. Output size/hash checks happen before acceptance.

## 7. Python walkthrough

```python
from fi_platform.application.model_contracts import REQUEST

request = REQUEST.validate_python({
    'kind': 'short_rates', 'paths': 100, 'steps': 16,
    'initial_rate': 0.03,
})
# Local service example: choose an explicit private runtime folder.
from fi_platform.application.service import Platform
platform = Platform(state='.runtime/my_model_examples')
try:
    result = platform.model_runs().run(request.model_dump())
    reopened = platform.model_runs().get(result['run_id'])
    assert reopened['config_sha256'] == result['config_sha256']
finally:
    platform.close_model_runs()
```

For HTTP, use `/v1/model-runs` with the same JSON and the configured bearer token.
Do not place secrets in notebooks, saved requests, screenshots or Git commands.
The dashboard uses the same client/service contract as the API.

## 8. Calibration persistence

Store the calibrated parameters, objective, residuals, acceptance status and
timestamp; retain the full report as an artifact. Successful optimization alone
is not a good fit, and a small residual alone is not parameter identification.
`review_required` remains visible. Equity IV estimates and complete MC output
remain in the report, not in an unrelated calibration parameter column.

## 9. Evidence mapping and decision

The 28-check acceptance script executes all three real study engines through
FastAPI, checks configuration identity, persists outputs, retrieves/downloads
them, and reopens history through a fresh service instance. Separate tests
challenge DDL rollback and transaction failures on SQLite/PostgreSQL, and real
Streamlit tests submit/reopen a study. Container checks exercise actual HTTP and
persistent PostgreSQL configuration. These checks cover different boundaries.

The per-instance lifecycle regression matters: caching one service globally can
lose ownership of a connection pool when another service is created. Windows
file-lock behavior exposed this. Closing an unrelated replacement engine would
not release the original pool.

## 10. Limitations and use cases

Suitable for model demonstrations, interview walkthroughs and bounded private
research. Not certified for enterprise trading, distributed execution or high
availability. Hashes detect changes only while the recorded reference is trusted.
An administrator can alter both SQL and files. Database and artifact-volume
backups must be coordinated. A database-only restore does not recover reports.

## 11. Interview questions with answers

**Why keep arrays outside SQL?** Metadata is small and queryable; bounded numeric
files are easier to export and hash. The tradeoff is coordinated backup and
explicit consistency checks between the two stores.

**Why not call HTTP success a validated model?** It proves successful application
execution. Financial accuracy, calibration quality, statistical evidence and
human approval are separate claims with separate acceptance criteria.

**What happens after a crash?** The committed running row remains. A later
submission holding the shared-store lock marks it interrupted, preserving its
inputs and partial files. It is neither silently retried nor called complete.

**Why a store ID as well as a run ID?** Different artifact volumes can share a
database. Store scoping prevents one installation from listing or recovering
another installation's active jobs while using unrelated files/locks.

**Does a SHA256 digest make the report tamper-proof?** No. It detects mismatches
against trusted metadata. It is not an independently held signature or approval.

## 12. Exercises and reference calculations

1. Submit a 100-path short-rate study and reopen it in a fresh session. Compare
   input SHA256 and report SHA256, not just rounded prices.
2. Submit `paths=true`, then an unknown `output` field. Both must return 422 and
   create no study. Explain strict typing and path registration.
3. Compare the first eight paths with a different seed. Inputs/outputs change;
   archived baseline files must not. Explain why fixed seeds aid reproduction
   without proving statistical accuracy.
4. Inject a schema-index creation failure. Version 3 and its table must roll back
   while version-2 records remain unchanged. Repeat on PostgreSQL.
5. Modify a report file without changing its recorded digest. Retrieval must fail
   integrity checks. Then explain the stronger administrator threat model.
