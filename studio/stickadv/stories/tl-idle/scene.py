# tl-idle: "The Forty Dollar Nap" (TruLoader, Dec 18) -- what overnight idling costs, and the bunk heater fix. 3D route, snowy night + dawn.
# Camera: the Dec 18 fluid style (fly()/orbit() moves, few cuts).
import math, os, json, random
from mathutils import Vector as V, Matrix
from rk import *
import rk
from char3d import Person
import char3d
char3d.TEMPO = 1.6; char3d.BOUNCE = 0.6      # owner Dec 18: "Valf is the speed I want: characters move fast, everything faster and more playful"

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
DUR = round(TM["video_end"], 2)
setup(dur=DUR)
from rk_modern import *
night_sky(1.1, tint=(0.05, 0.07, 0.14))
rk.CAM_ENERGY = 24.0; rk.CAM_EASE = "flow"      # owner Dec 18: constant motion, never parked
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

def stack_tip(root_at, yaw_deg, side=1):
    """world position of a semi's exhaust stack tip (semi(): stack at local (cx+1.15, ±1.0), top z 4.3)"""
    a = math.radians(yaw_deg); lx, ly = 2.15, side * 1.0
    return V(root_at) + V((lx * math.cos(a) - ly * math.sin(a), lx * math.sin(a) + ly * math.cos(a), 4.35))

LUIS = dict(outfit="#8a2a2a", hair="#2a1a12", hair_style="short", hat="cap", hat_color="#1d2a44", seed=22, tag_text="LUIS", trim="#f2c230")
SP = 4.2; XS = [-14.7 + i * SP for i in range(8)]; LX = XS[4]          # Luis parks in spot 4 (x = 2.1)
CABS = ["#c8352f", "#3f5f8a", "#f2c230", "#7a4fd0", "#2f8a52", "#e07a2e", "#5a6a7a", "#d9dde3"]
T_OFF = W("So", 1, W("napkin"))          # Luis's engine goes off when he buys the heater

# ============================================================== the truck stop (built twice: A = snowy night, F = sunrise)
def truck_stop(O, night=True, tag="a"):
    snow_ground(O, (320, 220), name=f"{tag}_snow")
    for k, x in enumerate(XS):
        if k == 4: continue
        semi(O + V((x, 8, 0)), yaw=-90, cab=CABS[k], trailer=["#e6e4de", "#d8d6cf", "#cfcac0"][k % 3], name=f"{tag}_rig{k}", lights_on=night)
        exhaust(stack_tip(O + V((x, 8, 0)), -90, 1), 0, DUR, rate=1.2, name=f"{tag}_puff{k}", seed=k + 3)
        box((2.2, 2.0, 0.12), O + V((x, 4.7, 3.84)), M("#f4f7fb", rough=0.7), bevel=0.05, name=f"{tag}_cabsnow")   # snow on cab roofs
    for k in range(9): box((0.14, 9.0, 0.01), O + V((-16.8 + k * SP, 6, 0.0)), M("#f2c230", rough=0.6, emit=0.05), bevel=0.0, name=f"{tag}_stall")
    store(O + V((-30, -20, 0)), w=18, d=10, h=4.8, sign="HIGH PLAINS TRAVEL CENTER", col="#1769ff", name=f"{tag}_store")
    canopy(O + V((18, -22, 0)), w=16, d=9, col="#c8352f", name=f"{tag}_canopy")
    for k in range(3): pump(O + V((12 + k * 6, -22, 0)), col="#c8352f", name=f"{tag}_pump")
    board(O + V((-8, -12, 0)), 3.6, 1.9, ["CHEYENNE, WY", "9°F"], bg="#1d2a44", fg="#f4f4f0", emit=0.9 if night else 0.3, post=2.2, name=f"{tag}_temp")
    for (x, y) in ((-34, -6), (30, -6), (-12, -34), (12, -34)):
        cyl(0.12, 10, O + V((x, y, 0)), M("#6a6e74", rough=0.4, metal=0.7), seg=12, name=f"{tag}_pole")
        box((1.2, 0.4, 0.2), O + V((x, y, 10)), emit_mat(f"{tag}_sod", (1.0, 0.62, 0.25), 10.0 if night else 0.5), bevel=0.02, name=f"{tag}_head")
        if night: light("SPOT", O + V((x, y, 9.8)), 7000, col=(1.0, 0.64, 0.32), size=0.4, name=f"{tag}_sodspot", spot=110)
    for k in range(14):
        r = random.Random(k + 40); pine(O + V((-60 + k * 9 + r.uniform(-2, 2), 40 + r.uniform(0, 10), 0)), h=r.uniform(7, 11), col="#1f3a2a")
    for k in range(6): snowbank(O + V((-40 + k * 14, -40, 0)), l=10, seed=k, name=f"{tag}_bank")
    for k in range(4): snowbank(O + V((-38 + k * 22, 26, 0)), l=12, seed=k + 9, name=f"{tag}_bankN")
    snow(O + V((0, -4, 0)), size=(90, 70), n=520, top=13, speed=1.5, name=f"{tag}_flakes")
    # people
    P = []
    p = Person(f"{tag}_fueler", at=O + V((13.2, -23.2, 0)), yaw=20, outfit="#3f5f8a", hair="#1b1b1b", hat="cap", hat_color="#c8352f", seed=50, tag_text="")
    p.pose(0, "hold", dur=0.01); p.expr(0, "neutral"); P.append(p)
    p = Person(f"{tag}_walker", at=O + V((-12, -8, 0)), yaw=200, outfit="#2f8a52", hair="#3a2a1e", hat="cap", hat_color="#2f8a52", seed=51, patches=())
    p.walk(0.3, 14, O + V((-24, -21.5, 0)), hz=1.5); p.pose(0, "hold", dur=0.01); P.append(p)
    for i, (x, y, yw, oc) in enumerate(((-27, -22.5, 60, "#e07a2e"), (-25.6, -22.0, 250, "#5a6a7a"))):
        q = Person(f"{tag}_chat{i}", at=O + V((x, y, 0)), yaw=yw, outfit=oc, hair="#2a1a12", hat="flatcap" if i else "cap", hat_color="#3a3d44", seed=52 + i, patches=())
        q.pose(0, "hold", side=1, dur=0.01); q.expr(0, "talk" if i == 0 else "smug"); q.say(1 + i * 3, 5 + i * 3); q.say(20 + i, 26 + i)
        cup = cyl(0.04, 0.12, V((0, 0, 0)), M("#f4f4f0", rough=0.6), seg=12, name=f"{tag}_cup"); q.hold("R", cup, offset=(0, -0.05, 0.02)); P.append(q)
    q = Person(f"{tag}_scraper", at=O + V((XS[6] + 1.6, 1.0, 0)), yaw=-90, outfit="#7a4fd0", hair="#1b1b1b", hat="cap", hat_color="#7a4fd0", seed=55, patches=())
    q.pose(0, "reach", dur=0.01); q.expr(0, "determined"); P.append(q)
    q = Person(f"{tag}_dogwalk", at=O + V((22, -8, 0)), yaw=90, outfit="#c9a227", hair="#7a7a7a", hat="flatcap", hat_color="#5a4a3a", seed=56, patches=())
    q.walk(14, 40, O + V((-4, -8, 0)), hz=1.3); P.append(q)
    if night:
        light("SUN", O + V((0, 0, 30)), 2.2, col=(0.5, 0.62, 1.0), size=2, rot=(-38, 18, 160), name=f"{tag}_moon")
        light("AREA", O + V((0, -40, 25)), 9000, col=(0.45, 0.55, 1.0), size=70, rot=(50, 0, 0), name=f"{tag}_fill")
    else:
        light("SUN", O + V((0, 0, 30)), 3.4, col=(1.0, 0.72, 0.48), size=1.5, rot=(-14, 0, 115), name=f"{tag}_sun")
        light("AREA", O + V((0, -40, 25)), 16000, col=(1.0, 0.82, 0.7), size=80, rot=(50, 0, 0), name=f"{tag}_fill")
    return P

A = V((0, 0, 0))
truck_stop(A, night=True, tag="a")
luis_rig = semi(A + V((LX, 0, 0)), yaw=-90, cab="#1769ff", trailer="#ecebe6", name="luis")
key(luis_rig["root"], -1, loc=A + V((LX, -1.5, 0))); key(luis_rig["root"], W("Luis"), loc=A + V((LX, -1.5, 0)))
key(luis_rig["root"], W("It's") , loc=A + V((LX, 8, 0)))
box((2.2, 2.0, 0.12), A + V((LX, 4.7, 3.84)), M("#f4f7fb", rough=0.7), bevel=0.05, name="a_luissnow")
exhaust(stack_tip(A + V((LX, -1.5, 0)), -90, 1), 0, W("Luis"), rate=2.4, name="a_luispuff0", seed=97)
exhaust(stack_tip(A + V((LX, 8, 0)), -90, 1), W("It's"), T_OFF, rate=2.4, name="a_luispuff", seed=99)
exhaust(stack_tip(A + V((LX, 8, 0)), -90, -1), W("It's"), T_OFF, rate=2.4, name="a_luispuff2", seed=98)
# the "money burning" gag: green bills fly out of Luis's stack
BILL = M("#5fae5a", rough=0.6, emit=0.4)
tipA = stack_tip(A + V((LX, -1.5, 0)), -90, 1)
for k in range(14):
    r = random.Random(200 + k); b = box((0.16, 0.01, 0.07), tipA, BILL, bevel=0.0, name="a_bill")
    ts = W("money") - 0.2 + k * 0.12
    key(b, -1, loc=tipA, scale=0.01, rot=(0, 0, 0)); key(b, ts, loc=tipA, scale=1.0, rot=(0, 0, 0))
    key(b, ts + 1.8, loc=tipA + V((r.uniform(-1.5, 1.5), r.uniform(-1.2, 1.2), r.uniform(2.0, 3.4))), scale=1.0, rot=(r.uniform(-200, 200), r.uniform(-200, 200), r.uniform(-200, 200)))
    key(b, ts + 1.85, scale=0.01)
F = V((0, 2000, 0))
truck_stop(F, night=False, tag="f")
semi(F + V((LX, 8, 0)), yaw=-90, cab="#1769ff", trailer="#ecebe6", name="f_luis", lights_on=False)
box((2.2, 2.0, 0.12), F + V((LX, 4.7, 3.84)), M("#f4f7fb", rough=0.7), bevel=0.05, name="f_luissnow")
lu = Person("luisF", at=F + V((LX + 1.9, 4.2, 0)), yaw=-30, **LUIS)
lu.pose(0, "hold", dur=0.01); lu.expr(0, "happy"); lu.pose(W("barely") - 0.2, "point", side=1); lu.expr(W("moved"), "grin")
mug = cyl(0.045, 0.12, V((0, 0, 0)), M("#1769ff", rough=0.5), seg=12, name="f_mug"); lu.hold("L", mug, offset=(0, -0.05, 0.02))

# ============================================================== B: the numbers (a dark studio with a glowing floor)
B = V((1000, 0, 0))
box((80, 60, 0.05), B + V((0, 0, -0.05)), M("#0d1220", rough=0.25, spec=0.7), bevel=0.0, name="b_floor")
for k in range(15): box((0.04, 60, 0.005), B + V((-28 + k * 4, 0, 0.0)), emit_mat("b_grid", (0.1, 0.4, 1.0), 1.2), bevel=0.0, name="b_gridx")
for k in range(12): box((80, 0.04, 0.005), B + V((0, -22 + k * 4, 0.0)), emit_mat("b_grid2", (0.1, 0.4, 1.0), 1.2), bevel=0.0, name="b_gridy")
pump(B + V((-3.2, 2.0, 0)), col="#1769ff", label="IDLE", name="b_pump")
gal = board(B + V((1.2, 2.6, 0)), 3.4, 1.6, ["0.8 GALLONS", "PER HOUR"], bg="#1769ff", fg="#ffffff", emit=0.8, post=1.4, name="b_rate")
vis(gal, [(W("point") - 0.3, W("Ten") + 0.1)])
doe = board(B + V((1.2, 2.6, 0)), 3.6, 1.7, ["U.S. DEPT. OF ENERGY", "0.8 GAL / HR"], bg="#f4f2ec", fg="#1d2a44", emit=0.3, post=1.4, name="b_doe")
vis(doe, [(W("Department") - 0.3, W("Ten") + 0.1)]); vis(gal, [(W("A") - 0.1, W("Department") - 0.3)])
JUG = M("#e04a1f", rough=0.4, spec=0.6)
for k in range(8):
    j = box((0.32, 0.22, 0.46), B + V((-3.0 + k * 0.6, -1.4, 0)), JUG, bevel=0.06, name="b_jug")
    pop = W("eight", 1, W("bunk")) + k * 0.09
    key(j, -1, scale=0.01); key(j, pop - 0.01, scale=0.01); key(j, pop + 0.18, scale=1.1); key(j, pop + 0.3, scale=1.0)
    key(j, W("At", 1, W("gone")) - 0.05, scale=1.0); key(j, W("At", 1, W("gone")) + 0.25 + k * 0.03, scale=0.01)
night40 = board(B + V((0, 2.6, 0)), 3.8, 1.8, ["$40", "A NIGHT"], bg="#1d2a44", fg="#f2c230", emit=0.9, post=1.4, name="b_40")
vis(night40, [(W("forty") - 0.2, W("Do") + 0.05)])
for k in range(10):     # a stack of twenties growing on "forty dollars"
    s = box((0.5, 0.24, 0.02), B + V((-1.4, -0.6, k * 0.022)), BILL, bevel=0.0, name="b_cash")
    key(s, -1, scale=0.01); key(s, W("forty") + k * 0.05, scale=0.01); key(s, W("forty") + k * 0.05 + 0.12, scale=1.0); key(s, W("Do") + 0.1, scale=1.0); key(s, W("Do") + 0.2, scale=0.01)
chart, bars = bar_chart(B + V((0.4, 2.4, 0)), [("1 NIGHT", 0.03, "#e04a1f"), ("1 MONTH", 0.12, "#e04a1f"), ("1 YEAR", 1.0, "#e04a1f")], h=2.8, w=3.6,
                        title="IDLING: ~$8,000 / YEAR", t_grow=(W("thousand") - 0.2, W("grand")))
vis(chart, [(W("Do") - 0.1, W("Argonne") + 0.1)])
luB = Person("luisB", at=B + V((2.9, -0.6, 0)), yaw=-25, **LUIS)
luB.expr(0, "neutral"); luB.pose(W("point") - 0.1, "point", side=-1); luB.expr(W("eight", 1, W("bunk")), "worried"); luB.pose(W("forty"), "facepalm")
luB.expr(W("forty"), "shocked"); luB.pose(W("grand") - 0.3, "reach"); luB.expr(W("grand"), "shocked"); luB.shake(W("grand"), W("grand") + 0.6, 3)
aim(light("SPOT", B + V((0, -4, 9)), 5000, col=(1.0, 0.95, 0.9), size=0.6, name="b_key", spot=70), B + V((0, 1, 1)))
light("AREA", B + V((0, -10, 8)), 2500, col=(0.6, 0.75, 1.0), size=14, rot=(55, 0, 0), name="b_fill")
light("SUN", B + V((0, 0, 20)), 0.6, col=(0.6, 0.7, 1.0), size=3, rot=(-45, 0, 30), name="b_sun")
# B2: a billion gallons -- a field of drums to the horizon
B2 = V((1000, 1000, 0))
snow_ground(B2, (600, 600), col="#1a2134", name="b2_floor")
r = random.Random(5)
DRC = [M(c, rough=0.4, metal=0.4) for c in ("#2f5d8a", "#c8352f", "#3f8fa8", "#e07a2e")]
for i in range(-16, 17):
    for j in range(0, 26):
        if abs(i) < 2 and j < 3: continue
        cyl(0.29, 0.88, B2 + V((i * 0.75 + r.uniform(-0.05, 0.05), j * 0.75, 0)), DRC[(i * 7 + j * 3) % 4], seg=14, name="b2_drum")
bil = board(B2 + V((0, -2.0, 0)), 5.0, 2.0, ["1,000,000,000+", "GALLONS A YEAR"], bg="#f2c230", fg="#1d2a44", emit=0.6, post=2.0, name="b2_board")
board(B2 + V((0, -2.05, 0)), 3.6, 0.5, ["ARGONNE NATIONAL LAB"], bg="#1d2a44", fg="#f4f4f0", emit=0.6, post=1.4, name="b2_src")
light("SUN", B2 + V((0, 0, 30)), 2.8, col=(1.0, 0.85, 0.7), size=2, rot=(-30, 0, 200), name="b2_sun")
light("AREA", B2 + V((0, -20, 15)), 9000, col=(0.6, 0.7, 1.0), size=40, rot=(60, 0, 0), name="b2_fill")

# ============================================================== C: the diner at dawn (napkin math)
C = V((0, 1000, 0))
diner(C, w=14, d=9, h=3.6, name="c_diner")
diner_booth(C + V((-3.0, 2.6, 0)), name="c_booth"); diner_booth(C + V((1.4, 2.6, 0)), name="c_booth2"); diner_booth(C + V((5.4, 2.6, 0)), col="#2f5d8a", name="c_booth3")
luC = Person("luisC", at=C + V((-3.15, 3.45, 0)), yaw=0, **LUIS)
luC.rise(0, -0.35, 0.01); luC.pose(0, "hold", side=1, dur=0.01); luC.expr(0, "stare"); luC.expr(W("buy"), "smug")
luC.expr(W("math"), "determined"); luC.pose(W("napkin"), "point", side=1); luC.expr(W("napkin"), "shocked")
nap = board(V((0, 0, 0)), 0.36, 0.3, ["0.8 x 10 = 8 GAL", "x $5 = $40", "x 365 = !!!"], bg="#fbfbf6", fg="#1d2a44", depth=0.004, frame="#fbfbf6", name="c_napkin")
luC.hold("L", nap, offset=(0, -0.06, 0.06))
pen = cyl(0.008, 0.14, V((0, 0, 0)), M("#1769ff", rough=0.4), seg=8, rot=(70, 0, 0), name="c_pen"); luC.hold("R", pen, offset=(0, -0.04, 0))
wt = Person("c_waitress", at=C + V((-1.85, 2.0, 0)), yaw=-100, outfit="#e9e5dc", hair="#b07a3c", hair_style="bun", seed=60, tag_text="DOT", trim="#c8352f")
pot = cyl(0.07, 0.18, V((0, 0, 0)), M("#2a2c30", rough=0.3, metal=0.5), seg=14, name="c_pot"); wt.hold("R", pot, offset=(0, -0.05, -0.05))
wt.pose(0, "hold", dur=0.01); wt.expr(0, "happy"); wt.say(W("Luis", 2), W("buy")); wt.expr(W("napkin"), "laugh")
for i in range(4):
    q = Person(f"c_d{i}", at=C + V((-0.5 + i * 1.0, -1.75, 0)), yaw=0, outfit=["#3f5f8a", "#2f8a52", "#7a4fd0", "#c9a227"][i], hair="#3a2a1e",
               hat="cap", hat_color=["#c8352f", "#1d2a44", "#f4f4f0", "#2f8a52"][i], seed=61 + i, patches=())
    q.rise(0, -0.2, 0.01); q.pose(0, ["hold", "chin", "rest", "hold2"][i], dur=0.01); q.expr(0, "neutral")
    if i == 1: q.look(W("napkin"), yaw=-60); q.expr(W("napkin"), "smug")
cook = Person("c_cook", at=C + V((2.5, -3.6, 0)), yaw=180, outfit="#f4f4f0", hair="#1b1b1b", seed=66, tag_text="COOK", trim="#1d2a44")
cook.pose(0, "hold2", dur=0.01); cook.expr(0, "talk"); cook.say(W("Luis", 2), W("napkin"))
light("SUN", C + V((0, 0, 20)), 1.6, col=(1.0, 0.75, 0.5), size=2, rot=(-20, 0, 160), name="c_sun")

# ============================================================== D: the shop (the bunk heater goes in)
D = V((2000, 1000, 0))
box((60, 40, 0.05), D + V((0, 0, -0.05)), M("#8d8a83", rough=0.7), bevel=0.0, name="d_floor")
box((44, 0.3, 8), D + V((0, 10, 0)), M("#d9d4c8", rough=0.8), bevel=0.02, name="d_back")
for sx in (-1, 1): box((0.3, 20, 8), D + V((sx * 22, 0, 0)), M("#d9d4c8", rough=0.8), bevel=0.02, name="d_side")
box((44.4, 20.4, 0.2), D + V((0, 0, 8)), M("#b5b0a5", rough=0.8), bevel=0.02, name="d_roof")
for k in range(4):
    lt = box((3.0, 0.4, 0.08), D + V((-8 + k * 5.4, 2, 7.6)), emit_mat("d_tube", (1.0, 0.97, 0.9), 8.0), bevel=0.01, name="d_tube")
    light("AREA", D + V((-8 + k * 5.4, 2, 7.4)), 600, col=(1.0, 0.96, 0.9), size=3, name="d_lamp")
board(D + V((0, 9.8, 5.2)), 8, 1.2, ["DIESEL & HEAT SHOP"], bg="#c8352f", fg="#ffffff", emit=0.5, name="d_sign")
shop_rig = semi(D + V((-4, 2, 0)), yaw=0, cab="#1769ff", trailer="#ecebe6", name="d_luis", lights_on=False)
# heater on the frame rail just behind the cab, fuel line from the tank lighting up on "runs off the tank"
HT = D + V((-1.1, 0.62, 1.15))
heater = bunk_heater(HT, yaw=0, name="d_heater")
fl = emit_mat("d_fuelline", (1.0, 0.55, 0.15), 0.0)
tube([D + V((-1.5, 0.9, 0.97)), D + V((-1.45, 0.75, 1.05)), D + V((-1.38, 0.64, 1.15)), HT + V((-0.21, 0, 0.07))], 0.025, fl, name="d_line")
kmat(fl, 0, 0.0); kmat(fl, W("tank") - 0.3, 0.0); kmat(fl, W("tank"), 9.0)
mech = Person("d_mech", at=D + V((-1.2, -3.3, 0)), yaw=200, outfit="#1d2a44", hair="#1b1b1b", hat="cap", hat_color="#c8352f", seed=70, tag_text="MECHANIC", trim="#f2c230")
hbox = bunk_heater(V((0, 0, 0)), name="d_heaterbox"); mech.hold("R", hbox, offset=(0, -0.12, 0.05)); vis(hbox, [(-1, W("It", 1, W("heater")))])
vis(heater, [(W("It", 1, W("heater")), DUR + 1)])
mech.pose(0, "hold", dur=0.01); mech.expr(0, "smug"); mech.say(W("So", 1, W("napkin")), W("heater")); mech.pose(W("tank") - 0.2, "point", side=-1)
luD = Person("luisD", at=D + V((0.4, -4.4, 0)), yaw=160, **LUIS)
luD.pose(0, "cross", dur=0.01); luD.expr(0, "neutral"); luD.expr(W("heater"), "happy"); luD.pose(W("sips"), "hips"); luD.expr(W("sips"), "grin")
tc = box((1.2, 0.6, 1.1), D + V((8, 8.6, 0)), M("#c8352f", rough=0.35, metal=0.3), bevel=0.03, name="d_toolchest")
for k in range(4): torus(0.48, 0.18, D + V((10.5, 7.8, 0.18 + k * 0.36)), RUBBER, name="d_tire")
desk(D + V((-9, 7.5, 0)), w=2.4, d=0.9, col="#7d7b76", name="d_bench")
for i, (x, y, yw, pose_) in enumerate(((7.0, 6.5, 200, "reach"), (-9.5, 6.6, 0, "hold2"), (9.5, -6, 140, "hold"))):
    q = Person(f"d_w{i}", at=D + V((x, y, 0)), yaw=yw, outfit=["#3f5f8a", "#5a6a7a", "#2f8a52"][i], hair="#3a2a1e", hat="cap", hat_color="#1d2a44", seed=71 + i, patches=())
    q.pose(0, pose_, dur=0.01); q.expr(0, "neutral")
sun(D + V((0, 0, 30)), energy=2.6, rot=(-40, 10, 30), name="d_sun")

# ============================================================== E: the sleeper bunk at night (+ the dash with the fuel gauge)
E = V((2000, 0, 0))
box((12, 12, 0.05), E + V((0, 0, -0.05)), M("#2a2c31", rough=0.8), bevel=0.0, name="e_floor")
bunk(E, yaw=0, name="e_bunk")
hE = bunk_heater(E + V((0.75, -0.72, 0.0)), name="e_heater"); vis(hE, [(T_OFF, DUR + 1)])
luE = Person("luisE", at=E + V((-0.35, 0.05, 0.19)), yaw=0, **LUIS)
luE.pose(0, "cross", dur=0.01); luE.expr(0, "neutral")
luE.expr(W("Ten"), "worried"); luE.look(W("bunk"), yaw=20)
luE.expr(W("actually"), "sleep"); luE.look(W("actually"), yaw=10, pitch=-12, roll=10); luE.pose(W("actually"), "rest")
luE.look(W("Now") - 0.1, yaw=0, pitch=-15, roll=0); luE.expr(W("Now"), "happy"); luE.pose(W("Now") - 0.1, "hold", side=1)
luE.expr(W("TruLoader"), "grin")
phE = phone(V((0, 0, 0)), screen="TruLoader", name="e_phone"); luE.hold("R", phE, offset=(0, -0.08, 0.05))
key(phE, -1, scale=0.001); key(phE, W("Now") - 0.25, scale=0.001); key(phE, W("Now") - 0.1, scale=1.5)
clk = board(E + V((0.5, 0.5, 1.75)), 0.55, 0.22, ["2:14 AM"], bg="#0d0f14", fg="#e04a1f", emit=1.5, depth=0.03, name="e_clock")
win = box((0.05, 0.9, 0.6), E + V((1.18, 0.0, 1.0)), emit_mat("e_window", (0.15, 0.22, 0.45), 1.4), bevel=0.0, name="e_window")
light("POINT", E + V((0.6, -1.0, 1.4)), 18, col=(0.5, 0.65, 1.0), size=0.3, name="e_blue")
light("AREA", E + V((0, -2.2, 2.0)), 60, col=(1.0, 0.85, 0.7), size=1.5, rot=(60, 0, 0), name="e_fill")
# the dash with the fuel gauge (a few metres away, its own close shot)
G = E + V((5, 0, 0))
box((1.6, 0.6, 1.6), G + V((0, 0.25, 0)), M("#23252b", rough=0.55), bevel=0.06, name="g_dash")
gauge, needle = fuel_gauge(G + V((0, -0.06, 1.3)), t_drop=(W("fuel", 1, W("Next")), W("moved") + 0.4), v0=0.74, v1=0.72, name="g_fuel")
board(G + V((0.55, -0.06, 1.18)), 0.42, 0.2, ["ENGINE OFF"], bg="#0d0f14", fg="#2f8a52", emit=1.2, depth=0.02, name="g_lbl")
box((1.8, 0.05, 1.0), G + V((0, 0.65, 1.6)), GLASS_CLEAR, bevel=0.0, name="g_ws")
box((8, 0.05, 4), G + V((0, 4, 0.6)), emit_mat("g_dawn", (1.0, 0.6, 0.3), 1.6), bevel=0.0, name="g_dawn")
light("AREA", G + V((0, -1.4, 1.8)), 80, col=(1.0, 0.8, 0.6), size=1.0, rot=(70, 0, 0), name="g_sunrise")

for p in char3d.PEOPLE:          # background crowd never stands still
    if p.name.startswith(("a_fueler", "a_chat", "a_scraper", "f_fueler", "f_chat", "f_scraper", "c_d", "d_w", "a_walker", "f_walker")):
        p.liven(0, DUR, every=1.1)

# ============================================================== cameras (fluid moves)
LT = A + V((LX, 8, 0))
fly(0.0, t("That's"), [A + V((-40, -70, 32)), A + V((-14, -40, 16)), A + V((2, -18, 8)), A + V((6, -6, 5))],
    [A + V((0, 10, 0)), A + V((0, 10, 2)), A + V((LX, 4, 3)), A + V((LX, 0, 3.8))], lens=[20, 20, 22, 24], ease="snap")
orbit(t("That's"), t("Luis"), tipA, 4.0, 40, -20, h0=-0.4, h1=0.2, look_z=0.2, lens=26, r1=3.2)
fly(t("Luis"), t("so"), [A + V((9, -8, 2.4)), A + V((8, -3, 2.0)), A + V((2, -16, 3.2)), A + V((-6, -18, 2.6))],
    [A + V((LX, -4, 1.8)), A + V((LX, 1, 1.6)), A + V((-6, -10, 2.4)), A + V((-8, -12, 2.6))], lens=[22, 22, 24, 26])
fly(t("so"), t("A"), [A + V((LX + 4, -4, 2.0)), A + V((LX + 6, -6, 7)), A + V((LX, -22, 16))], [A + V((LX, 2, 2.6)), A + V((LX, 4, 3.5)), A + V((0, 8, 3))], lens=22, into="cut")
orbit(t("A"), t("That's", 1, W("hour")), B + V((-0.2, 1.0, 0)), 8.0, 20, -12, h0=2.6, h1=2.0, look_z=1.7, lens=20, r1=7.2, into="cut")
fly(t("That's", 1, W("hour")), t("Ten"), [B + V((2.4, -5.4, 2.0)), B + V((1.6, -4.2, 2.1))], B + V((1.2, 2.6, 2.2)), lens=22, into="cut")
fly(t("Ten"), t("eight", 1, W("bunk")), [E + V((1.6, -2.4, 1.5)), E + V((1.1, -2.0, 1.4))], E + V((-0.3, 0.1, 1.05)), lens=24, into="cut")
fly(t("eight", 1, W("bunk")), t("At", 1, W("gone")), [B + V((0.2, -6.4, 1.6)), B + V((-0.4, -5.6, 1.5))], B + V((-0.9, -1.4, 0.35)), lens=22, into="cut")
orbit(t("At", 1, W("gone")), t("Do"), B + V((-0.4, 0.8, 0)), 6.0, 25, -20, h0=2.2, h1=2.0, look_z=1.4, lens=22, r1=5.2)
fly(t("Do"), t("Argonne"), [B + V((4.5, -5.5, 1.4)), B + V((2.5, -5.0, 1.8)), B + V((0.6, -4.4, 2.1))], [B + V((0.4, 2.4, 1.8)), B + V((0.6, 2.4, 2.0)), B + V((0.4, 2.4, 2.1))], lens=22)
fly(t("Argonne"), t("Luis", 2), [B2 + V((0, -9, 3.0)), B2 + V((0, -4, 6)), B2 + V((2, 6, 9)), B2 + V((4, 18, 11))],
    [B2 + V((0, -2, 2.8)), B2 + V((0, 2, 2.0)), B2 + V((0, 14, 0.5)), B2 + V((0, 30, 0))], lens=[24, 22, 20, 20], ease="smooth", into="cut")
orbit(t("Luis", 2), t("So", 1, W("napkin")), C + V((-3.0, 2.7, 0)), 2.7, -30, 25, h0=2.3, h1=2.0, look_z=1.15, lens=22, r1=2.3, into="cut")
fly(t("So", 1, W("napkin")), t("It", 1, W("heater")), [D + V((0, -16, 3.2)), D + V((1.0, -10, 2.4)), D + V((1.6, -7.6, 1.9))], [D + V((-1, 0, 1.8)), D + V((-0.5, -3, 1.5)), D + V((-0.5, -3.8, 1.4))], lens=22, into="cut")
fly(t("It", 1, W("heater")), t("First"), [D + V((3.0, -1.4, 1.0)), D + V((1.0, -0.8, 1.1)), D + V((-0.2, -0.55, 1.15))], [D + V((-1.1, -1.5, 0.8)), HT + V((0.2, 0, 0.05)), HT + V((-0.1, 0, 0.05))], lens=[24, 26, 28])
orbit(t("First"), t("He", 1, W("quiet")), LT + V((0, -6, 0)), 14.0, -20, 20, h0=6.0, h1=4.5, look_z=3.0, lens=22, into="cut")
fly(t("He", 1, W("quiet")), t("Next"), [E + V((0.9, -1.7, 1.5)), E + V((0.6, -1.5, 1.45))], E + V((-0.3, 0.1, 1.0)), lens=26, into="cut")
fly(t("Next"), t("fuel", 1, W("Next")), [F + V((14, -12, 6)), F + V((9, -6, 3.5)), F + V((5.5, -2.5, 2.2))], [F + V((LX, 4, 2.4)), F + V((LX, 4, 2.0)), F + V((LX + 1.9, 4.2, 1.5))], lens=22, into="cut")
fly(t("fuel", 1, W("Next")), t("Now"), [G + V((0.4, -1.9, 1.55)), G + V((0.1, -1.4, 1.42))], G + V((0.15, -0.06, 1.28)), lens=[28, 30], into="cut")
light("POINT", G + V((0, -0.9, 1.7)), 25, col=(1.0, 0.85, 0.7), size=0.2, name="g_key")
orbit(t("Now"), t("Link's"), E + V((-0.3, 0.0, 0)), 2.3, 30, -25, h0=1.6, h1=1.4, look_z=1.0, lens=24, r1=1.8, into="cut")
fly(t("Link's"), DUR, [A + V((LX + 3, -6, 3)), A + V((LX + 2, -18, 9)), A + V((0, -40, 18))], [A + V((LX, 4, 3)), A + V((LX, 4, 2)), A + V((0, 8, 2))], lens=22, into="cut")
