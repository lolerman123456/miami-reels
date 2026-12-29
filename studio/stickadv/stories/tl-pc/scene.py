# tl-pc: "Zero hours left" (TruLoader, Dec 29) -- personal conveyance, FMCSA guidance 395.8 Q26 (83 FR 26377): off-duty driving to the first safe
# rest spot after loading/unloading, laden is fine, no federal mile limit, the carrier may limit or ban it; passing open parking to get closer
# to the next stop is work. Dana fictional. L2, Jett. One flow() take per place, daylight.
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
DANA = dict(outfit="#c8352f", hair="#a86b34", hair_style="bun", hat=None, seed=1501, patches=("tag",), tag_text="DANA")
RIG = dict(model="longnose", sleeper=1.2, cab="#1f5fbf", stripe="#f4f4f0", trailer_type="flatbed", load="coils")
END = DUR + 1; T1, T2, T3, T4, T5, T6, T7, T8, T9 = [L(i) for i in range(1, 10)]
def dg(o): return o["root"] if isinstance(o, dict) else o
POST = M("#8a9098", rough=0.4, metal=0.7)
def stand(at, vals, times, w, h, z, name, t_end=END, fg="#f2c230", title=None, col="#0069ff"):
    """a ticking counter on two posts, with an optional coloured title board on top"""
    o = V(at); counter(o + V((0, 0, z)), vals, times, w=w, h=h, fg=fg, t_end=t_end, name=name)
    for sx in (-w * 0.38, w * 0.38): cyl(0.055, z, o + V((sx, 0.05, 0)), POST, name=name + "_p")
    if title: board(o + V((0, 0.02, 0)), w, 0.7, [title], bg=col, fg="#ffffff", emit=0.5, depth=0.08, post=z + h + 0.08, name=name + "_h")

# ================================================================ A: the shipper's dock (zero hours, the log, the lost day)
A = V((0, 0, 0)); ground(A, (500, 300), M("#5a5d62", rough=0.9), name="a_lot"); dock_face(A + V((3, 21, 0)), n=13, spacing=3.8, h=10, col="#9a8f7c", lit=False, open_door=None, name="a_dock")
for k, i in enumerate((-4, -2, 0, 2, 4)): semi(A + V((3 + i * 3.8, 12.8, 0)), yaw=-90, name=f"a_p{k}", lights_on=False, driver=False, **{**rk_trucks.fleet(k + 3), "trailer_type": "van", "length": 8.0, "trailer": ["#f0efe9", "#c4552d", "#d9dadc", "#e2d9c0", "#f0efe9"][k]})
rig = semi(A + V((0, 0, 0)), name="a_rig", **RIG); TS = 3.4; X0, X1 = -5.0, 7.0
t = -1.0
while t <= TS + 0.6:
    u = max(0.0, min(1.0, t / TS)); x = X0 + (X1 - X0) * (1 - (1 - u) ** 2) if t >= 0 else X0 + (X1 - X0) * 2 / TS * t
    key(rig["root"], t, loc=(x, 4.4, 0)); t += 1 / 30
key(rig["root"], END, loc=(X1, 4.4, 0)); lin(rig["root"]); drive_rig(rig, bounce=1.1); wheel_spray(rig, "dust", 0.0, 2.6, rate=16)
stand(A + V((0, 0.3, 0)), ["0 HOURS LEFT"], [-1], 3.9, 1.15, 1.55, "a_zero", fg="#ff5a4a")
# the logbook tablet
TB = A + V((6.6, 0.4, 0)); SCR = emit_mat("a_scr", (0.02, 0.035, 0.07), 1.0)
box((3.7, 0.16, 2.75), TB + V((0, 0.1, 0.75)), M("#15171c", rough=0.3, metal=0.5), bevel=0.10, seg=5, name="a_tab"); box((3.44, 0.02, 2.5), TB + V((0, 0.012, 0.88)), M("#0c1220", rough=0.4, emit=0.05), bevel=0.0, name="a_tscr"); [cyl(0.06, 0.8, TB + V((sx, 0.12, 0)), POST, name="a_tp") for sx in (-1.3, 1.3)]
text("YOUR LOG", TB + V((0, -0.03, 3.02)), 0.27, M("#9fb4d8", rough=0.4, emit=0.8), font=FONT, name="a_tt")
ROWZ = {"DRIVING": 2.42, "ON DUTY": 1.80, "OFF DUTY": 1.18}
for nm, z in ROWZ.items(): text(nm, TB + V((0, -0.05, z)), 0.36, M("#ffffff", rough=0.4, emit=0.9), font=FONT, extrude=0.004, name="a_row")
TOFF = W("off", 1, T1) - 0.05
h1 = box((3.2, 0.02, 0.54), TB + V((0, -0.004, ROWZ["DRIVING"] + 0.0)), M("#8a5a10", rough=0.5, emit=0.35), bevel=0.0, origin="center", name="a_h1"); vis(h1, [(-1, TOFF)])
h2 = box((3.2, 0.02, 0.54), TB + V((0, -0.004, ROWZ["OFF DUTY"] + 0.0)), M("#0f8a45", rough=0.5, emit=0.6), bevel=0.0, origin="center", name="a_h2"); vis(h2, [(TOFF, END)]); pop(h2, TOFF, 0.18)
pcb = board(TB + V((0, 0.32, 0)), 3.9, 0.95, ["PERSONAL", "CONVEYANCE"], bg="#f2c230", fg="#111215", emit=0.6, depth=0.12, post=3.6, name="a_pc"); pcg = group("a_pcg", [pcb], at=TB + V((0, 0, 4.0))); vis(pcg, [(W("personal") - 0.08, END)]); pop(pcg, W("personal") - 0.08)
# the day at the dock: 4 AM to 6 PM is the 14-hour window
tk = [T2 - 0.4, W("held"), W("all", 1, T2), W("day", 1, T2), W("ran") - 0.05]
stand(A + V((13.0, 0.4, 0)), ["4 AM", "9 AM", "1 PM", "5 PM", "6 PM"], tk, 2.8, 1.05, 1.5, "a_day", title="AT THE DOCK", col="#e07a2e")
stand(A + V((16.4, 0.4, 0)), ["14 HRS", "9 HRS", "5 HRS", "1 HR", "0 HRS"], tk, 2.8, 1.05, 1.5, "a_win", title="YOUR CLOCK", col="#0069ff", fg="#ff5a4a")
dA = Person("danaA", at=A + V((3.7, -0.1, 0)), yaw=0, **DANA); dA.expr(0, "happy"); dA.pose(0, "hips"); dA.look(T1 - 0.3, yaw=25); dA.pose(W("driving", 1, T1), "point"); dA.expr(TOFF, "grin")
dA.jump(6.7, A + V((10.4, -0.5, 0))); dA.walk(T2 - 0.3, W("ran") - 0.4, A + V((14.7, -0.5, 0))); dA.yaw.set(W("ran") - 0.4, 0.0, 0.2); dA.expr(T2, "worried"); dA.look(W("day", 1, T2), yaw=25); dA.pose(W("ran"), "facepalm"); dA.expr(W("ran"), "shocked")
forklift(A + V((14.5, 6.2, 0)), yaw=200, name="a_fk"); [cone(A + V((19.0 + k * 0.9, 1.4 + (k % 2) * 0.4, 0)), name="a_cone") for k in range(3)]
for k, (x, y, yw) in enumerate(((12.4, 5.6, 30), (17.6, 5.2, -40), (-4.6, 8.2, 20), (19.6, 6.4, 210), (-3.4, 8.6, 200))): folk(f"a_f{k}", A + V((x, y, 0)), yw, k + 11, hat=["hardhat", None, "hardhat", "cap", None][k], hat_color=["#f2c230", "#0069ff", "#f4f4f0", "#c8352f", "#0069ff"][k])

# ================================================================ B: the road (first safe place, loaded, no mile limit)
B = V((0, 3000, 0)); before = set(bpy.data.objects); country(B, seed=5); freeway(B, 2, name="b_fw")
for o in [o for o in bpy.data.objects if o not in before and o.name.startswith(("cy_bush", "cy_tree")) and (-20 < o.location.y - B.y < 0 or not -170 < o.location.x < 260)]: bpy.data.objects.remove(o)
box((900, 5.4, 0.03), B + V((0, -7.7, 0)), M("#77706a", rough=0.97), bevel=0.0, name="b_sh"); stones(B + V((60, -10.0, 0.02)), (150, 1.6), 1700, seed=6)
VB = 19.0; br = semi(V((0, 0, 0)), name="b_rig", **RIG); mover(br["root"], -VB * T3, -1.85, VB, B, T3 - 0.6, T5 + 0.5); drive_rig(br, bounce=1.2)
BX = lambda t: V((VB * (t - T3), 3000 - 1.85, 0))
for k, (dx, col) in enumerate(((-34, 0), (30, 3), (62, 5))): cs = sedan(CARS[col], at=(0, 0, 0), name=f"b_c{k}"); mover(dg(cs), dx - 23 * T3, 1.85, 23, B, T3 - 0.6, T5 + 0.5)
board(B + V((34, -7.0, 0)), 3.6, 2.0, ["TRUCK", "PARKING", "2 MILES"], bg="#0a4fb0", fg="#ffffff", emit=0.4, post=2.0, depth=0.08, name="b_pk")
SB = B + V((78, -7.0, 0)); stand(SB, ["? MILES", "NONE"], [-1, W("no", 1, T4) - 0.05], 3.3, 1.15, 1.6, "b_fed", title="FEDERAL LIMIT", col="#0f7a3d", fg="#46ff8a")
stand(SB + V((4.3, 0, 0)), ["YES?", "50 MILES", "BANNED"], [-1, W("company") - 0.05, W("ban") - 0.05], 3.3, 1.15, 1.6, "b_co", title="YOUR COMPANY", col="#c8352f")

# ================================================================ C: the diner
C = V((0, 6000, 0)); ground(C, (700, 400), M("#6a8f42", rough=0.95), name="c_ground"); box((90, 44, 0.03), C + V((0, 8, 0)), M("#4a4c50", rough=0.9), bevel=0.0, name="c_lot")
store(C + V((2, 15, 0)), w=16, d=9, h=4.8, sign="DINER", col="#c8352f"); semi(C + V((-9.5, 6.5, 0)), yaw=25, name="c_rig", **{**RIG, "trailer_type": None, "driver": False}); pickup(C + V((12.5, 7.5, 0)), yaw=160, col="#2f8a52", name="c_pk", beams=False)
for k in range(46): pine(C + V((-90 + k * 4, 40 + (k * 7) % 17, 0)), h=8 + k % 6, name="c_pine")
for sx in (-1, 1):
    q = C + V((4.4 + sx * 1.7, 5.6, 0)); cyl(0.55, 0.05, q + V((0, 0, 0.75)), M("#f4f4f0", rough=0.4), seg=28, name="c_tb"); cyl(0.05, 0.75, q, POST, name="c_tl"); cyl(0.32, 0.4, q + V((0.1, 0.9, 0)), M("#c8352f", rough=0.5), seg=20, name="c_st")
board(C + V((2.9, 1.2, 0)), 3.0, 1.1, ["DINNER RUN", "= OFF DUTY"], bg="#0f7a3d", fg="#ffffff", emit=0.5, depth=0.08, post=1.5, name="c_b"); okc = mark(C + V((2.9, 0.9, 3.1)), ok=True, size=1.2, name="c_ok"); vis(okc, [(W("That", 1, T5) - 0.05, END)]); pop(okc, W("That", 1, T5) - 0.05)
dC = Person("danaC", at=C + V((-3.6, 0.6, 0)), yaw=60, **DANA); dC.expr(0, "happy"); dC.walk(T5 - 0.2, W("That", 1, T5), C + V((0.5, 0.4, 0))); dC.yaw.set(W("That", 1, T5), 0.0, 0.2); dC.expr(W("That", 1, T5), "grin")
bg = V((0, 0, 0)); BUN = M("#d9984a", rough=0.7); sand = group("c_bgr", [ball(0.15, bg + V((0, 0, 0.05)), BUN, scale=(1, 1, 0.55), name="c_bun", seg=24), cyl(0.155, 0.035, bg + V((0, 0, 0.02)), M("#4fa03a", rough=0.8), seg=24, name="c_let"), cyl(0.15, 0.05, bg + V((0, 0, -0.03)), M("#6a3a22", rough=0.8), seg=24, name="c_meat"), cyl(0.145, 0.05, bg + V((0, 0, -0.08)), BUN, seg=24, name="c_bun2")], at=bg)
dC.hold("R", sand, offset=(0, -0.08, 0.10)); [key(sand, t, scale=(s_, s_, s_)) for t, s_ in ((-1, 0.001), (W("That", 1, T5) - 0.12, 0.001), (W("That", 1, T5) + 0.06, 1.9), (W("That", 1, T5) + 0.16, 1.6))]; dC.pose(W("That", 1, T5), "hold")
for k, (x, y, yw) in enumerate(((3.6, 6.6, 200), (7.2, 6.4, 150), (-2.0, 8.2, 30), (9.4, 5.0, 200))): folk(f"c_f{k}", C + V((x, y, 0)), yw, k + 17)

# ================================================================ D: the open truck stop (the trap, the right way, the cheat sheet)
D = V((0, 9000, 0)); ground(D, (900, 500), M("#5f8f3a", rough=0.95), name="d_ground"); freeway(D, 2, length=700, name="d_fw"); box((120, 46, 0.03), D + V((22, 30, 0)), M("#4a4c50", rough=0.9), bevel=0.0, name="d_lot"); box((700, 2.6, 0.03), D + V((0, 6.4, 0)), M("#77706a", rough=0.97), bevel=0.0, name="d_sh")
store(D + V((10, 44, 0)), w=26, d=10, h=5.2, sign="TRUCK STOP", col="#0069ff"); canopy(D + V((-20, 34, 0)), w=20, d=10, h=6, col="#e0561f"); [pump(D + V((-26 + k * 4.5, 34, 0))) for k in range(4)]
for k, (x, f) in enumerate(((-9, 1), (-4.4, 3), (4.8, 0), (9.4, 7), (18.6, 4), (23.2, 6), (50.0, 5), (54.6, 2))): semi(D + V((x, 27, 0)), yaw=-90, name=f"d_p{k}", lights_on=False, driver=False, **rk_trucks.fleet(f))
semi(D + V((38.5, 13.0, 0)), name="d_rig", **{**RIG, "driver": False})
for k in range(70): pine(D + V((-130 + k * 4.4, 62 + (k * 7) % 21, 0)), h=8 + k % 6, name="d_pine")
VD = 24.0; TP = W("open", 1, T7) - 0.45; bad = semi(V((0, 0, 0)), name="d_bad", logo=False, **{**rk_trucks.fleet(6), "cab": "#8a1f2a"}); mover(bad["root"], -VD * TP, -1.85, VD, D, T6 - 0.5, T8 + 0.5); drive_rig(bad, bounce=1.2); wheel_spray(bad, "dust", T6, T7 + 1.6, rate=14)
BD = lambda t: V((VD * (t - TP), 9000 - 1.85, 0))
board(D + V((0.5, 6.4, 0)), 4.6, 2.5, ["TRUCK STOP", "OPEN SPOTS"], bg="#0a4fb0", fg="#ffffff", emit=0.5, post=1.9, depth=0.1, name="d_open")
xm = mark(D + V((2.6, 6.0, 4.3)), ok=False, size=1.7, name="d_x"); vis(xm, [(W("to", 1, T7) - 0.12, END)]); pop(xm, W("to", 1, T7) - 0.12)
board(D + V((10.5, 6.4, 0)), 4.2, 2.3, ["NEXT PICKUP", "60 MILES"], bg="#0f7a3d", fg="#ffffff", emit=0.5, post=1.9, depth=0.1, name="d_np")
stand(D + V((17.6, 6.4, 0)), ["OFF DUTY", "DRIVING"], [-1, W("work") - 0.05], 3.8, 1.35, 1.7, "d_log", title="HOW IT COUNTS", col="#c8352f", fg="#ff5a4a")
DN = D + V((29.0, 6.9, 0)); dD = Person("danaD", at=DN, yaw=0, **DANA); dD.expr(0, "happy"); dD.liven(0, T8 - 0.2, every=0.9, seed=4); dD.pose(T8, "raise"); dD.expr(T8, "grin"); dD.pose(W("open", 1, T8), "point"); dD.look(W("open", 1, T8), yaw=30)
board(D + V((25.9, 7.2, 0)), 2.7, 1.5, ["FIRST", "OPEN SPOT"], bg="#0f7a3d", fg="#ffffff", emit=0.5, post=1.5, depth=0.08, name="d_fo"); okd = mark(D + V((25.9, 6.9, 3.6)), ok=True, size=1.2, name="d_ok"); vis(okd, [(W("first", 1, T8) - 0.05, END)]); pop(okd, W("first", 1, T8) - 0.05)
pg = phone(V((0, 0, 0)), screen="TruLoader", name="d_ph"); dD.hold("R", pg, offset=(0, -0.06, 0.10)); TF = W("finds"); [key(pg, t, scale=(s_, s_, s_)) for t, s_ in ((-1, 0.001), (TF - 0.12, 0.001), (TF + 0.06, 2.4), (TF + 0.16, 2.2))]; dD.pose(TF, "hold"); dD.look(TF, yaw=0); dD.pose(W("One", 1, T8) + 0.3, "hold2"); dD.pose(T9, "raise")
PB = D + V((32.2, 7.2, 0)); b2 = board(PB, 2.9, 1.3, ["ONE SEARCH.", "MULTIPLE", "LOAD BOARDS."], bg="#0b2f6b", fg="#ffffff", emit=0.6, post=1.35, name="d_plug"); lg = logo(PB + V((0, -0.08, 3.04)), 0.9, name="d_plogo"); g2 = group("d_plugg", [b2, lg], at=PB + V((0, 0, 1.9))); vis(g2, [(W("TruLoader") - 0.1, END)]); pop(g2, W("TruLoader") - 0.1)
CH = D + V((37.0, 6.9, 0)); ch = cheat_card(CH, "0 HOURS LEFT?", ["1. LOG IT OFF DUTY", "2. FIRST SAFE SPOT", "3. LOADED IS OK", "4. ASK YOUR COMPANY"], w=3.9, post=0.75, name="d_cheat"); vis(ch, [(T9 - 0.5, END)]); pop(ch, T9 - 0.5, 0.3)
for k, (x, y, yw) in enumerate(((24.0, 10.2, 30), (34.0, 10.0, 200), (14.0, 10.5, 180), (6.0, 11.0, 20), (41.0, 9.4, 190), (22.8, 10.8, 200))): folk(f"d_f{k}", D + V((x, y, 0)), yw, k + 23, hat=["cap", None, None, "flatcap", "cap", None][k])

# ================================================================ cameras: one flow() per place
flow(0.0, T3, [(0.0, A + V((-1.6, -5.2, 1.4)), A + V((-0.2, 0.5, 2.0)), 17), (1.0, A + V((0.6, -5.6, 1.9)), A + V((0.3, 0.5, 2.1)), 17), (2.3, A + V((3.2, -6.2, 2.2)), A + V((2.6, 0.5, 2.0)), 17), (W("personal") + 0.15, A + V((5.6, -6.6, 1.8)), A + V((6.0, 0.4, 2.7)), 17), (W("off", 1, T1), A + V((7.6, -5.4, 2.0)), A + V((6.6, 0.4, 2.1)), 17),
                (W("held"), A + V((11.6, -5.8, 1.7)), A + V((12.3, 0.4, 2.0)), 17), (W("ran"), A + V((14.6, -5.9, 2.2)), A + V((14.8, 0.4, 2.1)), 17), (T3, A + V((16.6, -5.2, 1.8)), A + V((15.9, 0.4, 2.1)), 17)])
flow(T3, T5, [(T3, (BX, V((11.0, -7.6, 1.6))), (BX, V((1.5, 0, 1.9))), 17), (T3 + 1.0, (BX, V((6.0, -9.8, 2.2))), (BX, V((0.5, 0, 1.9))), 17), (W("rest"), (BX, V((1.0, -10.4, 2.8))), (BX, V((-1.5, 0, 1.9))), 17), (W("load", 1, T3), (BX, V((-3.0, -8.6, 3.2))), (BX, V((-6.5, 0, 1.7))), 17),
                 (W("no", 1, T4) + 0.05, SB + V((-1.6, -7.0, 2.0)), SB + V((0.2, 0, 2.2)), 17), (W("company"), SB + V((2.6, -6.4, 1.7)), SB + V((3.0, 0, 2.2)), 17), (T5, SB + V((5.4, -5.8, 2.1)), SB + V((4.3, 0, 2.3)), 17)])
flow(T5, T6, [(T5, C + V((-3.4, -5.2, 1.5)), C + V((-1.6, 0.8, 1.6)), 17), (T5 + 1.0, C + V((0.0, -6.4, 2.0)), C + V((1.3, 0.8, 1.8)), 17), (T6, C + V((3.6, -6.3, 1.6)), C + V((2.2, 0.8, 1.8)), 17)])
flow(T6, DUR, [(T6, D + V((-13.0, -9.5, 1.6)), (BD, V((1.0, 0, 1.9))), 17), (W("trap") + 0.2, D + V((-7.0, -10.0, 2.0)), (BD, V((-1.0, 0, 2.0))), 17), (W("truck", 1, T7) + 0.15, D + V((-2.4, -7.6, 2.4)), D + V((0.0, 6.4, 2.9)), 17), (W("closer"), D + V((0.4, -5.6, 2.4)), D + V((1.0, 6.4, 3.1)), 17), (W("pickup") + 0.12, D + V((9.4, -3.6, 2.1)), D + V((10.6, 6.4, 2.8)), 17), (W("work"), D + V((16.2, -1.6, 2.0)), D + V((17.2, 6.4, 2.6)), 17), (W("driving", 1, T7) + 0.2, D + V((19.2, -0.6, 2.3)), D + V((18.2, 6.4, 2.6)), 17),
                 (W("open", 1, T8), D + V((26.6, 0.6, 1.8)), D + V((27.2, 6.9, 1.9)), 17), (W("TruLoader") + 0.1, D + V((30.2, 0.9, 1.7)), D + V((30.5, 7.0, 1.8)), 17), (W("across"), D + V((32.6, 0.8, 2.0)), D + V((31.6, 7.0, 1.9)), 17), (T9 - 0.1, D + V((36.2, 0.0, 1.8)), D + V((36.95, 6.9, 2.0)), 17), (DUR, D + V((37.3, 0.7, 2.0)), D + V((37.0, 6.9, 2.0)), 17)])
