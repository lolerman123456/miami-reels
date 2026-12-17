"""burn word-by-word captions into rendered frames (reference style: one word, white heavy sans, thick black outline,
~68% down). python burn.py ref_timing.json FRAMES_DIR FONT"""
import json, sys, os, glob
from PIL import Image, ImageDraw, ImageFont
words = [w for s in json.load(open(sys.argv[1])) for w in s["w"]]
d, font = sys.argv[2], sys.argv[3]
fs = sorted(glob.glob(os.path.join(d, "f*.jpg")))
spans = []
for i, (w, a, b) in enumerate(words):
    nxt = words[i + 1][1] if i + 1 < len(words) else b + 0.4
    spans.append((a, max(b, nxt), w.strip()))
for f in fs:
    t = int(os.path.basename(f)[1:6]) / 30.0
    cur = next((w for (a, b, w) in spans if a <= t < b), None)
    if not cur: continue
    im = Image.open(f).convert("RGB"); W_, H_ = im.size; dr = ImageDraw.Draw(im)
    F = ImageFont.truetype(font, int(W_ * 0.085)); sw = max(3, int(W_ * 0.0075))
    tw = dr.textlength(cur, font=F)
    dr.text(((W_ - tw) / 2, H_ * 0.66), cur, font=F, fill=(255, 255, 255), stroke_width=sw, stroke_fill=(0, 0, 0))
    im.save(f, quality=95)
print("captioned", len(fs))
