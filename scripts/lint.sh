#!/bin/sh
# Lint gate: rpmlint over every spec must report 0 errors, 0 warnings.
set -eu
cd "$(dirname "$0")/.."
out=$(rpmlint -c rpmlint.toml */*/*.spec) || { printf '%s\n' "$out"; exit 1; }
printf '%s\n' "$out"
printf '%s\n' "$out" | grep -q ' 0 errors, 0 warnings,'
