#!/bin/bash
# fetch/generate the study's textures into $RK_ASSETS (default ~/.cache/stickman-studio/remake)
set -e
D=${RK_ASSETS:-$HOME/.cache/stickman-studio/remake}; mkdir -p $D/ui
B=https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/planets
for f in earth_atmos_2048.jpg earth_clouds_1024.png; do [ -s $D/$f ] || curl -sL -o $D/$f $B/$f; done
HERE=$(cd $(dirname $0) && pwd)
PY=${PY:-python3}
[ -s $D/stars.png ] || $PY $HERE/stars.py $D/stars.png
$PY - <<P
import re
s = open("$HERE/ui.py").read().replace('OUT = "/root/.cache/stickman-studio/remake/ui"', 'OUT = "$D/ui"')
exec(compile(s, "ui.py", "exec"))
P
ls $D $D/ui | head -30
