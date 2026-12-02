#!/usr/bin/env bash
set -euo pipefail

blender_bin="${1:-/Applications/Blender.app/Contents/MacOS/Blender}"
if [[ ! -x "$blender_bin" ]]; then
  printf 'Blender executable not found at %s\n' "$blender_bin" >&2
  exit 1
fi

"$blender_bin" --background --python-exit-code 1 --python-expr '
import bpy
if not bpy.app.online_access:
    raise RuntimeError("In Blender, open Edit > Preferences > System, enable Allow Online Access, save preferences, then rerun this installer.")
'

"$blender_bin" --command extension install --sync --enable blender_org.mpfb,blender_org.camera_shakify
"$blender_bin" --background --python-exit-code 1 --python-expr   'import bpy; enabled = bpy.context.preferences.addons; missing = [name for name in ("mpfb", "camera_shakify") if "bl_ext.blender_org." + name not in enabled]; assert not missing, "Extensions not enabled: " + ", ".join(missing); print("MPFB and Camera Shakify are enabled.")'
