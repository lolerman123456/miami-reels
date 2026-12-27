# tl-pushrod: "The Two Inch Rule" (TruLoader, Dec 25) -- 49 CFR 393.47(e): pushrod stroke readjustment limits, clamp Type 30
# standard 2 in, long stroke 2.5 in. Marcus fictional; chalk-mark check = standard practice. L2 plug, Jett.
import math, os, json, random
from mathutils import Vector as V
from rk import *
import rk
from char3d import Person
import char3d
char3d.TEMPO = 1.6; char3d.BOUNCE = 0.6

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, "timing.json")))
WORDS = [(w["w"], w["s"], w["e"]) for l in TM["lines"] for w in l["words"]]
def W(word, k=1, after=0.0):
    n = 0
    for (w, s, e) in WORDS:
        if s >= after and w.lower().strip(".,?!'") == word.lower().strip(".,?!'"):
            n += 1
            if n == k: return s
    raise KeyError(word)
def L(i): return TM["lines"][i]["words"][0]["s"]
DUR = round(TM["video_end"], 2)
setup(dur=DUR)
from rk_modern import *
day_sky(top=(0.22, 0.46, 0.95), horizon=(0.95, 0.86, 0.72), warm=0.35, strength=1.0)
rk.CAM_ENERGY = 24.0; rk.CAM_EASE = "flow"

def vis(ob, windows, kids=True):
    obs = [ob] + (list(ob.children_recursive) if kids else [])
    for o in obs:
        key(o, -1, hide=True)
        for a, b in windows: key(o, a, hide=False); key(o, b, hide=True)
    rk._const(obs)

def pop(ob, t0, dur=0.22):
    key(ob, -1, scale=(0.01, 0.01, 0.01)); key(ob, t0 - 0.01, scale=(0.01, 0.01, 0.01)); key(ob, t0 + dur, scale=(1, 1, 1))

def lin(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in rk._fcurves(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

def mover(root, x0, y, v, c, t0=-1.0, t1=None):
    """a vehicle along +X at speed v (x = x0 at t=0), keyed linear from t0 to t1"""
    t1 = DUR + 1 if t1 is None else t1
    key(root, t0, loc=c + V((x0 + v * t0, y, 0))); key(root, t1, loc=c + V((x0 + v * t1, y, 0))); lin(root)

FOLK = ["#c8352f", "#3f5f8a", "#2f8a52", "#e07a2e", "#f2c230", "#1d2a44", "#d24a7a", "#4aa3a0", "#8a6a52", "#7a4fd0"]
HAIR = ["#3a2a1e", "#7a4a2a", "#1b1410", "#c8a060", "#a86b34", "#5a5a5a"]
def folk(name, at, yaw, i, live=True, **kw):
    d = dict(outfit=FOLK[i % len(FOLK)], hair=HAIR[i % len(HAIR)], hair_style=["short", "bun", "spiky", "short"][i % 4],
             hat=[None, "cap", None, "flatcap", None, "fedora"][i % 6], hat_color=FOLK[(i + 3) % len(FOLK)], seed=500 + i, patches=())
    d.update(kw); q = Person(name, at=at, yaw=yaw, **d)
    if live: q.liven(0, DUR, every=1.1 + (i % 4) * 0.1, seed=i)
    return q

MARC = dict(outfit="#2f8a52", hair="#1b1410", hair_style="short", hat="cap", hat_color="#c8352f", seed=1227, patches=("tag",), tag_text="MARCUS")
BUD = dict(outfit="#f2c230", hair="#7a4a2a", hair_style="spiky", hat=None, seed=1228, patches=())
MECH = dict(outfit="#2f5d8a", hair="#3a2a1e", hair_style="short", hat="cap", hat_color="#1d2a44", seed=1229, patches=("badge",))
CABCOL = "#7a4fd0"; CARS = ["#f4f4f0", "#c8352f", "#2f5d8a", "#f2c230", "#1b1d22", "#8a8f96", "#2f8a52", "#7a4fd0"]
SAND = M("#d9b98a", rough=0.95); ASPH = M("#3a3c40", rough=0.85); LANE = M("#f4f4f0", rough=0.6); YEL = M("#f2c230", rough=0.6)

def freeway(c, lanes=2, length=900.0, name="fw"):
    """one carriageway along X centred at c: `lanes` lanes 3.7 m wide, white dashes between, yellow left edge, white right edge"""
    w = lanes * 3.7
    box((length, w + 3.0, 0.04), c, ASPH, bevel=0.0, name=name)
    box((length, 0.15, 0.012), c + V((0, w / 2 - 0.1, 0.04)), YEL, bevel=0.0, name=name + "_yl")
    box((length, 0.15, 0.012), c + V((0, -w / 2 + 0.1, 0.04)), LANE, bevel=0.0, name=name + "_wl")
    for k in range(1, lanes):
        y = -w / 2 + k * 3.7
        for j in range(int(length / 12)): box((3.0, 0.12, 0.012), c + V((-length / 2 + 6 + j * 12, y, 0.04)), LANE, bevel=0.0, name=name + "_d")
    return [-w / 2 + 1.85 + k * 3.7 for k in range(lanes)]      # lane centre y offsets, right lane first

def speed_sign(at, name, yaw=-90.0):
    """California pair: SPEED LIMIT 70 over a smaller TRUCKS 55 MAXIMUM (faces -X at yaw -90: toward traffic heading +X)"""
    big = board(at + V((0, 0, 0)), 1.9, 2.3, ["SPEED", "LIMIT", "70"], yaw=yaw, bg="#f4f4f0", fg="#111215", emit=0.25, post=2.7, name=name + "_70")
    small = board(at + V((0, 0, 0)), 1.9, 1.25, ["TRUCKS", "55", "MAXIMUM"], yaw=yaw, bg="#f4f4f0", fg="#111215", emit=0.25, post=1.3, name=name + "_55")
    return big, small

def palm(at, h=11.0, name="palm"):
    o = V(at); P = [cyl(0.22, h, o, M("#8a6a4a", rough=0.8), r2=0.16, seg=10, name=name + "_trunk")]
    for k in range(7):
        a = math.radians(k * 360 / 7)
        P.append(ball(1.0, o + V((math.cos(a) * 1.4, math.sin(a) * 1.4, h - 0.3)), M("#3f7a30", rough=0.7), scale=(1.6, 0.5, 0.15), name=name + "_frond"))
        P[-1].rotation_euler = (0, math.radians(18), a)
    return P

def country(c, seed=1, size=(1400, 600)):
    ground(c, size, M("#5f8f3a", rough=0.95), name="cy_ground")
    r = random.Random(seed)
    for k in range(9):
        ball(1.0, c + V((-650 + k * 160 + r.uniform(-30, 30), r.choice([-1, 1]) * r.uniform(180, 280), -20)), M(r.choice(["#4f7f34", "#5a8a3c", "#46723a"]), rough=0.95), scale=(r.uniform(110, 170), r.uniform(60, 90), r.uniform(40, 70)), name="cy_hill", seg=24)
    for k in range(220):
        x = r.uniform(-600, 600); y = r.choice([-1, 1]) * r.uniform(16, 130)
        (pine if k % 3 else tree)(c + V((x, y, 0)), h=r.uniform(6, 13), name="cy_tree")
    for k in range(160):
        x = r.uniform(-600, 600); y = r.choice([-1, 1]) * r.uniform(11, 60)
        ball(1.0, c + V((x, y, 0.0)), M(r.choice(["#3f6f2a", "#6f8f3a", "#7a9a48"]), rough=0.9), scale=(r.uniform(0.5, 1.2), r.uniform(0.5, 1.2), r.uniform(0.35, 0.8)), name="cy_bush", seg=10)
    for x in range(-600, 620, 55): utility_pole(c + V((x, 26, 0)), h=9)

def hatchback(col, name):
    P = [box((3.9, 1.72, 0.72), V((0, 0, 0.32)), PAINT(col), bevel=0.14, name=name + "_body", seg=4),
         box((2.3, 1.56, 0.62), V((-0.35, 0, 1.0)), PAINT(col), bevel=0.16, name=name + "_cab", seg=4),
         box((2.0, 1.6, 0.46), V((-0.3, 0, 1.06)), M("#22304a", rough=0.1, spec=0.8), bevel=0.1, name=name + "_glass"),
         box((0.06, 1.3, 0.18), V((-1.96, 0, 0.78)), emit_mat(name + "_brk", (1.0, 0.08, 0.05), 0.4), bevel=0.0, name=name + "_tail")]
    for sx in (-1.25, 1.25):
        for sy in (-0.86, 0.86): P.append(cyl(0.34, 0.24, V((sx, sy - 0.12, 0.34)), M("#16171a", rough=0.7), rot=(-90, 0, 0), seg=24, name=name + "_whl"))
    return group(name, P, at=V((0, 0, 0)))

def drive(ob, pos, y, step=0.2):
    t = -1.0
    while t <= DUR + 1:
        key(ob, t, loc=V((pos(t), y, 0))); t += step
    lin(ob)

CHROME2 = M("#d8dce2", rough=0.15, metal=1.0); BLKP = M("#1b1d22", rough=0.45, metal=0.3); RED = M("#c8231a", rough=0.4)
IN = 0.0254 * 8.0      # one inch on the giant model
def ext(t_in): return t_in * IN

# ============================================================== B: the giant brake can (8x), a ruler, chalk on the rod
B = V((0, 1000, 0))
ground(B, (300, 300), M("#2a2d34", rough=0.6, spec=0.3), name="b_floor")
box((9, 5, 0.6), B + V((0, 0, 0)), M("#3a3d44", rough=0.5, metal=0.2), bevel=0.05, name="b_plinth")
H = B + V((-1.4, 0, 2.2))       # chamber centre; the rod points +X
for k, (x, r, l) in enumerate([(-0.6, 0.86, 0.5), (0.0, 0.86, 0.55)]):
    cyl(r, l, H + V((x, 0, 0)), BLKP, rot=(0, 90, 0), seg=48, name="b_half", bevel=0.04)
cyl(0.92, 0.12, H + V((-0.05, 0, 0)), CHROME2, rot=(0, 90, 0), seg=48, name="b_clamp")
for k in range(4):
    a = math.radians(45 + 90 * k)
    cyl(0.05, 0.5, H + V((0.55, math.cos(a) * 0.45, math.sin(a) * 0.45)), CHROME2, rot=(0, 90, 0), seg=12, name="b_stud")
cyl(0.09, 1.4, H + V((-0.9, 0.3, 0.6)), M("#111111", rough=0.6), rot=(0, 70, 0), seg=14, name="b_hose")
box((0.3, 2.2, 0.5), H + V((0.55, 0, -1.6)), M("#4a4d55", rough=0.5, metal=0.5), bevel=0.04, name="b_bracket")
rod = [cyl(0.11, 2.0, V((0, 0, 0)), CHROME2, rot=(0, 90, 0), seg=24, name="b_rod"),
       box((0.35, 0.3, 0.4), V((2.0, 0, -0.2)), M("#6a6e76", rough=0.4, metal=0.8), bevel=0.04, name="b_clevis"),
       cyl(0.125, 0.07, V((0.02, 0, 0)), M("#f4f4f0", rough=0.9), rot=(0, 90, 0), seg=24, name="b_chalk")]
ROD0 = H + V((0.55, 0, 0))
rodg = group("b_rodg", rod, at=V((0, 0, 0))); rodg.location = ROD0
arm = box((0.3, 0.25, 2.6), V((0, 0, -2.3)), M("#c8a020", rough=0.4, metal=0.6), bevel=0.05, name="b_slack")
armg = group("b_armg", [arm, cyl(0.35, 0.4, V((0, 0, -2.3)), M("#8a8f96", rough=0.4, metal=0.7), rot=(90, 0, 0), seg=24, name="b_cam")], at=V((0, 0, -2.3)))
AP = ROD0 + V((2.15, 0, -2.5)); armg.location = AP
def stroke(t, inch, hold=0.6, back=True):
    for ob, pos, ang in ((rodg, ROD0, None), (armg, AP, 1)):
        d = ext(inch)
        if ang is None:
            key(ob, t, loc=pos); key(ob, t + 0.3, loc=pos + V((d, 0, 0))); key(ob, t + 0.3 + hold, loc=pos + V((d, 0, 0)))
            if back: key(ob, t + 0.6 + hold, loc=pos)
        else:
            a = math.degrees(math.atan2(d, 2.5))
            key(ob, t, rot=(0, 0, 0)); key(ob, t + 0.3, rot=(0, a, 0)); key(ob, t + 0.3 + hold, rot=(0, a, 0))
            if back: key(ob, t + 0.6 + hold, rot=(0, 0, 0))
key(rodg, -1, loc=ROD0); key(armg, -1, rot=(0, 0, 0))
stroke(0.3, 2.0, hold=2.4)
stroke(W("Press") - 0.1, 1.2, hold=0.8)
stroke(W("farther") - 0.5, 1.8, hold=0.9)
stroke(W("Past") , 2.5, hold=2.6)
stroke(L(5), 2.0, hold=1.0)
stroke(L(6) + 0.1, 2.5, hold=1.2)
stroke(W("One", 1, L(8)) - 0.1, 2.3, hold=1.6)
stroke(L(11) + 0.1, 2.0, hold=3.0, back=False)
RX = ROD0 + V((0.02, -0.55, 0.35))     # ruler: inch ticks from the chamber face
ruler = [box((ext(3.0) + 0.1, 0.04, 0.2), RX + V((ext(1.5), 0, 0)), M("#f2c230", rough=0.5, emit=0.3), bevel=0.0, name="b_ruler", origin="center")]
for k in range(4):
    ruler.append(box((0.035, 0.06, 0.3), RX + V((ext(k), -0.01, 0.05)), M("#111215", rough=0.5), bevel=0.0, name="b_tick", origin="center"))
lim2 = box((0.04, 0.08, 1.4), RX + V((ext(2.0), 0, -0.2)), emit_mat("b_l2m", (1.0, 0.25, 0.2), 4.0), bevel=0.0, name="b_lim2", origin="center")
lim25 = box((0.04, 0.08, 1.4), RX + V((ext(2.5), 0, -0.2)), emit_mat("b_l25m", (1.0, 0.65, 0.15), 4.0), bevel=0.0, name="b_lim25", origin="center")
vis(lim2, [(L(5) - 0.1, L(6)), (L(8), DUR + 1)]); vis(lim25, [(L(6) - 0.1, L(7))])
bL1 = board(RX + V((ext(2.0) - 0.4, 0.3, 1.25)), 1.5, 0.7, ["TYPE 30", "2 IN MAX"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.6, depth=0.03, name="b_s1")
bL2 = board(RX + V((ext(2.0) - 0.4, 0.3, 1.25)), 1.5, 0.7, ["LONG STROKE", "2.5 IN MAX"], yaw=0, bg="#3a2a0f", fg="#ffb03a", emit=1.6, depth=0.03, name="b_s2")
bOA = board(B + V((-1.0, -1.5, 3.7)), 2.8, 0.9, ["OUT OF", "ADJUSTMENT"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.6, depth=0.03, name="b_oa")
vis(bL1, [(L(5) - 0.1, L(6))]); vis(bL2, [(L(6) - 0.1, L(7))]); vis(bOA, [(W("adjustment", 1, L(4)) - 0.2, L(5))])
bEnd = board(B + V((-1.0, -1.5, 3.7)), 2.8, 0.9, ["2 IN. MAX", "MEASURE IT"], yaw=0, bg="#111215", fg="#f2c230", emit=1.6, depth=0.03, name="b_end")
vis(bEnd, [(L(11) - 0.1, DUR + 1)])
for k in range(6): light("SPOT", B + V((-6 + k * 2.4, -7, 7)), 900, col=(1.0, 0.95, 0.88), rot=(55, 0, (k - 2.5) * 6), name="b_spot")
light("AREA", B + V((0, -12, 6)), 2500, col=(0.85, 0.9, 1.0), size=14, rot=(70, 0, 0), name="b_fill")
light("AREA", B + V((0, 6, 6)), 1200, col=(0.5, 0.65, 1.0), size=10, rot=(-60, 0, 0), name="b_rim")
for k in range(10): box((0.6, 0.6, 3.5 + (k % 3)), B + V((-12 + k * 2.7, 9, 0)), M(["#1d4f9a", "#c8352f", "#f2c230"][k % 3], rough=0.5, emit=0.25), bevel=0.05, name="b_pillar")

# ============================================================== A: Ohio truck stop: Marcus's rig, chalk in hand, his buddy
A = V((0, 0, 0))
country(A, seed=8)
ground(A + V((0, 0, 0.02)), (160, 60), M("#4e5054", rough=0.9), name="a_lot")
SR = A + V((0, 0, 0))
rig = semi(SR, yaw=0, cab=CABCOL, trailer="#eeeee8", name="a_rig", lights_on=False)
for k in range(3): semi(A + V((-6 + k * 0.0, 9 + k * 4.5, 0)) + V((k * 6, 0, 0)), yaw=0, cab=["#c8352f", "#f2c230", "#2f8a52"][k], trailer="#d8dde4", name=f"a_q{k}", lights_on=False)
store(A + V((20, 22, 0)), w=18, d=10, h=4.6, sign="TRUCK STOP", col="#c8352f")
canopy(A + V((-30, 26, 0)), w=24, d=10, h=5.5, col="#1d4f9a")
for k in range(4): pump(A + V((-36 + k * 4, 26, 0)))
for k in range(5): cone(A + V((-20 + k * 8, -7, 0)))
AX = SR + V((-12.0, -1.3, 0))          # rear trailer axle, driver side
marc = Person("marc", at=AX + V((0.6, -1.0, 0)), yaw=160, **MARC)
chalk = box((0.03, 0.03, 0.09), V((0, 0, 0)), M("#f4f4f0", rough=0.9), bevel=0.005, name="a_chalk"); marc.hold("R", chalk, offset=(0, -0.05, 0.02))
marc.expr(L(1), "happy"); marc.pose(L(1) + 0.2, "wave", side=1)
marc.pose(W("marks") - 0.1, "reach", side=1); marc.expr(W("marks"), "determined")
marc.pose(W("measures") - 0.1, "point", side=1); marc.expr(W("past", 1, L(8)), "shocked")
bud = Person("bud", at=SR + V((4.0, -2.4, 0)), yaw=200, **BUD)
bud.expr(L(7), "happy"); bud.pose(W("buddy") - 0.1, "wave", side=-1)
for k, (x, y, yw) in enumerate([(14, 16, 200), (17, 15.5, 160), (-26, 22, 40), (-23, 21, -30), (24, -5, 150), (-18, -5, 20)]): folk(f"a_w{k}", A + V((x, y, 0)), yw, k + 30)
sun(A + V((0, 0, 40)), energy=2.4, rot=(-38, 8, 205), col=(1.0, 0.92, 0.8), name="a_sun")
light("AREA", A + V((0, -50, 25)), 2600, col=(0.85, 0.9, 1.0), size=90, rot=(50, 0, 0), name="a_fill")

# ============================================================== D: the shop: rig in the bay, a mechanic with a wrench
D = V((1000, 1000, 0))
country(D, seed=31, size=(800, 500))
ground(D + V((0, 0, 0.02)), (120, 50), M("#4e5054", rough=0.9), name="d_lot")
warehouse(D + V((0, 14, 0)), w=36, d=16, h=9, sign="TRUCK SERVICE", doors=3)
DR = D + V((-2, 2, 0))
drig = semi(DR, yaw=0, cab=CABCOL, trailer="#eeeee8", name="d_rig", lights_on=False)
mech = Person("mech", at=DR + V((-11.4, -2.4, 0)), yaw=20, **MECH)
wr = box((0.03, 0.03, 0.28), V((0, 0, 0)), M("#a8acb3", rough=0.3, metal=0.9), bevel=0.005, name="d_wrench"); mech.hold("R", wr, offset=(0, -0.05, 0.05))
mech.pose(L(9) + 0.3, "raise", side=1); mech.expr(L(9), "happy")
marcD = Person("marcD", at=DR + V((-8.6, -3.2, 0)), yaw=200, **MARC)
marcD.pose(L(9) + 0.2, "point", side=1)
for k, (x, y, yw) in enumerate([(10, 6, 200), (13, 5.5, 160), (-18, 6, 40)]): folk(f"d_w{k}", D + V((x, y, 0)), yw, k + 60)
sun(D + V((0, 0, 40)), energy=2.4, rot=(-38, 8, 205), col=(1.0, 0.92, 0.8), name="d_sun")
light("AREA", D + V((0, -40, 25)), 2600, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="d_fill")

# ============================================================== E: the cab (buddy presses the brake; later Marcus with the TruLoader phone)
E = V((1000, 0, 0))
country(E, seed=9, size=(800, 500))
LE = freeway(E + V((0, -1.85, 0)), 2, name="e_fw")
DASH = M("#2a2c30", rough=0.6); SEAT = M("#3a3d44", rough=0.8); TRIM = M("#5a5e66", rough=0.6); BODYC = M(CABCOL, rough=0.4, spec=0.5)
box((2.6, 2.6, 0.08), E + V((0.1, 0, 1.0)), M("#26282c", rough=0.9), bevel=0.0, name="e_floor")
Z = 1.0     # the cab floor sits 1 m above the road
for (sz, at, m, nm) in [((0.5, 2.5, 0.42), (0.95, 0, 0.75), DASH, "dash"), ((0.55, 0.65, 0.12), (-0.2, 0, 0.6), SEAT, "cush"),
                        ((0.18, 0.7, 1.15), (-0.55, 0, 0.6), SEAT, "back"), ((0.75, 0.32, 0.8), (-0.05, -0.62, 0.0), TRIM, "console"),
                        ((0.55, 0.65, 0.12), (-0.2, -1.25, 0.6), SEAT, "pcush"), ((0.18, 0.7, 1.15), (-0.55, -1.25, 0.6), SEAT, "pback"),
                        ((0.06, 2.6, 1.0), (-0.9, 0, 0.0), BODYC, "rw0"), ((0.06, 2.6, 0.5), (-0.9, 0, 1.85), BODYC, "rw1"),
                        ((0.2, 0.08, 2.3), (1.2, 1.3, 0.0), BODYC, "ap"), ((0.2, 0.08, 2.3), (1.2, -1.3, 0.0), BODYC, "app"),
                        ((2.2, 0.08, 0.95), (0.15, 1.3, 0.0), BODYC, "dl"), ((2.2, 0.08, 0.32), (0.15, 1.3, 2.0), BODYC, "dt"),
                        ((2.3, 2.7, 0.08), (0.15, 0, 2.3), BODYC, "roof"), ((0.1, 2.6, 0.14), (1.2, 0, 2.2), BODYC, "hdr"),
                        ((0.08, 0.08, 1.0), (0.6, 1.3, 0.95), BODYC, "bp"), ((1.8, 2.6, 1.0), (0.1, 0, -1.0), BODYC, "under")]:
    box(sz, E + V((at[0], at[1], at[2] + Z)), m, bevel=0.03, name="e_" + nm)
torus(0.2, 0.025, E + V((0.55, 0.0, 1.2 + Z)), M("#1b1d22", rough=0.5), rot=(0, 60, 0), name="e_wheel")
spd = board(E + V((0.78, -0.5, 1.3 + Z)), 0.34, 0.16, ["PARK"], yaw=0, bg="#0b1a10", fg="#5ff07a", emit=1.6, depth=0.02, name="e_spd")
spd.rotation_euler = (math.radians(-30), 0, math.radians(-90))

budE = Person("budE", at=E + V((-0.2, 0.0, Z)), yaw=90, **BUD)
budE.pose(W("holds") - 0.1, "press", side=1); budE.expr(W("holds"), "determined")
budE.hide(-1); budE.show(L(7) - 0.5); budE.hide(L(8))
marcE = Person("marcE", at=E + V((-0.2, 0.0, Z)), yaw=90, **MARC)
marcE.hide(L(7) - 0.5); marcE.show(L(8)); marcE.pose(0, "hold2"); marcE.look(L(10) + 0.2, yaw=-30, pitch=-8, dur=0.3); marcE.expr(L(10), "happy")
HB = E + V((1.15, -0.62, 1.82 + Z))
pb = board(HB + V((0, 0, -0.2)), 1.4, 0.6, ["ONE SEARCH", "MULTIPLE", "LOAD BOARDS"], yaw=-90, bg="#0b1a3a", fg="#5fb0ff", emit=1.6, depth=0.02, name="e_plug")
vis(pb, [(W("One", 1, L(10)) - 0.1, L(11))])
bk = board(HB + V((0, 0, -0.1)), 1.4, 0.4, ["FULL BRAKE"], yaw=-90, bg="#3a0f14", fg="#ff6a5a", emit=1.6, depth=0.02, name="e_brk")
vis(bk, [(W("holds") - 0.1, L(8))])
phE = phone(E + V((0.72, -0.42, 1.5 + Z)), screen="TruLoader", name="e_phone"); phE.rotation_euler = (0, 0, math.radians(-90)); phE.scale = (2.4, 2.4, 2.4)
vis(phE, [(L(10) - 0.5, DUR + 1)])
sun(E + V((0, 0, 40)), energy=3.0, rot=(-34, 8, 230), col=(1.0, 0.9, 0.78), name="e_sun2")

# ============================================================== cameras
GC = B + V((-0.4, 0, 2.6))
# 0 hook: in on the rod as it shoves out two inches along the ruler
fly(0.0, L(1), [RX + V((2.4, -2.6, 1.2)), RX + V((1.4, -2.0, 0.8)), RX + V((0.8, -1.7, 0.6))], [RX + V((0.0, 0.5, 0.2)), RX + V((0.3, 0.3, 0.1)), RX + V((0.4, 0.2, 0.05))], lens=[16, 18, 20], ease="glide", energy=0)
# 1 Marcus at the truck stop
fly(L(1), L(2), [A + V((-30, -24, 9)), A + V((-18, -12, 4)), AX + V((2.8, -5.0, 1.8))], [A + V((-12, 0, 1.5)), AX + V((0.6, -0.8, 1.4)), AX + V((0.6, -1.0, 1.35))], lens=[18, 20, 22], into="cut", energy=0)
# 2 behind every wheel: low at the axle, then the giant can strokes
fly(L(2), W("Press"), [AX + V((-3.0, -3.0, 0.6)), AX + V((-2.4, -2.8, 0.55)), AX + V((-1.9, -2.6, 0.55))], [AX + V((-0.8, 0.6, 0.6)), AX + V((-0.6, 0.6, 0.55)), AX + V((-0.5, 0.7, 0.55))], lens=[16, 16, 18], into="cut", energy=0)
fly(W("Press"), L(3), [GC + V((-3.5, -8.0, 2.4)), GC + V((-1.5, -8.6, 2.0)), GC + V((0.5, -8.4, 1.6))], [GC, GC + V((0.3, 0, -0.1)), GC + V((0.6, 0, -0.2))], lens=[18, 18, 18], into="cut", energy=0)
# 3 the rod travels farther: low side push
fly(L(3), L(4), [ROD0 + V((3.6, -3.6, -0.8)), ROD0 + V((2.8, -3.2, -0.6)), ROD0 + V((2.2, -2.9, -0.4))], [ROD0 + V((1.0, 0, -0.4)), ROD0 + V((1.2, 0, -0.5)), ROD0 + V((1.4, 0, -0.6))], lens=[16, 17, 18], into="cut", energy=0)
# 4 out of adjustment: wide, board up top
fly(L(4), L(5), [GC + V((1.5, -9.5, 2.6)), GC + V((0.5, -9.0, 2.2)), GC + V((-0.5, -8.6, 2.0))], [GC + V((0, 0, 0.8)), GC + V((-0.2, 0, 0.9)), GC + V((-0.4, 0, 1.0))], lens=[17, 17, 17], into="cut", energy=0)
# 5 standard Type 30: 2 inches on the ruler
fly(L(5), L(6), [RX + V((ext(2.0) - 0.2, -2.4, 0.9)), RX + V((ext(2.0) - 0.35, -2.3, 0.85)), RX + V((ext(2.0) - 0.5, -2.2, 0.8))], [RX + V((ext(2.0) - 0.3, 0, 0.6)), RX + V((ext(2.0) - 0.4, 0, 0.6)), RX + V((ext(2.0) - 0.45, 0, 0.6))], lens=[16, 16, 16], into="cut", energy=0)
# 6 long stroke: two and a half
fly(L(6), L(7), [RX + V((ext(2.5) - 1.0, -2.4, 0.9)), RX + V((ext(2.5) - 0.85, -2.3, 0.85)), RX + V((ext(2.5) - 0.7, -2.2, 0.8))], [RX + V((ext(2.5) - 0.6, 0, 0.6)), RX + V((ext(2.5) - 0.55, 0, 0.6)), RX + V((ext(2.5) - 0.5, 0, 0.6))], lens=[16, 16, 16], into="cut", energy=0)
# 7 Marcus chalks the rod, then his buddy in the cab holds the brake
fly(L(7), W("buddy"), [AX + V((2.4, -3.8, 1.5)), AX + V((1.9, -3.4, 1.3)), AX + V((1.5, -3.1, 1.15))], [AX + V((0.4, -0.6, 1.1)), AX + V((0.3, -0.5, 1.0)), AX + V((0.2, -0.3, 0.9))], lens=[20, 20, 22], into="cut", energy=0)
fly(W("buddy"), L(8), [E + V((0.95, -0.4, 1.8 + Z)), E + V((0.95, -0.3, 1.75 + Z)), E + V((0.9, -0.2, 1.7 + Z))], [E + V((-0.2, 0.0, 1.35 + Z)), E + V((-0.2, 0.0, 1.3 + Z)), E + V((0.2, -0.3, 1.4 + Z))], lens=[15, 15, 15], into="cut", energy=0)
# 8 measures every mark: the ruler, then Marcus shocked
fly(L(8), W("One", 1, L(8)) + 0.9, [RX + V((ext(1.0), -2.2, 0.9)), RX + V((ext(1.8), -2.0, 0.8)), RX + V((ext(2.2), -1.9, 0.7))], [RX + V((ext(1.0), 0, 0.1)), RX + V((ext(1.8), 0, 0.1)), RX + V((ext(2.2), 0, 0.15))], lens=[18, 18, 20], into="cut", energy=0)
fly(W("One", 1, L(8)) + 0.9, L(9), [AX + V((2.6, -4.6, 1.6)), AX + V((2.4, -4.3, 1.6)), AX + V((2.2, -4.0, 1.55))], [AX + V((0.6, -1.0, 1.4)), AX + V((0.6, -1.0, 1.4)), AX + V((0.6, -1.0, 1.4))], lens=[24, 26, 28], into="cut", energy=0)
# 9 the shop
fly(L(9), L(10), [D + V((-18, -16, 6)), D + V((-12, -12, 3.6)), DR + V((-7.0, -8.5, 2.2))], [DR + V((-6, 0, 2.0)), DR + V((-9.5, -2.6, 1.4)), DR + V((-10.0, -2.8, 1.3))], lens=[18, 20, 22], into="cut", energy=0)
# 10 the plug: phone on the dash, then the board
fly(L(10), L(11), [E + V((0.2, -0.95, 1.6 + Z)), E + V((0.1, -0.8, 1.75 + Z)), E + V((-0.65, -0.62, 1.95 + Z))], [E + V((0.72, -0.42, 1.5 + Z)), E + V((0.8, -0.5, 1.6 + Z)), HB + V((0, 0, -0.15))], lens=[18, 16, 13], into="cut", energy=0)
# 11 last line: crane out from the giant can, the end board
fly(L(11), DUR, [RX + V((1.2, -2.2, 0.6)), GC + V((0.5, -6.0, 1.8)), GC + V((0.0, -9.0, 3.0))], [RX + V((ext(2.0), 0, 0.1)), GC + V((-0.3, 0, 0.6)), B + V((-1.0, 0, 3.1))], lens=[18, 17, 16], into="cut", energy=0)
