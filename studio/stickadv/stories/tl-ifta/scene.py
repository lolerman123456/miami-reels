# tl-ifta: "The Tax Follows The Miles" (TruLoader, Dec 19) -- IFTA: trucks file quarterly; each state's taxable fuel comes from the
# miles driven there; pump tax is a credit; so buying in the cheap-tax state earns a credit there and the expensive state bills the miles.
# Story engine: contrarian/myth-bust hook, Level 1 (TruLoader on the office laptop). Voice: ElevenLabs Jett. Sunset interstate + map stage.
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
day_sky(top=(0.2, 0.3, 0.62), horizon=(1.0, 0.6, 0.35), warm=0.6, strength=0.95)        # sunset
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

ANDRE = dict(outfit="#e07a2e", hair="#1b1410", hair_style="short", hat="cap", hat_color="#1d2a44", seed=81, patches=("tag",), tag_text="ANDRE", trim="#f4f4f0")
PLAIN = M("#9a8a5a", rough=0.95)

# ============================================================== A: the interstate at sunset (state line, Andre's rig, the route board)
A = V((0, 0, 0))
ground(A, (1400, 900), PLAIN, name="a_ground")
tufts(A + V((0, -30, 0)), (600, 40), n=260, seed=2, col="#7a6a3a", name="a_tuft"); tufts(A + V((0, 30, 0)), (600, 40), n=260, seed=3, col="#7a6a3a", name="a_tuft")
road(A + V((0, -6, 0)), length=1200, width=7.4, name="a_eb"); road(A + V((0, 6, 0)), length=1200, width=7.4, name="a_wb")
for k in range(5): mesa(A + V((-500 + k * 260, 480, 0)), w=200, d=90, h=24 + (k % 3) * 10, seed=k + 8)
SLX = 30.0
board(A + V((SLX, -11.6, 0)), 4.2, 1.6, ["STATE LINE"], bg="#1f6a3a", fg="#ffffff", post=2.4, yaw=-90, name="a_stateline")
for x in range(-300, 320, 50): utility_pole(A + V((x, -16, 0)), h=9)
AX = lambda tt: SLX - 20 * (L(9) + 1.5) + 20 * tt          # crosses the state line 1.5 s into the last line
rigA = semi(A + V((AX(0), -7.6, 0)), yaw=0, cab="#e07a2e", trailer="#ecebe6", name="a_andre", lights_on=True)
key(rigA["root"], -1, loc=A + V((AX(-1), -7.6, 0))); key(rigA["root"], DUR + 1, loc=A + V((AX(DUR + 1), -7.6, 0))); lin(rigA["root"])
for k in range(3):
    x0 = 260 - k * 240
    w_ = semi(A + V((x0, 7.6, 0)), yaw=180, cab=["#1769ff", "#2f8a52", "#c8352f"][k], trailer="#dcdcd4", name=f"a_west{k}")
    key(w_["root"], -1, loc=A + V((x0 + 20, 7.6, 0)), rot=(0, 0, 180)); key(w_["root"], DUR + 1, loc=A + V((x0 - 20 * (DUR + 1), 7.6, 0)), rot=(0, 0, 180)); lin(w_["root"])
sun(A + V((0, 0, 40)), energy=3.0, rot=(-8, 0, 75), col=(1.0, 0.6, 0.35), name="a_sun")
light("AREA", A + V((0, -60, 40)), 20000, col=(0.7, 0.75, 1.0), size=120, rot=(45, 0, 0), name="a_fill")

# ============================================================== B: the cheap-tax pump at sunset (route board with five states behind)
B = V((1000, 0, 0))
ground(B, (600, 400), PLAIN, name="b_ground")
box((80, 40, 0.05), B + V((0, 0, -0.02)), M("#5a5a58", rough=0.85), bevel=0.0, name="b_lot")
canopy(B + V((0, 0, 0)), w=22, d=10, h=5.6, col="#2f8a52", name="b_canopy")
for o in bpy.data.objects:
    if o.name.startswith("b_canopy_area"): o.data.energy = 700
for k in range(4): pump(B + V((-8 + k * 5.4, 0, 0)), col="#2f8a52", label="DIESEL", name=f"b_pump{k}")
board(B + V((-14.0, -6.0, 0)), 3.0, 1.2, ["LOW TAX", "DIESEL"], bg="#2f8a52", fg="#ffffff", emit=1.2, post=3.0, name="b_lowtax")
rigB = semi(B + V((2.0, -2.4, 0)), yaw=0, cab="#e07a2e", trailer="#ecebe6", name="b_andre", lights_on=True)
anB = Person("andreB", at=B + V((-1.4, -0.9, 0)), yaw=-60, **ANDRE)
anB.pose(0, "reach", dur=0.01); anB.expr(0, "smug"); anB.pose(W("lowest") - 0.1, "point", side=-1); anB.expr(W("lowest"), "grin")
rb = board(B + V((0, 18.0, 0)), 14.0, 4.2, ["LOW  ·  MID  ·  MID  ·  HIGH  ·  MID"], bg="#0d1220", fg="#f2c230", emit=1.4, post=2.0, name="b_route")
box((12.0, 0.05, 0.12), B + V((0, 17.9, 3.4)), emit_mat("b_routeline", (1.0, 0.5, 0.15), 3.0), bevel=0.0, name="b_routeline")
for k in range(5): ball(0.25, B + V((-5.6 + k * 2.8, 17.85, 3.4)), emit_mat("b_dot", (1.0, 0.85, 0.3), 4.0), name="b_dot")
store(B + V((22, 8, 0)), w=16, d=10, h=4.6, sign="FUEL · FOOD", col="#2f8a52", name="b_store")
for i, (x, y, yw) in enumerate(((-18, 4, 30), (-20, 2, -20), (14, -6, 10), (17, -4, -40), (8, 6, 200), (-6, 8, 160))):
    q = Person(f"b_d{i}", at=B + V((x, y, 0)), yaw=yw, outfit=["#3f5f8a", "#c8352f", "#2f8a52", "#1d2a44", "#7a4fd0", "#8a6a52"][i], hair="#3a2a1e",
               hat=["cap", "flatcap", None, "cap", None, "fedora"][i], hat_color="#1d2a44", seed=700 + i, patches=())
    q.liven(0, DUR, every=1.1)
sun(B + V((0, 0, 40)), energy=2.8, rot=(-8, 0, 75), col=(1.0, 0.6, 0.35), name="b_sun")
light("AREA", B + V((0, -50, 30)), 14000, col=(0.7, 0.75, 1.0), size=90, rot=(45, 0, 0), name="b_fill")

# ============================================================== C: the office (quarterly return, 48 + 10 map, TruLoader on the laptop)
C = V((0, 1000, 0))
box((10, 8, 0.05), C + V((0, 0, -0.05)), M("#6a5a4a", rough=0.7), bevel=0.0, name="c_floor")
box((10, 0.25, 3.6), C + V((0, 3.0, 0)), M("#3a4a5a", rough=0.7), bevel=0.0, name="c_wall")
for sx in (-1, 1): box((0.25, 8, 3.6), C + V((sx * 5, -1, 0)), M("#3a4a5a", rough=0.7), bevel=0.0, name="c_side")
desk(C + V((0, 0.6, 0)), w=2.6, d=1.1, col="#6b4a32")
ret = board(C + V((-0.5, 0.45, 0.82)), 0.6, 0.8, ["IFTA", "RETURN", "Q4"], bg="#f4f2ec", fg="#1d2a44", depth=0.01, name="c_return")
ret.rotation_euler.x = math.radians(-80)
lap = box((0.62, 0.42, 0.03), C + V((0.55, 0.55, 0.8)), M("#2a2c31", rough=0.4, metal=0.5), bevel=0.01, name="c_lapbase")
lscr = board(C + V((0.55, 0.78, 0.84)), 0.58, 0.36, ["TruLoader"], bg="#1769ff", fg="#ffffff", emit=1.6, depth=0.01, frame="#2a2c31", name="c_lapscr")
lscr.rotation_euler.x = math.radians(-12)
for k, q_ in enumerate(("Q1", "Q2", "Q3", "Q4")):
    qb = board(C + V((-3.6 + k * 1.1, 2.85, 2.6)), 0.9, 0.6, [q_], bg=["#2f8a52", "#1769ff", "#e07a2e", "#c8352f"][k], fg="#ffffff", emit=0.6, depth=0.03, name=f"c_q{k}")
    pop(qb, W("quarter") - 0.3 + k * 0.15)
mp = box((4.4, 0.05, 2.0), C + V((2.2, 2.86, 1.2)), M("#1d2a44", rough=0.6), bevel=0.02, name="c_map")
rr = random.Random(5)
for k in range(58):
    if k < 48: x, z, col = rr.uniform(0.4, 4.0), rr.uniform(1.4, 2.6), (1.0, 0.7, 0.2)
    else: x, z, col = rr.uniform(0.4, 4.0), rr.uniform(2.75, 3.1), (0.4, 0.8, 1.0)
    pin = ball(0.045, C + V((x, 2.82, z)), emit_mat("c_pin" + ("s" if k < 48 else "p"), col, 4.0), name="c_pin", seg=8)
    pop(pin, (W("forty-eight") if k < 48 else W("ten")) - 0.2 + (k % 48) * 0.02, 0.1)
lbl = board(C + V((2.2, 2.84, 3.35)), 4.0, 0.42, ["48 STATES + 10 PROVINCES"], bg="#f2c230", fg="#111111", depth=0.02, name="c_4810"); pop(lbl, W("provinces") - 0.2)
anC = Person("andreC", at=C + V((0.1, -0.2, 0)), yaw=200, **ANDRE)
anC.pose(0, "hold2", dur=0.01); anC.expr(0, "neutral"); anC.look(W("IFTA"), yaw=-20, pitch=10); anC.expr(W("IFTA"), "worried"); anC.pose(W("covers"), "point", side=-1)
light("AREA", C + V((0, -1, 3.4)), 260, col=(1.0, 0.92, 0.8), size=6, name="c_ceil")
light("AREA", C + V((0, -6, 2.0)), 240, col=(0.85, 0.9, 1.0), size=6, rot=(80, 0, 0), name="c_front")
light("SUN", C + V((0, 0, 20)), 0.3, col=(1.0, 0.8, 0.6), size=3, rot=(-50, 0, 30), name="c_sun")

# ============================================================== D: the map stage (five states: miles -> fuel burned -> pump credit -> credit / bill)
D = V((1000, 1000, 0))
box((90, 60, 0.05), D + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="d_floor")
for k in range(23): box((0.03, 60, 0.004), D + V((-44 + k * 4, 0, 0)), emit_mat("d_grid", (0.2, 0.55, 1.0), 0.6), bevel=0.0, name="d_grid")
ST = [("LOW TAX", "#2f8a52"), ("MID", "#3f5f8a"), ("MID", "#3f5f8a"), ("HIGH TAX", "#c8352f"), ("MID", "#3f5f8a")]
SX0, SW = -16.0, 8.0
for k, (nm, col) in enumerate(ST):
    x = SX0 + k * SW
    box((SW - 0.4, 10, 0.3), D + V((x, 0, 0)), M(col, rough=0.5, emit=0.15), bevel=0.06, name=f"d_state{k}")
    board(D + V((x, -5.6, 0.3)), 3.6, 0.7, [nm], bg="#0d1220", fg="#ffffff", emit=0.8, post=0.5, name=f"d_sname{k}")
road(D + V((0, 0, 0.3)), length=SW * 5 + 6, width=1.6, dashes=False, shoulder=0.1, name="d_route")
tok = semi(D + V((SX0 - 6, 0, 0.36)), yaw=0, cab="#e07a2e", trailer="#ecebe6", name="d_tok", lights_on=False)
tok["root"].scale = (0.3, 0.3, 0.3)
tr0, tr1 = L(4) - 0.2, L(5) + 0.4
key(tok["root"], -1, loc=D + V((SX0 - 6, 0, 0.36))); key(tok["root"], tr0, loc=D + V((SX0 - 6, 0, 0.36))); key(tok["root"], tr1, loc=D + V((SX0 + 4 * SW + 4, 0, 0.36))); lin(tok["root"])
MILES = [120, 340, 410, 520, 280]; BOUGHT = [5.0, 0.6, 0.6, 0.0, 0.6]; BURN = [m / 220.0 for m in MILES]
for k in range(5):
    x = SX0 + k * SW
    tm = tr0 + (tr1 - tr0) * (k + 0.6) / 5
    mb = board(D + V((x, 3.2, 0.3)), 2.8, 0.7, [f"{MILES[k]} MI"], bg="#1d2a44", fg="#f2c230", emit=1.0, post=0.6, name=f"d_mi{k}"); pop(mb, tm)
    burn = box((1.1, 1.1, BURN[k]), D + V((x - 1.0, 1.4, 0.3)), emit_mat(f"d_burn{k}", (1.0, 0.55, 0.15), 1.6), bevel=0.04, name=f"d_burn{k}")
    key(burn, -1, scale=(1, 1, 0.01)); key(burn, W("burned") - 0.2, scale=(1, 1, 0.01)); key(burn, W("burned") + 0.6 + k * 0.08, scale=(1, 1, 1))
    if BOUGHT[k] > 0:
        pb = box((1.1, 1.1, BOUGHT[k]), D + V((x + 1.0, 1.4, 0.3)), emit_mat(f"d_paid{k}", (0.3, 1.0, 0.5), 1.6), bevel=0.04, name=f"d_paid{k}")
        key(pb, -1, scale=(1, 1, 0.01)); key(pb, W("pump") - 0.2, scale=(1, 1, 0.01)); key(pb, W("pump") + 0.6, scale=(1, 1, 1))
crd = board(D + V((SX0, -1.2, 0.3)), 3.2, 1.0, ["CREDIT"], bg="#0f2a14", fg="#5ff07a", emit=1.6, post=2.6, name="d_credit"); pop(crd, W("credit", 1, W("cheap")) - 0.1)
bil = board(D + V((SX0 + 3 * SW, -1.2, 0.3)), 3.2, 1.0, ["BILL"], bg="#3a0f14", fg="#ff6a5a", emit=1.6, post=2.6, name="d_bill"); pop(bil, W("bill") - 0.1)
eq = board(D + V((0, 9.0, 0.3)), 12.0, 1.4, ["TAX = FUEL BURNED IN EACH STATE"], bg="#f2c230", fg="#111111", emit=0.6, post=2.6, name="d_eq"); pop(eq, L(8) + 0.2)
aim(light("SPOT", D + V((0, -14, 26)), 9000, col=(1.0, 0.96, 0.9), size=1.0, name="d_key", spot=80), D + V((0, 0, 0)))
light("AREA", D + V((0, -20, 14)), 3000, col=(0.55, 0.7, 1.0), size=20, rot=(50, 0, 0), name="d_fill")
light("SUN", D + V((0, 0, 20)), 0.4, col=(0.6, 0.7, 1.0), size=3, rot=(-45, 0, 30), name="d_sun")

# ============================================================== cameras
AP = lambda tt: A + V((AX(tt), -7.6, 0))
# 1 hook: at the pump under LOW TAX, route board of five states behind
fly(0.0, L(1), [B + V((-19.0, -14.0, 2.0)), B + V((-17.5, -13.0, 2.6)), B + V((-15.5, -12.5, 3.0))], [B + V((-14.0, -6.0, 3.6)), B + V((-12.0, -5.0, 3.0)), B + V((-6.0, -2.0, 2.2))], lens=[20, 20, 20], ease="snap", energy=0)
# 2 Andre at the pump: buys most of his diesel here
orbit(L(1), L(2), B + V((-1.4, -0.9, 0)), 4.8, 160, 210, h0=2.0, h1=2.4, look_z=1.4, lens=22, r1=4.2, into="cut")
# 3 the quarterly return in the office (Q1-Q4 pop)
fly(L(2), L(3), [C + V((-2.4, -2.6, 1.6)), C + V((-1.2, -2.4, 2.0)), C + V((-1.0, -1.4, 2.4))], [C + V((-0.4, 0.5, 0.9)), C + V((-1.8, 2.8, 2.4)), C + V((-2.0, 2.8, 2.6))], lens=[22, 22, 20], into="cut", energy=0)
# 4 48 states + 10 provinces on the wall map
fly(L(3), L(4), [C + V((0.6, -1.2, 2.2)), C + V((1.6, -1.0, 2.4)), C + V((2.4, -0.8, 2.4))], [C + V((1.8, 2.8, 2.0)), C + V((2.2, 2.8, 2.3)), C + V((2.4, 2.8, 2.6))], lens=[22, 22, 24], energy=0)
# 5 the map stage: the token drives across, miles pop
fly(L(4), L(5), [D + V((-26.0, -22.0, 16.0)), D + V((-8.0, -24.0, 18.0)), D + V((10.0, -22.0, 16.0))], [D + V((-16.0, 0, 0)), D + V((0, 0, 0)), D + V((12.0, 0, 0))], lens=[20, 20, 20], into="cut", energy=0)
# 6 miles decide the fuel burned (orange columns rise)
orbit(L(5), L(6), D + V((0, 1.0, 0)), 26.0, -20, 15, h0=12.0, h1=10.0, look_z=0.6, lens=20, r1=24.0)
# 7 the pump tax credit (green column in the cheap state)
fly(L(6), L(7), [D + V((-22.0, -10.0, 5.0)), D + V((-19.0, -9.0, 4.0))], [D + V((-15.0, 1.4, 1.6)), D + V((-15.0, 1.4, 2.0))], lens=[22, 24], energy=0)
# 8 credit there, bill here: sweep from the cheap state to the expensive one
fly(L(7), L(8), [D + V((-24.0, -12.0, 5.0)), D + V((-6.0, -16.0, 7.0)), D + V((14.0, -12.0, 5.0))], [D + V((-16.0, -1.2, 2.4)), D + V((0, -1.2, 2.0)), D + V((8.0, -1.2, 2.4))], lens=[20, 20, 22], energy=0)
# 9 tax = fuel burned in each state (crane to the equation board)
fly(L(8), L(9), [D + V((0.0, -18.0, 8.0)), D + V((0.0, -12.0, 12.0)), D + V((0.0, -6.0, 14.0))], [D + V((0, 3.0, 0.5)), D + V((0, 6.0, 2.0)), D + V((0, 9.0, 3.4))], lens=[20, 20, 22], energy=0)
# 10 payoff: Andre's rig crosses the state line at sunset
_e = [L(9) + k * (DUR - L(9)) / 3 for k in range(4)]
fly(_e[0], _e[-1], [A + V((SLX + 16, -16.0, 2.6)), A + V((SLX + 12, -18.0, 3.4)), A + V((SLX + 8, -21.0, 5.0)), A + V((SLX + 4, -25.0, 7.0))],
    [AP(tt) + V((3, 0, 2.0)) for tt in _e], lens=[20, 20, 18, 18], ease="linear", into="cut", energy=0)
