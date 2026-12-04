#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ASSETS_DIR="${MOSI_ASSETS_DIR:-$ROOT/character_assets}"
OUTPUT_DIR="${MOSI_OUTPUT_DIR:-$ROOT/character_scenes}"
BLENDER_BIN="${BLENDER_BIN:-}"

if [[ -z "$BLENDER_BIN" ]]; then
  if command -v blender >/dev/null 2>&1; then
    BLENDER_BIN="$(command -v blender)"
  elif [[ -x /Applications/Blender.app/Contents/MacOS/Blender ]]; then
    BLENDER_BIN="/Applications/Blender.app/Contents/MacOS/Blender"
  else
    echo "Blender is unavailable. Install Blender or set BLENDER_BIN." >&2
    exit 1
  fi
fi

if [[ ! -d "$ASSETS_DIR" ]]; then
  echo "Missing character_assets directory: $ASSETS_DIR" >&2
  exit 1
fi

exec "$BLENDER_BIN" --background --python-exit-code 1 --python "$ROOT/replace_village_characters.py" -- \
  --scene-dir "$ROOT" --assets-dir "$ASSETS_DIR" --output-dir "$OUTPUT_DIR" "$@"
