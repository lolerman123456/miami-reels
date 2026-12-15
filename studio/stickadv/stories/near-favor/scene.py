# NEAR: Ask For A Favor (the Ben Franklin Effect; Jecker & Landy 1969). Modern: a gym, a psychology lab.
from studio import *
from modern import *
from modern_look import *
modern_look()
G, E = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
l1, l2, l3, l4, l5 = (L(i)[0] for i in range(1, 6))
# ---- G: a modern gym (rubber floor, mirror wall, bench press, racks, treadmills, big windows)
box((20, 16, 0.06), G, M("#2b2e34", "paint", var=0.04), bevel=0, name="floor")
box((20, 0.3, 5), G + V(0, 7, 0), M("#e8eaf0"), bevel=0, name="wall")
box((14, 0.08, 2.6), G + V(-1, 6.82, 0.4), M("#cfe6ff", "glass"), bevel=0, name="mirror")
box((0.3, 16, 5), G + V(-10, 0, 0), M("#d6d9e0"), bevel=0, name="sidewall")
text3d("NEAR FITNESS", G + V(-1, 6.8, 3.8), size=0.7, mat=M("#1769ff", emit=0.3), depth=0.03)
bench = box((0.5, 1.6, 0.45), G + V(0, 1.0, Z), M("#1f2a38"), bevel=0.05, name="bench")
for x in (-0.8, 0.8): box((0.12, 0.12, 1.5), G + V(x, 0.2, Z), M("#5d6672", "metal"), bevel=0, name="rack")
bar = group([cyl(0.03, 2.2, G + V(0, 0.2, 1.3), M("#c8ccd2", "metal", rough=0.3), axis="X", origin="center", seg=10, name="bar"),
             cyl(0.28, 0.12, G + V(-0.95, 0.2, 1.3), M("#141418"), axis="X", origin="center", seg=20, name="plate"),
             cyl(0.28, 0.12, G + V(0.95, 0.2, 1.3), M("#141418"), axis="X", origin="center", seg=20, name="plate")], "barbell", at=G + V(0, 0.2, 1.3))
for k in range(3):
    x = 4.5 + k * 1.9
    box((0.9, 2.0, 0.25), G + V(x, 4.4, Z), M("#1f2a38"), bevel=0.05, name="treadmill")
    box((0.9, 0.1, 1.3), G + V(x, 5.4, Z), M("#5d6672", "metal"), bevel=0.02, name="console")
for k in range(6): cyl(0.13, 0.35, G + V(-7 + k * 0.6, 5.8, 0.9), M("#141418"), axis="X", origin="center", seg=12, name="dumbbell")
box((4.2, 0.6, 0.9), G + V(-5.5, 5.8, Z), M("#5d6672", "metal"), bevel=0.03, name="dbrack")
for k in range(4): light("AREA", G + V(-6 + k * 4, 2, 4.8), energy=300, color=(1, .97, .92), radius=2.5, reach=16)
you = char("you", G + V(-0.6, -0.4, Z), face=1, expr="neutral")
buddy = char("buddy", G + V(1.6, -0.6, Z), face=-1, expr="neutral")
you.say(0.2, 1.6); you.gesture(0.3, 1.8, "point"); buddy.expr(1.0, "happy"); buddy.gesture(1.2, 2.3, "raise")
gym_ppl = [char("crowd_%02d" % (i + 1), G + V(x, y, Z), face=f, expr="neutral") for i, (x, y, f) in enumerate([(4.5, 3.2, 1), (6.4, 3.3, -1), (-6.0, 4.6, 1)])]
for p in [you, buddy] + gym_ppl: p.hide(l1)
# ---- E: a psychology lab (1969): a desk, a chalkboard, prize money
box((14, 12, 0.06), E, M("#8a6440", "planks", scale=0.5), bevel=0, name="lab_floor")
box((14, 0.3, 5), E + V(0, 5, 0), M("#d9c9b0"), bevel=0, name="lab_wall")
box((6, 0.1, 2.4), E + V(0, 4.82, 1.6), M("#23342c"), bevel=0.03, name="chalkboard")
text3d("PSYCH LAB  1969", E + V(0, 4.74, 3.5), size=0.48, mat=M("#f4f4f0"), depth=0.02)
fx = text3d("THE BEN FRANKLIN EFFECT", E + V(0, 4.74, 2.5), size=0.38, mat=M("#ffd86b", emit=0.6), depth=0.02)
show_at(fx, l4, None)
desk = box((3.2, 1.2, 0.85), E + V(0, 1.6, Z), M("#5a3a24", "wood"), bevel=0.04, name="desk")
cash = group([box((0.36, 0.18, 0.06), E + V(-0.4 + k * 0.4, 1.4, 0.92 + 0.07 * (k % 2)), M("#7BC47F"), bevel=0.01, name="cash") for k in range(3)], "cash", at=E + V(0, 1.4, 0.92))
prof = char("prof", E + V(0.2, 2.6, Z), face=-1, expr="smug"); prof.hide(0.0); prof.show(l1 - 0.15)
s1 = char("crowd_04", E + V(-1.6, 0.0, Z), face=1, expr="neutral"); s1.hide(0.0); s1.show(l1 - 0.15)
s2 = char("crowd_05", E + V(1.8, 0.0, Z), face=-1, expr="neutral"); s2.hide(0.0); s2.show(l1 - 0.15)
key_move(cash, W(2, "won") - 0.1, W(2, "Then"), to=E + V(-1.2, 0.6, 0.92), kind="inout")
s1.expr(W(2, "won"), "grin"); s2.expr(W(2, "won"), "grin")
prof.say(W(2, "asked") - 0.1, L(2)[1]); prof.gesture(W(2, "asked"), L(2)[1], "reach")
key_move(cash, W(2, "back") - 0.1, L(2)[1], to=E + V(0, 1.4, 0.92), kind="inout")
s1.gesture(W(2, "back") - 0.2, L(2)[1], "hold")
s1.expr(l3 + 0.1, "happy"); s1.gag(W(3, "liked"), l4, "heart"); s2.expr(l3 + 0.1, "smug")
prof.expr(l3, "happy"); s1.expr(l4, "laugh")
for p in (prof, s1, s2): p.hide(l5)
# ---- back at the gym: the spot, then NEAR
you2 = char("you", G + V(-0.6, -0.4, Z), face=1, expr="happy"); you2.hide(0.0); you2.show(l5 - 0.15)
bud2 = char("buddy", G + V(1.6, -0.6, Z), face=-1, expr="laugh"); bud2.hide(0.0); bud2.show(l5 - 0.15)
bud2.gesture(l5 + 0.1, W(5, "Then"), "raise"); you2.expr(W(5, "NEAR"), "grin")
ph = phone_in_hand(you2, side=1); show_at(ph, W(5, "NEAR") - 0.15, None)
for i, (x, y, f) in enumerate([(4.5, 3.2, -1), (6.4, 3.3, -1), (-6.0, 4.6, 1)]):
    g2 = char("crowd_%02d" % (i + 1), G + V(x, y, Z), face=f, expr="happy"); g2.hide(0.0); g2.show(l5 - 0.15)
    g2.gesture(W(5, "around") - 0.2 + i * 0.1, T.dur + 1, "wave")

P_ = lambda o, x, y, z: o + V(x, y, z)
S = "story_day"
Cam(0.0, l1, P_(G, 0.5, -0.5, 1.3), size="wide", height="chest", yaw=0, dist=6.0, look=S, name="hook").hook(0.9).arc(-10)
Cam(l1, l2, P_(E, 0, 4.8, 2.9), size="wide", height="chest", yaw=0, dist=7.5, pitch=4, into="cut", look=S, name="board").push(0.25)
Cam(l2, W(2, "Then"), P_(E, -0.6, 0.8, 1.2), size="wide", height="chest", yaw=-20, dist=5.2, look=S, name="won").arc(10)
Cam(W(2, "Then"), l3, prof, size="medium", height="chest", yaw=-15, into="cut", look=S, name="favor").push(0.2)
Cam(l3, l4, P_(E, 0, 0.4, 1.3), size="wide", height="chest", yaw=0, dist=8.0, into="cut", look=S, name="compare").track(0.8)
Cam(l4, l5, P_(E, 0, 4.8, 2.6), size="wide", height="chest", yaw=0, dist=8.5, look=S, name="effect").push(0.3)
Cam(l5, W(5, "Then"), P_(G, 0.5, -0.5, 1.3), size="wide", height="chest", yaw=10, dist=5.5, into="cut", look=S, name="spot").orbit(-12)
Cam(W(5, "Then"), T.dur + 0.15, P_(G, 1.5, 1.2, 1.4), size="wide", height="chest", yaw=-8, dist=8.0, look=S, name="end").pull(0.2)
ink_outlines()
