"""Kaggle GPU render of a study remake (2x T4). The launcher (kg.sh) puts the job on the first line:
JOB = {"study": "astro", "ref": "main", "mode": "stills"|"frames"|"full", "stills": "0.5,9.6", "frames": "0-300", "res": 50, "samples": 16}
Output in /kaggle/working: stills/*.jpg or study.mp4."""
JOB = {}
import os, subprocess, json, glob, shutil, time, sys
W = "/kaggle/working"; T = "/kaggle/tmp"; os.makedirs(T, exist_ok=True)
def sh(c, **k):
    print("+", c[:200], flush=True); return subprocess.run(c, shell=True, check=True, **k)
t0 = time.time()
import threading
def _mon():
    while True:
        r = subprocess.run("free -m | sed -n 2p; df -h /kaggle/tmp /kaggle/working | tail -2; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader", shell=True, capture_output=True, text=True).stdout
        print("[mon %.0fs]" % (time.time() - t0), " | ".join(x.strip() for x in r.splitlines()), flush=True); time.sleep(10)
threading.Thread(target=_mon, daemon=True).start()
# code: the public repo at the requested ref (sparse: kit + study only)
R = f"{T}/repo"
sh(f"git clone -q --depth 1 --filter=blob:none --sparse -b {JOB.get('ref', 'main')} https://github.com/lolerman123456/miami-reels {R}")
sh(f"cd {R} && git sparse-checkout set studio/stickadv/kit studio/stickadv/study")
# blender
B = f"{T}/blender"
if not os.path.exists(B + "/blender"):
    sh(f"mkdir -p {B} && curl -sL https://download.blender.org/release/Blender5.2/blender-5.2.5-linux-x64.tar.xz | tar -xJ -C {B} --strip-components=1")
DRV = subprocess.run("nvidia-smi --query-gpu=driver_version --format=csv,noheader", shell=True, capture_output=True, text=True).stdout.split(".")[0].strip()
sh(f"apt-get update -qq >/dev/null 2>&1; apt-get install -y -qq libnvidia-gl-{DRV} libxkbcommon0 libsm6 libxi6 libxxf86vm1 libxfixes3 libxrender1 >/dev/null 2>&1 || true")
# assets
A = os.path.expanduser("~/.cache/stickman-studio/remake"); os.makedirs(A, exist_ok=True)
src = next((r for r, d, f in os.walk("/kaggle/input") if "stars.png" in f), None)
print("dataset at", src, flush=True)
for root, dirs, files in os.walk(src):
    for f in files:
        rel = os.path.relpath(os.path.join(root, f), src)
        dst = os.path.join(A, rel); os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy(os.path.join(root, f), dst)
for z in glob.glob(A + "/*.zip"): sh(f"cd {A} && unzip -oq {z} -d {os.path.splitext(z)[0]}")
print("assets", sorted(os.listdir(A)), flush=True)
S = f"{R}/studio/stickadv/study/{JOB['study']}"
env = dict(os.environ, RK_RES=str(JOB.get("res", 50)), RK_SAMPLES=str(JOB.get("samples", 16)), RK_ASSETS=A)
def blender(args, gpu, log):
    e = dict(env, CUDA_VISIBLE_DEVICES=str(gpu))
    return subprocess.Popen(f"{B}/blender -b --factory-startup --python {S}/render.py -- {args} > {log} 2>&1", shell=True, env=e)
mode = JOB.get("mode", "stills")
if mode == "stills":
    ts = JOB["stills"].split(","); half = (len(ts) + 1) // 2
    ps = [blender(f"--stills {','.join(ts[:half])} --out {W}/stills", 0, f"{W}/log0.txt")]
    if ts[half:]: ps.append(blender(f"--stills {','.join(ts[half:])} --out {W}/stills", 1, f"{W}/log1.txt"))
    for p in ps: p.wait()
else:
    a, b = (0, 1836) if mode == "full" else [int(x) for x in JOB["frames"].split("-")]
    n = JOB.get("procs", 4); step = (b - a + 1 + n - 1) // n
    ps = [blender(f"--frames {a + k * step}-{min(b, a + (k + 1) * step - 1)} --out {T}/frames", k % 2, f"{W}/log{k}.txt") for k in range(n)]
    for p in ps: p.wait()
    sh("pip install -q soundfile numpy pillow imageio-ffmpeg")
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
    sh(f"python3 {S}/blend.py {T}/frames")
    sh(f"python3 {S}/burn.py {S}/ref_timing.json {T}/frames {A}/fonts/Inter-ExtraBold.otf")
    aud = ""
    if os.path.isdir(f"{S}/vo"):
        sh(f"FFMPEG={FF} python3 {S}/align.py {S}"); aud = f"-i {S}/voice_aligned.wav -map 0:v -map 1:a -c:a aac -b:a 192k -shortest"
    sh(f"{FF} -v error -y -framerate 30 -start_number {a} -i {T}/frames/f%05d.jpg {aud} -c:v libx264 -crf {JOB.get('crf', 16)} -preset slow -pix_fmt yuv420p {W}/study.mp4")
for lg in glob.glob(f"{W}/log*.txt"):
    print("==", lg); print("".join(l for l in open(lg).readlines()[-12:] if "EGL" not in l))
print("done in %.0fs" % (time.time() - t0))
