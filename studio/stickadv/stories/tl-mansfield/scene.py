# tl-mansfield: "The Bar Under Every Trailer" (TruLoader, Dec 21) -- the rear impact guard ("Mansfield bar"): it stops a car
# sliding under the trailer; after Jayne Mansfield's 1967 crash, federal safety officials recommended guards on every trailer;
# today FMVSS 224: bottom edge <= 560 mm (~22 in); FMVSS 223: one way to pass is resisting > 700,000 N (~157,000 lb); guards are
# permanently labeled. Challenge hook, Level 0. Voice: ElevenLabs Jett. Dawn yard, x-ray stage, 1967 night road, office, test lab.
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
day_sky(top=(0.30, 0.45, 0.85), horizon=(1.0, 0.78, 0.55), warm=0.35, strength=1.0)      # dawn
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

GUARD = M("#d8dde3", rough=0.3, metal=0.8)
def guard(rear_x, y, z0=0.0, name="guard", col=None, glow=None):
    """the rear impact guard: a horizontal steel tube ~0.5-0.65 m off the ground + two struts up to the trailer rail"""
    m = col or GUARD
    P = [box((0.16, 2.3, 0.16), V((rear_x + 0.12, y, z0 + 0.48)), m, bevel=0.02, name=name + "_bar")]
    for sy in (-0.75, 0.75):
        P.append(box((0.1, 0.1, 0.42), V((rear_x + 0.18, y + sy, z0 + 0.62)), m, bevel=0.01, name=name + "_strut"))
        P.append(box((0.5, 0.08, 0.08), V((rear_x + 0.42, y + sy, z0 + 0.98)), m, bevel=0.01, rot=(0, -40, 0), name=name + "_brace"))
    for k in range(6):                                   # red/white conspicuity tape on the bar
        P.append(box((0.01, 0.36, 0.1), V((rear_x + 0.035, y - 0.95 + k * 0.38, z0 + 0.51)),
                     emit_mat(name + ("_tr" if k % 2 else "_tw"), (1.0, 0.1, 0.08) if k % 2 else (1, 1, 1), 0.6), bevel=0.0, name=name + "_tape"))
    if glow:
        g = box((0.02, 2.36, 0.22), V((rear_x + 0.02, y, z0 + 0.45)), emit_mat(name + "_glow", (1.0, 0.82, 0.2), 1.4), bevel=0.0, name=name + "_hl")
        vis(g, glow); P.append(g)
    return P

ROSA = dict(outfit="#1769ff", hair="#2a1a12", hair_style="bun", hat="cap", hat_color="#f2c230", seed=121, patches=("tag",), tag_text="ROSA", trim="#1d2a44")
KID = dict(outfit="#f28c28", hair="#3a2a1e", hair_style="short", hat=None, seed=122, patches=("tag",), tag_text="TRAINEE", trim="#1d2a44")
ASPH = M("#3a3c40", rough=0.85)

# ============================================================== A: the dawn yard (pre-trip at the back of Rosa's trailer)
A = V((0, 0, 0))
ground(A, (700, 500), M("#5a7a44", rough=0.95), name="a_ground")
box((160, 70, 0.04), A + V((0, 8, 0)), ASPH, bevel=0.0, name="a_lot")
for k in range(12): box((0.12, 14, 0.005), A + V((-40 + k * 7.5, 12, 0.045)), M("#e8e6df", rough=0.6), bevel=0.0, name="a_stall")
warehouse(A + V((0, 36, 0)), w=90, d=24, h=11, col="#8a6a52", doors=8, sign="NORTHGATE FREIGHT", name="a_wh")
HX = 10.0                                              # hero rig root x -> trailer rear at HX - 13.6
REAR = A.x + HX - 13.6
hero = semi(A + V((HX, 0, 0)), yaw=0, cab="#1769ff", trailer="#eeeee8", name="a_hero", lights_on=False)
for p in guard(REAR, A.y, name="a_g", glow=[(W("rear") - 0.1, W("crash") + 0.6), (W("twenty-two") - 0.1, L(7))]): pass
for j, (yy, cab) in enumerate([(7.5, "#c8352f"), (15.0, "#2f8a52"), (-9.0, "#f2c230")]):
    semi(A + V((HX + (2 if j % 2 else -1), yy, 0)), yaw=0, cab=cab, trailer="#dcdcd4", name=f"a_rig{j}", lights_on=j == 2)
for k in range(5): cone(A + V((REAR - 3.0 - k * 2.2, -3.6, 0)), name=f"a_cone{k}")
for k in range(4): street_lamp(A + V((-30 + k * 22, -14, 0)), h=8, yaw=90, lit=True, name=f"a_lamp{k}")
for k in range(16):
    rr = random.Random(k + 9); tree(A + V((-70 + k * 9 + rr.uniform(-2, 2), 58 + rr.uniform(0, 10), 0)), h=rr.uniform(7, 11), seed=k, col=rr.choice(["#2f6a2a", "#3f5a2a"]))
rosa = Person("rosa", at=A + V((REAR - 1.3, -2.5, 0)), yaw=300, **ROSA)
kid = Person("kid", at=A + V((REAR - 1.1, 1.9, 0)), yaw=330, **KID)
clip = box((0.22, 0.02, 0.3), V((0, 0, 0)), M("#8a6440", rough=0.6), bevel=0.0, name="a_clip", origin="center"); rosa.hold("R", clip, offset=(0, -0.05, 0))
rosa.pose(0, "hold", side=-1, dur=0.01); rosa.expr(0, "happy")
kid.expr(0, "neutral"); kid.turn(W("taps") - 0.3, 120); kid.pose(W("taps") - 0.2, "point"); kid.look(W("taps"), yaw=0, pitch=-25)
kid.turn(W("What's") - 0.2, 330); kid.look(W("What's"), yaw=0, pitch=0); kid.expr(W("What's"), "worried")
rosa.pose(W("rear") - 0.1, "point"); rosa.expr(W("rear"), "determined"); rosa.look(W("rear"), yaw=-60, pitch=-20)
rosa.pose(W("crash") + 0.3, "hold", side=-1)
# back in the yard at the end: the trainee crouches to read the label; Rosa nods
tc = W("crouches")
kid.walk(L(8), tc - 0.1, to=A + V((REAR - 0.9, 1.3, 0))); kid.turn(tc - 0.1, 110); kid.rise(tc - 0.1, -0.42, dur=0.5); kid.lean_to(tc - 0.1, pitch=25); kid.look(tc, yaw=0, pitch=-30); kid.expr(W("label"), "stare")
kid.rise(W("So", 1, tc) - 0.2, 0.0, dur=0.4); kid.lean_to(W("So", 1, tc) - 0.2, pitch=0); kid.expr(W("name", 1, tc), "grin"); kid.turn(W("name", 1, tc) - 0.2, 300); kid.look(W("name", 1, tc), yaw=0, pitch=10)
rosa.look(W("nods") - 0.05, pitch=18, dur=0.18); rosa.look(W("nods") + 0.2, pitch=-6, dur=0.18); rosa.look(W("nods") + 0.45, pitch=10, dur=0.2)
rosa.expr(W("Mansfield", 2) - 0.2 if True else 0, "grin"); rosa.pose(W("Mansfield", 2) - 0.2, "point")
lab = board(V((REAR - 0.01, A.y + 0.55, 0.42)), 0.42, 0.13, ["REAR IMPACT GUARD", "FMVSS 223"], yaw=-90, bg="#f4f4f0", fg="#1d2a44", emit=0.3, post=0.0, name="a_label")
name_b = board(A + V((REAR - 2.0, -5.5, 0)), 4.6, 1.3, ["THE MANSFIELD BAR"], bg="#1d2a44", fg="#f2c230", emit=1.2, post=1.6, name="a_name"); pop(name_b, W("Mansfield", 2) - 0.1)
# 22 inches: a measuring pole beside the bar
pole = box((0.06, 0.06, 0.56), V((REAR - 0.05, A.y - 0.15, 0.0)), M("#f2c230", rough=0.5), bevel=0.0, name="a_rule")
for k in range(6): box((0.07, 0.065, 0.012), V((REAR - 0.05, A.y - 0.15, 0.1 * k + 0.05)), M("#1b1d22", rough=0.5), bevel=0.0, name="a_tick")
inch = board(A + V((REAR - 0.15, 0.0, 0)), 0.55, 0.22, ["≤ 22 IN"], yaw=-90, bg="#3a2a06", fg="#f2c230", emit=1.2, post=0.7, name="a_22")
vis(pole, [(W("twenty-two") - 0.6, L(7))]); vis(inch, [(W("twenty-two") - 0.1, L(7))])
for i in range(7):
    q = Person(f"a_p{i}", at=A + V((-22 + i * 6.5, 22 + (i % 2) * 3, 0)), yaw=random.Random(i).uniform(150, 210),
               outfit=["#c8352f", "#2f8a52", "#f2c230", "#7a4fd0", "#1d2a44", "#f4f4f0", "#e06a2a"][i], hair="#3a2a1e",
               hat=[None, "cap", "hardhat", None, "cap", "hardhat", None][i], hat_color="#f2c230", seed=700 + i, patches=())
    q.liven(0, DUR, every=1.1)
sun(A + V((0, 0, 40)), energy=2.6, rot=(-72, 8, 115), col=(1.0, 0.82, 0.62), name="a_sun")
light("AREA", A + V((-20, -40, 25)), 6000, col=(0.75, 0.82, 1.0), size=90, rot=(55, 0, 0), name="a_fill")
light("AREA", A + V((REAR - 4, -4, 3)), 900, col=(1.0, 0.92, 0.8), size=4, rot=(70, 0, -70), name="a_rearfill")

# ============================================================== B: the x-ray side view (no guard: the hood slips under the deck)
B = V((1000, 0, 0))
box((90, 60, 0.05), B + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="b_floor")
for k in range(23): box((0.03, 60, 0.004), B + V((-44 + k * 4, 0, 0)), emit_mat("b_grid", (0.2, 0.55, 1.0), 0.8), bevel=0.0, name="b_grid")
xm = bpy.data.materials.new("b_xray"); xm.use_nodes = True; xb = xm.node_tree.nodes["Principled BSDF"]
xb.inputs["Base Color"].default_value = (0.55, 0.8, 1.0, 1); xb.inputs["Alpha"].default_value = 0.25; xb.inputs["Roughness"].default_value = 0.15
try: xm.surface_render_method = "BLENDED"
except Exception: pass
rigB = semi(B + V((13.6, 0, 0)), yaw=0, cab="#1769ff", trailer="#eeeee8", name="b_van", lights_on=False)
for ch in rigB["root"].children_recursive:
    if ch.type == "MESH" and (ch.name.endswith("_van") or "_doors" in ch.name or "_icc" in ch.name): ch.data.materials.clear(); ch.data.materials.append(xm)
REARB = B.x
car = pickup(V((REARB - 9.0, B.y, 0)), yaw=0, col="#c8352f", name="b_car", beams=False)
t3 = L(3); tstop = W("windshield") + 0.1
key(car["root"] if isinstance(car, dict) else car, -1, loc=V((REARB - 9.0, B.y, 0)))
key(car["root"] if isinstance(car, dict) else car, t3 + 0.2, loc=V((REARB - 9.0, B.y, 0)))
key(car["root"] if isinstance(car, dict) else car, tstop, loc=V((REARB - 3.4, B.y, 0)))       # stops with the hood under the deck (no contact shown)
deck = box((0.04, 2.7, 0.06), V((REARB - 0.02, B.y, 1.03)), emit_mat("b_edge", (1.0, 0.2, 0.15), 5.0), bevel=0.0, name="b_edge")
vis(deck, [(W("edge") - 0.1, L(4))])
warn = board(V((REARB - 3.0, B.y - 3.2, 0)), 3.6, 0.9, ["WINDSHIELD HEIGHT"], bg="#3a0f14", fg="#ff6a5a", emit=1.4, post=1.9, name="b_warn"); pop(warn, W("windshield") - 0.1)
aim(light("SPOT", B + V((-6, -14, 10)), 3600, col=(1.0, 0.96, 0.9), size=0.6, name="b_key", spot=70), V((REARB, B.y, 1)))
light("AREA", B + V((0, -16, 8)), 2400, col=(0.55, 0.7, 1.0), size=14, rot=(60, 0, 0), name="b_fill")

# ============================================================== C: 1967, a night two-lane highway (a car behind a trailer; no crash shown)
C = V((0, 1000, 0))
ground(C, (900, 500), M("#20301e", rough=0.95), name="c_ground")
road(C + V((0, 0, 0)), length=700, width=7.4, name="c_road")
for x in range(-300, 320, 45): utility_pole(C + V((x, -9, 0)), h=8)
for k in range(30):
    rr = random.Random(k + 40); pine(C + V((-300 + k * 21 + rr.uniform(-5, 5), (16 + rr.uniform(0, 30)) * (1 if k % 2 else -1), 0)), h=rr.uniform(7, 12))
CX = lambda tt: -120 + 18 * tt
rigC = semi(C + V((CX(0), -1.9, 0)), yaw=0, cab="#5a4a3a", trailer="#bdb8a8", name="c_rig", lights_on=True, tape=False)
key(rigC["root"], -1, loc=C + V((CX(-1), -1.9, 0))); key(rigC["root"], DUR + 1, loc=C + V((CX(DUR + 1), -1.9, 0))); lin(rigC["root"])
carC = pickup(C + V((CX(0) - 30, -1.9, 0)), yaw=0, col="#e8e0c8", name="c_car", beams=True)
cr = carC["root"] if isinstance(carC, dict) else carC
key(cr, -1, loc=C + V((CX(-1) - 30, -1.9, 0))); key(cr, DUR + 1, loc=C + V((CX(DUR + 1) - 30, -1.9, 0))); lin(cr)
yr = board(C + V((CX(L(4)) - 10, -7.5, 0)), 2.6, 1.0, ["1967"], bg="#1a1408", fg="#f2c230", emit=1.6, post=1.6, name="c_1967"); pop(yr, W("1967") - 0.15)
night_light = sun(C + V((0, 0, 40)), energy=1.6, rot=(-60, 0, 210), col=(0.55, 0.65, 1.0), name="c_moon")
light("AREA", C + V((CX(L(4)) - 15, -20, 14)), 5200, col=(0.5, 0.6, 1.0), size=40, rot=(55, 0, 0), name="c_fill")

# ============================================================== D: the federal safety office (officials call for a guard on every trailer)
D = V((1000, 1000, 0))
box((30, 30, 0.05), D + V((0, 0, -0.05)), M("#6a5a4a", rough=0.6), bevel=0.0, name="d_floor")
box((30, 0.3, 7), D + V((0, 6.0, 0)), M("#8a7e6c", rough=0.8), bevel=0.0, name="d_wall")
for k in range(3): box((2.0, 0.1, 2.6), D + V((-8 + k * 8, 5.8, 2.2)), emit_mat("d_win", (0.9, 0.95, 1.0), 0.6), bevel=0.0, name="d_window")
rec = board(D + V((0, 5.6, 0)), 5.4, 1.8, ["RECOMMENDED:", "A STRONG GUARD", "ON EVERY TRAILER"], bg="#1d2a44", fg="#f4f4f0", emit=0.8, post=1.4, name="d_rec"); pop(rec, W("guard", 1, L(5)) - 0.3)
desk(D + V((0, 1.0, 0)), w=3.6, d=1.2)
off = []
for i in range(4):
    q = Person(f"d_off{i}", at=D + V((-4.5 + i * 3.0, -0.6 + (i % 2) * 0.4, 0)), yaw=180 + (-20 + i * 13),
               outfit=["#2a2c30", "#3a4a6a", "#4a3a2a", "#2a2c30"][i], hair=["#3a2a1e", "#9a9a9a", "#2a1a12", "#5a4030"][i], hat=None, seed=760 + i, patches=("tie",))
    q.liven(0, DUR, every=1.2); off.append(q)
off[1].pose(W("called") - 0.1, "point"); off[1].expr(W("called"), "determined")
light("AREA", D + V((0, -6, 6)), 700, col=(1.0, 0.95, 0.88), size=10, rot=(50, 0, 0), name="d_key")
light("AREA", D + V((0, 3, 6.5)), 300, col=(0.85, 0.9, 1.0), size=12, rot=(0, 0, 0), name="d_top")

# ============================================================== E: the test lab (a hydraulic ram pushes on a guard; > 150,000 lb)
E = V((2000, 0, 0))
box((60, 40, 0.05), E + V((0, 0, -0.05)), M("#7a7c80", rough=0.6, spec=0.5), bevel=0.0, name="e_floor")
box((60, 0.4, 12), E + V((0, 10, 0)), M("#4a5058", rough=0.8), bevel=0.0, name="e_wall")
for k in range(4): box((0.4, 0.4, 5.5), E + V((-3.4 + k * 2.26, 0.9, 0)), M("#1d2a44", rough=0.5, metal=0.4), bevel=0.02, name="e_frame")
box((8.0, 0.5, 0.5), E + V((0, 0.9, 5.3)), M("#1d2a44", rough=0.5, metal=0.4), bevel=0.02, name="e_frame_top")
guard(E.x - 0.2, E.y + 0.9, name="e_g", col=M("#d8dde3", rough=0.3, metal=0.8))       # the guard on the test frame (bar faces -X)
ram = cyl(0.3, 2.4, E + V((-3.0, 0.9, 0.56)), M("#c8352f", rough=0.35, metal=0.6), rot=(0, 90, 0), name="e_ram")
rod = cyl(0.12, 1.4, E + V((-1.2, 0.9, 0.56)), CHROME if 'CHROME' in globals() else M("#e8e8e8", metal=1.0, rough=0.15), rot=(0, 90, 0), name="e_rod")
pad = box((0.15, 1.8, 0.5), E + V((-0.25, 0.9, 0.31)), M("#2a2c30", rough=0.5), bevel=0.02, name="e_pad")
tr = W("rams")
for o, x0 in ((rod, -1.2), (pad, -0.25)):
    key(o, -1, loc=E + V((x0 - 0.5, 0.9, o.location.z - E.z))); key(o, tr, loc=E + V((x0 - 0.5, 0.9, o.location.z - E.z)))
    key(o, tr + 1.0, loc=E + V((x0, 0.9, o.location.z - E.z)))
read = board(E + V((-2.6, 2.6, 0)), 3.2, 1.2, ["PUSH:", "157,000 LB"], bg="#0f2a14", fg="#5ff07a", emit=1.4, post=0.4, name="e_read"); pop(read, W("hundred", 1, tr) - 0.2)
for i in range(3):
    q = Person(f"e_tech{i}", at=E + V((-6.0 + i * 1.9, 3.2 + (i % 2) * 0.5, 0)), yaw=-10 + i * 10, outfit=["#f4f4f0", "#1769ff", "#f4f4f0"][i],
               hair="#3a2a1e", hat=["hardhat", None, "hardhat"][i], hat_color="#f2c230", seed=780 + i, patches=("tag",), tag_text="TEST")
    q.liven(0, DUR, every=1.1)
light("AREA", E + V((-4, -8, 8)), 1800, col=(1.0, 0.96, 0.9), size=12, rot=(55, 0, 0), name="e_key")
light("AREA", E + V((2, 4, 9)), 1600, col=(0.7, 0.8, 1.0), size=10, rot=(20, 0, 0), name="e_back")

# ============================================================== cameras (az 0 = camera on the -Y side of the centre; 90 = +X side)
G = A + V((REAR, 0, 0))
# 1 hook: low glide along the back of the trailer into the guard
fly(0.0, L(1), [G + V((-7.0, -1.2, 1.0)), G + V((-4.0, -0.6, 0.75)), G + V((-2.0, -0.2, 0.6))],
    [G + V((0.0, 0.0, 0.8)), G + V((0.1, 0.0, 0.6)), G + V((0.12, 0.0, 0.55))], lens=[18, 20, 22], ease="glide", energy=0)
# 2 dawn pre-trip: wide over the yard to Rosa + the trainee at the rear
fly(L(1), W("What's") - 0.1, [G + V((-14.0, -12.0, 6.0)), G + V((-9.0, -8.0, 3.2)), G + V((-6.0, -5.0, 2.0))],
    [G + V((-1.6, -0.4, 1.0)), G + V((-1.6, -0.3, 1.0)), G + V((-1.4, 0.2, 0.9))], lens=[18, 20, 22], into="cut", energy=0)
orbit(W("What's") - 0.1, L(2), G + V((-1.1, 1.9, 0)), 2.6, 300, 330, h0=1.5, h1=1.4, look_z=1.3, lens=22, into="cut")
# 3 Rosa explains; the guard glows
orbit(L(2), L(3), G + V((-1.0, -1.2, 0)), 4.8, 290, 260, h0=1.3, h1=1.0, look_z=0.9, lens=20, into="cut")
# 4 x-ray: without the guard the car's hood slides under the deck (stops before any contact)
fly(L(3), L(4), [V((REARB - 6.0, B.y - 11.0, 1.8)), V((REARB - 3.0, B.y - 9.0, 1.5)), V((REARB - 1.0, B.y - 7.5, 1.4))],
    [V((REARB - 5.0, B.y, 0.9)), V((REARB - 2.0, B.y, 1.0)), V((REARB - 0.5, B.y, 1.05))], lens=[20, 22, 24], into="cut", energy=0)
# 5 1967: following the old rig at night, the car's headlights behind it
CP = lambda tt: C + V((CX(tt), -1.9, 0))
_c = [L(4) + k * (L(5) - L(4)) / 3 for k in range(4)]
fly(_c[0], _c[-1], [CP(tt) + V(([-58, -54, -50, -46][k], [-8, -7, -6, -5][k], [3.2, 2.8, 2.5, 2.2][k])) for k, tt in enumerate(_c)],
    [CP(tt) + V((-20, 0, 1.2)) for tt in _c], lens=20, ease="linear", into="cut", energy=0)
# 6 the office: officials call for a guard on every trailer
fly(L(5), L(6), [D + V((-6.0, -9.0, 2.4)), D + V((-2.0, -8.0, 2.2)), D + V((2.5, -7.5, 2.4))],
    [D + V((0, 3.0, 1.8)), D + V((0, 4.0, 2.0)), D + V((0, 5.0, 2.2))], lens=[20, 22, 22], into="cut", energy=0)
# 7 22 inches: low on the bar with the measuring pole
fly(L(6), L(7), [G + V((-3.2, -2.2, 0.5)), G + V((-2.6, -1.0, 0.45)), G + V((-2.4, 0.4, 0.5))], [G + V((0.0, -0.6, 0.4)), G + V((0.0, 0.0, 0.4)), G + V((0.0, 0.6, 0.45))], lens=[20, 22, 22], into="cut", energy=0)
# 8 the test lab: the ram pushes, the readout pops
fly(L(7), L(8), [E + V((-9.0, -8.0, 2.4)), E + V((-5.0, -6.5, 1.6)), E + V((-2.5, -5.0, 1.2))],
    [E + V((-1.5, 0.9, 0.8)), E + V((-1.0, 0.9, 0.7)), E + V((-2.0, -1.0, 1.4))], lens=[20, 22, 22], into="cut", energy=0)
# 9 back in the yard: the trainee crouches at the label
fly(L(8), L(9), [G + V((-2.8, -0.8, 0.9)), G + V((-2.0, -0.4, 0.7)), G + V((-1.5, -0.1, 0.6))], [G + V((0.0, 0.7, 0.5)), G + V((0.05, 0.6, 0.45)), G + V((0.05, 0.55, 0.45))], lens=[20, 22, 24], into="cut", energy=0)
# 10 payoff: Rosa nods, crane up over the rig as THE MANSFIELD BAR pops
fly(L(9), DUR, [G + V((-6.0, -6.0, 1.7)), G + V((-9.0, -9.0, 3.5)), G + V((-13.0, -12.0, 7.0))],
    [G + V((-1.6, -2.0, 1.2)), G + V((-1.6, -3.0, 1.3)), G + V((-1.0, -2.5, 1.0))], lens=[22, 20, 18], into="cut", energy=0)
