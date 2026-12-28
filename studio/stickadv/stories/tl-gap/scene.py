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



# ================================================================ tl-gap: realism preview (Dec 28). 65 mph, brakes 214 ft out, hits an EMPTY dead car.
from rk_real import *
SUN = (54, 0, 38)
realism(sky="day", sky_strength=0.75, sun_rot=SUN)
MARCO = dict(outfit="#c8352f", hair="#1b1410", hair_style="short", hat="cap", hat_color="#1d2a44", seed=1281, patches=())
CABCOL = "#1769ff"
TB, TI, V0, DEC = 3.3, 6.55, 29.0, 5.5          # brakes, impact, 65 mph in m/s, braking m/s2
XI = -6.45; D1 = V0 * (TI - TB) - 0.5 * DEC * (TI - TB) ** 2; V1 = V0 - DEC * (TI - TB); D2 = 8.5; TS = TI + V1 / D2
def PX(t):
    if t < TB: return XI - D1 - V0 * (TB - t)
    if t < TI: return XI - D1 + V0 * (t - TB) - 0.5 * DEC * (t - TB) ** 2
    u = min(t, TS) - TI; return XI + V1 * u - 0.5 * D2 * u * u
XS = PX(TS); LY = -1.85

A = V((0, 0, 0)); country(A, seed=7); LA = freeway(A, 2, name="a_fw")
freeway(A + V((0, 13, 0)), 2, name="a_fw2")
box((900, 2.4, 0.03), A + V((0, -6.3, 0)), M("#8a7a62", rough=0.97), bevel=0.0, name="a_gravel")
for x in range(-240, 90, 4): box((0.12, 0.14, 0.75), A + V((x, 5.6, 0)), M("#7a7d80", rough=0.5, metal=0.6), bevel=0.0, name="a_post")
box((330, 0.06, 0.32), A + V((-75, 5.5, 0.45)), M("#b4b8bc", rough=0.35, metal=0.8), bevel=0.02, name="a_rail")
r = random.Random(3)
stones(A + V((-20, -6.3, 0.02)), (70, 2.3), 2600); stones(A + V((-20, -6.3, 0.02)), (190, 2.3), 1500, s=(0.03, 0.08), seed=5)
rig = semi(A, yaw=0, cab=CABCOL, trailer="#eeeee8", name="a_rig", lights_on=True, logo="TruLoader"); RR = rig["root"]
car = sedan("#d8a21c", "a_car"); car.location = (2.22, LY + 0.35, 0)
hz = [box((0.05, 0.28, 0.12), V((0, 0, 0)), emit_mat("a_haz", (1.0, 0.45, 0.03), 0.3), bevel=0.01, name="a_car_haz") for _ in range(2)]
for o, sy in zip(hz, (-0.68, 0.68)): o.parent = car; o.location = (-2.21, sy, 0.74)
for k in range(24): kmat(hz[0].data.materials[0], k * 0.33, 14.0 if k % 2 else 0.3)
for fc in rk._fcurves(hz[0].data.materials[0].node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
# the hit: fold both, at their impact poses
RR.location = (XI, LY, 0)
crumple(RR, TI, (0.05, LY + 0.3, 1.25), (-1, 0, -0.15), depth=1.0, radius=1.9)
crumple(car, TI, (0.0, LY, 0.9), (1, 0.1, 0.12), depth=1.25, radius=1.8)
t = -1.0
while t <= DUR + 1.5: key(RR, t, loc=(PX(t), LY, 0)); t += 1 / 30
lin(RR)
drive_rig(rig, bounce=1.3, lock=[(TB + 0.35, TI + 9)])
# work zone behind the car: barrels, cones, a barricade, all loose
bodies = [dict(ob=None, size=(1.2, 2.45, 2.0), at=(XI + 5.8, LY, 0.35), mass=30000, path=lambda t: (V((PX(t), LY, 0)), 0.0), off=(5.8, 0, 0.35), friction=0.3),
          dict(ob=car, size=(4.4, 1.8, 1.4), at=(2.22, LY + 0.35, 0.0), mass=1100, friction=0.45, bounce=0.25)]
ORG = M("#ff5a10", rough=0.45); WHT = M("#f4f4f0", rough=0.4)
def barrel(at, name):
    P = [cyl(0.29, 0.98, V(at), ORG, seg=24, r2=0.23, name=name)] + [cyl(0.292 - 0.06 * z, 0.13, V(at) + V((0, 0, z)), WHT, seg=24, r2=0.285 - 0.06 * z, name=name + "_b") for z in (0.32, 0.66)]
    return group(name, P, at=V(at))
for k in range(11):
    p = (5.6 + k * 1.25, -3.7 + k * 0.52 + 0.1 * (k % 2), 0.0); g = barrel(p, f"a_bar{k}"); bodies.append(dict(ob=g, size=(0.5, 0.5, 0.98), at=p, mass=9, friction=0.5, bounce=0.35))
for k in range(6):
    p = (4.9 + k * 0.9, -4.6, 0.0); P = cone(V(p), name=f"a_cone{k}"); g = group(f"a_coneg{k}", P, at=V(p)); bodies.append(dict(ob=g, size=(0.42, 0.42, 0.68), at=p, mass=3, bounce=0.3))
for k, x in enumerate((9.5, 11.5)):
    p = (x, LY + 0.2, 0.0); P = [box((0.06, 1.7, 0.24), V((x, p[1], z)), m, bevel=0.01, name="a_bd") for z, m in ((0.5, ORG), (0.78, WHT), (1.06, ORG))] + [box((0.5, 0.07, 1.3), V((x, p[1] + s, 0)), WHT, bevel=0.01, name="a_bl") for s in (-0.7, 0.7)]
    g = group(f"a_bg{k}", P, at=V(p)); bodies.append(dict(ob=g, size=(0.5, 1.7, 1.3), at=p, mass=16, bounce=0.3))
TR = sim("crash", bodies, TI - 0.1, DUR + 0.3)
def CP(t): i = max(0, min(len(TR[1]) - 1, int(round((t - TI + 0.1) * 30)))); return V(TR[1][i][:3])
# skid marks grow behind the locked tyres
for lx in (-10.5, -11.9, 0.8):
    for sy in (-1.0, 1.0):
        x0 = PX(TB + 0.4) + lx; x1 = XS + lx; sk = box((1.0, 0.27, 0.006), (0, 0, 0), M("#0b0b0c", rough=0.7), bevel=0.0, name="fx_skid"); sk.location = (x0, LY + sy, 0.045)
        tt = TB + 0.4; key(sk, -1, scale=(0.01, 1, 1))
        while tt < TS + 0.05: q = PX(tt) + lx; key(sk, tt, loc=((x0 + q) / 2, LY + sy, 0.045), scale=(max(0.01, q - x0), 1, 1)); tt += 1 / 15
        lin(sk)
wheel_spray(rig, "dust", -0.6, TB + 0.3, rate=34, size=1.0)
wheel_spray(rig, "smoke", TB + 0.35, TS, rate=60, size=1.25, seed=12)
sparks((0.2, LY, 1.0), TI, n=90, speed=11, direction=(0.7, 0, 0.35)); sparks((0.4, LY + 0.5, 0.5), TI + 0.18, n=50, speed=8, direction=(0.6, -0.4, 0.2), seed=9)
debris((0.3, LY, 1.0), TI, cols=("#f2c230", "#1769ff", "#c9ced6", "#22262c"), n=60, speed=8, direction=(0.9, 0, 0.4))
debris((0.8, LY + 0.3, 1.3), TI, cols=("#cfe6f2", "#e8f4fa"), n=70, speed=7, direction=(0.8, 0, 0.5), size=(0.012, 0.04), seed=21)
smoke_burst((0.3, LY, 0.8), TI, "dust", n=26, speed=6, r1=2.2)
plume(lambda t: V((XS + 4.9, LY + r.uniform(-0.6, 0.6), 1.9)), TI + 0.35, DUR + 0.3, "steam", rate=20)
spill((XS + 6.9, LY - 1.3, 0.045), 2.3, 1.5, TI + 0.7, DUR - 0.8, col="#0c3a20"); spill((XS + 5.6, LY - 2.4, 0.046), 1.3, 0.8, TI + 0.9, DUR, col="#060607", seed=9, mirror=False)
dana = Person("dana", at=A + V((5.5, -10.2, 0)), yaw=-60, outfit="#f0f0ea", hair="#7a3a1a", hair_style="bun", seed=44, patches=())
dana.pose(0, "raise"); dana.expr(0, "worried"); dana.turn(4.6, -100); dana.expr(5.4, "shocked"); dana.pose(5.5, "facepalm")
for k in range(5): box((3.0, 0.6, 0.45), A + V((-1 + k * 3.05, -8.2, 0)), M("#a9a69e", rough=0.9), bevel=0.06, name="a_jb"); box((2.95, 0.26, 0.5), A + V((-1 + k * 3.05, -8.2, 0.42)), M("#a9a69e", rough=0.9), bevel=0.06, name="a_jt")
for k in range(4): c_ = sedan(CARS[k], f"a_on{k}"); c_.rotation_euler.z = math.pi; drive(c_, (lambda k: (lambda t: 170 - 62 * k - 27 * t))(k), 11.1 if k % 2 else 14.8)
sun(A + V((0, 0, 40)), energy=5.0, rot=SUN, col=(1.0, 0.86, 0.68), name="a_sun")
fog(A + V((-20, 0, -0.2)), (320, 90, 16), density=0.0012, col=(1.0, 0.9, 0.76))

# ================================================================ E: inside Marco's cab; the world runs past the window
E = V((1000, 0, 0)); ground(E, (900, 900), M("#6f8a3a", rough=0.95), name="e_ground"); freeway(E + V((0, -1.85, 0)), 2, name="e_fw")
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
torus(0.2, 0.025, E + V((0.66, 0.0, 0.99 + Z)), M("#1b1d22", rough=0.5), rot=(0, 60, 0), name="e_wheel")

mE = Person("marcoE", at=E + V((-0.2, 0.0, Z)), yaw=90, **MARCO); mE.pose(0, "hold2"); mE.expr(0, "neutral"); mE.lean_to(TB + 0.3, pitch=10, dur=0.3); mE.lean_to(TI - 0.1, pitch=0); mE.shake(TB + 0.3, 5.0, 2.5)
r2 = random.Random(8); ps = []
for k in range(46): ps += pine(E + V((k * 5.5 - 60, r2.choice([-1, 1]) * r2.uniform(7, 26), 0)), h=r2.uniform(5, 10), name="e_pine")
mv = group("e_mover", ps, at=E); t = -1.0
while t <= DUR + 1: key(mv, t, loc=E + V((-(PX(t) - PX(TB)) + 40, 0, 0))); t += 1 / 15
lin(mv)
sun(E + V((0, 0, 40)), energy=4.0, rot=(-62, 6, 300), col=(1.0, 0.84, 0.64), name="e_sun")
light("AREA", E + V((1.15, 0, 2.6)), 26, col=(0.95, 0.96, 1.0), size=1.6, rot=(0, -80, 0), name="e_fill")

# ================================================================ cameras
def RT(t, dx=0.0, dy=0.0, dz=0.0): return V((PX(t) + dx, LY + dy, dz))
def ride(t0, t1, e, g, lens, **k):      # waypoints in the truck's frame, sampled finely so the camera travels with it
    n = max(6, int((t1 - t0) * 10)); ip = lambda P, u: rk._cr(*[V(P[max(0, min(len(P) - 1, int(u * (len(P) - 1)) + j))]) for j in (-1, 0, 1, 2)], u * (len(P) - 1) - int(u * (len(P) - 1)))
    us = [i / n for i in range(n + 1)]; fly(t0, t1, [RT(t0 + (t1 - t0) * u, *ip(e, u)) for u in us], [RT(t0 + (t1 - t0) * u, *ip(g, u)) for u in us], lens=lens, ease="linear", energy=0, into="cut", **k)
ride(0.0, 1.3, [(-15.5, -3.4, 0.55), (-9, -4.0, 0.8), (-1, -5.2, 1.4), (6, -6.4, 1.7)], [(-11, -1, 0.6), (-4, -1, 0.9), (2.5, -0.6, 1.5), (3.5, 0, 1.9)], 17)
ride(1.3, 2.3, [(17, -3.4, 1.3), (13, -4.2, 2.0), (10.5, -4.8, 2.9)], [(4, 0, 1.8), (3, 0, 1.9), (2, 0, 2.0)], 24)
fly(2.3, TB, [V((12.5, -5.6, 1.5)), V((9.5, -4.9, 1.25)), V((6.6, -4.3, 1.1))], [V((1.5, -2.0, 0.8)), V((0, -1.9, 0.9)), V((-6, -1.9, 1.3))], lens=[22, 24, 28], into="cut", energy=0)
face_zoom(TB, 4.35, mE, "shocked", side=-14, d0=1.35, d1=0.86, lens=(14, 16), up=0.14, blur=3.0)
ride(4.35, 5.45, [(-15, -4.4, 0.45), (-14, -4.6, 0.6), (-7, -5.4, 0.8), (4, -6.2, 1.0)], [(-11, -1, 0.5), (-10.4, -1, 0.6), (-3, -1, 0.8), (4, 0, 1.4)], 18)
fly(5.45, 6.12, [V((8.8, -12.4, 1.95)), V((7.7, -12.7, 1.9)), V((6.8, -12.9, 1.85))], [V((4.5, -9.0, 1.2)), V((0, -5, 1.4)), V((-9, -1.8, 1.6))], lens=[24, 22, 20], into="cut", energy=0)     # over Dana's shoulder, whip to the truck
c1, c2, c3 = CP(TI + 0.6), CP(TI + 1.3), CP(9.1); print('car', c1, c2, c3, 'truck nose', XS + 6.4)
fly(6.12, 7.95, [V((5.2, -6.3, 0.8)), V((5.6, -6.4, 0.9)), V((c1.x + 4.0, -6.6, 1.4)), V((c2.x + 4.5, -6.6, 2.0))], [V((-3, -1.8, 1.9)), V((0.2, -1.8, 1.5)), c1 + V((-1.5, 0, 0.9)), V((c2.x * 0.6 + (XS + 6) * 0.4, c2.y * 0.6 - 0.8, 1.0))], lens=[16, 16, 16, 17], into="cut", ease="linear", energy=0)
shake(TI, 0.30, 0.75); shake(TI + 0.75, 0.07, 0.4)
fly(7.95, 8.7, [V((XS + 10.2, LY - 1.9, 0.38)), V((XS + 9.7, LY - 2.4, 0.50)), V((XS + 9.0, LY - 2.9, 0.7))], [V((XS + 5.6, LY - 0.6, 0.85)), V((XS + 5.4, LY - 0.5, 0.95)), V((XS + 5.2, LY - 0.4, 1.05))], lens=[18, 18, 18], into="cut", energy=0)
fly(8.7, 9.55, [c3 + V((-4.5, -4.2, 0.5)), c3 + V((-1.0, -4.8, 0.9)), c3 + V((3.0, -4.2, 1.5))], [c3 + V((0, 0, 0.7)), c3 + V((0, 0, 0.7)), c3 + V((-1.5, 0, 0.8))], lens=[18, 18, 18], into="cut", energy=0)     # around the wreck
fly(9.55, DUR, [V((XS + 13, -7.6, 2.0)), V((XS + 16, -10, 4.4)), V((XS + 19, -13, 7.5))], [V((XS + 6, -1.6, 1.4)), V((XS + 6.5, -1.4, 1.2)), V((XS + 7, -1.2, 0.6))], lens=[18, 18, 18], into="cut", energy=0)
