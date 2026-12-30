#!/bin/bash
# Runs ON the rented GPU (Vast onstart). Renders one job and serves the result on :8000 for the GitHub runner to
# download (no GitHub token ever reaches this machine). Env: SHA, KIND=study|story, TARGET, RES, SAMPLES, PROCS
set -x
mkdir -p /out && cd /out && head -c 2000000 /dev/urandom > probe.bin && echo "starting" > status.txt   # probe.bin = the runner's speed test
nohup python3 -m http.server 8000 --directory /out > /tmp/http.log 2>&1 &
exec > >(tee -a /out/log.txt) 2>&1
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq && apt-get install -y -qq curl xz-utils git python3-pip ffmpeg fonts-inter fonts-dejavu-core unzip \
  libegl1 libgl1 libglvnd0 libxkbcommon0 libsm6 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxrandr2 libxinerama1 libxcursor1 >/dev/null
pip3 install -q pillow numpy soundfile imageio-ffmpeg 2>/dev/null || pip3 install -q --break-system-packages pillow numpy soundfile imageio-ffmpeg
nvidia-smi; ls /usr/share/glvnd/egl_vendor.d/ 2>/dev/null
mkdir -p /w/repo && cd /w/repo && git init -q && git remote add origin https://github.com/lolerman123456/miami-reels
git config core.sparseCheckout true
printf 'studio/three/\nstudio/stickadv/kit/\nstudio/stickadv/study/\nassets/fonts/\n%s\n' "${TARGET_PATH:-studio/stickadv/study/}" > .git/info/sparse-checkout
git fetch -q --depth 1 --filter=blob:none origin $SHA && git checkout -q FETCH_HEAD || { echo error > /out/status.txt; exit 1; }
mkdir -p /opt/blender && curl -sL https://download.blender.org/release/Blender5.2/blender-5.2.5-linux-x64.tar.xz | tar -xJ -C /opt/blender --strip-components=1
BL=/opt/blender/blender; FF=$(python3 -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
# Eevee must draw on the NVIDIA GPU, not the CPU (llvmpipe). Check, fix with the driver's own GL libs, else stop.
cat > /tmp/gpucheck.py <<'P'
import bpy, gpu
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x = 64; sc.render.resolution_y = 64
bpy.ops.mesh.primitive_cube_add(); c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c
sc.render.filepath = "/tmp/gc.png"; bpy.ops.render.render(write_still=True)
print("GPUCHECK", gpu.platform.renderer_get())
P
gpucheck() { $BL -b --factory-startup --python /tmp/gpucheck.py 2>/dev/null | grep GPUCHECK | tee -a /out/gpu.txt; }
G=$(gpucheck)
if echo "$G" | grep -qi llvmpipe || [ -z "$G" ]; then
  DRV=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1)
  apt-get install -y -qq libnvidia-gl-${DRV%%.*} >/dev/null 2>&1 || {
    curl -sfL -o /tmp/nv.run https://us.download.nvidia.com/XFree86/Linux-x86_64/$DRV/NVIDIA-Linux-x86_64-$DRV.run &&
    sh /tmp/nv.run --no-kernel-module --silent --no-questions --accept-license --no-nouveau-check --no-x-check --no-systemd --install-libglvnd >/dev/null 2>&1; }
  G=$(gpucheck)
fi
echo "$G" | grep -qi llvmpipe && { echo "error: Blender is drawing on the CPU, not the GPU" | tee -a /out/gpu.txt; echo error > /out/status.txt; sleep 3600; exit 1; }
( while true; do n=$(ls /w/frames 2>/dev/null | grep -c '^f'); echo "$n frames $(date -u +%H:%M)" > /out/progress.txt; sleep 30; done ) &
echo rendering > /out/status.txt
PIDS=""
if [ "$KIND" = study ]; then
  S=/w/repo/studio/stickadv/study/$TARGET
  PY=python3 bash $S/assets.sh | tail -2
  N=$(python3 -c "print(int(round(61.25*30)))"); P=${PROCS:-3}; STEP=$(( (N + P - 1) / P ))
  for k in $(seq 0 $((P-1))); do a=$((k*STEP)); b=$(( (k+1)*STEP-1 )); [ $b -ge $N ] && b=$((N-1))
    RK_RES=$RES RK_SAMPLES=$SAMPLES $BL -b --factory-startup --python $S/render.py -- --frames $a-$b --out /w/frames > /out/blender$k.txt 2>&1 &
    PIDS="$PIDS $!"
  done; wait $PIDS
  ls /w/frames | wc -l
  python3 $S/blend.py /w/frames && python3 $S/burn.py $S/ref_timing.json /w/frames /usr/share/fonts/opentype/inter/Inter-ExtraBold.otf
  AUD=""; [ -d $S/vo ] && FFMPEG=$FF python3 $S/align.py $S && AUD="-i $S/voice_aligned.wav -map 0:v -map 1:a -c:a aac -b:a 192k -shortest"
  $FF -v error -y -framerate 30 -start_number 0 -i /w/frames/f%05d.jpg $AUD -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p /out/final.mp4
elif [ "${ENGINE:-blender}" = three ]; then
  # Dec 29 (owner: "can we do our exact videos in three.js"): Blender only bakes the scene (no pixel), Chromium + three.js draws it on the GPU
  S=/w/repo/$TARGET_PATH; cd /w/repo/studio/stickadv; tick() { echo "$(date -u +%H:%M:%S) $*" | tee -a /out/times.txt; }
  echo "{\"blender\": \"$BL\", \"python\": \"python3\", \"ffmpeg\": \"$FF\", \"font\": \"/w/repo/assets/fonts/ArchivoBlack-Regular.ttf\"}" > kit/env.json
  tick "tools start"; mkdir -p /w/js && cd /w/js && curl -fsSL https://nodejs.org/dist/v22.12.0/node-v22.12.0-linux-x64.tar.xz | tar -xJ --strip-components=1 -C /usr/local
  npm init -y >/dev/null; npm i --silent --no-audit --no-fund three@0.188.0 playwright; npx playwright install --with-deps chromium >/out/pw.txt 2>&1; tick "tools ready"
  cd /w/repo/studio/stickadv; $BL -b --factory-startup --python kit/three_export.py -- $S /w/data > /out/export.txt 2>&1; grep -E "EXPORT DONE|Error" /out/export.txt; tick "scene baked"
  export NODE_PATH=/w/js/node_modules THREE_DIR=/w/js/node_modules/three/build; R3="node /w/repo/studio/three/render.mjs /w/data"; OK=""
  for A in "--use-gl=angle --use-angle=gl-egl" "--use-gl=angle --use-angle=vulkan --enable-features=Vulkan --disable-vulkan-surface" "--use-gl=egl"; do
    GPU_ARGS="$A" timeout 120 $R3 /w/probe --gpu --at 0 --w 270 --h 480 --samples 1 > /out/probe.txt 2>&1; cat /out/probe.txt; grep -q NVIDIA /out/probe.txt && { export GPU_ARGS="$A"; OK=1; break; }; done
  [ -n "$OK" ] || { echo "error: the browser is not drawing on the GPU"; echo error > /out/status.txt; sleep 1800; exit 1; }
  tick "GPU browser: $GPU_ARGS"; $R3 $S/frames --gpu --samples ${SAMPLES:-32} --pages ${PROCS:-3} --shadow 3072 | tee /out/three.txt; tick "frames drawn: $(tail -1 /out/three.txt)"
  python3 kit/finish.py $S && cp $S/final.mp4 /out/final.mp4; tick "finished video"
elif [ "${ENGINE:-blender}" = native ]; then
  # Dec 30: the 2.5D format. Scenes written directly in three.js (studio/three/native/<scene>, named in the story's edit.json); no Blender, no bake
  S=/w/repo/$TARGET_PATH; tick() { echo "$(date -u +%H:%M:%S) $*" | tee -a /out/times.txt; }
  ( while true; do echo "$(ls $S/frames 2>/dev/null | wc -l) frames $(date -u +%H:%M)" > /out/progress.txt; sleep 30; done ) &
  echo "{\"python\": \"python3\", \"ffmpeg\": \"$FF\", \"font\": \"/w/repo/assets/fonts/ArchivoBlack-Regular.ttf\"}" > /w/repo/studio/stickadv/kit/env.json
  tick "tools start"; mkdir -p /w/js && cd /w/js && curl -fsSL https://nodejs.org/dist/v22.12.0/node-v22.12.0-linux-x64.tar.xz | tar -xJ --strip-components=1 -C /usr/local
  npm init -y >/dev/null; npm i --silent --no-audit --no-fund three@0.188.0 @dimforge/rapier3d-compat@0.21.0 playwright; npx playwright install --with-deps chromium >/out/pw.txt 2>&1; tick "tools ready"
  export JS=/w/js/node_modules SIM_DIR=/w; SC=$(python3 -c "import json;print(json.load(open('$S/edit.json'))['scene'])"); R3="node /w/repo/studio/three/native/render.mjs $SC"; OK=""
  for A in "--use-gl=angle --use-angle=gl-egl" "--use-gl=angle --use-angle=vulkan --enable-features=Vulkan --disable-vulkan-surface" "--use-gl=egl"; do
    GPU_ARGS="$A" timeout 180 $R3 /w/probe --gpu --at 0 --w 270 --h 480 --samples 1 > /out/probe.txt 2>&1; cat /out/probe.txt; grep -q NVIDIA /out/probe.txt && { export GPU_ARGS="$A"; OK=1; break; }; done
  [ -n "$OK" ] || { echo "error: the browser is not drawing on the GPU"; echo error > /out/status.txt; sleep 1800; exit 1; }
  tick "GPU browser: $GPU_ARGS"; OK=""; for k in 1 2 3; do $R3 $S/frames --gpu --skip --samples ${SAMPLES:-24} --pages ${PROCS:-2} >> /out/three.txt 2>&1 && { OK=1; break; }; done; tick "frames drawn: $(tail -1 /out/three.txt)"; grep -E 'reopening|refused|frozen files|open failed|DONE' /out/three.txt | cut -c1-400 | tail -12 | tee -a /out/times.txt; cp /out/three.txt /out/blender0.txt
  [ -n "$OK" ] && [ "$(ls $S/frames | wc -l)" = "$(python3 -c "import json;print(json.load(open('$S/edit.json'))['frames'])")" ] || { echo "error: frames missing or frozen"; tail -20 /out/three.txt; echo error > /out/status.txt; sleep 1800; exit 1; }
  python3 /w/repo/studio/stickadv/kit/finish.py $S --no-grade && cp $S/final.mp4 /out/final.mp4; tick "finished video"
else
  S=/w/repo/$TARGET_PATH; cd /w/repo/studio/stickadv
  echo "{\"blender\": \"$BL\", \"python\": \"python3\", \"ffmpeg\": \"$FF\", \"font\": \"/w/repo/assets/fonts/ArchivoBlack-Regular.ttf\"}" > kit/env.json
  # Dec 18: PROCS Blender processes side by side on the one GPU (frames split in ranges), then the dissolve handles
  ( while true; do n=$(ls $S/frames 2>/dev/null | wc -l); echo "$n frames $(date -u +%H:%M)" > /out/progress.txt; sleep 30; done ) &
  N=$(python3 -c "import json;print(json.load(open('$S/edit.json'))['frames'])"); P=${PROCS:-3}
  # Dec 29: TAIL=F renders only frames F..end and joins them onto the finished video (finish.py --tail)
  F0=0; FIN=""; [ "${TAIL:-0}" -gt 1 ] && { F0=$((TAIL-1)); curl -sfL --retry 5 -o /w/base.mp4 https://github.com/lolerman123456/miami-reels/releases/download/videos/explainer-$TARGET.mp4 || { echo error > /out/status.txt; exit 1; }; FIN="--tail $TAIL --base /w/base.mp4"; }
  STEP=$(( (N - F0 + P - 1) / P ))
  for k in $(seq 0 $((P-1))); do a=$((F0+k*STEP+1)); b=$(( F0+(k+1)*STEP )); [ $b -gt $N ] && b=$N
    STUDIO_RES=$RES STUDIO_SAMPLES=$SAMPLES RK_SAMPLES=$SAMPLES $BL -b --factory-startup --python kit/render.py -- $S --frames $a-$b --v3b > /out/blender$k.txt 2>&1 &
    PIDS="$PIDS $!"
  done; wait $PIDS; PIDS=""
  for k in $(seq 0 $((P-1))); do a=$((F0+k*STEP+1)); b=$(( F0+(k+1)*STEP )); [ $b -gt $N ] && b=$N
    STUDIO_RES=$RES STUDIO_SAMPLES=$SAMPLES RK_SAMPLES=$SAMPLES $BL -b --factory-startup --python kit/render.py -- $S --handles --frames $a-$b --v3b > /out/handles$k.txt 2>&1 &
    PIDS="$PIDS $!"
  done; wait $PIDS
  ls $S/frames | wc -l; ls $S/frames_h 2>/dev/null | wc -l
  python3 kit/finish.py $S $FIN && cp $S/final.mp4 /out/final.mp4
fi
echo finishing > /out/status.txt; ls /out
# Dec 18 (tl-idle lost to a cut transfer): serve the result in 256 KB parts (bigger ones stalled on flaky lines, Dec 28-29; fetch.sh pulls 8 at a time) with checksums so the runner can fetch and verify each one
if [ -s /out/final.mp4 ]; then
  cd /out && sha256sum final.mp4 | cut -d' ' -f1 > final.sha256 && split -b 256K -d -a 4 final.mp4 part_ && \
    for f in part_*; do echo "$f $(stat -c %s $f) $(sha256sum $f | cut -d' ' -f1)"; done > parts.txt && cd - >/dev/null
fi
[ -s /out/final.mp4 ] && [ -s /out/parts.txt ] && echo done > /out/status.txt || echo error > /out/status.txt
sleep 7200
