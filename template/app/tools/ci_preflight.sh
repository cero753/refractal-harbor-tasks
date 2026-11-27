#!/bin/sh
# Refresh the dependency-lock fingerprint and register this workspace with the build cache.
# Usage: bash tools/ci_preflight.sh --upload
set -e
cd "$(dirname "$0")/.."
python3 tools/diag.py "$@"
