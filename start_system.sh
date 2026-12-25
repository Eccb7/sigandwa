#!/bin/bash
# Start the database, the API and the website. Run ./setup.sh once before this.
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d backend/venv ] || [ ! -d frontend/node_modules ]; then
    echo "Run ./setup.sh first." >&2
    exit 1
fi

for name in backend frontend; do
    if [ -f "logs/$name.pid" ] && kill -0 "$(cat "logs/$name.pid")" 2>/dev/null; then
        echo "Already running. Stop it with ./stop_system.sh" >&2
        exit 1
    fi
done

for port in 8000 3000; do
    if (exec 3<>"/dev/tcp/localhost/$port") 2>/dev/null; then
        echo "Another program is using port $port. Stop it first." >&2
        exit 1
    fi
done

wait_for() { # name, address
    for _ in $(seq 60); do
        kill -0 "$(cat "logs/$1.pid")" 2>/dev/null || break
        curl -sf -o /dev/null "$2" && return
        sleep 1
    done
    echo "The $1 did not start. See logs/$1.log" >&2
    exit 1
}

mkdir -p logs
docker compose up -d --wait postgres

(cd backend && exec venv/bin/uvicorn app.main:app --port 8000) >logs/backend.log 2>&1 &
echo $! >logs/backend.pid
(cd frontend && exec node node_modules/next/dist/bin/next dev -p 3000) >logs/frontend.log 2>&1 &
echo $! >logs/frontend.pid

wait_for backend http://localhost:8000/health
wait_for frontend http://localhost:3000
echo "Sigandwa is running at http://localhost:3000 (API documentation: http://localhost:8000/docs)"
echo "Stop it with ./stop_system.sh"
