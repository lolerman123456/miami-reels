# tl-split: "The Split Break" (TruLoader, Dec 24) -- 49 CFR 395.1(g) split sleeper berth: 7/3 or 8/2 (one period 7+ consecutive hours
# in the sleeper, the other 2+ hours off duty or sleeper, 10+ in all), neither period counted in the 14-hour window. Dana takes 3 hours
# at a rest area at noon and sleeps 7 in the berth that night. Permission hook, Level 0. Voice: ElevenLabs Jett.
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
day_sky(top=(0.2, 0.44, 0.95), horizon=(0.84, 0.88, 1.0), warm=0.12, strength=1.0)
rk.CAM_ENERGY = 24.0; rk.CAM_EASE = "flow"
_bg = rk.SC.world.node_tree.nodes["Background"].inputs["Strength"]; _fps = rk.SC.render.fps
def _sky(t, v):
    _bg.default_value = v; _bg.keyframe_insert("default_value", frame=max(0, round(t * _fps)))
def _lkey(l, t, e):
    l.data.energy = e; l.data.keyframe_insert("energy", frame=max(0, round(t * _fps)))
def _const_all():
    for idb in [rk.SC.world.node_tree] + [o.data for o in bpy.data.objects if o.type == "LIGHT"]:
        ad = idb.animation_data
        if ad and ad.action:
            for fc in rk._fcurves(ad.action):
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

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

DANA = dict(outfit="#1769ff", hair="#2a1a12", hair_style="ponytail", hat="cap", hat_color="#f2c230", seed=191, patches=("tag",), tag_text="DANA")
CABC = "#2f8a52"
TN0, TN1 = W("night") - 0.3, L(8)          # the night window (only set E is on screen then)

# ============================================================== A: the yard at 6 am (her 14-hour clock starts)
A = V((0, 0, 0))
ground(A, (600, 400), M("#6a8a4a", rough=0.95), name="a_ground")
box((120, 50, 0.04), A + V((0, -6, 0)), M("#3c3e42", rough=0.85), bevel=0.0, name="a_yard")
semi(A + V((0, 0, 0)), yaw=0, cab=CABC, trailer="#eeeee8", name="a_rig", lights_on=False)
for k, y in enumerate((-8.0, 8.0)): semi(A + V((-2, y, 0)), yaw=0, cab=["#c8352f", "#1d4f9a"][k], trailer="#dcdcd4", name=f"a_r{k}", lights_on=False)
warehouse(A + V((0, 26, 0)), w=70, d=20, h=10, col="#8a6a52", doors=6, name="a_wh")
dana = Person("dana", at=A + V((4.0, -3.4, 0)), yaw=200, **DANA)
mug = cyl(0.05, 0.13, V((0, 0, 0)), M("#f4f4f0", rough=0.5), seg=16, name="a_mug"); dana.hold("R", mug, offset=(0, -0.05, 0))
dana.pose(0, "hold", side=-1, dur=0.01); dana.expr(0, "happy"); dana.pose(W("Meet") - 0.1, "wave")
clk = board(A + V((8.5, -5.0, 0)), 2.8, 1.1, ["14-HOUR CLOCK", "STARTED 6:00 AM"], bg="#1d2a44", fg="#f4f4f0", emit=1.2, post=1.6, name="a_clk"); pop(clk, W("fourteen-hour") - 0.1)
for i in range(6):
    q = Person(f"a_w{i}", at=A + V((-14 + i * 3.2, 14.0 + (i % 2), 0)), yaw=random.Random(i).uniform(160, 200),
               outfit=["#f2c230", "#e06a2a", "#f4f4f0", "#1d2a44", "#c8352f", "#7a4fd0"][i], hair="#3a2a1e",
               hat=["hardhat", None, "hardhat", "cap", "hardhat", None][i], hat_color="#f2c230", seed=880 + i, patches=())
    q.liven(0, DUR, every=1.1)
a_sun = sun(A + V((0, 0, 40)), energy=2.2, rot=(-25, 10, 120), col=(1.0, 0.85, 0.7), name="a_sun")
a_fill = light("AREA", A + V((0, -40, 25)), 6000, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="a_fill")

# ============================================================== B: noon on the highway (worn out)
B = V((1000, 0, 0))
ground(B, (900, 400), M("#6a8a4a", rough=0.95), name="b_ground")
road(B, length=900, width=7.4, name="b_road")
for k in range(30): tree(B + V((-350 + k * 24, 16 + (k % 3) * 6, 0)), h=9, seed=k + 20, col="#3f7a30")
for x in range(-340, 360, 45): utility_pole(B + V((x, -12, 0)), h=8)
BX = lambda tt: -60 + 22.0 * (tt - L(2))
brig = semi(B + V((0, -1.9, 0)), yaw=0, cab=CABC, trailer="#eeeee8", name="b_rig", lights_on=False)
key(brig["root"], -1, loc=B + V((BX(-1), -1.9, 0))); key(brig["root"], DUR + 1, loc=B + V((BX(DUR + 1), -1.9, 0))); lin(brig["root"])
noon = board(B + V((-10, -6.5, 0)), 2.2, 0.9, ["12:00 PM"], bg="#3a2a06", fg="#f2c230", emit=1.2, post=2.0, name="b_noon")
b_sun = sun(B + V((0, 0, 40)), energy=2.6, rot=(-75, 10, 200), col=(1.0, 0.97, 0.92), name="b_sun")

# ============================================================== C: the rule stage (two pieces = 10)
C = V((0, 1000, 0))
box((60, 60, 0.05), C + V((0, 0, -0.05)), M("#101826", rough=0.3, spec=0.7), bevel=0.0, name="c_floor")
for k in range(16): box((0.03, 60, 0.004), C + V((-30 + k * 4, 0, 0)), emit_mat("c_grid", (0.2, 0.55, 1.0), 0.6), bevel=0.0, name="c_grid")
GRN = M("#2fae4a", rough=0.4); ORG = M("#e8862a", rough=0.4)
U = 0.55                                            # metres per hour
b7 = box((7 * U, 0.4, 0.55), C + V((-5 * U + 3.5 * U, 0, 2.3)), GRN, bevel=0.02, name="c_b7")
b3 = box((3 * U, 0.4, 0.55), C + V((2 * U + 1.5 * U, 0, 2.3)), ORG, bevel=0.02, name="c_b3")
for b, t0 in ((b7, W("seven")), (b3, W("two", 1, L(5)))):
    key(b, -1, scale=(0.01, 1, 1)); key(b, t0 - 0.05, scale=(0.01, 1, 1)); key(b, t0 + 0.6, scale=(1, 1, 1))
b10 = box((10 * U, 0.4, 0.55), C + V((0, 0, 2.3)), M("#3a6fd8", rough=0.4), bevel=0.02, name="c_b10")
vis(b10, [(-1, W("seven") - 0.05)])
spl = board(C + V((0, -0.3, 3.2)), 3.6, 0.7, ["10-HOUR BREAK = 2 PIECES"], bg="#1d2a44", fg="#f4f4f0", emit=1.0, post=0.0, name="c_spl")
pop(spl, W("split") - 0.1); vis(spl, [(-1, W("Together") - 0.12)])
lab = [board(C + V((x, -0.3, 1.2)), w, 0.6, [txt], bg=bg, fg=fg, emit=1.2, post=0.0, name=f"c_lab{i}")
       for i, (x, w, txt, bg, fg) in enumerate([(-1.5 * U, 3.1, "7+ HRS SLEEPER", "#0f2a14", "#5ff07a"), (3.5 * U, 1.6, "2+ HRS OFF", "#3a2006", "#ffb060")])]
pop(lab[0], W("seven") + 0.2); pop(lab[1], W("two", 1, L(5)) + 0.2)
tot = board(C + V((0, -0.3, 3.2)), 3.2, 0.7, ["TOGETHER: 10+ HOURS"], bg="#1d2a44", fg="#f4f4f0", emit=1.2, post=0.0, name="c_tot"); pop(tot, W("Together") - 0.1)
nei = board(C + V((0, -0.3, 4.1)), 4.4, 0.8, ["NEITHER COUNTS AGAINST THE 14"], bg="#3a0f14", fg="#ff8a7a", emit=1.3, post=0.0, name="c_nei"); pop(nei, W("Neither") - 0.1)
s82 = board(C + V((0, -0.3, 0.3)), 3.6, 0.7, ["7 + 3  OR  8 + 2"], bg="#3a2a06", fg="#f2c230", emit=1.3, post=0.0, name="c_82"); pop(s82, W("eight") - 0.1)
aim(light("SPOT", C + V((-3, -10, 8)), 1400, col=(1.0, 0.96, 0.9), size=0.6, name="c_key", spot=60), C + V((0, 0, 2.5)))
c_fill = light("AREA", C + V((0, -8, 5)), 800, col=(0.6, 0.75, 1.0), size=8, rot=(60, 0, 0), name="c_fill")

# ============================================================== D: the rest area at noon (lunch, shower, nap)
D = V((1000, 1000, 0))
ground(D, (600, 400), M("#6a8a4a", rough=0.95), name="d_ground")
box((90, 30, 0.04), D + V((0, -4, 0)), M("#3c3e42", rough=0.85), bevel=0.0, name="d_lot")
semi(D + V((-8, -6.0, 0)), yaw=0, cab=CABC, trailer="#eeeee8", name="d_rig", lights_on=False)
semi(D + V((-8, -20.0, 0)), yaw=0, cab="#c8352f", trailer="#dcdcd4", name="d_rig2", lights_on=False)
store(D + V((4, 14, 0)), w=16, d=8, h=4.2, sign="REST AREA", col="#2f8a52", name="d_store")
for k in range(3): desk(D + V((-6 + k * 5, 6, 0)), w=1.8, d=0.8, col="#8a6440", name=f"d_tab{k}")
DV = D + V((-4.6, -9.0, 0))                      # Dana's spot by her cab
dana_d = Person("dana_d", at=DV, yaw=200, **DANA)
dana_d.expr(0, "worried"); dana_d.walk(L(6), W("takes"), to=D + V((0.5, -8.5, 0))); dana_d.walk(W("takes") + 0.05, W("Lunch") + 0.2, to=D + V((-1.0, 4.6, 0)))
dana_d.expr(W("Lunch"), "happy"); dana_d.pose(W("shower") - 0.1, "raise"); dana_d.expr(W("nap"), "sleep")
chips = [board(D + V((x, 8.5, 0)), 1.6, 0.55, [txt], bg="#3a2a06", fg="#f2c230", emit=1.2, post=1.6, name=f"d_chip{i}")
         for i, (x, txt) in enumerate([(-4.0, "LUNCH"), (-1.0, "SHOWER"), (2.0, "NAP")])]
for c, t0 in zip(chips, (W("Lunch"), W("shower"), W("nap"))): pop(c, t0 - 0.05)
three = board(D + V((5.2, 8.5, 0)), 2.4, 0.8, ["3 HRS OFF"], bg="#3a2006", fg="#ffb060", emit=1.3, post=2.0, name="d_three"); pop(three, W("three") - 0.1)
for i in range(6):
    q = Person(f"d_p{i}", at=D + V((6 + i * 2.6, 9.5 + (i % 2), 0)), yaw=random.Random(i + 70).uniform(150, 210),
               outfit=["#c8352f", "#7a4fd0", "#f2c230", "#1d2a44", "#e06a2a", "#f4f4f0"][i], hair="#3a2a1e",
               hat=[None, "cap", None, None, "cap", None][i], hat_color="#c8352f", seed=900 + i, patches=())
    q.liven(0, DUR, every=1.1)
for k in range(14): tree(D + V((-50 + k * 8, 26, 0)), h=9, seed=k + 300, col="#3f7a30")
d_sun = sun(D + V((0, 0, 40)), energy=2.6, rot=(-70, 10, 200), col=(1.0, 0.97, 0.92), name="d_sun")
d_fill = light("AREA", D + V((0, -40, 25)), 6500, col=(0.85, 0.9, 1.0), size=80, rot=(50, 0, 0), name="d_fill")

# ============================================================== E: the truck stop at night (7 hours in the berth)
E = V((2000, 0, 0))
ground(E, (600, 400), M("#4a5a3a", rough=0.95), name="e_ground")
box((120, 50, 0.04), E + V((0, -4, 0)), M("#2c2e32", rough=0.85), bevel=0.0, name="e_lot")
for k in range(4): semi(E + V((-14, -14 + k * 5.0, 0)), yaw=0, cab=[CABC, "#c8352f", "#1d4f9a", "#f2c230"][k],
                        trailer="#e4e4de", name=f"e_rig{k}", lights_on=False)
ECAB = E + V((-14 + 1.0 + 2.3, -14.0, 0))           # Dana's cab (the first rig)
glow = emit_mat("e_glow", (1.0, 0.75, 0.45), 6.0)
box((0.05, 1.0, 0.6), ECAB + V((-1.03, 0, 2.2)), glow, bevel=0.0, name="e_sleeperwin")       # sleeper glow at the cab back
light("POINT", ECAB + V((-0.4, 0, 2.4)), 60, col=(1.0, 0.75, 0.45), size=0.3, name="e_cabl")
store(E + V((6, 14, 0)), w=18, d=10, h=4.8, sign="TRUCK STOP", col="#1769ff", name="e_store")
for x in (-20, -6, 8):
    box((0.18, 0.18, 7.0), E + V((x, 4.0, 0)), M("#4a4d52", rough=0.5, metal=0.4), bevel=0.0, name="e_pole")
    light("SPOT", E + V((x, 4.0, 7.2)), 900, col=(1.0, 0.85, 0.6), size=0.4, rot=(0, 0, 0), name="e_lamp", spot=110)
moon(E + V((-60, 120, 60)), r=6.0)
zz = board(E + V((-6.0, -18.5, 0)), 3.0, 0.9, ["7 HRS · SLEEPER BERTH"], bg="#0f2a14", fg="#5ff07a", emit=1.6, post=1.8, name="e_zz"); pop(zz, W("seven", 2) - 0.1)
e_moon = sun(E + V((0, 0, 40)), energy=0.0, rot=(-55, 0, 210), col=(0.55, 0.65, 1.0), name="e_moon")
e_fill = light("AREA", E + V((0, -40, 25)), 0.0, col=(0.6, 0.7, 1.0), size=80, rot=(50, 0, 0), name="e_fill")

# day / night switching (one world): the day suns go dark and the moon comes up only inside the night window
for l, e in ((a_sun, 2.2), (b_sun, 2.6), (d_sun, 2.6)):
    _lkey(l, 0, e); _lkey(l, TN0 - 0.02, e); _lkey(l, TN0, 0.0); _lkey(l, TN1 - 0.02, 0.0); _lkey(l, TN1, e)
for l, e in ((a_fill, 6000), (d_fill, 6500)):
    _lkey(l, 0, e); _lkey(l, TN0 - 0.02, e); _lkey(l, TN0, 0.0); _lkey(l, TN1 - 0.02, 0.0); _lkey(l, TN1, e)
_lkey(e_moon, 0, 0.0); _lkey(e_moon, TN0, 2.0); _lkey(e_moon, TN1, 0.0)
_lkey(e_fill, 0, 0.0); _lkey(e_fill, TN0, 3000); _lkey(e_fill, TN1, 0.0)
_sky(0, 1.0); _sky(TN0, 0.05); _sky(TN1, 1.0)
_const_all()

# ============================================================== cameras (az 0 = camera on the -Y side; 90 = +X side)
# 1 hook: a crane down over the yard onto the clock board and Dana
fly(0.0, L(1), [A + V((14.0, -22.0, 12.0)), A + V((10.0, -14.0, 5.0)), A + V((7.0, -11.0, 2.4))], [A + V((4.0, 0, 1.6)), A + V((6.0, -4.0, 1.8)), A + V((6.5, -4.4, 1.8))], lens=[18, 20, 24], ease="glide", energy=0)
# 2 meet Dana: orbit her, the clock behind
fly(L(1), L(2), [A + V((6.0, -8.6, 1.8)), A + V((4.5, -8.8, 1.7)), A + V((2.8, -8.4, 1.7))], [A + V((4.0, -3.4, 1.35))] * 3, lens=[24, 24, 24], into="cut", energy=0)
# 3 noon: racing alongside her rig past the 12:00 board
RP = lambda tt: B + V((BX(tt), -1.9, 0))
_n = [L(2), L(3)]
fly(L(2), L(3), [RP(tt) + V((2.0, -8.0, 2.6)) for tt in _n], [RP(tt) + V((3.3, 0, 1.9)) for tt in _n], lens=22, ease="linear", into="cut", energy=0)
# 4-6 the rule: bars grow, labels pop
fly(L(3), L(5), [C + V((-4.0, -11.0, 3.2)), C + V((0.0, -10.0, 2.8)), C + V((3.0, -10.5, 2.8))], [C + V((0, 0, 2.4)), C + V((0, 0, 2.2)), C + V((0.5, 0, 2.2))], lens=[22, 24, 24], into="cut", energy=0)
fly(L(5), L(6), [C + V((3.0, -9.0, 2.4)), C + V((1.0, -10.5, 2.8)), C + V((-1.0, -11.5, 3.2))], [C + V((1.0, 0, 2.2)), C + V((0, 0, 2.5)), C + V((0, 0, 2.8))], lens=[26, 24, 24], into="cut", energy=0)
# 7 the rest area: fly in over the lot, then along with Dana to the tables
_dd = [V(dana_d.pos.at(tt)) for tt in (L(6), W("takes"), W("Lunch"))]
fly(L(6), W("Lunch"), [D + V((6.0, -26.0, 9.0)), D + V((4.0, -17.0, 4.0)), D + V((2.0, -6.0, 2.4))], [p + V((0, 0, 1.3)) for p in _dd], lens=[18, 20, 22], into="cut", energy=0)
fly(W("Lunch"), L(7), [D + V((1.0, -0.6, 1.8)), D + V((-1.0, -0.9, 1.7)), D + V((-3.0, -0.6, 1.7))], [D + V((-1.0, 4.6, 1.3))] * 3, lens=[22, 22, 22], into="cut", energy=0)
# 8 drives on (noon highway again), then night at the truck stop
fly(L(7), TN0, [RP(tt) + V((-14.0, -6.0, 5.0)) for tt in (L(7), TN0)], [RP(tt) + V((10.0, 0, 1.4)) for tt in (L(7), TN0)], lens=20, ease="linear", into="cut", energy=0)
fly(TN0, L(8), [E + V((-30.0, -30.0, 6.0)), E + V((-20.0, -26.0, 3.5)), E + V((-14.0, -22.0, 2.6))], [ECAB + V((0, 0, 2.0)), ECAB + V((-0.6, 0, 2.2)), ECAB + V((-0.8, 0, 2.2))], lens=[20, 22, 26], into="cut", energy=0)
# 9 neither counts: back to the stage, high on the red line
fly(L(8), L(9), [C + V((-2.5, -11.0, 4.6)), C + V((0.0, -10.5, 4.2)), C + V((2.5, -11.0, 3.8))], [C + V((0, 0, 4.0)), C + V((0, 0, 3.6)), C + V((0, 0, 3.2))], lens=[22, 24, 22], into="cut", energy=0)
# 10 seven and three, or eight and two: pull back to the whole board
fly(L(9), DUR, [C + V((0.0, -8.5, 1.8)), C + V((0.0, -11.0, 2.4)), C + V((0.0, -13.0, 2.8))], [C + V((0, 0, 1.2)), C + V((0, 0, 2.0)), C + V((0, 0, 2.4))], lens=[24, 24, 24], into="cut", energy=0)
