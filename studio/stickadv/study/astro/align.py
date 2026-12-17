"""stretch each narrated line onto the reference line's start/end -> voice_aligned.wav (so picture + captions stay on
the reference timing). python align.py STUDY_DIR"""
import json, sys, os, subprocess, tempfile
import numpy as np, soundfile as sf
d = sys.argv[1]; ff = os.environ.get("FFMPEG", "ffmpeg")
ref = json.load(open(os.path.join(d, "ref_timing.json")))
SR = 48000; total = ref[-1]["e"] + 1.0
out = np.zeros(int(total * SR), dtype=np.float32)
for i, seg in enumerate(ref):
    src = os.path.join(d, "vo", "line%02d.wav" % i)
    a, sr = sf.read(src, dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    # trim silence
    thr = 0.01 * np.abs(a).max(); nz = np.where(np.abs(a) > thr)[0]
    a = a[nz[0]:nz[-1] + 1] if len(nz) else a
    want = seg["e"] - seg["s"]; have = len(a) / sr; k = have / max(0.2, want)
    chain = []
    while k > 2.0: chain.append("atempo=2.0"); k /= 2.0
    while k < 0.5: chain.append("atempo=0.5"); k /= 0.5
    chain.append(f"atempo={k:.4f}")
    with tempfile.TemporaryDirectory() as tdir:
        p0, p1 = os.path.join(tdir, "a.wav"), os.path.join(tdir, "b.wav")
        sf.write(p0, a, sr)
        subprocess.run([ff, "-v", "error", "-y", "-i", p0, "-af", ",".join(chain), "-ar", str(SR), "-ac", "1", p1], check=True)
        b, _ = sf.read(p1, dtype="float32")
    s0 = int(seg["s"] * SR); out[s0:s0 + len(b)] += b[: len(out) - s0]
    print(i, f"{have:.2f}s -> {want:.2f}s (x{have / want:.2f})")
out = out / max(1e-6, np.abs(out).max()) * 0.89
sf.write(os.path.join(d, "voice_aligned.wav"), out, SR); print("ok", total)
