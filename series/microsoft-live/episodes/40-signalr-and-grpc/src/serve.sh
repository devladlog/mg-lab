#!/usr/bin/env bash
# Start the built server (./out/server) in the background (HTTP/1.1 on 5040, HTTP/2 on 5041) and wait until it answers.
set -euo pipefail
cd "$(dirname "$0")"
./stop.sh > /dev/null
nohup ./out/server/dispatch-server --contentRoot "$PWD/out/server" > server.log 2>&1 &
echo $! > server.pid
for _ in $(seq 1 100); do
  if curl -s -o /dev/null http://localhost:5040/; then echo "server ready: HTTP/1.1 on 5040, HTTP/2 on 5041"; exit 0; fi
  sleep 0.2
done
echo "server did not start"; cat server.log; exit 1
