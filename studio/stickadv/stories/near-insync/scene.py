# NEAR: in sync (Hove & Risen 2009: tapping in synchrony with an experimenter raised liking of that person vs
# asynchronous tapping; Wiltermuth & Heath 2009, Stanford: groups that walked in step cooperated more in a group
# economic game, even at personal cost). Sam and Theo are illustrative.
# Sets: Rf a rooftop salsa class at dusk among glass towers, Tp the tapping booth, Sf a sandstone campus quad.
from studio import *
from modern import *
from modern import _m
from modern_look import *
modern_look(); modern_art()
Rf, Tp, Sf = V(0, 0, 0), V(1000, 0, 0), V(0, 1000, 0)
Z = 0.06
l = [L(i)[0] for i in range(16)]
P_ = lambda o, x, y, z: o + V(x, y, z)
WOOD = M("#a8744a", "planks")
CLICK, SYNC = W(4, "clicks"), W(4, "Same")

# ---------------- Rf: rooftop. Deck 30 x 24, parapet, DJ booth at y 9, NEAR neon on the water tower, towers around.
box((30, 24, 0.06), Rf + V(0, 0, 0), WOOD, bevel=0, name="deck")
box((60, 60, 0.04), Rf + V(0, 0, -0.06), M("#7a7f88", "paint"), bevel=0, name="roofslab")
for (w, at) in (((30.6, 0.3, 1.1), Rf + V(0, 12.15, 0)), ((30.6, 0.3, 1.1), Rf + V(0, -12.15, 0)),
                   ((0.3, 24, 1.1), Rf + V(-15.15, 0, 0)), ((0.3, 24, 1.1), Rf + V(15.15, 0, 0))):
    box((w[0], w[1], w[2]), at, M("#c9c2b6", "stone"), bevel=0.03, name="parapet")
r = rnd(5)
for k in range(26):                                             # skyline towers around, bases far below the roof
    a = k / 26 * 2 * math.pi; d = r.uniform(45, 90)
    glass_tower(Rf + V(math.cos(a) * d, math.sin(a) * d, -60), w=r.uniform(9, 16), d=r.uniform(9, 16), h=r.uniform(65, 120),
                col=r.choice(("#5d86b3", "#6f9cc8", "#4a6f99", "#8aa6c4", "#7a8fb0")), seed=k + 3)
box((6, 2, 1.1), Rf + V(0, 9.5, 0), M("#1f2a38", "paint"), bevel=0.05, name="djbooth")
for x in (-2.0, 2.0): cyl(0.4, 0.06, Rf + V(x, 9.5, 1.12), M("#2b2b2b", "metal"), seg=24, name="deck_platter")
for x in (-4.6, 4.6):
    box((1.2, 1.0, 2.2), Rf + V(x, 9.6, 0), M("#16181c", "metal"), bevel=0.05, name="speaker")
    for z in (0.6, 1.5):
        cone = cyl(0.38, 0.05, Rf + V(x, 9.07, z), M("#3a3d44", "metal"), axis="Y", origin="center", seg=20, name="cone"); prop_bounce(cone, l[3], T.dur, 0.02, 3.4, 1)
salsa = board(Rf + V(0, 11.6, 1.2), 7.5, 1.8, ["SALSA NIGHT"], col="#ff5e3a", ink=("#ffffff",), emit=2.0, name="salsa")
for x, y in ((-15, -12), (-15, 12), (15, -12), (15, 12)): box((0.14, 0.14, 3.6), Rf + V(x, y, 0), M("#3a3d44", "metal"), bevel=0, name="lpole")
string_lights(Rf + V(-15, -12, 3.5), Rf + V(15, 12, 3.5), n=34); string_lights(Rf + V(-15, 12, 3.5), Rf + V(15, -12, 3.5), n=34)
string_lights(Rf + V(-15, 12, 3.5), Rf + V(15, 12, 3.5), n=26)
for k, (x, y) in enumerate(((-13, 10), (13, 10), (-13, -10), (13, -10), (-13, 0), (13, 0))): plant(Rf + V(x, y, 0.06), h=1.5, seed=k + 2)
for x in (-11, -9.5): box((1.0, 1.0, 0.75), Rf + V(x, -8, 0), WOOD, bevel=0.04, name="stool")
box((3.2, 1.0, 1.05), Rf + V(10.5, -8, 0), M("#2d3e8c", "paint"), bevel=0.05, name="bar")
for k, c in enumerate(("#ff7aa8", "#ffd86b", "#7affc0")): cyl(0.07, 0.2, Rf + V(9.6 + k * 0.6, -8, 1.05), M(c, emit=1.2), seg=12, name="drink")
cyl(2.2, 4.0, Rf + V(11, 7, 3.2), M("#8a6440", "planks"), seg=24, name="watertower")
for a in range(0, 360, 90): box((0.15, 0.15, 3.2), Rf + V(11 + 1.6 * math.cos(math.radians(a)), 7 + 1.6 * math.sin(math.radians(a)), 0), M("#3a3d44", "metal"), bevel=0, name="wtleg")
near = board(Rf + V(11, 4.7, 4.4), 3.8, 1.2, ["NEAR"], col="#0e1a33", ink=("#4f9bff",), emit=3.0, name="near")
show_at(near, l[15], None); pop_in(near, l[15])
team = board(Rf + V(-6.5, 11.6, 2.8), 6.2, 1.5, ["SAME TEAM"], col="#1769ff", ink=("#ffffff",), emit=1.6, name="team")
show_at(team, W(12, "team"), l[14]); pop_in(team, W(12, "team"))
together = board(Rf + V(-6.5, 11.6, 2.8), 6.6, 1.5, ["DO SOMETHING", "TOGETHER"], col="#ffd86b", ink=("#1f2a38", "#1f2a38"), emit=1.2, name="together")
show_at(together, W(14, "Do"), None); pop_in(together, W(14, "Do"))
# Sam and Theo dance centre-floor at x -1.2 / 1.2, y 1; the class around them in pairs (all BEHIND them: y >= 3.5,
# or far left/right), so no one steps between the camera (south, y < 0) and the hero pair.
sam = char("sam", Rf + V(-3, -9, Z), face=1, expr="worried")
sam.walk(l[1], W(1, "nobody"), Rf + V(-1.0, 0.6, Z), hz=1.5); sam.expr(W(1, "nobody"), "worried")
sam.gesture(W(1, "nobody"), l[2], "hold")
theo = char("theo", Rf + V(1.0, 0.6, Z), face=-1, expr="neutral")
theo.expr(W(2, "stranger"), "smug"); theo.gesture(W(2, "partner"), W(2, "stranger"), "wave")
coach = char("coach", Rf + V(0, 7.4, Z), face=1, expr="grin")
coach.say(W(2, "Everyone"), W(2, "Her")); coach.gesture(W(2, "Everyone"), W(2, "Her"), "raise")
coach.march(l[3], T.dur, phase=0.0, hz=2.0); liven([coach], l[4], T.dur, seed=9, talk=False)
# off-beat: different step rates; on "Same": one shared beat
sam.march(l[3], SYNC, phase=0.0, hz=1.6); theo.march(l[3], SYNC, phase=0.45, hz=2.3)
sam.expr(W(3, "feet"), "shocked"); theo.expr(W(3, "feet"), "worried"); sam.bounce(W(3, "feet"), W(3, "feet") + 0.4, 0.08, 6, 2)
sam.expr(W(3, "Awkward"), "sad"); theo.gesture(W(3, "Awkward"), l[4], "scratch")
sam.march(SYNC, l[6], phase=0.0, hz=2.0); theo.march(SYNC, l[6], phase=0.0, hz=2.0)
sam.bounce(SYNC, l[6], 0.06, 2.0, 0); theo.bounce(SYNC, l[6], 0.06, 2.0, 0)
sam.expr(CLICK, "happy"); theo.expr(CLICK, "happy"); sam.gesture(SYNC, l[5], "raise"); theo.gesture(SYNC, l[5], "raise")
sam.expr(W(5, "laughing"), "laugh"); theo.expr(W(5, "laughing"), "laugh"); sam.say(W(5, "laughing"), l[6]); theo.say(W(5, "laughing"), l[6])
theo.gesture(W(5, "friend"), l[6], "point")
sam.march(l[12], T.dur, phase=0.0, hz=2.0); theo.march(l[12], T.dur, phase=0.0, hz=2.0)
sam.expr(l[12], "grin"); theo.expr(l[12], "grin"); sam.gesture(W(12, "team"), l[13], "fist"); theo.gesture(W(12, "team"), l[13], "fist")
sam.gesture(W(14, "Do"), l[15], "wave"); theo.gesture(W(14, "Do"), l[15], "raise")
sam.expr(l[15], "happy"); theo.gesture(W(15, "NEAR"), T.dur, "point"); sam.gesture(W(15, "NEAR"), T.dur, "wave")
pairs = []
for k, (x, y) in enumerate(((-7, 4.0), (-3, 4.6), (3, 4.4), (7, 4.0), (-10, 1.5), (10, 1.5), (-9.5, -4.5), (9.5, -4.5))):
    a = char("crowd_%02d" % (2 * k + 1), Rf + V(x - 0.8, y, Z), face=1, expr="happy")
    b = char("crowd_%02d" % (2 * k + 2), Rf + V(x + 0.8, y, Z), face=-1, expr="happy")
    for p, ph in ((a, 0.0), (b, 0.0 if k % 3 else 0.5)):
        p.march(l[3], T.dur, phase=ph, hz=2.0); pairs.append(p)
    a.bounce(SYNC, T.dur, 0.05, 2.0, 0); b.bounce(SYNC, T.dur, 0.05, 2.0, 0)
liven(pairs, 0.0, T.dur, seed=3, talk=True)
toon_clouds(Rf, seed=7)
# ---------------- Tp: the tapping booth. Participant (crowd_15) and researcher (prof) face each other over a table;
# two pads light on every tap; a beat light above.
box((14, 12, 0.06), Tp + V(0, 0, 0), M("#c9c4bb", "stone", scale=1.4), bevel=0, name="tpfloor")
box((14, 0.4, 5), Tp + V(0, 5.2, 0), M("#2d3e8c", "paint", var=0.03), bevel=0, name="tpback")
for sx in (-7, 7): box((0.4, 12, 5), Tp + V(sx, 0, 0), M("#e9ecef", "paint", var=0.03), bevel=0, name="tpside")
box((14, 12, 0.3), Tp + V(0, 0, 5), M("#f4f4f4", "paint"), bevel=0, name="tpceil")
light("AREA", Tp + V(0, -1, 4.6), energy=2600, color=(1, 0.96, 0.9), radius=8, reach=20, name="tparea")
box((3.0, 1.2, 0.78), Tp + V(0, 1.2, 0), M("#8a6440", "wood"), bevel=0.03, name="tptable")
part = char("crowd_15", Tp + V(-1.9, 1.2, Z), face=1, expr="neutral")
prof = char("prof", Tp + V(1.9, 1.2, Z), face=-1, expr="neutral")
padL = box((0.5, 0.5, 0.04), Tp + V(-0.8, 1.2, 0.79), M("#3a3d44", "metal"), bevel=0.01, name="padL")
padR = box((0.5, 0.5, 0.04), Tp + V(0.8, 1.2, 0.79), M("#3a3d44", "metal"), bevel=0.01, name="padR")
GLOW_IN, GLOW_OFF = M("#7affc0", emit=5), M("#ff6a4a", emit=5)
beat = 0.5
t_sync0, t_sync1 = W(8, "perfect"), W(8, "more")
t_off0, t_off1 = W(8, "taps", 2), l[9]
for k in range(int((l[9] - l[7]) / beat)):
    t = l[7] + k * beat
    off = t >= t_off0
    g1 = box((0.5, 0.5, 0.05), Tp + V(-0.8, 1.2, 0.8), GLOW_OFF if off else GLOW_IN, bevel=0.01, name="glowL")
    show_at(g1, t, t + 0.14)
    t2 = t + (0.21 if off else 0.0)
    g2 = box((0.5, 0.5, 0.05), Tp + V(0.8, 1.2, 0.8), GLOW_OFF if off else GLOW_IN, bevel=0.01, name="glowR")
    show_at(g2, t2, t2 + 0.14)
for p, ph in ((part, 0.0), (prof, 0.0)):
    p.bounce(l[7], t_off0, 0.03, 2.0, 2)
part.bounce(t_off0, l[9], 0.03, 2.0, 2); prof.bounce(t_off0, l[9], 0.03, 2.7, 2)
part.gesture(W(7, "tapped"), l[9], "point"); prof.gesture(W(7, "tapped"), l[9], "point")
part.expr(t_sync0, "happy"); prof.expr(t_sync0, "happy"); part.expr(W(8, "liked"), "grin")
part.expr(t_off0, "worried"); prof.expr(t_off0, "neutral"); part.expr(W(8, "off"), "sad")
insync = board(Tp + V(0, 5.0, 2.7), 6.4, 1.5, ["IN SYNC", "= LIKED MORE"], col="#1f2a38", ink=("#7affc0", "#ffffff"), name="insync")
show_at(insync, W(8, "liked"), l[9]); pop_in(insync, W(8, "liked"))
study = board(Tp + V(0, 5.0, 2.7), 6.4, 1.5, ["TAPPING", "STUDY"], col="#1769ff", ink=("#ffffff", "#ffd86b"), name="study")
show_at(study, l[7], W(8, "liked"))
hour, minute = wall_clock(Tp + V(-4.8, 4.95, 3.4), r=0.6)
key_move(minute, l[7], l[9], rot=(0, 720, 0), kind="linear")
for x in (-5.5, 5.5): plant(Tp + V(x, 4.0, 0.06), h=1.5, seed=int(x + 9))
poster(Tp + V(5.0, 4.95, 2.6), w=1.4, h=1.9, col="#ff5e3a", text="RHYTHM", ink="#ffffff")
obs = crowd_fill(Tp + V(-4.6, 3.6, Z), ["crowd_16"], area=(1, 0.5), seed=4); liven(obs, l[7], l[9], seed=6)
# ---------------- Sf: sandstone quad: arcade along y 14, red roofs, a long path along x; groups walk -x (left)
box((120, 80, 0.04), Sf + V(0, 0, -0.02), M("#8fb052", "grass"), bevel=0, name="lawn")
box((90, 5, 0.05), Sf + V(0, 0, 0), M("#d8c08a", "sand"), bevel=0, name="path")
SAND = M("#d9b98a", "stone", scale=1.2)
box((70, 6, 7), Sf + V(0, 18, 0), SAND, bevel=0.05, name="hall")
box((71, 7, 0.8), Sf + V(0, 18, 7), M("#b5482e", "tiles"), bevel=0.05, name="hallroof")
for x in range(-33, 34, 4):
    box((0.9, 0.9, 4.5), Sf + V(x, 14.6, 0), SAND, bevel=0.03, name="pier")
    cyl(1.55, 0.6, Sf + V(x + 2, 14.6, 4.5), M("#3a3026"), axis="Y", origin="center", seg=20, name="archshade")
box((70, 1.0, 1.4), Sf + V(0, 14.6, 4.6), SAND, bevel=0.03, name="archtop")
board(Sf + V(0, 14.0, 6.2), 7.0, 1.2, ["STANFORD"], col="#8c1515", ink=("#ffffff",), name="stan")
for k in range(16):
    x = -45 + k * 6; tree(Sf + V(x, -9 - (k % 2) * 3, 0), kind="round", h=6 + k % 3, seed=k + 30)
for x in (-20, -6, 8, 22): tree(Sf + V(x, 9, 0), kind="pine", h=9, seed=int(x + 50))
nature(Sf + V(0, -6, 0), size=(80, 6), n=80, seed=8); nature(Sf + V(0, 8, 0), size=(80, 5), n=60, seed=9)
grpA = [char(nm, Sf + V(24 + k * 1.2, -0.8, Z), face=-1, expr="happy") for k, nm in enumerate(("crowd_01", "crowd_02", "crowd_03"))]
grpB = [char(nm, Sf + V(26 + k * 1.3, 1.0, Z), face=-1, expr="neutral") for k, nm in enumerate(("crowd_04", "crowd_05", "crowd_06"))]
for k, p in enumerate(grpA):                         # in step: same phase, same rate
    p.walk(l[9], l[10], Sf + V(-6 + k * 1.2, -0.8, Z), hz=1.6, phase=0.0); p.bounce(l[9], l[10], 0.05, 1.6, 2, steps=True)
for k, p in enumerate(grpB):                         # just walking: own rates
    p.walk(l[9], l[10], Sf + V(-4 + k * 1.6, 1.0, Z), hz=(1.2, 1.5, 1.35)[k], phase=(0.0, 0.33, 0.7)[k])
board(Sf + V(-14, 3.6, 2.6), 3.6, 1.1, ["IN STEP"], col="#1769ff", ink=("#ffffff",), name="instep")
board(Sf + V(-14, -3.6, 2.6), 3.6, 1.1, ["NORMAL"], col="#7f8c8d", ink=("#ffffff",), name="normal")
# money game: a table on the lawn; coins go into the shared pot
box((5, 1.6, 0.8), Sf + V(-10, 6.2, 0), M("#8a6440", "wood"), bevel=0.03, name="gametable")
pot = cyl(0.45, 0.5, Sf + V(-10, 6.2, 0.8), M("#d9ac3c", "gold"), seg=24, name="pot")
GOLD = M("#ffcf4a", "gold")
coins = []
for k in range(6):
    c = cyl(0.12, 0.04, Sf + V(-12.2 + (k % 3) * 0.3, 5.9 + (k // 3) * 0.3, 0.82), GOLD, seg=14, name="coin")
    key_move(c, W(10, "cooperated") + k * 0.12, W(10, "cooperated") + k * 0.12 + 0.35, to=Sf + V(-10, 6.2, 1.32 + 0.04 * k), kind="out")
for k in range(6):
    c = cyl(0.12, 0.04, Sf + V(-8.0 + (k % 3) * 0.3, 5.9 + (k // 3) * 0.3, 0.82), GOLD, seg=14, name="coin")
    key_move(c, l[11] + k * 0.12, l[11] + k * 0.12 + 0.35, to=Sf + V(-10, 6.2, 1.56 + 0.04 * k), kind="out")
coop = board(Sf + V(-10, 8.4, 2.4), 6.2, 1.5, ["IN STEP =", "MORE TEAMWORK"], col="#1f2a38", ink=("#ffd86b", "#ffffff"), name="coop")
show_at(coop, W(10, "cooperated"), None); pop_in(coop, W(10, "cooperated"))
cost = board(Sf + V(-10, 8.4, 4.1), 5.0, 1.1, ["EVEN AT A COST"], col="#c0392b", ink=("#ffffff",), name="cost")
show_at(cost, W(11, "cost"), None); pop_in(cost, W(11, "cost"))
players = []
for k, (x, f) in enumerate(((-12.6, 1), (-11.6, 1), (-8.4, -1), (-7.4, -1))):
    p = char(("crowd_01", "crowd_02", "crowd_03", "crowd_07")[k], Sf + V(x, 7.6, Z), face=f, expr="happy"); players.append(p)
    p.hide(0.0); p.show(l[10])
liven(players, l[10], l[12], seed=12, gestures=("point", "raise", "hips"))
# run club (line 13) jogs along the path on the quad
runners = [char(nm, Sf + V(30 + k * 1.4, 0.0, Z), face=-1, expr="grin") for k, nm in enumerate(("crowd_08", "crowd_09", "crowd_10", "crowd_11"))]
for k, p in enumerate(runners):
    p.hide(0.0); p.show(l[13]); p.walk(l[13], l[14], Sf + V(12 + k * 1.4, 0.0, Z), hz=2.8, phase=0.0)
toon_clouds(Sf, seed=10); skyline(Sf, n=12, dist=(180, 250), seed=11, color="#a6b0c8")

D, G, N, R_ = "story_day", "story_gold", "story_night", "story_room"
duo = P_(Rf, 0, 0.6, 1.3)
cams = [
 # 0 hook
 (0.0, W(0, "Move"), duo, dict(size="full", yaw=15, dist=5.2, height="chest"), "hook", G),
 (W(0, "Move"), W(0, "Literally"), P_(Rf, 0, 2, 1.0), dict(size="wide", yaw=-30, dist=16, height="high"), "arc", G),
 (W(0, "Literally"), l[1], duo, dict(size="full", yaw=80, dist=4.4, height="chest"), "push", G),
 # 1 Sam arrives
 (l[1], W(1, "salsa"), P_(Rf, 0, 0, 1.5), dict(size="wide", yaw=200, dist=26, height="high"), "crane", G),
 (W(1, "salsa"), W(1, "nobody"), sam, dict(size="full", yaw=40, dist=4.0), "follow", G),
 (W(1, "nobody"), l[2], sam, dict(size="mcu", yaw=20, dist=1.5, height="eye"), "push", G),
 # 2 pairs up, Theo
 (l[2], W(2, "partner"), coach, dict(size="medium", yaw=0, dist=2.8), "push", G),
 (W(2, "partner"), l[3], theo, dict(size="mcu", yaw=-25, dist=1.5, height="eye"), "push", G),
 # 3 off-beat
 (l[3], W(3, "step"), P_(Rf, -4.6, 9.07, 1.5), dict(size="cu", yaw=-20, dist=2.4, height="eye"), "push", G),
 (W(3, "step"), W(3, "Awkward"), duo, dict(size="full", yaw=-75, dist=4.2, height="chest"), "push", G),
 (W(3, "Awkward"), l[4], duo, dict(size="medium", yaw=-35, dist=2.8), "push", G),
 # 4 clicks: same step / beat / time
 (l[4], SYNC, sam, dict(size="cu", yaw=25, dist=1.1, height="eye"), "push", G),
 (SYNC, W(4, "beat"), duo, dict(size="full", yaw=100, dist=4.6, height="chest"), "track", G),
 (W(4, "beat"), W(4, "time"), P_(Rf, 0, 3, 1.2), dict(size="wide", yaw=15, dist=15, height="high"), "arc", G),
 (W(4, "time"), l[5], duo, dict(size="medium", yaw=60, dist=3.0), "orbit", G),
 # 5 laughing, old friend
 (l[5], W(5, "laughing"), P_(Rf, 0, 0, 1.0), dict(size="wide", yaw=-150, dist=24, height="high"), "crane", G),
 (W(5, "laughing"), W(5, "Theo"), duo, dict(size="mcu", yaw=-15, dist=2.0, height="eye"), "push", G),
 (W(5, "Theo"), l[6], theo, dict(size="cu", yaw=-35, dist=1.1, height="eye"), "push", G),
 # 6 real science
 (l[6], W(6, "science"), P_(Rf, -4.6, 9.07, 1.4), dict(size="medium", yaw=25, dist=4.0, height="eye"), "pull", G),
 (W(6, "science"), l[7], P_(Tp, 0, 1.2, 1.4), dict(size="wide", yaw=0, dist=8, height="eye"), "push", R_),
 # 7 tapping study
 (l[7], W(7, "fingers"), P_(Tp, 0, 5.0, 3.4), dict(size="medium", yaw=0, dist=6, height="eye"), "push", R_),
 (W(7, "fingers"), l[8], P_(Tp, 0, 1.2, 0.8), dict(size="cu", yaw=0, dist=1.8, height="high"), "push", R_),
 # 8 sync -> liked; off
 (l[8], W(8, "liked"), part, dict(size="mcu", yaw=30, dist=1.6, height="eye"), "push", R_),
 (W(8, "liked"), W(8, "taps", 2), P_(Tp, 0, 5.0, 3.4), dict(size="medium", yaw=-10, dist=6, height="eye"), "push", R_),
 (W(8, "taps", 2), l[9], P_(Tp, 0, 1.2, 0.8), dict(size="cu", yaw=40, dist=1.8, height="high"), "push", R_),
 # 9 Stanford walk
 (l[9], W(9, "small"), P_(Sf, 0, 14, 6.2), dict(size="wide", yaw=0, dist=22, height="eye"), "crane", D),
 (W(9, "small"), W(9, "step"), P_(Sf, 10, -0.8, 1.2), dict(size="full", yaw=-60, dist=6), "track", D),
 (W(9, "step"), l[10], grpA[1], dict(size="full", yaw=-25, dist=5.5, height="chest"), "followA", D),
 # 10 money game
 (l[10], W(10, "groups"), P_(Sf, -10, 6.2, 1.2), dict(size="medium", yaw=-20, dist=5.5, height="high"), "push", D),
 (W(10, "groups"), W(10, "cooperated"), P_(Sf, -10, 8.4, 3.0), dict(size="medium", yaw=10, dist=7, height="eye"), "push", D),
 (W(10, "cooperated"), l[11], P_(Sf, -10, 6.2, 1.1), dict(size="cu", yaw=-10, dist=2.4, height="high"), "push", D),
 # 11 even at a cost
 (l[11], l[12], P_(Sf, -10, 8.4, 4.4), dict(size="medium", yaw=20, dist=6, height="eye"), "push", D),
 # 12 same team
 (l[12], W(12, "team"), duo, dict(size="medium", yaw=-40, dist=3.0), "orbit", N),
 (W(12, "team"), l[13], P_(Rf, -6.5, 11.6, 3.4), dict(size="medium", yaw=15, dist=8, height="eye"), "push", N),
 # 13 concerts / run clubs / dance floors
 (l[13], W(13, "run"), P_(Rf, 0, 6, 1.4), dict(size="wide", yaw=0, dist=13, height="eye"), "push", N),
 (W(13, "run"), W(13, "dance"), P_(Sf, 16, 0, 1.2), dict(size="wide", yaw=-50, dist=10), "track", D),
 (W(13, "dance"), l[14], P_(Rf, 0, 2, 1.0), dict(size="wide", yaw=-20, dist=20, height="high"), "crane", N),
 # 14 do something together
 (l[14], W(14, "talk"), sam, dict(size="mcu", yaw=30, dist=1.6, height="eye"), "push", N),
 (W(14, "talk"), l[15], P_(Rf, -6.5, 11.6, 3.4), dict(size="medium", yaw=-15, dist=8, height="eye"), "push", N),
 # 15 NEAR
 (l[15], W(15, "NEAR"), duo, dict(size="full", yaw=-20, dist=4.2), "arc", N),
 (W(15, "NEAR"), T.dur + 0.15, P_(Rf, 11, 4.7, 4.6), dict(size="medium", yaw=-10, dist=8, height="eye"), "pull", N),
]
for i, (t0, t1, at, kw, mv, lk) in enumerate(cams):
    kw.setdefault("height", "high" if kw.get("size") == "wide" else "chest"); c = Cam(t0, t1, at, into="cut", look=lk, name="s%02d" % i, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.25)
    elif mv == "pull": c.pull(0.3)
    elif mv == "arc": c.arc(16)
    elif mv == "crane": c.crane(8)
    elif mv == "track": c.track(1.2)
    elif mv == "orbit": c.orbit(-16)
    elif mv == "follow": c.follow(sam)
    elif mv == "followA": c.follow(grpA[1])
ink_outlines()
