#!/usr/bin/env bash
# Run the browser and launcher in the same local shell. Runtime viewer uses only Python stdlib.
set -euo pipefail
V="$(cd "$(dirname "$0")/.."&&pwd)"
export SUZU_QA="$(realpath -m "$1")"; export SUZU_ASSET="$(realpath "$V/../assets/suzu_final.glb")"
mkdir -p "$SUZU_QA"
python3 "$V/start.py" --no-browser --port 0 >"$SUZU_QA/launcher.log" 2>&1 & serve=$!
trap 'kill "$serve" 2>/dev/null || true' EXIT
for ((i=0;i<50;i++)); do
  u="$(sed -n 's/.*\(http:\/\/127.0.0.1:[0-9]*\/viewer\/\).*/\1/p' "$SUZU_QA/launcher.log" | head -1)"
  if [ -n "$u" ];then break;fi
  sleep .1
done
export SUZU_VIEW_URL="$u"
test -n "$SUZU_VIEW_URL"
node "${SUZU_TEST_SCRIPT:-$V/tests/test-v8-offline.cjs}"
