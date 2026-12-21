#!/usr/bin/env bash
# Updates the live server to the latest code on main and restarts the site.
#
# GitHub Actions runs this on the server over SSH after every merge into main
# (see .github/workflows/tests.yml). It can also be run by hand on the server:
#   bash scripts/deploy.sh /path/to/NU-Campus-Helpdesk
#
# Steps:
#   1. back up the live data (tickets and accounts)
#   2. replace the code with the latest main (local edits on the server are dropped)
#   3. put the live data back
#   4. install the Python requirements, and set up the admin account
#      from the ADMIN_EMAIL / ADMIN_PASSWORD secrets (if they are set)
#   5. restart the site on port 8095 and check that it answers

set -euo pipefail

APP_DIR="${1:?usage: deploy.sh <project folder on the server>}"
PORT="${PORT:-8095}"

cd "$APP_DIR"
echo "==> Deploying in $(pwd)"

# ---------- 1. Back up the live data ----------
BACKUP_DIR="$HOME/helpdesk-backups/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BACKUP_DIR"
for f in data/tickets.json data/users.json; do
  if [ -f "$f" ]; then
    cp "$f" "$BACKUP_DIR/"
  fi
done
echo "==> Data backed up to $BACKUP_DIR"

# ---------- 2. Get the latest code ----------
git fetch origin main
git checkout -f -B main origin/main
echo "==> Code is now at: $(git log -1 --format='%h %s')"

# ---------- 3. Put the live data back ----------
mkdir -p data
for f in tickets.json users.json; do
  if [ -f "$BACKUP_DIR/$f" ]; then
    cp "$BACKUP_DIR/$f" "data/$f"
  fi
done

# ---------- 4. Install requirements ----------
if [ -x .venv/bin/python ]; then
  PY=.venv/bin/python
elif [ -x venv/bin/python ]; then
  PY=venv/bin/python
else
  echo "==> Creating a virtual environment in .venv"
  python3 -m venv .venv
  PY=.venv/bin/python
fi
"$PY" -m pip install --quiet --upgrade pip
"$PY" -m pip install --quiet -r backend/requirements.txt

# ---------- Admin account ----------
# If the GitHub secrets ADMIN_EMAIL and ADMIN_PASSWORD are set, make sure
# that admin exists with that password (created, or password updated).
if [ -n "${ADMIN_EMAIL:-}" ] && [ -n "${ADMIN_PASSWORD:-}" ]; then
  ADMIN_EMAIL="$ADMIN_EMAIL" ADMIN_PASSWORD="$ADMIN_PASSWORD" "$PY" -m backend.create_admin --from-env
fi
unset ADMIN_PASSWORD

# ---------- 5. Restart the site ----------
# The secret that signs login tokens. It is created once and kept on the
# server only (the file is in .gitignore). Keeping the same value means
# users stay logged in after a deploy.
if [ ! -s .secret_key ]; then
  "$PY" -c "import secrets; print(secrets.token_hex(32))" > .secret_key
  chmod 600 .secret_key
  echo "==> Created a new .secret_key"
fi
export SECRET_KEY="$(cat .secret_key)"

# Stop whatever is running the site on our port.
if command -v fuser >/dev/null 2>&1; then
  fuser -k "$PORT/tcp" || true
elif command -v lsof >/dev/null 2>&1; then
  lsof -ti "tcp:$PORT" | xargs -r kill || true
else
  pkill -f "uvicorn.*$PORT" || true
fi
sleep 2

mkdir -p logs
setsid nohup "$PY" -m uvicorn backend.main:app --host 0.0.0.0 --port "$PORT" \
  > logs/server.log 2>&1 < /dev/null &
echo "==> Site starting on port $PORT"

# Check that the site answers.
for _ in 1 2 3 4 5 6 7 8 9 10; do
  if "$PY" -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$PORT/health', timeout=2)" 2>/dev/null; then
    echo "==> Deploy finished: the site is up"
    exit 0
  fi
  sleep 1
done

echo "==> The site did not start. Last lines of logs/server.log:"
tail -n 30 logs/server.log
exit 1
