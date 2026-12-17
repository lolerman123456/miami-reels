# NEAR: The Coffee Spill (the Pratfall Effect: Aronson, Willerman & Floyd 1966 — students heard taped quiz contestants;
# the 92 % genius who spilled coffee was liked MORE, the 30 % average one LESS). First video in the Rick's Clips look
# (owner Dec 17): chars_ricks cast, real CC0 textures, unlit white figures, long travelling takes joined by ~8-frame
# dissolves (their 93 %), <= 2 hard cuts on word onsets, 15 shots, bright frames, glowing practical lights.
from studio import *
from modern import *
from modern_look import *
ricks_look()
St, Cl, Mu, Pa = V(0, 0, 0), V(1000, 0, 0), V(0, 1000, 0), V(1000, 1000, 0)
Z = 0.0
SZ = 0.62          # stage top
l = [L(i)[0] for i in range(15)]
P_ = lambda o, x, y, z: o + V(x, y, z)
GLOW = lambda c, e=6: M(c, emit=e)
WOOD = M("#9a6a3e", "planks"); WOODD = M("#6b4526", "wood")

# =============== St: the quiz show stage (a TV studio of the 60s: velvet curtains, marquee bulbs, scoreboard)
box((40, 30, 0.05), St + V(0, 4, -0.02), M("#5a4a7a", "paint"), bevel=0, name="studio_floor")
box((16, 7, SZ), St + V(0, 4, 0), M("#8a5a34", "planks"), bevel=0.03, name="stage")
box((16.2, 0.25, 0.12), St + V(0, 0.45, SZ), M("#e5c158", metal=0.8), bevel=0.02, name="stage_lip")
for x in range(-7, 8, 2): ball(0.09, St + V(x, 0.38, 0.32), GLOW("#ffd98a", 8), name="footlight")
# back wall + red velvet curtains + a marquee sign
box((18, 0.4, 7.5), St + V(0, 8.2, 0), M("#2a1f3d", "fabric"), bevel=0, name="backwall")
for sx in (-1, 1):
    curtain(St + V(sx * 6.4, 7.6, SZ), w=3.6, h=6.6, color="#b3122e", folds=9, trim="#e5c158")
curtain(St + V(0, 7.9, SZ), w=9.0, h=6.6, color="#3a1f6b", folds=12, trim="#e5c158")
sign = board(St + V(0, 7.4, 4.6), 7.6, 1.4, ["COLLEGE QUIZ BOWL"], col="#1c2c6e", ink=("#ffe9a8",), emit=2.2, name="marquee")
for k in range(26):
    x = -3.9 + k * 0.312
    for z in (4.5, 6.1): ball(0.07, St + V(x, 7.25, z), GLOW("#fff1c0", 9), name="bulb")
for k in range(6):
    for x in (-3.95, 3.95): ball(0.07, St + V(x, 7.25, 4.55 + k * 0.3), GLOW("#fff1c0", 9), name="bulb")
score = board(St + V(0, 7.35, 2.6), 3.2, 1.3, ["SCORE"], col="#0e1426", ink=("#7ee0ff",), emit=2.0, name="scoreboard")
s92 = board(St + V(0, 7.2, 2.62), 2.6, 1.0, ["92%"], col="#0e1426", ink=("#7dff9a",), emit=4.0, name="s92")
s30 = board(St + V(0, 7.15, 2.62), 2.6, 1.0, ["30%"], col="#0e1426", ink=("#ff7a5a",), emit=4.0, name="s30")
show_at(s92, W(2, "ninety"), l[6]); pop_in(s92, W(2, "ninety"))
show_at(s30, W(6, "thirty"), l[9]); pop_in(s30, W(6, "thirty"))
show_at(score, 0, None)
# podiums: the contestant (left) and the host (right)
def podium(at, col, label):
    parts = [box((1.25, 0.75, 1.05), at, M(col, "paint"), bevel=0.05, name="podium"),
             box((1.4, 0.9, 0.08), at + V(0, 0, 1.05), M("#e5c158", metal=0.7), bevel=0.02, name="podium_top"),
             box((1.0, 0.04, 0.3), at + V(0, -0.39, 0.62), GLOW("#ffffff", 0.6), bevel=0.01, name="nameplate")]
    parts.append(text3d(label, at + V(0, -0.42, 0.77), size=0.12, mat=M("#1c2c6e", emit=0.3)))
    return parts
podium(St + V(-1.7, 3.0, SZ), "#2f6fd6", "CONTESTANT"); podium(St + V(2.3, 3.0, SZ), "#8e44ad", "HOST")
buzz = cyl(0.11, 0.06, St + V(-1.45, 2.85, SZ + 1.13), GLOW("#ff3b30", 2), name="buzzer")
# the coffee cups (one per spill), on the contestant podium; each falls on its spill word
def cup(at):
    return group([cyl(0.08, 0.14, at, M("#f7f5ef", "paint"), seg=24, name="cup"),
                  cyl(0.065, 0.02, at + V(0, 0, 0.125), M("#4a2a14", "paint"), seg=24, name="coffee"),
                  cyl(0.13, 0.015, at + V(0, 0, -0.01), M("#f7f5ef", "paint"), seg=24, name="saucer")], "cupg", at=at)
CUP = St + V(-2.05, 2.85, SZ + 1.13)
spills = [(W(0, "knocks"), 0.0, l[1]), (W(3, "crash"), l[3] - 0.1, l[4]), (W(7, "crash"), l[7] - 0.2, l[8])]
for k, (t, ton, toff) in enumerate(spills):
    c = cup(CUP); show_at(c, ton, toff)
    key_move(c, t, t + 0.35, to=CUP + V(-0.35, -0.5, -0.9), rot=(math.radians(100), 0, math.radians(30)), kind="in")
    for j in range(9):
        rj = rnd(k * 31 + j); d_ = ball(rj.uniform(0.03, 0.07), CUP + V(-0.3, -0.45, -0.85), M("#5a3218", "paint"), name="drop")
        show_at(d_, t + 0.3, t + 0.95); key_move(d_, t + 0.3, t + 0.9, to=St + V(-2.4 + rj.uniform(-0.6, 0.6), 2.3 + rj.uniform(-0.5, 0.3), SZ + 0.03), kind="out")
    pud = cyl(0.42, 0.012, St + V(-2.4, 2.35, SZ + 0.01), M("#4a2a14", "paint"), seg=32, name="puddle"); show_at(pud, t + 0.35, toff); pop_in(pud, t + 0.35)
# stage lights: hanging cans with real spots + glowing lenses (the glow catches these)
for k, x in enumerate((-6, -3, 0, 3, 6)):
    cyl(0.22, 0.4, St + V(x, 1.5, 6.6), M("#1b1b22", metal=0.6), axis="X", origin="center", name="can")
    ball(0.17, St + V(x, 1.3, 6.45), GLOW("#fff3d6", 14), name="lens")
    light("SPOT", St + V(x, 1.2, 6.4), energy=1500, color=(1.0, 0.93, 0.8), radius=0.25, reach=30, rot=(-25, 0, 0))
light("AREA", St + V(0, -6, 6), energy=5200, color=(1.0, 0.9, 0.85), radius=8, reach=40, rot=(-60, 0, 0))
light("POINT", St + V(-6, 5, 5), energy=1500, color=(0.6, 0.4, 1.0), radius=1, reach=30)
light("POINT", St + V(6, 5, 5), energy=1500, color=(1.0, 0.35, 0.6), radius=1, reach=30)
for k in range(3): light_shaft(St + V(-3 + k * 3, 1.3, 6.4), St + V(-3 + k * 3 + 0.3, 3.2, SZ), w=0.4, w2=1.6, strength=0.25)
# audience seats beside the stage (never between the camera and the stage)
for sx in (-1, 1):
    for r_ in range(3):
        for k in range(5):
            box((0.6, 0.6, 0.45), St + V(sx * (9.3 + r_ * 1.0), -1.2 + k * 1.0, 0), M("#9b1c26", "fabric"), bevel=0.06, name="seat")
aud = crowd_fill(St + V(-10.3, 0.8, 0.0), ["crowd_%02d" % i for i in range(1, 7)], area=(2.2, 4.4), seed=3)
aud2 = crowd_fill(St + V(10.3, 0.8, 0.0), ["crowd_%02d" % i for i in range(7, 13)], area=(2.2, 4.4), seed=4)
liven(aud + aud2, 0, T.dur, seed=2)
for p in aud + aud2:
    p.expr(W(3, "crash") + 0.3, "shocked"); p.expr(W(4, "rate"), "happy")
    p.expr(W(7, "crash") + 0.3, "shocked"); p.expr(l[8], "angry")
gen = char("genius", St + V(-1.7, 2.45, SZ), face=1, expr="smug")
gen.say(l[2], W(2, "ninety")); gen.gesture(W(2, "question"), W(2, "He"), "raise"); gen.expr(W(2, "ninety"), "grin")
gen.gesture(W(2, "ninety"), l[3], "fist")
gen.expr(W(0, "knocks"), "shocked"); gen.gesture(W(0, "knocks"), W(0, "people"), "reach"); gen.expr(W(0, "like"), "grin")
gen.expr(W(3, "crash"), "shocked"); gen.gesture(W(3, "crash"), W(3, "He's"), "reach"); gen.gag(W(3, "clatter"), W(3, "apologizing"), "sweat")
gen.expr(W(3, "apologizing"), "worried"); gen.say(W(3, "apologizing"), l[4]); gen.gesture(W(3, "apologizing"), l[4], "cover")
gen.hide(l[6] - 0.3); gen.show(l[0])
gen.vis = [(0.0, True), (l[6] - 0.3, False)]
avg = char("average", St + V(-1.7, 2.45, SZ), face=1, expr="worried")
avg.vis = [(0.0, False), (l[6] - 0.3, True), (l[9], False)]
avg.say(W(6, "This"), W(6, "right")); avg.gesture(W(6, "thirty"), l[7], "shrug"); avg.expr(W(6, "thirty"), "sad")
avg.expr(W(7, "crash"), "shocked"); avg.gesture(W(7, "crash"), W(7, "apology"), "reach"); avg.gag(W(7, "coffee"), l[8], "sweat")
avg.expr(W(7, "apology"), "worried"); avg.gesture(W(7, "apology"), l[8], "cover")
host = char("host", St + V(2.3, 2.45, SZ), face=-1, expr="happy")
host.say(l[2], W(2, "He")); host.gesture(l[2], W(2, "He"), "point"); host.expr(W(2, "ninety"), "grin"); host.gesture(W(2, "ninety"), l[3], "raise")
host.expr(W(3, "crash"), "shocked"); host.gesture(W(3, "clatter"), l[4], "facepalm")
host.say(l[6], W(6, "This")); host.gesture(l[6], W(6, "thirty"), "point"); host.expr(W(6, "thirty"), "smug"); host.gesture(W(6, "thirty"), l[7], "hips")
host.expr(W(7, "crash"), "angry"); host.gesture(W(7, "crash"), l[8], "facepalm")

# =============== Cl: the 1960s psychology classroom with the tape recorder
box((16, 14, 0.05), Cl + V(0, 2, -0.02), M("#9a6a3e", "planks", scale=1.0), bevel=0, name="clfloor")
plaster(Cl + V(-8, 8.5, 0), Cl + V(8, 8.5, 0), h=4.6, color="#e8dcc4")
plaster(Cl + V(-8, -5, 0), Cl + V(-8, 8.5, 0), h=4.6, color="#e8dcc4")
plaster(Cl + V(8, -5, 0), Cl + V(8, 8.5, 0), h=4.6, color="#e8dcc4")
panelling(Cl + V(-8, 8.3, 0), Cl + V(8, 8.3, 0), h=1.1, color="#6b4526")
panelling(Cl + V(-7.8, -5, 0), Cl + V(-7.8, 8.4, 0), h=1.1, color="#6b4526")
beam_ceiling(Cl + V(0, 1.8, 0), size=(16, 14), z=4.6, color="#8a5a34", plaster_col="#efe6d2")
box((7.2, 0.12, 2.4), Cl + V(0, 8.25, 1.2), M("#2f4a3a", "paint"), bevel=0.02, name="chalkboard")
box((7.5, 0.18, 0.1), Cl + V(0, 8.2, 1.15), M("#6b4526", "wood"), bevel=0.01, name="chalk_tray")
board(Cl + V(0, 8.15, 2.85), 5.0, 0.7, ["PSYCHOLOGY 101"], col="#2f4a3a", ink=("#f4f1e4",), emit=0.6, name="cb_title")
effect = board(Cl + V(0, 8.12, 1.55), 6.2, 1.0, ["THE PRATFALL EFFECT"], col="#2f4a3a", ink=("#ffe08a",), emit=1.2, name="cb_effect")
show_at(effect, W(12, "pratfall") - 0.3, None); pop_in(effect, W(12, "pratfall") - 0.3)
for k in range(3):
    arch_window(Cl + V(7.9, -2.5 + k * 3.4, 1.0), w=1.4, h=2.6, rot=90, glow=6.0)
    light_shaft(Cl + V(7.8, -2.5 + k * 3.4, 2.6), Cl + V(2.5, -2.0 + k * 3.4, 0.0), w=1.2, w2=2.2, strength=0.3)
light("AREA", Cl + V(10, 0, 3.5), energy=5000, color=(1.0, 0.9, 0.75), radius=6, reach=30, rot=(0, -80, 0))
light("AREA", Cl + V(0, -2, 4.4), energy=3000, color=(1.0, 0.95, 0.88), radius=8, reach=30, rot=(0, 0, 0))
for x in (-4, 0, 4):
    cyl(0.04, 0.9, Cl + V(x, 3, 3.7), M("#2a2a2a", metal=0.6), name="cord")
    ball(0.32, Cl + V(x, 3, 3.55), GLOW("#fff0c8", 7), name="globe_lamp")
    light("POINT", Cl + V(x, 3, 3.3), energy=260, color=(1.0, 0.85, 0.6), radius=0.3, reach=12)
# teacher table + the reel-to-reel tape recorder (hero prop), reels spin the whole video
box((2.6, 1.0, 0.8), Cl + V(0, 6.2, 0), WOODD, bevel=0.04, name="teacher_table")
rec = box((0.9, 0.5, 0.32), Cl + V(-0.4, 6.1, 0.8), M("#c9c2b2", "paint"), bevel=0.03, name="recorder")
for x in (-0.62, -0.18):
    r_ = group([cyl(0.17, 0.03, Cl + V(x, 6.0, 1.13), M("#4a4a52", metal=0.5), seg=32, name="reel"),
                cyl(0.12, 0.035, Cl + V(x, 6.0, 1.13), M("#3a2414", "paint"), seg=32, name="tape"),
                box((0.3, 0.03, 0.03), Cl + V(x, 6.0, 1.165), M("#e8e8e8"), bevel=0, name="spoke")], "reelg", at=Cl + V(x, 6.0, 1.13))
    key_move(r_, 0.0, T.dur, rot=(0, 0, math.radians(-360 * T.dur * 0.6)), kind="linear")
box((0.2, 0.02, 0.07), Cl + V(-0.4, 5.84, 0.98), GLOW("#7dff9a", 3), bevel=0, name="vu")
papers(Cl + V(0.6, 6.2, 0.81), n=8, seed=3); desk_set(Cl + V(0.9, 6.0, 0.8), seed=4)
bookcase(Cl + V(-6.6, 8.1, 0), w=2.0, h=2.6, seed=6); bookcase(Cl + V(-7.6, 4.5, 0), w=2.0, h=2.6, rot=90, seed=7)
plant(Cl + V(6.8, 7.6, 0), h=1.6, seed=3); plant(Cl + V(-7.2, -3.8, 0), h=1.3, seed=5)
wall_clock(Cl + V(4.6, 8.3, 3.3), r=0.45)
# student desks: 3 rows x 4, a student behind each desk (desks hide the legs, like a real class photo)
names = ["girl"] + ["crowd_%02d" % i for i in range(1, 12)]
studs = []
for r_ in range(3):
    for k in range(4):
        x = -4.2 + k * 2.8; y = 2.6 - r_ * 2.4
        box((1.3, 0.7, 0.76), Cl + V(x, y + 0.45, 0), WOODD, bevel=0.03, name="desk")
        box((1.36, 0.76, 0.05), Cl + V(x, y + 0.45, 0.76), M("#b07a45", "wood"), bevel=0.01, name="desktop")
        n_ = names[r_ * 4 + k]
        p = char(n_, Cl + V(x, y + 0.95, 0.0), face=1 if k < 2 else -1, expr="neutral")
        studs.append(p)
liven(studs[1:], 0, T.dur, seed=7, every=(1.4, 2.6))
girl = studs[0]
cards = []
for i, p in enumerate(studs):
    g = p._pos(0)[0]
    c5 = board(V(g.x + 0.32, g.y - 0.32, 1.55), 0.55, 0.42, ["9/10"], col="#f7f5ef", ink=("#2e9a6a",), emit=0.5, name="card")
    show_at(c5, W(4, "rate"), l[5]); pop_in(c5, W(4, "rate") + 0.06 * i)
    c2 = board(V(g.x + 0.32, g.y - 0.34, 1.55), 0.55, 0.42, ["3/10"], col="#f7f5ef", ink=("#c0392b",), emit=0.5, name="card")
    show_at(c2, W(8, "less") - 0.4, l[9]); pop_in(c2, W(8, "less") - 0.4 + 0.05 * i)
    p.expr(W(1, "listening"), "happy"); p.expr(W(3, "crash"), "shocked")
    p.expr(W(4, "rate"), "grin"); p.expr(W(7, "crash"), "shocked"); p.expr(W(8, "less"), "angry")
girl.expr(l[5], "worried"); girl.gag(W(5, "Why"), l[6], "question"); girl.gesture(W(5, "Why"), l[6], "scratch")
prof = char("prof", Cl + V(1.6, 5.4, 0.0), face=-1, expr="smug")
prof.gesture(W(1, "tape"), W(1, "room"), "point"); prof.say(W(1, "tape"), W(1, "listening"))
prof.gesture(W(4, "students"), W(4, "somehow"), "raise"); prof.expr(W(4, "beats"), "grin")
prof.gesture(W(6, "researchers"), W(6, "average"), "point")
prof.say(l[12], l[13]); prof.gesture(l[12], W(12, "pratfall"), "raise"); prof.gesture(W(12, "pratfall"), l[13], "point"); prof.expr(W(12, "pratfall"), "grin")
# "WITH SPILL / NO SPILL" result boards on the chalkboard
r1 = board(Cl + V(-2.0, 8.1, 1.4), 3.0, 0.9, ["SPILL: LIKED MORE"], col="#2e9a6a", ink=("#ffffff",), emit=1.2, name="r1")
r2 = board(Cl + V(2.0, 8.1, 1.4), 3.0, 0.9, ["NO SPILL"], col="#5c6b7a", ink=("#ffffff",), emit=1.0, name="r2")
for b_ in (r1, r2): show_at(b_, W(4, "somehow"), l[12] - 0.3); pop_in(b_, W(4, "somehow"))

# =============== Mu: the museum hall, a genius statue behind a velvet rope
tile_floor(Mu + V(0, 3, 0), size=(18, 16), tile=0.8, a="#e9e3d6", b="#c9c0ae", seed=9)
for sx in (-1, 1):
    plaster(Mu + V(sx * 8, -5, 0), Mu + V(sx * 8, 11, 0), h=6.0, color="#cfd8e6")
plaster(Mu + V(-8, 11, 0), Mu + V(8, 11, 0), h=6.0, color="#cfd8e6")
for x in (-6, -2, 2, 6): column(Mu + V(x, 9.6, 0), h=5.6, r=0.32, color="#efe9dc", gold_ring="#d4a23c")
for x, c_ in ((-5.2, "#3c4a3e"), (5.2, "#4a2c3e")):
    portrait(Mu + V(x, 10.85, 2.2), w=1.4, h=1.8, bg=c_, seed=int(x + 9))
    sconce(Mu + V(x, 10.9, 3.4), energy=40)
chandelier(Mu + V(0, 4, 5.4), r=1.0, arms=10, energy=420)
light("AREA", Mu + V(0, -4, 5.5), energy=3600, color=(1.0, 0.96, 0.9), radius=8, reach=30, rot=(-50, 0, 0))
light("SPOT", Mu + V(0, 2.0, 5.5), energy=1400, color=(1.0, 0.9, 0.7), radius=0.2, reach=20, rot=(-20, 0, 0))
ped = box((1.4, 1.4, 1.25), Mu + V(0, 5.5, 0), M("#ece6da", "paint"), bevel=0.04, name="pedestal")
box((1.6, 1.6, 0.12), Mu + V(0, 5.5, 1.25), M("#ddd5c4", "paint"), bevel=0.03, name="ped_cap")
board(Mu + V(0, 4.75, 0.45), 1.1, 0.35, ["THE GENIUS"], col="#d4a23c", ink=("#2b1f1c",), emit=0.3, name="plaque")
for x in (-2.4, -0.8, 0.8, 2.4):
    cyl(0.05, 1.0, Mu + V(x, 3.6, 0), M("#d4a23c", metal=0.9), name="stanchion"); ball(0.09, Mu + V(x, 3.6, 1.02), M("#d4a23c", metal=0.9), name="knob")
for k in range(3):
    xa, xb = -2.4 + k * 1.6, -0.8 + k * 1.6
    for j in range(6):
        t0_ = j / 6; t1_ = (j + 1) / 6
        za = 0.92 - 0.22 * math.sin(math.pi * t0_); zb = 0.92 - 0.22 * math.sin(math.pi * t1_)
        sg = box((1.6 / 6 + 0.02, 0.06, 0.06), Mu + V(xa + (xb - xa) * (t0_ + t1_) / 2, 3.6, (za + zb) / 2), M("#9b1c26", "fabric"), bevel=0, name="rope")
        sg.rotation_euler = (0, math.atan2(za - zb, 1.6 / 6), 0)
dnt = board(Mu + V(3.6, 3.55, 1.0), 1.4, 0.45, ["DO NOT TOUCH"], col="#f7f5ef", ink=("#c0392b",), emit=0.4, name="dnt")
stat = char("genius", Mu + V(0, 5.5, 1.37), face=1, expr="smug")
stat.vis = [(0.0, True)]
stat.move(W(10, "slip"), W(10, "pedestal") + 0.2, Mu + V(0.9, 2.9, 0.0), kind="in")
stat.expr(W(10, "slip"), "shocked"); stat.expr(W(10, "relate"), "laugh"); stat.gesture(W(10, "relate"), l[11], "wave")
vis_ = crowd_fill(Mu + V(-4.6, 2.0, 0.0), ["crowd_%02d" % i for i in range(1, 5)], area=(2.4, 2.6), seed=13)
vis2 = crowd_fill(Mu + V(4.6, 2.0, 0.0), ["crowd_%02d" % i for i in range(5, 9)], area=(2.4, 2.6), seed=14)
liven(vis_ + vis2, l[9], l[12], seed=8)
for p in vis_ + vis2: p.expr(l[9], "sleep"); p.expr(W(10, "slip") + 0.2, "shocked"); p.expr(W(10, "relate"), "grin")
avg2 = char("average", Mu + V(-2.6, 1.0, 0.0), face=1, expr="worried")
avg2.vis = [(0.0, False), (l[11] - 0.2, True)]
avg2.move(W(11, "slip"), W(11, "slip") + 0.4, Mu + V(-2.2, 0.7, -0.25), kind="in"); avg2.tilt(W(11, "slip"), l[12], -35)
avg2.expr(W(11, "slip"), "dizzy"); avg2.gag(W(11, "proves"), l[12], "stars")
for p in vis_: p.expr(W(11, "proves"), "laugh")

# =============== Pa: the rooftop party at night (the ending): string lights, neon, a skyline
box((26, 20, 0.3), Pa + V(0, 3, -0.3), M("#b08a62", "planks"), bevel=0, name="roof")
box((26, 0.14, 1.1), Pa + V(0, -7.0, 0), M("#cfe8ff", "glass", alpha=0.3), bevel=0, name="glassrail")
for k in range(6): string_lights(Pa + V(-11, -5 + k * 2.6, 3.8), Pa + V(11, -5 + k * 2.6, 3.8), n=26)
box((5.5, 1.2, 1.1), Pa + V(-5, 9.5, 0), WOODD, bevel=0.05, name="bar")
for k in range(9): cyl(0.05, 0.28, Pa + V(-7.2 + k * 0.5, 9.5, 1.1), GLOW(["#7dd3ff", "#ff7ab6", "#ffd86b"][k % 3], 2), name="bottle")
neon = board(Pa + V(0, 11.2, 3.4), 4.6, 1.7, ["NEAR"], col="#1a1030", ink=("#ff5fd2",), emit=7.0, name="neon")
show_at(neon, W(14, "NEAR") - 0.5, None); pop_in(neon, W(14, "NEAR") - 0.5)
for x in (-9, -6, 6, 9): plant(Pa + V(x, 10.2, 0), h=1.6, seed=int(x + 20))
for k in range(16):
    rr = rnd(k + 40); glass_tower(Pa + V(rr.uniform(-110, 110), rr.uniform(50, 140), -70), w=rr.uniform(12, 22), d=14, h=rr.uniform(80, 160), seed=k)
light("AREA", Pa + V(0, -6, 5), energy=2800, color=(1.0, 0.75, 0.85), radius=8, reach=30, rot=(-55, 0, 0))
light("POINT", Pa + V(0, 10, 3.2), energy=800, color=(1.0, 0.4, 0.85), radius=1, reach=20)
party = crowd_fill(Pa + V(3, 5.5, 0.0), ["crowd_%02d" % i for i in range(1, 13)], area=(14, 4.5), seed=21)
liven(party, l[13], T.dur, seed=12)
for k, p in enumerate(party): p.bounce(l[13], T.dur, 0.05, 2.0 + (k % 3) * 0.2)
g2 = char("genius", Pa + V(-1.0, -2.6, 0.0), face=1, expr="happy")
gi = char("girl", Pa + V(0.9, -2.4, 0.0), face=-1, expr="happy")
g2.say(W(13, "trip"), W(13, "laugh")); g2.expr(W(13, "trip"), "worried"); g2.gag(W(13, "words"), W(13, "laugh"), "sweat")
g2.expr(W(13, "laugh"), "laugh"); g2.gesture(W(13, "laugh"), W(13, "If"), "facepalm"); gi.expr(W(13, "laugh"), "laugh"); gi.gesture(W(13, "laugh"), W(13, "If"), "point")
g2.expr(W(13, "moment"), "grin"); gi.expr(W(13, "like"), "happy"); gi.gag(W(13, "like"), l[14], "heart")
g2.say(l[14], T.dur); g2.gesture(W(14, "NEAR"), T.dur, "point"); gi.gesture(W(14, "people"), W(14, "NEAR"), "wave")

# =============== the camera: 15 long travelling takes, ~8-frame dissolves, 1 hard cut on "crash"
D, R, S_, N = "story_day", "rk_room", "rk_stage", "rk_night"
c = Cam(0.0, l[1], P_(St, -1.5, 2.5, SZ + 1.2), size="wide", yaw=-8, dist=11, height="chest", look=S_, name="hook")
c.hook(1.2).move(at=W(0, "knocks") - 0.2, dur=0.8, push=0.5, x=-0.4, yaw=14, shape="snap").shake(W(0, "knocks") + 0.35).move(dur=1.4, pull=0.15, yaw=-8, z=0.2)
c = Cam(l[1], l[2], P_(Cl, -0.4, 6.0, 1.15), size="macro", yaw=170, dist=0.9, height="chest", look=R, name="tape")
c.move(at=W(1, "tape") - 0.1, dur=1.8, pull=5.0, yaw=10, z=0.6, shape="ease").move(dur=1.8, pull=0.3, yaw=-14, x=-0.8)
c = Cam(l[2], W(3, "crash"), P_(St, 0.3, 2.6, SZ + 1.4), size="wide", yaw=-25, dist=7.5, height="chest", look=S_, name="quiz")
c.arc(22, dur=1.6).move(at=W(2, "ninety") - 0.3, dur=1.2, tilt=6, z=0.9, push=0.25, shape="snap").move(dur=1.6, yaw=-18, pull=0.2)
c = Cam(W(3, "crash"), l[4], gen, size="mcu", yaw=-20, dist=2.2, height="chest", look=S_, into="cut", name="crash")
c.shake(W(3, "crash") + 0.3).move(dur=0.6, pull=0.8, yaw=-15, shape="snap").move(dur=1.6, yaw=18, push=0.2).move(dur=1.4, yaw=12, pull=0.3)
c = Cam(l[4], l[5], P_(Cl, -4.2, 2.5, 1.5), size="full", yaw=-90, dist=5.5, height="chest", look=R, name="rate")
c.track(8.0, dur=3.8, shape="ease").move(at=W(4, "somehow"), dur=1.6, yaw=70, pull=0.5, z=0.6, x=2.6, y=3.0)
c = Cam(l[5], l[6], girl, size="mcu", yaw=-25, dist=1.9, height="chest", look=R, name="why")
c.push(0.25, dur=1.2).move(dur=1.4, yaw=18, pull=0.15)
c = Cam(l[6], W(7, "crash"), P_(St, 0.2, 2.6, SZ + 1.3), size="wide", yaw=30, dist=8.0, height="chest", look=S_, name="average")
c.arc(-20, dur=1.8).move(at=W(6, "thirty") - 0.3, dur=1.2, tilt=6, z=0.9, push=0.25, shape="snap").move(dur=1.4, yaw=10, pull=0.15)
c = Cam(W(7, "crash"), l[8], avg, size="mcu", yaw=25, dist=2.2, height="chest", look=S_, name="crash2")
c.shake(W(7, "crash") + 0.3).move(dur=0.6, pull=0.8, yaw=12, shape="snap").move(dur=1.6, yaw=-16)
c = Cam(l[8], l[9], P_(Cl, 0, 1.5, 1.4), size="wide", yaw=0, dist=5.6, height="chest", look=R, name="less")
c.move(dur=1.4, pull=0.3, z=0.5, yaw=-15).move(dur=1.4, yaw=-12, push=0.1)
c = Cam(l[9], l[10], P_(Mu, 0, 4.2, 1.6), size="wide", yaw=-90, dist=7.0, height="chest", look=R, name="statue")
c.move(dur=2.2, yaw=90, pull=0.1, shape="ease").move(dur=2.0, push=0.4, z=0.6)
c = Cam(l[10], l[11], stat, size="full", yaw=-15, dist=4.5, height="chest", look=R, name="slip")
c.move(at=W(10, "slip"), dur=0.9, pull=0.25, z=-0.8, yaw=10, shape="snap").move(dur=1.8, yaw=24, push=0.15)
c = Cam(l[11], l[12], avg2, size="full", yaw=20, dist=4.2, height="chest", look=R, name="proves")
c.move(at=W(11, "slip"), dur=0.6, push=0.2, shape="snap").shake(W(11, "slip") + 0.4).move(dur=1.6, yaw=-24, pull=0.2)
c = Cam(l[12], l[13], P_(Cl, 0, 8.1, 1.9), size="medium", yaw=0, dist=6.5, height="chest", look=R, name="effect")
c.push(0.35, dur=1.4).move(dur=1.4, yaw=-20, x=1.2, pull=0.2)
c = Cam(l[13], l[14], P_(Pa, -0.05, -2.5, 1.3), size="wide", yaw=-10, dist=12, height="chest", look=N, name="party")
c.move(dur=2.0, push=1.6, yaw=12, shape="ease").move(at=W(13, "laugh"), dur=1.2, yaw=-20, push=0.15).move(dur=2.2, yaw=18, pull=0.1)
c = Cam(l[14], T.dur + 0.1, P_(Pa, 0, 1.0, 1.9), size="wide", yaw=0, dist=7.0, height="chest", look=N, name="near")
c.move(dur=2.0, pull=0.7, z=0.8, pitch=-4, shape="ease").move(dur=1.4, pull=0.05, shape="ease")
ink_outlines()
