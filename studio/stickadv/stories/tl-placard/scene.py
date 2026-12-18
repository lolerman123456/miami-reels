# tl-placard: "The Numbers on a Tanker" (TruLoader, Dec 18) -- hazmat placards, UN 1203, the orange ERG book. 3D route, bright day.
import math, os, json, random
from mathutils import Vector as V, Matrix, Euler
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
day_sky(top=(0.1, 0.32, 0.86), horizon=(0.72, 0.82, 0.96), warm=0.1, strength=0.7)

def vis(ob, windows, kids=True):
    obs = [ob] + (list(ob.children_recursive) if kids else [])
    for o in obs:
        key(o, -1, hide=True)
        for a, b in windows: key(o, a, hide=False); key(o, b, hide=True)
    rk._const(obs)

GR = M("#4f7a3a", rough=0.95)
# ============================================================== SET A: the interstate rollover (sunny afternoon)
A = V((0, 0, 0))
ground(A, (700, 400), GR, name="a_ground")
road(A + V((0, 0, 0)), length=500, axis="x", name="a_eb")
road(A + V((0, -16, 0)), length=500, axis="x", name="a_wb")
for x in range(-240, 250, 4): box((0.1, 0.1, 0.7), A + V((x, -8, 0)), M("#b9bec6", rough=0.4, metal=0.7), bevel=0.0, name="a_rail")
box((500, 0.08, 0.3), A + V((0, -8, 0.5)), M("#b9bec6", rough=0.3, metal=0.8), bevel=0.0, name="a_railbeam")
# the tanker rolls onto its right side on the grass shoulder (pivot on the right bottom edge)
TX = 6.0
tk = tanker(A + V((TX, 7.2, 0)), yaw=0, cab="#2f5d8a", name="tk", lights_on=True)
piv = rk._link(bpy.data.objects.new("tk_pivot", None)); piv.location = A + V((TX, 8.5, 0))
tk["root"].parent = piv; tk["root"].matrix_parent_inverse = Matrix.Translation(piv.location).inverted()
ROLL = -78.0
key(piv, -1, rot=(0, 0, 0)); key(piv, W("rolls") - 0.1, rot=(0, 0, 0)); key(piv, W("interstate") + 0.2, rot=(ROLL, 0, 0))
key(piv, W("interstate") + 0.35, rot=(ROLL + 4, 0, 0)); key(piv, W("Fuel"), rot=(ROLL, 0, 0)); ease_keys(piv)
def rolled(p):
    """world position of a point given in the tanker's upright frame, after the roll"""
    R = Euler((math.radians(ROLL), 0, 0)).to_matrix()
    return piv.location + R @ (V(p) - piv.location)
spill = puddle(A + V((TX - 4, 10.5, 0.02)), rx=1.0, ry=1.0, col="#7a6a2a", name="a_spill")
key(spill, -1, scale=(0.05, 0.05, 0.01)); key(spill, W("leaking"), scale=(0.05, 0.05, 0.01)); key(spill, W("question"), scale=(6.0, 3.4, 0.01))
key(spill, W("Minutes"), scale=(6.6, 3.8, 0.01))
foam = []
for k in range(40):
    r = random.Random(k); f = ball(r.uniform(0.25, 0.6), A + V((TX - 8 + r.uniform(-4, 4), 10.5 + r.uniform(-2.5, 2.5), 0.05)), M("#f8f8f2", rough=0.9, emit=0.1), scale=(1, 1, 0.45), name="a_foam", seg=14)
    vis(f, [(W("Minutes") + k * 0.02, DUR + 1)]); foam.append(f)
fe = fire_engine(A + V((-60, 1.9, 0)), yaw=0, name="a_engine")
key(fe["root"], -1, loc=A + V((-60, 1.9, 0))); key(fe["root"], W("The", 1, 4.0) - 0.8, loc=A + V((-60, 1.9, 0))); key(fe["root"], W("question"), loc=A + V((-14, 1.9, 0))); ease_keys(fe["root"])
for t in [x * 0.35 for x in range(int(DUR / 0.35))]: kmat(fe["bar"], t, 14.0 if int(t / 0.35) % 2 == 0 else 2.0)
cop = police_car(A + V((-26, -3.0, 0)), yaw=20, name="a_cop")
for t in [x * 0.3 for x in range(int(DUR / 0.3))]:
    kmat(cop["blue"], t, 16.0 if int(t / 0.3) % 2 == 0 else 1.0); kmat(cop["red"], t, 1.0 if int(t / 0.3) % 2 == 0 else 16.0)
for k, x in enumerate((-52, -60, -68, -77)):
    pickup(A + V((x, -1.9 if k % 2 else 1.9, 0)), yaw=0, col=["#8a8f96", "#c8352f", "#2f8a52", "#f2c230"][k], name=f"a_car{k}", beams=False)
for k in range(9): cone(A + V((-20 + k * 2.2, 4.4, 0)), name="a_cone")
for k in range(4):
    fl = ball(0.08, A + V((-30 + k * 3, -0.2, 0.05)), emit_mat("a_flare", (1.0, 0.2, 0.08), 20.0), name="a_flare", seg=10)
for k in range(30):
    r = random.Random(50 + k); x = r.uniform(-200, 220); y = r.choice([r.uniform(16, 70), r.uniform(-70, -26)])
    (pine if r.random() < 0.5 else tree)(A + V((x, y, 0)), h=r.uniform(6, 11), name="a_tree")
tufts(A + V((0, 11, 0)), (120, 6), n=120, seed=3, name="a_tuft", avoid=((TX - 4, 10.5, 7),))
board(A + V((60, -10, 0)), 4.0, 2.0, ["EXIT 42", "1 MILE"], bg="#1f6a3a", fg="#ffffff", post=4.0, name="a_exit")
sun(A + V((0, 0, 50)), energy=3.6, rot=(-46, 10, 150), name="a_sun")
light("AREA", A + V((0, -40, 30)), 7000, col=(0.75, 0.85, 1.0), size=70, rot=(50, 0, 0), name="a_fill")
# people
cap = Person("cap", at=A + V((-12.5, -1.6, 0)), yaw=-60, outfit="#c8a86a", hair="#2a1a12", hat="hardhat", hat_color="#1b1d22", seed=5, trim="#f2c230", tag_text="FIRE", patches=("tag",))
cap.expr(0, "neutral"); cap.pose(0, "rest", dur=0.01)
cap.hide(-1); cap.show(W("question") - 0.2)
cap.walk(W("question") + 0.1, W("What") + 0.3, A + V((-10, 0.5, 0)), hz=1.6); cap.expr(W("What"), "worried"); cap.say(W("What"), W("truck") + 0.3)
cap.walk(W("He") + 0.2, W("trailer") + 0.2, A + V((-5.8, 4.6, 0)), hz=1.5); cap.turn(W("trailer") + 0.2, 160)
cap.look(W("That", 1, 14.0) - 0.2, yaw=0, pitch=10, roll=-14); cap.pose(W("diamond"), "point"); cap.expr(W("flame"), "stare")
cap.expr(W("answer"), "determined"); cap.pose(W("Twelve") - 0.1, "point"); cap.expr(W("gasoline"), "shocked")
ff2 = Person("ff2", at=A + V((-11, 3.2, 0)), yaw=-120, outfit="#c8a86a", hair="#7a4a2a", hat="hardhat", hat_color="#f2c230", seed=6, trim="#f2c230", patches=())
ff2.hide(-1); ff2.show(W("question")); ff2.pose(0, "hold2", dur=0.01); ff2.walk(W("Minutes") - 0.3, W("control"), A + V((-6, 7.8, 0)), hz=1.5); ff2.expr(W("Nobody"), "happy")
hose = tube([A + V((-14, 2.8, 0.9)), A + V((-10, 4.5, 0.1)), A + V((-7, 7.5, 0.1)), A + V((-5.6, 8.4, 0.9))], 0.06, M("#d8c25a", rough=0.6), name="a_hose")
vis(hose, [(W("Minutes") - 0.3, DUR + 1)])
cop1 = Person("cop1", at=A + V((-24, -4.6, 0)), yaw=10, outfit="#1d2a44", hair="#1b1b1b", hat="cap", hat_color="#1d2a44", seed=7, trim="#f2c230", tag_text="POLICE")
cop1.pose(0, "hips", dur=0.01); cop1.expr(0, "determined"); cop1.pose(W("Move"), "point"); cop1.say(W("Move"), W("back", 1, 42.0) + 0.3)
crowd = []
for i in range(6):
    p = Person(f"a_drv{i}", at=A + V((-44 - i * 2.3, -4.8 + (i % 2) * 0.8, 0)), yaw=-20 + i * 9, outfit=["#e07a2e", "#5a6a7a", "#7a4fd0", "#2f8a52", "#c8352f", "#f2c230"][i],
               hair=["#1b1b1b", "#7a4a2a", "#3a2a1e", "#b07a3c"][i % 4], hair_style="bun" if i in (1, 4) else "short", hat="cap" if i % 3 == 0 else None, hat_color="#1b1d22", seed=60 + i, patches=())
    p.pose(0, ["cross", "hips", "chin", "rest", "hold", "cross"][i], dur=0.01); p.expr(0, ["worried", "shocked", "worried", "stare", "talk", "worried"][i])
    p.walk(W("Move") + 0.1 * i, W("Minutes") - 0.2, A + V((-50 - i * 2.3, -6.0, 0)), hz=1.4); p.expr(W("Nobody"), "happy")
    crowd.append(p)

# ============================================================== SET B: close-up of the tanker's back (upright, sunlit)
B = V((1000, 0, 0))
ground(B, (300, 200), GR, name="b_ground"); road(B + V((0, -6, 0)), length=200, axis="x", name="b_road")
tkB = tanker(B + V((8, 0, 0)), yaw=0, cab="#2f5d8a", name="tkB", lights_on=True)
for k in range(6): cone(B + V((-6.5, -3 + k * 1.2, 0)), name="b_cone")
sun(B + V((0, 0, 50)), energy=3.4, rot=(-40, 10, -120), name="b_sun")
light("AREA", B + V((-20, -10, 10)), 3000, col=(0.85, 0.9, 1.0), size=20, rot=(60, 0, -60), name="b_fill")
fe_glow = light("POINT", B + V((-8, -3, 2.5)), 0, col=(1.0, 0.1, 0.05), size=0.5, name="b_beacon")
for t in [x * 0.35 for x in range(int(DUR / 0.35))]:
    fe_glow.data.energy = 600 if int(t / 0.35) % 2 == 0 else 0; fe_glow.data.keyframe_insert("energy", frame=t * 30)
REAR = B + V((8 - 11.5 - 0.06, 0, 2.2)); REARUN = B + V((8 - 11.5 - 0.08, 0, 1.33))

# ============================================================== SET C: at the engine -- the orange book
C = V((0, 1000, 0))
ground(C, (300, 200), M("#7d7b76", rough=0.85), name="c_ground")
road(C + V((0, -4, 0)), length=200, axis="x", name="c_road")
feC = fire_engine(C + V((0, 2.0, 0)), yaw=0, name="c_engine")
for t in [x * 0.35 for x in range(int(DUR / 0.35))]: kmat(feC["bar"], t, 14.0 if int(t / 0.35) % 2 == 0 else 2.0)
cmp_ = box((1.6, 0.1, 1.4), C + V((-2.0, 0.72, 1.15)), M("#2a2c30", rough=0.5), bevel=0.0, name="c_compartment")
for k in range(3): box((1.4, 0.4, 0.04), C + V((-2.0, 0.5, 1.2 + k * 0.42)), CHROME, bevel=0.0, name="c_shelf")
for k in range(4): book(C + V((-2.5 + k * 0.2, 0.46, 1.36)), col="#ff7a12", title="ERG", name=f"c_ergshelf{k}")
pageBoard = board(C + V((3.0, -1.2, 0)), 2.6, 1.9, ["GUIDE 128", "FLAMMABLE LIQUIDS", "NO SPARKS", "MOVE PEOPLE BACK"], bg="#f6f1e2", fg="#c81e1e", frame="#ff7a12", post=0.0, name="c_page")
pageBoard.location.z = 0.6; pageBoard.rotation_euler.x = math.radians(-8)
vis(pageBoard, [(W("guide") - 0.3, DUR + 1)])
capC = Person("capC", at=C + V((-2.0, -0.6, 0)), yaw=170, outfit="#c8a86a", hair="#2a1a12", hat="hardhat", hat_color="#1b1d22", seed=5, trim="#f2c230", tag_text="FIRE", patches=("tag",))
capC.pose(0, "reach", dur=0.01); capC.expr(0, "determined"); capC.turn(W("It's") - 0.1, 0); capC.pose(W("It's"), "hold"); capC.expr(W("Guidebook"), "smug")
capC.say(W("guide"), W("back", 1, 42.0) + 0.3); capC.expr(W("Flammable", 1, 39.0), "determined"); capC.pose(W("Move"), "point", side=-1)
erg = book(V((0, 0, 0)), col="#ff7a12", title="ERG 2024", name="c_erg"); capC.hold("R", erg, offset=(0, -0.08, 0.02))
ergOpen = book(C + V((-2.05, -0.95, 1.05)), title="128", name="c_ergopen", open_=True); vis(ergOpen, [(W("flips"), W("Minutes"))]); vis(erg, [(-1, W("flips"))])
for i in range(2):
    p = Person(f"c_ff{i}", at=C + V((4.5 + i * 1.8, -1.6, 0)), yaw=-30 - i * 40, outfit="#c8a86a", hair="#3a2a1e", hat="hardhat", hat_color=["#f2c230", "#f4f4f0"][i], seed=80 + i, trim="#f2c230", patches=())
    p.pose(0, ["hold2", "hips"][i], dur=0.01); p.expr(0, "neutral"); p.look(W("It's"), yaw=-40); p.expr(W("country"), "happy"); p.say(W("Guidebook") + 0.2, W("country"))
sun(C + V((0, 0, 50)), energy=3.6, rot=(-50, 8, 140), name="c_sun")
light("AREA", C + V((0, -30, 25)), 6000, col=(0.75, 0.85, 1.0), size=50, rot=(50, 0, 0), name="c_fill")

# ============================================================== SET D: a fire station -- one book in every vehicle
D = V((1000, 1000, 0))
box((60, 40, 0.05), D + V((0, 0, -0.05)), M("#8d8a83", rough=0.8), bevel=0.0, name="d_apron")
box((44, 14, 9), D + V((0, 16, 0)), M("#a83a2a", rough=0.8), bevel=0.05, name="d_station")
for k in range(4):
    x = -15 + k * 10
    box((7.6, 0.1, 6.2), D + V((x, 8.95, 0)), M("#2a2c30", rough=0.4), bevel=0.0, name="d_bay")
    box((7.8, 0.3, 0.4), D + V((x, 8.9, 6.2)), M("#f4f2ec", rough=0.5), bevel=0.0, name="d_bayhead")
board(D + V((0, 8.8, 7.0)), 12.0, 1.5, ["STATION 7"], bg="#f4f2ec", fg="#a83a2a", name="d_sign")
vehicles = []
for k in range(4):
    x = -15 + k * 10
    if k in (0, 2): v = fire_engine(D + V((x, 4.0, 0)), yaw=-90, name=f"d_engine{k}")
    else: v = police_car(D + V((x, 3.0, 0)), yaw=-90, name=f"d_cop{k}")
    vehicles.append(v)
    bk = book(D + V((x, -2.0, 0.0)), col="#ff7a12", title="ERG", name=f"d_erg{k}"); bk.scale = (6, 6, 6)
    pop = W("every", 1, 34.0) + k * 0.18
    key(bk, -1, loc=D + V((x, -2.0, -1.5))); key(bk, pop, loc=D + V((x, -2.0, -1.5))); key(bk, pop + 0.4, loc=D + V((x, -2.0, 0.65))); ease_keys(bk)
    vis(bk, [(pop, DUR + 1)])
sun(D + V((0, 0, 50)), energy=3.6, rot=(-50, 8, 200), name="d_sun")
light("AREA", D + V((0, -30, 25)), 6000, col=(0.75, 0.85, 1.0), size=50, rot=(50, 0, 0), name="d_fill")
for i in range(5):
    p = Person(f"d_crew{i}", at=D + V((-17 + i * 8.5, -4.5 - (i % 2), 0)), yaw=(i - 2) * 12, outfit=["#c8a86a", "#1d2a44", "#c8a86a", "#1d2a44", "#c8a86a"][i],
               hair="#2a1a12", hat=["hardhat", "cap", "hardhat", "cap", "hardhat"][i], hat_color=["#1b1d22", "#1d2a44", "#f2c230", "#1d2a44", "#f4f4f0"][i], seed=90 + i, patches=("tag",), tag_text="")
    p.pose(0, ["hips", "salute", "cross", "rest", "hold"][i], dur=0.01); p.expr(0, "happy"); p.pose(W("every", 1, 34.0) + i * 0.18, "raise")

# ============================================================== SET F: fuel terminal -- next time you pass a tanker / TruLoader
F = V((0, 2000, 0))
box((140, 90, 0.05), F + V((0, 10, -0.05)), M("#8d8a83", rough=0.8), bevel=0.0, name="f_lot")
road(F + V((0, -18, 0)), length=300, axis="x", name="f_road")
for k in range(5):
    cyl(7, 9, F + V((-40 + k * 17, 32, 0)), M("#e9e7e2", rough=0.45, metal=0.3), seg=48, name="f_tank")
    cyl(7.1, 0.4, F + V((-40 + k * 17, 32, 9)), M("#c8352f", rough=0.5), seg=48, name="f_tanktop")
    for j in range(10): box((0.06, 0.06, 9), F + V((-40 + k * 17 + 7.02 * math.cos(j * 0.628), 32 + 7.02 * math.sin(j * 0.628), 0)), M("#b9bec6", rough=0.4, metal=0.7), bevel=0.0, name="f_ladder") if j == 0 else None
canopy(F + V((0, 8, 0)), w=30, d=12, h=6.5, col="#1769ff")
for o in bpy.data.objects:      # daylight: the canopy LEDs only need to glow a little
    if o.type == "LIGHT" and o.name.startswith("canopy_area") and o.location.y > 1900: o.data.energy = 350
for k in range(3):
    box((0.4, 0.4, 5.5), F + V((-9 + k * 9, 8, 0)), M("#b9bec6", rough=0.4, metal=0.7), bevel=0.0, name="f_rackpost")
    tube([F + V((-9 + k * 9, 8, 5.3)), F + V((-9 + k * 9 + 1.5, 7.2, 4.2)), F + V((-9 + k * 9 + 2.2, 7.0, 3.6))], 0.12, M("#2a2c30", rough=0.5), name="f_arm")
tkF = tanker(F + V((4, 6.5, 0)), yaw=0, cab="#c8352f", name="tkF", lights_on=True)
tkPass = tanker(F + V((-80, -16.1, 0)), yaw=0, cab="#2f8a52", name="tkPass", lights_on=True)
key(tkPass["root"], -1, loc=F + V((-90, -16.1, 0))); key(tkPass["root"], W("So", 1, 47.0) - 0.5, loc=F + V((-90, -16.1, 0)))
key(tkPass["root"], W("Want") + 0.3, loc=F + V((30, -16.1, 0)))
carPass = pickup(F + V((-60, -19.9, 0)), yaw=0, col="#7a4fd0", name="f_car", beams=False)
key(carPass["root"], -1, loc=F + V((-75, -19.9, 0))); key(carPass["root"], W("So", 1, 47.0) - 0.5, loc=F + V((-75, -19.9, 0))); key(carPass["root"], W("Want") + 0.3, loc=F + V((40, -19.9, 0)))
board(F + V((30, -4, 0)), 6.0, 1.6, ["FUEL TERMINAL", "TRUCKS ONLY"], bg="#1d2a44", fg="#f4f4f0", post=2.4, name="f_sign")
sun(F + V((0, 0, 50)), energy=3.4, rot=(-40, 10, 120), col=(1.0, 0.92, 0.8), name="f_sun")
light("AREA", F + V((0, -40, 30)), 7000, col=(0.75, 0.85, 1.0), size=70, rot=(50, 0, 0), name="f_fill")
drv = Person("drv", at=F + V((-6.8, 4.5, 0)), yaw=-20, outfit="#2f5d8a", hair="#2a1a12", hat="cap", hat_color="#c8352f", seed=11, tag_text="DRIVER", trim="#f4f4f0")
drv.pose(0, "point", dur=0.01); drv.look(0, yaw=60, pitch=10); drv.expr(0, "determined"); drv.expr(W("lives") - 0.2, "happy")
drv.turn(W("Want") - 0.2, -10); drv.look(W("Want") - 0.2, yaw=0, pitch=0); drv.pose(W("Want"), "rest"); drv.say(W("Want"), W("bio") + 0.2)
ph = phone(V((0, 0, 0)), screen="TruLoader", name="f_phone"); vis(ph, [(W("Find") - 0.2, DUR + 1)]); drv.hold("R", ph, offset=(0, -0.08, 0.04))
drv.pose(W("Find") - 0.1, "hold", side=-1); drv.expr(W("Find"), "grin")
for i in range(3):
    p = Person(f"f_w{i}", at=F + V((6 + i * 4.5, 3.6 + i * 0.4, 0)), yaw=-40 + i * 30, outfit=["#f2c230", "#e07a2e", "#f2c230"][i], hair="#3a2a1e", hat="hardhat", hat_color="#f4f4f0", seed=120 + i, patches=("tag",), tag_text="")
    p.pose(0, ["hold", "point", "hips"][i], dur=0.01); p.expr(0, ["neutral", "talk", "happy"][i]); p.say(48 + i, 52 + i)

# ============================================================== cameras (~32 shots)
def S(t0, t1, keys, into="dissolve", roll=0.0): cam_shot(t0, t1, keys, into=into, roll=roll)
rear = rolled(A + V((TX - 11.5 - 0.06, 7.2, 2.2)))       # the rear placard after the roll
rearUN = rolled(A + V((TX - 11.5 - 0.08, 7.2, 1.33)))
S(0.0, W("Fuel"), [(0.0, A + V((-30, -24, 6)), A + V((TX - 3, 7, 1.5)), 24.0), (W("Fuel"), A + V((-26, -20, 5)), A + V((TX - 3, 8, 1.0)), 24.0)])
S(W("Fuel"), W("The", 1, 4.0), [(W("Fuel"), A + V((TX - 9, 15, 1.4)), A + V((TX - 4, 10.5, 0)), 22.0), (W("The", 1, 4.0), A + V((TX - 9.5, 15.6, 1.6)), A + V((TX - 4, 10.5, 0)), 22.0)], into="cut")
S(W("The", 1, 4.0), W("has"), [(W("The", 1, 4.0), A + V((-6, 7, 2.4)), A + V((-40, 1.9, 1.6)), 30.0), (W("has"), A + V((-6.5, 7.4, 2.4)), A + V((-22, 1.9, 1.6)), 30.0)])
S(W("has"), W("What"), [(W("has"), A + V((-14.5, -4.2, 1.6)), A + V((-12.5, -1.6, 1.45)), 22.0), (W("What"), A + V((-13.2, -4.4, 1.6)), A + V((-11.5, -1.0, 1.45)), 22.0)])
S(W("What"), W("He"), [(W("What"), A + V((-6.6, -2.5, 1.6)), A + V((-10, 0.5, 1.5)), 20.0), (W("He"), A + V((-6.9, -2.1, 1.6)), A + V((-10, 0.5, 1.5)), 20.0)], into="cut")
S(W("He"), W("He", 2), [(W("He"), A + V((TX + 6, 2.0, 3.0)), A + V((TX - 2, 9, 1.5)), 22.0), (W("He", 2), A + V((TX + 4, 1.6, 2.6)), A + V((TX - 2, 9, 1.5)), 22.0)])
S(W("He", 2), W("He", 3), [(W("He", 2), A + V((-30, 12, 1.8)), A + V((-26, 1.9, 1.4)), 22.0), (W("He", 3), A + V((-28, 11, 1.8)), A + V((-26, 1.9, 1.4)), 22.0)])
S(W("He", 3), W("That", 1, 14.0), [(W("He", 3), A + V((-9.2, 1.8, 1.7)), A + V((-5.8, 4.6, 1.4)), 22.0), (W("That", 1, 14.0), A + V((-9.0, 2.2, 1.7)), A + V((-5.8, 4.6, 1.4)), 22.0)])
S(W("That", 1, 14.0), W("means"), [(W("That", 1, 14.0), REAR + V((-3.0, -0.6, 0.1)), REAR, 26.0), (W("means"), REAR + V((-2.2, -0.4, 0.1)), REAR, 28.0)], into="cut")
S(W("means"), W("And"), [(W("means"), A + V((-3.0, 3.1, 1.65)), A + V((-5.8, 4.6, 1.55)), 22.0), (W("And"), A + V((-3.4, 3.7, 1.65)), A + V((-5.8, 4.6, 1.55)), 22.0)], into="cut")
S(W("And"), W("That's"), [(W("And"), REARUN + V((-3.2, 0.8, 0.4)), REARUN + V((0, 0, 0.3)), 24.0), (W("That's"), REARUN + V((-2.2, 0.5, 0.25)), REARUN + V((0, 0, 0.2)), 28.0)])
S(W("That's"), W("Twelve"), [(W("That's"), A + V((-7.6, 6.6, 1.7)), A + V((-5.8, 4.6, 1.5)), 22.0), (W("Twelve"), A + V((-7.8, 6.9, 1.7)), A + V((-5.8, 4.6, 1.5)), 22.0)], into="cut")
S(W("Twelve"), W("That", 1, 24.0), [(W("Twelve"), REARUN + V((-1.6, -0.05, 0.05)), REARUN, 30.0), (W("That", 1, 24.0), REARUN + V((-1.25, -0.04, 0.05)), REARUN, 30.0)], into="cut")
S(W("That", 1, 24.0), W("Every"), [(W("That", 1, 24.0), A + V((-4.4, 3.6, 1.6)), A + V((-5.8, 4.6, 1.55)), 26.0), (W("Every"), A + V((-4.6, 3.8, 1.6)), A + V((-5.8, 4.6, 1.55)), 26.0)], into="cut")
S(W("Every"), W("page"), [(W("Every"), C + V((-2.0, -4.2, 1.7)), C + V((-2.0, 0.8, 1.3)), 22.0), (W("page"), C + V((-2.2, -3.4, 1.6)), C + V((-2.0, 0.8, 1.35)), 22.0)])
S(W("page"), W("It's"), [(W("page"), C + V((-2.0, -0.3, 1.45)), C + V((-2.3, 0.82, 1.4)), 28.0), (W("It's"), C + V((-2.0, -0.1, 1.42)), C + V((-2.3, 0.82, 1.4)), 28.0)], into="cut")
S(W("It's"), W("The", 1, 33.0), [(W("It's"), C + V((-1.0, -2.6, 1.55)), C + V((-2.0, -0.6, 1.3)), 22.0), (W("The", 1, 33.0), C + V((-1.2, -2.3, 1.55)), C + V((-2.0, -0.6, 1.3)), 22.0)])
S(W("The", 1, 33.0), W("every"), [(W("The", 1, 33.0), D + V((0, -34, 12)), D + V((0, 6, 3)), 24.0), (W("every"), D + V((0, -28, 9)), D + V((0, 6, 3)), 24.0)])
S(W("every"), W("He", 4), [(W("every"), D + V((-12, -12, 2.4)), D + V((0, 0, 1.5)), 22.0), (W("He", 4), D + V((-6, -14, 2.6)), D + V((4, 0, 1.5)), 22.0)])
S(W("He", 4), W("Flammable", 1, 39.0), [(W("He", 4), C + V((-1.4, -1.9, 1.55)), C + V((-2.05, -0.95, 1.05)), 30.0), (W("Flammable", 1, 39.0), C + V((-1.6, -1.7, 1.5)), C + V((-2.05, -0.95, 1.05)), 32.0)], into="cut")
S(W("Flammable", 1, 39.0), W("Move"), [(W("Flammable", 1, 39.0), C + V((3.0, -5.6, 1.6)), C + V((3.0, -1.2, 1.55)), 22.0), (W("Move"), C + V((3.0, -5.0, 1.6)), C + V((3.0, -1.2, 1.55)), 22.0)], into="cut")
S(W("Move"), W("Minutes"), [(W("Move"), A + V((-30, -11, 3.0)), A + V((-40, -4, 1.2)), 22.0), (W("Minutes"), A + V((-34, -12, 3.2)), A + V((-46, -5, 1.2)), 22.0)])
S(W("Minutes"), W("Nobody"), [(W("Minutes"), A + V((-30, 26, 14)), A + V((TX - 5, 8, 1)), 22.0), (W("Nobody"), A + V((-22, 28, 12)), A + V((TX - 5, 8, 1)), 22.0)])
S(W("Nobody"), W("So", 1, 47.0), [(W("Nobody"), A + V((-47, -9.4, 1.7)), A + V((-50, -6, 1.5)), 22.0), (W("So", 1, 47.0), A + V((-46.6, -9.8, 1.7)), A + V((-50, -6, 1.5)), 22.0)])
S(W("So", 1, 47.0), W("look"), [(W("So", 1, 47.0), F + V((-70, -27, 2.2)), F + V((-88, -16.1, 2.0)), 24.0), (W("look"), F + V((-46, -27, 2.2)), F + V((-56, -16.1, 2.0)), 24.0)])
S(W("look"), W("They're"), [(W("look"), F + V((-60, -22.0, 1.4)), F + V((-60, -16.1, 1.8)), 26.0), (W("They're"), F + V((-40, -22.0, 1.4)), F + V((-38, -16.1, 1.8)), 26.0)])
S(W("They're"), W("Want"), [(W("They're"), F + V((-12, -2, 3)), F + V((-6.8, 4.5, 1.4)), 22.0), (W("Want"), F + V((-10.6, 0.0, 2.4)), F + V((-6.8, 4.5, 1.4)), 22.0)])
S(W("Want"), W("Find"), [(W("Want"), F + V((-5.6, 2.2, 1.6)), F + V((-6.8, 4.5, 1.45)), 22.0), (W("Find"), F + V((-5.8, 2.5, 1.6)), F + V((-6.8, 4.5, 1.45)), 22.0)])
S(W("Find"), W("link"), [(W("Find"), F + V((-6.5, 3.0, 1.4)), F + V((-6.75, 4.3, 1.2)), 24.0), (W("link"), F + V((-6.5, 2.8, 1.4)), F + V((-6.75, 4.3, 1.2)), 24.0)], into="cut")
S(W("link"), DUR, [(W("link"), F + V((-9, -2, 2.2)), F + V((-6.8, 4.5, 1.6)), 22.0), (DUR, F + V((-24, -26, 14)), F + V((0, 10, 3)), 22.0)])
