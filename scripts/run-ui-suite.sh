#!/usr/bin/env bash
# Runs the UI suite against the target in .env. Output goes to automation/ui/reports/ (git-ignored).
#   scripts/run-ui-suite.sh                      full run
#   scripts/run-ui-suite.sh -Dgroups=P1          extra Maven arguments are passed through
#   ENV_FILE=.env.demo scripts/run-ui-suite.sh -Dgroups=readonly   read-only subset on the public demo
#   UI_HEADED=true scripts/run-ui-suite.sh       show the browser
set -uo pipefail
START="$PWD"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO/automation/ui"
mkdir -p reports
LABEL="${RUN_LABEL:-ui-run}"
ENV_FILE="${ENV_FILE:-$REPO/.env}"
case "$ENV_FILE" in /*) ;; *) ENV_FILE="$START/$ENV_FILE" ;; esac
if [ ! -f "$ENV_FILE" ]; then echo "Env file not found: $ENV_FILE" | tee "reports/$LABEL.txt"; exit 2; fi
UI_HEADED_KEEP="${UI_HEADED:-}"; UI_SLOWMO_KEEP="${UI_SLOWMO_MS:-}"
for v in $(env | grep -o '^INVENTREE_[A-Za-z_]*'); do unset "$v"; done
set -a; source "$ENV_FILE"; set +a
[ -n "$UI_HEADED_KEEP" ] && export UI_HEADED="$UI_HEADED_KEEP"
[ -n "$UI_SLOWMO_KEEP" ] && export UI_SLOWMO_MS="$UI_SLOWMO_KEEP"
export ENV_FILE
echo "target=$INVENTREE_TARGET url=$INVENTREE_URL $(java -version 2>&1 | head -1) $(mvn -v 2>&1 | head -1)" | tee "reports/$LABEL.txt"
mvn -B -ntp test "$@" 2>&1 | tee -a "reports/$LABEL.txt"
CODE="${PIPESTATUS[0]}"
mvn -B -ntp -q surefire-report:report-only 2>&1 | tail -5 | tee -a "reports/$LABEL.txt"
find target -name 'surefire*.html' -print 2>/dev/null | tee -a "reports/$LABEL.txt"
echo "exit code: $CODE" | tee -a "reports/$LABEL.txt"
exit "$CODE"
