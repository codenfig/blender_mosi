#!/usr/bin/env bash
# Install Rokoko Studio Live dependencies using the add-on's own installer.
set -euo pipefail

online=false
if [[ "${1:-}" == "--online" ]]; then
  online=true
  shift
fi

blender_bin="${1:-/Applications/Blender.app/Contents/MacOS/Blender}"
if [[ ! -x "$blender_bin" ]]; then
  printf 'Blender executable not found at %s\n' "$blender_bin" >&2
  exit 1
fi

launch=("$blender_bin" --background)
if [[ "$online" == true ]]; then
  launch+=(--online-mode)
fi
"${launch[@]}" --python-exit-code 1 --python-expr '
import bpy

try:
    bpy.ops.rsl.login_install_libs.get_rna_type()
except (AttributeError, KeyError, RuntimeError) as exc:
    raise RuntimeError("Enable Rokoko Studio Live in Blender Preferences and save preferences first.") from exc

if not bpy.app.online_access:
    raise RuntimeError("Rerun with --online to allow internet access for this installation, or enable Allow Online Access in Blender Preferences.")

if "FINISHED" not in bpy.ops.rsl.login_install_libs():
    raise RuntimeError("Rokoko library installation did not complete. See the log above.")
'

"$blender_bin" --background --python-exit-code 1 --python-expr '
from boto3 import Session
from cryptography.fernet import Fernet
from gql.transport.appsync_websockets import AppSyncWebsocketsTransport
from lz4 import frame
print("Verified Rokoko dependencies in Blender Python after restart.")
'
