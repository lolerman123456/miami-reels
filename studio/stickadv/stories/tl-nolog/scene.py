# tl-nolog: "The No-Logbook Rule" (TruLoader, Dec 28) -- 49 CFR 395.1(e)(1) short haul: 150 air miles (172.6 statute) + released within 14 h =
# no RODS/ELD, no 30-min break; 395.8(a)(1)(ii)(A)(1): more than 8 log days in 30 -> ELD. Dana fictional. L2, Jett. One flow() take per place.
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


from rk_real import *
import rk_trucks
from tl_logo import logo
SUN = (50, 0, 32)
realism(sky="day", blur=0.35, sky_strength=0.95, exposure=0.25, sun_rot=SUN)
DANA = dict(outfit="#e0662a", hair="#7a3a1a", hair_style="bun", seed=1290, patches=("tag",), tag_text="DANA")
RIG = dict(model="vocational", sleeper=0, cab="#14807a", stripe="#f2c230", trailer_type="van", trailer="#f4f4f0", length=8.0, hat=None)
T9 = L(9); END = DUR + 1

# ================================================================ Y: Dana's home base (the hook; later the late return, the 8-in-30 calendar, the plug, the cheat sheet)
Y = V((0, 0, 0))
ground(Y, (1200, 700), M("#5f8f3a", rough=0.95), name="y_ground"); box((150, 46, 0.03), Y + V((0, 8, 0)), M("#4a4d52", rough=0.9), bevel=0.0, name="y_lot")
for k in range(16): box((0.12, 7.0, 0.012), Y + V((-40 + k * 5.4, 19, 0.032)), LANE, bevel=0.0, name="y_bay")
warehouse(Y + V((4, 34, 0)), w=52, d=16, h=9, col="#b9a48a", doors=7, sign="HOME BASE", name="y_wh")
board(Y + V((3, 33.8, 6.3)), 13, 2.0, ["DANA'S HOME BASE"], bg="#0b2f6b", fg="#ffffff", emit=0.6, name="y_hb")
for k in range(9): box((0.14, 3.2, 0.012), Y + V((-14 + k * 3.6, -3.6, 0.032)), YEL, bevel=0.0, name="y_bay2")
box((34, 0.14, 0.012), Y + V((0, -1.95, 0.032)), YEL, bevel=0.0, name="y_bay2")
for k in range(4): cone(Y + V((10.6 + k * 0.9, -0.4 + k * 0.5, 0)), name="y_cone")
for (x, y) in ((-1.5, -4.4), (6.5, -3.2), (3.0, 7.5)): puddle(Y + V((x, y, 0.035)), rx=1.1, ry=0.5, col="#2b3038", name="y_oil")
for k, (x, f) in enumerate(((-22, 1), (-13.5, 7), (16, 4), (25, 3))):
    d = rk_trucks.fleet(f); d.update(trailer_type=None); semi(Y + V((x, 17, 0)), yaw=-90, name=f"y_p{k}", driver=False, lights_on=False, **d)
rk_trucks.box_truck(Y + V((-8, 13.5, 0)), yaw=160, name="y_bt"); pickup(Y + V((20.5, 6.5, 0)), yaw=200, col="#8a2f2a", name="y_pk", beams=False, lights_on=False)
LY_ = freeway(Y + V((0, -21, 0)), 2, name="y_fw")
r = random.Random(4)
for k in range(150):
    x, y = r.uniform(-260, 260), r.choice([-1, 1]) * r.uniform(52, 150); (pine if k % 3 else tree)(Y + V((x, y, 0)), h=r.uniform(6, 12), name="y_tree")
for k in range(9): tree(Y + V((-56 + k * 14, 28 if abs(k - 4) > 2 else 52, 0)), h=r.uniform(6, 8), name="y_tree")
rig = semi(Y + V((0, 4, 0)), yaw=0, name="y_rig", lights_on=True, **RIG); RR = rig["root"]
drv = [o for o in RR.children_recursive if "_drv" in o.name]
for o in drv: key(o, -1, hide=True); key(o, L(6), hide=False); key(o, W("fifteen"), hide=True)
rk._const(drv)
key(RR, -1, loc=Y + V((0, 4, 0))); key(RR, L(6), loc=Y + V((0, 4, 0))); key(RR, L(6) + 0.05, loc=Y + V((-26, 4, 0))); key(RR, L(7) - 0.4, loc=Y + V((-15, 4, 0))); key(RR, L(7) + 0.9, loc=Y + V((-1.2, 4, 0))); key(RR, L(7) + 1.5, loc=Y + V((0, 4, 0))); lin(RR)
drive_rig(rig, bounce=0.6, lock=[])
# the hook sign
SG = Y + V((8.6, 1.0, 0))
b0 = board(SG, 3.0, 1.35, ["LOGBOOK"], bg="#f4f1e4", fg="#1a1c20", emit=0.35, depth=0.10, frame="#6b4a2a", post=1.05, name="y_log"); g0 = group("y_logg", [b0], at=SG); vis(g0, [(-1, L(6))])
mx = mark(SG + V((0, -0.28, 1.75)), ok=False, size=1.5, name="y_x"); vis(mx, [(W("never") - 0.05, W("legal") - 0.1)]); pop(mx, W("never") - 0.05)
mk = mark(SG + V((0, -0.30, 1.8)), ok=True, size=1.35, name="y_ok"); vis(mk, [(W("legal") - 0.05, L(6))]); pop(mk, W("legal") - 0.05)
b1 = board(Y + V((1.0, 1.3, 0)), 2.5, 0.95, ["SHORT-HAUL", "EXCEPTION"], bg="#0b2f6b", fg="#ffffff", emit=0.5, post=1.35, name="y_sh"); g1 = group("y_shg", [b1], at=Y + V((1.0, 1.3, 1.8))); vis(g1, [(W("short-haul") - 0.1, L(6))]); pop(g1, W("short-haul") - 0.1)
d0 = Person("danaY", at=Y + V((5.6, 0.7, 0)), yaw=20, **DANA); d0.pose(0, "wave"); d0.expr(0, "happy"); d0.look(0.9, yaw=35, dur=0.3); d0.pose(W("legal"), "point"); d0.expr(W("legal"), "grin"); d0.look(L(1), yaw=-25, dur=0.3); d0.pose(L(1) + 0.4, "hips"); d0.walk(2.7, 3.6, Y + V((3.4, 0.6, 0))); d0.yaw.set(3.6, 0.0, 0.2); d0.hide(L(6)); d0.show(W("fifteen") + 0.1)
# line 7: hour fifteen
ck = counter(SG + V((0, 0, 1.95)), ["HOUR 14", "HOUR 15"], [L(6), W("fifteen") - 0.05], w=2.6, h=1.0, fg="#ff6a5a", t_end=L(10) - 0.6, name="y_ck")
pl = board(SG + V((0, 0, 1.05)), 2.6, 0.75, ["LOG: 1 DAY"], bg="#f4f1e4", fg="#1a1c20", emit=0.35, frame="#6b4a2a", post=0.0, name="y_pl"); gp = group("y_plg", [pl], at=SG + V((0, 0, 1.4))); vis(gp, [(W("log", 1, L(7)) - 0.1, L(10) - 0.6)]); pop(gp, W("log", 1, L(7)) - 0.1)
d0.pose(W("fifteen") + 0.1, "facepalm"); d0.expr(W("fifteen") + 0.1, "worried"); d0.walk(W("fifteen") + 0.15, L(8) - 0.8, Y + V((6.0, 0.4, 0))); d0.yaw.set(L(8) - 0.75, 0.0, 0.2); d0.pose(W("log", 1, L(7)), "shrug")
# line 8: the 30-day calendar
CA = Y + V((-5.2, 1.0, 0)); box((4.0, 0.10, 3.5), CA + V((0, 0.10, 1.3)), M("#10151f", rough=0.5), bevel=0.04, name="y_cal"); [cyl(0.06, 1.4, CA + V((sx, 0.12, 0)), M("#6a6f78", rough=0.4, metal=0.7), name="y_calp") for sx in (-1.7, 1.7)]
board(CA + V((0, 0, 4.18)), 3.7, 0.46, ["LOG DAYS IN 30"], bg="#f2c230", fg="#111215", emit=0.6, depth=0.04, name="y_calt")
w8 = W("eight")
for k in range(30):
    cx, cz = CA.x - 1.60 + (k % 6) * 0.64, 3.72 - (k // 6) * 0.54; box((0.56, 0.04, 0.46), V((cx, CA.y + 0.02, cz - 0.23)), M("#e9e6da", rough=0.6), bevel=0.02, name="y_day"); text(str(k + 1), V((cx, CA.y - 0.012, cz)), 0.2, M("#2a2d33", rough=0.6), font=FONT, name="y_dayn")
for n, k in enumerate((1, 4, 8, 11, 13, 17, 20, 23, 27)):
    cx, cz = CA.x - 1.60 + (k % 6) * 0.64, 3.72 - (k // 6) * 0.54; t0 = w8 - 0.5 + n * 0.17
    q = box((0.56, 0.05, 0.46), V((cx, CA.y - 0.03, cz)), emit_mat("y_red" if n == 8 else "y_yel", (1.0, 0.10, 0.06) if n == 8 else (1.0, 0.62, 0.05), 2.2 if n == 8 else 1.2), bevel=0.02, origin="center", name="y_hit"); vis(q, [(t0, END)]); pop(q, t0)
EL = Y + V((-1.7, 0.6, 0)); e1 = board(EL, 1.7, 1.2, ["ELD"], bg="#0b1a10", fg="#5ff07a", emit=1.4, depth=0.10, frame="#17181b", post=1.75, name="y_eld"); ge = group("y_eldg", [e1], at=EL + V((0, 0, 2.3))); te = W("E", 1, L(8)) - 0.15; vis(ge, [(te, T9 + 0.9)]); pop(ge, te)
# line 9: the plug. line 10: the cheat sheet
ph = phone(V((0, 0, 0)), screen="TruLoader", name="y_ph"); ph.scale = (2.4, 2.4, 2.4); d0.hold("R", ph, offset=(0, -0.06, 0.10)); [key(ph, a, scale=(b, b, b)) for a, b in ((-1, 0.001), (T9 - 0.45, 0.001), (T9 - 0.25, 2.4))]
d0.walk(L(8) + 0.2, L(8) + 1.6, Y + V((3.7, 0.9, 0))); d0.yaw.set(L(8) + 1.7, 0.0, 0.2); d0.pose(T9 - 0.3, "hold"); d0.expr(T9 - 0.3, "happy"); d0.look(L(8) + 1.7, yaw=0, pitch=0); d0.look(W("One", 1, T9), yaw=-20); d0.pose(L(10) - 0.1, "raise"); d0.expr(L(10) - 0.1, "grin")
b2 = board(Y + V((1.3, 1.1, 0)), 2.5, 1.15, ["ONE SEARCH.", "MULTIPLE", "LOAD BOARDS."], bg="#0b2f6b", fg="#ffffff", emit=0.7, post=1.25, name="y_plug"); lg = logo(Y + V((1.3, 1.02, 2.78)), 0.85, name="y_plogo"); g2 = group("y_plugg", [b2, lg], at=Y + V((1.3, 1.1, 1.8))); vis(g2, [(T9 + 0.9, END)]); pop(g2, T9 + 0.9)
ch = cheat_card(SG + V((-1.0, -1.0, 0)), "NO LOGBOOK IF", ["WITHIN 150 AIR MILES", "HOME IN 14 HOURS", "MAX 8 LOG DAYS IN 30", "MORE = ELD"], w=3.7, post=0.7, name="y_cheat"); vis(ch, [(L(10) - 0.5, END)]); pop(ch, L(10) - 0.5, 0.3)
for k, (x, y, yw) in enumerate(((13.5, 9, 200), (15, 8.4, 150), (-13, 7, 30), (-11.8, 6.4, 210), (11.5, 22, 180), (-3, 23, 170), (18, 11, 190))): folk(f"y_f{k}", Y + V((x, y, 0)), yw, k + 3, hat=["cap", None, None, "hardhat", None, "cap", None][k], hat_color=["#0069ff", None, None, "#f2c230", None, "#1d2a44", None][k] or "#1d2a44")
for k, (x0, v, ln) in enumerate(((-40, 20, 0), (-330, 21, 0), (-560, 21, 0))): m_ = semi(V((0, 0, 0)), name=f"y_t{k}", **rk_trucks.fleet(k * 2 + 1)); mover(m_["root"], x0, -21 + LY_[ln], v, Y)

# ================================================================ M: the map (one take: down onto Dallas, the circle, the 14-hour clock, what you skip)
Q = V((0, 3000, 0)); ground(Q, (400, 400), M("#141a28", rough=0.75, spec=0.25), name="m_floor")
um = us_map(Q, width=34.0, highlight=("Texas",), t_on=L(2) + 0.35, lift=0.22, hi="#e39a08", hi_emit=0.12, name="m_us"); bpy.context.view_layer.update()
bb = [V(c) for c in um["states"]["Texas"].bound_box]; x0, x1, y0, y1 = min(c.x for c in bb), max(c.x for c in bb), min(c.y for c in bb), max(c.y for c in bb)
P0 = Q + V((x0 + (x1 - x0) * 0.735, y0 + (y1 - y0) * 0.66, 0.36)); R1 = (x1 - x0) * 172.6 / 773.0; R0 = R1 * 150 / 172.6
print("texas", round(x1 - x0, 2), "circle", round(R1, 2))
pin = [cyl(0.02, 0.62, P0, M("#f4f4f0", rough=0.3), name="m_pin"), ball(0.13, P0 + V((0, 0, 0.68)), emit_mat("m_pinm", (0.95, 0.03, 0.02), 0.5), name="m_pin")]
hb = board(P0 + V((0.0, 0.05, 0.86)), 1.15, 0.30, ["HOME BASE"], bg="#111215", fg="#ffffff", emit=0.8, depth=0.02, name="m_hb")
def ring(rr, col, e, nm, t0, t1): o = torus(rr, 0.035, P0 + V((0, 0, 0.03)), emit_mat(nm, col, e), name=nm); vis(o, [(t0, END)]); key(o, t0 - 0.01, scale=(0.05, 0.05, 1)); key(o, t1, scale=(1, 1, 1)); return o
ring(R0, (1.0, 1.0, 1.0), 0.8, "m_r0", L(2) + 1.0, W("fifty")); ring(R1, (0.0, 0.16, 1.0), 1.3, "m_r1", W("longer") - 0.1, W("seventy-two"))
l0 = board(P0 + V((-R0 * 0.45, -R0 * 0.72, 0.04)), 1.1, 0.26, ["150 ROAD MI"], bg="#f4f4f0", fg="#111215", emit=0.4, depth=0.02, name="m_l0"); vis(group("m_l0g", [l0], at=P0), [(W("longer") - 0.2, L(4))])
l1 = board(P0 + V((R1 * 0.80, -R1 * 0.80, 0.04)), 1.3, 0.32, ["172 MILES"], bg="#0b3fb0", fg="#ffffff", emit=0.9, depth=0.02, name="m_l1"); gl = group("m_l1g", [l1], at=P0 + V((R1 * 0.8, -R1 * 0.8, 0.2))); vis(gl, [(W("reaches") + 0.3, L(4) + 0.4)]); pop(gl, W("reaches") + 0.3)
toy = semi(V((0, 0, 0)), name="m_toy", **{**RIG, "trailer_type": None}); TY = toy["root"]; TY.scale = (0.12, 0.12, 0.12); t = L(2) - 0.5
while t < L(6) + 0.5:
    u = (t - L(2)) * 0.62; rr = R1 * (0.62 + 0.24 * math.sin(u * 1.3)); a = -1.2 + u; key(TY, t, loc=P0 + V((math.cos(a) * rr, math.sin(a) * rr, 0.02))); TY.rotation_euler = (0, 0, a + math.pi / 2); TY.keyframe_insert("rotation_euler", frame=t * 30); t += 0.1
lin(TY)
CK = P0 + V((-0.6, R1 + 0.55, 0)); tk = L(4) + 0.25; hrs = ["START", "HOUR 3", "HOUR 6", "HOUR 9", "HOUR 12", "HOUR 14"]
counter(CK + V((0, 0, 1.0)), hrs, [L(4) - 0.7] + [tk + k * (W("fourteen") - tk) / 5 for k in range(1, 6)], w=2.6, h=1.0, fg="#6ff07a", t_end=END, name="m_ck"); board(CK + V((0, 0, 2.12)), 2.6, 0.42, ["OFF THE CLOCK BY"], bg="#1769ff", fg="#ffffff", emit=0.7, depth=0.04, name="m_ckt")
for sx in (-1.1, 1.1): cyl(0.05, 1.0, CK + V((sx, 0.05, 0)), M("#8a9098", rough=0.4, metal=0.7), name="m_post")
for o in bpy.data.objects:
    if o.name.startswith(("m_ckt", "m_post")): vis(o, [(L(4) - 0.7, END)], kids=False)
    if o.name.startswith("m_hb"): vis(o, [(-1, L(4) + 0.2)], kids=False)
SK = CK + V((3.4, -0.1, 0.75))
dM = Person("danaM", at=CK + V((3.4, -0.9, 0.13)), yaw=0, **DANA); dM.pose(0, "raise"); dM.expr(0, "grin"); dM.pose(L(5) + 0.9, "shrug"); dM.expr(W("thirty-minute"), "laugh"); dM.pose(W("break", 1, L(5)), "raise"); dM.look(L(5) + 0.4, yaw=18, pitch=-10); dM.look(L(5) + 1.6, yaw=-14, pitch=0)
for k, (tx, wt) in enumerate((("LOGBOOK", W("no", 1, L(5))), ("30-MIN BREAK", W("thirty-minute")))):
    b = board(SK + V((0, 0, 1.75 - k * 1.0)), 2.7, 0.8, [tx], bg="#f4f1e4", fg="#1a1c20", emit=0.4, depth=0.06, name=f"m_sk{k}"); gg = group(f"m_skg{k}", [b], at=SK + V((0, 0, 2.1 - k))); vis(gg, [(wt - 0.55, END)]); pop(gg, wt - 0.55)
    xx = mark(SK + V((0, -0.25, 2.15 - k * 1.0)), ok=False, size=0.85, name=f"m_xx{k}"); vis(xx, [(wt, END)]); pop(xx, wt)
light("AREA", P0 + V((0, -8, 7)), 500, col=(0.9, 0.95, 1.0), size=8, rot=(48, 0, 0), name="m_fill")

# ================================================================ K: the slow dock
K = V((3000, 0, 0)); ground(K, (400, 240), M("#6a6c70", rough=0.9), name="k_lot"); SP = 3.8
dock_face(K + V((0, 14, 0)), n=9, spacing=SP, h=9.5, col="#8f9aa8", lit=False, open_door=None, name="k_dock"); board(K + V((-1, 13.8, 7.0)), 13, 1.3, ["REDFIELD GROCERY"], bg="#7a1a1a", fg="#f4f4f0", emit=0.4, name="k_sign")
semi(K + V((0, 14 - 1.0 - 7.0, 0)), yaw=-90, name="k_rig", driver=False, **{**RIG})
for k, i in enumerate((-3, -2, 2, 3)): d = rk_trucks.fleet(k + 4); d["length"] = 14.6; d["trailer_type"] = "van" if d["trailer_type"] == "flatbed" else d["trailer_type"]; semi(K + V((i * SP, 14 - 1.0 - 13.6, 0)), yaw=-90, name=f"k_p{k}", lights_on=False, driver=False, **d)
counter(K + V((4.0, 2.6, 2.5)), ["HOUR 9", "HOUR 10", "HOUR 11", "HOUR 12", "HOUR 13"], [L(6) - 0.5] + [L(6) + 0.5 + k * 0.5 for k in range(4)], w=2.5, h=1.0, fg="#ff6a5a", t_end=END, name="k_ck"); [cyl(0.05, 2.5, K + V((4.0 + sx, 2.66, 0)), M("#8a9098", rough=0.4, metal=0.7), name="k_post") for sx in (-1, 1)]
dK = Person("danaK", at=K + V((3.6, 0.6, 0)), yaw=0, **DANA); dK.pose(0, "hips"); dK.expr(0, "worried"); dK.look(L(6) + 0.6, yaw=25, pitch=-8, dur=0.25); dK.pose(W("Dana's") - 0.2, "shrug"); dK.expr(W("Dana's") - 0.2, "sad"); dK.look(W("Dana's"), yaw=0, dur=0.2)
fk = forklift(K + V((9, 8, 0)), yaw=180, name="k_fk"); key(fk["root"], L(6) - 1, loc=K + V((14, 4.5, 0))); key(fk["root"], L(7) + 1, loc=K + V((5.5, 4.5, 0))); lin(fk["root"])
for k, (x, y, yw) in enumerate(((7.2, 7.0, 200), (-4.0, 1.0, 40), (-2.9, 0.4, 230), (9.5, 1.5, 170))): folk(f"k_f{k}", K + V((x, y, 0)), yw, k + 11, hat=["hardhat", "cap", None, "hardhat"][k], hat_color=["#f2c230", "#0069ff", "#1d2a44", "#f4f4f0"][k])
for k in range(5): cone(K + V((6.4 + k * 1.1, -1.5, 0)), name="k_cone")

# ================================================================ cameras: one flow() per place
flow(0.0, L(2), [(0.0, SG + V((2.6, -3.0, 0.9)), SG + V((0.1, 0, 1.75)), 17), (0.9, SG + V((0.7, -4.6, 1.4)), SG + V((0.0, 0, 1.7)), 17), (1.55, SG + V((-0.9, -4.7, 1.6)), SG + V((-0.4, 0, 1.65)), 17), (2.5, Y + V((5.6, -3.6, 1.5)), Y + V((4.6, 0.8, 1.45)), 17),
                 (3.4, Y + V((3.0, -4.5, 1.6)), Y + V((2.3, 1.0, 1.6)), 17), (4.2, Y + V((0.6, -4.6, 1.7)), Y + V((2.1, 1.0, 1.65)), 17), (L(2), Y + V((-2.8, -4.8, 3.0)), Y + V((1.5, 1.6, 1.8)), 17)])
flow(L(2), L(6), [(L(2), Q + V((-7, -15, 17)), Q + V((0, 0, 0)), 18), (L(2) + 1.5, P0 + V((-2.4, -5.2, 7.0)), P0 + V((0, 0.0, 0)), 19), (W("longer"), P0 + V((-3.0, -3.8, 4.6)), P0 + V((0, -0.2, 0.1)), 19),
                  (W("reaches"), P0 + V((0.4, -4.6, 4.6)), P0 + V((0.3, -0.4, 0.1)), 19), (L(4) - 0.2, P0 + V((3.0, -3.8, 3.6)), P0 + V((0.4, -0.2, 0.3)), 19),
                  (L(4) + 1.2, CK + V((1.8, -5.4, 1.7)), CK + V((0.1, 0, 1.4)), 19), (L(5) - 0.2, CK + V((-0.4, -5.0, 1.5)), CK + V((0.3, 0, 1.5)), 19), (L(5) + 1.0, SK + V((-1.2, -5.8, 0.8)), SK + V((0, 0, 1.0)), 19), (L(6), SK + V((1.5, -5.8, 1.4)), SK + V((0, 0, 1.0)), 19)])
flow(L(6), L(7), [(L(6), K + V((-3.6, -10.5, 5.2)), K + V((0.8, 4, 2.4)), 17), (L(6) + 1.1, K + V((1.6, -6.0, 2.3)), K + V((3.4, 1.4, 2.2)), 17), (L(6) + 2.2, K + V((4.4, -4.6, 1.9)), K + V((3.8, 1.2, 2.1)), 17), (L(7), K + V((6.8, -5.2, 2.4)), K + V((3.8, 1.2, 2.1)), 17)])
flow(L(7), DUR, [(L(7), Y + V((13.4, -4.6, 1.2)), Y + V((3.0, 3.0, 1.8)), 17), (24.1, SG + V((1.9, -5.0, 1.6)), SG + V((-0.7, 0, 1.7)), 17), (25.4, SG + V((-1.5, -5.7, 1.7)), SG + V((-0.9, 0, 1.55)), 17),
                 (L(8) + 0.4, Y + V((-0.6, -5.6, 2.2)), CA + V((1.6, 0, 2.5)), 17), (L(8) + 1.6, CA + V((-0.4, -5.9, 2.5)), CA + V((0.3, 0, 2.7)), 17), (29.5, CA + V((2.4, -6.0, 2.3)), CA + V((2.6, 0, 2.4)), 17),
                 (T9 + 0.9, Y + V((3.0, -4.0, 1.7)), Y + V((2.7, 1.0, 1.7)), 17), (T9 + 2.4, Y + V((1.8, -4.4, 1.9)), Y + V((2.0, 1.0, 1.7)), 17), (L(10) + 0.2, SG + V((-1.8, -7.0, 1.9)), SG + V((-1.0, -1.0, 1.9)), 17), (DUR, SG + V((-0.7, -6.5, 2.0)), SG + V((-1.0, -1.0, 2.0)), 17)])
