# NEAR: The Beautiful Mess (Bruk, Scholl & Bless 2018, JPSP, Univ. of Mannheim). Glow look: a rooftop open mic at sunset
# between glass towers + a university psychology lab.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Rf, Lb = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
l = [L(i)[0] for i in range(13)]
# ---- Rf: rooftop bar with a little stage
box((30, 30, 0.05), Rf, M("#8a6440", "planks", scale=0.5), bevel=0, name="deck")
for s in (-1, 1): box((0.25, 30, 1.1), Rf + V(s * 15, 0, 0), M("#cfd8dc", "metal"), bevel=0, name="rail")
box((0.25, 30, 1.1), Rf + V(0, -15, 0), M("#cfd8dc", "metal"), bevel=0, name="rail_s").rotation_euler[2] = math.radians(90)
stage = box((7, 4, 0.45), Rf + V(0, 7, 0), M("#2b2b33", "planks"), bevel=0.04, name="stage")
box((7.4, 0.3, 4), Rf + V(0, 9.2, 0), M("#5a1f2a", "fabric"), bevel=0, name="backdrop")
SZ = 0.51
cyl(0.02, 1.4, Rf + V(0, 6.2, SZ), M("#222222"), name="micstand"); ball(0.07, Rf + V(0, 6.2, SZ + 1.45), M("#111111"), name="mic")
for x in (-3, 3): box((0.7, 0.6, 1.1), Rf + V(x, 6.2, SZ), M("#1b1b1f"), bevel=0.03, name="spk")
sign = group([box((5.0, 0.2, 0.9), Rf + V(0, 9.0, 4.3), M("#1f2a38"), bevel=0.04, name="om"),
              text3d("OPEN MIC NIGHT", Rf + V(0, 8.85, 4.55), size=0.5, mat=M("#ffd86b", emit=0.9), depth=0.02)], "om")
eff = group([box((6.6, 0.2, 0.9), Rf + V(0, 8.9, 5.4), M("#1769ff"), bevel=0.04, name="bm"),
             text3d("THE BEAUTIFUL MESS EFFECT", Rf + V(0, 8.75, 5.65), size=0.4, mat=M("#ffffff", emit=0.7), depth=0.02)], "bm")
pop_in(eff, l[9]); show_at(eff, l[9], None)
for y in (-6, -1, 4): string_lights(Rf + V(-14, y, 3.6), Rf + V(14, y, 3.6), n=22)
for x in (-12, 12):
    for y in (-10, -3, 4, 11): plant(Rf + V(x, y, Z), h=1.6, seed=int(x + y + 30)); box((1.4, 1.4, 0.6), Rf + V(x, y, 0), M("#b5651d", "wood"), bevel=0.03, name="planter")
    nature(Rf + V(x, 0, Z), size=(2.5, 26), n=90, seed=int(x + 40))
for (x, y) in [(-7, -2), (7, -2), (-7, -9), (7, -9)]:
    cyl(0.6, 0.05, Rf + V(x, y, 1.0), M("#f4f4f0"), name="tbl"); cyl(0.05, 1.0, Rf + V(x, y, 0), M("#333333"), name="leg")
bench(Rf + V(-10, -12, Z), rot=0); bench(Rf + V(10, -12, Z), rot=0)
for i in range(10):
    a = i * 36
    glass_tower(Rf + V(70 * math.cos(math.radians(a)), 70 * math.sin(math.radians(a)) + 20, 0), 14, 14, 30 + (i * 17) % 45, seed=i + 3)
skyline(Rf, n=34, dist=(160, 240), seed=9, color="#c9a3b9"); mountains(Rf, n=8, seed=5); toon_clouds(Rf, seed=6)
you = char("you", Rf + V(-1.8, -3.5, Z), face=1, expr="worried")
host = char("host", Rf + V(1.0, 6.4, SZ), face=-1, expr="grin")
host.say(l[0], l[0] + 2.2); host.gesture(W(0, "name"), l[1], "point"); host.hide(l[3] + 0.3)
you.expr(W(0, "called"), "shocked"); you.gag(W(1, "shaking"), l[2], "sweat"); you.bounce(l[1], l[2], 0.015, 9, 0)
you.expr(W(2, "fail"), "sad")
you.walk(l[3], W(3, "voice") - 0.2, Rf + V(-0.3, 5.6, SZ)); you.turn(W(3, "voice"), -1)
you.say(W(3, "voice"), l[4]); you.expr(W(3, "cracks"), "shocked"); you.gag(W(3, "cracks"), l[4], "exclaim")
crowd = crowd_fill(Rf + V(0, -5, Z), ["crowd_%02d" % i for i in range(1, 13)], area=(12, 6), seed=21)
liven(crowd, 0, T.dur, seed=7)
for p in crowd[:6]: p.expr(W(3, "cracks"), "shocked"); p.expr(W(10, "real"), "happy")
you.hide(l[5])
# ---- Lb: university psychology lab
box((14, 14, 0.06), Lb, M("#c8b48c", "planks", scale=0.5), bevel=0, name="lab_floor")
box((14, 0.3, 4.5), Lb + V(0, 6, 0), M("#e6ecef"), bevel=0, name="lab_wall")
for s in (-1, 1): box((0.3, 14, 4.5), Lb + V(s * 7, 0, 0), M("#dfe6ea"), bevel=0, name="lab_side")
box((14, 14, 0.2), Lb + V(0, 0, 4.5), M("#f4f4f0"), bevel=0, name="lab_ceil")
uni = group([box((6.2, 0.1, 0.8), Lb + V(0, 5.8, 3.4), M("#1f2a38"), bevel=0.03, name="uni"),
             text3d("UNIVERSITY OF MANNHEIM  ·  2018", Lb + V(0, 5.72, 3.62), size=0.3, mat=M("#ffd86b", emit=0.7), depth=0.02)], "uni")
for x in (-4.5, 4.5):
    box((1.6, 0.8, 0.8), Lb + V(x, 3.5, 0), M("#8a6440", "wood"), bevel=0.03, name="desk")
    box((0.9, 0.08, 0.6), Lb + V(x, 3.6, 0.85), M("#222222"), bevel=0.02, name="mon"); box((0.8, 0.02, 0.5), Lb + V(x, 3.55, 0.9), M("#4f9bff", emit=1.2), bevel=0, name="scr")
    plant(Lb + V(x * 1.35, 5, 0.06), h=1.5, seed=int(x + 9))
for x in (-5.5, -3.5, 3.5, 5.5): poster(Lb + V(x, 5.8, 1.6), w=1.0, h=1.3, col=["#1769ff", "#e8562a", "#16a085", "#e84393"][int(x + 6) % 4], rot=0)
box((6, 4, 0.02), Lb + V(0, 1, 0.06), M("#5a2f3a", "fabric"), bevel=0, name="rug")
for x in (-6.2, 6.2):
    for y in (-2, 1.5): bookcase(Lb + V(x, y, 0.06), rot=90 if x < 0 else -90) if "bookcase" in globals() else None
for k in range(3): light("POINT", Lb + V(-4 + k * 4, 0, 4.0), energy=420, color=(1, .92, .8), reach=10)
board_w = group([box((2.6, 0.1, 1.0), Lb + V(-1.6, 5.7, 1.8), M("#c0392b"), bevel=0.03, name="bw"),
                 text3d("ME = WEAK", Lb + V(-1.6, 5.62, 2.15), size=0.34, mat=M("#ffffff", emit=0.7), depth=0.02)], "bw", at=Lb + V(-1.6, 5.7, 1.8))
board_b = group([box((2.6, 0.1, 1.0), Lb + V(1.6, 5.7, 1.8), M("#2e9a6a"), bevel=0.03, name="bb"),
                 text3d("YOU = BRAVE", Lb + V(1.6, 5.62, 2.15), size=0.32, mat=M("#ffffff", emit=0.7), depth=0.02)], "bb", at=Lb + V(1.6, 5.7, 1.8))
show_at(board_w, W(7, "weakness") - 0.1, None); show_at(board_b, W(8, "brave") - 0.1, None)
prof = char("prof", Lb + V(-0.5, 2.0, Z), face=1, expr="smug")
prof.say(l[5], l[6] + 1.5); prof.gesture(W(5, "tested"), l[6], "raise"); prof.gesture(W(7, "weakness"), l[8], "point"); prof.gesture(W(8, "brave"), l[9], "hips")
subs = [char("crowd_%02d" % i, Lb + V(x, y, Z), face=1 if x < 0 else -1, expr="neutral") for i, x, y in [(13, -1.6, 0.6), (14, 1.6, 0.6), (2, -2.6, 2.6), (5, 2.6, 2.6)]]
liven(subs, l[5], l[9], seed=3)
subs[0].gesture(W(6, "help"), W(6, "Admitting"), "raise"); subs[1].gesture(W(6, "mistake"), W(6, "Saying"), "facepalm"); subs[2].expr(W(6, "like"), "worried")
subs[0].expr(W(7, "weakness"), "sad"); subs[1].expr(W(8, "brave"), "grin"); subs[3].expr(W(8, "brave"), "happy")
# ---- back on the rooftop: the mess, then the fan walks up
you2 = char("you", Rf + V(-0.3, 5.6, SZ), face=-1, expr="worried"); you2.hide(0.0); you2.show(l[9] - 0.1)
you2.say(l[9], l[10]); you2.expr(W(10, "real"), "happy")
you2.move(l[11] - 0.1, l[11], Rf + V(-1.0, -3.2, Z), kind="in")
you2.expr(W(11, "walk"), "grin")
fan = char("fan", Rf + V(4.5, -4.0, Z), face=-1, expr="happy"); fan.hide(0.0); fan.show(l[11] - 0.1)
fan.walk(W(11, "walk") - 0.3, W(11, "after"), Rf + V(0.4, -3.4, Z)); fan.gesture(W(11, "after"), l[12], "wave"); fan.say(W(11, "show"), l[12] + 1)
you2.say(l[12], W(12, "NEAR")); ph = phone_in_hand(you2); show_at(ph, W(12, "NEAR") - 0.1, None); you2.expr(W(12, "NEAR"), "laugh"); fan.expr(W(12, "NEAR"), "laugh")
P_ = lambda o, x, y, z: o + V(x, y, z)
G, R = "story_gold", "story_room"
Cam(0.0, W(0, "open"), P_(Rf, 1.0, 6.4, 1.9), size="medium", height="chest", yaw=12, dist=4.2, look=G, name="hook").hook(0.9).arc(-8)
Cam(W(0, "open"), l[1], P_(Rf, 0, 6, 2.5), size="wide", height="chest", yaw=-25, dist=15, pitch=4, look=G, name="rooftop").crane(8, rise=0.5)
Cam(l[1], l[2], you, size="medium", height="chest", yaw=20, dist=2.6, into="cut", look=G, name="shake").push(0.2)
Cam(l[2], l[3], P_(Rf, -1.8, -3.5, 1.4), size="medium", height="chest", yaw=180, dist=4.8, look=G, name="pov").orbit(-15)
Cam(l[3], W(3, "voice"), you, size="full", height="chest", yaw=-35, dist=3.8, into="cut", look=G, name="walkup").follow(you)
Cam(W(3, "voice"), l[4], P_(Rf, -0.3, 5.6, 2.0), size="medium", height="chest", yaw=0, dist=3.4, into="cut", look=G, name="crack").shake(W(3, "cracks"))
Cam(l[4], l[5], P_(Rf, 0, -5, 1.4), size="wide", height="chest", yaw=15, dist=7, into="cut", look=G, name="strange").push(0.3)
Cam(l[5], l[6], P_(Lb, 0, 3, 2.2), size="wide", height="chest", yaw=0, dist=8.5, into="cut", look=R, name="lab").push(0.25)
Cam(l[6], l[7], P_(Lb, 0, 1.4, 1.3), size="wide", height="chest", yaw=-20, dist=7, look=R, name="moments").arc(25)
Cam(l[7], l[8], P_(Lb, -0.6, 3.0, 1.7), size="wide", height="chest", yaw=-8, dist=6.5, into="cut", look=R, name="weak").push(0.2)
Cam(l[8], l[9], P_(Lb, 0.6, 3.0, 1.7), size="wide", height="chest", yaw=8, dist=6.5, into="cut", look=R, name="brave").push(0.2)
Cam(l[9], l[10], P_(Rf, 0, 7, 3.4), size="wide", height="chest", yaw=0, dist=11, pitch=4, into="cut", look=G, name="effect").crane(6)
Cam(l[10], l[11], P_(Rf, 0, -4, 1.4), size="wide", height="chest", yaw=-30, dist=9, look=G, name="real").orbit(20)
Cam(l[11], l[12], P_(Rf, -0.3, -3.3, 1.4), size="medium", height="chest", yaw=25, dist=4.5, into="cut", look=G, name="walkover").arc(-12)
Cam(l[12], T.dur + 0.15, P_(Rf, -0.3, -3.3, 1.4), size="medium", height="chest", yaw=-15, dist=5.0, into="cut", look=G, name="end").orbit(-14)
ink_outlines()
