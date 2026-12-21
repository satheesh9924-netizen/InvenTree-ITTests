#!/usr/bin/env bash
# Three consecutive full runs against the local instance, with a pass-count summary.
#   scripts/run-api-three.sh
# Cleans leftovers first, then writes automation/api/reports/run-1.txt .. run-3.txt and three-runs.txt.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"
set -a; source "$REPO/.env"; set +a
python3 scripts/cleanup_leftovers.py
: > automation/api/reports/three-runs.txt
for i in 1 2 3; do
  RUN_LABEL="run-$i" scripts/run-api-suite.sh > /dev/null 2>&1
  line=$(grep -E "passed|failed" "automation/api/reports/run-$i.txt" | tail -1)
  echo "run $i: $line" | tee -a automation/api/reports/three-runs.txt
done
echo "Done. Details in automation/api/reports/run-1.txt, run-2.txt, run-3.txt"
