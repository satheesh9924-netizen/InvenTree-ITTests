#!/usr/bin/env bash
# Task 1: start a pinned local InvenTree in Docker, create admin and view-only users, write the repo .env.
# Data and generated passwords live outside the repository (default ~/inventree-local).
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
"$REPO/scripts/preflight.sh"

DIR="${INVENTREE_LOCAL_DIR:-$HOME/inventree-local}"
TAG="${INVENTREE_TAG:-$(curl -fsS https://api.github.com/repos/inventree/InvenTree/releases/latest | python3 -c 'import sys,json;print(json.load(sys.stdin)["tag_name"])')}"
echo "InvenTree image tag: $TAG   folder: $DIR"
mkdir -p "$DIR/inventree-data" && cd "$DIR"
RAW="https://raw.githubusercontent.com/inventree/inventree/$TAG/contrib/container"
for f in docker-compose.yml .env Caddyfile; do [ -f "$f" ] || curl -fsSL "$RAW/$f" -o "$f"; done

set_key() { python3 "$REPO/scripts/set_env_key.py" "$DIR/.env" "$1" "$2"; }
rand() { python3 -c 'import secrets;print(secrets.token_urlsafe(18))'; }

if [ ! -f credentials.env ]; then
  umask 077
  { echo "ADMIN_PASSWORD=$(rand)"; echo "VIEWER_PASSWORD=$(rand)"; echo "DB_PASSWORD=$(rand)"; } > credentials.env
fi
# shellcheck disable=SC1091
source credentials.env
set_key INVENTREE_TAG "$TAG"
set_key INVENTREE_EXT_VOLUME "$DIR/inventree-data"
set_key INVENTREE_DB_USER qa_db_user
set_key INVENTREE_DB_PASSWORD "$DB_PASSWORD"
set_key INVENTREE_ADMIN_USER qa_admin
set_key INVENTREE_ADMIN_PASSWORD "$ADMIN_PASSWORD"
set_key INVENTREE_ADMIN_EMAIL qa_admin@example.test

docker compose run --rm inventree-server invoke update
docker compose up -d

URL="$(grep -E '^INVENTREE_SITE_URL=' .env | head -1 | cut -d= -f2- | tr -d '"')"
echo "Waiting for $URL/api/ ..."
for i in $(seq 1 60); do curl -fsS "$URL/api/" >/dev/null 2>&1 && break; sleep 5; done
echo "--- GET /api/"; curl -fsS "$URL/api/" | python3 -c 'import sys,json;d=json.load(sys.stdin);print(json.dumps(d)[:500])'
echo "--- GET /api/user/me/token/ (admin)"
code=$(curl -s -o /tmp/qa_tok.json -w '%{http_code}' -u "qa_admin:$ADMIN_PASSWORD" "$URL/api/user/me/token/?name=qa-preflight")
python3 -c 'import json;d=json.load(open("/tmp/qa_tok.json"));print("HTTP '"$code"' token present:", "token" in d)'; rm -f /tmp/qa_tok.json

cat > "$REPO/.env" <<ENVEOF
INVENTREE_TARGET=local
INVENTREE_URL=$URL
INVENTREE_USERNAME=qa_admin
INVENTREE_PASSWORD=$ADMIN_PASSWORD
INVENTREE_VIEWER_USERNAME=qa_viewer
INVENTREE_VIEWER_PASSWORD=$VIEWER_PASSWORD
ENVEOF
chmod 600 "$REPO/.env"
set -a; source "$REPO/.env"; set +a
python3 "$REPO/scripts/create_viewer.py" || echo "VIEWER SETUP INCOMPLETE: see the FAILED lines above"

# The admin variables are only needed on first start (docs: remove them afterwards).
for k in INVENTREE_ADMIN_USER INVENTREE_ADMIN_PASSWORD INVENTREE_ADMIN_EMAIL; do python3 - "$DIR/.env" "$k" <<'PY'
import sys,re
p,k=sys.argv[1:3]
t=[l for l in open(p).read().splitlines() if not re.match(rf"^\s*{k}\s*=",l)]
open(p,"w").write("\n".join(t)+"\n")
PY
done
echo "DONE. Repo .env written (git-ignored). Passwords are in $DIR/credentials.env and $REPO/.env; do not paste them into chat."
