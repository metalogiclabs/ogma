#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
lean --version | grep -F 'Lean (version 4.36.0,'
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean -DwarningAsError=true -o "$tmp/Adequacy.olean" Adequacy.lean | tee "$tmp/audit"
python3 controls.py "$tmp/audit"
