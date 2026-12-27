# tl-whisper: "The Whisper Test" (TruLoader, Dec 27) -- 49 CFR 391.41(b)(10)-(11) vision 20/40 + signal colors, forced whisper at
# 5 ft in the better ear; 391.43(a) National Registry examiner; 391.45(b) up to 24 months. Luis fictional. L2, Jett.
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

LUIS = dict(outfit="#c8352f", hair="#1b1410", hair_style="short", hat="cap", hat_color="#1d2a44", seed=1301, patches=("tag",), tag_text="LUIS")
DOC = dict(outfit="#f4f4f0", hair="#3a2a1e", hair_style="ponytail", hat=None, seed=1302, patches=("badge",))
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

SNOWM = M("#eef2f7", rough=0.6, spec=0.5)
def snowland(c, seed=1, size=(1400, 600)):
    snow_ground(c, size)
    r = random.Random(seed)
    for k in range(9):
        ball(1.0, c + V((-650 + k * 160 + r.uniform(-30, 30), r.choice([-1, 1]) * r.uniform(180, 280), -20)), M(r.choice(["#dfe6ee", "#cfd8e3", "#e8edf3"]), rough=0.9), scale=(r.uniform(110, 170), r.uniform(60, 90), r.uniform(40, 70)), name="sl_hill", seg=24)
    for k in range(200):
        x = r.uniform(-600, 600); y = r.choice([-1, 1]) * r.uniform(16, 130)
        pine(c + V((x, y, 0)), h=r.uniform(6, 13), name="sl_pine")
    for x in range(-600, 620, 55): utility_pole(c + V((x, 26, 0)), h=9)


# ============================================================== A: the clinic lot (Luis walks in; the ending)
A = V((0, 0, 0))
country(A, seed=12)
ground(A + V((0, 0, 0.02)), (120, 50), M("#4e5054", rough=0.9), name="a_lot")
store(A + V((4, 16, 0)), w=20, d=10, h=4.8, sign="DOT PHYSICALS", col="#2f8a52")
rig = semi(A + V((-6, -4, 0)), yaw=0, cab=CABCOL, trailer="#eeeee8", name="a_rig", lights_on=False)
for k, x in enumerate([10, 14, 18]):
    car = hatchback(CARS[k + 2], f"a_car{k}"); car.location = A + V((x, 4, 0)); car.rotation_euler.z = math.radians(90)
for k in range(4): box((0.12, 2.6, 0.012), A + V((8 + k * 4, 4, 0.04)), LANE, bevel=0.0, name="a_stall")
for k in range(3): tree(A + V((-14 + k * 9, 14, 0)), h=6.5, name="a_tree")
for k in range(6): ball(0.5, A + V((-5 + k * 1.6, 10.6, 0.2)), M("#3f7a30", rough=0.8), scale=(1.4, 1.0, 0.8), name="a_bush")
luis = Person("luis", at=A + V((-4, -1.6, 0)), yaw=20, **LUIS)
luis.walk(L(1) + 0.2, L(1) + 1.5, A + V((0, 4, 0))); luis.walk(L(1) + 1.5, L(2) - 0.1, A + V((2, 10.5, 0)))
luis.hide(L(2)); luis.show(L(11) - 0.3); luis.jump(L(11) - 0.3, A + V((2, 10.0, 0)))
luis.walk(L(11) - 0.2, L(11) + 1.2, A + V((0, 5, 0))); luis.walk(L(11) + 1.2, DUR, A + V((-2, 1.0, 0)))
for k, (x, y, yw) in enumerate([(12, 9, 200), (15, 8.5, 160), (-12, 8, 40), (20, -3, 150)]): folk(f"a_w{k}", A + V((x, y, 0)), yw, k + 30)
endb = board(A + V((6.5, 1.0, 0)), 3.8, 1.2, ["5 FEET. 1 WHISPER.", "2 YEARS."], yaw=0, bg="#111215", fg="#f2c230", emit=1.8, post=1.6, depth=0.04, name="a_end")
vis(endb, [(L(11) - 0.1, DUR + 1)])
sun(A + V((0, 0, 40)), energy=2.4, rot=(-38, 8, 205), col=(1.0, 0.92, 0.8), name="a_sun")
light("AREA", A + V((0, -50, 25)), 2600, col=(0.85, 0.9, 1.0), size=90, rot=(50, 0, 0), name="a_fill")

# ============================================================== X: the exam room (registry, eye chart, signal lights, whisper)
X = V((-1000, 0, 0))
ground(X, (40, 40), M("#7d878e", rough=0.6, spec=0.2), name="x_floor")
box((14, 0.3, 3.9), X + V((0, 4.0, 0)), M("#7fa6ae", rough=0.9), bevel=0.0, name="x_wall")
box((14, 14, 0.2), X + V((0, -2, 3.9)), M("#b8bfc4", rough=0.9), bevel=0.0, name="x_ceil")
box((0.3, 12, 3.9), X + V((-6.5, 0, 0)), M("#6f98a2", rough=0.9), bevel=0.0, name="x_wall2")
box((0.3, 12, 3.9), X + V((6.5, 0, 0)), M("#6f98a2", rough=0.9), bevel=0.0, name="x_wall3")
for k in range(5): box((14, 0.05, 0.12), X + V((0, 3.84, 0.9 + k * 0.004)), M("#2f8a52", rough=0.6), bevel=0.0, name="x_trim")
box((2.0, 0.8, 0.8), X + V((4.6, 3.2, 0)), M("#8fb4c8", rough=0.5), bevel=0.06, name="x_bed")
box((2.0, 0.8, 0.12), X + V((4.6, 3.2, 0.8)), M("#f4f4f0", rough=0.7), bevel=0.04, name="x_sheet")
box((1.0, 0.5, 1.8), X + V((-5.6, 3.4, 0)), M("#e4e6ea", rough=0.4), bevel=0.04, name="x_cab")
cyl(0.25, 0.9, X + V((-5.6, 1.6, 0)), M("#3a3d44", rough=0.5), seg=16, name="x_bin")
ball(0.3, X + V((-5.6, 3.4, 2.1)), M("#3f7a30", rough=0.7), name="x_plant")
# registry certificate on the side wall + a stamp board
cert = board(X + V((-2.4, 3.8, 2.3)), 1.8, 1.1, ["NATIONAL REGISTRY", "CERTIFIED", "MEDICAL EXAMINER"], yaw=0, bg="#f4f2ec", fg="#1d2a44", emit=0.35, depth=0.03, name="x_cert")
reg = board(X + V((-2.4, 3.6, 3.25)), 2.4, 0.5, ["NOT JUST ANY DOCTOR"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.6, depth=0.03, name="x_reg")
vis(reg, [(W("Not", 1, L(2)) - 0.1, L(3))])
# eye chart (back wall, centre)
chart = board(X + V((0.6, 3.8, 1.9)), 1.2, 1.8, ["E", "F P", "T O Z", "L P E D", "20/40"], yaw=0, bg="#f8f8f4", fg="#111215", emit=0.4, depth=0.03, name="x_chart")
c40 = box((1.1, 0.04, 0.24), X + V((0.6, 3.6, 1.2)), emit_mat("x_c40m", (1.0, 0.25, 0.2), 2.5), bevel=0.0, name="x_c40", origin="center")
vis(c40, [(W("forty", 1, L(3)) - 0.1, L(4))])
eyeb = board(X + V((0.6, 3.6, 3.3)), 2.6, 0.5, ["20/40 EACH EYE"], yaw=0, bg="#0b1a3a", fg="#5fb0ff", emit=1.6, depth=0.03, name="x_eyeb")
vis(eyeb, [(W("Twenty", 1, L(3)) - 0.1, L(4))])
# signal-light board (right of the chart)
box((0.6, 0.2, 1.7), X + V((2.6, 3.75, 1.1)), M("#1b1d22", rough=0.5), bevel=0.04, name="x_sig")
for k, (word, col) in enumerate([("Red", (1.0, 0.1, 0.06)), ("green", (0.1, 1.0, 0.3)), ("amber", (1.0, 0.6, 0.05))]):
    lit = ball(0.2, X + V((2.6, 3.62, 2.5 - k * 0.5)), emit_mat(f"x_l{k}", col, 6.0), name=f"x_lamp{k}")
    off = ball(0.2, X + V((2.6, 3.63, 2.5 - k * 0.5)), M("#2a2c30", rough=0.4), name=f"x_off{k}")
    w0 = W(word, 1, L(4))
    vis(lit, [(w0 - 0.1, L(5))]); vis(off, [(-1, w0 - 0.1), (L(5), DUR + 1)])
sigb = board(X + V((2.6, 3.6, 3.25)), 2.0, 0.5, ["NAME THE COLORS"], yaw=0, bg="#111215", fg="#f2c230", emit=1.6, depth=0.03, name="x_sigb")
vis(sigb, [(W("name", 1, L(4)) - 0.1, L(5))])
# people: Luis faces the chart (back to camera) for the eye tests, then faces the room for the whisper
LX = X + V((0.6, -0.6, 0)); FT5 = 1.52
lx = Person("lx", at=LX, yaw=0, **LUIS)
lx.turn(L(1) + 0.5, 180, 0.1); lx.expr(1.6, "shocked")
lx.turn(L(5) + 0.2, 0, 0.4)
lx.expr(L(3), "determined"); lx.pose(W("name", 1, L(4)), "point", side=1)
lx.expr(W("whispers", 1, L(6)), "shocked"); lx.expr(L(7) + 0.3, "happy"); lx.pose(L(7) + 1.0, "fist", side=1)
doc = Person("doc", at=LX + V((0, FT5, 0)), yaw=0, **DOC)
doc.jump(L(1), X + V((-1.1, 2.7, 0))); doc.turn(L(1), 200, 0.1)
doc.expr(0.6, "talk")
clip = box((0.22, 0.03, 0.3), V((0, 0, 0)), M("#8a6a4a", rough=0.6), bevel=0.01, name="x_clip"); doc.hold("L", clip, offset=(0, -0.05, 0.05))
doc.pose(W("registry", 1, L(2)), "point", side=1); doc.expr(L(2), "happy")
doc.walk(L(5) + 0.4, L(5) + 1.4, X + V((-0.5, 1.8, 0))); doc.walk(L(5) + 1.4, L(6) - 0.1, LX + V((0, FT5, 0)))
doc.turn(L(6) + 0.05, 0, 0.3)
doc.pose(L(6) + 0.3, "chin", side=1); doc.expr(L(6), "talk")
for k in range(int(FT5 / 0.3) + 1): box((0.18, 0.06, 0.012), LX + V((0.45, 0.1 + k * 0.3, 0.01)), M("#f2c230", rough=0.6), bevel=0.0, name="x_tape")
ft = board(LX + V((0.0, FT5 / 2, 2.45)), 1.4, 0.5, ["5 FEET"], yaw=90, bg="#3a2a0f", fg="#ffb03a", emit=1.8, depth=0.03, name="x_5ft")
vis(ft, [(-1, L(1)), (L(6) - 0.1, L(7))])
ps = board(LX + V((0.0, FT5 - 0.55, 2.0)), 0.9, 0.36, ["psst..."], yaw=90, bg="#f4f4f0", fg="#1d2a44", emit=0.8, depth=0.02, name="x_psst")
vis(ps, [(1.2, L(1)), (W("whispers", 1, L(6)) - 0.1, L(7))])
aid = board(LX + V((0.0, 2.9, 3.05)), 2.2, 0.45, ["HEARING AIDS OK"], yaw=0, bg="#0b2a14", fg="#6ff07a", emit=1.6, depth=0.03, name="x_aid")
vis(aid, [(W("Hearing", 1, L(7)) - 0.1, L(8))])
for k in range(4): light("AREA", X + V((-4.5 + k * 3, 0.5, 3.7)), 220, col=(1.0, 0.97, 0.92), size=1.6, rot=(0, 0, 0), name="x_panel")
light("AREA", X + V((0, -7, 2.8)), 700, col=(1.0, 0.96, 0.9), size=8, rot=(80, 0, 0), name="x_fill")

# ============================================================== C: the card studio: giant medical card, 24 months, check the date
C = V((0, 1000, 0))
ground(C, (300, 300), M("#1d2433", rough=0.6, spec=0.3), name="c_floor")
for k in range(12): box((0.6, 0.6, 3.5 + (k % 3)), C + V((-14 + k * 2.6, 9, 0)), M(["#2f8a52", "#f2c230", "#1d4f9a"][k % 3], rough=0.5, emit=0.25), bevel=0.05, name="c_pillar")
card = board(C + V((0, 0, 2.6)), 3.6, 2.2, ["MEDICAL CARD", "LUIS R.", "EXPIRES", "DEC 2028"], yaw=0, bg="#f4f2ec", fg="#1d2a44", emit=0.5, depth=0.05, name="c_card")
key(card, -1, rot=(0, 0, math.radians(-25))); key(card, L(8) + 0.2, rot=(0, 0, math.radians(-25))); key(card, L(9), rot=(0, 0, math.radians(8))); key(card, DUR + 1, rot=(0, 0, math.radians(8)))
m24 = board(C + V((0, -0.3, 4.75)), 2.6, 0.7, ["UP TO 24 MONTHS"], yaw=0, bg="#0b2a14", fg="#6ff07a", emit=1.8, depth=0.03, name="c_24")
vis(m24, [(W("two", 1, L(8)) - 0.2, L(9))])
chk = board(C + V((0, -0.3, 4.75)), 2.8, 0.7, ["CHECK YOUR DATE"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.8, depth=0.03, name="c_chk")
vis(chk, [(W("check", 1, L(9)) - 0.1, L(10))])
dl = box((3.0, 0.04, 0.12), C + V((0.6, -0.3, 1.86)), emit_mat("c_dlm", (1.0, 0.25, 0.2), 3.0), bevel=0.0, name="c_dl", origin="center")
vis(dl, [(W("date", 1, L(9)) - 0.1, L(10))])
for k in range(5): light("SPOT", C + V((-6 + k * 3, -8, 8)), 380, col=(1.0, 0.96, 0.9), rot=(55, 0, (k - 2) * 6), name="c_spot")
light("AREA", C + V((0, -14, 6)), 1100, col=(0.85, 0.9, 1.0), size=16, rot=(70, 0, 0), name="c_fill")

# ============================================================== E: the cab (Luis and the TruLoader phone)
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
spd = board(E + V((0.78, -0.5, 1.3 + Z)), 0.5, 0.24, ["PARK"], yaw=0, bg="#0b1a10", fg="#5ff07a", emit=1.6, depth=0.02, name="e_spd")
spd.rotation_euler = (math.radians(-30), 0, math.radians(-90))


luE = Person("luE", at=E + V((-0.2, 0.0, Z)), yaw=90, **LUIS)
luE.pose(0, "hold2"); luE.look(L(10) + 0.2, yaw=-30, pitch=-8, dur=0.3); luE.expr(L(10), "happy")
HB = E + V((1.15, -0.62, 1.82 + Z))
pb = board(HB + V((0, 0, -0.2)), 1.4, 0.6, ["ONE SEARCH", "MULTIPLE", "LOAD BOARDS"], yaw=-90, bg="#0b1a3a", fg="#5fb0ff", emit=1.6, depth=0.02, name="e_plug")
vis(pb, [(W("One", 1, L(10)) - 0.1, L(11))])
phE = phone(E + V((0.72, -0.42, 1.5 + Z)), screen="TruLoader", name="e_phone"); phE.rotation_euler = (0, 0, math.radians(-90)); phE.scale = (2.4, 2.4, 2.4)
vis(phE, [(L(10) - 0.5, DUR + 1)])
sun(E + V((0, 0, 40)), energy=3.0, rot=(-34, 8, 230), col=(1.0, 0.9, 0.78), name="e_sun2")

# ============================================================== cameras
# 0 hook: in the exam room, low behind Luis toward the doc as she steps up 5 ft back (a preview of the whisper)
fly(0.0, L(1), [LX + V((3.2, -1.8, 1.4)), LX + V((3.8, -0.6, 1.6)), LX + V((4.3, 0.5, 1.75))], [LX + V((0, 0.5, 1.5)), LX + V((0, 0.7, 1.6)), LX + V((0, 0.76, 1.75))], lens=[16, 16, 16], ease="glide", energy=0)
# 1 Luis walks from his rig to the clinic: crane down over the lot
fly(L(1), L(2), [A + V((-18, -18, 10)), A + V((-10, -12, 5)), A + V((-4, -8, 2.2))], [A + V((-4, 0, 1.4)), A + V((-1, 3, 1.4)), A + V((1.5, 8, 1.6))], lens=[18, 20, 22], into="cut", energy=0)
# 2 the registry certificate + the doc
fly(L(2), L(3), [X + V((-3.6, -2.6, 1.8)), X + V((-3.0, -2.2, 2.0)), X + V((-2.5, -1.8, 2.2))], [X + V((-1.9, 3.0, 2.0)), X + V((-2.0, 3.4, 2.4)), X + V((-2.2, 3.8, 2.7))], lens=[16, 16, 17], into="cut", energy=0)
# 3 eye chart over Luis's shoulder
fly(L(3), L(4), [LX + V((-1.5, -1.6, 2.2)), LX + V((-1.3, -1.3, 2.2)), LX + V((-1.1, -1.0, 2.2))], [X + V((0.6, 3.8, 2.3)), X + V((0.6, 3.8, 2.4)), X + V((0.6, 3.8, 2.5))], lens=[16, 17, 18], into="cut", energy=0)
# 4 the signal lights
fly(L(4), L(5), [X + V((1.6, 0.6, 2.0)), X + V((2.0, 0.9, 2.1)), X + V((2.4, 1.2, 2.2))], [X + V((2.6, 3.7, 2.2)), X + V((2.6, 3.7, 2.3)), X + V((2.6, 3.7, 2.5))], lens=[17, 17, 17], into="cut", energy=0)
# 5 the strange part: wide of the room, the doc walks behind Luis
fly(L(5), L(6), [X + V((-4.5, -4.5, 2.6)), X + V((-3.0, -5.0, 2.4)), X + V((-1.5, -5.2, 2.2))], [X + V((-1.0, 1.0, 1.3)), LX + V((-0.3, 0.9, 1.3)), LX + V((0, 0.8, 1.4))], lens=[16, 16, 17], into="cut", energy=0)
# 6 five feet back: side view showing the gap + the tape
fly(L(6), L(7), [LX + V((4.4, 0.4, 1.6)), LX + V((4.2, 0.7, 1.7)), LX + V((4.0, 0.9, 1.8))], [LX + V((0, 0.76, 1.6)), LX + V((0, 0.76, 1.7)), LX + V((0, 0.76, 1.8))], lens=[15, 15, 15], into="cut", energy=0)
# 7 Luis hears it: front close on his face with the doc behind
fly(L(7), L(8), [LX + V((0.4, -2.2, 1.6)), LX + V((0.2, -2.0, 1.6)), LX + V((0.0, -1.9, 1.65))], [LX + V((0, 0.3, 1.6)), LX + V((0, 0.4, 1.7)), LX + V((0, 0.5, 1.9))], lens=[20, 21, 22], into="cut", energy=0)
# 8-9 the giant card swings round, then the date
fly(L(8), L(9), [C + V((-2.6, -6.6, 2.0)), C + V((-1.4, -6.8, 2.6)), C + V((0, -7.0, 3.2))], [C + V((0, 0, 2.6)), C + V((0, 0, 2.9)), C + V((0, 0, 3.3))], lens=[16, 16, 16], into="cut", energy=0)
fly(L(9), L(10), [C + V((1.6, -4.4, 2.2)), C + V((1.0, -4.6, 2.6)), C + V((0.4, -4.9, 3.0))], [C + V((0.4, 0, 2.1)), C + V((0.2, 0, 2.6)), C + V((0, 0, 3.2))], lens=[16, 16, 16], into="cut", energy=0)
# 10 the plug
fly(L(10), L(11), [E + V((0.2, -0.95, 1.6 + Z)), E + V((0.1, -0.8, 1.75 + Z)), E + V((-0.65, -0.62, 1.95 + Z))], [E + V((0.72, -0.42, 1.5 + Z)), E + V((0.8, -0.5, 1.6 + Z)), HB + V((0, 0, -0.15))], lens=[18, 16, 13], into="cut", energy=0)
# 11 the end: Luis walks out to his rig, end board in the lot
fly(L(11), DUR, [A + V((6.0, -5.0, 2.0)), A + V((6.5, -7.5, 2.8)), A + V((7.0, -10.5, 3.8))], [A + V((6.5, 1.0, 2.2)), A + V((6.0, 1.5, 2.3)), A + V((5.0, 3.0, 2.4))], lens=[20, 18, 17], into="cut", energy=0)
