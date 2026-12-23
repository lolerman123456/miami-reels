# tl-break: "The Break That Counts" (TruLoader, Dec 23) -- 49 CFR 395.3(a)(3)(ii): after 8 hours of driving, a consecutive 30-minute
# interruption of driving; off duty, sleeper berth or on-duty not driving all count. Nia's 40-minute wait at the shipper counts; Theo's
# chopped-up stops don't. Myth-bust hook, Level 0. Voice: ElevenLabs Jett. Shipper dock, duty-status stage, truck stop, exit ramp.
import math, os, json, random
from mathutils import Vector as V, Matrix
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
day_sky(top=(0.2, 0.44, 0.95), horizon=(0.84, 0.88, 1.0), warm=0.12, strength=1.0)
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

NIA = dict(outfit="#7a4fd0", hair="#2a1a12", hair_style="bun", hat="cap", hat_color="#f2c230", seed=171, patches=("tag",), tag_text="NIA")
THEO = dict(outfit="#2f8a52", hair="#3a2a1e", hat="cap", hat_color="#c8352f", seed=172, patches=("tag",), tag_text="THEO")

# ============================================================== A: the shipper's dock (Nia backed in, the trailer loading)
A = V((0, 0, 0))
ground(A, (600, 400), M("#6a8a4a", rough=0.95), name="a_ground")
box((120, 50, 0.04), A + V((0, -10, 0)), M("#3c3e42", rough=0.85), bevel=0.0, name="a_yard")
dock_face(A + V((0, 8.0, 0)), n=8, spacing=3.8, h=9.0, col="#8a8f96", lit=True, open_door=4, name="a_dock")
DX = A.x + (4 - 3.5) * 3.8                       # x of the open door
nia_rig = semi(A + V((DX, 8.0 - 0.4 - 13.6, 0)), yaw=-90, cab="#7a4fd0", trailer="#eeeee8", name="a_nia", lights_on=False)
for k, x in enumerate((DX - 7.6, DX + 7.6)):
    semi(A + V((x, 8.0 - 0.4 - 13.6, 0)), yaw=-90, cab=["#c8352f", "#1769ff"][k], trailer="#dcdcd4", name=f"a_rig{k}", lights_on=False)
nia = Person("nia", at=A + V((DX + 2.4, -8.5, 0)), yaw=200, **NIA)
phone_ = box((0.07, 0.01, 0.14), V((0, 0, 0)), M("#1b1d22", rough=0.4), bevel=0.01, name="a_phone", origin="center"); nia.hold("R", phone_, offset=(0, -0.05, 0))
nia.pose(0, "hold", side=-1, dur=0.01); nia.expr(0, "happy"); nia.expr(W("counts"), "grin"); nia.pose(W("counts"), "fist")
# a forklift running pallets into the trailer (back and forth along the dock face)
fork = []
fl = box((1.2, 2.0, 1.2), V((0, 0, 0)), M("#f2c230", rough=0.5), bevel=0.06, name="a_fork", origin="center"); fork.append(fl)
pal = box((1.1, 1.1, 0.9), V((0, 0, 0)), M("#b88a52", rough=0.8), bevel=0.02, name="a_pallet", origin="center"); pal.parent = fl; pal.location = V((0, -1.4, -0.1))
for j in range(int(DUR / 4) + 2):
    t0 = j * 4.0
    key(fl, t0, loc=A + V((DX - 3.8, -1.0, 0.9)), rot=(0, 0, 0)); key(fl, t0 + 2.0, loc=A + V((DX - 3.8, 5.0, 0.9)), rot=(0, 0, 0)); key(fl, t0 + 4.0, loc=A + V((DX - 3.8, -1.0, 0.9)), rot=(0, 0, 0))
clk = [board(A + V((DX, 7.8, 6.2)), 3.2, 0.9, [txt], bg=bg, fg=fg, emit=1.2, post=0.0, name=f"a_clk{i}")
       for i, (txt, bg, fg) in enumerate([("HOUR 7.5", "#1d2a44", "#f4f4f0"), ("ON DUTY · NOT DRIVING", "#1d2a44", "#7aa8ff"), ("40 MIN · BREAK DONE", "#0f2a14", "#5ff07a")])]
vis(clk[0], [(-1, W("waiting") - 0.1)]); vis(clk[1], [(W("waiting") - 0.1, W("counts") - 0.1)]); vis(clk[2], [(W("counts") - 0.1, DUR + 1)])
for i in range(6):
    q = Person(f"a_w{i}", at=A + V((DX - 12 + i * 4.5, 6.6 if i % 2 else 5.6, 1.2)), yaw=random.Random(i).uniform(160, 200),
               outfit=["#f2c230", "#e06a2a", "#f4f4f0", "#1d2a44", "#c8352f", "#2f8a52"][i], hair="#3a2a1e",
               hat=["hardhat", None, "hardhat", "cap", "hardhat", None][i], hat_color="#f2c230", seed=980 + i, patches=())
    q.liven(0, DUR, every=1.1)
sun(A + V((0, 0, 40)), energy=2.6, rot=(-55, 10, 200), col=(1.0, 0.95, 0.88), name="a_sun")
light("AREA", A + V((0, -40, 25)), 6500, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="a_fill")

# ============================================================== B: the duty-status stage (what counts as a break)
B = V((1000, 0, 0))
box((60, 60, 0.05), B + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="b_floor")
for k in range(16): box((0.03, 60, 0.004), B + V((-30 + k * 4, 0, 0)), emit_mat("b_grid", (0.2, 0.55, 1.0), 0.6), bevel=0.0, name="b_grid")
rows = [("8 HRS DRIVING → 30 MIN BREAK", "#1d2a44", "#f4f4f0", W("rule")), ("OFF DUTY: COUNTS", "#0f2a14", "#5ff07a", W("off")), ("SLEEPER BERTH: COUNTS", "#0f2a14", "#5ff07a", W("sleeper")),
        ("ON DUTY, NOT DRIVING: COUNTS", "#0f2a14", "#5ff07a", W("on", 1, W("sleeper"))), ("DRIVING: DOESN'T", "#3a0f14", "#ff6a5a", W("driving", 1, W("sleeper")))]
for i, (txt, bg, fg, t0) in enumerate(rows):
    b = board(B + V((0, 0, 0)), 5.2 if i == 0 else 4.2, 0.75, [txt], bg=bg, fg=fg, emit=1.2, post=4.6 - i * 0.95, name=f"b_row{i}"); pop(b, t0 - 0.1)
aim(light("SPOT", B + V((-3, -10, 8)), 1400, col=(1.0, 0.96, 0.9), size=0.6, name="b_key", spot=60), B + V((0, 0, 3)))
light("AREA", B + V((0, -8, 5)), 800, col=(0.6, 0.75, 1.0), size=8, rot=(60, 0, 0), name="b_fill")

# ============================================================== C: the truck stop (Theo's short little stops)
C = V((0, 1000, 0))
ground(C, (600, 400), M("#6a8a4a", rough=0.95), name="c_ground")
box((120, 60, 0.04), C, M("#3c3e42", rough=0.85), bevel=0.0, name="c_lot")
canopy(C + V((0, 0, 0)), w=22.0, d=10.0, h=5.6, col="#c8352f", name="c_can")
for l in [o for o in bpy.data.objects if o.name.startswith("c_can") and o.type == "LIGHT"]: l.data.energy = 250
for k in range(3): pump(C + V((-6 + k * 6, 0, 0)), yaw=0, col="#c8352f", label="DIESEL", name=f"c_pump{k}")
store(C + V((0, 16, 0)), w=18, d=10, h=4.8, sign="TRUCK STOP", col="#1769ff", name="c_store")
theo_rig = semi(C + V((6, 3.6, 0)), yaw=0, cab="#2f8a52", trailer="#eeeee8", name="c_theo", lights_on=False)
theo = Person("theo", at=C + V((5.0, -1.6, 0)), yaw=200, **THEO)
cup = cyl(0.05, 0.13, V((0, 0, 0)), M("#f4f4f0", rough=0.5), seg=16, name="c_cup"); theo.hold("R", cup, offset=(0, -0.05, 0))
t1, t2, t3 = W("Fuel"), W("tires"), W("coffee")
theo.walk(t1 - 0.2, t2 - 0.2, to=C + V((2.0, -5.0, 0))); theo.walk(t2 + 0.3, t3 - 0.1, to=C + V((-3.0, -5.0, 0)))
theo.pose(0, "hold", side=-1, dur=0.01); theo.expr(0, "happy"); theo.expr(W("owes") - 0.2, "worried")
chips = [board(C + V((x, -3.2, 0)), 1.4, 0.5, [txt], bg="#3a2a06", fg="#f2c230", emit=1.2, post=2.0, name=f"c_chip{i}")
         for i, (x, txt) in enumerate([(6.5, "6 MIN"), (3.5, "9 MIN"), (-1.0, "12 MIN")])]
for c, t0 in zip(chips, (t1, t2, t3)): pop(c, t0 - 0.05)
owes = board(C + V((-3.0, -2.6, 0)), 2.6, 1.0, ["HOUR 8", "STILL OWES A BREAK"], bg="#3a0f14", fg="#ff6a5a", emit=1.4, post=2.3, name="c_owes"); pop(owes, W("owes") - 0.1)
for i in range(6):
    q = Person(f"c_p{i}", at=C + V((6 + i * 3.5, 11 + (i % 2) * 1.5, 0)), yaw=random.Random(i + 40).uniform(150, 210),
               outfit=["#c8352f", "#1769ff", "#f2c230", "#7a4fd0", "#1d2a44", "#e06a2a"][i], hair="#3a2a1e",
               hat=[None, "cap", None, "cap", None, "hardhat"][i], hat_color="#f2c230", seed=990 + i, patches=())
    q.liven(0, DUR, every=1.1)
for k in range(10): tree(C + V((-40 + k * 9, 28, 0)), h=8, seed=k + 160, col="#3f7a30")
sun(C + V((0, 0, 40)), energy=2.6, rot=(-55, 10, 130), col=(1.0, 0.96, 0.9), name="c_sun")
light("AREA", C + V((0, -40, 25)), 6500, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="c_fill")

# ============================================================== D: consecutive (one solid bar vs a chopped one)
D = V((1000, 1000, 0))
box((60, 60, 0.05), D + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="d_floor")
GOOD = emit_mat("d_good", (0.35, 1.0, 0.45), 2.0); BAD = emit_mat("d_bad", (1.0, 0.3, 0.2), 2.0)
solid = box((6.0, 0.4, 0.5), D + V((0, 0, 2.6)), GOOD, bevel=0.02, name="d_solid")
key(solid, -1, scale=(0.01, 1, 1)); key(solid, W("consecutive") - 0.05, scale=(0.01, 1, 1)); key(solid, W("consecutive") + 0.8, scale=(1, 1, 1))
for k, (x, w) in enumerate([(-2.4, 1.2), (-0.3, 1.6), (2.0, 1.9)]):
    piece = box((w, 0.4, 0.5), D + V((x, 0, 1.2)), BAD, bevel=0.02, name="d_piece"); pop(piece, W("chopped") - 0.1 + k * 0.12)
board(D + V((0, -0.4, 3.3)), 5.0, 0.6, ["30 MIN IN A ROW = BREAK"], bg="#0f2a14", fg="#5ff07a", emit=1.2, post=0.0, name="d_l1")
board(D + V((0, -0.4, 1.9)), 4.6, 0.6, ["CHOPPED UP = NO BREAK"], bg="#3a0f14", fg="#ff6a5a", emit=1.2, post=0.0, name="d_l2")
aim(light("SPOT", D + V((-3, -10, 8)), 1400, col=(1.0, 0.96, 0.9), size=0.6, name="d_key", spot=60), D + V((0, 0, 2)))
light("AREA", D + V((0, -8, 5)), 800, col=(0.6, 0.75, 1.0), size=8, rot=(60, 0, 0), name="d_fill")

# ============================================================== E: the exit ramp (Nia pulls out loaded)
E = V((2000, 0, 0))
ground(E, (900, 400), M("#6a8a4a", rough=0.95), name="e_ground")
road(E, length=900, width=7.4, name="e_road")
for k in range(24): tree(E + V((-300 + k * 25, 18 + (k % 3) * 6, 0)), h=9, seed=k + 220, col="#3f7a30")
for x in range(-300, 320, 45): utility_pole(E + V((x, -10, 0)), h=8)
NX = lambda tt: -60 + 18 * (tt - L(9))
nia_go = semi(E + V((0, -1.9, 0)), yaw=0, cab="#7a4fd0", trailer="#eeeee8", name="e_nia", lights_on=False)
sun(E + V((0, 0, 40)), energy=2.6, rot=(-40, 10, 230), col=(1.0, 0.9, 0.75), name="e_sun")
light("AREA", E + V((0, -40, 25)), 6000, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="e_fill")

# ============================================================== cameras (az 0 = camera on the -Y side; 90 = +X side)
# 1 hook: Nia by her cab, the camera rushing in across the yard
fly(0.0, L(1), [A + V((DX + 9.0, -20.0, 3.5)), A + V((DX + 6.0, -14.0, 2.4)), A + V((DX + 4.6, -11.6, 1.7))], [A + V((DX + 2.4, -8.5, 1.4))] * 3, lens=[18, 22, 26], ease="glide", energy=0)
# 2-3 the rule: the duty-status stage, rows popping in
fly(L(1), L(3), [B + V((-3.0, -12.0, 3.2)), B + V((0.0, -11.5, 3.0)), B + V((2.5, -11.0, 2.8))], [B + V((0, 0, 2.9)), B + V((0, 0, 2.7)), B + V((0.5, 0, 2.6))], lens=[22, 24, 24], into="cut", energy=0)
# 4 backing into the shipper, wide over the dock
orbit(L(3), L(4), A + V((DX, 0.0, 0)), 22.0, -30, 5, h0=8.0, h1=6.0, look_z=2.0, lens=20, into="cut")
# 5 the loading wait: low by the forklift, the dock clock above
fly(L(4), L(5), [A + V((DX - 3.8, -9.0, 1.8)), A + V((DX - 3.8, -6.5, 2.4)), A + V((DX - 3.6, -4.0, 3.0))], [A + V((DX - 3.8, 2.0, 1.4)), A + V((DX - 2.0, 6.0, 3.4)), A + V((DX, 7.8, 5.8))], lens=[20, 22, 24], into="cut", energy=0)
# 6 that counts: Nia grins
orbit(L(5), L(6), A + V((DX + 2.4, -8.5, 0)), 3.2, 110, 140, h0=1.6, h1=1.5, look_z=1.4, lens=24, into="cut")
# 7-8 Theo's short stops at the truck stop: follow him (pump -> tires -> coffee)
_t = [L(6) + k * (L(8) - L(6)) / 5 for k in range(6)]
_tp = [V(theo.pos.at(tt)) for tt in _t]
fly(L(6), L(8), [V((p.x + 4.0, min(p.y - 7.0, C.y - 6.5), 2.6)) for p in _tp], [p + V((0, 0, 1.3)) for p in _tp], lens=22, into="cut", energy=0)
# 9 consecutive: one solid bar vs chopped pieces
fly(L(8), L(9), [D + V((-3.0, -11.0, 2.6)), D + V((0.0, -10.5, 2.4)), D + V((2.5, -11.0, 2.4))], [D + V((0, 0, 2.4))] * 3, lens=[22, 24, 24], into="cut", energy=0)
# 10 Nia pulls out loaded; Theo still at the truck stop
fly(L(9), (L(9) + DUR) / 2, [E + V((-10.0, -9.0, 2.4)), E + V((-2.0, -9.5, 2.4)), E + V((6.0, -9.0, 2.6))], [E + V((-6.0, -1.9, 1.8)), E + V((0.0, -1.9, 1.8)), E + V((4.0, -1.9, 1.8))], lens=22, into="cut", energy=0)
fly((L(9) + DUR) / 2, DUR, [C + V((-1.0, -9.5, 1.8)), C + V((-2.0, -9.0, 1.7))], [C + V((-3.0, -5.0, 1.3)), C + V((-3.0, -5.0, 1.3))], lens=26, into="cut", energy=0)
