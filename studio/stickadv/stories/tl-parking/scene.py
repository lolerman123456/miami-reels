# TruLoader: Jason's Law (Jason Rivenburg, killed March 2009 in a robbery while resting at an abandoned gas station in
# South Carolina; Jason's Law funds truck parking; FHWA survey ~313,000 spaces, at least 35 states short).
# Sets: dusk highway past a full truck stop, the abandoned station, the law, an off-ramp lined with trucks, a truck stop.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Hw, Gs, Lw, Rp, Ds = V(0, 0, 0), V(1000, 0, 0), V(0, 1000, 0), V(1000, 1000, 0), V(-1000, 0, 0)
Z = 0.06
l = [L(i)[0] for i in range(13)]
P_ = lambda o, x, y, z: o + V(x, y, z)
ASPH = M("#4d5259", "paint", var=0.05)
def ground(O, size=(200, 200), col="#5f8f3e"):
    box((size[0], size[1], 0.04), O + V(0, 0, -0.02), M(col, "grass"), bevel=0, name="ground")
def hwy(O, length=220):
    box((14, length, 0.05), O, ASPH, bevel=0, name="road")
    for lx in (-2.33, 2.33):
        for y in range(-int(length / 2), int(length / 2), 7): box((0.18, 3.0, 0.06), O + V(lx, y, 0), M("#f4f4f0"), bevel=0, name="lane")
    for sx in (-1, 1): box((0.2, length, 0.06), O + V(sx * 6.8, 0, 0), M("#f2c230"), bevel=0, name="edge")
def trees(O, n, xr, yr, seed, avoid=None):
    rr = rnd(seed)
    for k in range(n):
        x = rr.uniform(*xr) * rr.choice((-1, 1)); y = rr.uniform(*yr)
        if avoid and avoid(x, y): continue
        tree(O + V(x, y, 0), kind=rr.choice(("round", "pine", "round")), h=rr.uniform(6, 12), seed=seed + k)
# ---------------- Hw: dusk highway, a full truck stop on the right (x 12..40)
ground(Hw); hwy(Hw)
box((34, 40, 0.05), Hw + V(27, -10, 0.01), ASPH, bevel=0, name="lot")
for k, c in enumerate(["#2f6fd6", "#2e9a6a", "#8e44ad", "#f1c40f", "#16a085", "#d35400", "#34495e"]):
    semi(Hw + V(14 + k * 4, -14, 0.05), rot=0, cab=c)
box((0.3, 0.3, 8), Hw + V(10, 8, 0), M("#5d636b", "metal"), bevel=0, name="spole")
board(Hw + V(10, 7.8, 8.6), 5.5, 1.6, ["TRUCK STOP"], col="#c0392b", ink=("#ffffff",), name="ts")
full = board(Hw + V(10, 7.75, 6.9), 4.0, 1.2, ["LOT FULL"], col="#1f2a38", ink=("#ff4a3a",), emit=2.0, name="full")
show_at(full, l[2], None); pop_in(full, l[2])
trees(Hw, 60, (45, 90), (-100, 100), 3)
rig = semi(Hw + V(4.7, 70, 0.05), rot=0, cab="#c0392b")
key_move(rig, 0.0, l[3], to=Hw + V(4.7, -60, 0.05), kind="linear")
lotppl = crowd_fill(Hw + V(27, 5.5, Z), ["crowd_%02d" % i for i in range(1, 6)], area=(20, 2), seed=4)
liven(lotppl, 0, l[4], seed=3)
skyline(Hw, n=18, dist=(170, 240), seed=5, color="#8a7a9a"); toon_clouds(Hw, seed=6)
# ---------------- Gs: abandoned gas station (canopy at x -12, the rig pulls in at x 0)
ground(Gs, col="#6d7a48")
box((40, 50, 0.05), Gs + V(-6, -4, 0.01), M("#6e6a63", "paint", var=0.12), bevel=0, name="cracked")
for sx in (-17, -7):
    for sy in (-6, 6): box((0.5, 0.5, 5), Gs + V(sx, sy, 0), M("#8d8d86", "paint"), bevel=0, name="cpost")
box((14, 16, 0.8), Gs + V(-12, 0, 5), M("#b8b2a4", "paint", var=0.1), bevel=0.05, name="canopy")
for sy in (-3, 3): box((1.0, 0.7, 1.7), Gs + V(-12, sy, 0), M("#7a3a30", "paint", var=0.15), bevel=0.05, name="pump")
box((12, 8, 4.2), Gs + V(-12, 16, 0), M("#9c9488", "brick"), bevel=0.03, name="shop")
for x in (-15.5, -12, -8.5): box((2.2, 0.1, 1.6), Gs + V(x, 11.95, 1.4), M("#6b4a2c", "planks"), bevel=0, name="boards")
board(Gs + V(-12, 11.85, 4.6), 6, 1.0, ["CLOSED"], col="#4a4a48", ink=("#d0c8b8",), emit=0.1, name="closed")
nature(Gs + V(-6, -4, 0), size=(30, 30), n=90, seed=7)
lamp = ball(0.3, Gs + V(-5, -12, 6.2), M("#ffcf7a", emit=5), name="lamp"); box((0.18, 0.18, 6.2), Gs + V(-5, -12, 0), M("#3a3d44", "metal"), bevel=0, name="lpole")
light("POINT", Gs + V(-5, -12, 5.8), energy=600, color=(1, 0.8, 0.5), reach=30)
rig2 = semi(Gs + V(0, 40, 0.05), rot=0, cab="#c0392b")
key_move(rig2, W(3, "pulls"), l[4] - 0.3, to=Gs + V(0, 4, 0.05), kind="out")
js2 = char("jason", Gs + V(-2.2, -3.0, Z), face=1, expr="sleep"); js2.hide(0.0); js2.show(W(3, "rest") - 0.2)
js2.gesture(W(3, "rest"), l[4], "scratch"); js2.hide(l[4])
cop = car(Gs + V(-6, -14, 0.05), rot=90, col="#1f2a38"); show_at(cop, W(4, "killed"), None)
for k, cl in enumerate(("#ff3030", "#3a6bff")):
    t = W(4, "killed") + k * 0.25
    while t < l[5]:
        b = box((0.3, 0.7, 0.18), Gs + V(-6, -14.35 + k * 0.7, 1.85), M(cl, emit=6), bevel=0.03, name="lightbar"); show_at(b, t, t + 0.25); t += 0.5
mem = board(Gs + V(4.5, -6, 2.6), 5.2, 1.5, ["IN MEMORY OF", "JASON RIVENBURG"], col="#1f2a38", ink=("#ffffff", "#ffd86b"), name="mem")
show_at(mem, W(4, "robbery"), l[5]); pop_in(mem, W(4, "robbery"))
trees(Gs, 40, (30, 70), (-60, 60), 9)
mountains(Gs, n=8, dist=(160, 220), h=(25, 45), seed=11); toon_clouds(Gs, seed=12)
# ---------------- Lw: the law, a white government building
ground(Lw, col="#5f8f3e")
box((60, 30, 0.1), Lw + V(0, 10, 0), M("#d9d4c8", "stone", scale=1.5), bevel=0, name="plaza")
box((34, 10, 12), Lw + V(0, 22, 0), M("#ece7dc", "stone", scale=2), bevel=0.05, name="hall")
for k in range(9): cyl(0.55, 10, Lw + V(-14 + k * 3.5, 16.6, 0), M("#f4f0e6", "stone"), seg=16, name="col")
box((36, 4, 1.4), Lw + V(0, 16.6, 10.2), M("#e2dccf", "stone"), bevel=0.05, name="frieze")
for k in range(4): box((36 - k * 2, 1.0, 0.25), Lw + V(0, 11.5 + k * 1.0, k * 0.25), M("#ddd7ca", "stone"), bevel=0, name="step")
law = board(Lw + V(0, 14.4, 7.4), 9, 1.8, ["JASON'S LAW"], col="#1d3f7a", ink=("#ffffff",), name="law")
show_at(law, W(5, "Jason's"), None); pop_in(law, W(5, "Jason's"))
s313 = board(Lw + V(-6, 4, 3.0), 7, 2.0, ["313,000", "TRUCK SPACES"], col="#1f2a38", ink=("#ffd86b", "#ffffff"), name="s313")
show_at(s313, W(6, "three"), None); pop_in(s313, W(6, "three"))
s35 = board(Lw + V(6, 4, 3.0), 7, 2.0, ["35 STATES", "NOT ENOUGH"], col="#c0392b", ink=("#ffffff", "#ffd86b"), name="s35")
show_at(s35, l[7], None); pop_in(s35, l[7])
for x in (-28, -24, 24, 28):
    for k in range(3): tree(Lw + V(x, 4 + k * 8, 0), kind="round", h=8, seed=int(x) + k)
offi = crowd_fill(Lw + V(0, 9.5, 0.16), ["crowd_%02d" % i for i in range(1, 10)], area=(16, 2), seed=13)
liven(offi, l[5], l[9], seed=8)
skyline(Lw, n=20, dist=(170, 240), seed=14, color="#c9aaa2"); toon_clouds(Lw, seed=15)
# ---------------- Rp: an off-ramp lined with parked trucks (ramp along y at x 0; trucks on the shoulder at x 5.2)
ground(Rp); hwy(Rp + V(-16, 0, 0))
box((5.5, 200, 0.05), Rp + V(0, 0, 0.01), ASPH, bevel=0, name="ramp")
box((3.2, 200, 0.05), Rp + V(4.4, 0, 0.012), M("#5e636a", "paint"), bevel=0, name="shoulder")
for k, c in enumerate(["#2f6fd6", "#2e9a6a", "#8e44ad", "#f1c40f", "#16a085", "#d35400", "#c0392b"]):
    semi(Rp + V(4.4, -60 + k * 19, 0.05), rot=0, cab=c)
for y in range(-80, 81, 26): box((0.15, 0.15, 7), Rp + V(7.5, y, 0), M("#3a3d44", "metal"), bevel=0, name="rlp"); ball(0.25, Rp + V(7.5, y, 7.1), M("#ffcf7a", emit=4), name="rlamp")
board(Rp + V(-3, -70, 3.4), 6, 1.4, ["NO PARKING ON RAMP"], col="#f4f4f0", ink=("#c0392b",), name="nopark")
trees(Rp, 50, (30, 80), (-100, 100), 17)
skyline(Rp, n=16, dist=(180, 240), seed=18, color="#8a7a9a"); toon_clouds(Rp, seed=19)
# ---------------- Ds: golden-hour truck stop with a reserved spot
ground(Ds)
box((60, 40, 0.05), Ds + V(0, 4, 0.01), ASPH, bevel=0, name="pad")
warehouse(Ds + V(0, 24, 0), w=36, h=7, doors=3)
board(Ds + V(0, 23.8, 5.6), 12, 1.6, ["TRUCK STOP · SHOWERS · DINER"], col="#1f2a38", ink=("#ffd86b",), name="tsign")
for x, c in [(-12, "#2e9a6a"), (-6, "#8e44ad"), (6, "#2f6fd6"), (12, "#d35400")]: semi(Ds + V(x, 10, 0.05), rot=180, cab=c)
semi(Ds + V(0, 10, 0.05), rot=180, cab="#e67e22")
plan = board(Ds + V(-6.5, -3.5, 2.6), 4.6, 1.6, ["PLAN YOUR STOP", "BEFORE THE CLOCK"], col="#1f2a38", ink=("#ffd86b", "#ffffff"), name="plan")
show_at(plan, l[9], None); pop_in(plan, l[9])
string_lights(Ds + V(-17, 23.6, 4.6), Ds + V(17, 23.6, 4.6), n=24)
rico = char("rico", Ds + V(-2.6, 0.2, Z), face=1, expr="determined"); phone_in_hand(rico, side=1)
clerk = char("clerk", Ds + V(-3.6, 2.6, Z), face=-1, expr="happy")
rico.say(l[9], l[11]); rico.gesture(W(9, "Plan"), W(9, "clock"), "point"); rico.gesture(W(9, "Not"), l[10], "raise")
rico.gesture(W(10, "Reserve"), W(10, "never"), "hold"); rico.gesture(W(10, "never"), l[11], "fist"); rico.expr(W(10, "dark"), "angry")
rico.expr(l[11], "sad"); rico.gesture(l[11], l[12], "cover"); rico.expr(l[12], "grin"); rico.say(l[12], T.dur); rico.gesture(W(12, "TruLoader"), T.dur, "point")
clerk.gesture(W(10, "Reserve"), W(10, "never"), "point")
dsp = crowd_fill(Ds + V(6, 18, Z), ["crowd_%02d" % i for i in range(6, 13)], area=(16, 2.5), seed=19); liven(dsp + [clerk], l[9], T.dur, seed=9)
trees(Ds, 30, (32, 60), (-30, 40), 21)
skyline(Ds, n=18, dist=(170, 240), seed=22, color="#c9a3b9"); toon_clouds(Ds, seed=23)
# Jason on the highway set: seen only in his cab window light? keep him in the Hw truck stop shot as a passing glance
D, L_, G = "story_day", "story_late", "story_gold"
cams = [
 (0.0, W(0, "named"), P_(Hw, 4.7, 40, 2.6), dict(size="wide", yaw=180, dist=22, height="high"), "hook", L_),
 (W(0, "named"), W(0, "hauling"), P_(Hw, 4.7, 20, 2.6), dict(size="wide", yaw=-70, dist=14), "arc", L_),
 (W(0, "hauling"), l[1], P_(Hw, 2, 0, 3), dict(size="wide", yaw=0, dist=30, height="high"), "push", L_),
 (l[1], W(1, "needs"), P_(Hw, 4.7, -10, 2.6), dict(size="wide", yaw=-110, dist=16), "pan", L_),
 (W(1, "needs"), l[2], P_(Hw, 27, -8, 2.0), dict(size="wide", yaw=-160, dist=30, height="high"), "crane", L_),
 (l[2], l[3], P_(Hw, 10, 7.75, 6.9), dict(size="medium", yaw=0, dist=9), "push", L_),
 (l[3], W(3, "pulls"), P_(Hw, 27, 5.5, 1.4), dict(size="medium", yaw=0, dist=6), "push", L_),
 (W(3, "pulls"), W(3, "rest"), P_(Gs, -6, 4, 2.4), dict(size="wide", yaw=30, dist=24, height="high"), "arc", L_),
 (W(3, "rest"), l[4], js2, dict(size="medium", yaw=-30, dist=2.8), "push", L_),
 (l[4], W(4, "robbery"), P_(Gs, -6, -10, 1.6), dict(size="wide", yaw=-30, dist=14), "push", L_),
 (W(4, "robbery"), l[5], P_(Gs, 4.5, -6, 2.6), dict(size="medium", yaw=0, dist=7), "push", L_),
 (l[5], W(5, "Jason's"), P_(Lw, 0, 15, 5), dict(size="wide", yaw=0, dist=34, height="high"), "crane", D),
 (W(5, "Jason's"), l[6], P_(Lw, 0, 14.4, 7.0), dict(size="medium", yaw=0, dist=13), "push", D),
 (l[6], W(6, "three"), P_(Lw, 0, 9.5, 1.4), dict(size="wide", yaw=-25, dist=14, height="high"), "arc", D),
 (W(6, "three"), l[7], P_(Lw, -6, 4, 3.0), dict(size="medium", yaw=0, dist=8), "push", D),
 (l[7], l[8], P_(Lw, 6, 4, 3.0), dict(size="medium", yaw=0, dist=8), "push", D),
 (l[8], W(8, "off"), P_(Rp, 4.4, -20, 2.4), dict(size="wide", yaw=180, dist=40, height="high"), "crane", L_),
 (W(8, "off"), l[9], P_(Rp, 2, 0, 2.0), dict(size="wide", yaw=-100, dist=20, height="high"), "pan", L_),
 (l[9], W(9, "clock"), rico, dict(size="medium", yaw=-25, dist=2.8), "push", G),
 (W(9, "clock"), l[10], P_(Ds, -6.5, -3.5, 2.6), dict(size="medium", yaw=0, dist=6.5), "push", G),
 (l[10], W(10, "never"), clerk, dict(size="mcu", yaw=-30, dist=2.0), "push", G),
 (W(10, "never"), l[11], rico, dict(size="mcu", yaw=20, dist=1.9), "push", G),
 (l[11], l[12], P_(Gs, -6, -2, 2.4), dict(size="wide", yaw=-30, dist=26, height="high"), "pull", L_),
 (l[12], T.dur + 0.15, rico, dict(size="medium", yaw=-20, dist=3.0), "orbit", G),
]
for i, (t0, t1, at, kw, mv, lk) in enumerate(cams):
    kw.setdefault("height", "chest"); c = Cam(t0, t1, at, into="cut", look=lk, name="s%02d" % i, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.2)
    elif mv == "pull": c.pull(0.3)
    elif mv == "arc": c.arc(14)
    elif mv == "crane": c.crane(6)
    elif mv == "orbit": c.orbit(-14)
    elif mv == "pan": c.arc(-18)
ink_outlines()
