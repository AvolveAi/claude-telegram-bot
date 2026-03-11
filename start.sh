#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")"

# Keep Mac awake
caffeinate -i &
CAFF_PID=$!

echo "Bot starting (caffeinate PID: $CAFF_PID)"
python3 main.py

# Clean up caffeinate if bot exits
kill $CAFF_PID 2>/dev/null || true
