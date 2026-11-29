#!/usr/bin/env bash
# Start the built API (./out) in the background on http://localhost:5036 and wait until it answers.
# Extra arguments go to the app, for example: ./serve.sh --Demo:WrongOrder=true
set -euo pipefail
cd "$(dirname "$0")"
./stop.sh > /dev/null
ASPNETCORE_ENVIRONMENT=Development nohup ./out/tickets-api --urls http://localhost:5036 --contentRoot "$PWD/out" "$@" > api.log 2>&1 &
echo $! > api.pid
for _ in $(seq 1 100); do
  if curl -s -o /dev/null http://localhost:5036/; then echo "api ready on http://localhost:5036"; exit 0; fi
  sleep 0.2
done
echo "api did not start"; cat api.log; exit 1
