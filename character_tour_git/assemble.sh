#!/usr/bin/env bash
set -euo pipefail

parts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
output="${1:-$parts_dir/../Tanzanian_Village_Character_Tour.blend}"
expected="$(cat "$parts_dir/SHA256")"
hash_file() {
    shasum -a 256 "$1" | awk '{print $1}'
}
if [[ -e "$output" ]]; then
    if [[ "$(hash_file "$output")" != "$expected" ]]; then
        echo "A different file already exists at $output" >&2
        exit 1
    fi
    printf '%s\n' "$output"
    exit 0
fi

temp="$(mktemp "$output.tmp.XXXXXX")"
trap 'rm -f "$temp"' EXIT
cat "$parts_dir"/part-[0-9][0-9] > "$temp"
if [[ "$(hash_file "$temp")" != "$expected" ]]; then
    echo "The reconstructed Blender file failed the SHA-256 check." >&2
    exit 1
fi
mv -- "$temp" "$output"
printf '%s\n' "$output"
