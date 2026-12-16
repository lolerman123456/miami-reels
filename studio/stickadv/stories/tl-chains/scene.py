# TruLoader: Chain Law (Colorado I-70: commercial vehicles must carry chains Sept 1 - May 31 between Dotsero and
# Morrison; $500 for not chaining when the law is on, $1,000 for blocking the highway; CDOT). Sets: chain-up area,
# the climb with a jackknifed rig, a mountain truck stop at golden hour.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Hw, Gr, Ds = V(0, 0, 0), V(1000, 0, 0), V(0, 1000, 0)
Z = 0.06
l = [L(i)[0] for i in range(14)]
P_ = lambda o, x, y, z: o + V(x, y, z)
SNOW = M("#eef2f7", "snow")
ASPH = M("#4d5259", "paint", var=0.05)
def hwy(O, length=220, seed=1, lot=False):
    """a 3-lane mountain highway along y (x -7..7), snow banks, pines, mountains"""
    box((14, length, 0.05), O, ASPH, bevel=0, name="road")
    for lx in (-2.33, 2.33):
        for y in range(-int(length / 2), int(length / 2), 7): box((0.18, 3.0, 0.06), O + V(lx, y, 0), M("#f4f4f0"), bevel=0, name="lane")
    for sx in (-1, 1): box((0.2, length, 0.06), O + V(sx * 6.8, 0, 0), M("#f2c230"), bevel=0, name="edge")
    box((120, length, 0.04), O + V(0, 0, -0.02), SNOW, bevel=0, name="snowfield")
    for sx in (-1, 1):
        if lot and sx == 1: continue
        for k in range(int(length / 5)): ball(rnd(seed + k).uniform(0.8, 1.4), O + V(sx * rnd(seed + k * 3).uniform(8.2, 9.4), -length / 2 + k * 5, -0.3), SNOW, name="bank")
    rr = rnd(seed)
    for k in range(70):
        x = rr.choice((-1, 1)) * rr.uniform(14 if not lot else 26, 60); y = rr.uniform(-length / 2, length / 2)
        if lot and x > 0 and x < 30: continue
        tree(O + V(x, y, 0), kind="pine", h=rr.uniform(6, 12), seed=seed + k)
    mountains(O, n=11, dist=(120, 190), h=(40, 75), seed=seed + 3)
    toon_clouds(O, seed=seed + 2)
def snowfall(O, area=(30, 50), n=160, seed=1, t0=0.0, t1=None):
    t1 = T.dur if t1 is None else t1; rr = rnd(seed); fl = M("#ffffff", emit=0.6)
    for k in range(n):
        p = O + V(rr.uniform(-area[0] / 2, area[0] / 2), rr.uniform(-area[1] / 2, area[1] / 2), rr.uniform(4, 12))
        f = ball(rr.uniform(0.04, 0.08), p, fl, name="flake"); key_move(f, t0, t1, to=p + V(rr.uniform(-2, 2), 0, -rr.uniform(6, 11)), kind="linear")
# ---------------- Hw: highway + chain-up lot on the right (x 9..22)
hwy(Hw, seed=7, lot=True)
box((14, 70, 0.05), Hw + V(15.5, -10, 0.01), ASPH, bevel=0, name="lot")
for y in range(-44, 26, 5): ball(1.1, Hw + V(23.4, y, -0.3), SNOW, name="lotbank")
gantry = [box((0.35, 0.35, 7.2), Hw + V(sx, 30, 0), M("#5d636b", "metal"), bevel=0, name="gpole") for sx in (-7.6, 7.6)]
box((15.6, 0.4, 0.4), Hw + V(0, 30, 7.0), M("#5d636b", "metal"), bevel=0, name="gbar")
off = board(Hw + V(0, 29.75, 5.8), 8.5, 1.8, ["I-70 WEST", "EISENHOWER TUNNEL 18 MI"], col="#1d6b3a", ink=("#ffffff", "#ffffff"), name="green")
law = board(Hw + V(0, 29.7, 5.8), 8.5, 1.8, ["CHAIN LAW", "IN EFFECT"], col="#1f2a38", ink=("#ffd86b", "#ff4a3a"), name="law")
show_at(off, 0, l[2]); show_at(law, l[2], None); pop_in(law, l[2])
chainsign = board(Hw + V(15.5, -46.2, 2.6), 6.5, 1.4, ["CHAIN UP AREA"], col="#f2c230", ink=("#1f2a38",), name="chainup")
box((0.2, 0.2, 2.0), Hw + V(15.5, -46.3, 0), M("#5d636b", "metal"), bevel=0, name="cpole")
fine = board(Hw + V(7.8, -46.2, 3.0), 7.5, 2.2, ["NO CHAINS: $500", "BLOCK THE ROAD: $1,000"], col="#c0392b", ink=("#ffffff", "#ffd86b"), name="fine")
show_at(fine, l[5], l[8]); pop_in(fine, l[5])
box((0.2, 0.2, 2.0), Hw + V(7.8, -46.3, 0), M("#5d636b", "metal"), bevel=0, name="fpole")
season = board(Hw + V(-3, -46.2, 3.0), 7.0, 1.6, ["MUST CARRY CHAINS", "SEPT 1 - MAY 31"], col="#1f2a38", ink=("#ffd86b", "#ffffff"), name="season")
show_at(season, l[4], l[5]); pop_in(season, l[4])
# Dana's rig: drives west (-y) in the right lane, then pulls into the lot (front ends at y -26.2)
rig = semi(Hw + V(4.7, 70, 0.05), rot=0, cab="#c0392b")
key_move(rig, 0.0, l[2], to=Hw + V(4.7, 16, 0.05), kind="linear")
key_move(rig, l[2], l[3] - 0.2, to=Hw + V(12.5, -20, 0.05), kind="out")
# rookie's rig parked beside it in the lot (x 15.7..18.3, a 1.9 m gap)
rk_rig = semi(Hw + V(17.0, -16, 0.05), rot=0, cab="#f1c40f")
# chains appear on Dana's drive tires while she works
chains = []
for sy in (-5.2, -3.2):
    for sx in (-1.43, 1.43):
        for k in range(5):
            chains.append(box((0.08, 0.12, 1.02), Hw + V(12.5 + sx, -20 + sy - 0.4 + k * 0.2, 0.5), M("#9aa0a8", "metal"), bevel=0, name="chain"))
for c in chains: show_at(c, W(7, "slush"), None)
dana = char("dana", Hw + V(10.3, -24.5, Z), face=1, expr="worried"); dana.hide(0.0); dana.show(l[3] - 0.1)
dana.expr(W(3, "laughs"), "angry"); dana.gesture(W(3, "Chains"), W(3, "fine"), "hips")
dana.expr(l[4], "determined"); dana.gesture(W(4, "carry"), l[5], "point")
dana.expr(l[7], "determined"); dana.gesture(W(7, "work"), W(7, "Cold"), "reach"); dana.gesture(W(7, "Cold"), W(7, "Ten"), "fist")
dana.gesture(W(7, "Ten"), l[8], "reach"); dana.expr(W(7, "slush"), "happy")
rookie = char("rookie", Hw + V(14.8, -28.2, Z), face=-1, expr="smug")
rookie.expr(W(3, "laughs"), "laugh"); rookie.say(W(3, "Chains"), l[4]); rookie.gesture(W(3, "Chains"), W(3, "tires"), "shrug")
rookie.gesture(W(3, "tires"), W(3, "fine"), "point"); rookie.gesture(W(3, "fine"), l[4], "wave")
rookie.expr(l[5], "smug"); rookie.walk(l[7], l[8], Hw + V(14.8, -20, Z)); rookie.hide(l[8])
others = crowd_fill(Hw + V(20.2, -32, Z), ["crowd_%02d" % i for i in range(1, 6)], area=(2.2, 10), seed=3)
liven(others, 0, T.dur, seed=4)
semi(Hw + V(20.5, 6, 0.05), rot=0, cab="#2e9a6a")
snowfall(Hw + V(12, -24, 0), area=(26, 30), n=180, seed=3, t0=l[1] - 1.0)
snowfall(Hw + V(4, 20, 0), area=(24, 40), n=110, seed=8, t0=l[1] - 1.0)
# ---------------- Gr: the climb, a jackknifed rig across the left two lanes
hwy(Gr, seed=19)
stuck = semi(Gr + V(-1.6, -10, 0.05), rot=30, cab="#f1c40f")      # spans x ~ -8.1..2.6, y ~ -16.5..0.4
for k, (x, y, c) in enumerate([(-4.7, 8, "#2f6fd6"), (0, 9, "#e8e8e8"), (-4.7, 15, "#d23c3c"), (0, 16.5, "#2e9a6a"),
                                (-4.7, 22, "#8e44ad"), (0, 24, "#f2c230"), (-4.7, 29, "#e8e8e8"), (0, 31.5, "#d23c3c")]):
    car(Gr + V(x, y, 0.05), rot=0, col=c)
semi(Gr + V(-4.7, 42, 0.05), rot=0, cab="#16a085"); semi(Gr + V(0, 44, 0.05), rot=0, cab="#8e44ad")
cop = car(Gr + V(-2.5, -25, 0.05), rot=0, col="#1f2a38")
for k, cl in enumerate(("#ff3030", "#3a6bff")):
    bar = box((0.7, 0.3, 0.18), Gr + V(-2.85 + k * 0.7, -25.15, 1.85), M(cl, emit=4), bevel=0.03, name="lightbar")
blk = board(Gr + V(-2.0, -32.2, 3.0), 8, 1.6, ["HIGHWAY BLOCKED"], col="#c0392b", ink=("#ffffff",), name="blocked")
show_at(blk, l[10], l[12]); pop_in(blk, l[10])
rig2 = semi(Gr + V(4.7, 92, 0.05), rot=0, cab="#c0392b")
key_move(rig2, l[8], l[10], to=Gr + V(4.7, 34, 0.05), kind="out")
key_move(rig2, l[11], l[12] + 0.6, to=Gr + V(4.7, -52, 0.05), kind="linear")
rk2 = char("rookie", Gr + V(-0.8, -19.2, Z), face=1, expr="sad")
rk2.expr(W(9, "Sideways"), "worried"); rk2.gesture(W(9, "Sideways"), l[10], "facepalm"); rk2.gesture(l[10], W(10, "trooper"), "shrug")
rk2.expr(W(10, "writing"), "sad"); rk2.gesture(W(11, "past"), l[12], "scratch"); rk2.expr(W(12, "thousand"), "dizzy")
tp = char("trooper", Gr + V(1.4, -21.6, Z), face=-1, expr="angry")
tp.gesture(W(10, "trooper"), W(10, "writing"), "point"); tp.gesture(W(10, "writing"), l[12], "hold"); tp.say(W(10, "writing"), l[11])
tick = board(Gr + V(1.4, -22.4, 2.5), 1.4, 0.9, ["$1,000"], col="#f4f4f0", ink=("#c0392b",), name="ticket")
show_at(tick, W(10, "writing"), l[13]); pop_in(tick, W(10, "writing"))
mot = crowd_fill(Gr + V(-10.5, 14, Z), ["crowd_%02d" % i for i in range(6, 12)], area=(2.5, 16), seed=12)
liven(mot, l[9], l[13], seed=7)
for p in mot: p.expr(l[10], "angry")
snowfall(Gr + V(0, -12, 0), area=(26, 40), n=200, seed=21)
snowfall(Gr + V(4, 30, 0), area=(20, 40), n=100, seed=22)
# ---------------- Ds: mountain truck stop at golden hour
box((90, 60, 0.04), Ds + V(0, 5, -0.01), SNOW, bevel=0, name="snowyard")
box((60, 30, 0.05), Ds + V(0, 2, 0), ASPH, bevel=0, name="pad")
warehouse(Ds + V(0, 19, 0), w=40, h=8, doors=4)
board(Ds + V(0, 18.8, 6.2), 12, 1.6, ["SUMMIT TRUCK STOP · OPEN 24H"], col="#1f2a38", ink=("#ffd86b",), name="tsign")
for x, c in [(-14, "#2e9a6a"), (14, "#2f6fd6")]: semi(Ds + V(x, 8, 0.05), rot=180, cab=c)
semi(Ds + V(0, 8, 0.05), rot=180, cab="#c0392b")
string_lights(Ds + V(-18, 18.6, 5.2), Ds + V(18, 18.6, 5.2), n=26)
for x in (-34, -28, 28, 34):
    for k in range(4): tree(Ds + V(x + k % 2 * 2, 4 + k * 6, 0), kind="pine", h=7 + k, seed=x + k)
mountains(Ds, n=11, dist=(120, 190), h=(40, 75), seed=31); toon_clouds(Ds, seed=32)
dana2 = char("dana", Ds + V(-5.0, 0.5, Z), face=1, expr="happy")
pal = char("crowd_03", Ds + V(-3.2, 1.2, Z), face=-1, expr="happy")
dana2.say(l[12], l[13]); dana2.gesture(W(12, "nothing"), W(12, "Skipping"), "shrug"); dana2.gesture(W(12, "thousand"), l[13], "raise")
dana2.expr(l[13], "grin"); dana2.say(l[13], T.dur); dana2.gesture(W(13, "TruLoader"), T.dur, "point")
dsk = crowd_fill(Ds + V(7, 14, Z), ["crowd_%02d" % i for i in range(7, 13)], area=(14, 2.5), seed=17); liven(dsk + [pal], l[12], T.dur, seed=9)
D, G = "story_day", "story_gold"
cams = [
 (0.0, W(0, "west"), P_(Hw, 4.7, 42, 2.6), dict(size="wide", yaw=180, dist=20, height="high"), "hook", D),
 (W(0, "west"), l[1], P_(Hw, 2, 30, 4.0), dict(size="wide", yaw=0, dist=24), "push", D),
 (l[1], W(1, "Fast"), P_(Hw, 4.7, 24, 4.0), dict(size="medium", yaw=0, dist=9), "pull", D),
 (W(1, "Fast"), l[2], P_(Hw, 6, 12, 2.0), dict(size="wide", yaw=60, dist=12), "arc", D),
 (l[2], W(2, "law"), P_(Hw, 0, 29.7, 5.8), dict(size="medium", yaw=0, dist=10), "push", D),
 (W(2, "law"), l[3], P_(Hw, 14, -18, 2.0), dict(size="wide", yaw=-150, dist=26, height="high"), "push", D),
 (l[3], W(3, "Chains"), dana, dict(size="medium", yaw=-30, dist=2.8), "push", D),
 (W(3, "Chains"), W(3, "fine"), rookie, dict(size="mcu", yaw=30, dist=2.0), "push", D),
 (W(3, "fine"), l[4], P_(Hw, 12.6, -28, 1.6), dict(size="wide", yaw=0, dist=6.5), "pull", D),
 (l[4], W(4, "every"), P_(Hw, -3, -46.2, 3.0), dict(size="medium", yaw=0, dist=8), "push", D),
 (W(4, "every"), l[5], dana, dict(size="mcu", yaw=-35, dist=2.0), "push", D),
 (l[5], W(5, "five"), P_(Hw, 7.8, -46.2, 3.4), dict(size="medium", yaw=0, dist=8.5), "push", D),
 (W(5, "five"), l[6], rookie, dict(size="mcu", yaw=40, dist=2.0), "push", D),
 (l[6], W(6, "jumps"), P_(Gr, -1.6, -8, 2.0), dict(size="wide", yaw=150, dist=24, height="high"), "crane", D),
 (W(6, "jumps"), l[7], P_(Hw, 7.8, -46.2, 3.0), dict(size="medium", yaw=-15, dist=7), "push", D),
 (l[7], W(7, "Cold"), dana, dict(size="full", yaw=-20, dist=3.4), "push", D),
 (W(7, "Cold"), W(7, "Ten"), dana, dict(size="mcu", yaw=-25, dist=1.8), "push", D),
 (W(7, "Ten"), l[8], P_(Hw, 11.1, -23.7, 0.8), dict(size="medium", yaw=-90, dist=3.0), "push", D),
 (l[8], l[9], P_(Gr, 4.7, 60, 2.6), dict(size="wide", yaw=150, dist=22, height="high"), "pull", D),
 (l[9], W(9, "him"), P_(Gr, 4.7, 40, 2.4), dict(size="wide", yaw=120, dist=13), "push", D),
 (W(9, "him"), W(9, "Sideways"), rk2, dict(size="mcu", yaw=-30, dist=2.2), "push", D),
 (W(9, "Sideways"), l[10], P_(Gr, -2.5, -8, 1.8), dict(size="wide", yaw=-150, dist=26, height="high"), "crane", D),
 (l[10], W(10, "trooper"), P_(Gr, -2, 2, 1.5), dict(size="wide", yaw=180, dist=40, height="high"), "push", D),
 (W(10, "trooper"), l[11], tp, dict(size="medium", yaw=40, dist=2.8), "push", D),
 (l[11], W(11, "chains"), P_(Gr, 4.7, -5, 2.0), dict(size="wide", yaw=110, dist=11, height="high"), "pan", D),
 (W(11, "chains"), l[12], P_(Gr, 4.7, -30, 1.4), dict(size="wide", yaw=60, dist=9), "push", D),
 (l[12], W(12, "Skipping"), dana2, dict(size="medium", yaw=-25, dist=2.8), "push", G),
 (W(12, "Skipping"), l[13], rk2, dict(size="mcu", yaw=35, dist=2.0), "push", D),
 (l[13], T.dur + 0.15, dana2, dict(size="full", yaw=-20, dist=4.2), "orbit", G),
]
for i, (t0, t1, at, kw, mv, lk) in enumerate(cams):
    kw.setdefault("height", "chest"); c = Cam(t0, t1, at, into="cut", look=lk, name="s%02d" % i, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.2)
    elif mv == "pull": c.pull(0.3)
    elif mv == "arc": c.arc(14)
    elif mv == "crane": c.crane(6)
    elif mv == "orbit": c.orbit(-14)
    elif mv == "track": c.track(-3)
    elif mv == "pan": c.arc(-18)
ink_outlines()
