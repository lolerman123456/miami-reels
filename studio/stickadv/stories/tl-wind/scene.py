# tl-wind: "The Empty Truck Problem" (TruLoader, Dec 19) -- why Wyoming holds EMPTY trucks in high wind: a trailer's side is a wall,
# only weight keeps it down; 157 blow-overs in 2022 (98% commercial, mostly empty / general freight; mostly dry roads, driving straight);
# light trucks held in Laramie / Rawlins; Kayla waits and lines up a load (TruLoader on her phone, Level 2); "When in doubt, wait it out."
# Story engine: Direct-question hook. Voice: ElevenLabs Jett. Overcast high plains (new setting / weather vs the last three).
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
day_sky(top=(0.42, 0.52, 0.66), horizon=(0.86, 0.85, 0.82), warm=0.12, strength=0.95)      # overcast, windy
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

def xray_mat(name, col=(0.55, 0.8, 1.0)):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.15; b.inputs["Alpha"].default_value = 0.2
    for nm in ("Emission Color", "Emission"):
        if nm in b.inputs: b.inputs[nm].default_value = (*col, 1)
    if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = 0.25
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    return m

def xray(rig, m):
    for o in rig["root"].children_recursive:
        if o.type == "MESH" and (o.name.endswith("_van") or "_doors" in o.name or "_van." in o.name): o.data.materials.clear(); o.data.materials.append(m)

KAYLA = dict(outfit="#7a4fd0", hair="#2a1a12", hair_style="bun", hat=None, hat_color="#f2c230", seed=41, patches=("tag",), tag_text="KAYLA", trim="#1d2a44")
DRV = lambda i: dict(outfit=["#3f5f8a", "#c8352f", "#2f8a52", "#e07a2e", "#1d2a44", "#8a6a52"][i % 6], hair=["#3a2a1e", "#7a4a2a", "#5a5a5a"][i % 3],
                     hat=["cap", "flatcap", None, "cap", "fedora", None][i % 6], hat_color=["#c8352f", "#1d2a44", "#f2c230"][i % 3], seed=200 + i, patches=())
PLAINS = M("#b59a68", rough=0.95)

def plains(c, seed=0, fences=True):
    ground(c, (1400, 900), PLAINS, name="pl_ground")
    tufts(c + V((0, -40, 0)), (600, 50), n=340, seed=seed + 1, col="#8a7a4a", name="pl_tuft")
    tufts(c + V((0, 40, 0)), (600, 50), n=340, seed=seed + 2, col="#8a7a4a", name="pl_tuft")
    if fences:
        for x in (-150, -30, 90, 210):
            snow_fence(c + V((x, 34, 0)), length=110, h=3.6, name="pl_fence")
            snow_fence(c + V((x + 40, -34, 0)), length=110, h=3.6, name="pl_fence")
    for k in range(7): wind_turbine(c + V((-300 + k * 110, 260 + (k % 2) * 40, 0)), h=70, blade=34, name=f"pl_wt{k}", spin_from=0, spin_to=DUR, rps=0.35)
    for k in range(5):
        mesa(c + V((-500 + k * 260, 520 + (k % 2) * 80, 0)), w=200 + k * 20, d=90, h=30 + (k % 3) * 12, seed=k)
        mesa(c + V((-420 + k * 260, -560, 0)), w=180, d=80, h=24 + (k % 2) * 10, seed=k + 3)

def interstate(c, length=1200):
    road(c + V((0, -6.0, 0)), length=length, width=7.4, name="i80_eb")       # eastbound (south roadway, heading +X)
    road(c + V((0, 6.0, 0)), length=length, width=7.4, name="i80_wb")        # westbound (north roadway, heading -X)
    for x in range(-int(length / 2), int(length / 2), 60):
        board(c + V((x, -11.6, 0)), 0.5, 0.9, ["80"], bg="#ffffff", fg="#1d2a44", post=0.9, depth=0.02, name="i80_marker") if x % 240 == 0 else None

def sway(root, t0, t1, at_loc=None, amp=2.2, seed=1):
    """wind buffeting: small roll wobble (keys rotation_euler x)"""
    r = random.Random(seed); tt = t0
    while tt < t1:
        key(root, tt, rot=(r.uniform(-amp, amp), 0, 0)); tt += r.uniform(0.35, 0.6)

# ============================================================== A: I-80 across the plains (the sign, Kayla deadheading, the loaded truck)
A = V((0, 0, 0))
plains(A, seed=1); interstate(A)
GX = 40.0
vms = vms_gantry(A + V((GX, -6.0, 0)), span=14.0, lines=("CLOSED TO", "LIGHT TRUCKS"), yaw=-90, name="a_vms")
face2 = board(A + V((GX - 0.98, -6.0, 5.65)), 7.0, 2.1, ["WHEN IN DOUBT", "WAIT IT OUT"], yaw=-90, bg="#07080a", fg="#ffb21a", emit=3.2, depth=0.03, frame="#1b1d22", name="a_vms2")
vis(vms["face"], [(-1, L(10))]); vis(face2, [(L(10), DUR + 1)])
board(A + V((GX - 60, -11.4, 0)), 2.6, 1.4, ["HIGH WIND", "WARNING"], bg="#f2c230", fg="#111111", post=2.0, yaw=-90, name="a_warn")
KX = lambda tt: 0 + 20 * tt                             # Kayla eastbound, right lane
rigK = semi(A + V((KX(0), -7.6, 0)), yaw=0, cab="#2f8a8a", trailer="#f2f2ee", name="kayla", lights_on=True)
key(rigK["root"], -1, loc=A + V((KX(-1), -7.6, 0))); key(rigK["root"], L(8), loc=A + V((KX(L(8)), -7.6, 0))); lin(rigK["root"])
vis(rigK["root"], [(-1, L(8))])
for tt in [x * 0.45 for x in range(int(L(8) / 0.45) + 1)]:
    pass
r_ = random.Random(3)
kk = rigK["root"]; tt = 0.0
while tt < L(8):                                            # roll wobble keyed on top of the linear drive
    kk.rotation_euler = (math.radians(r_.uniform(-2.0, 2.0)), 0, 0); kk.keyframe_insert("rotation_euler", frame=int(tt * rk.SC.render.fps)); tt += r_.uniform(0.35, 0.55)
# Kayla again at the end (loaded now), rolling steady
rigK2 = semi(A + V((-60, -7.6, 0)), yaw=0, cab="#2f8a8a", trailer="#f2f2ee", name="kayla2", lights_on=True)
key(rigK2["root"], -1, loc=A + V((-60 - 20 * (L(10) - 1), -7.6, 0))); key(rigK2["root"], DUR + 1, loc=A + V((-60 + 20 * (DUR + 1 - L(10)), -7.6, 0))); lin(rigK2["root"])
vis(rigK2["root"], [(L(10) - 0.5, DUR + 1)])
WX = lambda tt, x0: x0 - 21 * tt                          # westbound traffic (loaded rigs, steady)
west = []
for k, (x0, cab) in enumerate(((180, "#1769ff"), (520, "#c8352f"), (900, "#2f8a52"), (1180, "#f2c230"))):
    rr = semi(A + V((x0, 7.6, 0)), yaw=180, cab=cab, trailer="#dcdcd4", name=f"a_west{k}", lights_on=True)
    key(rr["root"], -1, loc=A + V((WX(-1, x0), 7.6, 0)), rot=(0, 0, 180)); key(rr["root"], DUR + 1, loc=A + V((WX(DUR + 1, x0), 7.6, 0)), rot=(0, 0, 180)); lin(rr["root"])
for k in range(10):                                         # tumbleweeds racing across the median and the south shoulder (no lanes)
    rr = random.Random(k + 70); x = rr.uniform(-60, 140); yb = [(2.0, -2.0), (-11.5, -16.0)][k % 2]
    tw = tumbleweed(A + V((x, yb[0], 0)), r=rr.uniform(0.35, 0.6), name=f"a_tw{k}", seed=k)
    t0_ = rr.uniform(0, DUR)
    for j in range(-1, int(DUR / 3) + 2):
        ts = j * 3.0 + t0_ % 3.0
        key(tw, ts, loc=A + V((x + 3, yb[0], 0.5)), rot=(0, 0, 0)); key(tw, ts + 2.9, loc=A + V((x - 3, yb[1], 0.5)), rot=(-400, 0, 0))
    lin(tw)
for k in range(4): flag_pole(A + V((GX - 20 + k * 3.4, -17.0, 0)), col=["#c8352f", "#1769ff", "#f4f4f0", "#f2c230"][k], t0=0, t1=DUR, name=f"a_flag{k}")
sun(A + V((0, 0, 40)), energy=1.9, rot=(-48, 6, 140), col=(0.95, 0.95, 1.0), name="a_sun")
light("AREA", A + V((GX, -60, 40)), 30000, col=(0.92, 0.94, 1.0), size=120, rot=(45, 0, 0), name="a_fill")

# ============================================================== B: the wind-tunnel demo (x-ray trailers: loaded vs empty, the empty one tips)
B = V((1000, 0, 0))
box((80, 60, 0.05), B + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="b_floor")
for k in range(21): box((0.03, 60, 0.004), B + V((-40 + k * 4, 0, 0)), emit_mat("b_grid", (0.2, 0.55, 1.0), 1.0), bevel=0.0, name="b_grid")
for k in range(16): box((80, 0.03, 0.004), B + V((0, -30 + k * 4, 0)), emit_mat("b_grid", (0.2, 0.55, 1.0), 1.0), bevel=0.0, name="b_grid")
XM = xray_mat("b_xray")
XF, XE = -9.0, 9.0                                           # loaded and empty trailer centres (both at y = 0, wind from +Y)
full = semi(B + V((XF + 6.3, 0, 0)), yaw=0, cab="#1769ff", trailer="#f2f2ee", name="b_full", lights_on=False, tractor=False); xray(full, XM)
freight_load(B + V((XF, 0, 1.28)), length=13.0, name="b_load", seed=4)
pivE = rk._link(bpy.data.objects.new("b_tipiv", None)); pivE.location = B + V((XE, -1.3, 0.0)); pivE.rotation_mode = "XYZ"
emp = semi(B + V((XE + 6.3, 0, 0)), yaw=0, cab="#2f8a8a", trailer="#f2f2ee", name="b_empty", lights_on=False, tractor=False); xray(emp, xray_mat("b_xrayE", (1.0, 0.45, 0.4)))
emp["root"].parent = pivE; emp["root"].matrix_parent_inverse = Matrix.Translation(pivE.location).inverted()
tg = W("gust"); tp = W("tip")
key(pivE, -1, rot=(0, 0, 0)); key(pivE, tg - 0.3, rot=(0, 0, 0)); key(pivE, tg + 0.15, rot=(9, 0, 0)); key(pivE, tg + 0.45, rot=(3, 0, 0))
key(pivE, tp - 0.05, rot=(14, 0, 0)); key(pivE, tp + 0.7, rot=(90, 0, 0)); key(pivE, tp + 0.85, rot=(84, 0, 0)); key(pivE, tp + 1.0, rot=(90, 0, 0))
board(B + V((XF, 0.0, 5.0)), 3.0, 0.7, ["LOADED"], yaw=180, bg="#1d2a44", fg="#5ff07a", emit=1.2, depth=0.03, name="b_lblF")
lblE = board(B + V((XE, 0.0, 5.0)), 3.0, 0.7, ["EMPTY"], yaw=180, bg="#3a0f14", fg="#ff6a5a", emit=1.2, depth=0.03, name="b_lblE")
vis(lblE, [(-1, tp + 0.2)])
for k in range(5):                                           # weight arrows holding the loaded one down
    ar = wind_arrow(B + V((XF - 5 + k * 2.5, 0, 6.6)), length=1.6, col=(0.4, 1.0, 0.5), name=f"b_wt{k}", emit=1.1); ar.rotation_euler.y = math.radians(90)
    key(ar, -1, scale=(0.01, 0.01, 0.01)); key(ar, W("holding") - 0.2, scale=(0.01, 0.01, 0.01)); key(ar, W("holding") + 0.25, scale=(1, 1, 1))
    key(ar, W("Freight", 1, W("trip")) - 0.2, scale=(1, 1, 1)); key(ar, W("Freight", 1, W("trip")), scale=(1.25, 1.25, 1.25)); key(ar, W("wheels"), scale=(1, 1, 1))
for tr, xc in ((0, XF), (1, XE)):                            # wind streaming from the north (+Y) into each wall
    for k in range(14):
        rr = random.Random(k + tr * 50); x = xc + rr.uniform(-6, 6); z = rr.uniform(1.6, 3.8); yc = 0.0
        ar = wind_arrow(B + V((x, yc + 12, z)), length=2.2, name=f"b_wind{tr}{k}"); ar.rotation_euler.z = math.radians(-90)
        ph = rr.uniform(0, 1.2)
        for j in range(-1, int(DUR / 1.2) + 2):
            ts = j * 1.2 + ph
            key(ar, ts, loc=B + V((x, yc + 12, z)), scale=(1, 1, 1)); key(ar, ts + 0.95, loc=B + V((x, yc + 3.9, z)), scale=(1, 1, 1)); key(ar, ts + 1.15, loc=B + V((x, yc + 3.6, z)), scale=(0.05, 1, 1))
        lin(ar)
aim(light("SPOT", B + V((-8, -14, 12)), 4000, col=(1.0, 0.96, 0.9), size=0.6, name="b_key", spot=70), B + V((0, 0, 2)))
light("AREA", B + V((0, -16, 8)), 2600, col=(0.55, 0.7, 1.0), size=14, rot=(60, 0, 0), name="b_fill")
light("SUN", B + V((0, 0, 20)), 0.4, col=(0.6, 0.7, 1.0), size=3, rot=(-45, 0, 30), name="b_sun")

# ============================================================== C: the aftermath (a rig on its side in the ditch; the numbers on the shoulder)
C = V((0, 1000, 0))
plains(C, seed=5, fences=False); interstate(C)
for x in (-150, -30, 90, 210): snow_fence(C + V((x, 34, 0)), length=110, h=3.6, name="c_fence")
down = semi(C + V((6.0, -15.0, 1.3)), yaw=0, cab="#e07a2e", trailer="#f2f2ee", name="c_down", lights_on=False)
down["root"].rotation_euler = (math.radians(90), 0, math.radians(-6))
for k in range(4): cone(C + V((-6 + k * 3.5, -11.2, 0)), name="c_cone")
cop = police_car(C + V((-30.0, -10.4, 0)), yaw=0, name="c_cop")
light("POINT", C + V((-30.2, -10.4, 2.2)), 600, col=(0.2, 0.4, 1.0), size=0.2, name="c_bluelt")
drvC = Person("c_driver", at=C + V((-2.0, -21.4, 0)), yaw=-30, **DRV(4)); drvC.pose(0, "facepalm", dur=0.01); drvC.expr(0, "worried"); drvC.pose(W("Most") - 0.2, "shrug"); drvC.expr(W("straight"), "sad")
trp = Person("c_trooper", at=C + V((-10.0, -21.0, 0)), yaw=40, outfit="#5a4a2a", hair="#3a2a1e", hat="police_cap", hat_color="#3a2a1e", seed=230, patches=("tag",), tag_text="WHP")
trp.pose(0, "hold", dur=0.01); trp.liven(0, DUR, every=1.3); trp.expr(L(5), "determined")
nums = [(L(5), ["157 BLOW-OVERS", "IN 2022"], "#c8352f", -22.0), (L(6), ["98% TRUCKS", "MOSTLY EMPTY"], "#1d2a44", -14.0),
        (W("dry"), ["73% ON", "DRY PAVEMENT"], "#2f5d8a", -6.0), (W("straight") - 0.3, ["84% DRIVING", "STRAIGHT"], "#2f8a52", 2.0)]
NY = -24.0
for k, (tn, lines, col, x) in enumerate(nums):
    bd = board(C + V((x, NY, 0)), 3.6, 1.5, lines, bg=col, fg="#ffffff", emit=0.5, post=1.4, name=f"c_num{k}")
    key(bd, -1, scale=(0.01, 0.01, 0.01)); key(bd, tn - 0.1, scale=(0.01, 0.01, 0.01)); key(bd, tn + 0.25, scale=(1, 1, 1))
sun(C + V((0, 0, 40)), energy=1.9, rot=(-48, 6, 140), col=(0.95, 0.95, 1.0), name="c_sun")
light("AREA", C + V((0, -60, 40)), 30000, col=(0.92, 0.94, 1.0), size=120, rot=(45, 0, 0), name="c_fill")

# ============================================================== E: Rawlins truck stop in the wind (the lot full of light trucks waiting it out)
E = V((1000, 1000, 0))
ground(E, (900, 700), PLAINS, name="e_ground")
box((140, 80, 0.05), E + V((0, 10, -0.03)), M("#5a5a58", rough=0.85), bevel=0.0, name="e_lot")
for k in range(12): box((0.15, 16, 0.006), E + V((-33 + k * 6, 30, 0.02)), M("#e8e6df", rough=0.6), bevel=0.0, name="e_stripe")
store(E + V((-34, -12, 0)), w=22, d=12, h=5.0, sign="RAWLINS TRAVEL", col="#c8352f", name="e_store")
canopy(E + V((12, -14, 0)), w=24, d=12, h=5.6, col="#1769ff", name="e_canopy")
for k in range(4): pump(E + V((4 + k * 5.4, -14, 0)), col="#1769ff", name=f"e_pump{k}")
parked = []
for k in range(9):
    cab = ["#c8352f", "#1769ff", "#f2c230", "#2f8a52", "#7a4fd0", "#e07a2e", "#f4f4f0", "#1d2a44", "#2f8a8a"][k]
    p_ = semi(E + V((-30 + k * 6, 24, 0)), yaw=90, cab=cab, trailer="#efefe8", name=f"e_rig{k}", lights_on=(k % 3 == 0))
    sway(p_["root"], 0, DUR, amp=1.2, seed=k)
    for kp in (p_["root"].animation_data.action and rk._fcurves(p_["root"].animation_data.action)) or []:
        if kp.data_path == "rotation_euler" and kp.array_index == 2: pass
    p_["root"].rotation_euler.z = math.radians(90)
    parked.append(p_)
for p_ in parked:                                            # the sway keys reset yaw to 0: put yaw back on every key
    ad = p_["root"].animation_data
    for fc in rk._fcurves(ad.action):
        if fc.data_path == "rotation_euler" and fc.array_index == 2:
            for kp in fc.keyframe_points: kp.co.y = math.radians(90); kp.handle_left.y = kp.co.y; kp.handle_right.y = kp.co.y
for k in range(5): flag_pole(E + V((-44 + k * 3.2, -16, 0)), col=["#c8352f", "#f4f4f0", "#1769ff", "#f2c230", "#2f8a52"][k], t0=0, t1=DUR, name=f"e_flag{k}")
board(E + V((-12, -3.5, 0)), 3.6, 1.6, ["LIGHT TRUCKS", "WAIT HERE"], bg="#f2c230", fg="#111111", post=1.6, name="e_waitsign")
for k in range(8):
    rr = random.Random(k + 300); x0 = rr.uniform(-30, 30)
    tw = tumbleweed(E + V((x0, 9, 0)), r=rr.uniform(0.3, 0.55), name=f"e_tw{k}", seed=k + 20); t0_ = rr.uniform(0, 3)
    for j in range(-1, int(DUR / 3.2) + 2):
        ts = j * 3.2 + t0_
        key(tw, ts, loc=E + V((x0, 9.0, 0.45)), rot=(0, 0, 0)); key(tw, ts + 3.1, loc=E + V((x0 + rr.uniform(-2, 2), -6.0, 0.45)), rot=(-380, 0, 0))
    lin(tw)
for i, (x, y, yw) in enumerate(((-20, 7.6, 160), (-17.6, 7.0, 210), (2, 7.8, 180), (4.6, 7.2, 140), (16, 7.6, 200), (-20, -4, 20))):
    q = Person(f"e_d{i}", at=E + V((x, y, 0)), yaw=yw, **DRV(i)); q.liven(0, DUR, every=1.1)
mE = Person("kaylaE", at=E + V((9.0, 6.6, 0)), yaw=170, **KAYLA)
mE.hide(-1); mE.show(L(8) - 0.2); mE.pose(W("Rawlins"), "hips"); mE.expr(W("Rawlins"), "worried"); mE.look(W("Rawlins") + 0.3, yaw=-40)
sun(E + V((0, 0, 40)), energy=1.8, rot=(-46, 6, 150), col=(0.95, 0.95, 1.0), name="e_sun")
light("AREA", E + V((0, -60, 40)), 26000, col=(0.92, 0.94, 1.0), size=120, rot=(45, 0, 0), name="e_fill")

# ============================================================== K: Kayla's cab in the lot (she lines up a load; TruLoader on the phone, Level 2)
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
board(K + V((0.9, -0.15, 1.28)), 0.42, 0.22, ["WIND 58 MPH"], bg="#0d1220", fg="#ffb21a", emit=1.8, depth=0.02, name="k_winddisp")
box((60, 0.05, 30), K + V((30, 0, 0)), emit_mat("k_view", (0.72, 0.76, 0.82), 1.2), bevel=0.0, rot=(0, 0, 90), name="k_view")
for k in range(6):                                           # the parked rigs outside the windshield (flat silhouettes far off)
    box((2.6, 6, 4), K + V((24, -12 + k * 5, 0)), M(["#c8352f", "#1769ff", "#f2c230", "#2f8a52", "#f4f4f0", "#1d2a44"][k], rough=0.5), bevel=0.1, name="k_outrig")
light("AREA", K + V((0.2, 0, 2.45)), 30, col=(1.0, 0.9, 0.75), size=0.8, name="k_dome")
light("SUN", K + V((0, 0, 10)), 1.8, col=(0.95, 0.95, 1.0), size=2, rot=(-40, 0, 100), name="k_sun")
mK = Person("kaylaK", at=K + V((-0.1, 0.45, 0.15)), yaw=90, **KAYLA)
phK = phone(V((0, 0, 0)), screen="TruLoader", name="k_phone"); phK.scale = (1.6, 1.6, 1.6); mK.hold("R", phK, offset=(0, -0.05, 0.02))
mK.rise(0, -0.12, 0.01); mK.pose(0, "hold", side=-1, dur=0.01); mK.expr(0, "determined"); mK.look(W("lines"), yaw=-25, pitch=-20)
mK.expr(W("load", 1, W("lines")), "smug"); mK.pose(W("trip") , "hold2"); mK.expr(W("trip"), "happy")

# ============================================================== cameras (fly / orbit: fewer, longer, always moving)
KP = lambda tt: A + V((KX(tt), -7.6, 0))
# 1 hook: under the sign, Kayla's empty rig rocks toward it while a loaded rig rolls by westbound
fly(0.0, L(1), [A + V((-18.0, -10.6, 3.2)), A + V((4.0, -10.8, 4.0)), A + V((22.0, -12.0, 5.0))],
    [A + V((GX, -6.0, 5.6)), A + V((GX, -6.0, 5.0)), KP(L(1)) + V((0, 0, 2.5))], lens=[20, 20, 20], ease="linear", energy=0)
# 2 Kayla running empty: chase alongside, rising to the plains, the fences and turbines
_k = [L(1) + k * (L(2) - L(1)) / 4 for k in range(5)]
fly(_k[0], _k[-1], [KP(tt) + V(([-18, -12, -4, 4, 10][k], [-10, -13, -15, -16, -15][k], [3.2, 4.4, 6.0, 7.4, 8.0][k])) for k, tt in enumerate(_k)],
    [KP(tt) + V((-3, 0, 2.4)) for tt in _k], lens=20, ease="linear", into="cut")
# 3 the wind tunnel: along the empty trailer's wall as the arrows hit it
fly(L(2), L(3), [B + V((XE - 8.0, 17.0, 3.4)), B + V((XE - 2.0, 16.0, 4.2)), B + V((XE + 4.0, 15.0, 4.8))], [B + V((XE - 4.0, 1.3, 2.6)), B + V((XE, 1.3, 2.6)), B + V((XE + 4.0, 1.3, 2.6))], lens=[20, 20, 22], into="cut")
# 4 loaded vs empty: orbit over the x-ray trailers (weight arrows on the full one, then hers)
orbit(L(3), L(4), B + V((0, 0, 0)), 24.0, 215, 165, h0=10.0, h1=7.0, look_z=2.2, lens=20, r1=22.0)
# 5 the tip: end-on from behind, low
fly(L(4), L(5), [B + V((XE + 24.0, -16.0, 5.0)), B + V((XE + 21.0, -14.0, 4.6))], [B + V((XE, -2.0, 1.8)), B + V((XE, -3.0, 1.4))], lens=[20, 22], into="cut")
# 6 the numbers on the shoulder next to the rig on its side
fly(L(5), L(6), [C + V((-4.0, -52.0, 14.0)), C + V((-14.0, -40.0, 6.0)), C + V((-22.0, -32.0, 2.6))], [C + V((0.0, -16.0, 1.5)), C + V((-12.0, -20.0, 2.0)), C + V((-22.0, NY, 2.2))], lens=[18, 20, 22], into="cut")
fly(L(6), L(7), [C + V((-20.0, -31.5, 2.4)), C + V((-15.0, -32.0, 2.6)), C + V((-10.0, -32.0, 2.8))], [C + V((-17.0, NY, 2.2)), C + V((-14.0, NY, 2.2)), C + V((-9.0, NY, 2.2))], lens=22)
fly(L(7), L(8), [C + V((-9.0, -32.0, 2.8)), C + V((-5.0, -32.5, 2.9)), C + V((0.0, -33.0, 3.0)), C + V((8.0, -38.0, 7.0))], [C + V((-6.0, NY, 2.2)), C + V((-5.0, NY, 2.2)), C + V((2.0, NY, 2.2)), C + V((4.0, -17.0, 1.6))], lens=[22, 22, 22, 18])
# 7 the sign lights up
fly(L(8), W("When"), [A + V((GX - 22, -9.0, 3.0)), A + V((GX - 14, -8.0, 4.4)), A + V((GX - 9, -7.0, 5.0))], [A + V((GX, -6.0, 5.6)), A + V((GX, -6.0, 5.7)), A + V((GX, -6.0, 5.6))], lens=[22, 24, 26], into="cut")
# 8 Rawlins: over the lot full of trucks waiting it out
fly(W("When"), L(9), [E + V((-40.0, -40.0, 22.0)), E + V((-20.0, -26.0, 13.0)), E + V((-6.0, -4.0, 4.0))], [E + V((-6.0, 20.0, 2.0)), E + V((0.0, 18.0, 2.0)), E + V((10.0, 12.6, 1.6))], lens=[18, 18, 20], into="cut")
# 9 in the cab: she lines up a load
fly(L(9), W("Freight", 1, W("trip")), [K + V((0.3, -1.0, 1.65)), K + V((0.45, -0.75, 1.55))], [K + V((0.0, 0.3, 1.4)), K + V((-0.05, 0.42, 1.3))], lens=24, into="cut")
# 10 freight = weight on the wheels (back to the tunnel: the loaded trailer planted)
orbit(W("Freight", 1, W("trip")), L(10), B + V((XF, 0, 0)), 16.0, 210, 165, h0=4.0, h1=5.5, look_z=1.8, lens=20, r1=15.0, into="cut")
# 11 the sign's advice
fly(L(10), L(11), [A + V((GX - 18, -13.0, 2.6)), A + V((GX - 12, -12.0, 4.0)), A + V((GX - 7, -10.0, 5.2))], [A + V((GX, -6.0, 5.4)), A + V((GX, -6.0, 5.6)), A + V((GX, -6.0, 5.6))], lens=[20, 22, 24], into="cut")
# 12 payoff: crane up and back over I-80 as Kayla's loaded rig rolls steady under the sign
fly(L(11), DUR, [A + V((GX - 4, -20.0, 4.0)), A + V((GX - 16, -34.0, 14.0)), A + V((GX - 30, -52.0, 26.0))],
    [A + V((GX - 10, -7.6, 2.0)), A + V((GX, -6.0, 3.0)), A + V((GX + 20, 0.0, 2.0))], lens=[20, 18, 18])
