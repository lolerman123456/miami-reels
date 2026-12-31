#!/bin/bash
# stills.sh SCENE OUT TIMES [w h samples cols]: quick stills + OUT.png sheet, 2 browsers. Needs JS=node_modules with three@0.188.0 @dimforge/rapier3d-compat@0.21.0
set -u; H=$(cd "$(dirname "$0")/.." && pwd); export SIM_DIR=${SIM_DIR:-$(dirname "$2")}; O=$2; mkdir -p "$O"; rm -f "$O"/*.jpg "$O.png"; IFS=, read -ra A <<< "$3"; n=${#A[@]}
for k in 0 1; do L=""; for ((i=k;i<n;i+=2)); do L="$L${L:+,}${A[i]}"; done; [ -n "$L" ] && timeout 115 node "$H/render.mjs" "$1" "$O" --at "$L" --w "${4:-270}" --h "${5:-480}" --samples "${6:-1}" 2>&1 | tail -4 & done; wait
c=${7:-7}; ffmpeg -v error -y -pattern_type glob -i "$O/*.jpg" -vf "tile=${c}x$(( (n+c-1)/c ))" -frames:v 1 "$O.png"
