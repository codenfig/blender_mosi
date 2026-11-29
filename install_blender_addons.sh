#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: bash install_blender_addons.sh [--light-painter] [--rigify] [--physics] [--nature] [--dance] [--auto-dance] [--characters]

Installs Live Motion Path & Onion Skin from a pinned GitHub revision.
--light-painter  Also install Light Painter from Blender Extensions.
--rigify         Also enable Blender's bundled Rigify add-on.
--physics        Also install Bone Dynamics for spring physics on armatures.
--nature         Also install Sapling Tree Gen and A.N.T. Landscape.
--dance          Also install Rokoko Studio Live for motion retargeting.
--auto-dance     Also install Beat Flipper Driver for BPM-driven effects.
--characters     Also install MPFB for human character creation.

Quit Blender before running. Start it again after installation.
Set BLENDER_BIN to the full executable path for a custom Blender install.
EOF
}

light_painter=false
rigify=false
physics=false
nature=false
dance=false
auto_dance=false
characters=false
for option in "$@"; do
  case "$option" in
    --light-painter) light_painter=true ;;
    --rigify) rigify=true ;;
    --physics) physics=true ;;
    --nature) nature=true ;;
    --dance) dance=true ;;
    --auto-dance) auto_dance=true ;;
    --characters) characters=true ;;
    -h|--help) usage; exit 0 ;;
    *) printf 'Unknown option: %s\n' "$option" >&2; usage >&2; exit 2 ;;
  esac
done

blender_bin="${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}"
if [[ ! -x "$blender_bin" ]]; then
  printf 'Blender was not found at %s. Set BLENDER_BIN to its executable path.\n' "$blender_bin" >&2
  exit 1
fi

"$blender_bin" --background --python-exit-code 1 --python-expr \
  'import bpy; assert bpy.app.version >= (4, 2, 0), "Blender 4.2 or newer is required"'

work_dir="$(mktemp -d)"
trap 'rm -rf -- "$work_dir"' EXIT
motion_zip="$work_dir/live_motion_onion-1.0.0.zip"
motion_revision='0e173fd49d3609ceb00e4c67e45287f340d81251'
motion_url="https://raw.githubusercontent.com/daim1993/blender-live-motion-path/$motion_revision/live_motion_onion-1.0.0.zip"
curl --fail --silent --show-error --location --retry 2 --output "$motion_zip" "$motion_url"
"$blender_bin" --command extension install-file --repo user_default --enable "$motion_zip"

if "$physics"; then
  physics_zip="$work_dir/bone_dynamics-1.3.0.zip"
  physics_revision='30e203be1d72585b5f866dd70e97d9fd1d0a88ab'
  physics_url="https://raw.githubusercontent.com/daim1993/blender-bone-dynamics/$physics_revision/bone_dynamics-1.3.0.zip"
  curl --fail --silent --show-error --location --retry 2 --output "$physics_zip" "$physics_url"
  "$blender_bin" --command extension install-file --repo user_default --enable "$physics_zip"
fi

if "$rigify"; then
  "$blender_bin" --background --python-exit-code 1 --python-expr \
    'import bpy; from addon_utils import enable; assert enable("rigify", default_set=True) is not None, "Rigify could not be enabled"; bpy.ops.wm.save_userpref()'
fi

if "$auto_dance"; then
  beat_zip="$work_dir/beat_flipper_driver.zip"
  beat_revision='220304c94289c2120c623e315c01af4f825ff0d5'
  beat_url="https://raw.githubusercontent.com/hsaito/blender-beat-flipper/$beat_revision/beat_flipper_driver.zip"
  curl --fail --silent --show-error --location --retry 2 --output "$beat_zip" "$beat_url"
  "$blender_bin" --command extension install-file --repo user_default --enable "$beat_zip"
fi

if "$dance"; then
  rokoko_zip="$work_dir/rokoko-studio-live-blender.zip"
  curl --fail --silent --show-error --location --retry 2 --output "$rokoko_zip" \
    'https://github.com/Rokoko/rokoko-studio-live-blender/archive/refs/tags/v1-4-4.zip'
  ROKOKO_ZIP="$rokoko_zip" "$blender_bin" --background --python-exit-code 1 --python-expr '
import os
import addon_utils
import bpy

result = bpy.ops.preferences.addon_install(filepath=os.environ["ROKOKO_ZIP"], overwrite=True)
if "FINISHED" not in result:
    raise RuntimeError("Rokoko installation failed")
modules = addon_utils.modules(refresh=True)
rokoko = next((module for module in modules if "rokoko" in getattr(module, "bl_info", {}).get("name", "").lower()), None)
if rokoko is None:
    raise RuntimeError("Blender could not find the installed Rokoko add-on")
if addon_utils.enable(rokoko.__name__, default_set=True) is None:
    raise RuntimeError("Rokoko could not be enabled")
bpy.ops.wm.save_userpref()
'
fi

packages=()
if "$nature"; then packages+=(blender_org.sapling_tree_gen blender_org.antlandscape); fi
if "$light_painter"; then packages+=(blender_org.lightpainter); fi
if "$characters"; then packages+=(blender_org.mpfb); fi
if "$nature" || "$light_painter" || "$characters"; then
  package_list="$(IFS=,; printf '%s' "${packages[*]}")"
  "$blender_bin" --online-mode --command extension install --sync --enable "$package_list"
fi

printf '\nInstallation complete. Open Blender and check Preferences → Add-ons.\n'
