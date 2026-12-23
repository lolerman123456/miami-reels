# tl-gladhands: "Red To Red" (TruLoader, Dec 22) -- glad hands: red = emergency/supply line (fills the trailer tanks), blue =
# service line (brake signal). Crossed: supply air goes down the service line, the tanks never fill, the spring brakes stay locked
# (on a trailer without spring brakes: no trailer brakes). Fix: red to red, blue to blue, tug test; dummy couplers keep grit out.
# Sound-cue hook, Level 0. Voice: ElevenLabs Jett. Sunny yard, x-ray stage, locked-wheels pull, old trailer lot, back to the yard.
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
day_sky(top=(0.18, 0.42, 0.95), horizon=(0.80, 0.88, 1.0), warm=0.08, strength=1.0)
rk.CAM_ENERGY = 24.0; rk.CAM_EASE = "flow"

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

def pop(ob, t0, dur=0.22):
    key(ob, -1, scale=(0.01, 0.01, 0.01)); key(ob, t0 - 0.01, scale=(0.01, 0.01, 0.01)); key(ob, t0 + dur, scale=(1, 1, 1))

RED = M("#d42a22", rough=0.45); BLUE = M("#1f5fd6", rough=0.45); BRASS = M("#c9a24a", rough=0.3, metal=0.9)
RED_E = emit_mat("redglow", (1.0, 0.18, 0.12), 3.0); BLUE_E = emit_mat("blueglow", (0.2, 0.5, 1.0), 3.0)

def glad(at, col, name):
    """a glad hand: brass body + coloured rubber seal face + latch tab (faces -Y side of the trailer front)"""
    o = V(at)
    return [box((0.16, 0.1, 0.07), o, BRASS, bevel=0.02, name=name + "_body", origin="center"),
            cyl(0.045, 0.03, o + V((0.0, 0.0, 0.05)), col, rot=(0, 0, 0), seg=20, name=name + "_seal"),
            box((0.05, 0.03, 0.1), o + V((-0.09, 0.0, 0.0)), BRASS, bevel=0.01, name=name + "_tab", origin="center")]

def hose(points, m, name):
    return tube([V(p) for p in points], 0.035, m, name=name)

# ============================================================== A: the sunny yard (Andre's first hookup)
A = V((0, 0, 0))
ground(A, (700, 500), M("#5f8a44", rough=0.95), name="a_ground")
box((150, 70, 0.04), A + V((0, 6, 0)), M("#3c3e42", rough=0.85), bevel=0.0, name="a_lot")
for k in range(12): box((0.12, 14, 0.005), A + V((-45 + k * 8, 14, 0.045)), M("#e8e6df", rough=0.6), bevel=0.0, name="a_stall")
warehouse(A + V((-10, 34, 0)), w=80, d=22, h=10, col="#7a5a46", doors=7, sign="SUNCOAST FREIGHT", name="a_wh")
hero = semi(A, yaw=0, cab="#2f8a52", trailer="#eeeee8", name="a_hero", lights_on=False)
# glad hands on the trailer front (x = 1.0), hoses from the back of the cab (x = 2.3)
GX, GZ = A.x + 1.0, 1.42
for p in glad((GX + 0.05, A.y - 0.45, GZ), BLUE, "a_gh_blue"): pass
for p in glad((GX + 0.05, A.y + 0.45, GZ), RED, "a_gh_red"): pass
def hose_set(cross, name):
    by, ry = (A.y + 0.45, A.y - 0.45) if cross else (A.y - 0.45, A.y + 0.45)       # where the blue / red hose ends
    hb = hose([(A.x + 2.28, A.y - 0.3, 2.4), (A.x + 2.0, A.y - 0.32, 1.6), (A.x + 1.6, (A.y - 0.3 + by) / 2, 1.1), (GX + 0.12, by, GZ)], BLUE, name + "_blue")
    hr = hose([(A.x + 2.28, A.y + 0.3, 2.4), (A.x + 2.0, A.y + 0.32, 1.65), (A.x + 1.65, (A.y + 0.3 + ry) / 2, 1.18), (GX + 0.12, ry, GZ)], RED, name + "_red")
    return [hb, hr]
tX = L(4); tFix = W("taps")
right = hose_set(False, "a_hose"); crossed = hose_set(True, "a_hosex")
for h in right: vis(h, [(-1, tX), (tFix + 0.3, W("dummy") - 0.2)])
for h in crossed: vis(h, [(tX, tFix + 0.3)])
# dummy couplers on the back of the cab: parked hoses at the end
for sy, m in ((-0.62, BLUE), (0.62, RED)):
    box((0.1, 0.12, 0.12), V((A.x + 2.32, A.y + sy, 1.75)), BRASS, bevel=0.02, name="a_dummy", origin="center")
park = [hose([(A.x + 2.28, A.y - 0.3, 2.4), (A.x + 2.15, A.y - 0.5, 2.0), (A.x + 2.3, A.y - 0.62, 1.78)], BLUE, "a_park_blue"),
        hose([(A.x + 2.28, A.y + 0.3, 2.4), (A.x + 2.15, A.y + 0.5, 2.0), (A.x + 2.3, A.y + 0.62, 1.78)], RED, "a_park_red")]
for h in park: vis(h, [(W("dummy") - 0.2, DUR + 1)])
andre = Person("andre", at=A + V((1.65, 1.55, 0)), yaw=180, outfit="#f28c28", hair="#2a1a12", hat="cap", hat_color="#1d2a44", seed=131, patches=("tag",), tag_text="ANDRE")
coach = Person("coach", at=A + V((0.2, -1.6, 0)), yaw=110, outfit="#1d2a44", hair="#9a9a9a", hat="cap", hat_color="#f2c230", seed=132, patches=("tag",), tag_text="TRAINER")
andre.expr(0, "happy"); andre.pose(W("hiss") - 0.2, "reach"); andre.look(W("hiss"), yaw=10, pitch=-10)
andre.turn(L(4) - 0.25, 0); andre.expr(W("crosses"), "neutral"); andre.pose(W("crosses") - 0.1, "reach", side=-1); andre.look(W("crosses"), yaw=-20, pitch=-15)
coach.expr(0, "neutral"); coach.pose(W("taps") - 0.2, "point"); coach.expr(W("taps"), "determined"); coach.look(W("taps"), yaw=20, pitch=-20)
andre.expr(W("Red", 2), "worried"); andre.expr(W("tug"), "grin"); andre.pose(W("tug"), "fist")
coach.expr(W("dummy"), "happy"); coach.pose(W("dummy") - 0.1, "point")
for k in range(4): cone(A + V((-4 - k * 2.5, -3.8, 0)), name=f"a_cone{k}")
for j, (yy, cab) in enumerate([(13.0, "#c8352f"), (19.0, "#1769ff"), (-9.5, "#f2c230")]):
    semi(A + V((-1 + 3 * (j % 2), yy, 0)), yaw=0, cab=cab, trailer="#dcdcd4", name=f"a_rig{j}", lights_on=False)
for i in range(7):
    q = Person(f"a_p{i}", at=A + V((-24 + i * 6.5, 21 + (i % 2) * 3, 0)), yaw=random.Random(i).uniform(150, 210),
               outfit=["#c8352f", "#2f8a52", "#f2c230", "#7a4fd0", "#1d2a44", "#f4f4f0", "#e06a2a"][i], hair="#3a2a1e",
               hat=[None, "cap", "hardhat", None, "cap", "hardhat", None][i], hat_color="#f2c230", seed=900 + i, patches=())
    q.liven(0, DUR, every=1.1)
for k in range(14):
    rr = random.Random(k + 5); tree(A + V((-70 + k * 10 + rr.uniform(-2, 2), 54 + rr.uniform(0, 10), 0)), h=rr.uniform(7, 11), seed=k, col=rr.choice(["#2f6a2a", "#3f7a30"]))
# the tug test: the tractor eases forward against the locked trailer, then settles
tt = W("tug")
key(hero["root"], -1, loc=A); key(hero["root"], tt, loc=A); key(hero["root"], tt + 0.35, loc=A + V((0.06, 0, 0))); key(hero["root"], tt + 0.7, loc=A)
sun(A + V((0, 0, 40)), energy=2.6, rot=(-55, 10, 130), col=(1.0, 0.96, 0.9), name="a_sun")
light("AREA", A + V((0, -50, 30)), 8000, col=(0.85, 0.9, 1.0), size=90, rot=(50, 0, 0), name="a_fill")
light("AREA", A + V((1.6, -3.5, 2.2)), 260, col=(1.0, 0.95, 0.85), size=2, rot=(70, 0, 0), name="a_ghfill")

# ============================================================== B: the x-ray (red fills the tanks, blue carries the brake signal)
B = V((1000, 0, 0))
box((90, 60, 0.05), B + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="b_floor")
for k in range(23): box((0.03, 60, 0.004), B + V((-44 + k * 4, 0, 0)), emit_mat("b_grid", (0.2, 0.55, 1.0), 0.8), bevel=0.0, name="b_grid")
xm = bpy.data.materials.new("b_xray"); xm.use_nodes = True; xb = xm.node_tree.nodes["Principled BSDF"]
xb.inputs["Base Color"].default_value = (0.55, 0.8, 1.0, 1); xb.inputs["Alpha"].default_value = 0.2; xb.inputs["Roughness"].default_value = 0.15
try: xm.surface_render_method = "BLENDED"
except Exception: pass
rigB = semi(B, yaw=0, cab="#2f8a52", trailer="#eeeee8", name="b_van", lights_on=False)
for ch in rigB["root"].children_recursive:      # cutaway: drop the trailer box so the air system shows
    if ch.type == "MESH" and any(k in ch.name for k in ("_van", "_rib", "_doors", "_tape", "_seam", "_bar", "_logo", "_taillight")):
        ch.hide_render = True; ch.hide_viewport = True
TANK = B + V((-9.5, 0.0, 0.9)); CHAMB = B + V((-11.6, 0.0, 0.7))
tank = cyl(0.32, 1.6, TANK, M("#9aa3ad", rough=0.3, metal=0.7), rot=(0, 90, 0), seg=32, name="b_tank")
fillm = emit_mat("b_fill", (1.0, 0.25, 0.18), 2.5)
fill = cyl(0.34, 1.62, TANK, fillm, rot=(0, 90, 0), seg=32, name="b_tankfill")
key(fill, -1, scale=(1, 1, 0.01)); key(fill, W("fills") - 0.05, scale=(1, 1, 0.01)); key(fill, W("tanks") + 0.4, scale=(1, 1, 1))
vis(fill, [(W("fills") - 0.1, L(4))])
for sy in (-0.9, 0.9): ball(0.26, CHAMB + V((0, sy, 0)), M("#e0e3e8", rough=0.4, metal=0.3), name="b_chamber")
board(TANK + V((0, -1.2, -0.9)), 1.3, 0.35, ["AIR TANK"], bg="#1d2a44", fg="#f4f4f0", emit=0.8, post=0.15, name="b_tanklab")
board(CHAMB + V((0, -1.7, -0.7)), 1.2, 0.35, ["BRAKES"], bg="#1d2a44", fg="#f4f4f0", emit=0.8, post=0.15, name="b_brklab")
gb = board(B + V((-8.0, 1.9, 0)), 1.8, 0.6, ["TANKS: FULL"], bg="#0f2a14", fg="#5ff07a", emit=1.4, post=1.3, name="b_full"); pop(gb, W("tanks") - 0.1)
vis(gb, [(W("tanks") - 0.15, L(4))])
eb = board(B + V((-8.0, 1.9, 0)), 2.0, 0.6, ["TANKS: EMPTY"], bg="#3a0f14", fg="#ff6a5a", emit=1.4, post=1.3, name="b_empty")
vis(eb, [(W("never") - 0.1, DUR + 1)])
START = B + V((1.0, 0, 1.42))
def stream(path_pts, mat, t0, t1, n, name, ph=0.25):
    for k in range(n):
        d = ball(0.13, V((0, 0, 0)), mat, name=name)
        for j in range(int((t1 - t0) / 0.9) + 1):
            ts = t0 + j * 0.9 + k * ph
            if ts > t1: break
            for q, p in enumerate(path_pts): key(d, ts + q * 0.3, loc=p)
        lin(d); vis(d, [(t0, t1)])
RED_PATH = [START + V((0, 0.4, 0)), B + V((-3.0, 0.4, 1.1)), B + V((-7.0, 0.2, 0.95)), TANK + V((0.8, 0, 0))]
BLUE_PATH = [START + V((0, -0.4, 0)), B + V((-4.0, -0.4, 1.0)), B + V((-9.0, -0.6, 0.85)), CHAMB + V((0, -0.9, 0))]
tube([V(p) for p in RED_PATH], 0.05, RED, name="b_redline")      # the two air lines, drawn
tube([V(p) for p in BLUE_PATH], 0.05, BLUE, name="b_blueline")
stream(RED_PATH, RED_E, L(2), L(3), 4, "b_red")
stream(BLUE_PATH, BLUE_E, L(3), L(4), 4, "b_blue")
stream([RED_PATH[0], BLUE_PATH[1], BLUE_PATH[2], BLUE_PATH[3]], RED_E, L(5), L(6), 4, "b_wrong")       # crossed: supply air down the service line
aim(light("SPOT", B + V((-6, -14, 10)), 1200, col=(1.0, 0.96, 0.9), size=0.6, name="b_key", spot=70), B + V((-6, 0, 1)))
light("AREA", B + V((-5, -16, 8)), 2200, col=(0.55, 0.7, 1.0), size=14, rot=(60, 0, 0), name="b_fill")

# ============================================================== C: the pull against locked wheels (spring brakes stay set)
C = V((0, 1000, 0))
ground(C, (700, 500), M("#5f8a44", rough=0.95), name="c_ground")
box((150, 60, 0.04), C + V((0, 4, 0)), M("#3c3e42", rough=0.85), bevel=0.0, name="c_lot")
rigC = semi(C, yaw=0, cab="#2f8a52", trailer="#eeeee8", name="c_rig", lights_on=False)
tp = W("pulls")
key(rigC["root"], -1, loc=C); key(rigC["root"], tp, loc=C)
for j in range(6): key(rigC["root"], tp + 0.12 * (j + 1), loc=C + V((0.08 if j % 2 == 0 else 0.0, 0, 0)))
for ax in (-12.6 + 1.6, -12.6 + 2.9):            # glowing locked drums on the trailer tandems
    for sy in (-1.32, 1.32):
        g = cyl(0.34, 0.06, C + V((ax, sy, 0.52)), RED_E, rot=(90, 0, 0), seg=24, name="c_lock"); vis(g, [(W("locked") - 0.1, L(7))])
lk = board(C + V((-8.5, -4.2, 0)), 3.4, 0.9, ["SPRING BRAKES: LOCKED"], bg="#3a0f14", fg="#ff6a5a", emit=1.4, post=1.2, name="c_lock_b"); pop(lk, W("locked") - 0.1)
smoke = []
for k in range(8):
    s = ball(0.25, C + V((3.0 + k * 0.1, -1.1, 0.5)), M("#d8d8d8", rough=1.0), name="c_smoke"); smoke.append(s)
    key(s, -1, scale=(0.01, 0.01, 0.01)); key(s, tp + 0.1 * k, scale=(0.01, 0.01, 0.01)); key(s, tp + 0.1 * k + 0.6, scale=(1.4, 1.4, 1.4), loc=C + V((2.0 + k * 0.2, -1.4, 0.9 + 0.1 * k)))
for k in range(10): tree(C + V((-50 + k * 11, 30, 0)), h=8, seed=k + 40, col="#3f7a30")
dc = Person("c_andre", at=C + V((4.6, -1.8, 0)), yaw=160, outfit="#f28c28", hair="#2a1a12", hat="cap", hat_color="#1d2a44", seed=131, patches=("tag",), tag_text="ANDRE")
dc.expr(W("budge"), "shocked"); dc.pose(W("budge"), "shrug")
sun(C + V((0, 0, 40)), energy=3.0, rot=(-55, 10, 130), col=(1.0, 0.96, 0.9), name="c_sun")
light("AREA", C + V((0, -50, 30)), 8000, col=(0.85, 0.9, 1.0), size=90, rot=(50, 0, 0), name="c_fill")

# ============================================================== D: the old trailer (no spring brakes)
D = V((1000, 1000, 0))
ground(D, (500, 400), M("#a89a7a", rough=0.95), name="d_ground")
old = semi(D + V((4, 0, 0)), yaw=0, cab="#8a5a2a", trailer="#b8ad94", name="d_old", lights_on=False, tape=False)
wb = board(D + V((-4.0, -3.6, 0)), 4.4, 1.3, ["NO SPRING BRAKES?", "NO TRAILER BRAKES"], bg="#3a2a06", fg="#f2c230", emit=1.2, post=1.4, name="d_warn"); pop(wb, W("without") - 0.1)
for k in range(6): pine(D + V((-30 + k * 12, 22, 0)), h=9)
sun(D + V((0, 0, 40)), energy=3.0, rot=(-45, 10, 200), col=(1.0, 0.9, 0.75), name="d_sun")
light("AREA", D + V((0, -40, 25)), 7000, col=(0.9, 0.9, 1.0), size=80, rot=(50, 0, 0), name="d_fill")

# ============================================================== cameras (az 0 = camera on the -Y side; 90 = +X side)
GH = V((GX, A.y, GZ))
# 1 hook: macro on the glad hands as the hoses snap on
fly(0.0, L(1), [GH + V((0.9, -1.6, 0.4)), GH + V((0.6, -1.1, 0.25)), GH + V((0.45, -0.8, 0.15))], [GH, GH + V((0.05, 0, 0)), GH + V((0.05, 0, 0))], lens=[24, 28, 30], ease="glide", energy=0)
# 2 Andre in the gap between cab and trailer, wide over the yard
fly(L(1), L(2), [A + V((6.0, 9.0, 3.5)), A + V((4.0, 6.5, 2.2)), A + V((2.8, 4.8, 1.7))], [A + V((1.5, 0.8, 1.3)), A + V((1.55, 1.1, 1.4)), A + V((1.6, 1.4, 1.5))], lens=[18, 20, 22], into="cut", energy=0)
# 3-4 x-ray: red fills the tanks, blue carries the brake signal
fly(L(2), L(4), [B + V((-2.0, -4.6, 1.7)), B + V((-4.5, -4.7, 1.6)), B + V((-7.0, -4.6, 1.5)), B + V((-9.0, -4.3, 1.4))], [B + V((-3.0, 0, 0.9)), B + V((-5.5, 0, 0.9)), B + V((-8.0, 0, 0.85)), B + V((-9.5, 0, 0.8))], lens=20, into="cut", energy=0)
# 5 Andre crosses them: close on the glad hands from the other side
fly(L(4), L(5), [A + V((1.65, -2.6, 1.6)), A + V((1.6, -2.0, 1.5)), A + V((1.55, -1.6, 1.45))], [A + V((1.3, 0.2, 1.4)), A + V((1.25, 0.3, 1.4)), A + V((1.2, 0.4, 1.4))], lens=[22, 24, 26], into="cut", energy=0)
# 6 x-ray again: supply air down the wrong line, tanks empty
fly(L(5), L(6), [B + V((-2.0, -4.6, 1.7)), B + V((-5.5, -4.7, 1.6)), B + V((-9.0, -4.3, 1.4))], [B + V((-2.0, 0, 1.0)), B + V((-6.0, 0, 0.9)), B + V((-9.5, 0, 0.9))], lens=20, into="cut", energy=0)
# 7 the pull: locked tandems, smoke at the drive wheels
orbit(L(6), L(7), C + V((-7.0, -1.0, 0)), 12.0, -25, 5, h0=2.0, h1=2.6, look_z=1.2, lens=20, into="cut")
# 8 the old trailer, no spring brakes
fly(L(7), L(8), [D + V((-14.0, -14.0, 3.0)), D + V((-9.0, -11.0, 2.4)), D + V((-6.0, -9.0, 2.0))], [D + V((-4.0, -3.6, 1.8)), D + V((-4.0, -3.6, 2.0)), D + V((-4.0, -3.6, 2.1))], lens=[18, 20, 22], into="cut", energy=0)
# 9 the trainer taps the colours; red to red, blue to blue; tug test
fly(L(8), L(9), [A + V((-1.0, -7.5, 2.4)), A + V((1.0, -7.8, 2.3)), A + V((3.0, -7.5, 2.3))], [A + V((1.0, -1.0, 1.5)), A + V((1.2, -0.8, 1.5)), A + V((1.4, -0.8, 1.5))], lens=[20, 20, 22], into="cut", energy=0)
# 10 dummy couplers on the back of the cab, crane up over the rig
fly(L(9), DUR, [A + V((3.4, -4.4, 2.4)), A + V((4.6, -6.0, 3.6)), A + V((6.0, -9.0, 6.5))], [A + V((2.3, 0, 1.8)), A + V((2.0, -0.4, 1.6)), A + V((0.0, -0.5, 1.4))], lens=[24, 20, 18], into="cut", energy=0)
