# tl-banana: "The Trailer That Keeps Bananas Warm" (TruLoader, Dec 18) -- a reefer that protects green bananas from cold,
# a sealed ripening room, and the trip to the store. First video built from the TruLoader story engine (Level 1: TruLoader only on screen).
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
        if s >= after and w.lower().strip(".,?!") == word.lower().strip(".,?!"):
            n += 1
            if n == k: return s
    raise KeyError(word)
DUR = round(TM["video_end"], 2)
setup(dur=DUR)
from rk_modern import *
day_sky(top=(0.2, 0.42, 0.9), horizon=(0.98, 0.78, 0.55), warm=0.35, strength=0.85)
rk.CAM_ENERGY = 24.0; rk.CAM_EASE = "flow"
t = W

def vis(ob, windows, kids=True):
    obs = [ob] + (list(ob.children_recursive) if kids else [])
    for o in obs:
        key(o, -1, hide=True)
        for a, b in windows: key(o, a, hide=False); key(o, b, hide=True)
    rk._const(obs)

def lin(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in rk._fcurves(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

MARCO = dict(outfit="#2f8a52", hair="#2a1a12", hair_style="short", hat="cap", hat_color="#f2c230", seed=31, tag_text="MARCO", trim="#1d2a44")
GREEN = banana_mat("banana_green")
TURN = banana_mat("banana_turn", turn=(W("green", 1, W("days")) - 0.2, W("yellow") + 0.6))
YELLOW = banana_mat("banana_yellow", col=YELLOW_BANANA)
CHILL = banana_mat("banana_chill", turn=(W("dull") - 0.5, W("sell")), to=CHILLED_BANANA)

# ============================================================== A: the port at sunrise (ship, crane, reefer containers, Marco's rig)
A = V((0, 0, 0))
ground(A, (500, 400), M("#8d8a83", rough=0.8), name="a_lot")
water(A + V((0, 120, -0.6)), (900, 160), name="a_sea")
ship(A + V((0, 70, -0.5)), length=150, beam=22, hull="#1f3a5a", deck="#c8352f", name="a_ship", tanker=False)
gantry_crane(A + V((-10, 52, 0)), yaw=0, name="a_crane"); gantry_crane(A + V((30, 52, 0)), yaw=0, col="#2f5d8a", name="a_crane2")
container_stack(A + V((-40, 30, 0)), nx=5, ny=3, nz=3, seed=4, name="a_stack")
container_stack(A + V((40, 30, 0)), nx=4, ny=3, nz=2, seed=7, name="a_stack2")
for k in range(6): container(A + V((-22 + k * 3.0, 18, 0)), yaw=90, col="#e8e8e2", length=12.2, name=f"a_reefbox{k}", detail=False)
rig = semi(A + V((8, -2, 0)), yaw=0, cab="#c8352f", trailer="#f2f2ee", name="marco", lights_on=True)
reefer_unit(A + V((8 + 1.2, -2, 2.0)), yaw=0, temp="57°F", name="a_reefer")
board(A + V((8 + 0.2, -3.36, 2.9)), 1.3, 0.62, ["57°F"], bg="#0d1220", fg="#5ff07a", emit=2.2, depth=0.04, name="a_bigdisp")
board(A + V((8 - 6.3, -3.33, 2.1)), 4.6, 0.9, ["FRESH PRODUCE"], bg="#2f8a52", fg="#ffffff", depth=0.01, frame="#2f8a52", name="a_vanlogo")
for (x, y) in ((-30, -14), (0, -16), (30, -14), (-12, 8), (22, 8)):
    utility_pole(A + V((x, y, 0)), h=9)
for k in range(8): cone(A + V((-4 + k * 2.2, -6.8, 0)), name="a_cone")
for i, (x, y, yw, pz) in enumerate(((2, 14, 160, "hold"), (-6, 12, 200, "point"), (14, 13, 180, "cross"), (-14, 16, 140, "hips"), (19, 15.5, 200, "wave"), (-20, 13, 170, "raise"))):
    q = Person(f"a_dock{i}", at=A + V((x, y, 0)), yaw=yw, outfit=["#f2c230", "#e07a2e", "#f2c230", "#3f5f8a", "#e07a2e", "#f2c230"][i], hair="#3a2a1e",
               hat="hardhat", hat_color=["#f4f4f0", "#f2c230", "#e07a2e", "#f4f4f0", "#f2c230", "#f4f4f0"][i], seed=40 + i, patches=("tag",), tag_text="PORT")
    q.pose(0, pz, dur=0.01); q.liven(0, DUR, every=1.1)
for k in range(6): gull(A + V((-12 + k * 6, 30 + (k % 2) * 8, 18 + k)), name="a_gull")
sun(A + V((0, 0, 40)), energy=3.6, rot=(-16, 0, 110), col=(1.0, 0.78, 0.55), name="a_sun")
light("AREA", A + V((0, -40, 25)), 12000, col=(0.9, 0.85, 1.0), size=70, rot=(50, 0, 0), name="a_fill")

# ============================================================== B: inside the reefer trailer (pallets of green bananas, cold blue)
B = V((1000, 0, 0))
trailer_interior(B, length=14.0, name="b_van")
for k in range(10):
    for sy in (-1, 1): banana_pallet(B + V((1.2 + k * 1.3, sy * 0.62, 0)), GREEN, layers=7, name=f"b_pal{k}{sy}")
for k in range(24):     # cold air drifting from the chute
    r = random.Random(k); p0 = B + V((13.5, r.uniform(-0.6, 0.6), 2.55)); b_ = ball(0.05, p0, emit_mat("b_air", (0.75, 0.9, 1.0), 0.6), name="b_air", seg=8)
    ph = r.uniform(0, 3)
    for j in range(int(DUR / 3) + 2):
        t0_ = j * 3 + ph; key(b_, t0_, loc=p0, scale=0.2); key(b_, t0_ + 2.9, loc=p0 + V((-11, r.uniform(-0.3, 0.3), -0.2)), scale=1.2)
light("SUN", B + V((0, 0, 10)), 0.5, col=(0.7, 0.85, 1.0), size=3, rot=(-60, 0, 30), name="b_sun")

# ============================================================== R: the highway (Marco hauling inland)
R = V((0, 1000, 0))
ground(R, (900, 400), M("#7d9a4a", rough=0.9), name="r_grass")
road(R, length=900, axis="x", name="r_road")
for k in range(40):
    r = random.Random(k + 300); tree(R + V((-400 + k * 20 + r.uniform(-4, 4), (12 + r.uniform(0, 30)) * (1 if k % 2 else -1), 0)), h=r.uniform(5, 9), seed=k, col="#2f5a2a")
for x in range(-400, 420, 40): utility_pole(R + V((x, -10, 0)), h=8)
tufts(R + V((0, 7, 0)), (600, 6), n=200, seed=5, name="r_tuft"); tufts(R + V((0, -7, 0)), (600, 6), n=200, seed=6, name="r_tuft")
rigR = semi(R + V((-120, -1.9, 0)), yaw=0, cab="#c8352f", trailer="#f2f2ee", name="r_marco", lights_on=True)
key(rigR["root"], -1, loc=R + V((-120, -1.9, 0))); key(rigR["root"], DUR, loc=R + V((-120 + 22 * DUR, -1.9, 0))); lin(rigR["root"])
reR = reefer_unit(R + V((-120 + 1.2, -1.9, 2.0)), yaw=0, temp="57°F", name="r_reefer"); reR.parent = rigR["root"]; reR.matrix_parent_inverse = Matrix.Translation(R + V((-120, -1.9, 0))).inverted()
for k in range(3):
    c = pickup(R + V((60 + k * 70, 1.9, 0)), yaw=180, col=["#2f5d8a", "#f4f4f0", "#7a4fd0"][k], name=f"r_car{k}"); c = c["root"] if isinstance(c, dict) else c
    key(c, -1, loc=R + V((60 + k * 70, 1.9, 0))); key(c, DUR, loc=R + V((60 + k * 70 - 25 * DUR, 1.9, 0))); lin(c)
board(R + V((40, -7, 0)), 4.2, 1.6, ["INTERSTATE", "NORTH"], bg="#2f8a52", fg="#ffffff", post=2.4, yaw=180, name="r_sign")
sun(R + V((0, 0, 40)), energy=3.4, rot=(-35, 10, 130), col=(1.0, 0.92, 0.8), name="r_sun")

# ============================================================== C: the cold demo (a hero bunch going dull below 56 °F)
C = V((1000, 1000, 0))
box((40, 40, 0.05), C + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="c_floor")
for k in range(11): box((0.03, 40, 0.004), C + V((-20 + k * 4, 0, 0)), emit_mat("c_grid", (0.2, 0.55, 1.0), 1.0), bevel=0.0, name="c_grid")
box((1.2, 1.2, 0.9), C + V((0, 0, 0)), M("#2a3a5a", rough=0.5), bevel=0.05, name="c_plinth")
banana_bunch(C + V((-0.25, 0, 0.92)), CHILL, n=7, size=4.0, name="c_hero")
th57 = board(C + V((1.6, 1.6, 0)), 1.9, 1.0, ["57°F", "SAFE"], bg="#1d2a44", fg="#5ff07a", emit=1.0, post=1.6, name="c_57")
th54 = board(C + V((1.6, 1.6, 0)), 1.9, 1.0, ["54°F", "TOO COLD"], bg="#3a0f14", fg="#ff6a5a", emit=1.0, post=1.6, name="c_54")
vis(th57, [(-1, W("Below"))]); vis(th54, [(W("Below"), DUR + 1)])
inj = board(C + V((-1.7, 1.6, 0)), 2.4, 0.9, ["CHILLING INJURY", "2 TO 24 HOURS"], bg="#f4f2ec", fg="#3a0f14", emit=0.4, post=1.7, name="c_inj")
vis(inj, [(W("chilling"), DUR + 1)])
for k in range(18):    # cold breath across the bunch when it drops below 56
    r = random.Random(k + 90); p0 = C + V((r.uniform(-1.5, 1.5), -1.2, r.uniform(0.9, 1.6)))
    f = ball(0.06, p0, emit_mat("c_frost", (0.7, 0.85, 1.0), 0.8), name="c_frost", seg=8)
    key(f, -1, scale=0.01); key(f, W("Below") + k * 0.1, scale=0.01, loc=p0); key(f, W("Below") + k * 0.1 + 2.4, scale=1.4, loc=p0 + V((0, 2.4, 0.2))); key(f, W("Below") + k * 0.1 + 2.5, scale=0.01)
luC = Person("marcoC", at=C + V((1.4, -0.7, 0)), yaw=-30, **MARCO)
luC.pose(0, "hold", dur=0.01); luC.expr(0, "neutral"); luC.expr(W("Below"), "worried"); luC.pose(W("chilling"), "point", side=-1)
luC.expr(W("dull"), "shocked"); luC.pose(W("dull"), "facepalm"); luC.shake(W("sell"), W("sell") + 0.5, 3)
aim(light("SPOT", C + V((0, -4, 6)), 1400, col=(1.0, 0.96, 0.9), size=0.4, name="c_key", spot=55), C + V((0, 0, 1)))
light("AREA", C + V((0, -6, 4)), 1800, col=(0.55, 0.7, 1.0), size=8, rot=(60, 0, 0), name="c_fill")
light("SUN", C + V((0, 0, 20)), 0.4, col=(0.6, 0.7, 1.0), size=3, rot=(-45, 0, 30), name="c_sun")

# ============================================================== K: Marco's cab (eye on the reefer temperature; TruLoader on the phone, Level 1)
K = V((2000, 0, 0))
DASH = M("#23252b", rough=0.55)
box((3.0, 2.6, 0.05), K, M("#2a2c31", rough=0.8), bevel=0.0, name="k_floor")
box((0.8, 2.6, 1.25), K + V((1.05, 0, 0)), DASH, bevel=0.08, name="k_dash")
box((0.05, 2.5, 1.2), K + V((1.45, 0, 1.25)), GLASS_CLEAR, bevel=0.0, rot=(0, -14, 0), name="k_ws")
box((3.0, 0.08, 1.0), K + V((0, -1.3, 0)), M("#3a3d44", rough=0.6), bevel=0.03, name="k_doorR")
box((1.9, 0.04, 1.0), K + V((0.2, -1.32, 1.1)), GLASS_CLEAR, bevel=0.0, name="k_winR")
box((3.0, 0.08, 1.0), K + V((0, 1.3, 0)), M("#3a3d44", rough=0.6), bevel=0.03, name="k_doorL")
box((3.0, 2.6, 0.08), K + V((0, 0, 2.55)), M("#3a3d44", rough=0.6), bevel=0.03, name="k_ceiling")
box((0.08, 2.6, 2.6), K + V((-1.4, 0, 0)), M("#4a3d33", rough=0.8), bevel=0.0, name="k_back")
torus(0.24, 0.025, K + V((0.5, 0.45, 1.02)), M("#121316", rough=0.4), rot=(0, 62, 0), name="k_wheel")
board(K + V((0.9, -0.15, 1.28)), 0.42, 0.22, ["REEFER 57°F"], bg="#0d1220", fg="#5ff07a", emit=1.8, depth=0.02, name="k_reeferdisp")
phK = phone(K + V((0.95, -0.55, 1.3)), screen="TruLoader", name="k_phone"); phK.rotation_euler = (math.radians(-70), 0, math.radians(90)); phK.scale = (2.2, 2.2, 2.2)
box((60, 0.05, 30), K + V((30, 0, 0)), emit_mat("k_view", (0.55, 0.72, 0.95), 1.4), bevel=0.0, rot=(0, 0, 90), name="k_view")
light("AREA", K + V((0.2, 0, 2.45)), 30, col=(1.0, 0.9, 0.75), size=0.8, name="k_dome")
light("SUN", K + V((0, 0, 10)), 2.2, col=(1.0, 0.92, 0.8), size=2, rot=(-40, 0, 100), name="k_sun")
mK = Person("marcoK", at=K + V((-0.1, 0.45, 0.15)), yaw=90, **MARCO)
mK.rise(0, -0.12, 0.01); mK.pose(0, "hold2", dur=0.01); mK.expr(0, "determined"); mK.look(W("eye"), yaw=-35, pitch=-12); mK.expr(W("temperature"), "smug")

# ============================================================== D: the ripening room (sealed, warmed, a little ethylene, green -> yellow)
D = V((2000, 1000, 0))
box((80, 60, 0.05), D + V((0, -20, -0.05)), M("#8d8a83", rough=0.7), bevel=0.0, name="d_yard")
room, nozzles = ripening_room(D, w=12, d=8, h=5, name="d_room")
door = roll_door(D + V((0, -4.05, 0)), w=4.0, h=4.0, t_close=(W("sealed") - 0.1, W("room", 1, W("sealed")) + 0.6), name="d_door")
board(D + V((0, -4.25, 4.2)), 3.6, 0.6, ["RIPENING ROOM 3"], bg="#1d2a44", fg="#f2c230", emit=0.6, depth=0.03, name="d_sign")
disp = board(D + V((-5.7, 0.0, 2.2)), 1.6, 1.0, ["60°F", "ETHYLENE ON"], bg="#0d1220", fg="#f2c230", emit=1.4, depth=0.03, yaw=-90, name="d_disp")
vis(disp, [(W("warm") - 0.1, DUR + 1)])
for ix in range(4):
    for iy in range(3):
        banana_pallet(D + V((-3.6 + ix * 2.4, -1.8 + iy * 1.7, 0)), TURN, layers=6, name=f"d_pal{ix}{iy}")
for k, nz in enumerate(nozzles):       # the hiss of ethylene (white puffs) once the workers turn it on
    exhaust(nz, W("add") - 0.2, DUR, rate=3.0, rise=-1.6, name=f"d_gas{k}", seed=k + 11)
for k in range(10):                    # "bananas make that gas on their own": little puffs rising off the fruit
    r = random.Random(k + 500)
    exhaust(D + V((-3.6 + r.randint(0, 3) * 2.4 + r.uniform(-0.3, 0.3), -1.8 + r.randint(0, 2) * 1.7, 1.75)), W("make") - 0.1, W("Over") + 0.5, rate=2.0, rise=0.9, name=f"d_own{k}", seed=k + 40)
wk = []
for i, (x, y, yw) in enumerate(((-4.4, -3.0, 20), (4.6, -3.0, -20), (5.0, 2.8, 200))):
    q = Person(f"d_w{i}", at=D + V((x, y, 0)), yaw=yw, outfit=["#f2c230", "#e07a2e", "#3f5f8a"][i], hair="#3a2a1e", hat="hardhat",
               hat_color=["#f4f4f0", "#f2c230", "#f4f4f0"][i], seed=60 + i, patches=("tag",), tag_text="RIPEN")
    q.pose(0, "hold", dur=0.01); q.liven(0, DUR, every=1.1); wk.append(q)
wk[0].pose(W("add"), "press", side=1); wk[0].expr(W("add"), "smug"); wk[1].expr(W("yellow"), "laugh"); wk[1].pose(W("yellow"), "raise")
mD = Person("marcoD", at=D + V((1.5, -7.0, 0)), yaw=0, **MARCO)
mD.hide(-1); mD.show(W("At") - 0.1); mD.hide(W("Workers")); mD.pose(W("At"), "wave"); mD.expr(W("At"), "happy")
for k in range(4): cone(D + V((-6 + k * 4, -9, 0)), name="d_cone")
sun(D + V((0, 0, 40)), energy=3.0, rot=(-40, 10, 140), name="d_sun")

# ============================================================== E: the dock -> another truck
E = V((3000, 0, 0))
box((120, 80, 0.05), E + V((0, 0, -0.05)), M("#8d8a83", rough=0.7), bevel=0.0, name="e_lot")
dock_face(E + V((0, 12, 0)), n=8, spacing=4.0, h=8, col="#9aa0a6", lit=False, open_door=3, name="e_dock")
semi(E + V(((3 - 3.5) * 4.0, -1.6, 0)), yaw=-90, cab="#1769ff", trailer="#f2f2ee", name="e_truck", lights_on=False)
fk = forklift(E + V((-12, 11.2, 1.2)), yaw=0, lights=True, name="e_fork")
pl = banana_pallet(E + V((-10.4, 11.2, 1.2)), YELLOW, layers=6, name="e_pal")
for ob, x0, x1 in ((fk["root"], -12, -5.6), (pl, -10.4, -4.0)):
    key(ob, -1, loc=E + V((x0, 11.2, 1.2))); key(ob, W("onto") - 0.3, loc=E + V((x0, 11.2, 1.2))); key(ob, W("store"), loc=E + V((x1, 11.2, 1.2)))
for i in range(4):
    q = Person(f"e_w{i}", at=E + V((-10 + i * 6, 7.0, 0)), yaw=180 + (i - 1.5) * 20, outfit=["#f2c230", "#3f5f8a", "#e07a2e", "#2f8a52"][i], hair="#3a2a1e",
               hat="hardhat", hat_color="#f4f4f0", seed=70 + i, patches=())
    q.liven(0, DUR, every=1.1)
sun(E + V((0, 0, 40)), energy=3.4, rot=(-45, 10, 120), name="e_sun")

# ============================================================== F: the store (yellow bananas, a shopper)
F = V((3000, 1000, 0))
for i in range(20):
    for j in range(14): box((0.6, 0.6, 0.02), F + V((-6 + i * 0.6, -4 + j * 0.6, -0.02)), M("#f2efe8" if (i + j) % 2 else "#d9d4c8", rough=0.4), bevel=0.0, name="f_tile")
box((14, 0.2, 4), F + V((0, 4.4, 0)), M("#f4f2ec", rough=0.7), bevel=0.0, name="f_wall")
board(F + V((0, 4.25, 2.8)), 4.0, 0.8, ["FRESH PRODUCE"], bg="#2f8a52", fg="#ffffff", emit=0.5, depth=0.03, name="f_sign")
produce_stand(F + V((0, 1.5, 0)), YELLOW, w=3.0, name="f_stand")
produce_stand(F + V((-3.6, 1.8, 0)), banana_mat("f_apples", col=(0.78, 0.12, 0.1)), w=2.0, name="f_apples")
sh = Person("f_shopper", at=F + V((1.3, -0.4, 0)), yaw=-10, outfit="#7a4fd0", hair="#7a4a2a", hair_style="bun", seed=81, patches=())
bnF = banana_bunch(V((0, 0, 0)), YELLOW, n=6, size=1.6, name="f_hand"); sh.hold("R", bnF, offset=(0, -0.08, 0))
sh.pose(0, "hold", dur=0.01); sh.expr(0, "happy"); sh.pose(W("banana") - 0.1, "raise"); sh.expr(W("green", 1, W("counter")), "shocked")
for i in range(3):
    q = Person(f"f_s{i}", at=F + V((-4 + i * 3.6, -2.6, 0)), yaw=180 + i * 25, outfit=["#3f5f8a", "#c8352f", "#2f8a52"][i], hair="#3a2a1e", seed=90 + i, patches=())
    q.liven(0, DUR, every=1.2)
light("AREA", F + V((0, 0, 3.8)), 500, col=(1.0, 0.96, 0.9), size=9, name="f_lights")
light("SUN", F + V((0, 0, 20)), 0.6, col=(1.0, 0.95, 0.9), size=3, rot=(-50, 0, 30), name="f_sun")

# ============================================================== cameras
RX = lambda tt: -120 + 22 * tt          # Marco's rig x on the highway
fly(0.0, t("It's"), [A + V((22, -20, 6.0)), A + V((13, -12, 4.2)), A + V((9.6, -8.2, 3.4))], [A + V((8.6, -3.4, 3.1)), A + V((8.4, -3.4, 3.2)), A + V((8.2, -3.4, 3.2))], lens=[22, 26, 30], ease="snap")
fly(t("It's"), t("They"), [B + V((-1.2, 0, 1.9)), B + V((4, 0, 2.1)), B + V((8.5, 0, 2.2))], [B + V((6, 0, 1.6)), B + V((10, 0, 1.4)), B + V((13.5, 0, 1.5))], lens=22, into="cut")
fly(t("They"), t("Now"), [A + V((-50, -30, 40)), A + V((-20, -20, 26)), A + V((4, -14, 12))], [A + V((-10, 60, 8)), A + V((0, 50, 6)), A + V((8, 0, 2.5))], lens=[20, 20, 22], into="cut")
_hk = [t("Now") + k * (t("Not") - t("Now")) / 3 for k in range(4)]
fly(_hk[0], _hk[-1], [R + V((RX(tt) + [-10, -2, 8, 16][k], [-13, -12, -11, -9][k], [3.0, 4.2, 5.0, 4.0][k])) for k, tt in enumerate(_hk)],
    [R + V((RX(tt) + 1, -1.9, 2.0)) for tt in _hk], lens=22, ease="linear", into="cut")
orbit(t("Not"), t("So"), C + V((0, 0.6, 0)), 5.2, -30, 25, h0=2.0, h1=1.7, look_z=1.5, lens=22, r1=4.4, into="cut")
fly(t("So"), t("At"), [K + V((0.3, -1.0, 1.65)), K + V((0.4, -0.8, 1.55))], [K + V((0.92, -0.4, 1.3)), K + V((0.9, -0.5, 1.3))], lens=26, into="cut")
fly(t("At"), t("Workers"), [D + V((3, -16, 3.2)), D + V((1.5, -10, 2.6)), D + V((0.5, -6.2, 2.4))], [D + V((0, -4, 2.0)), D + V((0, -2, 1.8)), D + V((0, 0, 1.6))], lens=22, into="cut")
orbit(t("Workers"), t("Bananas", 1, W("gas")), D + V((0, 0, 0)), 3.6, 200, 150, h0=3.4, h1=3.0, look_z=1.4, lens=20, r1=3.2, into="cut")
fly(t("Bananas", 1, W("gas")), t("Over"), [D + V((-1.6, -3.0, 2.2)), D + V((-1.0, -2.8, 2.4))], [D + V((-1.2, -1.8, 1.75)), D + V((-0.6, -1.4, 1.9))], lens=24)
fly(t("Over"), t("Then"), [D + V((3.0, -3.2, 1.6)), D + V((2.0, -2.0, 3.6)), D + V((0.0, -1.0, 4.4))], [D + V((0.5, 0, 1.4)), D + V((0, 0, 1.2)), D + V((0, 0.5, 1.0))], lens=[22, 20, 20])
fly(t("Then"), t("So", 1, W("store")), [E + V((8, -10, 4.5)), E + V((-6, -4, 4.5)), E + V((-8.5, 4, 3.2))], [E + V((-3, 6, 2.0)), E + V((-6, 10.6, 2.0)), E + V((-6, 11.2, 2.0))], lens=22, into="cut")
orbit(t("So", 1, W("store")), DUR, F + V((0.6, 1.0, 0)), 4.6, -25, 25, h0=1.8, h1=2.4, look_z=1.2, lens=22, r1=5.6, into="cut")
