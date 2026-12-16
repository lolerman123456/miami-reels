# NEAR: The Shaky Bridge (Dutton & Aron 1974, Capilano Suspension Bridge: 450 ft long, 230 ft over rocks; about half
# of the men on the scary bridge called the interviewer vs about 1 in 8 on a low solid bridge upstream).
# Sets: the canyon suspension bridge, the low cedar bridge over a creek, a rooftop party at dusk.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Br, Sb, Rf = V(0, 0, 0), V(1000, 0, 0), V(0, 1000, 0)
Z = 0.06
l = [L(i)[0] for i in range(16)]
P_ = lambda o, x, y, z: o + V(x, y, z)
ROCK = M("#8a7660", "rock", scale=4)
PLANK = M("#8a6440", "planks")
ROPE = M("#c9a86a", "fabric")
# ---------------- Br: canyon (runs along x), bridge spans it along y at z 0, floor 70 m below
for sy in (-1, 1):
    box((700, 70, 75), Br + V(0, sy * 75, -75), ROCK, bevel=0, name="rim")
    box((700, 70, 0.3), Br + V(0, sy * 75, -0.25), M("#4f7a3a", "grass"), bevel=0, name="rimgrass")
box((700, 82, 0.5), Br + V(0, 0, -72), ROCK, bevel=0, name="floor")
for sx in (-1, 1): box((30, 120, 140), Br + V(sx * 330, 0, -72), ROCK, bevel=0, name="canyon_end")
for sx in (-1, 1):
    for k in range(40): tree(Br + V(sx * rnd(k + 300).uniform(318, 342), rnd(k + 400).uniform(-58, 58), 68), kind="pine", h=rnd(k).uniform(8, 14), seed=k + 500)
box((700, 10, 0.3), Br + V(0, 0, -71.4), M("#3f88b5", "water"), bevel=0, name="river")
for k in range(30):
    rr = rnd(k + 70); ball(rr.uniform(1.5, 4), Br + V(rr.uniform(-100, 100), rr.uniform(-30, 30), -71.5), ROCK, name="boulder")
box((1.7, 82, 0.12), Br + V(0, 0, -0.1), PLANK, bevel=0.01, name="deck")
for y in range(-40, 41, 1): box((1.8, 0.12, 0.05), Br + V(0, y, 0.02), M("#6b4a2c", "wood"), bevel=0, name="slat")
for sx in (-0.9, 0.9):
    for k in range(-20, 20):
        y0, y1 = k * 2, k * 2 + 2
        z0 = 1.15 + 5.0 * (abs(y0) / 41) ** 2; z1 = 1.15 + 5.0 * (abs(y1) / 41) ** 2
        seg = box((0.07, 2.05, 0.07), Br + V(sx, (y0 + y1) / 2, (z0 + z1) / 2), ROPE, bevel=0, name="cable")
        seg.rotation_euler = (math.atan2(z1 - z0, 2.0), 0, 0)
        box((0.05, 0.05, z0), Br + V(sx, y0, 0), ROPE, bevel=0, name="hanger")
    box((0.06, 82, 0.06), Br + V(sx, 0, 0.55), ROPE, bevel=0, name="rail")
for sy in (-1, 1):
    for sx in (-1.3, 1.3): box((0.5, 0.5, 7.0), Br + V(sx, sy * 41.5, 0), M("#5c4030", "wood"), bevel=0.04, name="tower")
    box((3.1, 0.5, 0.5), Br + V(0, sy * 41.5, 6.7), M("#5c4030", "wood"), bevel=0.04, name="towerbar")
rr = rnd(5)
for k in range(80):
    x = rr.uniform(-120, 120); y = rr.choice((-1, 1)) * rr.uniform(44, 100)
    if abs(x) < 6: continue
    tree(Br + V(x, y, 0), kind=rr.choice(("pine", "pine", "round")), h=rr.uniform(7, 15), seed=k)
mountains(Br, n=10, dist=(160, 230), h=(40, 80), seed=8); toon_clouds(Br, seed=9)
board(Br + V(0, -46.2, 2.4), 6.5, 1.3, ["CAPILANO SUSPENSION BRIDGE"], col="#1d6b3a", ink=("#ffffff",), name="cap")
box((0.2, 0.2, 1.8), Br + V(-2.8, -46.3, 0), M("#5c4030", "wood"), bevel=0, name="cpost"); box((0.2, 0.2, 1.8), Br + V(2.8, -46.3, 0), M("#5c4030", "wood"), bevel=0, name="cpost")
dims = board(Br + V(0, 4.0, 2.4), 3.8, 1.4, ["450 FT LONG", "230 FT DROP"], col="#1f2a38", ink=("#ffd86b", "#ff7a5a"), name="dims")
show_at(dims, l[1], l[2]); pop_in(dims, l[1])
guy = char("guy", Br + V(0, -40, Z), face=1, expr="worried")
guy.walk(0.0, l[3], Br + V(-0.1, -3.2, Z), hz=1.0)
guy.expr(l[2], "shocked"); guy.gag(l[2], W(2, "Your", 2), "sweat"); guy.bounce(l[2], l[3], 0.03, 7)
guy.expr(l[3], "worried"); guy.expr(W(3, "stops"), "happy"); guy.gesture(W(4, "survey"), W(4, "tears"), "hold")
guy.expr(W(5, "number"), "grin"); guy.gag(W(5, "number"), l[6], "heart")
guy.gesture(W(5, "Call"), l[6], "point")
guy.expr(l[11], "shocked"); guy.gag(W(11, "heartbeat"), W(11, "Sweaty"), "heart"); guy.gag(W(11, "Sweaty"), l[12], "sweat")
guy.expr(l[12], "happy"); guy.gag(W(12, "attraction"), l[13], "heart")
ana = char("ana", Br + V(0.1, -1.4, Z), face=-1, expr="happy")
ana.gesture(W(3, "stops"), l[4], "wave"); ana.say(l[4], l[6]); ana.gesture(W(4, "survey"), W(4, "tears"), "hold")
ana.gesture(W(4, "tears"), l[5], "reach"); ana.gesture(W(5, "number"), l[6], "point"); ana.expr(W(5, "Call"), "smug")
clip = board(Br + V(0.55, -1.42, 1.0), 0.42, 0.55, ["SURVEY"], col="#f4f4f0", ink=("#1f2a38",), size=0.09, emit=0.2, name="clip")
note = board(Br + V(-0.05, -2.8, 1.25), 0.8, 0.4, ["ANA", "555-0174"], col="#fff6c8", ink=("#c0392b", "#1f2a38"), emit=0.3, name="note")
show_at(note, W(5, "number"), l[7]); pop_in(note, W(5, "number"))
walkers = crowd_fill(Br + V(0, 18, Z), ["crowd_%02d" % i for i in range(1, 6)], area=(0.6, 20), seed=3)
tour = crowd_fill(Br + V(-6, -52, 0.06), ["crowd_%02d" % i for i in range(6, 12)], area=(10, 3), seed=5)
liven(walkers + tour, 0, T.dur, seed=4)
scary = board(Br + V(0, 6.0, 2.6), 4.4, 1.6, ["SCARY BRIDGE", "1 IN 2 CALLED"], col="#c0392b", ink=("#ffffff", "#ffd86b"), name="scary")
show_at(scary, l[10], l[11]); pop_in(scary, l[10])
# ---------------- Sb: low cedar bridge over a creek, meadow
for sy in (-1, 1):
    box((120, 60, 3), Sb + V(0, sy * 36, -3), M("#5f8f3e", "grass"), bevel=0, name="bank")
box((120, 20, 0.4), Sb + V(0, 0, -3.2), M("#7a6a50", "dirt"), bevel=0, name="bed")
box((120, 7, 0.3), Sb + V(0, 0, -2.9), M("#3f88b5", "water"), bevel=0, name="creek")
box((2.8, 18, 0.5), Sb + V(0, 0, -0.45), M("#7a5634", "planks"), bevel=0.03, name="cedar")
for sx in (-1.35, 1.35):
    box((0.2, 18, 0.2), Sb + V(sx, 0, 1.0), M("#6b4a2c", "wood"), bevel=0.02, name="crail")
    for y in range(-8, 9, 2): box((0.18, 0.18, 1.05), Sb + V(sx, y, 0), M("#6b4a2c", "wood"), bevel=0.02, name="cpost")
for y in (-4, 4): box((0.5, 0.5, 3.4), Sb + V(0, y, -3.2), M("#6b4a2c", "wood"), bevel=0.03, name="pier")
rr = rnd(15)
for k in range(50):
    x = rr.uniform(-60, 60); y = rr.choice((-1, 1)) * rr.uniform(10, 50)
    if abs(x) < 5 and abs(y) < 16: continue
    tree(Sb + V(x, y, 0), kind=rr.choice(("round", "pine")), h=rr.uniform(6, 12), seed=k + 40)
nature(Sb + V(-8, -14, 0), size=(12, 6), n=70, seed=3); nature(Sb + V(8, 14, 0), size=(12, 6), n=70, seed=5)
mountains(Sb, n=9, dist=(150, 220), h=(30, 60), seed=17); toon_clouds(Sb, seed=18)
guy2 = char("crowd_12", Sb + V(0.1, -3.0, Z), face=1, expr="neutral")
ana2 = char("ana", Sb + V(0.1, -1.2, Z), face=-1, expr="happy")
ana2.say(l[8], l[9]); ana2.gesture(W(8, "survey"), W(8, "phone"), "hold"); ana2.gesture(W(8, "phone"), l[9], "point")
guy2.expr(l[9], "neutral"); guy2.gesture(W(9, "eight"), l[10], "shrug")
dut = char("dutton", Sb + V(-2.6, -12.5, Z), face=1, expr="smug")
aro = char("aron", Sb + V(-0.9, -12.9, Z), face=-1, expr="happy")
dut.say(l[7], l[8]); dut.gesture(W(7, "Dutton"), W(7, "Aron"), "point"); aro.gesture(W(7, "Aron"), W(7, "low"), "wave")
dut.gesture(l[13], W(13, "arousal"), "raise"); dut.say(l[13], l[14]); aro.expr(l[13], "grin"); aro.gesture(W(13, "arousal"), l[14], "point")
calm = board(Sb + V(0, -17.0, 2.4), 4.6, 1.6, ["SOLID BRIDGE", "1 IN 8 CALLED"], col="#1d6b3a", ink=("#ffffff", "#ffd86b"), name="calm")
show_at(calm, l[9], l[13]); pop_in(calm, l[9])
mis = board(Sb + V(-1.8, -14.6, 2.8), 6.2, 1.4, ["MISATTRIBUTION", "OF AROUSAL"], col="#1f2a38", ink=("#ffd86b", "#ffffff"), name="mis")
show_at(mis, l[13], None); pop_in(mis, l[13])
picnic = crowd_fill(Sb + V(9, -16, Z), ["crowd_%02d" % i for i in range(1, 7)], area=(6, 3), seed=11)
liven(picnic + [aro], l[6], l[15], seed=6)
# ---------------- Rf: rooftop party at dusk
box((24, 18, 0.3), Rf + V(0, 0, -0.25), M("#9aa0a8", "stone", scale=1.2), bevel=0, name="roof")
box((24, 0.15, 1.1), Rf + V(0, -9, 0), M("#cfd6de", "glass"), bevel=0, name="glassrail")
for sx in (-1, 1): box((0.15, 18, 1.1), Rf + V(sx * 12, 0, 0), M("#cfd6de", "glass"), bevel=0, name="glassrail")
for k in range(5): string_lights(Rf + V(-11, -7 + k * 3.5, 3.6), Rf + V(11, -7 + k * 3.5, 3.6), n=22)
box((5, 1.2, 1.1), Rf + V(-6, 6.5, 0), M("#2b2d33", "wood"), bevel=0.05, name="bar")
for k in range(6): plant(Rf + V(-11 + k * 4.4, 8.3, 0), h=1.4, seed=k)
for k in range(14):
    rr = rnd(k + 90); glass_tower(Rf + V(rr.uniform(-90, 90), rr.uniform(40, 120), -60), w=rr.uniform(12, 20), d=12, h=rr.uniform(70, 140), seed=k)
skyline(Rf, n=24, dist=(150, 230), seed=44, color="#8f7aa8"); toon_clouds(Rf, seed=45)
party = crowd_fill(Rf + V(2, 3, Z), ["crowd_%02d" % i for i in range(1, 13)], area=(16, 5), seed=21)
liven(party, l[14], T.dur, seed=12)
for k, p in enumerate(party): p.bounce(l[14], T.dur, 0.06, 2.0 + (k % 3) * 0.2)
guy3 = char("guy", Rf + V(-1.0, -4.5, Z), face=1, expr="grin")
ana3 = char("ana", Rf + V(0.8, -4.3, Z), face=-1, expr="laugh")
guy3.gesture(W(14, "party"), W(14, "roller"), "raise"); ana3.gesture(W(14, "party"), W(14, "roller"), "wave")
guy3.say(l[15], T.dur); guy3.gesture(W(15, "NEAR"), T.dur, "point"); ana3.gag(W(15, "NEAR"), T.dur, "heart")
coffee = board(Sb + V(16, -10.0, 2.2), 3.6, 1.4, ["QUIET COFFEE DATE?", "SKIP IT"], col="#6d4c2f", ink=("#ffffff", "#ffd86b"), name="coffee")
show_at(coffee, l[14], None); pop_in(coffee, l[14])
cafe = char("crowd_13", Sb + V(15, -8.6, Z), face=1, expr="sleep"); cafe2 = char("crowd_14", Sb + V(17, -8.6, Z), face=-1, expr="sleep")
D, G, N = "story_day", "story_gold", "story_late"
cams = [
 (0.0, W(0, "1974"), guy, dict(size="full", yaw=0, dist=4.2), "hook", D),
 (W(0, "1974"), W(0, "sways"), P_(Br, 0, -20, -10), dict(size="wide", yaw=95, dist=48), "arc", D),
 (W(0, "sways"), l[1], guy, dict(size="medium", yaw=-40, dist=2.6), "shake", D),
 (l[1], W(1, "two"), P_(Br, 0, 0, 1.5), dict(size="wide", yaw=180, dist=34, height="high"), "pull", D),
 (W(1, "two"), l[2], P_(Br, 0, -3, -30), dict(size="wide", yaw=120, dist=70, height="high"), "crane", D),
 (l[2], W(2, "Your", 2), guy, dict(size="mcu", yaw=20, dist=1.8), "shake", D),
 (W(2, "Your", 2), l[3], P_(Br, 0, -12, -2), dict(size="wide", yaw=90, dist=16), "push", D),
 (l[3], W(3, "stops"), ana, dict(size="medium", yaw=-178, dist=3.0), "push", D),
 (W(3, "stops"), l[4], guy, dict(size="mcu", yaw=-8, dist=2.0), "push", D),
 (l[4], W(4, "tears"), P_(Br, 0.3, -1.4, 1.1), dict(size="mcu", yaw=-60, dist=1.6), "push", D),
 (W(4, "tears"), l[5], P_(Br, 0, -2.3, 1.2), dict(size="full", yaw=90, dist=4.0), "arc", D),
 (l[5], W(5, "Call"), P_(Br, -0.05, -2.8, 1.35), dict(size="mcu", yaw=-15, dist=1.4), "push", D),
 (W(5, "Call"), l[6], ana, dict(size="mcu", yaw=-160, dist=1.9), "push", D),
 (l[6], W(6, "experiment"), guy, dict(size="medium", yaw=12, dist=2.8), "pull", D),
 (W(6, "experiment"), l[7], P_(Br, 0, -2, 0), dict(size="wide", yaw=-100, dist=60, height="high"), "crane", D),
 (l[7], W(7, "low"), dut, dict(size="medium", yaw=-20, dist=3.2), "push", D),
 (W(7, "low"), l[8], P_(Sb, 0, -2, 0.5), dict(size="wide", yaw=-60, dist=18, height="high"), "arc", D),
 (l[8], W(8, "survey"), ana2, dict(size="mcu", yaw=-150, dist=2.0), "push", D),
 (W(8, "survey"), l[9], P_(Sb, 0.1, -2.1, 1.2), dict(size="full", yaw=180, dist=4.2), "push", D),
 (l[9], W(9, "eight"), guy2, dict(size="mcu", yaw=-30, dist=2.0), "push", D),
 (W(9, "eight"), l[10], P_(Sb, 0, -17.0, 2.4), dict(size="medium", yaw=0, dist=7), "push", D),
 (l[10], W(10, "half"), P_(Br, 0, 6.0, 2.6), dict(size="medium", yaw=0, dist=6.5), "push", D),
 (W(10, "half"), l[11], P_(Br, 0, -2.2, 1.0), dict(size="full", yaw=-90, dist=4.5), "arc", D),
 (l[11], W(11, "heartbeat"), guy, dict(size="cu", yaw=10, dist=1.3), "shake", D),
 (W(11, "heartbeat"), W(11, "Sweaty"), guy, dict(size="medium", yaw=-15, dist=2.6), "push", D),
 (W(11, "Sweaty"), l[12], guy, dict(size="medium", yaw=0, dist=2.4), "push", D),
 (l[12], W(12, "attraction"), ana, dict(size="mcu", yaw=-140, dist=1.9), "push", D),
 (W(12, "attraction"), l[13], guy, dict(size="mcu", yaw=30, dist=1.8), "push", D),
 (l[13], W(13, "arousal"), P_(Sb, -1.8, -14.6, 2.6), dict(size="medium", yaw=0, dist=7.5), "push", D),
 (W(13, "arousal"), l[14], dut, dict(size="mcu", yaw=25, dist=2.0), "push", D),
 (l[14], W(14, "heart"), P_(Sb, 16, -9.5, 1.6), dict(size="medium", yaw=-10, dist=6), "push", D),
 (W(14, "heart"), W(14, "party"), P_(Rf, 0, 2, 1.2), dict(size="wide", yaw=0, dist=17, height="high"), "crane", N),
 (W(14, "party"), W(14, "roller"), guy3, dict(size="medium", yaw=-25, dist=2.8), "push", N),
 (W(14, "roller"), l[15], P_(Rf, 2, 3, 1.4), dict(size="medium", yaw=40, dist=8), "arc", N),
 (l[15], W(15, "NEAR"), ana3, dict(size="mcu", yaw=-35, dist=2.0), "push", N),
 (W(15, "NEAR"), T.dur + 0.15, P_(Rf, -0.1, -4.4, 1.2), dict(size="full", yaw=-15, dist=4.6), "orbit", N),
]
for i, (t0, t1, at, kw, mv, lk) in enumerate(cams):
    kw.setdefault("height", "chest"); c = Cam(t0, t1, at, into="cut", look=lk, name="s%02d" % i, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.2)
    elif mv == "pull": c.pull(0.3)
    elif mv == "arc": c.arc(14)
    elif mv == "crane": c.crane(8)
    elif mv == "orbit": c.orbit(-14)
    elif mv == "shake": c.push(0.15).shake(t0 + 0.3)
ink_outlines()
