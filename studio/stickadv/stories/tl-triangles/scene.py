# tl-triangles: "Ten Minutes, Three Triangles" (TruLoader, Dec 24) -- 49 CFR 392.22: within 10 minutes of stopping on the shoulder,
# three reflective triangles; divided highway 10 ft (traffic side), 100 ft, 200 ft back; two-lane road one 100 ft ahead; near a curve
# or crest one toward it, 100-500 ft. Marco's rig dies on the interstate. Countdown hook, Level 0. Voice: ElevenLabs Jett.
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
day_sky(top=(0.2, 0.44, 0.95), horizon=(0.84, 0.88, 1.0), warm=0.15, strength=1.0)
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

RED = M("#e0241c", rough=0.3, emit=0.35); INNER = M("#2a0d0c", rough=0.6)
def triangle(at, name="tri"):
    """a folding reflective warning triangle facing +-X (traffic along X)"""
    o = V(at)
    P = [box((0.5, 0.12, 0.03), o, M("#1b1d22", rough=0.6), bevel=0.0, name=name + "_foot"),
         prism(0.48, 0.035, 0.44, o + V((0, 0, 0.03)), RED, name=name + "_out"),
         prism(0.26, 0.045, 0.22, o + V((0, 0, 0.1)), INNER, name=name + "_in")]
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(90); return g

def flashers(rig_o, t0, t1, name="flash"):
    """amber hazard lamps at the trailer's rear corners and the cab front, blinking every 0.45 s"""
    am = emit_mat(name + "_m", (1.0, 0.55, 0.05), 14.0); obs = []
    rx = rig_o.x - 13.6
    for p in (V((rx - 0.07, rig_o.y - 1.1, 1.75)), V((rx - 0.07, rig_o.y + 1.1, 1.75)), V((rig_o.x + 6.2, rig_o.y - 1.0, 1.25)), V((rig_o.x + 6.2, rig_o.y + 1.0, 1.25))):
        obs.append(ball(0.09, p, am, name=name))
    for ob in obs:
        key(ob, -1, hide=True); t = t0; on = True
        while t < t1: key(ob, t, hide=not on); on = not on; t += 0.45
        key(ob, t1, hide=True)
    rk._const(obs)

MARCO = dict(outfit="#e06a2a", hair="#2a1a12", hat="cap", hat_color="#1d2a44", seed=201, patches=("tag",), tag_text="MARCO")
FT = 0.3048

# ============================================================== A: the interstate (Marco's rig on the shoulder; traffic toward +X)
A = V((0, 0, 0))
ground(A, (1200, 400), M("#6a8a4a", rough=0.95), name="a_ground")
road(A + V((0, -1.9, 0)), length=1200, width=7.4, name="a_road")
box((1200, 3.4, 0.02), A + V((0, -7.3, 0)), M("#55585d", rough=0.85), bevel=0.0, name="a_shoulder")
road(A + V((0, 9.0, 0)), length=1200, width=7.4, name="a_road2")
box((1200, 2.0, 0.6), A + V((0, 4.0, 0)), M("#4a6a3a", rough=0.95), bevel=0.0, name="a_median")
for k in range(48): tree(A + V((-560 + k * 24, 22 + (k % 3) * 6, 0)), h=9, seed=k + 20, col="#3f7a30")
for x in range(-560, 580, 45): utility_pole(A + V((x, -14, 0)), h=8)
RIG = A + V((0, -7.3, 0))
REAR = RIG.x - 13.6
semi(RIG, yaw=0, cab="#1d4f9a", trailer="#eeeee8", name="a_rig", lights_on=False)
flashers(RIG, 0.0, DUR, name="a_fl")
# the three triangles (divided highway): 10 ft on the traffic side, 100 ft and 200 ft back in the centre of the shoulder
TRI = [V((REAR - 10 * FT, RIG.y + 1.2, 0.02)), V((REAR - 100 * FT, RIG.y, 0.02)), V((REAR - 200 * FT, RIG.y, 0.02))]
T_ON = [W("traffic", 1, L(3)) - 0.2, W("lane") - 0.3, W("early") - 0.4]
tris = [triangle(p, name=f"a_tri{i}") for i, p in enumerate(TRI)]
for t, t0 in zip(tris, T_ON): pop(t, t0)
marco = Person("marco", at=V((RIG.x + 7.6, RIG.y - 0.6, 0)), yaw=200, **MARCO)
kit = box((0.5, 0.12, 0.3), V((0, 0, 0)), M("#c8352f", rough=0.5), bevel=0.02, name="a_kit", origin="center"); marco.hold("R", kit, offset=(0, -0.05, 0))
marco.expr(0, "worried"); marco.pose(W("grabs") - 0.05, "hold", side=-1)
marco.walk(W("grabs") + 0.1, W("First") - 0.05, to=V((RIG.x + 7.6, RIG.y + 1.9, 0)))
marco.walk(W("First"), T_ON[0] - 0.05, to=TRI[0] + V((1.0, 0.4, 0)))
marco.walk(T_ON[0] + 0.25, T_ON[1] - 0.05, to=TRI[1] + V((1.0, 0.6, 0)))
marco.walk(T_ON[1] + 0.25, T_ON[2] - 0.05, to=TRI[2] + V((1.0, 0.6, 0)))
marco.expr(W("early") - 0.2, "determined")
SPD = 26.0
for k in range(9):      # eastbound traffic on the near carriageway (never on the shoulder)
    ob = pickup(A, yaw=0, col=["#f4f4f0", "#2f5d8a", "#c8352f", "#f2c230", "#7a4fd0", "#1d2a44", "#2f8a52", "#e06a2a", "#8a8f96"][k], name=f"a_car{k}", lights_on=False, beams=False)
    y = -3.8 if k % 2 else 0.0
    x0 = -60 - k * 90
    key(ob["root"], -1, loc=A + V((x0 - SPD, y, 0))); key(ob["root"], DUR + 1, loc=A + V((x0 + SPD * (DUR + 1), y, 0))); lin(ob["root"])
mk = [board(V((p.x, RIG.y - 2.6, 0)), 2.4, 0.9, [txt], bg="#3a2a06", fg="#f2c230", emit=1.2, post=1.5, name=f"a_mk{i}")
      for i, (p, txt) in enumerate(zip(TRI, ["10 FT", "100 FT", "200 FT"]))]
for m, t0 in zip(mk, T_ON): pop(m, t0 + 0.1)
clk = board(V((RIG.x + 8.0, RIG.y - 3.0, 0)), 2.2, 0.9, ["10:00"], bg="#3a0f14", fg="#ff6a5a", emit=1.4, post=1.6, name="a_clk"); pop(clk, W("clock") - 0.1)
vis(clk, [(-1, L(2) - 0.1)])
six = board(V((TRI[2].x - 1.5, RIG.y - 3.0, 0)), 2.6, 0.9, ["MINUTE 6 ✔"], bg="#0f2a14", fg="#5ff07a", emit=1.4, post=1.6, name="a_six"); pop(six, W("six") - 0.1)
sun(A + V((0, 0, 40)), energy=2.6, rot=(-50, 10, 220), col=(1.0, 0.93, 0.82), name="a_sun")
light("AREA", A + V((0, -40, 25)), 6500, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="a_fill")

# ============================================================== C: a two-lane road (one triangle ahead)
C = V((0, 1000, 0))
ground(C, (900, 400), M("#7a8a4a", rough=0.95), name="c_ground")
road(C, length=900, width=7.0, name="c_road")
for k in range(28): tree(C + V((-340 + k * 24, 14 + (k % 3) * 7, 0)), h=8, seed=k + 120, col="#4a7a30")
fence(C + V((-120, -9, 0)), C + V((120, -9, 0)), posts=40, name="c_fence")
CR = C + V((0, -5.0, 0)); CREAR = CR.x - 13.6
semi(CR, yaw=0, cab="#1d4f9a", trailer="#eeeee8", name="c_rig", lights_on=False)
flashers(CR, 0.0, DUR, name="c_fl")
CT = [V((CREAR - 10 * FT, CR.y + 1.2, 0.02)), V((CREAR - 100 * FT, CR.y, 0.02)), V((CR.x + 6.2 + 100 * FT, CR.y, 0.02))]
ct = [triangle(p, name=f"c_tri{i}") for i, p in enumerate(CT)]
pop(ct[2], W("ahead") - 0.1)
ah = board(V((CT[2].x - 3.5, CR.y + 5.5, 0)), 2.6, 0.7, ["100 FT AHEAD"], bg="#3a2a06", fg="#f2c230", emit=1.2, post=1.4, name="c_ah"); pop(ah, W("ahead"))
for k in range(4):     # traffic both ways
    ob = pickup(C, yaw=0 if k % 2 == 0 else 180, col=["#f4f4f0", "#c8352f", "#2f5d8a", "#f2c230"][k], name=f"c_car{k}", lights_on=False, beams=False)
    y = -1.75 if k % 2 == 0 else 1.75; sg = 1 if k % 2 == 0 else -1; x0 = (-150 + k * 40) * sg
    key(ob["root"], -1, loc=C + V((x0 - sg * 20, y, 0))); key(ob["root"], DUR + 1, loc=C + V((x0 + sg * 20 * (DUR + 1), y, 0))); lin(ob["root"])
sun(C + V((0, 0, 40)), energy=2.6, rot=(-50, 10, 200), col=(1.0, 0.95, 0.88), name="c_sun")

# ============================================================== D: near a curve / hill crest (one toward it, up to 500 ft)
D = V((1000, 1000, 0))
ground(D, (900, 600), M("#7a8a4a", rough=0.95), name="d_ground")
road(D, length=900, width=7.0, name="d_road")
hill = ball(1.0, D + V((-280, 0, -18)), M("#5e8a40", rough=0.95), scale=(160, 160, 50), name="d_hill")
for k in range(16): tree(D + V((-60 + k * 14, 16 + (k % 3) * 6, 0)), h=8, seed=k + 200, col="#4a7a30")
DR = D + V((20, -5.0, 0)); DREAR = DR.x - 13.6
semi(DR, yaw=0, cab="#1d4f9a", trailer="#eeeee8", name="d_rig", lights_on=False)
flashers(DR, 0.0, DUR, name="d_fl")
dt = triangle(V((DREAR - 90, DR.y, 0.02)), name="d_tri"); pop(dt, W("toward") - 0.1)
d500 = board(V((DREAR - 100, DR.y + 0.6, 0)), 3.0, 0.8, ["UP TO 500 FT"], yaw=90, bg="#3a2a06", fg="#f2c230", emit=1.2, post=1.4, name="d_500"); pop(d500, W("five") - 0.1)
crest = board(V((DREAR - 50, DR.y - 3.0, 0)), 2.4, 0.8, ["HILL AHEAD"], bg="#1d2a44", fg="#f4f4f0", emit=1.0, post=2.0, name="d_crest"); pop(crest, W("hill") - 0.1)
sun(D + V((0, 0, 40)), energy=2.6, rot=(-45, 10, 240), col=(1.0, 0.9, 0.78), name="d_sun")

# ============================================================== cameras (fly: explicit points; all paths clear the rig, lanes and boards)
# 1 hook: rush down the shoulder toward the stalled rig, the flashers blinking, the 10:00 board
fly(0.0, L(1), [V((RIG.x + 22.0, RIG.y - 8.0, 6.0)), V((RIG.x + 14.0, RIG.y - 6.5, 3.2)), V((RIG.x + 10.5, RIG.y - 5.6, 2.2))],
    [V((RIG.x, RIG.y, 2.0)), V((RIG.x + 6.0, RIG.y - 2.0, 1.8)), V((RIG.x + 8.0, RIG.y - 3.0, 1.8))], lens=[18, 22, 26], ease="glide", energy=0)
# 2 three triangles: a low pass along the trailer to the rear, traffic flying past
fly(L(1), L(2), [V((RIG.x - 2.0, RIG.y - 3.6, 1.2)), V((RIG.x - 8.0, RIG.y - 3.8, 1.2)), V((REAR - 2.0, RIG.y - 3.6, 1.4))],
    [V((RIG.x - 8.0, RIG.y, 1.6)), V((REAR, RIG.y, 1.6)), V((REAR - 12.0, RIG.y, 1.0))], lens=[20, 20, 22], into="cut", energy=0)
# 3 meet Marco by his cab, kit in hand
fly(L(2), L(3), [V((RIG.x + 12.0, RIG.y - 3.6, 1.8)), V((RIG.x + 11.4, RIG.y - 2.4, 1.7)), V((RIG.x + 10.6, RIG.y - 1.2, 1.7))], [V((RIG.x + 7.6, RIG.y - 0.6, 1.35))] * 3, lens=24, into="cut", energy=0)
# 4-6 follow Marco walking back, triangle by triangle
_m = [L(3) + k * (L(6) - L(3)) / 6 for k in range(7)]
fly(L(3), L(6), [V((marco.pos.at(tt).x - 6.0, RIG.y - 5.0, 2.4)) for tt in _m], [V(marco.pos.at(tt)) + V((-1.5, 0, 1.0)) for tt in _m], lens=22, into="cut", energy=0)
# 7 two-lane road: crane up to see the one ahead
fly(L(6), L(7), [V((CR.x - 6.0, CR.y - 12.0, 4.0)), V((CR.x + 14.0, CR.y - 13.0, 4.5)), V((CT[2].x - 4.0, CR.y - 9.0, 3.0))],
    [V((CR.x, CR.y, 1.5)), V((CR.x + 12.0, CR.y, 1.2)), CT[2] + V((0, 0, 0.4))], lens=[20, 20, 22], into="cut", energy=0)
# 8 hill: from the rig's rear back toward the crest, down to the triangle
fly(L(7), L(8), [V((DREAR - 6.0, DR.y - 5.0, 2.0)), V((DREAR - 70.0, DR.y - 5.0, 1.6)), V((DREAR - 85.0, DR.y - 4.0, 1.2))],
    [V((DREAR - 60.0, DR.y, 1.2)), V((DREAR - 90.0, DR.y, 0.8)), V((DREAR - 92.0, DR.y, 0.4))], lens=[22, 24, 24], into="cut", energy=0)
# 9 minute six: Marco at the far triangle
fly(L(8), L(9), [V((TRI[2].x - 5.0, RIG.y - 4.0, 1.7)), V((TRI[2].x - 4.0, RIG.y - 4.4, 1.6)), V((TRI[2].x - 2.6, RIG.y - 4.6, 1.6))], [V(marco.pos.at(L(8))) + V((0, 0, 1.2))] * 3, lens=24, into="cut", energy=0)
# 10 ten, a hundred, two hundred: a high fly-over along the whole spread, back toward the rig
fly(L(9), DUR, [V((TRI[2].x - 6.0, RIG.y - 12.0, 6.0)), V((TRI[1].x - 6.0, RIG.y - 13.0, 7.0)), V((TRI[0].x - 6.0, RIG.y - 14.0, 8.0))],
    [V((TRI[2].x + 2.0, RIG.y, 0.3)), V((TRI[1].x + 2.0, RIG.y, 0.3)), V((TRI[0].x + 4.0, RIG.y, 0.8))], lens=[24, 24, 22], into="cut", energy=0)
