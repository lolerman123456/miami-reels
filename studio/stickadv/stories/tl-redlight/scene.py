# tl-redlight: "Stopped At A Red Light" (TruLoader, Dec 24) -- 49 CFR 392.82: no hand-held phone while driving a CMV, and driving
# includes sitting still at a light; 390.5: holding it to talk, dialing with more than one button, reaching out of the belted seat;
# single tap / headset fine, CB radio not covered; 383.51 Table 2: 2 convictions in 3 years = 60 days, 3 = 120 days. Level 0. Jett.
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
day_sky(top=(0.2, 0.44, 0.95), horizon=(0.86, 0.88, 1.0), warm=0.2, strength=1.0)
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

FOLK = ["#c8352f", "#3f5f8a", "#2f8a52", "#e07a2e", "#f2c230", "#1d2a44", "#d24a7a", "#4aa3a0", "#8a6a52", "#7a4fd0"]
HAIR = ["#3a2a1e", "#7a4a2a", "#1b1410", "#c8a060", "#a86b34", "#5a5a5a"]
ROWCOLS = ["#e8d8b0", "#d98c6a", "#9cc3a4", "#f2e6c8", "#c9a7d8", "#f0c86a", "#a9c4e0", "#e6b4a4", "#f4f0e6", "#b8d0a0"]
def folk(name, at, yaw, i, live=True):
    q = Person(name, at=at, yaw=yaw, outfit=FOLK[i % len(FOLK)], hair=HAIR[i % len(HAIR)], hair_style=["short", "bun", "spiky", "short"][i % 4],
               hat=[None, "cap", None, "flatcap", None, "fedora"][i % 6], hat_color=FOLK[(i + 3) % len(FOLK)], seed=300 + i, patches=())
    if live: q.liven(0, DUR, every=1.1 + (i % 4) * 0.1, seed=i)
    return q

JORDAN = dict(outfit="#7a4fd0", hair="#1b1410", hair_style="bun", hat=None, hat_color="#f2c230", seed=411, patches=("tag",), tag_text="JORDAN")
CABCOL = "#2f8a52"
T_GREEN = W("green") - 0.15
T_RED2 = L(11) - 0.5
GREEN_M = M("#24a148", rough=0.5)
def ok_board(at, txt, name, yaw=0.0, w=2.6, h=0.8, bad=False, post=1.6):
    return board(at, w, h, [txt], yaw=yaw, bg="#3a0f14" if bad else "#0f2a14", fg="#ff6a5a" if bad else "#5ff07a", emit=1.3, post=post, name=name)

# ============================================================== A: the downtown intersection (main street along X, cross street at x=0)
A = V((0, 0, 0))
ground(A, (700, 500), M("#8f8b82", rough=0.8), name="a_ground")
road(A, length=400, width=12.0, name="a_road")
road(A, length=400, width=12.0, axis="y", name="a_cross")
for sy in (-1, 1):
    for xs in ((-200, -8.5), (8.5, 200)):
        cx = (xs[0] + xs[1]) / 2; sidewalk(A + V((cx, sy * 8.8, 0)), xs[1] - xs[0], name="a_walk", curb=-sy)
    for ys in ((-200, -8.5), (8.5, 200)):
        cy = (ys[0] + ys[1]) / 2; sidewalk(A + V((sy * 8.8, cy, 0)), ys[1] - ys[0], axis="y", name="a_walky", curb=-sy)
WHITE = M("#f4f4f0", rough=0.6)
for k in range(7):     # crosswalk in front of the stop line (across the main road) and across the cross street
    box((2.6, 0.7, 0.02), A + V((-7.6, -5.1 + k * 1.7, 0.0)), WHITE, bevel=0.0, name="a_xw")
    box((0.7, 2.6, 0.02), A + V((-5.1 + k * 1.7, -7.6, 0.0)), WHITE, bevel=0.0, name="a_xw2")
box((0.4, 5.6, 0.02), A + V((-9.4, -3.0, 0.0)), WHITE, bevel=0.0, name="a_stopline")
r = random.Random(7)
for sy, yaw in ((1, 0), (-1, 180)):
    for side in (-1, 1):
        x = 11.0 if side > 0 else -11.0
        while abs(x) < 90:
            w_ = r.choice([6.0, 6.4, 7.0]); h_ = r.uniform(8.0, 12.0)
            row_house(A + V((x + side * w_ / 2, 10.4 if sy > 0 else -26.0, 0)), w=w_, h=h_, col=r.choice(ROWCOLS), yaw=yaw, name="a_row", seed=r.randint(0, 999))
            x += side * w_
for k in range(10):    # taller downtown blocks behind
    for sy in (-1, 1):
        hb = r.uniform(18, 40)
        box((14, 12, hb), A + V((-70 + k * 15, 32 if sy > 0 else -46, 0)), M(r.choice(["#a9b4c2", "#c9c3b6", "#8a9aae", "#d8cfc0"]), rough=0.6), bevel=0.1, name="a_tower")
for x in range(-60, 70, 12):
    if abs(x) > 16:
        tree(A + V((x + 3, -7.6, 0.16)), h=5.0, seed=x + 40, col="#3f6a34"); tree(A + V((x - 2, 7.6, 0.16)), h=5.0, seed=x + 90, col="#3f6a34")
for x in (-30, -14, 16, 32): street_lamp(A + V((x, -7.9, 0.16)), h=7.2, yaw=90, name="a_lamp")
# the light (faces -X toward the stopped rig); red -> green -> red again for the loop
def lights(state, name): return traffic_light(A + V((8.4, 8.4, 0.16)), yaw=-90, arm=11.6, state=state, name=name)
tl_r = lights("red", "a_tlr"); tl_g = lights("green", "a_tlg"); tl_r2 = lights("red", "a_tlr2")
vis(tl_r, [(-1, T_GREEN)]); vis(tl_g, [(T_GREEN, T_RED2)]); vis(tl_r2, [(T_RED2, DUR + 1)])
traffic_light(A + V((-8.4, -8.4, 0.16)), yaw=90, arm=11.6, state="green", name="a_tlx")     # the cross street's light (faces +X? it faces the far side)
# Jordan's rig, stopped at the line; rolls through on green
RIG = A + V((-16.2, -3.0, 0))
rig = semi(RIG, yaw=0, cab=CABCOL, trailer="#eeeee8", name="a_rig", lights_on=False)
key(rig["root"], -1, loc=RIG); key(rig["root"], T_GREEN + 0.3, loc=RIG)
key(rig["root"], T_GREEN + 2.3, loc=RIG + V((7.0, 0, 0))); key(rig["root"], DUR + 1, loc=RIG + V((7.0 + 9.0 * (DUR + 1 - T_GREEN - 2.3), 0, 0)))
# the next truck rolls up and stops at the line for the last line
NX = A + V((-16.2, -3.0, 0))
rig2 = semi(NX, yaw=0, cab="#e06a2a", trailer="#d8dde4", name="a_rig2", lights_on=False)
key(rig2["root"], -1, loc=NX + V((-120, 0, 0))); key(rig2["root"], T_GREEN + 1.0, loc=NX + V((-120, 0, 0)))
key(rig2["root"], L(11) - 1.2, loc=NX + V((-12, 0, 0))); key(rig2["root"], L(11) + 0.3, loc=NX)
# cross traffic while the main street is red (along Y, both ways); gone once Jordan has green
SPD = 11.0
for k in range(6):
    sg = 1 if k % 2 == 0 else -1
    ob = pickup(A, yaw=90 if sg > 0 else -90, col=["#f4f4f0", "#2f5d8a", "#c8352f", "#f2c230", "#1d2a44", "#8a8f96"][k], name=f"a_x{k}", lights_on=False, beams=False)
    xx = 3.0 if sg > 0 else -3.0; y0 = -sg * (40 + k * 22)
    key(ob["root"], -1, loc=A + V((xx, y0 - sg * SPD, 0))); key(ob["root"], DUR + 1, loc=A + V((xx, y0 + sg * SPD * (DUR + 1), 0))); lin(ob["root"])
    vis(ob["root"], [(-1, T_GREEN - 0.4), (T_RED2 + 0.8, DUR + 1)])
# oncoming lane: a bus and cars waiting at their own light on the far side
city_bus(A + V((16.0, 3.0, 0)), yaw=180, col="#1769ff", sign="DOWNTOWN", name="a_bus")
pickup(A + V((33.0, 3.0, 0)), yaw=180, col="#c8352f", name="a_onc", lights_on=False, beams=False)
# pedestrians crossing the main street in front of the rig, and people on the corners
for k in range(4):
    q = folk(f"a_ped{k}", A + V((-7.4 + (k % 2) * 0.8, -9.0 - k * 0.6, 0.16)), 0, k, live=False)
    q.walk(0.2 + k * 0.5, 7.0 + k * 0.6, to=A + V((-7.4 + (k % 2) * 0.8, 9.0, 0.16)))
for k, (x, y, yw) in enumerate([(-12, -9.6, 0), (-13.5, -9.2, 20), (12, -9.4, -20), (13.5, 9.4, 180), (-12.5, 9.6, 180), (11.5, 9.2, 160), (-27, -9.3, 10), (22, -9.5, -10)]):
    folk(f"a_c{k}", A + V((x, y, 0.16)), yw, k + 4)
# the rule boards on the near corner (face -Y, toward the camera south of the street)
rb1 = board(A + V((-20.0, -11.8, 0.16)), 3.6, 1.3, ["STOPPED AT A LIGHT", "= STILL DRIVING"], bg="#1d2a44", fg="#f4f4f0", emit=1.0, post=1.6, name="a_rb1")
pop(rb1, W("includes") - 0.1); vis(rb1, [(L(3) - 0.5, L(5))])
sun(A + V((0, 0, 40)), energy=2.6, rot=(-50, 10, 210), col=(1.0, 0.93, 0.82), name="a_sun")
light("AREA", A + V((0, -40, 25)), 6500, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="a_fill")

# ============================================================== B: inside Jordan's cab (she faces +X; driver door on +Y, passenger side -Y)
B = V((1000, 0, 0))
ground(B, (600, 400), M("#8f8b82", rough=0.8), name="b_ground")
road(B + V((0, 0, -0.02)), length=400, width=12.0, name="b_road")
road(B + V((16, 0, -0.02)), length=400, width=12.0, axis="y", name="b_cross")
r = random.Random(11)
for x in range(-60, 80, 7):
    if not (8 < x < 24): row_house(B + V((x, 10.4, 0)), w=6.6, h=r.uniform(8, 12), col=r.choice(ROWCOLS), yaw=0, name="b_row", seed=x + 500)
for x in range(26, 90, 7): row_house(B + V((x, -10.4, 0)), w=6.6, h=r.uniform(8, 12), col=r.choice(ROWCOLS), yaw=180, name="b_rowS", seed=x + 700)
for k in range(8): box((14, 12, r.uniform(20, 40)), B + V((40 + k * 15, 32, 0)), M(r.choice(["#a9b4c2", "#c9c3b6", "#8a9aae"]), rough=0.6), bevel=0.1, name="b_tower")
btl_r = traffic_light(B + V((24.4, 8.4, 0.16)), yaw=-90, arm=11.6, state="red", name="b_tlr"); vis(btl_r, [(-1, T_GREEN)])
btl_g = traffic_light(B + V((24.4, 8.4, 0.16)), yaw=-90, arm=11.6, state="green", name="b_tlg"); vis(btl_g, [(T_GREEN, DUR + 1)])
for k in range(4):     # cross traffic seen through the windshield
    sg = 1 if k % 2 == 0 else -1
    ob = pickup(B, yaw=90 if sg > 0 else -90, col=["#c8352f", "#f4f4f0", "#2f5d8a", "#f2c230"][k], name=f"b_x{k}", lights_on=False, beams=False)
    xx = 16 + (3.0 if sg > 0 else -3.0); y0 = -sg * (30 + k * 18)
    key(ob["root"], -1, loc=B + V((xx, y0 - sg * SPD, 0))); key(ob["root"], DUR + 1, loc=B + V((xx, y0 + sg * SPD * (DUR + 1), 0))); lin(ob["root"])
for k, (x, y) in enumerate([(4, 9.4), (7, 9.6), (-6, 9.5), (28, -9.4)]): folk(f"b_f{k}", B + V((x, y, 0.16)), 180 if y > 0 else 0, k + 20)
# the cab shell (open on the camera's passenger side)
DASH = M("#2a2c30", rough=0.6); SEAT = M("#3a3d44", rough=0.8); TRIM = M("#5a5e66", rough=0.6); BODYC = M(CABCOL, rough=0.4, spec=0.5)
cab = []
cab.append(box((2.6, 2.6, 0.08), B + V((0.1, 0, 0.0)), M("#26282c", rough=0.9), bevel=0.0, name="b_floor"))
cab.append(box((0.5, 2.5, 0.42), B + V((0.95, 0, 0.75)), DASH, bevel=0.06, name="b_dash"))
cab.append(box((0.35, 0.8, 0.06), B + V((0.85, 0.0, 1.15)), M("#1b1d22", rough=0.4), bevel=0.02, name="b_gauges"))
cab.append(box((0.55, 0.65, 0.12), B + V((-0.2, 0, 0.6)), SEAT, bevel=0.05, name="b_cushion"))
cab.append(box((0.18, 0.7, 1.15), B + V((-0.55, 0, 0.6)), SEAT, bevel=0.06, name="b_seatback"))
cab.append(box((0.75, 0.32, 0.8), B + V((-0.05, -0.62, 0.0)), TRIM, bevel=0.05, name="b_console"))       # hides her legs from the camera
cab.append(box((0.55, 0.65, 0.12), B + V((-0.2, -1.25, 0.6)), SEAT, bevel=0.05, name="b_pcushion"))
cab.append(box((0.18, 0.7, 1.15), B + V((-0.55, -1.25, 0.6)), SEAT, bevel=0.06, name="b_pseatback"))
cab.append(box((0.06, 2.6, 1.0), B + V((-0.9, 0, 0.0)), BODYC, bevel=0.0, name="b_rearwall0"))
cab.append(box((0.06, 2.6, 0.5), B + V((-0.9, 0, 1.85)), BODYC, bevel=0.0, name="b_rearwall1"))
cab.append(box((0.2, 0.08, 2.3), B + V((1.2, 1.3, 0.0)), BODYC, bevel=0.0, name="b_apost"))
cab.append(box((0.2, 0.08, 2.3), B + V((1.2, -1.3, 0.0)), BODYC, bevel=0.0, name="b_apostP"))
cab.append(box((2.2, 0.08, 0.95), B + V((0.15, 1.3, 0.0)), BODYC, bevel=0.0, name="b_doorlow"))
cab.append(box((2.2, 0.08, 0.32), B + V((0.15, 1.3, 2.0)), BODYC, bevel=0.0, name="b_doortop"))
cab.append(box((2.3, 2.7, 0.08), B + V((0.15, 0, 2.3)), BODYC, bevel=0.0, name="b_roof"))
cab.append(box((0.1, 2.6, 0.14), B + V((1.2, 0, 2.2)), BODYC, bevel=0.0, name="b_header"))
cab.append(box((0.08, 0.08, 1.0), B + V((0.6, 1.3, 0.95)), BODYC, bevel=0.0, name="b_bpost"))
wheel_m = M("#1b1d22", rough=0.5)
sw = torus(0.2, 0.025, B + V((0.55, 0.0, 1.2)), wheel_m, rot=(0, 60, 0), name="b_wheel")
cyl(0.03, 0.45, B + V((0.7, 0.0, 0.95)), wheel_m, rot=(0, -30, 0), name="b_column")
mount = box((0.06, 0.06, 0.12), B + V((0.85, -0.35, 1.0)), M("#1b1d22", rough=0.4), bevel=0.01, name="b_mount")
mph = phone(B + V((0.84, -0.35, 1.24)), screen="DISPATCH", col="#1769ff", name="b_mph"); mph.scale = (1.6, 1.6, 1.6); mph.rotation_euler.z = math.radians(-70)
vis(mph, [(L(6) - 0.3, L(7))])
cb = box((0.32, 0.22, 0.09), B + V((0.85, 0.55, 0.62)), M("#1b1d22", rough=0.4), bevel=0.01, name="b_cb", origin="center")
cbmic = box((0.05, 0.03, 0.09), B + V((0.7, 0.75, 0.95)), M("#1b1d22", rough=0.4), bevel=0.01, name="b_cbmic", origin="center")
for c, t in (("#5ff07a", "CB"),):
    text(t, B + V((0.68, 0.55, 0.62)), 0.06, emit_mat("b_cbt", (0.4, 1.0, 0.5), 3.0), font=FONT, rot=(90, 0, -90), name="b_cbtext")
# Jordan
jo = Person("jordan", at=B + V((-0.2, 0.0, 0.0)), yaw=90, **JORDAN)
jo.expr(0, "neutral")
belt = tube([B + V((-0.42, 0.33, 1.42)), B + V((-0.12, 0.05, 1.05)), B + V((-0.2, -0.28, 0.72))], 0.025, M("#1b1d22", rough=0.6), name="b_belt")
# the phone: on the passenger seat, ringing; in her hand from "grabs"; back on the seat for the reach demo
T_GRAB = W("grabs") + 0.1
seatph = phone(B + V((-0.15, -1.2, 0.73)), screen="DISPATCH", col="#1769ff", name="b_seatph"); seatph.scale = (1.8, 1.8, 1.8); seatph.rotation_euler.x = math.radians(-90)
vis(seatph, [(-1, T_GRAB), (L(5) - 0.05, W("reach") + 0.35)])
handph = phone(V((0, 0, 0)), screen="DISPATCH", col="#1769ff", name="b_handph"); handph.scale = (2.4, 2.4, 2.4)
jo.hold("R", handph, offset=(0, -0.06, 0.02), rot=(0, 0, -90)); vis(handph, [(T_GRAB, L(5) - 0.05), (W("reach") + 0.35, L(6) - 0.3)])
ring = board(B + V((-0.15, -1.0, 0.85)), 0.6, 0.2, ["RING RING"], bg="#0d1a3a", fg="#8fb4ff", emit=1.5, depth=0.02, name="b_ring")
vis(ring, [(W("Pick") - 0.1, L(1))])
jo.look(L(1), yaw=-60, dur=0.3); jo.expr(W("calls") - 0.1, "worried")
jo.pose(T_GRAB - 0.15, "reach", side=-1); jo.lean_to(T_GRAB - 0.15, roll=-8, dur=0.3)
jo.pose(T_GRAB + 0.35, "headset", side=-1); jo.lean_to(T_GRAB + 0.3, roll=0, dur=0.3); jo.look(T_GRAB + 0.35, yaw=0, dur=0.3); jo.expr(T_GRAB + 0.4, "talk")
jo.say(T_GRAB + 0.5, L(3)); jo.say(L(4), L(5) - 0.2)
jo.expr(W("counts") - 0.1, "shocked")
# reach demo (line 5): leans way out of the belt toward the seat
jo.pose(L(5) + 0.1, "rest", side=-1); jo.look(L(5), yaw=-70, pitch=20, dur=0.3)
jo.pose(W("leaning") - 0.05, "reach", side=-1); jo.lean_to(W("leaning") - 0.05, pitch=18, roll=-24, dur=0.35); jo.expr(W("leaning"), "worried")
jo.lean_to(W("counts", 2) + 0.2, roll=0, pitch=0, dur=0.3); jo.pose(W("counts", 2) + 0.2, "headset", side=-1)
# what's okay (line 6): one tap on the mount, then hands on the wheel
jo.pose(W("tap") - 0.1, "press", side=-1); jo.look(W("tap") - 0.1, yaw=-30, pitch=15, dur=0.25); jo.expr(W("tap"), "happy")
jo.pose(W("headset") - 0.05, "rest", side=-1); jo.look(W("headset"), yaw=0, dur=0.3)
hs = box((0.05, 0.36, 0.05), V((0, 0, 0)), M("#1b1d22", rough=0.4), bevel=0.01, name="b_headset", origin="center")
hs.parent = jo.head; hs.location = (0, 0, 0.3); vis(hs, [(W("headset") - 0.1, L(7))], kids=False)
mic = ball(0.03, V((0, 0, 0)), M("#1b1d22", rough=0.4), name="b_hsmic"); mic.parent = jo.head; mic.location = (-0.22, -0.2, -0.05)
vis(mic, [(W("headset") - 0.1, L(7))], kids=False)
jo.expr(W("CB") - 0.1, "grin"); jo.look(W("CB") - 0.1, yaw=40, pitch=10, dur=0.3)
jo.pose(W("CB") - 0.05, "hold", side=1)
# green light (line 10): hands on the wheel, she lets it ring
jo.pose(L(10), "hold2"); jo.look(L(10), yaw=0, dur=0.3); jo.expr(L(10) + 0.2, "determined")
bb = [ok_board(B + V((0.75, 1.22, 1.62)), "HOLDING IT = VIOLATION", "b_v1", bad=True, w=1.6, h=0.32, post=0.0),
      ok_board(B + V((0.75, 1.22, 1.62)), "2+ BUTTONS = VIOLATION", "b_v2", bad=True, w=1.6, h=0.32, post=0.0),
      ok_board(B + V((0.75, 1.22, 1.62)), "OUT OF THE BELT = VIOLATION", "b_v3", bad=True, w=1.7, h=0.32, post=0.0)]
pop(bb[0], W("counts") - 0.05); vis(bb[0], [(W("counts") - 0.1, W("dialing") - 0.05)])
pop(bb[1], W("dialing") - 0.05); vis(bb[1], [(W("dialing") - 0.1, L(5))])
pop(bb[2], W("counts", 2) - 0.1); vis(bb[2], [(W("counts", 2) - 0.15, L(6))])
okb = [ok_board(B + V((0.75, 1.22, 1.62)), "1 TAP = OK", "b_ok1", w=1.6, h=0.32, post=0.0),
       ok_board(B + V((0.75, 1.22, 1.62)), "HEADSET = OK", "b_ok2", w=1.6, h=0.32, post=0.0),
       ok_board(B + V((0.75, 1.22, 1.62)), "CB RADIO = NOT COVERED", "b_ok3", w=1.7, h=0.32, post=0.0)]
pop(okb[0], W("tap")); vis(okb[0], [(W("tap") - 0.05, W("headset") - 0.05)])
pop(okb[1], W("headset")); vis(okb[1], [(W("headset") - 0.05, W("CB") - 0.05)])
pop(okb[2], W("CB")); vis(okb[2], [(W("CB") - 0.05, L(7))])
light("AREA", B + V((0.2, -2.4, 2.0)), 70, col=(1.0, 0.95, 0.9), size=2.5, rot=(70, 0, 0), name="b_key")
light("AREA", B + V((0.2, 0, 2.2)), 35, col=(0.9, 0.95, 1.0), size=2.0, rot=(0, 0, 0), name="b_top")
sun(B + V((0, 0, 40)), energy=2.6, rot=(-50, 10, 210), col=(1.0, 0.93, 0.82), name="b_sun")

# ============================================================== E: the terminal (the CDL, 60 days, 120 days)
E = V((0, 1000, 0))
ground(E, (600, 400), M("#9a968c", rough=0.85), name="e_ground")
warehouse(E + V((0, 34, 0)), w=70, d=20, h=10, col="#8a6a52", doors=8, sign="NORTHGATE FREIGHT", name="e_wh")
for k in range(5): semi(E + V((-26 + k * 11, 15.0, 0)), yaw=90, cab=["#c8352f", "#1d4f9a", "#f2c230", "#2f8a52", "#e06a2a"][k], trailer="#eeeee8", name=f"e_rig{k}", lights_on=False)
fence(E + V((-60, -16, 0)), E + V((60, -16, 0)), posts=40, name="e_fence")
for k in range(10): pine(E + V((-80 + k * 18, 60, 0)), h=12)
card = board(E + V((0.0, -4.0, 0.0)), 3.6, 2.2, ["COMMERCIAL", "DRIVER LICENSE", "CDL"], bg="#e8eef8", fg="#1d2a44", emit=0.4, post=0.9, name="e_card")
s60 = board(E + V((0.0, -4.2, 0.0)), 3.0, 0.9, ["60 DAYS OFF"], bg="#c8352f", fg="#ffffff", emit=1.2, depth=0.04, post=1.6, name="e_s60")
s60.rotation_euler.y = math.radians(-8); pop(s60, W("sixty") - 0.05); vis(s60, [(W("sixty") - 0.1, L(8))])
s120 = board(E + V((0.0, -4.2, 0.0)), 3.2, 0.9, ["120 DAYS OFF"], bg="#8a0f14", fg="#ffffff", emit=1.2, depth=0.04, post=1.6, name="e_s120")
s120.rotation_euler.y = math.radians(6); pop(s120, W("hundred") - 0.05); vis(s120, [(W("hundred") - 0.1, L(9))])
yrs = board(E + V((-5.5, -3.0, 0.0)), 2.6, 0.9, ["2 IN 3 YEARS"], bg="#3a2a06", fg="#f2c230", emit=1.2, post=1.4, name="e_yrs"); pop(yrs, W("convictions") - 0.05)
th = board(E + V((5.5, -3.0, 0.0)), 2.6, 0.9, ["3 IN 3 YEARS"], bg="#3a2a06", fg="#f2c230", emit=1.2, post=1.4, name="e_th"); pop(th, L(8) - 0.05)
jE = Person("jordanE", at=E + V((-2.8, -6.0, 0.0)), yaw=20, **JORDAN)
jE.expr(L(7), "worried"); jE.pose(W("CDL") - 0.05, "point", side=1); jE.expr(W("sixty") - 0.1, "shocked"); jE.pose(W("sixty"), "facepalm", side=-1)
jE.expr(L(8), "sad"); jE.pose(L(8) + 0.2, "shrug")
for k, (x, y, yw) in enumerate([(-14, 0.0, 30), (-10, 1.0, -20), (12, 0.5, 200), (16, -1.0, 160), (-20, -2.0, 10), (20, -2.5, -10), (8, 12, 180)]):
    folk(f"e_w{k}", E + V((x, y, 0.0)), yw, k + 30)
sun(E + V((0, 0, 40)), energy=2.6, rot=(-50, 10, 200), col=(1.0, 0.93, 0.82), name="e_sun")
light("AREA", E + V((0, -30, 20)), 4500, col=(0.9, 0.92, 1.0), size=60, rot=(55, 0, 0), name="e_fill")

# ============================================================== F: the lot off the road (park somewhere safe; she calls back)
F = V((1000, 1000, 0))
ground(F, (600, 400), M("#6f6c66", rough=0.85), name="f_ground")
road(F + V((0, -24, 0)), length=500, width=12.0, name="f_road")
store(F + V((0, 18, 0)), w=24, d=12, h=5.0, sign="TRUCK PARKING", col="#1769ff", name="f_store")
canopy(F + V((-30, 8, 0)), w=18, d=10, h=5.2, col="#c8352f", name="f_can")
for k in range(3): pump(F + V((-36 + k * 6, 8, 0)), col="#c8352f", name="f_pump")
for k in range(9): box((0.15, 22, 0.02), F + V((-4 + k * 5.0, -2, 0.0)), WHITE, bevel=0.0, name="f_stall")
for k in range(10): tree(F + V((-60 + k * 13, 34, 0)), h=7, seed=k + 800, col="#3f6a34")
for k, cc in enumerate(["#c8352f", "#f2c230", "#1d4f9a"]): semi(F + V((6 + k * 10, -2, 0)), yaw=90, cab=cc, trailer="#eeeee8", name=f"f_rig{k}", lights_on=False)
# Jordan's rig pulls off the road into a stall (line 9), parked from then on
FP = F + V((-1.5, -6.0, 0))
frig = semi(FP, yaw=90, cab=CABCOL, trailer="#eeeee8", name="f_jrig", lights_on=False)
key(frig["root"], -1, loc=FP + V((40.0, -18.0, 0)), rot=(0, 0, 0)); key(frig["root"], L(9) + 0.2, loc=FP + V((40.0, -18.0, 0)), rot=(0, 0, 0))
key(frig["root"], W("park") - 0.3, loc=FP + V((6.0, -14.0, 0)), rot=(0, 0, 60)); key(frig["root"], W("safe") + 0.2, loc=FP, rot=(0, 0, 90))
pk = ok_board(F + V((-8.5, -10.5, 0)), "PARKED = RULE OFF", "f_pk", w=3.0, h=0.9); pop(pk, W("safe") - 0.1)
jF = Person("jordanF", at=FP + V((-1.8, 8.0, 0)), yaw=-60, **JORDAN)
phF = phone(V((0, 0, 0)), screen="DISPATCH", col="#1769ff", name="f_ph"); phF.scale = (1.7, 1.7, 1.7); jF.hold("R", phF, offset=(0, -0.06, 0.02))
jF.hide(-1); jF.show(W("lot") - 0.3)
jF.pose(W("calls", 2) - 0.1, "headset", side=-1); jF.expr(W("calls", 2), "happy"); jF.say(W("calls", 2) + 0.2, DUR)
for k, (x, y, yw) in enumerate([(4, 12, 180), (9, 12.5, 200), (-26, 6, 30), (-22, 10, -40), (16, 13, 160)]): folk(f"f_f{k}", F + V((x, y, 0.0)), yw, k + 40)
sun(F + V((0, 0, 40)), energy=2.8, rot=(-45, 10, 230), col=(1.0, 0.88, 0.72), name="f_sun")

# ============================================================== cameras (explicit points; clear of rigs, walls and boards)
CAB = V((RIG.x + 2.3, RIG.y, 2.2))
# 0 hook: drop from above the intersection down to the stopped cab, the red light hanging in frame
fly(0.0, W("Pick") - 0.05, [V((-40.0, -26.0, 16.0)), V((-22.0, -16.0, 7.0)), V((-8.0, -12.5, 3.0))],
    [V((-6.0, -3.0, 2.0)), V((-10.0, -3.0, 2.8)), V((-11.0, -3.0, 3.4))], lens=[18, 20, 22], ease="glide", energy=0)
# 0b the phone ringing on the passenger seat
fly(W("Pick") - 0.05, L(1), [B + V((0.4, -1.9, 1.45)), B + V((0.25, -1.75, 1.3)), B + V((0.1, -1.65, 1.2))],
    [B + V((-0.15, -1.2, 0.8))] * 3, lens=[28, 30, 32], into="cut", energy=0)
# 1 Jordan waiting at the light: passenger side, the red light through the windshield
fly(L(1), L(2), [B + V((-0.7, -2.4, 1.7)), B + V((-0.4, -2.5, 1.7)), B + V((-0.1, -2.4, 1.7))],
    [B + V((0.9, 0.3, 1.55)), B + V((0.7, 0.2, 1.5)), B + V((0.5, 0.1, 1.45))], lens=[16, 16, 18], into="cut", energy=0)
# 2 she grabs it and holds it to her ear: push in on her
fly(L(2), L(3), [B + V((0.5, -2.5, 1.6)), B + V((0.3, -2.3, 1.6)), B + V((0.15, -2.15, 1.6))],
    [B + V((-0.2, 0.0, 1.3))] * 3, lens=[18, 19, 20], into="cut", energy=0)
# 3 outside: low along the stopped rig to the red light and the rule board
fly(L(3), L(4), [V((-34.0, -11.0, 1.6)), V((-25.0, -13.5, 2.0)), V((-19.5, -18.5, 2.8))],
    [V((-22.0, -3.0, 2.0)), V((-19.0, -9.0, 2.4)), V((-20.0, -11.8, 2.5))], lens=[20, 20, 20], into="cut", energy=0)
# 4 that call counts / dialing: in the cab, a slow arc toward the violation sign behind her
fly(L(4), L(5), [B + V((-0.3, -2.5, 1.7)), B + V((-0.1, -2.6, 1.7)), B + V((0.1, -2.5, 1.7))],
    [B + V((0.3, 0.6, 1.5)), B + V((0.35, 0.7, 1.52)), B + V((0.4, 0.8, 1.55))], lens=[16, 16, 17], into="cut", energy=0)
# 5 leaning out of the belt: from the front corner of the cab, looking back at her reaching
fly(L(5), L(6), [B + V((0.6, -2.6, 1.9)), B + V((0.45, -2.5, 1.9)), B + V((0.3, -2.4, 1.9))],
    [B + V((-0.3, -0.5, 1.05)), B + V((-0.3, -0.5, 1.05)), B + V((-0.3, -0.6, 1.0))], lens=[16, 16, 17], into="cut", energy=0)
# 6 what's okay: the mounted phone, the headset, the CB (one fluid move across the dash)
fly(L(6), L(7), [B + V((0.3, -1.4, 1.45)), B + V((-0.2, -2.4, 1.7)), B + V((0.2, -1.9, 1.4))],
    [B + V((0.84, -0.35, 1.2)), B + V((0.0, 0.2, 1.5)), B + V((0.8, 0.55, 0.75))], lens=[22, 17, 20], into="cut", energy=0)
# 7 the CDL at the terminal: fly in over the parked rigs to the card
fly(L(7), W("Two") - 0.05, [E + V((-6.0, -26.0, 9.0)), E + V((-3.0, -18.0, 5.0)), E + V((-1.5, -13.0, 3.2))],
    [E + V((0.0, 6.0, 3.0)), E + V((0.0, -4.0, 2.2)), E + V((0.0, -4.0, 2.0))], lens=[20, 22, 24], into="cut", energy=0)
fly(W("Two") - 0.05, L(8), [E + V((-7.0, -11.0, 2.4)), E + V((-4.0, -11.5, 2.2)), E + V((-1.0, -11.0, 2.2))],
    [E + V((-3.0, -4.0, 1.8)), E + V((-1.5, -4.0, 2.0)), E + V((0.0, -4.0, 2.2))], lens=[22, 24, 26], into="cut", energy=0)
# 8 three: swing to the other side
fly(L(8), L(9), [E + V((7.0, -11.0, 2.6)), E + V((4.0, -11.5, 2.4)), E + V((2.0, -11.0, 2.3))],
    [E + V((3.5, -3.5, 2.0)), E + V((1.5, -4.0, 2.1)), E + V((0.5, -4.0, 2.2))], lens=[22, 24, 26], into="cut", energy=0)
# 9 off the road into the lot: crane over as the rig turns in and parks
fly(L(9), L(10), [F + V((-20.0, -30.0, 10.0)), F + V((-18.0, -26.0, 8.0)), F + V((-14.0, -22.0, 6.0))],
    [F + V((30.0, -20.0, 1.5)), F + V((10.0, -10.0, 1.5)), F + V((-2.0, -4.0, 1.5))], lens=[20, 20, 22], into="cut", energy=0)
# 10a lets it ring, light turns green: in the cab, the light through the windshield
fly(L(10), W("She", 1, L(10)) - 0.05, [B + V((-0.6, -2.4, 1.7)), B + V((-0.3, -2.45, 1.7)), B + V((0.0, -2.4, 1.65))],
    [B + V((0.6, 0.3, 1.6)), B + V((0.5, 0.2, 1.55)), B + V((0.4, 0.1, 1.5))], lens=[16, 16, 17], into="cut", energy=0)
# 10b she calls back from the lot
fly(W("She", 1, L(10)) - 0.05, L(11), [F + V((-7.0, -4.0, 1.8)), F + V((-5.5, -3.0, 1.75)), F + V((-4.5, -2.6, 1.7))],
    [V(jF.pos.at(L(10))) + V((0, 0, 1.35))] * 3, lens=[22, 24, 26], into="cut", energy=0)
# 11 the last dab: the next rig stopped at the red, rise up over the intersection (loops to the hook)
fly(L(11), DUR, [V((-8.0, -12.5, 3.0)), V((-14.0, -18.0, 8.0)), V((-24.0, -24.0, 14.0))],
    [V((-11.0, -3.0, 3.0)), V((-6.0, -3.0, 2.5)), V((-4.0, 0.0, 2.0))], lens=[22, 20, 18], into="cut", energy=0)
