"""finish.py STORY : story/frames/*.jpg + story/voice.wav (+ story/music.* if you add one) -> story/final.mp4

- Captions: 1 to 3 words at a time (never more than 14 letters), white heavy rounded font with a thick black outline,
  centred about 70% down the frame, on the spoken word, with a small pop as each chunk lands.
- Sound: the narration. If you put your own free music file in the story folder as music.mp3 / music.wav / music.m4a
  (for example from the YouTube Audio Library or Pixabay Music, both free), it is mixed in quietly under the voice
  (about 18 dB lower, faded out at the end). Dec 27: a synthesized sound-design track (whooshes on cuts, a thump
  on the hook, pops on callouts, script.json "sfx" cues) is mixed in too; script.json "sfx": false turns it off.
- Dec 27: script.json "callouts" = timed on-screen text boxes on their words; the hook box lands at ~0.9 s on 3D stories.
- Loudness: -14 LUFS, true peak -1.5 dBFS. Video: H.264, 1080x1920, 30 fps, yuv420p.
- v2 dissolves: when story/edit.json lists dissolves and story/frames_h/ has their handle frames (kit/render.py --handles),
  the two moving shots are cross-faded over each dissolve before the captions go on. A missing handle frame falls back
  to a hard cut there (and says so).
- v2 grade (on by default, --no-grade to skip, --grade 0.6 to soften): a soft bloom on highlights, warm highlights and
  cool violet shadows, +10% saturation, a gentle S contrast and a 12% vignette, before the captions go on.
Options: --no-captions, --no-dissolves, --no-grade, --grade 1.0, --music-db -18, --out final.mp4,
--frames-dir NAME (v3c: read STORY/NAME and STORY/NAME_h instead of frames/ and frames_h/)"""
import glob, json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

KIT = os.path.dirname(os.path.abspath(__file__))
ENV = json.load(open(os.path.join(KIT, "env.json"), encoding="utf-8"))
FF = ENV["ffmpeg"]
argv = sys.argv[1:]
story = argv[0]
try:
    if json.load(open(os.path.join(story, "script.json"), encoding="utf-8")).get("look") == "ricks": os.environ.setdefault("STUDIO_LOOK", "ricks")
except Exception: pass
opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
FPS = 30
W, H = 1080, 1920
CAP_Y = 0.695          # centre of the caption line, fraction of the height
CAP_PX = 112           # font size: capital letters about 3% of the frame height
STROKE = 12


def font(size):
    f = ENV.get("font") or ""
    try:
        ft = ImageFont.truetype(f, size)
        try:
            axes = ft.get_variation_axes()
            ft.set_variation_by_axes([min(a["maximum"], 900) if "eight" in str(a.get("name", "")).lower() or a.get("minimum", 0) >= 100 else a["default"] for a in axes])
        except Exception:
            pass
        return ft
    except Exception:
        for alt in (r"C:\Windows\Fonts\ariblk.ttf", "/System/Library/Fonts/Supplemental/Arial Black.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
            if os.path.exists(alt): return ImageFont.truetype(alt, size)
        return ImageFont.load_default()


def chunks(words, max_chars=14, max_words=3):
    """group words into caption chunks; a chunk ends at punctuation, at max_words, or when it would pass max_chars"""
    out, cur = [], []
    for w in words:
        txt = w["text"]
        if cur and (len(" ".join(x["text"] for x in cur + [w])) > max_chars or len(cur) >= max_words):
            out.append(cur); cur = []
        cur.append(w)
        if re.search(r"[.,!?;:]$", txt):
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        s = c[0]["s"]
        e = out[i + 1][0]["s"] if i + 1 < len(out) else c[-1]["e"] + 0.35
        res.append({"text": " ".join(x["text"] for x in c), "s": s, "e": min(e, c[-1]["e"] + 0.6)})
    return res


def caption_words(timing):
    ws = []
    for line in timing["lines"]:
        texts = line["text"].split()
        for k, w in enumerate(line["words"]):
            t = texts[k] if k < len(texts) and len(texts) == len(line["words"]) else w["w"]
            t = t.strip("\"\u201c\u201d")
            ws.append({"text": t, "s": w["s"], "e": w["e"]})
    return ws


_cache = {}


_HOOK = None
def _hook_alarm(hook):
    """Jan 2 2027 owner: "you can change the way text hooks look, it can be a question". First sentence = white on a slanted red strip, the question under it = huge yellow with a black edge, all tilted a little"""
    import re as _re
    S = [x.strip() for x in _re.split(r"(?<=[.!?])\s+", hook) if x.strip()]; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 215
    def fit(t, px, mx):
        f = font(px)
        while d.textbbox((0, 0), t, font=f)[2] > mx and f.size > 40: f = font(f.size - 2)
        return f
    for i, t in enumerate(S[:2]):
        if i == 0 and len(S) > 1:
            f = fit(t, 74, W * .74); b = d.textbbox((0, 0), t, font=f); tw, th = b[2] - b[0], b[3] - b[1]; x = (W - tw) / 2
            d.polygon([(x - 22, y - 20), (x + tw + 46, y - 20), (x + tw + 22, y + th + 22), (x - 46, y + th + 22)], fill=(222, 30, 24, 255)); d.text((x - b[0], y - b[1]), t, font=f, fill=(255, 255, 255, 255)); y += th + 52
        else:
            f = fit(t, 104, W * .86); b = d.textbbox((0, 0), t, font=f, stroke_width=12); d.text(((W - (b[2] - b[0])) / 2 - b[0], y - b[1]), t, font=f, fill=(255, 212, 0, 255), stroke_width=12, stroke_fill=(8, 10, 16, 255)); y += b[3] - b[1] + 20
    return im.rotate(2.2, resample=Image.BICUBIC, center=(W / 2, 320))
def hook_layer(story):
    """Dec 15 owner: the hook on top like the viral TruLoader skits: a small yellow label + up to 3 white boxes with dark text"""
    global _HOOK
    if _HOOK is not None: return _HOOK or None
    try: sj = json.load(open(os.path.join(story, "script.json"), encoding="utf-8"))
    except Exception: sj = {}
    hook = (sj.get("hook") or "").upper().strip(); label = (sj.get("label") or "").upper().strip()
    if not hook: _HOOK = False; return None
    if sj.get("hook_style") == "alarm": _HOOK = _hook_alarm(hook); return _HOOK
    rows = []
    for w_ in hook.split():
        if rows and len(rows[-1] + " " + w_) <= 17: rows[-1] += " " + w_
        else: rows.append(w_)
    rows = rows[:4]     # Dec 18: 3 rows cut the last word of 8-word hooks ("...CHANGED THE" lost "WORLD")
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = 250
    if label:
        fl = font(38); bb = d.textbbox((0, 0), label, font=fl, stroke_width=6)
        d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), label, font=fl, fill=(253, 201, 2, 255), stroke_width=6, stroke_fill=(11, 18, 32, 255))
        y += 58
    fr_ = font(60)
    for r in rows:
        bb = d.textbbox((0, 0), r, font=fr_); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        while tw > W * 0.86 and fr_.size > 44: fr_ = font(fr_.size - 4); bb = d.textbbox((0, 0), r, font=fr_); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x0 = (W - tw) / 2
        d.rectangle((x0 - 16, y - 12, x0 + tw + 16, y + th + 14), fill=(255, 255, 255, 242))
        d.text((x0 - bb[0], y - bb[1]), r, font=fr_, fill=(11, 18, 32, 255))
        y += th + 36
    _HOOK = im
    return im


def render_caption(text, scale):
    text = text.upper()   # Dec 15 owner: same captions as the viral TruLoader skits (big caps, thick outline)
    key = (text, round(scale, 2))
    if key in _cache: return _cache[key]
    ft = font(int(CAP_PX * scale))
    pad = 40
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = tmp.textbbox((0, 0), text, font=ft, stroke_width=int(STROKE * scale))
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    while tw > W * 0.86 and ft.size > 40:
        ft = font(ft.size - 4); bb = tmp.textbbox((0, 0), text, font=ft, stroke_width=int(STROKE * scale)); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    im = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # a soft drop shadow, then the outlined white word
    d.text((pad - bb[0] + 3, pad - bb[1] + 5), text, font=ft, fill=(0, 0, 0, 110), stroke_width=int(STROKE * scale), stroke_fill=(0, 0, 0, 110))
    d.text((pad - bb[0], pad - bb[1]), text, font=ft, fill=(255, 255, 255, 255), stroke_width=int(STROKE * scale), stroke_fill=(10, 10, 12, 255))
    _cache[key] = im
    return im


def glow(im, k=1.0):
    """Dec 15 owner (glowing medieval stick Shorts): a warm dreamy bloom + richer colour on top of the grade"""
    if k <= 0: return im
    from PIL import ImageEnhance
    a = np.asarray(im, dtype=np.float32) / 255.0
    lum = a.mean(axis=2, keepdims=True)
    hi = np.clip((lum - 0.55) / 0.45, 0, 1) * a
    w, h = im.size
    small = Image.fromarray((hi * 255).astype(np.uint8)).resize((w // 8, h // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(14))
    bloom = np.asarray(small.resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0
    a = 1 - (1 - a) * (1 - bloom * 0.55 * k)                      # screen-blend the bloom
    a = a * np.array([1.0 + 0.05 * k, 1.0 + 0.015 * k, 1.0 - 0.04 * k])   # warm
    im = Image.fromarray(np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8))
    return ImageEnhance.Color(im).enhance(1 + 0.22 * k)


def grade(im, k=1.0):
    """the v2 finish grade (what the top channels do in the compositor): soft bloom on highlights, warm highlights and cool violet
    shadows, +10% saturation, a gentle S contrast and a 12% vignette. k scales all of it (0 = off)."""
    a = np.asarray(im, dtype=np.float32) / 255.0
    h, w, _ = a.shape
    L = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    lum = a @ L
    hi = np.clip((lum - 0.72) / 0.28, 0, 1)[..., None] * a
    small = Image.fromarray((hi * 255).astype(np.uint8)).resize((w // 6, h // 6), Image.BILINEAR).filter(ImageFilter.GaussianBlur(9))
    bloom = np.asarray(small.resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0
    a = a + 0.22 * k * bloom * (1 - a)
    l3 = lum[..., None]
    sh = np.clip(1 - l3 / 0.45, 0, 1); hl = np.clip((l3 - 0.55) / 0.45, 0, 1)
    a = a + k * (sh * np.array([0.010, -0.004, 0.030], dtype=np.float32) + hl * np.array([0.028, 0.010, -0.022], dtype=np.float32))
    l2 = (a @ L)[..., None]
    a = np.clip(l2 + (a - l2) * (1 + 0.10 * k), 0, 1)
    a = a + 0.22 * k * (a * a * (3 - 2 * a) - a)
    a = a * _vignette(h, w, k)[..., None]
    return Image.fromarray(np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8))


_REAL_VIG = None
def real_grade(im, k=1.0):
    """Dec 28 (rk_real stories): film grade: gentle S-curve, warm highlights, cool shadows, a little saturation, soft vignette, fine grain"""
    global _REAL_VIG
    a = np.asarray(im, dtype=np.float32) / 255
    a = a + k * 0.16 * (a * a * (3 - 2 * a) - a)
    lum = (a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32))[..., None]
    a = lum + (a - lum) * (1 + 0.12 * k)
    sh, hi = (1 - lum) ** 2, lum ** 2
    a = a + k * (sh * np.array([-0.018, 0.002, 0.020], dtype=np.float32) + hi * np.array([0.022, 0.006, -0.022], dtype=np.float32))
    if _REAL_VIG is None:
        y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; _REAL_VIG = (np.clip((x * x + y * y) / 2, 0, 1) ** 1.5).astype(np.float32)[..., None]
    a = a * (1 - 0.20 * k * _REAL_VIG)
    g = np.random.default_rng(int(lum[::97, ::89].sum() * 1000) % 2 ** 32).normal(0, 0.005 * k, a.shape[:2]).astype(np.float32)[..., None]
    return Image.fromarray((np.clip(a + g, 0, 1) * 255 + 0.5).astype(np.uint8))


def ricks_glow(im, k=1.0):
    """Owner Dec 17 ("the glow has a specific premium high quality"): the Rick's Clips glow, exactly the kit's recipe
    (StyleRicksClipskit docs/01 §5): curves 0/0 0.5/0 1/1 (only the upper half of the tones), gaussian blur sigma 20 px at
    1080x1920, screen-blended at 0.4 opacity. Highlights get a soft premium halo; mid-tones and shadows stay clean."""
    if k <= 0: return im
    a = np.asarray(im, dtype=np.float32) / 255.0
    hi = np.clip((a - 0.5) / 0.5, 0, 1)
    w, h = im.size
    sig = 20.0 * h / 1920.0
    # blur at quarter size for speed (sigma scales with it)
    small = Image.fromarray((hi * 255 + 0.5).astype(np.uint8)).resize((w // 4, h // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(sig / 4))
    g = np.asarray(small.resize((w, h), Image.BICUBIC), dtype=np.float32) / 255.0
    op = 0.4 * k
    a = a + (1 - (1 - a) * (1 - g) - a) * op
    return Image.fromarray(np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8))


def ricks_grade(im, k=1.0):
    """Rick's Clips grade: no vignette, no grain, no warm cast (P119-P123); bright, saturated, contrast-led (P114):
    whites reach 1.0, a gentle S curve, +12 % saturation."""
    a = np.asarray(im, dtype=np.float32) / 255.0
    L = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    lum = a @ L
    # fixed (not per-frame) exposure so light still changes inside a shot like theirs (luma IQR 6-13); brighter mids
    # (their mean luma 107) and a stronger S for contrast p95-p05 ~171
    a = np.clip(a * float(os.environ.get("RICKS_GAIN", "1.25")), 0, 1) ** float(os.environ.get("RICKS_GAMMA", "0.7"))
    a = a + float(os.environ.get("RICKS_S", "1.0")) * k * (a * a * (3 - 2 * a) - a)   # p2 measured 142 at 0.32
    l2 = (a @ L)[..., None]
    a = np.clip(l2 + (a - l2) * (1 + 0.12 * k), 0, 1)
    out = Image.fromarray(np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8))
    return out.filter(ImageFilter.UnsharpMask(radius=1.2, percent=int(115 * k), threshold=2))   # their pictures are crisp


_VIG = {}


def _vignette(h, w, k):
    if (h, w, k) not in _VIG:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r2 = ((xx - w / 2) / (w / 2)) ** 2 * 0.6 + ((yy - h / 2) / (h / 2)) ** 2 * 0.4
        _VIG[(h, w, k)] = 1 - 0.12 * k * np.clip(r2, 0, 1.4)
    return _VIG[(h, w, k)]


def dissolve_plan(story):
    """frame number -> (handle frame path, its weight). Over a dissolve of n frames around edit frame E the incoming shot's
    weight rises (k + 0.5) / n: before E the main frame is the outgoing shot and the handle the incoming one, from E on
    the main frame is the incoming shot and the handle the outgoing one."""
    ep = os.path.join(story, "edit.json"); hd = os.path.join(story, opt("--frames-dir", "frames") + "_h")       # v3c: --frames-dir NAME reads STORY/NAME and STORY/NAME_h
    if not os.path.exists(ep): return {}
    edits = json.load(open(ep, encoding="utf-8")).get("edits", [])
    plan, missing = {}, 0
    for e in edits:
        if e.get("kind") != "dissolve": continue
        n = e["frames"]; E = e["edit"]; pre = n // 2
        rows = {}
        for k in range(n):
            f = E - pre + k
            hp = os.path.join(hd, f"{f:04d}.jpg")
            if not os.path.exists(hp): rows = None; break
            w_in = (k + 0.5) / n
            rows[f] = (hp, w_in if f < E else 1 - w_in)
        if rows is None:
            missing += 1; continue
        plan.update(rows)
    nd = sum(1 for e in edits if e.get("kind") == "dissolve")
    print(f"dissolves: {nd - missing} of {nd} cross-faded" + (f" ({missing} without handle frames: hard cuts there)" if missing else ""))
    return plan



# ------------------------------------------------------------------ Dec 27 owner: on-screen text boxes + sound design
def _sj(story):
    try: return json.load(open(os.path.join(story, "script.json"), encoding="utf-8"))
    except Exception: return {}


def word_time(timing, word, line=None, k=1, end=False):
    """the start (or end) of the k-th time `word` is said (inside script line `line` if given)"""
    norm = lambda x: re.sub(r"[^a-z0-9/:$%.+-]", "", x.lower()).strip(".")
    want = norm(str(word)); n = 0
    lines = [timing["lines"][line]] if line is not None else timing["lines"]
    for ln in lines:
        for w in ln["words"]:
            if norm(w["w"]) == want:
                n += 1
                if n == k: return w["e"] if end else w["s"]
    return None


COL = {"yellow": ((253, 201, 2), (11, 18, 32)), "white": ((255, 255, 255), (11, 18, 32)), "red": ((226, 48, 40), (255, 255, 255)),
       "green": ((40, 190, 90), (255, 255, 255)), "blue": ((23, 105, 255), (255, 255, 255)), "dark": ((11, 18, 32), (253, 201, 2))}


def callout_img(text, color="yellow", px=92):
    """one bold text box (the viral-skit look): solid box, dark heavy text, 2 rows, 3 for a long summary: words are never dropped"""
    bg, fg = COL.get(color, COL["yellow"])
    rows = []
    for w_ in str(text).upper().split():
        if rows and len(rows[-1] + " " + w_) <= 16: rows[-1] += " " + w_
        else: rows.append(w_)
    if len(rows) > 3: print('callout too long, shorten it:', text)
    rows = rows[:4]; ft = font(px); d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while max(d0.textbbox((0, 0), r, font=ft)[2] for r in rows) > W * 0.84 and ft.size > 48: ft = font(ft.size - 4)
    bbs = [d0.textbbox((0, 0), r, font=ft) for r in rows]
    tw = max(b[2] - b[0] for b in bbs); th = max(b[3] - b[1] for b in bbs); gap = int(th * 0.35)
    bw, bh = tw + 56, len(rows) * th + (len(rows) - 1) * gap + 44
    im = Image.new("RGBA", (bw + 16, bh + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 12, bw + 10, bh + 12), radius=18, fill=(0, 0, 0, 110))         # soft drop shadow
    d.rounded_rectangle((4, 4, bw + 4, bh + 4), radius=18, fill=bg + (250,))
    y = 26
    for r, b in zip(rows, bbs):
        d.text((4 + (bw - (b[2] - b[0])) / 2 - b[0], y - b[1]), r, font=ft, fill=fg + (255,)); y += th + gap
    return im


def callouts(story, timing):
    """script.json "callouts": [{"word": "forty", "line": 3, "text": "20/40 EACH EYE", "dur": 1.8, "color": "yellow", "y": 0.2}]
    -> [(t0, t1, image, y_px)]. A box pops in on its word, holds, fades. y = centre as a fraction of the height (default 0.19,
    under the hook area; while the hook is up it drops to 0.40)."""
    out = []
    try: _e = json.load(open(os.path.join(story, "edit.json"))); cuts = [float(e["t"]) for e in _e.get("edits", [])] + [float(x) for x in _e.get("stops", [])]   # stops = one-take travels
    except Exception: cuts = []
    for c in _sj(story).get("callouts") or []:
        t0 = c.get("t")
        if t0 is None: t0 = word_time(timing, c.get("word", ""), c.get("line"), c.get("k", 1))
        if t0 is None: print("callout word not found, skipped:", c); continue
        t0 = max(0.0, float(t0) - 0.05); t1 = t0 + float(c.get("dur", 1.8))
        for e in cuts:  # Dec 30: a text box never hangs over into the next place
            if t0 + 0.6 < e < t1 + 0.15: t1 = e - 0.15
        out.append((t0, t1, callout_img(c.get("text", ""), c.get("color", "yellow"), int(c.get("px", 92))), c.get("y")))
    out.sort(key=lambda c: c[0])                                   # Dec 29: never two boxes on screen at once (tl-nyc53 stacked two)
    return [(t0, min(t1, out[i + 1][0] - 0.02) if i + 1 < len(out) else t1, im, y) for i, (t0, t1, im, y) in enumerate(out)]


def _at(timing, a):
    """[line, word or null, seconds after] -> time"""
    l = timing["lines"][a[0]]; t = l["words"][0]["s"] if len(a) < 2 or not a[1] else word_time(timing, a[1], a[0], 1)
    return float(t) + (a[2] if len(a) > 2 else 0)
QZ = {"orange": (255, 122, 26), "blue": (33, 183, 255), "yellow": (255, 194, 26)}
def _qrow(k, text, col, verdict=None, px=60):
    """one answer card: coloured letter disc + white box; verdict False = red with an X, True = green with a check"""
    ft = font(px); d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10))); tw = d0.textbbox((0, 0), text, font=ft)[2]
    if tw > W * .86 - px * 3.9 and px > 36: return _qrow(k, text, col, verdict, px - 2)
    h = int(px * 1.72); mk = h if verdict is not None else 0
    w = h + 14 + tw + 34 + mk; im = Image.new("RGBA", (w + 12, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bg, fg = ((255, 255, 255), (11, 18, 32)) if verdict is None else ((222, 44, 36), (255, 255, 255)) if not verdict else ((24, 158, 72), (255, 255, 255))
    d.rounded_rectangle((6, 8, w + 8, h + 10), radius=h // 2, fill=(0, 0, 0, 110)); d.rounded_rectangle((3, 3, w + 3, h + 3), radius=h // 2, fill=bg + (250,))
    d.ellipse((8, 8, h - 2, h - 2), fill=col + (255,), outline=(11, 18, 32, 255), width=5)
    d.text((3 + h / 2, 3 + h / 2), k, font=font(int(px * 1.05)), fill=(11, 18, 32, 255), anchor="mm"); d.text((h + 12, 3 + h / 2), text, font=ft, fill=fg + (255,), anchor="lm")
    if verdict is not None:
        x, y, r = w - h / 2 - 2, 3 + h / 2, h * .24
        for a in ([((-1, -1), (1, 1)), ((-1, 1), (1, -1))] if not verdict else [((-1, .1), (-.25, .8)), ((-.25, .8), (1.1, -.8))]): d.line([(x + a[0][0] * r, y + a[0][1] * r), (x + a[1][0] * r, y + a[1][1] * r)], fill=(255, 255, 255, 255), width=13)
    return im
def _qtimer(u, n):
    """the countdown: a ring that empties and the seconds left"""
    S_ = 250; k = 2; im = Image.new("RGBA", (S_ * k, S_ * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); left = max(0.0, n - u); num = max(1, int(np.ceil(left - 1e-6))); hot = num <= 2
    d.ellipse((6, 6, S_ * k - 6, S_ * k - 6), fill=(11, 18, 32, 235)); d.arc((26, 26, S_ * k - 26, S_ * k - 26), -90, -90 + 360 * left / n, fill=(226, 48, 40, 255) if hot else (253, 201, 2, 255), width=44)
    f = left - int(left); d.text((S_ * k / 2, S_ * k / 2 + 6), str(num), font=font(int(250 * (1 + .18 * max(0, (f - .8) / .2)))), fill=(255, 255, 255, 255), anchor="mm"); return im.resize((S_, S_), Image.LANCZOS)
def quiz(story, timing):
    """Jan 1 owner: a quiz people can pause. script.json "quiz": {"options": [{"k","text","color","at":[line,word,+s]}], "timer": {"at":[..], "n": 5}, "end": [..],
    "tries": [{"k", "at":[..], "verdict":[..], "ok": false, "end":[..]}]} -> draw(im, t): cards on top, a countdown, then one card per try that turns red or green"""
    q = _sj(story).get("quiz")
    if not q: return None
    px = 60
    while px > 36 and max(ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), o["text"], font=font(px))[2] for o in q["options"]) > W * .86 - px * 3.9: px -= 2      # every card the same size
    O = [(o, _at(timing, o["at"]), _qrow(o["k"], o["text"], QZ[o["color"]], px=px)) for o in q["options"]]; end = _at(timing, q["end"]); t0, n = _at(timing, q["timer"]["at"]), q["timer"]["n"]; tp = q["timer"].get("xy") or [1 - 155 / W, .372]; by = {o["k"]: o for o in q["options"]}
    X = [(_at(timing, r["at"]), _at(timing, r["verdict"]), _at(timing, r["end"]) if r.get("end") else 1e9, _qrow(r["k"], by[r["k"]]["text"], QZ[by[r["k"]]["color"]]), _qrow(r["k"], by[r["k"]]["text"], QZ[by[r["k"]]["color"]], bool(r["ok"]))) for r in q["tries"]]
    def put_(im, c, x, y, sc=1.0, mid=False):
        if sc != 1.0: c = c.resize((max(1, int(c.width * sc)), max(1, int(c.height * sc))), Image.BILINEAR)
        im.paste(c, (int(x - (c.width / 2 if mid else 0)), int(y - c.height / 2)), c)
    back = lambda u: 1.0 if u >= 1 else .5 + .62 * min(1, u / .6) - .12 * max(0, (u - .6) / .4)
    def draw(im, t):
        if t < end:
            for i, (o, a, c) in enumerate(O):
                if t >= a: put_(im, c, 60, H * (.118 + .058 * i), back((t - a) / .18))
            if t0 <= t < t0 + n: put_(im, _qtimer(t - t0, n), tp[0] * W, tp[1] * H, 1.0, True)
        for a, v, e, c0, c1 in X:
            if a <= t < e: put_(im, c1 if t >= v else c0, W / 2, H * .125, back((t - (v if t >= v else a)) / .18), True)
    draw.times = dict(options=[o[1] for o in O], timer=(t0, t0 + n), end=end, tries=[x[:3] for x in X]); return draw

def _icon(kind, S=420):
    """a player button: pause bars, or two rewind triangles with the word under them"""
    k = 2; n = S * k; im = Image.new("RGBA", (n, int(n * (1.30 if kind == "rewind" else 1))), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = (255, 255, 255, 255)
    d.ellipse((8, 8, n - 8, n - 8), fill=(11, 18, 32, 190), outline=w, width=int(n * .035))
    if kind == "pause":
        for x in (.36, .64): d.rounded_rectangle((n * (x - .075), n * .27, n * (x + .075), n * .73), radius=int(n * .025), fill=w)
    else:
        for x in (.20, .47): d.polygon([(n * x, n * .5), (n * (x + .27), n * .28), (n * (x + .27), n * .72)], fill=w)
        d.text((n / 2, n * 1.15), "REWIND", font=font(int(n * .19)), fill=w, stroke_width=int(n * .022), stroke_fill=(11, 18, 32, 255), anchor="mm")
    return im.resize((S, im.height // k), Image.LANCZOS)
def marks(story, timing):
    """Jan 2 2027 owner: "a pause button appears". script.json "marks": [{"icon": "pause"|"rewind", "at": [line, word, +s], "dur": 1.2, "gray": .7, "y": .45}]: the button pops in, the picture under it goes gray while the scene stands still"""
    M = [(_at(timing, m["at"]), m.get("dur", 1.0), _icon(m["icon"], int(m.get("size", 420))), m.get("gray", 0), m.get("y", .45), m["icon"], m.get("x", .5), m.get("pop", True), m.get("keep")) for m in _sj(story).get("marks") or []]
    def draw(im, t):
        for a, d, ic, g, y, kind, x, pop, keep in M:
            if not a <= t < a + d: continue
            u = t - a; out = min(1.0, (a + d - t) / .15)
            if g: im.paste(Image.blend(im, im.convert("L").convert("RGB"), g * (1 if keep else out)))
            sc = (1.45 - .45 * min(1, u / .10)) if kind == "pause" and pop else 1 if kind == "pause" else 1 + .05 * np.sin(u * 22); c = ic if abs(sc - 1) < .004 else ic.resize((int(ic.width * sc), int(ic.height * sc)), Image.BILINEAR)
            if out < 1: c = Image.fromarray((np.asarray(c).astype(np.float32) * [1, 1, 1, out]).astype(np.uint8))
            im.paste(c, (int(W * x - c.width / 2), int(H * y - c.height / 2)), c)
    return draw if M else None


SR = 48000
def _env(n, a=0.01, r=0.3):
    t = np.linspace(0, 1, n); e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4) * 3); return e
def _whoosh(d=0.42, seed=1):
    rng = np.random.default_rng(seed); n = int(SR * d); x = rng.standard_normal(n)
    cut = 0.02 + 0.25 * np.sin(np.linspace(0, np.pi, n)) ** 2     # a one-pole low-pass that opens then closes = the swish
    y = np.zeros(n); acc = 0.0
    for i in range(n): acc += cut[i] * (x[i] - acc); y[i] = acc
    y *= np.sin(np.linspace(0, np.pi, n)) ** 2
    return y / (np.abs(y).max() + 1e-9)
def _tone(f0, f1, d, decay, harm=()):
    n = int(SR * d); t = np.arange(n) / SR; f = np.linspace(f0, f1, n); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + sum(a * np.sin(ph * m) for m, a in harm)
    y *= np.exp(-t / decay) * np.minimum(1, t / 0.003)
    return y / (np.abs(y).max() + 1e-9)
def _crash(d=1.9, seed=9):
    """a heavy metal crash: a low boom, a noise slam, ringing sheet metal, then glass and bits"""
    r = np.random.default_rng(seed); n = int(SR * d); t = np.arange(n) / SR; x = r.standard_normal(n)
    lp = np.convolve(x, np.ones(40) / 40, "same"); y = 2.6 * np.sin(2 * np.pi * (62 - 14 * t) * t) * np.exp(-t / 0.22) + 3.2 * lp * np.exp(-t / 0.20) + 0.8 * x * np.exp(-t / 0.07)
    for f in (212, 347, 529, 811, 1290, 1873): y += 0.16 * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t / r.uniform(0.12, 0.4))
    for _ in range(46):
        a = r.uniform(0.12, 1.5); i = int(a * SR); m = min(n - i, int(0.09 * SR)); tt = np.arange(m) / SR
        y[i:i + m] += r.uniform(0.05, 0.30) * np.exp(-(a / 0.8)) * np.sin(2 * np.pi * r.uniform(2400, 6800) * tt) * np.exp(-tt / 0.018)
    y *= np.minimum(1, t / 0.002); return y / np.abs(y).max()
def _skid(d=2.7, seed=4):
    """locked truck tyres: a wavering squeal over road roar"""
    r = np.random.default_rng(seed); n = int(SR * d); t = np.arange(n) / SR; w = np.convolve(r.standard_normal(n), np.ones(2400) / 2400, "same") * 40
    ph = 2 * np.pi * np.cumsum(760 - 60 * t + 45 * w) / SR; y = np.sin(ph) + 0.6 * np.sin(1.52 * ph) + 0.35 * np.sin(2.03 * ph)
    y = np.tanh(1.5 * y) * 0.5 + 0.9 * np.convolve(r.standard_normal(n), np.ones(14) / 14, "same"); y *= np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.1); return y / np.abs(y).max()
def _roar(d=2.4, seed=5):
    r = np.random.default_rng(seed); n = int(SR * d); t = np.arange(n) / SR; y = 3 * np.convolve(r.standard_normal(n), np.ones(90) / 90, "same") + 0.5 * np.sign(np.sin(2 * np.pi * 47 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t))
    y *= np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.5); return y / np.abs(y).max()
SFX = {"crash": (lambda: _crash(), 0.62), "skid": (lambda: _skid(), 0.13), "engine": (lambda: _roar(), 0.12), "whoosh": (lambda: _whoosh(), 0.16), "pop": (lambda: _tone(700, 1500, 0.11, 0.03), 0.17),
       "thump": (lambda: _tone(90, 42, 0.45, 0.12, ((2, 0.3),)), 0.42), "ding": (lambda: _tone(1320, 1320, 0.9, 0.25, ((1.5, 0.35), (2, 0.2))), 0.16),
       "buzz": (lambda: np.sign(np.sin(2 * np.pi * 110 * np.arange(int(SR * 0.32)) / SR)) * _env(int(SR * 0.32), 0.005, 0.5) * 0.6, 0.12),
       "tick": (lambda: _tone(2400, 2400, 0.04, 0.008), 0.12)}


def sfx_track(story, timing, dur, cos, hook_t):
    """Dec 27 owner: sound design. A whoosh just before each camera cut (edit.json), a thump when the hook box lands, a pop on
    every callout, plus script.json "sfx": [{"word": "X", "line": 5, "kind": "buzz"|"ding"|"pop"|"whoosh"|"thump"|"tick"}].
    script.json "sfx": false or STUDIO_SFX=0 turns it off. All synthesized here (free, no files)."""
    sj = _sj(story)
    if sj.get("sfx") is False or os.environ.get("STUDIO_SFX") == "0": return None
    ev = []
    try:
        _e = json.load(open(os.path.join(story, "edit.json")))
        for t in [float(e["t"]) for e in _e.get("edits", [])] + [float(x) for x in _e.get("stops", [])]: ev.append((t - 0.22, "whoosh"))
    except Exception: pass
    if hook_t is not None: ev.append((hook_t, "thump"))
    for t0, _, _, _ in cos: ev.append((t0, "pop"))
    for x in (sj.get("sfx") if isinstance(sj.get("sfx"), list) else []):
        t = x.get("t")
        if t is None: t = word_time(timing, x.get("word", ""), x.get("line"), x.get("k", 1))
        if t is not None: ev.append((float(t), x.get("kind", "pop")))
    # Dec 30 owner: "sound effects for everything" -> the native scene writes cues.json, one sound for every action (kit/sfx_cartoon.py)
    cues = []
    try: cues = [c for c in json.load(open(os.path.join(story, "cues.json"))) if 0 <= c["t"] < dur]
    except Exception: pass
    if not ev and not cues: return None
    n = int(SR * (dur + 1)); mix = np.zeros(n); cache = {}; last = {}
    for t, kind in sorted(ev):
        if kind not in SFX or t < 0 or t >= dur: continue
        if t - last.get(kind, -9) < 0.5: continue                 # never stack the same sound
        last[kind] = t
        if kind not in cache: cache[kind] = SFX[kind][0]() * SFX[kind][1]
        b = cache[kind]; i = int(t * SR); j = min(n, i + len(b)); mix[i:j] += b[:j - i]
    if cues:
        import sfx_cartoon as sc
        lc = {}
        for c in cues:
            k, t = c["k"], float(c["t"])
            if t - lc.get(k, -9) < 0.09: continue
            if k.startswith("v_"):                              # a character's own voice (kit/vox): full in a pause, tucked under the narrator while words are spoken
                f = os.path.join(HERE_VOX, k[2:] + ".wav")
                if not os.path.exists(f): print("no voice for cue", k); continue
                import wave as _w
                with _w.open(f) as wf: b = np.frombuffer(wf.readframes(wf.getnframes()), "<i2") / 32768.0
                tt = t + np.arange(len(b)) / SR; talk = np.zeros(len(b))
                for l in timing["lines"]:
                    for w in l["words"]: talk[(tt > w["s"] - .05) & (tt < w["e"] + .05)] = 1
                m = 2880; talk = np.convolve(np.pad(talk, m, "edge"), np.ones(m) / m, "same")[m:-m]; b = b * (.42 - .27 * talk)
            elif k in sc.K: b = sc.make(k, c.get("d"))
            elif k in SFX: b = SFX[k][0]() * SFX[k][1]
            else: print("no sound for cue", k); continue
            lc[k] = t; b = b * float(c.get("v", 1)); i = int(t * SR); j = min(n, i + len(b)); mix[i:j] += b[:j - i]
        mix = 0.5 * np.tanh(mix / 0.5)                      # many sounds at once: round the peaks off instead of turning everything down
    pk = np.abs(mix).max()
    if pk > 0.5: mix *= 0.5 / pk
    path = os.path.join(story, "sfx.wav")
    import wave
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype("<i2").tobytes())
    print(f"sound design: {len(ev)} cues + {len(cues)} action sounds -> sfx.wav")
    return path

HERE_VOX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vox")
def main():
    timing = json.load(open(os.path.join(story, "timing.json"), encoding="utf-8"))
    frames = sorted(glob.glob(os.path.join(story, opt("--frames-dir", "frames"), "*.jpg")))
    if not frames: sys.exit("no frames in story/frames: render first")
    n = len(frames)
    # Dec 29 (owner: "cut the last part out and redo it"): --tail F --base old.mp4 -> only frames F..end were rendered again
    # (F = file number of a hard cut); everything before is copied from the finished video, the sound is mixed new.
    tail = int(opt("--tail", 0)); off = 0; T0 = 0
    if tail:
        base = opt("--base"); off = tail - 1; n = json.load(open(os.path.join(story, "edit.json")))["frames"]
        frames = [f for f in frames if int(os.path.splitext(os.path.basename(f))[0]) >= tail]
        if len(frames) != n - off: sys.exit(f"tail: {len(frames)} frames, expected {n - off}")
        inf = subprocess.run([FF, "-hide_banner", "-skip_frame", "nokey", "-i", base, "-an", "-vf", "showinfo", "-fps_mode", "passthrough", "-f", "null", "-"], capture_output=True, text=True).stderr
        ks = [round(float(x) * FPS) for x in re.findall(r"pts_time:([\d.]+)", inf)]
        T0 = max(k for k in ks if k <= off)       # last keyframe at or before the cut: the copied part ends there
        print(f"tail: copying frames 0-{T0 - 1}, re-encoding {T0}-{off - 1} from the old video, {n - off} new frames")
    caps = [] if "--no-captions" in argv else chunks(caption_words(timing))
    json.dump(caps, open(os.path.join(story, "captions.json"), "w", encoding="utf-8"), indent=0)
    out = os.path.join(story, opt("--out", "final.mp4"))
    music = next(iter(sorted(glob.glob(os.path.join(story, "music.*")))), None)
    mdb = float(opt("--music-db", "-18"))
    dur = n / FPS
    cmd = [FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", os.path.join(story, "voice.wav")]
    # the Kokoro voice peaks near 0 dBTP at about -20 LUFS, so a one-pass loudnorm stops short of -14 at its peak ceiling:
    # a peak limiter, a measuring pass, then a linear second pass that lands on -14
    sj = _sj(story)
    rk_story = False
    try: rk_story = json.load(open(os.path.join(story, "edit.json"))).get("engine") == "rk"
    except Exception: pass
    # Dec 27 owner (idea 6): the 3D shot owns the first second; the hook box lands at ~1 s with a thump, then fades
    HK_S = float(sj.get("hook_start", os.environ.get("STUDIO_HOOK_START", "0.9" if rk_story else "0")))
    HK_T = float(sj.get("hook_end", os.environ.get("STUDIO_HOOK_S", "3.6" if HK_S > 0 else "3.2")))
    if sj.get("hook") and HK_T - HK_S < 2.0: print(f"WARNING: hook text on screen for only {HK_T - HK_S:.2f} s; owner (Jan 1) wants about 2.75 s")
    cos = callouts(story, timing); qz = quiz(story, timing); mk = marks(story, timing)
    cap_y = float(_sj(story).get("cap_y") or CAP_Y)        # Dec 30: script.json "cap_y" moves the captions (native 2.5D scenes keep the ground free at 0.765)
    sfx = sfx_track(story, timing, dur, cos, HK_S if hook_layer(story) is not None and HK_S > 0 else None)
    def chain(v, m, tail, x=None):
        lim = "alimiter=limit=0.3:attack=2:release=50:level=disabled"
        ins = [f"[{v}:a]"]; pre = ""
        if music:
            pre += f"[{m}:a]volume={mdb}dB,afade=t=out:st={max(0, dur - 1.5):.2f}:d=1.5,atrim=0:{dur:.3f}[m];"; ins.append("[m]")
        if x is not None:
            pre += f"[{x}:a]atrim=0:{dur:.3f}[x];"; ins.append("[x]")
        if len(ins) == 1: return f"[{v}:a]{lim},{tail}"
        return pre + "".join(ins) + f"amix=inputs={len(ins)}:duration=first:normalize=0,{lim},{tail}"
    ln = "loudnorm=I=-14:TP=-1.5:LRA=11"
    mcmd = [FF, "-hide_banner", "-nostats", "-i", os.path.join(story, "voice.wav")] + (["-stream_loop", "-1", "-i", music] if music else [])
    if sfx: mcmd += ["-i", sfx]
    mcmd += ["-filter_complex", chain(0, 1, ln + ":print_format=json", (2 if music else 1) if sfx else None), "-t", f"{dur:.3f}", "-f", "null", "-"]
    err = subprocess.run(mcmd, capture_output=True, text=True).stderr
    try:
        js = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
        ln += (f":measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
               f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    except Exception as e:
        print("loudness measuring pass failed, one-pass loudnorm:", e)
    if music:
        cmd += ["-stream_loop", "-1", "-i", music]
    if sfx: cmd += ["-i", sfx]
    af = chain(1, 2, ln + ",aresample=48000[a]", (3 if music else 2) if sfx else None)
    cmd += ["-filter_complex", af, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-maxrate", "24M", "-bufsize", "48M",     # Dec 28: motion blur + grain made 85 Mbit files
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", "-movflags", "+faststart", out]
    if tail:
        vcmd = cmd[:cmd.index("-i") + 2] + ["-an", "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-maxrate", "24M", "-bufsize", "48M", "-pix_fmt", "yuv420p", "-f", "mpegts", os.path.join(story, "tail.ts")]
    blend = dissolve_plan(story) if "--no-dissolves" not in argv else {}
    gk = 0.0 if "--no-grade" in argv else float(opt("--grade", 1.0)); real = False
    try:      # Dec 18: the rk 3D route has its own bloom + raytraced light in the render: no second grade/glow on top
        ej = json.load(open(os.path.join(story, "edit.json"))); real = bool(ej.get("real")) and "--no-grade" not in argv
        if ej.get("engine") == "rk" and "--grade" not in argv: gk = 0.0
    except Exception: pass
    p = subprocess.Popen(vcmd if tail else cmd, stdin=subprocess.PIPE)
    if tail and off > T0:
        old = subprocess.run([FF, "-loglevel", "error", "-i", base, "-vf", f"select=between(n\\,{T0}\\,{off - 1})", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(old) != (off - T0) * W * H * 3: sys.exit("tail: could not read the old frames")
        p.stdin.write(old)
    ci = 0; _prev_pic = None
    for i, fp in enumerate(frames, off):
        t = i / FPS
        try:
            im = Image.open(fp).convert("RGB"); last_ok = im
        except Exception:
            print("bad frame, reusing the previous one:", fp); im = last_ok
        if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
        fnum = int(os.path.splitext(os.path.basename(fp))[0])
        if fnum in blend:
            other, w_other = blend[fnum]
            ob = Image.open(other).convert("RGB")
            if ob.size != (W, H): ob = ob.resize((W, H), Image.LANCZOS)
            a = np.asarray(im, dtype=np.float32); b = np.asarray(ob, dtype=np.float32)
            im = Image.fromarray(np.clip(a * (1 - w_other) + b * w_other + 0.5, 0, 255).astype(np.uint8))
        if real: im = real_grade(im)
        elif gk > 0 and os.environ.get("STUDIO_LOOK") == "ricks": im = ricks_glow(ricks_grade(im, gk), float(os.environ.get("STUDIO_GLOW", "1.0")))
        elif gk > 0: im = glow(grade(im, gk), float(os.environ.get("STUDIO_GLOW", "1.0")))
        if os.environ.get("STUDIO_LOOK") == "ricks":      # Rick's Clips hold ~1 frame in 5 (checker: 19-26 new pictures/s, ours 29)
            if i % 5 == 4 and _prev_pic is not None and fnum not in blend: im = _prev_pic
            _prev_pic = im
        if mk: mk(im, t)
        hk = hook_layer(story)    # Dec 15 owner: the hook covered the video -> only the first ~3 s, then fades
        if hk is not None and HK_S <= t < HK_T + 0.4:
            a_ = 1.0 if t < HK_T else max(0.0, 1 - (t - HK_T) / 0.4)
            hm = hk if a_ >= 1 else Image.fromarray((np.asarray(hk).astype(np.float32) * [1, 1, 1, a_]).astype(np.uint8))
            age = t - HK_S
            if HK_S > 0 and age < 0.14:      # slam in: 112% -> 100%
                sc = 1.12 - 0.12 * age / 0.14; hm = hm.resize((int(W * sc), int(H * sc)), Image.BILINEAR)
                im.paste(hm, (int((W - hm.width) / 2), int(250 - 250 * sc)), hm)
            else:
                jx, jy = (int(11 * np.sin(t * 71)), int(9 * np.sin(t * 93 + 1))) if t < float(sj.get("hook_shake", 0)) else (0, 0)
                im.paste(hm, (jx, jy), hm)
        hook_up = hk is not None and HK_S <= t < HK_T
        for t0, t1, ci_im, cy in cos:        # Dec 27 owner: on-screen text boxes on their words
            if not (t0 <= t < t1 + 0.2): continue
            age = t - t0; a_ = 1.0 if t < t1 else max(0.0, 1 - (t - t1) / 0.2)
            sc = 0.6 + 0.52 * min(1, age / 0.1) - 0.12 * max(0, min(1, (age - 0.1) / 0.08)) if age < 0.18 else 1.0
            c_ = ci_im.resize((max(1, int(ci_im.width * sc)), max(1, int(ci_im.height * sc))), Image.BILINEAR) if sc != 1.0 else ci_im
            if a_ < 1: c_ = Image.fromarray((np.asarray(c_).astype(np.float32) * [1, 1, 1, a_]).astype(np.uint8))
            yc = float(cy) if cy is not None else (0.40 if hook_up else 0.19)
            im.paste(c_, (int(W / 2 - c_.width / 2), int(H * yc - c_.height / 2)), c_)
        if qz: qz(im, t)
        while ci < len(caps) and t >= caps[ci]["e"]: ci += 1
        if ci < len(caps) and caps[ci]["s"] <= t < caps[ci]["e"]:
            age = t - caps[ci]["s"]
            scale = 1.0 + 0.14 * max(0.0, 1 - age / 0.1)
            c = render_caption(caps[ci]["text"], scale)
            im.paste(c, (int(W / 2 - c.width / 2), int(H * cap_y - c.height / 2)), c)
        p.stdin.write(im.tobytes())
        if i % 300 == 0: print(f"frame {i}/{n}", flush=True)
    p.stdin.close(); p.wait()
    if p.returncode != 0: sys.exit("ffmpeg failed")
    if tail:
        hd, aud, lst = (os.path.join(story, x) for x in ("head.ts", "tail_audio.m4a", "tail.txt"))
        run = lambda *a: subprocess.run([FF, "-y", "-loglevel", "error", *a], check=True)
        run("-i", base, "-an", "-c", "copy", "-frames:v", str(T0), "-f", "mpegts", hd)
        ai = cmd[cmd.index("-i") + 2:cmd.index("-map")]       # the same sound inputs and mix as a full finish
        ai[ai.index("-filter_complex") + 1] = chain(0, 1, ln + ",aresample=48000[a]", (2 if music else 1) if sfx else None)
        run(*ai, "-map", "[a]", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", aud)
        open(lst, "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in (hd, os.path.join(story, "tail.ts"))))
        run("-f", "concat", "-safe", "0", "-i", lst, "-i", aud, "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", out)
        got = subprocess.run([FF, "-hide_banner", "-i", out, "-map", "0:v", "-c", "copy", "-f", "null", "-"], capture_output=True, text=True).stderr
        got = int(re.findall(r"frame=\s*(\d+)", got)[-1])
        if got != n: os.remove(out); sys.exit(f"tail: joined video has {got} frames, expected {n}")
    print(f"FINISH DONE: {out} ({dur:.2f} s, {len(caps)} caption chunks{', music: ' + os.path.basename(music) if music else ', voice only'})")


main()
