"""side-by-side: reference frame | our still, for each t in stills dir. python cmp.py DIR out.jpg"""
import sys, os, glob, subprocess
from PIL import Image
REF = "/tmp/claude-0/-home-user-miami-reels/ab105ed5-8df8-533d-8045-80939659d3bf/scratchpad/ref/astro/astro.mp4"
d, out = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(os.path.join(d, "t*.jpg")))
H = 640; Wd = 360; tiles = []
for f in fs:
    t = float(os.path.basename(f)[1:-4])
    rp = f"/tmp/ref_{t:.2f}.jpg"
    if not os.path.exists(rp):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", REF, "-frames:v", "1", rp])
    a = Image.open(rp).resize((Wd, H)); b = Image.open(f).resize((Wd, H))
    s = Image.new("RGB", (Wd * 2 + 8, H), (255, 0, 0)); s.paste(a, (0, 0)); s.paste(b, (Wd + 8, 0)); tiles.append(s)
cols = min(3, len(tiles)); rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (Wd * 2 + 20), rows * (H + 12)), (40, 40, 40))
for k, s in enumerate(tiles): sheet.paste(s, ((k % cols) * (Wd * 2 + 20), (k // cols) * (H + 12)))
sheet.save(out); print(out)
