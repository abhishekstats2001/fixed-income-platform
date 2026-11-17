# Reproduce the completed research upgrade

Use a fresh checkout of the tagged Phase 6 release. The release ZIP also contains
an exact-commit source archive, CI artifacts, notebook outputs and hashes. Use the
existing lock files; no additional dependency was introduced for consolidation.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --require-hashes -r requirements-app-lock.txt
.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps -e .
.venv\Scripts\python.exe -m pip check
```

For notebook execution use `requirements-notebooks-lock.txt` in a separate virtual
environment if needed. Linux commands use `.venv/bin/python`. No Treasury API key,
employer data or personal credential is required for the archived research inputs.

## Small interview exercise

```powershell
.venv\Scripts\python.exe scripts/interview_demo.py --output .tmp/my-interview.json
.venv\Scripts\python.exe scripts/execute_walkthrough.py --notebook 15_Phase6_Interview_and_Evidence.ipynb --minimum-plots 4 --output-dir .tmp/my-interview-notebook
```

The demo derives an OU bond from the Gaussian integral, checks a state derivative,
integrates a Black payoff, reports Monte Carlo uncertainty, and demonstrates why
an underperforming challenger is not promoted. It is a teaching example; the
separate production-module benchmark scripts remain the numerical evidence.

## Full numerical and release checks

Set `FI_TEST_DATABASE_URL` to a **disposable** PostgreSQL database using a private
environment variable. Do not put its credential into a command saved in a notebook
or commit. The configured existing local project cluster can instead be started
with `scripts/start_local_postgres.ps1`; `run_local_checks.py` reads its excluded
runtime credential. PostgreSQL preflight fails promptly if it is unavailable.

```powershell
python scripts/run_local_checks.py --output .tmp/release/test-results.xml --coverage
python scripts/verify_short_rates.py --output .tmp/release/short-rates-benchmarks
python scripts/verify_derivatives.py --output .tmp/release/derivatives-benchmarks
python scripts/verify_model_risk.py --output .tmp/release/model-risk-benchmarks
python scripts/verify_model_application.py --output .tmp/release/model-application-benchmarks
python scripts/verify_walk_forward.py --output .tmp/release/walk-forward-benchmarks
python scripts/verify_upgrade_acceptance.py --junit .tmp/release/test-results.xml --benchmarks-root .tmp/release --output .tmp/release/upgrade-acceptance.json
```

Use fresh directories; existing evidence is never overwritten. The verifier checks
executed test names, all five fresh benchmark receipts and source hashes, prior
archive bytes, learning structure, notebook hashes, evidence mapping and the new
report endpoint. In a clean Git checkout add `--require-clean` for release use.
A source ZIP has no `.git`; numerical examples remain runnable, but the strict
release verifier requires a Git checkout to attest the exact revision.

CI additionally performs original M1–M10 checks, all walkthrough executions,
PostgreSQL Compose, full app/container lifecycle, secret-history and dependency
advisory checks. A locally passed numerical script is not evidence these hosted
jobs ran; use the exact-revision run receipts in the release.

## Application and data lifecycles

Open the existing Codespace and its private port 8501. **Project evidence** links
the upgrade matrix, limitations, walkthrough and archived proofs. **Walk-forward
research** shows Phase 5 model comparisons. The original M1–M10 pages and three
model study workspaces retain their contracts.

The daily workflow remains `30 7 * * *` UTC, i.e. 13:00 IST, every day. Its durable
outputs live on `operations-data`, independently of the Codespace and research
vintage. GitHub can delay scheduled starts. A local OneDrive copy and its verified
hashes do not establish that cloud synchronization has finished.
