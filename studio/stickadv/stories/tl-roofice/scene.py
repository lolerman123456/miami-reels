# tl-roofice: "The Snow On The Roof" (TruLoader, Dec 19) -- New Jersey's ice & snow law (in force Oct 2010): clear it, roof included;
# $25-$75 even if nothing falls; injury/damage: $500-$1,500 per offense for commercial drivers; ~3,200 tickets in a little over a year.
# Story engine: identity/POV hook + money number, Level 0. Voice: ElevenLabs Jett. Snowy dawn yard + turnpike (new look vs the last three).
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
day_sky(top=(0.42, 0.5, 0.68), horizon=(0.92, 0.84, 0.82), warm=0.15, strength=0.9)      # overcast winter dawn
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

SNOWM = M("#f4f7fb", rough=0.85)
ICE = M("#cfe6f5", rough=0.15, spec=0.9)
DEV = dict(outfit="#1769ff", hair="#1b1410", hair_style="short", hat="flatcap", hat_color="#3a3d44", seed=71, patches=("tag",), tag_text="DEV", trim="#f2c230")
TROOP = dict(outfit="#3a4a6a", hair="#3a2a1e", hat="police_cap", hat_color="#1d2a44", seed=72, patches=("tag",), tag_text="STATE POLICE")

def slab(at, length=15.0, name="slab"):
    """a thick snow slab sitting on a trailer roof (local -X = toward the trailer rear), returns object"""
    return box((length, 2.75, 0.6), V(at), SNOWM, bevel=0.22, name=name, seg=4)

def snowy_rig(at, cab, name, slab_on=True, lights=True, yaw=0):
    d = semi(at, yaw=yaw, cab=cab, trailer="#9fb0c4", name=name, lights_on=lights)
    if slab_on:
        s = slab(V(at) + V((-6.7, 0, 4.0)), name=name + "_slab")
        s.parent = d["root"]; s.matrix_parent_inverse = Matrix.Translation(V(at)).inverted()
        d["slab"] = s
        cs = box((1.8, 2.3, 0.22), V(at) + V((3.3, 0, 3.58)), SNOWM, bevel=0.1, name=name + "_cabsnow")
        cs.parent = d["root"]; cs.matrix_parent_inverse = Matrix.Translation(V(at)).inverted()
    return d

# ============================================================== A: the yard at dawn after the storm (slabs on every roof)
A = V((0, 0, 0))
snow_ground(A, (500, 400), name="a_snowground")
box((120, 70, 0.05), A + V((0, 0, -0.02)), M("#bfc6cf", rough=0.7), bevel=0.0, name="a_lot")
rigs = []
for k in range(6):
    x = -24 + k * 7.0
    r_ = snowy_rig(A + V((x, 6.0, 0)), ["#c8352f", "#2f8a52", "#1769ff", "#f2c230", "#7a4fd0", "#e07a2e"][k], f"a_rig{k}", lights=(k % 2 == 0), yaw=90)
    rigs.append(r_)
DEVRIG = rigs[2]                                                  # Dev's blue rig (x = -10)
for k in range(8): snowbank(A + V((-34 + k * 9, -9, 0)), l=7, w=1.8, h=0.9, seed=k, name="a_bank")
for x in (-30, -4, 22):
    street_lamp(A + V((x, -12, 0)), h=8, yaw=90, lit=True, name="a_lamp"); light("POINT", A + V((x, -9.8, 7.4)), 900, col=(1.0, 0.8, 0.55), size=0.4, name="a_lampL")
warehouse(A + V((0, 42, 0)), w=70, d=20, h=10, col="#7a6a5a", doors=6, sign="NJ FREIGHT", name="a_wh")
snow(A + V((0, 0, 0)), size=(70, 50), n=380, top=14, speed=1.4, seed=3, name="a_snow")
fifteen = board(A + V((-6.6, -11.8, 0)), 2.6, 1.0, ["$1,500"], bg="#3a0f14", fg="#ff6a5a", emit=1.6, post=1.4, name="a_1500")
pop(fifteen, W("fifteen") - 0.2)
thirteen = board(A + V((-12.0, -8.4, 0)), 1.2, 0.6, ["13 FT"], bg="#1d2a44", fg="#f2c230", emit=1.0, post=3.6, name="a_13ft")
pop(thirteen, W("thirteen") - 0.2)
ht = box((0.08, 0.08, 4.1), A + V((-11.6, -8.0, 0)), emit_mat("a_htline", (1.0, 0.8, 0.2), 3.0), bevel=0.0, name="a_htline")
pop(ht, W("thirteen") - 0.3)
devA = Person("devA", at=A + V((-8.0, -9.0, 0)), yaw=-30, **DEV)
devA.pose(0, "hold2", dur=0.01); devA.expr(0, "neutral")
devA.look(W("see") - 0.4, yaw=0, pitch=-5); devA.expr(W("see"), "smug"); devA.pose(W("see"), "shrug")
for i, (x, y, yw) in enumerate(((-26, -3, 30), (-20, -4, -10), (12, -3, 20), (18, -5, -30), (4, -6, 0), (-2, -7, 40))):
    q = Person(f"a_d{i}", at=A + V((x, y, 0)), yaw=yw, outfit=["#3f5f8a", "#c8352f", "#2f8a52", "#e07a2e", "#1d2a44", "#8a6a52"][i], hair="#3a2a1e",
               hat=["cap", "flatcap", None, "cap", "fedora", None][i], hat_color="#1d2a44", seed=600 + i, patches=())
    q.liven(0, DUR, every=1.1)
# Dev at the end: up on the snow platform with a long broom, the slab slides off
plat = group("a_plat", [box((2.2, 1.6, 4.0), V((0, 0, 0)), M("#f2c230", rough=0.5, metal=0.3), bevel=0.04, name="a_platbase"),
                        box((2.4, 0.06, 1.1), V((0, -0.8, 4.0)), M("#f2c230", rough=0.5, metal=0.3), bevel=0.0, name="a_rail"),
                        box((2.4, 0.06, 1.1), V((0, 0.8, 4.0)), M("#f2c230", rough=0.5, metal=0.3), bevel=0.0, name="a_rail2")], at=V((0, 0, 0)))
plat.location = A + V((-10.0 + 3.3, 6.0 - 2.4, 0))        # beside Dev's trailer (rig yaw 90: trailer runs along -Y from y 7)
broom = group("a_broom", [cyl(0.03, 3.2, V((0, 0, 0)), M("#8a6440", rough=0.7), seg=8, name="a_broomh"),
                          box((0.8, 0.12, 0.12), V((0, 0, 3.2)), M("#c8352f", rough=0.6), bevel=0.02, name="a_broomb", origin="center")], at=V((0, 0, 0)))
devF = Person("devF", at=A + V((-10.0 + 3.3, 6.0 - 2.4, 4.0)), yaw=-90, **DEV)
devF.hold("R", broom, offset=(0, -0.04, 0), rot=(70, 0, 0))
devF.hide(-1); devF.show(L(8) - 0.3); devF.pose(L(8), "hold2"); devF.expr(L(8), "determined")
for j in range(5): devF.pose(L(8) + 0.4 + j * 0.45, "reach", side=-1, dur=0.15); devF.pose(L(8) + 0.62 + j * 0.45, "hold2", dur=0.15)
devF.expr(W("rolls"), "grin")
sl = DEVRIG["slab"]
s0 = sl.location.copy()
key(sl, -1, loc=s0, rot=(0, 0, 0)); key(sl, W("cleared"), loc=s0, rot=(0, 0, 0))
key(sl, W("cleared") + 0.9, loc=s0 + V((0, 0, 0.0)) + V((0, 2.0, 0)), rot=(0, 0, 0))
key(sl, W("cleared") + 1.5, loc=s0 + V((0, 3.4, -3.8)), rot=(40, 0, 0))
sun(A + V((0, 0, 40)), energy=1.6, rot=(-20, 0, 120), col=(1.0, 0.8, 0.7), name="a_sun")
light("AREA", A + V((0, -40, 30)), 18000, col=(0.85, 0.9, 1.0), size=90, rot=(50, 0, 0), name="a_fill")

# ============================================================== B: the turnpike (the slab slides, breaks off, a car brakes hard behind)
B = V((1000, 0, 0))
snow_ground(B, (1400, 500), name="b_snowground")
road(B + V((0, -6, 0)), length=1300, width=11.0, name="b_eb"); road(B + V((0, 8, 0)), length=1300, width=11.0, name="b_wb")
for k in range(70): snowbank(B + V((-650 + k * 19, -14, 0)), l=10, w=2.0, h=0.9, seed=k + 30, name="b_bank")
for k in range(40):
    rr = random.Random(k + 90); pine(B + V((-600 + k * 30 + rr.uniform(-5, 5), -26 - rr.uniform(0, 30), 0)), h=rr.uniform(7, 12))
VR = 20.0
XR = lambda tt: -300 + VR * tt                         # Dev's rig on the turnpike (right lane)
rigB = snowy_rig(B + V((XR(0), -8.6, 0)), "#1769ff", "b_dev")
key(rigB["root"], -1, loc=B + V((XR(-1), -8.6, 0))); key(rigB["root"], DUR + 1, loc=B + V((XR(DUR + 1), -8.6, 0))); lin(rigB["root"])
tsl, tbr = W("slide"), W("breaks")
slB = rigB["slab"]; sb0 = slB.location.copy()
key(slB, -1, loc=sb0); key(slB, tsl - 0.1, loc=sb0); key(slB, tbr, loc=sb0 + V((-1.6, 0, 0)))
vis(slB, [(-1, tbr + 0.05)])
REAR = lambda tt: B + V((XR(tt) - 13.6 - 1.6, -8.6, 4.2))     # rear top edge at the break
P0 = REAR(tbr)
ice = box((3.2, 2.6, 0.3), V((0, 0, 0)), ICE, bevel=0.06, name="b_ice", origin="center")
key(ice, -1, loc=P0, rot=(0, 0, 0)); key(ice, tbr, loc=P0, rot=(0, 0, 0))
P1 = P0 + V((9.0, 0.3, -4.0)); P2 = P1 + V((7.0, 0.6, 0.0))
key(ice, tbr + 0.35, loc=P0 + V((5.0, 0.2, -1.0)), rot=(0, 25, 8)); key(ice, tbr + 0.7, loc=P1, rot=(0, 2, 15)); key(ice, tbr + 1.8, loc=P2, rot=(0, 0, 30))
vis(ice, [(tbr, DUR + 1)])
for k in range(26):                                     # shatter pieces where it lands
    rr = random.Random(k + 40)
    sh = box((rr.uniform(0.15, 0.5), rr.uniform(0.15, 0.4), 0.08), V((0, 0, 0)), ICE, bevel=0.02, name="b_shard", origin="center")
    d_ = V((rr.uniform(1.0, 7.0), rr.uniform(-2.0, 2.0), 0))
    key(sh, -1, loc=P1, rot=(0, 0, 0)); key(sh, tbr + 0.7, loc=P1, rot=(0, 0, 0)); key(sh, tbr + 1.6, loc=P1 + d_ + V((0, 0, 0.04)), rot=(rr.uniform(-90, 90), rr.uniform(-90, 90), rr.uniform(0, 360)))
    vis(sh, [(tbr + 0.7, DUR + 1)])
# the following car: 60 m back at the same speed, brakes hard and stops short of the ice
car = pickup(B + V((XR(0) - 60, -8.6, 0)), col="#9aa0a6", name="b_car", beams=False)
cr_ = car["root"]; XC0 = XR(tbr) - 60; STOP = P2.x - B.x - 9.0
dd = STOP - XC0; acc = VR * VR / (2 * dd); tstop = VR / acc
key(cr_, -1, loc=B + V((XR(-1) - 60, -8.6, 0)))
for j in range(0, int(tbr * 4) + 1): key(cr_, j / 4, loc=B + V((XR(j / 4) - 60, -8.6, 0)))
for j in range(1, 13):
    tt = tbr + tstop * j / 12; x_ = XC0 + VR * (tt - tbr) - 0.5 * acc * (tt - tbr) ** 2
    key(cr_, tt, loc=B + V((x_, -8.6, 0)))
key(cr_, DUR + 1, loc=B + V((STOP, -8.6, 0))); lin(cr_)
brake = emit_mat("b_brake", (1.0, 0.05, 0.03), 0.4)
for k in range(5):
    pass
for k in range(4):
    rr = random.Random(k + 200); x0 = 300 - k * 260
    w_ = semi(B + V((x0, 10.2, 0)), yaw=180, cab=["#c8352f", "#2f8a52", "#f2c230", "#7a4fd0"][k], trailer="#dcdcd4", name=f"b_west{k}")
    key(w_["root"], -1, loc=B + V((x0 + 20, 10.2, 0)), rot=(0, 0, 180)); key(w_["root"], DUR + 1, loc=B + V((x0 - 20 * (DUR + 1), 10.2, 0)), rot=(0, 0, 180)); lin(w_["root"])
snow(B + V((0, 0, 0)), size=(900, 60), n=900, top=14, speed=1.6, seed=5, name="b_snow")
sun(B + V((0, 0, 40)), energy=1.6, rot=(-22, 0, 120), col=(1.0, 0.82, 0.72), name="b_sun")
light("AREA", B + V((0, -60, 40)), 26000, col=(0.85, 0.9, 1.0), size=120, rot=(45, 0, 0), name="b_fill")

# ============================================================== C: the sign over the turnpike (before 2010 / the new law)
C = V((0, 1000, 0))
snow_ground(C, (900, 500), name="c_snowground")
road(C + V((0, -6, 0)), length=900, width=11.0, name="c_eb"); road(C + V((0, 8, 0)), length=900, width=11.0, name="c_wb")
for k in range(40): snowbank(C + V((-380 + k * 19, -14, 0)), l=10, w=2.0, h=0.9, seed=k + 70, name="c_bank")
for k in range(30): pine(C + V((-300 + k * 21, -24 - (k % 3) * 6, 0)), h=8 + (k % 4))
vms = vms_gantry(C + V((0, -6, 0)), span=14.0, lines=("BEFORE 2010", "TICKET AFTER IT HITS"), yaw=-90, name="c_vms")
f2 = board(C + V((-0.98, -6.0, 5.65)), 7.0, 2.1, ["CLEAR ICE & SNOW", "ROOF INCLUDED"], yaw=-90, bg="#07080a", fg="#ffb21a", emit=3.2, depth=0.03, frame="#1b1d22", name="c_vms2")
vis(vms["face"], [(-1, W("changed"))]); vis(f2, [(W("changed"), DUR + 1)])
law = board(C + V((-18, -14.5, 0)), 3.4, 1.4, ["NEW LAW", "OCT 2010"], bg="#1d2a44", fg="#ffffff", emit=0.6, post=1.4, yaw=-90, name="c_law"); pop(law, W("October") - 0.2)
for k in range(3):
    x0 = -200 + k * 90
    rr_ = snowy_rig(C + V((x0, -8.6, 0)), ["#2f8a52", "#c8352f", "#1769ff"][k], f"c_rig{k}", slab_on=(k == 1))
    key(rr_["root"], -1, loc=C + V((x0 - 20, -8.6, 0))); key(rr_["root"], DUR + 1, loc=C + V((x0 + 20 * (DUR + 1), -8.6, 0))); lin(rr_["root"])
snow(C + V((0, 0, 0)), size=(120, 60), n=420, top=14, speed=1.6, seed=8, name="c_snow")
sun(C + V((0, 0, 40)), energy=1.6, rot=(-22, 0, 120), col=(1.0, 0.82, 0.72), name="c_sun")
light("AREA", C + V((0, -60, 40)), 26000, col=(0.85, 0.9, 1.0), size=120, rot=(45, 0, 0), name="c_fill")

# ============================================================== D: the stop on the shoulder ($25-$75; damage: $500-$1,500 per offense)
D = V((1000, 1000, 0))
snow_ground(D, (700, 400), name="d_snowground")
road(D + V((0, 0, 0)), length=600, width=11.0, name="d_road")
for k in range(30): snowbank(D + V((-280 + k * 19, -8.4, 0)), l=10, w=2.0, h=0.8, seed=k + 120, name="d_bank")
for k in range(24): pine(D + V((-240 + k * 21, -18 - (k % 3) * 5, 0)), h=8 + (k % 4))
rD = snowy_rig(D + V((8, -4.6, 0)), "#e07a2e", "d_rig", lights=True)
cop = police_car(D + V((-10.5, -4.6, 0)), yaw=0, name="d_cop")
light("POINT", D + V((-10.7, -4.6, 2.2)), 600, col=(0.2, 0.4, 1.0), size=0.2, name="d_bluelt")
tr = Person("trooper", at=D + V((-4.4, -6.6, 0)), yaw=-40, **TROOP)
pad = box((0.14, 0.02, 0.2), V((0, 0, 0)), M("#f4f2ec", rough=0.7), bevel=0.0, name="d_pad", origin="center"); tr.hold("R", pad, offset=(0, -0.05, 0))
tr.pose(0, "hold", side=-1, dur=0.01); tr.expr(0, "determined"); tr.pose(W("nothing") - 0.2, "point"); tr.look(W("nothing"), yaw=-40, pitch=12)
drD = Person("d_driver", at=D + V((-2.4, -7.2, 0)), yaw=-140, outfit="#2f8a52", hair="#7a4a2a", hat="cap", hat_color="#c8352f", seed=610, patches=())
drD.pose(0, "shrug", dur=0.01); drD.expr(0, "worried"); drD.pose(W("ticket"), "facepalm"); drD.expr(W("nothing"), "sad")
b25 = board(D + V((-1.0, -9.4, 0)), 3.4, 1.2, ["$25 – $75", "EVEN IF NOTHING FALLS"], bg="#1d2a44", fg="#ffffff", emit=0.6, post=1.2, name="d_25"); pop(b25, W("twenty-five") - 0.2)
vis(b25, [(-1, L(6))])
b1500 = board(D + V((-1.0, -9.4, 0)), 3.6, 1.3, ["$500 – $1,500", "PER OFFENSE (TRUCKS)"], bg="#3a0f14", fg="#ff6a5a", emit=0.9, post=1.2, name="d_1500")
vis(b1500, [(L(6), DUR + 1)])
dmg = pickup(D + V((-22, 3.0, 0)), yaw=0, col="#9aa0a6", name="d_dmgcar", beams=False)
for k in range(6):
    rr = random.Random(k + 330); a_ = math.radians(rr.uniform(0, 180))
    box((0.6, 0.012, 0.012), D + V((-22 + 1.45, 3.0 + math.cos(a_) * 0.2, 1.42 + math.sin(a_) * 0.2)), M("#ffffff", rough=0.3, emit=0.6), bevel=0.0, rot=(0, -25, rr.uniform(0, 180)), name="d_crack")
box((1.4, 1.2, 0.25), D + V((-18.6, 3.0, 0.02)), ICE, bevel=0.05, name="d_icechunk")
vis(dmg["root"], [(L(6) - 0.2, DUR + 1)])
snow(D + V((0, 0, 0)), size=(80, 40), n=300, top=12, speed=1.5, seed=9, name="d_snow")
sun(D + V((0, 0, 40)), energy=1.6, rot=(-22, 0, 120), col=(1.0, 0.82, 0.72), name="d_sun")
light("AREA", D + V((0, -50, 30)), 18000, col=(0.85, 0.9, 1.0), size=90, rot=(50, 0, 0), name="d_fill")

# ============================================================== E: the stack (about 3,200 tickets in a little over a year)
E = V((2000, 0, 0))
box((10, 8, 0.05), E + V((0, 0, -0.05)), M("#5a5a58", rough=0.7), bevel=0.0, name="e_floor")
box((10, 0.25, 3.6), E + V((0, 3.0, 0)), M("#7a8494", rough=0.7), bevel=0.0, name="e_wall")
desk(E + V((0, 0.6, 0)), w=2.6, d=1.1, col="#5a4a3a")
stacks = []
for i in range(5):
    for j in range(2):
        st = box((0.22, 0.3, 0.012), E + V((-0.9 + i * 0.42, 0.45 + j * 0.36, 0.8)), M("#f4f2ec", rough=0.8), bevel=0.0, name="e_tix")
        tg = L(7) + 0.1 + (i * 2 + j) * 0.18
        key(st, -1, scale=(1, 1, 1)); key(st, tg, scale=(1, 1, 1)); key(st, tg + 0.7, scale=(1, 1, 40))
b3200 = board(E + V((0, 2.85, 1.7)), 5.6, 1.6, ["3,200 TICKETS", "IN A LITTLE OVER A YEAR"], bg="#1d2a44", fg="#ffffff", emit=0.8, depth=0.03, name="e_3200")
pop(b3200, W("thirty-two") - 0.2)
offc = Person("e_off", at=E + V((0.4, 1.7, 0)), yaw=0, **TROOP); offc.pose(0, "hold2", dur=0.01); offc.expr(W("thirty-two"), "shocked"); offc.pose(W("tickets"), "shrug")
light("AREA", E + V((0, -1, 3.4)), 250, col=(1.0, 0.96, 0.9), size=6, name="e_ceil")
light("AREA", E + V((0, -6, 2.0)), 220, col=(0.85, 0.9, 1.0), size=6, rot=(80, 0, 0), name="e_front")
light("SUN", E + V((0, 0, 20)), 0.3, col=(1.0, 0.95, 0.9), size=3, rot=(-50, 0, 30), name="e_sun")

# ============================================================== cameras
DR = A + V((-10.0, 6.0, 0))                 # Dev's rig root in the yard (yaw 90: cab to +Y, trailer to -Y)
# 1 hook: low up the trailer side to the slab, the $1,500 board below
fly(0.0, L(1), [A + V((-14.6, -17.0, 1.2)), A + V((-14.2, -16.0, 1.8)), A + V((-13.8, -15.4, 1.6))],
    [A + V((-10.0, -7.6, 4.6)), A + V((-9.0, -8.6, 3.6)), A + V((-7.6, -10.6, 2.2))], lens=[18, 18, 18], ease="snap", energy=0)
# 2 thirteen feet up, where he can't see it (crane up beside the trailer, Dev at the cab)
fly(L(1), L(2), [A + V((-15.0, -15.0, 1.6)), A + V((-14.6, -14.0, 4.0)), A + V((-13.8, -13.0, 6.6))], [A + V((-10.5, -8.2, 1.8)), A + V((-10.5, -7.8, 3.6)), A + V((-10.0, -6.0, 4.5))], lens=[20, 20, 20], energy=0)
# 3 the turnpike: chase from behind as the slab slides and breaks off, the car brakes
_c = [L(2) + k * (L(3) - L(2)) / 4 for k in range(5)]
fly(_c[0], _c[-1], [B + V((XR(tt) - [22, 24, 28, 34, 38][k], -14.0, [6.0, 6.5, 6.0, 5.0, 4.4][k])) for k, tt in enumerate(_c)],
    [B + V((XR(tt) - [10, 12, 16, 20, 24][k], -8.6, [3.4, 3.4, 2.0, 1.2, 1.0][k])) for k, tt in enumerate(_c)], lens=20, ease="linear", into="cut", energy=0)
# 4 for years: only after it hit somebody (the old sign)
fly(L(3), L(4), [C + V((-36.0, -12.0, 2.6)), C + V((-24.0, -11.0, 3.6)), C + V((-14.0, -10.0, 4.6))], [C + V((0, -6, 5.6))] * 3, lens=[22, 24, 26], into="cut", energy=0)
# 5 October 2010: the sign changes; rigs roll under it
fly(L(4), L(5), [C + V((-14.0, -10.0, 4.6)), C + V((-22.0, -16.0, 4.0)), C + V((-30.0, -22.0, 7.0))], [C + V((0, -6, 5.6)), C + V((-10, -10, 3.0)), C + V((-10, -6, 3.0))], lens=[26, 22, 18], energy=0)
# 6 the stop: $25-$75 even if nothing falls
orbit(L(5), L(6), D + V((-3.0, -7.4, 0)), 8.0, -60, -15, h0=2.0, h1=2.6, look_z=1.6, lens=20, r1=7.0, into="cut")
# 7 the damage: $500-$1,500 per offense
fly(L(6), L(7), [D + V((-27.0, -3.0, 2.0)), D + V((-22.0, -7.0, 2.4)), D + V((-10.0, -14.0, 3.2))], [D + V((-21.0, 3.0, 1.2)), D + V((-20.0, 2.0, 1.2)), D + V((-1.0, -9.4, 1.8))], lens=[20, 20, 22], energy=0)
# 8 the stack of tickets
orbit(L(7), L(8), E + V((0, 1.2, 0)), 4.6, -30, 20, h0=1.8, h1=2.1, look_z=1.9, lens=20, r1=4.0, into="cut")
# 9 Dev clears the roof in the yard
fly(L(8), L(9), [A + V((-3.0, -6.0, 6.0)), A + V((-2.5, -1.0, 7.0)), A + V((-3.0, 3.0, 6.6))], [A + V((-7.0, 3.6, 4.6)), A + V((-8.5, 2.0, 4.3)), A + V((-9.5, 0.0, 3.6))], lens=[20, 20, 22], into="cut", energy=0)
# 10 payoff: pull up and back over the snowy yard, the cleared roof among the white ones
fly(L(9), DUR, [A + V((-4.0, -8.0, 5.0)), A + V((-6.0, -20.0, 12.0)), A + V((-8.0, -34.0, 20.0))], [A + V((-10.0, 1.0, 4.0)), A + V((-8.0, 4.0, 3.0)), A + V((-6.0, 8.0, 2.0))], lens=[20, 18, 18], energy=0)
