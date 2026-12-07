#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
project=Sweet_Life_New_Cast_and_Salsa.blend
if [[ -f "$project" ]]; then
    shasum -a 256 -c SHA256
    exit
fi
temporary="$(mktemp "./.cast.XXXXXXXX")"
trap 'rm -f -- "$temporary"' EXIT
cat project-part-{00,01,02,03,04,05,06,07,08} > "$temporary"
expected="$(awk 'NR == 1 {print $1}' SHA256)"
actual="$(shasum -a 256 "$temporary" | awk '{print $1}')"
if [[ "$actual" != "$expected" ]]; then
    printf 'Project checksum mismatch\n' >&2
    exit 1
fi
mv -n -- "$temporary" "$project"
shasum -a 256 -c SHA256
