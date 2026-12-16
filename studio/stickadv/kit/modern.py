"""modern.py: modern-day sets for the stickman kit (glass towers, cars, a semi truck, phones, a wall clock, a road).
Everything is built from the kit's shapes and painted materials, so it matches the inked look."""
from studio import *
import math

ASPH = None
def _m():
    global ASPH
    if ASPH is None:
        ASPH = dict(asph=M("#3d4047", "paint", var=0.06), walk=M("#b9b4ab", "stone", scale=1.2), white=M("#f4f4f0"),
                    glassb=M("#7fb4e0", "paint", var=0.05, emit=0.12), frame=M("#2b3038"), black=M("#141418"),
                    tire=M("#1c1c1f"), rim=M("#b8bec6", "metal", rough=0.3), yel=M("#f2c230"))
    return ASPH

def glass_tower(at, w=10, d=10, h=40, col="#5d86b3", seed=1):
    m = _m(); r = rnd(seed)
    box((w, d, h), at, M(col, "paint", var=0.05), bevel=0.05, name="tower")
    for z in range(3, int(h) - 1, 3):     # floor bands + window strips on the two faces the camera sees
        box((w + 0.12, d + 0.12, 0.28), at + V(0, 0, z), m["frame"], bevel=0, name="band")
    for k in range(int(w // 2.2)):
        x = -w / 2 + 1.1 + k * 2.2
        box((0.14, d + 0.14, h), at + V(x, 0, 0), m["frame"], bevel=0, name="mullion")
    if r.random() < .6: box((w * .6, d * .6, 3), at + V(0, 0, h), m["frame"], name="roofbox")

def city_block(O, side=1, n=6, y0=-60, step=13, seed=3):
    r = rnd(seed)
    for i in range(n):
        h = r.uniform(18, 60); w = r.uniform(8, 12)
        glass_tower(O + V(side * r.uniform(15, 19), y0 + i * step, 0), w, r.uniform(8, 11), h,
                    col=r.choice(["#5d86b3", "#6aa0c7", "#8a9bb0", "#4f7398", "#c9a26a", "#b5795c"]), seed=seed + i)

def mroad(O, length=160, width=9):
    m = _m()
    box((width, length, 0.05), O + V(0, 0, 0), m["asph"], bevel=0, name="road")
    for s in (-1, 1):
        box((4, length, 0.16), O + V(s * (width / 2 + 2), 0, 0), m["walk"], bevel=0.02, name="sidewalk")
    for y in range(-int(length / 2), int(length / 2), 6):
        box((0.18, 2.6, 0.06), O + V(0, y, 0), m["white"], bevel=0, name="lane")

def car(at, rot=0, col="#d23c3c"):
    m = _m(); paint = M(col, "paint", var=0.04)
    parts = [box((1.8, 4.2, 0.75), at + V(0, 0, 0.35), paint, bevel=0.18, name="car_body"),
             box((1.6, 2.2, 0.62), at + V(0, -0.15, 1.08), m["glassb"], bevel=0.14, name="car_cabin"),
             box((1.62, 2.0, 0.08), at + V(0, -0.15, 1.7), paint, bevel=0.04, name="car_roof")]
    for sx in (-0.92, 0.92):
        for sy in (-1.35, 1.35):
            parts.append(cyl(0.36, 0.28, at + V(sx, sy, 0.36), m["tire"], axis="X", origin="center", seg=20, name="tire"))
            parts.append(cyl(0.2, 0.3, at + V(sx, sy, 0.36), m["rim"], axis="X", origin="center", seg=16, name="rim"))
    for sx in (-0.6, 0.6):
        parts.append(box((0.35, 0.06, 0.16), at + V(sx, -2.12, 0.75), M("#fff6c8", emit=1.5), bevel=0.02, name="headlight"))
    g = group(parts, "car", at=at); g.rotation_euler = (0, 0, math.radians(rot)); return g

def semi(at, rot=0, cab="#e8562a"):
    m = _m(); c = M(cab, "paint", var=0.04)
    parts = [box((2.6, 13.5, 2.9), at + V(0, 4.0, 1.25), m["white"], bevel=0.06, name="trailer"),
             box((2.65, 13.6, 0.35), at + V(0, 4.0, 1.0), M("#8d939b"), bevel=0.02, name="trailer_base"),
             box((2.5, 3.2, 2.4), at + V(0, -4.5, 0.9), c, bevel=0.2, name="cab"),
             box((2.4, 1.6, 1.2), at + V(0, -3.5, 3.3), c, bevel=0.2, name="cab_top"),
             box((2.1, 0.08, 1.0), at + V(0, -6.12, 2.2), m["glassb"], bevel=0.04, name="windshield"),
             box((2.2, 0.2, 0.9), at + V(0, -6.15, 1.0), M("#c8ccd2", "metal", rough=0.3), bevel=0.05, name="grille"),
             cyl(0.12, 2.8, at + V(1.35, -2.9, 1.0), M("#c8ccd2", "metal", rough=0.3), seg=12, name="stack")]
    for sy in (-5.2, -3.2, 7.5, 9.0, 10.5):
        for sx in (-1.15, 1.15):
            parts.append(cyl(0.5, 0.45, at + V(sx, sy, 0.5), m["tire"], axis="X", origin="center", seg=20, name="tire"))
            parts.append(cyl(0.26, 0.47, at + V(sx, sy, 0.5), m["rim"], axis="X", origin="center", seg=16, name="rim"))
    g = group(parts, "semi", at=at); g.rotation_euler = (0, 0, math.radians(rot)); return g

def phone_in_hand(p, side=1, screen="#4f9bff"):
    """a phone floating at a character's hand height (hands don't grip in this kit; frame it close)"""
    at = p.root.location + V(0.28 * side, -0.25, 0.95 * getattr(p, "k", 1.0))
    parts = [box((0.1, 0.02, 0.19), at, _m()["black"], bevel=0.015, name="phone"),
             box((0.085, 0.005, 0.165), at + V(0, -0.012, 0.012), M(screen, emit=2.0), bevel=0.005, name="phone_screen")]
    return group(parts, "phone", at=at)

def wall_clock(at, r=1.2, rot_y=0):
    cf = at
    cyl(r + 0.15, 0.12, cf + V(0, 0.03, 0), M("#2d2a28", "metal"), axis="Y", seg=40, origin="center", name="clock_rim")
    cyl(r, 0.12, cf, M("#f4ecd8", emit=0.2), axis="Y", seg=40, origin="center", name="clock_face")
    for k in range(12):
        a = math.radians(k * 30)
        box((0.1 if k % 3 == 0 else 0.06, 0.04, 0.24 if k % 3 == 0 else 0.14), cf + V(0.82 * r * math.sin(a), -0.08, 0.82 * r * math.cos(a)),
            "#151517", bevel=0, origin="center", rot=(0, k * 30, 0), name="tick")
    hour = group([box((0.1, 0.04, 0.55 * r), cf + V(0, -0.12, -0.08), "#151517", bevel=0, name="hour")], "hour_hand", at=cf)
    minute = group([box((0.06, 0.04, 0.85 * r), cf + V(0, -0.16, -0.08), M("#c21223"), bevel=0, name="minute")], "minute_hand", at=cf)
    ball(0.07, cf + V(0, -0.2, 0), "#d9ac3c", seg=10, name="clock_pin")
    return hour, minute

def warehouse(O, w=40, h=9, doors=5):
    wall = M("#b8bec8", "paint", var=0.05)
    box((w, 10, h), O + V(0, 5, 0), wall, bevel=0.05, name="warehouse")
    box((w + 0.4, 10.4, 0.5), O + V(0, 5, h - 0.5), M("#5d6672"), bevel=0.04, name="parapet")
    box((w, 3, 1.25), O + V(0, -1.5, 0), M("#8f949c", "stone", scale=1.2), bevel=0.04, name="dock")
    for i in range(doors):
        x = -w / 2 + (i + 0.5) * w / doors
        d = box((3.4, 0.12, 3.6), O + V(x, -0.02, 1.3), M("#9aa1ab", "stripes", color2="#868d97", scale=0.25), bevel=0.02, name="rollup")
        box((3.8, 0.1, 0.2), O + V(x, -0.05, 5.0), M("#f2c230"), bevel=0, name="door_head")
        sign(str(i + 1), O + V(x, -0.1, 5.4), w=0.8, h=0.6, board="#1f2a38", ink="#ffffff", posts=False)
    return O + V(0, -0.1, 7.2)

# ---- Dec 15 owner: "hyper detailed — more stuff, outfits, movements" ----
def liven(people, t0, t1, seed=1, every=(1.2, 2.4), gestures=("raise", "point", "shrug", "wave", "hips", "scratch"),
          faces=("happy", "grin", "laugh", "smug", "neutral"), talk=True):
    """background life: people keep gesturing, changing faces, talking and swaying the whole time they're on screen"""
    r = rnd(seed)
    for i, p in enumerate(people):
        t = t0 + r.uniform(0, 0.8)
        while t < t1 - 0.4:
            d = r.uniform(*every)
            p.gesture(t, min(t1, t + d * 0.7), r.choice(gestures))
            p.expr(t + 0.1, r.choice(faces))
            if talk and r.random() < 0.5: p.say(t, min(t1, t + d * 0.6))
            t += d
        p.bounce(t0, t1, 0.015, r.uniform(0.6, 1.1), 2)

def plant(at, h=1.4, seed=1):
    cyl(0.28, 0.45, at, M("#e8e2d8"), seg=16, name="pot")
    return tree(at + V(0, 0, 0.45), kind="round", h=h, seed=seed)

def poster(at, w=1.2, h=1.6, col="#1769ff", text="", rot=0, ink="#ffffff"):
    parts = [box((w, 0.04, h), at, M(col), bevel=0.01, name="poster")]
    if text: parts.append(text3d(text, at + V(0, -0.04, h * 0.55), size=w * 0.16, mat=M(ink, emit=0.3), depth=0.01))
    g = group(parts, "poster", at=at); g.rotation_euler = (0, 0, math.radians(rot)); return g

def string_lights(a, b, n=16, sag=0.4, cols=("#ffd86b", "#ff7aa8", "#9fe0ff")):
    mats = [M(c, emit=4.0) for c in cols]
    for k in range(n):
        u = k / (n - 1); p = a.lerp(b, u) - V(0, 0, sag * math.sin(u * math.pi))
        ball(0.07, p, mats[k % len(mats)], seg=8, name="bulb")

def parked_cars(O, n=5, x=7.2, y0=-20, step=6.5, seed=3, rot=0):
    r = rnd(seed)
    for i in range(n):
        car(O + V(x, y0 + i * step, 0.05), rot=rot, col=r.choice(["#d23c3c", "#2f6fd6", "#f2c230", "#e8e8e8", "#2b2b2b", "#2e9a6a"]))

def street_dressing(O, y0=-30, y1=30, side=1, x=7.5, seed=5):
    """lamp posts, trees, benches, trash cans, bike racks, signs along a sidewalk"""
    r = rnd(seed)
    for y in range(int(y0), int(y1), 7):
        k = r.random()
        if k < 0.3: lamp_post(O + V(side * x, y, 0.16), lit=False)
        elif k < 0.55: tree(O + V(side * (x + 0.6), y, 0.16), kind="round", h=r.uniform(3.5, 5), seed=y + seed)
        elif k < 0.7: bench(O + V(side * x, y, 0.16), rot=90 if side < 0 else -90)
        elif k < 0.85: cyl(0.28, 0.9, O + V(side * x, y, 0.16), M("#2b3038"), seg=12, name="trashcan")
        else: plant(O + V(side * x, y, 0.16), seed=y)

def crowd_fill(center, names, area=(8, 6), seed=9, face_to=None):
    """a busy background: many people spread around, each turned toward the action"""
    r = rnd(seed); out = []
    for nm in names:
        p = char(nm, center + V(r.uniform(-area[0] / 2, area[0] / 2), r.uniform(-area[1] / 2, area[1] / 2), 0), face=r.choice((1, -1)), expr=r.choice(("happy", "neutral", "grin")))
        out.append(p)
    return out


def board(at, w, h, lines, col="#1f2a38", ink=("#ffd86b", "#ffffff"), size=None, emit=0.8, name="board"):
    """a sign board whose text is CENTERED on it (owner Dec 16: text sat low/off-centre on boards).
    at = bottom centre of the board (box() convention); lines = 1-3 strings. Text faces -Y like text3d."""
    parts = [box((w, 0.2, h), at, M(col), bevel=0.04, name=name)]
    n = len(lines); sz = size or min(h / (n * 1.6), w / (max(len(t) for t in lines) * 0.62))
    gap = sz * 1.35; z0 = at.z + h / 2 + gap * (n - 1) / 2
    for k, t in enumerate(lines):
        c = ink[min(k, len(ink) - 1)] if isinstance(ink, (list, tuple)) else ink
        parts.append(text3d(t, V(at.x, at.y - 0.12, z0 - k * gap), size=sz if k == 0 else sz * 0.8, mat=M(c, emit=emit), depth=0.02))
    return group(parts, name, at=at + V(0, 0, h / 2))
