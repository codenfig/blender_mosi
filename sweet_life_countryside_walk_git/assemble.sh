#!/usr/bin/env bash
set -euo pipefail

kit_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
output_dir="${2:-$kit_dir/..}"
kind="${1:-all}"
case "$kind" in
    all|video|project) ;;
    *) printf 'Usage: %s [all|video|project] [output-directory]\n' "$0" >&2; exit 2 ;;
esac
mkdir -p -- "$output_dir"

assemble() (
    set -euo pipefail
    part_type="$1"
    name="$2"
    output="$output_dir/$name"
    expected="$(awk -v filename="$name" '$2==filename { print $1 }' "$kit_dir/SHA256")"
    hash_file() { shasum -a 256 "$1" | awk '{ print $1 }'; }
    if [[ -e "$output" ]]; then
        if [[ "$(hash_file "$output")" != "$expected" ]]; then
            printf 'A different file already exists at %s\n' "$output" >&2
            return 1
        fi
    else
        tmp="$(mktemp "$output.tmp.XXXXXX")"
        trap 'rm -f -- "$tmp"' EXIT
        cat "$kit_dir"/"$part_type"-part-[0-9][0-9] > "$tmp"
        if [[ "$(hash_file "$tmp")" != "$expected" ]]; then
            printf 'Checksum verification failed for %s\n' "$name" >&2
            return 1
        fi
        mv -- "$tmp" "$output"
    fi
    printf '%s\n' "$output"
)
if [[ "$kind" == all || "$kind" == video ]]; then
    assemble video Sweet_Life_Countryside_Walk.mp4
fi
if [[ "$kind" == all || "$kind" == project ]]; then
    assemble project Sweet_Life_Countryside_Walk.blend
fi
