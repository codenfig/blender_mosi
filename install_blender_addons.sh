#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: bash install_blender_addons.sh [--light-painter] [--rigify] [--physics] [--nature]

Installs Live Motion Path & Onion Skin from a pinned GitHub revision.
--light-painter  Also install Light Painter from Blender Extensions.
--rigify         Also enable Blender's bundled Rigify add-on.
--physics        Also install Bone Dynamics for spring physics on armatures.
--nature         Also install Sapling Tree Gen from Blender Extensions.

Quit Blender before running. Start it again after installation.
Set BLENDER_BIN to the full executable path for a custom Blender install.
EOF
}

light_painter=false
rigify=false
physics=false
nature=false
for option in "$@"; do
  case "$option" in
    --light-painter) light_painter=true ;;
    --rigify) rigify=true ;;
    --physics) physics=true ;;
    --nature) nature=true ;;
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

packages=()
if "$nature"; then packages+=(blender_org.add_curve_sapling); fi
if "$light_painter"; then packages+=(blender_org.lightpainter); fi
if "$nature" || "$light_painter"; then
  package_list="$(IFS=,; printf '%s' "${packages[*]}")"
  "$blender_bin" --online-mode --command extension install --sync --enable "$package_list"
fi

printf '\nInstallation complete. Open Blender and check Preferences → Add-ons.\n'
