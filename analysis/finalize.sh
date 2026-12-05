#!/bin/bash
# Freeze-day runbook (2026-12-10 morning). Runs the ONE-TIME final test.
#   cd analysis && PY=../../.venv/bin/python ./finalize.sh
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python}
git -C ../../crowd4cast-data pull -q
$PY weather.py --end 2026-12-10              # weather through the last test day
$PY evaluate.py check                         # coverage per test day, no models
read -r -p "Coverage looks right? Run the one-time final test now? [y/N] " a
[ "$a" = y ] || { echo "stopped before the test"; exit 1; }
$PY evaluate.py test
$PY plots.py test
$PY report_tables.py test                     # -> results/test_tables.md
echo
echo "Done. Stop the local collector:  launchctl bootout gui/\$(id -u)/edu.crowd4cast.nightly"
