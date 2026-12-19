# tl-kingpin: "The Forty-Foot Rule" (TruLoader, Dec 19) -- California limits a 53-ft trailer to 40 ft from the kingpin to the
# last axle (cities can go to 38); Marisol slides her tandems forward at the state line; why: off-tracking into corners.
# Story engine: Mistake-warning hook, Level 1 (TruLoader on her dash phone only). Voice: ElevenLabs Jett. Desert sunrise on I-10.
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
day_sky(top=(0.22, 0.42, 0.85), horizon=(1.0, 0.72, 0.45), warm=0.5, strength=0.95)      # desert sunrise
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

def xray_mat(name, col=(0.55, 0.8, 1.0)):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.15; b.inputs["Alpha"].default_value = 0.2
    for nm in ("Emission Color", "Emission"):
        if nm in b.inputs: b.inputs[nm].default_value = (*col, 1)
    if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = 0.25
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    return m

TL53 = 16.15                         # a 53-ft trailer
KP_X = 0.8                           # kingpin (on the fifth wheel) relative to the rig root
AX0 = -TL53 + 1.0 + 1.6              # rearmost axle (local x) with the tandems all the way back -> KPRA ~ 47 ft
SLIDE = (KP_X - AX0) - 12.19         # how far forward the tandems must move to reach 40 ft (12.19 m)

def rig53(at, cab, name, xray=None, lights=True):
    """tractor + 53-ft van whose tandem group (wheels, axles, flaps) sits under its own empty so it can slide; returns dict"""
    d = semi(at, yaw=0, cab=cab, trailer="#f2f2ee", length=TL53, name=name, lights_on=lights)
    root = d["root"]; o = V(at)
    sl = rk._link(bpy.data.objects.new(name + "_slider", None)); sl.parent = root; sl.location = (0, 0, 0)
    for ch in list(root.children):
        n = ch.name
        if any(s in n for s in ("_tw", "_axle", "_flap")):
            pinv = ch.matrix_parent_inverse.copy(); ch.parent = sl; ch.matrix_parent_inverse = pinv
    if xray:
        for ch in root.children_recursive:
            if ch.type == "MESH" and (ch.name.endswith("_van") or "_doors" in ch.name or "_van." in ch.name): ch.data.materials.clear(); ch.data.materials.append(xray)
    d["slider"] = sl
    return d

def tape(rig, name, t_slide=None, col_bad=(1.0, 0.15, 0.1), col_ok=(0.2, 1.0, 0.4), z=0.32, labels=True):
    """a glowing bracket under the trailer from the kingpin to the last axle (shrinks when the tandems slide)"""
    root = rig["root"]; o = root.location.copy()
    bad = emit_mat(name + "_bad", col_bad, 4.0); ok = emit_mat(name + "_ok", col_ok, 4.0)
    span = KP_X - AX0
    piv = rk._link(bpy.data.objects.new(name + "_piv", None)); piv.parent = root; piv.location = (KP_X, -1.45, z)
    bar = box((span, 0.06, 0.06), V((-span / 2, 0, 0)), bad, bevel=0.0, name=name + "_bar", origin="center"); bar.parent = piv
    endK = box((0.06, 0.06, 0.6), V((0, 0, 0)), bad, bevel=0.0, name=name + "_endK", origin="center"); endK.parent = piv
    endA = box((0.06, 0.06, 0.6), V((-span, 0, 0)), bad, bevel=0.0, name=name + "_endA", origin="center"); endA.parent = piv
    out = dict(piv=piv, bar=bar, endA=endA)
    if labels:
        l47 = board(V((0, 0, 0)), 1.6, 0.6, ["47 FT"], bg="#3a0f14", fg="#ff6a5a", emit=1.4, depth=0.03, name=name + "_l47"); l47.parent = piv; l47.location = (-span / 2, -0.05, 0.25)
        l40 = board(V((0, 0, 0)), 1.6, 0.6, ["40 FT"], bg="#0f2a14", fg="#5ff07a", emit=1.4, depth=0.03, name=name + "_l40"); l40.parent = piv; l40.location = (-(span - SLIDE) / 2, -0.05, 0.25)
        out.update(l47=l47, l40=l40)
    if t_slide:
        a, b = t_slide
        key(bar, -1, scale=(1, 1, 1), loc=V((-span / 2, 0, 0))); key(bar, a, scale=(1, 1, 1), loc=V((-span / 2, 0, 0)))
        key(bar, b, scale=((span - SLIDE) / span, 1, 1), loc=V((-(span - SLIDE) / 2, 0, 0)))
        key(endA, -1, loc=V((-span, 0, 0))); key(endA, a, loc=V((-span, 0, 0))); key(endA, b, loc=V((-(span - SLIDE), 0, 0)))
        for ob in (bar, endK, endA):
            ob.data.materials.clear(); ob.data.materials.append(bad)
        okbar = box((span - SLIDE, 0.065, 0.065), V((-(span - SLIDE) / 2, 0, 0)), ok, bevel=0.0, name=name + "_okbar", origin="center"); okbar.parent = piv
        vis(okbar, [(b, DUR + 1)])
        if labels: vis(out["l47"], [(-1, b)]); vis(out["l40"], [(b, DUR + 1)])
    elif labels:
        vis(out["l40"], [(DUR + 2, DUR + 3)])
    return out

MARI = dict(outfit="#c8352f", hair="#2a1a12", hair_style="bun", hat="cap", hat_color="#1d2a44", seed=61, patches=("tag",), tag_text="MARISOL", trim="#f2c230")
DESERT = M("#d4b07a", rough=0.95)

def desert(c, seed=0):
    rr = random.Random(seed)
    ground(c, (1400, 900), DESERT, name="ds_ground")
    for k in range(90):        # creosote bushes
        x = rr.uniform(-300, 300); y = rr.choice([rr.uniform(-120, -14), rr.uniform(14, 120)])
        ball(rr.uniform(0.5, 1.1), c + V((x, y, 0.3)), M(rr.choice(["#6a7a3a", "#7a8a44", "#5a6a32"]), rough=0.9), scale=(1.2, 1.2, 0.7), name="ds_bush", seg=12)
    for k in range(6):
        mesa(c + V((-500 + k * 220, 420 + (k % 2) * 60, 0)), w=180, d=80, h=26 + (k % 3) * 14, seed=k + 2)
        mesa(c + V((-420 + k * 220, -460, 0)), w=160, d=70, h=20 + (k % 2) * 10, seed=k + 5)

def palm(at, h=9.0, name="palm"):
    o = V(at); P = [cyl(0.22, h, o, M("#8a6a4a", rough=0.9), seg=10, r2=0.16, name=name + "_trunk")]
    for k in range(7):
        a = math.radians(k * 360 / 7)
        P.append(box((3.0, 0.5, 0.06), o + V((math.cos(a) * 1.3, math.sin(a) * 1.3, h - 0.2)), M("#3f6a34", rough=0.8), bevel=0.0, rot=(0, 18, math.degrees(a)), name=name + "_frond", origin="center"))
    return P

# ============================================================== A: I-10 at the California line, sunrise
A = V((0, 0, 0))
desert(A, seed=1)
road(A + V((0, -6.0, 0)), length=1200, width=7.4, name="a_eb"); road(A + V((0, 6.0, 0)), length=1200, width=7.4, name="a_wb")
SX = 60.0
board(A + V((SX, -12.0, 0)), 6.4, 2.6, ["WELCOME TO", "CALIFORNIA"], bg="#1f6a3a", fg="#ffffff", post=2.6, yaw=-90, name="a_welcome")
board(A + V((SX - 90, -12.0, 0)), 3.6, 1.6, ["CALIFORNIA", "1 MILE"], bg="#1f6a3a", fg="#ffffff", post=2.4, yaw=-90, name="a_1mi")
canopy(A + V((SX + 60, -20, 0)), w=24, d=10, h=5.6, col="#1f6a3a", name="a_inspect")
board(A + V((SX + 60, -14.6, 6.2)), 6.0, 0.8, ["INSPECTION STATION"], bg="#1f6a3a", fg="#ffffff", depth=0.03, name="a_inspsign")
for k in range(6): palm(A + V((SX + 40 + k * 9, -27, 0)), h=8 + (k % 3), name=f"a_palm{k}")
MX = lambda tt: -60 + 16 * tt
rigA = rig53(A + V((MX(0), -7.6, 0)), "#c8352f", "a_mari")
key(rigA["root"], -1, loc=A + V((MX(-1), -7.6, 0))); key(rigA["root"], L(2), loc=A + V((MX(L(2)), -7.6, 0))); lin(rigA["root"])
vis(rigA["root"], [(-1, L(2))])
tape(rigA, "a_tape")
# the end: same rig, tandems slid forward, rolling past the sign
rigF = rig53(A + V((SX - 70, -7.6, 0)), "#c8352f", "a_mari2"); rigF["slider"].location = (SLIDE, 0, 0)
key(rigF["root"], -1, loc=A + V((SX - 70 - 16 * (L(9) - 1), -7.6, 0))); key(rigF["root"], DUR + 1, loc=A + V((SX - 70 + 16 * (DUR + 1 - L(9)), -7.6, 0))); lin(rigF["root"])
vis(rigF["root"], [(L(9) - 0.5, DUR + 1)])
tF = tape(rigF, "a_tape2", col_bad=(0.2, 1.0, 0.4), labels=False)
l40F = board(V((0, 0, 0)), 1.6, 0.6, ["40 FT"], bg="#0f2a14", fg="#5ff07a", emit=1.4, depth=0.03, name="a_l40F"); l40F.parent = tF["piv"]; l40F.location = (-(KP_X - AX0) / 2, -0.05, 0.25)
for k in range(3):
    w_ = semi(A + V((300 - k * 260, 7.6, 0)), yaw=180, cab=["#1769ff", "#2f8a52", "#f2c230"][k], trailer="#dcdcd4", name=f"a_west{k}")
    key(w_["root"], -1, loc=A + V((300 - k * 260 + 18, 7.6, 0)), rot=(0, 0, 180)); key(w_["root"], DUR + 1, loc=A + V((300 - k * 260 - 18 * (DUR + 1), 7.6, 0)), rot=(0, 0, 180)); lin(w_["root"])
sun(A + V((0, 0, 40)), energy=3.2, rot=(-14, 0, 70), col=(1.0, 0.72, 0.45), name="a_sun")
light("AREA", A + V((0, -60, 40)), 22000, col=(0.85, 0.85, 1.0), size=120, rot=(45, 0, 0), name="a_fill")

# ============================================================== K: Marisol's cab (TruLoader on the dash phone, Level 1)
K = V((2000, 0, 0))
DASH = M("#23252b", rough=0.55)
box((3.0, 2.6, 0.05), K, M("#2a2c31", rough=0.8), bevel=0.0, name="k_floor")
box((0.8, 2.6, 1.25), K + V((1.05, 0, 0)), DASH, bevel=0.08, name="k_dash")
box((0.05, 2.5, 1.2), K + V((1.45, 0, 1.25)), GLASS_CLEAR, bevel=0.0, rot=(0, -14, 0), name="k_ws")
box((3.0, 0.08, 1.0), K + V((0, -1.3, 0)), M("#3a3d44", rough=0.6), bevel=0.03, name="k_doorR")
box((1.9, 0.04, 1.0), K + V((0.2, -1.32, 1.1)), GLASS_CLEAR, bevel=0.0, name="k_winR")
box((3.0, 0.08, 1.0), K + V((0, 1.3, 0)), M("#3a3d44", rough=0.6), bevel=0.03, name="k_doorL")
box((3.0, 2.6, 0.08), K + V((0, 0, 2.55)), M("#3a3d44", rough=0.6), bevel=0.03, name="k_ceiling")
box((0.08, 2.6, 2.6), K + V((-1.4, 0, 0)), M("#4a3d33", rough=0.8), bevel=0.0, name="k_back")
torus(0.24, 0.025, K + V((0.5, 0.45, 1.02)), M("#121316", rough=0.4), rot=(0, 62, 0), name="k_wheel")
phK = phone(K + V((0.95, -0.4, 1.5)), screen="TruLoader", name="k_phone"); phK.rotation_euler = (math.radians(-12), 0, math.radians(-90)); phK.scale = (2.4, 2.4, 2.4)
box((0.04, 0.04, 0.25), K + V((0.98, -0.4, 1.25)), M("#1b1d22", rough=0.4), bevel=0.0, name="k_mount")
box((60, 0.05, 30), K + V((30, 0, 0)), emit_mat("k_view", (1.0, 0.8, 0.6), 1.3), bevel=0.0, rot=(0, 0, 90), name="k_view")
light("AREA", K + V((0.2, 0, 2.45)), 30, col=(1.0, 0.9, 0.75), size=0.8, name="k_dome")
light("SUN", K + V((0, 0, 10)), 2.4, col=(1.0, 0.78, 0.55), size=2, rot=(-20, 0, 100), name="k_sun")
mK = Person("mariK", at=K + V((-0.1, 0.45, 0.15)), yaw=90, **MARI)
mK.rise(0, -0.12, 0.01); mK.pose(0, "hold2", dur=0.01); mK.expr(0, "happy"); mK.look(W("Her") - 0.2, yaw=-35, pitch=-10); mK.expr(W("back"), "smug")

# ============================================================== B: the x-ray stage (kingpin, the bracket, the slide)
B = V((1000, 0, 0))
box((90, 60, 0.05), B + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="b_floor")
for k in range(23): box((0.03, 60, 0.004), B + V((-44 + k * 4, 0, 0)), emit_mat("b_grid", (0.2, 0.55, 1.0), 1.0), bevel=0.0, name="b_grid")
for k in range(16): box((90, 0.03, 0.004), B + V((0, -30 + k * 4, 0)), emit_mat("b_grid", (0.2, 0.55, 1.0), 1.0), bevel=0.0, name="b_grid")
rigB = rig53(B + V((6.0, 0, 0)), "#c8352f", "b_mari", xray=xray_mat("b_xray"), lights=False)
tsB = (W("slide") - 0.3, W("under") + 0.3)
key(rigB["slider"], -1, loc=(0, 0, 0)); key(rigB["slider"], tsB[0], loc=(0, 0, 0)); key(rigB["slider"], tsB[1], loc=(SLIDE, 0, 0))
tape(rigB, "b_tape", t_slide=tsB)
KPw = B + V((6.0 + KP_X, 0, 1.15))
kp = cyl(0.12, 0.5, KPw + V((0, 0, -0.35)), emit_mat("b_kp", (1.0, 0.75, 0.2), 6.0), seg=20, name="b_kingpin")
key(kp, -1, scale=(1, 1, 1))
for j in range(4): key(kp, W("kingpin", 1, W("notice")) + j * 0.5, scale=(1.6, 1.6, 1.0)); key(kp, W("kingpin", 1, W("notice")) + j * 0.5 + 0.25, scale=(1, 1, 1))
kpl = board(KPw + V((0, -1.6, 1.3)), 1.8, 0.5, ["KINGPIN"], bg="#3a2a06", fg="#f2c230", emit=1.6, depth=0.03, name="b_kplabel")
pop(kpl, W("kingpin", 1, W("notice")) - 0.1)
rule = board(B + V((-2.0, -3.2, 0)), 3.6, 1.4, ["53-FT TRAILER", "40 FT MAX"], bg="#1d2a44", fg="#ffffff", emit=0.8, post=2.6, name="b_rule")
pop(rule, W("forty") - 0.2)
aim(light("SPOT", B + V((-8, -14, 12)), 4000, col=(1.0, 0.96, 0.9), size=0.6, name="b_key", spot=70), B + V((0, 0, 2)))
light("AREA", B + V((0, -16, 8)), 2600, col=(0.55, 0.7, 1.0), size=14, rot=(60, 0, 0), name="b_fill")
light("SUN", B + V((0, 0, 20)), 0.4, col=(0.6, 0.7, 1.0), size=3, rot=(-45, 0, 30), name="b_sun")

# ============================================================== C: the shoulder (she slides the tandems: brakes, pins, ease back; tape: 40 ft)
C = V((0, 1000, 0))
desert(C, seed=4)
road(C + V((0, -6.0, 0)), length=900, width=7.4, name="c_eb"); road(C + V((0, 6.0, 0)), length=900, width=7.4, name="c_wb")
box((300, 4.0, 0.04), C + V((0, -11.6, 0)), M("#b89a6a", rough=0.95), bevel=0.0, name="c_shoulder")
CX0 = 6.0
rigC = rig53(C + V((CX0, -11.2, 0)), "#c8352f", "c_mari", lights=False)
te0, te1 = W("eases") - 0.1, W("slide") + 0.8
key(rigC["root"], -1, loc=C + V((CX0, -11.2, 0))); key(rigC["root"], te0, loc=C + V((CX0, -11.2, 0))); key(rigC["root"], te1, loc=C + V((CX0 - SLIDE, -11.2, 0)))
key(rigC["slider"], -1, loc=(0, 0, 0)); key(rigC["slider"], te0, loc=(0, 0, 0)); key(rigC["slider"], te1, loc=(SLIDE, 0, 0))
AXW0 = C + V((CX0 + AX0, -11.2, 0))                       # rear axle world position (stays put while the trailer moves back)
hdl = box((0.5, 0.08, 0.06), AXW0 + V((1.9, -1.32, 0.95)), M("#c8352f", rough=0.4, emit=0.4), bevel=0.01, name="c_handle")
key(hdl, -1, loc=AXW0 + V((1.9, -1.32, 0.95))); key(hdl, W("pins") - 0.1, loc=AXW0 + V((1.9, -1.32, 0.95))); key(hdl, W("pins") + 0.25, loc=AXW0 + V((1.9, -1.62, 0.95)))
for k in range(3): cone(C + V((CX0 - 20 - k * 3, -9.6, 0)), name="c_cone")
mC = Person("mariC", at=C + V((CX0 + AX0 + 2.0, -13.4, 0)), yaw=180, **MARI)
mC.pose(0, "hips", dur=0.01); mC.expr(0, "determined")
mC.pose(W("brakes") - 0.2, "point"); mC.pose(W("pins") - 0.2, "reach"); mC.expr(W("pins"), "determined")
mC.pose(W("eases"), "wave"); mC.expr(W("slide"), "happy")
mC.walk(L(6) - 0.4, L(6) + 1.4, C + V((CX0 + AX0 + 2.4 - 4.0, -13.6, 0)), hz=1.8); mC.pose(W("tape"), "hold2"); mC.expr(W("Forty", 1, W("tape")), "grin"); mC.pose(W("Forty", 1, W("tape")) + 0.2, "fist")
tapeG = box((12.19, 0.18, 0.012), V((0, 0, 0)), emit_mat("c_tapem", (1.0, 0.8, 0.15), 2.2), bevel=0.0, name="c_groundtape", origin="center")
tapeG.location = C + V((CX0 - SLIDE + KP_X - 12.19 / 2, -12.9, 0.07))
key(tapeG, -1, scale=(0.01, 1, 1)); key(tapeG, W("tape") - 0.1, scale=(0.01, 1, 1)); key(tapeG, W("tape") + 0.8, scale=(1, 1, 1))
c40 = board(C + V((CX0 - SLIDE + KP_X - 6.1, -14.6, 0)), 2.2, 0.9, ["40 FT"], bg="#0f2a14", fg="#5ff07a", emit=1.2, post=1.2, name="c_40")
pop(c40, W("Forty", 1, W("tape")) - 0.1)
for i in range(3):
    q = Person(f"c_d{i}", at=C + V((CX0 - 26 + i * 2.2, -13.2, 0)), yaw=200 - i * 30, outfit=["#3f5f8a", "#2f8a52", "#e07a2e"][i], hair="#3a2a1e", hat=["cap", None, "flatcap"][i], hat_color="#1d2a44", seed=500 + i, patches=())
    q.liven(0, DUR, every=1.1)
semi(C + V((CX0 - 32, -11.2, 0)), yaw=0, cab="#1769ff", trailer="#ecebe6", name="c_other", lights_on=False)
sun(C + V((0, 0, 40)), energy=3.2, rot=(-16, 0, 70), col=(1.0, 0.72, 0.45), name="c_sun")
light("AREA", C + V((0, -60, 40)), 22000, col=(0.85, 0.85, 1.0), size=120, rot=(45, 0, 0), name="c_fill")

# ============================================================== D: the corner (top-down: the longer the gap, the more the back wheels cut in)
D = V((1000, 1000, 0))
box((90, 90, 0.05), D + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="d_floor")
for k in range(23): box((0.03, 90, 0.004), D + V((-44 + k * 4, 0, 0)), emit_mat("d_grid", (0.2, 0.55, 1.0), 0.6), bevel=0.0, name="d_grid")
box((30, 30, 0.25), D + V((-17, -17, 0)), M("#6a6e76", rough=0.7), bevel=0.05, name="d_curb")       # the inside corner block
for x in range(-30, 40, 6): box((3.0, 0.15, 0.01), D + V((x, 3.0, 0.02)), M("#e0b52a", rough=0.6), bevel=0.0, name="d_lane")
for y in range(-30, 40, 6): box((0.15, 3.0, 0.01), D + V((3.0, y, 0.02)), M("#e0b52a", rough=0.6), bevel=0.0, name="d_lane")
def arc(r, col, name, t0, dt=0.06, center=V((-12.0, -12.0, 0.3)), a0=0.0, a1=90.0, n=24):
    out = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        b_ = ball(0.28, D + center + V((math.cos(a) * r, math.sin(a) * r, 0.2)), emit_mat(name + "_m", col, 4.0), name=name, seg=10)
        pop(b_, t0 + k * dt, 0.08); out.append(b_)
    return out
tq = W("longer")
arc(16.5, (0.2, 1.0, 0.4), "d_ok", tq)                   # tractor's path / the shorter gap: stays in the lane
arc(12.0, (1.0, 0.15, 0.1), "d_bad", tq + 0.9)            # the longer gap: rear wheels cut across the corner, over the curb
b40 = board(D + V((4.5, 4.5, 0)), 3.0, 1.0, ["40 FT GAP"], bg="#0f2a14", fg="#5ff07a", emit=1.2, post=0.8, yaw=0, name="d_l40"); pop(b40, tq + 0.4)
b47 = board(D + V((-7.0, -7.5, 0.25)), 3.0, 1.0, ["LONGER GAP"], bg="#3a0f14", fg="#ff6a5a", emit=1.2, post=0.8, yaw=0, name="d_l47"); pop(b47, tq + 1.4)
for k in range(4):
    p_ = Person(f"d_ped{k}", at=D + V((-8 + k * 1.6, -3.0, 0.25)), yaw=0, outfit=["#7a4fd0", "#2f8a52", "#c8352f", "#1d2a44"][k], hair="#3a2a1e", seed=520 + k, patches=())
    p_.liven(0, W("corner") + 0.4, every=1.1); p_.expr(W("corner") + 0.5, "shocked"); p_.pose(W("corner") + 0.5, "shrug")
aim(light("SPOT", D + V((0, -10, 30)), 9000, col=(1.0, 0.96, 0.9), size=1.0, name="d_key", spot=80), D + V((0, 0, 0)))
light("AREA", D + V((0, -20, 14)), 3000, col=(0.55, 0.7, 1.0), size=20, rot=(50, 0, 0), name="d_fill")
light("SUN", D + V((0, 0, 20)), 0.4, col=(0.6, 0.7, 1.0), size=3, rot=(-45, 0, 30), name="d_sun")

# ============================================================== E: a city street that goes tighter (38 ft)
E = V((2000, 1000, 0))
ground(E, (600, 400), M("#9a958a", rough=0.85), name="e_ground")
road(E + V((0, 0, 0)), length=300, width=12.0, name="e_road")
sidewalk(E + V((0, 8.8, 0)), 300, name="e_walkN", curb=-1); sidewalk(E + V((0, -8.8, 0)), 300, name="e_walkS", curb=1)
rr = random.Random(12)
for k in range(10):
    x = -54 + k * 12
    box((10.5, 10, rr.uniform(4.5, 8)), E + V((x, 15.5, 0)), M(rr.choice(["#f2e6c8", "#e8c8a0", "#f4f0e6", "#d9b48a", "#c9d8c8"]), rough=0.8), bevel=0.1, name="e_shop")
    board(E + V((x, 10.4, 3.2)), 5.0, 0.7, [rr.choice(["TACOS", "TIRES", "LAUNDRY", "DONUTS", "MARKET", "PARTS"])], bg=rr.choice(["#c8352f", "#1769ff", "#2f8a52", "#f2c230"]), fg="#ffffff", depth=0.03, name="e_shopsign")
for k in range(12): palm(E + V((-60 + k * 11, 7.6, 0.16)), h=10 + (k % 3), name=f"e_palm{k}")
sg38 = board(E + V((4.0, -8.4, 0.16)), 2.6, 2.2, ["TRUCKS", "KINGPIN TO", "REAR AXLE", "38 FT MAX"], bg="#ffffff", fg="#111111", post=2.2, name="e_38")
pop(sg38, W("thirty-eight") - 0.4)
for i in range(5):
    q = Person(f"e_p{i}", at=E + V((-14 + i * 6, 9.0, 0.16)), yaw=rr.uniform(-30, 30), outfit=["#c8352f", "#1769ff", "#2f8a52", "#f2c230", "#7a4fd0"][i], hair=["#3a2a1e", "#c8a060", "#1b1410"][i % 3], hat=[None, "cap", None, "fedora", None][i], hat_color="#1d2a44", seed=540 + i, patches=())
    q.liven(0, DUR, every=1.1)
sun(E + V((0, 0, 40)), energy=3.0, rot=(-30, 0, 100), col=(1.0, 0.85, 0.65), name="e_sun")
light("AREA", E + V((0, -50, 30)), 14000, col=(0.85, 0.85, 1.0), size=80, rot=(45, 0, 0), name="e_fill")

# ============================================================== cameras
MP = lambda tt: A + V((MX(tt), -7.6, 0))
# 1 hook: beside the rig at sunrise, the red 47 FT bracket glowing under the trailer, the California sign ahead
fly(0.0, L(1), [MP(0) + V((-10, -9.0, 2.0)), MP(2.4) + V((-7, -8.5, 1.6)), MP(L(1)) + V((-2, -9.5, 2.4))],
    [MP(0) + V((-8, 0, 0.8)), MP(2.4) + V((-6, 0, 0.8)), A + V((SX, -12.0, 3.6))], lens=[20, 20, 22], ease="linear", energy=0)
# 2 the cab: TruLoader on the dash, Marisol on I-10
fly(L(1), W("Her"), [K + V((0.25, -1.0, 1.6)), K + V((0.35, -0.85, 1.6))], [K + V((0.95, -0.4, 1.5)), K + V((0.6, 0.2, 1.45))], lens=24, into="cut", energy=0)
# 3 her trailer, axles all the way back (chase low past the tandems)
fly(W("Her"), L(2), [MP(W("Her")) + V((-16, -6.5, 1.0)), MP(L(2)) + V((-11, -6.0, 1.2))], [MP(W("Her")) + V((-13.5, 0, 0.6)), MP(L(2)) + V((-12.0, 0, 0.8))], lens=22, ease="linear", energy=0)
# 4 the x-ray stage: what California measures (kingpin to last axle)
fly(L(2), L(3), [B + V((-14.0, -16.0, 6.0)), B + V((-4.0, -18.0, 5.0)), B + V((4.0, -10.0, 3.0))], [B + V((-2.0, 0, 1.0)), B + V((0.0, 0, 1.0)), KPw + V((0, 0, -0.2))], lens=[20, 20, 22], into="cut")
# 5 the kingpin close-up
orbit(L(3), L(4), KPw, 4.0, -40, 10, h0=0.5, h1=1.2, look_z=-0.2, lens=24, r1=3.4)
# 6 40 ft max: pull back along the red bracket
fly(L(4), L(5), [B + V((4.0, -8.0, 1.6)), B + V((-2.0, -12.0, 2.4)), B + V((-6.0, -16.0, 3.4))], [B + V((6.0, -1.4, 0.4)), B + V((0.0, -1.4, 0.5)), B + V((-2.0, -2.0, 1.4))], lens=[22, 20, 20])
# 7 the shoulder: she pulls the pins, the truck eases back, the axles stay put
fly(L(5), W("slide"), [C + V((CX0 + AX0 - 6, -20.0, 2.4)), C + V((CX0 + AX0 - 2, -19.0, 2.2)), C + V((CX0 + AX0 + 3, -18.5, 2.0))], [C + V((CX0 + AX0 + 2, -12.6, 1.2)), C + V((CX0 + AX0 + 1.5, -12.4, 1.0)), C + V((CX0 + AX0, -11.6, 0.8))], lens=[22, 22, 20], into="cut")
# 8 the slide in x-ray (axles glide forward, bracket goes green)
fly(W("slide"), L(6), [B + V((-12.0, -12.0, 2.2)), B + V((-8.0, -13.0, 2.6))], [B + V((-4.0, -1.0, 0.6)), B + V((-2.0, -1.0, 0.8))], lens=[20, 22], into="cut")
# 9 pins locked, tape out: forty feet
fly(L(6), L(7), [C + V((CX0 - SLIDE - 12, -20.0, 2.6)), C + V((CX0 - SLIDE - 6, -21.0, 3.0))], [C + V((CX0 - SLIDE - 9, -13.2, 1.0)), C + V((CX0 - SLIDE - 7, -13.3, 1.0))], lens=20, into="cut", energy=0)
# 10 why: crane over the corner as the two wheel paths draw on
fly(L(7), L(8), [D + V((10.0, -30.0, 18.0)), D + V((6.0, -16.0, 28.0)), D + V((3.0, -6.0, 34.0))], [D + V((0, 0, 0)), D + V((0, 2, 0)), D + V((2, 3, 0))], lens=[20, 18, 18], into="cut", energy=0)
# 11 the city that goes tighter
orbit(L(8), L(9), E + V((4.0, -8.4, 0)), 9.0, -50, -5, h0=2.0, h1=3.2, look_z=2.6, lens=20, r1=8.0, into="cut")
# 12 payoff: the rig rolls past the California sign, bracket green
_e = [L(9) + k * (DUR - L(9)) / 3 for k in range(4)]
FP = lambda tt: A + V((SX - 70 + 16 * (tt - L(9)), -7.6, 0))
fly(_e[0], _e[-1], [FP(tt) + V(([-12, -8, -2, 4][k], [-9, -11, -14, -18][k], [1.6, 2.6, 4.0, 6.0][k])) for k, tt in enumerate(_e)],
    [FP(tt) + V((-7, 0, 1.0)) for tt in _e], lens=[20, 20, 18, 18], ease="linear", into="cut", energy=0)
