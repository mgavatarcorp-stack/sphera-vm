#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVER_SCRIPT="$SCRIPT_DIR/active/modules/Server/goose_server_sphera.py"

if [[ ! -f "$SERVER_SCRIPT" ]]; then
  echo "Could not find server script at $SERVER_SCRIPT" >&2
  exit 1
fi

echo
echo "Starting Sphera backend..."
echo "Server: $SERVER_SCRIPT"
echo "URL: http://localhost:8080"
echo

python "$SERVER_SCRIPT"
