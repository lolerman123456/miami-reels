# tl-tread: "The Quarter In The Cupholder" (TruLoader, Dec 23) -- 49 CFR 393.75: front (steer) tires of a truck need >= 4/32" of
# tread in a major groove, every other tire >= 2/32". The quarter test (top of Washington's head ~ 4/32") and the penny test
# (Lincoln ~ 2/32"). Number-first hook, Level 0. Voice: ElevenLabs Jett. Inspection lane, macro tread, rig overview, coins.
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

def vis(ob, windows, kids=True):
    obs = [ob] + (list(ob.children_recursive) if kids else [])
    for o in obs:
        key(o, -1, hide=True)
        for a, b in windows: key(o, a, hide=False); key(o, b, hide=True)
    rk._const(obs)

def pop(ob, t0, dur=0.22):
    key(ob, -1, scale=(0.01, 0.01, 0.01)); key(ob, t0 - 0.01, scale=(0.01, 0.01, 0.01)); key(ob, t0 + dur, scale=(1, 1, 1))

RUB = M("#1b1c1f", rough=0.85); STEEL = M("#c9ced6", rough=0.25, metal=0.9)
YEL = emit_mat("steer", (1.0, 0.8, 0.15), 3.0); CYAN = emit_mat("other", (0.25, 0.7, 1.0), 3.0); REDG = emit_mat("redg", (1.0, 0.2, 0.15), 3.0)

# ============================================================== A: the inspection lane
A = V((0, 0, 0))
ground(A, (700, 500), M("#6a8a4a", rough=0.95), name="a_ground")
box((140, 40, 0.04), A + V((0, 0, 0)), M("#3c3e42", rough=0.85), bevel=0.0, name="a_lane")
for y in (-4.5, 4.5): box((140, 0.15, 0.01), A + V((0, y, 0.045)), M("#e8e6df", rough=0.6), bevel=0.0, name="a_line")
canopy(A + V((4, 0, 0)), w=24.0, d=9.0, h=5.6, col="#1d2a44", name="a_can")
for l in [o for o in bpy.data.objects if o.name.startswith("a_can") and o.type == "LIGHT"]: l.data.energy = 300
board(A + V((4, -4.7, 4.2)), 5.0, 0.8, ["INSPECTION LANE"], bg="#f2c230", fg="#1d2a44", emit=0.4, post=0.0, name="a_sign")
hero = semi(A, yaw=0, cab="#c8352f", trailer="#eeeee8", name="a_hero", lights_on=False)
STEER = A + V((1.0 + 4.3, -1.02, 0.52))           # front-left (driver side, -Y) steer tire
for k in range(3): semi(A + V((-22 - k * 19, 0, 0)), yaw=0, cab=["#1769ff", "#2f8a52", "#f2c230"][k], trailer="#dcdcd4", name=f"a_q{k}", lights_on=False)
maya = Person("maya", at=A + V((7.6, -2.6, 0)), yaw=150, outfit="#2f8a52", hair="#2a1a12", hair_style="bun", hat="cap", hat_color="#f2c230", seed=141, patches=("tag",), tag_text="MAYA")
cop = Person("cop", at=A + V((4.5, -2.1, 0)), yaw=200, outfit="#1d2a44", hair="#3a2a1e", hat="cap", hat_color="#1d2a44", seed=142, patches=("tag",), tag_text="DOT")
gauge = box((0.05, 0.03, 0.18), V((0, 0, 0)), M("#f2c230", rough=0.4), bevel=0.01, name="a_gauge", origin="center"); cop.hold("R", gauge, offset=(0, -0.05, 0))
cop.pose(0, "hold", side=-1, dur=0.01); cop.rise(W("crouches") - 0.1, -0.45, dur=0.5); cop.lean_to(W("crouches") - 0.1, pitch=25); cop.look(W("crouches"), yaw=10, pitch=-30)
cop.expr(W("reads"), "determined"); cop.rise(W("federal") - 0.3, 0.0, dur=0.4); cop.lean_to(W("federal") - 0.3, pitch=0); cop.pose(W("swapped") - 0.2, "point")
maya.expr(0, "happy"); maya.expr(W("three"), "worried"); maya.pose(W("three"), "facepalm"); maya.expr(W("cupholder") - 0.4, "grin")
reads = board(A + V((STEER.x + 2.2, -4.8, 0)), 1.2, 0.5, ["3/32"], bg="#3a0f14", fg="#ff6a5a", emit=1.4, post=0.9, name="a_reads"); pop(reads, W("three") - 0.05)
vis(reads, [(W("three") - 0.1, L(7))])
for i in range(6):
    q = Person(f"a_p{i}", at=A + V((-6 + i * 4.5, 8 + (i % 2) * 2, 0)), yaw=random.Random(i).uniform(150, 210),
               outfit=["#c8352f", "#2f8a52", "#f2c230", "#7a4fd0", "#1d2a44", "#e06a2a"][i], hair="#3a2a1e",
               hat=[None, "cap", "hardhat", None, "cap", None][i], hat_color="#f2c230", seed=950 + i, patches=())
    q.liven(0, DUR, every=1.1)
for k in range(12): tree(A + V((-50 + k * 10, 24, 0)), h=8, seed=k + 70, col="#3f7a30")
sun(A + V((0, 0, 40)), energy=2.6, rot=(-55, 10, 130), col=(1.0, 0.96, 0.9), name="a_sun")
light("AREA", A + V((0, -45, 25)), 6500, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="a_fill")

# ============================================================== B: macro tread (a giant tire face with depth marks)
B = V((1000, 0, 0))
box((60, 60, 0.05), B + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="b_floor")
for k in range(16): box((0.03, 60, 0.004), B + V((-30 + k * 4, 0, 0)), emit_mat("b_grid", (0.2, 0.55, 1.0), 0.6), bevel=0.0, name="b_grid")
# a slab of tread seen from the side: ribs (tread blocks) with grooves between them
for k in range(7):
    box((0.9, 2.2, 1.0), B + V((-3.6 + k * 1.2, 0, 0.0)), RUB, bevel=0.04, name="b_rib")
box((9.0, 2.2, 0.6), B + V((0.0, 0, -0.6)), RUB, bevel=0.02, name="b_base")
mk4 = box((0.3, 0.02, 0.5), B + V((-1.8, -1.12, 0.5)), YEL, bevel=0.0, name="b_m4"); mk2 = box((0.3, 0.02, 0.25), B + V((0.6, -1.12, 0.75)), CYAN, bevel=0.0, name="b_m2")
b4 = board(B + V((-1.6, -1.6, 1.5)), 1.4, 0.45, ["FRONT: 4/32\""], bg="#3a2a06", fg="#f2c230", emit=1.2, post=0.0, name="b_4"); pop(b4, W("four") - 0.1)
b2 = board(B + V((1.0, -1.6, 1.5)), 1.5, 0.45, ["OTHERS: 2/32\""], bg="#0f1d3a", fg="#7aa8ff", emit=1.2, post=0.0, name="b_2"); pop(b2, W("two", 1, L(3)) - 0.1)
probe = box((0.06, 0.06, 1.2), B + V((-1.8, 0, 1.3)), STEEL, bevel=0.01, name="b_probe")
key(probe, -1, loc=B + V((-1.8, 0, 1.6))); key(probe, L(2), loc=B + V((-1.8, 0, 1.6))); key(probe, L(2) + 0.6, loc=B + V((-1.8, 0, 0.55)))
aim(light("SPOT", B + V((-3, -10, 8)), 1500, col=(1.0, 0.96, 0.9), size=0.6, name="b_key", spot=60), B + V((0, 0, 0.5)))
light("AREA", B + V((0, -8, 4)), 900, col=(0.6, 0.75, 1.0), size=8, rot=(60, 0, 0), name="b_fill")

# ============================================================== C: rig overview (steer tires glow yellow, the rest blue)
C = V((0, 1000, 0))
ground(C, (500, 400), M("#6a8a4a", rough=0.95), name="c_ground")
box((80, 20, 0.04), C, M("#3c3e42", rough=0.85), bevel=0.0, name="c_lot")
rigC = semi(C, yaw=0, cab="#c8352f", trailer="#eeeee8", name="c_rig", lights_on=False)
cx = C.x + 1.0
WX = [(cx + 4.3, YEL), (cx - 0.3, CYAN), (cx + 0.95, CYAN), (C.x - 13.6 + 1.6, CYAN), (C.x - 13.6 + 2.9, CYAN)]
for x, m in WX:
    for sy in (-1.34, 1.34):
        g = torus(0.54, 0.05, V((x, C.y + sy, 0.52)), m, rot=(90, 0, 0), name="c_ring")
        vis(g, [(L(2) if m is YEL else L(3), L(5))] if m is YEL else [(L(3), L(5))])
bs = board(C + V((cx - C.x + 4.3, -4.0, 0)), 2.0, 0.6, ["STEER TIRES"], bg="#3a2a06", fg="#f2c230", emit=1.2, post=1.2, name="c_steer"); pop(bs, W("steer") - 0.1)
for k in range(8): tree(C + V((-40 + k * 10, 18, 0)), h=8, seed=k + 90, col="#3f7a30")
sun(C + V((0, 0, 40)), energy=2.6, rot=(-55, 10, 130), col=(1.0, 0.96, 0.9), name="c_sun")
light("AREA", C + V((0, -40, 25)), 6500, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="c_fill")

# ============================================================== E: coins in the groove (quarter ~4/32, penny ~2/32)
E = V((1000, 1000, 0))
box((60, 60, 0.05), E + V((0, 0, -0.05)), M("#1a1c22", rough=0.4), bevel=0.0, name="e_floor")
for k in range(5): box((0.9, 2.2, 1.0), E + V((-2.4 + k * 1.2, 0, 0.0)), RUB, bevel=0.04, name="e_rib")
box((7.0, 2.2, 0.6), E + V((0.0, 0, -0.6)), RUB, bevel=0.02, name="e_base")
def coin(at, r, col, name):
    c = cyl(r, 0.06, V(at), M(col, rough=0.25, metal=0.95), rot=(0, 90, 0), seg=48, name=name)   # slotted edge-down into the groove
    return c
q_at = E + V((-0.6, 0.0, 1.25)); p_at = E + V((0.6, 0.0, 1.25))
quarter = coin(q_at, 0.6, "#c9ced6", "e_quarter"); penny = coin(p_at, 0.48, "#b8733a", "e_penny")
for c, at, t0, r in ((quarter, q_at, W("quarter"), 0.6), (penny, p_at, W("penny"), 0.48)):
    up, down = V(at) + V((0, 0, 1.4)), V((at.x, at.y, 1.0 + r - 0.13 if c is quarter else 1.0 + r - 0.065))   # sinks ~4/32 vs ~2/32 (scaled)
    key(c, -1, loc=up); key(c, t0 - 0.05, loc=up); key(c, t0 + 0.6, loc=down)
vis(penny, [(W("penny") - 0.2, DUR + 1)])
bq = board(E + V((-2.2, -1.6, 2.0)), 1.4, 0.45, ["≈ 4/32\""], bg="#3a2a06", fg="#f2c230", emit=1.2, post=0.0, name="e_q"); pop(bq, W("four", 2) - 0.1)
bp = board(E + V((2.0, -1.6, 2.0)), 1.4, 0.45, ["≈ 2/32\""], bg="#0f1d3a", fg="#7aa8ff", emit=1.2, post=0.0, name="e_p"); pop(bp, W("two", 1, W("penny")) - 0.1)
aim(light("SPOT", E + V((-3, -9, 7)), 1600, col=(1.0, 0.96, 0.9), size=0.6, name="e_key", spot=55), E + V((0, 0, 1)))
light("AREA", E + V((0, -8, 4)), 800, col=(0.8, 0.85, 1.0), size=8, rot=(60, 0, 0), name="e_fill")

# ============================================================== F: the cupholder quarter (Maya in the cab door)
F = V((2000, 0, 0))
ground(F, (300, 300), M("#6a8a4a", rough=0.95), name="f_ground")
box((60, 20, 0.04), F, M("#3c3e42", rough=0.85), bevel=0.0, name="f_lot")
rigF = semi(F, yaw=0, cab="#c8352f", trailer="#eeeee8", name="f_rig", lights_on=False)
mayaF = Person("mayaF", at=F + V((3.6, -2.0, 0)), yaw=200, outfit="#2f8a52", hair="#2a1a12", hair_style="bun", hat="cap", hat_color="#f2c230", seed=141, patches=("tag",), tag_text="MAYA")
qf = cyl(0.04, 0.008, V((0, 0, 0)), M("#c9ced6", rough=0.25, metal=0.95), rot=(90, 0, 0), seg=32, name="f_coin")
mayaF.hold("R", qf, offset=(0, -0.06, 0.02)); mayaF.pose(0, "hold", side=-1, dur=0.01); mayaF.expr(0, "grin"); mayaF.pose(W("cupholder") - 0.1, "raise", side=-1)
sun(F + V((0, 0, 40)), energy=2.4, rot=(-50, 10, 230), col=(1.0, 0.9, 0.75), name="f_sun")
light("AREA", F + V((0, -30, 20)), 5000, col=(0.9, 0.9, 1.0), size=60, rot=(50, 0, 0), name="f_fill")
for k in range(6): tree(F + V((-30 + k * 10, 16, 0)), h=8, seed=k + 120, col="#3f7a30")

# ============================================================== cameras (az 0 = camera on the -Y side; 90 = +X side)
# 1 hook: low push onto the steer tire with the gauge
fly(0.0, L(1), [STEER + V((2.6, -2.8, 0.7)), STEER + V((1.8, -2.1, 0.5)), STEER + V((1.3, -1.6, 0.4))], [STEER, STEER, STEER + V((-0.1, 0, 0))], lens=[20, 24, 28], ease="glide", energy=0)
# 2 the inspection lane: the officer crouches by the front tire
fly(L(1), L(2), [A + V((14.0, -11.0, 4.5)), A + V((10.5, -8.0, 2.8)), A + V((8.5, -6.0, 2.0))], [A + V((5.5, -1.5, 1.0)), A + V((5.4, -1.8, 0.9)), A + V((5.4, -2.0, 0.9))], lens=[18, 20, 22], into="cut", energy=0)
# 3-4 macro tread: 4/32 front, 2/32 the rest
fly(L(2), L(4), [B + V((-3.5, -6.0, 2.2)), B + V((-1.5, -5.5, 1.8)), B + V((0.5, -5.5, 1.8))], [B + V((-1.8, 0, 0.8)), B + V((-0.8, 0, 0.8)), B + V((0.4, 0, 0.8))], lens=[22, 22, 24], into="cut", energy=0)
# 5 why the front: crane over the rig, steer tires glowing
orbit(L(4), L(5), C + V((2.0, 0, 0)), 10.0, -40, 0, h0=4.5, h1=5.5, look_z=0.8, lens=20, into="cut")
# 6-7 her steer tire reads three; violation, tire swapped
orbit(L(5), L(7), STEER + V((0, -0.8, -0.52)), 3.6, 15, 45, h0=1.0, h1=1.6, look_z=0.8, lens=20, into="cut")
# 8-9 the quarter and penny tricks
fly(L(7), L(9), [E + V((-4.0, -3.4, 2.2)), E + V((-3.2, -3.8, 2.0)), E + V((-2.2, -4.0, 1.9))], [E + V((-0.6, 0, 1.0)), E + V((0.0, 0, 1.0)), E + V((0.6, 0, 1.0))], lens=[22, 24, 24], into="cut", energy=0)
# 10 Maya with the quarter by her cab, crane up
fly(L(9), DUR, [F + V((6.5, -5.5, 1.7)), F + V((7.5, -7.5, 3.2)), F + V((9.0, -10.0, 5.5))], [F + V((3.6, -2.0, 1.4)), F + V((3.4, -1.5, 1.4)), F + V((2.0, -0.5, 1.3))], lens=[24, 20, 18], into="cut", energy=0)
