# tl-skirts: "The Panels Under The Trailer" (TruLoader, Dec 19) -- trailer side skirts close the gap under the van so less air tumbles
# around the wheels: EPA SmartWay rates verified skirts ~4-5% fuel savings at highway speed; less in the city; California requires
# SmartWay-verified aero gear on 53-ft vans + reefers. Story engine: direct-question hook, Level 0. Voice: ElevenLabs Jett. Green spring hills at midday.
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
def L(i): return TM["lines"][i]["words"][0]["s"]
DUR = round(TM["video_end"], 2)
setup(dur=DUR)
from rk_modern import *
day_sky(top=(0.18, 0.42, 0.95), horizon=(0.78, 0.88, 1.0), warm=0.05, strength=1.0)      # bright midday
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

def pop(ob, t0, dur=0.22):
    key(ob, -1, scale=(0.01, 0.01, 0.01)); key(ob, t0 - 0.01, scale=(0.01, 0.01, 0.01)); key(ob, t0 + dur, scale=(1, 1, 1))

def skirts(rig, at, name, col="#d6dae0", tail=False):
    """side skirts between the landing gear and the tandems (both sides), parented to the rig; optional tail fairing"""
    o = V(at); P = []
    x0, x1 = -13.6 + 4.2, 1.0 - 4.3                     # trailer-local: just ahead of the tandems -> just behind the landing gear
    for sy in (-1, 1):
        P.append(box((x1 - x0, 0.04, 0.95), o + V(((x0 + x1) / 2, sy * 1.27, 0.25)), M(col, rough=0.5, metal=0.2), bevel=0.01, name=name + "_skirt"))
        P.append(box((x1 - x0, 0.06, 0.05), o + V(((x0 + x1) / 2, sy * 1.27, 1.18)), M("#1b1d22", rough=0.5), bevel=0.0, name=name + "_rail"))
    if tail:
        for sy in (-1, 1): P.append(box((0.9, 0.04, 2.5), o + V((-13.6 - 0.4, sy * 1.22, 1.35)), M(col, rough=0.5), bevel=0.01, rot=(0, 0, sy * 12), name=name + "_tail"))
    for p in P: p.parent = rig["root"]; p.matrix_parent_inverse = Matrix.Translation(o).inverted()
    return P

NATE = dict(outfit="#2f8a52", hair="#3a2a1e", hair_style="short", hat="cap", hat_color="#f2c230", seed=91, patches=("tag",), tag_text="NATE", trim="#1d2a44")
GREEN = M("#4f8a3a", rough=0.9)

# ============================================================== A: the highway through green hills at midday (Nate's skirted van)
A = V((0, 0, 0))
ground(A, (1600, 900), GREEN, name="a_ground")
for k in range(14):
    rr = random.Random(k + 3)
    ball(rr.uniform(60, 120), A + V((-700 + k * 110, rr.choice([1, -1]) * rr.uniform(260, 420), -rr.uniform(30, 60))), M(rr.choice(["#5a9a44", "#4a8a3a", "#6aa04c"]), rough=0.95), scale=(1.6, 1.0, 0.45), name="a_hill")
road(A + V((0, -6, 0)), length=1400, width=7.4, name="a_eb"); road(A + V((0, 6, 0)), length=1400, width=7.4, name="a_wb")
tufts(A + V((0, -20, 0)), (700, 20), n=320, seed=4, col="#3f7a30", name="a_tuft"); tufts(A + V((0, 20, 0)), (700, 20), n=320, seed=5, col="#3f7a30", name="a_tuft")
for k in range(60):
    rr = random.Random(k + 50); tree(A + V((-650 + k * 22 + rr.uniform(-6, 6), (34 + rr.uniform(0, 40)) * (1 if k % 2 else -1), 0)), h=rr.uniform(6, 10), seed=k, col=rr.choice(["#2f6a2a", "#3f7a30", "#2a5a24"]))
for x in range(-600, 620, 60): utility_pole(A + V((x, -15, 0)), h=9)
NX = lambda tt: -200 + 22 * tt
rigA = semi(A + V((NX(0), -7.6, 0)), yaw=0, cab="#2f8a52", trailer="#f2f2ee", name="a_nate", lights_on=False)
skirts(rigA, A + V((NX(0), -7.6, 0)), "a_nate")
key(rigA["root"], -1, loc=A + V((NX(-1), -7.6, 0))); key(rigA["root"], DUR + 1, loc=A + V((NX(DUR + 1), -7.6, 0))); lin(rigA["root"])
for k in range(4):
    x0 = 400 - k * 280
    w_ = semi(A + V((x0, 7.6, 0)), yaw=180, cab=["#1769ff", "#c8352f", "#f2c230", "#7a4fd0"][k], trailer="#dcdcd4", name=f"a_west{k}", lights_on=False)
    key(w_["root"], -1, loc=A + V((x0 + 22, 7.6, 0)), rot=(0, 0, 180)); key(w_["root"], DUR + 1, loc=A + V((x0 - 22 * (DUR + 1), 7.6, 0)), rot=(0, 0, 180)); lin(w_["root"])
sun(A + V((0, 0, 40)), energy=4.2, rot=(-55, 10, 130), col=(1.0, 0.96, 0.9), name="a_sun")
light("AREA", A + V((0, -60, 40)), 16000, col=(0.85, 0.9, 1.0), size=120, rot=(45, 0, 0), name="a_fill")

# ============================================================== B: the airflow stage (x-ray van; streaks tumble round the wheels, then slide past)
B = V((1000, 0, 0))
box((90, 60, 0.05), B + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="b_floor")
for k in range(23): box((0.03, 60, 0.004), B + V((-44 + k * 4, 0, 0)), emit_mat("b_grid", (0.2, 0.55, 1.0), 0.8), bevel=0.0, name="b_grid")
xm = bpy.data.materials.new("b_xray"); xm.use_nodes = True; xb = xm.node_tree.nodes["Principled BSDF"]
xb.inputs["Base Color"].default_value = (0.55, 0.8, 1.0, 1); xb.inputs["Alpha"].default_value = 0.22; xb.inputs["Roughness"].default_value = 0.15
try: xm.surface_render_method = "BLENDED"
except Exception: pass
rigB = semi(B + V((6.3, 0, 0)), yaw=0, cab="#2f8a52", trailer="#f2f2ee", name="b_van", lights_on=False)
for ch in rigB["root"].children_recursive:
    if ch.type == "MESH" and (ch.name.endswith("_van") or "_doors" in ch.name): ch.data.materials.clear(); ch.data.materials.append(xm)
sk = skirts(rigB, B + V((6.3, 0, 0)), "b_van", col="#5ff07a")
tsk = W("skirts", 1, W("diesel"))
for p in sk: key(p, -1, scale=(1, 1, 0.01)); key(p, tsk - 0.1, scale=(1, 1, 0.01)); key(p, tsk + 0.5, scale=(1, 1, 1))
AIR = emit_mat("b_air", (0.75, 0.92, 1.0), 3.0); TURB = emit_mat("b_turb", (1.0, 0.45, 0.2), 3.5)
for k in range(36):                         # streaks: from the front, along the gap under the trailer, out the back
    rr = random.Random(k + 7); y = rr.choice([-1.9, -1.5, 1.5, 1.9]); z = rr.uniform(0.25, 1.1); ph = rr.uniform(0, 1.4)
    s = box((1.2, 0.04, 0.04), V((0, 0, 0)), AIR, bevel=0.0, name="b_streak", origin="center")
    for j in range(-1, int(DUR / 1.4) + 2):
        ts = j * 1.4 + ph
        p0 = B + V((12.0, y, z)); p1 = B + V((-16.0, y, z))
        if ts + 1.4 < tsk:      # before the skirts: streaks wobble and curl as they pass the wheel zone
            mid = B + V((-6.0, y * 0.8, z + rr.uniform(-0.3, 0.3)))
            key(s, ts, loc=p0, rot=(0, 0, 0)); key(s, ts + 0.7, loc=mid, rot=(rr.uniform(-60, 60), 0, rr.uniform(-40, 40))); key(s, ts + 1.38, loc=p1, rot=(0, 0, 0))
        else:
            key(s, ts, loc=p0, rot=(0, 0, 0)); key(s, ts + 1.38, loc=p1, rot=(0, 0, 0))
    lin(s)
for k in range(10):                         # tumbling swirls round the tandems (gone once the skirts drop)
    rr = random.Random(k + 70); c = B + V((-9.0 + rr.uniform(-1.5, 1.5), rr.choice([-1.6, 1.6]), 0.6))
    sw = torus(0.45, 0.04, c, TURB, rot=(90, 0, 0), name="b_swirl")
    for j in range(int(DUR * 2)):
        key(sw, j * 0.5, rot=(90, j * 120 + k * 30, 0))
    lin(sw); vis(sw, [(-1, tsk + 0.2)])
drag = board(B + V((-8.0, -3.0, 0)), 2.6, 0.8, ["DRAG"], bg="#3a0f14", fg="#ff6a5a", emit=1.4, post=1.8, name="b_drag"); pop(drag, W("drag") - 0.1)
vis(drag, [(-1, tsk)])
smooth = board(B + V((-8.0, -3.0, 0)), 2.6, 0.8, ["SMOOTH"], bg="#0f2a14", fg="#5ff07a", emit=1.4, post=1.8, name="b_smooth"); vis(smooth, [(W("straight") - 0.1, DUR + 1)])
aim(light("SPOT", B + V((-8, -14, 12)), 4000, col=(1.0, 0.96, 0.9), size=0.6, name="b_key", spot=70), B + V((0, 0, 2)))
light("AREA", B + V((0, -16, 8)), 2600, col=(0.55, 0.7, 1.0), size=14, rot=(60, 0, 0), name="b_fill")
light("SUN", B + V((0, 0, 20)), 0.4, col=(0.6, 0.7, 1.0), size=3, rot=(-45, 0, 30), name="b_sun")

# ============================================================== C: the test (SmartWay verified: 4-5%; two rigs, two fuel gauges)
C = V((0, 1000, 0))
ground(C, (900, 500), GREEN, name="c_ground")
box((300, 30, 0.04), C + V((0, 0, 0)), M("#2a2c30", rough=0.8), bevel=0.0, name="c_track")
for y in (-7.5, 0, 7.5): box((300, 0.15, 0.01), C + V((0, y, 0.045)), M("#e8e6df", rough=0.6), bevel=0.0, name="c_lane")
TX = lambda tt: -60 + 22 * (tt - L(4))
r1 = semi(C + V((TX(L(4)), -3.75, 0)), yaw=0, cab="#2f8a52", trailer="#f2f2ee", name="c_skirted", lights_on=False); skirts(r1, C + V((TX(L(4)), -3.75, 0)), "c_skirted")
r2 = semi(C + V((TX(L(4)), 3.75, 0)), yaw=0, cab="#c8352f", trailer="#f2f2ee", name="c_plain", lights_on=False)
for r_, y in ((r1, -3.75), (r2, 3.75)):
    key(r_["root"], -1, loc=C + V((TX(L(4) - 1), y, 0))); key(r_["root"], DUR + 1, loc=C + V((TX(DUR + 1), y, 0))); lin(r_["root"])
board(C + V((40, -14.0, 0)), 4.4, 1.6, ["EPA SMARTWAY", "VERIFIED"], bg="#1d2a44", fg="#ffffff", emit=0.6, post=2.0, name="c_epa")
pct = board(C + V((50, -14.0, 0)), 3.6, 1.6, ["4–5%", "FUEL SAVINGS"], bg="#0f2a14", fg="#5ff07a", emit=1.4, post=2.0, name="c_pct"); pop(pct, W("four") - 0.2)
for i in range(4):
    q = Person(f"c_tech{i}", at=C + V((34 + i * 3.2, -12.5, 0)), yaw=170 + i * 10, outfit=["#f4f4f0", "#1769ff", "#f4f4f0", "#2f8a52"][i], hair="#3a2a1e",
               hat=[None, "cap", None, "hardhat"][i], hat_color="#f2c230", seed=800 + i, patches=("tag",), tag_text="TEST")
    q.liven(0, DUR, every=1.1)
sun(C + V((0, 0, 40)), energy=4.0, rot=(-55, 10, 130), col=(1.0, 0.96, 0.9), name="c_sun")
light("AREA", C + V((0, -60, 40)), 15000, col=(0.85, 0.9, 1.0), size=120, rot=(45, 0, 0), name="c_fill")

# ============================================================== D: city stop-and-go (the savings shrink)
D = V((1000, 1000, 0))
ground(D, (600, 400), M("#9a958a", rough=0.85), name="d_ground")
road(D + V((0, 0, 0)), length=300, width=12.0, name="d_road")
sidewalk(D + V((0, 8.8, 0)), 300, name="d_walkN", curb=-1); sidewalk(D + V((0, -8.8, 0)), 300, name="d_walkS", curb=1)
rr = random.Random(21)
for k in range(9):
    x = -48 + k * 12
    box((11, 12, rr.uniform(8, 22)), D + V((x, 16.5, 0)), M(rr.choice(["#c9cfd8", "#d8c8b0", "#b8c4d0", "#e8e2d2"]), rough=0.7), bevel=0.1, name="d_bldg")
traffic_light(D + V((14.0, -7.6, 0.16)), yaw=90, arm=5.0, state="red", name="d_tl")
rD = semi(D + V((-6, -2.6, 0)), yaw=0, cab="#2f8a52", trailer="#f2f2ee", name="d_nate", lights_on=True); skirts(rD, D + V((-6, -2.6, 0)), "d_nate")
for k in range(5):
    pk = pickup(D + V((-30 - k * 7, 2.6 if k % 2 else -2.6, 0)) if k else D + V((6.5, -2.6, 0)), col=["#1769ff", "#9aa0a6", "#c8352f", "#f4f4f0", "#2a2c30"][k], name=f"d_car{k}", beams=False)
shrink = board(D + V((-4.0, -9.0, 0.16)), 3.6, 1.2, ["CITY:", "SAVINGS SHRINK"], bg="#3a2a06", fg="#f2c230", emit=1.0, post=1.4, name="d_shrink"); pop(shrink, W("shrink") - 0.3)
for i in range(6):
    q = Person(f"d_p{i}", at=D + V((-22 + i * 7, 9.0, 0.16)), yaw=rr.uniform(-30, 30), outfit=["#c8352f", "#1769ff", "#2f8a52", "#f2c230", "#7a4fd0", "#1d2a44"][i], hair="#3a2a1e", seed=820 + i, patches=())
    q.liven(0, DUR, every=1.1)
sun(D + V((0, 0, 40)), energy=3.8, rot=(-50, 10, 120), col=(1.0, 0.95, 0.88), name="d_sun")
light("AREA", D + V((0, -50, 30)), 12000, col=(0.85, 0.9, 1.0), size=80, rot=(45, 0, 0), name="d_fill")

# ============================================================== E: California (an inspector checks the aero gear on a 53-ft van)
E = V((2000, 0, 0))
ground(E, (600, 400), M("#c9b07a", rough=0.95), name="e_ground")
box((120, 60, 0.04), E + V((0, 0, -0.02)), M("#6a6a66", rough=0.8), bevel=0.0, name="e_lot")
rE = semi(E + V((6.3, 0, 0)), yaw=0, cab="#1769ff", trailer="#f2f2ee", name="e_van", lights_on=False); skirts(rE, E + V((6.3, 0, 0)), "e_van", tail=True)
reef = semi(E + V((6.3, 9.0, 0)), yaw=0, cab="#f2c230", trailer="#f4f4f0", name="e_reef", lights_on=False); skirts(reef, E + V((6.3, 9.0, 0)), "e_reef")
reefer_unit(E + V((6.3 + 1.2, 9.0, 2.0)), yaw=0, temp="34°F", name="e_reefunit")
ca = board(E + V((-2.0, -6.0, 0)), 4.6, 1.8, ["CALIFORNIA", "53-FT VANS + REEFERS:", "SMARTWAY AERO"], bg="#1f6a3a", fg="#ffffff", emit=0.4, post=1.6, name="e_ca"); pop(ca, W("California") - 0.2)
for k in range(6): palm(E + V((-30 + k * 10, -16, 0)), h=9 + (k % 3), name=f"e_palm{k}") if 'palm' in globals() else None
insp = Person("e_insp", at=E + V((-3.0, -2.2, 0)), yaw=-20, outfit="#3a4a6a", hair="#3a2a1e", hat="cap", hat_color="#1d2a44", seed=840, patches=("tag",), tag_text="INSPECTOR")
clip = box((0.22, 0.02, 0.3), V((0, 0, 0)), M("#8a6440", rough=0.6), bevel=0.0, name="e_clip", origin="center"); insp.hold("R", clip, offset=(0, -0.05, 0))
insp.pose(0, "hold", side=-1, dur=0.01); insp.expr(0, "determined"); insp.pose(W("skirts", 1, W("like")) - 0.1, "point"); insp.look(W("skirts", 1, W("like")), yaw=30, pitch=10); insp.expr(W("fairings"), "smug")
nE = Person("nateE", at=E + V((-6.0, -2.6, 0)), yaw=20, **NATE); nE.pose(0, "hips", dur=0.01); nE.expr(W("fairings"), "grin"); nE.pose(W("fairings"), "fist")
sun(E + V((0, 0, 40)), energy=4.0, rot=(-50, 10, 120), col=(1.0, 0.94, 0.85), name="e_sun")
light("AREA", E + V((0, -50, 30)), 13000, col=(0.85, 0.9, 1.0), size=80, rot=(45, 0, 0), name="e_fill")

# ============================================================== cameras
NP = lambda tt: A + V((NX(tt), -7.6, 0))
# 1 hook: low along the trailer side at speed, the skirt rushing past the camera
_h = [0.0, L(1) * 0.5, L(1)]
fly(_h[0], _h[-1], [NP(tt) + V(([-9.0, -6.0, -3.0][k], -3.6, [0.6, 0.7, 1.0][k])) for k, tt in enumerate(_h)],
    [NP(tt) + V(([-4.0, -1.0, 2.0][k], -7.6 + 7.6, 0.7)) for k, tt in enumerate(_h)], lens=[18, 18, 20], ease="linear", energy=0)
# 2 side skirts on Nate's van: pull out wide beside the rig
_s = [L(1) + k * (L(2) - L(1)) / 3 for k in range(4)]
fly(_s[0], _s[-1], [NP(tt) + V(([-6, -4, -2, 0][k], [-11, -14, -18, -22][k], [1.4, 2.4, 3.6, 4.8][k])) for k, tt in enumerate(_s)],
    [NP(tt) + V((-5, 0, 1.0)) for tt in _s], lens=20, ease="linear", into="cut", energy=0)
# 3 x-ray: air tumbling under the trailer, round the wheels (drag)
fly(L(2), tsk, [B + V((14.0, -10.0, 2.0)), B + V((4.0, -9.0, 1.6)), B + V((-6.0, -8.0, 1.2))], [B + V((6.0, 0, 0.8)), B + V((-2.0, 0, 0.7)), B + V((-9.0, 0, 0.8))], lens=[20, 20, 22], into="cut", energy=0)
# 4 the skirts drop in, the air slides straight past
orbit(tsk, L(4), B + V((-3.0, 0, 0)), 11.0, -35, 15, h0=1.4, h1=3.0, look_z=0.9, lens=20, r1=10.0)
# 5 SmartWay test: two rigs side by side, 4-5%
TM5 = (L(4) + L(5)) / 2
fly(L(4), L(5), [C + V((TX(L(4)) - 14, -13.0, 3.0)), C + V((TX(TM5) - 12, -24.0, 5.0)), C + V((TX(L(5)) - 30, -28.0, 6.0))], [C + V((TX(L(4)) - 4, 0, 1.4)), C + V((TX(TM5) - 4, 0, 1.6)), C + V((50, -14, 2.6))], lens=[20, 20, 22], into="cut", energy=0)
# 6 city stop-and-go: the savings shrink
orbit(L(5), L(6), D + V((-6.0, -2.6, 0)), 14.0, -45, 0, h0=3.0, h1=4.0, look_z=1.8, lens=20, r1=12.0, into="cut")
# 7 California: the inspector checks the skirts and tail fairings
fly(L(6), L(7), [E + V((-12.0, -10.0, 2.2)), E + V((-8.0, -9.0, 2.0)), E + V((-9.0, -4.8, 1.6))], [E + V((-2.0, -6.0, 2.0)), E + V((-3.0, -2.2, 1.4)), E + V((-1.0, -1.27, 0.7))], lens=[20, 22, 20], into="cut", energy=0)
# 8 payoff: the skirted van rolls on through the green hills, crane up
_e = [L(7) + k * (DUR - L(7)) / 3 for k in range(4)]
fly(_e[0], _e[-1], [NP(tt) + V(([-12, -6, 2, 10][k], [-10, -13, -17, -22][k], [2.0, 4.0, 7.0, 11.0][k])) for k, tt in enumerate(_e)],
    [NP(tt) + V((-5, 0, 1.2)) for tt in _e], lens=[20, 20, 18, 18], ease="linear", into="cut", energy=0)
