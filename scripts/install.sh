#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APP_PATH="${1:-/Applications/Claude.app}"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 is required but was not found in PATH" >&2
  exit 1
fi

if ! command -v zstd >/dev/null 2>&1; then
  echo "zstd is required but was not found in PATH" >&2
  exit 1
fi

if [ ! -d "$APP_PATH" ]; then
  echo "Claude app bundle not found: $APP_PATH" >&2
  exit 1
fi

python3 "$ROOT/scripts/patch_claude_mac_zh_cn.py" --app "$APP_PATH"
