# tl-house: "Six Blocks in Six Hours" (TruLoader, Dec 19) -- the Feb 2021 move of a 139-year-old Victorian through
# San Francisco on giant dollies behind a big rig: the city pulled meters, trimmed trees, took down wires and lights,
# rerouted buses, 15+ agencies signed off, 1 mph, downhill first, crowds, Fulton St by nightfall, ~$400,000, first since 1974.
# Story engine: Results-first hook, Level 0 (no product). Voice: ElevenLabs Jett.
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
WORLD = day_sky(top=(0.22, 0.46, 0.92), horizon=(0.98, 0.84, 0.66), warm=0.25, strength=0.9)
rk.CAM_ENERGY = 24.0; rk.CAM_EASE = "flow"
t = W
FPS = rk.SC.render.fps

# dusk on Fulton St: the sky turns at the hard cut into set F (lights are scoped per set by rk)
def _dusk(at_t):
    nt = WORLD.node_tree; cr = [n for n in nt.nodes if n.type == "VALTORGB"][0]; bg = nt.nodes["Background"]
    f0 = max(0, int(round(at_t * FPS)) - 1); f1 = int(round(at_t * FPS))
    e0, e1 = cr.color_ramp.elements[0], cr.color_ramp.elements[1]
    for el in (e0, e1): el.keyframe_insert("color", frame=f0)
    bg.inputs["Strength"].keyframe_insert("default_value", frame=f0)
    e0.color = (1.0, 0.48, 0.28, 1); e1.color = (0.12, 0.14, 0.36, 1); bg.inputs["Strength"].default_value = 0.75
    for el in (e0, e1): el.keyframe_insert("color", frame=f1)
    bg.inputs["Strength"].keyframe_insert("default_value", frame=f1)
    ad = nt.animation_data
    if ad and ad.action:
        for fc in rk._fcurves(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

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

HOUSE = dict(body="#5e8fa8", trim="#f4efe2", accent="#c8352f", roof="#3a3d44")      # blue Italianate, white trim, red brackets
ROWCOLS = ["#e8d8b0", "#d98c6a", "#9cc3a4", "#f2e6c8", "#c9a7d8", "#f0c86a", "#a9c4e0", "#e6b4a4", "#f4f0e6", "#b8d0a0"]
MOVER = dict(outfit="#e07a2e", hair="#3a2a1e", hat="hardhat", hat_color="#f4f4f0", seed=21, patches=("tag",), tag_text="MOVER", trim="#1d2a44")
OWNER = dict(outfit="#1d2a44", hair="#7a7a7a", hair_style="short", seed=22, patches=("tag",), tag_text="OWNER", trim="#c8352f")
CREW = lambda i: dict(outfit=["#f2c230", "#e07a2e", "#3f5f8a", "#2f8a52"][i % 4], hair=["#3a2a1e", "#7a4a2a", "#1b1410"][i % 3], hat="hardhat",
                      hat_color=["#f4f4f0", "#f2c230", "#e07a2e"][i % 3], seed=30 + i, patches=("tag",), tag_text="CREW")
FOLK = ["#c8352f", "#3f5f8a", "#2f8a52", "#7a4fd0", "#e07a2e", "#f2c230", "#1d2a44", "#d24a7a", "#4aa3a0", "#8a6a52"]
HAIR = ["#3a2a1e", "#7a4a2a", "#1b1410", "#c8a060", "#a86b34", "#5a5a5a"]

def folk(name, at, yaw, i, phone_up=False, live=True, until=None):
    r = random.Random(i * 7 + 3)
    q = Person(name, at=at, yaw=yaw, outfit=FOLK[i % len(FOLK)], hair=HAIR[i % len(HAIR)], hair_style=["short", "bun", "spiky", "short"][i % 4],
               hat=[None, "cap", None, "flatcap", None, "fedora"][i % 6], hat_color=FOLK[(i + 3) % len(FOLK)], seed=100 + i, patches=())
    if phone_up:
        ph = phone(V((0, 0, 0)), screen="REC", col="#c8352f", name=f"{name}_ph"); ph.scale = (1.7, 1.7, 1.7); q.hold("R", ph, offset=(0, -0.06, 0.02))
    if live: q.liven(0, until or DUR, every=1.1 + r.uniform(0, 0.4), seed=i)
    return q

def street(c, length=200, rows=True, lit=0.0, seed=0, x0=-48, x1=48, near_rows=True, gap=None):
    """a San Francisco block: 12 m street along X, sidewalks, row houses on both sides, trees, hills of houses behind"""
    road(c, length=length, width=12.0, name="st_road")
    sidewalk(c + V((0, 8.8, 0)), length, name="st_walkN", curb=-1); sidewalk(c + V((0, -8.8, 0)), length, name="st_walkS", curb=1)
    r = random.Random(seed)
    if rows:
        x = x0
        while x < x1:
            w_ = r.choice([6.0, 6.4, 7.0]); h_ = r.uniform(7.6, 9.4)
            if gap and x + w_ > gap[0] and x < gap[1]: x += w_; continue
            row_house(c + V((x + w_ / 2, 10.4, 0)), w=w_, h=h_, col=r.choice(ROWCOLS), yaw=0, name="st_rowN", lit=lit, seed=r.randint(0, 999))
            if near_rows: row_house(c + V((x + w_ / 2, -10.4, 0)), w=w_, h=h_, col=r.choice(ROWCOLS), yaw=180, name="st_rowS", lit=lit, seed=r.randint(0, 999))
            x += w_
    for k in range(6):          # the hill behind: stepped rows of houses climbing away (cheap blocks)
        for j in range(22):
            hx = -110 + j * 10 + r.uniform(-1.5, 1.5); hy = 26 + k * 14; hz = k * 5.5
            if gap and k == 0 and gap[0] - 5 < hx < gap[1] + 5: continue
            box((9.0, 10.0, r.uniform(6, 9)), c + V((hx, hy, hz)), M(r.choice(ROWCOLS), rough=0.7), bevel=0.05, name="st_hill")
            prism(9.4, 10.4, 2.0, c + V((hx, hy, hz + 7.5)), M(r.choice(["#3a3d44", "#8a4a3a", "#5a4a44"]), rough=0.7), name="st_hillroof") if r.random() < 0.4 else None
        box((240, 14, k * 5.5 + 0.1), c + V((0, 26 + k * 14, 0)), M("#7d8a6a", rough=0.9), bevel=0.0, name="st_hillground")
    for x in range(-44, 48, 11):
        for sy in (1,): tree(c + V((x + 3, sy * 7.6, 0.16)), h=5.2, seed=x + sy * 31 + seed, col="#3f6a34")
    ground(c, (700, 500), M("#8f8b82", rough=0.8), name="st_ground")

# ============================================================== A: Franklin Street, morning (the rig, the crowd, the clock, the radar sign)
A = V((0, 0, 0))
street(A, seed=1, near_rows=False)
XR = lambda tt: -14 + 0.45 * tt                       # the rig crawls east at ~1 mph
vicA = victorian(A, porch=False, name="vicA", **HOUSE)
rigA = house_rig(A + V((XR(0), 0, 0)), cab="#f2c230", house=vicA, name="rigA")
key(rigA["root"], -1, loc=A + V((XR(-1), 0, 0))); key(rigA["root"], DUR + 1, loc=A + V((XR(DUR + 1), 0, 0))); lin(rigA["root"])
HX = lambda tt: XR(tt) - 8.8                          # house centre x
cop = police_car(A + V((XR(0) + 30, 0.5, 0)), name="copA")
key(cop["root"], -1, loc=A + V((XR(-1) + 30, 0.5, 0))); key(cop["root"], DUR + 1, loc=A + V((XR(DUR + 1) + 30, 0.5, 0))); lin(cop["root"])
board(A + V((6.0, -7.9, 0.16)), 1.9, 0.42, ["FRANKLIN ST"], bg="#1f6a3a", fg="#ffffff", post=2.6, name="a_streetsign")
# street clock (hands race through six hours during the hook)
CLK = V((-3.0, -8.0, 0.16))          # the face points +X (toward the oncoming hook camera)
cyl(0.14, 3.6, A + CLK, M("#1d2a44", rough=0.4, metal=0.5), seg=16, name="a_clkpole")
cyl(0.62, 0.22, A + CLK + V((-0.1, 0, 4.2)), M("#1d2a44", rough=0.4, metal=0.5), rot=(0, 90, 0), seg=40, name="a_clkcase")
cyl(0.54, 0.04, A + CLK + V((0.13, 0, 4.2)), emit_mat("a_clkface", (1.0, 0.97, 0.9), 1.2), rot=(0, 90, 0), seg=40, name="a_clkface")
for k in range(12):
    a_ = math.radians(k * 30)
    box((0.02, 0.05, 0.12 if k % 3 == 0 else 0.07), A + CLK + V((0.18, math.sin(a_) * 0.44, 4.2 + math.cos(a_) * 0.44)), M("#1b1d22"), bevel=0.0, rot=(-k * 30, 0, 0), name="a_clktick", origin="center")
for nm, ln, wd, turns in (("a_clkmin", 0.42, 0.035, 6.0), ("a_clkhr", 0.28, 0.05, 0.5)):
    piv = rk._link(bpy.data.objects.new(nm + "_piv", None)); piv.location = A + CLK + V((0.2, 0, 4.2)); piv.rotation_mode = "XYZ"
    h_ = box((0.015, wd, ln), V((0, 0, 0)), M("#c8352f" if nm.endswith("min") else "#1b1d22", rough=0.4), bevel=0.0, name=nm); h_.parent = piv; h_.location = (0, 0, 0)
    a0 = -60 if nm.endswith("hr") else 0
    key(piv, -1, rot=(a0, 0, 0)); key(piv, 0.0, rot=(a0, 0, 0)); key(piv, L(1), rot=(a0 - 360 * turns if nm.endswith("min") else a0 - 180, 0, 0)); lin(piv)
board(A + V((-2.95, -8.0, 4.95)), 1.2, 0.3, ["6 HOURS"], yaw=90, bg="#f4f2ec", fg="#c8352f", depth=0.02, name="a_clklabel")
# radar speed sign facing the rig (it reads 1)
board(A + V((17.0, -7.4, 0.16)), 1.3, 1.1, ["1"], yaw=-90, bg="#0d0f14", fg="#f2c230", emit=2.4, post=2.3, size=0.85, name="a_radar")
board(A + V((17.0, -7.4, 2.0)), 1.3, 0.32, ["YOUR SPEED"], yaw=-90, bg="#0d0f14", fg="#ffffff", emit=1.2, depth=0.03, name="a_radartop")
board(A + V((17.0, -7.4, 3.65)), 1.0, 0.5, ["MPH"], yaw=-90, bg="#f4f2ec", fg="#111111", depth=0.02, name="a_radarmph")
for k in range(8): cone(A + V((-40 + k * 10, -6.6, 0.0)), name="a_cone")
# the crowd: far sidewalk (faces the street), near sidewalk behind and ahead of the rig, phones up on "phones"
crowdA = []
spots = [(x, 8.7, 0) for x in (-37, -35.2, -33.4, -31.4, -29.6, -27.8, -25.9, -24.1, -22.2, -20.4, -18.5, 2, 5.5, 9, 12.5, 20, 23.5, 27)] + [(x, -9.0, 180) for x in (-36, -32.5, -29, 24, 27.5, 31, 34.5)]
for i, (x, y, yw) in enumerate(spots):
    q = folk(f"a_f{i}", A + V((x, y, 0.16)), yw + random.Random(i).uniform(-25, 25), i, phone_up=True, until=L(9) - 0.4)
    q.hand_to(L(9) + 0.05 * (i % 5), "R", V((-0.16, -0.42, 1.38))); q.expr(L(9), ["happy", "shocked", "grin", "laugh"][i % 4]); crowdA.append(q)
# the guy walking his dog (passes the cab at walking pace on "guy")
walker = Person("a_walker", at=A + V((XR(W("guy")) + 1.0, -8.6, 0.16)), yaw=90, outfit="#2f8a52", hair="#c8a060", hair_style="short", hat="cap", hat_color="#1d2a44", seed=55, patches=())
walker.hide(-1); walker.show(W("guy") - 1.2)
WK0, WK1 = W("guy") - 1.2, L(8) + 0.6
walker.walk(WK0, WK1, A + V((XR(W("guy")) + 1.0 + 1.6 * (WK1 - WK0), -8.6, 0.16)), hz=1.9)
walker.expr(W("guy"), "smug"); walker.look(W("pass"), yaw=-50, pitch=0)
pup, legs = dog(A + V((0, 0, 0)), name="a_dog")
WPOS = lambda tt: V(walker.pos.at(tt))
key(pup, -1, loc=WPOS(WK0) + V((1.0, 0.6, 0)))
for j in range(int((WK1 - WK0) / 0.1) + 2):
    tt = WK0 + j * 0.1; key(pup, tt, loc=WPOS(tt) + V((1.0, 0.6, 0)))
lin(pup)
vis(pup, [(W("guy") - 1.2, DUR + 1)])
for k, lg in enumerate(legs):
    for j in range(int(DUR * 4)):
        tt = j * 0.25; key(lg, tt, rot=(0, (10 if (j + k) % 2 else -10), 0))
sun(A + V((0, 0, 40)), energy=3.6, rot=(-38, 12, 125), col=(1.0, 0.9, 0.75), name="a_sun")
light("AREA", A + V((0, -40, 25)), 14000, col=(0.9, 0.9, 1.0), size=80, rot=(50, 0, 0), name="a_fill")

# ============================================================== B: 807 Franklin, the old lot (owner, apartments, no demolition, jacks + dollies)
B = V((1000, 0, 0))
road(B + V((0, -8, 0)), length=200, width=12.0, name="b_road")
sidewalk(B + V((0, -0.6, 0)), 200, name="b_walk", curb=-1)
ground(B, (500, 400), M("#8f8b82", rough=0.8), name="b_ground")
HB = B + V((0, 7.0, 0.7))
vicB = victorian(HB, porch=False, name="vicB", lit=0.0, **HOUSE)
key(vicB, -1, loc=HB); key(vicB, W("moved") - 0.1, loc=HB); key(vicB, W("moved") + 1.4, loc=HB + V((0, 0, 1.5)))
box((8.0, 10.4, 0.7), HB + V((0, 0, -0.7)), M("#8d8a83", rough=0.85), bevel=0.02, name="b_found")         # foundation stays
for k in range(3): box((1.6, 0.4, 0.23), HB + V((2.0, -5.2 - k * 0.4, -0.25 - k * 0.23)), M("#f4efe2", rough=0.5), bevel=0.01, name="b_step")
for (jx, jy) in ((-3.2, -4.2), (3.2, -4.2), (-3.2, 4.2), (3.2, 4.2)):         # jacks + timber cribbing under the corners
    j_ = cyl(0.22, 0.1, HB + V((jx, jy, 0.0)), M("#f2c230", rough=0.4, metal=0.3), seg=16, name="b_jack")
    key(j_, -1, scale=(1, 1, 1)); key(j_, W("moved") - 0.1, scale=(1, 1, 1)); key(j_, W("moved") + 1.4, scale=(1, 1, 15))
    for k in range(4): box((1.4, 0.3, 0.3), HB + V((jx + (0.9 if jx > 0 else -0.9), jy, k * 0.3)), M("#8a6440", rough=0.8), bevel=0.01, rot=(0, 0, 90 * (k % 2)), name="b_crib")
for k, (x0_, x1_) in enumerate(((-14.0, -2.0), (14.0, 2.0))):               # giant dollies roll in under the lifted house
    dl = group(f"b_dolly{k}", [box((3.0, 5.2, 0.4), V((0, 0, 0.35)), M("#f2c230", rough=0.4, metal=0.3), bevel=0.03, name="b_dollyb")]
               + [w for ax in (-0.9, 0.9) for sy in (-2.2, -1.3, 1.3, 2.2) for w in wheel(V((ax, sy, 0.38)), r=0.38, w=0.3, name="b_dw")], at=V((0, 0, 0)))
    p0 = HB + V((x0_, 0, -0.7)); p1 = HB + V((x1_, 0, -0.7))
    key(dl, -1, loc=p0); key(dl, W("loaded") - 0.2, loc=p0); key(dl, W("dollies") + 0.4, loc=p1)
board(B + V((-3.6, 0.6, 0.16)), 2.2, 0.9, ["807 FRANKLIN ST", "139 YEARS"], bg="#f4f2ec", fg="#1d2a44", post=1.0, name="b_plaque")
easel = board(B + V((-8.5, 0.3, 0.16)), 2.6, 1.8, ["APARTMENTS", "COMING"], bg="#1769ff", fg="#ffffff", post=0.9, yaw=20, name="b_apts")
demo = board(B + V((7.6, 0.0, 0.16)), 2.6, 0.9, ["DEMOLITION"], bg="#f2c230", fg="#111111", post=1.2, yaw=-20, name="b_demo")
for k, a_ in enumerate((40, -40)):
    xb = box((3.0, 0.08, 0.18), B + V((7.6, -0.25, 1.85)), M("#e02a1f", rough=0.4, emit=0.6), bevel=0.01, rot=(0, a_, -20), name=f"b_x{k}", origin="center")
    key(xb, -1, scale=(0.01, 1, 1)); key(xb, W("tearing") - 0.05 + k * 0.12, scale=(0.01, 1, 1)); key(xb, W("tearing") + 0.2 + k * 0.12, scale=(1, 1, 1))
own = Person("owner", at=B + V((-6.2, -1.6, 0.16)), yaw=-20, **OWNER)
own.pose(0, "hips", dur=0.01); own.expr(0, "smug"); own.pose(W("apartments") - 0.1, "point", side=-1); own.look(W("apartments"), yaw=40)
own.expr(W("tearing"), "angry"); own.pose(W("tearing"), "shrug"); own.expr(W("moved"), "grin"); own.pose(W("moved"), "point"); own.look(W("moved"), yaw=-30, pitch=10)
own.say(L(3), L(4) - 0.1)
crewB = []
for i, (x, y, yw) in enumerate(((-1.0, -2.2, 30), (5.0, -0.8, -30), (-10.0, 3.0, 60), (10.5, 3.5, -70), (0.8, -2.6, 0))):
    q = Person(f"b_crew{i}", at=B + V((x, y, 0.16)), yaw=yw, **CREW(i)); q.liven(0, DUR, every=1.1); crewB.append(q)
crewB[0].pose(W("Crews"), "point"); crewB[1].pose(W("Crews"), "wave"); crewB[4].pose(W("dollies"), "raise"); crewB[4].expr(W("dollies"), "laugh")
for k in range(4): cone(B + V((-12 + k * 8, -6.4, 0.0)), name="b_cone")
row_house(B + V((-11.0, 2.4, 0)), w=6.4, h=8.6, col="#d98c6a", name="b_rowL", seed=4)
box((10, 10, 6.5), B + V((12.5, 7.4, 0)), M("#cdbf9f", rough=0.7), bevel=0.05, name="b_mortuary")
for k in range(4): cyl(0.22, 4.6, B + V((8.8 + k * 2.4, 2.2, 0)), M("#f4efe2", rough=0.5), seg=16, name="b_col")
box((10.6, 1.2, 0.6), B + V((12.5, 2.4, 4.6)), M("#f4efe2", rough=0.5), bevel=0.03, name="b_entab")
for x in (-20, 20): tree(B + V((x, -0.8, 0.16)), h=5.4, seed=x + 7, col="#3f6a34")
sun(B + V((0, 0, 40)), energy=3.4, rot=(-40, 10, 140), col=(1.0, 0.92, 0.8), name="b_sun")
light("AREA", B + V((0, -30, 20)), 9000, col=(0.9, 0.9, 1.0), size=50, rot=(55, 0, 0), name="b_fill")

# ============================================================== C: the city makes room (meters out, a limb cut, wires + a light down, bus detour)
C = V((0, 1000, 0))
street(C, seed=3, near_rows=False, gap=(27, 41))
road(C + V((34, 40, 0)), length=80, width=12.0, axis="y", name="c_cross")
meters = []
for k in range(8):
    mt = parking_meter(C + V((-16 + k * 4.2, -7.5, 0.16)), col=["#3a3d44", "#2f5d8a"][k % 2], name=f"c_meter{k}")
    p0 = C + V((-16 + k * 4.2, -7.5, 0.16)); ta = W("ripped") - 0.3 + k * 0.09
    key(mt, -1, loc=p0, rot=(0, 0, 0)); key(mt, ta, loc=p0, rot=(0, 0, 0)); key(mt, ta + 0.25, loc=p0 + V((0, -0.4, 0.9)), rot=(0, 0, 0))
    key(mt, ta + 0.7, loc=p0 + V((0.3, -1.4, 0.0)), rot=(75, 0, 20)); meters.append(mt)
bk = bucket_truck(C + V((2.0, -3.6, 0)), col="#f4f2ec", boom=(8, 46), t_boom=(W("Tree") - 0.6, W("cut")), name="c_bucket")
tree(C + V((8.6, -8.6, 0.16)), h=7.0, seed=12, col="#3f6a34")
limb = group("c_limb", [cyl(0.12, 3.2, V((0, 0, 0)), M("#3b2a1e", rough=0.9), rot=(0, 90, 0), seg=10, name="c_limbw"),
                        ball(1.0, V((2.6, 0, 0.2)), M("#3f6a34", rough=0.85), scale=(1.2, 1, 0.8), name="c_limbl"),
                        ball(0.8, V((1.6, 0.3, 0.5)), M("#3f6a34", rough=0.85), name="c_limbl2")], at=V((0, 0, 0)))
lp0 = C + V((8.6, -8.2, 5.6))
key(limb, -1, loc=lp0, rot=(0, -10, 90)); key(limb, W("cut") + 0.15, loc=lp0, rot=(0, -10, 90)); key(limb, W("cut") + 0.75, loc=C + V((9.2, -6.6, 0.3)), rot=(0, 20, 120))
for sy in (-1, 1): utility_pole(C + V((14.0, sy * 7.8, 0.16)), h=9)
wire_objs = []
for k in range(3):
    w_ = wires(C + V((14.0, -7.8, 8.5 - k * 0.4)), C + V((14.0, 7.8, 8.5 - k * 0.4)), sag=0.5, n=1, name=f"c_wire{k}")
    wire_objs += w_ if isinstance(w_, list) else [w_]
wg = group("c_wires", wire_objs, at=C + V((14, 0, 8)))
key(wg, -1, loc=C + V((14, 0, 8))); key(wg, W("Power") + 0.1, loc=C + V((14, 0, 8))); key(wg, W("Power") + 0.8, loc=C + V((14, 0, 0.4)))
vis(wg, [(-1, W("Power") + 0.85)])
lampC = street_lamp(C + V((20.0, -7.9, 0.16)), h=7.2, yaw=90, name="c_lamp")
key(lampC, -1, rot=(0, 0, 90)); key(lampC, W("lights") - 0.2, rot=(0, 0, 90)); key(lampC, W("lights") + 0.6, rot=(78, 0, 90))
board(C + V((29.5, -7.6, 0.16)), 1.6, 0.6, ["DETOUR"], bg="#ff7a12", fg="#111111", post=1.4, name="c_detour")
bus = city_bus(C + V((6, 2.6, 0)), col="#c8352f", sign="DETOUR", name="c_bus")
b0 = W("buses") - 1.4; b1 = L(6) + 0.2
key(bus, -1, loc=C + V((6, 2.6, 0)), rot=(0, 0, 0)); key(bus, b0, loc=C + V((6, 2.6, 0)), rot=(0, 0, 0))
key(bus, b0 + (b1 - b0) * 0.55, loc=C + V((22, 2.6, 0)), rot=(0, 0, 0)); key(bus, b1, loc=C + V((32.5, 11.0, 0)), rot=(0, 0, 90))
key(bus, b1 + 2, loc=C + V((32.5, 20, 0)), rot=(0, 0, 90))
vis(bus, [(b0 - 0.01, b1 + 2)])
crewC = []
for i, (x, y, yw) in enumerate(((-14, -9.2, 10), (-4, -9.2, -20), (6.0, -6.2, 200), (18.0, -9.4, 30), (26.5, -9.8, 160), (-24, 8.6, 0), (12, 8.6, 0))):
    q = Person(f"c_crew{i}", at=C + V((x, y, 0.16)), yaw=yw, **CREW(i + 2)); q.liven(0, DUR, every=1.1); crewC.append(q)
crewC[0].pose(W("ripped") - 0.2, "fist"); crewC[0].expr(W("ripped"), "grin"); crewC[1].pose(W("ripped"), "point")
crewC[2].pose(W("Tree"), "point"); crewC[2].look(W("Tree"), pitch=30); crewC[2].expr(W("cut"), "shocked")
crewC[3].pose(W("lights"), "facepalm"); crewC[4].pose(W("buses"), "wave"); crewC[4].expr(W("detour"), "laugh")
sun(C + V((0, 0, 40)), energy=3.5, rot=(-42, 10, 120), col=(1.0, 0.92, 0.8), name="c_sun")
light("AREA", C + V((0, -40, 25)), 12000, col=(0.9, 0.9, 1.0), size=80, rot=(50, 0, 0), name="c_fill")

# ============================================================== D: the permit counter (15+ agencies, stamps, a growing stack)
D = V((1000, 1000, 0))
for i in range(12):
    for j in range(8): box((1.0, 1.0, 0.02), D + V((-6 + i * 1.0, -4 + j * 1.0, -0.02)), M("#e9e4d8" if (i + j) % 2 else "#cfc8b8", rough=0.45), bevel=0.0, name="d_tile")
box((14, 0.25, 5.2), D + V((0, 4.2, 0)), M("#e6dcc4", rough=0.7), bevel=0.0, name="d_wall")
box((14, 0.3, 1.1), D + V((0, 4.0, 0)), M("#6b4a32", rough=0.5), bevel=0.02, name="d_wainscot")
for sx in (-1, 1): box((0.25, 9, 5.2), D + V((sx * 7, 0, 0)), M("#e6dcc4", rough=0.7), bevel=0.0, name="d_side")
box((9.0, 1.0, 0.8), D + V((0, 0.6, 0)), M("#6b4a32", rough=0.45), bevel=0.03, name="d_counter")
box((9.2, 1.2, 0.08), D + V((0, 0.6, 0.8)), M("#2a2c31", rough=0.3, spec=0.6), bevel=0.01, name="d_countertop")
AG = ["PLANNING", "PUBLIC WORKS", "TRANSIT", "POLICE", "FIRE", "BUILDING", "STREETS", "TREES", "PARKING", "LIGHTING", "HISTORIC", "TRAFFIC",
      "UTILITIES", "ENGINEERING", "PERMITS", "SIGNALS"]
for k, nm in enumerate(AG):
    c_, r_ = k % 4, k // 4
    pl = board(D + V((-4.6 + c_ * 3.07, 4.0, 1.5 + (3 - r_) * 0.78)), 2.7, 0.56, [nm], bg=["#1d2a44", "#2f5d8a"][k % 2], fg="#ffffff", emit=0.3, depth=0.03, name=f"d_ag{k}")
    tk = L(6) + 0.1 + k * (W("agencies") - L(6)) / 16.0
    key(pl, -1, scale=(0.01, 0.01, 0.01)); key(pl, tk, scale=(0.01, 0.01, 0.01)); key(pl, tk + 0.18, scale=(1, 1, 1))
board(D + V((0, 4.0, 4.65)), 5.6, 0.62, ["15+ CITY AGENCIES"], bg="#c8352f", fg="#ffffff", emit=0.6, depth=0.03, name="d_title")
stack = paper_stack(D + V((0.6, 0.35, 0.88)), n=1, name="d_stack")
st = stack[0]; key(st, -1, scale=(1, 1, 1)); key(st, L(6), scale=(1, 1, 1)); key(st, W("agencies") + 0.4, scale=(1, 1, 60))
clerks = []
for i, x in enumerate((-3.0, 0.0, 3.0)):
    q = Person(f"d_clerk{i}", at=D + V((x, 1.7, 0)), yaw=(i - 1) * 15, outfit=["#3f5f8a", "#7a4fd0", "#2f8a52"][i], hair=HAIR[i], hair_style=["bun", "short", "spiky"][i],
               seed=70 + i, patches=("tag",), tag_text="CITY")
    smp = group(f"d_stamp{i}", [cyl(0.06, 0.08, V((0, 0, 0)), M("#c8352f", rough=0.4), seg=16, name="d_stampb"), cyl(0.025, 0.12, V((0, 0, 0.08)), M("#3a2a1e", rough=0.6), seg=10, name="d_stamph"),
                                ball(0.04, V((0, 0, 0.21)), M("#3a2a1e", rough=0.6), name="d_stampk")], at=V((0, 0, 0)))
    q.hold("R", smp, offset=(0, -0.04, -0.06))
    for j in range(6):
        ts = L(6) + 0.15 + i * 0.17 + j * 0.5
        if ts < L(7) - 0.2: q.pose(ts, "press", dur=0.12); q.pose(ts + 0.2, "hold", dur=0.12)
    q.expr(L(6), ["determined", "smug", "grin"][i]); clerks.append(q)
    for j in range(4):
        mk = stamp_mark(D + V((x - 0.25 + j * 0.16, 0.25, 0.885)), "APPROVED", yaw=180 + (j - 1.5) * 8, name=f"d_mk{i}{j}")
        tm_ = L(6) + 0.3 + i * 0.17 + j * 0.5
        key(mk, -1, scale=(0.01, 0.01, 0.01)); key(mk, tm_, scale=(0.01, 0.01, 0.01)); key(mk, tm_ + 0.06, scale=(1, 1, 1))
movD = Person("moverD", at=D + V((0.9, -0.7, 0)), yaw=-80, **MOVER)
movD.pose(0, "hold2", dur=0.01); movD.expr(L(6), "worried"); movD.look(W("agencies"), yaw=30, pitch=12); movD.expr(W("agencies"), "shocked"); movD.pose(W("agencies") + 0.2, "facepalm")
for k in range(2): folk(f"d_wait{k}", D + V((-4.5 + k * 1.3, -2.6, 0)), 160 + k * 40, 40 + k)
light("AREA", D + V((0, 0, 4.9)), 900, col=(1.0, 0.96, 0.88), size=10, name="d_ceiling")
light("AREA", D + V((0, -8, 3)), 900, col=(0.85, 0.9, 1.0), size=6, rot=(80, 0, 0), name="d_front")
light("SUN", D + V((0, 0, 20)), 0.6, col=(1.0, 0.95, 0.9), size=3, rot=(-50, 0, 30), name="d_sun")

# ============================================================== E: the first stretch, downhill (rig and house pitched on the grade, crew walking it down)
E = V((2000, 0, 0))
SL = 7.0; TS = math.tan(math.radians(SL))
ez = lambda x: -TS * x
slope = []
slope += road(E, length=160, width=12.0, name="e_road")
slope += sidewalk(E + V((0, 8.8, 0)), 160, name="e_walkN", curb=-1) + sidewalk(E + V((0, -8.8, 0)), 160, name="e_walkS", curb=1)
slope.append(box((160, 60, 0.05), E + V((0, 0, -0.07)), M("#8f8b82", rough=0.8), bevel=0.0, name="e_ground"))
sg = group("e_slope", slope, at=E); sg.rotation_euler.y = math.radians(SL)
r_ = random.Random(9); x = -60
while x < 60:
    w_ = r_.choice([6.0, 6.4, 7.0])
    for sy, yw in ((10.4, 0),):
        xc = x + w_ / 2
        row_house(E + V((xc, sy, ez(xc) - 1.2)), w=w_, h=r_.uniform(8.2, 9.6), col=r_.choice(ROWCOLS), yaw=yw, name="e_row", seed=r_.randint(0, 999))
    x += w_
water(E + V((0, 300, -45)), (1200, 400), name="e_bay")          # the bay far down the hill
for k in range(8):
    box((30, 40, r_.uniform(4, 12)), E + V((140 + k * 34, r_.uniform(-60, 60), ez(140 + k * 34) - 4)), M(r_.choice(ROWCOLS), rough=0.7), bevel=0.1, name="e_far")
EX = lambda tt: -10 + 0.45 * (tt - L(8))
vicE = victorian(E, porch=False, name="vicE", **HOUSE)
rigE = house_rig(E + V((EX(L(8)), 0, ez(EX(L(8))))), cab="#f2c230", house=vicE, name="rigE")
for tt in (-1, DUR + 1):
    key(rigE["root"], tt, loc=E + V((EX(tt), 0, ez(EX(tt)) + 0.02)), rot=(0, SL, 0))
lin(rigE["root"])
board(E + V((-4.0, -7.6, ez(-4.0) + 0.16)), 1.4, 1.4, ["STEEP", "GRADE"], bg="#f2c230", fg="#111111", post=1.6, yaw=0, name="e_grade")
movE = Person("moverE", at=E + V((10.0, -8.4, ez(10.0) + 0.16)), yaw=-60, **MOVER)
movE.pose(0, "hold2", dur=0.01); movE.expr(L(8), "worried"); movE.pose(W("downhill"), "shrug"); movE.say(W("mover"), L(9) - 0.2)
movE.pose(W("hard") - 0.1, "raise"); movE.expr(W("hard"), "stare")
for i, y in enumerate((-6.6, 6.6, -6.6)):
    x0_ = EX(L(8)) - 4 - i * 6; x1_ = EX(L(9)) - 4 - i * 6
    q = Person(f"e_crew{i}", at=E + V((x0_, y, ez(x0_) + 0.1)), yaw=90, **CREW(i + 5))
    q.walk(L(8) - 0.5, L(9) + 1, E + V((x1_, y, ez(x1_) + 0.1)), hz=1.0); q.pose(L(8), "shrug" if i else "raise")
    q.expr(W("downhill"), "worried")
for i in range(5):
    xx = -30 + i * 9
    folk(f"e_f{i}", E + V((xx, 8.4, ez(xx) + 0.16)), r_.uniform(-25, 25), 60 + i, phone_up=(i % 2 == 0))
sun(E + V((0, 0, 40)), energy=3.6, rot=(-35, 8, 115), col=(1.0, 0.9, 0.75), name="e_sun")
light("AREA", E + V((0, -40, 25)), 12000, col=(0.9, 0.9, 1.0), size=80, rot=(50, 0, 0), name="e_fill")

# ============================================================== F: Fulton Street at nightfall (parked at the new address, lamps on, $400,000, 1974)
F = V((2000, 1000, 0))
street(F, seed=5, lit=2.2, near_rows=False)
vicF = victorian(F, porch=False, name="vicF", lit=2.5, **HOUSE)
rigF = house_rig(F + V((8.8, 0, 0)), cab="#f2c230", house=vicF, name="rigF")
board(F + V((-12.0, -7.9, 0.16)), 1.9, 0.42, ["FULTON ST"], bg="#1f6a3a", fg="#ffffff", post=2.6, name="f_streetsign")
money = board(F + V((6.0, -7.7, 0.16)), 3.0, 1.0, ["$400,000"], bg="#0d0f14", fg="#5ff07a", emit=2.0, post=1.5, name="f_money")
key(money, -1, scale=(0.01, 0.01, 0.01)); key(money, W("four") - 0.15, scale=(0.01, 0.01, 0.01)); key(money, W("four") + 0.2, scale=(1, 1, 1))
since = board(F + V((-5.0, -7.7, 0.16)), 3.2, 1.1, ["FIRST SINCE", "1974"], bg="#f2c230", fg="#111111", emit=0.4, post=1.5, name="f_1974")
key(since, -1, scale=(0.01, 0.01, 0.01)); key(since, W("1974") - 0.45, scale=(0.01, 0.01, 0.01)); key(since, W("1974") - 0.1, scale=(1, 1, 1))
for k, x in enumerate((-30, -16, -2, 12, 26)):
    for sy, yw in ((-7.9, 90), (7.9, -90)):
        street_lamp(F + V((x, sy, 0.16)), h=7.2, yaw=yw, lit=True, name=f"f_lamp{k}")
        light("POINT", F + V((x, sy + (2.2 if sy < 0 else -2.2), 6.6)), 900, col=(1.0, 0.78, 0.5), size=0.4, name=f"f_lampL{k}")
crowdF = []
for i, x in enumerate((-22, -18.5, -15, -9, 14, 17.5, 21, 24.5, -24, -19, 16, 21.5)):
    far = i >= 8
    q = folk(f"f_f{i}", F + V((x, 8.7 if far else -9.0, 0.16)), (0 if far else 180) + random.Random(i + 50).uniform(-35, 35), 80 + i, phone_up=(i % 2 == 1), until=W("Fulton") - 0.3)
    (q.hand_to(W("Fulton") + 0.05 * i, "R", V((-0.16, -0.42, 1.38))) if i % 2 == 1 else q.pose(W("Fulton") + 0.05 * i, ["raise", "wave", "fist", "raise"][i % 4], side=-1)); q.expr(W("Fulton"), ["laugh", "happy", "grin", "shocked"][i % 4]); crowdF.append(q)
movF = Person("moverF", at=F + V((3.2, -6.4, 0)), yaw=-30, **MOVER)
movF.pose(L(10), "hips", dur=0.2); movF.expr(L(10), "happy"); movF.pose(W("four"), "shrug"); movF.expr(W("four"), "shocked"); movF.pose(W("1974"), "raise"); movF.expr(W("1974"), "laugh")
ownF = Person("ownerF", at=F + V((4.4, -6.7, 0)), yaw=-10, **OWNER)
ownF.pose(L(10), "wave"); ownF.expr(L(10), "grin"); ownF.expr(W("four"), "worried"); ownF.pose(W("four") + 0.1, "facepalm"); ownF.expr(W("1974"), "smug")
sun(F + V((0, 0, 40)), energy=1.3, rot=(-8, 0, 100), col=(1.0, 0.55, 0.3), name="f_sun")
light("AREA", F + V((0, -40, 25)), 7000, col=(0.45, 0.5, 1.0), size=80, rot=(50, 0, 0), name="f_fill")
_dusk(L(10))

# ============================================================== cameras (fly / orbit: fewer, longer, always moving)
HAt = lambda tt: A + V((HX(tt), 0, 6.0))            # the moving house in set A
# 1 hook: the house is already on the truck, rolling past the racing street clock
fly(0.0, L(1), [A + V((3.5, -7.4, 2.4)), A + V((1.5, -6.6, 3.0)), A + V((-0.5, -6.0, 3.6))],
    [A + V((-14.0, -1.0, 4.2)), A + V((-16.0, -0.5, 4.6)), HAt(2.2) + V((3, 0, 0))], lens=[18, 18, 18], ease="snap")
# 2 a big orbit around the rig, rising to show the hill of houses behind it
orbit(L(1), L(2), A + V((HX(4.3) + 3, 0, 0)), 24, -40, 30, h0=4.0, h1=15.0, look_z=5.5, lens=18, r1=30, into="cut")
# 3 the old lot: fly up the walk to the plaque and the house
fly(L(2), L(3), [B + V((-8.0, -9.0, 1.8)), B + V((-5.2, -5.0, 2.0)), B + V((-2.8, -3.2, 2.6))], [B + V((-3.6, 0.6, 1.4)), B + V((-2.0, 3.0, 2.6)), B + V((0, 7.0, 4.6))], lens=[24, 22, 20], into="cut")
# 4 the owner and his apartments board
orbit(L(3), W("So"), B + V((-7.0, -0.6, 0)), 6.0, -35, 5, h0=1.9, h1=1.8, look_z=1.5, lens=20, r1=5.2, into="cut")
# 5 the demolition sign gets crossed out, then the house lifts: pull back wide
fly(W("So"), L(4), [B + V((5.6, -5.4, 1.9)), B + V((5.2, -6.4, 2.1)), B + V((1.0, -11.0, 3.0)), B + V((0.0, -16.0, 4.2))], [B + V((7.6, 0.0, 1.8)), B + V((7.4, 0.2, 1.9)), B + V((2.0, 4.0, 3.0)), B + V((0, 7.0, 4.4))], lens=[22, 22, 20, 20])
# 6 low between the jacks as the dollies roll in
fly(L(4), W("Then"), [B + V((10.0, -5.0, 1.0)), B + V((7.0, -4.2, 0.9)), B + V((4.0, -4.0, 1.0))], [B + V((6.0, 7.0, 0.6)), B + V((2.5, 7.0, 0.6)), B + V((-1.0, 7.0, 0.8))], lens=[18, 18, 18], into="cut")
# 7 crane up over the lifted house: "the city had to make room"
fly(W("Then"), L(5), [B + V((2.0, -6.0, 2.0)), B + V((1.0, -10.0, 9.0)), B + V((0.0, -12.0, 15.0))], [B + V((0, 7.0, 3.0)), B + V((0, 7.0, 4.0)), B + V((0, 0.0, 2.0))], lens=[20, 20, 18])
# 8 down the curb as the meters come out
fly(L(5), W("Tree"), [C + V((-18.0, -9.8, 1.2)), C + V((-12.0, -9.9, 1.3)), C + V((-6.0, -9.8, 1.6))], [C + V((-13.0, -7.4, 0.9)), C + V((-7.0, -7.4, 0.9)), C + V((0.0, -7.0, 1.2))], lens=22, into="cut")
# 9 up with the bucket to the limb
orbit(W("Tree"), W("Power"), C + V((7.0, -6.6, 0)), 11.0, -25, 15, h0=2.4, h1=6.5, look_z=4.6, lens=20, r1=10.0)
# 10 the wires drop and the street light folds down
fly(W("Power"), W("and", 1, W("came")), [C + V((4.0, -12.0, 2.5)), C + V((9.0, -13.0, 3.0)), C + V((13.0, -14.0, 3.0))], [C + V((14.0, 0.0, 6.0)), C + V((18.0, -5.0, 4.0)), C + V((21.0, -7.0, 2.0))], lens=[18, 18, 20])
# 11 the bus swings onto the detour
fly(W("and", 1, W("came")), L(6), [C + V((20.0, -11.0, 2.4)), C + V((24.0, -9.0, 3.2)), C + V((22.0, -5.0, 4.6))], [C + V((14.0, 2.6, 2.0)), C + V((26.0, 6.0, 2.0)), C + V((31.0, 14.0, 2.0))], lens=[20, 20, 22])
# 12 the permit counter: along the stamping clerks, rising to the wall of agencies
fly(L(6), L(7), [D + V((-5.0, -3.6, 1.7)), D + V((-1.0, -4.4, 2.0)), D + V((2.5, -5.2, 2.6))], [D + V((-2.0, 1.2, 1.4)), D + V((0.0, 2.6, 2.2)), D + V((0.0, 4.0, 3.2))], lens=[22, 20, 18], into="cut")
# 13 "top speed": the radar sign reads 1, swing to the crawling rig behind it
fly(L(7), W("guy"), [A + V((13.0, -11.0, 3.0)), A + V((12.0, -11.6, 3.1)), A + V((10.0, -12.6, 3.4))], [A + V((17.0, -7.4, 3.2)), A + V((16.8, -7.2, 3.2)), A + V((XR(W("guy")) + 2, 0, 2.8))], lens=[26, 24, 20], into="cut")
# 14 the dog walker overtakes the cab (camera rides along with him)
_wk = [W("guy") - 0.3 + k * (L(8) - W("guy") + 0.3) / 4 for k in range(5)]
fly(_wk[0], _wk[-1], [WPOS(tt) + V((2.4, -4.4, 1.8)) for tt in _wk], [WPOS(tt) + V((-1.2, 1.6, 1.0)) for tt in _wk], lens=22, ease="linear")
# 15 downhill: fly down the grade beside the rig, then around to the worried mover
_dh = [L(8) + k * (W("mover") - L(8)) / 3 for k in range(4)]
fly(_dh[0], _dh[-1], [E + V((EX(tt) + [14, 18, 22, 24][k], -20.0, ez(EX(tt) + 18) + [12, 10, 8, 6.5][k])) for k, tt in enumerate(_dh)],
    [E + V((EX(tt) - 6.0, 0, ez(EX(tt) - 6.0) + 4.0)) for tt in _dh], lens=[16, 16, 18, 18], into="cut")
orbit(W("mover"), L(9), E + V((10.0, -8.4, ez(10.0) + 0.16)), 4.2, -60, -10, h0=1.6, h1=2.2, look_z=1.4, lens=22, r1=5.0)
# 16 the sidewalks of phones on Franklin
fly(L(9), L(10), [A + V((-37.0, 5.0, 1.6)), A + V((-31.0, 5.6, 1.7)), A + V((-25.0, 5.0, 2.4))], [A + V((-33.0, 8.7, 1.7)), A + V((-27.0, 8.7, 1.8)), A + V((HX(L(10)), 0, 5.0))], lens=[20, 20, 18], into="cut")
# 17 nightfall on Fulton: drop in from above the lamps to the parked house
fly(L(10), L(11), [F + V((-18.0, -24.0, 16.0)), F + V((-10.0, -19.0, 9.0)), F + V((-4.0, -16.0, 4.2))], [F + V((0, 0, 2.0)), F + V((0, 0, 4.0)), F + V((-4.0, -6.0, 2.6))], lens=[18, 18, 20], into="cut")
# 18 the bill: around the $400,000 board and the owner
orbit(L(11), L(12), F + V((5.0, -7.2, 0)), 6.0, -35, 5, h0=2.0, h1=2.6, look_z=1.7, lens=22, r1=5.2)
# 19 first since 1974: past the sign, rising and pulling back over the lit street
fly(L(12), DUR, [F + V((-8.0, -13.0, 2.4)), F + V((-2.0, -22.0, 8.0)), F + V((4.0, -32.0, 16.0))], [F + V((-5.0, -7.7, 2.2)), F + V((-2.0, -2.0, 4.0)), F + V((0, 2.0, 5.0))], lens=[22, 20, 18])
