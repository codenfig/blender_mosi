#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
project="$PWD/Sweet_Life_Village_Characters.blend"
output="$PWD/Sweet_Life_Village_Characters.mp4"
work="$PWD/.sweet_life_village_characters_render"
if [[ ! -f "$project" ]]; then
    printf 'Missing Blender project: %s\n' "$project" >&2
    exit 1
fi
if [[ -f "$output" ]]; then
    printf 'Export already exists: %s\n' "$output"
    exit 0
fi
blender="${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}"
if [[ ! -x "$blender" ]]; then
    blender="$(command -v blender)" || { printf 'Set BLENDER_BIN to your Blender executable.\n' >&2; exit 1; }
fi
ffmpeg="${FFMPEG_BIN:-ffmpeg}"
if [[ "$ffmpeg" == */* && "$ffmpeg" != /* ]]; then ffmpeg="$PWD/$ffmpeg"; fi
if ! command -v "$ffmpeg" >/dev/null; then
    printf 'Set FFMPEG_BIN to an FFmpeg executable with libass and libx264.\n' >&2
    exit 1
fi
filters="$("$ffmpeg" -hide_banner -filters)"
encoders="$("$ffmpeg" -hide_banner -encoders)"
if ! grep -Eq '[[:space:]]ass[[:space:]]' <<< "$filters" ||
   ! grep -Eq '[[:space:]]libx264[[:space:]]' <<< "$encoders"; then
    printf 'The selected FFmpeg must have the ass filter and libx264 encoder.\n' >&2
    exit 1
fi
mkdir -p "$work"
project_hash="$(shasum -a 256 "$project" | awk '{print $1}')"
if [[ -f "$work/project.sha256" && "$(cat "$work/project.sha256")" != "$project_hash" ]]; then
    printf 'This cache is from an earlier project version. Rename %s and rerun.\n' "$work" >&2
    exit 1
fi
printf '%s\n' "$project_hash" > "$work/project.sha256"
cp Sweet_Life_Lyrics.ass "$work/lyrics.ass"
"$blender" -b "$project" --python-exit-code 1 --python "$PWD/render_frames.py" -- "$work"
(
    cd -- "$work"
    "$ffmpeg" -nostdin -hide_banner -y -xerror         -framerate 24 -start_number 1 -i 'frames/%06d.png' -i song.mp3         -vf 'ass=filename=lyrics.ass,scale=out_color_matrix=bt709,setsar=1'         -map 0:v:0 -map 1:a:0         -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p         -colorspace bt709 -color_primaries bt709 -color_trc bt709         -c:a aac -b:a 320k -t 224.75 -movflags +faststart master.mp4
    mv -n master.mp4 "$output"
)
printf 'Finished: %s\n' "$output"
