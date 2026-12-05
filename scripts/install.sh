#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 -c "import sys,sqlite3; assert sys.version_info >= (3,10) and sqlite3.sqlite_version_info >= (3,35)"
python3 operate.py init
