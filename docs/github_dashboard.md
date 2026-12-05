# View the dashboard from GitHub

The complete Streamlit dashboard can run in a private GitHub Codespace. Its Python
processes run on GitHub's cloud machine; you use the browser and do not need to
install the project on your laptop. The README image is a static preview only.
GitHub Pages cannot run the Python application.

The model-development upgrade adds **Short-rate models**, **Derivatives lab** and
**Model portfolio risk** to the sidebar. Each page opens its saved phase baseline;
use **Run and save study** for a new calculation and **Result to display** to
reopen earlier runs. Details, supported controls and persistence limits are in
the [Phase 4 report](upgrade_phase4_report.md). These user-triggered model studies
are separate from the daily 13:00 IST Treasury ingestion workflow.

## Open the existing project dashboard

Use [Open dashboard workspace](https://github.com/codespaces/fixed-income-platform-jj4q7rp7xqpqhq76j)
in the browser where you are signed in as **abhishekstats2001**. This is the README's
main entry point and opens/resumes the existing workspace. Once ready, choose
**Ports → 8501 / Fixed Income Dashboard → Open in Browser**. The development
configuration also requests automatic browser opening when port 8501 is forwarded.

The [direct dashboard shortcut](https://fixed-income-platform-jj4q7rp7xqpqhq76j-8501.app.github.dev)
is for an already-running Codespace and still requires browser authentication.
If the instance is no longer present, use [Your Codespaces](https://github.com/codespaces)
to select the project before creating another instance. Keep port 8501 **Private**.

Browser sign-in belongs to the computer and browser profile where the link is
opened. GitHub CLI authorization on a development VM does not sign in the browser
on a separate laptop, and inspecting the VM browser does not diagnose that laptop's
session. Server health, CLI tunnel rendering and actual browser access are separate
checks. A successful health check alone is not a resolved browser-access incident.

## First opening

1. Sign in to the GitHub account with access to this private repository.
2. Open [Launch dashboard](https://codespaces.new/abhishekstats2001/fixed-income-platform?quickstart=1).
3. Review GitHub's machine and usage information, then create the codespace.
   Prefer the smallest available two-core machine. First-time installation takes
   several minutes and requires outbound access to the pinned image and packages.
4. The project launcher automatically starts the API and Streamlit dashboard.
   If a browser tab does not open, select **Ports**, find **8501 / Fixed Income
   Dashboard**, then **Open in Browser**. Keep port visibility **Private**.
5. Select a workspace such as Market data, Yield curves, Pricing or Credit risk.

The forwarded URL belongs to your particular codespace and is available only
after creation. A running Codespaces instance and its browser authentication gate
must be verified before calling this a live deployment. A tested container or a
launch button alone does not prove the hosted instance is running.

Codespaces waits for dependency installation (`postCreateCommand`) before opening
the editor. API/dashboard startup runs through `postStartCommand` and is retried
on editor attach, so a service health failure does not keep the editor inaccessible.
Both lifecycle hooks call `python scripts/start_platform.py --ensure`. Repeated
calls reuse healthy owned processes; a partial crash is recovered under a launcher
lock. POSIX services have detached sessions and closed stdin so that the lifecycle
shell's hangup does not terminate them. The exact forwarded browser hostname is
passed to Streamlit while CORS/XSRF checks remain enabled.

The SSH server feature is pinned to its OCI digest. It enables GitHub-authenticated
CLI diagnostics; it does not make the dashboard port public. Existing codespaces
must pull the updated configuration and rebuild before this feature is present.

## Returning and stopping

Open [Your Codespaces](https://github.com/codespaces) and resume the existing
project instance. The dashboard restarts with the container. Avoid creating a
fresh instance for each visit. To stop compute use, choose **Stop codespace** from
its menu. Closing the browser alone is not an immediate stop command. Configure
the idle timeout in your Codespaces settings as appropriate; the project does
not override your account policy or promise continuous availability.

Personal accounts have included monthly compute/storage quotas. Additional usage
can be billable depending on account settings; inspect
[GitHub billing settings](https://github.com/settings/billing) before creation.
Stopped instances still retain storage. Before deleting an instance, back up any
owner-authenticated investigation changes you need; deletion discards its private
runtime state. This setup neither enables paid usage nor changes budgets.

## Access and data

Only dashboard port 8501 is explicitly forwarded. The internal API has a generated
credential and is not configured for forwarding. Keep the dashboard port private:
its browser access is controlled by Codespaces authentication, not by Streamlit
itself. Never share the untracked `.runtime/application/local_credentials.json`.
Owner review still requires the separate review credential; viewing the dashboard
does not adjudicate the 478 public investigation candidates.

The dashboard uses versioned historical research data and studies committed to
the project. The independent 13:00 IST ingestion workflow continues on GitHub
Actions and writes to `operations-data`; this launch does not replace the schedule
or turn historical research screens into real-time market feeds. The browser UI
stops when the codespace stops; Actions ingestion does not depend on it.

## Verification and troubleshooting

The `codespaces-container` CI job builds the exact development Dockerfile,
installs the package, starts both services with the same launcher as Codespaces,
and runs the eight HTTP acceptance checks. This covers the runtime environment,
not GitHub's per-user provisioning, browser login or forwarded WebSocket transport.
Those require an actual Codespaces session. Existing dashboard tests cover all
eleven workspaces and a pricing calculation.

If the launch failed, inspect `.runtime/application/api.log` and `dashboard.log`
inside the codespace. To restart existing services deliberately, run:

```text
python scripts/start_platform.py --stop
python scripts/start_platform.py
```

For ordinary recovery without deliberately stopping healthy services, use:

```text
python scripts/start_platform.py --ensure
```

The launcher records `startup-status.json` or `startup-error.json` under the
ignored private runtime directory. A failed-start record contains the exception
type and timestamp, not credentials. The actual first browser failure's terminal
output was unavailable; process-lifecycle defects are verified separately and are
not claimed to conclusively explain that original incident.

The launcher refuses occupied ports and stops only the project processes recorded
in its receipt. If no receipt exists because initial startup failed, inspect the
logs and port owner before retrying; do not terminate unrelated processes.

References: [GitHub Pages limitations](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site),
[creating a codespace](https://docs.github.com/en/codespaces/developing-in-a-codespace/creating-a-codespace-for-a-repository),
[forwarded port access](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace),
[usage and billing](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces).
