#!/usr/bin/env bash
# Runs the API suite against the target in .env. Creates the virtualenv on first use.
# Output goes to automation/api/reports/ (git-ignored) so it can be reviewed without copy-paste.
#   scripts/run-api-suite.sh              full run
#   scripts/run-api-suite.sh -m readonly  extra pytest arguments are passed through
#   ENV_FILE=.env.demo scripts/run-api-suite.sh -m readonly   run the read-only subset against the public demo
set -uo pipefail
START="$PWD"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO/automation/api"
mkdir -p reports
LABEL="${RUN_LABEL:-run}"
if [ ! -d .venv ]; then python3 -m venv .venv || { echo "venv creation failed" | tee reports/install.txt; exit 2; }; fi
# shellcheck disable=SC1091
source .venv/bin/activate
if ! pip install -q -r requirements.txt > reports/install.txt 2>&1; then echo "pip install FAILED, see reports/install.txt"; tail -20 reports/install.txt; exit 2; fi
ENV_FILE="${ENV_FILE:-$REPO/.env}"
case "$ENV_FILE" in /*) ;; *) ENV_FILE="$START/$ENV_FILE" ;; esac   # a relative path is relative to where you ran the command
if [ ! -f "$ENV_FILE" ]; then echo "Env file not found: $ENV_FILE" | tee "reports/$LABEL.txt"; exit 2; fi
# Start from a clean slate: variables left over in the terminal from another target must never leak into this run.
for v in $(env | grep -o '^INVENTREE_[A-Za-z_]*'); do unset "$v"; done
set -a; source "$ENV_FILE"; set +a
echo "target=$INVENTREE_TARGET url=$INVENTREE_URL python=$(python --version 2>&1)" | tee "reports/$LABEL.txt"
python -m pytest "$@" 2>&1 | tee -a "reports/$LABEL.txt"
echo "exit code: ${PIPESTATUS[0]}" | tee -a "reports/$LABEL.txt"
# Save the live API schema next to the results so the cases that were guessed can be checked against it.
# Only for the local instance, so a demo run never overwrites it.
if [ "${INVENTREE_TARGET:-local}" = "local" ]; then
python - <<'PY' 2>&1 | tee -a "reports/$LABEL.txt"
import os, requests
base = os.environ["INVENTREE_URL"].rstrip("/")
tok = requests.get(f"{base}/api/user/me/token/", params={"name": "qa-schema"},
                   auth=(os.environ["INVENTREE_USERNAME"], os.environ["INVENTREE_PASSWORD"]), timeout=30).json()["token"]
r = requests.get(f"{base}/api/schema/", params={"format": "json"}, headers={"Authorization": f"Token {tok}"}, timeout=120)
open("reports/schema.json", "wb").write(r.content)
print("schema saved:", r.status_code, len(r.content), "bytes")
PY
fi
