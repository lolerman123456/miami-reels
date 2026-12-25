# tl-ca55: "California's Other Speed Limit" (TruLoader, Dec 25) -- Cal. Vehicle Code 22406: 55 mph max for truck tractors drawing a
# trailer and trucks with 3+ axles, on any highway; CVC 21655(b): right-hand lane (next lane over on 4+ lanes one way; pass using the
# lane to the immediate left); 49 CFR 383.51: 15+ over = serious violation, 2 in 3 years = 60 days. Ray on I-10 from Arizona. L0, Jett.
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

RAY = dict(outfit="#e06a2a", hair="#3a2a1e", hair_style="short", hat="cap", hat_color="#1d2a44", seed=611, patches=("tag",), tag_text="RAY")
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

def desert(c, seed=1, size=(1400, 600)):
    ground(c, size, SAND, name="ds_ground")
    r = random.Random(seed)
    for k in range(7): mesa(c + V((-600 + k * 190 + r.uniform(-40, 40), r.choice([-1, 1]) * r.uniform(160, 260), 0)), w=r.uniform(90, 160), d=r.uniform(40, 70), h=r.uniform(20, 40), seed=k + seed)
    for k in range(260):
        x = r.uniform(-600, 600); y = r.choice([-1, 1]) * r.uniform(12, 120)
        ball(1.0, c + V((x, y, 0.0)), M(r.choice(["#6f7a3a", "#7d8a48", "#8a7a52"]), rough=0.9), scale=(r.uniform(0.5, 1.2), r.uniform(0.5, 1.2), r.uniform(0.35, 0.8)), name="ds_brush", seg=10)
    for k in range(40):
        x = r.uniform(-600, 600); y = r.choice([-1, 1]) * r.uniform(14, 90)
        ball(1.0, c + V((x, y, 0.0)), M("#a8805a", rough=0.9), scale=(r.uniform(0.8, 2.4), r.uniform(0.8, 2.0), r.uniform(0.6, 1.4)), name="ds_rock", seg=12)
    for x in range(-600, 620, 55): utility_pole(c + V((x, 30, 0)), h=9)

# ============================================================== A: I-10 westbound into California (traffic heading +X; right lane = -Y)
A = V((0, 0, 0))
desert(A, seed=3)
LA = freeway(A, 2, name="a_fw")                    # LA[0] right lane, LA[1] left lane
freeway(A + V((0, 16, 0)), 2, name="a_fw2")        # eastbound carriageway (cars head -X)
box((1200, 6.0, 0.05), A + V((0, 8.0, 0)), M("#b9a37a", rough=0.95), bevel=0.0, name="a_median")
VT = 12.0                                           # truck speed in the scene (55); cars 15.3 (70)
VC = VT * 70 / 55
rig = semi(A, yaw=0, cab=CABCOL, trailer="#eeeee8", name="a_rig", lights_on=False)
mover(rig["root"], -150.0, LA[0], VT, A)
def rx(t): return A.x - 150.0 + VT * t           # Ray's rig origin x at t (cab front at +6.2)
dump = dump_truck(A, yaw=0, col="#f2c230", name="a_dump", load=True, lift_axles=0)
mover(dump["root"], -108.0, LA[0], VT, A)
def dx(t): return A.x - 108.0 + VT * t
rig2 = semi(A, yaw=0, cab="#c8352f", trailer="#d8dde4", name="a_rig2", lights_on=False)
mover(rig2["root"], -60.0, LA[0], VT, A)
for k in range(8):     # cars at 70 in the left lane, passing the trucks
    ob = pickup(A, yaw=0, col=CARS[k], name=f"a_car{k}", lights_on=False, beams=False)
    mover(ob["root"], -210.0 - k * 38.0, LA[1], VC, A)
for k in range(6):     # eastbound traffic
    ob = pickup(A, yaw=180, col=CARS[(k + 3) % 8], name=f"a_eb{k}", lights_on=False, beams=False)
    mover(ob["root"], 200.0 + k * 50.0, 16 + [-1.85, 1.85][k % 2], -VC, A)
wel = board(A + V((-100.0, -7.6, 0)), 4.2, 1.6, ["WELCOME TO", "CALIFORNIA"], yaw=-90, bg="#1d4f9a", fg="#f2c230", emit=0.5, post=2.2, name="a_wel")
SG = A + V((-20.0, -7.4, 0))
big, small = speed_sign(SG, "a_sg")
glow = board(SG + V((0.06, 0, 0)), 2.2, 1.5, [" "], yaw=-90, bg="#f2c230", emit=2.2, depth=0.01, post=1.22, name="a_glow")   # halo behind the 55
vis(glow, [(W("under") - 0.05, L(3)), (L(11) + 0.6, DUR + 1)])
any_hw = board(A + V((60.0, -8.6, 0)), 4.0, 1.4, ["55 ON ANY HIGHWAY", "IN THE STATE"], yaw=-90, bg="#3a2a06", fg="#f2c230", emit=1.2, post=1.8, name="a_any")
pop(any_hw, W("highway") - 0.1)
ax3 = board(V((dx(W("Same")) + 18, A.y - 8.8, 0)), 3.6, 1.2, ["3+ AXLES = 55", "TRAILER OR NOT"], yaw=-90, bg="#3a2a06", fg="#f2c230", emit=1.2, post=1.8, name="a_ax3")
pop(ax3, W("axles") - 0.1)
sun(A + V((0, 0, 40)), energy=3.0, rot=(-38, 8, 250), col=(1.0, 0.88, 0.7), name="a_sun")
light("AREA", A + V((0, -60, 30)), 7000, col=(0.85, 0.9, 1.0), size=100, rot=(50, 0, 0), name="a_fill")

# ============================================================== E: inside Ray's cab (faces +X; driver door +Y; cars pass on his left)
E = V((1000, 0, 0))
desert(E, seed=9, size=(800, 500))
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
spd = board(E + V((0.72, 0.0, 1.0 + Z)), 0.34, 0.16, ["55 MPH"], yaw=0, bg="#0b1a10", fg="#5ff07a", emit=1.6, depth=0.02, name="e_spd")
spd.rotation_euler = (math.radians(-30), 0, math.radians(-90))
ray = Person("ray", at=E + V((-0.2, 0.0, Z)), yaw=90, **RAY)
ray.pose(0, "hold2"); ray.expr(0, "neutral")
ray.look(L(1), yaw=-60, dur=0.3); ray.expr(W("big") - 0.1, "smug")
ray.look(L(5), yaw=60, dur=0.3); ray.expr(W("blow") - 0.1, "worried"); ray.look(W("sits") - 0.1, yaw=-50, dur=0.3); ray.expr(W("sits"), "determined")
for k in range(9):     # cars passing on the left at the speed difference (70 vs 55)
    ob = pickup(E, yaw=0, col=CARS[k % 8], name=f"e_car{k}", lights_on=False, beams=False)
    mover(ob["root"], -60.0 - k * 22.0, -1.85 + LE[1], VC - VT, E)
light("AREA", E + V((0.2, -2.4, 2.0 + Z)), 70, col=(1.0, 0.95, 0.9), size=2.5, rot=(70, 0, 0), name="e_key")
light("AREA", E + V((0.2, 0, 2.2 + Z)), 35, col=(0.9, 0.95, 1.0), size=2.0, name="e_top")
sun(E + V((0, 0, 40)), energy=3.0, rot=(-38, 8, 250), col=(1.0, 0.88, 0.7), name="e_sun")

# ============================================================== B: a CHP stop on the shoulder (15 over)
B = V((0, 1000, 0))
desert(B, seed=21, size=(900, 500))
LB = freeway(B, 2, name="b_fw")
box((900, 3.4, 0.02), B + V((0, -5.9, 0)), M("#55585d", rough=0.85), bevel=0.0, name="b_shoulder")
BR = B + V((0, -6.0, 0))
semi(BR, yaw=0, cab="#2f8a52", trailer="#eeeee8", name="b_rig", lights_on=False)
cop = police_car(BR + V((-22.0, 0, 0)), yaw=0, name="b_cop")
for j, m in enumerate((cop["blue"], cop["red"])):
    t = 0.0; on = j == 0
    while t < DUR + 0.5: kmat(m, t, 9.0 if on else 0.3); kmat(m, t + 0.28, 9.0 if on else 0.3); on = not on; t += 0.3
trooper = folk("b_trooper", BR + V((4.5, -2.6, 0)), 70, 5, live=False, outfit="#c8a060", hat="cap", hat_color="#5a4a2a", hair_style="short")
trooper.pose(L(6), "point", side=1); trooper.expr(L(6), "stare"); trooper.say(W("Fifteen") - 0.1, L(7))
drv = folk("b_drv", BR + V((5.6, -1.4, 0)), -110, 2, live=False)
drv.expr(W("serious") - 0.1, "shocked"); drv.pose(W("serious"), "facepalm", side=-1)
for k in range(6):
    ob = pickup(B, yaw=0, col=CARS[(k + 2) % 8], name=f"b_car{k}", lights_on=False, beams=False)
    mover(ob["root"], -120.0 - k * 40.0, LB[1 if k % 2 else 0], VC, B)
over = board(BR + V((-7.0, -3.4, 0)), 3.4, 1.2, ["70 IN A 55", "= 15 OVER"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.3, post=1.6, name="b_over")
pop(over, W("Fifteen") - 0.1)
ser = board(BR + V((10.0, -3.4, 0)), 3.6, 1.2, ["SERIOUS VIOLATION", "ON YOUR CDL"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.3, post=1.6, name="b_ser")
pop(ser, W("serious") - 0.1)
sun(B + V((0, 0, 40)), energy=3.0, rot=(-40, 8, 230), col=(1.0, 0.88, 0.7), name="b_sun")
light("AREA", B + V((0, -50, 25)), 6000, col=(0.85, 0.9, 1.0), size=90, rot=(50, 0, 0), name="b_fill")

# ============================================================== C: parked at the yard (60 days)
C = V((1000, 1000, 0))
ground(C, (600, 400), M("#9a968c", rough=0.85), name="c_ground")
warehouse(C + V((0, 30, 0)), w=60, d=18, h=9, col="#b07a50", doors=6, sign="DESERT FREIGHT", name="c_wh")
for k in range(4): semi(C + V((-20 + k * 11, 12.0, 0)), yaw=90, cab=["#2f8a52", "#c8352f", "#1d4f9a", "#f2c230"][k], trailer="#eeeee8", name=f"c_rig{k}", lights_on=False)
for k in range(8): palm(C + V((-40 + k * 11, 26, 0)), h=10 + (k % 3))
for k in range(6): mesa(C + V((-300 + k * 120, 220, 0)), w=110, d=50, h=30, seed=k)
cal = board(C + V((0.0, -2.0, 0)), 5.4, 3.6, [" "], yaw=0, bg="#f4f4f0", emit=0.3, post=0.6, name="c_cal")
calt = board(C + V((0.0, -2.12, 0)), 5.4, 0.7, ["60 DAYS OFF THE ROAD"], yaw=0, bg="#c8352f", fg="#ffffff", emit=1.2, depth=0.02, post=3.55, name="c_calt")
XS = []
t0x, t1x = W("Two") + 0.1, L(8) - 0.2
for i in range(60):
    cxx = C.x - 2.4 + (i % 10) * 0.53; czz = 0.6 + 3.0 - 0.45 - (i // 10) * 0.5
    sq = box((0.44, 0.03, 0.4), V((cxx, C.y - 2.16, czz)), M("#e8e6e0", rough=0.7), bevel=0.0, name="c_sq", origin="center")
    xm = box((0.38, 0.035, 0.34), V((cxx, C.y - 2.19, czz)), emit_mat("c_x", (0.95, 0.15, 0.1), 2.0), bevel=0.0, name="c_xm", origin="center")
    vis(xm, [(t0x + (t1x - t0x) * i / 60, DUR + 1)], kids=False)
ex = folk("c_drv", C + V((-4.2, -3.6, 0)), 30, 2, live=False)
ex.expr(L(7), "sad"); ex.pose(W("sixty") - 0.1, "shrug")
for k, (x, y, yw) in enumerate([(-14, 4, 40), (-11, 5, -30), (10, 4.5, 200), (14, 3, 160), (6, 18, 180), (-8, 18, 170)]): folk(f"c_w{k}", C + V((x, y, 0)), yw, k + 30)
sun(C + V((0, 0, 40)), energy=3.0, rot=(-40, 8, 210), col=(1.0, 0.88, 0.7), name="c_sun")
light("AREA", C + V((0, -30, 20)), 4500, col=(0.9, 0.92, 1.0), size=60, rot=(55, 0, 0), name="c_fill")

# ============================================================== D: a 4-lane metro freeway (right lane, next lane over, pass and come back)
D = V((2000, 0, 0))
ground(D, (1200, 500), M("#b8ad94", rough=0.9), name="d_ground")
LD = freeway(D, 4, name="d_fw")                     # LD[0] lane 1 (right) .. LD[3]
freeway(D + V((0, 22, 0)), 4, name="d_fw2")
box((1200, 0.8, 0.9), D + V((0, 11.0, 0)), M("#c9c3b6", rough=0.7), bevel=0.05, name="d_barrier")
for sy in (-1,): box((1200, 0.5, 1.6), D + V((0, -11.5, 0)), M("#c9b89a", rough=0.8), bevel=0.05, name="d_wall")
r = random.Random(5)
for k in range(40): palm(D + V((-400 + k * 20, -14.0, 0)), h=r.uniform(10, 15), name="d_palm")
for k in range(24): box((16, 14, r.uniform(25, 70)), D + V((-300 + k * 26, r.choice([60, 75, 90]), 0)), M(r.choice(["#a9b4c2", "#c9c3b6", "#8a9aae", "#d8cfc0"]), rough=0.5), bevel=0.2, name="d_tower")
for k in range(30): box((12, 10, r.uniform(6, 10)), D + V((-360 + k * 24, -28, 0)), M(r.choice(["#e8d8b0", "#f2e6c8", "#e6b4a4", "#f4f0e6"]), rough=0.7), bevel=0.1, name="d_house")
VD = 16.0
T8 = L(8) - 1.0
TP = L(10) - 0.1                                   # Ray starts moving one lane left
def rdx(t): return D.x - 60.0 + VD * (t - T8)
RL = [LD[0], LD[1]]
drig = semi(D, yaw=0, cab=CABCOL, trailer="#eeeee8", name="d_rig", lights_on=False)
dk = drig["root"]
T_IN, T_OUT = TP + 1.0, TP + 2.4                   # in lane 2 by T_IN, back to lane 1 from T_OUT
key(dk, -1, loc=V((rdx(-1), D.y + RL[0], 0))); key(dk, TP, loc=V((rdx(TP), D.y + RL[0], 0)))
key(dk, T_IN, loc=V((rdx(T_IN), D.y + RL[1], 0))); key(dk, T_OUT, loc=V((rdx(T_OUT), D.y + RL[1], 0)))
key(dk, T_OUT + 1.0, loc=V((rdx(T_OUT + 1.0), D.y + RL[0], 0))); key(dk, DUR + 1, loc=V((rdx(DUR + 1), D.y + RL[0], 0)))
lin(dk)
VS = 4.0     # a slow farm truck in lane 1 that Ray passes: its rear is 12 m ahead of Ray's cab front when he moves over
xs_at_TP = rdx(TP) + 6.2 + 12.0 + 3.0
slow = old_truck(D, yaw=0, col="#2f5d4a", name="d_slow", bed=True)
key(slow, -1, loc=V((xs_at_TP + VS * (-1 - TP), D.y + RL[0], 0))); key(slow, DUR + 1, loc=V((xs_at_TP + VS * (DUR + 1 - TP), D.y + RL[0], 0))); lin(slow)
d2 = semi(D, yaw=0, cab="#e06a2a", trailer="#d8dde4", name="d_rig2", lights_on=False)       # another rig in lane 2, well ahead and faster
key(d2["root"], -1, loc=V((rdx(-1) + 90.0, D.y + RL[1], 0))); key(d2["root"], DUR + 1, loc=V((rdx(DUR + 1) + 90.0 + 4.0 * (DUR + 2), D.y + RL[1], 0))); lin(d2["root"])
for k in range(10):     # cars in lanes 3 and 4
    ob = pickup(D, yaw=0, col=CARS[k % 8], name=f"d_car{k}", lights_on=False, beams=False)
    key(ob["root"], -1, loc=V((rdx(-1) - 80 + k * 30, D.y + LD[2 + k % 2], 0))); key(ob["root"], DUR + 1, loc=V((rdx(-1) - 80 + k * 30 + 21 * (DUR + 2), D.y + LD[2 + k % 2], 0))); lin(ob["root"])
gx = rdx(L(8)) + 70.0
gantry = vms_gantry(D + V((gx - D.x, 0, 0)), span=16.0, lines=("TRUCKS", "RIGHT LANE"), yaw=-90, name="d_vms", lit=True)
b9 = board(V((rdx(L(9)) + 32.0, D.y - 9.6, 0)), 3.8, 1.3, ["4+ LANES?", "NEXT LANE OK"], yaw=-90, bg="#0f2a14", fg="#5ff07a", emit=1.3, post=1.8, name="d_b9")
pop(b9, W("four") - 0.1)
b10 = board(V((rdx(L(10)) + 46.0, D.y - 9.6, 0)), 3.8, 1.3, ["PASS ONE LANE LEFT", "THEN COME BACK"], yaw=-90, bg="#0f2a14", fg="#5ff07a", emit=1.3, post=1.8, name="d_b10")
pop(b10, W("pass", 2) - 0.1)
sun(D + V((0, 0, 40)), energy=3.0, rot=(-42, 8, 240), col=(1.0, 0.9, 0.75), name="d_sun")
light("AREA", D + V((0, -60, 30)), 7000, col=(0.85, 0.9, 1.0), size=100, rot=(50, 0, 0), name="d_fill")

# ============================================================== cameras (explicit points; outside every vehicle and sign)
def cabpt(t, dx_=0.0, dy=0.0, dz=0.0): return V((rx(t) + dx_, A.y + LA[0] + dy, dz))
# 0 hook: drop out of the sky past the WELCOME sign onto Ray's rig rolling west at 55, cars streaming past
fly(0.0, L(1), [cabpt(0.0, -40, -30, 24), cabpt(1.8, -20, -13, 7), cabpt(L(1), -10, -8.5, 3.4)],
    [cabpt(0.0, 6, 0, 2), cabpt(1.8, 10, 0, 2.2), cabpt(L(1), 16, -2, 2.4)], lens=[18, 20, 22], ease="glide", energy=0)
# 1a Ray in the cab
fly(L(1), W("The", 1, L(1)) - 0.05, [E + V((-0.7, -2.4, 1.7 + Z)), E + V((-0.4, -2.5, 1.7 + Z)), E + V((-0.1, -2.4, 1.7 + Z))],
    [E + V((0.6, 0.3, 1.55 + Z)), E + V((0.5, 0.2, 1.5 + Z)), E + V((0.4, 0.1, 1.45 + Z))], lens=[16, 16, 17], into="cut", energy=0)
# 1b the big sign coming up: from behind the cab, over the hood
fly(W("The", 1, L(1)) - 0.05, L(2), [cabpt(W("big"), -4, -4.2, 4.5), cabpt(L(2) - 0.3, 2, -4.6, 4.2), cabpt(L(2), 6, -4.8, 4.0)],
    [SG + V((0, 0, 4.2)), SG + V((0, 0, 4.0)), SG + V((0, 0, 3.8))], lens=[24, 26, 28], into="cut", energy=0)
# 2 look under it: a push onto the TRUCKS 55 plate, standing on the shoulder
fly(L(2), L(3), [SG + V((-14.0, -3.0, 3.2)), SG + V((-9.0, -2.2, 2.4)), SG + V((-6.0, -1.6, 2.1))],
    [SG + V((0, 0, 3.6)), SG + V((0, 0, 2.2)), SG + V((0, 0, 1.95))], lens=[22, 26, 30], into="cut", energy=0)
# 3 every truck tractor: a long tracking pass alongside Ray and the red rig ahead, to the ANY HIGHWAY board
_t = [L(3) + k * (L(4) - L(3)) / 4 for k in range(5)]
fly(L(3), L(4), [cabpt(tt, -8 + 2 * i, -10.0, 3.0) for i, tt in enumerate(_t)], [cabpt(tt, 10 + 3 * i, 0, 2.0) for i, tt in enumerate(_t)], lens=18, into="cut", energy=0)
# 4 three-axle dump truck, no trailer
_t = [L(4) + k * (L(5) - L(4)) / 3 for k in range(4)]
fly(L(4), L(5), [V((dx(tt) - 4 + 2 * i, A.y + LA[0] - 13.0, 3.0)) for i, tt in enumerate(_t)], [V((dx(tt) + 1.5 + i, A.y + LA[0], 1.8)) for i, tt in enumerate(_t)], lens=20, into="cut", energy=0)
# 5 cars blow past: in the cab, the window behind Ray
fly(L(5), L(6), [E + V((-0.6, -2.4, 1.8 + Z)), E + V((-0.3, -2.45, 1.8 + Z)), E + V((0.0, -2.4, 1.75 + Z))],
    [E + V((0.0, 1.4, 1.6 + Z)), E + V((0.2, 1.4, 1.55 + Z)), E + V((0.4, 1.3, 1.5 + Z))], lens=[16, 16, 17], into="cut", energy=0)
# 6 the CHP stop: low on the shoulder side, swing past the trooper to the 15 OVER board
fly(L(6), L(7), [BR + V((-7.0, -12.5, 2.2)), BR + V((3.0, -12.5, 2.2)), BR + V((12.0, -12.5, 2.3))],
    [BR + V((-7.0, -3.4, 2.0)), BR + V((4.8, -2.4, 1.5)), BR + V((10.5, -3.4, 2.0))], lens=[20, 20, 20], into="cut", energy=0)
# 7 sixty days: the calendar fills with red Xs
fly(L(7), L(8), [C + V((-4.0, -12.0, 3.4)), C + V((-2.0, -10.5, 3.0)), C + V((0.0, -9.5, 2.8))],
    [C + V((0, -2.0, 2.4)), C + V((0, -2.0, 2.4)), C + V((0, -2.0, 2.4))], lens=[20, 22, 24], into="cut", energy=0)
# 8 lane rule: fly over the 4-lane freeway, Ray in lane 1 under the TRUCKS RIGHT LANE sign
def dpt(t, dx_=0.0, dy=0.0, dz=0.0): return V((rdx(t) + dx_, D.y + RL[0] + dy, dz))
fly(L(8), L(9), [dpt(L(8), -20, -18, 16), dpt(L(8) + 1.6, 0, -14, 10), dpt(L(9), 16, -10, 6)],
    [dpt(L(8), 8, 4, 0), dpt(L(8) + 1.6, 30, 3, 3), V((gx, D.y, 5.0))], lens=[20, 20, 22], into="cut", energy=0)
# 9 four or more lanes: high and wide over all four lanes, the orange rig in lane 2 ahead
fly(L(9), L(10), [dpt(L(9), -10, 7, 14), dpt(L(9) + 1.5, 6, 7, 13), dpt(L(10), 20, 6, 11)],
    [dpt(L(9), 18, 4, 0), dpt(L(9) + 1.5, 30, 4, 0), V((rdx(L(10)) + 46, D.y - 9.6, 2.2))], lens=[18, 18, 20], into="cut", energy=0)
# 10 pass and come back: a chase from behind and above as Ray moves over, passes the slow truck and returns
_t = [L(10) + k * (L(11) - L(10)) / 4 for k in range(5)]
fly(L(10), L(11), [V((rdx(tt) - 22, D.y + 6.0, 9.0)) for tt in _t], [V((rdx(tt) + 10, D.y + RL[0] + 1.5, 1.5)) for tt in _t], lens=20, into="cut", energy=0)
# 11 last dab: back at the sign pair, crane down from the big 70 to the small 55
fly(L(11), DUR, [SG + V((-12.0, -2.6, 5.0)), SG + V((-8.0, -2.0, 3.4)), SG + V((-5.5, -1.4, 2.1))],
    [SG + V((0, 0, 4.0)), SG + V((0, 0, 2.6)), SG + V((0, 0, 1.95))], lens=[24, 26, 30], into="cut", energy=0)
