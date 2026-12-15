# NEAR: Just Keep Showing Up (the Mere-Exposure Effect; Moreland & Beach 1992). Modern: a coffee shop, a lecture hall.
from studio import *
from modern import *
from modern_look import *
modern_look()
K, C = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
l1, l2, l3, l4, l5, l6 = (L(i)[0] for i in range(1, 7))
# ---- K: a coffee shop (back wall with a menu board, counter, espresso machine, big street window)
box((16, 14, 0.06), K + V(0, 0, 0), M("#8a6440", "planks", scale=0.5), bevel=0, name="floor")
box((16, 0.3, 4.5), K + V(0, 6, 0), M("#e8dcc8", "paint", var=0.05), bevel=0, name="backwall")
box((0.3, 14, 4.5), K + V(-8, 0, 0), M("#d9c9b0"), bevel=0, name="sidewall")
box((6, 0.1, 1.6), K + V(-2, 5.8, 2.3), M("#1f2a38"), bevel=0.02, name="menu")
for k, t in enumerate(("LATTE  5", "COLD BREW  4", "MATCHA  6")):
    text3d(t, K + V(-2, 5.72, 3.55 - k * 0.45), size=0.28, mat=M("#ffffff", emit=0.4), depth=0.01)
box((7, 1.2, 1.05), K + V(-1, 3.6, Z), M("#5a3a24", "wood"), bevel=0.04, name="counter")
box((7.2, 1.35, 0.1), K + V(-1, 3.6, 1.1), M("#e6e2da", "stone"), bevel=0.02, name="countertop")
box((1.0, 0.6, 0.7), K + V(-2.5, 3.6, 1.2), M("#c8ccd2", "metal", rough=0.3), bevel=0.06, name="espresso")
for k in range(5): cyl(0.07, 0.14, K + V(0.2 + k * 0.3, 3.4, 1.2), M(["#f4f4f0", "#1769ff", "#e8562a"][k % 3]), seg=10, name="cup")
for (x, y) in [(-5, -1), (2.5, -1.5), (5, 1.5)]:
    cyl(0.45, 0.06, K + V(x, y, 0.75), M("#f4f4f0"), seg=20, name="table"); cyl(0.05, 0.75, K + V(x, y, Z), M("#2b3038"), seg=8, name="leg")
for x in (-6.5, 6.5): cyl(0.4, 0.5, K + V(x, 5, Z), M("#5d6672"), seg=14, name="pot"); tree(K + V(x, 5, 0.56), kind="round", h=1.6, seed=int(x + 50))
for k in range(6): ball(0.12, K + V(-5 + k * 2, 2.5, 3.9), M("#ffd86b", emit=4), seg=10, name="pendant")
light("POINT", K + V(0, 1, 3.6), energy=500, color=(1, .85, .65), reach=14)
barista = char("barista", K + V(-1.0, 4.3, Z), face=1, expr="happy")
you = char("you", K + V(1.2, 1.9, Z), face=-1, expr="smug")
bar_ppl = [char("crowd_%02d" % (i + 1), K + V(x, y, Z), face=f, expr="happy") for i, (x, y, f) in enumerate([(-5.6, -1.6, 1), (-4.3, -0.5, -1), (2.0, -2.2, 1), (5.4, 0.8, -1)])]
you.gesture(0.2, 1.2, "wave"); barista.gesture(0.5, 1.6, "wave"); barista.say(0.4, 1.8); barista.expr(1.0, "grin")
for p in [barista, you] + bar_ppl: p.hide(l1)
# ---- C: a big modern lecture hall (tiered rows, a projector screen)
for r in range(6):
    box((22, 2.0, 0.45 * r + 0.06), C + V(0, -2 - r * 2.0, 0), M("#5d6672"), bevel=0, name="tier")
    box((20, 0.5, 0.75), C + V(0, -1.4 - r * 2.0, 0.45 * r + 0.06), M("#8a6440", "wood"), bevel=0.02, name="desk")
box((26, 0.3, 9), C + V(0, 3.2, 0), M("#e8eaf0"), bevel=0, name="front_wall")
scr = box((9, 0.1, 4.6), C + V(0, 3.0, 2.6), M("#ffffff", emit=0.35), bevel=0.02, name="screen")
text3d("PSYCH 101", C + V(0, 2.9, 5.6), size=0.9, mat=M("#1769ff", emit=0.3), depth=0.03)
text3d("UNIVERSITY OF PITTSBURGH  1992", C + V(0, 2.9, 4.4), size=0.42, mat=M("#1f2a38"), depth=0.02)
for x in (-11, 11): box((0.3, 14, 9), C + V(x, -6, 0), M("#d6d9e0"), bevel=0, name="sidewall")
for k in range(4): light("AREA", C + V(-6 + k * 4, -5, 8.5), energy=400, color=(1, .97, .9), radius=3, reach=20, rot=(0, 0, 0))
studs = []
r_ = rnd(11)
for i in range(16):
    row, col = i // 4, i % 4
    zr = 0.45 * (row + 1) + 0.06
    x = -7.5 + col * 4.6 + r_.uniform(-0.6, 0.6)
    p = char("crowd_%02d" % (i + 1), C + V(x, -3.6 - row * 2.0, zr), face=1 if x < 0 else -1, expr="neutral")
    p.hide(0.0); p.show(l1 - 0.15); studs.append(p)
four = []
for k, (nm, n) in enumerate([("w0", 0), ("w5", 5), ("w10", 10), ("w15", 15)]):
    p = char(nm, C + V(-4.5 + k * 3.0, 0.9, Z), face=1 if k < 2 else -1, expr="neutral")
    p.hide(0.0); p.show(l1 - 0.15); four.append(p)
    lab = group([box((1.1, 0.1, 0.8), C + V(-4.5 + k * 3.0, 0.6, 2.25), M("#1f2a38"), bevel=0.03, name="lab"),
                 text3d(str(n) + "x", C + V(-4.5 + k * 3.0, 0.68, 2.65), size=0.45, mat=M("#ffd86b", emit=0.6), depth=0.02, rot=(90, 0, 180))], "label")
    show_at(lab, W(3, "One") - 0.1 + k * 0.9, l5)
for p in four: p.expr(l2, "neutral"); p.gesture(l2 + 0.1, l3, "hold")
four[3].expr(l4 + 0.2, "grin"); four[3].gag(W(4, "most"), l5, "heart"); four[0].expr(l4 + 0.2, "sad")
for i, p in enumerate(studs):
    p.expr(W(4, "liked") + (i % 5) * 0.05, "happy"); p.gesture(W(4, "most") + (i % 4) * 0.1, l5, "point" if i % 3 == 0 else "raise")
for p in studs + four: p.hide(l6)
# ---- back to the coffee shop: you are the regular now; NEAR shows who else is
you2 = char("you", K + V(1.2, 1.9, Z), face=-1, expr="happy"); you2.hide(0.0); you2.show(l6 - 0.15)
bar2 = char("barista", K + V(-1.0, 4.3, Z), face=1, expr="grin"); bar2.hide(0.0); bar2.show(l6 - 0.15); bar2.gesture(l6 + 0.2, l6 + 1.6, "wave")
reg = char("w15", K + V(3.2, 0.6, Z), face=-1, expr="happy"); reg.hide(0.0); reg.show(W(6, "NEAR") - 0.1); reg.gesture(W(6, "keeps"), T.dur + 1, "wave")
ph = phone_in_hand(you2, side=-1); show_at(ph, W(6, "NEAR") - 0.15, None)
you2.expr(W(6, "showing"), "grin"); you2.gesture(W(6, "showing"), T.dur + 1, "wave")

P_ = lambda o, x, y, z: o + V(x, y, z)
I = "story_day"
Cam(0.0, l1, P_(K, 0, 2.4, 1.3), size="wide", height="chest", yaw=-10, dist=6.2, look=I, name="hook").hook(0.9).arc(-12)
Cam(l1, W(1, "sent"), P_(C, 0, 2.9, 4.0), size="wide", height="chest", yaw=0, dist=12, pitch=4, into="cut", look=I, name="screen").push(0.25)
Cam(W(1, "sent"), l2, P_(C, 0, -5, 1.8), size="set", yaw=180, dist=7.0, pitch=-22, z=5.0, look=I, name="hall").crane(-5)
Cam(l2, l3, four[3], size="medium", height="chest", yaw=160, look=I, name="sit").push(0.2)
Cam(l3, l4, P_(C, 0, 0.9, 1.4), size="wide", height="chest", yaw=180, dist=2.0, lens=13, into="cut", look=I, name="four").track(1.2)
Cam(l4, W(4, "They"), four[3], size="mcu", height="eye", yaw=-170, into="cut", look=I, name="winner").push(0.3)
Cam(W(4, "They"), l5, P_(C, 0, -6, 2.0), size="set", yaw=180, dist=8.5, pitch=-14, z=3.2, look=I, name="crowd").orbit(-10)
Cam(l5, l6, P_(C, 4.5, 0.9, 1.4), size="medium", height="chest", yaw=160, dist=1.9, look=I, name="effect").arc(12)
Cam(l6, T.dur + 0.15, P_(K, 1.8, 1.6, 1.3), size="wide", height="chest", yaw=-15, dist=6.0, into="cut", look=I, name="regular").pull(0.25)
ink_outlines()
