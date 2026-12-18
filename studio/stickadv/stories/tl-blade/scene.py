# tl-blade: "The 200 Foot Load" (TruLoader, Dec 18) -- a wind turbine blade haul with pilot cars. 3D route, dawn + day.
import math, os, json, random
from mathutils import Vector as V, Matrix
from rk import *
import rk
from char3d import Person

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, "timing.json")))
WORDS = [(w["w"], w["s"], w["e"]) for l in TM["lines"] for w in l["words"]]
def W(word, k=1, after=0.0):
    n = 0
    for (w, s, e) in WORDS:
        if s >= after and w.lower().strip(".,?!") == word.lower().strip(".,?!"):
            n += 1
            if n == k: return s
    raise KeyError(word)
DUR = round(TM["video_end"], 2)
setup(dur=DUR)
from rk_modern import *
day_sky(top=(0.14, 0.3, 0.78), horizon=(0.95, 0.72, 0.5), warm=0.55, strength=0.7)

def vis(ob, windows, kids=True):
    obs = [ob] + (list(ob.children_recursive) if kids else [])
    for o in obs:
        key(o, -1, hide=True)
        for a, b in windows: key(o, a, hide=False); key(o, b, hide=True)
    rk._const(obs)

def flash(mat, period=0.4, hi=14.0, lo=1.0):
    for t in [x * period for x in range(int(DUR / period) + 1)]: kmat(mat, t, hi if int(t / period) % 2 == 0 else lo)

PRAIRIE = M("#9c9a5a", rough=0.95)
BL = 62.0
# ============================================================== SET A: dawn on the prairie -- the convoy
A = V((0, 0, 0))
ground(A, (900, 500), PRAIRIE, name="a_ground")
road(A, length=900, axis="x", name="a_road")
for k in range(10):
    r = random.Random(k); x = -300 + k * 70 + r.uniform(-20, 20)
    box((r.uniform(60, 120), r.uniform(30, 60), r.uniform(18, 40)), A + V((x, 220 + r.uniform(0, 60), 0)), M("#b5765a", rough=0.9), bevel=4.0, name="a_mesa")
for k in range(7): wind_turbine(A + V((-200 + k * 70, 160 + (k % 2) * 30, 0)), h=70, blade=35, name=f"a_wt{k}", spin_from=0, spin_to=DUR, rps=0.12)
for x in range(-300, 320, 40): utility_pole(A + V((x, -9, 0)), h=8)
fence(A + V((-300, 8, 0)), A + V((300, 8, 0)), posts=60)
tufts(A + V((0, 14, 0)), (500, 10), n=220, seed=2, name="a_tuft"); tufts(A + V((0, -14, 0)), (500, 10), n=220, seed=3, name="a_tuft")
board(A + V((60, -7, 0)), 3.4, 1.6, ["OVERSIZE LOAD", "AHEAD"], yaw=180, bg="#f2c230", fg="#111111", post=1.8, name="a_ahead")
rig = blade_rig(A + V((-150, -1.9, 0)), yaw=0, cab="#1769ff", length=BL, name="rig")
front = pilot_car(A + V((-110, -1.9, 0)), yaw=0, col="#f4f4f0", name="pfront"); flash(front["bar"])
rear = pilot_car(A + V((-235, -1.9, 0)), yaw=0, col="#f4f4f0", name="prear"); flash(rear["bar"], 0.45)
X0, X1 = -150, 150            # convoy (rig front) x at t=0 and at the end of line 1; 40 m gap ahead, 85 m behind (past the blade tip)
for d, off in ((rig, 0), (front, 40), (rear, -85)):
    key(d["root"], -1, loc=A + V((X0 + off, -1.9, 0))); key(d["root"], W("Meet"), loc=A + V((X1 + off, -1.9, 0)))
    key(d["root"], W("And") - 0.01, loc=A + V((-260 + off, -1.9, 0))); key(d["root"], W("Then"), loc=A + V((-60 + off, -1.9, 0)))
    ad = d["root"].animation_data
    if ad and ad.action:
        for fc in rk._fcurves(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
semiN = semi(A + V((250, 1.9, 0)), yaw=180, cab="#c8352f", trailer="#e6e4de", name="normal")
key(semiN["root"], -1, loc=A + V((250, 1.9, 0))); key(semiN["root"], W("Some") - 0.2, loc=A + V((120, 1.9, 0))); key(semiN["root"], W("Meet"), loc=A + V((-80, 1.9, 0)))
sun(A + V((0, 0, 50)), energy=3.4, rot=(-12, 0, 100), col=(1.0, 0.72, 0.45), name="a_sun")
light("AREA", A + V((0, -60, 40)), 9000, col=(0.7, 0.78, 1.0), size=80, rot=(50, 0, 0), name="a_fill")
cmp_board = board(A + V((40, -16, 0)), 5.0, 1.4, ["200+ FT", "VS 70 FT SEMI"], yaw=0, bg="#1d2a44", fg="#f2c230", post=3.0, name="a_cmp")
vis(cmp_board, [(W("longer") - 0.2, W("Meet"))])

# ============================================================== SET G: the yard -- meet Luis
G = V((2000, 0, 0))
box((200, 120, 0.05), G + V((0, 0, -0.05)), M("#8d8a83", rough=0.8), bevel=0.0, name="g_lot")
rigG = blade_rig(G + V((30, 0, 0)), yaw=0, cab="#1769ff", length=BL, name="rigG")
for k in range(4): turbine_blade(G + V((-40 + k * 2, 14 + k * 5, 1.0)), length=BL, name=f"g_spare{k}")
for k in range(3): cyl(2.2, 20, G + V((-60 + k * 9, -24, 2.2)), M("#f2f2ee", rough=0.4), rot=(0, 90, 0), seg=32, name="g_towerseg")
warehouse(G + V((0, 40, 0)), w=90, d=20, h=12, col="#7d838a", doors=5, sign="BLADE YARD", name="g_wh")
for k in range(6): cone(G + V((-10 + k * 6, -4.6, 0)), name="g_cone")
sun(G + V((0, 0, 50)), energy=3.2, rot=(-14, 0, 110), col=(1.0, 0.74, 0.48), name="g_sun")
light("AREA", G + V((0, -60, 40)), 9000, col=(0.7, 0.78, 1.0), size=80, rot=(50, 0, 0), name="g_fill")
luis = Person("luis", at=G + V((24, -3.6, 0)), yaw=-20, outfit="#3d6fb5", hair="#2a1a12", hat="cap", hat_color="#f2c230", seed=12, tag_text="LUIS", trim="#f4f4f0")
luis.expr(0, "happy"); luis.pose(0, "wave", dur=0.01); luis.say(W("Meet"), W("Luis") + 0.4)
luis.walk(W("His"), W("carry") + 0.2, G + V((-8, -3.6, 0)), hz=1.5); luis.pose(W("stretches"), "point", side=-1); luis.look(W("stretches"), yaw=60); luis.expr(W("accordion"), "grin")
cup = cyl(0.05, 0.12, V((0, 0, 0)), M("#f4f4f0", rough=0.5), seg=16, name="g_cup"); luis.hold("R", cup, offset=(0, -0.05, 0.02))
for i in range(3):
    p = Person(f"g_w{i}", at=G + V((-18 + i * 14, -6.5 - (i % 2), 0)), yaw=(i - 1) * 30, outfit=["#f2c230", "#e07a2e", "#f2c230"][i], hair="#3a2a1e", hat="hardhat", hat_color="#f4f4f0", seed=40 + i, patches=("tag",), tag_text="")
    p.pose(0, ["hold", "point", "cross"][i], dur=0.01); p.expr(0, ["neutral", "talk", "happy"][i]); p.say(12.5 + i, 15 + i)

# ============================================================== SET B: the permit office
B = V((1000, 0, 0))
box((14, 12, 0.05), B + V((0, 3, -0.05)), M("#7a6a5a", rough=0.4, spec=0.5), bevel=0.0, name="b_floor")
box((14, 0.3, 4.2), B + V((0, 9, 0)), M("#d5d9dd", rough=0.8), bevel=0.0, name="b_wallN")
for sx in (-1, 1): box((0.3, 12, 4.2), B + V((sx * 7, 3, 0)), M("#cfd4d8", rough=0.8), bevel=0.0, name="b_wall")
box((6, 1.0, 1.1), B + V((0, 4.5, 0)), M("#5a6470", rough=0.5), bevel=0.03, name="b_counter")
box((6.2, 1.2, 0.06), B + V((0, 4.5, 1.1)), M("#7a5a3e", rough=0.45), bevel=0.01, name="b_countertop")
board(B + V((0, 8.8, 2.4)), 5.4, 2.4, ["PERMIT #4471", "ROUTE: US-287 > SH-114", "RIGHT LANE ONLY", "MOVE 9AM - 3PM"], bg="#f4f2ec", fg="#1d2a44", name="b_permit")
seal = board(B + V((-3.8, 8.8, 2.6)), 1.6, 1.0, ["DOT"], bg="#1d2a44", fg="#f2c230", name="b_seal")
paper = box((0.3, 0.42, 0.01), B + V((0.4, 4.4, 1.14)), M("#f6f1e2", rough=0.7), bevel=0.0, name="b_paper")
stamp = box((0.18, 0.12, 0.08), B + V((0.4, 4.4, 1.6)), M("#c8352f", rough=0.5), bevel=0.01, name="b_stamp")
key(stamp, -1, loc=B + V((0.4, 4.4, 1.6))); key(stamp, W("permit", 1, 19.0) - 0.1, loc=B + V((0.4, 4.4, 1.6))); key(stamp, W("permit", 1, 19.0) + 0.1, loc=B + V((0.4, 4.4, 1.15)))
key(stamp, W("exact"), loc=B + V((0.4, 4.4, 1.6)))
mark = box((0.12, 0.08, 0.003), B + V((0.4, 4.4, 1.15)), M("#c8352f", rough=0.6, emit=0.3), bevel=0.0, name="b_mark"); vis(mark, [(W("permit", 1, 19.0) + 0.1, DUR + 1)])
for x in (-6.2, -5.4): box((0.75, 0.6, 1.4), B + V((x, 7.5, 0)), M("#7d8288", rough=0.35, metal=0.6), bevel=0.02, name="b_cabinet")
light("AREA", B + V((0, 3.5, 3.9)), 650, col=(1, 0.96, 0.9), size=5, name="b_ceil")
clerk = Person("clerk", at=B + V((0.2, 5.6, 0)), yaw=180, outfit="#f4f4f0", hair="#7a4a2a", hair_style="bun", seed=21, trim="#1d2a44", tag_text="DOT")
clerk.pose(0, "press", dur=0.01); clerk.expr(0, "neutral"); clerk.say(W("The", 1, 21.0), W("move") + 0.2); clerk.pose(W("roads"), "point", side=-1); clerk.look(W("roads"), yaw=150)
clerk.expr(W("hours"), "smug")
luisB = Person("luisB", at=B + V((0.0, 3.2, 0)), yaw=0, outfit="#3d6fb5", hair="#2a1a12", hat="cap", hat_color="#f2c230", seed=12, tag_text="LUIS", trim="#f4f4f0")
luisB.pose(0, "hips", dur=0.01); luisB.expr(0, "worried"); luisB.look(W("drive"), yaw=10, pitch=8); luisB.expr(W("permit", 1, 19.0), "determined"); luisB.pose(W("lane"), "chin")
for i in range(2):
    p = Person(f"b_q{i}", at=B + V((-3.5 - i * 1.4, 2.6, 0)), yaw=40, outfit=["#2f8a52", "#c8352f"][i], hair="#3a2a1e", hat="cap" if i else None, hat_color="#1b1d22", seed=60 + i, patches=())
    p.pose(0, ["cross", "hold"][i], dur=0.01); p.expr(0, "neutral"); p.look(W("hours"), yaw=-30)

# ============================================================== SET C: Luis's cab -- the radio
C = V((3000, 0, 0))
DASH = M("#23252b", rough=0.55)
box((3.0, 2.6, 0.05), C, M("#2a2c31", rough=0.8), bevel=0.0, name="c_floor")
box((0.8, 2.6, 1.25), C + V((1.05, 0, 0)), DASH, bevel=0.08, name="c_dash")
box((0.05, 2.5, 1.2), C + V((1.45, 0, 1.25)), GLASS_CLEAR, bevel=0.0, rot=(0, -14, 0), name="c_ws")
for sy in (-1, 1): box((3.0, 0.08, 1.0), C + V((0, sy * 1.3, 0)), M("#3a3d44", rough=0.6), bevel=0.03, name="c_door")
box((3.0, 2.6, 0.08), C + V((0, 0, 2.55)), M("#3a3d44", rough=0.6), bevel=0.03, name="c_ceiling")
box((0.08, 2.6, 2.6), C + V((-1.4, 0, 0)), M("#4a3d33", rough=0.8), bevel=0.0, name="c_back")
torus(0.24, 0.025, C + V((0.62, -0.45, 1.25)), M("#121316", rough=0.4), rot=(0, 62, 0), name="c_wheel")
box((0.1, 0.25, 0.12), C + V((1.0, 0.3, 1.32)), M("#1b1d22", rough=0.4), bevel=0.01, name="c_cb")
ground(C + V((60, 0, -1.2)), (300, 200), PRAIRIE, name="c_out"); road(C + V((60, 0, -1.15)), length=300, axis="x", name="c_road")
pcC = pilot_car(C + V((40, 0, -1.15)), yaw=0, col="#f4f4f0", name="pcC"); flash(pcC["bar"])
key(pcC["root"], -1, loc=C + V((40, 0, -1.15))); key(pcC["root"], DUR, loc=C + V((48, 0, -1.15)))
wire_y = [cyl(0.15, 9, C + V((70, s, -1.2)), M("#4a3a2a", rough=0.9), seg=10, name="c_wirepole") for s in (-8, 8)]
tube([C + V((70, -8, 7.6)), C + V((70, 0, 6.2)), C + V((70, 8, 7.6))], 0.03, M("#111111", rough=0.6), name="c_lowwire")
for k in range(5): wind_turbine(C + V((120 + k * 40, 60 + (k % 2) * 25, -1.2)), h=60, blade=30, name=f"c_wt{k}", spin_from=0, spin_to=DUR, rps=0.12)
sun(C + V((0, 0, 50)), energy=3.0, rot=(-25, 0, 100), col=(1.0, 0.85, 0.65), name="c_sun")
light("AREA", C + V((0.2, 0, 2.45)), 60, col=(1.0, 0.88, 0.7), size=0.8, name="c_dome")
luisC = Person("luisC", at=C + V((-0.1, -0.45, 0.15)), yaw=90, outfit="#3d6fb5", hair="#2a1a12", hat="cap", hat_color="#f2c230", seed=12, tag_text="LUIS", trim="#f4f4f0")
luisC.rise(0, -0.12, 0.01); luisC.pose(0, "hold2", dur=0.01); luisC.expr(0, "determined")
radio = box((0.06, 0.04, 0.11), V((0, 0, 0)), M("#1b1d22", rough=0.4), bevel=0.01, name="c_handset", origin="center"); luisC.hold("R", radio, offset=(0, -0.04, 0.05))
luisC.pose(W("calls") - 0.2, "chin"); luisC.say(W("radio") - 0.3, W("radio") + 0.5); luisC.expr(W("wire"), "worried"); luisC.look(W("wire"), yaw=0, pitch=12)

# ============================================================== SET D: the small town -- over the sidewalk, under the light
D = V((0, 1000, 0))
box((500, 300, 0.05), D + V((0, 0, -0.06)), M("#8d8a83", rough=0.85), bevel=0.0, name="d_ground")
box((500, 5.2, 0.04), D, ASPHALT, bevel=0.0, name="d_street")
for s in (-1, 1):
    box((500, 3.2, 0.18), D + V((0, s * 4.2, 0)), M("#c9c4b8", rough=0.8), bevel=0.0, name="d_sidewalk")
    for k in range(40): box((0.08, 3.2, 0.19), D + V((-200 + k * 10, s * 4.2, 0)), M("#a9a49a", rough=0.8), bevel=0.0, name="d_joint")
side = box((5.2, 120, 0.04), D + V((36, -62, 0)), ASPHALT, bevel=0.0, name="d_sidestreet")
SHOPS = [("DINER", "#c8352f", "#f2e3c9"), ("HARDWARE", "#1d2a44", "#b9c4cf"), ("FEED & SEED", "#2f8a52", "#e8d8b0"), ("POST OFFICE", "#3f5f8a", "#d6d0c4"), ("BARBER", "#7a4fd0", "#e2c9c0"), ("CAFE", "#e07a2e", "#efe3c9")]
for k, (nm, sc, wc) in enumerate(SHOPS):
    x = -60 + k * 17
    if 30 < x < 42: continue
    box((15, 10, 6 + (k % 3) * 1.6), D + V((x, 11, 0)), M(wc, rough=0.8), bevel=0.1, name="d_shop")
    board(D + V((x, 5.95, 4.2)), 7.0, 1.0, [nm], bg=sc, fg="#ffffff", name=f"d_sign{k}")
    box((12, 1.4, 0.12), D + V((x, 5.2, 3.2)), M(sc, rough=0.6), bevel=0.0, rot=(-12, 0, 0), name="d_awning")
    for j in range(2): box((3.0, 0.06, 2.0), D + V((x - 3 + j * 6, 5.97, 0.8)), M("#2a3a4a", rough=0.08, spec=0.8), bevel=0.0, name="d_window")
    box((15, 10, 6), D + V((x, -16, 0)), M(SHOPS[(k + 3) % 6][2], rough=0.8), bevel=0.1, name="d_shopS")
tl = traffic_light(D + V((33, -6.2, 0)), yaw=90, arm=5.6, state="green", name="d_tl")   # pole on the south corner, arm over the street (z 5.8)
diner_glow = emit_mat("d_dinerin", (1.0, 0.85, 0.6), 1.6)
for j in range(2): box((2.9, 0.04, 1.9), D + V((-63 + j * 6, 5.93, 0.85)), diner_glow, bevel=0.0, name="d_dinerglow")
rigD = blade_rig(D + V((-60, 0, 0)), yaw=0, cab="#1769ff", length=BL, name="rigD")
frD = pilot_car(D + V((-20, 0, 0)), yaw=0, col="#f4f4f0", name="frD"); flash(frD["bar"])
reD = pilot_car(D + V((36, -9, 0)), yaw=90, col="#f4f4f0", name="reD"); flash(reD["bar"], 0.45)     # parked across the side street: holds traffic
waitcar = pickup(D + V((36, -18, 0)), yaw=90, col="#c8352f", name="d_waitcar", beams=False)
t0, t1 = W("Then"), W("People") + 1.5
key(rigD["root"], -1, loc=D + V((-20, 0, 0))); key(rigD["root"], t0, loc=D + V((-20, 0, 0))); key(rigD["root"], t1, loc=D + V((60, 0, 0)))
key(frD["root"], -1, loc=D + V((20, 0, 0))); key(frD["root"], t0, loc=D + V((20, 0, 0))); key(frD["root"], t1, loc=D + V((100, 0, 0)))
for d_ in (rigD, frD):
    ad = d_["root"].animation_data
    if ad and ad.action:
        for fc in rk._fcurves(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
crowd = []
for i in range(7):
    x = -50 + i * 6.5 + (i % 2) * 1.5
    if 28 < x < 40: x += 14
    p = Person(f"d_p{i}", at=D + V((x, 5.0 if i % 2 else -5.0, 0.18)), yaw=180 if i % 2 else 0, outfit=["#e07a2e", "#5a6a7a", "#7a4fd0", "#2f8a52", "#c8352f", "#f2c230", "#3f5f8a"][i],
               hair=["#1b1b1b", "#7a4a2a", "#3a2a1e", "#b07a3c"][i % 4], hair_style="bun" if i in (1, 4) else "short", hat="cap" if i % 3 == 0 else None, hat_color="#1b1d22", seed=80 + i, patches=())
    p.pose(0, ["rest", "hips", "hold", "cross", "rest", "chin", "hips"][i], dur=0.01); p.expr(0, "neutral")
    p.look(W("blade", 1, 41.0), yaw=-50, pitch=10); p.expr(W("swings"), "shocked"); p.pose(W("swings"), "raise" if i % 2 else "cross")
    p.expr(W("clapping") - 0.3, "happy")
    crowd.append(p)
inside = []
for i in range(3):
    p = Person(f"d_in{i}", at=D + V((-64 + i * 2.6, 5.2, 0.18)), yaw=0, outfit=["#f4f4f0", "#c8352f", "#2f5d8a"][i], hair="#3a2a1e", hair_style="bun" if i == 1 else "short", seed=100 + i, patches=())
    p.pose(0, "hold2", dur=0.01); p.expr(0, "neutral"); p.expr(W("People") + 0.2, "laugh")
    for k in range(6): p.pose(W("start") + k * 0.25, "hold2" if k % 2 else "raise", dur=0.12)
    inside.append(p)
copD = Person("d_rear", at=D + V((39, -6.0, 0.18)), yaw=-30, outfit="#f2c230", hair="#2a1a12", hat="cap", hat_color="#1b1d22", seed=110, tag_text="ESCORT", patches=("tag",))
copD.pose(0, "rest", dur=0.01); copD.pose(W("holds"), "raise"); copD.expr(W("holds"), "determined")
sign_stop = board(V((0, 0, 0)), 0.45, 0.45, ["STOP"], bg="#b3261e", fg="#ffffff", depth=0.02, name="d_paddle"); copD.hold("R", sign_stop, offset=(0, -0.05, 0.25))
sun(D + V((0, 0, 50)), energy=3.6, rot=(-44, 8, 140), name="d_sun")
light("AREA", D + V((0, -40, 30)), 7000, col=(0.75, 0.85, 1.0), size=70, rot=(50, 0, 0), name="d_fill")

# ============================================================== SET F: the wind farm
F = V((1000, 1000, 0))
ground(F, (900, 600), M("#8aa04f", rough=0.95), name="f_ground")
for k in range(9):
    r = random.Random(30 + k); wind_turbine(F + V((-260 + k * 65, 120 + r.uniform(-30, 60), 0)), h=78, blade=38, name=f"f_wt{k}", spin_from=0, spin_to=DUR, rps=0.1 + 0.02 * (k % 3))
cyl(2.6, 26, F + V((0, 30, 0)), M("#f2f2ee", rough=0.35), seg=40, r2=2.2, name="f_stub")
box((30, 30, 0.3), F + V((0, 30, 0)), M("#9a948a", rough=0.9), bevel=0.0, name="f_pad")
for k in range(4): tube([F + V((-20 + k * 0.8, 36, 0)), F + V((-18 + k * 0.8, 36, 70))], 0.25, M("#e04a1f", rough=0.4, metal=0.5), name="f_crane", order=2)
tube([F + V((-18, 36, 70)), F + V((10, 32, 64))], 0.35, M("#e04a1f", rough=0.4, metal=0.5), name="f_jib", order=2)
tube([F + V((10, 32, 64)), F + V((10, 32, 20))], 0.03, M("#2a2c30", rough=0.5), name="f_cable", order=2)
rigF = blade_rig(F + V((50, -8, 0)), yaw=180, cab="#1769ff", length=BL, name="rigF")
road(F + V((0, -8, 0)), length=400, axis="x", dashes=False, name="f_road")
for i in range(4):
    p = Person(f"f_w{i}", at=F + V((-6 + i * 4.5, 18 + (i % 2), 0)), yaw=(i - 1.5) * 25, outfit=["#f2c230", "#e07a2e", "#f2c230", "#5a6a7a"][i], hair="#3a2a1e", hat="hardhat", hat_color=["#f4f4f0", "#f2c230", "#e07a2e", "#f4f4f0"][i], seed=120 + i, patches=("tag",), tag_text="")
    p.pose(0, ["point", "hold", "hips", "wave"][i], dur=0.01); p.expr(0, ["talk", "neutral", "happy", "happy"][i]); p.say(54 + i, 57 + i)
luisF = Person("luisF", at=F + V((40, -2.6, 0)), yaw=-20, outfit="#3d6fb5", hair="#2a1a12", hat="cap", hat_color="#f2c230", seed=12, tag_text="LUIS", trim="#f4f4f0")
luisF.expr(0, "happy"); luisF.pose(0, "hips", dur=0.01); luisF.look(W("tower"), yaw=60, pitch=20); luisF.say(W("Want"), W("bio") + 0.2)
ph = phone(V((0, 0, 0)), screen="TruLoader", name="f_phone"); vis(ph, [(W("Find") - 0.2, DUR + 1)]); luisF.hold("R", ph, offset=(0, -0.08, 0.04))
luisF.pose(W("Find") - 0.1, "hold", side=-1); luisF.expr(W("Find"), "grin"); luisF.look(W("Want"), yaw=0)
sun(F + V((0, 0, 50)), energy=3.8, rot=(-50, 8, 150), name="f_sun")
light("AREA", F + V((0, -60, 40)), 9000, col=(0.75, 0.85, 1.0), size=90, rot=(50, 0, 0), name="f_fill")

# ============================================================== cameras
def S(t0, t1, keys, into="dissolve"): cam_shot(t0, t1, keys, into=into)
def cx(t):   # convoy (rig front) x in set A for t in [0, Meet]
    return X0 + (X1 - X0) * max(0, min(1, t / W("Meet")))
S(0.0, W("One"), [(0.0, A + V((cx(0) + 40, -26, 14)), A + V((cx(0) - 20, -1.9, 2)), 22.0), (W("One"), A + V((cx(W("One")) + 30, -22, 10)), A + V((cx(W("One")) - 25, -1.9, 2)), 22.0)])
S(W("One"), W("Some"), [(W("One"), A + V((cx(W("One")) + 4, -7.5, 1.6)), A + V((cx(W("One")) - 6, -1.9, 2.4)), 22.0), (W("Some"), A + V((cx(W("Some")) - 10, -7.5, 1.8)), A + V((cx(W("Some")) - 30, -1.9, 2.6)), 22.0)])
S(W("Some"), W("That's"), [(W("Some"), A + V((cx(W("Some")) - 35, -10, 3.5)), A + V((cx(W("Some")) - 35, -1.9, 2.6)), 20.0), (W("That's"), A + V((cx(W("That's")) - 55, -10, 3.5)), A + V((cx(W("That's")) - 60, -1.9, 2.6)), 20.0)])
S(W("That's"), W("Meet"), [(W("That's"), A + V((cx(W("That's")) - 10, 0, 70)), A + V((cx(W("That's")) - 30, 0, 0)), 22.0), (W("Meet"), A + V((cx(W("Meet")) - 30, 0, 80)), A + V((cx(W("Meet")) - 40, 0, 0)), 22.0)], into="cut")
S(W("Meet"), W("His"), [(W("Meet"), G + V((26.2, -6.8, 1.6)), G + V((24, -3.6, 1.5)), 22.0), (W("His"), G + V((26.0, -6.4, 1.6)), G + V((24, -3.6, 1.5)), 22.0)])
S(W("His"), W("accordion"), [(W("His"), G + V((40, -18, 6)), G + V((0, 0, 1.5)), 22.0), (W("accordion"), G + V((10, -22, 5)), G + V((-20, 0, 1.5)), 22.0)])
S(W("accordion"), W("But"), [(W("accordion"), G + V((-5, -7.5, 1.6)), G + V((-8, -3.6, 1.5)), 22.0), (W("But"), G + V((-5.6, -7.2, 1.6)), G + V((-8, -3.6, 1.5)), 22.0)])
S(W("But"), W("He", 1, 18.5), [(W("But"), B + V((1.6, 0.6, 1.7)), B + V((0.0, 3.2, 1.55)), 22.0), (W("He", 1, 18.5), B + V((1.4, 0.9, 1.7)), B + V((0.0, 3.2, 1.55)), 22.0)], into="cut")
S(W("He", 1, 18.5), W("The", 1, 21.0), [(W("He", 1, 18.5), B + V((1.0, 3.2, 1.75)), B + V((0.4, 4.4, 1.14)), 24.0), (W("The", 1, 21.0), B + V((0.9, 3.35, 1.7)), B + V((0.4, 4.4, 1.14)), 26.0)], into="cut")
S(W("The", 1, 21.0), W("which", 2), [(W("The", 1, 21.0), B + V((-1.2, 1.4, 2.1)), B + V((0, 8.8, 2.4)), 24.0), (W("which", 2), B + V((-0.6, 2.4, 2.2)), B + V((0, 8.8, 2.4)), 24.0)])
S(W("which", 2), W("And"), [(W("which", 2), B + V((1.4, 2.4, 1.7)), B + V((0.2, 5.6, 1.5)), 22.0), (W("And"), B + V((1.2, 2.7, 1.7)), B + V((0.2, 5.6, 1.5)), 22.0)])
cy = lambda t: -260 + 200 * max(0, min(1, (t - W("And")) / (W("Then") - W("And"))))
S(W("And"), W("Pilot"), [(W("And"), A + V((cy(W("And")) + 60, -20, 8)), A + V((cy(W("And")) - 20, -1.9, 1.6)), 22.0), (W("Pilot"), A + V((cy(W("Pilot")) + 60, -18, 6)), A + V((cy(W("Pilot")) - 10, -1.9, 1.6)), 22.0)])
S(W("Pilot"), W("behind"), [(W("Pilot"), A + V((cy(W("Pilot")) + 46, -6.5, 1.5)), A + V((cy(W("Pilot")) + 40, -1.9, 1.6)), 22.0), (W("behind"), A + V((cy(W("behind")) + 46, -6.5, 1.5)), A + V((cy(W("behind")) + 40, -1.9, 1.6)), 22.0)])
S(W("behind"), W("oversize"), [(W("behind"), A + V((cy(W("behind")) - 78, -6.5, 1.5)), A + V((cy(W("behind")) - 85, -1.9, 1.6)), 22.0), (W("oversize"), A + V((cy(W("oversize")) - 78, -6.5, 1.5)), A + V((cy(W("oversize")) - 85, -1.9, 1.6)), 22.0)])
S(W("oversize"), W("The", 1, 33.0), [(W("oversize"), A + V((cy(W("oversize")) + 45, -1.9, 1.6)), A + V((cy(W("oversize")) + 40, -1.9, 1.7)), 26.0), (W("The", 1, 33.0), A + V((cy(W("The", 1, 33.0)) + 45.5, -1.9, 1.6)), A + V((cy(W("The", 1, 33.0)) + 40, -1.9, 1.7)), 30.0)], into="cut")
S(W("The", 1, 33.0), W("every"), [(W("The", 1, 33.0), C + V((1.0, 0.55, 1.45)), C + V((-0.1, -0.45, 1.35)), 20.0), (W("every"), C + V((0.9, 0.4, 1.45)), C + V((-0.1, -0.45, 1.35)), 20.0)])
S(W("every"), W("radio"), [(W("every"), C + V((-0.6, 0.2, 1.6)), C + V((40, 0, 3)), 22.0), (W("radio"), C + V((-0.5, 0.2, 1.6)), C + V((60, 0, 5)), 26.0)])
S(W("radio"), W("Then"), [(W("radio"), C + V((0.9, 0.2, 1.4)), C + V((-0.1, -0.4, 1.45)), 26.0), (W("Then"), C + V((0.85, 0.1, 1.4)), C + V((-0.1, -0.4, 1.45)), 26.0)], into="cut")
dx = lambda t: -20 + 80 * max(0, min(1, (t - W("Then")) / ((W("People") + 1.5) - W("Then"))))
S(W("Then"), W("A", 1, 39.0), [(W("Then"), D + V((-75, 0, 26)), D + V((5, 0, 2)), 22.0), (W("A", 1, 39.0), D + V((-62, 0, 22)), D + V((10, 0, 2)), 22.0)])
S(W("A", 1, 39.0), W("The", 1, 41.0), [(W("A", 1, 39.0), D + V((60, -3.0, 3.0)), D + V((dx(W("A", 1, 39.0)), 0, 3.0)), 22.0), (W("The", 1, 41.0), D + V((60, -3.0, 3.0)), D + V((dx(W("The", 1, 41.0)), 0, 3.0)), 22.0)])
S(W("The", 1, 41.0), W("sidewalk"), [(W("The", 1, 41.0), D + V((dx(W("The", 1, 41.0)) - 18, 5.2, 1.3)), D + V((dx(W("The", 1, 41.0)) - 18, 0, 3.4)), 20.0), (W("sidewalk"), D + V((dx(W("sidewalk")) - 26, 5.2, 1.3)), D + V((dx(W("sidewalk")) - 26, 0, 3.4)), 20.0)])
S(W("sidewalk"), W("The", 1, 46.0), [(W("sidewalk"), D + V((45, -12, 1.8)), D + V((33, -2, 5.2)), 22.0), (W("The", 1, 46.0), D + V((46, -12, 1.8)), D + V((33, -2, 5.0)), 22.0)])
S(W("The", 1, 46.0), W("Luis", 1, 48.0), [(W("The", 1, 46.0), D + V((42, -12.5, 1.7)), D + V((39, -6.0, 1.5)), 22.0), (W("Luis", 1, 48.0), D + V((41.6, -12.0, 1.7)), D + V((39, -6.0, 1.5)), 22.0)], into="cut")
S(W("Luis", 1, 48.0), W("People"), [(W("Luis", 1, 48.0), D + V((dx(W("Luis", 1, 48.0)) + 10, -3.6, 1.0)), D + V((dx(W("Luis", 1, 48.0)) + 3, 0, 1.6)), 22.0), (W("People"), D + V((dx(W("People")) + 10, -3.6, 1.0)), D + V((dx(W("People")) + 3, 0, 1.6)), 22.0)])
S(W("People"), W("By"), [(W("People"), D + V((-60, 0.6, 1.6)), D + V((-61.4, 5.4, 1.5)), 22.0), (W("By"), D + V((-60.6, 0.9, 1.6)), D + V((-61.4, 5.4, 1.5)), 22.0)], into="cut")
S(W("By"), W("the", 1, 55.0), [(W("By"), F + V((-120, -100, 40)), F + V((0, 60, 30)), 24.0), (W("the", 1, 55.0), F + V((-100, -90, 36)), F + V((0, 60, 30)), 24.0)])
S(W("the", 1, 55.0), W("ready"), [(W("the", 1, 55.0), F + V((30, -30, 6)), F + V((10, 0, 3)), 22.0), (W("ready"), F + V((20, -30, 5)), F + V((0, 0, 3)), 22.0)])
S(W("ready"), W("Want"), [(W("ready"), F + V((-30, -20, 4)), F + V((0, 30, 24)), 22.0), (W("Want"), F + V((-26, -24, 5)), F + V((0, 30, 30)), 22.0)])
S(W("Want"), W("Find"), [(W("Want"), F + V((42.4, -6.0, 1.7)), F + V((40, -2.6, 1.5)), 22.0), (W("Find"), F + V((42.1, -5.6, 1.7)), F + V((40, -2.6, 1.5)), 22.0)])
S(W("Find"), W("link"), [(W("Find"), F + V((40.3, -4.2, 1.35)), F + V((40.1, -2.8, 1.15)), 24.0), (W("link"), F + V((40.3, -4.4, 1.35)), F + V((40.1, -2.8, 1.15)), 24.0)], into="cut")
S(W("link"), DUR, [(W("link"), F + V((44, -9, 2.5)), F + V((40, -2.6, 1.6)), 22.0), (DUR, F + V((60, -50, 26)), F + V((0, 40, 20)), 22.0)])
