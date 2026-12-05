#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
project="${1:-$PWD/Sweet_Life_Responsive_Walk.blend}"
if [[ ! -f "$project" ]]; then
    printf 'Blender project not found at %s\n' "$project" >&2
    exit 1
fi
project="$(cd -- "$(dirname -- "$project")" && pwd)/$(basename -- "$project")"
output="${2:-$(dirname -- "$project")/Sweet_Life_Vevo_1080p.mp4}"
if [[ -e "$output" ]]; then
    printf 'Output already exists at %s\n' "$output" >&2
    exit 1
fi
output_dir="$(cd -- "$(dirname -- "$output")" && pwd)"
output="$output_dir/$(basename -- "$output")"
work="$output_dir/.sweet_life_vevo_render"
mkdir -p -- "$work"
source_hash="$(shasum -a 256 "$project" | awk '{print $1}')"
if [[ -f "$work/project.sha256" && "$(cat "$work/project.sha256")" != "$source_hash" ]]; then
    printf 'This output directory contains frames from a different Blender project. Choose a new directory.\n' >&2
    exit 1
fi
printf '%s\n' "$source_hash" > "$work/project.sha256"

blender="${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}"
if [[ ! -x "$blender" ]]; then
    blender="$(command -v blender)" || { printf 'Set BLENDER_BIN to your Blender executable.\n' >&2; exit 1; }
fi
for tool in ffmpeg ffprobe; do
    command -v "$tool" >/dev/null || { printf 'Install FFmpeg to use %s.\n' "$tool" >&2; exit 1; }
done
encoders="$(ffmpeg -hide_banner -encoders 2>/dev/null)"
audio_options=(-c:a aac -b:a 320k)
if [[ "$encoders" == *aac_at* ]]; then
    audio_options=(-c:a aac_at -aac_at_mode cbr -b:a 320k)
elif [[ "$encoders" == *libfdk_aac* ]]; then
    audio_options=(-c:a libfdk_aac -b:a 320k)
else
    printf 'The available AAC encoder targets 320 kbps. Check strict CBR with your distributor.\n' >&2
fi

cp -- "$script_dir/Sweet_Life_Lyrics.ass" "$work/lyrics.ass"
"$blender" -b "$project" --python-exit-code 1 --python "$script_dir/render_frames.py" -- "$work"

(
    cd -- "$work"
    ffmpeg -nostdin -hide_banner -y \
        -framerate 24 -start_number 1 -i 'frames/%06d.png' -i song.mp3 \
        -vf 'ass=lyrics.ass,scale=out_color_matrix=bt709,setsar=1' -map 0:v:0 -map 1:a:0 \
        -c:v libx264 -preset medium -profile:v high -bf 0 -pix_fmt yuv420p \
        -b:v 20M -minrate 20M -maxrate 20M -bufsize 40M -x264-params nal-hrd=cbr \
        -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
        "${audio_options[@]}" -ar 44100 -ac 2 -t 224.75 -movflags +faststart master.mp4
    ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,bit_rate,sample_rate,channels:format=duration -of compact master.mp4
    mv -n -- master.mp4 "$output"
)
printf '%s\n' "$output"
