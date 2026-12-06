#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
source .venv/bin/activate
WEBHOOK_URL="${1:-http://localhost:5678/webhook/job}"
echo "Watching remote jobs every 30 min -> $WEBHOOK_URL (Ctrl+C to stop)"
while true; do
  date "+[%H:%M:%S] Scanning sources..."
  python3 -m src.main --webhook "$WEBHOOK_URL" || true
  sleep 1800
done
