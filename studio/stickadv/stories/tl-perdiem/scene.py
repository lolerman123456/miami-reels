# tl-perdiem: "Eighty dollars a day for food, no food receipts" (TruLoader, Dec 29) -- IRS Notice 2026-60 (special transportation M&IE rate $80/day
# CONUS), Pub 463 (80% for drivers under hours-of-service limits, 3/4 on the first and last day, records of time/place/purpose still needed,
# most employees can't deduct travel). 250 x $64 = $16,000. Marco fictional. L2, Jett. One flow() take per place, daylight.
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
day_sky(top=(0.2, 0.42, 0.92), horizon=(0.78, 0.87, 1.0), warm=0.1, strength=1.0)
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

TOM = dict(outfit="#2f5d8a", hair="#7a4a2a", hair_style="short", hat="cap", hat_color="#e07a2e", seed=1271, patches=("tag",), tag_text="TOM")
CABCOL = "#2f8a52"; CARS = ["#f4f4f0", "#c8352f", "#2f5d8a", "#f2c230", "#1b1d22", "#8a8f96", "#2f8a52", "#7a4fd0"]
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

def country(c, seed=1, size=(1400, 600)):
    ground(c, size, M("#56773a", rough=0.95), name="cy_ground")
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


from rk_real import *
import rk_trucks
from tl_logo import logo
SUN = (52, 0, 34)
realism(sky="day", blur=0.35, sky_strength=0.95, exposure=0.25, sun_rot=SUN)
MARCO = dict(outfit="#e0a020", hair="#3a2a1e", hair_style="short", hat="cap", hat_color="#0e7c86", seed=1811, patches=("tag",), tag_text="MARCO")
RIG = dict(model="longnose", sleeper=1.6, cab="#0e7c86", stripe="#f2efe6", trailer_type="reefer", trailer="#f4f4f0")
END = DUR + 1; T1, T2, T3, T4, T5, T6, T7, T8 = [L(i) for i in range(1, 9)]
def dg(o): return o["root"] if isinstance(o, dict) else o
POST = M("#8a9098", rough=0.4, metal=0.7)
def stand(at, vals, times, w, h, z, name, t_end=END, fg="#f2c230", title=None, col="#0069ff"):
    """a ticking counter on two posts, with an optional coloured title board on top"""
    o = V(at); counter(o + V((0, 0, z)), vals, times, w=w, h=h, fg=fg, t_end=t_end, name=name)
    for sx in (-w * 0.38, w * 0.38): cyl(0.055, z, o + V((sx, 0.05, 0)), POST, name=name + "_p")
    if title: board(o + V((0, 0.02, 0)), w, 0.7, [title], bg=col, fg="#ffffff", emit=0.5, depth=0.08, post=z + h + 0.08, name=name + "_h")

def cactus(at, h=2.6, name="cact"):
    o = V(at); G = M("#4f7a3f", rough=0.85); cyl(0.20, h, o, G, seg=14, name=name); ball(0.20, o + V((0, 0, h)), G, name=name, seg=14)
    for sx, z in ((-1, 0.45), (1, 0.6)): cyl(0.12, 0.5, o + V((sx * 0.5, 0, h * z)), G, rot=(0, -90 * sx, 0), seg=12, name=name); cyl(0.12, 0.8, o + V((sx * 0.5, 0, h * z)), G, seg=12, name=name); ball(0.12, o + V((sx * 0.5, 0, h * z)), G, name=name, seg=12); ball(0.12, o + V((sx * 0.5, 0, h * z + 0.8)), G, name=name, seg=12)
CASH = M("#3f8f55", rough=0.75); BAND = M("#f2efe6", rough=0.6)
def cash(at, t_on, name="cash"):
    """a brick of bills that drops in"""
    o = V(at); g = group(name, [box((0.95, 0.46, 0.24), o, CASH, bevel=0.015, name=name), box((0.22, 0.47, 0.245), o, BAND, bevel=0.0, name=name)], at=o)
    vis(g, [(t_on, END)]); key(g, t_on, loc=o + V((0, 0, 1.6))); key(g, t_on + 0.16, loc=o); return g

# ================================================================ A: the burger stand ($80 a day, receipts in the bin)
A = V((0, 0, 0)); ground(A, (500, 300), M("#7a7d80", rough=0.92), name="a_g"); store(A + V((3, 9, 0)), w=20, d=8, h=4.6, sign="BURGERS", col="#c8352f")
semi(A + V((22, 15.5, 0)), yaw=0, name="a_p0", lights_on=False, driver=False, **rk_trucks.fleet(1)); semi(A + V((-18, 14, 0)), yaw=0, name="a_p1", lights_on=False, driver=False, **rk_trucks.fleet(7))
for k in range(40): pine(A + V((-80 + k * 4.2, 34 + (k * 7) % 15, 0)), h=8 + k % 6, name="a_pine")
stand(A + V((0, 0.4, 0)), ["$80 A DAY"], [-1], 3.6, 1.35, 1.6, "a_80", title="FOR FOOD", col="#0f7a3d", fg="#46ff8a")
BUN = M("#d9984a", rough=0.7); BG = A + V((3.5, 0.5, 1.05)); cyl(0.95, 1.0, A + V((3.5, 0.5, 0)), M("#c8352f", rough=0.5), seg=40, name="a_pl")
bgr = group("a_bgr", [cyl(0.95, 0.30, BG, BUN, seg=48, bevel=0.1, name="a_bb"), cyl(0.99, 0.22, BG + V((0, 0, 0.30)), M("#6a3a22", rough=0.85), seg=48, bevel=0.06, name="a_mt"), box((1.55, 1.55, 0.05), BG + V((0, 0, 0.52)), M("#f2b632", rough=0.5), bevel=0.01, rot=(0, 0, 20), name="a_ch"), cyl(1.03, 0.09, BG + V((0, 0, 0.57)), M("#4fa03a", rough=0.8), seg=30, name="a_lt"), cyl(0.92, 0.10, BG + V((0, 0, 0.66)), M("#d8342a", rough=0.5), seg=40, name="a_tm"), ball(0.98, BG + V((0, 0, 0.76)), BUN, scale=(1, 1, 0.62), name="a_bt", seg=40)] + [ball(0.045, BG + V((0.98 * math.sin(p) * math.cos(q), 0.98 * math.sin(p) * math.sin(q), 0.76 + 0.61 * math.cos(p))), M("#f6e6c0", rough=0.6), name="a_ss", seg=8) for p in (0.25, 0.55, 0.85) for q in [n * 0.7 + p for n in range(9)]], at=BG)
key(bgr, -1, rot=(0, 0, 0)); key(bgr, 4.5, rot=(0, 0, 130)); lin(bgr)
BIN = A + V((7.9, 0.2, 0)); cyl(0.55, 1.15, BIN, M("#3a3d44", rough=0.5, metal=0.4), seg=32, name="a_bin"); torus(0.56, 0.05, BIN + V((0, 0, 1.15)), M("#8a9098", rough=0.4, metal=0.7), name="a_rim")
rb = board(BIN + V((0.2, 0.9, 0)), 3.3, 0.95, ["FOOD RECEIPTS"], bg="#f4f2ec", fg="#111215", emit=0.4, post=2.45, depth=0.08, name="a_rb"); xa = mark(BIN + V((0.2, 0.55, 2.1)), ok=False, size=1.2, name="a_x"); vis(xa, [(W("need") - 0.02, END)]); pop(xa, W("need") - 0.02)
PAPER = M("#f6f4ee", rough=0.8); INK = M("#555960", rough=0.8); r = random.Random(4); HP = A + V((6.4, 0.0, 1.35))
for k in range(16):                                    # the receipts fly into the bin
    t0 = 1.35 + k * 0.10; ob = group(f"a_rc{k}", [box((0.17, 0.006, 0.40), HP, PAPER, bevel=0.0, origin="center", name="a_rcp")] + [box((0.11, 0.008, 0.015), HP + V((0, 0, -0.12 + q * 0.06)), INK, bevel=0.0, origin="center", name="a_rci") for q in range(5)], at=HP)
    vis(ob, [(t0, END)]); q1 = BIN + V((r.uniform(-0.25, 0.25), r.uniform(-0.2, 0.2), 1.0 + r.uniform(0, 0.25)))
    for n in range(9): u = n / 8; key(ob, t0 + 0.62 * u, loc=HP.lerp(q1, u) + V((0, 0, 1.15 * 4 * u * (1 - u))), rot=(200 * u * r.uniform(0.5, 1), 340 * u, 90 * u))
mA = Person("marcoA", at=A + V((6.1, 0.1, 0)), yaw=25, **MARCO); mA.expr(0, "happy"); mA.pose(0, "wave"); mA.pose(1.2, "point"); mA.expr(W("need"), "grin"); mA.pose(2.0, "raise"); mA.pose(2.7, "point")
for k, (x, y, yw) in enumerate(((-3.4, 5.4, 20), (1.6, 6.6, 180), (5.6, 5.8, 200), (10.8, 4.6, -30), (12.4, 5.6, 200))): folk(f"a_f{k}", A + V((x, y, 0)), yw, k + 4)

# ================================================================ B: the desert highway (every full day on the road)
B = V((0, 3000, 0)); ground(B, (2400, 1400), M("#c79a66", rough=0.97), name="b_g"); freeway(B, 2, length=1400, name="b_fw"); r = random.Random(3)
for k in range(9): mesa(B + V((-520 + k * 150, 330 + (k % 3) * 90, 0)), w=r.uniform(70, 150), d=60, h=r.uniform(22, 60), seed=k, name="b_mesa")
for k in range(70): cactus(B + V((r.uniform(-60, 230), r.uniform(9, 90), 0)), h=r.uniform(1.8, 3.8), name="b_cac")
for k in range(130): ball(1.0, B + V((r.uniform(-60, 230), r.choice([r.uniform(8, 60), r.uniform(-22, -10)]), 0)), M(r.choice(["#8f8a4a", "#a59a5a", "#77803f"]), rough=0.95), scale=(r.uniform(0.3, 0.7), r.uniform(0.3, 0.7), r.uniform(0.2, 0.45)), name="b_sh", seg=10)
stones(B + V((70, -9.6, 0.02)), (240, 3.0), 1800, cols=("#a8794e", "#8d6844", "#c49a6c", "#7a5a3c"), seed=6)
VB = 16.0; br = semi(V((0, 0, 0)), name="b_rig", **RIG); mover(br["root"], -VB * T1, -1.85, VB, B, T1 - 0.6, T3 + 0.5); drive_rig(br, bounce=1.2); wheel_spray(br, "dust", T1, T3, rate=16)
BX = lambda t: V((VB * (t - T1), 3000 - 1.85, 0))
for k, (dx, col) in enumerate(((-40, 1), (34, 3), (75, 6))): cs = sedan(CARS[col], at=(0, 0, 0), name=f"b_c{k}"); mover(dg(cs), dx - 23 * T1, 1.85, 23, B, T1 - 0.6, T3 + 0.5)
for k, d in enumerate(("MON", "TUE", "WED", "THU", "FRI", "SAT")): board(B + V((17 + k * 12.5, 5.6, 0)), 3.6, 2.5, [d, "$80"], bg=["#0a4fb0", "#0f7a3d"][k % 2], fg="#ffffff", emit=0.5, post=4.7, depth=0.1, name=f"b_d{k}")
SB = B + V((VB * (W("percent") + 0.1 - T1), -6.2, 0)); stand(SB, ["$80", "x 80%", "$64"], [-1, W("eighty", 1, T2) - 0.05, W("Sixty-four") - 0.05], 3.4, 1.35, 1.6, "b_64", title="WRITE OFF EACH DAY", col="#0f7a3d", fg="#46ff8a")

# ================================================================ C: Marco's place (count the days, the home days, the logs)
C = V((0, 6000, 0)); ground(C, (900, 500), M("#6a9a45", rough=0.95), name="c_g"); box((70, 6.4, 0.03), C + V((12, 1.4, 0)), M("#8d8a84", rough=0.92), bevel=0.0, name="c_dr"); freeway(C + V((0, 40, 0)), 2, length=600, name="c_fw")
victorian(C + V((12.5, 15.5, 0.7)), body="#e9e2d0", trim="#ffffff", accent="#0e7c86", roof="#4a3a36", name="c_house"); semi(C + V((-7.5, 8.6, 0)), name="c_rig", **{**RIG, "trailer_type": None, "driver": False}); pickup(C + V((22, 9.5, 0)), yaw=200, col="#b3202a", name="c_pk", beams=False)
for k in range(12): tree(C + V((-22 + k * 5.4, 23 + (k * 5) % 9, 0)), h=6 + k % 4, name="c_tree")
fence(C + V((-24, 21, 0)), C + V((8, 21, 0)), posts=16, name="c_f1"); fence(C + V((18, 21, 0)), C + V((44, 21, 0)), posts=14, name="c_f2"); mailbox(C + V((8.2, 4.9, 0)), col="#0e7c86", name="c_mb"); tufts(C + V((10, 9, 0)), (50, 6), n=150, name="c_tf")
t0 = W("Two") - 0.05; stand(C + V((0, 0.8, 0)), ["1", "50", "100", "150", "200", "250"], [-1] + [t0 + q * 0.12 for q in range(5)], 3.0, 1.45, 1.5, "c_days", title="DAYS ON THE ROAD", col="#0069ff")
t0 = W("sixteen") - 0.40; stand(C + V((4.4, 0.8, 0)), ["$64", "$4,000", "$8,000", "$12,000", "$16,000"], [-1] + [t0 + q * 0.14 for q in range(4)], 3.6, 1.45, 1.5, "c_16", title="OFF TAXABLE INCOME", col="#0f7a3d", fg="#46ff8a")
n = 0
for z in range(5):
    for q in range(4 - z // 2): cash(C + V((2.95 + (z % 2) * 0.3 + q * 1.0, -0.15, 0.02 + z * 0.245)), W("That's", 1, T3) - 0.25 + n * 0.055, name=f"c_ch{n}"); n += 1
stand(C + V((10.0, 0.9, 0)), ["$80", "$60"], [-1, W("three") - 0.05], 2.7, 1.25, 1.6, "c_lv", title="DAY HE LEAVES", col="#e07a2e")
stand(C + V((13.6, 0.9, 0)), ["$80", "$60"], [-1, W("quarters") - 0.05], 2.7, 1.25, 1.6, "c_hm", title="DAY HE'S HOME", col="#e07a2e")
LB = C + V((19.6, 1.0, 0)); box((3.9, 0.16, 2.9), LB + V((0, 0.1, 0.72)), M("#15171c", rough=0.3, metal=0.5), bevel=0.10, seg=5, name="c_tab"); box((3.64, 0.02, 2.65), LB + V((0, 0.012, 0.85)), M("#0c1220", rough=0.4, emit=0.05), bevel=0.0, name="c_tscr"); [cyl(0.06, 0.8, LB + V((sx, 0.12, 0)), POST, name="c_tp") for sx in (-1.3, 1.3)]
text("MARCO'S LOGS", LB + V((0, -0.03, 3.06)), 0.31, M("#9fc4ff", rough=0.4, emit=0.8), font=FONT, name="c_tt")
for k, (ln, wt) in enumerate((("MON  TULSA", W("prove")), ("TUE  DENVER", W("days", 1, T5)), ("WED  BOISE", W("logs")))):
    text(ln, LB + V((-0.32, -0.05, 2.42 - k * 0.62)), 0.34, M("#ffffff", rough=0.4, emit=0.9), font=FONT, extrude=0.004, name="c_row"); ck = mark(LB + V((1.42, -0.12, 2.54 - k * 0.62)), ok=True, size=0.5, name=f"c_ck{k}"); vis(ck, [(wt, END)]); pop(ck, wt)
mC = Person("marcoC", at=C + V((-2.6, 0.2, 0)), yaw=15, **MARCO); mC.expr(0, "happy"); mC.pose(T3, "hips"); mC.pose(W("Two"), "raise"); mC.expr(W("Two"), "grin"); mC.jump(16.0, C + V((7.6, 0.0, 0))); mC.walk(T4 - 0.1, W("home"), C + V((11.8, 0.0, 0))); mC.yaw.set(W("home"), 0.0, 0.2); mC.pose(W("home"), "raise"); mC.expr(W("three"), "worried"); mC.pose(W("three"), "shrug")
mC.jump(20.75, C + V((16.9, 0.0, 0))); mC.yaw.set(20.8, 20.0, 0.1); mC.expr(20.8, "happy"); mC.pose(21.2, "point"); mC.expr(W("logs"), "grin")
wife = folk("c_w", A + C + V((15.8, 3.6, 0)), 200, 6, hat=None, hair_style="bun", hair="#3a2a1e", outfit="#d24a7a"); kid = folk("c_k", C + V((14.9, 3.2, 0)), 200, 4, hat=None, outfit="#f2c230"); dog(C + V((16.9, 3.4, 0)), yaw=200, name="c_dog")

# ================================================================ D: the company terminal (the W-2 catch, the plug, the cheat sheet)
D = V((0, 9000, 0)); ground(D, (900, 600), M("#5d6066", rough=0.92), name="d_g"); warehouse(D + V((8, 32, 0)), w=80, d=16, h=9.5, col="#9fb0bf", doors=9, sign="DISPATCH", name="d_wh")
for k in range(9): semi(D + V((-14 + k * 4.4, 17.5, 0)), yaw=-90, name=f"d_p{k}", lights_on=False, driver=False, logo=False, model="aero", sleeper=1.2, cab="#f1f1ec", stripe="#c8352f", trailer_type="van", trailer="#e9e9e4", length=8.0)
for k in range(50): pine(D + V((-100 + k * 4.6, 60 + (k * 7) % 17, 0)), h=9 + k % 6, name="d_pine")
stand(D + V((0, 1.0, 0)), ["WRITE IT OFF?", "NO"], [-1, W("can't") - 0.05], 3.7, 1.3, 1.6, "d_w2", title="W-2 DRIVER", col="#c8352f", fg="#ff5a4a")
xd = mark(D + V((2.3, 0.6, 1.4)), ok=False, size=1.2, name="d_x"); vis(xd, [(W("can't"), END)]); pop(xd, W("can't"))
w2 = Person("w2", at=D + V((-2.5, 0.2, 0)), yaw=20, outfit="#8a8f96", hair="#1b1410", hair_style="short", hat=None, seed=1901, patches=("tag",), tag_text="LEO"); w2.expr(0, "happy"); w2.pose(T6, "hips"); w2.expr(W("can't"), "shocked"); w2.pose(W("can't"), "facepalm"); w2.look(W("Ask"), yaw=40); w2.pose(W("Ask"), "point"); w2.expr(W("Ask"), "worried")
stand(D + V((6.4, 1.0, 0)), ["PER DIEM PAY?", "ASK THEM"], [-1, W("company", 1, W("Ask")) - 0.05], 3.8, 1.3, 1.6, "d_co", title="YOUR COMPANY", col="#e07a2e")
bos = Person("boss", at=D + V((9.1, 0.3, 0)), yaw=-15, outfit="#1d2a44", hair="#5a5a5a", hair_style="short", hat=None, seed=1907, patches=()); bos.expr(0, "happy"); bos.pose(T6, "cross"); bos.pose(W("pays"), "shrug"); bos.expr(W("pays"), "grin")
semi(D + V((21.0, 8.4, 0)), name="d_rig", **{**RIG, "driver": False})
mD = Person("marcoD", at=D + V((13.4, 1.0, 0)), yaw=0, **MARCO); mD.expr(0, "happy"); mD.pose(T7 - 0.3, "raise"); TF = W("finds"); pg = phone(V((0, 0, 0)), screen="TruLoader", name="d_ph"); mD.hold("R", pg, offset=(0, -0.06, 0.10)); [key(pg, t, scale=(s_, s_, s_)) for t, s_ in ((-1, 0.001), (TF - 0.12, 0.001), (TF + 0.06, 2.4), (TF + 0.16, 2.2))]; mD.pose(TF, "hold"); mD.expr(TF, "grin"); mD.pose(W("All", 1, T7) + 0.3, "hold2"); mD.pose(T8, "raise")
PB = D + V((16.4, 1.3, 0)); b2 = board(PB, 3.5, 1.3, ["FREE LOADS.", "ALL LOAD BOARDS", "IN ONE."], bg="#0b2f6b", fg="#ffffff", emit=0.6, post=1.35, name="d_plug"); lg = logo(PB + V((0, -0.08, 3.04)), 0.9, name="d_plogo"); g2 = group("d_plugg", [b2, lg], at=PB + V((0, 0, 1.9))); vis(g2, [(W("TruLoader") - 0.1, END)]); pop(g2, W("TruLoader") - 0.1)
CH = D + V((21.6, 1.0, 0)); ch = cheat_card(CH, "TRUCKER PER DIEM", ["$80 PER FULL DAY", "WRITE OFF 80% = $64", "OWNER-OPS: YES", "W-2 DRIVER: NO"], w=3.9, post=0.75, name="d_cheat"); vis(ch, [(T8 - 0.6, END)]); pop(ch, T8 - 0.6, 0.3)
for k, (x, y, yw) in enumerate(((-4.6, 5.0, 30), (3.4, 5.6, 200), (4.2, 5.2, 20), (11.2, 4.4, 200), (18.8, 4.4, 180), (24.9, 3.8, 200))): folk(f"d_f{k}", D + V((x, y, 0)), yw, k + 21, hat=[None, "hardhat", None, None, "cap", None][k])

# ================================================================ cameras: one flow() per place
flow(0.0, T1, [(0.0, A + V((-3.0, -6.6, 1.3)), A + V((0.2, 0.5, 2.2)), 17), (0.75, A + V((0.4, -7.6, 2.5)), A + V((1.0, 0.5, 2.1)), 17), (W("IRS"), A + V((5.4, -7.0, 1.5)), A + V((5.0, 0.4, 2.0)), 17), (W("receipt"), A + V((9.4, -6.8, 1.8)), A + V((7.7, 0.4, 2.1)), 17), (T1, A + V((9.8, -5.6, 2.7)), A + V((7.9, 0.5, 2.2)), 17)])
flow(T1, T3, [(T1, (BX, V((15.0, -7.0, 1.5))), (BX, V((5.0, 1.5, 2.2))), 17), (W("flat"), (BX, V((8.0, -11.0, 2.6))), (BX, V((5.6, 3.0, 2.6))), 17), (W("every"), (BX, V((-3.0, -10.6, 4.4))), (BX, V((5.0, 3.0, 2.6))), 17), (W("out"), (BX, V((-15.0, -8.0, 5.6))), (BX, V((0.0, 1.5, 2.2))), 17), (W("owns"), (BX, V((1.0, -8.8, 2.2))), (BX, V((3.6, 0, 1.9))), 17), (W("so"), (BX, V((9.6, -7.4, 1.5))), (BX, V((4.0, 0, 1.9))), 17),
                 (W("percent") + 0.15, SB + V((-1.6, -6.6, 1.6)), SB + V((0.0, 0, 2.4)), 17), (W("Sixty-four") + 0.4, SB + V((1.4, -6.4, 2.4)), SB + V((0, 0, 2.3)), 17), (T3, SB + V((3.6, -5.2, 1.7)), SB + V((0, 0, 2.3)), 17)])
flow(T3, T6, [(T3, C + V((-6.0, -5.6, 1.5)), C + V((-1.2, 0.8, 2.0)), 17), (W("Two") + 0.2, C + V((-1.0, -7.4, 2.5)), C + V((-0.4, 0.8, 2.1)), 17), (W("That's", 1, T3), C + V((3.4, -6.8, 1.5)), C + V((3.4, 0.6, 1.8)), 17), (W("sixteen") + 0.4, C + V((6.6, -7.0, 2.4)), C + V((4.4, 0.6, 1.8)), 17), (W("leaves"), C + V((8.6, -6.8, 1.6)), C + V((9.8, 0.8, 2.1)), 17), (W("home"), C + V((13.8, -8.0, 3.2)), C + V((12.4, 1.0, 2.0)), 17), (W("quarters") + 0.2, C + V((14.6, -6.8, 1.7)), C + V((13.4, 1.0, 2.1)), 17),
                 (W("still"), C + V((15.4, -6.2, 1.6)), C + V((18.4, 0.9, 2.0)), 17), (W("That's", 1, T5), C + V((19.2, -6.8, 2.3)), C + V((19.0, 0.9, 2.0)), 17), (T6, C + V((22.6, -5.6, 1.8)), C + V((19.4, 0.9, 2.0)), 17)])
flow(T6, DUR, [(T6, D + V((-5.6, -5.8, 1.4)), D + V((-1.2, 0.8, 2.0)), 17), (W("Company"), D + V((-1.0, -7.4, 2.6)), D + V((-0.4, 0.8, 2.1)), 17), (W("can't") + 0.2, D + V((2.2, -6.6, 1.6)), D + V((0.3, 0.8, 2.0)), 17), (W("Ask"), D + V((4.4, -7.4, 2.4)), D + V((5.6, 0.8, 2.1)), 17), (W("pays"), D + V((9.2, -6.6, 1.5)), D + V((7.2, 0.8, 2.1)), 17), (T7, D + V((11.0, -6.2, 1.9)), D + V((13.2, 1.0, 1.8)), 17),
                 (W("TruLoader") + 0.1, D + V((16.6, -5.8, 1.5)), D + V((15.0, 1.2, 2.1)), 17), (W("boards", 1, T7), D + V((14.4, -5.4, 2.4)), D + V((15.6, 1.2, 2.1)), 17), (T8 - 0.1, D + V((19.2, -5.8, 1.5)), D + V((21.2, 1.0, 2.0)), 17), (DUR, D + V((22.6, -4.9, 2.1)), D + V((21.6, 1.0, 2.0)), 17)])
