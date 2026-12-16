# NEAR: Two Minutes (Kellerman, Lewis & Laird 1989, J. Research in Personality "Looking and loving": opposite-sex
# strangers who held mutual gaze for 2 min reported higher affection than pairs looking at hands or counting blinks).
# Sets: neon bowling alley at night, a 1989 study room.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Bw, Lb = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
l = [L(i)[0] for i in range(16)]
P_ = lambda o, x, y, z: o + V(x, y, z)
# ---- Bw: bowling alley, lanes run north (+y), approach at y 0, seating at y -4
box((22, 34, 0.06), Bw + V(0, 8, 0), M("#9a7aa8", "planks", scale=0.6), bevel=0, name="floor")
box((22, 0.3, 5), Bw + V(0, 24, 0), M("#4a3f8a"), bevel=0, name="back")
for s in (-1, 1): box((0.3, 34, 5), Bw + V(s * 11, 8, 0), M("#5a4a9a"), bevel=0, name="side")
box((22, 34, 0.2), Bw + V(0, 8, 5), M("#3a3270"), bevel=0, name="ceil")
for k in range(8):
    x = -7.7 + k * 2.2
    box((1.1, 18, 0.08), Bw + V(x, 10.6, 0.06), M("#d9b27a", "wood"), bevel=0, name="lane")
    for sx in (-0.75, 0.75): box((0.35, 18, 0.05), Bw + V(x + sx, 10, 0.03), M("#2b2d33", "metal"), bevel=0, name="gutter")
    for j, (px, py) in enumerate([(0, 0), (-0.15, 0.25), (0.15, 0.25), (-0.3, 0.5), (0, 0.5), (0.3, 0.5)]):
        cyl(0.06, 0.38, Bw + V(x + px, 18.4 + py, 0.1), M("#f4f4f0"), seg=10, name="pin")
    board(Bw + V(x, 23.7, 3.4), 1.6, 0.9, [str(k + 1)], col="#1f2a38", ink=("#ff7aa8",), name="lanenum")
    box((0.6, 0.9, 0.7), Bw + V(x + 1.1, 0.7, 0), M("#5a5f6a", "metal"), bevel=0.05, name="ballreturn")
    for b in range(3): ball(0.16, Bw + V(x + 0.9 + b * 0.2, 0.7, 0.86), M(["#e84393", "#1769ff", "#2e9a6a"][(k + b) % 3]), name="bball")
board(Bw + V(0, 23.7, 4.5), 9, 0.7, ["MOONLIGHT BOWL"], col="#e84393", ink=("#ffffff",))
string_lights(Bw + V(-10.8, -3, 4.6), Bw + V(10.8, -3, 4.6), n=30); string_lights(Bw + V(-10.8, 6, 4.7), Bw + V(10.8, 6, 4.7), n=30)
for k in range(5): light("POINT", Bw + V(-8 + k * 4, 2, 4.5), energy=900, color=(1, .78, 1), reach=12)
for k in range(5): light("POINT", Bw + V(-8 + k * 4, -3, 3.8), energy=700, color=(1, .85, .7), reach=10)
light("POINT", Bw + V(0, 18, 3.5), energy=500, color=(1, .9, .8), reach=10)
for k in range(4):
    box((3.2, 0.9, 0.5), Bw + V(-7 + k * 4.6, -4.4, 0), M(["#c0392b", "#2980b9", "#f1c40f", "#16a085"][k], "fabric"), bevel=0.08, name="seat")
    box((3.2, 0.25, 1.0), Bw + V(-7 + k * 4.6, -4.9, 0), M("#241d3d", "fabric"), bevel=0.08, name="seatback")
for x in (-10.2, 10.2): plant(Bw + V(x, -3, Z), h=1.6, seed=int(x + 40))
score = board(Bw + V(-4.4, 21, 3.0), 3, 1.2, ["STRIKE!"], col="#f2c230", ink=("#1f2a38",), name="strike"); show_at(score, W(14, "Three"), None)
you = char("you", Bw + V(-4.4, -0.6, Z), face=1, expr="happy")
cute = char("cute", Bw + V(4.4, -0.6, Z), face=-1, expr="neutral")
p1 = char("pal1", Bw + V(-5.8, -3.2, Z), face=1, expr="laugh"); p2 = char("pal2", Bw + V(-3.2, -3.4, Z), face=-1, expr="happy")
p1.say(0, l[1]); p1.gesture(0.3, l[1], "raise"); p2.gesture(0.8, l[1], "point")
fans = crowd_fill(Bw + V(6.5, -3.6, Z), ["crowd_%02d" % i for i in range(1, 6)], area=(5, 1.2), seed=3)
lanes = crowd_fill(Bw + V(-9.6, 2, Z), ["crowd_%02d" % i for i in range(6, 9)], area=(1.0, 5), seed=8) + crowd_fill(Bw + V(9.6, 2, Z), ["crowd_%02d" % i for i in range(9, 12)], area=(1.0, 5), seed=9)
liven(fans + lanes + [p1, p2], 0, T.dur, seed=4)
cute.expr(W(0, "looking"), "happy"); cute.gesture(W(0, "looking"), l[1], "wave")
you.expr(W(1, "meet"), "shocked"); you.tilt(W(1, "floor"), l[2], -12); you.gesture(W(1, "caught"), l[2], "cover"); you.gag(W(1, "stealing"), l[2] + 0.6, "sweat")
you.expr(W(2, "dangerous"), "worried")
you.tilt(l[13], l[13] + 0.3, 0); you.expr(W(13, "look"), "determined"); you.expr(W(13, "smile"), "grin")
cute.expr(W(13, "smile"), "grin"); cute.walk(l[14], W(14, "joke"), Bw + V(-2.6, -0.4, Z)); cute.say(W(14, "terrible"), l[15]); cute.gesture(W(14, "joke"), l[15], "shrug")
you.expr(W(14, "joke"), "laugh"); you.gesture(W(15, "hold"), W(15, "want"), "point")
ph = phone_in_hand(you); show_at(ph, W(15, "NEAR") - 0.1, None); you.expr(W(15, "NEAR"), "grin")
# ---- Lb: the 1989 study room
box((14, 12, 0.06), Lb, M("#b8a07a", "planks", scale=0.5), bevel=0, name="lab_floor")
box((14, 0.3, 4.4), Lb + V(0, 5, 0), M("#e6ecef"), bevel=0, name="lab_wall")
for s in (-1, 1): box((0.3, 12, 4.4), Lb + V(s * 7, 0, 0), M("#dfe6ea"), bevel=0, name="lab_side")
box((14, 12, 0.2), Lb + V(0, 0, 4.4), M("#f4f4f0"), bevel=0, name="lab_ceil")
board(Lb + V(0, 4.8, 3.5), 5.6, 0.7, ["LOOKING AND LOVING · 1989"], col="#1f2a38", ink=("#ffd86b",))
for k in range(3): light("POINT", Lb + V(-3.5 + k * 3.5, 0, 4.0), energy=380, color=(1, .93, .82), reach=9)
for x in (-6.0, 6.0): plant(Lb + V(x, 4.2, Z), h=1.5, seed=int(x + 5))
timer = board(Lb + V(0, 4.8, 1.8), 2.6, 1.2, ["2:00"], col="#c0392b", ink=("#ffffff",), name="timer"); show_at(timer, W(5, "two"), None); pop_in(timer, W(5, "two"))
hands = board(Lb + V(-3.8, 4.8, 1.8), 2.6, 1.0, ["LOOK AT HANDS"], col="#2980b9", ink=("#ffffff",), name="hands")
blinks = board(Lb + V(3.8, 4.8, 1.8), 2.6, 1.0, ["COUNT BLINKS"], col="#16a085", ink=("#ffffff",), name="blinks")
show_at(hands, W(6, "hands"), None); pop_in(hands, W(6, "hands")); show_at(blinks, W(6, "blinks"), None); pop_in(blinks, W(6, "blinks"))
aff = board(Lb + V(0, 4.8, 0.6), 3.4, 0.7, ["MORE AFFECTION"], col="#e84393", ink=("#ffffff",), name="aff"); show_at(aff, W(9, "stronger"), None); pop_in(aff, W(9, "stronger"))
prof = char("prof", Lb + V(-3.2, 2.6, Z), face=1, expr="smug")
prof.say(l[3], l[4]); prof.gesture(W(3, "tested"), W(3, "look"), "raise"); prof.gesture(W(3, "look"), l[4], "point")
prof.gesture(W(4, "strangers"), l[5], "hips"); prof.expr(W(9, "stronger"), "grin"); prof.gesture(W(11, "why"), W(11, "close"), "raise")
pa = char("a", Lb + V(-1.2, 1.0, Z), face=1, expr="neutral"); pb = char("b", Lb + V(1.2, 1.0, Z), face=-1, expr="neutral")
for p in (pa, pb): p.hide(0.0); p.show(l[4] - 0.05)
pa.expr(W(4, "Never"), "worried"); pb.expr(W(4, "Never"), "worried")
pa.expr(W(5, "stare"), "determined"); pb.expr(W(5, "stare"), "determined")
pa.gag(W(7, "forever"), l[8], "sweat"); pb.expr(W(7, "forever"), "dizzy")
pa.expr(W(9, "affection"), "happy"); pb.expr(W(9, "affection"), "happy"); pb.gag(W(9, "affection"), l[10], "heart")
pa.expr(W(10, "looking"), "grin"); pb.expr(W(12, "brain"), "laugh")
obs = crowd_fill(Lb + V(5.4, 3.8, Z), ["crowd_%02d" % i for i in range(12, 16)], area=(1.0, 0.8), seed=4); liven(obs, l[3], l[13], seed=3)
R = "story_room"
cams = [
 (0.0, W(0, "stranger"), P_(Bw, -2, 4, 1.6), dict(size="wide", yaw=180, dist=9), "hook"),
 (W(0, "stranger"), l[1], cute, dict(size="medium", yaw=-25, dist=2.8), "push"),
 (l[1], W(1, "floor"), you, dict(size="mcu", yaw=25, dist=1.8), "push"),
 (W(1, "floor"), W(1, "caught"), P_(Bw, -4.4, -0.6, 0.4), dict(size="medium", yaw=10, dist=2.8, height="high"), "push"),
 (W(1, "caught"), l[2], you, dict(size="cu", yaw=-15, dist=1.1), "push"),
 (l[2], W(2, "Eye"), P_(Bw, -4.5, -3.3, 1.3), dict(size="medium", yaw=-20, dist=3.0), "arc"),
 (W(2, "Eye"), l[3], cute, dict(size="medium", yaw=-60, dist=2.6), "push"),
 (l[3], W(3, "tested"), P_(Lb, 0, 3, 2.6), dict(size="wide", yaw=0, dist=8), "push"),
 (W(3, "tested"), l[4], prof, dict(size="medium", yaw=-25, dist=2.8), "push"),
 (l[4], W(4, "Never"), P_(Lb, 0, 1.0, 1.3), dict(size="wide", yaw=15, dist=5), "arc"),
 (W(4, "Never"), l[5], pb, dict(size="mcu", yaw=35, dist=1.9), "push"),
 (l[5], W(5, "two"), pa, dict(size="mcu", yaw=-60, dist=2.0), "push"),
 (W(5, "two"), l[6], P_(Lb, 0, 4.8, 2.4), dict(size="medium", yaw=0, dist=4.0), "push"),
 (l[6], W(6, "blinks"), P_(Lb, -3.8, 4.8, 2.3), dict(size="medium", yaw=-15, dist=3.6), "push"),
 (W(6, "blinks"), l[7], P_(Lb, 3.8, 4.8, 2.3), dict(size="medium", yaw=15, dist=3.6), "push"),
 (l[7], W(7, "Try"), P_(Lb, 0, 1.0, 1.3), dict(size="medium", yaw=90, dist=4.0), "orbit"),
 (W(7, "Try"), l[8], pb, dict(size="cu", yaw=40, dist=1.2), "push"),
 (l[8], l[9], P_(Lb, 0, 1.5, 1.6), dict(size="wide", yaw=-25, dist=6.5), "arc"),
 (l[9], W(9, "person"), P_(Lb, 0, 4.8, 1.1), dict(size="medium", yaw=0, dist=4.0), "push"),
 (W(9, "person"), l[10], pb, dict(size="mcu", yaw=30, dist=1.9), "push"),
 (l[10], W(10, "flirting"), pa, dict(size="mcu", yaw=-35, dist=1.9), "push"),
 (W(10, "flirting"), l[11], P_(Lb, 0, 1.0, 1.4), dict(size="wide", yaw=-90, dist=4.2), "orbit"),
 (l[11], W(11, "close"), prof, dict(size="medium", yaw=20, dist=2.8), "push"),
 (W(11, "close"), l[12], P_(Lb, 0, 3, 2.2), dict(size="wide", yaw=-10, dist=8), "crane"),
 (l[12], l[13], pb, dict(size="medium", yaw=35, dist=2.6), "push"),
 (l[13], W(13, "away"), you, dict(size="mcu", yaw=-25, dist=1.8), "push"),
 (W(13, "away"), W(13, "smile"), cute, dict(size="mcu", yaw=25, dist=1.8), "push"),
 (W(13, "smile"), l[14], you, dict(size="medium", yaw=50, dist=3.0), "push"),
 (l[14], W(14, "ball"), P_(Bw, -4.4, 21, 3.0), dict(size="medium", yaw=0, dist=7), "push"),
 (W(14, "ball"), l[15], P_(Bw, -3.5, -0.5, 1.4), dict(size="medium", yaw=-30, dist=4.0), "arc"),
 (l[15], W(15, "NEAR"), you, dict(size="mcu", yaw=-20, dist=1.9), "push"),
 (W(15, "NEAR"), T.dur + 0.15, P_(Bw, -3.5, -0.5, 1.4), dict(size="wide", yaw=160, dist=7), "orbit"),
]
for i, (t0, t1, at, kw, mv) in enumerate(cams):
    kw.setdefault("height", "chest"); c = Cam(t0, t1, at, into="cut", look=R, name="s%02d" % i, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.2)
    elif mv == "arc": c.arc(14)
    elif mv == "crane": c.crane(6)
    elif mv == "orbit": c.orbit(-14)
ink_outlines()
