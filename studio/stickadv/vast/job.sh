#!/bin/bash
# Runs ON the rented GPU (Vast onstart). Renders one job and serves the result on :8000 for the GitHub runner to
# download (no GitHub token ever reaches this machine). Env: SHA, KIND=study|story, TARGET, RES, SAMPLES, PROCS
set -x
mkdir -p /out && cd /out && echo "starting" > status.txt
nohup python3 -m http.server 8000 --directory /out > /tmp/http.log 2>&1 &
exec > >(tee -a /out/log.txt) 2>&1
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq && apt-get install -y -qq curl xz-utils git python3-pip ffmpeg fonts-inter fonts-dejavu-core unzip \
  libegl1 libgl1 libglvnd0 libxkbcommon0 libsm6 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxrandr2 libxinerama1 libxcursor1 >/dev/null
pip3 install -q pillow numpy soundfile imageio-ffmpeg 2>/dev/null || pip3 install -q --break-system-packages pillow numpy soundfile imageio-ffmpeg
nvidia-smi; ls /usr/share/glvnd/egl_vendor.d/ 2>/dev/null
mkdir -p /w/repo && cd /w/repo && git init -q && git remote add origin https://github.com/lolerman123456/miami-reels
git config core.sparseCheckout true
printf 'studio/stickadv/kit/\nstudio/stickadv/study/\nassets/fonts/\n%s\n' "${TARGET_PATH:-studio/stickadv/study/}" > .git/info/sparse-checkout
git fetch -q --depth 1 --filter=blob:none origin $SHA && git checkout -q FETCH_HEAD || { echo error > /out/status.txt; exit 1; }
mkdir -p /opt/blender && curl -sL https://download.blender.org/release/Blender5.2/blender-5.2.5-linux-x64.tar.xz | tar -xJ -C /opt/blender --strip-components=1
BL=/opt/blender/blender; FF=$(python3 -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
echo rendering > /out/status.txt
if [ "$KIND" = study ]; then
  S=/w/repo/studio/stickadv/study/$TARGET
  PY=python3 bash $S/assets.sh | tail -2
  N=$(python3 -c "print(int(round(61.25*30)))"); P=${PROCS:-3}; STEP=$(( (N + P - 1) / P ))
  for k in $(seq 0 $((P-1))); do a=$((k*STEP)); b=$(( (k+1)*STEP-1 )); [ $b -ge $N ] && b=$((N-1))
    RK_RES=$RES RK_SAMPLES=$SAMPLES $BL -b --factory-startup --python $S/render.py -- --frames $a-$b --out /w/frames > /out/blender$k.txt 2>&1 &
  done; wait
  ls /w/frames | wc -l
  python3 $S/blend.py /w/frames && python3 $S/burn.py $S/ref_timing.json /w/frames /usr/share/fonts/opentype/inter/Inter-ExtraBold.otf
  AUD=""; [ -d $S/vo ] && FFMPEG=$FF python3 $S/align.py $S && AUD="-i $S/voice_aligned.wav -map 0:v -map 1:a -c:a aac -b:a 192k -shortest"
  $FF -v error -y -framerate 30 -start_number 0 -i /w/frames/f%05d.jpg $AUD -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p /out/final.mp4
else
  S=/w/repo/$TARGET_PATH; cd /w/repo/studio/stickadv
  echo "{\"blender\": \"$BL\", \"python\": \"python3\", \"ffmpeg\": \"$FF\", \"font\": \"/w/repo/assets/fonts/ArchivoBlack-Regular.ttf\"}" > kit/env.json
  STUDIO_RES=$RES STUDIO_SAMPLES=$SAMPLES $BL -b --factory-startup --python kit/render.py -- $S --v3b > /out/blender0.txt 2>&1
  STUDIO_RES=$RES STUDIO_SAMPLES=$SAMPLES $BL -b --factory-startup --python kit/render.py -- $S --handles --v3b > /out/blender1.txt 2>&1
  python3 kit/finish.py $S && cp $S/final.mp4 /out/final.mp4
fi
[ -s /out/final.mp4 ] && echo done > /out/status.txt || echo error > /out/status.txt
sleep 7200
