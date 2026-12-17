# TruLoader: road gators (NHTSA / UMTRI commercial tire debris study: 1,496 debris items sampled; retreads roughly
# their share of tires in service; top causes road hazards 39 %, excessive heat 30 %; underinflation -> flexing -> heat
# -> tread separation). Rosa is an illustrative driver.
# Sets: Hw a sunny plains interstate (the gator, a freeze, the swerve), Cb the cab, Lb the debris study yard,
# Ts a truck stop at sunset (the gauge, the ending).
from studio import *
from modern import *
from modern import _m
from modern_look import *
modern_look(); modern_art()
Hw, Cb, Lb, Ts = V(0, 0, 0), V(1000, 0, 0), V(0, 1000, 0), V(1000, 1000, 0)
Z = 0.06
l = [L(i)[0] for i in range(13)]
P_ = lambda o, x, y, z: o + V(x, y, z)
ASPH = M("#4a4d55", "paint", var=0.06)
RED = M("#ff2a1a", emit=6)
RUB = M("#17181b", "paint", var=0.08)

def ground(O, size=(300, 300), col="#9cb25a"):
    box((size[0], size[1], 0.04), O + V(0, 0, -0.02), M(col, "grass"), bevel=0, name="ground")
def hwy(O, length=300):
    box((14, length, 0.05), O, ASPH, bevel=0, name="road")
    for lx in (-2.33, 2.33):
        for y in range(-int(length / 2), int(length / 2), 7): box((0.18, 3.0, 0.06), O + V(lx, y, 0), M("#f4f4f0"), bevel=0, name="lane")
    for sx in (-1, 1):
        box((0.2, length, 0.06), O + V(sx * 6.8, 0, 0), M("#f2c230"), bevel=0, name="edge")
        box((3.0, length, 0.055), O + V(sx * 8.5, 0, 0), M("#b9ab8c", "dirt"), bevel=0, name="shoulder")
    for y in range(-140, 141, 23):                      # skid marks + small debris
        box((0.25, 5, 0.056), O + V(((y * 7) % 11) - 5, y, 0), M("#2c2e33"), bevel=0, name="skid")
def gator(at, rot=0, s=1.0, name="gator"):
    """a strip of shredded truck tread: a few dark curled slabs with tread grooves"""
    parts = []
    for k in range(5):
        a = math.radians(-40 + k * 20)
        p = at + V(0, (k - 2) * 0.42 * s, 0.12 * s * math.cos(a) * 2)
        b = box((0.55 * s, 0.46 * s, 0.07 * s), p, RUB, bevel=0.02, name=name)
        b.rotation_euler = (a * 0.6, 0, 0); parts.append(b)
        for g in (-0.15, 0.0, 0.15): parts.append(box((0.06 * s, 0.4 * s, 0.02 * s), p + V(g * s, 0, 0.07 * s), M("#2c2e33"), bevel=0, name="groove"))
    for k in range(3):                                 # steel cords sticking out
        c = cyl(0.012 * s, 0.35 * s, at + V((k - 1) * 0.16 * s, 1.05 * s, 0.05), M("#a7adb5", "metal"), axis="Y", seg=6, name="cord"); parts.append(c)
    g = group(parts, name, at=at); g.rotation_euler = (0, 0, math.radians(rot)); return g
def rig(K, rot=0, cab="#1f5fa8"):
    """an articulated semi: returns (tractor, trailer); both pivot on the kingpin K, front is -y"""
    m = _m(); c = M(cab, "paint", var=0.04)
    tp = [box((2.5, 3.2, 2.4), K + V(0, -1.9, 0.9), c, bevel=0.2, name="cab"),
          box((2.4, 1.6, 1.2), K + V(0, -0.9, 3.3), c, bevel=0.2, name="cab_top"),
          box((2.1, 0.08, 1.0), K + V(0, -3.52, 2.2), m["glassb"], bevel=0.04, name="windshield"),
          box((2.2, 0.2, 0.9), K + V(0, -3.55, 1.0), M("#c8ccd2", "metal", rough=0.3), bevel=0.05, name="grille"),
          box((2.3, 1.6, 0.25), K + V(0, 0.2, 0.95), M("#30343a", "metal"), bevel=0.02, name="frame"),
          cyl(0.12, 2.8, K + V(1.35, -0.3, 1.0), M("#c8ccd2", "metal", rough=0.3), seg=12, name="stack")]
    for sx in (-0.6, 0.6): tp.append(box((0.4, 0.06, 0.2), K + V(sx, -3.68, 1.25), M("#fff6c8", emit=2.0), bevel=0.02, name="hl"))
    for sy in (-2.6, -0.6, 0.6):
        for sx in (-1.15, 1.15):
            tp.append(cyl(0.5, 0.45, K + V(sx, sy, 0.5), m["tire"], axis="X", origin="center", seg=20, name="tire"))
            tp.append(cyl(0.26, 0.47, K + V(sx, sy, 0.5), m["rim"], axis="X", origin="center", seg=16, name="rim"))
    rp = [box((2.6, 13.5, 2.9), K + V(0, 6.6, 1.25), m["white"], bevel=0.06, name="trailer"),
          box((2.65, 13.6, 0.35), K + V(0, 6.6, 1.0), M("#8d939b"), bevel=0.02, name="trailer_base"),
          box((2.0, 0.05, 0.9), K + V(0, 13.36, 2.2), M("#1f5fa8"), bevel=0, name="door_band")]
    for sx in (-0.9, 0.9): rp.append(box((0.3, 0.06, 0.18), K + V(sx, 13.38, 0.9), RED, bevel=0.02, name="tl"))
    for sy in (10.1, 11.6):
        for sx in (-1.15, 1.15):
            rp.append(cyl(0.5, 0.45, K + V(sx, sy, 0.5), m["tire"], axis="X", origin="center", seg=20, name="tire"))
            rp.append(cyl(0.26, 0.47, K + V(sx, sy, 0.5), m["rim"], axis="X", origin="center", seg=16, name="rim"))
    tr = group(rp, "trailer", at=K)
    tc = group(tp + [tr], "tractor", at=K); tc.rotation_euler = (0, 0, math.radians(rot))
    return tc, tr

FLIP, BANG = W(1, "flips"), W(9, "bangs")
# ---------------- Hw: Rosa's purple rig, right lane (x 4.66), heading -y. Everything freezes on "flips" (lines 2-8
# show the gator hanging in the air), then she swerves into the clear middle lane on line 9.
ground(Hw); hwy(Hw)
tc, tr = rig(Hw + V(4.66, 120, 0.05), cab="#8e44ad")
key_move(tc, 0.0, FLIP, to=Hw + V(4.66, 22, 0.05), kind="linear")
key_move(tc, l[9], BANG, to=Hw + V(1.2, 6, 0.05), rot=(0, 0, 12), kind="in")          # swerve left
key_move(tc, BANG, l[10], to=Hw + V(0.0, -14, 0.05), rot=(0, 0, 0), kind="out")
key_move(tr, l[9], BANG, rot=(0, 0, -5), kind="in"); key_move(tr, BANG, l[10], rot=(0, 0, 0), kind="out")
gt = gator(Hw + V(4.66, 13.5, 0.06), rot=8, s=1.2)                                   # lying in her lane
key_move(gt, W(1, "huge"), FLIP, to=Hw + V(4.66, 13.5, 0.06), kind="linear")
key_move(gt, FLIP, W(1, "Right"), to=Hw + V(4.5, 16.0, 2.4), rot=(-55, 25, 40), kind="out")   # flips up at the windshield
key_move(gt, l[9], BANG + 0.15, to=Hw + V(5.4, 15.6, 1.2), rot=(-90, 40, 80), kind="in")      # bangs the bumper
key_move(gt, BANG + 0.15, l[10], to=Hw + V(8.6, 13.0, 0.08), rot=(0, 0, 140), kind="out")    # off onto the shoulder
# traffic far ahead (never near Rosa), frozen with her
for k, (x, y, c) in enumerate([(0, -30, "#c0392b"), (-4.66, -12, "#2980b9"), (-4.66, -60, "#f1c40f"), (0, -85, "#ecf0f1")]):
    cr = car(Hw + V(x, y, 0.05), rot=0, col=c)
    key_move(cr, 0.0, FLIP, to=Hw + V(x, y - 45, 0.05), kind="linear")
    key_move(cr, l[9], l[10], to=Hw + V(x, y - 45 - 40, 0.05), kind="linear")
oncoming = semi(Hw + V(-4.66, -90, 0.05), rot=0, cab="#16a085")
key_move(oncoming, 0.0, FLIP, to=Hw + V(-4.66, -140, 0.05), kind="linear")
gname = board(Hw + V(-10.8, 13, 3.6), 7.0, 1.9, ["ROAD GATOR"], col="#1f2a38", ink=("#7affc0",), name="gname")
show_at(gname, W(2, "gator"), l[3]); pop_in(gname, W(2, "gator"))
sign65 = board(Hw + V(10.8, 60, 3.0), 2.4, 3.0, ["SPEED", "LIMIT 65"], col="#f4f4f0", ink=("#1f2a38", "#1f2a38"), name="limit")
for y in range(-140, 141, 35):
    box((0.15, 0.15, 7), Hw + V(10.6, y, 0), M("#3a3d44", "metal"), bevel=0, name="pole"); ball(0.25, Hw + V(10.6, y, 7.1), M("#fff2c8", emit=1.5), name="hlamp")
r = rnd(31)
for k in range(90):
    x = r.uniform(16, 90) * r.choice((-1, 1)); y = r.uniform(-140, 140)
    tree(Hw + V(x, y, 0), kind=r.choice(("round", "round", "pine")), h=r.uniform(5, 10), seed=k + 3)
for k in range(5):                                                                      # farm silos + barns
    x = (-60, 55, -85, 70, -40)[k]; y = (-40, 30, 80, -90, 120)[k]
    box((9, 6, 5), Hw + V(x, y, 0), M(("#b03a2e", "#c0392b", "#8e5a3c")[k % 3], "planks"), bevel=0.1, name="barn")
    cyl(2.2, 11, Hw + V(x + 7, y, 0), M("#d0d4d9", "metal"), seg=20, name="silo")
nature(Hw + V(-14, 20, 0), size=(10, 120), n=60, seed=6); nature(Hw + V(14, 20, 0), size=(10, 120), n=60, seed=7)
mountains(Hw, n=10, dist=(170, 240), h=(25, 50), seed=4); toon_clouds(Hw, seed=5)
# ---------------- Cb: the cab, road ahead, the gator flies at the glass, the wheel turns on the swerve
box((6, 8, 0.05), Cb + V(0, 0, 0), M("#2b2f36", "paint"), bevel=0, name="cabfloor")
box((3.2, 0.3, 2.6), Cb + V(0, 1.4, 0), M("#6b5a7a", "fabric"), bevel=0.05, name="sleeper_wall")
box((1.4, 0.1, 1.3), Cb + V(0, 1.25, 1.2), M("#8e44ad", "fabric"), bevel=0.02, name="curtain")
dash = box((3.2, 0.8, 1.02), Cb + V(0, -0.85, 0), M("#33373e", "paint"), bevel=0.08, name="dash")
for k, cl in enumerate(("#3affb0", "#ffd86b", "#ff6a4a", "#7ac8ff")):
    ball(0.045, Cb + V(-0.9 + k * 0.22, -0.46, 1.03), M(cl, emit=3), name="gauge")
wheel = cyl(0.24, 0.05, Cb + V(0.15, -0.3, 1.0), M("#1b1d21", "metal"), axis="Y", origin="center", seg=28, name="wheel")
wheel.rotation_euler = (math.radians(-70), 0, 0)
key_move(wheel, l[9], BANG, rot=(-70, 0, -60), kind="in"); key_move(wheel, BANG, l[10], rot=(-70, 0, 0), kind="out")
for sx in (-1.6, 1.6): box((0.18, 0.18, 1.6), Cb + V(sx, -1.3, 1.0), M("#8e44ad", "paint"), bevel=0.04, name="pillar")
box((3.4, 0.18, 0.2), Cb + V(0, -1.3, 2.6), M("#8e44ad", "paint"), bevel=0.04, name="header")
fuzzy = ball(0.1, Cb + V(0.6, -1.2, 2.2), M("#ff7aa8", "fabric"), name="dice"); prop_bounce(fuzzy, 0, T.dur, 0.03, 1.5, 0)
ground(Cb + V(0, -40, -1.2), size=(140, 100)); hwy(Cb + V(0, -40, -1.15), length=100)
for k, (x, y, c) in enumerate([(0.0, -30, "#c0392b"), (-4.66, -18, "#2980b9")]): car(Cb + V(x, y, -1.1), rot=0, col=c)
gc = gator(Cb + V(0.2, -14, -1.08), rot=8, s=1.2, name="gatorc")
key_move(gc, FLIP, W(1, "Right"), to=Cb + V(0.1, -3.2, 1.6), rot=(-60, 20, 30), kind="out")
key_move(gc, l[9], BANG + 0.2, to=Cb + V(3.6, -3.0, 0.9), rot=(-90, 50, 90), kind="in")
for k in range(40): tree(Cb + V(r.uniform(14, 50) * r.choice((-1, 1)), -40 + r.uniform(-45, 40), -1.2), kind="round", h=r.uniform(5, 9), seed=k + 60)
mountains(Cb, n=8, dist=(170, 230), h=(25, 45), seed=9)
rosa = char("rosa", Cb + V(0.15, 0.25, Z), face=1, expr="happy")
rosa.say(l[0], W(0, "Rosa") + 0.4); rosa.bounce(0, FLIP, 0.02, 2.0, 2)
rosa.expr(FLIP, "shocked"); rosa.gesture(W(1, "Right"), l[2], "cover")
rosa.expr(l[9], "determined"); rosa.gesture(l[9], BANG, "hold"); rosa.bounce(BANG, BANG + 0.5, 0.06, 7, 2)
rosa.expr(BANG + 0.3, "worried"); rosa.expr(W(9, "okay"), "happy")
# ---------------- Lb: the debris study yard (outdoor, behind a warehouse): tables of sorted tread, tire piles, boards
ground(Lb, col="#a7b866"); box((40, 30, 0.06), Lb + V(0, 0, 0), M("#b8b4aa", "stone", scale=2.0), bevel=0, name="yard")
warehouse(Lb + V(0, 20, 0), w=40, h=9, doors=4)
tables = []
for k, (x, y) in enumerate(((-8, 4), (-2.5, 4), (3, 4), (-8, -1.5), (3, -1.5))):
    box((3.6, 1.4, 0.8), Lb + V(x, y, 0), M("#8a6440", "wood"), bevel=0.03, name="table")
    for j in range(3): gator(Lb + V(x - 1.1 + j * 1.1, y, 0.82), rot=90 + j * 25, s=0.45, name="piece")
    tables.append(Lb + V(x, y + 1.1, Z))
for k in range(16):                                        # stacked casings
    x = 10 + (k % 4) * 1.15; y = 9 + (k // 4 % 2) * 1.2; z = 0.0 + (k // 8) * 0.5
    cyl(0.55, 0.42, Lb + V(x, y, z + 0.21), _m()["tire"], axis="Z", origin="center", seg=20, name="casing")
cnt = board(Lb + V(-5, 13.2, 3.4), 7.2, 1.8, ["1,496 PIECES"], col="#f2c230", ink=("#1f2a38",), name="cnt")
show_at(cnt, W(4, "fifteen"), None); pop_in(cnt, W(4, "fifteen"))
fair = board(Lb + V(5, 13.2, 3.4), 7.2, 1.8, ["RETREADS:", "FAIR SHARE"], col="#1f2a38", ink=("#ffd86b", "#ffffff"), name="fair")
show_at(fair, W(5, "Retreads"), None); pop_in(fair, W(5, "Retreads"))
haz = board(Lb + V(-7.5, -6.5, 2.2), 5.6, 1.6, ["ROAD HAZARDS", "39%"], col="#c0392b", ink=("#ffffff", "#ffd86b"), name="haz")
show_at(haz, W(6, "hazards"), None); pop_in(haz, W(6, "hazards"))
heat = board(Lb + V(0, -6.5, 2.2), 5.6, 1.6, ["HEAT", "30%"], col="#e67e22", ink=("#ffffff", "#1f2a38"), name="heat")
show_at(heat, W(6, "heat"), None); pop_in(heat, W(6, "heat"))
lowp = board(Lb + V(7.5, -6.5, 2.2), 5.6, 1.6, ["LOW AIR", "PRESSURE"], col="#1769ff", ink=("#ffffff", "#ffd86b"), name="lowp")
show_at(lowp, W(7, "Low"), None); pop_in(lowp, W(7, "Low"))
# the demo tire on a stand: squashes as it flexes, then glows hot, then the tread peels loose
for sx in (-0.9, 0.9): box((0.16, 0.16, 1.3), Lb + V(7.5 + sx, -2.0, 0), M("#3a3d44", "metal"), bevel=0, name="stand")
demo = cyl(1.0, 0.7, Lb + V(7.5, -2.0, 2.3), _m()["tire"], axis="X", origin="center", seg=32, name="demo")
cyl(0.5, 0.72, Lb + V(7.5, -2.0, 2.3), _m()["rim"], axis="X", origin="center", seg=24, name="demorim")
hot = cyl(1.02, 0.71, Lb + V(7.5, -2.0, 2.3), M("#ff4a1a", emit=4), axis="X", origin="center", seg=32, name="hot")
show_at(hot, W(8, "heat"), None)
for k in range(10):
    pf = ball(0.18 + 0.03 * k, Lb + V(7.5 + (k % 3 - 1) * 0.3, -2.0, 3.4 + 0.25 * k), M("#e8e8e8", emit=0.3), name="smoke")
    show_at(pf, W(8, "heat"), None); prop_bounce(pf, W(8, "heat"), T.dur, 0.15, 0.6 + 0.07 * k, 2)
prop_bounce(demo, W(8, "flexes"), W(8, "heat"), 0.06, 3.0, 2)
tread = gator(Lb + V(7.5, -2.0, 3.35), rot=90, s=0.7, name="tread")
key_move(tread, W(8, "tears"), W(8, "loose") + 0.4, to=Lb + V(9.8, -3.2, 0.9), rot=(70, 40, 160), kind="out")
gauge_sign = board(Lb + V(7.5, -2.6, 4.0), 3.6, 1.0, ["UNDERINFLATED"], col="#1f2a38", ink=("#ff6a4a",), name="under")
show_at(gauge_sign, W(8, "underinflated"), W(8, "heat")); pop_in(gauge_sign, W(8, "underinflated"))
res = char("res", Lb + V(-1.6, -3.2, Z), face=1, expr="determined")
res.say(l[3], l[9]); res.gesture(W(3, "checked"), l[4], "point"); res.gesture(W(4, "collected"), W(4, "studied"), "raise")
res.expr(W(5, "fair"), "smug"); res.gesture(W(5, "fair"), l[6], "hips"); res.gesture(W(6, "hazards"), W(6, "heat"), "point")
res.gesture(W(6, "heat"), l[7], "raise"); res.expr(W(7, "Low"), "grin"); res.gesture(W(7, "Low"), l[8], "point")
res.turn(W(8, "flexes"), 1); res.gesture(W(8, "flexes"), W(8, "tears"), "point"); res.expr(W(8, "tears"), "shocked")
sorters = [char("crowd_%02d" % i, at, face=(1, -1)[i % 2], expr="neutral") for i, at in zip(range(1, 6), tables)]
liven(sorters, l[3], l[9], seed=4, gestures=("scratch", "point", "raise", "hips"))
yardc = crowd_fill(Lb + V(-3, 10.5, Z), ["crowd_06", "crowd_07", "crowd_08"], area=(10, 1.5), seed=14)
liven(yardc, l[3], l[9], seed=5)
forklift = box((1.4, 2.4, 1.4), Lb + V(-14, 9, 0), M("#f2c230", "paint"), bevel=0.1, name="forklift")
key_move(forklift, l[4], l[6], to=Lb + V(-14, 0, 0), kind="linear")       # drives along x -14 (clear of tables, x >= -9.8)
for k in range(6): tree(Lb + V(-24 + k * 9, 30, 0), kind="round", h=8 + k % 3, seed=k + 70)
mountains(Lb, n=8, dist=(170, 240), h=(25, 45), seed=11); toon_clouds(Lb, seed=12)
# ---------------- Ts: truck stop at sunset. Fuel canopy, parked rigs, Rosa at her front tire with a gauge.
ground(Ts, col="#8aa055"); box((60, 50, 0.06), Ts + V(0, 0, 0), M("#55575d", "paint", var=0.05), bevel=0, name="lot")
for x in (-10, 10):
    for y in (-14, -4): box((0.5, 0.5, 6), Ts + V(x, y, 0), M("#d8dce2", "metal"), bevel=0, name="cpost")
box((24, 14, 0.8), Ts + V(0, -9, 6), M("#c0392b", "paint"), bevel=0.05, name="canopy")
for x in (-5, 0, 5):
    box((1.0, 0.7, 1.8), Ts + V(x, -9, 0), M("#f4f4f0", "paint"), bevel=0.05, name="pump")
    box((0.7, 0.05, 0.45), Ts + V(x, -9.36, 1.2), M("#3affb0", emit=1.5), bevel=0, name="pumpscr")
board(Ts + V(0, -2.1, 6.9), 9, 1.4, ["FUEL  DIESEL  FOOD"], col="#1f2a38", ink=("#ffd86b",), name="tsname")
box((20, 8, 5), Ts + V(-6, 24, 0), M("#e8d9c4", "paint", var=0.05), bevel=0.05, name="store")
for x in (-12, -8, -4, 0):
    box((2.4, 0.1, 1.6), Ts + V(x, 19.95, 1.0), M("#ffd98a", emit=2.2), bevel=0.02, name="storewin")
for k, (x, c) in enumerate(((10, "#2980b9"), (14, "#16a085"), (22, "#e67e22"))): semi(Ts + V(x, 4, 0.06), rot=0, cab=c)
semi(Ts + V(18, 4, 0.06), rot=0, cab="#8e44ad")                     # Rosa's rig: cab front at y ~ 4-3.6
rosa2 = char("rosa", Ts + V(16.4, -1.2, Z), face=1, expr="determined")
gaug = cyl(0.03, 0.22, Ts + V(16.45, -1.5, 0.85), M("#c8ccd2", "metal"), axis="Y", seg=10, name="gaugetool")
show_at(gaug, W(10, "gauge"), None)
gus = char("gus", Ts + V(15.4, -4.4, Z), face=1, expr="smug")
gus.gesture(W(10, "kick"), W(10, "gauge", 2), "point"); gus.bounce(W(10, "kick"), W(10, "kick") + 0.4, 0.08, 4, 0)
gus.expr(W(10, "gauge", 2), "happy"); gus.gesture(l[11], l[12], "raise"); gus.say(l[11], l[12])
rosa2.say(l[10], l[11]); rosa2.gesture(W(10, "checks"), W(10, "Not"), "hold"); rosa2.gesture(W(10, "Not"), l[11], "fist")
rosa2.expr(W(10, "gauge", 2), "grin"); rosa2.say(l[12], T.dur); rosa2.gesture(W(12, "TruLoader"), T.dur, "point"); rosa2.expr(l[12], "happy")
psi = board(Ts + V(16.6, -3.0, 2.0), 3.6, 1.1, ["105 PSI  OK"], col="#1f2a38", ink=("#3affb0",), name="psi")
show_at(psi, W(10, "gauge", 2), l[11]); pop_in(psi, W(10, "gauge", 2))
chk = board(Ts + V(0, 12, 3.2), 8.0, 2.0, ["CHECK PRESSURE", "EVERY TRIP"], col="#f2c230", ink=("#1f2a38", "#1f2a38"), name="chk")
show_at(chk, l[11], None); pop_in(chk, l[11])
lot = crowd_fill(Ts + V(-4, 15, Z), ["crowd_%02d" % i for i in range(9, 13)], area=(10, 3), seed=21)
lot += crowd_fill(Ts + V(-2.5, -11.8, Z), ["crowd_02", "crowd_03"], area=(3, 0.6), seed=22)
liven(lot, l[10], T.dur, seed=9)
string_lights(Ts + V(-16, 20, 4.6), Ts + V(4, 20, 4.6), n=22)
for k in range(10): tree(Ts + V(-30 + k * 7, 34 + (k % 2) * 4, 0), kind=("round", "pine")[k % 2], h=7 + k % 3, seed=k + 90)
nature(Ts + V(-24, 0, 0), size=(8, 40), n=40, seed=13)
skyline(Ts, n=12, dist=(180, 250), seed=16, color="#a08aa6"); toon_clouds(Ts, seed=17)

D, G, R_ = "story_day", "story_gold", "story_room"
cams = [
 # 0 cruising
 (0.0, W(0, "trucker"), P_(Hw, 4.66, 96, 2.0), dict(size="wide", yaw=-25, dist=20), "hook", D),
 (W(0, "trucker"), W(0, "cruising"), rosa, dict(size="medium", yaw=0, dist=2.2, height="eye"), "push", D),
 (W(0, "cruising"), W(0, "sixty"), P_(Hw, 4.66, 68, 1.5), dict(size="wide", yaw=-110, dist=22), "arc", D),
 (W(0, "sixty"), l[1], P_(Hw, 10.8, 61, 4.4), dict(size="medium", yaw=-30, dist=7, height="eye"), "push", D),
 # 1 the gator flips up
 (l[1], W(1, "strip"), P_(Hw, 4.66, 13.5, 0.6), dict(size="medium", yaw=-15, dist=4.0, height="chest"), "push", D),
 (W(1, "strip"), W(1, "Right"), P_(Hw, 4.66, 20, 1.6), dict(size="wide", yaw=60, dist=16), "push", D),
 (W(1, "Right"), l[2], P_(Cb, 0.1, -2.8, 1.5), dict(size="medium", yaw=180, dist=2.8, height="eye"), "push", D),
 # 2 freeze: what it is
 (l[2], W(2, "gator"), P_(Hw, 4.5, 16.0, 2.4), dict(size="cu", yaw=120, dist=3.0, height="eye"), "orbit", D),
 (W(2, "gator"), W(2, "chunk"), P_(Hw, -10.8, 13, 4.4), dict(size="medium", yaw=40, dist=9, height="eye"), "push", D),
 (W(2, "chunk"), l[3], P_(Hw, 4.5, 16.0, 2.4), dict(size="cu", yaw=-60, dist=2.4, height="eye"), "orbit", D),
 # 3 blame retreads / checked
 (l[3], W(3, "But"), P_(Hw, 4.6, 20, 2.2), dict(size="wide", yaw=-150, dist=18, height="high"), "crane", D),
 (W(3, "But"), l[4], res, dict(size="medium", yaw=-15, dist=2.6), "push", D),
 # 4 collected / studied
 (l[4], W(4, "fifteen"), P_(Lb, -3, 2, 1.5), dict(size="wide", yaw=-25, dist=16), "arc", D),
 (W(4, "fifteen"), W(4, "studied"), P_(Lb, -5, 13.2, 4.3), dict(size="medium", yaw=10, dist=8, height="eye"), "push", D),
 (W(4, "studied"), l[5], P_(Lb, -8, 4, 1.0), dict(size="medium", yaw=30, dist=3.4), "push", D),
 # 5 fair share
 (l[5], W(5, "fair"), P_(Lb, 11.7, 9.6, 0.8), dict(size="medium", yaw=-30, dist=5), "track", D),
 (W(5, "fair"), l[6], P_(Lb, 5, 13.2, 4.3), dict(size="medium", yaw=-10, dist=8, height="eye"), "push", D),
 # 6 causes
 (l[6], W(6, "hazards"), res, dict(size="mcu", yaw=20, dist=1.8, height="eye"), "push", D),
 (W(6, "hazards"), W(6, "heat"), P_(Lb, -7.5, -6.5, 3.0), dict(size="medium", yaw=-10, dist=7, height="eye"), "push", D),
 (W(6, "heat"), l[7], P_(Lb, 0, -6.5, 3.0), dict(size="medium", yaw=5, dist=7, height="eye"), "push", D),
 # 7 low air pressure
 (l[7], W(7, "Low"), P_(Lb, 2, -2, 1.6), dict(size="wide", yaw=150, dist=14, height="high"), "arc", D),
 (W(7, "Low"), l[8], P_(Lb, 7.5, -6.5, 3.0), dict(size="medium", yaw=15, dist=7, height="eye"), "push", D),
 # 8 flexes, heat, tears loose
 (l[8], W(8, "flexes"), P_(Lb, 7.5, -2.0, 2.4), dict(size="medium", yaw=90, dist=5, height="eye"), "push", D),
 (W(8, "flexes"), W(8, "heat"), P_(Lb, 7.5, -2.0, 2.4), dict(size="cu", yaw=150, dist=3.4, height="eye"), "orbit", D),
 (W(8, "heat"), W(8, "tears"), P_(Lb, 7.5, -2.0, 3.0), dict(size="medium", yaw=60, dist=6, height="eye"), "push", D),
 (W(8, "tears"), l[9], P_(Lb, 8.6, -2.6, 1.8), dict(size="medium", yaw=120, dist=6, height="eye"), "pull", D),
 # 9 swerve / bang / okay
 (l[9], W(9, "bangs"), rosa, dict(size="mcu", yaw=-20, dist=1.6, height="eye"), "push", D),
 (W(9, "bangs"), W(9, "okay"), P_(Hw, 2, 6, 1.4), dict(size="wide", yaw=35, dist=26, height="high"), "shake", D),
 (W(9, "okay"), l[10], rosa, dict(size="medium", yaw=15, dist=2.4), "pull", D),
 # 10 truck stop, the gauge
 (l[10], W(10, "checks"), P_(Ts, 10, -2, 2.0), dict(size="wide", yaw=-40, dist=26, height="eye"), "push", G),
 (W(10, "checks"), W(10, "Not"), P_(Ts, 16.6, -1.6, 0.8), dict(size="medium", yaw=-60, dist=3.6), "push", G),
 (W(10, "Not"), W(10, "gauge", 2), gus, dict(size="medium", yaw=-20, dist=2.6), "push", G),
 (W(10, "gauge", 2), l[11], P_(Ts, 16.6, -3.0, 2.4), dict(size="medium", yaw=-10, dist=4.5, height="eye"), "push", G),
 # 11 check pressure
 (l[11], W(11, "cheapest"), P_(Ts, 0, 12, 4.2), dict(size="medium", yaw=-5, dist=12, height="eye"), "push", G),
 (W(11, "cheapest"), l[12], P_(Ts, 15, -1.4, 1.2), dict(size="full", yaw=-35, dist=5.5), "arc", G),
 # 12 TruLoader: on Rosa
 (l[12], T.dur + 0.15, rosa2, dict(size="medium", yaw=-25, dist=2.8), "orbit", G),
]
for i, (t0, t1, at, kw, mv, lk) in enumerate(cams):
    kw.setdefault("height", "high" if kw.get("size") == "wide" else "chest"); c = Cam(t0, t1, at, into="cut", look=lk, name="s%02d" % i, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.2)
    elif mv == "pull": c.pull(0.3)
    elif mv == "arc": c.arc(14)
    elif mv == "crane": c.crane(6)
    elif mv == "orbit": c.orbit(-14)
    elif mv == "track": c.track(1.2)
    elif mv == "shake": c.push(0.15)
ink_outlines()
