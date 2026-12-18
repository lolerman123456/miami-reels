# tl-tape: "The Tape That Lights Up" (TruLoader, Dec 18) -- first TruLoader video in the 3D route (kit/rk.py + kit/char3d.py +
# kit/rk_modern.py), the astronaut-clone look: true-3D people, real light, bloom, gliding cameras, dissolves.
import math, os, json, random
from mathutils import Vector as V
from rk import *
import rk
from char3d import Person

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
def L(i): l = TM["lines"][i]; return l["start"], l["end"]
DUR = round(TM["video_end"], 2)
setup(dur=DUR)
from rk_modern import *      # after setup(): it makes its materials at import
night_sky(1.0)
rk.SC.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

# ============================================================== SET A: night country road, Marco's rig crosses both lanes
A = V((0, 0, 0))
ground(A, (600, 600), M("#1c2a1a", rough=0.95), name="a_ground")
road(A, length=420, axis="x", name="a_road")
box((8.0, 40, 0.035), A + V((0, 25, 0)), M("#3a3833", rough=0.95), bevel=0.0, name="a_drive")      # gravel drive (north)
box((10.0, 18, 0.035), A + V((0, -14, 0)), M("#3a3833", rough=0.95), bevel=0.0, name="a_apron")    # far-side gravel apron
rig = semi(A + V((0, 10, 0)), yaw=-90, cab="#c8352f", trailer="#e6e4de", name="marco")
key(rig["root"], -1, loc=A + V((0, 12, 0))); key(rig["root"], 0.0, loc=A + V((0, 6.5, 0)))
key(rig["root"], W("lanes") + 0.5, loc=A + V((0, -3.4, 0))); ease_keys(rig["root"])
key(rig["root"], W("pickup's"), loc=A + V((0, -3.4, 0)))
pk = pickup(A + V((150, 1.9, 0)), yaw=180, col="#2f5d8a", name="pk")
key(pk["root"], 0, loc=A + V((175, 1.9, 0))); key(pk["root"], W("pickup") - 0.2, loc=A + V((150, 1.9, 0)))
key(pk["root"], W("five") + 0.4, loc=A + V((118, 1.9, 0))); key(pk["root"], W("From"), loc=A + V((112, 1.9, 0)))
key(pk["root"], W("pickup's") - 0.1, loc=A + V((104, 1.9, 0))); key(pk["root"], W("hit"), loc=A + V((62, 1.9, 0)))
key(pk["root"], W("runway"), loc=A + V((30, 1.9, 0))); key(pk["root"], W("brakes") + 0.6, loc=A + V((18.5, 1.9, 0)))
ease_keys(pk["root"])
# the tape flares when the pickup's lights reach it (line 9), dim and invisible before
for m in (rig["tapeR"], rig["tapeW"]):
    kmat(m, 0, 0.15); kmat(m, W("hit") - 0.1, 0.15); kmat(m, W("hit") + 0.25, 7.5); kmat(m, W("One"), 7.5)
# roadside: farmhouse with lit windows + porch people, barn, silo, poles + wires, fence, mailboxes, trees, tufts
house = [box((9, 7, 4.2), A + V((-22, 30, 0)), M("#8c8378", rough=0.8), bevel=0.05, name="a_house"),
         box((10, 7.6, 0.4), A + V((-22, 30, 4.2)), M("#3c2e28", rough=0.7), bevel=0.05, name="a_eave")]
roofm = M("#3c2e28", rough=0.7)
house.append(box((10, 5.4, 0.3), A + V((-22, 28.4, 4.9)), roofm, bevel=0.03, rot=(28, 0, 0), name="a_roofS"))
house.append(box((10, 5.4, 0.3), A + V((-22, 31.6, 4.9)), roofm, bevel=0.03, rot=(-28, 0, 0), name="a_roofN"))
warm = emit_mat("a_win", (1.0, 0.72, 0.38), 3.5)
for x in (-25, -22.5, -19.2):
    box((1.1, 0.06, 1.2), A + V((x, 26.47, 1.4)), warm, bevel=0.0, name="a_winL")
box((9.5, 2.2, 0.15), A + V((-22, 25.6, 2.9)), M("#5a4a3c", rough=0.8), bevel=0.02, name="a_porchroof")
for x in (-26.4, -22, -17.6): cyl(0.08, 2.9, A + V((x, 24.7, 0)), M("#d8d2c6", rough=0.7), seg=12, name="a_porchpost")
light("POINT", A + V((-22, 25.2, 2.6)), 260, col=(1, 0.7, 0.35), size=0.3, name="a_porchlamp")
box((7, 6, 6), A + V((26, 42, 0)), M("#6b2a24", rough=0.85), bevel=0.05, name="a_barn")
cyl(2.2, 11, A + V((35, 46, 0)), M("#9aa1a8", rough=0.4, metal=0.6), seg=32, name="a_silo")
ball(2.2, A + V((35, 46, 11)), M("#9aa1a8", rough=0.4, metal=0.6), name="a_silotop", seg=24)
for i, x in enumerate(range(-120, 200, 40)):
    utility_pole(A + V((x, 8.5, 0)))
    if x + 40 < 200: wires(A + V((x, 8.5, 8.4)), A + V((x + 40, 8.5, 8.4)), sag=0.8)
fence(A + V((-110, 6.8, 0)), A + V((-6, 6.8, 0)), posts=26); fence(A + V((6, 6.8, 0)), A + V((130, 6.8, 0)), posts=30)
fence(A + V((-110, -6.8, 0)), A + V((-8, -6.8, 0)), posts=26); fence(A + V((8, -6.8, 0)), A + V((130, -6.8, 0)), posts=30)
mailbox(A + V((5.2, 6.2, 0)), yaw=180); mailbox(A + V((-34, 6.2, 0)), yaw=180, col="#7a2c2c")
rnd = random.Random(5)
for k in range(46):
    x = rnd.uniform(-140, 190); y = rnd.choice([rnd.uniform(-70, -12), rnd.uniform(12, 80)])
    if abs(x) < 14 or (-30 < x < -12 and 20 < y < 38) or (20 < x < 40 and 36 < y < 50): continue
    (pine if rnd.random() < 0.5 else tree)(A + V((x, y, 0)), h=rnd.uniform(6, 11), name="a_tree") if True else None
tufts(A + V((40, 9.5, 0)), (160, 3), n=120, seed=2, name="a_tuft"); tufts(A + V((40, -9.5, 0)), (160, 3), n=120, seed=4, name="a_tuft")
board(A + V((-14, -8.5, 0)), 1.4, 1.1, ["STOP"], yaw=180 + 90, bg="#b3261e", fg="#ffffff", post=1.3, name="a_stop")
board(A + V((60, -8.2, 0)), 2.4, 1.2, ["TRUCKS", "ENTERING"], yaw=-90, bg="#f2c230", fg="#1b1d22", post=1.4, name="a_warn")
moon(A + V((-160, 320, 140)), 9)
for (lx, ly) in ((-9, 7.6), (9, -7.6)):     # Dec 18: two sodium lamps at the junction (warm practicals against the blue night)
    cyl(0.1, 8, A + V((lx, ly, 0)), M("#6a6e74", rough=0.4, metal=0.7), seg=12, name="a_lampost")
    box((1.0, 0.35, 0.18), A + V((lx + (2 if lx < 0 else -2) * 0.5, ly, 7.9)), emit_mat("a_sodium", (1.0, 0.62, 0.25), 9.0), bevel=0.02, name="a_lamphead")
    light("SPOT", A + V((lx + (1 if lx < 0 else -1), ly, 7.8)), 9000, col=(1.0, 0.6, 0.28), size=0.3, name="a_sodiumspot", spot=110)
for k in range(30):     # fireflies / dust in the light
    rr = random.Random(100 + k); ball(0.03, A + V((rr.uniform(-12, 12), rr.uniform(-8, 8), rr.uniform(0.5, 3))), emit_mat("a_fly", (1.0, 0.9, 0.5), 12.0), name="a_fly", seg=8)
light("SUN", A + V((0, 0, 30)), 3.2, col=(0.5, 0.68, 1.0), size=2, rot=(-35, 20, 160), name="a_moonlight")
light("AREA", A + V((0, -30, 25)), 9000, col=(0.45, 0.55, 1.0), size=60, rot=(50, 0, 0), name="a_fill")
light("POINT", A + V((-3, -2, 6)), 0, name="a_dummy")
# hero light on the trailer side when the beams hit (in addition to the spots on the pickup)
flare = light("AREA", A + V((22, 1.9, 1.3)), 0, col=(1, 0.96, 0.88), size=3, name="a_flare"); aim(flare, A + V((0, 1.9, 1.3)))
flare.data.energy = 0; flare.data.keyframe_insert("energy", frame=0)
flare.data.energy = 0; flare.data.keyframe_insert("energy", frame=int(W("hit") * 30))
flare.data.energy = 2200; flare.data.keyframe_insert("energy", frame=int((W("hit") + 0.5) * 30))
flare.data.energy = 2200; flare.data.keyframe_insert("energy", frame=int(W("One") * 30))

# ============================================================== SET E: inside Marco's cab
E = V((2000, 0, 0))
DASH = M("#23252b", rough=0.55)
box((3.0, 2.6, 0.05), E + V((0, 0, 0)), M("#2a2c31", rough=0.8), bevel=0.0, name="e_floor")
box((0.8, 2.6, 1.25), E + V((1.05, 0, 0)), DASH, bevel=0.08, name="e_dash")
box((0.05, 2.5, 1.2), E + V((1.45, 0, 1.25)), GLASS_CLEAR, bevel=0.0, rot=(0, -14, 0), name="e_windshield")
box((3.0, 0.08, 2.6), E + V((0, 1.3, 0)), M("#3a3d44", rough=0.6), bevel=0.03, name="e_wallR")
box((3.0, 0.08, 0.9), E + V((0, -1.3, 0)), M("#3a3d44", rough=0.6), bevel=0.03, name="e_doorL")
box((1.9, 0.04, 1.0), E + V((0.2, -1.32, 1.1)), GLASS_CLEAR, bevel=0.0, name="e_sidewin")
box((3.0, 2.6, 0.08), E + V((0, 0, 2.55)), M("#3a3d44", rough=0.6), bevel=0.03, name="e_ceiling")
box((0.08, 2.6, 2.6), E + V((-1.4, 0, 0)), M("#4a3d33", rough=0.8), bevel=0.0, name="e_back")
torus(0.24, 0.025, E + V((0.62, -0.45, 1.25)), M("#121316", rough=0.4), rot=(0, 62, 0), name="e_wheel")
cyl(0.04, 0.5, E + V((0.75, -0.45, 0.9)), M("#121316", rough=0.4), rot=(0, -30, 0), name="e_column")
gl = emit_mat("e_gauge", (0.35, 0.75, 1.0), 2.8)
for k, y in enumerate((-0.7, -0.45, -0.2)): cyl(0.08, 0.02, E + V((1.05, y, 1.27)), gl, rot=(0, 75, 0), seg=24, name="e_gauge")
box((0.04, 0.32, 0.2), E + V((1.08, 0.2, 1.3)), emit_mat("e_gps", (0.2, 0.9, 0.55), 2.5), bevel=0.0, rot=(0, 15, 0), name="e_gps")
box((0.7, 0.7, 0.55), E + V((-0.1, -0.45, 0)), M("#1d2026", rough=0.7), bevel=0.06, name="e_seatbase")
box((0.18, 0.7, 0.95), E + V((-0.45, -0.45, 0.55)), M("#262a31", rough=0.7), bevel=0.06, name="e_seatback")
mir = box((0.06, 0.3, 0.45), E + V((0.9, -1.75, 1.6)), CHROME, bevel=0.02, name="e_mirror")
mglow = emit_mat("e_mglow", (1.0, 0.95, 0.85), 0.0)
mg = box((0.02, 0.22, 0.34), E + V((0.86, -1.75, 1.65)), mglow, bevel=0.0, name="e_mirrorlight")
kmat(mglow, 0, 0.0); kmat(mglow, W("pickup") + 0.1, 0.0); kmat(mglow, W("comes"), 5.0); kmat(mglow, W("hit"), 9.0)
light("POINT", E + V((0.9, -0.3, 1.3)), 40, col=(0.35, 0.6, 1.0), size=0.2, name="e_dashlight")
light("AREA", E + V((0.2, 0.3, 2.45)), 60, col=(1.0, 0.85, 0.65), size=0.8, rot=(0, 0, 0), name="e_dome")
road(E + V((30, 0, -1.2)), length=200, axis="x", name="e_outside")
for x in range(8, 80, 12): tree(E + V((x, 9, -1.2)), h=7, seed=x, name="e_tree"); tree(E + V((x + 6, -10, -1.2)), h=8, seed=x + 1, name="e_tree")
marco = Person("marco", at=E + V((-0.1, -0.45, 0.15)), yaw=90, outfit="#3d6fb5", hair="#2a1a12", hat="cap", hat_color="#c8352f",
               tag_text="MARCO", seed=7, trim="#f4f4f0")
marco.rise(0, -0.12, 0.01); marco.pose(0, "hold2", dur=0.01); marco.expr(0, "determined"); marco.look(0, yaw=0)
marco.look(W("pickup"), yaw=-35, pitch=-4); marco.expr(W("comes"), "worried")
marco.look(W("pickup's") - 0.3, yaw=-40); marco.expr(W("hit") - 0.2, "stare"); marco.expr(W("brakes"), "happy")
marco.look(W("brakes") + 0.2, yaw=0); marco.say(W("lights") , W("runway") + 0.3)

# ============================================================== SET B: before tape -- a dark trailer and a sedan that hits it
B = V((1000, 0, 0))
ground(B, (500, 500), M("#16201a", rough=0.95), name="b_ground")
road(B, length=400, axis="x", name="b_road")
old = semi(B + V((0, -3.4, 0)), yaw=-90, cab="#3d4148", trailer="#2a2c30", tape=False, name="old", lights_on=False)
sed = pickup(B + V((60, 1.9, 0)), yaw=180, col="#8a8f96", name="sedan")
key(sed["root"], 0, loc=B + V((70, 1.9, 0))); key(sed["root"], W("years"), loc=B + V((48, 1.9, 0)))
key(sed["root"], W("slammed") + 0.2, loc=B + V((4.1, 1.9, 0)))       # stops right at the trailer side (x = 1.3 + 2.7 + margin)
key(sed["root"], W("slammed") + 0.35, loc=B + V((4.4, 1.9, 0)), rot=(0, 2.5, 180)); key(sed["root"], W("into") + 0.2, loc=B + V((4.3, 1.9, 0)), rot=(0, 0, 180))
for x in range(-100, 160, 40): utility_pole(B + V((x, 8.5, 0)))
for k in range(30):
    rr = random.Random(k); x = rr.uniform(-120, 160); y = rr.choice([rr.uniform(-60, -12), rr.uniform(12, 60)])
    if abs(x) > 12: pine(B + V((x, y, 0)), h=rr.uniform(6, 10), name="b_tree")
tufts(B + V((30, 9.5, 0)), (120, 3), n=80, seed=9, name="b_tuft"); tufts(B + V((30, -9.5, 0)), (120, 3), n=80, seed=10, name="b_tuft")
light("SUN", B + V((0, 0, 30)), 2.0, col=(0.5, 0.62, 1.0), size=2, rot=(-35, 20, 160), name="b_moon")
light("AREA", B + V((0, -30, 25)), 4500, col=(0.4, 0.5, 1.0), size=60, rot=(50, 0, 0), name="b_fill")
ex = board(B + V((0, -1.2, 3.1)), 2.6, 0.7, ["BLACK WALL"], yaw=-90, bg="#b3261e", fg="#ffffff", emit=0.8, name="b_label")
show(ex, W("Just") - 0.05, W("And", 1, 16.0))

# ============================================================== SET C: 1993 trailer shop -- tape goes on
C = V((0, 1000, 0))
box((40, 30, 0.05), C + V((0, 6, -0.05)), M("#5d5f63", rough=0.35, metal=0.1, spec=0.6), bevel=0.0, name="c_floor")     # glossy shop floor
box((40, 0.4, 9), C + V((0, 18, 0)), M("#7c7f86", rough=0.6), bevel=0.0, name="c_wallN")
box((0.4, 30, 9), C + V((-18, 6, 0)), M("#7c7f86", rough=0.6), bevel=0.0, name="c_wallW")
box((0.4, 30, 9), C + V((18, 6, 0)), M("#7c7f86", rough=0.6), bevel=0.0, name="c_wallE")
for k in range(9): box((0.25, 0.5, 9), C + V((-16 + k * 4, 17.6, 0)), M("#2b5aa8", rough=0.4, metal=0.5), bevel=0.0, name="c_column")
for k in range(5): box((36, 0.3, 0.5), C + V((0, -6 + k * 5, 8.6)), M("#2b5aa8", rough=0.4, metal=0.5), bevel=0.0, name="c_truss")
shopled = emit_mat("c_led", (1.0, 0.98, 0.92), 10.0)
for ix in range(3):
    for iy in range(3):
        p = C + V((-10 + ix * 10, iy * 6, 8.3)); box((5, 0.4, 0.08), p, shopled, bevel=0.0, name="c_ledbar")
        light("AREA", p - V((0, 0, 0.1)), 1300, col=(1, 0.97, 0.9), size=3, name="c_area")
newt = semi(C + V((4, 4, 0)), yaw=0, cab="#1769ff", trailer="#f0efea", tape=True, name="newt", lights_on=False)
for m in (newt["tapeR"], newt["tapeW"]): kmat(m, 0, 0.12); kmat(m, W("bounces") - 0.05, 0.12); kmat(m, W("headlights") + 0.1, 6.5)
# tape blocks pop on in order along the near side (line 4 "wear red and white reflective tape")
tapes = sorted([o for o in bpy.data.objects if o.name.startswith("newt_tape") and o.location.y < C.y + 4 - 1.2], key=lambda o: o.location.x)
t0, t1 = W("Every") - 0.1, W("tape", 1, 26.0) + 0.3
for i, o in enumerate(tapes): show(o, t0 + (t1 - t0) * i / max(1, len(tapes)), None, kids=False)
cal = board(C + V((-11, 17.7, 3.2)), 3.0, 2.2, ["DEC", "1993"], bg="#f4f2ec", fg="#b3261e", name="c_cal")
board(C + V((9, 17.7, 5.2)), 6.0, 1.2, ["SAFETY FIRST"], bg="#f2c230", fg="#1b1d22", name="c_safety")
for x in (-15, -13.5): box((1.2, 0.6, 2.0), C + V((x, 16.8, 0)), M("#b3261e", rough=0.4, metal=0.3), bevel=0.03, name="c_toolbox")
for x in (-8, -6.5, -5): box((0.7, 0.7, 1.0), C + V((x, 16.6, 0)), M("#2f5d8a", rough=0.5), bevel=0.02, name="c_drum")
rolls = [cyl(0.18, 0.08, C + V((-7 + k * 0.45, 13.2, 0.9)), M("#c8352f" if k % 2 else "#eeeeea", rough=0.4, emit=0.1), rot=(90, 0, 0), seg=24, name="c_roll") for k in range(6)]
desk(C + V((-6, 13.4, 0)), w=3.2, d=1.0, col="#5a5f66", name="c_bench")
for k in range(4): cone(C + V((-12 + k * 1.2, -3, 0)), name="c_cone")
w1 = Person("tapeguy", at=C + V((2.0, 1.6, 0)), yaw=-10, outfit="#f2c230", hair="#7a4a2a", hat="cap", hat_color="#1b1d22", seed=11, tag_text="CREW")
w1.pose(0, "press", dur=0.01); w1.expr(0, "determined"); w1.walk(W("Every") - 0.1, W("tape", 1, 26.0) + 0.3, C + V((-4, 1.6, 0)), hz=1.5)
w1.look(W("rules"), yaw=25); w1.expr(W("Truckers"), "happy"); w1.say(W("Truckers"), W("tape", 2, 26.0))
roll = cyl(0.12, 0.06, V((0, 0, 0)), M("#c8352f", rough=0.4, emit=0.15), rot=(90, 0, 0), seg=20, name="c_inhand"); w1.hold("R", roll, offset=(0, -0.05, 0))
w2 = Person("boss93", at=C + V((-9.5, 8, 0)), yaw=20, outfit="#f4f4f0", hair="#3a2a1e", seed=12, trim="#1769ff", tag_text="")
w2.pose(0, "hips", dur=0.01); w2.expr(0, "smug"); w2.pose(W("rules"), "point"); w2.say(W("So"), W("changed") + 0.3); w2.expr(W("Every"), "happy")
clip = box((0.22, 0.03, 0.3), V((0, 0, 0)), M("#8a5a32", rough=0.6), bevel=0.01, name="c_clip", origin="center"); w2.hold("L", clip)
w3 = Person("crew2", at=C + V((12, 9.5, 0)), yaw=-60, outfit="#2f8a52", hair="#1b1b1b", hat="cap", hat_color="#f2c230", seed=13)
w3.pose(0, "hold2", dur=0.01); w3.walk(0.5, 6.0, C + V((10, 12.5, 0)), hz=1.4); w3.walk(W("1993"), W("tape", 1, 26.0), C + V((13, 8, 0)), hz=1.4)
w4 = Person("crew3", at=C + V((-13.5, 12, 0)), yaw=30, outfit="#c8352f", hair="#a86b34", hair_style="bun", seed=14)
w4.pose(0, "press", dur=0.01); w4.expr(0, "neutral"); w4.look(W("rules"), yaw=-20); w4.pose(W("Every"), "wave")
fl = Person("flashguy", at=C + V((9.5, -2.6, 0)), yaw=-150, outfit="#1b1d22", hair="#2a1a12", hat="cap", hat_color="#1769ff", seed=15)
fl.pose(0, "rest", dur=0.01); fl.pose(W("bounces") - 0.4, "point"); fl.expr(W("headlights"), "shocked")
torch = cyl(0.035, 0.22, V((0, 0, 0)), M("#2a2c30", rough=0.4, metal=0.6), rot=(90, 0, 0), seg=16, name="c_torch")
fl.hold("R", torch, offset=(0, -0.08, 0))
beam = light("SPOT", C + V((8.6, -1.2, 1.3)), 0, col=(1, 0.97, 0.9), size=0.05, rot=(90, 0, 160), name="c_beam", spot=24)
beam.data.energy = 0; beam.data.keyframe_insert("energy", frame=int((W("bounces") - 0.3) * 30)); beam.data.energy = 900; beam.data.keyframe_insert("energy", frame=int((W("bounces")) * 30))
aim(beam, C + V((6, 2.6, 1.35)))

# ============================================================== SET D: the government study (office at night)
D = V((1000, 1000, 0))
box((16, 14, 0.05), D + V((0, 3, -0.05)), M("#6a5444", rough=0.4, spec=0.5), bevel=0.0, name="d_floor")
box((16, 0.3, 4.2), D + V((0, 10, 0)), M("#d9d3c4", rough=0.8), bevel=0.0, name="d_wallN")
box((0.3, 14, 4.2), D + V((-8, 3, 0)), M("#cfc9ba", rough=0.8), bevel=0.0, name="d_wallW")
box((0.3, 14, 4.2), D + V((8, 3, 0)), M("#cfc9ba", rough=0.8), bevel=0.0, name="d_wallE")
city = emit_mat("d_city", (1.0, 0.8, 0.45), 1.6)
box((5.2, 0.1, 2.2), D + V((-4.2, 9.84, 1.0)), M("#0b1426", rough=0.1, emit=0.2), bevel=0.0, name="d_window")
rr = random.Random(3)
for k in range(40):
    box((0.08, 0.02, rr.uniform(0.05, 0.12)), D + V((rr.uniform(-6.6, -1.8), 9.78, rr.uniform(1.1, 2.4))), city, bevel=0.0, name="d_citylight")
for k in range(5): box((0.05, 0.08, 2.3), D + V((-6.8 + k * 1.3, 9.78, 1.0)), M("#2a2c30", rough=0.4, metal=0.6), bevel=0.0, name="d_mullion")
board(D + V((3.6, 9.8, 2.75)), 4.8, 0.7, ["CRASH STUDY  2001"], bg="#1d2a44", fg="#f4f4f0", name="d_title")
ch1, b1 = bar_chart(D + V((1.6, 8.6, 0)), [("NO TAPE", 1.0, "#5a5f66"), ("TAPE", 0.71, "#e33b2e")], h=2.7, w=2.6,
                    title="DARK: -29%", t_grow=(W("dropped") - 0.3, W("percent", 1, 39.0)), name="d_chart1")
ch2, b2 = bar_chart(D + V((5.2, 8.6, 0)), [("NO TAPE", 1.0, "#5a5f66"), ("TAPE", 0.56, "#e33b2e")], h=2.7, w=2.6,
                    title="UNLIT: -44%", t_grow=(W("fell") - 0.3, W("percent", 1, 44.6)), name="d_chart2")
for x in (-7.2, -6.4): box((0.75, 0.6, 1.4), D + V((x, 6.5, 0)), M("#7d8288", rough=0.35, metal=0.6), bevel=0.02, name="d_cabinet")
desk(D + V((-3.2, 4.6, 0)), w=2.2, d=1.0, name="d_desk")
for k in range(4): box((0.3, 0.22, 0.03 + k * 0.01), D + V((-3.8 + k * 0.08, 4.5, 0.8 + k * 0.03)), M("#f4f2ec", rough=0.7), bevel=0.0, name="d_paper")
box((0.6, 0.04, 0.4), D + V((-2.6, 4.95, 0.8)), emit_mat("d_mon", (0.4, 0.75, 1.0), 2.0), bevel=0.0, name="d_monitor")
cyl(0.18, 0.5, D + V((-4.0, 4.8, 0.8)), M("#2a2c30", rough=0.4, metal=0.5), seg=20, r2=0.06, name="d_lamp")
light("POINT", D + V((-4.0, 4.6, 1.35)), 120, col=(1, 0.8, 0.5), size=0.15, name="d_lamplight")
light("AREA", D + V((2.5, 4.0, 3.9)), 520, col=(1, 0.95, 0.88), size=4, name="d_ceil")
light("AREA", D + V((-3.0, 2.0, 3.9)), 300, col=(1, 0.9, 0.78), size=3, name="d_ceil2")
for k in range(3): kit = cyl(0.25, 0.9, D + V((7.2, 2 + k * 1.2, 0)), M("#2f6a3a", rough=0.8), seg=16, r2=0.05, name="d_plant")
res = Person("researcher", at=D + V((3.4, 7.2, 0)), yaw=-20, outfit="#f4f4f0", hair="#4a2f1b", hair_style="bun", seed=21, trim="#1d2a44", tag_text="NHTSA")
res.pose(0, "hold", dur=0.01); res.expr(0, "neutral"); res.look(W("government"), yaw=10)
res.pose(W("dropped") - 0.2, "point"); res.look(W("dropped"), yaw=60); res.expr(W("twenty"), "happy"); res.say(W("In", 1, 35.0), W("percent", 1, 39.0))
res.walk(W("And", 1, 39.9), W("unlit") + 0.4, D + V((6.9, 7.3, 0)), hz=1.5); res.turn(W("roads"), -45)
res.pose(W("fell") - 0.2, "point", side=-1); res.expr(W("forty"), "grin"); res.say(W("crashes", 1, 40.0), W("percent", 1, 44.6))
pad = box((0.22, 0.03, 0.3), V((0, 0, 0)), M("#f4f2ec", rough=0.7), bevel=0.01, name="d_pad", origin="center"); res.hold("L", pad)
an = Person("analyst", at=D + V((-3.2, 3.7, 0.0)), yaw=180, outfit="#2f5d8a", hair="#1b1b1b", seed=22, tag_text="")
an.pose(0, "press", dur=0.01); an.look(W("checked"), yaw=30, pitch=8); an.expr(W("actually"), "worried"); an.expr(W("twenty"), "shocked")
an2 = Person("analyst2", at=D + V((-6.6, 5.5, 0)), yaw=60, outfit="#7a4fd0", hair="#7a4a2a", hair_style="bun", seed=23)
an2.pose(0, "hold2", dur=0.01); an2.walk(W("Then") + 0.2, W("worked"), D + V((-5.2, 6.8, 0)), hz=1.4); an2.expr(W("forty"), "shocked"); an2.pose(W("forty"), "raise")

# ============================================================== SET F: truck stop at night -- Marco wipes his tape
F = V((2000, 1000, 0))
box((90, 70, 0.05), F + V((0, 10, -0.05)), M("#2b2c2f", rough=0.55, spec=0.5), bevel=0.0, name="f_lot")
canopy(F + V((-6, 6, 0)), w=20, d=10, h=5.4, col="#c8352f")
light("AREA", F + V((-6, -16, 14)), 14000, col=(0.55, 0.62, 1.0), size=40, rot=(55, 0, 0), name="f_fill")
for k, x in enumerate((-13, -6, 1)):
    pump(F + V((x, 6, 0)), yaw=0, label="DIESEL" if k != 1 else "DEF", name=f"f_pump{k}")
store(F + V((10, 22, 0)), w=18, d=10, sign="TRUCK STOP")
for x in (-40, -25, 30, 45):
    p = cyl(0.12, 9, F + V((x, -6, 0)), M("#8a8f96", rough=0.4, metal=0.8), seg=12, name="f_lightpole")
    box((1.2, 0.4, 0.2), F + V((x, -6, 9)), emit_mat("f_head", (1.0, 0.88, 0.6), 8.0), bevel=0.02, name="f_lamp")
    light("SPOT", F + V((x, -6, 8.9)), 8000, col=(1, 0.85, 0.6), size=0.4, rot=(0, 0, 0), name="f_spot", spot=95)
mr = semi(F + V((-2, -2.2, 0)), yaw=0, cab="#c8352f", trailer="#c9c4b8", name="mrF", lights_on=True)
for m in (mr["tapeR"], mr["tapeW"]):
    kmat(m, 0, 0.8); kmat(m, W("dirty") - 0.1, 0.8); kmat(m, W("dirty") + 0.2, 0.25); kmat(m, W("wipes"), 0.25); kmat(m, W("down") + 0.2, 7.0)
dirt = []
for k in range(10):
    x = F.x - 2 - 13.6 + 2.6 + k * 0.6
    d = box((0.34, 0.01, 0.09), V((x, F.y - 2.2 - 1.345, 1.33)), M("#4a3a28", rough=0.95), bevel=0.0, name="f_dirt"); dirt.append(d)
    show(d, None, W("wipes") + 0.2 + k * 0.09, kids=False)
semi(F + V((-4, 14.5, 0)), yaw=180, cab="#2f5d8a", trailer="#d8d6cf", name="f_parked1", lights_on=False)
semi(F + V((-26, 28, 0)), yaw=0, cab="#2f8a52", trailer="#e9e7e2", name="f_parked2", lights_on=True)
for k in range(6): cone(F + V((14 + k * 1.4, 4, 0)), name="f_cone")
board(F + V((24, 8, 0)), 3.0, 2.2, ["DIESEL", "$3.89"], yaw=-30, bg="#1b1d22", fg="#f2c230", emit=0.6, post=4.0, name="f_price")
for x in (4, 6): box((0.9, 0.8, 1.9), F + V((x, 21.4, 0)), emit_mat(f"f_vend{x}", (0.9, 0.2, 0.2) if x == 4 else (0.2, 0.5, 1.0), 1.6), bevel=0.03, name="f_vend")
mF = Person("marcoF", at=F + V((-8.4, -4.45, 0)), yaw=0, outfit="#3d6fb5", hair="#2a1a12", hat="cap", hat_color="#c8352f", tag_text="MARCO", seed=7, trim="#f4f4f0")
mF.expr(0, "neutral"); mF.pose(0, "rest", dur=0.01); mF.look(W("One"), yaw=-20); mF.say(W("One"), W("thing") + 0.2)
mF.expr(W("dirty"), "worried"); mF.walk(W("So", 1, 55.5), W("Marco", 2) - 0.1, F + V((-11.6, -4.0, 0)), hz=1.5); mF.turn(W("Marco", 2) - 0.1, 180)
rag = box((0.18, 0.04, 0.14), V((0, 0, 0)), M("#e8c547", rough=0.95), bevel=0.02, name="f_rag", origin="center"); mF.hold("R", rag, offset=(0, -0.04, 0))
tw = W("wipes")
for k in range(7):
    mF.hand_to(tw + k * 0.22, "R", (0.25 if k % 2 == 0 else -0.15, -0.42, 1.0), dur=0.2)
mF.expr(W("down") + 0.2, "happy"); mF.turn(W("Ten"), 0); mF.hand_to(W("Ten"), "R", None, dur=0.3)
show(rag, None, W("Ten") + 0.4)
ph = phone(V((0, 0, 0)), screen="TruLoader", name="f_phone"); show(ph, W("Find") - 0.2, None); mF.hold("R", ph, offset=(0, -0.08, 0.04))
mF.pose(W("Find") - 0.1, "hold", side=-1); mF.expr(W("Find"), "grin"); mF.say(W("Want"), W("bio") + 0.3)
for i, (x, y, yw, col, hs) in enumerate([(4, 17, 160, "#7a4fd0", "short"), (-1, 15.5, -20, "#2f8a52", "bun"), (12, 15, 90, "#c8352f", "short"),
                                          (-14, 9, 30, "#f2c230", "short"), (8, 10, -120, "#1d2a44", "short"), (16, 18, 200, "#e07a2e", "bun")]):
    p = Person(f"f_bg{i}", at=F + V((x, y, 0)), yaw=yw, outfit=col, hair="#3a2a1e", hair_style=hs, seed=40 + i,
               hat="cap" if i % 2 == 0 else None, hat_color="#1b1d22")
    p.pose(0, ["hold", "hips", "rest", "cross", "hold2", "rest"][i], dur=0.01); p.expr(0, ["happy", "neutral", "talk", "smug", "neutral", "happy"][i])
    if i in (0, 2, 4): p.walk(51.0 + i * 0.3, 58.0 + i * 0.4, F + V((x - 5 if i != 2 else x + 4, y - 2, 0)), hz=1.4)
    if i in (1, 3): p.say(52 + i, 55 + i); p.look(53, yaw=30)
    if i == 5: cup = cyl(0.04, 0.11, V((0, 0, 0)), M("#f4f4f0", rough=0.5), seg=16, name="f_cup"); p.hold("R", cup)

# ============================================================== cameras (about 36 shots, ~1.8 s; dissolves, hard cuts on the punches)
def S(t0, t1, keys, into="dissolve"): cam_shot(t0, t1, keys, into=into)
rigC = lambda y: A + V((0, y, 0))
T = W
S(0.0, W("Midnight"), [(0.0, A + V((-24, -30, 3.0)), A + V((0, 4, 2.0)), 22.0), (W("Midnight"), A + V((-19, -24, 2.6)), A + V((0, 3, 2.0)), 22.0)])
S(W("Midnight"), W("Marco"), [(W("Midnight"), A + V((-60, 30, 22)), A + V((0, 0, 0)), 24.0), (W("Marco"), A + V((-48, 22, 16)), A + V((0, 2, 0)), 24.0)])
S(W("Marco"), W("trailer"), [(W("Marco"), E + V((1.0, 0.55, 1.45)), E + V((-0.1, -0.45, 1.35)), 18.0), (W("trailer"), E + V((0.9, 0.35, 1.45)), E + V((-0.1, -0.45, 1.35)), 18.0)], into="cut")
S(W("trailer"), W("A", 1, 6.5), [(W("trailer"), A + V((14, -16, 1.4)), A + V((0, 0, 2.0)), 16.0), (W("A", 1, 6.5), A + V((10, -18, 1.8)), A + V((0, -1, 2.0)), 16.0)])
S(W("A", 1, 6.5), W("hill"), [(W("A", 1, 6.5), A + V((170, -8, 1.2)), A + V((140, 1.9, 1.0)), 30.0), (W("hill"), A + V((150, -7, 1.1)), A + V((118, 1.9, 1.0)), 30.0)])
S(W("hill"), W("From"), [(W("hill"), A + V((-3.5, -12.5, 2.6)), A + V((60, 1.9, 1.0)), 20.0), (W("From"), A + V((-2.8, -12.0, 2.5)), A + V((60, 1.9, 1.0)), 24.0)], into="cut")
S(W("From"), W("a", 1, 11.0), [(W("From"), B + V((40, 2.6, 1.2)), B + V((0, 2.0, 1.8)), 24.0), (W("a", 1, 11.0), B + V((30, 2.4, 1.2)), B + V((0, 2.0, 1.8)), 24.0)])
S(W("a", 1, 11.0), W("almost"), [(W("a", 1, 11.0), B + V((16, -14, 1.6)), B + V((0, 0, 2.0)), 18.0), (W("almost"), B + V((13, -11, 1.6)), B + V((0, 1, 2.0)), 18.0)])
S(W("almost"), W("Just"), [(W("almost"), B + V((22, 2.2, 1.1)), B + V((0, 2.0, 2.2)), 26.0), (W("Just"), B + V((14, 2.2, 1.1)), B + V((0, 2.0, 2.2)), 26.0)])
S(W("Just"), W("And", 1, 16.0), [(W("Just"), B + V((6.5, 3.2, 2.1)), B + V((1.3, 0.0, 2.6)), 20.0), (W("And", 1, 16.0), B + V((5.4, 2.8, 2.2)), B + V((1.3, 0.0, 2.6)), 20.0)], into="cut")
S(W("And", 1, 16.0), W("drivers"), [(W("And", 1, 16.0), B + V((48, -10, 2.0)), B + V((20, 1.9, 1.0)), 22.0), (W("drivers"), B + V((30, -10, 1.6)), B + V((10, 1.9, 1.0)), 22.0)])
S(W("drivers"), W("So"), [(W("drivers"), B + V((9, -7, 1.3)), B + V((3.5, 1.0, 1.3)), 18.0), (W("slammed") + 0.3, B + V((8.5, -6.4, 1.3)), B + V((3.5, 1.0, 1.3)), 18.0), (W("So"), B + V((8.8, -6.6, 1.4)), B + V((3.5, 1.0, 1.3)), 18.0)], into="cut")
S(W("So"), W("rules"), [(W("So"), C + V((-12.5, 6.0, 1.9)), C + V((-11, 17.7, 3.2)), 24.0), (W("rules"), C + V((-12.8, 7.6, 2.0)), C + V((-11, 17.7, 3.2)), 28.0)], into="cut")
S(W("rules"), W("Every"), [(W("rules"), C + V((-12.6, 4.6, 1.7)), C + V((-9.5, 8, 1.4)), 20.0), (W("Every"), C + V((-12.2, 5.0, 1.7)), C + V((-9.5, 8, 1.4)), 20.0)])
S(W("Every"), W("red"), [(W("Every"), C + V((14, -12, 7)), C + V((0, 4, 1.2)), 22.0), (W("red"), C + V((9, -12, 5)), C + V((0, 4, 1.2)), 22.0)])
S(W("red"), W("Truckers"), [(W("red"), C + V((-2.0, -1.0, 1.35)), C + V((-4, 2.6, 1.3)), 20.0), (W("Truckers"), C + V((-3.2, -0.7, 1.35)), C + V((-5, 2.6, 1.3)), 20.0)])
S(W("Truckers"), W("tape", 2, 26.0), [(W("Truckers"), C + V((-3.0, -1.6, 1.6)), C + V((-4, 1.6, 1.45)), 18.0), (W("tape", 2, 26.0), C + V((-3.6, -1.2, 1.6)), C + V((-4, 1.6, 1.45)), 18.0)])
S(W("tape", 2, 26.0), W("bounces"), [(W("tape", 2, 26.0), C + V((1.5, 1.85, 1.33)), C + V((-1.5, 2.66, 1.33)), 30.0), (W("bounces"), C + V((1.0, 1.9, 1.33)), C + V((-2.0, 2.66, 1.33)), 30.0)])
S(W("bounces"), W("Then"), [(W("bounces"), C + V((12, -6, 2.2)), C + V((7, 2.6, 1.4)), 22.0), (W("straight"), C + V((10.5, -5, 2.0)), C + V((6, 2.6, 1.4)), 22.0), (W("Then"), C + V((10, -4.6, 1.9)), C + V((6, 2.6, 1.4)), 22.0)])
S(W("Then"), W("In", 1, 35.0), [(W("Then"), D + V((-1.0, -3.5, 2.3)), D + V((-3.2, 5, 1.2)), 20.0), (W("In", 1, 35.0), D + V((0.5, -2.0, 2.1)), D + V((-3.2, 5, 1.2)), 20.0)], into="cut")
S(W("In", 1, 35.0), W("crashes"), [(W("In", 1, 35.0), D + V((-5.6, 1.0, 1.6)), D + V((-3.2, 4.6, 1.15)), 18.0), (W("crashes"), D + V((-5.2, 1.4, 1.6)), D + V((-3.2, 4.6, 1.15)), 18.0)])
S(W("crashes"), W("twenty"), [(W("crashes"), D + V((2.6, 3.2, 1.75)), D + V((1.6, 8.6, 1.9)), 22.0), (W("twenty"), D + V((2.2, 4.4, 1.75)), D + V((1.6, 8.6, 1.9)), 22.0)])
S(W("twenty"), W("And", 1, 39.9), [(W("twenty"), D + V((3.6, 5.0, 1.65)), D + V((3.4, 7.2, 1.55)), 20.0), (W("And", 1, 39.9), D + V((3.4, 5.3, 1.65)), D + V((3.3, 7.2, 1.6)), 20.0)], into="cut")
S(W("And", 1, 39.9), W("crashes", 1, 40.0), [(W("And", 1, 39.9), D + V((-3.0, -2.6, 2.6)), D + V((3.0, 8, 1.5)), 22.0), (W("crashes", 1, 40.0), D + V((0.5, -1.8, 2.4)), D + V((4.5, 8, 1.5)), 22.0)])
S(W("crashes", 1, 40.0), W("forty"), [(W("crashes", 1, 40.0), D + V((6.2, 3.9, 1.8)), D + V((5.2, 8.6, 1.9)), 22.0), (W("forty"), D + V((5.6, 5.0, 1.8)), D + V((5.2, 8.6, 1.9)), 22.0)])
S(W("forty"), W("The", 1, 45.0), [(W("forty"), D + V((-5.4, 3.0, 1.6)), D + V((-6.0, 6.0, 1.5)), 20.0), (W("The", 1, 45.0), D + V((-5.0, 3.3, 1.6)), D + V((-5.6, 6.2, 1.5)), 20.0)], into="cut")
S(W("The", 1, 45.0), W("hit"), [(W("The", 1, 45.0), A + V((112, -6, 1.6)), A + V((60, 1.9, 1.0)), 24.0), (W("hit"), A + V((80, -6, 1.5)), A + V((40, 1.9, 1.0)), 24.0)])
S(W("hit"), W("It", 1, 48.0), [(W("hit"), A + V((40, -3.0, 1.4)), A + V((0, 0, 1.7)), 22.0), (W("It", 1, 48.0), A + V((30, -2.0, 1.4)), A + V((0, 0, 1.7)), 22.0)], into="cut")
S(W("It", 1, 48.0), W("The", 1, 50.0), [(W("It", 1, 48.0), A + V((8, -12, 1.1)), A + V((1.3, 2, 1.4)), 20.0), (W("The", 1, 50.0), A + V((6, -10, 1.0)), A + V((1.3, 3, 1.4)), 20.0)])
S(W("The", 1, 50.0), W("One"), [(W("The", 1, 50.0), E + V((1.0, 0.55, 1.45)), E + V((-0.1, -0.45, 1.4)), 20.0), (W("One"), E + V((0.85, 0.4, 1.45)), E + V((-0.1, -0.45, 1.4)), 20.0)], into="cut")
S(W("One"), W("The", 1, 52.0), [(W("One"), F + V((-30, -26, 9)), F + V((-6, 4, 1)), 22.0), (W("The", 1, 52.0), F + V((-24, -22, 6)), F + V((-7, 0, 1)), 22.0)])
S(W("The", 1, 52.0), W("dirty"), [(W("The", 1, 52.0), F + V((-17.2, -4.3, 0.9)), F + V((-6, -3.5, 1.35)), 22.0), (W("dirty"), F + V((-16.6, -4.4, 1.0)), F + V((-6, -3.5, 1.35)), 22.0)])   # Dec 18: along the tape line
S(W("dirty"), W("So", 1, 55.5), [(W("dirty"), F + V((-11.2, -5.0, 1.36)), F + V((-12.5, -3.5, 1.36)), 32.0), (W("So", 1, 55.5), F + V((-11.4, -4.9, 1.36)), F + V((-12.7, -3.5, 1.36)), 32.0)], into="cut")
S(W("So", 1, 55.5), W("wipes"), [(W("So", 1, 55.5), F + V((-4, -9, 2.2)), F + V((-11, -4, 1.3)), 20.0), (W("wipes"), F + V((-7, -8.5, 2.0)), F + V((-11.6, -4, 1.3)), 20.0)])
S(W("wipes"), W("Ten"), [(W("wipes"), F + V((-10.0, -6.2, 1.35)), F + V((-12.0, -3.4, 1.25)), 22.0), (W("Ten"), F + V((-10.4, -6.0, 1.35)), F + V((-12.2, -3.4, 1.25)), 22.0)], into="cut")
S(W("Ten"), W("Want"), [(W("Ten"), F + V((-8.6, -5.6, 1.5)), F + V((-11.6, -4.0, 1.4)), 30.0), (W("Want"), F + V((-8.9, -5.4, 1.5)), F + V((-11.6, -4.0, 1.45)), 30.0)])   # profile, longer lens
S(W("Want"), W("Find"), [(W("Want"), F + V((-24, -19, 8)), F + V((-10, -3, 1.2)), 24.0), (W("Find"), F + V((-21, -17, 6.5)), F + V((-10.5, -3.5, 1.2)), 24.0)])   # high wide: the lit truck stop
S(W("Find"), W("link"), [(W("Find"), F + V((-11.3, -5.6, 1.45)), F + V((-11.5, -4.2, 1.2)), 24.0), (W("link"), F + V((-11.3, -5.8, 1.45)), F + V((-11.5, -4.2, 1.2)), 24.0)], into="cut")
S(W("link"), DUR, [(W("link"), F + V((-12, -9, 2.0)), F + V((-11.6, -4, 1.5)), 22.0), (DUR, F + V((-16, -24, 9)), F + V((-8, 0, 1.5)), 22.0)])
