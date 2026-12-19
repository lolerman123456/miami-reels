# tl-tvboard: "The Load Board That Was a TV" (TruLoader, Dec 19) -- index cards on a truck-stop cork board (where "load board"
# comes from) -> 1978 Dial-A-Truck monitor at the Jubitz truck stop in Portland -> driver calls dispatcher -> dispatcher calls the
# number -> 200+ truck stops in 42 states in seven years -> office computers -> phones -> several boards today -> TruLoader (Level 4,
# Method D). Story engine. Voice: ElevenLabs Jett. Night 1978 truck stop + interiors (new look vs the last three daylight videos).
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
night_sky(strength=1.0, tint=(0.04, 0.05, 0.12))
rk.CAM_ENERGY = 24.0; rk.CAM_EASE = "flow"
t = W

def vis(ob, windows, kids=True):
    obs = [ob] + (list(ob.children_recursive) if kids else [])
    for o in obs:
        key(o, -1, hide=True)
        for a, b in windows: key(o, a, hide=False); key(o, b, hide=True)
    rk._const(obs)

def pop(ob, t0, dur=0.22):
    key(ob, -1, scale=(0.01, 0.01, 0.01)); key(ob, t0 - 0.01, scale=(0.01, 0.01, 0.01)); key(ob, t0 + dur, scale=(1, 1, 1))

RETRO = ["#e07a2e", "#8a5a2a", "#d9a53a", "#6a7a3a", "#b8452a", "#4a6a7a"]       # 1970s cab colours
RAY = dict(outfit="#8a5a2a", hair="#5a3a22", hair_style="short", hat="cap", hat_color="#e07a2e", seed=51, patches=("tag",), tag_text="RAY", trim="#d9a53a")
GUS = dict(outfit="#d9a53a", hair="#7a7a7a", hair_style="short", hat=None, seed=52, patches=("tag",), tag_text="DISPATCH", trim="#6a3424")
NINA = dict(outfit="#1769ff", hair="#2a1a12", hair_style="bun", hat="headset", hat_color="#1b1d22", seed=53, patches=("tag",), tag_text="DISPATCH", trim="#f4f4f0")
FOLK70 = lambda i: dict(outfit=["#6a7a3a", "#b8452a", "#4a6a7a", "#d9a53a", "#8a5a2a"][i % 5], hair=["#3a2a1e", "#7a4a2a", "#5a5a5a", "#c8a060"][i % 4],
                        hat=["flatcap", "cap", None, "fedora", "cap"][i % 5], hat_color=["#6a3424", "#e07a2e", "#1d2a44"][i % 3], seed=300 + i, patches=())

def crt(at, lines, yaw=0.0, name="crt", w=1.15, h=0.9, on_t=None, frame="#5a3a22"):
    """a 1970s TV monitor (wood-grain case, curved green screen) facing -Y at yaw 0; returns (root, screen)"""
    o = V(at); P = [box((w + 0.25, 0.75, h + 0.25), o, M(frame, rough=0.5), bevel=0.08, name=name + "_case"),
                    box((w * 0.94, 0.02, h * 0.9), o + V((0, -0.385, 0.12)), M("#0a120c", rough=0.2, spec=0.8), bevel=0.04, name=name + "_glass")]
    for k in range(2): P.append(cyl(0.05, 0.03, o + V((w / 2 + 0.03, -0.39, 0.25 + k * 0.3)), M("#c9ccd2", rough=0.3, metal=0.8), rot=(90, 0, 0), seg=14, name=name + "_knob"))
    scr = board(o + V((0, -0.38, 0.12 + 0.02)), w * 0.86, h * 0.8, lines, bg="#05140a", fg="#5ff07a", emit=1.8, depth=0.01, frame="#05140a", name=name + "_scr")
    P.append(scr)
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    if on_t is not None: vis(scr, [(on_t, DUR + 1)])
    return g, scr

def cork(at, w=2.6, h=1.6, n=28, name="cork", seed=4):
    rr = random.Random(seed); o = V(at)
    P = [box((w + 0.16, 0.08, h + 0.16), o, M("#6a4a2a", rough=0.6), bevel=0.02, name=name + "_frame"),
         box((w, 0.04, h), o + V((0, -0.04, 0.08)), M("#b88a5a", rough=0.95), bevel=0.0, name=name)]
    cards = []
    for k in range(n):
        cx = rr.uniform(-w / 2 + 0.2, w / 2 - 0.2); cz = rr.uniform(0.25, h - 0.15)
        c = box((0.26, 0.01, 0.17), o + V((cx, -0.07, cz)), M(rr.choice(["#f4f2ec", "#f2e6a0", "#f4f2ec", "#e8f0f4"]), rough=0.8), bevel=0.0, rot=(0, rr.uniform(-12, 12), 0), name=name + "_card")
        for j in range(3): box((0.18 - j * 0.03, 0.002, 0.012), o + V((cx, -0.077, cz + 0.11 - j * 0.04)), M("#2a3a6a", rough=0.6), bevel=0.0, name=name + "_ink")
        ball(0.014, o + V((cx, -0.08, cz + 0.15)), M(rr.choice(["#c8352f", "#1769ff", "#2f8a52"]), rough=0.3), name=name + "_pin")
        cards.append(c)
    return group(name, P, at=o), cards

def payphone(at, name="payphone"):
    o = V(at); P = [box((0.42, 0.24, 0.62), o + V((0, 0, 1.15)), M("#9aa0a6", rough=0.3, metal=0.8), bevel=0.04, name=name),
                    box((0.3, 0.02, 0.22), o + V((0, -0.125, 1.45)), M("#1b1d22", rough=0.4), bevel=0.0, name=name + "_dial"),
                    box((0.07, 0.1, 0.3), o + V((-0.17, -0.12, 1.25)), M("#1b1d22", rough=0.4), bevel=0.02, name=name + "_hook"),
                    box((0.5, 0.3, 0.9), o + V((0, 0.02, 1.0)), M("#3a3d44", rough=0.4, metal=0.4), bevel=0.03, name=name + "_hood")]
    return group(name, P, at=o)

def receiver(name):
    return group(name, [box((0.05, 0.05, 0.24), V((0, 0, -0.12)), M("#1b1d22", rough=0.4), bevel=0.02, name=name + "_h", origin="bottom"),
                        ball(0.045, V((0, 0, 0.12)), M("#1b1d22", rough=0.4), name=name + "_e"), ball(0.045, V((0, 0, -0.12)), M("#1b1d22", rough=0.4), name=name + "_m")], at=V((0, 0, 0)))

EAR = V((-0.2, -0.06, 1.5))            # the right hand at the ear (char frame; R = -x side)

# ============================================================== A: the truck stop at night, 1978 (neon, pumps, 70s rigs)
A = V((0, 0, 0))
ground(A, (600, 500), M("#2a2a2c", rough=0.85), name="a_lot")
store(A + V((0, 12, 0)), w=26, d=14, h=5.2, sign="TRUCK STOP", col="#e07a2e", name="a_store")
board(A + V((-15, 4, 0)), 4.6, 1.6, ["DIESEL", "EAT  ·  SHOWERS"], bg="#b8452a", fg="#fff2c0", emit=2.4, post=6.0, name="a_neon")
canopy(A + V((-26, -6, 0)), w=20, d=10, h=5.4, col="#d9a53a", name="a_canopy")
for o in bpy.data.objects:
    if o.name.startswith("a_canopy_area"): o.data.energy = 380
for m in bpy.data.materials:
    if m.name.startswith("a_canopy_led") and m.use_nodes:
        for n in m.node_tree.nodes:
            if "Emission Strength" in n.inputs: n.inputs["Emission Strength"].default_value = 3.0
for k in range(4): pump(A + V((-33 + k * 4.8, -6, 0)), col="#b8452a", label="DIESEL", name=f"a_pump{k}")
for k in range(7):
    semi(A + V((14 + k * 5.2, -4, 0)), yaw=90, cab=RETRO[k % len(RETRO)], trailer="#e8e2d2", name=f"a_rig{k}", lights_on=(k % 2 == 0))
rigR = semi(A + V((-26, -10.0, 0)), yaw=180, cab="#e07a2e", trailer="#e8e2d2", name="a_ray", lights_on=True)
for x in (-40, -8, 10, 40):
    street_lamp(A + V((x, -16, 0)), h=7.5, yaw=90, lit=True, name="a_lamp"); light("POINT", A + V((x, -13.8, 7.0)), 1400, col=(1.0, 0.75, 0.45), size=0.4, name="a_lampL")
rayA = Person("rayA", at=A + V((-30.5, -4.9, 0)), yaw=200, **RAY)
rayA.pose(0, "hold", dur=0.01); rayA.expr(0, "neutral"); rayA.pose(W("fuel") - 0.1, "reach"); rayA.expr(W("fuel"), "whistle" if False else "happy")
light("POINT", A + V((-26, -6, 5.0)), 500, col=(1.0, 0.85, 0.6), size=2, name="a_canopyL")
light("POINT", A + V((0, 4.8, 3.0)), 1800, col=(1.0, 0.8, 0.5), size=3, name="a_storeL")
moon(A + V((-150, 300, 140)), r=9)
light("SUN", A + V((0, 0, 40)), 1.6, col=(0.6, 0.7, 1.0), size=3, rot=(-35, 0, 160), name="a_moonlight")
light("AREA", A + V((0, -40, 30)), 9000, col=(0.5, 0.6, 1.0), size=80, rot=(50, 0, 0), name="a_fill")

# ============================================================== B: the lobby (cork board of cards, the Dial-A-Truck TV, payphones)
B = V((1000, 0, 0))
for i in range(14):
    for j in range(10): box((1.0, 1.0, 0.02), B + V((-7 + i * 1.0, -5 + j * 1.0, -0.02)), M("#c8823a" if (i + j) % 2 else "#e8d8b0", rough=0.45), bevel=0.0, name="b_tile")
box((14, 0.25, 4.2), B + V((0, 4.4, 0)), M("#7a5a3a", rough=0.6), bevel=0.0, name="b_wall")
for k in range(28): box((0.03, 0.02, 4.0), B + V((-7 + k * 0.5, 4.26, 0.1)), M("#5a3e26", rough=0.7), bevel=0.0, name="b_panel")
for sx in (-1, 1): box((0.25, 10, 4.2), B + V((sx * 7, 0, 0)), M("#7a5a3a", rough=0.6), bevel=0.0, name="b_side")
box((14, 10, 0.1), B + V((0, 0, 4.2)), M("#e8e2d2", rough=0.8), bevel=0.0, name="b_ceiling")
cg, cards = cork(B + V((-3.6, 4.25, 1.0)), w=2.8, h=1.7, n=30, name="b_cork")
board(B + V((-3.6, 4.22, 2.95)), 2.0, 0.36, ["LOAD BOARD"], bg="#f2e6a0", fg="#3a2a1e", depth=0.02, name="b_corklabel")
for k, c in enumerate(cards[:10]): pop(c, L(1) + 0.25 + k * 0.12, 0.12)
tv, scr = crt(B + V((2.0, 4.0, 2.25)), ["DIAL-A-TRUCK", "PDX > MPLS  VAN", "PDX > DEN   REEFER", "CALL 555-0142"], name="b_tv", on_t=W("monitor") + 0.1)
scr2 = board(B + V((2.0, 3.62, 2.39)), 0.99, 0.72, ["DIAL-A-TRUCK", "PDX > SLC   FLAT", "PDX > BOI   VAN", "CALL 555-0187"], bg="#05140a", fg="#5ff07a", emit=1.8, depth=0.01, frame="#05140a", name="b_tv_scr2")
vis(scr2, [(W("deal") - 0.2, L(6))] + [(W("TV", 1, W("started")) + 0.6, DUR + 1)])
vis(scr, [(W("monitor") + 0.1, W("deal") - 0.2), (L(6), W("TV", 1, W("started")) + 0.6)])
box((0.8, 0.5, 0.04), B + V((2.0, 4.15, 1.7)), M("#5a3a22", rough=0.5), bevel=0.01, name="b_tvshelf")
tvglow = light("POINT", B + V((2.0, 3.0, 2.3)), 220, col=(0.35, 1.0, 0.5), size=0.3, name="b_tvglow")
key(tvglow, -1, energy=0.0); key(tvglow, W("monitor") + 0.05, energy=0.0); key(tvglow, W("monitor") + 0.25, energy=220.0)
board(B + V((5.6, 4.22, 2.6)), 0.9, 1.1, ["1978"], bg="#f4f2ec", fg="#c8352f", depth=0.02, name="b_calendar")
for k in range(2): payphone(B + V((4.4 + k * 1.0, 4.15, 0)), name=f"b_phone{k}")
for k in range(4):
    cyl(0.25, 0.08, B + V((-6.0 + k * 1.2, -2.0, 0.72)), M("#b8452a", rough=0.4), seg=20, name="b_stool"); cyl(0.05, 0.72, B + V((-6.0 + k * 1.2, -2.0, 0)), M("#c9ccd2", rough=0.3, metal=0.8), seg=10, name="b_stoolleg")
box((5.4, 0.8, 1.05), B + V((-4.2, -2.9, 0)), M("#b8452a", rough=0.45), bevel=0.04, name="b_counter")
box((5.6, 0.9, 0.06), B + V((-4.2, -2.9, 1.05)), M("#e8e2d2", rough=0.3), bevel=0.01, name="b_countertop")
rayB = Person("rayB", at=B + V((2.6, 1.6, 0)), yaw=165, **RAY)
rcv = receiver("b_rcv"); rayB.hold("R", rcv, offset=(0, 0, 0))
rayB.pose(0, "hips", dur=0.01); rayB.expr(0, "neutral"); rayB.look(0, pitch=14)
rayB.hide(-1); rayB.show(L(3) - 0.2); rayB.hide(L(5))
rayB.look(W("check"), pitch=16); rayB.expr(W("check"), "smug")
rayB.walk(W("call") - 0.1, W("call") + 1.0, B + V((4.3, 3.3, 0)), hz=2.0); rayB.hand_to(W("call") + 1.0, "R", EAR); rayB.say(W("There's"), L(5) - 0.1)
rayB.turn(W("There's") - 0.2, 150); rayB.expr(W("Minneapolis"), "grin")
crowdB = []
for i, (x, y, yw) in enumerate(((0.9, 1.2, 190), (-0.4, 1.8, 175), (-1.8, 1.6, 170), (-5.8, 0.2, 200), (-5.4, -1.4, 20))):
    q = Person(f"b_d{i}", at=B + V((x, y, 0)), yaw=yw, **FOLK70(i)); q.liven(0, W("monitor"), every=1.2)
    if i < 2: q.look(W("monitor") + 0.2, yaw=-25, pitch=14); q.expr(W("monitor") + 0.2, "shocked"); q.pose(W("monitor") + 0.4, "point")
    if i in (2, 3): q.turn(W("Instead"), 140); q.expr(W("screen", 1, W("Instead")), "happy")
    q.liven(W("screen", 1, W("Instead")) + 0.6, DUR, every=1.3, seed=i + 9); crowdB.append(q)
light("AREA", B + V((0, 0, 4.0)), 450, col=(1.0, 0.85, 0.6), size=8, name="b_ceilingL")
light("AREA", B + V((0, -8, 2.6)), 500, col=(0.85, 0.85, 1.0), size=6, rot=(80, 0, 0), name="b_front")
light("SUN", B + V((0, 0, 20)), 0.4, col=(1.0, 0.9, 0.8), size=3, rot=(-50, 0, 30), name="b_sun")

# ============================================================== C: the dispatch office, 1978 (slot board of yellow + red cards, rotary phone)
C = V((0, 1000, 0))
box((12, 9, 0.05), C + V((0, 0, -0.05)), M("#5a4a3a", rough=0.8), bevel=0.0, name="c_floor")
box((12, 0.25, 3.8), C + V((0, 3.6, 0)), M("#d8cfb8", rough=0.7), bevel=0.0, name="c_wall")
for sx in (-1, 1): box((0.25, 9, 3.8), C + V((sx * 6, -0.9, 0)), M("#d8cfb8", rough=0.7), bevel=0.0, name="c_side")
box((4.6, 0.1, 2.0), C + V((0, 3.45, 0.8)), M("#6a4a2a", rough=0.6), bevel=0.02, name="c_slotboard")
rr = random.Random(8)
for i in range(10):
    for j in range(5):
        x = -2.0 + i * 0.44; z = 1.0 + j * 0.36
        box((0.36, 0.02, 0.05), C + V((x, 3.39, z + 0.18)), M("#3a2a1e", rough=0.6), bevel=0.0, name="c_slot")
        if rr.random() < 0.6: box((0.3, 0.012, 0.26), C + V((x, 3.38, z - 0.04)), M(rr.choice(["#f2c230", "#f2c230", "#d8402f"]), rough=0.7), bevel=0.0, name="c_tcard")
for k, city in enumerate(("SEATTLE", "DENVER", "CHICAGO", "DALLAS", "MPLS")):
    board(C + V((-2.0 + k * 1.0, 3.38, 2.95)), 0.9, 0.2, [city], bg="#f4f2ec", fg="#1b1d22", depth=0.01, name="c_city")
desk(C + V((0, 0.8, 0)), w=2.4, d=1.0, col="#6a4a2a")
box((0.3, 0.22, 0.12), C + V((0.5, 0.6, 0.8)), M("#1b1d22", rough=0.35), bevel=0.04, name="c_rotary")
cyl(0.09, 0.02, C + V((0.5, 0.6, 0.92)), M("#e8e2d2", rough=0.4), seg=20, name="c_dial")
for p_ in paper_stack(C + V((-0.6, 0.7, 0.8)), n=8, name="c_papers"): pass
cyl(0.05, 0.11, C + V((-0.2, 0.5, 0.8)), M("#e8e2d2", rough=0.4), seg=14, name="c_mug")
gus = Person("gus", at=C + V((0, 1.7, 0)), yaw=0, **GUS)
rcvG = receiver("c_rcv"); gus.hold("R", rcvG, offset=(0, 0, 0))
gus.pose(0, "cross", dur=0.01); gus.expr(0, "neutral")
gus.hand_to(W("dispatcher") + 0.1, "R", EAR); gus.expr(W("There's"), "smug"); gus.look(W("Minneapolis"), yaw=30); gus.say(W("Want") - 0.1, W("Want") + 0.6)
gus.expr(W("number"), "determined"); gus.pose(W("number") - 0.1, "press", side=1); gus.expr(W("deal"), "grin"); gus.pose(W("deal") + 0.1, "fist", side=1)
light("AREA", C + V((0, 0, 3.6)), 500, col=(1.0, 0.92, 0.75), size=5, name="c_ceilingL")
light("AREA", C + V((0, -7, 2.4)), 500, col=(0.85, 0.85, 1.0), size=6, rot=(80, 0, 0), name="c_front")
light("SUN", C + V((0, 0, 20)), 0.3, col=(1.0, 0.9, 0.8), size=3, rot=(-50, 0, 30), name="c_sun")

# ============================================================== D: the spread (truck stops along a night highway, a TV glow switching on in each)
D = V((1000, 1000, 0))
ground(D, (900, 600), M("#1e2420", rough=0.9), name="d_ground")
road(D + V((0, -6, 0)), length=600, width=7.4, name="d_road")
for k in range(12):
    x = -60 + k * 11
    box((8, 6, 3.6), D + V((x, 6, 0)), M(RETRO[k % len(RETRO)], rough=0.6), bevel=0.05, name="d_stop")
    box((8.4, 0.5, 0.6), D + V((x, 2.9, 3.4)), M("#e8e2d2", rough=0.5, emit=0.3), bevel=0.02, name="d_fascia")
    win = box((2.2, 0.05, 1.4), D + V((x, 2.96, 0.9)), emit_mat(f"d_tv{k}", (0.35, 1.0, 0.5), 4.0), bevel=0.0, name=f"d_win{k}")
    tk = L(6) + 0.2 + k * 0.32; vis(win, [(tk, DUR + 1)])
    box((2.2, 0.04, 1.4), D + V((x, 2.95, 0.9)), M("#1a1c20", rough=0.3), bevel=0.0, name="d_windark")
    lt = light("POINT", D + V((x, 1.8, 1.5)), 0.0, col=(0.35, 1.0, 0.5), size=0.5, name=f"d_tvL{k}"); key(lt, -1, energy=0.0); key(lt, tk, energy=0.0); key(lt, tk + 0.2, energy=300.0)
big = board(D + V((6, -12.5, 0)), 5.6, 2.0, ["200+ TRUCK STOPS", "42 STATES"], bg="#05140a", fg="#5ff07a", emit=2.0, post=2.0, yaw=0, name="d_count")
pop(big, W("hundred") - 0.1)
for k in range(5):
    p_ = semi(D + V((-80 + k * 30, -7.8, 0)), yaw=0, cab=RETRO[k], trailer="#e8e2d2", name=f"d_rig{k}", lights_on=True)
    key(p_["root"], -1, loc=D + V((-80 + k * 30 - 15, -7.8, 0))); key(p_["root"], DUR + 1, loc=D + V((-80 + k * 30 + 15 * DUR, -7.8, 0)))
    ad = p_["root"].animation_data
    for fc in rk._fcurves(ad.action):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
moon(D + V((150, 320, 160)), r=9)
light("SUN", D + V((0, 0, 40)), 1.2, col=(0.6, 0.7, 1.0), size=3, rot=(-35, 0, 160), name="d_moonlight")
light("AREA", D + V((0, -40, 30)), 7000, col=(0.5, 0.6, 1.0), size=80, rot=(50, 0, 0), name="d_fill")

# ============================================================== E: office computers, then phones (a 1990s beige PC; a modern phone)
E = V((2000, 0, 0))
box((8, 6, 0.05), E + V((0, 0, -0.05)), M("#7a7a74", rough=0.7), bevel=0.0, name="e_floor")
box((8, 0.2, 3.4), E + V((0, 2.2, 0)), M("#c9d0d8", rough=0.7), bevel=0.0, name="e_wall")
desk(E + V((0, 0.6, 0)), w=2.6, d=1.0, col="#8a8478")
box((0.62, 0.55, 0.52), E + V((-0.5, 0.75, 0.8)), M("#d8d0b8", rough=0.5), bevel=0.05, name="e_pc")
board(E + V((-0.5, 0.47, 0.88)), 0.46, 0.36, ["LOADS", "ONLINE"], bg="#05140a", fg="#5ff07a", emit=1.8, depth=0.01, frame="#d8d0b8", name="e_pcscr")
box((0.8, 0.25, 0.04), E + V((-0.5, 0.3, 0.8)), M("#d8d0b8", rough=0.5), bevel=0.01, name="e_kbd")
board(E + V((1.6, 2.08, 2.0)), 0.9, 0.9, ["1997"], bg="#f4f2ec", fg="#1769ff", depth=0.02, name="e_cal")
phE = phone(E + V((0.7, 0.3, 0.86)), screen="LOADS", name="e_phone"); phE.rotation_euler = (math.radians(-60), 0, 0); phE.scale = (3.0, 3.0, 3.0)
pop(phE, W("phones") - 0.1)
light("AREA", E + V((0, -2, 3.2)), 500, col=(1.0, 0.95, 0.9), size=5, name="e_ceilingL")
light("SUN", E + V((0, 0, 20)), 0.4, col=(1.0, 0.95, 0.9), size=3, rot=(-50, 0, 30), name="e_sun")

# ============================================================== F: today (several boards searched one at a time -> one search in TruLoader)
F = V((2000, 1000, 0))
box((12, 9, 0.05), F + V((0, 0, -0.05)), M("#3a3d44", rough=0.6), bevel=0.0, name="f_floor")
box((12, 0.25, 3.6), F + V((0, 3.4, 0)), M("#1d2a44", rough=0.7), bevel=0.0, name="f_wall")
for k in range(5): box((1.6, 0.05, 2.2), F + V((-4.4 + k * 2.2, 3.26, 0.9)), emit_mat("f_city", (0.25, 0.4, 0.8), 0.3), bevel=0.0, name="f_window")
desk(F + V((0, 0.5, 0)), w=3.0, d=1.0, col="#2a2c31")
mons = []
for k, (x, yw, nm) in enumerate(((-1.0, 18, "BOARD 1"), (0.0, 0, "BOARD 2"), (1.0, -18, "BOARD 3"))):
    m_ = board(F + V((x, 0.7, 0.86)), 0.9, 0.56, [nm, "SEARCH..."], bg="#0d1220", fg="#9fb3d8", emit=1.4, post=0.12, yaw=yw, name=f"f_mon{k}")
    mons.append(m_)
    key(m_, -1, scale=(1, 1, 1)); key(m_, W("TruLoader") - 0.05, scale=(1, 1, 1)); key(m_, W("TruLoader") + 0.4, scale=(0.01, 0.01, 0.01))
tl = board(F + V((0, 0.55, 0.86)), 1.9, 1.35, ["TruLoader", "ONE SEARCH.", "MULTIPLE", "LOAD BOARDS."], bg="#1769ff", fg="#ffffff", emit=0.6, post=0.12, name="f_tl")
pop(tl, W("TruLoader") + 0.3, 0.3)
nina = Person("nina", at=F + V((-1.3, -0.3, 0)), yaw=170, **NINA)
nina.pose(0, "hold2", dur=0.01); nina.expr(0, "neutral")
nina.look(W("several"), yaw=35, pitch=6); nina.look(W("search", 1, W("several")), yaw=0); nina.look(W("time") - 0.1, yaw=-35); nina.expr(W("time"), "worried"); nina.pose(W("time"), "facepalm")
nina.look(W("TruLoader") + 0.2, yaw=0, pitch=4); nina.expr(W("TruLoader") + 0.3, "happy"); nina.pose(W("place"), "point"); nina.expr(W("use"), "grin")
for i, (x, y, yw) in enumerate(((-4.0, 1.0, 160), (4.2, 1.2, 200))):
    q = Person(f"f_c{i}", at=F + V((x, y, 0)), yaw=yw, outfit=["#2f8a52", "#c8352f"][i], hair=["#3a2a1e", "#c8a060"][i], hat="headset", hat_color="#1b1d22", seed=400 + i, patches=())
    q.liven(0, DUR, every=1.2)
light("AREA", F + V((0, -1, 3.4)), 400, col=(0.9, 0.95, 1.0), size=6, name="f_ceilingL")
light("AREA", F + V((0, -7, 2.0)), 350, col=(0.6, 0.75, 1.0), size=6, rot=(80, 0, 0), name="f_front")
light("SUN", F + V((0, 0, 20)), 0.3, col=(0.8, 0.85, 1.0), size=3, rot=(-50, 0, 30), name="f_sun")

# ============================================================== cameras
TVP = B + V((2.0, 3.6, 2.4))
# 1 hook: on the glowing TV in the dark lobby (its screen is live from frame 1 in the hook), pulling back past Ray
vis(board(B + V((2.0, 3.62, 2.39)), 0.99, 0.72, ["DIAL-A-TRUCK", "PDX > MPLS  VAN", "PDX > DEN   REEFER", "CALL 555-0142"], bg="#05140a", fg="#5ff07a", emit=1.8, depth=0.01, frame="#05140a", name="b_tv_hook"), [(-1, L(1))])
key(tvglow, -1, energy=220.0); key(tvglow, L(1) - 0.05, energy=220.0); key(tvglow, L(1), energy=0.0)
rayHook = Person("rayHook", at=B + V((1.4, 1.4, 0)), yaw=165, **RAY); rayHook.look(0, pitch=16); rayHook.expr(0, "smug"); rayHook.pose(0.6, "point", side=-1); rayHook.hide(L(1))
fly(0.0, L(1), [B + V((2.2, 1.8, 2.45)), B + V((1.6, 0.4, 2.2)), B + V((0.6, -1.8, 2.0))], [TVP, TVP + V((-0.2, 0, -0.1)), TVP + V((-0.6, 0, -0.3))], lens=[26, 22, 20], ease="snap", energy=0)
# 2 the cork board of cards (cards popping on)
fly(L(1), L(2), [B + V((-5.2, 1.6, 1.9)), B + V((-3.6, 1.8, 1.9)), B + V((-2.2, 1.9, 2.1))], [B + V((-4.2, 4.2, 1.8)), B + V((-3.6, 4.2, 1.9)), B + V((-3.2, 4.2, 2.6))], lens=[22, 24, 24], into="cut", energy=0)
# 3 1978: the TV goes on
orbit(L(2), L(3), B + V((1.4, 2.8, 0)), 4.6, -28, 18, h0=1.9, h1=2.3, look_z=2.0, lens=20, r1=4.0, into="cut")
# 4 drivers read off the screen
fly(L(3), L(4), [B + V((-2.0, -0.8, 1.7)), B + V((0.2, -1.4, 1.8)), B + V((2.4, -1.2, 2.0))], [B + V((-1.0, 2.0, 1.4)), B + V((1.0, 2.4, 1.6)), TVP], lens=[20, 20, 22], energy=0)
# 5 stop for fuel (outside at the pumps, night)
fly(L(4), W("check"), [A + V((-34.0, -0.6, 1.9)), A + V((-32.6, -1.6, 1.9))], [A + V((-30.5, -5.0, 1.3)), A + V((-30.0, -5.6, 1.4))], lens=[24, 26], into="cut")
# 6 check the monitor, walk to the payphone
fly(W("check"), W("There's"), [B + V((1.0, -0.8, 1.9)), B + V((2.6, -0.6, 1.9)), B + V((3.8, 0.4, 1.8))], [B + V((2.4, 2.6, 1.7)), B + V((3.2, 3.0, 1.6)), B + V((4.3, 3.3, 1.5))], lens=[22, 22, 24], into="cut", energy=0)
# 7 the dispatcher picks up ("Want it?")
fly(W("There's"), L(5), [C + V((-1.8, -2.2, 1.7)), C + V((-0.8, -1.4, 1.6))], [C + V((0, 1.7, 1.35)), C + V((0, 1.7, 1.4))], lens=[24, 26], into="cut")
# 8 he calls the number on the screen (slot board behind)
orbit(L(5), L(6), C + V((0, 1.6, 0)), 4.2, 25, -25, h0=1.8, h1=2.1, look_z=1.5, lens=22, r1=3.8)
# 9 the spread: along the highway as the TVs switch on
fly(L(6), L(7), [D + V((-70.0, -20.0, 6.0)), D + V((-30.0, -24.0, 9.0)), D + V((20.0, -26.0, 8.0))], [D + V((-55.0, 4.0, 1.5)), D + V((-10.0, 4.0, 1.5)), D + V((6.0, -12.5, 3.0))], lens=[20, 18, 20], into="cut", energy=0)
# 10 computers, then phones
orbit(L(7), L(8), E + V((0, 0.6, 0)), 2.8, -30, 25, h0=1.6, h1=1.4, look_z=1.0, lens=22, r1=2.2, into="cut")
# 11 today: three boards, one at a time
fly(L(8), L(9), [F + V((-1.6, -2.6, 1.6)), F + V((0.0, -2.9, 1.7)), F + V((1.6, -2.6, 1.6))], [F + V((-0.6, 0.7, 1.1)), F + V((0, 0.6, 1.1)), F + V((0.6, 0.7, 1.1))], lens=22, into="cut", energy=0)
# 12 one search: push in on the TruLoader screen
fly(L(9), L(10), [F + V((0.7, -3.2, 1.6)), F + V((0.4, -2.6, 1.45)), F + V((0.15, -2.2, 1.4))], [F + V((0, 0.6, 1.2)), F + V((0, 0.55, 1.3)), F + V((0, 0.55, 1.42))], lens=[20, 20, 22], energy=0)
# 13 payoff: back on the old truck-stop TV, pulling out past the drivers
fly(L(10), DUR, [TVP + V((0.2, -0.6, 0.0)), B + V((1.2, -1.0, 2.2)), B + V((-0.5, -3.8, 2.6))], [TVP, TVP + V((-0.4, 0, -0.2)), B + V((0.0, 2.5, 1.6))], lens=[24, 22, 18], into="cut", energy=0)
