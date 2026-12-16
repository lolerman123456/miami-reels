# TruLoader: The Tug Test (FMCSA CDL manual, coupling: tug test in low gear with trailer brakes set, then get out and
# look: no space between upper and lower fifth wheel, locking jaws closed around the kingpin). Dawn dock yard + a highway.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Dc, Hw = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
l = [L(i)[0] for i in range(14)]
# ---- Dc: distribution-centre yard at dawn
box((120, 90, 0.05), Dc + V(0, 5, 0), M("#8f9196", "stone", scale=1.3), bevel=0, name="yard")
for x in range(-30, 31, 5): box((0.15, 14, 0.06), Dc + V(x, 12, 0), M("#f2c230"), bevel=0, name="stall_line")
warehouse(Dc + V(0, 19, 0), w=60, h=10, doors=8)
board(Dc + V(0, 18.8, 7.4), 12, 1.6, ["MIAMI DISTRIBUTION CENTER"], col="#1f2a38", ink=("#ffd86b",))
tug_b = board(Dc + V(-14, 18.7, 3.4), 7, 3.2, ["TUG TEST", "NO GAP  ·  JAWS LOCKED"], col="#1769ff", ink=("#ffffff", "#ffd86b"))
show_at(tug_b, l[10] - 0.1, None)
# other rigs parked at the dock
for x, c in [(-22, "#2f6fd6"), (-11, "#2e9a6a"), (11, "#8e44ad"), (22, "#c0392b")]: semi(Dc + V(x, 3, Z), rot=180, cab=c)
# Danny's trailer (separate so its nose can drop) + tractor
TR = M("#f4f4f0", "paint", var=0.03)
trl = group([box((2.6, 13.5, 2.9), Dc + V(0, 10, 1.25), TR, bevel=0.06, name="trailer"),
             box((2.65, 13.6, 0.35), Dc + V(0, 10, 1.0), M("#8d939b"), bevel=0.02, name="tbase"),
             text3d("FRESH FOODS", Dc + V(-1.32, 10, 2.7), size=0.9, mat=M("#2e9a6a"), depth=0.03, rot=(90, 0, -90)),
             cyl(0.08, 0.3, Dc + V(0, 3.9, 0.7), M("#5c5f66", "metal"), seg=12, name="kingpin")]
            + [cyl(0.5, 0.45, Dc + V(sx, sy, 0.5), M("#1b1b1f"), axis="X", origin="center", seg=20, name="tire") for sx in (-1.15, 1.15) for sy in (13.5, 15.0)]
            + [box((0.15, 0.15, 0.9), Dc + V(sx, 5.5, 0.35), M("#5c5f66", "metal"), bevel=0, name="leg") for sx in (-1, 1)],
            "trl", at=Dc + V(0, 14.2, 0.5))
key_move(trl, W(9, "slams") - 0.25, W(9, "slams") + 0.1, rot=(5.5, 0, 0), kind="in")
key_move(trl, l[11] - 0.05, l[11], rot=(0, 0, 0), kind="linear")
cab = M("#e8562a", "paint", var=0.04)
trac = group([box((2.5, 3.2, 2.4), Dc + V(0, -0.5, 0.9), cab, bevel=0.2, name="cab"),
              box((2.4, 1.6, 1.2), Dc + V(0, 0.5, 3.3), cab, bevel=0.2, name="cab_top"),
              box((2.1, 0.08, 1.0), Dc + V(0, -2.12, 2.2), M("#1f2a38", "glass"), bevel=0.04, name="ws"),
              box((2.2, 0.2, 0.9), Dc + V(0, -2.15, 1.0), M("#c8ccd2", "metal"), bevel=0.05, name="grille"),
              box((1.1, 4.2, 0.35), Dc + V(0, 2.4, 0.7), M("#2b2b33", "metal"), bevel=0.02, name="frame"),
              cyl(0.75, 0.15, Dc + V(0, 3.9, 1.05), M("#3a3d44", "metal"), seg=24, name="fifth_wheel"),
              cyl(0.12, 2.8, Dc + V(1.35, 1.1, 1.0), M("#c8ccd2", "metal"), seg=12, name="stack")]
             + [cyl(0.5, 0.45, Dc + V(sx, sy, 0.5), M("#1b1b1f"), axis="X", origin="center", seg=20, name="tire") for sx in (-1.15, 1.15) for sy in (-1.2, 3.0, 4.4)],
             "trac", at=Dc + V(0, 1, 0))
key_move(trac, l[1], l[2], to=Dc + V(0, 1, 0), kind="out")
key_move(trac, l[8] + 0.2, W(9, "slams") - 0.3, to=Dc + V(0, -3.5, 0), kind="in")
key_move(trac, l[11] - 0.05, l[11], to=Dc + V(0, 1, 0), kind="linear")
key_move(trac, W(11, "rolls"), l[13], to=Dc + V(0, -30, 0), kind="in")
key_move(trl, W(11, "rolls"), l[13], to=Dc + V(0, -30 + 13.2, 0.5), kind="in")
# fifth wheel close-up insert: jaws open, then locked
jaw_open = group([box((0.25, 0.4, 0.12), Dc + V(sx, 4.25, 1.15), M("#f2c230"), bevel=0.02, name="jaw") for sx in (-0.35, 0.35)], "jo")
jaw_lock = group([box((0.25, 0.4, 0.12), Dc + V(sx, 4.25, 1.15), M("#2ee66b", emit=0.6), bevel=0.02, name="jawl") for sx in (-0.14, 0.14)], "jl")
show_at(jaw_open, 0, l[10] + 1.2); show_at(jaw_lock, l[10] + 1.2, None)
dn = char("danny", Dc + V(-2.2, -1.0, Z), face=1, expr="neutral")
dn.walk(0.0, l[1], Dc + V(-2.2, 0.8, Z)); dn.expr(W(1, "late"), "worried"); dn.gesture(W(1, "late"), l[2], "scratch")
dn.expr(W(2, "click"), "smug"); dn.gesture(W(2, "good"), l[3], "hips")
dn.walk(l[3], W(3, "climbs"), Dc + V(-1.6, 4.5, Z)); dn.gesture(W(3, "air"), W(3, "cranks"), "reach"); dn.gesture(W(3, "cranks"), W(3, "climbs"), "hold")
dn.walk(W(3, "climbs"), l[4], Dc + V(-1.7, -0.6, Z))
ray = char("ray", Dc + V(-9, -3, Z), face=1, expr="neutral")
ray.walk(l[4], W(4, "taps"), Dc + V(-3.3, -1.2, Z)); ray.gesture(W(4, "taps"), l[5], "point")
ray.say(l[5], W(5, "Danny")); dn.say(W(5, "laughs"), l[6]); dn.expr(W(5, "laughs"), "laugh"); dn.gesture(W(5, "clicked"), l[6], "shrug")
ray.gesture(l[6], l[7], "point"); ray.say(W(6, "Humor"), l[7]); ray.expr(W(6, "Humor"), "smug")
cup = cyl(0.05, 0.12, Dc + V(-3.05, -1.45, 0.95), M("#f4f4f0"), seg=12, name="cup"); show_at(cup, W(4, "taps"), None)
dn.expr(W(8, "slides"), "shocked"); dn.gag(W(9, "slams"), l[10], "exclaim"); ray.expr(W(9, "slams"), "worried")
dn.expr(W(11, "tugs"), "determined"); dn.gesture(W(11, "looks"), W(11, "rolls"), "point"); ray.expr(l[12], "happy"); ray.gesture(l[12], l[13], "raise")
ray.hide(l[13]); dn.hide(l[13])
lumpers = crowd_fill(Dc + V(8, 15.5, 1.3), ["crowd_%02d" % i for i in range(1, 8)], area=(14, 2), seed=5)
lumpers += crowd_fill(Dc + V(-14, 12, Z), ["crowd_%02d" % i for i in range(8, 13)], area=(5, 4), seed=6)
liven(lumpers, 0, T.dur, seed=8)
for p in lumpers[:6]: p.expr(W(9, "slams"), "shocked"); p.gesture(W(9, "slams"), l[10], "cover")
lp = char("lumper", Dc + V(4.5, 13.5, 1.3), face=-1, expr="neutral"); lp.gesture(l[0], l[1], "wave"); lp.expr(W(9, "slams"), "shocked")
for x in (-34, 34): nature(Dc + V(x, 0, Z), size=(6, 40), n=110, seed=int(x + 80)); tree(Dc + V(x, -10, Z), kind="round", h=5, seed=int(x + 3))
for (x, y) in [(-6, 15), (6, 16), (-8, 17)]: box((1.2, 1.0, 0.15), Dc + V(x, y, Z), M("#a0763c", "planks"), bevel=0.01, name="pallet")
for x in (-28, 28): lamp_post(Dc + V(x, -4, Z), lit=True)
skyline(Dc, n=30, dist=(160, 240), seed=21, color="#c9a3b9"); mountains(Dc, n=8, seed=9); toon_clouds(Dc, seed=2)
# ---- Hw: highway roll-out, Danny by his rig at golden light
mroad(Hw, length=400, width=12)
semi(Hw + V(-3, 20, Z), rot=180, cab="#e8562a")
board(Hw + V(9, 34, 7), 9, 3, ["FIND YOUR NEXT LOAD", "TRULOADER"], col="#1769ff", ink=("#ffffff", "#ffd86b"))
cyl(0.25, 7, Hw + V(9, 34.2, 0), M("#8d939b", "metal"), name="bbpole")
nature(Hw + V(9, 20, 0.17), size=(4, 40), n=120, seed=44); nature(Hw + V(-9, 20, 0.17), size=(4, 40), n=120, seed=45)
for y in (0, 14, 28): tree(Hw + V(11, y, 0.17), kind="round", h=4.5, seed=y + 1); tree(Hw + V(-11, y, 0.17), kind="round", h=4.5, seed=y + 2)
skyline(Hw, n=26, dist=(170, 240), seed=5, color="#c9b3a3"); mountains(Hw, n=8, seed=7); toon_clouds(Hw, seed=8)
de = char("danny", Hw + V(-0.4, 12.5, 0.06), face=1, expr="happy"); de.hide(0.0); de.show(l[12] - 0.1)
de.gesture(l[13], W(13, "TruLoader"), "point"); de.gesture(W(13, "TruLoader"), T.dur, "raise"); de.expr(W(13, "TruLoader"), "grin"); de.say(l[13], T.dur)
P_ = lambda o, x, y, z: o + V(x, y, z)
G, Mo = "story_gold", "story_morning"
Cam(0.0, l[1], P_(Dc, 0, 6, 2.5), size="wide", height="chest", yaw=15, dist=26, look=Mo, name="hook").hook(0.9).arc(-8)
Cam(l[1], W(1, "late"), dn, size="medium", height="chest", yaw=-30, dist=3.4, into="cut", look=Mo, name="danny").push(0.2)
Cam(W(1, "late"), l[2], P_(Dc, 0, 1, 1.6), size="wide", height="chest", yaw=-35, dist=13, into="cut", look=Mo, name="backs").track(2)
Cam(l[2], l[3], P_(Dc, 0, 4.0, 2.4), size="medium", height="chest", yaw=-55, dist=6.5, into="cut", look=Mo, name="click").push(0.25)
Cam(l[3], W(3, "climbs"), dn, size="full", height="chest", yaw=-70, dist=4.5, into="cut", look=Mo, name="hookup").follow(dn)
Cam(W(3, "climbs"), l[4], P_(Dc, -1.8, -0.6, 1.5), size="medium", height="chest", yaw=-40, dist=4, into="cut", look=Mo, name="cab")
Cam(l[4], l[5], ray, size="full", height="chest", yaw=-30, dist=5, into="cut", look=Mo, name="ray").follow(ray)
Cam(l[5], W(5, "laughs"), ray, size="medium", height="chest", yaw=-25, dist=2.8, into="cut", look=Mo, name="tug?").push(0.15)
Cam(W(5, "laughs"), l[6], dn, size="medium", height="chest", yaw=180, dist=3.0, into="cut", look=Mo, name="laugh").push(0.15)
Cam(l[6], l[7], P_(Dc, 0, 4.0, 1.5), size="medium", height="chest", yaw=-40, dist=5, into="cut", look=Mo, name="point5th").arc(15)
Cam(l[7], l[8], P_(Dc, 0, 2, 1.6), size="wide", height="chest", yaw=240, dist=12, into="cut", look=Mo, name="pull").track(2)
Cam(l[8], W(9, "landing"), P_(Dc, 0, 4, 3.5), size="wide", height="chest", yaw=-35, dist=18, into="cut", look=Mo, name="slide")
Cam(W(9, "landing"), l[10], P_(Dc, 0, 5, 3.0), size="wide", height="chest", yaw=-40, dist=15, into="cut", look=Mo, name="drop").shake(W(9, "slams"))
Cam(l[10], W(10, "No"), P_(Dc, -14, 18.7, 5.0), size="wide", height="chest", yaw=0, dist=12, into="cut", look=Mo, name="manual").push(0.2)
Cam(W(10, "No"), l[11], dn, size="medium", height="chest", yaw=-40, dist=2.6, into="cut", look=Mo, name="jaws").push(0.2)
Cam(l[11], l[12], P_(Dc, 0, -10, 2.0), size="wide", height="chest", yaw=10, dist=22, into="cut", look=G, name="rollout").crane(8)
Cam(l[12], l[13], ray, size="medium", height="chest", yaw=-20, dist=3.0, into="cut", look=G, name="coffee").orbit(-12)
Cam(l[13], T.dur + 0.15, de, size="medium", height="chest", yaw=25, dist=4.4, into="cut", look=G, name="end").orbit(-14)
ink_outlines()
