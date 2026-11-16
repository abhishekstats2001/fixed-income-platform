# Operational investigation — 16 November 2026

This is a follow-up to the completion audit and the failed first Codespaces
dashboard opening. Research approval limitations remain separate from software
defects. Final delivery receipts record actual cloud executions and exact commits.

## Dashboard incident and diagnosis

The original Codespace was Available and port 8501 was Private, but an authenticated
port-forward returned `Connection refused`. After the owner ran the launcher,
health returned 200 and a real Edge browser rendered the cloud Overview screen.
The original terminal output was unavailable. Consequently, the exact cause of
that first incident is not established merely by finding possible failure modes.

Inspection found four concrete engineering gaps:

1. The development image lacked the SSH feature, preventing `gh codespace ssh`
   and CLI startup-log access.
2. POSIX services inherited the lifecycle session/stdin, exposing them to shell
   lifecycle cleanup. The previous container test did not exercise this behavior.
3. Repeated launch calls failed on occupied ports instead of reusing healthy
   recorded services; partial failures had no safe ensure/recovery path.
4. CI built the development Dockerfile and manually started services, but did not
   execute the complete devcontainer configuration and lifecycle hooks.

## Implemented repairs

- Pin the official SSH feature to its registry digest; private dashboard access
  and authentication remain unchanged.
- Wait for post-start health, and run an idempotent `--ensure` check on both start
  and editor attach.
- Serialize launch/stop with a lock; validate PID creation time, workspace and
  exact service module before reusing/stopping anything. Reject unrelated occupied
  ports. Do not accept an absent creation timestamp as proof of process ownership.
- Detach POSIX service sessions and stdin. Keep the Windows hidden-process behavior.
- Set Streamlit's exact Codespaces browser hostname; retain CORS/XSRF protection.
- Atomically persist credentials/receipts and record a private, credential-free
  startup exception type/timestamp. Local health requests bypass HTTP proxies.
- Run the full devcontainer configuration with pinned CLI 0.90.0 in CI, including
  SSH installation and lifecycle hooks, not only its base Dockerfile.

## Verified regression evidence

Repair commit `43a19a43633337eb8081d846aa98ce3d02d03044` passed
[full CI](https://github.com/abhishekstats2001/fixed-income-platform/actions/runs/43850012380)
and [security checks](https://github.com/abhishekstats2001/fixed-income-platform/actions/runs/43850012280).
The suite contains **533 tests, zero failures/errors/skips**, including eight new
launcher tests. Real Windows lifecycle verification passed five checks; the Linux
devcontainer passed six, adding lifecycle-session hangup survival. Concurrent
ensure calls, partial crash recovery, preserved credentials, unrelated-port
refusal and stop/restart were exercised using isolated state and real processes.
The separate HTTP acceptance checks and all nine notebook executions also passed.

A subsequent run (`43851829598`) exposed a rapid-restart port-preflight failure:
the plain bind treated a closed TCP connection's lingering state as an occupied
server port. The POSIX probe now matches the application's `SO_REUSEADDR` policy;
Windows does not enable that option because its sharing semantics differ. A
deterministic closed-connection regression first reproduces the old bind failure,
then verifies the repaired probe; a separate test still rejects a live unrelated
listener, including a listener that itself enables address reuse. A subsequent
failure (`43852930210`) was in the negative-test fixture's own bind, not the repaired
launcher; that fixture now also handles closed connections before opening its
actual listener. The final delivery records the subsequent execution result.

A Windows unit run also encountered a denied atomic file replacement. The writer
now retries that same atomic operation for a bounded interval, without deleting
the last good file or changing permissions. Fault-injection tests cover transient
recovery and preservation of the previous file under persistent denial. These
additional checks, including the SSH environment case below, raise the collected
suite to 537 tests; final pass/fail evidence
is in the final revision's hosted JUnit receipt rather than inferred from this count.

The actual Codespaces SSH shell also supplied `CODESPACES=true` without
`CODESPACE_NAME`. A fresh manual launch previously rejected that partial environment.
The launcher now retains Streamlit's secure defaults when the instance name is
absent, while still rejecting malformed nonempty hostnames. Lifecycle hooks with
the full editor environment continue to configure the exact forwarded hostname.

An actual Codespaces provision/SSH/stop/resume test is distinct from these CI
checks. Consult the final delivery's live receipt for its outcome and whether the
owner's original workspace has actually received the repair. Do not infer a live
upgrade from a successful Git push. The original workspace/state is preserved.

## Scheduler and branch protection investigation

The daily workflow exists on default branch `main`, is active, Actions are enabled,
the repository is neither disabled nor archived, and `30 7 * * *` still specifies
13:00 IST every day. Successful manual runs and remote snapshot checksums were
verified. **Zero actual scheduled events were available at investigation.** The
provider's status endpoint reported Actions operational; this does not prove that
this repository's timer fired. No provider-side cause is established from these
APIs. The cron was not changed and manual runs were not relabelled as scheduled.

GitHub documents that scheduled events can be delayed or dropped. This is a possible
provider behavior, not a proven explanation of this incident. A future actual
scheduled event is required before marking scheduler execution verified.

The authorized branch-protection PUT was retried and again returned **HTTP 403**:
GitHub requires a supporting paid plan or public repository visibility. No paid
plan was purchased and the repository remains private. Main is still unprotected;
passing CI does not enforce branch protection by itself.

## Research and evidence boundaries

The selected history database/CSV, synthetic credit input and original exception
ledger hashes were reverified unchanged. The ledger still contains 478 open public
candidates and 49 synthetic cases (48 open, one resolved in historical evidence).
No bulk investigation closure was performed. Four curve dates remain rejected
after their documented numerical investigations; those are retained restrictions,
not four silently unresolved code bugs.

The current validation study retains 12 recorded findings, including seven high
severity/material findings. All 18 technical numerical checks passed in the
existing repaired study. Models still underperform their declared baselines,
the archive is not point-in-time revision history, and technical code separation
does not establish organizational independence. No retuning on the inspected
holdout, invented human sign-off or real-credit suitability claim was made.

Enterprise SSO/HA/disaster-recovery/load certification and live trading/lending
approval remain outside the demonstrated research deployment. Interview readiness
also requires the owner to understand the methodology and limitations.

## Documentation reconciliation

README/progress now distinguish historical M10 test counts from the integrated
application and current operational evidence. The M1/M2 Windows-task description
is marked historical, and the M9 guide points to the subsequently implemented
authenticated review/API. Original financial results and dated evidence are kept.

References: [GitHub SSH support](https://docs.github.com/en/codespaces/developing-in-a-codespace/using-github-codespaces-with-github-cli),
[Codespaces lifecycle](https://docs.github.com/en/codespaces/about-codespaces/understanding-the-codespace-lifecycle),
[scheduled workflow behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
