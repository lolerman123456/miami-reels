# tl-adverse: "Two Extra Hours" (TruLoader, Dec 27) -- 49 CFR 395.1(b)(1) adverse driving conditions: up to 2 extra hours past the
# 395.3(a) driving and duty limits to finish the run or reach safety; 395.2: not known / not reasonably knowable before the day. Tom fictional. L2, Jett.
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
day_sky(top=(0.42, 0.52, 0.68), horizon=(0.86, 0.89, 0.94), warm=0.0, strength=1.0)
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

TOM = dict(outfit="#2f5d8a", hair="#7a4a2a", hair_style="short", hat="cap", hat_color="#e07a2e", seed=1271, patches=("tag",), tag_text="TOM")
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

# ============================================================== A: Wyoming I-80 in a squall; Tom's rig fast, then a crawl
A = V((0, 0, 0))
snowland(A, seed=4)
LA = freeway(A, 2, name="a_fw")
for x in range(-400, 400, 9): ball(0.9, A + V((x, -6.4, -0.25)), SNOWM, scale=(2.2, 1.0, 0.7), name="a_bank"); ball(0.9, A + V((x + 4, 6.4, -0.25)), SNOWM, scale=(2.2, 1.0, 0.7), name="a_bank")
rig = semi(A, yaw=0, cab=CABCOL, trailer="#eeeee8", name="a_rig", lights_on=True)
RR = rig["root"]; Y0 = LA[0]
T1 = L(2) + 1.6           # the squall: fast until here, then a crawl
X0, V1, V2 = -70.0, 14.0, 3.0
def RX_(t): return X0 + V1 * min(t, T1) + V2 * max(0.0, t - T1)
def RP(t, dx=0.0, dy=0.0, dz=0.0): return A + V((RX_(t) + dx, Y0 + dy, dz))
t = -1.0
while t <= DUR + 1:
    key(RR, t, loc=RP(t)); t += 0.25
lin(RR)
snow(A + V((10, 0, 0)), size=(200, 34), n=1500, top=12, speed=5.0, seed=11, name="a_snow")
for k, x in enumerate([-140, -20, 60]):
    car = hatchback(CARS[k + 1], f"a_car{k}"); drive(car, (lambda x: (lambda t: x + (9 if t < T1 else 2.5) * t))(x), A.y + LA[1])
sg = board(A + V((10, -9.5, 0)), 3.4, 1.6, ["I-80 WEST", "RAWLINS 31"], yaw=-90, bg="#1d6b3a", fg="#ffffff", emit=0.3, post=3.2, name="a_sign")
sun(A + V((0, 0, 40)), energy=1.4, rot=(-50, 8, 205), col=(0.92, 0.95, 1.0), name="a_sun")
light("AREA", A + V((0, -60, 30)), 3000, col=(0.88, 0.92, 1.0), size=120, rot=(55, 0, 0), name="a_fill")

# ============================================================== B: the hours studio: bars 11 -> 13, 14 -> 16, the five conditions
B = V((0, 1000, 0))
ground(B, (300, 300), M("#1d2433", rough=0.6, spec=0.3), name="b_floor")
for k in range(12): box((0.6, 0.6, 3.5 + (k % 3)), B + V((-14 + k * 2.6, 9, 0)), M(["#1d4f9a", "#f2c230", "#eef2f7"][k % 3], rough=0.5, emit=0.25), bevel=0.05, name="b_pillar")
snow(B + V((0, 5, 0)), size=(34, 8), n=220, top=9, speed=1.2, seed=5, name="b_snow")
CH = B + V((0, 0, 0))
ch, chB = bar_chart(CH, [("DRIVE 11", 0.69, "#1769ff"), ("WINDOW 14", 0.875, "#f2c230")], h=3.6, w=4.6, title="HOURS", t_grow=(L(0) + 0.3, L(0) + 1.2))
for k, (x, tx) in enumerate([(-1.15, "11 HRS"), (1.15, "14 HRS")]):
    board(CH + V((x, -0.25, 1.25)), 1.3, 0.5, [tx], yaw=0, bg="#111215", fg="#ffffff", emit=1.2, depth=0.02, name=f"b_n{k}")
key(chB[0], L(5) + 0.8, scale=(1, 1, 1)); key(chB[0], L(5) + 1.3, scale=(1, 1, 13 / 11))
key(chB[1], L(6) + 0.3, scale=(1, 1, 1)); key(chB[1], L(6) + 0.8, scale=(1, 1, 16 / 14))
p2 = board(CH + V((0, -0.4, 5.0)), 2.6, 0.9, ["+2 HOURS"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.8, depth=0.03, name="b_p2b")
vis(p2, [(W("two", 1, L(0)) - 0.1, L(1)), (W("two", 1, L(5)) - 0.1, L(7))])
rule = board(CH + V((0, -0.4, 5.0)), 3.4, 0.9, ["ADVERSE", "DRIVING CONDITIONS"], yaw=0, bg="#0b1a3a", fg="#5fb0ff", emit=1.6, depth=0.03, name="b_rule")
vis(rule, [(L(3) - 0.1, L(4))])
COND = [("SNOW", "#eef2f7"), ("ICE", "#7fd0ff"), ("SLEET", "#b9c7d8"), ("FOG", "#c8ccd2"), ("ROAD MESS", "#ff9a3a")]
CB = B + V((8, 0, 0))
for k, (word, col) in enumerate(COND):
    gx, gz = [(-1.0, 3.3), (1.0, 3.3), (-1.0, 2.3), (1.0, 2.3), (0.0, 1.3)][k]
    bd = board(CB + V((gx, -0.2, gz)), 1.8, 0.7, [word], yaw=0, bg="#111215", fg=col, emit=1.6, depth=0.03, name=f"b_c{k}")
    w0 = W(["Snow", "ice", "sleet", "fog", "road"][k], 1, L(4))
    vis(bd, [(w0 - 0.1, L(5))]); pop(bd, w0 - 0.1)
sup = board(CB + V((0, -0.2, 4.4)), 3.6, 0.8, ["YOU COULDN'T SEE IT COMING"], yaw=0, bg="#3a2a0f", fg="#ffb03a", emit=1.6, depth=0.03, name="b_sup")
vis(sup, [(W("couldn't", 1, L(4)) - 0.2, L(5))])
safe = board(CH + V((0, -0.4, 5.0)), 3.4, 0.9, ["FINISH THE RUN", "OR REACH SAFETY"], yaw=0, bg="#0b2a14", fg="#6ff07a", emit=1.6, depth=0.03, name="b_safe")
vis(safe, [(L(9) - 0.1, L(10))])
for k in range(6): light("SPOT", B + V((-6 + k * 4, -8, 8)), 420, col=(1.0, 0.96, 0.9), rot=(55, 0, (k - 2.5) * 6), name="b_spot")
light("AREA", B + V((0, -14, 6)), 1300, col=(0.85, 0.9, 1.0), size=16, rot=(70, 0, 0), name="b_fill")

# ============================================================== F: Tom's kitchen that morning: the forecast on TV
F = V((-1000, 0, 0))
ground(F, (40, 40), M("#b08a5a", rough=0.7), name="f_floor")
box((12, 0.3, 4.0), F + V((0, 4.0, 0)), M("#e8dcc8", rough=0.9), bevel=0.0, name="f_wall")
box((0.3, 12, 4.0), F + V((-5.5, 0, 0)), M("#d8ccb8", rough=0.9), bevel=0.0, name="f_wall2")
box((2.4, 0.1, 1.4), F + V((-2.6, 3.84, 1.3)), M("#9fc4ea", rough=0.2, emit=0.6), bevel=0.0, name="f_window")
desk(F + V((0.4, 1.6, 0)), w=2.0, d=0.9, col="#8a5a3a", name="f_table")
tv = box((2.2, 0.12, 1.3), F + V((2.2, 3.78, 1.5)), M("#111215", rough=0.4), bevel=0.02, name="f_tv")
fc = board(F + V((2.2, 3.7, 2.15)), 2.1, 1.15, ["STORM WARNING", "I-80 TODAY"], yaw=0, bg="#3a0f14", fg="#ffffff", emit=1.4, depth=0.01, name="f_fc")
noc = board(F + V((1.6, 3.6, 3.3)), 2.9, 0.7, ["KNEW? DOESN'T COUNT"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.8, depth=0.03, name="f_no")
vis(noc, [(W("count", 1, L(8)) - 0.6, L(9))])
for k in range(4): box((0.9, 0.6, 0.9), F + V((-4.6 + k * 0.95, 3.4, 0)), M("#4f7f9a", rough=0.6), bevel=0.02, name="f_cab")
box((3.9, 0.66, 0.06), F + V((-3.17, 3.4, 0.9)), M("#e8e4dc", rough=0.4), bevel=0.01, name="f_top")
for k in range(3): box((0.9, 0.4, 0.7), F + V((-4.6 + k * 1.1, 3.6, 2.4)), M("#4f7f9a", rough=0.6), bevel=0.02, name="f_ucab")
box((0.9, 0.8, 2.1), F + V((-5.0, 1.4, 0)), M("#e4e6ea", rough=0.3, spec=0.6), bevel=0.05, name="f_fridge")
cyl(0.12, 0.25, F + V((0.0, 1.6, 0.8)), M("#2f8a52", rough=0.5), seg=14, name="f_thermos")
box((0.4, 0.3, 0.05), F + V((0.8, 1.5, 0.78)), M("#f4f2ec", rough=0.8), bevel=0.0, name="f_paper")
board(F + V((-1.2, 3.82, 2.6)), 0.7, 0.8, ["DEC"], yaw=0, bg="#f4f2ec", fg="#c8352f", emit=0.2, depth=0.02, name="f_cal")
ball(0.25, F + V((-4.2, 3.5, 1.15)), M("#3f7a30", rough=0.7), name="f_plant")
tomF = Person("tomF", at=F + V((0.4, 0.7, 0)), yaw=80, **TOM)
mug = cyl(0.05, 0.11, V((0, 0, 0)), M("#c8352f", rough=0.5), seg=14, name="f_mug"); tomF.hold("R", mug, offset=(0, -0.05, 0.03))
tomF.look(L(8) + 0.4, yaw=40, pitch=4, dur=0.3); tomF.expr(L(8) + 0.6, "shocked"); tomF.pose(W("storm", 1, L(8)), "point", side=-1)
for k in range(3): light("POINT", F + V((-2 + k * 2.4, 0.5, 3.6)), 150, col=(1.0, 0.86, 0.66), name="f_lamp")
light("AREA", F + V((0, -6, 3)), 500, col=(1.0, 0.95, 0.88), size=8, rot=(80, 0, 0), name="f_fill")

# ============================================================== D: snowy truck stop: the rig crawls in and shuts down
D = V((1000, 1000, 0))
snowland(D, seed=31)
ground(D + V((0, 10, 0.02)), (120, 50), M("#5a5e64", rough=0.9), name="d_lot")
store(D + V((14, 26, 0)), w=18, d=10, h=4.6, sign="TRUCK STOP", col="#c8352f")
canopy(D + V((-34, 30, 0)), w=20, d=10, h=5.5, col="#1d4f9a")
for k in range(4): pump(D + V((-40 + k * 4, 30, 0)))
for k in range(2): semi(D + V((-8 + k * 0.5, 18 + k * 4.5, 0)), yaw=0, cab=["#c8352f", "#f2c230"][k], trailer="#d8dde4", name=f"d_q{k}", lights_on=False)
drig = semi(D, yaw=0, cab=CABCOL, trailer="#eeeee8", name="d_rig", lights_on=True)
DRR = drig["root"]; DP0 = D + V((-30, 8, 0)); DP1 = D + V((6, 8, 0))
key(DRR, -1, loc=DP0); key(DRR, L(10) - 0.2, loc=DP0); key(DRR, L(11) - 0.3, loc=DP1); key(DRR, DUR + 1, loc=DP1)
snow(D + V((-4, 10, 0)), size=(70, 40), n=700, top=11, speed=2.5, seed=33, name="d_snow")
for k in range(3): street_lamp(D + V((-20 + k * 16, 2, 0)), h=7.5, lit=True, name=f"d_lamp{k}")
for k, (x, y, yw) in enumerate([(12, 18, 200), (15, 17.5, 160), (-26, 24, 40), (20, 6, 150)]): folk(f"d_w{k}", D + V((x, y, 0)), yw, k + 60)
endb = board(D + V((8, -1.5, 0)), 3.6, 1.2, ["+2 HOURS", "ONLY FOR SURPRISES"], yaw=0, bg="#111215", fg="#f2c230", emit=1.8, post=1.6, depth=0.04, name="d_end")
vis(endb, [(L(12) - 0.1, DUR + 1)])
sun(D + V((0, 0, 40)), energy=1.4, rot=(-50, 8, 205), col=(0.92, 0.95, 1.0), name="d_sun")
light("AREA", D + V((0, -50, 25)), 3000, col=(0.88, 0.92, 1.0), size=100, rot=(50, 0, 0), name="d_fill")

# ============================================================== E: the cab (Tom: clock, squall, later the TruLoader phone)
E = V((1000, 0, 0))
snowland(E, seed=9)
snow(E + V((40, 0, 0)), size=(90, 30), n=500, top=10, speed=4.0, seed=41, name='e_snow')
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
spd = board(E + V((0.78, -0.5, 1.3 + Z)), 0.5, 0.24, ["0:40 LEFT"], yaw=0, bg="#0b1a10", fg="#5ff07a", emit=1.6, depth=0.02, name="e_spd")
spd.rotation_euler = (math.radians(-30), 0, math.radians(-90))

tomE = Person("tomE", at=E + V((-0.2, 0.0, Z)), yaw=90, **TOM)
tomE.pose(0, "hold2"); tomE.expr(L(2), "shocked"); tomE.look(L(2) + 0.1, yaw=-20, pitch=-14, dur=0.3); tomE.look(W("road", 1, L(2)), yaw=0, pitch=0, dur=0.3)
tomE.look(L(11) + 0.2, yaw=-30, pitch=-8, dur=0.3); tomE.expr(L(11), "happy")
HB = E + V((1.15, -0.62, 1.82 + Z))
pb = board(HB + V((0, 0, -0.2)), 1.4, 0.6, ["ONE SEARCH", "MULTIPLE", "LOAD BOARDS"], yaw=-90, bg="#0b1a3a", fg="#5fb0ff", emit=1.6, depth=0.02, name="e_plug")
vis(pb, [(W("One", 1, L(11)) - 0.1, DUR + 1)])
phE = phone(E + V((0.72, -0.42, 1.5 + Z)), screen="TruLoader", name="e_phone"); phE.rotation_euler = (0, 0, math.radians(-90)); phE.scale = (2.4, 2.4, 2.4)
vis(phE, [(L(11) - 0.5, DUR + 1)])
sun(E + V((0, 0, 40)), energy=1.8, rot=(-44, 8, 230), col=(0.92, 0.95, 1.0), name="e_sun2")
light("AREA", E + V((3.0, 0, 2.6)), 300, col=(0.9, 0.95, 1.0), size=2.5, rot=(0, -80, 0), name="e_fill2")

# ============================================================== cameras
# 0 hook: the hours chart grows, then +2 lights up
fly(0.0, L(1), [CH + V((2.6, -7.6, 1.6)), CH + V((1.2, -7.0, 2.4)), CH + V((0.0, -6.8, 3.0))], [CH + V((0.4, 0, 1.8)), CH + V((0.2, 0, 2.4)), CH + V((0, 0, 3.2))], lens=[16, 16, 16], ease="glide", energy=0)
# 1 Tom crossing Wyoming: fly-over alongside the rig at speed
fly(L(1), L(2), [RP(L(1), -24, -16, 10), RP(L(1) + 1.0, -6, -12, 5), RP(L(2), 8, -9, 2.6)], [RP(L(1), 2, 0, 1.5), RP(L(1) + 1.0, 2, 0, 1.8), RP(L(2), 1, 0, 2.0)], lens=[18, 20, 22], into="cut", energy=0)
# 2 the clock in the cab, then out the windshield
fly(L(2), W("road", 1, L(2)), [E + V((0.15, -0.75, 1.75 + Z)), E + V((0.25, -0.65, 1.65 + Z)), E + V((0.35, -0.6, 1.6 + Z))], [E + V((0.78, -0.5, 1.3 + Z)), E + V((0.78, -0.5, 1.3 + Z)), E + V((0.78, -0.5, 1.3 + Z))], lens=[18, 20, 22], into="cut", energy=0)
fly(W("road", 1, L(2)), L(3), [RP(W("road", 1, L(2)), 22, -3, 1.6), RP(W("road", 1, L(2)) + 1.0, 20, -2.2, 1.8), RP(L(3), 18, -1.6, 2.0)], [RP(W("road", 1, L(2)), 6, 0, 2.2), RP(W("road", 1, L(2)) + 1.0, 6, 0, 2.2), RP(L(3), 6, 0, 2.2)], lens=[16, 16, 16], into="cut", energy=0)
# 3 the rule's name
fly(L(3), L(4), [CH + V((-3.0, -8.0, 4.4)), CH + V((-1.5, -7.6, 4.6)), CH + V((0.0, -7.2, 4.8))], [CH + V((0, 0, 4.4)), CH + V((0, 0, 4.6)), CH + V((0, 0, 4.8))], lens=[18, 18, 18], into="cut", energy=0)
# 4 the five conditions pop in, tracking left to right
fly(L(4), L(5), [CB + V((-1.2, -6.2, 2.4)), CB + V((-0.3, -6.6, 2.7)), CB + V((0.6, -7.0, 3.0))], [CB + V((-0.3, 0, 2.6)), CB + V((0, 0, 2.8)), CB + V((0.2, 0, 3.0))], lens=[16, 16, 16], into="cut", energy=0)
# 5 +2 hours over the bars
fly(L(5), L(6), [CH + V((-3.6, -6.4, 2.0)), CH + V((-2.4, -6.8, 2.8)), CH + V((-1.0, -7.2, 3.6))], [CH + V((-1.0, 0, 2.6)), CH + V((-0.6, 0, 3.0)), CH + V((0, 0, 3.6))], lens=[16, 16, 16], into="cut", energy=0)
# 6 the 14-hour window gets it too
fly(L(6), L(7), [CH + V((3.6, -6.4, 2.6)), CH + V((2.6, -6.8, 3.0)), CH + V((1.6, -7.0, 3.4))], [CH + V((1.15, 0, 3.0)), CH + V((1.0, 0, 3.2)), CH + V((0.8, 0, 3.6))], lens=[16, 16, 16], into="cut", energy=0)
# 7 but it has to be a surprise: whip back to the squall, low and wide
fly(L(7), L(8), [RP(L(7), -10, -10, 1.2), RP(L(7) + 0.5, -4, -9, 1.6), RP(L(8), 2, -8, 2.0)], [RP(L(7), 0, 0, 2.0), RP(L(7) + 0.5, 2, 0, 2.0), RP(L(8), 4, 0, 2.0)], lens=[16, 17, 18], into="cut", energy=0)
# 8 the morning forecast: Tom at the table, the TV warning, DOESN'T COUNT
fly(L(8), L(9), [F + V((-2.6, -3.2, 1.8)), F + V((-1.6, -3.4, 2.0)), F + V((-0.6, -3.6, 2.2))], [F + V((0.6, 1.4, 1.4)), F + V((1.3, 2.4, 1.9)), F + V((1.7, 3.2, 2.6))], lens=[17, 17, 18], into="cut", energy=0)
# 9 finish the run or reach safety
fly(L(9), L(10), [CH + V((2.6, -7.6, 5.4)), CH + V((1.0, -7.2, 5.2)), CH + V((-0.6, -7.0, 5.0))], [CH + V((0, 0, 4.8)), CH + V((0, 0, 4.9)), CH + V((0, 0, 5.0))], lens=[18, 18, 18], into="cut", energy=0)
# 10 the rig crawls into the snowy truck stop (crane down)
fly(L(10), L(11), [D + V((-30, -22, 14)), D + V((-18, -18, 7)), D + V((-6, -14, 3.0))], [DP0 + V((2, 0, 1.5)), D + V((-10, 8, 1.6)), DP1 + V((-4, 0, 1.8))], lens=[18, 18, 20], into="cut", energy=0)
# 11 the plug: phone on the dash, then the board
fly(L(11), L(12), [E + V((0.2, -0.95, 1.6 + Z)), E + V((0.1, -0.8, 1.75 + Z)), E + V((-0.65, -0.62, 1.95 + Z))], [E + V((0.72, -0.42, 1.5 + Z)), E + V((0.8, -0.5, 1.6 + Z)), HB + V((0, 0, -0.15))], lens=[18, 16, 13], into="cut", energy=0)
# 12 the end: pull up and away from the parked rig in the snow, end board
fly(L(12), DUR, [D + V((7, -6.0, 2.1)), D + V((7.5, -8.5, 2.8)), D + V((8, -12, 4.0))], [D + V((8, -1.5, 2.2)), D + V((8, -1.5, 2.3)), D + V((7.5, 0, 2.6))], lens=[20, 18, 17], into="cut", energy=0)
