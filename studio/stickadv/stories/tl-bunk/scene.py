# tl-bunk: "The Law About Your Bunk" (TruLoader, Dec 25) -- 49 CFR 393.76 sleeper berths: 75x24x24 in (since 1975),
# 18x36 in exit to the cab, 4 in foam, bedding, vents, dust/rain tight, not in a trailer. Dev, fictional. L0, Jett.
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

DEV = dict(outfit="#e07a2e", hair="#1b1410", hair_style="spiky", hat="cap", hat_color="#1d2a44", seed=813, patches=("tag",), tag_text="DEV")
CABCOL = "#1d4f9a"; CARS = ["#f4f4f0", "#c8352f", "#2f5d8a", "#f2c230", "#1b1d22", "#8a8f96", "#2f8a52", "#7a4fd0"]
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

def sleeper_box(rigd, col, name):
    """a sleeper box behind a day cab (the cab is +X of the trailer nose)"""
    r = rigd["root"]; x = r.location.x if r else 0.0
    return box((1.9, 2.5, 2.5), V((0, 0, 0)), PAINT(col), bevel=0.12, name=name, seg=3)

def rig_with_sleeper(at, cab, trailer, name, yaw=0.0):
    d = semi(at, yaw=yaw, cab=cab, trailer=trailer, name=name, lights_on=False)
    sb = box((1.9, 2.5, 2.4), V((2.3, 0, 1.15)), PAINT(cab), bevel=0.12, name=name + "_slp", seg=3)
    sb.parent = d["root"]
    win = box((0.02, 0.5, 0.35), V((2.3, -1.26, 2.5)), M("#22304a", rough=0.1, spec=0.8), bevel=0.0, name=name + "_sw"); win.parent = d["root"]
    for k in range(3): v = box((0.4, 0.03, 0.05), V((1.8 + k * 0.0, -1.27, 1.7 + k * 0.12)), M("#1b1d22", rough=0.6), bevel=0.0, name=name + "_lv"); v.parent = d["root"]
    return d

# ============================================================== A: used-truck lot (Dev buys his first sleeper)
A = V((0, 0, 0))
country(A, seed=5)
ground(A + V((0, 0, 0.02)), (120, 60), M("#9a978f", rough=0.85), name="a_lot")
warehouse(A + V((0, 34, 0)), w=40, d=14, h=8, col="#c8352f", doors=3, sign="USED TRUCKS", name="a_wh")
for k in range(6):
    d = rig_with_sleeper(A + V((-30 + k * 12.5, 14.0, 0)), ["#2f8a52", "#f2c230", "#1d4f9a", "#7a4fd0", "#c8352f", "#1b1d22"][k], "#eeeee8", f"a_r{k}", yaw=90)
    board(A + V((-30 + k * 12.5 + 3.6, 3.0, 0)), 1.8, 0.9, [["$48K", "$52K", "$45K", "$61K", "$39K", "$55K"][k]], yaw=0, bg="#f2c230", fg="#111215", emit=0.5, post=1.0, name=f"a_pr{k}")
for k in range(8): flag_pole(A + V((-40 + k * 11.5, 26, 0)), col=["#c8352f", "#1769ff", "#f2c230", "#2f8a52"][k % 4], t0=0, t1=DUR)
DR = A + V((2.0, -4.0, 0))
devr = rig_with_sleeper(DR, CABCOL, "#eeeee8", "a_dev", yaw=0)
sold = board(DR + V((3.4, -2.2, 0)), 2.2, 0.9, ["SOLD"], yaw=0, bg="#c8352f", fg="#ffffff", emit=1.2, post=1.0, name="a_sold")
pop(sold, W("bought") - 0.1)
dev_a = Person("dev_a", at=DR + V((5.0, -4.2, 0)), yaw=-60, **DEV)
dev_a.expr(L(1), "happy"); dev_a.pose(W("Meet"), "wave", side=1)
sales = folk("a_sales", DR + V((6.6, -4.6, 0)), 120, 3, live=False, outfit="#3f5f8a", hat=None)
sales.say(L(1), L(2)); sales.pose(W("bought"), "point", side=1); sales.expr(L(1), "smug")
for k, (x, y, yw) in enumerate([(-14, -8, 40), (-11, -9, -30), (14, -10, 200), (17, -9, 160), (-20, 2, 10), (22, 2, 170)]): folk(f"a_w{k}", A + V((x, y, 0)), yw, k + 30)
sun(A + V((0, 0, 40)), energy=3.0, rot=(-36, 8, 210), col=(1.0, 0.92, 0.8), name="a_sun")
light("AREA", A + V((0, -50, 25)), 6000, col=(0.85, 0.9, 1.0), size=90, rot=(50, 0, 0), name="a_fill")

# ============================================================== B: inside the sleeper (bed along X, back wall +Y, cab end +X)
B = V((1000, 0, 0))
ground(B, (200, 200), M("#2a2c30", rough=0.9), name="b_ground")
bunk(B + V((0, 0, 0.0)))
box((3.6, 3.2, 0.06), B + V((0.4, -0.6, -0.06)), M("#3a3d44", rough=0.8), bevel=0.0, name="b_floor")
# the cab wall at +X with the exit opening (18 x 36 in = 0.46 x 0.91 m) at bed height
CW = B.x + 1.3; OZ0, OH, OW = 0.75, 0.62, 1.0
box((0.08, 1.3, OZ0), V((CW, B.y, 0)), M("#4a4d55", rough=0.7), bevel=0.0, name="b_cw0")
box((0.08, 1.3, 2.1 - OZ0 - OH), V((CW, B.y, OZ0 + OH)), M("#4a4d55", rough=0.7), bevel=0.0, name="b_cw1")
box((0.08, (1.3 - OW) / 2 + 0.01, OH), V((CW, B.y + 0.5 + 0.075, OZ0)), M("#4a4d55", rough=0.7), bevel=0.0, name="b_cw2")
fr = box((0.1, OW + 0.08, 0.05), V((CW - 0.02, B.y - 0.15 + 0.15, OZ0 + OH)), M("#f2c230", rough=0.5), bevel=0.0, name="b_frame")
box((1.8, 1.4, 0.5), V((CW + 1.2, B.y, 0.4)), M("#3a3d44", rough=0.8), bevel=0.05, name="b_seat")
box((0.4, 1.4, 1.2), V((CW + 0.95, B.y, 0.4)), M("#3a3d44", rough=0.8), bevel=0.05, name="b_seatback")
box((0.5, 2.0, 0.5), V((CW + 2.6, B.y, 0.9)), M("#2a2c30", rough=0.6), bevel=0.04, name="b_dash")
torus(0.22, 0.03, V((CW + 2.3, B.y - 0.3, 1.45)), M("#1b1d22", rough=0.5), rot=(0, 60, 0), name="b_wheel")
for k in range(4): box((0.5, 0.03, 0.06), V((B.x - 0.4, B.y + 0.54, 1.3 + k * 0.1)), M("#1b1d22", rough=0.6), bevel=0.0, name="b_louver")
box((0.6, 0.02, 0.5), V((B.x + 0.4, B.y + 0.545, 1.25)), M("#8aa8c8", rough=0.1, spec=0.8), bevel=0.0, name="b_win")
for k in range(6): box((0.12, 0.2, 0.18), V((B.x - 1.05 + k * 0.08, B.y + 0.42, 1.5)), M(["#c8352f", "#f2c230", "#2f8a52"][k % 3], rough=0.7), bevel=0.02, name="b_stuff")
tape = box((1.9, 0.05, 0.012), V((B.x - 1.0, B.y - 0.3, 0.73)), M("#f2c230", rough=0.4), bevel=0.0, name="b_tape", origin="center")
tape.location.x = B.x - 1.15 + 0.95
key(tape, -1, scale=(0.01, 1, 1)); key(tape, W("tape") - 0.05, scale=(0.01, 1, 1)); key(tape, W("Seventy-six") - 0.1, scale=(1.0, 1, 1))
b75 = board(V((B.x - 0.2, B.y + 0.5, 1.5)), 1.5, 0.42, ["75 IN LONG"], yaw=0, bg="#111215", fg="#f2c230", emit=1.4, depth=0.03, name="b_75")
vis(b75, [(W("seventy-five") - 0.1, L(3))])
b24 = board(V((B.x - 0.2, B.y + 0.5, 1.5)), 1.5, 0.42, ["24 IN WIDE", "24 IN HEADROOM"], yaw=0, bg="#111215", fg="#f2c230", emit=1.4, depth=0.03, name="b_24")
vis(b24, [(L(3), L(4))])
hr = box((0.04, 0.04, 1.34), V((B.x + 0.6, B.y - 0.35, 0.71)), M("#f2c230", rough=0.4), bevel=0.0, name="b_headroom"); vis(hr, [(L(3), L(4))], kids=False)
b76 = board(V((B.x - 0.2, B.y + 0.5, 1.5)), 1.5, 0.42, ["76 IN = OK"], yaw=0, bg="#0f2a14", fg="#5ff07a", emit=1.4, depth=0.03, name="b_76")
vis(b76, [(W("Seventy-six") - 0.1, L(5))])
b4 = board(V((B.x - 0.2, B.y + 0.5, 1.5)), 1.5, 0.42, ["FOAM: 4 IN MIN", "+ BEDDING"], yaw=0, bg="#111215", fg="#f2c230", emit=1.4, depth=0.03, name="b_4")
vis(b4, [(L(5), L(6))])
b18 = board(V((CW - 0.06, B.y, OZ0 + OH + 0.28)), 1.3, 0.34, ["18 x 36 IN MIN"], yaw=-90, bg="#111215", fg="#f2c230", emit=1.4, depth=0.03, name="b_18")
vis(b18, [(W("opening") - 0.1, L(8))])
bv = board(V((B.x - 0.2, B.y + 0.47, 1.52)), 1.5, 0.42, ["VENTS", "NO DUST OR RAIN"], yaw=0, bg="#111215", fg="#5ff07a", emit=1.4, depth=0.03, name="b_vent")
vis(bv, [(L(8), L(9))])
dev_b = Person("dev_b", at=B + V((1.0, -1.25, 0)), yaw=180, **DEV)
dev_b.expr(L(2), "neutral"); dev_b.look(L(2), yaw=0, dur=0.3); dev_b.pose(W("tape") - 0.2, "hold2"); dev_b.expr(W("Seventy-six"), "happy")
dev_b.pose(L(5), "point", side=1); dev_b.expr(W("miss"), "shocked"); dev_b.walk(L(7) - 0.3, L(7) + 1.2, B + V((0.8, -1.5, 0)))
dev_b.pose(L(8), "point", side=1); dev_b.expr(L(8), "determined")
light("AREA", B + V((0.0, -2.2, 1.9)), 60, col=(1.0, 0.92, 0.82), size=2.2, rot=(60, 0, 0), name="b_key")
light("AREA", B + V((0.0, 0, 1.95)), 40, col=(1.0, 0.85, 0.6), size=1.2, name="b_top")
light("POINT", V((CW + 1.5, B.y, 1.6)), 60, col=(0.8, 0.9, 1.0), name="b_cab")

# ============================================================== C: the yard: sleeper in the cab, never in the trailer
C = V((0, 1000, 0))
country(C, seed=12, size=(900, 500))
ground(C + V((0, 0, 0.02)), (140, 60), M("#9a978f", rough=0.85), name="c_lot")
crig = rig_with_sleeper(C, CABCOL, "#eeeee8", "c_rig", yaw=0)
no = board(C + V((-6.0, -2.2, 1.6)), 4.0, 1.2, ["NO SLEEPER", "IN THE TRAILER"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.3, depth=0.04, name="c_no")
pop(no, W("trailer", 1, L(9)) - 0.1)
yes = board(C + V((2.2, -3.4, 0)), 3.2, 1.1, ["CAB OR RIGHT", "AGAINST IT"], yaw=0, bg="#0f2a14", fg="#5ff07a", emit=1.3, post=1.6, name="c_yes")
pop(yes, W("cab", 1, L(9)) - 0.1)
for k in range(4): semi(C + V((-40 + k * 22, 18, 0)), yaw=0, cab=["#2f8a52", "#c8352f", "#f2c230", "#7a4fd0"][k], trailer="#d8dde4", name=f"c_p{k}", lights_on=False)
dev_c = Person("dev_c", at=C + V((1.0, -5.0, 0)), yaw=-30, **DEV)
dev_c.pose(W("trailer", 1, L(9)), "point", side=1); dev_c.expr(W("trailer", 1, L(9)), "stare"); dev_c.expr(W("cab", 1, L(9)), "happy")
for k, (x, y, yw) in enumerate([(-16, -6, 40), (-13, -7, -30), (14, -8, 200), (18, -6, 160)]): folk(f"c_w{k}", C + V((x, y, 0)), yw, k + 40)
sun(C + V((0, 0, 40)), energy=3.0, rot=(-38, 8, 220), col=(1.0, 0.9, 0.75), name="c_sun")
light("AREA", C + V((0, -40, 25)), 5000, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="c_fill")

# ============================================================== D: the truck stop, end of the day
D = V((1000, 1000, 0))
country(D, seed=17, size=(900, 500))
ground(D + V((0, 0, 0.02)), (160, 80), M("#55585d", rough=0.85), name="d_lot")
canopy(D + V((-20, 6, 0)), w=22, d=10, h=5.2, col="#c8352f")
for k in range(4): pump(D + V((-28 + k * 5.5, 6, 0)))
store(D + V((14, 22, 0)), w=18, d=10, h=4.6, sign="TRUCK STOP")
for k in range(5): rig_with_sleeper(D + V((-8 + k * 5.2, -6.0, 0)), ["#2f8a52", "#c8352f", CABCOL, "#f2c230", "#7a4fd0"][k], "#eeeee8", f"d_r{k}", yaw=90)
glow = box((0.55, 0.03, 0.38), D + V((3.67, -3.7, 2.32)), emit_mat("d_glow", (1.0, 0.75, 0.4), 5.0), bevel=0.0, name="d_glow", rot=(0, 0, 90))
DD = D + V((2.4, -6.0, 0))
dev_d = Person("dev_d", at=D + V((6.0, 7.0, 0)), yaw=180, **DEV)
dev_d.walk(L(10) - 0.2, L(11) + 0.4, D + V((5.0, -1.6, 0))); dev_d.expr(L(10), "sleep"); dev_d.expr(L(11), "happy")
for k, (x, y, yw) in enumerate([(-14, -12, 40), (-12, -13, -30), (12, 10, 200), (15, 9, 160), (-24, 0, 20), (-18, 1, 180)]): folk(f"d_w{k}", D + V((x, y, 0)), yw, k + 50)
sun(D + V((0, 0, 40)), energy=2.6, rot=(-20, 8, 240), col=(1.0, 0.78, 0.55), name="d_sun")
light("AREA", D + V((0, -40, 20)), 4500, col=(0.9, 0.85, 1.0), size=80, rot=(55, 0, 0), name="d_fill")

# ============================================================== cameras
# 0 hook: fly over the lot down to Dev's blue sleeper truck
fly(0.0, L(1), [A + V((-30, -40, 24)), A + V((-12, -26, 10)), DR + V((-2, -14, 3.4))], [A + V((0, 6, 2)), DR + V((0, 0, 2.4)), DR + V((2.5, 0, 2.4))], lens=[18, 20, 22], ease="glide", energy=0)
# 1 meet Dev and the salesman, SOLD
fly(L(1), L(2), [DR + V((3.0, -10.5, 2.0)), DR + V((4.5, -10.0, 2.0)), DR + V((5.8, -9.6, 1.9))], [DR + V((5.5, -4.2, 1.4)), DR + V((5.6, -4.0, 1.5)), DR + V((5.0, -3.6, 1.7))], lens=[22, 24, 24], into="cut", energy=0)
# 2 the bunk, 75 in
fly(L(2), L(3), [B + V((-1.6, -2.6, 1.7)), B + V((-0.8, -2.8, 1.5)), B + V((0.0, -2.8, 1.35))], [B + V((-0.2, 0, 0.9)), B + V((0.0, -0.2, 0.85)), B + V((0.0, -0.5, 0.9))], lens=[16, 18, 18], into="cut", energy=0)
# 3 24 wide, 24 headroom
fly(L(3), L(4), [B + V((1.1, -2.4, 1.2)), B + V((0.8, -2.5, 1.25)), B + V((0.5, -2.5, 1.3))], [B + V((0.1, -0.4, 1.1)), B + V((0.0, -0.4, 1.1)), B + V((-0.2, -0.5, 1.0))], lens=[18, 18, 20], into="cut", energy=0)
# 4 the tape: low along the mattress
fly(L(4), L(5), [B + V((-0.9, -2.3, 1.2)), B + V((-0.6, -2.4, 1.25)), B + V((-0.3, -2.5, 1.3))], [B + V((-0.2, 0.0, 0.95)), B + V((-0.2, 0.1, 1.05)), B + V((-0.2, 0.2, 1.15))], lens=[16, 16, 17], into="cut", energy=0)
# 5 foam + bedding
fly(L(5), L(6), [B + V((0.2, -2.4, 1.9)), B + V((-0.3, -2.3, 1.7)), B + V((-0.6, -2.2, 1.5))], [B + V((-0.2, 0, 0.7)), B + V((-0.3, -0.2, 0.75)), B + V((-0.4, -0.5, 0.9))], lens=[18, 18, 20], into="cut", energy=0)
# 6 the one people miss: Dev's face
fly(L(6), L(7), [B + V((2.0, -3.3, 1.6)), B + V((1.8, -3.2, 1.6)), B + V((1.6, -3.1, 1.6))], [B + V((1.0, -1.25, 1.3)), B + V((1.0, -1.25, 1.3)), B + V((1.0, -1.2, 1.3))], lens=[18, 19, 20], into="cut", energy=0)
# 7 the opening into the cab, from the bunk side
fly(L(7), L(8), [B + V((-0.6, -0.9, 1.3)), B + V((-0.3, -0.7, 1.15)), B + V((0.0, -0.5, 1.05))], [V((CW, B.y, OZ0 + OH / 2 + 0.1)), V((CW, B.y, OZ0 + OH / 2 + 0.1)), V((CW + 0.6, B.y, OZ0 + OH / 2))], lens=[16, 18, 20], into="cut", energy=0)
# 8 vents and the window
fly(L(8), L(9), [B + V((-0.1, -2.6, 1.6)), B + V((-0.2, -2.4, 1.65)), B + V((-0.3, -2.2, 1.7))], [B + V((-0.2, 0.5, 1.5)), B + V((-0.25, 0.5, 1.5)), B + V((-0.3, 0.5, 1.45))], lens=[16, 17, 18], into="cut", energy=0)
# 9 the yard: trailer vs cab
fly(L(9), L(10), [C + V((-4.5, -19, 2.2)), C + V((-2.5, -18.5, 2.1)), C + V((-0.5, -18, 2.0))], [C + V((-2.2, -2.5, 2.6)), C + V((-2.0, -2.5, 2.6)), C + V((-1.8, -2.5, 2.6))], lens=[16, 16, 16], into="cut", energy=0)
# 10 the truck stop at the end of the day: fly in from the front over the parked cabs
fly(L(10), L(11), [D + V((-18, 32, 12)), D + V((-4, 20, 6)), D + V((4, 14, 3.4))], [D + V((0, 0, 2)), D + V((3, 2, 2.0)), D + V((5.4, 3.5, 1.4))], lens=[18, 20, 22], into="cut", energy=0)
# 11 last line: follow Dev between the cabs to the lit sleeper window
fly(L(11), DUR, [D + V((6.4, 5.5, 2.2)), D + V((6.0, 2.0, 2.4)), D + V((5.6, 0.2, 2.6))], [D + V((5.2, 0.5, 1.4)), D + V((4.3, -2.5, 2.2)), D + V((3.7, -3.7, 2.3))], lens=[20, 22, 26], into="cut", energy=0)
