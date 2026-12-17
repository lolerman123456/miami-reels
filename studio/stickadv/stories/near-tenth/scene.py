# NEAR: one tenth of a second (Willis & Todorov 2006, Princeton: 100 ms face judgments correlated highly with
# no-time-limit judgments; more time raised confidence; trustworthiness read fastest). Maya and Leo are illustrative.
# Sets: By a backyard party at dusk (fence + gate, outdoor screen, string lights), Lb the Princeton face lab.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
By, Lb = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
l = [L(i)[0] for i in range(16)]
P_ = lambda o, x, y, z: o + V(x, y, z)
WOOD = M("#9a6a44", "planks")

# ---------------- By: backyard. Fence + gate along x -10, house at y 16, screen at x 5 y 12.
box((90, 90, 0.04), By + V(0, 0, -0.02), M("#5f9a3e", "grass"), bevel=0, name="lawn")
box((22, 9, 7), By + V(0, 20, 0), M("#e8d9c4", "paint", var=0.05), bevel=0.05, name="house")
box((23, 10, 0.6), By + V(0, 20, 7), M("#7a3b2e", "tiles"), bevel=0.05, name="roof")
for x in (-7, -2.5, 2.5, 7):
    for z in (1.2, 4.2):
        box((1.8, 0.12, 1.6), By + V(x, 15.45, z), M("#ffd98a", emit=2.2), bevel=0.02, name="win")
box((1.4, 0.12, 2.4), By + V(-9.5, 15.45, 0), M("#6b4a2c", "planks"), bevel=0.02, name="backdoor")
box((22, 4, 0.3), By + V(0, 13.5, 0), WOOD, bevel=0.02, name="deck")
near = board(By + V(4.5, 15.3, 5.6), 4.2, 1.2, ["NEAR"], col="#0e1a33", ink=("#4f9bff",), emit=3.0, name="near")
show_at(near, l[15], None); pop_in(near, l[15])
for y in list(range(-14, 3, 2)) + list(range(5, 16, 2)):          # fence posts and planks along x -10 (gate gap y 3..4.6)
    box((0.16, 0.16, 1.9), By + V(-10, y, 0), WOOD, bevel=0.01, name="fpost")
for (y0, y1) in ((-14, 3), (4.6, 15)):
    for z in (0.5, 1.4): box((0.08, y1 - y0, 0.16), By + V(-10, (y0 + y1) / 2, z), WOOD, bevel=0, name="frail")
    for y in [y0 + 0.22 * k for k in range(int((y1 - y0) / 0.22))]: box((0.05, 0.18, 1.75), By + V(-10.05, y + 0.11, 0.05), M("#b07a4e", "planks"), bevel=0, name="picket")
gp = [box((0.06, 1.6, 1.7), By + V(-10, 3.8, 0.08), M("#c08a5a", "planks"), bevel=0.01, name="gate")]
for z in (0.5, 1.4): gp.append(box((0.1, 1.6, 0.12), By + V(-9.95, 3.8, z), WOOD, bevel=0, name="gaterail"))
gate = group(gp, "gatepiv", at=By + V(-10, 3.0, 0))
key_move(gate, W(10, "door"), W(10, "door") + 0.9, rot=(0, 0, 95), kind="out")
light("POINT", By + V(-12.5, 3.8, 2.2), energy=500, color=(1, 0.85, 0.6), reach=12, name="gatelight")
# outdoor movie screen (in-world sign for the stats)
for x in (2.2, 7.8): box((0.2, 0.2, 5.2), By + V(x, 12, 0), M("#2a2d33", "metal"), bevel=0, name="spost")
scr0 = board(By + V(5, 11.9, 2.3), 5.4, 2.6, ["0.1", "SECOND"], col="#101418", ink=("#ffd86b", "#ffffff"), emit=2.5, name="scr0")
show_at(scr0, W(0, "tenth") - 0.1, l[1])
scr1 = board(By + V(5, 11.9, 2.3), 5.4, 2.6, ["CALL", "MADE"], col="#101418", ink=("#ff6a8a", "#ffffff"), emit=2.5, name="scr1")
show_at(scr1, W(4, "call"), l[5]); pop_in(scr1, W(4, "call"))
scr2 = board(By + V(5, 11.9, 2.3), 5.4, 2.6, ["NEW", "0.1 SECOND"], col="#101418", ink=("#7affc0", "#ffffff"), emit=2.5, name="scr2")
show_at(scr2, W(12, "Same"), l[15]); pop_in(scr2, W(12, "Same"))
string_lights(By + V(-10, -6, 3.0), By + V(10, -6, 3.0), n=26)
string_lights(By + V(-10, 8, 3.2), By + V(10, 8, 3.2), n=26)
string_lights(By + V(-10, -6, 3.0), By + V(-10, 8, 3.2), n=18)
for x in (-10, 10):
    for y in (-6, 8): box((0.12, 0.12, 3.2), By + V(x + (0.3 if x < 0 else 0), y, 0), M("#3a3d44", "metal"), bevel=0, name="lpost")
box((3.2, 1.4, 0.78), By + V(2, 5, 0), WOOD, bevel=0.03, name="table")
for sy in (-1.1, 1.1): box((3.2, 0.4, 0.45), By + V(2, 5 + sy, 0), WOOD, bevel=0.02, name="bench")
for k, c in enumerate(("#e74c3c", "#f1c40f", "#3498db", "#2ecc71")):
    cyl(0.06, 0.16, By + V(1.0 + k * 0.6, 5, 0.78), M(c), seg=12, name="cup")
cyl(0.5, 0.9, By + V(8.5, 5.5, 0), M("#1e2024", "metal"), seg=24, name="grill")
for k in range(4):
    pf = ball(0.25 + 0.08 * k, By + V(8.5, 5.5, 1.3 + 0.5 * k), M("#d8d8d8", emit=0.2), name="smoke"); prop_bounce(pf, 0, T.dur, 0.12, 0.4 + 0.1 * k, 2)
box((1.0, 0.6, 0.6), By + V(-3, 7, 0), M("#2f6fd6", "paint"), bevel=0.06, name="cooler")
for k, (x, y) in enumerate(((-6, -9), (6, -9), (12, 2), (-14, -2))): plant(By + V(x, y, 0.02), h=1.4, seed=k + 1)
nature(By + V(0, -2, 0), size=(30, 22), n=70, seed=5)
for k in range(14): tree(By + V(-40 + k * 6, 30 + (k % 3) * 4, 0), kind=("round", "pine")[k % 2], h=9 + (k % 4), seed=k + 20)
for k in range(8): tree(By + V(-18 - (k % 2) * 4, -16 + k * 5, 0), kind="round", h=7 + (k % 3), seed=k + 40)
skyline(By, n=18, dist=(170, 240), seed=6, color="#a08aa6"); toon_clouds(By, seed=7)
# people
maya = char("maya", By + V(-6, 9.5, Z), face=-1, expr="neutral")
maya.walk(l[1], W(1, "nobody"), By + V(-9.0, 0.2, Z), hz=1.4)
maya.turn(W(1, "nobody"), 1)
phone = phone_in_hand(maya, side=1); key_move(phone, 0, l[1], frm=By + V(-6 + 0.28, 9.25, 0.95))
key_move(phone, l[1], W(1, "nobody"), to=By + V(-9.0 + 0.28, -0.05, 0.95), kind="linear")
show_at(phone, None, W(11, "away"))
maya.expr(W(0, "trust"), "worried"); maya.expr(l[2], "neutral"); maya.gesture(l[2], W(11, "away"), "hold")
maya.expr(W(9, "spoke"), "sad"); maya.expr(W(11, "looks"), "neutral"); maya.expr(W(11, "smiles"), "happy")
maya.gesture(W(11, "smiles"), l[12], "wave"); maya.expr(W(13, "hi"), "grin"); maya.say(W(13, "hi"), l[14])
maya.expr(W(13, "laughing"), "laugh"); maya.gesture(W(13, "laughing"), l[15], "raise"); maya.expr(l[15], "grin")
leo = char("leo", By + V(0.8, 1.2, Z), face=-1, expr="neutral")
leo.expr(W(3, "glances"), "smug"); leo.expr(W(4, "call"), "neutral"); leo.gesture(W(4, "brain"), l[5], "scratch")
leo.turn(W(9, "spoke"), 1); leo.expr(W(9, "spoke"), "neutral")
leo.turn(l[12], -1); leo.expr(l[12], "happy"); leo.expr(W(12, "brand"), "grin")
leo.walk(W(12, "brand"), W(13, "says"), By + V(-7.4, -0.5, Z), hz=1.9)
leo.gesture(W(13, "says"), W(13, "Ten"), "wave"); leo.say(W(13, "says"), W(13, "Ten"))
leo.expr(W(13, "laughing"), "laugh"); leo.gesture(W(13, "laughing"), l[15], "shrug"); leo.say(W(13, "laughing"), l[15])
leo.expr(l[15], "grin"); leo.gesture(W(15, "NEAR"), T.dur, "point")
walker = char("crowd_08", By + V(-2.5, 4.0, Z), face=-1, expr="happy")
walker.walk(W(11, "next"), W(11, "by") + 0.3, By + V(-7.4, 1.8, Z), hz=1.4)
walker.expr(W(11, "by"), "grin"); walker.gesture(W(11, "by"), l[12], "wave")
walker.walk(l[12], l[13], By + V(-5.5, 8.5, Z), hz=1.4)
party = crowd_fill(By + V(11, 3.5, Z), ["crowd_%02d" % i for i in range(1, 5)], area=(4, 4), seed=11)
party += crowd_fill(By + V(-2.5, 11.6, Z), ["crowd_05", "crowd_06", "crowd_07"], area=(4.5, 1.0), seed=12)
liven(party, 0, T.dur, seed=3)
# ---------------- Lb: the face lab. Photo wall (heads through frames) at y 5.5, desks in front, prof on the right.
box((24, 24, 0.06), Lb + V(0, 0, 0), M("#c9c4bb", "stone", scale=1.6), bevel=0, name="labfloor")
box((24, 0.4, 7), Lb + V(0, 8.2, 0), M("#e9ecef", "paint", var=0.03), bevel=0, name="labback")
for sx in (-12, 12): box((0.4, 24, 7), Lb + V(sx, 0, 0), M("#dfe3e8", "paint", var=0.03), bevel=0, name="labside")
box((24, 24, 0.3), Lb + V(0, 0, 7), M("#f4f4f4", "paint"), bevel=0, name="labceil")
for x in (-6, 0, 6): box((3.5, 0.6, 0.1), Lb + V(x, 0, 6.85), M("#ffffff", emit=6), bevel=0, name="panel")
light("AREA", Lb + V(0, 0, 6.6), energy=6000, color=(1, 0.97, 0.92), radius=16, reach=40, name="labarea")
box((10, 1.6, 0.9), Lb + V(0, 6.8, 0), M("#4a4f57", "paint"), bevel=0.03, name="platform")
pw = M("#1f2a38", "paint")
box((10.4, 0.25, 1.75), Lb + V(0, 5.6, 0), pw, bevel=0.02, name="pw_low")
box((10.4, 0.25, 1.9), Lb + V(0, 5.6, 3.0), pw, bevel=0.02, name="pw_top")
for x in (-5.0, -1.5, 1.5, 5.0): box((1.95 if abs(x) < 2 else 0.4, 0.25, 1.25), Lb + V(x, 5.6, 1.75), pw, bevel=0, name="pw_mid")
for x in (-3.0, 0.0, 3.0):
    for (w, h, dz, dx) in ((1.15, 0.08, 1.75, 0), (1.15, 0.08, 2.93, 0), (0.08, 1.25, 1.75, -0.56), (0.08, 1.25, 1.75, 0.56)):
        box((w, 0.08, h), Lb + V(x + dx, 5.45, dz), M("#d9ac3c", "metal"), bevel=0, name="frame")
faces = [char("crowd_%02d" % i, Lb + V(x, 6.6, 0.96), face=f, expr=e) for i, x, f, e in
         ((1, -3.0, 1, "happy"), (2, 0.0, -1, "smug"), (3, 3.0, 1, "worried"))]
for p in faces:
    p.hide(0.0); p.show(W(5, "faces"))
flash = box((10.4, 0.05, 4.9), Lb + V(0, 5.35, 0), M("#ffffff", emit=8), bevel=0, name="flash")
show_at(flash, W(5, "tenth"), W(5, "tenth") + 0.12)
title = board(Lb + V(-7.5, 7.9, 4.6), 5.4, 1.4, ["PRINCETON", "FACE STUDY"], col="#e87722", ink=("#ffffff", "#1f2a38"), name="title")
hour, minute = wall_clock(Lb + V(7.5, 7.85, 5.2), r=0.9)
key_move(minute, l[6], l[7], rot=(0, 1440, 0), kind="linear"); key_move(hour, l[6], l[7], rot=(0, 120, 0), kind="linear")
tenth = board(Lb + V(0, 5.3, 5.0), 5.2, 1.3, ["0.1 SECOND"], col="#c0392b", ink=("#ffffff",), name="tenth")
show_at(tenth, W(5, "tenth"), l[6]); pop_in(tenth, W(5, "tenth"))
nolim = board(Lb + V(0, 5.3, 5.0), 5.2, 1.3, ["NO TIME LIMIT"], col="#1769ff", ink=("#ffffff",), name="nolim")
show_at(nolim, W(6, "long"), l[7]); pop_in(nolim, W(6, "long"))
same = board(Lb + V(-4.4, -4.6, 2.2), 4.6, 1.6, ["SNAP CALL", "= SLOW CALL"], col="#1f2a38", ink=("#ffd86b", "#ffffff"), name="same")
show_at(same, W(7, "matched"), l[8]); pop_in(same, W(7, "matched"))
sure = board(Lb + V(4.4, -4.6, 2.2), 4.6, 1.6, ["MORE TIME", "= MORE SURE"], col="#1f2a38", ink=("#7affc0", "#ffffff"), name="sure")
show_at(sure, W(7, "More"), l[8]); pop_in(sure, W(7, "More"))
trust = board(Lb + V(0, 5.3, 5.0), 5.2, 1.3, ["TRUST: READ FIRST"], col="#16a085", ink=("#ffffff",), name="trust")
show_at(trust, W(8, "trust"), l[9]); pop_in(trust, W(8, "trust"))
desks = []
for r_, y in enumerate((1.6, -1.4)):
    for k, x in enumerate((-6.0, -2.0, 2.0)):
        box((2.2, 1.0, 0.76), Lb + V(x, y, 0), M("#8a6440", "wood"), bevel=0.03, name="desk")
        box((0.7, 0.06, 0.45), Lb + V(x + 0.7, y - 0.25, 0.8), M("#1b1d21", "metal"), bevel=0.02, name="mon")
        box((0.62, 0.02, 0.37), Lb + V(x + 0.7, y - 0.29, 0.84), M("#bfe0ff", emit=2.5), bevel=0, name="monscr")
        desks.append(Lb + V(x - 0.3, y + 0.75, Z))
subj = [char("crowd_%02d" % i, at, face=(1, -1)[i % 2], expr="neutral") for i, at in zip(range(9, 15), desks)]
liven(subj, l[5], l[9], seed=8, gestures=("scratch", "point", "raise", "hips"))
for p in subj[:3]: p.bounce(l[6], l[7], 0.04, 1.2, 1)
prof = char("prof", Lb + V(7.2, 2.6, Z), face=-1, expr="determined")
prof.say(l[6], l[9]); prof.gesture(W(6, "same"), W(6, "long"), "point"); prof.gesture(W(7, "matched"), W(7, "More"), "raise")
prof.expr(W(7, "matched"), "grin"); prof.gesture(W(7, "More"), l[8], "hips"); prof.gesture(W(8, "trust"), l[9], "point")
plant(Lb + V(10.5, 6.8, 0.06), h=1.8, seed=4); plant(Lb + V(-10.5, 6.8, 0.06), h=1.6, seed=5)
poster(Lb + V(-11.75, -2, 3.0), w=1.4, h=1.9, col="#1769ff", text="FACES", rot=90)

D, G, N, R_ = "story_day", "story_gold", "story_night", "story_room"
mpos = By + V(-9.0, 0.2, 0)
cams = [
 # 0 hook: the snap decision
 (0.0, W(0, "tenth"), maya, dict(size="mcu", yaw=30, dist=1.8, height="eye"), "hook", G, "cut"),
 (W(0, "tenth"), W(0, "That's"), P_(By, 5, 11.9, 3.6), dict(size="medium", yaw=-10, dist=9), "push", G, "cut"),
 (W(0, "That's"), W(0, "trust"), leo, dict(size="mcu", yaw=-25, dist=1.6, height="eye"), "push", G, "cut"),
 (W(0, "trust"), l[1], maya, dict(size="cu", yaw=40, dist=1.2, height="eye"), "push", G, "cut"),
 # 1 Maya arrives
 (l[1], W(1, "walks"), P_(By, -1, 4, 1.5), dict(size="wide", yaw=20, dist=26, height="high"), "crane", G, "cut"),
 (W(1, "walks"), W(1, "nobody"), maya, dict(size="full", yaw=60, dist=4.2), "follow", G, "cut"),
 (W(1, "nobody"), l[2], P_(By, 4.5, 7.4, 1.2), dict(size="wide", yaw=-20, dist=10), "push", G, "cut"),
 # 2 by the fence, phone, arms in
 (l[2], W(2, "phone"), maya, dict(size="medium", yaw=35, dist=2.6), "push", G, "cut"),
 (W(2, "phone"), l[3], P_(By, -8.72, -0.05, 1.0), dict(size="macro", yaw=20, dist=0.9, height="high"), "push", G, "cut"),
 # 3 Leo glances
 (l[3], W(3, "guy"), P_(By, -4, 0.7, 1.4), dict(size="wide", yaw=120, dist=12), "arc", G, "cut"),
 (W(3, "guy"), W(3, "glances"), leo, dict(size="medium", yaw=-30, dist=2.6), "push", G, "cut"),
 (W(3, "glances"), W(3, "blink"), leo, dict(size="cu", yaw=-15, dist=1.1, height="eye"), "push", G, "cut"),
 (W(3, "blink"), l[4], P_(By, -9.0, 0.2, 1.2), dict(size="medium", yaw=80, dist=3.2), "push", G, "cut"),
 # 4 the call
 (l[4], W(4, "call"), leo, dict(size="mcu", yaw=-40, dist=1.5, height="eye"), "push", G, "cut"),
 (W(4, "call"), l[5], P_(By, 5, 11.9, 3.6), dict(size="medium", yaw=15, dist=8), "push", G, "cut"),
 # 5 the lab
 (l[5], W(5, "showed"), P_(Lb, 0, 2, 2.2), dict(size="wide", yaw=0, dist=14, height="eye"), "crane", R_, "cut"),
 (W(5, "showed"), W(5, "faces"), P_(Lb, -7.5, 7.9, 5.3), dict(size="medium", yaw=10, dist=6, height="eye"), "push", R_, "cut"),
 (W(5, "faces"), W(5, "tenth"), P_(Lb, 0, 5.5, 2.4), dict(size="medium", yaw=0, dist=6.5, height="eye"), "push", R_, "cut"),
 (W(5, "tenth"), l[6], P_(Lb, 0, 5.3, 4.2), dict(size="wide", yaw=-10, dist=10, height="eye"), "push", R_, "cut"),
 # 6 unlimited time
 (l[6], W(6, "study"), P_(Lb, -2, 0.4, 1.4), dict(size="medium", yaw=-25, dist=5.5, height="eye"), "track", R_, "cut"),
 (W(6, "study"), W(6, "long"), P_(Lb, 7.5, 7.85, 5.2), dict(size="cu", yaw=0, dist=3.2, height="eye"), "push", R_, "cut"),
 (W(6, "long"), l[7], prof, dict(size="medium", yaw=-35, dist=2.8), "push", R_, "cut"),
 # 7 matched / more sure
 (l[7], W(7, "matched"), P_(Lb, 0, 3, 1.6), dict(size="wide", yaw=20, dist=10, height="high"), "arc", R_, "cut"),
 (W(7, "matched"), W(7, "More"), P_(Lb, -4.4, -4.6, 3.0), dict(size="medium", yaw=0, dist=7.5, height="eye"), "push", R_, "cut"),
 (W(7, "More"), l[8], P_(Lb, 4.4, -4.6, 3.0), dict(size="medium", yaw=-10, dist=7.5, height="eye"), "push", R_, "cut"),
 # 8 trust first
 (l[8], W(8, "trust"), P_(Lb, -3.0, 5.6, 2.4), dict(size="mcu", yaw=-20, dist=2.6, height="eye"), "push", R_, "cut"),
 (W(8, "trust"), l[9], P_(Lb, 0, 5.3, 5.4), dict(size="medium", yaw=15, dist=9, height="eye"), "push", R_, "cut"),
 # 9 back to the party: her body language spoke
 (l[9], W(9, "glowing"), maya, dict(size="full", yaw=25, dist=3.6), "push", G, "cut"),
 (W(9, "glowing"), W(9, "spoke"), P_(By, -8.72, -0.05, 1.0), dict(size="macro", yaw=45, dist=0.8, height="high"), "push", G, "cut"),
 (W(9, "spoke"), l[10], leo, dict(size="medium", yaw=-20, dist=2.4), "pull", G, "cut"),
 # 10 not a wall, a door
 (l[10], W(10, "wall"), P_(By, -10, 0, 1.0), dict(size="wide", yaw=60, dist=9), "push", G, "cut"),
 (W(10, "wall"), W(10, "door"), P_(By, -10, 3.8, 1.0), dict(size="medium", yaw=90, dist=3.4), "push", G, "cut"),
 (W(10, "door"), l[11], P_(By, -10, 3.8, 1.0), dict(size="full", yaw=150, dist=4.5, height="high"), "push", G, "cut"),
 # 11 phone away, looks up, smiles
 (l[11], W(11, "looks"), maya, dict(size="medium", yaw=30, dist=2.2), "push", G, "cut"),
 (W(11, "looks"), W(11, "smiles"), maya, dict(size="cu", yaw=10, dist=1.1, height="eye"), "push", G, "cut"),
 (W(11, "smiles"), l[12], P_(By, -8.2, 1.0, 1.1), dict(size="full", yaw=110, dist=5.2), "arc", G, "cut"),
 # 12 Leo sees it
 (l[12], W(12, "Same"), leo, dict(size="cu", yaw=-30, dist=1.2, height="eye"), "push", G, "cut"),
 (W(12, "Same"), W(12, "brand"), P_(By, 5, 11.9, 3.6), dict(size="medium", yaw=-15, dist=8), "push", G, "cut"),
 (W(12, "brand"), l[13], P_(By, -3, 0.4, 1.3), dict(size="wide", yaw=0, dist=9), "track", G, "cut"),
 # 13 says hi, laughing
 (l[13], W(13, "says"), P_(By, -5.5, 0.2, 1.3), dict(size="full", yaw=-15, dist=5.0), "push", G, "cut"),
 (W(13, "says"), W(13, "Ten"), P_(By, -8.2, -0.15, 1.35), dict(size="medium", yaw=20, dist=3.2), "push", G, "cut"),
 (W(13, "Ten"), l[14], P_(By, -8.2, -0.15, 1.35), dict(size="full", yaw=60, dist=4.0), "arc", G, "cut"),
 # 14 the line
 (l[14], W(14, "So"), P_(By, -1, 3, 1.5), dict(size="wide", yaw=-10, dist=22, height="high"), "crane", G, "cut"),
 (W(14, "So"), l[15], P_(By, -8.2, -0.15, 1.35), dict(size="mcu", yaw=45, dist=2.4, height="eye"), "push", G, "cut"),
 # 15 NEAR
 (l[15], W(15, "NEAR"), P_(By, 2, 6, 1.4), dict(size="wide", yaw=-30, dist=12), "arc", G, "cut"),
 (W(15, "NEAR"), T.dur + 0.15, P_(By, 4.5, 15.3, 5.6), dict(size="medium", yaw=-5, dist=8, height="eye"), "pull", G, "cut"),
]
for i, (t0, t1, at, kw, mv, lk, into) in enumerate(cams):
    kw.setdefault("height", "high" if kw.get("size") == "wide" else "chest"); c = Cam(t0, t1, at, into=into, look=lk, name="s%02d" % i, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.25)
    elif mv == "pull": c.pull(0.3)
    elif mv == "arc": c.arc(16)
    elif mv == "crane": c.crane(8)
    elif mv == "track": c.track(1.2)
    elif mv == "follow": c.follow(maya)
ink_outlines()
