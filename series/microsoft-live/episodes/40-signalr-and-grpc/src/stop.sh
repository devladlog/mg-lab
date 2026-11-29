#!/usr/bin/env bash
# Stop the server started by serve.sh (idempotent).
cd "$(dirname "$0")"
if [ -f server.pid ]; then kill "$(cat server.pid)" 2>/dev/null || true; rm -f server.pid; echo "server stopped"; else echo "server not running"; fi
