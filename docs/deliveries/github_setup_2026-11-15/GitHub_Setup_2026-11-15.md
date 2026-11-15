# GitHub setup and hosted verification ? 15 November 2026

Private repository: https://github.com/abhishekstats2001/fixed-income-platform

Final successful workflow: https://github.com/abhishekstats2001/fixed-income-platform/actions/runs/43707350637

Verified commit: `884c377d0d7385604f482bb3106101dcd0e6ddc2` on `main`.

- Full Python/PostgreSQL suite: **111 passed, zero skipped** on GitHub's Ubuntu runner.
- Supplied Docker Compose configuration: started successfully; PostgreSQL ingestion, replay and all shipped SQL queries passed (1 integration test, 110 deselected). This is a repeated subset of the full suite, not 112 distinct tests.
- Both jobs completed successfully and cleaned up their disposable containers.
- Repository privacy and the remote commit were checked after the run.
- Source snapshot contains 60 tracked files. Local passwords, database files, runtime binaries and environment credentials are excluded. The public XML sample's original SHA-256 is preserved.

The previously pending hosted GitHub CI and Docker Compose execution checks are now complete. Docker was exercised on GitHub's runner; Docker/WSL has not been installed on the laptop.

The Windows data-ingestion task remains scheduled for **13:00 IST every day**, subject to user login, machine availability and network access. GitHub runs code tests on pushes and pull requests; it does not replace that daily data-ingestion task.

## Files in this delivery

- `Fixed_Income_Platform_GitHub_2026-11-15.zip`: source snapshot of the verified commit.
- `github_run.json`: GitHub's run/job/step result for that commit.
- `test_summary.txt`: test result lines from the hosted logs.
- `setup_summary.json`: concise machine-readable verification and source ZIP checksum.

The source snapshot does not contain the full historical database or generated curve-study evidence. Those remain in the earlier `Fixed_Income_Platform_M1_M2_Validated_2026-11-15` OneDrive release.

Active development directory: `C:\Users\Akumar\source\git-practice\fixed-income-platform`.
Older OneDrive milestone directories are snapshots. For future updates, edit the active directory, commit intended changes and push them to GitHub. Local file edits alone do not trigger online tests.

All files are saved locally in the corporate OneDrive folder; cloud synchronization has not been independently verified.
