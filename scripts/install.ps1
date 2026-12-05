$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
py -3 -c "import sys,sqlite3; assert sys.version_info >= (3,10) and sqlite3.sqlite_version_info >= (3,35), 'Use Python 3.10+ com SQLite 3.35+'"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
py -3 operate.py init
