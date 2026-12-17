"""chars_ricks.py STORY_DIR : draws the cast in the Rick's Clips look (owner Dec 17: "the ricks clips are good but there's still
detail missing"; ported from StyleRicksClipskit characters/rick.js, the LOCKED style matched to Rick's Clips frames).

Same parts and cast.json as kit/chars.py (head.png, face_<expr>_<0|1>.png, body.png, arm.png, leg_l/r.png, meta.json), so
studio.py builds the figures exactly as before. What changes is the drawing:
  - white head slightly wider than tall (#f8f6f2 with a soft shade), THICK near-black brown brush outline (~6 % of the head
    width) that is heavier at the bottom, no nose;
  - big expressive face: tall dark oval eyes / dashes / white rings / half lids / >< ; thick arched brows high on the forehead
    that always show; wide dark D-grin with a white tooth row; heavy frowns;
  - pear-shaped pill body with the clothes painted on (pants band, collar, vest, tie, stripes...), brush outline;
  - chunky dark-brown limbs, small dark round hands, small dark shoe ovals;
  - hats sit ON the crown so the brows show; moustache under the nose spot, beard below the mouth.
Extra cast.json keys: "pants" (bottom colour), "shoes", "outfit_kind" (tee|suit|hoodie|overalls|lab|vest_hi|apron).
Scenes using this cast should set OPTS["art_hands"] = False (the kit's drawn cream hands are not the Ricks look)."""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chars as C

LINE = (46, 33, 29, 255)        # #2e211d brush outline
FC = (43, 31, 28, 255)          # #2b1f1c face / limbs
HEAD = (248, 246, 242, 255)
HEAD_SH = (216, 209, 200, 255)
WHITE = (255, 255, 255, 255)

# proportions (metres, adult height ~1.6 m), from rick.js: head 204x190 units, body 132x225, legs 255 (1 unit = 0.0025 m)
U = 0.0025
C.HEAD_D = 0.51
C.BODY_W, C.BODY_H = 0.34, 0.57
C.LEG_L = 0.52
C.ARM_L = 0.40
LIMB = 15 * U                   # 0.0375 m (chunky)
EXPR = C.EXPR


def mulc(c, k):
    ks = k if isinstance(k, (list, tuple)) else (k, k, k)
    return tuple(max(0, min(255, int(round(c[i] * ks[i])))) for i in range(3)) + (c[3] if len(c) > 3 else 255,)


class RC:
    """draw in rick.js units (head radius 100, y DOWN) onto a chars.Canvas, with (0,0) of the units at metres (x0, y0)"""
    def __init__(self, c, x0=0.0, y0=0.0, s=U):
        self.c, self.x0, self.y0, self.s = c, x0, y0, s

    def m(self, x, y):
        return (self.x0 + x * self.s, self.y0 - y * self.s)

    def px(self, x, y):
        return self.c.p(*self.m(x, y))

    def poly(self, pts, fill):
        self.c.d.polygon([self.px(x, y) for x, y in pts], fill=fill)

    def line(self, pts, w, col=FC, cap=True):
        P = [self.px(x, y) for x, y in pts]
        wp = max(1, int(round(self.c.s(w * self.s))))
        self.c.d.line(P, fill=col, width=wp, joint="curve")
        if cap:
            r = wp / 2
            for x, y in (P[0], P[-1]):
                self.c.d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def ell(self, x, y, rx, ry, fill=None, lw=0, col=LINE):
        a = self.px(x - rx, y - ry); b = self.px(x + rx, y + ry)
        box = [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]
        if fill is not None:
            self.c.d.ellipse(box, fill=fill)
        if lw:
            self.c.d.ellipse(box, outline=col, width=max(1, int(round(self.c.s(lw * self.s)))))

    def soft(self, pts, cx, cy, r, base, sh):
        """radial soft shade (light from the top-left), clipped to pts"""
        im = self.c.im
        P = [self.px(x, y) for x, y in pts]
        xs = [p[0] for p in P]; ys = [p[1] for p in P]
        x0, y0, x1, y1 = int(max(0, min(xs) - 2)), int(max(0, min(ys) - 2)), int(min(im.width, max(xs) + 3)), int(min(im.height, max(ys) + 3))
        if x1 <= x0 or y1 <= y0:
            return
        mask = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in P], fill=255)
        gx, gy = self.px(cx - 0.35 * r, cy - 0.4 * r); R = self.c.s(1.25 * r * self.s)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        t = np.clip(np.hypot(xx - gx, yy - gy) / max(R, 1), 0, 1)
        t = np.clip((t - 0.62) / 0.38, 0, 1)[..., None]
        b = np.array(base[:3], float); s_ = np.array(sh[:3], float)
        rgb = b * (1 - t) + s_ * t
        tile = Image.fromarray(np.dstack([rgb, np.full(t.shape, 255.0)]).astype("uint8"), "RGBA")
        im.paste(tile, (x0, y0), mask)

    def ink_ring(self, pts, w0=7, k=0.6, ang=math.pi * 0.5, col=LINE):
        """the brush outline: thicker where the outward normal points along ang (default: down = heavier at the bottom)"""
        n = len(pts); cx = sum(p[0] for p in pts) / n; cy = sum(p[1] for p in pts) / n
        out, inn = [], []
        for i, q in enumerate(pts):
            a = pts[(i - 1) % n]; b = pts[(i + 1) % n]
            nx, ny = b[1] - a[1], a[0] - b[0]; l = math.hypot(nx, ny) or 1; nx /= l; ny /= l
            # make the normal point outward
            if (q[0] - cx) * nx + (q[1] - cy) * ny < 0: nx, ny = -nx, -ny
            h = 0.5 * w0 * (1 + k * math.cos(math.atan2(q[1] - cy, q[0] - cx) - ang)) * (1 + 0.08 * math.sin(i * 1.7))
            out.append((q[0] + nx * h, q[1] + ny * h)); inn.append((q[0] - nx * h, q[1] - ny * h))
        for i in range(n):
            j = (i + 1) % n
            self.poly([out[i], out[j], inn[j], inn[i]], col)
        # round joins
        for i in range(n):
            mx, my = (out[i][0] + inn[i][0]) / 2, (out[i][1] + inn[i][1]) / 2
            r = math.hypot(out[i][0] - inn[i][0], out[i][1] - inn[i][1]) / 2
            self.ell(mx, my, r, r, fill=col)

    def shape(self, pts, fill, w0=9, k=0.3, ang=math.pi * 0.5, shade=None, cx=None, cy=None, r=None):
        if shade is not None:
            self.poly(pts, fill)
            self.soft(pts, cx, cy, r, fill, shade)
        elif fill is not None:
            self.poly(pts, fill)
        if w0:
            self.ink_ring(pts, w0, k, ang)


def qc(a, c, b, n=14):
    o = []
    for i in range(n + 1):
        t = i / n; s = 1 - t
        o.append((s * s * a[0] + 2 * s * t * c[0] + t * t * b[0], s * s * a[1] + 2 * s * t * c[1] + t * t * b[1]))
    return o


def sup(cx, cy, rx, ry, nT=2.6, nB=2.6, n=64):
    o = []
    for i in range(n):
        t = i / n * math.pi * 2; c, s = math.cos(t), math.sin(t)
        e = 2 / (nT if s < 0 else nB)
        o.append((cx + rx * math.copysign(abs(c) ** e, c), cy + ry * math.copysign(abs(s) ** e, s)))
    return o


# ------------------------------------------------------------------ head, hair, hats (head units: centre (0,0), y down)

def head_canvas(spec):
    return C.Canvas(0.95, 1.05, 0.475, 0.62)     # pivot = head centre


HEADP = sup(0, 0, 102, 95, 2.05, 2.25, 80)


def hat_kind(spec):
    return {"flat_cap": "cap", "police_cap": "police", "hard_hat": "hardhat", "straw_hat": "straw", "top_hat": "tophat",
            "beret": "beanie", "bowler": "bowler", "chef": "chef", "headscarf": "scarf", "helmet": "hardhat", "crown": "crown",
            "tricorn": "bowler", "shako": "tophat"}.get(spec.get("hat") or "none")


def draw_hair_behind(r, spec):
    hs = spec.get("hair", "short"); col = C.hexc(spec.get("hair_color", "#3a2a22"))
    if hat_kind(spec) in ("hardhat", "police", "chef"):
        return
    if hs == "long":
        pts = sup(0, 22, 108, 104, 2.2, 3); r.shape(pts, col, 9, shade=mulc(col, 0.7), cx=0, cy=0, r=120)
    elif hs == "bun":
        r.ell(10, -116, 40, 34, fill=col); r.ell(10, -116, 40, 34, lw=8)
    elif hs == "ponytail":
        pts = sup(112, 30, 30, 60, 2.2, 2.2); r.shape(pts, col, 8, shade=mulc(col, 0.75), cx=112, cy=30, r=60)
    elif hs == "curly":
        for i in range(12):
            a = math.radians(150 + i * 22)
            r.ell(math.cos(a) * 108, -10 + math.sin(a) * 100, 36, 34, fill=col); r.ell(math.cos(a) * 108, -10 + math.sin(a) * 100, 36, 34, lw=3.5)


def draw_hair_front(r, spec):
    hs = spec.get("hair", "short"); col = C.hexc(spec.get("hair_color", "#3a2a22"))
    hk = hat_kind(spec)
    if hs in ("none",) or hk in ("hardhat", "police", "chef", "scarf", "tophat", "beanie", "crown"):
        if hs == "none" and not hk:
            for s in (-1, 1):
                r.ell(s * 94, -6, 20, 30, fill=col); r.ell(s * 94, -6, 20, 30, lw=3.5)
        return
    if hs == "spiky":
        pts = []
        for i in range(13):
            a = math.radians(188 + i * 164 / 12); rr = 100 if i % 2 else 140
            pts.append((math.cos(a) * rr, -22 + math.sin(a) * rr * 0.95))
        r.shape(pts, col, 9, shade=mulc(col, 0.8), cx=0, cy=-80, r=120)
        return
    if hs == "curly":
        for i in range(9):
            a = math.radians(195 + i * 19)
            c2 = col if i % 2 else mulc(col, 1.2)
            r.ell(math.cos(a) * 92, -30 + math.sin(a) * 86, 30, 28, fill=c2); r.ell(math.cos(a) * 92, -30 + math.sin(a) * 86, 30, 28, lw=3.5)
        return
    # short / side_part / long / bun / ponytail: a hair cap with a parted fringe
    side = -1 if hs == "side_part" else 1
    pts = (qc((-99, -10), (-112, -120), (-10, -116)) + qc((-10, -116), (108, -118), (99, -20)) + qc((99, -20), (70, -64), (20 * side, -66))
           + qc((20 * side, -66), (-40, -48), (-58, -74)) + qc((-58, -74), (-80, -40), (-99, -10)))
    if hk:      # under a hat only the sides show
        pts = (qc((-99, -10), (-104, -60), (-80, -70)) + [(-60, -60)] + qc((-60, -60), (-80, -30), (-99, -10)))
        r.shape(pts, col, 6, shade=mulc(col, 0.75), cx=-80, cy=-40, r=40)
        pts = [(-x, y) for x, y in pts]
        r.shape(pts, col, 6, shade=mulc(col, 0.75), cx=80, cy=-40, r=40)
        return
    r.shape(pts, col, 9, shade=mulc(col, 0.72), cx=0, cy=-70, r=110)


def draw_hat(r, spec):
    hk = hat_kind(spec)
    if not hk:
        return
    c = C.hexc(spec.get("hat_color", {"cap": "#d9433a", "hardhat": "#f5c02e", "police": "#28324f", "tophat": "#24222a",
                                      "bowler": "#3e3943", "beanie": "#c0392b", "straw": "#e9c86f", "chef": "#f6f6f2",
                                      "scarf": "#c0392b", "crown": "#e5b93a"}.get(hk, "#555555")))
    if hk == "cap":
        dy = 14
        dome = [(-80, -60 - dy)] + qc((-80, -60 - dy), (-88, -132 - dy), (0, -132 - dy)) + qc((0, -132 - dy), (88, -132 - dy), (80, -60 - dy)) + qc((80, -60 - dy), (0, -78 - dy), (-80, -60 - dy))
        r.shape(dome, c, 9, shade=mulc(c, 0.7), cx=0, cy=-100 - dy, r=90)
        for dx in (-38, 0, 38):
            r.line(qc((dx * 0.15, -128 - dy), (dx * 1.05, -112 - dy), (dx * 1.5, -66 - dy)), 2.2, mulc(c, 0.62))
        r.ell(0, -131 - dy, 9, 6, fill=mulc(c, 0.85)); r.ell(0, -131 - dy, 9, 6, lw=4)
        vis = qc((-70, -70 - dy), (0, -82 - dy), (78, -70 - dy)) + qc((78, -70 - dy), (10, -40 - dy), (-70, -70 - dy))
        r.shape(vis, mulc(c, 0.9), 8, shade=mulc(c, 0.65), cx=0, cy=-64 - dy, r=70)
    elif hk in ("hardhat", "beanie", "scarf"):
        dy = 28 if hk == "hardhat" else 26
        d = [(-102, -30 - dy)] + qc((-102, -30 - dy), (-104, -140 - dy), (0, -138 - dy)) + qc((0, -138 - dy), (104, -140 - dy), (102, -30 - dy))
        r.shape(d, c, 9, shade=mulc(c, 0.72), cx=0, cy=-90 - dy, r=100)
        if hk == "hardhat":
            r.poly([(-14, -150 - dy + 18), (14, -150 - dy + 18), (14, -30 - dy), (-14, -30 - dy)], mulc(c, (1.04, 1.02, 0.86)))
            br = sup(0, -30 - dy, 124, 14, 2, 2); r.shape(br, mulc(c, 0.95), 7)
        elif hk == "beanie":
            for i in range(-6, 7):
                r.line([(i * 16, -40 - dy), (i * 13, -134 - dy)], 2, mulc(c, 0.75))
            band = [(-104, -26 - dy), (104, -26 - dy), (104, -52 - dy), (-104, -52 - dy)]; r.shape(band, mulc(c, 0.85), 7)
        else:
            r.ell(96, -10, 18, 14, fill=c); r.ell(96, -10, 18, 14, lw=6)
    elif hk == "police":
        dy = 16
        top = [(-92, -40 - dy), (-118, -112 - dy)] + qc((-118, -112 - dy), (0, -140 - dy), (118, -112 - dy)) + [(92, -40 - dy)]
        r.shape(top, c, 9, shade=mulc(c, 0.7), cx=0, cy=-90 - dy, r=110)
        r.shape([(-94, -64 - dy), (94, -64 - dy), (92, -40 - dy), (-92, -40 - dy)], mulc(c, 0.7), 6)
        r.shape([(-18, -78 - dy), (18, -78 - dy), (12, -66 - dy), (-12, -66 - dy)], C.hexc("#e5c158"), 3)
        vis = qc((-90, -40 - dy), (0, -20 - dy), (90, -40 - dy)) + [(90, -40 - dy), (-90, -40 - dy)]
        r.shape(vis, C.hexc("#1a2238"), 6)
    elif hk == "tophat":
        r.shape([(-68, -70), (-74, -230), (74, -230), (68, -70)], c, 9)
        r.poly([(-69, -104), (69, -104), (69, -78), (-69, -78)], C.hexc(spec.get("trim", "#7c2630")))
        r.shape(sup(0, -70, 112, 16, 2, 2), c, 8)
    elif hk == "bowler":
        dy = 30
        cr = [(-86, -48 - dy)] + qc((-86, -48 - dy), (-92, -150 - dy), (0, -150 - dy)) + qc((0, -150 - dy), (92, -150 - dy), (86, -48 - dy))
        r.shape(cr, c, 9, shade=mulc(c, 0.7), cx=0, cy=-100 - dy, r=100)
        r.poly([(-88, -70 - dy), (88, -70 - dy), (87, -50 - dy), (-87, -50 - dy)], C.hexc("#7c2630"))
        r.shape(sup(0, -46 - dy, 140, 18, 2, 2), c, 8)
    elif hk == "straw":
        br = sup(0, -70, 172, 30, 2, 2); r.shape(br, c, 8, shade=mulc(c, (0.8, 0.72, 0.6)), cx=0, cy=-70, r=170)
        cr = [(-82, -76)] + qc((-82, -76), (-84, -162), (0, -160)) + qc((0, -160), (84, -162), (82, -76))
        r.shape(cr, c, 8, shade=mulc(c, (0.8, 0.72, 0.6)), cx=0, cy=-120, r=90)
        r.poly([(-83, -96), (83, -96), (82, -78), (-82, -78)], C.hexc(spec.get("trim", "#c0392b")))
    elif hk == "chef":
        for x, y, rr in ((-50, -150, 50), (0, -175, 58), (50, -150, 50)):
            r.ell(x, y, rr, rr * 0.9, fill=c); r.ell(x, y, rr, rr * 0.9, lw=8)
        r.shape([(-80, -70), (80, -70), (84, -130), (-84, -130)], c, 8)
    elif hk == "crown":
        pts = [(-80, -70), (-90, -160), (-45, -115), (0, -175), (45, -115), (90, -160), (80, -70)]
        r.shape(pts, c, 8, shade=mulc(c, 0.75), cx=0, cy=-120, r=90)
        for x in (-40, 0, 40): r.ell(x, -92, 10, 10, fill=C.hexc("#c0392b")); r.ell(x, -92, 10, 10, lw=3)


def draw_head(path, spec):
    c = head_canvas(spec); r = RC(c)
    draw_hair_behind(r, spec)
    r.shape(HEADP, HEAD, 0, shade=HEAD_SH, cx=0, cy=0, r=100)
    fac = spec.get("facial", "none")
    if fac == "beard":
        bc = C.hexc(spec.get("hair_color", "#3a2a22")); top = 62
        bp = ([(-72, top - 18)] + qc((-72, top - 18), (-92, top + 70), (-40, top + 104)) + qc((-40, top + 104), (-20, top + 92), (0, top + 118))
              + qc((0, top + 118), (20, top + 92), (40, top + 104)) + qc((40, top + 104), (92, top + 70), (72, top - 18)) + qc((72, top - 18), (0, top + 20), (-72, top - 18)))
        r.shape(bp, bc, 9, shade=mulc(bc, 0.82), cx=0, cy=top + 40, r=90)
        for dx in (-36, -12, 12, 36):
            r.line(qc((dx, top + 34), (dx * 1.15, top + 62), (dx * 0.9, top + 88)), 3, mulc(bc, 0.78))
    r.ink_ring(HEADP, 12, 0.35)
    if fac == "stubble":
        rg = random.Random(7)
        for _ in range(40):
            a = rg.uniform(0.15, 0.85) * math.pi; rr = rg.uniform(55, 88)
            r.ell(math.cos(a) * rr, math.sin(a) * rr * 0.9 + 6, 2.2, 2.2, fill=mulc(C.hexc(spec.get("hair_color", "#3a2a22")), 0.8))
    if fac == "mustache":
        mc = C.hexc(spec.get("hair_color", "#3a2a22")); mx, my = 0, 28 * 1.2 + 6
        for s in (-1, 1):
            pts = qc((mx + s * 2, my - 12), (mx + s * 22, my - 18), (mx + s * 34, my - 2)) + qc((mx + s * 34, my - 2), (mx + s * 16, my - 4), (mx + s * 2, my - 4))
            r.shape(pts, mc, 3)
    draw_hair_front(r, spec)
    draw_hat(r, spec)
    if spec.get("glasses"):
        for s in (-1, 1):
            r.ell(s * 34, -2, 26, 23, lw=5)
        r.line([(-9, -4), (9, -4)], 4.5, LINE)
    c.save(path)
    return {"w": c.w, "h": c.h, "pivot": [c.ox, c.oy]}


# ------------------------------------------------------------------ faces

def _eye(r, kind, x, y, s):
    if kind == "dot": r.ell(x, y, 8, 12.5, fill=FC)
    elif kind == "dash": r.line([(x - 15, y), (x + 15, y)], 8)
    elif kind == "ring": r.ell(x, y, 18, 18, fill=WHITE); r.ell(x, y, 18, 18, lw=6, col=FC); r.ell(x, y, 5, 5, fill=FC)
    elif kind == "half":
        r.ell(x, y + 4, 10, 8, fill=FC); r.line([(x - 13, y - 2), (x + 13, y - 2)], 6)
    elif kind == "smug":
        r.ell(x + 2, y + 5, 10, 6, fill=FC); r.line(qc((x - 14, y + 2), (x, y - 3), (x + 14, y + 1)), 6)
    elif kind == "happy": r.line(qc((x - 15, y + 5), (x, y - 11), (x + 15, y + 5)), 7.5)
    elif kind == "wink": r.line(qc((x - 14, y - 2), (x, y + 8), (x + 14, y - 2)), 7.5)
    elif kind == "chev": r.line([(x + 13 * s, y - 10), (x - 11 * s, y), (x + 13 * s, y + 10)], 7.5)
    elif kind == "spiral":
        pts = [(x + math.cos(t) * t * 2.4, y + math.sin(t) * t * 2.4) for t in [i * 0.35 for i in range(22)]]; r.line(pts, 3.5)


def _mouth(r, kind, x, y):
    if kind == "small": r.line([(x - 9, y + 2), (x + 9, y + 2)], 6.5)
    elif kind == "tiny": r.line([(x - 5, y + 4), (x + 6, y + 2)], 6)
    elif kind == "flat": r.line([(x - 14, y + 4), (x + 14, y + 3)], 6.5)
    elif kind == "smile": r.line(qc((x - 30, y - 6), (x, y + 18), (x + 30, y - 6)), 7)
    elif kind == "smirk": r.line(qc((x - 22, y + 6), (x + 4, y + 12), (x + 26, y - 6)), 7)
    elif kind == "frown": r.line(qc((x - 30, y + 18), (x, y - 12), (x + 30, y + 18)), 7.5)
    elif kind == "tinyfrown": r.poly(qc((x - 12, y + 8), (x, y - 2), (x + 12, y + 8)) + qc((x + 12, y + 8), (x, y + 4), (x - 12, y + 8)), FC)
    elif kind == "o": r.ell(x, y + 8, 11, 13, fill=FC)
    elif kind == "O": r.ell(x, y + 10, 16, 20, fill=FC); r.ell(x, y + 20, 9, 6, fill=C.hexc("#d8566a"))
    elif kind == "whistle": r.ell(x + 4, y + 6, 7, 7, fill=FC); r.ell(x + 4, y + 6, 3, 3, fill=C.hexc("#6b2a2a"))
    elif kind == "squiggle": r.line([(x - 10 + i * 2, y + 6 + 2.6 * math.sin(i * 1.6)) for i in range(11)], 4.5)
    elif kind in ("grin", "open", "talkgrin"):
        if kind == "grin": top = qc((x - 50, y - 8), (x, y + 4), (x + 50, y - 8), 18); bot = qc((x + 50, y - 8), (x, y + 60), (x - 50, y - 8), 18)
        elif kind == "talkgrin": top = qc((x - 44, y - 6), (x, y + 2), (x + 44, y - 6), 18); bot = qc((x + 44, y - 6), (x, y + 70), (x - 44, y - 6), 18)
        else: top = qc((x - 42, y - 6), (x, y + 2), (x + 42, y - 6), 18); bot = qc((x + 42, y - 6), (x, y + 80), (x - 42, y - 6), 18)
        shp = top + bot
        r.poly(shp, FC)
        # tooth row: white rectangles clipped to the mouth (drawn on a mask)
        c = r.c; m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon([r.px(*p) for p in shp], fill=255)
        t = Image.new("L", c.im.size, 0); td = ImageDraw.Draw(t)
        n = 3 if kind == "grin" else 2
        for i in range(-n, n + 1):
            a = r.px(x + i * 13 - 5, y - 10); b = r.px(x + i * 13 + 5, y + 4)
            td.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], fill=255)
        if kind != "grin":
            a = r.px(x + 4 - 18, y + 34 - 10); b = r.px(x + 4 + 18, y + 34 + 10); td.ellipse([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], fill=128)
        from PIL import ImageChops
        tm = ImageChops.multiply(m, t.point(lambda v: 255 if v == 255 else 0))
        c.im.paste(Image.new("RGBA", c.im.size, WHITE), (0, 0), tm)
        if kind != "grin":
            tg = ImageChops.multiply(m, t.point(lambda v: 255 if v == 128 else 0))
            c.im.paste(Image.new("RGBA", c.im.size, C.hexc("#d8566a")), (0, 0), tg)
        r.ink_ring(shp, 6, 0.0)


# expression -> (eyes, brows [innerDy, outerDy, arch] x2, mouth closed, mouth open, extra)
FACES = {
    "neutral":    (("dot", "dot"), ((0, 0, 6), (0, 0, 6)), "small", "o"),
    "happy":      (("dot", "dot"), ((-3, -1, 7), (-3, -1, 7)), "smile", "talkgrin"),
    "grin":       (("dot", "dot"), ((-4, -2, 9), (-4, -2, 9)), "grin", "talkgrin"),
    "smug":       (("smug", "smug"), ((3, -1, 4), (-6, -10, 8)), "smirk", "o"),
    "angry":      (("half", "half"), ((12, -6, 0), (12, -6, 0)), "tinyfrown", "O"),
    "shocked":    (("ring", "ring"), ((-10, -8, 8), (-10, -8, 8)), "o", "O"),
    "worried":    (("ring", "ring"), ((-12, 2, 4), (-12, 2, 4)), "squiggle", "o"),
    "sad":        (("dot", "dot"), ((-12, 6, 3), (-12, 6, 3)), "frown", "o"),
    "laugh":      (("chev", "chev"), ((-6, -4, 8), (-6, -4, 8)), "open", "open"),
    "sleep":      (("dash", "dash"), ((2, 4, 3), (2, 4, 3)), "tiny", "o"),
    "determined": (("half", "half"), ((8, -3, 2), (8, -3, 2)), "flat", "o"),
    "whistle":    (("dot", "dot"), ((-6, -4, 8), (-6, -4, 8)), "whistle", "whistle"),
    "dizzy":      (("spiral", "spiral"), ((-8, -8, 6), (-8, -8, 6)), "squiggle", "o"),
}


def draw_face(path, spec, expr, mouth_open):
    c = head_canvas(spec)
    # the face is drawn 1.2x around (0,-8) like rick.js, turned a little toward +x (the way the character looks)
    r = RC(c, x0=0.0, y0=-1.6 * U, s=U * 1.2)
    eyes, brows, mc, mo = FACES.get(expr, FACES["neutral"])
    lx = 6; ey = -10; ex = 27
    for i, s in enumerate((-1, 1)):
        _eye(r, eyes[i], s * ex + lx, ey, s)
        di, dout, arch = brows[i]; by = ey - 38
        a = (s * 12 + lx, by + di); b = (s * 46 + lx, by + dout)
        r.line(qc(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - arch), b), 7.5)
    if expr == "worried":
        r.shape([(62, -52), (54, -36), (62, -28), (70, -36)], C.hexc("#8fd0f5"), 3.5)
    my = 28 + (4 if spec.get("facial") == "mustache" else 0)
    _mouth(r, mo if mouth_open else mc, lx * 0.6, my)
    c.save(path)


# ------------------------------------------------------------------ body (pivot = bottom centre)

def draw_body(path, spec):
    BW, BH = 66, 225
    W = C.BODY_W + 0.14
    c = C.Canvas(W, C.BODY_H + 0.1, W / 2, C.BODY_H + 0.05)
    r = RC(c, 0.0, C.BODY_H, s=C.BODY_H / BH)      # units: y from the body top (0) down to the bottom (225)
    top = C.hexc(spec.get("outfit", "#4f7fb8")); trim = C.hexc(spec.get("trim", "#f2c14e"))
    pants = C.hexc(spec.get("pants", "#3b3f52"))
    ex = set(spec.get("extras", [])); kind = spec.get("outfit_kind")
    if not kind:
        kind = "lab" if "lab_coat" in ex else "suit" if ("tie" in ex and "vest" not in ex) else "tee"
    bcy = BH / 2
    pill = [(x * (1 + 0.13 * (y - bcy) / (BH / 2)), y) for x, y in sup(0, bcy, BW, BH / 2, 2.2, 2.5)]
    # clip everything to the pill
    layer = Image.new("RGBA", c.im.size, (0, 0, 0, 0)); c0 = c.im; c.im = layer; c.d = ImageDraw.Draw(layer)
    big = [(-120, -20), (120, -20), (120, 260), (-120, 260)]
    shirt = C.hexc(spec.get("collar_color", "#f6f3ee"))
    if kind == "lab":
        r.poly(big, C.hexc("#f4f6f8"))
        r.poly([(-30, -10), (30, -10), (0, 96)], top); r.line([(-30, -10), (0, 96), (30, -10)], 3)
        r.line([(0, 96), (0, 225)], 3)
    elif kind == "suit":
        r.poly(big, top)
        r.poly([(-30, -10), (30, -10), (0, 96)], shirt)
        for s in (-1, 1): r.line([(s * 30, -10), (s * 14, 70), (0, 96)], 3)
    elif kind == "hoodie":
        r.poly(big, top); r.shape(sup(0, 4, 52, 20, 2, 2), mulc(top, 0.86), 3)
        for s in (-1, 1): r.line([(s * 12, 18), (s * 14, 62)], 3, C.hexc("#f4f1ea"))
        r.shape([(-44, 140), (44, 140), (52, 186), (-52, 186)], mulc(top, 0.9), 3)
    elif kind == "overalls":
        r.poly(big, top); r.shape([(-46, 62), (46, 62), (50, 116), (120, 120), (120, 260), (-120, 260), (-120, 120), (-50, 116)], pants, 3)
        for s in (-1, 1): r.line([(s * 40, -10), (s * 36, 64)], 9, mulc(pants, 0.9)); r.ell(s * 36, 64, 7, 7, fill=trim)
    elif kind == "vest_hi":
        r.poly(big, top)
        for s in (-1, 1): r.poly([(s * 12, -20), (s * 90, -20), (s * 90, 260), (s * 10, 260)], C.hexc("#ff8a1f"))
        for y in (100, 140): r.poly([(-120, y), (120, y), (120, y + 12), (-120, y + 12)], C.hexc("#eef3f5"))
    else:
        r.poly(big, top); r.line(qc((-26, -4), (0, 20), (26, -4)), 3)
    if kind not in ("overalls", "lab"):
        r.poly([(-120, 179), (120, 179), (120, 260), (-120, 260)], pants); r.line([(-120, 179), (120, 179)], 3)
    if "stripes" in ex:
        for k in range(3): r.poly([(-120, 50 + k * 34), (120, 50 + k * 34), (120, 62 + k * 34), (-120, 62 + k * 34)], mulc(top, 0.72))
    if "vest" in ex:
        vc = C.hexc(spec.get("vest_color", "#5c6b7a"))
        for s in (-1, 1): r.shape([(s * 14, -20), (s * 120, -20), (s * 120, 179), (s * 22, 179)], vc, 3)
        for y in (60, 100, 140): r.ell(-26, y, 5, 5, fill=trim)
    if "apron" in ex:
        r.shape([(-46, 70), (46, 70), (50, 200), (-50, 200)], C.hexc(spec.get("apron_color", "#efe9dc")), 3)
        r.shape([(-18, 120), (18, 120), (18, 150), (-18, 150)], mulc(C.hexc(spec.get("apron_color", "#efe9dc")), 0.85), 2)
    if "collar" in ex or "tie" in ex or "bowtie" in ex:
        for s in (-1, 1): r.shape([(0, 4), (s * 34, -6), (s * 24, 22)], shirt, 2.5)
    if "tie" in ex:
        r.shape([(-7, 8), (7, 8), (12, 74), (0, 90), (-12, 74)], C.hexc(spec.get("tie_color", "#9b2d30")), 3)
    if "bowtie" in ex:
        tc = C.hexc(spec.get("tie_color", "#1d1d22")); r.shape([(0, 12), (-20, 2), (-20, 24)], tc, 2.5); r.shape([(0, 12), (20, 2), (20, 24)], tc, 2.5)
    if "buttons" in ex:
        for k in range(3): r.ell(6, 70 + k * 34, 5, 5, fill=trim); r.ell(6, 70 + k * 34, 5, 5, lw=2)
    if "belt" in ex:
        r.poly([(-120, 168), (120, 168), (120, 182), (-120, 182)], C.hexc(spec.get("belt_color", "#2b2420"))); r.shape([(-9, 165), (9, 165), (9, 185), (-9, 185)], trim, 2)
    if "badge" in ex:
        r.shape([(30, 60), (40, 46), (50, 60), (40, 74)], trim, 2.5)
    if "sash" in ex:
        r.poly([(-120, 10), (-90, -20), (120, 200), (120, 240)], trim)
    # side shade (light from the left), like rick.js
    lw = layer.width; sh = np.zeros((layer.height, lw, 4), np.uint8)
    xs = np.linspace(0, 1, lw)[None, :]
    a = np.clip((xs - 0.55) / 0.45, 0, 1) * 0.22 * 255
    sh[..., 0] = 30; sh[..., 1] = 15; sh[..., 2] = 40; sh[..., 3] = np.broadcast_to(a, (layer.height, lw)).astype(np.uint8)
    layer.alpha_composite(Image.fromarray(sh, "RGBA"))
    mask = Image.new("L", c.im.size, 0); ImageDraw.Draw(mask).polygon([r.px(*p) for p in pill], fill=255)
    c.im = c0; c.d = ImageDraw.Draw(c0)
    c0.paste(layer, (0, 0), mask)
    r.ink_ring(pill, 11, 0.35)
    c.save(path)
    return {"w": c.w, "h": c.h, "pivot": [c.ox, c.oy]}


def draw_limb(path, length, shoe=None, hand=True, spec=None):
    pad = 0.08
    c = C.Canvas(0.24, length + pad * 2, 0.1, pad)
    col = FC
    c.line([(0, 0), (0, -length)], fill=col, width=LIMB)
    shoes = C.hexc((spec or {}).get("shoes", "#2b1f1c"))
    if shoe:
        c.ellipse(0.03, -length - 0.004, 19 * U * 1.25, 9.5 * U * 1.25, fill=shoes)
    elif hand:
        c.ellipse(0, -length, 10.5 * U * 1.25, 10.5 * U * 1.25, fill=FC)
    c.save(path)
    return {"w": c.w, "h": c.h, "pivot": [c.ox, c.oy]}


def main():
    story = sys.argv[1]
    cfg = json.load(open(os.path.join(story, "cast.json"), encoding="utf-8"))
    chars = dict(cfg.get("chars", {}))
    chars.update(C.crowd_specs(cfg.get("crowd", {})))
    for gname, g in cfg.get("groups", {}).items():
        rg = random.Random(g.get("seed", 1))
        for i in range(int(g.get("count", 1))):
            sp = dict(g.get("base", {}))
            for k, opts in g.get("vary", {}).items():
                sp[k] = rg.choice(opts)
            chars[f"{gname}_{i + 1:02d}"] = sp
    root = os.path.join(story, "cast"); os.makedirs(root, exist_ok=True)
    meta = {"ppm": C.PPM, "head_d": C.HEAD_D, "body": [C.BODY_W, C.BODY_H], "leg": C.LEG_L, "arm": C.ARM_L, "chars": {}, "style": "ricks"}
    meta["gags"] = C.gags(os.path.join(root, "gags"))
    for name, spec in chars.items():
        spec = dict(spec); spec["_name"] = name
        d = os.path.join(root, name); os.makedirs(d, exist_ok=True)
        for fn in os.listdir(d):
            if fn.endswith(".png"): os.remove(os.path.join(d, fn))
        m = {"height": float(spec.get("height", 1.0)), "spec": {k: v for k, v in spec.items() if not k.startswith("_")}}
        m["head"] = draw_head(os.path.join(d, "head.png"), spec)
        for e in EXPR:
            for mo in (0, 1):
                draw_face(os.path.join(d, f"face_{e}_{mo}.png"), spec, e, mo)
        m["body"] = draw_body(os.path.join(d, "body.png"), spec)
        m["arm"] = draw_limb(os.path.join(d, "arm.png"), C.ARM_L, spec=spec)
        m["leg_r"] = draw_limb(os.path.join(d, "leg_r.png"), C.LEG_L, shoe="r", spec=spec)
        m["leg_l"] = draw_limb(os.path.join(d, "leg_l.png"), C.LEG_L, shoe="r", spec=spec)
        meta["chars"][name] = m
    json.dump(meta, open(os.path.join(root, "meta.json"), "w"), indent=1)
    # line-up sheet with three faces each
    tiles = []
    k = 0.5
    for name in list(chars)[:12]:
        d = os.path.join(root, name); mm = meta["chars"][name]
        sheet = Image.new("RGBA", (int(0.9 * C.PPM * k), int(1.9 * C.PPM * k)), (140, 190, 235, 255))
        def put(img, x, y):
            im = Image.open(os.path.join(d, img)); im = im.resize((int(im.width * k), int(im.height * k)))
            sheet.alpha_composite(im, (int(x), int(y)))
        cx = sheet.width / 2; ground = sheet.height - 20; hip = ground - C.LEG_L * C.PPM * k
        for sx, leg in ((-0.07, "leg_l"), (0.07, "leg_r")):
            put(f"{leg}.png", cx + sx * C.PPM * k - mm[leg]["pivot"][0] * C.PPM * k, hip - mm[leg]["pivot"][1] * C.PPM * k)
        by = hip + 0.04 * C.PPM * k
        for sx in (-1, 1):
            put("arm.png", cx + sx * (C.BODY_W / 2 - 0.035) * C.PPM * k - mm["arm"]["pivot"][0] * C.PPM * k, by - (C.BODY_H - 0.15) * C.PPM * k - mm["arm"]["pivot"][1] * C.PPM * k)
        put("body.png", cx - mm["body"]["pivot"][0] * C.PPM * k, by - mm["body"]["pivot"][1] * C.PPM * k)
        hy = by - (C.BODY_H - 0.03 + C.HEAD_D * 0.42) * C.PPM * k
        put("head.png", cx - mm["head"]["pivot"][0] * C.PPM * k, hy - mm["head"]["pivot"][1] * C.PPM * k)
        put("face_grin_0.png", cx - mm["head"]["pivot"][0] * C.PPM * k, hy - mm["head"]["pivot"][1] * C.PPM * k)
        tiles.append(sheet)
    faces = []
    n0 = list(chars)[0]
    for e in ("neutral", "grin", "shocked", "angry", "laugh", "smug", "worried", "sad"):
        t = Image.new("RGBA", (420, 460), (140, 190, 235, 255))
        hd = Image.open(os.path.join(root, n0, "head.png")); fc = Image.open(os.path.join(root, n0, f"face_{e}_0.png"))
        t.alpha_composite(hd.resize((420, int(hd.height * 420 / hd.width)))); t.alpha_composite(fc.resize((420, int(fc.height * 420 / fc.width))))
        faces.append(t)
    if tiles:
        W = sum(t.width for t in tiles)
        out = Image.new("RGBA", (max(W, 420 * 8), tiles[0].height + 460), (255, 255, 255, 255)); x = 0
        for t in tiles: out.alpha_composite(t, (x, 0)); x += t.width
        for i, t in enumerate(faces): out.alpha_composite(t, (i * 420, tiles[0].height))
        out.convert("RGB").save(os.path.join(root, "lineup.jpg"), quality=90)
        print("line-up:", os.path.join(root, "lineup.jpg"))


if __name__ == "__main__":
    main()
