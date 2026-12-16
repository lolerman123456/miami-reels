# TruLoader: The Can Opener (Durham NC, Gregson St Norfolk Southern bridge "11foot8": 11 ft 8 in clearance, raised to
# 12 ft 4 in in Oct 2019, still struck; standard US dry van 13 ft 6 in). Downtown bridge street, flashback copy, dock.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
St, Fb, Dk = V(0, 0, 0), V(1000, 0, 0), V(0, 1000, 0)
Z = 0.06
l = [L(i)[0] for i in range(14)]
P_ = lambda o, x, y, z: o + V(x, y, z)
def bridge_street(O, seed):
    mroad(O, length=200, width=9)
    city_block(O, side=1, n=7, y0=-20, step=14, seed=seed); city_block(O, side=-1, n=7, y0=-20, step=14, seed=seed + 9)
    street_dressing(O, y0=-30, y1=40, side=1, x=7.6, seed=seed); street_dressing(O, y0=-30, y1=40, side=-1, x=7.6, seed=seed + 1)
    # rail bridge across the road at y=-40: underside 3.56 m (11 ft 8 in)
    box((30, 2.2, 1.3), O + V(0, -40, 3.56), M("#3a3d44", "metal"), bevel=0.04, name="beam")
    for x in range(-14, 15, 2): box((0.25, 2.3, 0.3), O + V(x, -40, 4.86), M("#5c4030", "wood"), bevel=0, name="tie")
    for sx in (-1, 1): box((30, 0.15, 0.15), O + V(0, -40 + sx * 0.6, 5.16), M("#9aa0a8", "metal"), bevel=0, name="rail")
    for sx in (-1, 1): box((2.2, 3.4, 4.9), O + V(sx * 10.5, -40, 0), M("#8a6a58", "brick"), bevel=0.03, name="abut")
    box((30, 1.6, 0.4), O + V(0, -38.7, 3.05), M("#d6dbe0", "metal"), bevel=0.02, name="crash_beam")
    for k in range(6): box((1.0, 0.05, 0.4), O + V(-7.5 + k * 3, -37.88, 3.05), M("#f2c230", emit=0.3), bevel=0, name="stripe")
    toon_clouds(O, seed=seed + 2)
bridge_street(St, 11); bridge_street(Fb, 23)
clr = board(St + V(0, -41.25, 4.1), 6, 0.9, ["CLEARANCE 11'8\""], col="#f2c230", ink=("#1f2a38",), name="clr")
clr2 = board(St + V(0, -41.3, 4.1), 6, 0.9, ["CLEARANCE 12'4\""], col="#f2c230", ink=("#1f2a38",), name="clr2")
show_at(clr, 0, W(7, "raised")); show_at(clr2, W(7, "raised"), None); pop_in(clr2, W(7, "raised"))
# flashing over-height sign on the right sidewalk, 15 m before the bridge
box((0.15, 0.15, 3.0), St + V(5.4, -24, 0.16), M("#2b2d33", "metal"), bevel=0, name="pole")
warn = board(St + V(5.4, -24.1, 3.0), 3.2, 1.3, ["OVERHEIGHT", "MUST TURN"], col="#1f2a38", ink=("#ff4a3a", "#ffd86b"), name="warn")
t = l[8]
while t < l[10]:
    lamp = ball(0.22, St + V(5.4 + 1.9, -24.15, 3.65), M("#ff4a3a", emit=4), name="flash"); show_at(lamp, t, t + 0.25); t += 0.5
# parked cars on the far lane, well clear of the truck lane (truck x -2.8..-0.2, cars x 2.7..4.5)
for k, y in enumerate((-12, 2, 9, 22)): car(St + V(3.6, y, 0.05), rot=180, col=["#d23c3c", "#2e9a6a", "#e8e8e8", "#2f6fd6"][k])
# Marcus's rig: faces -y, front at at.y-6.2
rig = semi(St + V(-1.5, 46, 0.05), rot=0, cab="#2f6fd6")
key_move(rig, 0.0, l[3], to=St + V(-1.5, 6, 0.05), kind="linear")
key_move(rig, l[8], W(9, "stops"), to=St + V(-1.5, -14, 0.05), kind="out")      # front stops at y -20.2, 18 m short of the beam
key_move(rig, l[12], l[13], to=St + V(-1.5, 30, 0.05), kind="in")                # backs out the way he came
gps = board(St + V(-6.2, 20, 2.4), 3.4, 1.4, ["TURN LEFT", "SAVES 8 MIN"], col="#1f2a38", ink=("#4f9bff", "#ffffff"), name="gps")
show_at(gps, l[1], l[2]); pop_in(gps, l[1])
mk = char("marcus", St + V(-3.4, -18.5, Z), face=-1, expr="neutral"); mk.hide(0.0); mk.show(W(9, "Gets"))
mk.walk(W(9, "Gets"), W(9, "Reads"), St + V(-3.6, -33, Z)); mk.expr(W(9, "Reads"), "shocked"); mk.gesture(W(9, "Reads"), W(9, "laughs"), "point")
mk.expr(W(9, "laughs"), "laugh"); mk.gesture(W(9, "laughs"), l[10], "facepalm")
mk.expr(l[10], "determined"); mk.say(l[10], l[12]); mk.gesture(W(10, "GPS"), W(10, "thirteen"), "hold"); mk.gesture(W(10, "thirteen"), l[11], "raise")
mk.gesture(W(11, "truck"), W(11, "Read"), "point"); mk.gesture(W(11, "Read"), W(11, "Never"), "point"); mk.gesture(W(11, "Never"), l[12], "fist")
mk.walk(l[12], l[12] + 1.6, St + V(-3.4, -18.5, Z)); mk.hide(l[12] + 1.7)
loc = char("local", St + V(-6.4, -30, 0.16), face=1, expr="smug")
loc.gesture(l[3], W(3, "opener"), "point"); loc.say(l[3], l[4]); loc.expr(W(9, "laughs"), "laugh"); loc.gesture(W(9, "laughs"), l[10], "wave")
walkers = crowd_fill(St + V(6.6, -8, 0.16), ["crowd_%02d" % i for i in range(1, 6)], area=(1.4, 18), seed=4)
walkers2 = crowd_fill(St + V(-6.6, 10, 0.16), ["crowd_%02d" % i for i in range(6, 10)], area=(1.4, 16), seed=6)
liven(walkers + walkers2 + [loc], 0, T.dur, seed=5)
# ---- Fb: flashback, a box van that didn't make it (roof peeled back)
vt = M("#f4f4f0", "paint", var=0.03)
van = group([box((2.5, 7.0, 2.4), Fb + V(0, -33.4, 1.2), vt, bevel=0.06, name="vanbox"),
             box((2.4, 2.4, 2.0), Fb + V(0, -28.6, 0.6), M("#c0392b", "paint"), bevel=0.2, name="vancab"),
             box((2.1, 0.08, 0.9), Fb + V(0, -27.38, 1.7), M("#1f2a38", "glass"), bevel=0.04, name="vanws")]
            + [cyl(0.45, 0.4, Fb + V(sx, sy, 0.45), M("#1b1b1f"), axis="X", origin="center", seg=20, name="tire") for sx in (-1.1, 1.1) for sy in (-29, -35)],
            "van", at=Fb + V(0, -31, 0))
flap = box((2.5, 2.2, 0.08), Fb + V(0, -36.4, 3.6), M("#e9ecef", "metal"), bevel=0.01, name="flap")
flap.rotation_euler = (math.radians(-35), 0, 0)
for k in range(10): ball(0.12, Fb + V(-1 + (k * 0.37) % 2, -36.6 - (k % 3) * 0.3, 0.12), M("#c8ccd2", "metal"), name="debris")
show_at(flap, W(6, "Roofs"), None); pop_in(flap, W(6, "Roofs"))
stat = board(Fb + V(0, -41.25, 4.3), 7.5, 1.0, ["TRAILER 13'6\"  ·  BRIDGE 11'8\""], col="#c0392b", ink=("#ffffff",), name="stat")
show_at(stat, l[5], None); pop_in(stat, l[5])
crowdfb = crowd_fill(Fb + V(6.6, -26, 0.16), ["crowd_%02d" % i for i in range(10, 15)], area=(1.4, 8), seed=9); liven(crowdfb, l[4], l[8], seed=2)
for p in crowdfb: p.expr(W(6, "Roofs"), "shocked")
# ---- Dk: delivery dock at golden hour
box((90, 60, 0.05), Dk + V(0, 5, 0), M("#8f9196", "stone", scale=1.3), bevel=0, name="yard")
warehouse(Dk + V(0, 19, 0), w=50, h=10, doors=6)
board(Dk + V(0, 18.8, 7.4), 11, 1.5, ["DURHAM FOODS · DOCK 4"], col="#1f2a38", ink=("#ffd86b",))
for x, c in [(-16, "#2e9a6a"), (16, "#8e44ad")]: semi(Dk + V(x, 10, Z), rot=180, cab=c)
semi(Dk + V(0, 10, Z), rot=180, cab="#2f6fd6")
ontime = board(Dk + V(-7, 18.7, 3.2), 5.5, 1.8, ["DELIVERED", "ON TIME"], col="#2e9a6a", ink=("#ffffff", "#ffd86b"), name="ontime")
show_at(ontime, W(12, "time"), None); pop_in(ontime, W(12, "time"))
mk2 = char("marcus", Dk + V(-3.4, 2.5, Z), face=1, expr="happy")
clerk = char("clerk", Dk + V(-1.6, 3.2, Z), face=-1, expr="happy")
mk2.gesture(W(12, "time"), l[13], "raise"); clerk.gesture(W(12, "time"), l[13], "wave")
mk2.expr(l[13], "grin"); mk2.say(l[13], T.dur); mk2.gesture(W(13, "TruLoader"), T.dur, "point")
dock = crowd_fill(Dk + V(6, 14.5, Z), ["crowd_%02d" % i for i in range(1, 7)], area=(14, 2.5), seed=17); liven(dock + [clerk], l[12], T.dur, seed=9)
for x in (-24, 24): nature(Dk + V(x, 0, Z), size=(8, 30), n=120, seed=int(x + 80))
skyline(Dk, n=20, dist=(170, 240), seed=41, color="#c9a3b9"); toon_clouds(Dk, seed=42)
D, G = "story_day", "story_gold"
cams = [
 (0.0, W(0, "downtown"), P_(St, -1.5, 30, 2.8), dict(size="wide", yaw=0, dist=22), "hook", D),
 (W(0, "downtown"), l[1], P_(St, -1.5, 30, 2.4), dict(size="wide", yaw=90, dist=9), "push", D),
 (l[1], l[2], P_(St, -6.2, 20, 3.1), dict(size="medium", yaw=0, dist=5), "push", D),
 (l[2], W(2, "bridge"), P_(St, 0, -30, 2.5), dict(size="wide", yaw=180, dist=14), "push", D),
 (W(2, "bridge"), l[3], P_(St, 0, -38.5, 3.8), dict(size="wide", yaw=0, dist=14), "crane", D),
 (l[3], l[4], loc, dict(size="medium", yaw=-30, dist=2.8), "push", D),
 (l[4], l[5], P_(St, 0, -41.25, 4.5), dict(size="medium", yaw=0, dist=8), "push", D),
 (l[5], W(6, "math"), P_(Fb, 0, -41.25, 4.5), dict(size="medium", yaw=0, dist=9), "push", D),
 (W(6, "math"), W(6, "Roofs"), P_(Fb, 0, -32, 2.4), dict(size="wide", yaw=-30, dist=14), "arc", D),
 (W(6, "Roofs"), l[7], P_(Fb, 0, -36, 3.4), dict(size="medium", yaw=40, dist=7), "push", D),
 (l[7], W(7, "Trucks"), P_(St, 0, -41.3, 4.5), dict(size="medium", yaw=0, dist=8), "push", D),
 (W(7, "Trucks"), l[8], P_(Fb, 0, -34, 2.4), dict(size="wide", yaw=-150, dist=13), "arc", D),
 (l[8], W(8, "height"), P_(St, 5.4, -24.1, 3.6), dict(size="medium", yaw=-20, dist=6), "push", D),
 (W(8, "height"), l[9], P_(St, -1.5, -12, 2.6), dict(size="wide", yaw=0, dist=18), "push", D),
 (l[9], W(9, "Reads"), mk, dict(size="full", yaw=-90, dist=4.5), "track", D),
 (W(9, "Reads"), W(9, "laughs"), P_(St, -2, -36, 3.8), dict(size="wide", yaw=180, dist=8), "push", D),
 (W(9, "laughs"), l[10], mk, dict(size="mcu", yaw=-20, dist=1.9), "push", D),
 (l[10], W(10, "thirteen"), mk, dict(size="medium", yaw=25, dist=2.8), "arc", D),
 (W(10, "thirteen"), l[11], P_(St, -2.5, -26, 2.6), dict(size="wide", yaw=-160, dist=11), "push", D),
 (l[11], W(11, "Read"), mk, dict(size="mcu", yaw=-30, dist=2.0), "push", D),
 (W(11, "Read"), W(11, "Never"), P_(St, 5.4, -24.1, 3.6), dict(size="medium", yaw=20, dist=6), "push", D),
 (W(11, "Never"), l[12], mk, dict(size="medium", yaw=15, dist=2.6), "push", D),
 (l[12], W(12, "long"), P_(St, -1.5, -6, 2.6), dict(size="wide", yaw=30, dist=14), "pull", D),
 (W(12, "long"), l[13], P_(Dk, -2.5, 3, 1.5), dict(size="wide", yaw=-15, dist=8), "push", G),
 (l[13], T.dur + 0.15, mk2, dict(size="medium", yaw=-20, dist=3.0), "orbit", G),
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
ink_outlines()
