#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p backups
exec python3 operate.py backup "backups/company-$(date -u +%Y%m%dT%H%M%SZ).sqlite"
