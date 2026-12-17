# TruLoader: the jackknife (Wikipedia "Jackknifing": improper braking, equipment failure, icy road; anti-lock brakes
# significantly reduced heavy-vehicle accidents). Dale is an illustrative driver.
# Sets: Hi icy dawn highway (the fold), Cb the cab, Sh a repair shop, Sf a safe road at sunrise (ending).
from studio import *
from modern import *
from modern import _m
from modern_look import *
modern_look(); modern_art()
Hi, Cb, Sh, Sf = V(0, 0, 0), V(1000, 0, 0), V(0, 1000, 0), V(1000, 1000, 0)
Z = 0.06
l = [L(i)[0] for i in range(13)]
P_ = lambda o, x, y, z: o + V(x, y, z)
ICE = M("#56606c", "paint", var=0.06)
SNOW = M("#eef3f8", "snow")
RED = M("#ff2a1a", emit=6)

def ground(O, size=(260, 260)):
    box((size[0], size[1], 0.04), O + V(0, 0, -0.02), SNOW, bevel=0, name="ground")
def hwy(O, length=260):
    box((14, length, 0.05), O, ICE, bevel=0, name="road")
    for lx in (-2.33, 2.33):
        for y in range(-int(length / 2), int(length / 2), 7): box((0.18, 3.0, 0.06), O + V(lx, y, 0), M("#e8eef4"), bevel=0, name="lane")
    for sx in (-1, 1):
        box((0.2, length, 0.06), O + V(sx * 6.8, 0, 0), M("#f2c230"), bevel=0, name="edge")
        box((2.2, length, 0.7), O + V(sx * 8.4, 0, 0), SNOW, bevel=0.3, name="bank")
    for y in range(-120, 121, 9):                      # ice glints on the road
        box((1.4, 2.4, 0.055), O + V(((y * 7) % 9) - 4.5, y + 3, 0), M("#a9c3dc", emit=0.25), bevel=0, name="glint")
def pines(O, n, xr, yr, seed, avoid=None):
    rr = rnd(seed)
    for k in range(n):
        x = rr.uniform(*xr) * rr.choice((-1, 1)); y = rr.uniform(*yr)
        if avoid and avoid(x, y): continue
        tree(O + V(x, y, 0), kind="pine", h=rr.uniform(7, 14), seed=seed + k)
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

# ---------------- Hi: icy dawn highway. Dale's rig runs -y in the right lane (x 2.33) and folds at y ~ -6.
ground(Hi); hwy(Hi)
tc, tr = rig(Hi + V(4.66, 110, 0.05))
key_move(tc, 0.0, l[2], to=Hi + V(4.66, 22, 0.05), kind="linear")                 # rolling at speed
key_move(tc, l[2], W(5, "folds"), to=Hi + V(4.2, 2, 0.05), rot=(0, 0, -14), kind="out")   # slides on, nose turns
key_move(tc, W(5, "folds"), l[6], to=Hi + V(3.6, -4, 0.05), rot=(0, 0, -22), kind="out")
key_move(tr, W(4, "trailer"), W(5, "side"), rot=(0, 0, 18), kind="in")             # trailer starts to swing
key_move(tr, W(5, "side"), W(5, "closing"), rot=(0, 0, 55), kind="out")           # and folds toward the cab
# stopped traffic ahead (y -26..-60), brake lights on "stops"
jam = []
for k, (x, y, c) in enumerate([(4.66, -26, "#c0392b"), (-4.66, -28, "#2980b9"), (0, -33, "#f1c40f"), (4.66, -36, "#ecf0f1"),
                               (-4.66, -38, "#16a085"), (4.66, -46, "#8e44ad"), (-4.66, -48, "#34495e"), (0, -55, "#e67e22")]):
    jam.append(car(Hi + V(x, y, 0.05), rot=0, col=c))
    for sx in (-0.6, 0.6):
        b = box((0.36, 0.06, 0.16), Hi + V(x + sx, y + 2.13, 0.75), RED, bevel=0.02, name="tail"); show_at(b, W(1, "stops"), None)
# cars behind the fold that can't get past (they arrive on line 8)
for k, (x, c) in enumerate([(-4.66, "#d35400"), (0, "#2c3e50"), (4.66, "#27ae60")]):
    cr = car(Hi + V(x, 60 + k * 9, 0.05), rot=0, col=c)
    key_move(cr, l[8], W(8, "nowhere"), to=Hi + V(x, 22 + k * 7, 0.05), kind="out")
    for sx in (-0.6, 0.6):
        b = box((0.36, 0.06, 0.16), Hi + V(x + sx, 22 + k * 7 + 2.13, 0.75), RED, bevel=0.02, name="tail"); show_at(b, W(8, "nowhere"), None)
jk = board(Hi + V(-10.5, -6, 3.4), 7.5, 1.9, ["JACKKNIFE"], col="#c0392b", ink=("#ffffff",), name="jk")
show_at(jk, l[6], l[7]); pop_in(jk, l[6])
for y in range(-110, 111, 30):
    box((0.15, 0.15, 7), Hi + V(10.2, y, 0), M("#3a3d44", "metal"), bevel=0, name="pole"); ball(0.25, Hi + V(10.2, y, 7.1), M("#ffcf7a", emit=4), name="hlamp")
board(Hi + V(-10.5, 40, 3.8), 6, 1.5, ["BRIDGE ICES", "BEFORE ROAD"], col="#f2c230", ink=("#1f2a38", "#1f2a38"), name="ices")
pines(Hi, 120, (14, 70), (-120, 120), 3)
mountains(Hi, n=10, dist=(170, 240), h=(30, 60), seed=4); toon_clouds(Hi, seed=5)
skyline(Hi, n=10, dist=(200, 260), seed=6, color="#8a8fb0")
# ---------------- Cb: the cab. Dale behind the wheel, windshield at y -1.3, traffic out front.
box((6, 8, 0.05), Cb + V(0, 0, 0), M("#2b2f36", "paint"), bevel=0, name="cabfloor")
box((3.2, 0.3, 2.6), Cb + V(0, 1.4, 0), M("#5a5f68", "fabric"), bevel=0.05, name="sleeper_wall")
box((1.4, 0.1, 1.3), Cb + V(0, 1.25, 1.2), M("#1f5fa8", "fabric"), bevel=0.02, name="curtain")
box((3.2, 0.8, 1.02), Cb + V(0, -0.85, 0), M("#33373e", "paint"), bevel=0.08, name="dash")
for k, cl in enumerate(("#3affb0", "#ffd86b", "#ff6a4a", "#7ac8ff")):
    ball(0.045, Cb + V(-0.9 + k * 0.22, -0.46, 1.03), M(cl, emit=3), name="gauge")
wheel = cyl(0.24, 0.05, Cb + V(0.15, -0.3, 1.0), M("#1b1d21", "metal"), axis="Y", origin="center", seg=28, name="wheel")
wheel.rotation_euler = (math.radians(-70), 0, 0)
for sx in (-1.6, 1.6): box((0.18, 0.18, 1.6), Cb + V(sx, -1.3, 1.0), M("#1f5fa8", "paint"), bevel=0.04, name="pillar")
box((3.4, 0.18, 0.2), Cb + V(0, -1.3, 2.6), M("#1f5fa8", "paint"), bevel=0.04, name="header")
ground(Cb + V(0, -40, -1.2), size=(120, 90)); hwy(Cb + V(0.0, -40, -1.15), length=90)
for k, (x, y, c) in enumerate([(0.0, -14, "#c0392b"), (-4.66, -17, "#2980b9"), (0.0, -22, "#f1c40f"), (4.66, -26, "#16a085")]):
    car(Cb + V(x, y, -1.1), rot=0, col=c)
    for sx in (-0.6, 0.6):
        b = box((0.36, 0.06, 0.16), Cb + V(x + sx, y + 2.13, -0.35), RED, bevel=0.02, name="tail"); show_at(b, W(1, "stops"), None)
pines(Cb + V(0, -40, -1.2), 40, (12, 40), (-40, 40), 8)
mountains(Cb, n=8, dist=(170, 230), h=(30, 55), seed=9)
dale = char("dale", Cb + V(0.15, 0.25, Z), face=1, expr="neutral")
dale.say(l[0], W(0, "Dale") + 0.4); dale.expr(W(1, "Fast"), "shocked"); dale.gesture(W(2, "stomps"), l[3], "fist")
dale.expr(W(2, "Hard"), "angry"); dale.bounce(W(2, "stomps"), W(2, "stomps") + 0.6, 0.05, 6, 2); dale.expr(l[3], "worried")
dale.gesture(l[3], l[4], "cover")
coffee = cyl(0.06, 0.16, Cb + V(-1.0, -0.6, 1.03), M("#e9e2d3"), seg=16, name="mug")
key_move(coffee, W(2, "stomps"), W(2, "stomps") + 0.5, to=Cb + V(-1.1, -0.95, 1.08), rot=(70, 0, 0), kind="out")
# ---------------- Sh: a repair shop (interior), the open roll-up door shows snow
box((30, 24, 0.06), Sh + V(0, 0, 0), M("#8c8e8f", "stone", scale=2.0), bevel=0, name="shopfloor")
box((30, 0.4, 9), Sh + V(0, 12, 0), M("#b8bec8", "paint", var=0.05), bevel=0, name="backwall")
for sx in (-15, 15): box((0.4, 24, 9), Sh + V(sx, 0, 0), M("#a9b0ba", "paint", var=0.05), bevel=0, name="sidewall")
box((30, 24, 0.3), Sh + V(0, 0, 9), M("#6f757d", "metal"), bevel=0, name="roof")
for x in (-9, 0, 9):
    box((5, 0.6, 0.12), Sh + V(x, 0, 8.6), M("#ffffff", emit=6), bevel=0, name="shoplight")
light("AREA", Sh + V(0, 0, 8.4), energy=5000, color=(1, 0.95, 0.88), radius=16, reach=40, name="shoparea")
box((5, 0.1, 4.6), Sh + V(9.5, 11.75, 0), SNOW, bevel=0, name="door_snow")
box((5.4, 0.12, 0.3), Sh + V(9.5, 11.7, 4.6), M("#f2c230"), bevel=0, name="door_head")
semi(Sh + V(-4, 2, 0.06), rot=180, cab="#c0392b")
for k in range(8):
    box((0.5, 0.06, 0.08 + 0.06 * (k % 3)), Sh + V(-12 + k * 0.55, 11.75, 3.2), M("#30343a", "metal"), bevel=0, name="tool")
box((3.4, 0.05, 2.2), Sh + V(-10, 11.75, 2.4), M("#c9a27a", "planks"), bevel=0, name="pegboard")
box((3.0, 1.2, 1.0), Sh + V(6, 6, 0), M("#c0392b", "metal"), bevel=0.05, name="toolchest")
drum = cyl(0.45, 0.35, Sh + V(4.4, -2.2, 1.25), M("#7b5a44", "metal", rough=0.4), axis="Y", origin="center", seg=28, name="drum")
box((2.2, 1.2, 1.0), Sh + V(4.4, -2.2, 0), M("#5d636b", "metal"), bevel=0.04, name="bench")
key_move(drum, l[9], T.dur, rot=(0, 720, 0), kind="linear")
c1 = board(Sh + V(-8, 11.7, 6.2), 5.6, 1.3, ["HARD BRAKING"], col="#c0392b", ink=("#ffffff",), name="c1")
c2 = board(Sh + V(0, 11.7, 6.2), 6.4, 1.3, ["BROKEN EQUIPMENT"], col="#1f2a38", ink=("#ffd86b",), name="c2")
c3 = board(Sh + V(8, 11.7, 6.2), 5.6, 1.3, ["SLICK ROAD"], col="#1f5fa8", ink=("#ffffff",), name="c3")
for b, w in ((c1, W(7, "hard")), (c2, W(7, "broken")), (c3, W(7, "slick"))): show_at(b, w, None); pop_in(b, w)
abs_ = board(Sh + V(4.4, -2.9, 2.9), 5.2, 1.6, ["ANTI-LOCK BRAKES", "FEWER TRUCK CRASHES"], col="#1f2a38", ink=("#ffd86b", "#ffffff"), name="abs")
show_at(abs_, W(9, "anti"), None); pop_in(abs_, W(9, "anti"))
tech = char("tech", Sh + V(2.6, -1.8, Z), face=1, expr="determined")
tech.say(l[7], l[8]); tech.gesture(W(7, "hard"), W(7, "slick"), "point"); tech.gesture(W(7, "slick"), l[8], "raise")
tech.say(l[9], l[10]); tech.gesture(W(9, "anti"), W(9, "crashes"), "point"); tech.expr(W(9, "big"), "grin"); tech.gesture(W(9, "crashes"), l[10], "hips")
shop = crowd_fill(Sh + V(2, 9.5, Z), ["crowd_%02d" % i for i in range(1, 8)], area=(10, 2), seed=12)
liven(shop, l[7], l[10], seed=4)
plant(Sh + V(13.5, 10.5, 0.06), h=1.6, seed=3)
poster(Sh + V(13.5, 11.7, 3.2), w=1.4, h=1.9, col="#f2c230", text="SAFETY FIRST", ink="#1f2a38")
# ---------------- Sf: sunrise road, a rig driving slow with a big gap; then Dale and Mia at a pull-out
ground(Sf); hwy(Sf)
car_a = car(Sf + V(4.66, -20, 0.05), rot=0, col="#16a085"); key_move(car_a, l[10], l[11], to=Sf + V(4.66, -60, 0.05), kind="linear")
tc2, tr2 = rig(Sf + V(4.66, 40, 0.05), cab="#1f5fa8"); key_move(tc2, l[10], l[11], to=Sf + V(4.66, 12, 0.05), kind="linear")
gap = board(Sf + V(-10.5, -6, 3.4), 7.5, 1.9, ["SLOW DOWN EARLY", "LEAVE ROOM"], col="#1f2a38", ink=("#ffd86b", "#ffffff"), name="gap")
show_at(gap, W(10, "slow"), None); pop_in(gap, W(10, "slow"))
box((10, 22, 0.05), Sf + V(-14, 30, 0.012), ICE, bevel=0, name="pullout")
semi(Sf + V(-15.5, 34, 0.05), rot=0, cab="#1f5fa8")
smooth = board(Sf + V(-11.2, 26.5, 2.6), 5.0, 1.5, ["BRAKE SMOOTH", "NEVER SLAM"], col="#c0392b", ink=("#ffffff", "#ffd86b"), name="smooth")
show_at(smooth, l[11], None); pop_in(smooth, l[11])
dale2 = char("dale", Sf + V(-12.4, 23.6, Z), face=1, expr="determined"); phone_in_hand(dale2, side=1)
mia = char("mia", Sf + V(-10.6, 23.2, Z), face=-1, expr="happy")
dale2.say(l[11], l[12]); dale2.gesture(W(11, "smooth"), W(11, "Never"), "hold"); dale2.gesture(W(11, "Never"), l[12], "fist")
dale2.expr(l[12], "grin"); dale2.say(l[12], T.dur); dale2.gesture(W(12, "TruLoader"), T.dur, "point")
mia.gesture(W(11, "Never"), l[12], "point"); mia.gesture(W(12, "TruLoader"), T.dur, "wave")
liven([mia], l[11], T.dur, seed=7)
pines(Sf, 100, (14, 70), (-120, 120), 13, avoid=lambda x, y: -22 < x < -8 and 14 < y < 46)
mountains(Sf, n=10, dist=(170, 240), h=(30, 60), seed=14); toon_clouds(Sf, seed=15)

D, M_, G, R_ = "story_day", "story_morning", "story_gold", "story_room"
cams = [
 (0.0, W(0, "Five"), P_(Hi, 4.66, 98, 2.0), dict(size="wide", yaw=-20, dist=20, height="high"), "hook", M_),
 (W(0, "Five"), W(0, "trucker"), P_(Hi, 4.66, 86, 2.0), dict(size="wide", yaw=-60, dist=26, height="high"), "arc", M_),
 (W(0, "trucker"), l[1], dale, dict(size="medium", yaw=0, dist=2.2, height="eye"), "push", M_),
 (l[1], W(1, "Fast"), P_(Cb, -0.9, -18, 0), dict(size="wide", yaw=180, dist=19, height="eye", z=0.6), "push", M_),
 (W(1, "Fast"), l[2], P_(Hi, 0, -36, 1.0), dict(size="wide", yaw=180, dist=14, height="eye"), "push", M_),
 (l[2], W(2, "Hard"), dale, dict(size="mcu", yaw=-15, dist=1.5, height="eye"), "push", M_),
 (W(2, "Hard"), l[3], P_(Cb, -1.05, -0.8, 1.1), dict(size="cu", yaw=150, dist=1.4, height="high"), "push", M_),
 (l[3], l[4], P_(Hi, 4.66, 16, 1.5), dict(size="wide", yaw=150, dist=24, height="high"), "crane", M_),
 (l[4], W(4, "trailer"), P_(Hi, 4.3, 9, 1.5), dict(size="wide", yaw=110, dist=18), "arc", M_),
 (W(4, "trailer"), l[5], P_(Hi, 3.0, 12, 1.5), dict(size="wide", yaw=60, dist=22), "pan", M_),
 (l[5], W(5, "folds"), P_(Hi, 1, 4, 1), dict(size="wide", yaw=0, dist=34, height="top"), "push", M_),
 (W(5, "folds"), l[6], P_(Hi, 1, 2, 1.5), dict(size="wide", yaw=-40, dist=20), "shake", M_),
 (l[6], l[7], P_(Hi, -10.5, -6, 3.4), dict(size="medium", yaw=-20, dist=9), "push", M_),
 (l[7], W(7, "broken"), tech, dict(size="medium", yaw=10, dist=2.6), "push", R_),
 (W(7, "broken"), l[8], P_(Sh, 0, 11.7, 5.0), dict(size="wide", yaw=0, dist=14, height="eye"), "push", R_),
 (l[8], W(8, "drivers"), P_(Hi, 0, 0, 1), dict(size="wide", yaw=180, dist=32, height="top"), "crane", M_),
 (W(8, "drivers"), l[9], P_(Hi, 0, 24, 1.2), dict(size="wide", yaw=200, dist=16), "push", M_),
 (l[9], W(9, "anti"), P_(Sh, -2, 2, 2.0), dict(size="wide", yaw=-30, dist=15, height="high"), "arc", R_),
 (W(9, "anti"), l[10], P_(Sh, 4.4, -2.6, 2.2), dict(size="medium", yaw=-15, dist=8), "push", R_),
 (l[10], W(10, "slow"), P_(Sf, 4.66, 30, 2.0), dict(size="wide", yaw=200, dist=26, height="high"), "pan", G),
 (W(10, "slow"), l[11], P_(Sf, -10.5, -6, 3.4), dict(size="medium", yaw=-15, dist=10), "push", G),
 (l[11], W(11, "Never"), dale2, dict(size="medium", yaw=-20, dist=2.6), "push", G),
 (W(11, "Never"), l[12], P_(Sf, -11.2, 26.5, 2.4), dict(size="medium", yaw=10, dist=6), "push", G),
 (l[12], T.dur + 0.15, P_(Sf, -11.5, 23.4, 1.3), dict(size="full", yaw=-20, dist=4.6), "orbit", G),
]
for i, (t0, t1, at, kw, mv, lk) in enumerate(cams):
    kw.setdefault("height", "high" if kw.get("size") == "wide" else "chest"); c = Cam(t0, t1, at, into="cut", look=lk, name="s%02d" % i, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.2)
    elif mv == "pull": c.pull(0.3)
    elif mv == "arc": c.arc(14)
    elif mv == "crane": c.crane(6)
    elif mv == "orbit": c.orbit(-14)
    elif mv == "pan": c.arc(-18)
    elif mv == "shake": c.push(0.15).shake(W(5, "closing"))
ink_outlines()
