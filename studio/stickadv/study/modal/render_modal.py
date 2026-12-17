"""Render a study remake on Modal GPUs (many at once). Launched by a Kaggle CPU job (kg_launch.py), because this
repo's cloud sandbox can't speak gRPC. Usage: modal run render_modal.py --mode stills|frames --arg 0.5,9.6|0-1836 --res 50 --samples 16 --ref main
Frames/stills come back as JPEG bytes and are written to ./out."""
import modal, os, subprocess, glob, json, sys
BL = "https://download.blender.org/release/Blender5.2/blender-5.2.5-linux-x64.tar.xz"
image = (modal.Image.debian_slim(python_version="3.11")
         .apt_install("curl", "xz-utils", "git", "libegl1", "libgl1", "libglvnd0", "libxkbcommon0", "libsm6", "libxi6", "libxxf86vm1",
                      "libxfixes3", "libxrender1", "libxrandr2", "libxinerama1", "libxcursor1", "unzip", "kmod")
         .run_commands(f"mkdir -p /opt/blender && curl -sL {BL} | tar -xJ -C /opt/blender --strip-components=1")
         .pip_install("pillow", "numpy"))
app = modal.App("study-render", image=image)
assets = modal.Volume.from_name("study-assets", create_if_missing=True)


def _gl():
    """Eevee needs NVIDIA's EGL: install the userspace GL libs that match the host driver (once per container)."""
    if os.path.exists("/tmp/gl_ok"): return
    drv = subprocess.run("nvidia-smi --query-gpu=driver_version --format=csv,noheader", shell=True, capture_output=True, text=True).stdout.strip()
    major = drv.split(".")[0]
    url = f"https://us.download.nvidia.com/XFree86/Linux-x86_64/{drv}/NVIDIA-Linux-x86_64-{drv}.run"
    r = subprocess.run(f"cd /tmp && curl -sfLO {url} && sh NVIDIA-Linux-x86_64-{drv}.run --no-kernel-module --no-kernel-modules --silent --no-questions --accept-license --no-nouveau-check --no-x-check --no-systemd --install-libglvnd 2>&1 | tail -3",
                       shell=True, capture_output=True, text=True)
    print("nvidia gl", drv, r.stdout[-300:], r.stderr[-300:], flush=True)
    open("/tmp/gl_ok", "w").write(drv)


def _repo(ref):
    if not os.path.exists("/tmp/repo"):
        subprocess.run(f"mkdir -p /tmp/repo && cd /tmp/repo && git init -q && git remote add origin https://github.com/lolerman123456/miami-reels && "
                       f"git config core.sparseCheckout true && printf 'studio/stickadv/kit/\\nstudio/stickadv/study/\\n' > .git/info/sparse-checkout && "
                       f"git fetch -q --depth 1 --filter=blob:none origin {ref} && git checkout -q FETCH_HEAD", shell=True, check=True)
    return "/tmp/repo/studio/stickadv/study"


@app.function(gpu="L4", timeout=3600, volumes={"/assets": assets}, max_containers=12)
def render(job):
    _gl(); S = _repo(job["ref"]) + "/" + job["study"]
    out = f"/tmp/out_{job['tag']}"; os.makedirs(out, exist_ok=True)
    env = dict(os.environ, RK_RES=str(job["res"]), RK_SAMPLES=str(job["samples"]), RK_ASSETS="/assets")
    args = f"--stills {job['stills']}" if job.get("stills") else f"--frames {job['frames']}"
    r = subprocess.run(f"/opt/blender/blender -b --factory-startup --python {S}/render.py -- {args} --out {out} 2>&1 | grep -vE 'EGL Error|Shadow buffer' | tail -12",
                       shell=True, capture_output=True, text=True, env=env)
    files = {os.path.basename(p): open(p, "rb").read() for p in glob.glob(out + "/*")}
    return {"log": r.stdout[-2500:], "files": files}


@app.local_entrypoint()
def main(mode: str = "stills", arg: str = "0.5", res: int = 50, samples: int = 16, ref: str = "main", study: str = "astro", chunks: int = 12):
    jobs = []
    if mode == "stills":
        ts = arg.split(","); n = max(1, min(chunks, len(ts)))
        for k in range(n):
            part = ts[k::n]
            if part: jobs.append(dict(study=study, ref=ref, res=res, samples=samples, stills=",".join(part), tag=k))
    else:
        a, b = [int(x) for x in arg.split("-")]; step = (b - a + chunks) // chunks
        for k in range(chunks):
            lo, hi = a + k * step, min(b, a + (k + 1) * step - 1)
            if lo <= hi: jobs.append(dict(study=study, ref=ref, res=res, samples=samples, frames=f"{lo}-{hi}", tag=k))
    os.makedirs("out", exist_ok=True); n = 0
    for res_ in render.map(jobs, return_exceptions=True):
        if isinstance(res_, Exception): print("job failed:", res_); continue
        print(res_["log"][-800:])
        for name, data in res_["files"].items():
            if name.startswith("edit_") and os.path.exists("out/" + name): continue
            open("out/" + name, "wb").write(data); n += 1
    print("files", n)
