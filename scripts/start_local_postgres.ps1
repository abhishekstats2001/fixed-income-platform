$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$runtime = Join-Path $projectRoot '.runtime'
$ctl = Join-Path $runtime 'pgsql\bin\pg_ctl.exe'
$data = Join-Path $runtime 'pgdata'
if (-not (Test-Path -LiteralPath $ctl)) { throw 'Portable runtime is machine-local and excluded from releases. Use compose.yaml on a Docker-enabled machine or your PostgreSQL server.' }
& $ctl -D $data status
if ($LASTEXITCODE -ne 0) {
    & $ctl -D $data -l (Join-Path $runtime 'postgres.log') -o '-h 127.0.0.1 -p 55432' -w start
    if ($LASTEXITCODE -ne 0) { throw 'PostgreSQL failed to start; inspect .runtime/postgres.log.' }
}
