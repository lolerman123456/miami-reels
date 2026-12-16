# TruLoader: The No Zone (FMCSA "No-Zone": truck blind spots front ~20 ft, rear ~30 ft, both sides, biggest on the right).
# Glow look: a downtown intersection at rush hour + an empty lot where the blind spots light up red.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Dt, Zn = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
l = [L(i)[0] for i in range(13)]
# ---- Dt: downtown intersection (N-S avenue, E-W cross street at y=14)
mroad(Dt, length=200, width=12)
box((200, 12, 0.05), Dt + V(0, 14, 0.005), M("#3a3d44"), bevel=0, name="cross")
for x in range(-5, 6, 2): box((1.0, 3.2, 0.07), Dt + V(x, 6.2, 0), M("#f4f4f0"), bevel=0, name="zebra")
for y in range(9, 20, 2): box((3.2, 1.0, 0.07), Dt + V(-8.5, y, 0), M("#f4f4f0"), bevel=0, name="zebra2")
city_block(Dt, side=1, n=8, y0=-70, step=13, seed=11); city_block(Dt, side=-1, n=8, y0=-70, step=13, seed=23)
street_dressing(Dt, y0=-30, y1=5, side=1, x=7.5, seed=5); street_dressing(Dt, y0=-30, y1=5, side=-1, x=-7.5, seed=6)
for (x, y) in [(7.2, 7.5), (-7.2, 7.5), (7.2, 20.5), (-7.2, 20.5)]:
    cyl(0.1, 4.2, Dt + V(x, y, 0), M("#2b2b33", "metal"), name="tl_pole")
    box((0.5, 0.4, 1.3), Dt + V(x, y - 0.3, 4.0), M("#1b1b1f"), bevel=0.04, name="tl_head")
    ball(0.15, Dt + V(x, y - 0.52, 4.95), M("#ff3b2f", emit=2.5), name="tl_red")
    ball(0.15, Dt + V(x, y - 0.52, 4.25), M("#2ee66b", emit=0.4), name="tl_green")
for x in (-9, 9): nature(Dt + V(x, -12, 0.17), size=(2.2, 30), n=80, seed=int(x + 50))
for y in (-24, -12, 0): tree(Dt + V(9.5, y, 0.17), kind="round", h=4.2, seed=int(y + 9)); tree(Dt + V(-9.5, y, 0.17), kind="round", h=4.2, seed=int(y + 19))
bb = group([box((8, 0.4, 3.4), Dt + V(-4, 34, 9), M("#1769ff"), bevel=0.05, name="bb"),
            text3d("CHECK YOUR MIRRORS", Dt + V(-4, 33.75, 10.4), size=0.7, mat=M("#ffffff", emit=0.8), depth=0.03),
            text3d("TRUCKS CAN'T SEE YOU", Dt + V(-4, 33.75, 9.4), size=0.55, mat=M("#ffd86b", emit=0.8), depth=0.03)], "bb")
cyl(0.25, 9, Dt + V(-4, 34.2, 0), M("#8d939b", "metal"), name="bbpole")
skyline(Dt, n=34, dist=(170, 250), seed=3, color="#b9a3c9"); mountains(Dt, n=8, seed=4); toon_clouds(Dt, seed=5)
truck = semi(Dt + V(2.8, -10, Z), rot=180, cab="#e8562a")
key_move(truck, 0.0, l[2], to=Dt + V(2.8, -6, Z), kind="out")
key_move(truck, l[11], l[11] + 3.0, to=Dt + V(9, 10, Z), rot=(0, 0, 90), kind="ease")
silver = car(Dt + V(5.9, -26, Z), rot=180, col="#c8ccd2")
key_move(silver, l[3], l[4], to=Dt + V(5.9, -3.5, Z), kind="out")
key_move(silver, W(9, "scoots") - 0.3, l[10], to=Dt + V(5.9, 30, Z), kind="in")
for k, (x, y, c) in enumerate([(-3, 30, "#2f6fd6"), (-3, 0, "#f2c230"), (-3, -30, "#2e9a6a"), (-30, 15, "#d23c3c")]):
    cr = car(Dt + V(x, y, Z), rot=0 if x == -3 else 90, col=c)
    key_move(cr, 0.0, T.dur, to=Dt + V(x, y - 120, Z) if x == -3 else Dt + V(x + 60, y, Z), kind="linear")
mk = char("marcus", Dt + V(1.35, -0.8, 1.15), face=-1, expr="neutral", shadow=False)
mk.hide(0.0); mk.show(l[2] - 0.1); mk.expr(W(2, "Clear"), "happy"); mk.expr(W(2, "thinks"), "worried"); mk.hide(l[3])
cg = char("carguy", Dt + V(5.9, -3.2, 1.0), face=-1, expr="whistle", shadow=False); cg.hide(0.0); cg.show(l[4] - 0.1); cg.hide(l[5])
walkers = crowd_fill(Dt + V(-9, -6, 0.17), ["crowd_%02d" % i for i in range(1, 8)], area=(3, 14), seed=3)
walkers += crowd_fill(Dt + V(9.2, 10, 0.17), ["crowd_%02d" % i for i in range(8, 13)], area=(2.5, 5), seed=4)
liven(walkers, 0, T.dur, seed=9)
for p in walkers[:4]: p.expr(W(9, "scoots"), "shocked"); p.expr(W(9, "hurt"), "happy")
cop = char("cop", Dt + V(-7.8, 9, 0.17), face=1, expr="neutral"); cop.gesture(l[0], l[1], "wave"); cop.gesture(l[9], l[10], "point")
# ---- Zn: empty lot, the truck with its blind spots
box((90, 90, 0.05), Zn, M("#7d7f84", "stone", scale=1.2), bevel=0, name="lot")
for x in range(-20, 21, 4): box((0.15, 16, 0.06), Zn + V(x, 18, 0), M("#f4f4f0"), bevel=0, name="stall")
semi(Zn + V(0, -2, Z), rot=180, cab="#e8562a")
for x in (-14, 14, 18):
    semi(Zn + V(x, 18, Z), rot=180, cab=["#2f6fd6", "#2e9a6a", "#8e44ad"][int(x > 0) + int(x > 15)])
warehouse(Zn + V(0, 40, 0), w=60, h=10, doors=6)
for x in (-22, 22): nature(Zn + V(x, 0, Z), size=(6, 40), n=110, seed=int(x + 70)); tree(Zn + V(x, -14, Z), kind="round", h=5, seed=int(x))
skyline(Zn, n=28, dist=(160, 240), seed=13, color="#c9b3a3"); mountains(Zn, n=8, seed=6); toon_clouds(Zn, seed=7)
RED = M("#ff3b2f", emit=0.9)
def zone(c, size, lab, t):
    g = group([box((size[0], size[1], 0.12), Zn + c, RED, bevel=0.02, name="zone"),
               text3d(lab, Zn + c + V(0, 0, 0.2), size=0.9, mat=M("#ffffff", emit=1.0), depth=0.04, rot=(0, 0, 0))], "zone", at=Zn + c)
    pop_in(g, t); show_at(g, t, None); return g
zone(V(0, 9.5, 0.05), (3.2, 6.1), "20 FT", W(7, "front"))
zone(V(0, -14.7, 0.05), (3.2, 9.1), "30 FT", W(7, "behind"))
zone(V(4.2, -1.5, 0.05), (5.0, 13), "RIGHT", W(7, "right"))
zone(V(-2.4, 2.5, 0.05), (1.6, 4), "", W(6, "four"))
mz = char("marcus", Zn + V(-4.2, 4.5, Z), face=1, expr="determined")
mz.say(l[5], l[6]); mz.gesture(W(5, "No"), l[6], "raise"); mz.gesture(W(7, "front"), W(7, "Up"), "point"); mz.gesture(W(7, "behind"), W(7, "huge"), "point")
mz.expr(W(7, "huge"), "shocked")
mz.walk(l[8], W(8, "waits"), Zn + V(-4.2, 7.0, Z)); mz.gesture(W(8, "stops"), W(8, "leans"), "hips"); mz.gesture(W(8, "leans"), l[9], "scratch")
mz.hide(l[9])
techs = crowd_fill(Zn + V(-9, 14, Z), ["crowd_%02d" % i for i in range(9, 15)], area=(6, 3), seed=7); liven(techs, 0, T.dur, seed=2)
# ---- the ending: Marcus by the curb after the turn
me = char("marcus", Dt + V(7.6, 3.5, 0.17), face=-1, expr="happy"); me.hide(0.0); me.show(l[10] - 0.1)
me.say(l[10], l[11]); me.gesture(W(10, "mirror"), W(10, "he", 2) if False else l[11], "point")
me.expr(W(11, "late"), "smug"); me.gesture(l[12], T.dur, "raise"); me.expr(W(12, "TruLoader"), "grin"); me.say(l[12], T.dur)
P_ = lambda o, x, y, z: o + V(x, y, z)
G, Dy = "story_gold", "story_late"
Cam(0.0, l[1], P_(Dt, 2.8, -4, 2.5), size="wide", height="chest", yaw=210, dist=24, look=G, name="hook").hook(0.9).arc(-10)
Cam(l[1], l[2], P_(Dt, 2.8, -6, 2.0), size="wide", height="chest", yaw=200, dist=13, into="cut", look=G, name="truck").track(4).orbit(10)
Cam(l[2], l[3], mk, size="medium", height="eye", yaw=-60, dist=3.0, into="cut", look=G, name="mirror").push(0.2)
Cam(l[3], l[4], P_(Dt, 4.5, -6, 1.5), size="wide", height="chest", yaw=14, dist=11, into="cut", look=G, name="slide").track(1.0)
Cam(l[4], l[5], P_(Dt, 5.9, -3.3, 1.6), size="medium", height="chest", yaw=180, dist=5, into="cut", look=G, name="carguy").push(0.3)
Cam(l[5], l[6], mz, size="medium", height="chest", yaw=-20, dist=4.2, into="cut", look=Dy, name="nozone").arc(-12)
Cam(l[6], l[7], P_(Zn, 0, 0, 1.5), size="set", height="high", yaw=-35, dist=34, into="cut", look=Dy, name="zones").crane(10)
Cam(l[7], l[8], P_(Zn, 0, -2, 1.0), size="set", height="high", yaw=20, dist=36, look=Dy, name="feet").orbit(25)
Cam(l[8], l[9], mz, size="full", height="chest", yaw=25, dist=5, into="cut", look=Dy, name="waits").follow(mz)
Cam(l[9], l[10], P_(Dt, 5, 0, 1.4), size="wide", height="chest", yaw=12, dist=16, into="cut", look=G, name="scoot").arc(15)
Cam(l[10], l[11], me, size="medium", height="chest", yaw=-25, dist=3.6, into="cut", look=G, name="rule").push(0.2)
Cam(l[11], l[12], P_(Dt, 6, 8, 2.0), size="wide", height="chest", yaw=-150, dist=20, into="cut", look=G, name="turn").crane(8)
Cam(l[12], T.dur + 0.15, me, size="medium", height="chest", yaw=20, dist=4.2, into="cut", look=G, name="end").orbit(-14)
ink_outlines()
