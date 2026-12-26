# tl-belt: "Their Belt, Your Violation" (TruLoader, Dec 25) -- 49 CFR 392.16: driver belted; since 2016 every other occupant
# in a belted seat too (property CMVs); "no driver shall operate"; carrier can't require or permit. Lena + brother fictional. L0, Jett.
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

LENA = dict(outfit="#7a4fd0", hair="#7a4a2a", hair_style="ponytail", hat="cap", hat_color="#f2c230", seed=914, patches=("tag",), tag_text="LENA")
BRO = dict(outfit="#2f8a52", hair="#1b1410", hair_style="spiky", hat=None, seed=915, patches=())
CABCOL = "#e06a2a"; CARS = ["#f4f4f0", "#c8352f", "#2f5d8a", "#f2c230", "#1b1d22", "#8a8f96", "#2f8a52", "#7a4fd0"]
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

# ============================================================== A: Lena's street in the morning (victorians, rig at the curb)
A = V((0, 0, 0))
ground(A, (600, 400), M("#6f9a44", rough=0.95), name="a_ground")
road(A, length=300, width=9.0, axis="x", name="a_road")
sidewalk(A + V((0, 7.2, 0)), 300, width=3.2, axis="x", name="a_walk")
sidewalk(A + V((0, -7.2, 0)), 300, width=3.2, axis="x", name="a_walk2")
cols = ["#5e8fa8", "#e8b4a4", "#f2d27a", "#9ac8a0", "#c8a0d8", "#f4efe2", "#e06a5a", "#7aa8c8"]
for k in range(8):
    victorian(A + V((-42 + k * 9.0, 10.0, 0)), body=cols[k], accent=cols[(k + 3) % 8], name=f"a_v{k}")
    row_house(A + V((-42 + k * 7.0, -20.0, 0)), col=cols[(k + 2) % 8], yaw=180, name=f"a_rh{k}", seed=k)
for k in range(9): tree(A + V((-40 + k * 10, 6.6, 0)), h=6 + k % 3, name="a_tree")
for k in range(6): street_lamp(A + V((-36 + k * 15, -6.6, 0)), yaw=90, name=f"a_lamp{k}")
for k in range(4): mailbox(A + V((-30 + k * 18, 6.2, 0)))
LR = A + V((0.0, -2.3, 0))
rig = semi(LR, yaw=0, cab=CABCOL, trailer="#eeeee8", name="a_rig", lights_on=False)
for k in range(5):
    ob = pickup(A, yaw=0, col=CARS[k], name=f"a_pk{k}", lights_on=False, beams=False)
    key(ob["root"], -1, loc=A + V((-40 + k * 18 if k != 2 else 30, 2.3, 0)), rot=(0, 0, 180))
lena_a = Person("lena_a", at=LR + V((5.0, -3.4, 0)), yaw=30, **LENA)
bro_a = Person("bro_a", at=LR + V((7.0, -4.6, 0)), yaw=150, **BRO)
lena_a.pose(W("Meet"), "wave", side=1); lena_a.expr(L(1), "happy"); lena_a.say(L(1), L(2))
bro_a.expr(L(1), "smug"); bro_a.pose(W("Denver") - 0.2, "shrug")
bag = box((0.35, 0.22, 0.5), LR + V((7.3, -4.4, 0.0)), M("#c8352f", rough=0.7), bevel=0.06, name="a_bag")
dz = dog(A + V((9.5, -5.2, 0)), yaw=180, name="a_dog")
for k, (x, y, yw) in enumerate([(-14, 7, 40), (-11, 7.5, -30), (16, 7, 200), (19, -7, 160), (-20, -7, 10), (24, 7.2, 170)]): folk(f"a_w{k}", A + V((x, y, 0)), yw, k + 30)
sun(A + V((0, 0, 40)), energy=3.0, rot=(-34, 8, 200), col=(1.0, 0.9, 0.78), name="a_sun")
light("AREA", A + V((0, -50, 25)), 6000, col=(0.85, 0.9, 1.0), size=90, rot=(50, 0, 0), name="a_fill")

# ============================================================== E: the cab, driver + passenger (faces +X; driver at y 0, passenger at y -1.25)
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

BELT = M("#2a2c30", rough=0.6)
lena = Person("lena", at=E + V((-0.2, 0.0, Z)), yaw=90, **LENA)
bro = Person("bro", at=E + V((-0.2, -1.25, Z)), yaw=90, **BRO)
lena.pose(0, "hold2"); lena.expr(L(2), "determined")
lb = box((0.08, 0.5, 0.035), E + V((0.16, 0.0, 1.0 + Z)), M("#3a5fd0", rough=0.5), bevel=0.0, name="e_lbelt", origin="center", rot=(55, 0, 0))
bb = box((0.08, 0.5, 0.035), E + V((0.16, -1.25, 1.0 + Z)), M("#c8352f", rough=0.5), bevel=0.0, name="e_bbelt", origin="center", rot=(-55, 0, 0))
key(bb, -1, scale=(1, 0.01, 1)); key(bb, W("clicks") - 0.02, scale=(1, 0.01, 1)); key(bb, W("clicks") + 0.25, scale=(1, 1, 1))
lena.look(L(6), yaw=-55, dur=0.3); lena.pose(W("points") - 0.2, "point", side=-1); lena.expr(W("waits"), "stare")
bro.expr(L(4), "neutral"); bro.expr(W("rolls"), "smug"); bro.look(W("rolls"), yaw=30, dur=0.3); bro.expr(W("clicks"), "happy"); bro.look(W("clicks"), yaw=0, dur=0.3)
lena.look(L(10), yaw=-55, dur=0.3); lena.expr(L(10), "happy")
bro.look(L(10), yaw=55, dur=0.3); bro.pose(L(10) + 0.3, "wave", side=1)
HB = E + V((1.15, -0.62, 1.82 + Z))
def hdr_board(lines, t0, t1, bg="#111215", fg="#f2c230", name="e_hb"):
    b = board(HB, 1.7, 0.4, lines, yaw=-90, bg=bg, fg=fg, emit=1.6, depth=0.02, name=name); vis(b, [(t0, t1)]); return b
hdr_board(["DRIVER: BUCKLED"], L(2), L(4), name="e_hb1")
hdr_board(["2016: EVERY", "PASSENGER TOO"], L(4), L(6), name="e_hb2")
hdr_board(["\"NO DRIVER", "SHALL OPERATE\""], L(6), L(7), bg="#3a0f14", fg="#ff6a5a", name="e_hb3")
hdr_board(["LOOK RIGHT"], L(10), L(11), bg="#0f2a14", fg="#5ff07a", name="e_hb4")
sun(E + V((0, 0, 40)), energy=3.0, rot=(-34, 8, 230), col=(1.0, 0.9, 0.78), name="e_sun2")

# ============================================================== D: the carrier's dispatch office
D = V((0, 1000, 0))
ground(D, (300, 300), M("#8a8478", rough=0.85), name="d_ground")
WALL = M("#cfd8e0", rough=0.8)
box((16, 12, 0.06), D, M("#5a5e66", rough=0.7), bevel=0.0, name="d_floor")
box((16, 0.2, 4.2), D + V((0, 5.0, 0)), WALL, bevel=0.0, name="d_back")
for sx in (-1, 1): box((0.2, 12, 4.2), D + V((sx * 8.0, 0, 0)), WALL, bevel=0.0, name="d_side")
for k in range(3):
    board(D + V((-5.0 + k * 3.4, 4.85, 2.0)), 3.0, 1.4, [["LOADS", "DRIVERS", "ETA"][k]], yaw=0, bg="#0b1a2a", fg="#5fb0ff", emit=1.2, depth=0.04, name=f"d_scr{k}")
for k in range(4):
    desk(D + V((-5.4 + k * 3.6, 1.8, 0)), w=2.4, d=0.9, col="#c9c3b6")
    box((0.6, 0.05, 0.4), D + V((-5.4 + k * 3.6, 2.1, 0.8)), M("#1b1d22", rough=0.4), bevel=0.01, name="d_mon")
    folk(f"d_dsp{k}", D + V((-5.4 + k * 3.6, 2.7, 0)), 180, k + 60, outfit=["#3f5f8a", "#c8352f", "#2f8a52", "#f2c230"][k], hat=None)
co = board(D + V((0, 4.8, 3.65)), 6.0, 0.9, ["THE CARRIER CAN'T REQUIRE", "OR ALLOW IT EITHER"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.4, depth=0.04, name="d_co")
vis(co, [(W("hook") - 0.1, DUR + 1)])
boss = folk("d_boss", D + V((1.5, -0.6, 0)), 200, 9, live=False, outfit="#1d2a44", hat=None)
boss.say(L(9), L(10)); boss.pose(W("hook"), "point", side=1); boss.expr(W("require"), "stare")
light("AREA", D + V((0, 0, 4.0)), 400, col=(1.0, 0.96, 0.9), size=8, name="d_top")
light("AREA", D + V((0, -9, 3.0)), 900, col=(0.95, 0.95, 1.0), size=8, rot=(75, 0, 0), name="d_fill")

# ============================================================== F: the on-ramp, the rig rolling out
F = V((1000, 1000, 0))
country(F, seed=21, size=(900, 500))
LF = freeway(F, 2, name="f_fw")
freeway(F + V((0, 16, 0)), 2, name="f_fw2")
box((300, 4.0, 0.04), F + V((-150, -7.0, 0)), ASPH, bevel=0.0, name="f_ramp")
VF = 9.0
TF = L(11)
def fx(t): return F.x - 40 + VF * (t - TF + 2.0)
frig = semi(F, yaw=0, cab=CABCOL, trailer="#eeeee8", name="f_rig", lights_on=False)
key(frig["root"], -1, loc=V((fx(-1), F.y + LF[0], 0))); key(frig["root"], DUR + 1, loc=V((fx(DUR + 1), F.y + LF[0], 0))); lin(frig["root"])
for k in range(8):
    ob = pickup(F, yaw=0, col=CARS[k], name=f"f_c{k}", lights_on=False, beams=False)
    mover(ob["root"], -200.0 - k * 40.0, LF[1], VF * 1.4, F)
sun(F + V((0, 0, 40)), energy=3.0, rot=(-34, 8, 220), col=(1.0, 0.9, 0.78), name="f_sun")
light("AREA", F + V((0, -60, 30)), 7000, col=(0.85, 0.9, 1.0), size=100, rot=(50, 0, 0), name="f_fill")

# ============================================================== cameras
# 0 hook: inside the cab over the dash: Lena belted, her brother not
fly(0.0, L(1), [E + V((1.05, -0.62, 1.9 + Z)), E + V((1.0, -0.62, 1.8 + Z)), E + V((0.95, -0.7, 1.75 + Z))], [E + V((-0.2, -0.7, 1.35 + Z)), E + V((-0.2, -0.9, 1.3 + Z)), E + V((-0.2, -1.15, 1.3 + Z))], lens=[14, 15, 16], ease="glide", energy=0)
# 1 Lena's street
fly(L(1), L(2), [LR + V((-6, -16, 6)), LR + V((0, -14, 3.6)), LR + V((3, -12, 2.4))], [LR + V((2, 0, 2.5)), LR + V((5.5, -3.6, 1.6)), LR + V((6.0, -4.0, 1.4))], lens=[18, 20, 22], into="cut", energy=0)
# 2-3 the driver's rule: Lena buckled
fly(L(2), L(4), [E + V((1.0, 0.5, 1.8 + Z)), E + V((1.0, 0.3, 1.75 + Z)), E + V((0.95, 0.1, 1.7 + Z)), E + V((0.95, -0.2, 1.75 + Z))], [E + V((-0.2, 0.0, 1.35 + Z)), E + V((-0.2, 0.0, 1.35 + Z)), E + V((0.2, -0.3, 1.6 + Z)), E + V((1.15, -0.62, 1.82 + Z))], lens=[15, 15, 15, 15], into="cut", energy=0)
# 4-5 2016: every passenger
fly(L(4), L(6), [E + V((-0.6, -0.62, 2.0 + Z)), E + V((-0.55, -0.6, 1.95 + Z)), E + V((-0.5, -0.62, 1.95 + Z))], [E + V((1.15, -0.62, 1.82 + Z)), E + V((1.0, -0.7, 1.8 + Z)), E + V((0.5, -1.0, 1.4 + Z))], lens=[16, 16, 16], into="cut", energy=0)
# 6 the rule names the driver: push on Lena
fly(L(6), L(7), [E + V((0.95, -0.3, 1.85 + Z)), E + V((0.9, -0.25, 1.75 + Z)), E + V((0.85, -0.2, 1.7 + Z))], [E + V((1.15, -0.62, 1.82 + Z)), E + V((0.2, -0.1, 1.6 + Z)), E + V((-0.2, 0.0, 1.45 + Z))], lens=[15, 16, 17], into="cut", energy=0)
# 7-8 she points and waits; he clicks it in
fly(L(7), L(9), [E + V((0.95, -0.4, 1.8 + Z)), E + V((0.95, -0.6, 1.75 + Z)), E + V((0.95, -0.8, 1.7 + Z)), E + V((0.95, -1.0, 1.7 + Z))], [E + V((-0.2, -0.3, 1.35 + Z)), E + V((-0.2, -0.6, 1.3 + Z)), E + V((-0.2, -1.0, 1.3 + Z)), E + V((-0.1, -1.25, 1.25 + Z))], lens=[15, 15, 16, 17], into="cut", energy=0)
# 9 the carrier's office
fly(L(9), L(10), [D + V((-3.0, -7.5, 2.4)), D + V((-1.0, -7.8, 2.4)), D + V((1.0, -7.5, 2.4))], [D + V((0, 3.0, 2.0)), D + V((0.3, 3.6, 2.8)), D + V((0.2, 4.6, 3.6))], lens=[16, 18, 22], into="cut", energy=0)
# 10 look right
fly(L(10), L(11), [E + V((1.0, 0.2, 1.75 + Z)), E + V((1.0, -0.2, 1.75 + Z)), E + V((1.0, -0.6, 1.75 + Z))], [E + V((-0.2, 0.0, 1.4 + Z)), E + V((-0.2, -0.6, 1.4 + Z)), E + V((-0.2, -1.25, 1.35 + Z))], lens=[14, 14, 15], into="cut", energy=0)
# 11 last line: the rig rolls up the on-ramp, crane up
fly(L(11), DUR, [V((fx(L(11)) - 10, F.y - 12, 3.0)), V((fx(L(11) + 0.8) - 2, F.y - 14, 7.0)), V((fx(DUR) + 6, F.y - 16, 12.0))], [V((fx(L(11)) + 3, F.y + LF[0], 2.0)), V((fx(L(11) + 0.8) + 3, F.y + LF[0], 2.0)), V((fx(DUR) + 4, F.y + LF[0], 2.0))], lens=[20, 20, 20], into="cut", energy=0)
