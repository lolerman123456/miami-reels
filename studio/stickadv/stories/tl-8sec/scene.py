# tl-8sec: "The Eight Second Gap" (TruLoader, Dec 25) -- CDL manual 2.7 / FMCSA: 1 s per 10 ft of vehicle length, +1 s over 40 mph;
# count from a fixed mark; 49 CFR 383.51: following too closely = serious violation (2 in 3 yrs = 60 days). Maya, fictional. L0, Jett.
import math, os, json, random, bpy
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

MAYA = dict(outfit="#2f8a52", hair="#3a2a1e", hair_style="ponytail", hat="cap", hat_color="#f2c230", seed=712, patches=("tag",), tag_text="MAYA")
CABCOL = "#c8352f"; CARS = ["#f4f4f0", "#c8352f", "#2f5d8a", "#f2c230", "#1b1d22", "#8a8f96", "#2f8a52", "#7a4fd0"]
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

# ============================================================== A: green interstate under an overpass (traffic heading +X)
A = V((0, 0, 0))
country(A, seed=4)
LA = freeway(A, 2, name="a_fw")
freeway(A + V((0, 16, 0)), 2, name="a_fw2")
box((1200, 6.0, 0.05), A + V((0, 8.0, 0)), M("#6f9a44", rough=0.95), bevel=0.0, name="a_median")
OVX = A.x + 150.0
CON = M("#b9b6ae", rough=0.8)
box((11.0, 70.0, 1.3), V((OVX, A.y + 8, 6.4)), CON, bevel=0.05, name="a_deck")
box((11.0, 0.3, 1.0), V((OVX, A.y - 27, 7.7)), CON, bevel=0.03, name="a_rail")
for y in (-11.5, 8.0, 27.0): box((1.4, 2.2, 6.4), V((OVX, A.y + y, 0)), CON, bevel=0.05, name="a_pier")
for sy in (-1, 1): box((11.0, 0.5, 0.012), V((OVX, A.y + sy * 30, 0)), CON, bevel=0.0, name="a_x")
box((10.0, 10.4, 0.01), V((OVX, A.y + LA[0] + 1.85, 0.05)), M("#1e2024", rough=0.9), bevel=0.0, name="a_shadow")
ovs = board(V((OVX - 5.6, A.y - 3.2, 5.9)), 3.4, 1.0, ["EXIT 112", "MILL RD"], yaw=-90, bg="#1f6b3a", fg="#ffffff", emit=0.5, depth=0.04, name="a_ovsign")
YL = A.y + LA[0]
VA = 6.0
TC = W("crosses")                    # the car's back bumper crosses the shadow (x = OVX - 5)
TB = W("slams")
def brake(t, t0, v, dur):
    if t <= t0: return v * (t - t0)
    u = min(t - t0, dur); return v * u - 0.5 * (v / dur) * u * u
SX = OVX - 5.0
def carx(t): return SX + 1.95 + brake(t, TB, VA, 1.8) + VA * (TB - TC) if True else 0
def rigx(t): return SX - 6.2 + brake(t, TB + 0.7, VA, 4.5) + VA * (TB + 0.7 - TC - 8.3)
car = hatchback("#2f7fd8", "a_car"); drive(car, carx, YL)
rig = semi(A, yaw=0, cab=CABCOL, trailer="#eeeee8", name="a_rig", lights_on=False); drive(rig["root"], rigx, YL)
tail = bpy.data.materials.get("a_car_brk")
if tail: kmat(tail, -1, 0.4); kmat(tail, TB - 0.02, 0.4); kmat(tail, TB + 0.08, 9.0)
for k in range(8):   # far traffic in the left lane and the other carriageway
    ob = pickup(A, yaw=0, col=CARS[k], name=f"a_l{k}", lights_on=False, beams=False)
    mover(ob["root"], -260.0 - k * 45.0, LA[1], VA * 1.5, A)
    ob = pickup(A, yaw=180, col=CARS[(k + 3) % 8], name=f"a_eb{k}", lights_on=False, beams=False)
    mover(ob["root"], 300.0 + k * 50.0, 16 + [-1.85, 1.85][k % 2], -VA * 1.3, A)
for k in range(8):
    b = board(V((OVX - 12.0, A.y - 7.4, 0)), 2.6, 2.2, [str(k + 1)], yaw=-90, bg="#1769ff", fg="#ffffff", emit=1.4, post=1.6, name=f"a_n{k}")
    vis(b, [(TC + k, TC + k + 1.0)])
ok = board(V((OVX - 12.0, A.y - 7.4, 0)), 3.8, 1.8, ["8 SECONDS", "GAP OK"], yaw=-90, bg="#0f2a14", fg="#5ff07a", emit=1.4, post=1.6, name="a_ok")
vis(ok, [(TC + 8.0, L(8))])
gapb = board(V((rigx(TB) + 40, A.y - 9.0, 0)), 4.0, 1.4, ["8 SECONDS", "OF ROAD"], yaw=-90, bg="#3a2a06", fg="#f2c230", emit=1.3, post=1.8, name="a_gap")
pop(gapb, W("eight", 1, L(10)) - 0.1)
sun(A + V((0, 0, 40)), energy=3.2, rot=(-30, 6, 200), col=(1.0, 0.92, 0.8), name="a_sun")
light("AREA", A + V((0, -60, 30)), 7000, col=(0.85, 0.9, 1.0), size=100, rot=(50, 0, 0), name="a_fill")

# ============================================================== B: CDL school yard (the rule, measured along Maya's rig)
B = V((0, 1000, 0))
ground(B, (600, 400), M("#a9a69e", rough=0.85), name="b_ground")
for k in range(60): (pine if k % 2 else tree)(B + V((-280 + k * 9.5, 70 + (k % 3) * 9, 0)), h=8 + k % 5)
warehouse(B + V((0, 30, 0)), w=46, d=16, h=8, col="#3f5f8a", doors=4, sign="CDL SCHOOL", name="b_wh")
RB = B + V((4.0, 0, 0))
semi(RB, yaw=0, cab=CABCOL, trailer="#eeeee8", name="b_rig", lights_on=False)
for k in range(10): cone(B + V((-26 + k * 5.2, -9.0, 0)))
for k in range(3): semi(B + V((-30 + k * 26, 16, 0)), yaw=0, cab=["#2f8a52", "#1d4f9a", "#f2c230"][k], trailer="#d8dde4", name=f"b_p{k}", lights_on=False)
X0 = RB.x - 13.6; SEG = (19.8) / 7
for k in range(7):
    blk = box((SEG - 0.06, 0.5, 0.25), V((X0 + SEG * (k + 0.5), B.y - 2.2, 0)), M(["#1769ff", "#f2c230"][k % 2], rough=0.5), bevel=0.02, name=f"b_seg{k}")
    lab = board(V((X0 + SEG * (k + 0.5), B.y - 2.45, 0.25)), 1.9, 0.75, [f"{k + 1} SEC"], yaw=0, bg="#111215", fg="#ffffff", emit=1.0, post=0.0, name=f"b_lab{k}")
    t = W("One", 1, L(2)) + k * (W("Seventy", 1, L(2)) - W("One", 1, L(2))) / 7
    pop(blk, t); pop(lab, t)
plus = board(V((X0 + 19.8 + 1.7, B.y - 2.45, 0)), 1.8, 1.0, ["+1"], yaw=0, bg="#c8352f", fg="#ffffff", emit=1.4, post=0.4, name="b_plus")
pop(plus, W("Add") - 0.1)
big8 = board(V((RB.x - 4.0, B.y - 2.0, 4.4)), 6.0, 1.6, ["70 FT = 8 SECONDS"], yaw=0, bg="#111215", fg="#f2c230", emit=1.8, depth=0.05, name="b_big8")
pop(big8, W("eight", 1, L(3)) - 0.1)
inst = folk("b_inst", B + V((-12.0, -5.0, 0)), 20, 5, live=False, outfit="#1d2a44", hat="cap", hat_color="#c8352f")
inst.pose(L(1), "point", side=1); inst.say(L(1), L(2)); inst.expr(L(1), "smug")
inst.pose(W("Add") - 0.2, "point", side=1); inst.expr(W("Add"), "happy")
mb = Person("maya_b", at=B + V((-9.6, -6.4, 0)), yaw=-30, **MAYA)
mb.expr(L(1), "neutral"); mb.expr(W("eight", 1, L(3)), "shocked")
for k, (x, y, yw) in enumerate([(-20, -4, 40), (-17, -5, -30), (18, -6, 200), (21, -5, 160), (24, 6, 180)]): folk(f"b_w{k}", B + V((x, y, 0)), yw, k + 30)
sun(B + V((0, 0, 40)), energy=3.0, rot=(-38, 8, 210), col=(1.0, 0.9, 0.75), name="b_sun")
light("AREA", B + V((0, -30, 20)), 4500, col=(0.9, 0.92, 1.0), size=60, rot=(55, 0, 0), name="b_fill")
# ============================================================== E: inside Maya's cab (faces +X; driver door +Y; cars pass on his left)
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
spd = board(E + V((0.78, -0.48, 1.3 + Z)), 0.34, 0.16, ["55 MPH"], yaw=0, bg="#0b1a10", fg="#5ff07a", emit=1.6, depth=0.02, name="e_spd")
spd.rotation_euler = (math.radians(-30), 0, math.radians(-90))
maya = Person("maya", at=E + V((-0.2, 0.0, Z)), yaw=90, **MAYA)
maya.pose(0, "hold2"); maya.expr(0, "neutral"); maya.expr(L(4), "determined")
maya.look(W("eases") - 0.3, yaw=-40, dur=0.3); maya.expr(W("eases"), "happy")
vis(spd, [(-1, W("eases"))])
spd2 = board(E + V((0.78, -0.48, 1.3 + Z)), 0.34, 0.16, ["50 MPH"], yaw=0, bg="#0b1a10", fg="#5ff07a", emit=1.6, depth=0.02, name="e_spd2")
spd2.rotation_euler = (math.radians(-30), 0, math.radians(-90)); vis(spd2, [(W("eases"), DUR + 1)])
ahead = hatchback("#2f7fd8", "e_ahead"); key(ahead, -1, loc=E + V((30.0, 0.0, 0)))
light("AREA", E + V((0.2, -2.4, 2.0 + Z)), 70, col=(1.0, 0.95, 0.9), size=2.5, rot=(70, 0, 0), name="e_key")
light("AREA", E + V((0.2, 0, 2.2 + Z)), 35, col=(0.9, 0.95, 1.0), size=2.0, name="e_top")
sun(E + V((0, 0, 40)), energy=3.0, rot=(-38, 8, 250), col=(1.0, 0.88, 0.7), name="e_sun")


# ============================================================== D: the CDL hearing office (serious violation, 60 days)
D = V((1000, 1000, 0))
ground(D, (300, 300), M("#8a8478", rough=0.85), name="d_ground")
WALL = M("#d9d2c2", rough=0.8)
box((14, 10, 0.06), D + V((0, 0, 0)), M("#7a5a3a", rough=0.6), bevel=0.0, name="d_floor")
box((14, 0.2, 4.2), D + V((0, 4.0, 0)), WALL, bevel=0.0, name="d_back")
for sx in (-1, 1): box((0.2, 10, 4.2), D + V((sx * 7.0, 0, 0)), WALL, bevel=0.0, name="d_side")
for k in range(3): box((1.8, 0.06, 1.3), D + V((-4.6 + k * 0.0, 3.88, 1.6)), M("#9ac8e8", rough=0.1, spec=0.8), bevel=0.02, name="d_win")
desk(D + V((-1.6, 1.4, 0)), w=2.2, d=0.9)
clerk = folk("d_clerk", D + V((-1.6, 2.3, 0)), 180, 6, live=False, outfit="#3f5f8a", hat=None)
clerk.say(L(8), L(9)); clerk.pose(W("serious") - 0.2, "point", side=1); clerk.expr(W("serious"), "stare")
md = Person("maya_d", at=D + V((-1.0, -0.4, 0)), yaw=20, **MAYA)
md.expr(L(8), "worried"); md.expr(W("parked"), "sad"); md.pose(W("parked"), "facepalm", side=-1)
viol = board(D + V((-2.4, 3.8, 2.4)), 4.4, 1.3, ["FOLLOWING TOO CLOSE", "= SERIOUS VIOLATION"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.3, depth=0.04, name="d_viol")
pop(viol, W("Following") - 0.1)
for k in range(3): folk(f"d_q{k}", D + V((4.6 + k * 0.0, -2.0 + k * 1.2, 0)), 170, k + 40)
for k in range(4): box((0.5, 0.5, 0.45), D + V((-5.6 + k * 0.7, -2.8, 0)), M("#2f5d8a", rough=0.6), bevel=0.04, name="d_chair")
C = D + V((3.0, 3.85, 0))
cal = board(C + V((0.0, -2.0, 0)), 5.4, 3.6, [" "], yaw=0, bg="#f4f4f0", emit=0.3, post=0.6, name="c_cal")
calt = board(C + V((0.0, -2.12, 0)), 5.4, 0.7, ["60 DAYS OFF THE ROAD"], yaw=0, bg="#c8352f", fg="#ffffff", emit=1.2, depth=0.02, post=3.55, name="c_calt")
XS = []
t0x, t1x = W("Two", 1, L(9)) + 0.1, L(10) - 0.2
for i in range(60):
    cxx = C.x - 2.4 + (i % 10) * 0.53; czz = 0.6 + 3.0 - 0.45 - (i // 10) * 0.5
    sq = box((0.44, 0.03, 0.4), V((cxx, C.y - 2.36, czz)), M("#e8e6e0", rough=0.7), bevel=0.0, name="c_sq", origin="center")
    xm = box((0.38, 0.035, 0.34), V((cxx, C.y - 2.40, czz)), M("#c8231a", rough=0.6), bevel=0.0, name="c_xm", origin="center")
    vis(xm, [(t0x + (t1x - t0x) * i / 60, DUR + 1)], kids=False)

light("AREA", D + V((0, -2, 4.0)), 260, col=(1.0, 0.95, 0.88), size=6, rot=(0, 0, 0), name="d_top")
light("AREA", D + V((0, -9, 3.0)), 900, col=(0.95, 0.95, 1.0), size=8, rot=(75, 0, 0), name="d_fill")

# ============================================================== cameras
def rp(t, dx_=0.0, dy=0.0, dz=0.0): return V((rigx(t) + dx_, YL + dy, dz))
MID = lambda t: V(((rigx(t) + 6.2 + carx(t) - 1.95) / 2, YL, 1.2))
# 0 hook: drop in behind and above Maya's rig, the long gap to the blue hatchback ahead
fly(0.0, L(1), [rp(0.0, -24, -14, 16), rp(1.6, -14, -9, 8), rp(L(1), -8, -6.5, 4.2)], [MID(0.0), MID(1.6), MID(L(1))], lens=[18, 20, 22], ease="glide", energy=0)
# 1 the CDL school: instructor and Maya
fly(L(1), L(2), [B + V((-15.0, -14.0, 2.6)), B + V((-12.5, -13.0, 2.2)), B + V((-10.5, -12.0, 2.0))], [B + V((-11.5, -5.6, 1.5)), B + V((-11.0, -5.6, 1.5)), B + V((-10.5, -5.6, 1.4))], lens=[20, 22, 24], into="cut", energy=0)
# 2 the tape along the rig, one second at a time
fly(L(2), L(3), [V((X0 + 1, B.y - 11.0, 3.0)), V((X0 + 9, B.y - 11.5, 3.2)), V((X0 + 17, B.y - 11.0, 3.0))], [V((X0 + 3, B.y - 2.2, 1.0)), V((X0 + 10, B.y - 2.2, 1.2)), V((X0 + 17, B.y - 2.2, 1.2))], lens=20, into="cut", energy=0)
# 3 +1 = 8: pull back to see the whole rig and the 70 FT = 8 SECONDS board
fly(L(3), L(4), [V((X0 + 20, B.y - 10.0, 2.4)), V((X0 + 14, B.y - 17.0, 3.6)), V((X0 + 10, B.y - 21.0, 4.2))], [V((X0 + 21.5, B.y - 2.4, 0.8)), V((X0 + 14, B.y - 2.2, 2.6)), V((X0 + 10, B.y - 2.0, 3.4))], lens=[22, 20, 20], into="cut", energy=0)
# 4 in the cab at 55, the hatchback ahead
fly(L(4), L(5), [E + V((-0.45, -1.05, 1.95 + Z)), E + V((-0.35, -0.95, 1.9 + Z)), E + V((-0.25, -0.9, 1.85 + Z))], [E + V((8.0, 0.4, 1.3 + Z)), E + V((10.0, 0.3, 1.1 + Z)), E + V((12.0, 0.2, 0.9 + Z))], lens=[16, 17, 18], into="cut", energy=0)
# 5 the overpass and its shadow
T5 = W("This", 1, L(5))
fly(L(5), T5, [V((OVX - 40, YL - 12, 3.0)), V((OVX - 30, YL - 13, 6.0)), V((OVX - 22, YL - 12, 8.0))], [V((OVX, YL, 6.0)), V((OVX, YL, 4.0)), V((OVX - 3, YL, 1.0))], lens=[20, 20, 22], into="cut", energy=0)
fly(T5, L(6), [V((OVX - 18, YL - 9, 5.0)), V((OVX - 14, YL - 8, 3.8)), V((OVX - 12, YL - 7, 3.0))], [V((OVX - 5, YL, 0.2)), V((OVX - 5, YL, 0.2)), V((OVX - 4, YL, 0.3))], lens=[22, 24, 26], into="cut", energy=0)
# 6 the count: the hatchback crosses the shadow, the numbers tick on the roadside
fly(L(6), L(7), [V((OVX - 24, YL - 11, 3.4)), V((OVX - 22, YL - 12, 3.4)), V((OVX - 20, YL - 13, 3.4))], [V((OVX - 8, YL - 3, 2.0)), V((OVX - 7, YL - 3.5, 2.0)), V((OVX - 6, YL - 4, 2.0))], lens=[18, 18, 18], into="cut", energy=0)
# 7a the rig rolls up to the shadow
T7 = W("So", 1, L(7))
fly(L(7), T7, [V((OVX - 14, YL - 10, 2.6)), V((OVX - 9, YL - 11, 2.8)), V((OVX - 5, YL - 11.5, 3.0))], [rp(L(7), 4, 0, 1.8), rp((L(7) + T7) / 2, 5, 0, 1.8), V((OVX - 5, YL, 1.2))], lens=[20, 20, 20], into="cut", energy=0)
# 7b eases off: the speed reads 50
fly(T7, L(8), [E + V((0.15, -0.95, 1.75 + Z)), E + V((0.22, -0.9, 1.7 + Z)), E + V((0.28, -0.85, 1.66 + Z))], [E + V((0.78, -0.48, 1.3 + Z)), E + V((0.78, -0.48, 1.3 + Z)), E + V((0.78, -0.48, 1.3 + Z))], lens=[24, 26, 28], into="cut", energy=0)
# 8 the hearing office
fly(L(8), L(9), [D + V((-4.0, -6.5, 1.9)), D + V((-2.8, -6.8, 2.0)), D + V((-1.8, -6.6, 2.1))], [D + V((-1.6, 1.4, 1.5)), D + V((-1.8, 2.0, 1.9)), D + V((-2.2, 3.6, 2.4))], lens=[18, 18, 20], into="cut", energy=0)
# 9 sixty days
fly(L(9), L(10), [C + V((-2.4, -11.5, 2.6)), C + V((-1.2, -11.0, 2.5)), C + V((0.0, -10.5, 2.4))], [C + V((0, -2.0, 2.4)), C + V((0, -2.0, 2.4)), C + V((0, -2.0, 2.4))], lens=[20, 22, 24], into="cut", energy=0)
# 10 the hatchback slams its brakes: chase beside the rig
_t = [L(10) + k * (L(11) - L(10)) / 4 for k in range(5)]
fly(L(10), L(11), [rp(tt, -18 + i, -9, 9.0 - i * 0.5) for i, tt in enumerate(_t)], [MID(tt) for tt in _t], lens=18, into="cut", energy=0)
# 11 crane up high over the gap that saved her
fly(L(11), DUR, [rp(L(11), -14, -6, 7), rp(L(11) + 1.4, -10, -10, 16), rp(DUR, -6, -12, 26)], [MID(L(11)), MID(L(11) + 1.4), MID(DUR)], lens=[20, 20, 22], into="cut", energy=0)
