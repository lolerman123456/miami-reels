# NEAR: Never Got Their Name (modern: a rooftop party in the city, then the street)
from studio import *
from modern import *
from modern_look import *
modern_look()
R, S = V(0, 0, 0), V(1000, 0, 0)
Z = 0.3
# ---- R: rooftop party
box((26, 26, 0.3), R + V(0, 0, 0), M("#8a6440", "planks", scale=0.5), bevel=0, name="deck")
for s in (-1, 1):
    box((26, 0.12, 1.1), R + V(0, s * 13, 0.3), M("#2b3038"), bevel=0, name="rail")
    box((0.12, 26, 1.1), R + V(s * 13, 0, 0.3), M("#2b3038"), bevel=0, name="rail")
city_block(R + V(0, 0, -40), side=1, n=8, y0=-70, step=17, seed=4)
city_block(R + V(0, 0, -40), side=-1, n=8, y0=-70, step=17, seed=9)
for i in range(7): glass_tower(R + V(-45 + i * 15, 48, -40), 11, 10, 60 + (i * 13) % 35, col=["#4f7398", "#6aa0c7", "#c9a26a"][i % 3], seed=20 + i)
skyline(R, n=30, dist=(120, 200), seed=7, color="#8f7fa8")
bulbs = [M(c, emit=4.0) for c in ("#ffd86b", "#ff7aa8", "#9fe0ff")]
for row in range(4):
    y = -9 + row * 6
    for k in range(18):
        x = -12 + k * 24 / 17
        ball(0.09, R + V(x, y, 3.2 - 0.35 * math.sin(k / 17 * math.pi)), bulbs[(k + row) % 3], seg=10, name="bulb")
    light("POINT", R + V(0, y, 3.0), energy=300, color=(1, .8, .6), reach=14)
for (x, y) in [(-9, 8), (9, 8), (-9, -8), (9, -8)]:
    cyl(0.6, 0.8, R + V(x, y, Z), M("#5d6672"), seg=16, name="planter"); tree(R + V(x, y, Z + 0.8), kind="round", h=2.6, seed=int(x + y + 40))
box((3.6, 1.0, 1.05), R + V(0, 9.5, Z), M("#1f2a38"), bevel=0.05, name="bar")
for k in range(8): cyl(0.05, 0.3, R + V(-1.5 + k * 0.42, 9.5, Z + 1.05), M(["#5fe08a", "#ffb347", "#6fc3ff"][k % 3], emit=0.6), seg=8, name="bottle")
mountains(R, n=10, dist=(330, 460), h=(60, 110), seed=4); toon_clouds(R, seed=5)

you = char("you", R + V(-0.9, -2.0, Z), face=1, expr="laugh")
maya = char("maya", R + V(0.9, -2.0, Z), face=-1, expr="happy")
t_then, t1, t2, t3, t4, t5 = W(0, "Then"), L(1)[0], L(2)[0], L(3)[0], L(4)[0], L(5)[0]
you.say(0.1, W(0, "talk") + 0.3); maya.say(W(0, "Great"), t_then - 0.1); maya.gesture(0.2, 1.2, "wave")
maya.turn(t_then, 1); maya.walk(t_then + 0.05, t1 + 0.2, R + V(6.5, -1.5, Z), hz=1.4); maya.hide(t1 + 0.25)
you.gesture(t_then + 0.2, t1, "wave"); you.expr(t1, "sad"); you.gag(t1 + 0.2, t2, "question")
you.expr(t2, "dizzy"); you.gag(t2 + 0.2, t3, "stars")
maya.move(t3 - 0.02, t3 - 0.01, R + V(0.9, -2.0, Z)); maya.show(t3); maya.turn(t3, -1); maya.expr(t3, "happy")
maya.say(t3 + 0.1, W(3, "You're")); you.expr(t3, "worried"); you.gag(W(3, "You're"), t4, "sweat")
you.expr(t4, "grin"); you.say(t4, L(4)[1]); you.gesture(t4 + 0.2, L(4)[1], "wave"); maya.expr(W(4, "Maya"), "laugh")
ppl = []
r_ = rnd(3)
for i, (x, y) in enumerate([(-3.6, 1.0), (-2.8, 1.8), (-2.0, 1.1), (2.8, 0.8), (3.6, 1.6), (2.2, 2.0), (-4.4, -3.2), (4.2, -3.4)]):
    p = char("crowd_%02d" % (i + 1), R + V(x, y, Z), face=1 if x < 0 else -1, expr="happy")
    p.say(r_.uniform(0, 2), r_.uniform(3, 6)); p.gesture(r_.uniform(1, 5), r_.uniform(6, 9), r_.choice(["raise", "shrug", "point", "wave"]))
    p.hide(t5); ppl.append(p)
for p in (you, maya): p.hide(t5)
# ---- S: the street, a few nights later: NEAR shows who was in the room
mroad(S + V(0, 0, 0), length=200)
city_block(S, side=1, n=10, y0=-40, step=13, seed=12); city_block(S, side=-1, n=10, y0=-40, step=13, seed=15)
for y in (-14, -2, 10, 22): lamp_post(S + V(6.6, y, 0.16), lit=True); tree(S + V(-6.6, y + 6, 0.16), kind="round", h=4.2, seed=int(y + 70))
car(S + V(2.2, 10, 0.05), rot=0, col="#d23c3c"); car(S + V(-2.2, 24, 0.05), rot=180, col="#2f6fd6"); car(S + V(2.2, 32, 0.05), rot=0, col="#f2c230")
bench(S + V(-6.8, -4, 0.16), rot=90)
skyline(S, n=30, dist=(120, 200), seed=8, color="#8f7fa8"); mountains(S, n=10, dist=(330, 460), h=(60, 110), seed=6); toon_clouds(S, seed=7)
you2 = char("you", S + V(-6.2, -8.0, 0.16), face=1, expr="determined"); you2.hide(0.0); you2.show(t5 - 0.15)
you2.walk(t5, W(5, "shows"), S + V(-6.2, -5.0, 0.16), hz=1.3); you2.expr(W(5, "NEAR"), "grin")
ph = phone_in_hand(you2, side=1); show_at(ph, t5 - 0.15, None)
key_move(ph, t5, W(5, "shows"), to=S + V(-6.2 + 0.28, -5.0 - 0.25, 0.16 + 0.95), kind="linear")
maya2 = char("maya", S + V(-4.6, -2.6, 0.16), face=-1, expr="happy"); maya2.hide(0.0); maya2.show(W(5, "who") - 0.1)
maya2.gesture(W(5, "room") - 0.2, T.dur + 1, "wave"); maya2.expr(W(5, "room"), "laugh")
you2.gesture(W(5, "room"), T.dur + 1, "wave")

P_ = lambda o, x, y, z: o + V(x, y, z)
SL, SG = "story_late", "story_gold"
Cam(0.0, t_then, P_(R, 0, -2, 1.3), size="full", height="chest", yaw=5, dist=5.4, look=SG, name="hook").hook(0.9).arc(-14)
Cam(t_then, t1, P_(R, 2.5, -2, 1.3), size="wide", height="chest", yaw=30, dist=7.0, look=SG, name="leaves").track(1.5)
Cam(t1, t2, you, size="mcu", height="eye", yaw=-15, into="cut", look=SG, name="noname").push(0.3)
Cam(t2, t3, you, size="mcu", height="eye", yaw=18, into="cut", look=SG, name="busy").push(0.35)
Cam(t3, W(3, "You're"), P_(R, 0, -2, 1.3), size="medium", height="chest", yaw=-30, dist=3.6, look=SG, name="maya").arc(14)
Cam(W(3, "You're"), t4, you, size="mcu", height="eye", yaw=25, into="cut", look=SG, name="planning").push(0.3)
Cam(t4, t5, P_(R, 0, -2, 1.3), size="medium", height="chest", yaw=10, dist=3.4, look=SG, name="nice").orbit(-16)
Cam(t5, W(5, "who"), you2, size="full", height="chest", yaw=-30, into="cut", look=SL, name="street").follow(you2).push(0.2)
Cam(W(5, "who"), T.dur + 0.15, P_(S, -5.4, -4, 1.3), size="wide", height="chest", yaw=-25, dist=6.5, look=SL, name="end").pull(0.3).arc(12)
ink_outlines()
