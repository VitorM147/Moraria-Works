$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
py -3 operate.py init
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
py -3 operate.py run
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
py -3 operate.py office
