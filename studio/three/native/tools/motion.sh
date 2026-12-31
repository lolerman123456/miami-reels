#!/bin/bash
# motion.sh SCENE STORY OUT [every n-th frame]: tiny frames through the whole video as OUT-1.png, OUT-2.png... (camera flow, jumps, things missing on single frames)
set -u; H=$(cd "$(dirname "$0")/.." && pwd); D=$(python3 -c "import json;print(json.load(open('$H/../../stickadv/stories/$2/edit.json'))['frames'])"); export SIM_DIR=${SIM_DIR:-$(dirname "$3")}; O=$3; N=${4:-7}; mkdir -p "$O"; rm -f "$O"/*.jpg "$O"-*.png
for k in 0 1; do timeout 118 node "$H/render.mjs" "$1" "$O" --at "$(seq $((k*N)) $((2*N)) $((D-1)) | awk '{printf "%s%.4f",(NR>1?",":""),$1/30}')" --w 144 --h 256 --samples 1 2>&1 | tail -1 & done; wait
ffmpeg -v error -y -pattern_type glob -i "$O/*.jpg" -vf tile=14x5 "$O-%d.png"; ls "$O"-*.png
