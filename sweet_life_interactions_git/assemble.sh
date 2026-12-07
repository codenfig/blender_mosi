#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
case "${1:-project}" in
    project)
        output=Sweet_Life_Cast_Interactions.blend
        parts=(project-part-*)
        ;;
    video)
        output=Sweet_Life_Cast_Interactions_Reel.mp4
        parts=(video-part-*)
        ;;
    *)
        printf 'Usage: %s [project|video]\n' "$0" >&2
        exit 2
        ;;
esac
expected="$(awk -v file="$output" '$2 == file {print $1}' SHA256)"
if [[ -z "$expected" || ! -f "${parts[0]}" ]]; then
    printf 'Missing checksum or parts for %s\n' "$output" >&2
    exit 1
fi
verify() {
    local actual
    actual="$(shasum -a 256 "$1" | awk '{print $1}')"
    if [[ "$actual" != "$expected" ]]; then
        printf 'Checksum mismatch for %s\n' "$output" >&2
        return 1
    fi
}
if [[ ! -f "$output" ]]; then
    temp="$(mktemp './.assemble.XXXXXXXX')"
    trap 'rm -f -- "$temp"' EXIT
    cat "${parts[@]}" > "$temp"
    verify "$temp"
    mv -n -- "$temp" "$output"
fi
verify "$output"
printf '%s/%s\n' "$PWD" "$output"
