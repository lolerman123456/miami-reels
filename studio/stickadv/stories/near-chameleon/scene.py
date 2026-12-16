# NEAR: The Chameleon Effect (van Baaren et al. 2003 "Mimicry for money", Dutch restaurant: waitress repeating orders
# verbatim got larger tips; Chartrand & Bargh 1999 NYU: mimicked participants liked the partner more, smoother interaction).
# Fast cut style: restaurant at night, NYU lab, a night street.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Rs, Lb, St = V(0, 0, 0), V(1000, 0, 0), V(0, 1000, 0)
Z = 0.06
l = [L(i)[0] for i in range(18)]
# ---- Rs: packed restaurant
box((22, 18, 0.06), Rs, M("#7a4f2e", "planks", scale=0.5), bevel=0, name="floor")
box((22, 0.3, 4.6), Rs + V(0, 8, 0), M("#a8433a", "brick"), bevel=0, name="back")
for s in (-1, 1): box((0.3, 18, 4.6), Rs + V(s * 11, 0, 0), M("#e9dcc0"), bevel=0, name="side")
box((22, 18, 0.2), Rs + V(0, 0, 4.6), M("#3a2a20", "planks"), bevel=0, name="ceil")
menu = board(Rs + V(-5, 7.8, 2.4), 4.2, 1.6, ["TONIGHT", "BURGERS · FRIES"], col="#1f2a38", ink=("#ffd86b", "#ffffff"))
eff = board(Rs + V(4, 7.8, 2.4), 5.6, 1.4, ["THE CHAMELEON EFFECT"], col="#1769ff", ink=("#ffffff",))
show_at(eff, l[10] - 0.1, None)
tables = [(0, 0), (-5, 1.5), (5, 1.5), (-5, 5), (5, 5), (0, 5)]
for k, (x, y) in enumerate(tables):
    box((1.6, 1.0, 0.75), Rs + V(x, y, 0), M("#5a3a24", "wood"), bevel=0.03, name="table")
    box((1.7, 1.1, 0.04), Rs + V(x, y, 0.75), M("#f4f4f0", "fabric"), bevel=0, name="cloth")
    for dx in (-0.4, 0.4): cyl(0.16, 0.03, Rs + V(x + dx, y, 0.8), M("#ffffff"), seg=16, name="plate")
    cyl(0.04, 0.25, Rs + V(x, y + 0.2, 0.8), M("#ffd86b", emit=1.5), seg=8, name="candle")
    light("POINT", Rs + V(x, y, 3.4), energy=160, color=(1, .8, .55), reach=6)
    ball(0.18, Rs + V(x, y, 3.6), M("#ffd86b", emit=2.0), name="pendant")
for x in (-9.5, 9.5):
    for y in (-2, 3, 7): plant(Rs + V(x, y, Z), h=1.6, seed=int(x + y + 50))
string_lights(Rs + V(-10, 7.5, 4.0), Rs + V(10, 7.5, 4.0), n=24)
tn = board(Rs + V(0.7, 0.3, 0.79), 0.22, 0.16, ["9"], col="#1f2a38", ink=("#ffffff",))
burger = group([cyl(0.12, 0.05, Rs + V(-0.4, 0, 0.83), M("#c9873a"), seg=16, name="bun"),
                cyl(0.12, 0.04, Rs + V(-0.4, 0, 0.88), M("#5a3220"), seg=16, name="patty"),
                ball(0.12, Rs + V(-0.4, 0, 0.92), M("#d99a48"), name="top")], "burger")
pop_in(burger, W(3, "Burger")); show_at(burger, W(3, "Burger"), l[6])
cash = group([box((0.3, 0.15, 0.02 + k * 0.0), Rs + V(0.35, -0.2, 0.8 + k * 0.025), M("#3fa34d"), bevel=0, name="bill") for k in range(8)], "cash")
pop_in(cash, W(8, "tips")); show_at(cash, W(8, "tips"), l[10])
maya = char("maya", Rs + V(-1.7, -0.9, Z), face=1, expr="neutral")
guy = char("guy", Rs + V(-0.4, 0.9, Z), face=-1, expr="neutral")
date = char("date", Rs + V(0.6, 0.9, Z), face=-1, expr="happy")
pad = box((0.12, 0.02, 0.16), Rs + V(-1.4, -1.15, 1.0), M("#f4f4f0"), bevel=0, name="pad")
maya.walk(0.0, l[1] - 0.2, Rs + V(-1.7, -0.9, Z)); maya.expr(l[0] + 0.5, "happy")
guy.say(l[1], l[2]); guy.gesture(W(1, "burger"), W(1, "extra"), "raise"); guy.gesture(W(1, "extra"), l[2], "point")
maya.gesture(W(2, "got"), W(2, "Or"), "shrug"); maya.expr(W(2, "Or"), "smug")
maya.say(l[3], l[4]); maya.gesture(W(3, "Burger"), W(3, "No"), "point"); maya.gesture(W(3, "No"), W(3, "Extra"), "raise"); maya.gesture(W(3, "Extra"), l[4], "wave")
guy.expr(W(3, "fries"), "grin"); date.expr(W(3, "fries"), "laugh")
maya.gesture(l[4], l[5], "shrug"); maya.expr(l[5], "grin"); maya.gesture(l[5], l[6], "hips")
guy.expr(W(7, "okay"), "neutral"); maya.expr(W(7, "exactly"), "happy")
maya.expr(W(8, "tips"), "laugh"); maya.gag(W(8, "tips"), l[9], "sparkle"); guy.gesture(W(8, "tips"), l[9], "wave")
diners = crowd_fill(Rs + V(0, 4.0, Z), ["crowd_%02d" % i for i in range(1, 11)], area=(14, 3.5), seed=14)
liven(diners, 0, T.dur, seed=6)
for p in [maya, guy, date]: p.hide(l[11])
# ---- Lb: NYU lab
box((12, 12, 0.06), Lb, M("#c8b48c", "planks", scale=0.5), bevel=0, name="lab_floor")
box((12, 0.3, 4.2), Lb + V(0, 5, 0), M("#e6ecef"), bevel=0, name="lab_wall")
for s in (-1, 1): box((0.3, 12, 4.2), Lb + V(s * 6, 0, 0), M("#dfe6ea"), bevel=0, name="lab_side")
box((12, 12, 0.2), Lb + V(0, 0, 4.2), M("#f4f4f0"), bevel=0, name="lab_ceil")
board(Lb + V(0, 4.8, 3.0), 5.4, 0.8, ["NEW YORK UNIVERSITY"], col="#57068c", ink=("#ffffff",))
win = box((4, 0.1, 1.4), Lb + V(-3.2, 4.82, 1.2), M("#1f2a38", "glass"), bevel=0.02, name="mirror_glass")
for x in (-1.6, 1.6): box((0.6, 0.6, 0.45), Lb + V(x, 1.9, 0), M("#2f6fd6"), bevel=0.05, name="chair")
for k in range(3): light("POINT", Lb + V(-3 + k * 3, 0, 3.8), energy=380, color=(1, .93, .82), reach=9)
for x in (4.2, -4.6): plant(Lb + V(x, 4.0, 0.06), h=1.5, seed=int(x + 7))
subj = char("subj", Lb + V(-1.0, 1.0, Z), face=1, expr="neutral")
mim = char("mimic", Lb + V(1.0, 1.0, Z), face=-1, expr="neutral")
subj.say(l[11], W(11, "Crossing")); mim.say(W(11, "copied"), l[12])
subj.gesture(W(11, "Crossing"), W(11, "Touching"), "hips"); mim.gesture(W(11, "Crossing") + 0.4, W(11, "Touching") + 0.4, "hips")
subj.gesture(W(11, "Touching"), l[12], "scratch"); mim.gesture(W(11, "Touching") + 0.4, l[12], "scratch")
subj.expr(W(12, "liked"), "happy"); mim.expr(W(12, "liked"), "grin"); subj.gesture(W(12, "smoother"), l[13], "raise")
prof = char("prof", Lb + V(-3.4, 3.4, Z), face=1, expr="smug"); prof.gesture(W(12, "Nobody"), W(12, "liked"), "point")
obs = crowd_fill(Lb + V(3.6, 3.4, Z), ["crowd_%02d" % i for i in range(11, 15)], area=(3, 1.2), seed=3); liven(obs, l[11], l[13], seed=2)
# ---- St: night street outside the restaurant
mroad(St, length=160, width=10)
city_block(St, side=1, n=7, y0=-40, step=13, seed=41); city_block(St, side=-1, n=7, y0=-40, step=13, seed=42)
street_dressing(St, y0=-20, y1=20, side=1, x=7.0, seed=8); street_dressing(St, y0=-20, y1=20, side=-1, x=-7.0, seed=9)
for y in (-6, 0, 6, 12): string_lights(St + V(-7, y, 4.4), St + V(7, y, 4.4), n=20)
nature(St + V(8.5, 0, 0.17), size=(2, 30), n=80, seed=61); nature(St + V(-8.5, 0, 0.17), size=(2, 30), n=80, seed=62)
board(St + V(-7.6, 9, 3.2), 3.4, 1.0, ["OPEN LATE"], col="#c0392b", ink=("#ffffff",))
skyline(St, n=30, dist=(170, 240), seed=17, color="#6a5a8a"); toon_clouds(St, seed=3)
g2 = char("guy", St + V(-1.2, 0, 0.17), face=1, expr="laugh"); d2 = char("date", St + V(0.2, 0, 0.17), face=-1, expr="laugh")
for p in (g2, d2): p.hide(0.0); p.show(l[13] - 0.1); p.hide(l[17])
g2.gesture(W(13, "laugh"), W(13, "even"), "raise"); d2.gesture(W(13, "laugh"), W(13, "even"), "raise")
g2.say(W(13, "even"), l[14]); d2.say(W(13, "even") + 0.3, l[14])
g2.gesture(W(15, "Match"), W(15, "Echo"), "wave"); d2.gesture(W(15, "Match") + 0.3, W(15, "Echo"), "wave")
g2.gesture(W(15, "Lean"), l[16], "point"); d2.gesture(W(15, "Lean") + 0.3, l[16], "point")
g2.expr(l[16], "happy"); d2.expr(l[16], "grin")
m2 = char("maya", St + V(1.6, -1.0, 0.17), face=-1, expr="happy"); m2.hide(0.0); m2.show(l[17] - 0.1)
ph = phone_in_hand(m2); show_at(ph, W(17, "NEAR") - 0.1, None); m2.expr(W(17, "NEAR"), "grin"); m2.gesture(W(17, "around"), T.dur, "wave")
walkers = crowd_fill(St + V(0, 7, 0.17), ["crowd_%02d" % i for i in range(1, 11)], area=(10, 6), seed=19); liven(walkers, 0, T.dur, seed=12)
P_ = lambda o, x, y, z: o + V(x, y, z)
R, N, G = "story_room", "story_night", "story_gold"
cams = [
 (0.0, W(0, "waitress"), P_(Rs, 0, 2, 1.7), dict(size="wide", yaw=-15, dist=9, name="hook"), "hook"),
 (W(0, "waitress"), l[1], maya, dict(size="medium", yaw=-35, dist=2.8, name="maya"), "push"),
 (l[1], W(1, "burger"), P_(Rs, 0, 0, 1.0), dict(size="medium", yaw=-10, dist=3.6, name="t9"), "push"),
 (W(1, "burger"), l[2], guy, dict(size="medium", yaw=-20, dist=2.6, name="guy"), "arc"),
 (l[2], W(2, "Or"), maya, dict(size="mcu", yaw=-45, dist=1.9, name="gotit"), "push"),
 (W(2, "Or"), l[3], P_(Rs, -0.8, 0, 1.3), dict(size="wide", yaw=20, dist=5, name="or"), "arc"),
 (l[3], W(3, "No"), P_(Rs, -0.4, 0, 0.9), dict(size="cu", yaw=-15, dist=1.2, name="burger"), "push"),
 (W(3, "No"), W(3, "Extra"), maya, dict(size="medium", yaw=-60, dist=2.6, name="no"), "push"),
 (W(3, "Extra"), l[4], date, dict(size="medium", yaw=10, dist=2.6, name="date"), "push"),
 (l[4], l[5], P_(Rs, 0, 3, 2.0), dict(size="wide", yaw=-5, dist=11, name="room"), "crane"),
 (l[5], l[6], maya, dict(size="medium", yaw=-25, dist=3.0, name="money"), "push"),
 (l[6], l[7], P_(Rs, 0, 3, 1.8), dict(size="wide", yaw=25, dist=10, name="dutch"), "arc"),
 (l[7], W(7, "others"), P_(Rs, -5, 1.5, 1.2), dict(size="medium", yaw=-20, dist=4, name="okay"), "push"),
 (W(7, "others"), l[8], P_(Rs, -0.8, -0.2, 1.3), dict(size="medium", yaw=30, dist=3.6, name="exact"), "arc"),
 (l[8], W(8, "tips"), guy, dict(size="medium", yaw=-30, dist=2.6, name="pay"), "push"),
 (W(8, "tips"), l[9], P_(Rs, 0.35, -0.2, 0.85), dict(size="cu", yaw=-10, dist=1.1, name="cash"), "push"),
 (l[9], l[10], maya, dict(size="medium", yaw=40, dist=3.0, name="notonly"), "arc"),
 (l[10], l[11], P_(Rs, 4, 7.8, 3.0), dict(size="wide", yaw=0, dist=6.5, name="effect"), "push"),
 (l[11], W(11, "copied"), P_(Lb, 0, 1, 1.3), dict(size="wide", yaw=0, dist=6.5, name="lab"), "push"),
 (W(11, "copied"), W(11, "Crossing"), mim, dict(size="medium", yaw=-25, dist=2.6, name="mimic"), "push"),
 (W(11, "Crossing"), W(11, "Touching"), P_(Lb, 0, 1, 1.0), dict(size="medium", yaw=-15, dist=4.4, name="cross"), "arc"),
 (W(11, "Touching"), l[12], subj, dict(size="mcu", yaw=30, dist=1.9, name="touch"), "push"),
 (l[12], W(12, "liked"), prof, dict(size="medium", yaw=-30, dist=2.8, name="prof"), "push"),
 (W(12, "liked"), l[13], P_(Lb, 0, 1, 1.3), dict(size="wide", yaw=20, dist=5.5, name="liked"), "arc"),
 (l[13], W(13, "laugh"), P_(St, -0.5, 0, 1.4), dict(size="wide", yaw=-10, dist=8, name="friends"), "push"),
 (W(13, "laugh"), l[14], g2, dict(size="medium", yaw=-30, dist=2.8, name="laughsame"), "arc"),
 (l[14], l[15], P_(St, -0.5, 0, 1.4), dict(size="medium", yaw=25, dist=4.2, name="mirror"), "push"),
 (l[15], W(15, "Match"), P_(St, 0, 6, 2.5), dict(size="wide", yaw=-5, dist=16, name="nexttime"), "crane"),
 (W(15, "Match"), W(15, "Lean"), d2, dict(size="medium", yaw=30, dist=2.8, name="echo"), "push"),
 (W(15, "Lean"), l[16], P_(St, -0.5, 0, 1.3), dict(size="medium", yaw=-40, dist=3.6, name="lean"), "push"),
 (l[16], l[17], g2, dict(size="mcu", yaw=-20, dist=2.0, name="listen"), "push"),
 (l[17], W(17, "around"), m2, dict(size="medium", yaw=-25, dist=3.0, name="near"), "push"),
 (W(17, "around"), T.dur + 0.15, P_(St, 0.5, 0, 1.6), dict(size="wide", yaw=15, dist=9, name="end"), "orbit"),
]
for (t0, t1, at, kw, mv) in cams:
    look = R if (isinstance(at, Vector) and (at - Rs).length < 50) or at in (maya, guy, date) else (N if not ((isinstance(at, Vector) and (at - Lb).length < 50) or at in (subj, mim, prof)) else R)
    c = Cam(t0, t1, at, height="chest", into="cut", look=look, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.2)
    elif mv == "arc": c.arc(14)
    elif mv == "crane": c.crane(6)
    elif mv == "orbit": c.orbit(-14)
ink_outlines()
