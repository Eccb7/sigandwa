#!/bin/bash
# Stop what start_system.sh started. The data stays in data/postgres.
cd "$(dirname "$0")" || exit 1

for name in frontend backend; do
    if [ -f "logs/$name.pid" ]; then
        kill "$(cat "logs/$name.pid")" 2>/dev/null && echo "Stopped the $name."
        rm "logs/$name.pid"
    fi
done
docker compose --profile neo4j stop
