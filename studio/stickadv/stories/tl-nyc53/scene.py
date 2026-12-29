# tl-nyc53: "Your 53-foot trailer isn't legal in Brooklyn" (TruLoader, Dec 29) -- NYC DOT size rules: 53 ft trailers only on the parts of
# I-95 / I-695 / I-295 / I-495 that cross the city; on city truck routes the whole combination is 55 ft max; permits only for loads that
# can't be divided. Nina fictional. L2, Jett. One flow() take per place, daylight.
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
NINA = dict(outfit="#0f8f7a", hair="#1b1410", hair_style="bun", hat=None, seed=1733, patches=("tag",), tag_text="NINA")
RIG = dict(model="aero", sleeper=1.8, cab="#e8641b", stripe="#f7f3e8", trailer_type="van", trailer="#f4f4f0")
END = DUR + 1; T1, T2, T3, T4, T5, T6, T7, T8, T9 = [L(i) for i in range(1, 10)]
def dg(o): return o["root"] if isinstance(o, dict) else o
POST = M("#8a9098", rough=0.4, metal=0.7)
def stand(at, vals, times, w, h, z, name, t_end=END, fg="#f2c230", title=None, col="#0069ff"):
    """a ticking counter on two posts, with an optional coloured title board on top"""
    o = V(at); counter(o + V((0, 0, z)), vals, times, w=w, h=h, fg=fg, t_end=t_end, name=name)
    for sx in (-w * 0.38, w * 0.38): cyl(0.055, z, o + V((sx, 0.05, 0)), POST, name=name + "_p")
    if title: board(o + V((0, 0.02, 0)), w, 0.7, [title], bg=col, fg="#ffffff", emit=0.5, depth=0.08, post=z + h + 0.08, name=name + "_h")

# ================================================================ A: a brownstone street in Brooklyn (the rig that shouldn't be there)
A = V((0, 0, 0)); ground(A, (400, 240), M("#6d6a64", rough=0.95), name="a_g"); box((260, 9.5, 0.04), A + V((0, 0, 0)), ASPH, bevel=0.0, name="a_rd")
for j in range(30): box((2.4, 0.12, 0.012), A + V((-87 + j * 6, 0.6, 0.04)), LANE, bevel=0.0, name="a_d")
sidewalk(A + V((0, 6.6, 0)), 150, 3.6, name="a_w1"); sidewalk(A + V((0, -6.3, 0)), 150, 3.2, name="a_w2", curb=1)
BR = ["#8a4a34", "#a65f43", "#6f3b2c", "#b98a63", "#7d4a3a", "#9c5b48"]
for k in range(15): row_house(A + V((-46 + k * 6.5, 9.6, 0)), h=[9.2, 10.4, 9.8][k % 3], col=BR[k % 6], trim="#d9c3a4", seed=k, name=f"a_h{k}")
for k in range(9): box((9.5, 12, [17, 23, 14, 27, 19][k % 5]), A + V((-44 + k * 11, 32, 0)), M(["#7d5546", "#94705c", "#5f6a78", "#8a6250"][k % 4], rough=0.8), name="a_bk")
for k in range(6): street_lamp(A + V((-30 + k * 12.5, 5.3, 0)), yaw=-90, name=f"a_l{k}"); tree(A + V((-24 + k * 12.5, 6.8, 0.1)), h=5.4, name="a_t")
for k, x in enumerate((-22, -15.5, -9, -2.5, 14, 21)): sedan(CARS[(k + 1) % 8], at=A + V((x, 3.7, 0)), name=f"a_c{k}")
ar = semi(V((0, 0, 0)), name="a_rig", logo=False, **{**rk_trucks.fleet(6), "cab": "#7a1f2a"}); mover(ar["root"], -3.0, -1.6, 3.2, A, -0.6, T1 + 0.6); drive_rig(ar, bounce=1.1); wheel_spray(ar, "dust", 0.0, T1, rate=10)
stand(A + V((0.4, -5.6, 0)), ["53 FEET"], [-1], 3.2, 1.2, 1.7, "a_53", title="YOUR TRAILER", col="#0069ff")
bb = board(A + V((6.4, -5.6, 0)), 3.8, 1.35, ["BROOKLYN"], bg="#0f6b3c", fg="#ffffff", emit=0.5, post=2.0, depth=0.1, name="a_bkn")
xa = mark(A + V((6.4, -5.8, 4.35)), ok=False, size=1.7, name="a_x"); vis(xa, [(W("Brooklyn") - 0.05, END)]); pop(xa, W("Brooklyn") - 0.05)
pa = folk("a_p0", A + V((3.4, -5.9, 0.16)), 10, 1, live=False, hat=None); pa.expr(0, "worried"); pa.pose(0.2, "point"); pa.expr(1.3, "shocked"); pa.pose(W("Brooklyn"), "facepalm")
for k, (x, y, yw) in enumerate(((-6.0, 6.4, 20), (2.0, 6.7, -20), (9.5, 6.2, 10), (11.8, 6.9, 200), (16.5, 6.4, 0), (9.6, -5.9, -30))): folk(f"a_f{k}", A + V((x, y, 0.16)), yw, k + 3)

# ================================================================ B: the real map of the city (four highways, nothing else)
B = V((0, 3000, 0)); ground(B, (500, 500), M("#1d4f78", rough=0.35), name="b_sea"); nm = nyc_map(B, 30.0, 0.5); P_ = nm["p"]
ROUTE = [(-73.818, 40.886), (-73.828, 40.870), (-73.834, 40.852), (-73.831, 40.841), (-73.820, 40.826), (-73.805, 40.812), (-73.793, 40.800), (-73.784, 40.784), (-73.774, 40.762), (-73.768, 40.744), (-73.752, 40.749), (-73.732, 40.761)]
rp = [P_(x, y, 0.10) for x, y in ROUTE]; GLO = emit_mat("b_glo", (1.0, 0.62, 0.02), 1.5)
tube([tuple(p) for p in rp], 0.17, GLO, name="b_route")
r = random.Random(9)
for i in range(260):                                   # little city blocks so the slabs read as a city
    lon, lat = r.uniform(-74.02, -73.75), r.uniform(40.58, 40.89); q = P_(lon, lat)
    if min((q - p).length for p in rp) < 1.5: continue
    if not any(abs(lon - a) < wx and abs(lat - b) < wy for a, b, wx, wy in ((-73.955, 40.645, 0.045, 0.045), (-73.83, 40.71, 0.05, 0.035), (-73.88, 40.85, 0.035, 0.03), (-73.985, 40.745, 0.012, 0.02))): continue
    h = r.uniform(0.15, 0.6) * (2.2 if lon < -73.965 and lat > 40.7 else 1); box((0.34, 0.34, h), q, M(r.choice(["#8fa6c4", "#c9d3e0", "#a8764f", "#b9c4d4"]), rough=0.6), bevel=0.0, name="b_blk")
NYB = P_(-73.985, 40.635); board(NYB + V((-3.0, 1.0, 0)), 5.4, 1.5, ["NEW YORK CITY"], bg="#111215", fg="#f2c230", emit=0.6, post=1.4, depth=0.1, name="b_ny")
BK = P_(-73.945, 40.625); board(BK + V((1.6, -0.6, 0)), 3.4, 1.0, ["BROOKLYN"], bg="#0f6b3c", fg="#ffffff", emit=0.5, post=0.9, depth=0.08, name="b_bk")
xb = mark(BK + V((1.6, -0.75, 2.65)), ok=False, size=1.3, name="b_x"); vis(xb, [(W("No") - 0.05, END)]); pop(xb, W("No") - 0.05)
TS_ = [W("cross"), W("parts"), W("four") - 0.05, W("highways")]
for k, (nm_, off) in enumerate((("I-95", rp[1] + V((-2.2, 0.4, 0))), ("I-695", rp[4] + V((-2.4, 0.2, 0))), ("I-295", rp[7] + V((-2.2, 0.0, 0))), ("I-495", rp[9] + V((-1.9, -0.6, 0))))):
    b = board(off, 2.2, 1.0, [nm_], bg="#0a4fb0", fg="#ffffff", emit=0.6, post=0.7, depth=0.08, name=f"b_s{k}"); vis(b, [(TS_[k], END)]); pop(b, TS_[k])
toy = semi(V((0, 0, 0)), name="b_toy", **{**RIG, "driver": False}); tr = toy["root"]; tr.scale = (0.13, 0.13, 0.13)
seg = [(rp[i + 1] - rp[i]).length for i in range(len(rp) - 1)]; tot = sum(seg)
t = T1 - 0.2; Ta, Tb = T2 - 0.3, T3 + 0.3; yaw0 = None
while t <= Tb:
    s = max(0.02, min(0.985, 0.05 + 0.93 * (t - Ta) / (Tb - Ta))) * tot; i = 0
    while i < len(seg) - 1 and s > seg[i]: s -= seg[i]; i += 1
    p = rp[i].lerp(rp[i + 1], s / seg[i]); d = rp[i + 1] - rp[i]; a = math.atan2(d.y, d.x)
    if yaw0 is not None:
        while a - yaw0 > math.pi: a -= 2 * math.pi
        while a - yaw0 < -math.pi: a += 2 * math.pi
        a = yaw0 + (a - yaw0) * 0.22
    yaw0 = a; key(tr, t, loc=p + V((0, 0, 0.17))); tr.rotation_euler.z = a; tr.keyframe_insert("rotation_euler", index=2, frame=rk.F(t) if hasattr(rk, "F") else t * 30); t += 1 / 15

# ================================================================ C: the rest area (the offer, the tape measure)
C = V((0, 6000, 0)); ground(C, (900, 500), M("#5f8f3a", rough=0.95), name="c_g"); box((130, 26, 0.03), C + V((0, 5, 0)), M("#4a4c50", rough=0.9), bevel=0.0, name="c_lot"); freeway(C + V((0, 32, 0)), 2, length=600, name="c_fw")
for k in range(60): pine(C + V((-110 + k * 3.8, 46 + (k * 7) % 19, 0)), h=8 + k % 6, name="c_pine")
semi(C + V((0, 4.6, 0)), name="c_rig", **{**RIG, "driver": False}); REAR = -13.75; FT = 0.3048; X55 = REAR + 55 * FT; X70 = REAR + 71 * FT
for k, (x, f) in enumerate(((-26, 1), (28, 3), (52, 4))): semi(C + V((x, 12.5, 0)), name=f"c_p{k}", lights_on=False, driver=False, **rk_trucks.fleet(f))
for k in range(3): cs = sedan(CARS[k * 2 + 1], at=(0, 0, 0), name=f"c_c{k}"); mover(dg(cs), -330 + k * 40, 32 - 1.85, 25, C, T3 - 0.6, T6 + 0.5)
box((55 * FT, 0.55, 0.03), C + V(((REAR + X55) / 2, 2.2, 0.03)), M("#f2c230", rough=0.6, emit=0.25), bevel=0.0, name="c_tape"); red = box((X70 - X55, 0.55, 0.03), C + V(((X55 + X70) / 2, 2.2, 0.03)), M("#d8202a", rough=0.6, emit=0.5), bevel=0.0, name="c_red")
for k in range(0, 71, 5):
    x = REAR + k * FT; box((0.06, 0.55 if k % 10 == 0 else 0.3, 0.012), C + V((x, 2.2, 0.06)), M("#111215"), bevel=0.0, name="c_tk")
    if k % 10 == 0 and k: q = text(str(k), C + V((x, 1.55, 0.05)), 0.5, M("#ffffff", rough=0.5, emit=0.4), font=FONT, name="c_tn"); q.rotation_euler = (0, 0, 0)
board(C + V((-5.6, 1.0, 0)), 3.3, 1.7, ["NEW OFFER", "DROP:", "BROOKLYN"], bg="#0b2f6b", fg="#ffffff", emit=0.6, post=1.2, depth=0.1, name="c_of")
stand(C + V((X55 - 1.1, 1.4, 0)), ["55 FEET"], [-1], 2.9, 1.1, 1.5, "c_55", title="CITY MAX", col="#0f7a3d")
cylr = cyl(0.05, 3.6, C + V((X55, 2.2, 0)), M("#d8202a", emit=0.6), name="c_line")
stand(C + V((7.2, 1.4, 0)), ["55 FEET", "60 FEET", "65 FEET", "70 FEET"], [-1, T5, W("is", 1, T5), W("seventy") - 0.05], 2.9, 1.1, 1.5, "c_70", title="HER RIG", col="#c8352f", fg="#ff5a4a")
dC = Person("ninaC", at=C + V((-8.6, 0.9, 0)), yaw=15, **NINA); dC.expr(0, "happy"); dC.pose(T3, "hold"); dC.look(T3 + 0.3, yaw=30); dC.expr(W("drop"), "grin"); dC.pose(W("drop"), "point")
dC.jump(11.75, C + V((-1.2, -0.2, 0))); dC.walk(11.8, 15.1, C + V((4.7, 0.4, 0))); dC.yaw.set(15.1, 0.0, 0.2); dC.expr(12.0, "worried"); dC.expr(W("seventy"), "shocked"); dC.pose(W("seventy"), "facepalm")
for k, (x, y, yw) in enumerate(((-12.2, 1.2, 40), (-15.5, 0.6, 200), (12.4, 3.8, 200), (14.0, 1.6, 150), (-3.4, 8.8, 30))): folk(f"c_f{k}", C + V((x, y, 0)), yw, k + 12)

# ================================================================ D: the yard outside the city (the permit, the switch, the plug, the cheat sheet)
D = V((0, 9000, 0)); ground(D, (900, 700), M("#6a8f42", rough=0.95), name="d_g"); box((150, 40, 0.03), D + V((18, 10, 0)), M("#55575c", rough=0.9), bevel=0.0, name="d_lot")
warehouse(D + V((14, 30, 0)), w=70, d=14, h=9, col="#a8937a", doors=8, name="d_wh")
for k in range(34): r2 = random.Random(k); box((r2.uniform(9, 17), r2.uniform(9, 17), r2.uniform(28, 95) * (1.3 if 10 < k < 20 else 1)), D + V((-130 + k * 9.5, 175 + r2.uniform(-18, 18), 0)), M(["#8fa3ba", "#a7b6c8", "#7c90a8", "#b7c2cf"][k % 4], rough=0.6), bevel=0.0, name="d_sky")
for o in [o for o in bpy.data.objects if o.name.startswith("d_sky")]: vis(o, [(T6 - 0.05, END)])
WOOD = M("#b98a56", rough=0.85); BOXM = [M("#c79a62", rough=0.85), M("#b98650", rough=0.85), M("#d6ad78", rough=0.85)]
def pallet(at, nz=3, name="pal"):
    o = V(at); P = [box((1.2, 0.12, 0.05), o + V((0, s * 0.45, 0.10)), WOOD, bevel=0.0, name=name) for s in (-1, 0, 1)] + [box((0.1, 1.05, 0.10), o + V((s * 0.5, 0, 0)), WOOD, bevel=0.0, name=name) for s in (-1, 0, 1)]
    for z in range(nz):
        for i in (-1, 1):
            for j in (-1, 1): P.append(box((0.54, 0.5, 0.42), o + V((i * 0.285, j * 0.265, 0.16 + z * 0.43)), BOXM[(z + i + j) % 3], bevel=0.015, name=name)); P.append(box((0.55, 0.09, 0.006), o + V((i * 0.285, j * 0.265, 0.16 + z * 0.43 + 0.42)), M("#e6d2a8", rough=0.5), bevel=0.0, name=name))
    return group(name, P, at=o)
STL = M("#9a4a2c", rough=0.55, metal=0.4)              # one long steel girder on blocks: can't be split
for z, h, w in ((0.7, 0.12, 0.7), (0.82, 0.9, 0.12), (1.72, 0.12, 0.7)): box((6.4, w, h), D + V((0.2, 2.6, z)), STL, bevel=0.01, name="d_gird")
for sx in (-2.4, 2.8): box((0.5, 1.0, 0.7), D + V((sx, 2.6, 0)), WOOD, bevel=0.03, name="d_blk")
stand(D + V((0.2, 1.2, 0)), ["PERMIT?", "CAN'T SPLIT"], [-1, W("load", 1, T6) - 0.05], 3.5, 1.1, 2.15, "d_pm", title="ONE BIG PIECE", col="#0f7a3d", fg="#46ff8a")
ok1 = mark(D + V((-2.4, 0.9, 1.5)), ok=True, size=1.3, name="d_ok1"); vis(ok1, [(W("load", 1, T6), END)]); pop(ok1, W("load", 1, T6))
for i, (x, y, n) in enumerate(((6.0, 2.4, 3), (7.5, 2.6, 4), (9.0, 2.3, 3), (6.8, 4.1, 4), (8.4, 4.2, 5))): pallet(D + V((x, y, 0)), n, f"d_pl{i}")
stand(D + V((7.5, 1.0, 0)), ["CAN SPLIT", "NO PERMIT"], [-1, W("Pallets") - 0.05], 3.5, 1.1, 2.3, "d_np", title="PALLETS", col="#c8352f", fg="#ff5a4a")
xd = mark(D + V((9.9, 0.7, 1.4)), ok=False, size=1.3, name="d_x"); vis(xd, [(W("Pallets"), END)]); pop(xd, W("Pallets"))
semi(D + V((24, 12.5, 0)), name="d_rig", **{**RIG, "driver": False})
bt = rk_trucks.box_truck(V((0, 0, 0)), col="#0069ff", name="d_box"); br_ = bt["root"]; BX0 = 20.0; TG = W("outside") + 0.25; t = T6 - 0.5
while t <= DUR + 0.4: u = max(0.0, t - TG); key(br_, t, loc=D + V((BX0 + 1.6 * u * u if u < 3 else BX0 + 14.4 + 9.6 * (u - 3), 6.8, 0))); t += 1 / 30
lin(br_); drive_rig(bt, bounce=1.0)
fk = forklift(D + V((13.8, 6.8, 0)), yaw=0, name="d_fk"); fr = dg(fk); fp = pallet(D + V((15.9, 6.8, 0.35)), 3, "d_fp")
for ob, x0 in ((fr, 10.6), (fp, 12.7)): key(ob, T6, loc=D + V((x0 - 1.6, 6.8, 0 if ob is fr else 0.35))); key(ob, T7 - 0.3, loc=D + V((x0 - 1.6, 6.8, 0 if ob is fr else 0.35))); key(ob, W("shorter"), loc=D + V((x0 - 0.2, 6.8, 0 if ob is fr else 0.35)))
stand(D + V((16.0, 2.8, 0)), ["70 FEET", "30 FEET"], [-1, W("shorter") - 0.05], 3.3, 1.15, 1.55, "d_sw", title="SWITCH TRUCKS", col="#0f7a3d", fg="#46ff8a")
okd = mark(D + V((18.9, 2.6, 2.1)), ok=True, size=1.4, name="d_ok2"); vis(okd, [(W("shorter"), END)]); pop(okd, W("shorter"))
dD = Person("ninaD", at=D + V((25.4, 1.6, 0)), yaw=0, **NINA); dD.expr(0, "happy"); dD.liven(0, T8 - 0.3, every=0.9, seed=4); dD.pose(T8, "shrug"); dD.expr(W("finds"), "grin"); TF = W("finds")
pg = phone(V((0, 0, 0)), screen="TruLoader", name="d_ph"); dD.hold("R", pg, offset=(0, -0.06, 0.10)); [key(pg, t, scale=(s_, s_, s_)) for t, s_ in ((-1, 0.001), (TF - 0.12, 0.001), (TF + 0.06, 2.4), (TF + 0.16, 2.2))]; dD.pose(TF, "hold"); dD.pose(W("One", 1, T8) + 0.3, "hold2"); dD.pose(T9, "raise")
PB = D + V((28.6, 1.9, 0)); b2 = board(PB, 2.9, 1.3, ["ONE SEARCH.", "MULTIPLE", "LOAD BOARDS."], bg="#0b2f6b", fg="#ffffff", emit=0.6, post=1.35, name="d_plug"); lg = logo(PB + V((0, -0.08, 3.04)), 0.9, name="d_plogo"); g2 = group("d_plugg", [b2, lg], at=PB + V((0, 0, 1.9))); vis(g2, [(W("TruLoader") - 0.1, END)]); pop(g2, W("TruLoader") - 0.1)
CH = D + V((33.6, 1.6, 0)); ch = cheat_card(CH, "53-FT TRAILER IN NYC", ["4 HIGHWAYS ONLY", "NO CITY DROPS", "CITY MAX: 55 FT TOTAL", "CHECK THE ADDRESS"], w=3.9, post=0.75, name="d_cheat"); vis(ch, [(T9 - 0.6, END)]); pop(ch, T9 - 0.6, 0.3)
for k, (x, y, yw) in enumerate(((3.9, 4.6, 20), (11.4, 4.4, 200), (13.0, 3.6, 40), (22.4, 3.9, 200), (30.8, 4.6, 190), (37.0, 4.4, 200), (-3.6, 4.2, 30))): folk(f"d_f{k}", D + V((x, y, 0)), yw, k + 23, hat=["hardhat", None, "hardhat", None, "cap", None, "hardhat"][k], hat_color=["#f2c230", "#0069ff", "#f4f4f0", "#c8352f", "#0069ff", "#c8352f", "#e07a2e"][k])

# ================================================================ cameras: one flow() per place
flow(0.0, T1, [(0.0, A + V((-3.6, -10.6, 1.3)), A + V((0.3, -4.0, 2.3)), 17), (0.8, A + V((0.6, -12.6, 2.6)), A + V((0.9, -4.0, 2.3)), 17), (W("Brooklyn"), A + V((8.8, -12.2, 1.6)), A + V((6.0, -5.0, 2.9)), 17), (T1, A + V((10.4, -11.6, 2.6)), A + V((6.4, -5.0, 3.0)), 17)])
flow(T1, T3, [(T1, B + V((-9.0, -19.0, 13.0)), B + V((-0.5, 0.5, 0.0)), 18), (W("street"), B + V((2.0, -18.0, 17.0)), B + V((1.5, 2.0, 0.0)), 18), (T2 + 0.15, P_(-73.78, 40.70, 9.0), P_(-73.835, 40.855, 0.4), 18), (W("four"), P_(-73.90, 40.71, 6.4), P_(-73.825, 40.815, 0.6), 18), (W("That's"), P_(-73.835, 40.665, 5.6), P_(-73.785, 40.765, 0.6), 18),
                (W("getting"), P_(-73.86, 40.545, 5.0), P_(-73.915, 40.64, 1.4), 18), (T3, P_(-73.945, 40.535, 3.4), P_(-73.917, 40.62, 1.9), 18)])
flow(T3, T6, [(T3, C + V((-13.0, -4.4, 1.3)), C + V((-7.6, 1.0, 1.8)), 17), (W("drop", 1, T3), C + V((-7.6, -7.4, 2.2)), C + V((-7.0, 1.0, 1.9)), 17), (T4 + 0.1, C + V((-3.8, -6.8, 1.6)), C + V((-6.0, 1.4, 1.9)), 17), (W("whole"), C + V((-4.6, -10.0, 5.6)), C + V((-2.0, 3.0, 1.2)), 17), (W("fifty-five") + 0.15, C + V((-0.6, -6.6, 1.7)), C + V((2.0, 1.8, 2.0)), 17), (W("bumper", 2, T4), C + V((5.6, -6.2, 1.5)), C + V((3.4, 2.0, 2.0)), 17), (W("seventy"), C + V((4.2, -7.4, 2.2)), C + V((6.4, 1.6, 2.1)), 17), (T6, C + V((9.8, -6.0, 3.0)), C + V((6.6, 1.6, 2.1)), 17)])
flow(T6, DUR, [(T6, D + V((-4.6, -5.8, 1.4)), D + V((-0.4, 1.8, 2.1)), 17), (W("load", 1, T6), D + V((0.6, -7.6, 2.8)), D + V((0.1, 1.8, 2.2)), 17), (W("split"), D + V((3.8, -6.6, 1.7)), D + V((1.6, 1.8, 2.2)), 17), (W("Pallets"), D + V((5.0, -7.0, 2.4)), D + V((7.6, 1.4, 2.2)), 17), (T7, D + V((10.6, -6.6, 1.5)), D + V((9.0, 1.6, 2.1)), 17), (W("switch"), D + V((13.8, -8.0, 4.4)), D + V((14.6, 4.0, 1.7)), 17), (W("shorter") + 0.1, D + V((14.0, -6.0, 1.7)), D + V((17.0, 3.6, 2.1)), 17), (W("city", 1, T7), D + V((19.4, -6.4, 2.6)), D + V((20.8, 5.0, 2.0)), 17),
                 (W("passes"), D + V((23.2, -5.0, 1.4)), D + V((25.6, 1.6, 1.9)), 17), (W("TruLoader") + 0.1, D + V((28.8, -5.4, 1.6)), D + V((27.0, 1.7, 2.1)), 17), (W("across"), D + V((26.6, -4.6, 2.4)), D + V((27.6, 1.8, 2.1)), 17), (T9 - 0.1, D + V((31.0, -5.4, 1.5)), D + V((33.2, 1.6, 2.0)), 17), (DUR, D + V((34.6, -4.5, 2.1)), D + V((33.6, 1.6, 2.0)), 17)])
