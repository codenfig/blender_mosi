#!/usr/bin/env bash
# Run with Blender closed. The optional first argument is the downloads folder.
set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
downloads="${1:-$HOME/Downloads}"
blender_bin="${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}"
if [[ ! -x "$blender_bin" ]] && [[ -z "${BLENDER_BIN:-}" ]]; then
    blender_bin="$(command -v blender || true)"
fi
if [[ ! -x "$blender_bin" ]]; then
    printf 'Blender executable not found. Set BLENDER_BIN to its full path.\n' >&2
    exit 1
fi
if [[ ! -d "$downloads" ]]; then
    printf 'Downloads folder does not exist: %s\n' "$downloads" >&2
    exit 1
fi

"$blender_bin" --background --disable-autoexec --python-exit-code 1 \
    --python "$script_dir/install_downloads_assets.py" -- "$downloads"
