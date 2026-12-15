# TruLoader: The Weigh Station (federal limits 23 CFR 658.17: 80,000 lb gross, 34,000 lb tandem axle). Glow look:
# a golden interstate with the WEIGH STATION OPEN sign, then the scale house: scale pad, traffic light, big readout board.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Hy, Ws = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
LN = [L(i) for i in range(14)]
s_ = lambda i: LN[i][0]
G = "story_gold"

# ---------------- Hy: the interstate (truck rolling north, the sign, fields of flowers, far city)
mroad(Hy, length=400, width=12)
for s in (-1, 1):
    box((60, 400, 0.05), Hy + V(s * 36, 0, -0.02), M("#7aa84f", "grass", scale=3), bevel=0, name="field")
    nature(Hy + V(s * 14, 20, 0.04), size=(12, 120), n=260, seed=int(5 + s))
    for y in range(-60, 160, 22): tree(Hy + V(s * (22 + (y % 7)), y, 0.05), kind="round", h=5 + (y % 3), seed=y + 9 * s)
    for y in range(-40, 140, 30): bush(Hy + V(s * 9, y, 0.05), r=0.8)
# guard rails + reflector posts
for y in range(-60, 160, 4): cyl(0.06, 0.9, Hy + V(7.2, y, 0), M("#d0d4da", "metal"), seg=8, name="post")
box((0.1, 220, 0.3), Hy + V(7.2, 50, 0.7), M("#c8ccd2", "metal", rough=0.3), bevel=0, name="rail")
# the WEIGH STATION sign (green highway sign, OPEN flashes on)
sg = Hy + V(9.5, 40, 0)
for dx in (-2.2, 2.2): cyl(0.12, 6.5, sg + V(dx, 0, 0), M("#9aa1ab", "metal"), seg=10, name="signpost")
box((5.6, 0.2, 2.6), sg + V(0, 0, 5.2), M("#1e6b3a"), bevel=0.05, name="ws_sign")
text3d("WEIGH STATION", sg + V(0, -0.15, 5.9), size=0.6, mat=M("#ffffff", emit=0.4), depth=0.02)
text3d("NEXT RIGHT", sg + V(0, -0.15, 5.1), size=0.4, mat=M("#ffffff", emit=0.4), depth=0.02)
op = group([box((2.4, 0.1, 0.8), sg + V(0, -0.2, 4.25), M("#111111"), bevel=0.02, name="open_box"),
            text3d("OPEN", sg + V(0, -0.27, 4.42), size=0.5, mat=M("#ffcf3a", emit=3.0), depth=0.02)], "open")
show_at(op, W(1, "Open") - 0.05, None)
# far city + billboard
for i in range(6): glass_tower(Hy + V(-60 + i * 22, 220 + (i % 2) * 20, 0), 12, 12, 30 + (i * 13) % 35, seed=i + 3)
bb = Hy + V(-14, 70, 0)
for dx in (-2, 2): cyl(0.2, 7, bb + V(dx, 0, 0), M("#6b7079", "metal"), seg=10, name="bbpost")
box((8, 0.3, 3.4), bb + V(0, 0, 7.5), M("#e8562a"), bevel=0.05, name="billboard")
text3d("FRESH TOMATOES", bb + V(0, -0.2, 8.6), size=0.7, mat=M("#ffffff", emit=0.4), depth=0.02)
text3d("EXIT 42", bb + V(0, -0.2, 7.6), size=0.6, mat=M("#ffe08a", emit=0.4), depth=0.02)
skyline(Hy, n=30, dist=(180, 260), seed=11, color="#c9a3b9"); mountains(Hy, n=10, seed=5); toon_clouds(Hy, seed=6)
# traffic: our semi (orange) + other cars
truck = semi(Hy + V(-3, -10, 0.06), rot=180, cab="#c0392b")
key_move(truck, 0.0, s_(2), to=Hy + V(-3, 70, 0.06), kind="linear")
for k, (x, y, c) in enumerate([(3, 10, "#2f6fd6"), (3, 40, "#f2c230"), (-3, 60, "#e8e8e8"), (3, -20, "#2e9a6a")]):
    cr = car(Hy + V(x, y, 0.06), rot=180 if x < 0 else 0, col=c)
    key_move(cr, 0.0, s_(2), to=Hy + V(x, y + (60 if x < 0 else -70), 0.06), kind="linear")
semi(Hy + V(3, 90, 0.06), rot=0, cab="#2f6fd6")
# the roll-out at golden hour (line 12): driver standing at the shoulder by his truck
truck2 = semi(Hy + V(-3, 28, 0.06), rot=180, cab="#c0392b"); show_at(truck2, s_(12) - 0.2, None)
dE = char("driver", Hy + V(-0.4, 20, Z), face=1, expr="happy"); dE.hide(0.0); dE.show(s_(12) - 0.2)
dE.gesture(s_(12) + 0.3, s_(13), "wave"); dE.expr(W(12, "breathe"), "grin"); dE.say(s_(13), LN[13][1])
dE.gesture(W(13, "Know"), W(13, "find"), "point"); dE.gesture(W(13, "TruLoader") - 0.4, T.dur, "raise")
nature(Hy + V(1.5, 20, 0.05), size=(3, 8), n=40, seed=77)

# ---------------- Ws: the weigh station (scale house, scale pad, signal, readout board, inspection lot)
box((80, 80, 0.05), Ws, M("#9b9a96", "stone", scale=1.4), bevel=0, name="lot")
box((5, 26, 0.08), Ws + V(0, 0, 0.01), M("#c9c4b8"), bevel=0, name="scale_pad")
for s in (-1, 1): box((0.25, 26, 0.1), Ws + V(s * 2.6, 0, 0.02), M("#f2c230"), bevel=0, name="pad_edge")
for y in range(-12, 13, 4): box((5, 0.08, 0.1), Ws + V(0, y, 0.02), M("#5c5f66"), bevel=0, name="pad_seam")
# scale house
sh = Ws + V(7, 2, 0)
box((5, 6, 3.4), sh + V(0, 0, 0), M("#e8dcc4", "paint", var=0.05), bevel=0.05, name="scalehouse")
box((5.6, 6.6, 0.35), sh + V(0, 0, 3.4), M("#4a5563"), bevel=0.04, name="roof")
box((0.08, 3.5, 1.2), sh + V(-2.52, 0, 1.4), M("#7fb8e0", emit=0.6), bevel=0, name="booth_window")
sign("SCALE", sh + V(-2.6, 0, 3.0), w=1.8, h=0.5, board="#1f2a38", ink="#ffcf3a", posts=False)
# signal (red, then green)
sp = Ws + V(3.4, -14, 0)
cyl(0.1, 3.5, sp, M("#2b2b2b", "metal"), seg=10, name="sigpole")
box((0.5, 0.4, 1.1), sp + V(0, 0, 3.6), M("#1b1b1b"), bevel=0.05, name="sighead")
red = ball(0.17, sp + V(0, -0.22, 4.4), M("#ff2a2a", emit=6.0), seg=12, name="red")
grn = ball(0.17, sp + V(0, -0.22, 3.85), M("#28e070", emit=6.0), seg=12, name="green")
show_at(red, s_(6) - 0.1, s_(11)); show_at(grn, W(11, "Green") - 0.1, None)
# the readout board over the pad
rb = Ws + V(0, 15, 0)
for dx in (-3.2, 3.2): cyl(0.15, 6, rb + V(dx, 0, 0), M("#6b7079", "metal"), seg=10, name="rbpost")
box((7, 0.3, 2.6), rb + V(0, 0, 6.2), M("#111418"), bevel=0.04, name="readout")
def readout(lines_, t0, t1, col="#ffcf3a"):
    parts = [text3d(txt, rb + V(0, -0.2, 7.05 - k * 0.8), size=0.55 if k == 0 else 0.45, mat=M(col if k == 0 else "#ffffff", emit=3.0), depth=0.02)
             for k, txt in enumerate(lines_)]
    g = group(parts, "ro", at=rb + V(0, -0.2, 6.6)); show_at(g, t0, t1); return g
readout(["LIMIT 80,000 LB", "GROSS"], W(4, "eighty") - 0.1, s_(5))
readout(["LIMIT 34,000 LB", "TANDEM AXLE"], W(5, "thirty") - 0.1, s_(7))
readout(["GROSS 78,000", "DRIVES 35,000"], W(7, "Seventy") - 0.1, s_(9), col="#ff4a3a")
readout(["DRIVES 33,900", "OK  ·  GO"], W(11, "Thirty") - 0.1, None, col="#28e070")
# the truck on the scale
tr = semi(Ws + V(0, -2, 0.08), rot=180, cab="#c0392b")
# floating tags (lines 8-10)
def tag(txt, at, t0, t1, col="#e8562a"):
    g = group([box((2.6, 0.1, 0.8), at, M(col), bevel=0.03, name="tag"),
               text3d(txt, at + V(0, -0.08, 0.2), size=0.4, mat=M("#ffffff", emit=0.8), depth=0.02)], "tag", at=at)
    pop_in(g, t0); show_at(g, t0, t1); return g
tag("+1,000 LB", Ws + V(-3.3, -5.5, 4.2), W(8, "One"), s_(9))
tag("SLIDE FORWARD", Ws + V(-3.3, 8.5, 4.0), W(9, "slide"), s_(11), col="#1769ff")
tag("WEIGHT → TRAILER", Ws + V(-3.3, 8.5, 5.0), W(10, "pulls"), s_(11), col="#2e9a6a")
# the inspection lot: parked trucks, cones, techs
for k, x in enumerate((-14, -20, -26)): semi(Ws + V(x, 6, 0.06), rot=180, cab=["#2f6fd6", "#f2c230", "#e8e8e8"][k])
for y in range(-10, 12, 3): cyl(0.22, 0.7, Ws + V(-4.2, y, 0.05), M("#ff7a1a"), seg=10, name="cone")
for x in (10, 13): cyl(0.4, 1.0, Ws + V(x, -6, 0.05), M("#3a5a8a"), seg=12, name="drum")
plant(sh + V(-2.8, -3.6, 0.05), seed=4); plant(sh + V(-2.8, 3.6, 0.05), seed=5); lamp_post(Ws + V(5, -8, Z), lit=True)
poster(sh + V(-2.55, -2.0, 1.4), w=0.9, h=1.2, col="#1769ff", text="SAFETY", rot=90)
for s in (-1, 1): nature(Ws + V(s * 22, -16, 0.05), size=(14, 10), n=120, seed=int(40 + s))
for i in range(5): tree(Ws + V(-30 + i * 14, 30, 0.05), kind="round", h=6, seed=i + 2)
for i in range(5): glass_tower(Ws + V(-60 + i * 25, 150 + (i % 2) * 20, 0), 12, 12, 30 + (i * 9) % 30, seed=i + 11)
skyline(Ws, n=30, dist=(180, 260), seed=13, color="#c9a3b9"); mountains(Ws, n=10, seed=7); toon_clouds(Ws, seed=8)
# people
drv = char("driver", Ws + V(3.4, -9.0, Z), face=-1, expr="worried")
drv.expr(W(2, "stomach"), "worried"); drv.gag(W(2, "never"), s_(3), "sweat"); drv.gesture(W(4, "rule"), s_(5), "hold")
drv.expr(W(6, "red"), "shocked"); drv.gesture(W(7, "fine"), W(7, "drive"), "shrug"); drv.expr(W(7, "drive"), "shocked")
drv.gesture(W(8, "One"), s_(9), "facepalm"); drv.expr(W(9, "old"), "determined")
drv.walk(s_(9) + 0.3, s_(10) - 0.3, to=Ws + V(3.6, 6.0, Z)); drv.gesture(W(10, "pulls"), s_(11), "point")
drv.expr(W(11, "Green"), "laugh"); drv.gesture(W(11, "Green"), LN[11][1], "raise")
off = char("officer", sh + V(-3.2, -1.0, Z), face=-1, expr="neutral")
off.gesture(W(6, "red"), s_(7), "point"); off.say(s_(6), LN[6][1]); off.expr(W(7, "drive"), "smug"); off.gesture(W(11, "Green"), s_(12), "wave")
old = char("oldtimer", Ws + V(5.6, 6.6, Z), face=-1, expr="smug"); old.hide(0.0); old.show(s_(9) - 0.2)
old.gesture(W(9, "old"), W(9, "slide"), "point"); old.say(s_(9), LN[9][1]); old.gesture(s_(10), s_(11), "raise"); old.expr(W(11, "Green"), "laugh")
techs = [char("tech_%02d" % i, Ws + V(-6 - i * 2.2, -4 + (i % 2) * 3, Z), face=1) for i in range(1, 5)]
liven(techs, 0, T.dur, seed=3, gestures=("point", "hold", "scratch", "hips"))
ppl = crowd_fill(Ws + V(12, -9, Z), ["crowd_%02d" % i for i in range(1, 11)], area=(9, 6), seed=21)
liven(ppl, 0, T.dur, seed=8)
for p in [drv, off, old]: p.hide(s_(12))
# ---------------- cameras (cut on the words; new feel: low road-level + high crane over the pad)
P_ = lambda o, x, y, z: o + V(x, y, z)
c0 = Cam(0.0, s_(1), P_(Hy, -3, 8, 2.2), size="wide", height="chest", yaw=150, dist=18, look=G, name="hook", blur=4).hook(0.9).arc(-14)
Cam(s_(1), s_(2), P_(Hy, 9.5, 40, 5.0), size="wide", height="low", yaw=-25, dist=14, pitch=10, into="cut", look=G, name="sign").push(0.3)
Cam(s_(2), s_(3), drv, size="mcu", height="chest", yaw=20, dist=2.2, into="cut", look=G, name="worry").push(0.2)
Cam(s_(3), s_(4), P_(Ws, 0, 0, 2.5), size="wide", height="eye", yaw=30, dist=18, into="cut", look=G, name="scale").crane(-8)
Cam(s_(4), s_(6), P_(Ws, 0, 15, 6.6), size="wide", height="chest", yaw=0, dist=12, into="cut", look=G, name="board").push(0.25)
Cam(s_(6), s_(7), P_(Ws, 3.4, -14, 3.6), size="medium", height="low", yaw=-30, dist=5.5, into="cut", look=G, name="red").arc(12)
Cam(s_(7), s_(8), P_(Ws, 0, 15, 6.6), size="wide", height="chest", yaw=15, dist=11, into="cut", look=G, name="read").push(0.3)
Cam(s_(8), s_(9), P_(Ws, 0, -8, 2.8), size="wide", height="chest", yaw=35, dist=12, into="cut", look=G, name="over").orbit(10)
Cam(s_(9), s_(11), P_(Ws, 2.5, 7, 2.2), size="wide", height="chest", yaw=70, dist=9, into="cut", look=G, name="slide").track(1.0)
Cam(s_(11), s_(12), P_(Ws, 0, 2, 3.5), size="wide", height="chest", yaw=-30, dist=22, into="cut", look=G, name="green").crane(6)
Cam(s_(12), s_(13), P_(Hy, -0.5, 20, 1.6), size="wide", height="chest", yaw=45, dist=9, into="cut", look=G, name="rollout").arc(-10)
Cam(s_(13), T.dur + 0.15, dE, size="medium", height="chest", yaw=15, dist=3.4, into="cut", look=G, name="end").orbit(-10)
ink_outlines()
