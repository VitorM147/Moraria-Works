#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
exec python3 operate.py --db "${2:?Informe destino novo}" restore "${1:?Informe backup}"
