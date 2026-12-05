#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 operate.py run
exec python3 operate.py office
