# tl-liftaxle: "The Wheels in the Air" (TruLoader, Dec 18) -- lift axles. 3D route, sunrise quarry + bright day.
import math, os, json, random
from mathutils import Vector as V, Matrix
from rk import *
import rk
from char3d import Person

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
day_sky(top=(0.12, 0.34, 0.86), horizon=(0.78, 0.84, 0.95), warm=0.35, strength=0.7)

def vis(ob, windows, kids=True):
    obs = [ob] + (list(ob.children_recursive) if kids else [])
    for o in obs:
        key(o, -1, hide=True)
        for a, b in windows: key(o, a, hide=False); key(o, b, hide=True)
    rk._const(obs)

def lifts(d, t, up, dur=0.6):
    """key every lift axle of dump truck d: going up (raised 0.35 m) or down, reaching it at t + dur"""
    for lg in d["lifts"]:
        b = V(lg["base_loc"]); z_from, z_to = (0.0, 0.55) if up else (0.55, 0.0)
        key(lg, t, loc=b + V((0, 0, z_from))); key(lg, t + dur, loc=b + V((0, 0, z_to)))

GR = M("#5f8a3f", rough=0.95)
# ============================================================== SET A: a sunny street -- wheels in the air
A = V((0, 0, 0))
ground(A, (600, 400), GR, name="a_ground")
road(A, length=400, axis="x", name="a_road")
box((400, 3.0, 0.15), A + V((0, -6.4, 0)), M("#c9c4b8", rough=0.8), bevel=0.0, name="a_sidewalk")
box((400, 3.0, 0.15), A + V((0, 6.4, 0)), M("#c9c4b8", rough=0.8), bevel=0.0, name="a_sidewalkN")
for k in range(9):
    x = -80 + k * 20
    box((14, 10, 6 + (k % 3) * 2.5), A + V((x, 14, 0)), M(["#d9a066", "#8fb3d9", "#e8d8b0", "#c97a6a", "#a6c49a"][k % 5], rough=0.8), bevel=0.1, name="a_shop")
    board(A + V((x, 8.9, 3.6)), 6.0, 1.0, [["CAFE", "HARDWARE", "BAKERY", "BARBER", "DINER", "TIRES", "BOOKS", "PIZZA", "GYM"][k]], bg=["#c8352f", "#1d2a44", "#f2c230", "#2f8a52", "#e07a2e"][k % 5], fg="#ffffff", name=f"a_sign{k}")
    for j in range(3): box((2.4, 0.05, 2.2), A + V((x - 4 + j * 4, 8.97, 0.6)), M("#2a3a4a", rough=0.1, spec=0.8), bevel=0.0, name="a_window")
for k in range(16): tree(A + V((-75 + k * 10, -8.6, 0)), h=6.5, seed=k, name="a_streettree")
dA = dump_truck(A + V((-60, -1.9, 0)), yaw=0, col="#f2c230", name="dA")
vis(dA["load"], [])                      # empty
for lg in dA["lifts"]: lg["base_loc"] = tuple(lg.location)
for lg in dA["lifts"]: key(lg, -1, loc=V(lg["base_loc"]) + V((0, 0, 0.55)))
key(dA["root"], -1, loc=A + V((-60, -1.9, 0))); key(dA["root"], W("Broken") + 0.3, loc=A + V((-2, -1.9, 0)))
key(dA["root"], W("And") + 0.2, loc=A + V((-2, -1.9, 0)))      # waits at the light while we look at the lifted wheels
key(dA["root"], W("Meet"), loc=A + V((40, -1.9, 0)))
key(dA["root"], W("So", 1, 48.0) - 0.4, loc=A + V((-55, -1.9, 0))); key(dA["root"], W("Want"), loc=A + V((10, -1.9, 0)))
sam = Person("sam", at=A + V((2, -6.6, 0.15)), yaw=-10, outfit="#7a4fd0", hair="#2a1a12", hair_style="bun", seed=31, patches=())
sam.pose(0, "rest", dur=0.01); sam.expr(0, "neutral"); sam.look(W("wheels") - 0.3, yaw=60, pitch=-8); sam.expr(W("hanging"), "shocked")
sam.pose(W("Broken"), "point"); sam.say(W("Broken"), W("Broken") + 0.6); sam.expr(W("Nope"), "stare"); sam.pose(W("purpose"), "shrug"); sam.expr(W("purpose"), "happy")
sl = cyl(0.08, 4.5, A + V((4.5, -5.2, 0)), M("#2a2c30", rough=0.4, metal=0.6), seg=12, name="a_slpole"); box((0.35, 0.3, 0.9), A + V((4.5, -5.0, 4.5)), M("#1b1d22", rough=0.4), bevel=0.03, name="a_slbox")
for k, c in enumerate(((1, 0.1, 0.05), (1, 0.7, 0.1), (0.2, 1, 0.3))): ball(0.1, A + V((4.5, -5.17, 5.2 - k * 0.28)), emit_mat(f"a_sl{k}", c, 8.0 if k == 0 else 0.3), name="a_sllamp", seg=12)
dog = ball(0.25, A + V((3.2, -6.8, 0.5)), M("#b07a3c", rough=0.8), scale=(1.6, 0.8, 0.8), name="a_dog")
for i, (x, col) in enumerate([(-10, "#e07a2e"), (-14, "#2f8a52"), (12, "#c8352f"), (18, "#3f5f8a")]):
    p = Person(f"a_ped{i}", at=A + V((x, -6.4 + (i % 2) * 0.6, 0.15)), yaw=90 if i % 2 else -90, outfit=col, hair="#3a2a1e", hair_style="bun" if i == 1 else "short", seed=40 + i, patches=())
    p.pose(0, ["hold", "rest", "hips", "rest"][i], dur=0.01); p.expr(0, "neutral"); p.walk(0, 9, A + V((x + (8 if i % 2 else -8), -6.4 + (i % 2) * 0.6, 0.15)), hz=1.5)
sun(A + V((0, 0, 50)), energy=3.6, rot=(-48, 10, 150), name="a_sun")
light("AREA", A + V((0, -40, 30)), 7000, col=(0.75, 0.85, 1.0), size=70, rot=(50, 0, 0), name="a_fill")

# ============================================================== SET B: the quarry at sunrise
B = V((1000, 0, 0))
ground(B, (500, 400), M("#a89276", rough=0.95), name="b_floor")
quarry_wall(B + V((0, 30, 0)), w=200, tiers=4, step=7, h=6, col="#b39a7a", name="b_wall")
for k, (x, y, r, h) in enumerate([(-30, 12, 8, 6), (-14, 18, 6, 4.5), (24, 14, 9, 6.5), (40, 20, 6, 4)]): gravel_pile(B + V((x, y, 0)), r, h, col=["#9a8f80", "#b0a490", "#8a8070", "#a89c88"][k], name="b_pile")
box((26, 2.0, 0.6), B + V((-22, 24, 7)), M("#3a3d44", rough=0.5, metal=0.5), bevel=0.0, rot=(0, -16, 0), name="b_conveyor")
for k in range(4): box((0.3, 0.3, 4 + k * 1.6), B + V((-32 + k * 6, 24, 0)), M("#f2b632", rough=0.5, metal=0.4), bevel=0.0, name="b_leg")
dB = dump_truck(B + V((0, 0, 0)), yaw=0, col="#f2c230", name="dB")
for lg in dB["lifts"]: lg["base_loc"] = tuple(lg.location)
for lg in dB["lifts"]: key(lg, -1, loc=V(lg["base_loc"]) + V((0, 0, 0.55)))
lifts(dB, W("push") - 0.1, up=False, dur=1.4)
lifts(dB, W("she", 1, 44.0) - 0.2, up=True, dur=0.8)
vis(dB["load"], [(W("drops") + 0.45, DUR + 1)])
lo = loader(B + V((-1.2, 7.2, 0)), yaw=-90, name="ld")
key(lo["arm"], -1, rot=(0, 0, 0)); key(lo["arm"], W("Then") - 0.2, rot=(0, 0, 0)); key(lo["arm"], W("drops") - 0.2, rot=(0, -40, 0)); key(lo["arm"], W("drops") + 0.4, rot=(0, -40, 0)); key(lo["arm"], W("bed") + 0.5, rot=(0, 0, 0)); ease_keys(lo["arm"])
vis(lo["rocks"], [(-1, W("drops") + 0.3)], kids=False)
for k in range(14):
    r = random.Random(k); rk_ = ball(r.uniform(0.15, 0.35), B + V((-1.2 + r.uniform(-1.2, 1.2), 3.0 + r.uniform(-0.3, 0.3), 5.0 + r.uniform(0, 1.0))), M("#9a8f80", rough=0.95), name="b_rock", seg=10)
    key(rk_, -1, loc=rk_.location); key(rk_, W("drops"), loc=rk_.location); key(rk_, W("drops") + 0.45, loc=B + V((-1.2 + r.uniform(-2.5, 2.5), r.uniform(-0.8, 0.8), 2.6)))
    vis(rk_, [(W("drops"), W("drops") + 0.5)])
dust = []
for k in range(18):
    r = random.Random(30 + k); d = ball(r.uniform(0.5, 1.1), B + V((-1.2 + r.uniform(-3, 3), r.uniform(-1.5, 1.5), 3.0 + r.uniform(0, 1.5))), M("#d8ccb4", rough=1.0, emit=0.05), name="b_dust", seg=12)
    key(d, W("drops") + 0.4, scale=(0.3, 0.3, 0.3)); key(d, W("bed") + 0.8, scale=(1.6, 1.6, 1.6)); vis(d, [(W("drops") + 0.4, W("bed") + 0.8)])
board(B + V((30, -8, 0)), 5.0, 1.4, ["SUNRISE QUARRY"], bg="#1d2a44", fg="#f2c230", post=2.2, name="b_sign")
dee = Person("dee", at=B + V((3.6, -2.6, 0)), yaw=-30, outfit="#e07a2e", hair="#2a1a12", hair_style="bun", hat="cap", hat_color="#1d2a44", seed=9, tag_text="DEE", trim="#f4f4f0")
dee.expr(0, "happy"); dee.pose(0, "wave", dur=0.01); dee.say(W("Meet"), W("sunrise") + 0.2); dee.pose(W("She"), "hips"); dee.look(W("Empty"), yaw=40, pitch=-10)
dee.expr(W("light"), "smug"); dee.pose(W("Then"), "point"); dee.expr(W("mountain"), "shocked")
mug = cyl(0.05, 0.12, V((0, 0, 0)), M("#f4f4f0", rough=0.5), seg=16, name="b_mug"); dee.hold("L", mug, offset=(0, -0.05, 0.02))
for i in range(4):
    p = Person(f"b_w{i}", at=B + V((-14 + i * 7, -6 - (i % 2) * 1.5, 0)), yaw=(i - 1.5) * 25, outfit=["#f2c230", "#e07a2e", "#f2c230", "#5a6a7a"][i], hair="#3a2a1e", hat="hardhat", hat_color=["#f4f4f0", "#f2c230", "#e07a2e", "#f4f4f0"][i], seed=50 + i, patches=("tag",), tag_text="")
    p.pose(0, ["point", "hold", "hips", "cross"][i], dur=0.01); p.expr(0, ["talk", "neutral", "happy", "neutral"][i]); p.say(11 + i, 15 + i)
    if i == 1: p.walk(14, 22, B + V((-2, -9, 0)), hz=1.4)
    if i == 3: p.look(W("drops"), yaw=-40); p.expr(W("drops"), "shocked")
sun(B + V((0, 0, 50)), energy=3.2, rot=(-14, 4, 130), col=(1.0, 0.72, 0.45), name="b_sun")
light("AREA", B + V((0, -40, 30)), 7000, col=(0.85, 0.75, 1.0), size=70, rot=(50, 0, 0), name="b_fill")

# ============================================================== SET C: Dee's cab -- the lift switch
C = V((2000, 0, 0))
DASH = M("#23252b", rough=0.55)
box((3.0, 2.6, 0.05), C, M("#2a2c31", rough=0.8), bevel=0.0, name="c_floor")
box((0.8, 2.6, 1.25), C + V((1.05, 0, 0)), DASH, bevel=0.08, name="c_dash")
box((0.05, 2.5, 1.2), C + V((1.45, 0, 1.25)), GLASS_CLEAR, bevel=0.0, rot=(0, -14, 0), name="c_windshield")
for sy in (-1, 1): box((3.0, 0.08, 2.6), C + V((0, sy * 1.3, 0)), M("#3a3d44", rough=0.6), bevel=0.03, name="c_wall")
box((3.0, 2.6, 0.08), C + V((0, 0, 2.55)), M("#3a3d44", rough=0.6), bevel=0.03, name="c_ceiling")
box((0.08, 2.6, 2.6), C + V((-1.4, 0, 0)), M("#4a3d33", rough=0.8), bevel=0.0, name="c_back")
torus(0.24, 0.025, C + V((0.62, -0.45, 1.25)), M("#121316", rough=0.4), rot=(0, 62, 0), name="c_wheel")
sw_panel = board(C + V((0.98, 0.35, 1.26)), 0.36, 0.14, ["LIFT AXLE"], bg="#1b1d22", fg="#f2c230", frame="#2a2c30", depth=0.02, name="c_swlabel")
sw_panel.rotation_euler = (0, math.radians(-70), math.radians(90))
toggle = box((0.03, 0.03, 0.08), C + V((0.92, 0.35, 1.18)), M("#c8352f", rough=0.4, emit=0.4), bevel=0.005, name="c_toggle")
key(toggle, -1, rot=(0, 30, 0)); key(toggle, W("switch") - 0.1, rot=(0, 30, 0)); key(toggle, W("switch") + 0.1, rot=(0, -30, 0))
led = emit_mat("c_led", (0.2, 1.0, 0.3), 0.0); box((0.025, 0.025, 0.025), C + V((0.95, 0.47, 1.22)), led, bevel=0.0, name="c_ledbox")
kmat(led, 0, 0.0); kmat(led, W("switch") + 0.05, 0.0); kmat(led, W("switch") + 0.15, 12.0)
box((0.6, 0.7, 0.55), C + V((-0.1, -0.45, 0)), M("#1d2026", rough=0.7), bevel=0.06, name="c_seat")
box((0.18, 0.7, 0.95), C + V((-0.45, -0.45, 0.55)), M("#262a31", rough=0.7), bevel=0.06, name="c_seatback")
gravel_pile(C + V((30, 8, -1.2)), 10, 6, name="c_outside_pile"); box((300, 300, 0.05), C + V((0, 0, -1.25)), M("#a89276", rough=0.95), bevel=0.0, name="c_outside")
light("AREA", C + V((0.2, 0, 2.45)), 80, col=(1.0, 0.88, 0.7), size=0.8, name="c_dome")
light("POINT", C + V((0.8, 0.3, 1.5)), 30, col=(1.0, 0.7, 0.4), size=0.2, name="c_dashlight")
sun(C + V((0, 0, 50)), energy=3.0, rot=(-14, 4, 130), col=(1.0, 0.72, 0.45), name="c_sun")
deeC = Person("deeC", at=C + V((-0.1, -0.45, 0.15)), yaw=90, outfit="#e07a2e", hair="#2a1a12", hair_style="bun", hat="cap", hat_color="#1d2a44", seed=9, tag_text="DEE", trim="#f4f4f0")
deeC.rise(0, -0.12, 0.01); deeC.pose(0, "hold2", dur=0.01); deeC.expr(0, "determined")
deeC.pose(W("flips") - 0.3, "press"); deeC.look(W("flips") - 0.3, yaw=-30, pitch=-15); deeC.expr(W("switch") + 0.2, "smug"); deeC.look(W("Air"), yaw=0)

# ============================================================== SET D: the law -- on the scale
D = V((0, 1000, 0))
box((80, 60, 0.05), D + V((0, 0, -0.05)), M("#8d8a83", rough=0.8), bevel=0.0, name="d_lot")
box((22, 4.0, 0.2), D, M("#5a5f66", rough=0.4, metal=0.6), bevel=0.02, name="d_scale")
for k in range(5): box((0.06, 4.0, 0.21), D + V((-10 + k * 5, 0, 0)), M("#2a2c30", rough=0.5), bevel=0.0, name="d_scaleseam")
dD = dump_truck(D + V((0, 0, 0.2)), yaw=0, col="#f2c230", name="dD")
for lg in dD["lifts"]: lg["base_loc"] = tuple(lg.location)
a20 = board(D + V((-3.25, -3.2, 3.4)), 3.6, 1.1, ["20,000 LB", "PER AXLE"], bg="#c8352f", fg="#ffffff", emit=0.6, name="d_b20")
a80 = board(D + V((0.5, -3.2, 5.6)), 5.2, 1.2, ["80,000 LB", "WHOLE TRUCK"], bg="#1769ff", fg="#ffffff", emit=0.6, name="d_b80")
vis(a20, [(W("twenty") - 0.2, DUR + 1)]); vis(a80, [(W("eighty") - 0.2, DUR + 1)])
arrows = []
for k, x in enumerate((4.6, 1.45, 0.2, -2.6, -3.9)):
    ar = cyl(0.25, 0.9, D + V((x, -1.6, 4.2)), M("#ffd84a", rough=0.4, emit=0.8), seg=3, r2=0.0, rot=(180, 0, 0), name="d_arrow")
    vis(ar, [(W("More") + k * 0.12, W("Easier") + 0.4)]); arrows.append(ar)
building = box((30, 14, 9), D + V((0, 22, 0)), M("#cfc9bd", rough=0.7), bevel=0.05, name="d_bldg")
board(D + V((0, 14.9, 6.5)), 10, 1.5, ["WEIGH STATION"], bg="#1d2a44", fg="#f4f4f0", name="d_ws")
officer = Person("officer", at=D + V((8, -4.5, 0)), yaw=-30, outfit="#3f5f8a", hair="#1b1b1b", hat="cap", hat_color="#1d2a44", seed=61, tag_text="DOT", trim="#f2c230")
officer.pose(0, "hold", dur=0.01); officer.expr(0, "determined"); officer.say(W("Federal"), W("thousand", 2) + 0.2); officer.pose(W("twenty"), "point", side=-1); officer.pose(W("eighty"), "raise")
clip = box((0.22, 0.03, 0.3), V((0, 0, 0)), M("#8a5a32", rough=0.6), bevel=0.01, name="d_clip", origin="center"); officer.hold("L", clip)
sun(D + V((0, 0, 50)), energy=3.6, rot=(-48, 10, 150), name="d_sun")
light("AREA", D + V((0, -40, 30)), 7000, col=(0.75, 0.85, 1.0), size=70, rot=(50, 0, 0), name="d_fill")

# ============================================================== SET E: the bridge -- easier on bridges
E = V((1000, 1000, 0))
water(E + V((0, 0, -6)), (600, 300), col="#2f6a8a")
ground(E + V((-120, 0, 0)), (160, 300), GR, name="e_bankW"); ground(E + V((120, 0, 0)), (160, 300), GR, name="e_bankE")
box((86, 10, 0.8), E + V((0, 0, -0.8)), M("#9a9890", rough=0.7), bevel=0.05, name="e_deck")
road(E, length=86, axis="x", dashes=True, name="e_road")
for x in (-28, 0, 28): box((3, 6, 7), E + V((x, 0, -7.8)), M("#8a8880", rough=0.8), bevel=0.1, name="e_pier")
for sy in (-1, 1):
    box((86, 0.2, 1.0), E + V((0, sy * 4.9, 0)), M("#c9c4b8", rough=0.6), bevel=0.02, name="e_parapet")
    for k in range(9): tube([E + V((-40 + k * 10, sy * 4.9, 1.0)), E + V((-35 + k * 10, sy * 4.9, 6 - abs(k - 4) * 0.8)), E + V((-30 + k * 10, sy * 4.9, 1.0))], 0.12, M("#c8352f", rough=0.4, metal=0.5), name="e_arch")
dE = dump_truck(E + V((-60, -1.9, 0)), yaw=0, col="#f2c230", name="dE")
key(dE["root"], -1, loc=E + V((-70, -1.9, 0))); key(dE["root"], W("Easier") - 1.0, loc=E + V((-70, -1.9, 0))); key(dE["root"], W("But") + 0.3, loc=E + V((20, -1.9, 0)))
for k in range(6): tree(E + V((-60 + k * 7, 14, 0)), h=7, seed=k + 3, name="e_tree"); tree(E + V((50 + k * 7, -14, 0)), h=7, seed=k + 9, name="e_tree")
sun(E + V((0, 0, 50)), energy=3.6, rot=(-48, 10, 150), name="e_sun")
light("AREA", E + V((0, -40, 30)), 7000, col=(0.75, 0.85, 1.0), size=70, rot=(50, 0, 0), name="e_fill")

# ============================================================== SET F: a tight right turn
F = V((0, 2000, 0))
ground(F, (300, 300), GR, name="f_ground")
road(F, length=200, axis="x", name="f_ew"); road(F + V((10, -60, 0)), length=120, axis="y", name="f_ns")
box((12, 12, 0.05), F + V((10, -2, 0.0)), ASPHALT, bevel=0.0, name="f_box")
for k in range(4): box((0.5, 4, 0.02), F + V((4 + k * 1.2, -6.5, 0.045)), WHITE_LINE, bevel=0.0, name="f_cross")
stop = board(F + V((3, -8.5, 0)), 0.9, 0.9, ["STOP"], bg="#b3261e", fg="#ffffff", post=1.6, name="f_stop")
for k in range(3): box((12, 10, 5 + k * 2), F + V((-30 + k * 15, -18, 0)), M(["#c97a6a", "#e8d8b0", "#8fb3d9"][k], rough=0.8), bevel=0.1, name="f_bldg")
dF = dump_truck(F + V((-40, -1.9, 0)), yaw=0, col="#f2c230", name="dF")
for lg in dF["lifts"]: lg["base_loc"] = tuple(lg.location)
for lg in dF["lifts"]: key(lg, -1, loc=V(lg["base_loc"]))
lifts(dF, W("lifts") - 0.1, up=True, dur=0.9)
tA = W("tight") - 1.0; tB = W("Otherwise"); tC = W("road", 2) + 0.5
key(dF["root"], -1, loc=F + V((-40, -1.9, 0)), rot=(0, 0, 0)); key(dF["root"], tA, loc=F + V((-18, -1.9, 0)), rot=(0, 0, 0))
key(dF["root"], tB, loc=F + V((2.5, -1.9, 0)), rot=(0, 0, 0))     # stops at the line, lifts go up
key(dF["root"], tB + 1.6, loc=F + V((9.0, -6.5, 0)), rot=(0, 0, -55)); key(dF["root"], tC, loc=F + V((11.9, -16, 0)), rot=(0, 0, -90)); ease_keys(dF["root"])
sun(F + V((0, 0, 50)), energy=3.6, rot=(-48, 10, 150), name="f_sun")
light("AREA", F + V((0, -40, 30)), 7000, col=(0.75, 0.85, 1.0), size=70, rot=(50, 0, 0), name="f_fill")
for i in range(3):
    p = Person(f"f_p{i}", at=F + V((-2 - i * 2.2, -7.6, 0)), yaw=20 + i * 10, outfit=["#2f8a52", "#c8352f", "#7a4fd0"][i], hair="#3a2a1e", hair_style="bun" if i == 1 else "short", seed=70 + i, patches=())
    p.pose(0, ["rest", "hold", "cross"][i], dur=0.01); p.expr(0, "neutral"); p.look(W("tight"), yaw=40); p.expr(W("lifts"), "happy")

# ending: Dee at the quarry gate with her phone
deeG = Person("deeG", at=B + V((26, -6.2, 0)), yaw=-15, outfit="#e07a2e", hair="#2a1a12", hair_style="bun", hat="cap", hat_color="#1d2a44", seed=9, tag_text="DEE", trim="#f4f4f0")
deeG.expr(0, "happy"); deeG.pose(0, "hips", dur=0.01); deeG.say(W("Want"), W("bio") + 0.2)
ph = phone(V((0, 0, 0)), screen="TruLoader", name="g_phone"); vis(ph, [(W("Find") - 0.2, DUR + 1)]); deeG.hold("R", ph, offset=(0, -0.08, 0.04))
deeG.pose(W("Find") - 0.1, "hold", side=-1); deeG.expr(W("Find"), "grin")

# ============================================================== cameras
def S(t0, t1, keys, into="dissolve"): cam_shot(t0, t1, keys, into=into)
S(0.0, W("wheels"), [(0.0, A + V((-30, -8.5, 1.4)), A + V((-50, -1.9, 1.2)), 22.0), (W("wheels"), A + V((-18, -8.8, 1.3)), A + V((-26, -1.9, 1.0)), 24.0)])
S(W("wheels"), W("Broken"), [(W("wheels"), A + V((-18, -4.9, 0.55)), A + V((-26, -1.9, 0.9)), 28.0), (W("Broken"), A + V((-8, -4.9, 0.5)), A + V((-8, -1.9, 0.9)), 28.0)], into="cut")
S(W("Broken"), W("Those"), [(W("Broken"), A + V((3.3, -8.9, 1.7)), A + V((2, -6.6, 1.6)), 22.0), (W("Those"), A + V((3.1, -8.6, 1.7)), A + V((2, -6.6, 1.6)), 22.0)], into="cut")
S(W("Those"), W("And"), [(W("Those"), A + V((-0.4, -7.2, 0.28)), A + V((-1.2, -1.9, 0.75)), 24.0), (W("And"), A + V((-1.6, -6.8, 0.28)), A + V((-1.2, -1.9, 0.75)), 26.0)])
S(W("And"), W("Meet"), [(W("And"), A + V((-6, -16, 6)), A + V((10, 0, 1.5)), 22.0), (W("Meet"), A + V((2, -18, 6)), A + V((30, 0, 1.5)), 22.0)])
S(W("Meet"), W("She"), [(W("Meet"), B + V((5.5, -5.4, 1.6)), B + V((3.6, -2.6, 1.5)), 22.0), (W("She"), B + V((5.3, -5.0, 1.6)), B + V((3.6, -2.6, 1.5)), 22.0)])
S(W("She"), W("Empty"), [(W("She"), B + V((40, -40, 24)), B + V((0, 10, 3)), 24.0), (W("Empty"), B + V((30, -36, 18)), B + V((0, 10, 3)), 24.0)])
S(W("Empty"), W("There's"), [(W("Empty"), B + V((-3, -5.5, 3.6)), B + V((-1.2, 0, 1.6)), 22.0), (W("There's"), B + V((-2.6, -5.0, 3.8)), B + V((-1.2, 0, 1.6)), 22.0)])
S(W("There's"), W("so"), [(W("There's"), B + V((6.4, -4.0, 1.7)), B + V((3.6, -2.6, 1.55)), 24.0), (W("so"), B + V((6.2, -3.7, 1.7)), B + V((3.6, -2.6, 1.55)), 24.0)], into="cut")
S(W("so"), W("Then"), [(W("so"), B + V((1.4, -6.0, 0.28)), B + V((0.8, -1.0, 0.75)), 24.0), (W("Then"), B + V((0.6, -5.8, 0.28)), B + V((0.8, -1.0, 0.75)), 24.0)])
S(W("Then"), W("drops"), [(W("Then"), B + V((-12, -9, 4)), B + V((-1.2, 4, 2.5)), 22.0), (W("drops"), B + V((-10, -8, 4.5)), B + V((-1.2, 3, 2.5)), 22.0)])
S(W("drops"), W("rock"), [(W("drops"), B + V((-7, -3, 6.5)), B + V((-1.2, 0, 2.6)), 22.0), (W("rock"), B + V((-6, -3.4, 6.0)), B + V((-1.2, 0, 2.4)), 22.0)], into="cut")
S(W("rock"), W("Now"), [(W("rock"), B + V((6.0, -3.5, 1.7)), B + V((3.6, -2.6, 1.6)), 24.0), (W("Now"), B + V((5.8, -3.2, 1.7)), B + V((3.6, -2.6, 1.6)), 24.0)], into="cut")
S(W("Now"), W("Air"), [(W("Now"), C + V((1.05, 0.9, 1.6)), C + V((0.92, 0.36, 1.2)), 24.0), (W("Air"), C + V((1.0, 0.75, 1.5)), C + V((0.92, 0.36, 1.2)), 28.0)])
S(W("Air"), W("Here's"), [(W("Air"), B + V((0.7, -4.0, 0.45)), B + V((0.8, -1.0, 0.7)), 26.0), (W("Here's"), B + V((1.3, -3.9, 0.45)), B + V((1.0, -1.0, 0.7)), 26.0)], into="cut")
S(W("Here's"), W("Federal"), [(W("Here's"), D + V((-24, -18, 7)), D + V((0, 0, 2)), 24.0), (W("Federal"), D + V((-20, -16, 6)), D + V((0, 0, 2)), 24.0)])
S(W("Federal"), W("twenty"), [(W("Federal"), D + V((10.2, -7.2, 1.7)), D + V((8, -4.5, 1.6)), 22.0), (W("twenty"), D + V((10.0, -6.9, 1.7)), D + V((8, -4.5, 1.6)), 22.0)])
S(W("twenty"), W("and", 1, 34.0), [(W("twenty"), D + V((-3.25, -9.5, 2.6)), D + V((-3.25, -3.2, 2.4)), 24.0), (W("and", 1, 34.0), D + V((-3.0, -8.6, 2.5)), D + V((-3.25, -3.2, 2.4)), 24.0)], into="cut")
S(W("and", 1, 34.0), W("More"), [(W("and", 1, 34.0), D + V((0.5, -16, 4.0)), D + V((0.5, -3.2, 3.6)), 22.0), (W("More"), D + V((0.5, -14, 4.0)), D + V((0.5, -3.2, 3.6)), 22.0)], into="cut")
S(W("More"), W("Easier"), [(W("More"), D + V((-8, -7.5, 1.4)), D + V((0, -1, 0.8)), 22.0), (W("Easier"), D + V((-6, -7.8, 1.4)), D + V((1, -1, 0.8)), 22.0)])
S(W("Easier"), W("Easier", 2), [(W("Easier"), E + V((-50, -13, 3.0)), E + V((-47, -1.9, 1.0)), 24.0), (W("Easier", 2), E + V((-20, -13, 3.0)), E + V((-16, -1.9, 1.0)), 24.0)])
S(W("Easier", 2), W("But"), [(W("Easier", 2), E + V((0, -60, 4)), E + V((-10, 0, 0)), 24.0), (W("But"), E + V((12, -58, 4)), E + V((6, 0, 0)), 24.0)])
S(W("But"), W("she", 1, 44.0), [(W("But"), F + V((-14, 26, 22)), F + V((-2, -2, 1)), 24.0), (W("she", 1, 44.0), F + V((-10, 22, 18)), F + V((0, -2, 1)), 24.0)])
S(W("she", 1, 44.0), W("Otherwise"), [(W("she", 1, 44.0), F + V((6.0, -7.6, 0.3)), F + V((3.3, -1.9, 0.7)), 24.0), (W("Otherwise"), F + V((5.6, -7.4, 0.3)), F + V((3.3, -1.9, 0.7)), 24.0)])
S(W("Otherwise"), W("So", 1, 48.0), [(W("Otherwise"), F + V((24, -24, 10)), F + V((8, -6, 1)), 22.0), (W("So", 1, 48.0), F + V((22, -26, 9)), F + V((10, -10, 1)), 22.0)])
S(W("So", 1, 48.0), W("It's"), [(W("So", 1, 48.0), A + V((-30, -8.5, 1.4)), A + V((-40, -1.9, 1.0)), 22.0), (W("It's"), A + V((-22, -8.8, 1.3)), A + V((-30, -1.9, 1.0)), 22.0)])
S(W("It's"), W("Want"), [(W("It's"), A + V((-16, -8.6, 1.1)), A + V((-16, -1.9, 0.8)), 24.0), (W("Want"), A + V((8, -8.6, 1.1)), A + V((8, -1.9, 0.8)), 24.0)], into="cut")
S(W("Want"), W("Find"), [(W("Want"), B + V((28.4, -9.6, 1.7)), B + V((26, -6.2, 1.5)), 22.0), (W("Find"), B + V((28.1, -9.2, 1.7)), B + V((26, -6.2, 1.5)), 22.0)])
S(W("Find"), W("link"), [(W("Find"), B + V((26.3, -7.8, 1.35)), B + V((26.1, -6.4, 1.15)), 24.0), (W("link"), B + V((26.3, -8.0, 1.35)), B + V((26.1, -6.4, 1.15)), 24.0)], into="cut")
S(W("link"), DUR, [(W("link"), B + V((30, -12, 2.5)), B + V((26, -6.2, 1.6)), 22.0), (DUR, B + V((50, -40, 22)), B + V((10, 10, 3)), 22.0)])
