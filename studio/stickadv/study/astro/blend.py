"""cross-fade the dissolve joins: frames c..c+N-1 = handle (outgoing shot) fading into the main frame. python blend.py FRAMES_DIR"""
import sys, os, json, glob
import numpy as np
from PIL import Image
d = sys.argv[1]
eds = glob.glob(os.path.join(d, "edit_*.json"))
if not eds: print("no edit json"); sys.exit(0)
e = json.load(open(eds[0])); N = e["dissolve"]; n = 0
for (c, i) in e["cuts"]:
    for k in range(N):
        f = c + k; mp, hp = os.path.join(d, "f%05d.jpg" % f), os.path.join(d, "h%05d.jpg" % f)
        if not (os.path.exists(mp) and os.path.exists(hp)): continue
        a = (k + 1) / (N + 1); a = a * a * (3 - 2 * a)
        m = np.asarray(Image.open(mp), dtype=np.float32); h = np.asarray(Image.open(hp).resize(Image.open(mp).size), dtype=np.float32)
        Image.fromarray(np.clip(h * (1 - a) + m * a, 0, 255).astype(np.uint8)).save(mp, quality=95); n += 1
print("blended", n, "frames over", len(e["cuts"]), "joins")
