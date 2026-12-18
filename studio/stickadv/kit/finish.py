"""finish.py STORY : story/frames/*.jpg + story/voice.wav (+ story/music.* if you add one) -> story/final.mp4

- Captions: 1 to 3 words at a time (never more than 14 letters), white heavy rounded font with a thick black outline,
  centred about 70% down the frame, on the spoken word, with a small pop as each chunk lands.
- Sound: the narration. If you put your own free music file in the story folder as music.mp3 / music.wav / music.m4a
  (for example from the YouTube Audio Library or Pixabay Music, both free), it is mixed in quietly under the voice
  (about 18 dB lower, faded out at the end). Nothing is generated in code.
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
def hook_layer(story):
    """Dec 15 owner: the hook on top like the viral TruLoader skits: a small yellow label + up to 3 white boxes with dark text"""
    global _HOOK
    if _HOOK is not None: return _HOOK or None
    try: sj = json.load(open(os.path.join(story, "script.json"), encoding="utf-8"))
    except Exception: sj = {}
    hook = (sj.get("hook") or "").upper().strip(); label = (sj.get("label") or "").upper().strip()
    if not hook: _HOOK = False; return None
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


def main():
    timing = json.load(open(os.path.join(story, "timing.json"), encoding="utf-8"))
    frames = sorted(glob.glob(os.path.join(story, opt("--frames-dir", "frames"), "*.jpg")))
    if not frames: sys.exit("no frames in story/frames: render first")
    n = len(frames)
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
    def chain(v, m, tail):
        lim = "alimiter=limit=0.3:attack=2:release=50:level=disabled"
        if music:
            return (f"[{m}:a]volume={mdb}dB,afade=t=out:st={max(0, dur - 1.5):.2f}:d=1.5,atrim=0:{dur:.3f}[m];"
                    f"[{v}:a][m]amix=inputs=2:duration=first:normalize=0,{lim},{tail}")
        return f"[{v}:a]{lim},{tail}"
    ln = "loudnorm=I=-14:TP=-1.5:LRA=11"
    mcmd = [FF, "-hide_banner", "-nostats", "-i", os.path.join(story, "voice.wav")] + (["-stream_loop", "-1", "-i", music] if music else [])
    mcmd += ["-filter_complex", chain(0, 1, ln + ":print_format=json"), "-t", f"{dur:.3f}", "-f", "null", "-"]
    err = subprocess.run(mcmd, capture_output=True, text=True).stderr
    try:
        js = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
        ln += (f":measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
               f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    except Exception as e:
        print("loudness measuring pass failed, one-pass loudnorm:", e)
    if music:
        cmd += ["-stream_loop", "-1", "-i", music]
    af = chain(1, 2, ln + ",aresample=48000[a]")
    cmd += ["-filter_complex", af, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "12",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", "-movflags", "+faststart", out]
    blend = dissolve_plan(story) if "--no-dissolves" not in argv else {}
    gk = 0.0 if "--no-grade" in argv else float(opt("--grade", 1.0))
    try:      # Dec 18: the rk 3D route has its own bloom + raytraced light in the render: no second grade/glow on top
        if json.load(open(os.path.join(story, "edit.json"))).get("engine") == "rk" and "--grade" not in argv: gk = 0.0
    except Exception: pass
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    ci = 0; _prev_pic = None
    for i, fp in enumerate(frames):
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
        if gk > 0 and os.environ.get("STUDIO_LOOK") == "ricks": im = ricks_glow(ricks_grade(im, gk), float(os.environ.get("STUDIO_GLOW", "1.0")))
        elif gk > 0: im = glow(grade(im, gk), float(os.environ.get("STUDIO_GLOW", "1.0")))
        if os.environ.get("STUDIO_LOOK") == "ricks":      # Rick's Clips hold ~1 frame in 5 (checker: 19-26 new pictures/s, ours 29)
            if i % 5 == 4 and _prev_pic is not None and fnum not in blend: im = _prev_pic
            _prev_pic = im
        hk = hook_layer(story)
        HK_T = float(os.environ.get("STUDIO_HOOK_S", "3.2"))   # Dec 15 owner: the hook covered the video -> only the first ~3 s, then fades
        if hk is not None and t < HK_T + 0.4:
            a_ = 1.0 if t < HK_T else max(0.0, 1 - (t - HK_T) / 0.4)
            hm = hk if a_ >= 1 else Image.fromarray((np.asarray(hk).astype(np.float32) * [1, 1, 1, a_]).astype(np.uint8))
            im.paste(hm, (0, 0), hm)
        while ci < len(caps) and t >= caps[ci]["e"]: ci += 1
        if ci < len(caps) and caps[ci]["s"] <= t < caps[ci]["e"]:
            age = t - caps[ci]["s"]
            scale = 1.0 + 0.14 * max(0.0, 1 - age / 0.1)
            c = render_caption(caps[ci]["text"], scale)
            im.paste(c, (int(W / 2 - c.width / 2), int(H * CAP_Y - c.height / 2)), c)
        p.stdin.write(im.tobytes())
        if i % 300 == 0: print(f"frame {i}/{n}", flush=True)
    p.stdin.close(); p.wait()
    if p.returncode != 0: sys.exit("ffmpeg failed")
    print(f"FINISH DONE: {out} ({dur:.2f} s, {len(caps)} caption chunks{', music: ' + os.path.basename(music) if music else ', voice only'})")


main()
