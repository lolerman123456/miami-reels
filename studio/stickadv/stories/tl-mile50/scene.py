# tl-mile50: "Mile 51" (TruLoader, Dec 28) -- 49 CFR 392.9(b): check the load within the first 50 miles, then at every duty change, 3 h or 150 mi
# (first one wins); exempt: a sealed trailer with orders not to open it. Nina + Luis fictional. L2, Jett. One flow() take per place, daylight.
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
    ground(c, size, M("#56773a", rough=0.95), name="cy_ground")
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


from rk_real import *
import rk_trucks
from tl_logo import logo
SUN = (52, 0, 34)
realism(sky="day", blur=0.35, sky_strength=0.95, exposure=0.25, sun_rot=SUN)
NINA = dict(outfit="#2f5d8a", hair="#1b1410", hair_style="bun", hat=None, seed=1401, patches=("tag",), tag_text="NINA")
LUIS = dict(outfit="#e0a020", hair="#3a2a1e", hair_style="short", hat="cap", hat_color="#1d2a44", seed=1402, patches=("tag",), tag_text="LUIS")
FLAT = dict(model="aero", sleeper=1.2, cab="#e0561f", stripe="#f4f4f0", trailer_type="flatbed", load="lumber")
VANR = dict(model="cabover", cab="#1f9a8f", stripe="#f2c230", trailer_type="van", trailer="#f4f4f0")
END = DUR + 1; T2, T3, T7, T10 = L(2), L(3), L(7), L(10)
def dg(o): return o["root"] if isinstance(o, dict) else o

# ================================================================ A: the highway (mile 51, the stop; at the end mile 50 and the cheat sheet)
A = V((0, 0, 0)); country(A, seed=11); freeway(A, 2, name="a_fw"); freeway(A + V((0, 13, 0)), 2, name="a_fw2")
for o in [o for o in bpy.data.objects if o.name.startswith(("cy_bush", "cy_tree")) and -20 < o.location.y < 0 and -90 < o.location.x < 260 or o.name.startswith(("cy_tree", "cy_bush")) and not -190 < o.location.x < 330]: bpy.data.objects.remove(o)
box((900, 5.4, 0.03), A + V((0, -7.7, 0)), M("#77706a", rough=0.97), bevel=0.0, name="a_shoulder"); stones(A + V((-20, -10.0, 0.02)), (90, 1.6), 1500); stones(A + V((200, -10.0, 0.02)), (50, 1.6), 900, seed=4)
TB, TS, DEC = 1.2, 3.7, 8.4; V0 = DEC * (TS - TB); SX = -V0 * (TS - TB) / 2
def RX(t): return SX + V0 * (t - TB) if t < TB else SX + V0 * (t - TB) - 0.5 * DEC * (min(t, TS) - TB) ** 2 if t < TS else 0.0
def RY(t): u = max(0, min(1, (t - 1.0) / 2.3)); return -1.85 - 4.15 * u * u * (3 - 2 * u)
def ride(root, dx, lag):
    t = -1.0
    while t <= TS + 1.0:
        x = RX(t) + dx; y = RY(t - lag); vx = (RX(t + .03) - RX(t - .03)) / .06; vy = (RY(t - lag + .03) - RY(t - lag - .03)) / .06
        key(root, t, loc=(x, y, 0), rot=(0, 0, math.atan2(vy, max(vx, 4.0)) * 0.8)); t += 1 / 30
    key(root, END, loc=(dx, RY(9), 0), rot=(0, 0, 0)); lin(root)
rig = semi(V((0, 0, 0)), name="a_rig", **FLAT); ride(rig["root"], 0, 0); drive_rig(rig, bounce=1.2); wheel_spray(rig, "dust", 2.0, 3.8, rate=22)
cop = patrol_car("a_cop"); ride(cop["root"], -19.5, 0.25)
for m, p in ((cop["blue"], 0), (cop["red"], 1)):
    for k in range(int(L(2) / 0.14) + 2): kmat(m, k * 0.14, 22.0 if (k + p) % 2 else 0.4)
board(A + V((-39.5, -8.6, 0)), 3.0, 1.9, ["MILE", "51"], bg="#0f7a3d", fg="#ffffff", emit=0.35, post=1.9, depth=0.08, name="a_m51")
for k, (fk, tm, ly) in enumerate(((3, 0.8, 14.85), (6, 2.6, 11.2), (1, 4.9, 14.85), (7, 6.3, 11.2))):
    fo = semi(V((0, 0, 0)), yaw=180, name=f"a_on{k}", **rk_trucks.fleet(fk))["root"]; key(fo, -1, loc=(-6 + 25 * (tm + 1), ly, 0)); key(fo, T10, loc=(-6 - 25 * (T10 - tm), ly, 0)); lin(fo)
CK = A + V((-6.6, -8.0, 0)); counter(CK + V((0, 0, 1.75)), ["0 MILES", "15 MILES", "35 MILES", "50 MILES"], [L(1) - 0.35, W("have", 1, L(1)), W("load", 1, L(1)), W("fifty", 1, L(1)) - 0.05], w=3.1, h=1.15, t_end=T2, name="a_ck"); ckp = group("a_ckpg", [cyl(0.055, 1.75, CK + V((sx, 0.05, 0)), M("#8a9098", rough=0.4, metal=0.7), name="a_ckp") for sx in (-1.2, 1.2)], at=CK); vis(ckp, [(L(1) - 0.35, T2)])
nA = Person("ninaA", at=A + V((-10.1, -8.0, 0)), yaw=-10, **NINA); nA.hide(0); nA.show(2.9); nA.expr(0, "shocked"); nA.pose(3.0, "shrug"); nA.expr(L(1), "worried"); nA.look(3.0, yaw=-35); nA.look(L(1), yaw=30, dur=0.2); nA.pose(L(1) + 0.4, "chin"); nA.look(W("load", 1, L(1)), yaw=-20); nA.pose(W("first", 1, L(1)), "facepalm")
of = folk("a_off", A + V((-12.3, -8.1, 0)), 15, 7, live=False, outfit="#1d2a44", hat="police_cap", hat_color="#1d2a44"); of.hide(0); of.show(2.9); of.expr(0, "angry"); of.pose(2.95, "point"); of.pose(L(1), "hips"); of.look(L(1), yaw=25); of.pose(W("check", 1, L(1)), "point"); of.pose(W("fifty", 1, L(1)), "cross")
# the end: mile 50, a truck that did stop
B0 = A + V((200, 0, 0)); semi(B0 + V((3.0, -6.0, 0)), name="a2_rig", **FLAT); board(B0 + V((-4.6, -8.7, 0)), 2.4, 1.6, ["MILE", "50"], bg="#0f7a3d", fg="#ffffff", emit=0.35, post=1.7, depth=0.08, name="a_m50")
nB = Person("ninaB", at=B0 + V((-2.2, -8.3, 0)), yaw=0, **NINA); nB.pose(0, "raise"); nB.expr(0, "grin"); nB.liven(T10, DUR, every=0.8, seed=3)
CH = B0 + V((0.9, -8.6, 0)); ch = cheat_card(CH, "CHECK YOUR LOAD", ["1. FIRST 50 MILES", "2. EVERY 3 HOURS", "3. OR 150 MILES", "4. ANY DUTY CHANGE"], w=3.7, post=0.75, name="a_cheat"); vis(ch, [(T10 + 0.15, END)]); pop(ch, T10 + 0.15, 0.3)

# ================================================================ B: the dock (straps stretch, loads settle)
D = V((0, 3000, 0)); ground(D, (500, 300), M("#5a5d62", rough=0.9), name="b_lot"); dock_face(D + V((0, 20, 0)), n=11, spacing=3.8, h=10, col="#7f97ab", lit=False, open_door=None, name="b_dock")
for k, i in enumerate((-4, -2, 1, 3)): semi(D + V((i * 3.8, 11.8, 0)), yaw=-90, name=f"b_p{k}", lights_on=False, driver=False, **{**rk_trucks.fleet(k + 2), "trailer_type": "van", "length": 8.0})
rb = semi(D + V((6.55, 0, 0)), name="b_rig", **FLAT)          # the middle lumber stack sits at x = 0
bpy.context.view_layer.update()
STK = [o for o in rb["root"].children if o.name.startswith(("b_rig_lumber", "b_rig_lline"))]
def wc(o): return sum((o.matrix_world @ V(c) for c in o.bound_box), V()) / 8
mid = [o for o in STK if abs(wc(o).x - D.x) < 2.3]; ztop = max((o.matrix_world @ V(c)).z for o in mid for c in o.bound_box); up = [o for o in mid if wc(o).z > ztop - 0.80]
TS2 = W("settle"); 
for o in up:
    l0 = o.location.copy()
    for t, dz in ((-1, 0), (TS2 - 0.04, 0), (TS2 + 0.10, -0.075), (TS2 + 0.2, -0.05), (TS2 + 0.3, -0.07), (END, -0.07)): key(o, t, loc=l0 + V((0, 0, dz)))
RED = M("#e8281e", rough=0.55); ysd = -1.30; zb = ztop - 1.75
def strap(pts, name, w=0.16):
    P = []
    for a, b in zip(pts, pts[1:]):
        a, b = V(a), V(b); d = b - a; s = box((w, 0.02, d.length + 0.02), (a + b) / 2, RED, bevel=0.0, origin="center", name=name); s.rotation_euler = (math.atan2(-d.y, d.z), 0, 0); P.append(s)
    return P
tight = strap([(0, -ysd, ztop + 0.02), (0, ysd, ztop + 0.02), (0, ysd, zb)], "b_st"); loose_top = strap([(0, -ysd, ztop + 0.0), (0, 0, ztop + 0.10), (0, ysd - 0.02, ztop + 0.04)], "b_sl")
bow = [(0, ysd - 0.03 - 0.42 * math.sin(math.pi * u) ** 0.8, ztop + 0.04 - (ztop + 0.04 - zb) * u) for u in [k / 10 for k in range(11)]]; loose = loose_top + strap(bow, "b_sl")
TSR = W("stretch"); gt = group("b_tight", [*tight], at=V((0, 0, 0))); gl = group("b_loose", [*loose], at=V((0, 0, ztop)))
for g in (gt, gl): g.location += D
vis(gt, [(-1, TSR)]); vis(gl, [(TSR, END)])
for k in range(28): t = TSR + k * 0.12; key(gl, t, rot=(0.0, 0.0, 0.10 * math.sin(k * 1.9) * (0.45 + 0.55 * math.exp(-k * 0.15))))
rat = [box((0.30, 0.16, 0.34), D + V((0, ysd - 0.06, zb - 0.16)), M("#c9ced6", rough=0.3, metal=0.9), bevel=0.03, name="b_rat"), cyl(0.07, 0.42, D + V((-0.21, ysd - 0.16, zb + 0.02)), M("#8a9098", rough=0.3, metal=0.9), rot=(0, 90, 0), seg=20, name="b_rat2")]
GX = D + V((2.9, -2.6, 0)); counter(GX + V((0, 0, 1.9)), ["TIGHT"], [-1], w=2.3, h=0.95, fg="#46ff8a", t_end=W("loose") - 0.05, name="b_g1"); counter(GX + V((0, 0, 1.9)), ["LOOSE"], [W("loose") - 0.05], w=2.3, h=0.95, fg="#ff5a4a", t_end=END, name="b_g2")
[cyl(0.05, 1.9, GX + V((sx, 0.05, 0)), M("#8a9098", rough=0.4, metal=0.7), name="b_gp") for sx in (-0.85, 0.85)]
nD = Person("ninaD", at=D + V((-1.5, -2.5, 0)), yaw=20, **NINA); nD.expr(0, "happy"); nD.pose(0, "hips"); nD.look(T2, yaw=30, pitch=-12); nD.expr(TSR + 0.1, "shocked"); nD.pose(TSR + 0.1, "raise"); nD.pose(TS2 + 0.1, "point"); nD.expr(W("What", 1, T2), "worried"); nD.look(W("dock"), yaw=-5, pitch=0); nD.pose(W("loose"), "facepalm"); nD.walk(W("tight"), W("loose") - 0.1, D + V((0.9, -3.0, 0))); nD.yaw.set(W("loose"), 0.0, 0.2)
forklift(D + V((-7.5, 5.6, 0)), yaw=200, name="b_fk"); [cone(D + V((-6.5 + k * 1.3, -3.4 + (k % 2) * 0.4, 0)), name="b_cone") for k in range(3)]
for k, (x, y, yw) in enumerate(((-5.4, 6.0, 30), (4.6, 5.6, -40), (8.6, -4.4, 200))): folk(f"b_f{k}", D + V((x, y, 0)), yw, k + 11, hat="hardhat", hat_color=["#f2c230", "#0069ff", "#f4f4f0"][k])

# ================================================================ C: the truck stop (3 hours, 150 miles, every duty change)
C = V((0, 6000, 0)); ground(C, (700, 400), M("#6a8f42", rough=0.95), name="c_ground"); box((150, 56, 0.03), C + V((0, 12, 0)), M("#4a4c50", rough=0.9), bevel=0.0, name="c_lot")
store(C + V((3, 27, 0)), w=26, d=10, h=5.2, sign="TRUCK STOP", col="#0069ff"); canopy(C + V((-24, 22, 0)), w=20, d=10, h=6, col="#e0561f"); [pump(C + V((-30 + k * 4.5, 22, 0))) for k in range(4)]
semi(C + V((-1.0, 5.6, 0)), name="c_rig", **{**FLAT, "driver": False}); semi(C + V((23, 9, 0)), yaw=200, name="c_p0", **rk_trucks.fleet(5)); semi(C + V((-22, 12, 0)), yaw=15, name="c_p1", **rk_trucks.fleet(2)); pickup(C + V((13.5, 13, 0)), yaw=160, col="#c8352f", name="c_pk", beams=False)
for k in range(60): pine(C + V((-110 + k * 3.8, 52 + (k * 7) % 17, 0)), h=8 + k % 6, name="c_pine")
box((60, 0.15, 0.012), C + V((0, -2.4, 0.032)), YEL, bevel=0.0, name="c_yl")
T4, T5, T6 = L(4), L(5), L(6)
c1 = mark(C + V((-6.9, 0.2, 2.5)), ok=True, size=1.5, name="c_ok1"); pop(c1, T3 + 0.05); c2 = mark(C + V((-5.2, 0.2, 2.5)), ok=True, size=1.5, name="c_ok2"); vis(c2, [(W("enough") - 0.1, END)]); pop(c2, W("enough") - 0.1)
def tall(at, title, col, vals, times, nm):
    o = V(at); board(o, 2.7, 0.7, [title], bg=col, fg="#ffffff", emit=0.5, depth=0.08, post=2.95, name=nm + "_h"); counter(o + V((0, -0.02, 1.85)), vals, times, w=2.7, h=1.0, fg="#46ff8a" if col == "#0069ff" else "#f2c230", t_end=END, name=nm)
tall(C + V((-1.9, 0, 0)), "DRIVEN", "#0069ff", ["0 HRS", "1 HR", "2 HRS", "3 HRS"], [-1, W("again") - 0.05, W("after") - 0.02, W("three") - 0.03], "c_h")
tall(C + V((1.4, 0, 0)), "OR", "#e0561f", ["0 MI", "50 MI", "100 MI", "150 MI"], [-1, W("or", 1, T4) - 0.05, W("hundred", 1, T4) - 0.03, W("fifty", 1, T4) - 0.03], "c_m")
fw = board(C + V((-0.25, -0.35, 0)), 3.4, 0.8, ["FIRST ONE WINS"], bg="#f2c230", fg="#111215", emit=0.6, depth=0.1, post=0.72, name="c_fw"); fwg = group("c_fwg", [fw], at=C + V((-0.25, -0.35, 1.1))); vis(fwg, [(T5 - 0.05, END)]); pop(fwg, T5 - 0.05)
tall(C + V((6.2, 0, 0)), "DUTY STATUS", "#0f7a3d", ["DRIVING", "OFF DUTY"], [-1, W("change") - 0.03], "c_d")
nC = Person("ninaC", at=C + V((-3.9, -0.6, 0)), yaw=0, **NINA); nC.expr(0, "worried"); nC.pose(T3, "shrug"); nC.look(T4, yaw=30); nC.pose(T4 + 0.3, "point"); nC.walk(T5 - 0.2, T6 + 0.4, C + V((4.25, -0.6, 0))); nC.yaw.set(T6 + 0.4, 0, 0.2); nC.pose(W("change"), "raise"); nC.expr(W("Yep"), "grin"); nC.look(W("Yep"), yaw=25)
bg = V((0, 0, 0)); BUN = M("#d9984a", rough=0.7); sand = group("c_bgr", [ball(0.15, bg + V((0, 0, 0.05)), BUN, scale=(1, 1, 0.55), name="c_bun", seg=24), cyl(0.155, 0.035, bg + V((0, 0, 0.02)), M("#4fa03a", rough=0.8), seg=24, name="c_let"), cyl(0.15, 0.05, bg + V((0, 0, -0.03)), M("#6a3a22", rough=0.8), seg=24, name="c_meat"), cyl(0.145, 0.05, bg + V((0, 0, -0.08)), BUN, seg=24, name="c_bun2")], at=bg); sand.scale = (1.5, 1.5, 1.5)
nC.hold("R", sand, offset=(0, -0.08, 0.10)); [key(sand, t, scale=(s_, s_, s_)) for t, s_ in ((-1, 0.001), (W("Yep") - 0.12, 0.001), (W("Yep") + 0.06, 1.7), (W("Yep") + 0.16, 1.5))]; nC.pose(W("Yep"), "hold")
for k, (x, y, yw) in enumerate(((9.4, 3.2, 200), (10.6, 2.8, 150), (-9.5, 2.8, 30), (4.6, 14, 180), (7.0, 15, 200))): folk(f"c_f{k}", C + V((x, y, 0)), yw, k + 17)

# ================================================================ G: the shipper's gate (Luis, the seal, the plug)
G = V((0, 9000, 0)); ground(G, (500, 300), M("#5f8f3a", rough=0.95), name="g_ground"); box((90, 60, 0.03), G + V((0, 14, 0)), M("#55585d", rough=0.9), bevel=0.0, name="g_lot")
warehouse(G + V((4, 36, 0)), w=60, d=18, h=10, col="#8fa0ad", doors=9, sign="COLD FOODS", name="g_wh"); fence(G + V((-30, 24, 0)), G + V((-6, 24, 0)), posts=9, name="g_f")
RT = semi(G + V((0, 14.2, 0)), yaw=90, name="g_rig", **VANR); semi(G + V((8.5, 17, 0)), yaw=90, name="g_p1", driver=False, **rk_trucks.fleet(6)); semi(G + V((-9.5, 16, 0)), yaw=90, name="g_p2", driver=False, **rk_trucks.fleet(4))
bpy.context.view_layer.update(); yr = min((o.matrix_world @ V(c)).y for o in RT["root"].children if o.name.startswith("g_rig_door") for c in o.bound_box); STL = M("#b9bec6", rough=0.3, metal=0.9)
for sx in (-0.42, 0.42): cyl(0.035, 2.45, V((sx, yr - 0.05, 1.35)) + V((0, 0, 0)), STL, seg=16, name="g_rod"); box((0.44, 0.05, 0.10), V((sx * 0.55, yr - 0.09, 1.92)), STL, bevel=0.02, name="g_hdl")
SL = V((0.0, yr - 0.16, 1.92)); sl = group("g_seal", [torus(0.15, 0.026, SL + V((0, 0, 0.02)), STL, rot=(90, 0, 0), name="g_loop"), box((0.62, 0.05, 0.34), SL + V((0, -0.04, -0.30)), M("#e8281e", rough=0.45, emit=0.25), bevel=0.05, origin="center", name="g_tag"), text("SEALED", SL + V((0, -0.075, -0.30)), 0.115, M("#ffffff", rough=0.4, emit=0.7), font=FONT, extrude=0.003, name="g_tagt")], at=SL)
TSL = W("sealed"); key(sl, 0, scale=(1.5, 1.5, 1.5)); key(sl, TSL - 0.05, scale=(1.5, 1.5, 1.5)); key(sl, TSL + 0.10, scale=(2.3, 2.3, 2.3)); key(sl, TSL + 0.28, scale=(1.9, 1.9, 1.9))
OR_ = G + V((-2.75, yr - 9000 - 0.9, 0)); od = board(OR_, 2.0, 1.25, ["ORDERS:", "DO NOT", "OPEN"], bg="#f4f1e4", fg="#b3202a", emit=0.25, depth=0.08, post=1.45, name="g_ord"); vis(od, [(W("orders") - 0.1, END)]); pop(od, W("orders") - 0.1)
ok = mark(V((0.0, yr - 0.45, 3.25)), ok=True, size=1.3, name="g_ok"); vis(ok, [(W("No", 1, L(8)) - 0.05, END)]); pop(ok, W("No", 1, L(8)) - 0.05)
lu = Person("luisG", at=V((1.75, yr - 1.1, 0)), yaw=-8, **LUIS); lu.expr(0, "grin"); lu.pose(0, "raise"); lu.look(T7, yaw=0); lu.pose(L(8), "point"); lu.look(TSL, yaw=-30); lu.pose(W("orders"), "hips"); lu.expr(W("orders"), "smug"); lu.pose(W("No", 1, L(8)), "shrug"); lu.expr(L(9), "happy"); lu.look(L(9), yaw=5)
pg = phone(V((0, 0, 0)), screen="TruLoader", name="g_ph"); pg.scale = (2.2, 2.2, 2.2); lu.hold("R", pg, offset=(0, -0.06, 0.10)); [key(pg, t, scale=(s_, s_, s_)) for t, s_ in ((-1, 0.001), (L(9) - 0.12, 0.001), (L(9) + 0.06, 2.4), (L(9) + 0.16, 2.2))]; lu.pose(L(9), "hold"); lu.pose(W("One", 1, L(9)) + 0.2, "hold2")
PB = V((4.05, yr - 0.7, 0)); b2 = board(PB, 2.7, 1.2, ["ONE SEARCH.", "MULTIPLE", "LOAD BOARDS."], bg="#0b2f6b", fg="#ffffff", emit=0.6, post=1.35, name="g_plug"); lg = logo(PB + V((0, -0.08, 2.94)), 0.9, name="g_plogo"); g2 = group("g_plugg", [b2, lg], at=PB + V((0, 0, 1.9))); vis(g2, [(W("TruLoader") - 0.1, END)]); pop(g2, W("TruLoader") - 0.1)
for k, (x, y, yw) in enumerate(((-5.6, 2.6, 20), (-6.8, 3.2, -30), (6.9, 3.2, 200), (12.6, 4.0, 160))): folk(f"g_f{k}", G + V((x, y, 0)), yw, k + 23, hat=["hardhat", None, "cap", None][k], hat_color="#f2c230")
[cone(G + V((-4.4 + k * 0.9, -1.6, 0)), name="g_cone") for k in range(2)]

# ================================================================ cameras: one flow() per place
RT_ = lambda t: V((RX(t), RY(t), 0))
flow(0.0, T2, [(0.0, V((-41.5, -14.6, 2.0)), V((-40.2, -8.4, 2.6)), 17), (0.55, V((-37.5, -14.3, 2.2)), V((-37.0, -5.0, 2.4)), 17), (1.5, (RT_, V((6.0, -10.0, 2.3))), (RT_, V((-1.0, 0, 1.6))), 17), (2.5, (RT_, V((-3.0, -8.6, 2.6))), (RT_, V((-9.0, 0, 1.5))), 17),
                (3.45, V((-17.6, -13.8, 1.9)), V((-19.0, -6.4, 1.5)), 17), (L(1) + 0.1, V((-11.6, -13.4, 1.7)), V((-11.2, -7.8, 1.6)), 17), (W("check", 1, L(1)), V((-6.4, -13.7, 2.1)), V((-7.6, -7.6, 2.0)), 17), (T2, V((-8.6, -13.0, 1.7)), V((-7.6, -7.6, 2.0)), 17)])
flow(T2, T3, [(T2, D + V((-3.6, -6.4, 2.0)), D + V((-0.6, -1.0, 2.0)), 17), (TSR, D + V((-0.4, -5.0, 2.7)), D + V((0.1, -1.2, 2.3)), 17), (TS2 + 0.1, D + V((1.7, -4.6, 3.5)), D + V((0.1, -1.0, 2.5)), 17), (W("tight") + 0.1, D + V((2.6, -6.8, 2.0)), D + V((2.0, -1.6, 2.2)), 17), (W("loose") + 0.2, D + V((1.6, -7.6, 1.8)), D + V((2.2, -1.8, 2.1)), 17), (T3, D + V((-0.6, -6.6, 2.4)), D + V((1.2, -1.4, 2.2)), 17)])
flow(T3, T7, [(T3, C + V((-7.6, -5.4, 1.6)), C + V((-5.8, 0, 2.4)), 17), (W("enough"), C + V((-5.6, -5.8, 2.1)), C + V((-5.2, 0, 2.3)), 17), (W("three"), C + V((-1.0, -5.6, 1.7)), C + V((-2.0, 0, 2.3)), 17), (W("fifty", 1, T4) + 0.1, C + V((1.6, -5.8, 2.1)), C + V((1.0, 0, 2.4)), 17), (T5 + 0.5, C + V((-0.4, -7.2, 1.6)), C + V((-0.1, 0, 2.2)), 17),
                (W("change") + 0.05, C + V((6.0, -5.8, 2.0)), C + V((5.6, 0, 2.2)), 17), (W("lunch"), C + V((4.2, -4.0, 1.6)), C + V((4.6, -0.4, 1.7)), 17), (T7, C + V((3.4, -3.9, 1.7)), C + V((4.4, -0.4, 1.7)), 17)])
Y = lambda x, dy, z: V((x, yr + dy, z))
flow(T7, T10, [(T7, Y(5.0, -5.6, 1.5), Y(1.5, -0.8, 1.6), 17), (L(8), Y(1.6, -5.2, 1.7), Y(1.0, 0, 1.8), 17), (TSL + 0.3, Y(-0.3, -2.7, 1.9), Y(0.0, 0, 1.65), 17), (W("orders") + 0.3, Y(-2.2, -5.0, 1.8), Y(-2.0, 0, 1.95), 17), (W("No", 1, L(8)) + 0.2, Y(-0.4, -5.8, 2.0), Y(-0.2, 0, 2.2), 17), (W("TruLoader") + 0.1, Y(2.2, -6.0, 1.7), Y(2.9, -0.7, 1.9), 17), (T10, Y(4.4, -6.3, 1.9), Y(3.4, -0.7, 2.0), 17)])
flow(T10, DUR, [(T10, B0 + V((-6.4, -15.0, 2.4)), B0 + V((-3.6, -8.5, 2.0)), 17), (T10 + 1.0, B0 + V((-0.8, -15.2, 1.8)), B0 + V((0.3, -8.5, 1.9)), 17), (DUR, B0 + V((0.9, -14.9, 1.9)), B0 + V((0.8, -8.5, 1.9)), 17)])
