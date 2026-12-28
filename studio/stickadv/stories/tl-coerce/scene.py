# tl-coerce: "Drive It or Lose the Load" (TruLoader, Dec 28) -- 49 CFR 390.6 + 390.5 "coercion" (carrier, broker, shipper, receiver; the driver must
# have SAID which rule it breaks), 386.12(c): written complaint within 90 days. Ray fictional. L2, Jett. One flow() take per place.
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


from rk_real import *
import rk_trucks
from tl_logo import logo
SUN = (50, 0, 32)
realism(sky="day", blur=0.35, sky_strength=0.95, exposure=0.25, sun_rot=SUN)
RAY = dict(outfit="#2f6f8a", hair="#3a2a1e", hair_style="short", hat="cap", hat_color="#f4f4f0", seed=1301, patches=("tag",), tag_text="RAY")
CABCOL = "#7a2fa0"; RIG = dict(model="longnose", sleeper=1.6, cab=CABCOL, stripe="#e0a83a", trailer_type="reefer", trailer="#f4f4f0")
END = DUR + 1; T4, T7, T9, T10 = L(4), L(7), L(9), L(10)

def bubble(at, w, lines, mine, t0, name, t1=END, h=None):
    """a chat bubble: theirs dark grey (left tail), mine blue (right tail)"""
    h = h or 0.30 + 0.34 * len(lines); c = V(at); col = "#0069ff" if mine else "#5b6475"; m = M(col, rough=0.45, emit=0.25)
    P = [box((w, 0.10, h), c, m, bevel=0.12, origin="center", seg=5, name=name)]; tl_ = box((0.26, 0.07, 0.26), c + V(((w / 2 - 0.18) * (1 if mine else -1), 0.0, -h / 2 + 0.02)), m, bevel=0.03, origin="center", name=name + "_tail"); tl_.rotation_euler.y = math.radians(45); P.append(tl_)
    sz = min(0.30, (w - 0.3) / (max(len(x) for x in lines) * 0.70))
    for q, x in enumerate(lines): P.append(text(x, c + V((0, -0.062, (len(lines) - 1) * 0.17 - q * 0.34)), sz, M("#ffffff", rough=0.4, emit=0.6), font=FONT, extrude=0.004, name=name + "_t"))
    G = group(name + "_g", P, at=c); vis(G, [(t0, t1)]); pop(G, t0) if t0 > 0.05 else None; return G

def gphone(at, title, name):
    """a phone as tall as a billboard, standing on the ground (faces -Y)"""
    o = V(at); P = [box((3.0, 0.24, 5.2), o + V((0, 0.14, 0.1)), M("#15171c", rough=0.25, metal=0.6), bevel=0.11, seg=5, name=name), box((2.74, 0.02, 4.9), o + V((0, 0.012, 0.25)), M("#0c1220", rough=0.3, emit=0.05), bevel=0.0, name=name + "_scr"),
        box((2.74, 0.03, 0.56), o + V((0, 0.0, 4.55)), M("#1d2536", rough=0.4, emit=0.1), bevel=0.0, name=name + "_bar"), text(title, o + V((0, -0.03, 4.82)), 0.26, M("#ffffff", rough=0.4, emit=0.8), font=FONT, name=name + "_ttl"), box((0.7, 0.035, 0.10), o + V((0, -0.004, 5.12)), M("#05060a", rough=0.3), bevel=0.04, name=name + "_isl")]
    for sx in (-1, 1): P.append(box((0.5, 0.9, 0.12), o + V((sx * 1.0, 0.14, 0)), M("#5a6068", rough=0.4, metal=0.7), bevel=0.02, name=name + "_foot"))
    return P

# ================================================================ T: the truck stop (the threat; later the text thread, the plug, the cheat sheet)
T = V((0, 0, 0))
ground(T, (1200, 700), M("#5f8f3a", rough=0.95), name="t_ground"); box((170, 60, 0.03), T + V((0, 12, 0)), M("#45474b", rough=0.9), bevel=0.0, name="t_lot")
store(T + V((-2, 36, 0)), w=26, d=11, h=5.2, sign="TRAVEL PLAZA", col="#b3202a"); canopy(T + V((30, 27, 0)), w=22, d=11, h=6, col="#0069ff")
for k in range(4): pump(T + V((23 + k * 4.5, 27, 0)))
for k in range(14): box((0.13, 15.0, 0.012), T + V((-62 + k * 4.6, 17, 0.032)), LANE, bevel=0.0, name="t_bay")
for k, (x, f) in enumerate(((-13.6, 1), (-18.2, 3), (-22.8, 7), (-32.0, 6))): semi(T + V((x, 17, 0)), yaw=-90, name=f"t_p{k}", lights_on=k % 2 == 0, driver=False, **rk_trucks.fleet(f))
rk_trucks.box_truck(T + V((17, 13.5, 0)), yaw=190, name="t_bt"); pickup(T + V((13.5, 21, 0)), yaw=165, col="#2f5d8a", name="t_pk", beams=False)
for k in range(5): street_lamp(T + V((-34 + k * 17, 8.6 if k != 2 else 26, 0)), h=8.5, lit=False, name=f"t_lamp{k}")
box((40, 0.15, 0.012), T + V((0, -2.2, 0.032)), YEL, bevel=0.0, name="t_yl")
for k in range(10): box((0.15, 3.6, 0.012), T + V((-16 + k * 3.8, -4.0, 0.032)), YEL, bevel=0.0, name="t_yl2")
r = random.Random(9)
for k in range(110): x, y = r.uniform(-240, 240), r.uniform(56, 150); (pine if k % 3 else tree)(T + V((x, y, 0)), h=r.uniform(6, 12), name="t_tree")
for (x, y) in ((-1.5, -3.4), (9.5, -3.0), (3.0, 8.2)): puddle(T + V((x, y, 0.035)), rx=1.2, ry=0.5, col="#2b3038", name="t_pud")
for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type != "SUN"]: bpy.data.objects.remove(o)      # daylight: lamps only cost render time
rig = semi(T + V((0, 4.2, 0)), yaw=0, name="t_rig", driver=False, **RIG)
GP = T + V((0.6, 0.6, 0)); gphone(GP, "BROKER", "t_ph")
bubble(GP + V((-0.12, -0.06, 4.02)), 2.35, ["DRIVE IT", "TONIGHT"], False, -1, "t_b1"); bubble(GP + V((-0.12, -0.06, 2.98)), 2.35, ["OR YOU LOSE", "THE LOAD"], False, W("lose") - 0.15, "t_b2")
xm = mark(GP + V((0.75, -0.32, 3.5)), ok=False, size=1.1, name="t_x"); vis(xm, [(W("illegal") - 0.05, L(3))]); pop(xm, W("illegal") - 0.05)
HB = T + V((9.4, 1.0, 0)); counter(HB + V((0, 0, 1.55)), ["2 HRS LEFT", "1 HR LEFT", "0 HRS LEFT"], [-1, L(1) - 0.3, W("hours", 1, L(1)) - 0.1], w=2.8, h=1.05, fg="#ff6a5a", t_end=L(3), name="t_ck"); ckp = group("t_ckpg", [cyl(0.055, 1.55, HB + V((sx, 0.05, 0)), M("#8a9098", rough=0.4, metal=0.7), name="t_ckp") for sx in (-1.1, 1.1)], at=HB); vis(ckp, [(-1, L(3))])
co = board(T + V((5.9, 0.7, 0)), 3.3, 1.0, ["COERCION"], bg="#f2c230", fg="#111215", emit=0.6, depth=0.12, post=2.35, name="t_co"); cog = group("t_cog", [co], at=T + V((5.9, 0.7, 2.8))); vis(cog, [(W("coercion") - 0.12, L(3))]); pop(cog, W("coercion") - 0.12, 0.16)
ray = Person("rayT", at=T + V((5.4, 0.2, 0)), yaw=-15, **RAY); pt = phone(V((0, 0, 0)), screen="TEXT", name="t_rp"); pt.scale = (2.2, 2.2, 2.2); ray.hold("R", pt, offset=(0, -0.06, 0.10))
ray.pose(0, "hold"); ray.expr(0, "shocked"); ray.look(0, yaw=-22, pitch=8); ray.look(W("That"), yaw=5, pitch=0); ray.expr(L(1), "worried"); ray.pose(L(1) + 0.6, "shrug"); ray.look(L(1) + 0.4, yaw=30, dur=0.2); ray.look(W("broker"), yaw=-15); ray.pose(W("run"), "hips"); ray.expr(L(2), "smug"); ray.pose(W("coercion") - 0.1, "point"); ray.look(L(2), yaw=0)
# the later take: the thread fills in
bubble(GP + V((0.12, -0.06, 2.06)), 2.35, ["I'M OUT OF", "HOURS. NO."], True, L(3) + 0.1, "t_b3"); bubble(GP + V((-0.12, -0.06, 1.14)), 2.35, ["THEN NO MORE", "FREIGHT."], False, W("threaten") - 0.2, "t_b4")
fr = [box((3.3, 0.05, 0.10), GP + V((0, -0.35, z)), emit_mat("t_fr", (1.0, 1.0, 1.0), 1.4), bevel=0.02, name="t_frame") for z in (0.55, 4.62)] + [box((0.10, 0.05, 4.07), GP + V((x, -0.35, 0.6)), emit_mat("t_fr", (1.0, 1.0, 1.0), 1.4), bevel=0.02, name="t_frame") for x in (-1.6, 1.6)]
frg = group("t_frg", fr, at=GP + V((0, -0.35, 2.6))); vis(frg, [(L(8) - 0.05, L(8) + 1.4)]); key(frg, L(8) - 0.05, scale=(1.35, 1, 1.35)); key(frg, L(8) + 0.25, scale=(1, 1, 1))
okm = mark(GP + V((1.0, -0.34, 4.0)), ok=True, size=1.1, name="t_ok"); vis(okm, [(W("counts") - 0.1, T9)]); pop(okm, W("counts") - 0.1)
counter(HB + V((-5.2, 0, 1.55)), ["DAY 1", "DAY 30", "DAY 60", "90 DAYS"], [L(8) + 0.6, L(8) + 0.95, W("ninety") - 0.05, W("days", 1, L(8))], w=2.9, h=1.1, t_end=T9 + 0.5, name="t_90")
ray.hide(L(3)); ray.show(T7 - 0.1); ray.jump(T7 - 0.1, T + V((3.2, -0.1, 0))); ray.pose(T7 - 0.1, "hips"); ray.expr(T7 - 0.1, "smug"); ray.look(T7, yaw=-28, pitch=-8); ray.pose(W("Save", 1, L(8)) - 0.1, "point"); ray.expr(L(8) + 0.4, "happy"); ray.walk(W("complaint") - 0.1, T9 + 0.6, T + V((6.6, 0.0, 0))); ray.yaw.set(T9 + 0.6, 0.0, 0.2); ray.pose(T9 + 0.5, "hold"); ray.expr(T9 + 0.4, "grin"); ray.look(T9 + 0.6, yaw=0); ray.look(W("One", 1, T9), yaw=25); ray.pose(T10 - 0.1, "raise")
PB = T + V((8.9, 0.8, 0)); b2 = board(PB, 2.7, 1.2, ["ONE SEARCH.", "MULTIPLE", "LOAD BOARDS."], bg="#0b2f6b", fg="#ffffff", emit=0.6, post=1.25, name="t_plug"); lg = logo(PB + V((0, -0.08, 2.84)), 0.9, name="t_plogo"); g2 = group("t_plugg", [b2, lg], at=PB + V((0, 0, 1.8))); vis(g2, [(T9 + 0.5, T10 + 0.35)]); pop(g2, T9 + 0.5)
CH = T + V((12.6, -0.2, 0)); ch = cheat_card(CH, "PUSHED PAST YOUR HOURS?", ["1. SAY NO, IN WRITING", "2. NAME THE RULE", "3. SAVE THE TEXT", "4. FILE IN 90 DAYS"], w=3.8, post=0.7, name="t_cheat"); vis(ch, [(T10 - 0.7, END)]); pop(ch, T10 - 0.7, 0.3)
for k, (x, y, yw) in enumerate(((11.5, 9.5, 200), (12.8, 9.0, 150), (-8, 8.4, 30), (-6.9, 7.9, 210), (3.5, 24, 180), (16.4, 8.2, 190))): folk(f"t_f{k}", T + V((x, y, 0)), yw, k + 3, hat=["cap", None, None, "flatcap", None, "cap"][k], hat_color=["#0069ff", "#1d2a44", "#1d2a44", "#5a4632", "#1d2a44", "#c8352f"][k])

# ================================================================ Z: the four who can't do it (one long tracking take past them)
Z4 = V((0, 3000, 0)); ground(Z4, (500, 300), M("#5a5d62", rough=0.9), name="z_lot"); dock_face(Z4 + V((0, 23, 0)), n=11, spacing=3.8, h=10, col="#a08a70", lit=False, open_door=None, name="z_dock")
for k, i in enumerate((-4, -2, 0, 2, 4)): semi(Z4 + V((i * 3.8, 14.8, 0)), yaw=-90, name=f"z_p{k}", lights_on=False, driver=False, **{**rk_trucks.fleet(k + 1), "trailer_type": "van", "length": 8.0, "trailer": ["#f0efe9", "#d9dadc", "#c4552d", "#f0efe9", "#e2d9c0"][k]})
WHO = (("CARRIER", "#0069ff", dict(outfit="#1d2a44", hair_style="short", hair="#5a5a5a")), ("BROKER", "#c8352f", dict(outfit="#c8352f", hat="headset", hair="#1b1410")), ("SHIPPER", "#e07a2e", dict(outfit="#e07a2e", hat="hardhat", hat_color="#f2c230")), ("RECEIVER", "#2f8a52", dict(outfit="#2f8a52", hat="cap", hat_color="#1d2a44", hair_style="bun")))
for k, (nm, col, kw) in enumerate(WHO):
    c = Z4 + V((-5.1 + k * 3.4, 0, 0)); t0 = W(nm.lower(), 1, L(3)); d = dict(hat=None); d.update(kw); q = folk(f"z_{nm}", c, 0, k + 30, live=False, **d); q.pose(0, "cross"); q.expr(0, "smug"); q.liven(0, t0 - 0.2, every=0.9, seed=k); q.pose(t0, "shrug"); q.expr(t0, "shocked")
    box((2.2, 0.75, 0.95), c + V((0, -0.75, 0)), M("#6b4a32", rough=0.6), bevel=0.03, name="z_desk"); box((2.3, 0.85, 0.06), c + V((0, -0.75, 0.95)), M("#8a6340", rough=0.5), bevel=0.02, name="z_desk")
    laptop = [box((0.5, 0.34, 0.03), c + V((0.6, -0.8, 1.01)), M("#9aa0a8", rough=0.3, metal=0.8), bevel=0.01, name="z_lap"), box((0.5, 0.03, 0.34), c + V((0.6, -0.95, 1.03)), M("#9aa0a8", rough=0.3, metal=0.8), bevel=0.01, name="z_lap")]; box((0.3, 0.22, 0.10), c + V((-0.65, -0.8, 1.01)), M("#f4f1e4", rough=0.8), bevel=0.01, name="z_paper"); cyl(0.05, 0.12, c + V((-0.25, -0.85, 1.01)), M(col, rough=0.5), seg=16, name="z_mug")
    board(c + V((0, 0.8, 0)), 2.7, 0.8, [nm], bg=col, fg="#ffffff", emit=0.5, depth=0.08, post=2.45, name=f"z_b{k}")
    x_ = mark(c + V((0.0, 0.5, 2.95)), ok=False, size=1.2, name=f"z_x{k}"); vis(x_, [(t0 + 0.08, END)]); pop(x_, t0 + 0.08)
for k in range(6): cone(Z4 + V((-9.5 + (k % 3) * 0.9, 1.5 + k // 3, 0)), name="z_cone")

# ================================================================ E: Ray's cab (he says it out loud)
E = V((3000, 0, 0)); ground(E, (500, 300), M("#45474b", rough=0.9), name="e_lot")
DASH = M("#262a31", rough=0.7); SEAT = M("#30343c", rough=0.9); TRIM = M("#5a5e66", rough=0.6); BODYC = M(CABCOL, rough=0.4, spec=0.5); Z = 1.0
box((2.6, 2.6, 0.08), E + V((0.1, 0, 1.0)), M("#26282c", rough=0.9), bevel=0.0, name="e_floor")
for (sz, at, m, nm) in [((0.5, 2.5, 0.42), (0.95, 0, 0.75), DASH, "dash"), ((0.55, 0.65, 0.12), (-0.2, 0, 0.6), SEAT, "cush"),
                        ((0.18, 0.7, 1.15), (-0.55, 0, 0.6), SEAT, "back"), ((0.75, 0.32, 0.8), (-0.05, -0.62, 0.0), TRIM, "console"),
                        ((0.55, 0.65, 0.12), (-0.2, -1.25, 0.6), SEAT, "pcush"), ((0.18, 0.7, 1.15), (-0.55, -1.25, 0.6), SEAT, "pback"),
                        ((0.06, 2.6, 1.0), (-0.9, 0, 0.0), BODYC, "rw0"), ((0.06, 2.6, 0.5), (-0.9, 0, 1.85), BODYC, "rw1"),
                        ((0.2, 0.08, 2.3), (1.2, 1.3, 0.0), BODYC, "ap"), ((0.2, 0.08, 2.3), (1.2, -1.3, 0.0), BODYC, "app"),
                        ((2.2, 0.08, 0.95), (0.15, 1.3, 0.0), BODYC, "dl"), ((2.2, 0.08, 0.32), (0.15, 1.3, 2.0), BODYC, "dt"),
                        ((2.3, 2.7, 0.08), (0.15, 0, 2.3), BODYC, "roof"), ((0.1, 2.6, 0.14), (1.2, 0, 2.2), BODYC, "hdr"),
                        ((0.08, 0.08, 1.0), (0.6, 1.3, 0.95), BODYC, "bp"), ((1.8, 2.6, 1.0), (0.1, 0, -1.0), BODYC, "under")]:
    box(sz, E + V((at[0], at[1], at[2] + Z)), m, bevel=0.03, name="e_" + nm)
torus(0.2, 0.025, E + V((0.66, 0.0, 0.99 + Z)), M("#1b1d22", rough=0.5), rot=(0, 60, 0), name="e_wheel")
for k, (x, y, f, yw) in enumerate(((-3, 9.5, 2, 180), (-8, 15, 7, 180), (6, -10, 3, 0))): semi(E + V((x, y, 0)), yaw=yw, name=f"e_p{k}", driver=False, lights_on=True, **rk_trucks.fleet(f))
store(E + V((-34, 4, 0)), w=20, d=10, h=5, sign="TRAVEL PLAZA", col="#b3202a"); [street_lamp(E + V((-14 + k * 9, 20, 0)), h=8, lit=False, name=f"e_l{k}") for k in range(3)]
for k in range(40): pine(E + V((-60 + k * 3.2, 40 + (k * 7) % 13, 0)), h=8 + k % 5, name="e_pine")
rE = Person("rayE", at=E + V((-0.2, 0.0, Z)), yaw=90, **RAY); pe = phone(V((0, 0, 0)), screen="BROKER", name="e_rp"); pe.scale = (2.0, 2.0, 2.0); rE.hold("R", pe, offset=(0, -0.05, 0.08))
rE.pose(0, "hold"); rE.expr(0, "worried"); rE.look(T4 + 0.3, yaw=-25, pitch=10, dur=0.25); rE.expr(W("speak"), "neutral"); rE.look(W("speak"), yaw=0, pitch=0, dur=0.2); rE.pose(L(5), "point"); rE.expr(L(5), "smug"); rE.say(L(6), W("drive", 1, L(6)) + 0.3); rE.expr(L(6), "talk"); rE.pose(L(6), "hold"); rE.pose(W("can't"), "fist"); rE.look(L(6), yaw=-12, dur=0.2); rE.look(W("can't"), yaw=8, dur=0.2)
light("AREA", E + V((1.2, 0, 2.9)), 34, col=(1.0, 0.92, 0.82), size=1.6, rot=(0, -80, 0), name="e_fill")
HD = E + V((-0.2, 0, Z + 1.35))

# ================================================================ cameras: one flow() per place
flow(0.0, L(3), [(0.0, GP + V((2.0, -4.0, 1.6)), GP + V((0.1, 0, 3.5)), 17), (0.9, GP + V((0.3, -5.0, 2.2)), GP + V((0.0, 0, 3.4)), 17), (1.9, GP + V((-0.9, -5.0, 2.6)), GP + V((0.3, 0, 3.2)), 17), (2.9, GP + V((1.8, -4.8, 2.0)), GP + V((2.0, 0, 2.5)), 17),
                 (3.9, T + V((7.8, -5.0, 1.6)), T + V((8.5, 0.6, 1.75)), 17), (5.3, T + V((9.4, -4.9, 1.9)), T + V((7.6, 0.6, 1.7)), 17), (7.0, T + V((5.6, -4.9, 1.5)), T + V((5.2, 0.4, 2.0)), 17), (L(3), T + V((4.6, -5.2, 2.0)), T + V((5.8, 0.6, 2.3)), 17)])
flow(L(3), T4, [(L(3), Z4 + V((-8.6, -6.8, 3.6)), Z4 + V((-3.6, 0, 2.0)), 17), (W("carrier") + 0.25, Z4 + V((-5.8, -5.2, 2.0)), Z4 + V((-5.2, 0, 2.1)), 17), (W("broker", 1, L(3)) + 0.25, Z4 + V((-2.4, -4.8, 1.9)), Z4 + V((-1.7, 0, 2.1)), 17), (W("shipper") + 0.25, Z4 + V((0.6, -4.8, 1.9)), Z4 + V((1.3, 0, 2.1)), 17), (W("receiver") + 0.25, Z4 + V((4.4, -4.9, 2.1)), Z4 + V((4.8, 0, 2.1)), 17), (T4, Z4 + V((7.0, -6.4, 3.0)), Z4 + V((3.8, 0, 2.0)), 17)])
flow(T4, T7, [(T4, HD + V((1.35, -0.75, 0.30)), HD + V((0, 0, -0.05)), 14), (T4 + 1.6, HD + V((1.45, 0.10, 0.12)), HD + V((0, 0, -0.10)), 14), (L(5) + 0.5, HD + V((1.25, 0.70, 0.05)), HD + V((0.02, 0, -0.12)), 14), (L(6), HD + V((1.38, 0.15, 0.02)), HD + V((0, 0, -0.12)), 15), (L(6) + 1.3, HD + V((1.12, -0.32, 0.06)), HD + V((0, 0, -0.10)), 15), (T7, HD + V((1.4, -0.72, 0.28)), HD + V((0, 0, -0.08)), 14)])
flow(T7, DUR, [(T7, GP + V((4.6, -5.4, 1.4)), GP + V((1.2, 0, 2.2)), 17), (T7 + 1.2, GP + V((1.4, -5.6, 2.0)), GP + V((0.6, 0, 2.4)), 17), (L(8), GP + V((-0.6, -5.8, 2.5)), GP + V((0.0, 0, 2.6)), 17), (W("ninety") + 0.1, T + V((3.4, -5.0, 2.0)), T + V((3.6, 0.6, 2.0)), 17), (W("complaint"), T + V((5.0, -4.9, 1.7)), T + V((4.6, 0.6, 1.9)), 17),
                 (T9 + 1.0, T + V((8.2, -4.7, 1.6)), T + V((7.7, 0.4, 1.7)), 17), (T9 + 2.8, T + V((7.2, -5.0, 2.0)), T + V((8.0, 0.4, 1.8)), 17), (T10 + 0.2, CH + V((-1.4, -6.4, 1.8)), CH + V((-0.2, 0, 1.95)), 17), (DUR, CH + V((0.2, -6.0, 2.0)), CH + V((0, 0, 2.0)), 17)])
