#!/bin/bash
# Install everything and load the data. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")"

fail() { echo "Error: $1" >&2; exit 1; }

PYTHON=""
for candidate in python3.11 python3.12 python3.10 python3; do
    if command -v "$candidate" >/dev/null &&
        "$candidate" -c 'import sys; sys.exit(not (3, 10) <= sys.version_info[:2] <= (3, 12))'; then
        PYTHON=$candidate
        break
    fi
done
[ -n "$PYTHON" ] || fail "Python 3.10, 3.11 or 3.12 is needed (3.11 is best)."
command -v npm >/dev/null || fail "Node.js 20.9 or later is needed."
command -v docker >/dev/null || fail "Docker is needed, for the database."

[ -f .env ] || cp .env.example .env

echo "Installing the backend..."
[ -d backend/venv ] || "$PYTHON" -m venv backend/venv
backend/venv/bin/pip install -q -r backend/requirements.txt

echo "Installing the frontend..."
(cd frontend && npm ci --no-audit --no-fund)

echo "Starting the database and loading the data..."
docker compose up -d --wait postgres
(cd backend && venv/bin/alembic upgrade head && venv/bin/python ../data/seed_db.py)

echo "Done. Start Sigandwa with ./start_system.sh"
