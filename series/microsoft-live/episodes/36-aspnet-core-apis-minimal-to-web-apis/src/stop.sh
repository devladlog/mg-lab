#!/usr/bin/env bash
# Stop the API started by serve.sh (idempotent).
cd "$(dirname "$0")"
if [ -f api.pid ]; then kill "$(cat api.pid)" 2>/dev/null || true; rm -f api.pid; echo "api stopped"; else echo "api not running"; fi
