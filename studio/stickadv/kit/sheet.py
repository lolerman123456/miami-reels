"""sheet.py STORY STILLS_DIR OUT.jpg : one labelled contact sheet of the stills (shot number, time, the words spoken then)."""
import glob, json, os, re, sys
from PIL import Image, ImageDraw, ImageFont
story, sd, out = sys.argv[1:4]
fs = sorted(glob.glob(os.path.join(sd, "*.jpg")))
if not fs: raise SystemExit("no stills")
tm = json.load(open(os.path.join(story, "timing.json")))
words = [(w["s"], w["w"]) for l in tm["lines"] for w in l["words"]]
ed = json.load(open(os.path.join(story, "edit.json"))) if os.path.exists(os.path.join(story, "edit.json")) else {"shots": []}
def at(t): return " ".join(w for s, w in words if t - 0.9 <= s <= t + 0.9)
w0, h0 = Image.open(fs[0]).size; W = 300; H = int(h0 * W / w0); cols = 5; rows = (len(fs) + cols - 1) // cols; lab = 64
S = Image.new("RGB", (cols * W, rows * (H + lab)), (16, 18, 24)); d = ImageDraw.Draw(S)
try: font = ImageFont.truetype(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "fonts", "ArchivoBlack-Regular.ttf"), 15)
except Exception: font = ImageFont.load_default()
for i, f in enumerate(fs):
    x, y = (i % cols) * W, (i // cols) * (H + lab)
    S.paste(Image.open(f).convert("RGB").resize((W, H)), (x, y))
    name = os.path.basename(f)[:-4]; m = re.match(r"shot(\d+)", name)
    if m:
        k = int(m.group(1)); sh = next((s for s in ed["shots"] if s["i"] == k), None)
        t = (sh["t0"] + sh["t1"]) / 2 if sh else 0; head = f"shot {k}  {sh['t0']:.1f}-{sh['t1']:.1f}s" if sh else name
    else:
        t = float(name[1:]); head = f"t = {t:.2f}s"
    d.text((x + 6, y + H + 4), head, fill=(242, 194, 48), font=font)
    d.text((x + 6, y + H + 26), at(t)[:30], fill=(230, 230, 230), font=font)
S.save(out, quality=88); print("SHEET", out, len(fs), "stills")
