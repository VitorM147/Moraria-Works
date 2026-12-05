#!/usr/bin/env bash
set -eu
uname -a
nproc
free -h
df -h .
for bin in node pnpm git docker python3 codex claude; do command -v "$bin" || true; done
