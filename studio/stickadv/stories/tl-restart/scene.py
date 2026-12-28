# tl-restart: "The 34-Hour Restart" (TruLoader, Dec 28) -- 49 CFR 395.3(b)-(c): 60 h / 7 days or 70 h / 8 days on duty; any period may
# end with 34+ consecutive hours off duty. 395.2: waiting at a shipper, loading, inspecting, servicing (fueling) are on-duty time. Marco fictional. L2, Jett.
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
day_sky(top=(0.2, 0.42, 0.92), horizon=(0.78, 0.87, 1.0), warm=0.1, strength=1.0)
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


MARCO = dict(outfit="#c8352f", hair="#1b1410", hair_style="short", hat="cap", hat_color="#1d2a44", seed=1281, patches=("tag",), tag_text="MARCO")
CABCOL = "#1769ff"

# ============================================================== S: the hours studio (hook, the four duties, the restart, the cheat sheet)
S = V((0, 1000, 0))
ground(S, (300, 300), M("#1a2030", rough=0.6, spec=0.3), name="s_floor")
for k in range(14): box((0.6, 0.6, 3.5 + (k % 3)), S + V((-17 + k * 2.6, 9, 0)), M(["#1d4f9a", "#f2c230", "#eef2f7"][k % 3], rough=0.5, emit=0.25), bevel=0.05, name="s_pillar")
big = board(S + V((-3.2, 0, 2.2)), 3.4, 1.5, ["34 HOURS", "OFF"], yaw=0, bg="#111215", fg="#f2c230", emit=1.8, depth=0.06, post=1.4, name="s_34")
board(S + V((2.2, 0, 3.9)), 2.8, 0.5, ["YOUR WEEK"], yaw=0, bg="#1769ff", fg="#ffffff", emit=1.4, depth=0.03, post=2.6, name="s_wk")
counter(S + V((2.2, -0.05, 3.0)), ["0 HRS", "35 HRS", "70 HRS"], [-1, W("seventy") - 0.35, W("seventy")], w=2.8, h=1.1, t_end=L(1) + 0.5, name="s_70")
mk0 = mark(S + V((2.2, -0.3, 4.7)), ok=True, size=0.7, name="s_ok0"); vis(mk0, [(W("back"), L(1))]); pop(mk0, W("back"))
# the four duties that count
DU = S + V((10, 0, 0))
pp = pips(DU + V((0, -0.2, 4.4)), 4, [W("Waiting"), W("loading"), W("fueling"), W("inspecting")], gap=0.6, r=0.16)
for k, (wd, col) in enumerate([("WAITING", "#ffb03a"), ("LOADING", "#5fb0ff"), ("FUELING", "#ff6a5a"), ("INSPECTING", "#6ff07a")]):
    gx, gz = [(-1.05, 3.3), (1.05, 3.3), (-1.05, 2.3), (1.05, 2.3)][k]
    bd = board(DU + V((gx, -0.2, gz)), 2.0, 0.72, [wd], yaw=0, bg="#111215", fg=col, emit=1.6, depth=0.03, name=f"s_d{k}")
    w0 = W(["Waiting", "loading", "fueling", "inspecting"][k]); vis(bd, [(w0 - 0.1, L(6))]); pop(bd, w0 - 0.1)
od = board(DU + V((0, -0.2, 1.3)), 3.4, 0.75, ["= ON DUTY TIME"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.8, depth=0.03, name="s_od")
vis(od, [(W("All", 1, L(5)) - 0.1, L(6))]); pop(od, W("All", 1, L(5)) - 0.1)
# the restart: a counter ticks 0 -> 34, then the week bar refills
RS = S + V((-10, 0, 0))
ticks = [W("restart") + 0.1 + k * 0.35 for k in range(7)]
counter(RS + V((0, -0.2, 3.6)), ["0 HRS", "6 HRS", "12 HRS", "18 HRS", "24 HRS", "30 HRS", "34 HRS"], ticks, w=2.8, h=1.0, t_end=L(9), name="s_cnt")
rowb = board(RS + V((0, -0.2, 2.3)), 3.0, 0.7, ["OFF DUTY. IN A ROW."], yaw=0, bg="#0b2a14", fg="#6ff07a", emit=1.6, depth=0.03, name="s_row")
vis(rowb, [(W("row") - 0.2, L(9))])
counter(RS + V((0, -0.2, 1.2)), ["70 USED", "0 USED"], [L(8) - 0.1, W("zero", 1, L(8)) - 0.1], w=2.8, h=0.9, fg="#6ff07a", t_end=L(9), name="s_used")
mk1 = mark(RS + V((1.9, -0.3, 1.2)), ok=True, size=0.6, name="s_ok1"); vis(mk1, [(W("zero", 1, L(8)), L(9))]); pop(mk1, W("zero", 1, L(8)))
for k in range(7): light("SPOT", S + V((-12 + k * 4, -8, 8)), 420, col=(1.0, 0.96, 0.9), rot=(55, 0, (k - 3) * 6), name="s_spot")
light("AREA", S + V((0, -14, 6)), 1300, col=(0.85, 0.9, 1.0), size=26, rot=(70, 0, 0), name="s_fill")
for k, (x, y, yw) in enumerate([(-7, 6, 200), (6, 6.5, 160), (14, 6, 200), (-14, 6.4, 150)]): folk(f"s_w{k}", S + V((x, y, 0)), yw, k + 20)

# ============================================================== A: the highway, day seven (Marco's rig, the 67 clock in the cab)
A = V((0, 0, 0))
country(A, seed=7)
LA = freeway(A, 2, name="a_fw")
rig = semi(A, yaw=0, cab=CABCOL, trailer="#eeeee8", name="a_rig", lights_on=False)
RR = rig["root"]; Y0 = LA[0]
def RP(t, dx=0.0, dy=0.0, dz=0.0): return A + V((-60 + 16 * t + dx, Y0 + dy, dz))
t = -1.0
while t <= DUR + 1:
    key(RR, t, loc=RP(t)); t += 0.25
lin(RR)
for k, x in enumerate([-120, -10, 70]):
    car = hatchback(CARS[k + 1], f"a_car{k}"); drive(car, (lambda x: (lambda t: x + 19 * t))(x), A.y + LA[1])
board(A + V((60, -9.5, 0)), 3.4, 1.6, ["I-40 EAST", "AMARILLO 42"], yaw=-90, bg="#1d6b3a", fg="#ffffff", emit=0.3, post=3.2, name="a_sign")
sun(A + V((0, 0, 40)), energy=3.0, rot=(-48, 10, 210), name="a_sun")

# ============================================================== B: the shipper's dock (backed in, four hours waiting)
B = V((-1000, 0, 0))
ground(B, (260, 160), M("#6a6c70", rough=0.85), name="b_lot")
SP = 3.6
dock_face(B + V((0, 30, 0)), n=10, spacing=SP, h=10, col="#9aa0a8", lit=False, open_door=None, name="b_dock")
board(B + V((0, 29.6, 7.2)), 15, 1.4, ["LONE STAR FOODS"], bg="#7a1a1a", fg="#f4f4f0", emit=0.5, name="b_wsign")
for i in (0, 2, 6, 8):
    semi(B + V(((i - 4.5) * SP, 16.2, 0)), yaw=-90, cab=["#f2c230", "#2f8a52", "#e07a2e", "#7a4fd0"][i % 4], trailer="#e3e0d8", name=f"b_p{i}", lights_on=False)
brig = semi(B + V((-0.5 * SP, 16.2, 0)), yaw=-90, cab=CABCOL, trailer="#eeeee8", name="b_rig", lights_on=False)
BX = B + V((-0.5 * SP, 0, 0))
clk = counter(B + V((9, 29.4, 3.0)), ["0:00", "1:00", "2:00", "3:00", "4:00"], [-1] + [L(3) + 0.6 + k * 0.45 for k in range(4)], w=2.6, h=1.1, bg="#111215", fg="#ff6a5a", t_end=DUR + 1, name="b_clk")
board(B + V((9, 29.4, 4.2)), 2.6, 0.5, ["WAITING"], bg="#111215", fg="#f4f4f0", emit=1.2, depth=0.03, name="b_wl")
mx = mark(BX + V((2.6, 5.2, 3.6)), ok=False, size=0.8, name="b_x"); vis(mx, [(W("counts") - 0.1, L(5))]); pop(mx, W("counts") - 0.1)
out = board(BX + V((2.6, 5.2, 2.5)), 3.0, 0.8, ["0 HOURS LEFT"], bg="#3a0f14", fg="#ff6a5a", emit=2.0, depth=0.04, name="b_out")
vis(out, [(L(6) - 0.05, L(7))]); pop(out, L(6) - 0.05)
mB = Person("marcoB", at=BX + V((2.6, 4.0, 0)), yaw=0, **MARCO)
cup = cyl(0.05, 0.11, V((0, 0, 0)), M("#f4f4f0", rough=0.5), seg=14, name="b_cup"); mB.hold("R", cup, offset=(0, -0.05, 0.03))
mB.pose(0, "hold"); mB.expr(L(3), "worried"); mB.look(L(3) + 0.3, yaw=40, pitch=10, dur=0.3)
mB.pose(W("never"), "shrug"); mB.expr(W("counts"), "shocked"); mB.look(W("counts"), yaw=0, dur=0.2)
mB.pose(L(6), "facepalm"); mB.expr(L(6), "sad")
fk = forklift(B + V((10, 22, 0)), yaw=180, name="b_fork")
key(fk["root"], -1, loc=B + V((14, 22, 0))); key(fk["root"], DUR + 1, loc=B + V((-14, 22, 0))); lin(fk["root"])
for k, (x, y, yw) in enumerate([(3.5, 28.6, 200), (14, 28.6, 160), (-9, 28.6, 180), (-15, 10, 60), (16, 9, 220)]):
    folk(f"b_w{k}", B + V((x, y, 1.2 if y > 28 else 0)), yw, k + 40, hat="hardhat")
for k in range(5): cone(B + V((-20 + k * 2.4, 4, 0)), name="b_cone")
sun(B + V((0, 0, 40)), energy=3.0, rot=(-48, 10, 210), name="b_sun")

# ============================================================== D: the truck stop (the restart parks; the fuel-stop catch; the end)
D = V((1000, 1000, 0))
country(D, seed=31)
ground(D + V((0, 10, 0.02)), (120, 50), M("#5a5e64", rough=0.9), name="d_lot")
store(D + V((14, 26, 0)), w=18, d=10, h=4.6, sign="TRUCK STOP", col="#c8352f")
canopy(D + V((-30, 22, 0)), w=20, d=10, h=5.5, col="#1d4f9a")
for k in range(4): pump(D + V((-36 + k * 4, 22, 0)))
for k in range(3): semi(D + V((-4 + k * 0.3, 12 + k * 4.5, 0)), yaw=0, cab=["#c8352f", "#f2c230", "#2f8a52"][k], trailer="#d8dde4", name=f"d_q{k}", lights_on=False)
drig = semi(D + V((0, 7.5, 0)), yaw=0, cab=CABCOL, trailer="#eeeee8", name="d_rig", lights_on=False)
# the catch: a ghost rig pulls up to the pump, red X, the counter drops back to 0
grig = semi(D + V((-30, 18.5, 0)), yaw=0, cab="#5a6a7a", trailer="#cfd3da", name="d_ghost", lights_on=False)
fc = counter(D + V((-30, 15.8, 6.2)), ["21 HRS OFF", "0 HRS"], [L(10) - 0.1, W("again") - 0.1], w=3.4, h=1.0, fg="#ff6a5a", t_end=L(11), name="d_fc")
fx = mark(D + V((-27.6, 15.7, 4.9)), ok=False, size=0.9, name="d_x"); vis(fx, [(W("count", 1, L(10)) - 0.1, L(11))]); pop(fx, W("count", 1, L(10)) - 0.1)
for k in range(3): street_lamp(D + V((-20 + k * 16, 2, 0)), h=7.5, lit=False, name=f"d_lamp{k}")
for k, (x, y, yw) in enumerate([(12, 19.5, 200), (15, 19, 160), (-26, 25, 40), (20, 4, 150), (-34, 16, 80), (6, 20, 180)]): folk(f"d_w{k}", D + V((x, y, 0)), yw, k + 60)
cheat = cheat_card(D + V((6, -2.0, 1.6)), "34-HOUR RESTART", ["70 HOURS IN 8 DAYS", "WAITING + FUELING COUNT", "34 HOURS OFF IN A ROW", "BREAK IT = START OVER"], w=3.8, post=1.6, name="d_cheat")
vis(cheat, [(L(12) - 0.1, DUR + 1)]); pop(cheat, L(12) - 0.1, 0.3)
mD = Person("marcoD", at=D + V((4.2, 4.5, 0)), yaw=-30, **MARCO)
mD.hide(-1); mD.show(L(12) - 0.2); mD.pose(L(12), "raise"); mD.expr(L(12), "happy")
sun(D + V((0, 0, 40)), energy=2.4, rot=(-30, 8, 240), col=(1.0, 0.86, 0.66), name="d_sun")
light("AREA", D + V((0, -50, 25)), 2500, col=(1.0, 0.9, 0.8), size=100, rot=(50, 0, 0), name="d_fill")
# ============================================================== E: the cab (Marco: the 67 clock, later the TruLoader phone)
E = V((1000, 0, 0))
country(E, seed=9)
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
CL = E + V((0.78, -0.5, 1.3 + Z))
cv = counter(CL, ["64 OF 70", "65 OF 70", "66 OF 70", "67 OF 70", "3 HRS LEFT"], [-1, W("clock") , W("clock") + 0.35, W("sixty-seven") - 0.05, L(2) - 0.05], w=0.62, h=0.26, bg="#0b1a10", fg="#5ff07a", t_end=DUR + 1, name="e_cnt")
for b in cv: b.rotation_euler = (math.radians(-30), 0, math.radians(-90))
tomE = Person("marcoE", at=E + V((-0.2, 0.0, Z)), yaw=90, **MARCO)
tomE.pose(0, "hold2"); tomE.look(W("clock") - 0.1, yaw=-20, pitch=-14, dur=0.3); tomE.expr(L(2), "worried")
tomE.look(L(11) + 0.2, yaw=-30, pitch=-8, dur=0.3); tomE.expr(L(11), "happy")
HB = E + V((1.15, -0.62, 1.82 + Z))
pb = board(HB + V((0, 0, -0.2)), 1.4, 0.6, ["ONE SEARCH", "MULTIPLE", "LOAD BOARDS"], yaw=-90, bg="#0b1a3a", fg="#5fb0ff", emit=1.6, depth=0.02, name="e_plug")
vis(pb, [(W("One", 1, L(11)) - 0.1, DUR + 1)])
phE = phone(E + V((0.72, -0.42, 1.5 + Z)), screen="TruLoader", name="e_phone"); phE.rotation_euler = (0, 0, math.radians(-90)); phE.scale = (2.4, 2.4, 2.4)
vis(phE, [(L(11) - 0.5, DUR + 1)])
sun(E + V((0, 0, 40)), energy=1.8, rot=(-44, 8, 230), col=(0.92, 0.95, 1.0), name="e_sun2")
light("AREA", E + V((3.0, 0, 2.6)), 300, col=(0.9, 0.95, 1.0), size=2.5, rot=(0, -80, 0), name="e_fill2")

# ============================================================== cameras
# 0 hook: frame 1 already pushing past the 34 HOURS OFF sign, then the week bar fills to 70
fly(0.0, W("That's"), [S + V((-5.6, -6.2, 1.4)), S + V((-4.4, -5.4, 2.0)), S + V((-3.4, -4.9, 2.4))], [S + V((-3.4, 0, 2.6)), S + V((-3.3, 0, 2.8)), S + V((-3.2, 0, 2.9))], lens=[16, 17, 18], ease="glide", energy=0)
fly(W("That's"), L(1), [S + V((-1.0, -6.4, 2.2)), S + V((0.8, -6.6, 2.8)), S + V((2.2, -6.8, 3.2))], [S + V((1.0, 0, 2.4)), S + V((2.0, 0, 2.8)), S + V((2.2, 0, 3.2))], lens=[16, 16, 16], into="cut", energy=0)
# 1 day seven on I-40: fly alongside the rig, then the clock in the cab
fly(L(1), W("His"), [RP(L(1), -24, -16, 10), RP(L(1) + 0.8, -6, -12, 5), RP(W("His"), 8, -9, 2.6)], [RP(L(1), 2, 0, 1.5), RP(L(1) + 0.8, 2, 0, 1.8), RP(W("His"), 1, 0, 2.0)], lens=[18, 20, 22], into="cut", energy=0)
fly(W("His"), L(3), [E + V((-0.25, -0.95, 1.95 + Z)), E + V((-0.1, -0.85, 1.85 + Z)), E + V((0.05, -0.75, 1.78 + Z))], [CL, CL, CL], lens=[22, 22, 22], into="cut", energy=0)
# 3 the shipper: crane down onto the backed-in rig, then the waiting clock ticks
fly(L(3), W("wait") , [B + V((-14, -16, 14)), B + V((-8, -10, 8)), B + V((-2, -4, 4.0))], [B + V((-2, 16, 2)), B + V((0, 18, 2.4)), BX + V((2.6, 4.0, 1.4))], lens=[18, 18, 18], into="cut", energy=0)
fly(W("wait"), L(4), [B + V((8.0, 21.0, 2.6)), B + V((8.6, 22.4, 2.9)), B + V((9.0, 23.6, 3.1))], [B + V((9, 29.4, 3.4)), B + V((9, 29.4, 3.5)), B + V((9, 29.4, 3.6))], lens=[18, 20, 22], into="cut", energy=0)
# 4 he never moved the truck: Marco shrugs, the red X pops
fly(L(4), L(5), [BX + V((5.0, -1.4, 1.9)), BX + V((4.2, -1.8, 2.2)), BX + V((3.2, -2.2, 2.6))], [BX + V((2.6, 4.0, 1.5)), BX + V((2.6, 4.2, 2.0)), BX + V((2.6, 4.6, 2.6))], lens=[18, 18, 18], into="cut", energy=0)
# 5 the four duties pop in (the pips fill), then ON DUTY TIME
fly(L(5), W("All", 1, L(5)), [DU + V((-2.0, -6.0, 2.6)), DU + V((-0.6, -6.4, 3.0)), DU + V((0.8, -6.8, 3.2))], [DU + V((-0.4, 0, 3.0)), DU + V((0, 0, 3.1)), DU + V((0.3, 0, 3.2))], lens=[16, 16, 16], into="cut", energy=0)
fly(W("All", 1, L(5)), L(6), [DU + V((1.8, -6.6, 1.6)), DU + V((0.8, -6.8, 2.0)), DU + V((-0.2, -7.0, 2.4))], [DU + V((0, 0, 2.0)), DU + V((0, 0, 2.2)), DU + V((0, 0, 2.4))], lens=[16, 16, 16], into="cut", energy=0)
# 6 pattern interrupt: out of hours, low push on the facepalm + 0 HOURS LEFT
fly(L(6), L(7), [BX + V((1.4, -0.6, 1.0)), BX + V((1.8, 0.6, 1.3)), BX + V((2.0, 1.4, 1.6))], [BX + V((2.6, 4.6, 2.2)), BX + V((2.6, 4.8, 2.3)), BX + V((2.6, 5.0, 2.4))], lens=[16, 16, 16], into="cut", energy=0)
# 7 the restart: the counter ticks to 34
fly(L(7), L(8), [RS + V((-2.6, -6.4, 2.4)), RS + V((-1.2, -6.2, 2.9)), RS + V((0.0, -6.0, 3.2))], [RS + V((0, 0, 2.8)), RS + V((0, 0, 3.0)), RS + V((0, 0, 3.1))], lens=[16, 16, 16], into="cut", energy=0)
# 8 the seventy refills from zero
fly(L(8), L(9), [RS + V((2.4, -5.0, 1.0)), RS + V((1.4, -5.4, 1.6)), RS + V((0.4, -5.8, 2.2))], [RS + V((0, 0, 1.2)), RS + V((0, 0, 1.6)), RS + V((0, 0, 2.2))], lens=[16, 16, 16], into="cut", energy=0)
# 9 it has to be all 34: fly across the truck stop to the parked rig
fly(L(9), L(10), [D + V((-24, -24, 12)), D + V((-12, -18, 7)), D + V((-2, -12, 3.4))], [D + V((-6, 10, 2)), D + V((-2, 8, 2)), D + V((2, 7.5, 2.0))], lens=[18, 18, 20], into="cut", energy=0)
# 10 one fuel stop: the rig at the pump, the counter falls to 0, red X
fly(L(10), L(11), [D + V((-37, 5, 3.0)), D + V((-34, 6, 4.0)), D + V((-31, 7, 4.8))], [D + V((-30, 17, 4.0)), D + V((-29.5, 16, 5.2)), D + V((-29, 15.8, 5.6))], lens=[16, 16, 16], into="cut", energy=0)
# 11 the plug: phone on the dash, then the board
fly(L(11), L(12), [E + V((0.2, -0.95, 1.6 + Z)), E + V((0.1, -0.8, 1.75 + Z)), E + V((-0.65, -0.62, 1.95 + Z))], [E + V((0.72, -0.42, 1.5 + Z)), E + V((0.8, -0.5, 1.6 + Z)), HB + V((0, 0, -0.15))], lens=[18, 16, 13], into="cut", energy=0)
# 12 the cheat sheet in front of the parked rig (held, slow push)
fly(L(12), DUR, [D + V((6, -8.2, 2.4)), D + V((6, -7.6, 2.5)), D + V((6, -7.1, 2.6))], [D + V((6, -2.0, 2.5)), D + V((6, -2.0, 2.5)), D + V((6, -2.0, 2.5))], lens=[20, 20, 20], into="cut", energy=0)
