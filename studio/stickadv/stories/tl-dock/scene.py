# tl-dock: "Dock Nine in the Rain" (TruLoader, Dec 18) -- sight-side backing + GOAL. 3D route, rainy night + a sunny training yard.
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
night_sky(1.0, tint=(0.04, 0.05, 0.1))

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

# ============================================================== SET A: the rainy warehouse lot at night
# layout: dock wall face at y=30 (doors face -Y), dock 9 at x=0. Dropped trailers (no tractors) in the other docks span y 15.2..29.8.
# Jada (cab toward -Y at yaw -90, driver side = +X) backs up x=0. She stops short at root y=-1 (trailer rear 12.6), the forklift
# parked in the slot at y 17.5 backs out to y 14.2, turns and drives east under the neighbours' noses, then she backs in.
A = V((0, 0, 0))
wet_ground(A + V((0, 0, 0)), (260, 140), name="a_wet")
SP = 3.4
dock_face(A + V((-(8 - 6.5) * SP, 30, 0)), n=14, spacing=SP, h=10, col="#7d838a", lit=True, open_door=8, name="a_dock")
board(A + V((0, 29.6, 7.0)), 14, 1.4, ["NORTHGATE DISTRIBUTION"], bg="#1d2a44", fg="#f4f4f0", emit=0.6, name="a_wsign")
TRC = ["#e6e4de", "#d8d6cf", "#cfcac0", "#e9e2cf"]
for i in range(14):
    if i in (8, 1, 4, 12): continue
    semi(A + V(((i - 8) * SP, 16.2, 0)), yaw=-90, trailer=TRC[i % 4], name=f"a_parked{i}", lights_on=False, tractor=False)
rig = semi(A + V((-30, -6, 0)), yaw=0, cab="#1769ff", trailer="#ecebe6", name="jada")
r_ = rig["root"]
T_SO, T_SETS, T_THE = W("So"), W("sets"), W("The", 1, 20.0)
key(r_, -1, loc=A + V((-30, -6, 0)), rot=(0, 0, 0)); key(r_, T_SO, loc=A + V((-30, -6, 0)), rot=(0, 0, 0))
key(r_, T_SETS, loc=A + V((-8, -6, 0)), rot=(0, 0, 0)); key(r_, T_THE, loc=A + V((12, -6, 0)), rot=(0, 0, 0))
key(r_, T_THE + 0.02, loc=A + V((0, -12, 0)), rot=(0, 0, -90))          # (jump hidden: the training yard is on screen)
key(r_, W("She", 1, 26.0), loc=A + V((0, -12, 0)), rot=(0, 0, -90))
key(r_, W("stops"), loc=A + V((0, -1, 0)), rot=(0, 0, -90)); key(r_, W("climbs") + 0.55, loc=A + V((0, -1, 0)), rot=(0, 0, -90))
key(r_, W("kisses") - 0.01, loc=A + V((0, 1.4, 0)), rot=(0, 0, -90))
key(r_, W("kisses"), loc=A + V((0, 11.8, 0)), rot=(0, 0, -90))           # (jump hidden by the hard cut to the dock close-up)
key(r_, W("scratch"), loc=A + V((0, 16.1, 0)), rot=(0, 0, -90)); lin(r_)
kmat(rig["tail"], 0, 6.0)
fk = forklift(A + V((0, 17.5, 0)), yaw=-90, lights=False, name="a_fork")
FK0 = W("waves") + 0.35
key(fk["root"], -1, loc=A + V((0, 17.5, 0)), rot=(0, 0, -90)); key(fk["root"], FK0, loc=A + V((0, 17.5, 0)), rot=(0, 0, -90))
key(fk["root"], FK0 + 0.5, loc=A + V((0, 14.2, 0)), rot=(0, 0, -90)); key(fk["root"], FK0 + 1.0, loc=A + V((0.4, 14.2, 0)), rot=(0, 0, 0))
key(fk["root"], FK0 + 2.4, loc=A + V((9.0, 14.2, 0)), rot=(0, 0, 0)); lin(fk["root"])
kmat(fk["lamp"], 0, 0.0); kmat(fk["lamp"], FK0 - 0.2, 0.0); kmat(fk["lamp"], FK0, 9.0)
fkb = light("SPOT", A + V((0, 16.3, 2.3)), 0, col=(1, 0.95, 0.8), size=0.1, rot=(70, 0, 180), name="a_fkbeam", spot=60)
fkb.parent = fk["root"]; fkb.matrix_parent_inverse = fk["root"].matrix_world.inverted()
fkb.data.energy = 0; fkb.data.keyframe_insert("energy", frame=int(FK0 * 30) - 6); fkb.data.energy = 900; fkb.data.keyframe_insert("energy", frame=int(FK0 * 30))
rain(A + V((0, 6, 0)), size=(80, 50), n=420, top=14, name="a_rain")
for (x, y) in ((-26, -24), (26, -24), (-48, 6), (48, 6), (0, -34)):
    cyl(0.12, 10, A + V((x, y, 0)), M("#6a6e74", rough=0.4, metal=0.7), seg=12, name="a_pole")
    box((1.2, 0.4, 0.2), A + V((x, y, 10)), emit_mat("a_sodium", (1.0, 0.62, 0.25), 10.0), bevel=0.02, name="a_head")
    light("SPOT", A + V((x, y, 9.8)), 9000, col=(1.0, 0.62, 0.3), size=0.4, name="a_sodiumspot", spot=110)
light("SPOT", A + V((6, 8, 9)), 6000, col=(1.0, 0.7, 0.4), size=0.4, name="a_yardspot", spot=100)
light("SUN", A + V((0, 0, 30)), 2.0, col=(0.45, 0.6, 1.0), size=2, rot=(-35, 20, 160), name="a_moon")
light("AREA", A + V((0, -40, 25)), 8000, col=(0.4, 0.5, 1.0), size=60, rot=(50, 0, 0), name="a_fill")
box((3, 3, 2.6), A + V((-50, -20, 0)), M("#c9c4b8", rough=0.8), bevel=0.05, name="a_guardshack")
box((1.0, 0.05, 0.8), A + V((-50, -21.52, 1.2)), emit_mat("a_shackwin", (1.0, 0.85, 0.6), 2.5), bevel=0.0, name="a_shackwin")
light("POINT", A + V((-50, -22.4, 2.0)), 120, col=(1.0, 0.8, 0.55), size=0.3, name="a_shacklight")
for k in range(6): cone(A + V((-40 + k * 2.5, -22, 0)), name="a_cone")
for k in range(4): puddle(A + V((-12 + k * 9, -9 + (k % 2) * 4, 0.005)), rx=2.5, ry=1.5, col="#30343a", name="a_puddle")
JX = 2.0
jada = Person("jada", at=A + V((JX, -4.3, 0)), yaw=0, outfit="#e07a2e", hair="#2a1a12", hair_style="bun", hat="cap", hat_color="#1d2a44", seed=14, tag_text="JADA", trim="#f4f4f0")
jada.hide(-1); jada.show(W("Gets") - 0.1); jada.expr(W("Gets"), "determined")
jada.walk(W("Gets") + 0.2, W("A", 1, 42.0) - 0.1, A + V((2.6, 11.4, 0)), hz=2.2); jada.turn(W("A", 1, 42.0) - 0.1, -157)
jada.expr(W("forklift"), "shocked"); jada.pose(W("forklift") + 0.3, "point", side=-1); jada.look(W("forklift"), yaw=0)
jada.pose(W("behind"), "hold", side=1); jada.expr(W("rain"), "worried")
jada.pose(W("waves"), "wave"); jada.expr(W("waves"), "smug"); jada.expr(W("clear"), "happy"); jada.hide(W("climbs"))
torch = cyl(0.035, 0.22, V((0, 0, 0)), M("#2a2c30", rough=0.4, metal=0.6), rot=(90, 0, 0), seg=16, name="a_torch"); jada.hold("R", torch, offset=(0, -0.08, 0))
beam = light("SPOT", A + V((2.4, 11.8, 1.25)), 0, col=(1, 0.97, 0.9), size=0.05, name="a_beam", spot=22); aim(beam, A + V((0, 17.5, 0.8)))
for t, e in ((W("A", 1, 42.0), 0), (W("forklift") - 0.2, 2200), (W("climbs") - 0.1, 2200), (W("climbs"), 0)):
    beam.data.energy = e; beam.data.keyframe_insert("energy", frame=int(t * 30))
workers = []
for i, x in enumerate((-13.6, -6.8, 10.2, 20.4)):
    p = Person(f"a_w{i}", at=A + V((x + 1.7, 29.4, 1.2)), yaw=(i - 1.5) * 15, outfit=["#f2c230", "#e07a2e", "#f2c230", "#5a6a7a"][i], hair="#3a2a1e", hat="hardhat", hat_color=["#f4f4f0", "#f2c230", "#e07a2e", "#f4f4f0"][i], seed=60 + i, patches=("tag",), tag_text="")
    p.pose(0, ["hold2", "cross", "hips", "rest"][i], dur=0.01); p.expr(0, ["neutral", "talk", "smug", "neutral"][i]); p.say(3 + i, 7 + i)
    p.look(W("stops"), yaw=-40 if x > 0 else 40); p.expr(W("scratch"), "happy"); p.pose(W("scratch") + 0.1, "raise" if i % 2 else "wave")
    workers.append(p)
guard = Person("a_guard", at=A + V((-48, -22.6, 0)), yaw=20, outfit="#1d2a44", hair="#1b1b1b", hat="cap", hat_color="#1d2a44", seed=70, tag_text="SECURITY", trim="#f2c230")
guard.pose(0, "hold", dur=0.01); guard.expr(0, "neutral"); guard.look(14, yaw=40)
umb = cyl(0.9, 0.35, V((0, 0, 0)), M("#c8352f", rough=0.5), seg=24, r2=0.05, name="a_umbrella")
walker = Person("a_walker", at=A + V((-25, -16, 0)), yaw=90, outfit="#7a4fd0", hair="#3a2a1e", hat="cap", hat_color="#7a4fd0", seed=71, patches=())
walker.pose(0, "raise", dur=0.01); walker.hold("R", umb, offset=(0, 0, 0.5)); walker.walk(0, 14, A + V((-5, -16, 0)), hz=1.4)

# ============================================================== SET B: a sunny CDL training yard (the manual)
B = V((1000, 0, 0))
box((200, 140, 0.05), B + V((0, 0, -0.05)), M("#8d8a83", rough=0.8), bevel=0.0, name="b_lot")
for k in range(12): cone(B + V((-10 + (k % 6) * 4, 6 + (k // 6) * 8, 0)), name="b_cone")
for k in range(6): box((0.15, 8, 0.012), B + V((-12 + k * 4.8, 10, 0.0)), WHITE_LINE, bevel=0.0, name="b_line")
semi(B + V((-24, -4, 0)), yaw=20, cab="#c8352f", trailer="#e6e4de", name="b_trainer", lights_on=False)
board(B + V((6, -2, 0)), 5.6, 2.6, ["BACK TOWARD", "THE DRIVER'S SIDE", "WHENEVER YOU CAN"], bg="#f4f2ec", fg="#1d2a44", frame="#1769ff", post=0.8, name="b_rule")
manual = book(V((0, 0, 0)), col="#1769ff", title="CDL", name="b_manual"); manual.scale = (2.2, 2.2, 2.2)
box((40, 14, 7), B + V((0, 30, 0)), M("#d9cdb4", rough=0.8), bevel=0.05, name="b_school")
board(B + V((0, 22.9, 5.0)), 10, 1.4, ["TRUCK DRIVING SCHOOL"], bg="#1d2a44", fg="#f2c230", name="b_schoolsign")
inst = Person("b_inst", at=B + V((3.4, -3.6, 0)), yaw=-30, outfit="#1d2a44", hair="#7a7a7a", hat="cap", hat_color="#c8352f", seed=80, tag_text="INSTRUCTOR", trim="#f2c230")
inst.pose(0, "hold", dur=0.01); inst.hold("R", manual, offset=(0, -0.1, 0.05)); inst.expr(0, "smug"); inst.say(W("The", 1, 20.0), W("can") + 0.2)
inst.pose(W("Back", 1, 23.0), "point", side=-1); inst.look(W("Back", 1, 23.0), yaw=60); inst.expr(W("driver's"), "determined")
for i in range(4):
    p = Person(f"b_s{i}", at=B + V((-1 + i * 1.6, -7.0 - (i % 2) * 0.6, 0)), yaw=180 - 15 + i * 10, outfit=["#2f8a52", "#e07a2e", "#7a4fd0", "#3f5f8a"][i], hair=["#1b1b1b", "#7a4a2a", "#3a2a1e", "#b07a3c"][i], hair_style="bun" if i in (1, 3) else "short", seed=90 + i, patches=())
    p.pose(0, ["cross", "hold", "chin", "hips"][i], dur=0.01); p.expr(0, "neutral"); p.expr(W("plainly"), "happy" if i % 2 else "stare")
sun(B + V((0, 0, 50)), energy=3.6, rot=(-48, 10, 150), name="b_sun")
light("AREA", B + V((0, -40, 30)), 7000, col=(0.75, 0.85, 1.0), size=70, rot=(50, 0, 0), name="b_fill")

# ============================================================== SET C: Jada's cab (window down, mirror, wipers, rain)
C = V((2000, 0, 0))
DASH = M("#23252b", rough=0.55)
box((3.0, 2.6, 0.05), C, M("#2a2c31", rough=0.8), bevel=0.0, name="c_floor")
box((0.8, 2.6, 1.25), C + V((1.05, 0, 0)), DASH, bevel=0.08, name="c_dash")
box((0.05, 2.5, 1.2), C + V((1.45, 0, 1.25)), GLASS_CLEAR, bevel=0.0, rot=(0, -14, 0), name="c_ws")
box((3.0, 0.08, 1.0), C + V((0, -1.3, 0)), M("#3a3d44", rough=0.6), bevel=0.03, name="c_doorR")
box((1.9, 0.04, 1.0), C + V((0.2, -1.32, 1.1)), GLASS_CLEAR, bevel=0.0, name="c_winR")
box((3.0, 0.08, 1.0), C + V((0, 1.3, 0)), M("#3a3d44", rough=0.6), bevel=0.03, name="c_doorL")    # left window rolled down (no glass)
box((3.0, 2.6, 0.08), C + V((0, 0, 2.55)), M("#3a3d44", rough=0.6), bevel=0.03, name="c_ceiling")
box((0.08, 2.6, 2.6), C + V((-1.4, 0, 0)), M("#4a3d33", rough=0.8), bevel=0.0, name="c_back")
torus(0.24, 0.025, C + V((0.5, 0.45, 1.02)), M("#121316", rough=0.4), rot=(0, 62, 0), name="c_wheel")
mir = box((0.06, 0.35, 0.55), C + V((0.8, 1.85, 1.55)), CHROME, bevel=0.02, name="c_mirror")
box((0.06, 0.35, 0.55), C + V((0.8, -1.85, 1.55)), CHROME, bevel=0.02, name="c_mirrorR")
box((0.02, 0.27, 0.45), C + V((0.76, -1.85, 1.57)), M("#0b0c10", rough=0.1), bevel=0.0, name="c_mirrorRface")
box((0.02, 0.27, 0.45), C + V((0.76, 1.85, 1.57)), M("#c9ced6", rough=0.02, metal=1.0), bevel=0.0, name="c_mirrorface")
for sy in (-0.6, 0.6):
    wp = box((0.04, 0.9, 0.04), C + V((1.5, sy, 0.75)), DARK, bevel=0.0, name="c_wiper")
    for k in range(int(DUR / 0.9) + 1): key(wp, k * 0.9, rot=(0, -14, 0)); key(wp, k * 0.9 + 0.45, rot=(70 if sy < 0 else -70, -14, 0))
wet_ground(C + V((40, 0, -1.2)), (200, 120), name="c_wet")
for k in range(5): semi(C + V((-30 + k * 3.8, 22, -1.2)), yaw=-90, cab=["#2f8a52", "#c8352f", "#3f5f8a", "#e07a2e", "#7a4fd0"][k], trailer="#d8d6cf", name=f"c_far{k}", lights_on=False)
rain(C + V((10, 0, -1.2)), size=(40, 30), n=160, top=10, name="c_rain")
light("POINT", C + V((0.9, 0.3, 1.3)), 10, col=(0.35, 0.6, 1.0), size=0.2, name="c_dashlight")
light("AREA", C + V((0.2, 0.3, 2.45)), 14, col=(1.0, 0.85, 0.65), size=0.8, name="c_dome")
light("SPOT", C + V((0, -8, 6)), 2500, col=(1.0, 0.62, 0.3), size=0.3, name="c_sodium", spot=90)
jadaC = Person("jadaC", at=C + V((-0.1, 0.45, 0.15)), yaw=90, outfit="#e07a2e", hair="#2a1a12", hair_style="bun", hat="cap", hat_color="#1d2a44", seed=14, tag_text="JADA", trim="#f4f4f0")
jadaC.rise(0, -0.12, 0.01); jadaC.pose(0, "hold2", dur=0.01); jadaC.expr(0, "neutral")
jadaC.look(W("right"), yaw=-50); jadaC.expr(W("blind"), "worried"); jadaC.look(W("She'd"), yaw=-60, pitch=-5)
jadaC.look(W("rolls"), yaw=70, pitch=-5); jadaC.expr(W("watches"), "determined"); jadaC.lean_to(W("mirror"), roll=-8)
jadaC.expr(W("Slow"), "stare"); jadaC.look(W("Halfway"), yaw=0); jadaC.expr(W("off"), "worried")

# ============================================================== cameras
def S(t0, t1, k0, k1, lens=(22.0, 22.0), into="dissolve"):
    cam_shot(t0, t1, [(t0, k0[0], k0[1], lens[0]), (t1, k1[0], k1[1], lens[1])], into=into)
JE = A + V((2.6, 8.4, 0))
jE = Person("jadaE", at=JE, yaw=-30, outfit="#e07a2e", hair="#2a1a12", hair_style="bun", hat="cap", hat_color="#1d2a44", seed=14, tag_text="JADA", trim="#f4f4f0")
jE.hide(-1); jE.show(W("Want") - 0.1); jE.expr(0, "happy"); jE.say(W("Want"), W("bio") + 0.2)
ph = phone(V((0, 0, 0)), screen="TruLoader", name="a_phone"); ph.scale = (1.6, 1.6, 1.6); vis(ph, [(W("Find") - 0.2, DUR + 1)]); jE.hold("R", ph, offset=(0, -0.08, 0.04))
jE.pose(W("Find") - 0.1, "hold", side=1); jE.expr(W("Find"), "grin")
CJ = C + V((-0.1, 0.45, 1.42))
t = W
S(0.0, t("Jada"), (A + V((-20, -40, 18)), A + V((0, 18, 2))), (A + V((-14, -34, 14)), A + V((0, 18, 2))))
S(t("Jada"), t("There's"), (C + V((3.2, 0.3, 1.75)), CJ), (C + V((2.6, 0.35, 1.7)), CJ), lens=(30, 30))
S(t("There's"), t("About"), (A + V((0, 2, 4.0)), A + V((0, 22, 2.0))), (A + V((0, 6, 3.4)), A + V((0, 22, 1.8))), lens=(24, 24))
S(t("About"), t("She"), (A + V((-0.4, 10.5, 1.4)), A + V((-2.1, 20, 1.5))), (A + V((-0.4, 11.5, 1.3)), A + V((-2.1, 20, 1.5))), into="cut")
S(t("She"), t("But"), (C + V((0.95, -0.55, 1.5)), CJ), (C + V((0.92, -0.45, 1.5)), CJ), lens=(24, 24))
S(t("But"), t("She'd"), (A + V((-22, -15, 2.2)), A + V((-27, -7, 1.8))), (A + V((-21, -14, 2.0)), A + V((-27, -7, 1.8))))
S(t("She'd"), t("So"), (A + V((-25.3, -8.0, 2.25)), A + V((-40, -8.6, 1.9))), (A + V((-25.3, -8.1, 2.25)), A + V((-40, -8.9, 1.9))), lens=(24, 26), into="cut")
S(t("So"), t("sets"), (A + V((-10, -30, 16)), A + V((-10, -6, 1))), (A + V((10, -30, 14)), A + V((15, -6, 1))))
S(t("sets"), t("The", 1, 20.0), (A + V((32, -14, 2.2)), A + V((10, -6, 1.8))), (A + V((34, -12, 2.2)), A + V((16, -6, 1.8))))
S(t("The", 1, 20.0), t("says"), (B + V((5.2, -6.4, 1.7)), B + V((3.4, -3.6, 1.45))), (B + V((5.0, -6.0, 1.7)), B + V((3.4, -3.6, 1.45))), into="cut")
S(t("says"), t("Back", 1, 23.0), (B + V((0.5, -4.6, 2.0)), B + V((0.8, -7.2, 1.3))), (B + V((0.8, -4.9, 2.0)), B + V((0.8, -7.2, 1.3))))
S(t("Back", 1, 23.0), t("She", 1, 26.0), (B + V((6, -12.5, 2.2)), B + V((6, -2, 2.1))), (B + V((6, -11.5, 2.2)), B + V((6, -2, 2.1))), lens=(18, 18), into="cut")
S(t("She", 1, 26.0), t("watches"), (C + V((0.1, 2.3, 1.55)), CJ), (C + V((0.05, 2.1, 1.5)), CJ), lens=(26, 26))
def rigY(tt): return -12 + (tt - W("She", 1, 26.0)) * 11.0 / (W("stops") - W("She", 1, 26.0))
_mk = [t("watches") + k * (t("Slow") - t("watches")) / 3 for k in range(4)]
cam_shot(_mk[0], _mk[-1], [(tt, A + V((2.35 + 0.05 * k, rigY(tt) - 3.6, 2.25)), A + V((1.35, rigY(tt) + 12.5, 1.6)), 24.0) for k, tt in enumerate(_mk)], into="cut")
S(t("Slow"), t("As"), (A + V((4.5, -4, 1.1)), A + V((1.3, 8, 1.2))), (A + V((4.6, -3.5, 1.1)), A + V((1.3, 9, 1.2))), lens=(24, 24))
S(t("As"), t("Halfway"), (A + V((0, 2, 14)), A + V((0, 14, 0))), (A + V((0, 3, 13)), A + V((0, 15, 0))))
S(t("Halfway"), t("So", 1, 36.0), (C + V((1.0, -0.25, 1.4)), CJ), (C + V((0.95, -0.2, 1.42)), CJ), lens=(22, 22), into="cut")
S(t("So", 1, 36.0), t("Truckers"), (A + V((5.5, -8, 1.7)), A + V((2.0, -4.3, 1.4))), (A + V((5.2, -6.5, 1.7)), A + V((2.0, -3.5, 1.4))))
_tk = [t("Truckers") + k * (t("A", 1, 42.0) - t("Truckers")) / 4 for k in range(5)]
cam_shot(_tk[0], _tk[-1], [(tt, V(jada.pos.at(tt)) + V((2.8, -2.6, 1.8)), V(jada.pos.at(tt)) + V((0, 0.6, 1.35)), 22.0) for tt in _tk])
S(t("A", 1, 42.0), t("in", 1, 45.0), (A + V((3.6, 10.0, 1.75)), A + V((0, 17.5, 0.9))), (A + V((3.5, 10.3, 1.75)), A + V((0, 17.5, 0.9))), lens=(26, 28), into="cut")
S(t("in", 1, 45.0), t("She", 1, 47.0), (A + V((0.7, 14.4, 1.9)), A + V((2.6, 11.4, 1.5))), (A + V((0.8, 14.3, 1.9)), A + V((2.6, 11.4, 1.5))), lens=(26, 28), into="cut")
S(t("She", 1, 47.0), t("climbs"), (A + V((4.4, 9.6, 2.2)), A + V((0.5, 15, 0.9))), (A + V((4.6, 9.8, 2.2)), A + V((2.0, 15, 0.9))))
S(t("climbs"), t("kisses"), (A + V((-14, -9, 3.5)), A + V((0, -3, 1.8))), (A + V((-12, -7, 3.2)), A + V((0, -1.5, 1.8))))
S(t("kisses"), t("Want"), (A + V((-2.0, 23.5, 5.4)), A + V((0, 29.6, 1.6))), (A + V((-2.0, 24.3, 5.2)), A + V((0, 29.6, 1.6))), into="cut")
S(t("Want"), t("Find"), (A + V((5.2, 5.6, 1.7)), JE + V((0, 0, 1.5))), (A + V((4.9, 5.9, 1.7)), JE + V((0, 0, 1.5))))
S(t("Find"), t("link"), (A + V((3.9, 6.6, 1.45)), JE + V((0.05, 0, 1.15))), (A + V((3.8, 6.8, 1.45)), JE + V((0.05, 0, 1.15))), lens=(30, 30), into="cut")
S(t("link"), DUR, (A + V((6, 4, 2.4)), JE + V((0, 0, 1.6))), (A + V((-18, -26, 16)), A + V((0, 18, 2))))
