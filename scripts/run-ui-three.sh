#!/usr/bin/env bash
# Three consecutive full UI runs against the local instance, with a summary line for each.
#   scripts/run-ui-three.sh
# Cleans leftovers first, then writes automation/ui/reports/stab-1.txt .. stab-3.txt and three-runs.txt.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"
set -a; source "$REPO/.env"; set +a
python3 scripts/cleanup_leftovers.py
mkdir -p automation/ui/reports
: > automation/ui/reports/three-runs.txt
for i in 1 2 3; do
  RUN_LABEL="stab-$i" scripts/run-ui-suite.sh > /dev/null 2>&1
  line=$(grep -E "^\[(ERROR|INFO)\] Tests run:.*[0-9]$" "automation/ui/reports/stab-$i.txt" | tail -1)
  failed=$(grep -E "^\[ERROR\]   [A-Za-z]+Tests\." "automation/ui/reports/stab-$i.txt" | sed -E 's/\[ERROR\]   ([A-Za-z]+Tests\.[A-Za-z0-9_]+).*/\1/' | sort -u | tr '\n' ' ')
  echo "run $i: $line | failing: ${failed:-none}" | tee -a automation/ui/reports/three-runs.txt
done
echo "Done. Details in automation/ui/reports/stab-1.txt .. stab-3.txt"
