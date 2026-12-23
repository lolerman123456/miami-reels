# tl-threelights: "Three Lights, One Message" (TruLoader, Dec 23) -- FMVSS 108 identification lamps: a row of three, centered,
# 6-12 in apart, on trucks/trailers 80 in wide or more (amber in front, red on the back). At night a car is two headlights; a row of
# three up high says "something big". Direct-question hook, Level 0. Voice: ElevenLabs Jett.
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
day_sky(top=(0.2, 0.44, 0.95), horizon=(0.82, 0.88, 1.0), warm=0.1, strength=1.0)
rk.CAM_ENERGY = 24.0; rk.CAM_EASE = "flow"
# one world for every set: dim the sky to near-black for the night road and to dusk for the trailer/interstate shots
_bg = rk.SC.world.node_tree.nodes["Background"].inputs["Strength"]; _fps = rk.SC.render.fps
def _sky(t, v):
    _bg.default_value = v; _bg.keyframe_insert("default_value", frame=max(0, round(t * _fps)))
for f in rk._fcurves(rk.SC.world.node_tree.animation_data.action) if False else []: pass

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

AMB = emit_mat("idlamp", (1.0, 0.55, 0.05), 40.0); RING = emit_mat("ring", (1.0, 0.85, 0.2), 2.5)
REDL = emit_mat("idred", (1.0, 0.06, 0.04), 40.0)
def roof_lamps(o, name, ring_win=None):
    """highlight the middle three of the builder's five roof lamps (cx + 2.6, y -0.25/0/0.25, z 3.58) with bright lamps + rings"""
    cx = o.x + 1.0; out = []
    for k in (-1, 0, 1):
        out.append(ball(0.075, V((cx + 2.82, o.y + k * 0.25, o.z + 3.9)), AMB, name=name + "_id"))
        if ring_win:
            r = torus(0.11, 0.012, V((cx + 2.9, o.y + k * 0.25, o.z + 3.9)), RING, rot=(0, 90, 0), name=name + "_ring"); vis(r, ring_win)
    return out

# ============================================================== A: sunny truck stop (the cab roof)
A = V((0, 0, 0))
ground(A, (600, 400), M("#6a8a4a", rough=0.95), name="a_ground")
box((120, 50, 0.04), A + V((0, 0, 0)), M("#3c3e42", rough=0.85), bevel=0.0, name="a_lot")
canopy(A + V((-20, 12, 0)), w=24.0, d=10.0, h=5.6, col="#c8352f", name="a_can")
for l in [o for o in bpy.data.objects if o.name.startswith("a_can") and o.type == "LIGHT"]: l.data.energy = 250
store(A + V((10, 22, 0)), w=16, d=9, h=4.6, sign="TRUCK STOP", col="#1769ff", name="a_store")
hero = semi(A, yaw=0, cab="#1769ff", trailer="#eeeee8", name="a_hero", lights_on=True)
roof_lamps(A, "a_hero", ring_win=[(W("identification") - 0.1, L(3))])
for j, (xx, yy, cab) in enumerate([(-2, 9, "#c8352f"), (1, -9, "#2f8a52"), (-30, 9, "#f2c230")]):
    semi(A + V((xx, yy, 0)), yaw=0, cab=cab, trailer="#dcdcd4", name=f"a_rig{j}", lights_on=False)
for i in range(7):
    q = Person(f"a_p{i}", at=A + V((-10 + i * 4.0, 16 + (i % 2) * 2, 0)), yaw=random.Random(i).uniform(150, 210),
               outfit=["#c8352f", "#2f8a52", "#f2c230", "#7a4fd0", "#1d2a44", "#e06a2a", "#f4f4f0"][i], hair="#3a2a1e",
               hat=[None, "cap", None, "cap", None, "hardhat", None][i], hat_color="#f2c230", seed=960 + i, patches=())
    q.liven(0, DUR, every=1.1)
for k in range(10): tree(A + V((-45 + k * 10, 32, 0)), h=8, seed=k + 140, col="#3f7a30")
sun(A + V((0, 0, 40)), energy=2.6, rot=(-55, 10, 130), col=(1.0, 0.96, 0.9), name="a_sun")
light("AREA", A + V((0, -40, 25)), 6500, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="a_fill")
# the spacing rule on the roof
CX = A.x + 1.0 + 2.82
rule = board(V((CX + 0.45, A.y + 0.9, 3.86)), 1.1, 0.32, ["6–12 IN APART"], yaw=90, bg="#3a2a06", fg="#f2c230", emit=1.2, post=0.0, name="a_rule")
pop(rule, W("six") - 0.1); vis(rule, [(W("six") - 0.15, L(3))])

# ============================================================== C: a dark two-lane road at 3 a.m. (the truck coming at the camera)
C = V((0, 1000, 0))
moon(C + V((-200, 400, 160)), r=10)
ground(C, (900, 500), M("#0f1a12", rough=0.95), name="c_ground")
road(C + V((0, 0, 0)), length=900, width=7.4, name="c_road")
for x in range(-400, 420, 40): utility_pole(C + V((x, -9, 0)), h=8)
for k in range(30):
    rr = random.Random(k + 300); pine(C + V((-400 + k * 27, (14 + rr.uniform(0, 25)) * (1 if k % 2 else -1), 0)), h=rr.uniform(8, 13))
TX = lambda tt: 160 - 14 * (tt - L(4))
truck = semi(C + V((TX(L(4)), 1.9, 0)), yaw=180, cab="#2a2c30", trailer="#3a3c40", name="c_truck", lights_on=True)
key(truck["root"], -1, loc=C + V((TX(L(4) - 1), 1.9, 0)), rot=(0, 0, 180)); key(truck["root"], L(7) + 1, loc=C + V((TX(L(7) + 1), 1.9, 0)), rot=(0, 0, 180)); lin(truck["root"])
for k in (-1, 0, 1):    # its roof row, extra bright for the night shot (cab is mirrored at yaw 180: cab at -X of the root)
    l = ball(0.12, V((0, 0, 0)), AMB, name="c_id")
    l.parent = truck["root"]; l.location = V((1.0 + 2.82, k * 0.25, 3.92))
car = pickup(C + V((TX(L(4)) - 90, -1.9, 0)), yaw=0, col="#c8352f", name="c_car", beams=True)
cr = car["root"] if isinstance(car, dict) else car
CARX = lambda tt: -60 + 12 * (tt - L(4))
key(cr, -1, loc=C + V((CARX(L(4) - 1), -1.9, 0))); key(cr, W("eases") - 0.1, loc=C + V((CARX(W("eases") - 0.1), -1.9, 0)))
key(cr, W("eases") + 0.9, loc=C + V((CARX(W("eases") + 0.9), -2.6, 0))); key(cr, L(7) + 1, loc=C + V((CARX(L(7) + 1), -2.6, 0))); lin(cr)
two = board(C + V((40, -6.5, 0)), 3.2, 0.9, ["2 LIGHTS = CAR"], bg="#0f1d3a", fg="#7aa8ff", emit=1.4, post=1.6, name="c_two")
three = board(C + V((40, -6.5, 0)), 3.6, 0.9, ["3 UP HIGH = BIG"], bg="#3a2a06", fg="#f2c230", emit=1.6, post=1.6, name="c_three")
vis(two, [(W("car") - 0.1, W("row", 1, W("car")) - 0.05)]); vis(three, [(W("row", 1, W("car")) - 0.05, L(4))])
sun(C + V((0, 0, 40)), energy=1.2, rot=(-60, 0, 210), col=(0.55, 0.65, 1.0), name="c_moon")
light("AREA", C + V((20, -30, 20)), 2600, col=(0.45, 0.55, 1.0), size=40, rot=(55, 0, 0), name="c_fill")

# ============================================================== E: the trailer's back at dusk (red identification lamps)
E = V((1000, 0, 0))
ground(E, (900, 500), M("#2f3a2a", rough=0.95), name="e_ground")
road(E + V((0, 0, 0)), length=900, width=7.4, name="e_road"); road(E + V((0, 10, 0)), length=900, width=7.4, name="e_road2")
rigE = semi(E + V((0, -1.9, 0)), yaw=0, cab="#2f8a52", trailer="#dcdcd4", name="e_rig", lights_on=True)
for k in (-1, 0, 1):
    ball(0.1, E + V((1.0 - 14.6 - 0.12, -1.9 + k * 0.25, 3.85)), REDL, name="e_idr")
carE = pickup(E + V((-26, -1.9, 0)), yaw=0, col="#f4f4f0", name="e_car", beams=False)
for x in range(-200, 400, 45): street_lamp(E + V((x, -7, 0)), h=8, yaw=90, lit=True, name="e_lamp")
for k in range(20): tree(E + V((-150 + k * 25, 24, 0)), h=9, seed=k + 200, col="#22402a")
sun(E + V((0, 0, 40)), energy=1.4, rot=(-12, 0, 250), col=(1.0, 0.55, 0.3), name="e_sun")
light("AREA", E + V((0, -40, 25)), 3500, col=(0.8, 0.6, 0.9), size=80, rot=(50, 0, 0), name="e_fill")

# ============================================================== F: the interstate at dusk, every rig wearing its row of three
F = V((1000, 1000, 0))
ground(F, (1200, 600), M("#2f3a2a", rough=0.95), name="f_ground")
for y in (-6, 6): road(F + V((0, y, 0)), length=1200, width=7.4, name="f_road")
for k in range(8):
    eb = k % 2 == 0; y = -7.9 if eb else 7.9
    r = semi(F + V((-60 + k * 22, y, 0)), yaw=0 if eb else 180, cab=["#c8352f", "#1769ff", "#2f8a52", "#f2c230"][k % 4], trailer="#dcdcd4", name=f"f_rig{k}", lights_on=True)
    roof_lamps(F + V((-60 + k * 22, y, 0)), f"f_rig{k}") if eb else None
end = board(F + V((10, -14, 0)), 4.6, 1.1, ["I'M BIG."], bg="#1d2a44", fg="#f2c230", emit=1.6, post=2.0, name="f_end"); pop(end, W("big", 1, W("message")) - 0.1)
sun(F + V((0, 0, 40)), energy=1.2, rot=(-10, 0, 250), col=(1.0, 0.5, 0.28), name="f_sun")
light("AREA", F + V((0, -50, 30)), 4000, col=(0.8, 0.6, 0.9), size=100, rot=(50, 0, 0), name="f_fill")

# ============================================================== cameras (az 0 = camera on the -Y side; 90 = +X side)
ROOF = V((CX, A.y, 3.9))
# 1 hook: from the lot up to the roof lamps (camera well in front of the cab)
fly(0.0, L(1), [A + V((14.0, -6.0, 1.6)), A + V((11.0, -4.0, 3.2)), A + V((8.6, -2.4, 4.4))], [A + V((4.0, 0, 2.2)), ROOF + V((0, 0, -0.2)), ROOF], lens=[20, 26, 32], ease="glide", energy=0)
# 2 identification lamps: arc across the front of the roof
fly(L(1), L(2), [ROOF + V((3.6, -1.8, 0.7)), ROOF + V((3.4, -0.6, 0.6)), ROOF + V((3.2, 0.6, 0.6))], [ROOF, ROOF, ROOF], lens=[30, 32, 34], into="cut", energy=0)
# 3 the spacing rule: closer, from the other side
fly(L(2), L(3), [ROOF + V((2.6, 1.8, 0.9)), ROOF + V((2.4, 1.2, 0.7)), ROOF + V((2.2, 0.6, 0.5))], [ROOF + V((0, 0.4, 0)), ROOF + V((0, 0.3, 0)), ROOF + V((0, 0.2, 0))], lens=[30, 32, 34], into="cut", energy=0)
# 4 why three: night, two headlights vs a row of three (from the far lane)
fly(L(3), L(4), [C + V((60, -1.9, 1.3)), C + V((54, -2.2, 1.3)), C + V((48, -2.4, 1.4))], [C + V((140, 1.9, 2.2)), C + V((130, 1.9, 2.6)), C + V((120, 1.9, 3.0))], lens=[30, 32, 34], into="cut", energy=0)
# 5 the 3 a.m. two-lane: low wide, truck far off
CP = lambda tt: C + V((CARX(tt), -1.9, 0))
fly(L(4), L(5), [CP(L(4)) + V((-12.0, -4.0, 3.0)), CP(L(5)) + V((-10.0, -3.0, 2.6))], [CP(L(4)) + V((40, 2.0, 1.6)), CP(L(5)) + V((40, 2.0, 1.8))], lens=22, ease="linear", into="cut", energy=0)
# 6 the oncoming driver's view: two headlights + the row up top
fly(L(5), L(6), [CP(L(5)) + V((-1.0, -0.4, 1.5)), CP(L(6)) + V((-1.0, -0.4, 1.5))], [CP(L(5)) + V((50, 3.0, 2.2)), CP(L(6)) + V((30, 3.0, 2.4))], lens=28, ease="linear", into="cut", energy=0)
# 7 he eases over as they pass
fly(L(6), L(7), [CP(L(6)) + V((-14.0, -6.0, 6.0)), CP(L(7)) + V((-10.0, -5.0, 4.0))], [CP(L(6)) + V((12, 0, 1.4)), CP(L(7)) + V((6, 0, 1.4))], lens=20, ease="linear", into="cut", energy=0)
# 8 the trailer's back at dusk: three red lamps, the car behind
orbit(L(7), L(8), E + V((-13.6, -1.9, 0)), 9.0, 250, 300, h0=2.4, h1=3.2, look_z=2.8, lens=24, into="cut")
# 9-10 the interstate: crane up over the parked rows, I'M BIG
fly(L(8), DUR, [F + V((-50, -22, 4.0)), F + V((-20, -26, 9.0)), F + V((10, -30, 15.0))], [F + V((-40, -7.9, 2.5)), F + V((-10, -7.9, 2.5)), F + V((20, -7.9, 2.5))], lens=[20, 18, 18], into="cut", energy=0)

_sky(0, 1.0); _sky(L(3) - 0.04, 1.0); _sky(L(3), 0.035); _sky(L(7) - 0.04, 0.035); _sky(L(7), 0.35); _sky(DUR + 1, 0.35)
try:
    for fc in rk._fcurves(rk.SC.world.node_tree.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
except Exception as e:
    print("sky keys:", e)
