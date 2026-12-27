# tl-straps: "How Many Straps?" (TruLoader, Dec 25) -- 49 CFR 393.110(b): not blocked forward -> 2 tiedowns for the first
# 10 ft + 1 per 10 ft or fraction; 393.106(d) aggregate WLL >= half the weight; 393.108(a) WLL = weakest component/anchor. Rosa fictional. L2 plug, Jett.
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
day_sky(top=(0.22, 0.46, 0.95), horizon=(0.95, 0.86, 0.72), warm=0.35, strength=1.0)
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

def mover(root, x0, y, v, c, t0=-1.0, t1=None):
    """a vehicle along +X at speed v (x = x0 at t=0), keyed linear from t0 to t1"""
    t1 = DUR + 1 if t1 is None else t1
    key(root, t0, loc=c + V((x0 + v * t0, y, 0))); key(root, t1, loc=c + V((x0 + v * t1, y, 0))); lin(root)

FOLK = ["#c8352f", "#3f5f8a", "#2f8a52", "#e07a2e", "#f2c230", "#1d2a44", "#d24a7a", "#4aa3a0", "#8a6a52", "#7a4fd0"]
HAIR = ["#3a2a1e", "#7a4a2a", "#1b1410", "#c8a060", "#a86b34", "#5a5a5a"]
def folk(name, at, yaw, i, live=True, **kw):
    d = dict(outfit=FOLK[i % len(FOLK)], hair=HAIR[i % len(HAIR)], hair_style=["short", "bun", "spiky", "short"][i % 4],
             hat=[None, "cap", None, "flatcap", None, "fedora"][i % 6], hat_color=FOLK[(i + 3) % len(FOLK)], seed=500 + i, patches=())
    d.update(kw); q = Person(name, at=at, yaw=yaw, **d)
    if live: q.liven(0, DUR, every=1.1 + (i % 4) * 0.1, seed=i)
    return q

ROSA = dict(outfit="#e0612a", hair="#2a1a12", hair_style="ponytail", hat="cap", hat_color="#f2c230", seed=1127, patches=("tag",), tag_text="ROSA")
CABCOL = "#1d4f9a"; CARS = ["#f4f4f0", "#c8352f", "#2f5d8a", "#f2c230", "#1b1d22", "#8a8f96", "#2f8a52", "#7a4fd0"]
SAND = M("#d9b98a", rough=0.95); ASPH = M("#3a3c40", rough=0.85); LANE = M("#f4f4f0", rough=0.6); YEL = M("#f2c230", rough=0.6)

def freeway(c, lanes=2, length=900.0, name="fw"):
    """one carriageway along X centred at c: `lanes` lanes 3.7 m wide, white dashes between, yellow left edge, white right edge"""
    w = lanes * 3.7
    box((length, w + 3.0, 0.04), c, ASPH, bevel=0.0, name=name)
    box((length, 0.15, 0.012), c + V((0, w / 2 - 0.1, 0.04)), YEL, bevel=0.0, name=name + "_yl")
    box((length, 0.15, 0.012), c + V((0, -w / 2 + 0.1, 0.04)), LANE, bevel=0.0, name=name + "_wl")
    for k in range(1, lanes):
        y = -w / 2 + k * 3.7
        for j in range(int(length / 12)): box((3.0, 0.12, 0.012), c + V((-length / 2 + 6 + j * 12, y, 0.04)), LANE, bevel=0.0, name=name + "_d")
    return [-w / 2 + 1.85 + k * 3.7 for k in range(lanes)]      # lane centre y offsets, right lane first

def speed_sign(at, name, yaw=-90.0):
    """California pair: SPEED LIMIT 70 over a smaller TRUCKS 55 MAXIMUM (faces -X at yaw -90: toward traffic heading +X)"""
    big = board(at + V((0, 0, 0)), 1.9, 2.3, ["SPEED", "LIMIT", "70"], yaw=yaw, bg="#f4f4f0", fg="#111215", emit=0.25, post=2.7, name=name + "_70")
    small = board(at + V((0, 0, 0)), 1.9, 1.25, ["TRUCKS", "55", "MAXIMUM"], yaw=yaw, bg="#f4f4f0", fg="#111215", emit=0.25, post=1.3, name=name + "_55")
    return big, small

def palm(at, h=11.0, name="palm"):
    o = V(at); P = [cyl(0.22, h, o, M("#8a6a4a", rough=0.8), r2=0.16, seg=10, name=name + "_trunk")]
    for k in range(7):
        a = math.radians(k * 360 / 7)
        P.append(ball(1.0, o + V((math.cos(a) * 1.4, math.sin(a) * 1.4, h - 0.3)), M("#3f7a30", rough=0.7), scale=(1.6, 0.5, 0.15), name=name + "_frond"))
        P[-1].rotation_euler = (0, math.radians(18), a)
    return P

def country(c, seed=1, size=(1400, 600)):
    ground(c, size, M("#5f8f3a", rough=0.95), name="cy_ground")
    r = random.Random(seed)
    for k in range(9):
        ball(1.0, c + V((-650 + k * 160 + r.uniform(-30, 30), r.choice([-1, 1]) * r.uniform(180, 280), -20)), M(r.choice(["#4f7f34", "#5a8a3c", "#46723a"]), rough=0.95), scale=(r.uniform(110, 170), r.uniform(60, 90), r.uniform(40, 70)), name="cy_hill", seg=24)
    for k in range(220):
        x = r.uniform(-600, 600); y = r.choice([-1, 1]) * r.uniform(16, 130)
        (pine if k % 3 else tree)(c + V((x, y, 0)), h=r.uniform(6, 13), name="cy_tree")
    for k in range(160):
        x = r.uniform(-600, 600); y = r.choice([-1, 1]) * r.uniform(11, 60)
        ball(1.0, c + V((x, y, 0.0)), M(r.choice(["#3f6f2a", "#6f8f3a", "#7a9a48"]), rough=0.9), scale=(r.uniform(0.5, 1.2), r.uniform(0.5, 1.2), r.uniform(0.35, 0.8)), name="cy_bush", seg=10)
    for x in range(-600, 620, 55): utility_pole(c + V((x, 26, 0)), h=9)

def hatchback(col, name):
    P = [box((3.9, 1.72, 0.72), V((0, 0, 0.32)), PAINT(col), bevel=0.14, name=name + "_body", seg=4),
         box((2.3, 1.56, 0.62), V((-0.35, 0, 1.0)), PAINT(col), bevel=0.16, name=name + "_cab", seg=4),
         box((2.0, 1.6, 0.46), V((-0.3, 0, 1.06)), M("#22304a", rough=0.1, spec=0.8), bevel=0.1, name=name + "_glass"),
         box((0.06, 1.3, 0.18), V((-1.96, 0, 0.78)), emit_mat(name + "_brk", (1.0, 0.08, 0.05), 0.4), bevel=0.0, name=name + "_tail")]
    for sx in (-1.25, 1.25):
        for sy in (-0.86, 0.86): P.append(cyl(0.34, 0.24, V((sx, sy - 0.12, 0.34)), M("#16171a", rough=0.7), rot=(-90, 0, 0), seg=24, name=name + "_whl"))
    return group(name, P, at=V((0, 0, 0)))

def drive(ob, pos, y, step=0.2):
    t = -1.0
    while t <= DUR + 1:
        key(ob, t, loc=V((pos(t), y, 0))); t += step
    lin(ob)

import bpy
from mathutils import Matrix
STEEL = M("#6e5d55", rough=0.55, metal=0.5); YEL = M("#f2c230", rough=0.6); WOOD = M("#9a7448", rough=0.9)
DECK = M("#3a3d44", rough=0.6, metal=0.3); HOOKM = M("#b8bcc2", rough=0.3, metal=0.9); RUST = M("#8a4a26", rough=0.8)
BEAM_L = 7.32   # 24 ft
SX = [-9.0, -7.1, -4.9, -2.9]   # strap x positions (local to the rig)
DZ = 1.47       # deck top
def ibeam(at, L=BEAM_L, name="beam"):
    o = V(at)
    P = [box((L, 0.4, 0.05), o, STEEL, bevel=0.005, name=name + "_bf"),
         box((L, 0.05, 0.5), o + V((0, 0, 0.05)), STEEL, bevel=0.0, name=name + "_web"),
         box((L, 0.4, 0.05), o + V((0, 0, 0.55)), STEEL, bevel=0.005, name=name + "_tf")]
    return P
def strap(x, y0, name, rusty=False):
    """a yellow strap over the beam at rig-local x: hook on the -Y rail, winch on the +Y rail"""
    top = DZ + 0.1 + 0.6 + 0.012; dy = 1.3 - 0.2; dz = top - DZ; Ln = math.hypot(dy, dz); ang = math.degrees(math.atan2(dz, dy))
    P = [box((0.05, Ln, 0.008), V((x, y0 - 0.2 - dy / 2, DZ + dz / 2)), YEL, bevel=0.0, rot=(ang, 0, 0), name=name + "_a", origin="center"),
         box((0.05, Ln, 0.008), V((x, y0 + 0.2 + dy / 2, DZ + dz / 2)), YEL, bevel=0.0, rot=(-ang, 0, 0), name=name + "_b", origin="center"),
         box((0.05, 0.42, 0.008), V((x, y0, top)), YEL, bevel=0.0, name=name + "_t", origin="center"),
         box((0.06, 0.05, 0.12), V((x, y0 - 1.32, DZ - 0.1)), RUST if rusty else HOOKM, bevel=0.01, name=name + "_hook")]
    return group(name, P, at=V((x, y0, DZ)))
def flatbed(at, cab=CABCOL, name="fb", load=True, straps=4, rusty=-1):
    o = V(at)
    r = semi(o, yaw=0, cab=cab, trailer="#3a3d44", tape=False, name=name, lights_on=False)
    root = r["root"]
    for ob in list(root.children):
        if any(ob.name.startswith(name + s) for s in ("_van", "_rib", "_rail", "_doors", "_seam", "_bar")):
            bpy.data.objects.remove(ob, do_unlink=True)
    tx0, tx1 = o.x - 13.6, o.x + 1.0
    P = [box((14.6, 2.6, 0.22), V(((tx0 + tx1) / 2, o.y, o.z + 1.25)), DECK, bevel=0.02, name=name + "_deck"),
         box((14.6, 0.08, 0.3), V(((tx0 + tx1) / 2, o.y - 1.3, o.z + 1.12)), M("#2a2c30", rough=0.4, metal=0.6), bevel=0.0, name=name + "_rl"),
         box((14.6, 0.08, 0.3), V(((tx0 + tx1) / 2, o.y + 1.3, o.z + 1.12)), M("#2a2c30", rough=0.4, metal=0.6), bevel=0.0, name=name + "_rr")]
    for k in range(13):     # stake pockets + winches on the +Y rail
        x = tx0 + 0.6 + k * 1.1
        P.append(box((0.08, 0.06, 0.1), V((x, o.y - 1.34, o.z + 1.2)), DARK, bevel=0.0, name=name + "_pk"))
        P.append(cyl(0.07, 0.16, V((x, o.y + 1.42, o.z + 1.14)), M("#c8352f", rough=0.4, metal=0.5), rot=(90, 0, 0), seg=14, name=name + "_winch"))
    for x in SX:
        P.append(cyl(0.11, 0.26, V((o.x + x, o.y + 1.47, o.z + 1.12)), M("#e0231b", rough=0.35, metal=0.5), rot=(90, 0, 0), seg=18, name=name + "_ratchet"))
        P.append(box((0.04, 0.05, 0.32), V((o.x + x + 0.1, o.y + 1.6, o.z + 1.0)), HOOKM, bevel=0.01, name=name + "_handle"))
        P.append(box((0.1, 0.1, 0.06), V((o.x + x, o.y - 1.36, o.z + 1.02)), M("#f2c230", rough=0.5, emit=0.3), bevel=0.01, name=name + "_anchor"))
    out = dict(root=root, straps=[], beam=None)
    if load:
        bx = o.x + (SX[0] + SX[-1]) / 2
        for k in range(3): P.append(box((0.12, 0.6, 0.1), V((o.x + SX[0] - 0.2 + k * (SX[-1] - SX[0] + 0.4) / 2, o.y, o.z + DZ)), WOOD, bevel=0.01, name=name + "_dun"))
        beam = ibeam(V((bx, o.y, o.z + DZ + 0.1)), name=name + "_beam"); P += beam
        for k in range(straps):
            s = strap(o.x + SX[k], o.y, name + f"_s{k}", rusty=(k == rusty)); s.parent = root; s.matrix_parent_inverse = Matrix.Translation(o).inverted()
            out["straps"].append(s)
    for p in P: p.parent = root; p.matrix_parent_inverse = Matrix.Translation(o).inverted()
    return out

# ============================================================== A: Houston steel yard: Rosa's flatbed, the bare beam
A = V((0, 0, 0))
country(A, seed=4)
ground(A + V((0, 0, 0.02)), (160, 70), M("#6a6660", rough=0.92), name="a_yard")
fbA = flatbed(A, name="a_fb", rusty=1)
for k, s in enumerate(fbA["straps"]):
    t = W("two", 1, L(2)) if k < 2 else W("more", 1, L(4)) - (0.25 if k == 2 else 0.0)
    pop(s, t + k * 0.12)
warehouse(A + V((-14, 26, 0)), w=40, d=18, h=10)
for k in range(6):      # steel stacks
    for j in range(4):
        for q in ibeam(V((-30 + k * 9.0, -16 - (k % 2) * 3, 0.12 + j * 0.62)), L=7.0, name="a_stack"): pass
    for q in range(2): box((0.2, 1.2, 0.12), V((-33 + k * 9.0 + q * 6, -16 - (k % 2) * 3, 0)), WOOD, bevel=0.01, name="a_dun")
fk = forklift(A + V((8, 9, 0)), yaw=180)
for k in range(5): cone(A + V((-24 + k * 6, -6.5, 0)))
rosa = Person("rosa", at=A + V((2.6, -3.0, 0)), yaw=200, **ROSA)
rosa.pose(W("Meet") - 0.1, "wave", side=1); rosa.expr(L(1), "happy"); rosa.say(L(1), L(2))
rosa.look(L(2), yaw=-70, dur=0.3); rosa.pose(W("front") - 0.1, "point", side=1)
rosa.expr(L(5), "smug"); rosa.expr(L(6), "determined"); rosa.pose(L(6), "hips")
R2 = A + V((SX[1] + 0.5, -2.1, 0))
rosa.walk(L(7) + 0.2, L(7) + 4.8, R2, face=True)
rosa.look(L(9), yaw=0, dur=0.3); rosa.pose(W("ratchets") - 0.1, "raise", side=1); rosa.pose(W("tugs") - 0.1, "fist", side=1); rosa.expr(W("tugs"), "happy")
seg = [("FIRST 10 FT", "2 STRAPS", "#f2c230", 0.0, 3.05, W("two", 1, L(2))),
       ("NEXT 10 FT", "+1", "#5fb0ff", 3.05, 6.1, W("Then")),
       ("LAST 4 FT", "+1", "#ff8a3a", 6.1, BEAM_L, W("fourteen"))]
bx0 = A.x + (SX[0] + SX[-1]) / 2 - BEAM_L / 2
for k, (l1, l2, col, a, b, t) in enumerate(seg):
    rib = box((b - a - 0.04, 0.02, 0.1), V((bx0 + (a + b) / 2, -0.23, DZ + 0.34)), emit_mat(f"a_seg{k}", tuple(int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)), 2.0), bevel=0.0, name=f"a_seg{k}", origin="center")
    pop(rib, t - 0.1)
    sb = board(V((bx0 + (a + b) / 2, -0.4, DZ + 1.55)), max(1.1, b - a - 0.2), 0.7, [l1, l2], yaw=0, bg="#111215", fg=col, emit=1.5, depth=0.03, name=f"a_sb{k}")
    pop(sb, t - 0.1); vis(sb, [(t - 0.1, L(7))])
four = board(A + V((-6.0, -0.4, DZ + 2.6)), 3.4, 0.9, ["4 STRAPS.", "NOT 2."], yaw=0, bg="#0f2a14", fg="#5ff07a", emit=1.6, depth=0.03, name="a_four")
pop(four, W("four", 1, L(5)) - 0.1); vis(four, [(W("four", 1, L(5)) - 0.1, L(7))])
for nm in ("a_sb0", "a_sb1", "a_sb2"):
    pass
for k, (x, y, yw) in enumerate([(6, 7.5, 200), (9.5, 7.0, 160), (-22, -11, 40), (-19, -10.5, -30), (12, -8, 150), (-12, 9, 190)]): folk(f"a_w{k}", A + V((x, y, 0)), yw, k + 30)
sun(A + V((0, 0, 40)), energy=2.4, rot=(-38, 8, 205), col=(1.0, 0.92, 0.8), name="a_sun")
light("AREA", A + V((0, -50, 25)), 2600, col=(0.85, 0.9, 1.0), size=90, rot=(50, 0, 0), name="a_fill")
# the tired hook gets swapped: rusty strap-2 hook hides, a shiny one appears
newhook = box((0.06, 0.05, 0.12), A + V((SX[1], -1.32, DZ - 0.1)), HOOKM, bevel=0.01, name="a_newhook")
vis(newhook, [(W("swaps") + 0.3, DUR + 1)])
oldhook = [ob for ob in fbA["straps"][1].children if ob.name.startswith("a_fb_s1_hook")][0]
vis(oldhook, [(-1, W("swaps") + 0.3)], kids=False)
wk = board(A + V((SX[0] + 0.15, -0.75, DZ + 0.95)), 1.2, 0.4, ["WEAKEST PART", "SETS THE LIMIT"], yaw=0, bg="#3a0f14", fg="#ff6a5a", emit=1.5, depth=0.02, name="a_weak")
vis(wk, [(W("weakest") - 0.1, L(9))])

# ============================================================== B: the scale house: 8,000 lb -> 4,000 lb of working load limit
B = V((0, 1000, 0))
country(B, seed=17, size=(800, 500))
ground(B + V((0, 0, 0.02)), (120, 40), M("#6a6660", rough=0.9), name="b_pad")
box((24, 4.0, 0.25), B + V((-5, 0, 0)), M("#8a8f96", rough=0.6, metal=0.4), bevel=0.04, name="b_scale")
fbB = flatbed(B + V((0, 0, 0.25)), name="b_fb")
store(B + V((10, 10, 0)), w=8, d=6, h=3.6, sign="SCALE", col="#2f5d8a")
wt1 = board(B + V((-6.0, -3.8, 0)), 3.6, 1.0, ["BEAM: 8,000 LB"], yaw=0, bg="#111215", fg="#f2c230", emit=1.5, post=1.4, name="b_w1")
wt2 = board(B + V((-1.6, -3.8, 0)), 3.6, 1.0, ["STRAP LIMITS", "4,000 LB+"], yaw=0, bg="#0f2a14", fg="#5ff07a", emit=1.5, post=1.4, name="b_w2")
pop(wt1, W("weight") - 0.2); pop(wt2, W("four", 1, L(7)) - 0.2)
for k, (x, y, yw) in enumerate([(9, 6, 200), (12, 6.5, 160), (-20, -7, 40)]): folk(f"b_w{k}", B + V((x, y, 0)), yw, k + 50)
sun(B + V((0, 0, 40)), energy=2.4, rot=(-36, 8, 210), col=(1.0, 0.92, 0.8), name="b_sun")
light("AREA", B + V((0, -40, 25)), 2600, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="b_fill")

# ============================================================== E: the cab, Rosa with the TruLoader phone on the dash
E = V((1000, 0, 0))
country(E, seed=9, size=(800, 500))
LE = freeway(E + V((0, -1.85, 0)), 2, name="e_fw")
DASH = M("#2a2c30", rough=0.6); SEAT = M("#3a3d44", rough=0.8); TRIM = M("#5a5e66", rough=0.6); BODYC = M(CABCOL, rough=0.4, spec=0.5)
box((2.6, 2.6, 0.08), E + V((0.1, 0, 1.0)), M("#26282c", rough=0.9), bevel=0.0, name="e_floor")
Z = 1.0     # the cab floor sits 1 m above the road
for (sz, at, m, nm) in [((0.5, 2.5, 0.42), (0.95, 0, 0.75), DASH, "dash"), ((0.55, 0.65, 0.12), (-0.2, 0, 0.6), SEAT, "cush"),
                        ((0.18, 0.7, 1.15), (-0.55, 0, 0.6), SEAT, "back"), ((0.75, 0.32, 0.8), (-0.05, -0.62, 0.0), TRIM, "console"),
                        ((0.55, 0.65, 0.12), (-0.2, -1.25, 0.6), SEAT, "pcush"), ((0.18, 0.7, 1.15), (-0.55, -1.25, 0.6), SEAT, "pback"),
                        ((0.06, 2.6, 1.0), (-0.9, 0, 0.0), BODYC, "rw0"), ((0.06, 2.6, 0.5), (-0.9, 0, 1.85), BODYC, "rw1"),
                        ((0.2, 0.08, 2.3), (1.2, 1.3, 0.0), BODYC, "ap"), ((0.2, 0.08, 2.3), (1.2, -1.3, 0.0), BODYC, "app"),
                        ((2.2, 0.08, 0.95), (0.15, 1.3, 0.0), BODYC, "dl"), ((2.2, 0.08, 0.32), (0.15, 1.3, 2.0), BODYC, "dt"),
                        ((2.3, 2.7, 0.08), (0.15, 0, 2.3), BODYC, "roof"), ((0.1, 2.6, 0.14), (1.2, 0, 2.2), BODYC, "hdr"),
                        ((0.08, 0.08, 1.0), (0.6, 1.3, 0.95), BODYC, "bp"), ((1.8, 2.6, 1.0), (0.1, 0, -1.0), BODYC, "under")]:
    box(sz, E + V((at[0], at[1], at[2] + Z)), m, bevel=0.03, name="e_" + nm)
torus(0.2, 0.025, E + V((0.55, 0.0, 1.2 + Z)), M("#1b1d22", rough=0.5), rot=(0, 60, 0), name="e_wheel")
spd = board(E + V((0.78, -0.5, 1.3 + Z)), 0.34, 0.16, ["PARK"], yaw=0, bg="#0b1a10", fg="#5ff07a", emit=1.6, depth=0.02, name="e_spd")
spd.rotation_euler = (math.radians(-30), 0, math.radians(-90))

rosaE = Person("rosaE", at=E + V((-0.2, 0.0, Z)), yaw=90, **ROSA)
rosaE.pose(0, "hold2"); rosaE.look(L(10) + 0.2, yaw=-30, pitch=-8, dur=0.3); rosaE.expr(L(10), "happy")
HB = E + V((1.15, -0.62, 1.82 + Z))
pb = board(HB + V((0, 0, -0.2)), 1.4, 0.6, ["ONE SEARCH", "MULTIPLE", "LOAD BOARDS"], yaw=-90, bg="#0b1a3a", fg="#5fb0ff", emit=1.6, depth=0.02, name="e_plug")
vis(pb, [(W("One", 1, L(10)) - 0.1, L(11))])
phE = phone(E + V((0.72, -0.42, 1.5 + Z)), screen="TruLoader", name="e_phone"); phE.rotation_euler = (0, 0, math.radians(-90)); phE.scale = (2.4, 2.4, 2.4)
sun(E + V((0, 0, 40)), energy=3.0, rot=(-34, 8, 230), col=(1.0, 0.9, 0.78), name="e_sun2")

# ============================================================== F: the strapped beam rolling on the highway
F = V((2000, 0, 0))
country(F, seed=23, size=(900, 500))
LF = freeway(F, 2, name="f_fw")
freeway(F + V((0, 16, 0)), 2, name="f_fw2")
VF = 9.0
def fx(t): return F.x - 30 + VF * (t - L(11))
fbF = flatbed(F, name="f_fb")
key(fbF["root"], -1, loc=V((fx(-1), F.y + LF[0], 0))); key(fbF["root"], DUR + 1, loc=V((fx(DUR + 1), F.y + LF[0], 0))); lin(fbF["root"])
for k in range(8):
    ob = pickup(F, yaw=0, col=CARS[k], name=f"f_c{k}", lights_on=False, beams=False)
    mover(ob["root"], -200.0 - k * 40.0, LF[1], VF * 1.4, F)
sun(F + V((0, 0, 40)), energy=3.0, rot=(-34, 8, 220), col=(1.0, 0.9, 0.78), name="f_sun")
light("AREA", F + V((0, -60, 30)), 7000, col=(0.85, 0.9, 1.0), size=100, rot=(50, 0, 0), name="f_fill")

# ============================================================== cameras
BC = V((A.x + (SX[0] + SX[-1]) / 2, 0, DZ + 0.4))     # beam centre
# 0 hook: skim along the bare beam at deck height, then rise
fly(0.0, W("How"), [BC + V((5.5, -1.1, 0.3)), BC + V((3.0, -1.4, 0.5)), BC + V((0.5, -1.9, 0.8))], [BC + V((-2.0, 0, 0.1)), BC + V((-3.0, 0, 0.2)), BC + V((-3.5, 0, 0.3))], lens=[16, 16, 17], ease="glide", energy=0)
fly(W("How"), L(1), [BC + V((-1.5, -9.0, 4.5)), BC + V((0.0, -8.5, 5.5)), BC + V((1.5, -7.5, 6.5))], [BC, BC, BC + V((0, 0, -0.2))], lens=[18, 18, 18], into="cut", energy=0)
# 1 meet Rosa: fly in over the steel stacks
fly(L(1), L(2), [A + V((-16, -24, 9)), A + V((-4, -14, 4.5)), A + V((3.2, -8.0, 2.0))], [A + V((-2, -2, 1.5)), A + V((2.0, -3.0, 1.4)), A + V((2.6, -3.0, 1.35))], lens=[18, 20, 24], into="cut", energy=0)
# 2 nothing blocks it up front: from the cab end, look back along the deck at the gap and the first segment
fly(L(2), L(3), [A + V((3.4, -4.2, 3.2)), A + V((2.2, -4.6, 3.4)), A + V((1.0, -5.2, 3.6))], [A + V((-2.6, 0, DZ + 0.3)), A + V((-4.0, 0, DZ + 0.6)), V((bx0 + 1.5, 0, DZ + 0.9))], lens=[18, 18, 18], into="cut", energy=0)
# 3 add one per ten feet: track along the beam side
fly(L(3), L(4), [V((bx0 + 2.6, -6.6, 3.0)), V((bx0 + 3.8, -6.8, 3.1)), V((bx0 + 4.57, -6.6, 3.2))], [V((bx0 + 3.0, 0, DZ + 1.1)), V((bx0 + 4.2, 0, DZ + 1.2)), V((bx0 + 4.57, 0, DZ + 1.2))], lens=[16, 16, 16], into="cut", energy=0)
# 4 fourteen past the first ten: two more
fly(L(4), L(5), [V((bx0 + 5.0, -7.4, 3.2)), V((bx0 + 5.6, -7.6, 3.2)), V((bx0 + 6.0, -7.2, 3.1))], [V((bx0 + 5.4, 0, DZ + 1.1)), V((bx0 + 5.7, 0, DZ + 1.1)), V((bx0 + 5.9, 0, DZ + 1.0))], lens=[16, 16, 16], into="cut", energy=0)
# 5 four straps, not two: crane up over the load
fly(L(5), L(6), [BC + V((1.0, -7.0, 2.0)), BC + V((0.5, -6.0, 4.5)), BC + V((0.0, -5.0, 6.5))], [BC + V((0, 0, 0.6)), BC + V((0, 0, 1.2)), BC + V((0, 0, 1.6))], lens=[16, 16, 16], into="cut", energy=0)
# 6 the count isn't the whole test: punch on Rosa
fly(L(6), L(7), [A + V((4.4, -6.2, 1.7)), A + V((4.0, -5.8, 1.65)), A + V((3.7, -5.5, 1.6))], [A + V((2.6, -3.0, 1.35)), A + V((2.6, -3.0, 1.35)), A + V((2.6, -3.0, 1.35))], lens=[22, 24, 26], into="cut", energy=0)
# 7 the scale: half the weight
fly(L(7), L(8), [B + V((-14, -20, 6)), B + V((-7, -17, 3.6)), B + V((-3.8, -15.5, 2.8))], [B + V((-5, 0, 2.0)), B + V((-4.0, -3, 1.7)), B + V((-3.8, -3.8, 1.6))], lens=[16, 16, 16], into="cut", energy=0)
# 8 weakest part: hook, ratchet, anchor close-ups on strap 1
HK = A + V((SX[0], -1.32, DZ - 0.05)); WN = A + V((SX[0], 1.5, 1.12)); AN = A + V((SX[0], -1.36, 1.05))
fly(L(8), W("hook"), [HK + V((1.6, -2.6, 0.9)), HK + V((1.2, -2.3, 0.6)), HK + V((0.9, -2.0, 0.4))], [HK + V((0, 0, 0.6)), HK + V((0, 0, 0.5)), HK + V((0, 0, 0.3))], lens=[18, 18, 20], into="cut", energy=0)
fly(W("hook"), W("ratchet"), [HK + V((0.5, -0.9, 0.25)), HK + V((0.35, -0.75, 0.2)), HK + V((0.25, -0.65, 0.15))], [HK, HK, HK], lens=[24, 28, 32], into="cut", energy=0)
fly(W("ratchet"), W("anchor"), [WN + V((0.9, 1.3, 0.35)), WN + V((0.75, 1.15, 0.3)), WN + V((0.6, 1.0, 0.28))], [WN, WN, WN], lens=[20, 22, 24], into="cut", energy=0)
fly(W("anchor"), L(9), [AN + V((-0.9, -1.3, 0.3)), AN + V((-0.75, -1.15, 0.26)), AN + V((-0.6, -1.0, 0.22))], [AN, AN, AN], lens=[20, 22, 24], into="cut", energy=0)
# 9 swaps the hook, ratchets, tugs
fly(L(9), L(10), [R2 + V((2.6, -3.2, 2.0)), R2 + V((1.8, -3.0, 1.8)), R2 + V((1.0, -2.9, 1.7))], [R2 + V((-0.3, 0.6, 1.3)), R2 + V((-0.4, 0.6, 1.25)), R2 + V((-0.5, 0.7, 1.2))], lens=[20, 20, 22], into="cut", energy=0)
# 10 the plug: phone on the dash, then the board
fly(L(10), L(11), [E + V((0.2, -0.95, 1.6 + Z)), E + V((0.1, -0.8, 1.75 + Z)), E + V((-0.65, -0.62, 1.95 + Z))], [E + V((0.72, -0.42, 1.5 + Z)), E + V((0.8, -0.5, 1.6 + Z)), HB + V((0, 0, -0.15))], lens=[18, 16, 13], into="cut", energy=0)
# 11 last line: chase the strapped beam on the highway
fly(L(11), DUR, [V((fx(L(11)) - 18, F.y - 9, 5)), V((fx(L(11) + 1.0) - 12, F.y - 10, 4.2)), V((fx(DUR) - 6, F.y - 11, 3.6))], [V((fx(L(11)) - 6, F.y + LF[0], 2)), V((fx(L(11) + 1.0) - 6, F.y + LF[0], 2)), V((fx(DUR) - 5, F.y + LF[0], 2))], lens=[20, 20, 22], into="cut", energy=0)
