# NEAR: They Already Like You (Curtis & Miller 1986, JPSP: people led to believe a partner liked them disclosed more,
# disagreed less, had a warmer tone, and the partner then liked them more). House-party kitchen + lab.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Hp, Lb = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
l = [L(i)[0] for i in range(16)]
# ---- Hp: house-party kitchen opening onto a living room
box((18, 16, 0.06), Hp + V(0, 2, 0), M("#c8b48c", "planks", scale=0.5), bevel=0, name="floor")
box((18, 0.3, 4.0), Hp + V(0, 10, 0), M("#dfe8e3"), bevel=0, name="back")
for s in (-1, 1): box((0.3, 16, 4.0), Hp + V(s * 9, 2, 0), M("#f1e6d2"), bevel=0, name="side")
box((18, 16, 0.2), Hp + V(0, 2, 4.0), M("#f4f4f0"), bevel=0, name="ceil")
for x in range(-7, 8, 2):
    box((1.9, 0.7, 0.9), Hp + V(x, 9.5, 0), M("#2f6f8a", "wood"), bevel=0.02, name="cab_lo")
    box((1.9, 0.5, 0.9), Hp + V(x, 9.6, 2.3), M("#2f6f8a", "wood"), bevel=0.02, name="cab_hi")
box((16, 0.75, 0.05), Hp + V(0, 9.5, 0.9), M("#e9e2d6", "stone"), bevel=0, name="worktop")
box((1.2, 0.8, 2.2), Hp + V(-8, 9.4, 0), M("#c8ccd2", "metal"), bevel=0.04, name="fridge")
isl = box((3.4, 1.3, 0.95), Hp + V(0, 1, 0), M("#5a3a24", "wood"), bevel=0.03, name="island")
box((3.6, 1.5, 0.05), Hp + V(0, 1, 0.95), M("#f4f4f0", "stone"), bevel=0, name="island_top")
for k, (x, c) in enumerate([(-1.1, "#e8562a"), (0.0, "#f2c230"), (1.1, "#2e9a6a")]):
    cyl(0.22, 0.12, Hp + V(x, 1, 1.0), M(c), seg=16, name="bowl")
    for j in range(5): ball(0.05, Hp + V(x - 0.1 + j * 0.05, 1 + (j % 2) * 0.05, 1.12), M("#f4d27a"), name="chip")
for j in range(6): cyl(0.04, 0.16, Hp + V(-1.5 + j * 0.25, 1.4, 1.0), M(["#c0392b", "#2980b9", "#16a085"][j % 3]), seg=10, name="cup")
lbl = board(Hp + V(1.1, 0.4, 1.0), 0.5, 0.22, ["SALSA"], col="#f4f4f0", ink=("#1f2a38",))
string_lights(Hp + V(-8.5, 6, 3.7), Hp + V(8.5, 6, 3.7), n=26); string_lights(Hp + V(-8.5, 0, 3.7), Hp + V(8.5, 0, 3.7), n=26)
for x in (-8.3, 8.3): plant(Hp + V(x, 4, Z), h=1.7, seed=int(x + 20))
poster(Hp + V(5, 9.83, 2.0), w=1.2, h=0.9, col="#e84393", text="")
for k in range(3): light("POINT", Hp + V(-5 + k * 5, 3, 3.5), energy=260, color=(1, .85, .65), reach=9)
banner = board(Hp + V(0, 9.8, 3.35), 4.5, 0.6, ["HAPPY BIRTHDAY JESS"], col="#e84393", ink=("#ffffff",))
you = char("you", Hp + V(-1.8, -0.7, Z), face=1, expr="neutral")
fr = char("friend", Hp + V(-0.8, -0.6, Z), face=-1, expr="happy")
chips = char("chips", Hp + V(2.3, 0.0, Z), face=-1, expr="neutral")
cupy = cyl(0.05, 0.15, Hp + V(-1.5, -0.95, 0.95), M("#c0392b"), seg=12, name="mycup")
you.walk(0.0, l[0] + 1.6, Hp + V(-1.8, -0.7, Z)); fr.gesture(l[0], l[1], "wave")
fr.walk(l[1], l[1] + 2.0, Hp + V(-8.2, 3.5, Z)); fr.hide(l[2]); you.expr(W(1, "disappeared"), "shocked")
you.expr(l[2], "worried"); you.gesture(W(2, "Holding"), W(2, "Pretending"), "hold"); you.gesture(W(2, "Pretending"), l[3], "scratch"); you.gag(W(2, "labels"), l[3], "sweat")
you.expr(W(4, "changes"), "neutral")
guests = crowd_fill(Hp + V(0, 5.5, Z), ["crowd_%02d" % i for i in range(1, 12)], area=(13, 4), seed=31)
liven(guests, 0, T.dur, seed=10)
you.expr(W(12, "try"), "determined"); you.walk(W(13, "Walk"), W(13, "Smile"), Hp + V(1.1, -0.5, Z))
you.expr(W(13, "Smile"), "grin"); you.gesture(W(13, "Ask"), W(13, "drinking"), "point"); you.say(W(13, "Ask"), l[14])
chips.expr(W(13, "drinking"), "happy"); chips.say(W(13, "drinking"), l[14] + 1.5); chips.gesture(l[14], W(14, "Best"), "raise")
you.expr(W(14, "Best"), "laugh"); chips.expr(W(14, "friend"), "laugh"); chips.gesture(W(14, "friend"), l[15], "wave")
ph = phone_in_hand(you); show_at(ph, W(15, "NEAR") - 0.1, None); you.expr(W(15, "NEAR"), "grin")
# ---- Lb: the 1986 study room
box((12, 12, 0.06), Lb, M("#b8a07a", "planks", scale=0.5), bevel=0, name="lab_floor")
box((12, 0.3, 4.2), Lb + V(0, 5, 0), M("#e6ecef"), bevel=0, name="lab_wall")
for s in (-1, 1): box((0.3, 12, 4.2), Lb + V(s * 6, 0, 0), M("#dfe6ea"), bevel=0, name="lab_side")
box((12, 12, 0.2), Lb + V(0, 0, 4.2), M("#f4f4f0"), bevel=0, name="lab_ceil")
board(Lb + V(0, 4.8, 3.2), 5.4, 0.7, ["THE LIKING EXPERIMENT · 1986"], col="#1f2a38", ink=("#ffd86b",))
box((1.6, 0.8, 0.75), Lb + V(0, 1.4, 0), M("#8a6440", "wood"), bevel=0.03, name="desk")
for k in range(3): light("POINT", Lb + V(-3 + k * 3, 0, 3.8), energy=380, color=(1, .93, .82), reach=9)
for x in (-4.6, 4.6): plant(Lb + V(x, 4.0, 0.06), h=1.5, seed=int(x + 3))
liked = board(Lb + V(-2.6, 4.8, 1.7), 2.4, 0.9, ["THEY LIKE YOU"], col="#2e9a6a", ink=("#ffffff",))
notl = board(Lb + V(2.6, 4.8, 1.7), 2.4, 0.9, ["THEY DON'T"], col="#c0392b", ink=("#ffffff",))
pop_in(liked, W(6, "liked")); show_at(liked, W(6, "liked"), None); pop_in(notl, W(6, "didn't")); show_at(notl, W(6, "didn't"), None)
rnd_b = board(Lb + V(0, 4.8, 1.0), 2.6, 0.6, ["RANDOM"], col="#f2c230", ink=("#1f2a38",), name="rnd"); show_at(rnd_b, W(7, "random") - 0.1, None)
prof = char("prof", Lb + V(-2.4, 2.6, Z), face=1, expr="smug")
prof.say(l[5], l[6] + 1); prof.gesture(W(5, "sneaky"), l[6], "raise"); prof.gesture(W(6, "secretly"), W(6, "liked"), "cover")
prof.gesture(W(7, "random"), l[8], "shrug")
pa = char("a", Lb + V(-1.4, 0.2, Z), face=1, expr="neutral"); pb = char("b", Lb + V(1.4, 0.2, Z), face=-1, expr="neutral")
for p in (pa, pb): p.hide(0.0); p.show(l[6] - 0.1)
pa.expr(l[8], "happy"); pa.say(l[9], W(10, "twist")); pa.gesture(W(9, "shared"), W(9, "disagreed"), "raise"); pa.gesture(W(9, "disagreed"), W(9, "tone"), "wave"); pa.gesture(W(9, "warmer"), l[10], "point")
pb.expr(W(9, "shared"), "neutral"); pb.expr(W(10, "liking"), "laugh"); pb.gesture(W(10, "liking"), l[11], "wave"); pa.expr(W(10, "liking"), "grin")
pb.gag(W(10, "liking"), l[11], "heart"); pa.expr(W(11, "true"), "laugh")
obs = crowd_fill(Lb + V(3.8, 3.4, Z), ["crowd_%02d" % i for i in range(12, 15)], area=(2.4, 1.0), seed=3); liven(obs, l[5], l[12], seed=2)
P_ = lambda o, x, y, z: o + V(x, y, z)
R = "story_room"
cams = [
 (0.0, W(0, "know"), P_(Hp, -1, 1, 1.7), dict(size="wide", yaw=-20, dist=8), "hook"),
 (W(0, "know"), l[1], fr, dict(size="medium", yaw=25, dist=2.8), "push"),
 (l[1], W(1, "bathroom"), you, dict(size="mcu", yaw=-30, dist=1.9), "push"),
 (W(1, "bathroom"), l[2], P_(Hp, -6, 3, 1.4), dict(size="wide", yaw=20, dist=6), "arc"),
 (l[2], W(2, "Holding"), P_(Hp, -1.2, -0.5, 1.3), dict(size="wide", yaw=15, dist=5), "push"),
 (W(2, "Holding"), W(2, "Pretending"), you, dict(size="mcu", yaw=-55, dist=1.9), "push"),
 (W(2, "Pretending"), l[3], P_(Hp, 1.1, 0.6, 1.05), dict(size="cu", yaw=-10, dist=1.2), "push"),
 (l[3], l[4], you, dict(size="medium", yaw=-45, dist=2.6), "arc"),
 (l[4], l[5], P_(Hp, 0, 4, 2.0), dict(size="wide", yaw=10, dist=10), "crane"),
 (l[5], W(5, "sneaky"), P_(Lb, 0, 3, 2.6), dict(size="wide", yaw=0, dist=7.5), "push"),
 (W(5, "sneaky"), l[6], prof, dict(size="medium", yaw=-25, dist=2.8), "push"),
 (l[6], W(6, "liked"), P_(Lb, 0, 0.5, 1.3), dict(size="wide", yaw=15, dist=5.5), "arc"),
 (W(6, "liked"), W(6, "didn't"), P_(Lb, -2.6, 4.8, 1.8), dict(size="medium", yaw=-10, dist=4.0), "push"),
 (W(6, "didn't"), l[7], P_(Lb, 2.6, 4.8, 1.8), dict(size="medium", yaw=10, dist=4.0), "push"),
 (l[7], l[8], prof, dict(size="medium", yaw=20, dist=2.8), "push"),
 (l[8], l[9], pa, dict(size="medium", yaw=-35, dist=2.6), "push"),
 (l[9], W(9, "disagreed"), P_(Lb, 0, 0.2, 1.3), dict(size="wide", yaw=-20, dist=4.6), "arc"),
 (W(9, "disagreed"), W(9, "tone"), pb, dict(size="medium", yaw=35, dist=2.6), "push"),
 (W(9, "tone"), l[10], pa, dict(size="mcu", yaw=-20, dist=1.9), "push"),
 (l[10], W(10, "liking"), P_(Lb, 0, 0.2, 1.3), dict(size="wide", yaw=25, dist=5), "arc"),
 (W(10, "liking"), l[11], pb, dict(size="mcu", yaw=25, dist=1.9), "push"),
 (l[11], l[12], P_(Lb, 0, 1, 2.0), dict(size="wide", yaw=-10, dist=7.5), "crane"),
 (l[12], W(13, "Walk"), you, dict(size="medium", yaw=-30, dist=2.8), "push"),
 (W(13, "Walk"), W(13, "Smile"), P_(Hp, 0, 0, 1.4), dict(size="wide", yaw=-15, dist=6), "arc"),
 (W(13, "Smile"), W(13, "Ask"), you, dict(size="mcu", yaw=-40, dist=1.9), "push"),
 (W(13, "Ask"), l[14], P_(Hp, 1.7, -0.3, 1.4), dict(size="medium", yaw=-10, dist=3.6), "push"),
 (l[14], W(14, "Best"), chips, dict(size="medium", yaw=30, dist=2.6), "push"),
 (W(14, "Best"), l[15], P_(Hp, 1.7, -0.3, 1.4), dict(size="medium", yaw=-35, dist=3.4), "arc"),
 (l[15], W(15, "NEAR"), P_(Hp, 0, 3, 2.0), dict(size="wide", yaw=15, dist=10), "crane"),
 (W(15, "NEAR"), T.dur + 0.15, you, dict(size="medium", yaw=-20, dist=3.2), "orbit"),
]
for i, (t0, t1, at, kw, mv) in enumerate(cams):
    c = Cam(t0, t1, at, height="chest", into="cut", look=R, name="s%02d" % i, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.2)
    elif mv == "arc": c.arc(14)
    elif mv == "crane": c.crane(6)
    elif mv == "orbit": c.orbit(-14)
ink_outlines()
