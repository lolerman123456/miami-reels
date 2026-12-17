"""Kaggle CPU job: launch the Modal GPU render (render_modal.py) and assemble the video. The launcher script
(launch.sh) injects JOB and the Modal token at the top; never commit a filled-in copy."""
JOB = {}
MODAL = {}
import os, subprocess, glob, time, json, shutil
def sh(c): print("+", c[:160], flush=True); return subprocess.run(c, shell=True, check=True)
t0 = time.time(); W = "/kaggle/working"; T = "/kaggle/tmp"; os.makedirs(T, exist_ok=True)
sh("pip install -q modal soundfile imageio-ffmpeg")
open(os.path.expanduser("~/.modal.toml"), "w").write(f'[default]\ntoken_id = "{MODAL["id"]}"\ntoken_secret = "{MODAL["secret"]}"\nactive = true\n')
sh(f"git clone -q --depth 1 --filter=blob:none --sparse -b {JOB.get('ref','main')} https://github.com/lolerman123456/miami-reels {T}/repo && cd {T}/repo && git sparse-checkout set studio/stickadv/kit studio/stickadv/study")
S = f"{T}/repo/studio/stickadv/study/{JOB['study']}"
src = next((r for r, d, f in os.walk("/kaggle/input") if "stars.png" in f), None)
if JOB.get("upload", True):
    sh("modal volume create study-assets 2>/dev/null || true")
    sh(f"cd {src} && modal volume put -f study-assets . /")
os.chdir(T)
args = f"--mode {JOB['mode']} --arg {JOB['arg']} --res {JOB['res']} --samples {JOB['samples']} --ref {JOB.get('ref','main')} --study {JOB['study']} --chunks {JOB.get('chunks', 12)}"
sh(f"modal run {T}/repo/studio/stickadv/study/modal/render_modal.py {args} 2>&1 | tail -60")
if JOB["mode"] == "stills":
    os.makedirs(W + "/stills", exist_ok=True)
    for f in glob.glob(T + "/out/t*.jpg"): shutil.copy(f, W + "/stills/")
else:
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
    a = int(JOB["arg"].split("-")[0])
    sh(f"python3 {S}/blend.py {T}/out")
    font = glob.glob(src + "/**/Inter-ExtraBold.otf", recursive=True)[0]
    sh(f"python3 {S}/burn.py {S}/ref_timing.json {T}/out {font}")
    aud = ""
    if os.path.isdir(S + "/vo"):
        sh(f"FFMPEG={FF} python3 {S}/align.py {S}"); aud = f"-i {S}/voice_aligned.wav -map 0:v -map 1:a -c:a aac -b:a 192k -shortest"
    sh(f"{FF} -v error -y -framerate 30 -start_number {a} -i {T}/out/f%05d.jpg {aud} -c:v libx264 -crf {JOB.get('crf', 16)} -preset slow -pix_fmt yuv420p {W}/study.mp4")
print("done in %.0fs" % (time.time() - t0))
