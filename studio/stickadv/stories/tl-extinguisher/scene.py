# tl-extinguisher: "What 5 B:C Means" (TruLoader, Dec 25) -- 49 CFR 393.95(a): 5 B:C (or two 4 B:C), 10 B:C placarded hazmat,
# UL label, visual full-charge check, filled, readily accessible, securely mounted, no freeze-protection agent. Sam fictional. L0, Jett.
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

SAM = dict(outfit="#c8352f", hair="#5a5a5a", hair_style="short", hat="cap", hat_color="#1d2a44", seed=1016, patches=("tag",), tag_text="SAM")
INSP = dict(outfit="#c8a060", hair="#3a2a1e", hair_style="short", hat="cap", hat_color="#5a4a2a", seed=1017, patches=("badge",))
CABCOL = "#2f8a52"; CARS = ["#f4f4f0", "#c8352f", "#2f5d8a", "#f2c230", "#1b1d22", "#8a8f96", "#2f8a52", "#7a4fd0"]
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

RED = M("#d0231b", rough=0.3, spec=0.6); BLK = M("#1b1d22", rough=0.5)
def extinguisher(name, label=True):
    """a red 5 lb extinguisher standing on its base at the origin (label faces -Y): cylinder, valve, handle, hose, gauge"""
    P = [cyl(0.075, 0.42, V((0, 0, 0)), RED, seg=24, name=name + "_body"),
         ball(0.075, V((0, 0, 0.42)), RED, scale=(1, 1, 0.5), name=name + "_dome", seg=20),
         cyl(0.025, 0.08, V((0, 0, 0.45)), M("#a8acb3", rough=0.3, metal=0.9), seg=12, name=name + "_valve"),
         box((0.16, 0.03, 0.02), V((0.04, 0, 0.53)), BLK, bevel=0.005, name=name + "_handle"),
         box((0.02, 0.02, 0.32), V((0.085, 0, 0.12)), BLK, bevel=0.005, name=name + "_hose")]
    g = cyl(0.032, 0.014, V((0, -0.082, 0.36)), emit_mat(name + "_gface", (0.25, 0.85, 0.35), 1.2), rot=(90, 0, 0), seg=20, name=name + "_gauge")
    P.append(g)
    P.append(box((0.048, 0.006, 0.012), V((0.0, -0.092, 0.36)), BLK, bevel=0.0, rot=(0, -30, 0), name=name + "_needle", origin="center"))
    if label: P.append(board(V((0, -0.077, 0.1)), 0.1, 0.16, ["5", "B:C"], yaw=0, bg="#f4f4f0", fg="#111215", emit=0.3, depth=0.004, name=name + "_lab"))
    return group(name, P, at=V((0, 0, 0)))

def flame(at, s=1.0, t0=0.0, t1=None, name="flame", seed=1):
    t1 = DUR + 1 if t1 is None else t1
    r = random.Random(seed); obs = []
    for k in range(5):
        f = cyl(0.25 * s, 0.9 * s, V(at) + V((r.uniform(-0.3, 0.3) * s, r.uniform(-0.3, 0.3) * s, 0)), emit_mat(name + f"_m{k}", [(1.0, 0.55, 0.1), (1.0, 0.8, 0.2), (1.0, 0.35, 0.05)][k % 3], 6.0), r2=0.01, seg=12, name=name)
        t = -1.0
        while t < DUR + 1:
            key(f, t, scale=(1, 1, r.uniform(0.6, 1.3))); t += 0.12
        obs.append(f)
    return obs

# ============================================================== A: roadside inspection pull-off
A = V((0, 0, 0))
country(A, seed=6)
LA = freeway(A + V((0, -26, 0)), 2, name="a_fw")
ground(A + V((0, 0, 0.02)), (140, 34), M("#4e5054", rough=0.9), name="a_pad")
canopy(A + V((-40, 24, 0)), w=24, d=12, h=6.0, col="#1d4f9a")
store(A + V((18, 14, 0)), w=14, d=8, h=4.2, sign="INSPECTION", col="#c8352f")
for k in range(12): cone(A + V((-40 + k * 6, -10, 0)))
SR = A + V((-14.0, 6.0, 0))
semi(SR, yaw=0, cab=CABCOL, trailer="#eeeee8", name="a_rig", lights_on=False)
for k in range(3): semi(A + V((-50 - k * 0.0 + 0, -3.0 - k * 0.0, 0)) + V((k * 24 - 20, 0, 0)), yaw=0, cab=["#c8352f", "#f2c230", "#7a4fd0"][k], trailer="#d8dde4", name=f"a_q{k}", lights_on=False)
cp = police_car(A + V((6.0, -4.0, 0)), yaw=180, name="a_cop")
CABDOOR = SR + V((4.3, -2.0, 0))
insp = Person("insp", at=CABDOOR + V((0.6, -0.9, 0)), yaw=-20, **INSP)
sam_a = Person("sam_a", at=CABDOOR + V((-1.4, -1.6, 0)), yaw=30, **SAM)
ex_i = extinguisher("a_ex"); insp.hold("R", ex_i, offset=(0, -0.08, 0.0))
vis(ex_i, [(L(5), L(8))])
insp.expr(L(1), "stare"); insp.say(L(1), L(2)); insp.pose(L(5), "hold2"); insp.expr(W("gauge"), "neutral")
insp.pose(W("grabs") - 0.1, "raise", side=-1); insp.expr(W("tight"), "smug")
sam_a.expr(L(1), "worried"); sam_a.expr(W("labeled") - 0.2, "happy"); sam_a.pose(W("labeled"), "wave", side=1)
okb = board(SR + V((8.0, -3.2, 0)), 3.6, 1.1, ["MOUNTED  CHARGED", "LABELED"], yaw=0, bg="#0f2a14", fg="#5ff07a", emit=1.3, post=1.4, name="a_ok")
vis(okb, [(L(10), DUR + 1)])
for k, (x, y, yw) in enumerate([(12, 10, 200), (15, 9, 160), (-30, -6, 40), (-27, -7, -30), (20, -6, 180)]): folk(f"a_w{k}", A + V((x, y, 0)), yw, k + 30)
sun(A + V((0, 0, 40)), energy=2.2, rot=(-36, 8, 210), col=(1.0, 0.92, 0.8), name="a_sun")
light("AREA", A + V((0, -50, 25)), 2200, col=(0.85, 0.9, 1.0), size=90, rot=(50, 0, 0), name="a_fill")

# ============================================================== E: the cab: extinguisher on its bracket by the console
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

sam = Person("sam", at=E + V((-0.2, 0.0, Z)), yaw=90, **SAM)
sam.pose(0, "hold2"); sam.look(0.3, yaw=-50, dur=0.3); sam.expr(L(0), "neutral"); sam.expr(W("law"), "shocked")
EX = E + V((0.45, -0.62, Z))
brk = box((0.03, 0.18, 0.3), EX + V((-0.09, 0, 0.08)), BLK, bevel=0.01, name="e_bracket")
ex = extinguisher("e_ex"); key(ex, -1, loc=EX)
for t0 in (W("grabs", 1, L(7)) + 0.1,):
    for k, dx in enumerate((0.0, 0.01, -0.01, 0.008, 0.0)): key(ex, t0 + k * 0.12, loc=EX + V((dx, 0, 0)))
bags = []
for k in range(3):
    b = box((0.5, 0.35, 0.3), EX + V((0.02, -0.15 + k * 0.05, 0.15 + k * 0.28)), M(["#2f5d8a", "#c8352f", "#7a4fd0"][k], rough=0.8), bevel=0.06, name=f"e_bag{k}")
    key(b, -1, scale=(0.01, 0.01, 0.01)); key(b, L(8) - 0.01, scale=(0.01, 0.01, 0.01)); key(b, L(8) + 0.15 + k * 0.1, scale=(1, 1, 1))
    key(b, W("bags") + 0.2, loc=b.location.copy()); key(b, L(9) - 0.2, loc=b.location + V((0.0, -1.6, 0.4))); key(b, L(9) - 0.19, scale=(1, 1, 1)); key(b, L(9) - 0.18, scale=(0.01, 0.01, 0.01))
    bags.append(b)
HB = E + V((1.15, -0.62, 1.82 + Z))
def hdr_board(lines, t0, t1, bg="#111215", fg="#f2c230", name="e_hb", w=1.7, h=0.4):
    b = board(HB, w, h, lines, yaw=-90, bg=bg, fg=fg, emit=1.6, depth=0.02, name=name); vis(b, [(t0, t1)]); return b
hdr_board(["5 B:C OR MORE", "OR TWO x 4 B:C"], L(3), L(4), name="e_hb1")
hdr_board(["MOUNTED TIGHT"], W("mounted", 1, L(7)) - 0.2, L(8), name="e_hb2")
hdr_board(["EASY TO REACH"], L(8), L(9), name="e_hb3")
hdr_board(["NO FREEZE", "PROTECTION NEEDED"], L(9), L(10), name="e_hb4")
TP = W("His", 1, L(10))
b5 = hdr_board(["ONE SEARCH", "MULTIPLE", "LOAD BOARDS"], W("One", 1, L(10)) - 0.1, L(11), bg="#0b1a3a", fg="#5fb0ff", name="e_hb5", w=1.4, h=0.6); b5.location.z -= 0.2
phE = phone(E + V((0.72, -0.42, 1.5 + Z)), screen="TruLoader", name="e_phone"); phE.rotation_euler = (0, 0, math.radians(-90)); phE.scale = (2.4, 2.4, 2.4)
vis(phE, [(TP - 0.2, L(11))])
sam.look(TP, yaw=-30, pitch=-8, dur=0.3); sam.expr(TP, "happy")
gz = board(EX + V((0.0, -0.3, 0.75)), 0.5, 0.16, ["FULLY CHARGED?"], yaw=0, bg="#0f2a14", fg="#5ff07a", emit=1.6, depth=0.01, name="e_gz")
vis(gz, [(L(6), L(7))])
sun(E + V((0, 0, 40)), energy=3.0, rot=(-34, 8, 230), col=(1.0, 0.9, 0.78), name="e_sun2")

# ============================================================== B: fire-class pad: a fuel spill fire (B) and an electrical box fire (C)
B = V((0, 1000, 0))
country(B, seed=13, size=(800, 500))
ground(B + V((0, 0, 0.02)), (80, 40), M("#8a8780", rough=0.85), name="b_pad")
oldr = semi(B + V((6, 8, 0)), yaw=0, cab="#5a5e66", trailer="#8a8f96", name="b_rig", lights_on=False)
box((3.6, 2.4, 0.01), B + V((-3.5, -1.0, 0.03)), M("#14110c", rough=0.1, spec=0.9), bevel=0.0, name="b_spill")
flame(B + V((-3.5, -1.0, 0.03)), s=1.4, name="b_fb", seed=2)
box((1.0, 0.7, 1.6), B + V((4.0, -1.5, 0)), M("#8a8f96", rough=0.4, metal=0.6), bevel=0.04, name="b_ebox")
flame(B + V((4.0, -1.9, 1.0)), s=0.7, name="b_fc", seed=5)
for k in range(6): box((0.04, 0.04, 0.6), B + V((3.6 + k * 0.15, -1.2, 1.6)), M("#f2c230", rough=0.4), bevel=0.0, name="b_wire")
bb = board(B + V((-3.5, -4.4, 0)), 3.0, 1.1, ["B", "FUEL + OIL"], yaw=0, bg="#111215", fg="#f2c230", emit=1.4, post=1.2, name="b_lb")
cb = board(B + V((4.0, -4.4, 0)), 3.0, 1.1, ["C", "ELECTRICAL"], yaw=0, bg="#111215", fg="#5fb0ff", emit=1.4, post=1.2, name="b_lc")
pop(bb, W("B", 1, L(2)) - 0.1); pop(cb, W("C", 1, L(2)) - 0.1)
light("POINT", B + V((-3.5, -1.0, 1.4)), 800, col=(1.0, 0.6, 0.25), name="b_fire1")
light("POINT", B + V((4.0, -2.2, 1.6)), 400, col=(1.0, 0.6, 0.25), name="b_fire2")
for k, (x, y, yw) in enumerate([(-12, -6, 40), (-9, -7, -30), (11, -7, 200), (14, -6, 160)]): folk(f"b_w{k}", B + V((x, y, 0)), yw, k + 50)
sun(B + V((0, 0, 40)), energy=2.6, rot=(-34, 8, 210), col=(1.0, 0.9, 0.78), name="b_sun")
light("AREA", B + V((0, -40, 25)), 4000, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="b_fill")

# ============================================================== C: placarded hazmat tanker: 10 B:C
C = V((1000, 1000, 0))
country(C, seed=19, size=(800, 500))
ground(C + V((0, 0, 0.02)), (120, 40), M("#7a7c80", rough=0.85), name="c_pad")
tk = tanker(C, yaw=0, cab="#1d4f9a", name="c_tank", lights_on=False)
tb = board(C + V((-3.0, -3.6, 0)), 3.6, 1.4, ["HAZMAT", "10 B:C"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.5, post=1.4, name="c_10")
pop(tb, W("ten") - 0.1)
for k in range(5): pump(C + V((-24 + k * 6, 10, 0)))
canopy(C + V((-12, 10, 0)), w=30, d=10, h=5.2, col="#f2c230")
sun(C + V((0, 0, 40)), energy=3.0, rot=(-36, 8, 210), col=(1.0, 0.92, 0.8), name="c_sun")
light("AREA", C + V((0, -40, 25)), 5000, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="c_fill")

# ============================================================== F: back on the highway
F = V((2000, 0, 0))
country(F, seed=23, size=(900, 500))
LF = freeway(F, 2, name="f_fw")
freeway(F + V((0, 16, 0)), 2, name="f_fw2")
VF = 9.0
def fx(t): return F.x - 30 + VF * (t - L(11))
frig = semi(F, yaw=0, cab=CABCOL, trailer="#eeeee8", name="f_rig", lights_on=False)
key(frig["root"], -1, loc=V((fx(-1), F.y + LF[0], 0))); key(frig["root"], DUR + 1, loc=V((fx(DUR + 1), F.y + LF[0], 0))); lin(frig["root"])
for k in range(8):
    ob = pickup(F, yaw=0, col=CARS[k], name=f"f_c{k}", lights_on=False, beams=False)
    mover(ob["root"], -200.0 - k * 40.0, LF[1], VF * 1.4, F)
sun(F + V((0, 0, 40)), energy=3.0, rot=(-34, 8, 220), col=(1.0, 0.9, 0.78), name="f_sun")
light("AREA", F + V((0, -60, 30)), 7000, col=(0.85, 0.9, 1.0), size=100, rot=(50, 0, 0), name="f_fill")

# ============================================================== cameras
# 0 hook: down onto the extinguisher label, Sam looking over
fly(0.0, W("See"), [E + V((0.9, -1.5, 1.8 + Z)), E + V((0.8, -1.4, 1.5 + Z)), E + V((0.75, -1.3, 1.3 + Z))], [E + V((0.1, -0.4, 1.3 + Z)), E + V((0.3, -0.55, 0.9 + Z)), EX + V((0, 0, 0.35))], lens=[15, 16, 18], ease="glide", energy=0)
fly(W("See"), L(1), [EX + V((0.12, -0.75, 0.35)), EX + V((0.08, -0.6, 0.25)), EX + V((0.05, -0.5, 0.2))], [EX + V((0, 0, 0.2)), EX + V((0, 0, 0.16)), EX + V((0, 0, 0.13))], lens=[24, 28, 32], into="cut", energy=0)
# 1 the inspection pull-off
fly(L(1), L(2), [A + V((-30, -26, 14)), A + V((-14, -18, 7)), CABDOOR + V((1.0, -8.0, 2.4))], [A + V((-10, 4, 2)), CABDOOR + V((0, 0, 1.8)), CABDOOR + V((-0.3, -1.2, 1.5))], lens=[18, 20, 22], into="cut", energy=0)
# 2 B and C
fly(L(2), W("C", 1, L(2)), [B + V((-8, -12, 3.2)), B + V((-5.5, -11, 2.8)), B + V((-3.5, -10, 2.6))], [B + V((-3.5, -2.5, 1.2)), B + V((-3.5, -3, 1.2)), B + V((-3.5, -3.4, 1.2))], lens=[18, 20, 22], into="cut", energy=0)
fly(W("C", 1, L(2)), L(3), [B + V((1.0, -10, 2.8)), B + V((3.0, -10.5, 2.8)), B + V((5.0, -10, 3.2))], [B + V((4.0, -3.0, 1.3)), B + V((4.0, -3.0, 1.4)), B + V((1.0, 2.0, 2.0))], lens=[20, 20, 18], into="cut", energy=0)
# 3 5 B:C or two 4 B:C
fly(L(3), L(4), [E + V((-0.6, -0.62, 2.0 + Z)), E + V((-0.55, -0.6, 1.95 + Z)), E + V((-0.5, -0.62, 1.95 + Z))], [HB, HB + V((-0.2, 0, -0.3)), EX + V((0.2, 0, 0.6))], lens=[16, 16, 16], into="cut", energy=0)
# 4 hazmat tanker, 10 B:C
fly(L(4), L(5), [C + V((-14, -16, 5)), C + V((-8, -14, 3.6)), C + V((-3, -12, 2.6))], [C + V((-2, 0, 2.2)), C + V((-3, -2, 2.0)), C + V((-3, -3.6, 2.0))], lens=[18, 20, 22], into="cut", energy=0)
# 5 the inspector checks the gauge
fly(L(5), L(6), [CABDOOR + V((2.4, -4.0, 2.0)), CABDOOR + V((1.9, -3.4, 1.9)), CABDOOR + V((1.5, -3.0, 1.8))], [CABDOOR + V((0.5, -0.9, 1.4)), CABDOOR + V((0.5, -0.9, 1.3)), CABDOOR + V((0.45, -1.0, 1.2))], lens=[20, 22, 24], into="cut", energy=0)
# 6 needle in the green
fly(L(6), L(7), [EX + V((0.1, -0.5, 0.45)), EX + V((0.05, -0.4, 0.4)), EX + V((0.02, -0.32, 0.38))], [EX + V((0, -0.09, 0.36)), EX + V((0, -0.09, 0.36)), EX + V((0, -0.09, 0.36))], lens=[24, 28, 32], into="cut", energy=0)
# 7 grabs it: can't slide, roll or bounce -> mounted tight
fly(L(7), L(8), [EX + V((0.6, -0.9, 0.7)), EX + V((0.45, -0.8, 0.6)), EX + V((0.3, -0.7, 0.55))], [EX + V((0, 0, 0.25)), EX + V((0, 0, 0.25)), EX + V((0.2, 0, 0.6))], lens=[18, 18, 18], into="cut", energy=0)
# 8 not buried under your bags
fly(L(8), L(9), [EX + V((0.5, -1.3, 1.0)), EX + V((0.4, -1.2, 0.95)), EX + V((0.3, -1.1, 0.9))], [EX + V((0, 0, 0.4)), EX + V((0, 0, 0.4)), EX + V((0, 0, 0.35))], lens=[16, 16, 17], into="cut", energy=0)
# 9 no freeze protection
fly(L(9), L(10), [E + V((-0.6, -0.9, 1.9 + Z)), E + V((-0.5, -0.85, 1.85 + Z)), E + V((-0.4, -0.8, 1.8 + Z))], [HB, HB, EX + V((0.1, 0, 0.5))], lens=[16, 16, 16], into="cut", energy=0)
# 10 mounted, charged, labeled: Sam waves, rolling again
fly(L(10), TP, [SR + V((2, -14, 3.0)), SR + V((6, -13, 2.6)), SR + V((9, -12, 2.4))], [CABDOOR + V((-1.0, -1.6, 1.4)), SR + V((7, -3, 1.6)), SR + V((8, -3.2, 1.4))], lens=[20, 20, 22], into="cut", energy=0)
# 10b the plug: his next load waiting on TruLoader (phone on the dash mount), then the header board
fly(TP, L(11), [E + V((0.2, -0.95, 1.6 + Z)), E + V((0.1, -0.8, 1.75 + Z)), E + V((-0.65, -0.62, 1.95 + Z))], [E + V((0.72, -0.42, 1.5 + Z)), E + V((0.8, -0.5, 1.6 + Z)), HB + V((0, 0, -0.15))], lens=[18, 16, 13], into="cut", energy=0)
# 11 last line: chase the rig back on the highway
fly(L(11), DUR, [V((fx(L(11)) - 16, F.y - 10, 5)), V((fx(L(11) + 1.0) - 8, F.y - 12, 4)), V((fx(DUR) + 2, F.y - 13, 3.4))], [V((fx(L(11)) + 4, F.y + LF[0], 2)), V((fx(L(11) + 1.0) + 4, F.y + LF[0], 2)), V((fx(DUR) + 4, F.y + LF[0], 2))], lens=[20, 20, 22], into="cut", energy=0)
