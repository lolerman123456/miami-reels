# tl-doornum: "The Number on the Door" (TruLoader, Dec 24) -- 49 CFR 390.21T: the USDOT number on both sides of the power unit,
# contrasting letters legible from 50 ft in daylight, "operated by" when another name is on the truck; anyone can look it up in
# FMCSA's SAFER. Rosa gets cut off, finds the rig at a truck stop, reads the door, looks it up. Level 0. Voice: ElevenLabs Jett.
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

def door_mark(o, lines, cab="#1d4f9a", fg="#f4f4f0", name="mark"):
    """the carrier marking on BOTH cab doors of a semi built at o with yaw 0 (cab box x cx+1.3..cx+3.3, y +-1.225)"""
    cx = o.x + 1.0
    a = board(V((cx + 2.3, o.y - 1.25, o.z + 1.55)), 1.7, 0.8, lines, bg=cab, fg=fg, depth=0.01, frame=cab, name=name + "_L")
    b = board(V((cx + 2.3, o.y + 1.25, o.z + 1.55)), 1.7, 0.8, lines, yaw=180, bg=cab, fg=fg, depth=0.01, frame=cab, name=name + "_R")
    return a, b

ROSA = dict(outfit="#e06a2a", hair="#2a1a12", hair_style="long", seed=181, patches=())
MARK = ["NORTHLINE FREIGHT", "USDOT 3184207"]       # fictional carrier, fictional number

# ============================================================== A: the interstate (the semi cuts Rosa off)
A = V((0, 0, 0))
ground(A, (900, 400), M("#6a8a4a", rough=0.95), name="a_ground")
road(A + V((0, -2.0, 0)), length=900, width=7.4, name="a_roadE")
for k in range(30): tree(A + V((-350 + k * 24, 16 + (k % 3) * 6, 0)), h=9, seed=k + 20, col="#3f7a30")
for x in range(-340, 360, 45): utility_pole(A + V((x, -12, 0)), h=8)
SPD = 22.0
X0 = lambda tt: -40 + SPD * tt
rig = semi(A + V((0, 0, 0)), yaw=0, cab="#1d4f9a", trailer="#eeeee8", name="a_rig", lights_on=False)
for _m in door_mark(A + V((0, 0, 0)), MARK, name="a_mark"):
    _m.parent = rig["root"]; _m.matrix_parent_inverse = rig["root"].matrix_world.inverted()
car = pickup(A + V((0, 0, 0)), yaw=0, col="#c8352f", name="a_car", lights_on=False, beams=False)
# rig in the left lane (y +-0 -> -0.2), then moves right in front of the car (y -3.8) at the "cut off"
tc = W("cut")
rx = lambda tt: X0(tt) + 14.0
key(rig["root"], -1, loc=A + V((rx(-1), -0.2, 0))); key(rig["root"], tc - 0.5, loc=A + V((rx(tc - 0.5), -0.2, 0)))
key(rig["root"], tc + 0.9, loc=A + V((rx(tc + 0.9), -3.8, 0))); key(rig["root"], DUR + 1, loc=A + V((rx(DUR + 1), -3.8, 0)))
key(car["root"], -1, loc=A + V((X0(-1), -3.8, 0))); key(car["root"], tc + 0.3, loc=A + V((X0(tc + 0.3), -3.8, 0)))
key(car["root"], tc + 1.4, loc=A + V((X0(tc + 1.4) - 3.0, -3.8, 0))); key(car["root"], DUR + 1, loc=A + V((X0(DUR + 1) - 3.0, -3.8, 0)))
lin(rig["root"]); lin(car["root"])
for k in range(5):     # traffic on the far side
    ob = pickup(A + V((0, 0, 0)), yaw=180, col=["#f4f4f0", "#2f5d8a", "#1d2a44", "#f2c230", "#7a4fd0"][k], name=f"a_tr{k}", lights_on=False, beams=False)
    key(ob["root"], -1, loc=A + V((200 - k * 60, 6.0, 0))); key(ob["root"], DUR + 1, loc=A + V((200 - k * 60 - 24 * (DUR + 2), 6.0, 0))); lin(ob["root"])
road(A + V((0, 6.0, 0)), length=900, width=7.4, name="a_roadW")
sun(A + V((0, 0, 40)), energy=2.6, rot=(-55, 10, 200), col=(1.0, 0.95, 0.88), name="a_sun")
light("AREA", A + V((0, -40, 25)), 6500, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="a_fill")

# ============================================================== B: the rule stage (both sides, contrast, 50 ft)
B = V((1000, 0, 0))
ground(B, (400, 400), M("#3c3e42", rough=0.85), name="b_ground")
brig = semi(B, yaw=0, cab="#1d4f9a", trailer="#eeeee8", name="b_rig", lights_on=False)
door_mark(B, MARK, name="b_mark")
for k in range(16): box((0.5, 0.12, 0.01), B + V((3.3, -2.0 - k * 1.0, 0.0)), M("#f2c230", rough=0.5, emit=0.4), bevel=0.0, name="b_tape")
ft = board(B + V((6.0, -17.0, 0)), 2.4, 0.9, ["50 FEET"], bg="#3a2a06", fg="#f2c230", emit=1.2, post=1.6, name="b_ft"); pop(ft, W("fifty") - 0.1)
both = board(B + V((7.5, -6.0, 0)), 2.6, 0.8, ["BOTH SIDES"], bg="#0f2a14", fg="#5ff07a", emit=1.2, post=2.2, name="b_both"); pop(both, W("both") - 0.1)
cst = board(B + V((-1.0, -6.0, 0)), 2.6, 0.8, ["HIGH CONTRAST"], bg="#1d2a44", fg="#f4f4f0", emit=1.2, post=2.2, name="b_cst"); pop(cst, W("stand") - 0.1)
for k in range(8): tree(B + V((-40 + k * 11, 26, 0)), h=8, seed=k + 60, col="#3f7a30")
sun(B + V((0, 0, 40)), energy=2.4, rot=(-50, 10, 210), col=(1.0, 0.95, 0.88), name="b_sun")
light("AREA", B + V((5, -30, 20)), 5000, col=(0.85, 0.9, 1.0), size=60, rot=(50, 0, 0), name="b_fill")

# ============================================================== C: the truck stop (the rig by the pumps, Rosa reads the door)
C = V((0, 1000, 0))
ground(C, (600, 400), M("#6a8a4a", rough=0.95), name="c_ground")
box((140, 60, 0.04), C, M("#3c3e42", rough=0.85), bevel=0.0, name="c_lot")
canopy(C + V((0, 6.0, 0)), w=26.0, d=10.0, h=5.6, col="#c8352f", name="c_can")
for l in [o for o in bpy.data.objects if o.name.startswith("c_can") and o.type == "LIGHT"]: l.data.energy = 250
for k in range(4): pump(C + V((-9 + k * 6, 9.5, 0)), yaw=0, col="#c8352f", label="DIESEL", name=f"c_pump{k}")
store(C + V((0, 22, 0)), w=20, d=10, h=4.8, sign="TRUCK STOP", col="#1769ff", name="c_store")
crig = semi(C + V((-2.0, 6.0, 0)), yaw=0, cab="#1d4f9a", trailer="#eeeee8", name="c_rig", lights_on=False)
door_mark(C + V((-2.0, 6.0, 0)), MARK, name="c_mark")
DOOR = C + V((-2.0 + 1.0 + 2.3, 6.0 - 1.25, 1.95))        # centre of the left door marking
ccar = pickup(C + V((-14.0, -4.0, 0)), yaw=0, col="#c8352f", name="c_car", lights_on=False, beams=False)
rosa = Person("rosa", at=C + V((-10.0, -3.0, 0)), yaw=200, **ROSA)
ph = phone(screen="SAFER", col="#1769ff", name="c_phone"); rosa.hold("R", ph, offset=(0, -0.05, 0))
rosa.expr(0, "angry"); rosa.walk(L(5) - 0.1, W("reads") + 0.2, to=V((DOOR.x - 0.3, DOOR.y - 3.2, 0)))
rosa.pose(W("reads") + 0.2, "point", side=1); rosa.expr(W("reads"), "stare"); rosa.pose(L(6), "hold", side=-1)
rosa.expr(W("Up"), "shocked"); rosa.expr(W("decoration") - 0.2, "grin"); rosa.pose(W("name", 2) - 0.1, "fist")
for i in range(6):
    q = Person(f"c_p{i}", at=C + V((10 + i * 3.6, 16 + (i % 2) * 1.5, 0)), yaw=random.Random(i + 40).uniform(150, 210),
               outfit=["#c8352f", "#1769ff", "#f2c230", "#7a4fd0", "#1d2a44", "#2f8a52"][i], hair="#3a2a1e",
               hat=[None, "cap", None, "cap", None, "hardhat"][i], hat_color="#f2c230", seed=990 + i, patches=())
    q.liven(0, DUR, every=1.1)
for k in range(12): tree(C + V((-50 + k * 9, 34, 0)), h=8, seed=k + 160, col="#3f7a30")
sun(C + V((0, 0, 40)), energy=2.6, rot=(-55, 10, 200), col=(1.0, 0.96, 0.9), name="c_sun")
light("AREA", C + V((0, -40, 25)), 6500, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="c_fill")

# ============================================================== D: the lookup (SAFER result rows)
D = V((1000, 1000, 0))
box((60, 60, 0.05), D + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="d_floor")
for k in range(16): box((0.03, 60, 0.004), D + V((-30 + k * 4, 0, 0)), emit_mat("d_grid", (0.2, 0.55, 1.0), 0.6), bevel=0.0, name="d_grid")
board(D + V((0, 0.3, 0)), 3.6, 0.8, ["SAFER · USDOT 3184207"], bg="#0d2a66", fg="#f4f4f0", emit=0.9, post=4.4, name="d_head")
rows = [("NORTHLINE FREIGHT", "#1d2a44", "#f4f4f0", W("company")), ("TRUCKS: 42", "#1d2a44", "#f2c230", W("trucks")), ("INSPECTIONS: 2 YEARS", "#1d2a44", "#7aa8ff", W("inspection"))]
for i, (txt, bg, fg, t0) in enumerate(rows):
    b = board(D + V((0, 0, 0)), 3.6, 0.7, [txt], bg=bg, fg=fg, emit=1.2, post=3.4 - i * 0.9, name=f"d_row{i}"); pop(b, t0 - 0.1)
aim(light("SPOT", D + V((-3, -10, 8)), 1400, col=(1.0, 0.96, 0.9), size=0.6, name="d_key", spot=60), D + V((0, 0, 3)))
light("AREA", D + V((0, -8, 5)), 800, col=(0.6, 0.75, 1.0), size=8, rot=(60, 0, 0), name="d_fill")

# ============================================================== E: the leased rig ("operated by")
E = V((2000, 0, 0))
ground(E, (400, 400), M("#3c3e42", rough=0.85), name="e_ground")
erig = semi(E, yaw=0, cab="#f4f4f0", trailer="#eeeee8", name="e_rig", lights_on=False)
cx = E.x + 1.0
board(V((cx + 2.3, E.y - 1.25, 1.35)), 1.8, 1.05, ["BIG SKY HAULING", "OPERATED BY", "NORTHLINE FREIGHT", "USDOT 3184207"], bg="#f4f4f0", fg="#1d2a44", depth=0.01, frame="#f4f4f0", name="e_mark")
warehouse(E + V((0, 30, 0)), w=60, d=20, h=10, col="#8a6a52", doors=6, name="e_wh")
for k in range(3): semi(E + V((-22, 8 + k * 5, 0)), yaw=0, cab=["#c8352f", "#2f8a52", "#f2c230"][k], trailer="#dcdcd4", name=f"e_park{k}", lights_on=False)
sun(E + V((0, 0, 40)), energy=2.4, rot=(-45, 10, 215), col=(1.0, 0.92, 0.8), name="e_sun")
light("AREA", E + V((5, -30, 20)), 5000, col=(0.85, 0.9, 1.0), size=60, rot=(50, 0, 0), name="e_fill")

# ============================================================== cameras (az 0 = camera on the -Y side; 90 = +X side)
RP = lambda tt: A + V((rx(tt), -0.2, 0))
# 1 hook: racing alongside the rig, its door marking passing the lens
_h = [0.0, L(1)]
fly(0.0, L(1), [RP(tt) + V((2.4, -6.5, 2.2)) for tt in _h], [RP(tt) + V((3.3, -1.2, 1.9)) for tt in _h], lens=[20, 24], ease="linear", energy=0)
# 2-3 the rule: the door close, then out along the 50 ft tape
fly(L(1), L(2), [B + V((1.5, -6.0, 2.0)), B + V((3.3, -5.0, 2.0)), B + V((5.5, -6.0, 2.2))], [B + V((3.3, -1.25, 1.9))] * 3, lens=[24, 26, 26], into="cut", energy=0)
fly(L(2), L(3), [B + V((4.0, -4.0, 1.8)), B + V((5.0, -12.0, 2.4)), B + V((5.5, -21.0, 2.8))], [B + V((3.3, -1.25, 1.9)), B + V((3.6, -4.0, 1.8)), B + V((3.3, -1.25, 1.9))], lens=[24, 22, 30], into="cut", energy=0)
# 4 cut off: chase cam behind Rosa's pickup
_c = [L(3), L(4)]
fly(L(3), L(4), [A + V((X0(tt) - 10.0, -6.5, 3.0)) for tt in _c], [A + V((X0(tt) + 8.0, -2.0, 1.4)) for tt in _c], lens=20, ease="linear", into="cut", energy=0)
# 5 the truck stop: fly-over down to the rig by the pumps
fly(L(4), L(5), [C + V((-24.0, -22.0, 12.0)), C + V((-10.0, -16.0, 6.0)), C + V((-2.0, -10.0, 3.0))], [C + V((-4.0, 6.0, 1.5)), C + V((-2.0, 6.0, 1.8)), DOOR]
    , lens=[18, 20, 22], into="cut", energy=0)
# 6 Rosa walks up and reads the door (over her shoulder)
_r = [L(5) + k * (L(6) - L(5)) / 3 for k in range(4)]
fly(L(5), L(6), [V(rosa.pos.at(tt)) + V((-1.6, -2.4, 1.9)) for tt in _r], [DOOR] * 4, lens=24, into="cut", energy=0)
# 7 the phone: close on Rosa typing
orbit(L(6), L(7), V((DOOR.x - 0.3, DOOR.y - 3.2, 0)), 1.8, 200, 160, h0=1.6, h1=1.5, look_z=1.3, lens=26, into="cut")
# 8 the SAFER result
fly(L(7), L(8), [D + V((-2.5, -9.0, 3.0)), D + V((0.0, -8.5, 2.8)), D + V((2.5, -9.0, 2.8))], [D + V((0, 0, 3.0))] * 3, lens=[22, 24, 24], into="cut", energy=0)
# 9 operated by: the leased rig's door
fly(L(8), L(9), [E + V((-4.0, -9.0, 3.0)), E + V((1.0, -7.0, 2.4)), E + V((3.3, -4.6, 1.9))], [E + V((0, 0, 2.0)), E + V((3.0, -1.25, 1.9)), E + V((3.3, -1.25, 1.9))], lens=[20, 24, 28], into="cut", energy=0)
# 10 name tag: Rosa grins, the camera rises past her to the door
_R9 = V(rosa.pos.at(L(9)))
fly(L(9), DUR, [_R9 + V((-2.6, 1.3, 1.6)), _R9 + V((-2.8, 0.2, 1.8)), _R9 + V((-2.6, -1.2, 2.1))]
    , [_R9 + V((0, 0, 1.4)), _R9 + V((0.6, 1.0, 1.6)), DOOR], lens=[24, 24, 26], into="cut", energy=0)
