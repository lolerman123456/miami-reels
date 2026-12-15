# NEAR: Next Door (the Propinquity Effect; Festinger, Schachter & Back, MIT Westgate, 1950). Glow look: a sunny apartment
# courtyard full of flowers + an apartment hallway.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Cy, Hw = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
l1, l2, l3, l4, l5 = (L(i)[0] for i in range(1, 6))
# ---- Cy: apartment courtyard (low-rise apartment blocks around a cobbled yard with lawns, flowers, string lights)
box((40, 40, 0.05), Cy, M("#c4aa7c", "cobble", scale=0.6), bevel=0, name="yard")
for s in (-1, 1): box((8, 26, 0.05), Cy + V(s * 9, 2, 0.01), M("#6aa04a", "grass", scale=3), bevel=0, name="lawn")
for (x, y, w, d, h, c) in [(-16, 8, 8, 16, 9, "#e8c9a0"), (16, 8, 8, 16, 9, "#c9d8e8"), (0, 18, 24, 8, 12, "#e8b4a0")]:
    box((w, d, h), Cy + V(x, y, 0), M(c, "paint", var=0.05), bevel=0.05, name="apts")
    for fl in range(int(h // 3)):
        for k in range(int(max(w, d) // 3)):
            if x == 0: window(Cy + V(-w / 2 + 1.5 + k * 3, y - d / 2 - 0.02, 1.2 + fl * 3), w=1.0, h=1.4, frame="#f4f4f0")
for x in (-9, 9):
    nature(Cy + V(x, 2, 0.06), size=(7, 24), n=150, seed=int(x + 20))
    for y in (-6, 2, 10): tree(Cy + V(x, y, 0.06), kind="round", h=4.5, seed=int(x * 3 + y)); bush(Cy + V(x + 2.5, y + 2, 0.06), r=0.7)
nature(Cy + V(0, -4, 0.06), size=(10, 5), n=60, seed=31)
for y in (-2, 4, 10): string_lights(Cy + V(-6, y, 4.2), Cy + V(6, y, 4.2), n=18)
bench(Cy + V(-4.5, 4, Z), rot=90); bench(Cy + V(4.5, 4, Z), rot=-90); lamp_post(Cy + V(-5, -3, Z), lit=True); lamp_post(Cy + V(5, -3, Z), lit=True)
plant(Cy + V(-2.5, 12, Z), seed=3); plant(Cy + V(2.5, 12, Z), seed=4)
for i in range(6): glass_tower(Cy + V(-50 + i * 20, 80 + (i % 2) * 15, 0), 11, 10, 25 + (i * 11) % 30, seed=i + 5)
skyline(Cy, n=30, dist=(150, 230), seed=7, color="#c9b3c9"); mountains(Cy, n=10, seed=3); toon_clouds(Cy, seed=4)
sign_w = group([box((5.5, 0.25, 1.2), Cy + V(0, 13.9, 6.5), M("#1f2a38"), bevel=0.04, name="wg"),
                text3d("WESTGATE  ·  MIT  ·  1950", Cy + V(0, 13.75, 7.1), size=0.42, mat=M("#ffd86b", emit=0.5), depth=0.02)], "wg")
show_at(sign_w, l1 - 0.1, l2)
eff = group([box((7.5, 0.25, 1.2), Cy + V(0, 13.9, 6.5), M("#1769ff"), bevel=0.04, name="pe"),
             text3d("THE PROPINQUITY EFFECT", Cy + V(0, 13.75, 7.1), size=0.48, mat=M("#ffffff", emit=0.6), depth=0.02)], "pe")
show_at(eff, l4 - 0.1, None)
you = char("you", Cy + V(0.2, -1.5, Z), face=1, expr="neutral"); ph = phone_in_hand(you)
you.expr(W(0, "best"), "shocked"); you.gag(W(0, "twenty"), l1, "question")
prof = char("prof", Cy + V(-2.0, 0.5, Z), face=1, expr="smug"); prof.hide(0.0); prof.show(l1 - 0.1); prof.gesture(l1 + 0.2, l2, "point"); prof.say(l1, l2); prof.hide(l2)
ppl = crowd_fill(Cy + V(0, 4, Z), ["crowd_%02d" % i for i in range(1, 11)], area=(11, 7), seed=12)
liven(ppl, 0, T.dur, seed=4)
for p in [you]: p.hide(l2)
# ---- Hw: the apartment hallway (doors left and right, numbers, rugs, plants, wall lights)
box((5, 32, 0.06), Hw, M("#8a6440", "planks", scale=0.5), bevel=0, name="hall_floor")
box((1.6, 30, 0.02), Hw + V(0, 0, 0.06), M("#b23a48", "fabric"), bevel=0, name="runner")
for s in (-1, 1): box((0.3, 32, 3.4), Hw + V(s * 2.5, 0, 0), M("#efe4cc"), bevel=0, name="hall_wall")
box((5, 32, 0.2), Hw + V(0, 0, 3.4), M("#f4f4f0"), bevel=0, name="ceiling")
nums = {}
for k in range(6):
    y = -12 + k * 5
    for s in (-1, 1):
        door(Hw + V(s * 2.33, y, 0.06), w=1.0, h=2.1, rot=90 * s, color=["#6e3b23", "#2f6fd6", "#2e9a6a"][k % 3])
        n_ = 100 + k * 2 + (1 if s > 0 else 0)
        text3d(str(n_), Hw + V(s * 2.3, y, 2.45), size=0.18, mat=M("#d9ac3c"), depth=0.01, rot=(90, 0, -90 * s))
    light("POINT", Hw + V(0, y, 3.0), energy=300, color=(1, .88, .7), reach=8)
    plant(Hw + V(-1.9, y + 2.5, 0.06), h=0.9, seed=k)
res = []
for k, (nm, x, y) in enumerate([("you", 1.4, -12), ("nb1", -1.4, -12), ("nb2", 1.4, -7), ("nb3", -1.4, 13)]):
    p = char(nm, Hw + V(x, y, 0.06), face=-1 if x > 0 else 1, expr="happy"); p.hide(0.0); p.show(l2 - 0.1); res.append(p)
res[0].say(l2, l2 + 1.0); res[1].gesture(l2 + 0.3, l3, "wave"); res[2].gesture(l2 + 0.6, l3, "raise"); res[3].expr(l2, "neutral")
tags = [("41%", "next door", -12, W(3, "Forty")), ("22%", "2 doors down", -7, W(3, "Two")), ("10%", "end of the hall", 13, W(3, "end"))]
for txt, sub, y, t in tags:
    g = group([box((1.7, 0.1, 0.9), Hw + V(0, y - 0.6, 2.6), M("#1769ff"), bevel=0.03, name="pct"),
               text3d(txt, Hw + V(0, y - 0.68, 2.85), size=0.42, mat=M("#ffffff", emit=0.6), depth=0.02),
               text3d(sub.upper(), Hw + V(0, y - 0.68, 2.4), size=0.13, mat=M("#ffffff", emit=0.6), depth=0.01)], "pct", at=Hw + V(0, y - 0.6, 2.6))
    pop_in(g, t); show_at(g, t, l4)
res[1].expr(W(3, "Forty"), "laugh"); res[0].expr(W(3, "Forty"), "grin"); res[3].expr(W(3, "end"), "sad")
for p in res: p.hide(l4)
# ---- back in the courtyard: everyone mingling; NEAR
you2 = char("you", Cy + V(0.2, -1.5, Z), face=1, expr="happy"); you2.hide(0.0); you2.show(l4 - 0.1)
nb = char("nb1", Cy + V(1.6, -0.8, Z), face=-1, expr="happy"); nb.hide(0.0); nb.show(l4 - 0.1)
nb.gesture(l4 + 0.2, l5, "wave"); you2.gesture(l4 + 0.5, l5, "wave"); you2.say(l4 + 0.3, l5); nb.say(l4 + 0.8, l5)
ph2 = phone_in_hand(you2); show_at(ph2, W(5, "NEAR") - 0.1, None); you2.expr(W(5, "NEAR"), "grin"); nb.expr(W(5, "door"), "laugh")
P_ = lambda o, x, y, z: o + V(x, y, z)
G = "story_gold"
Cam(0.0, l1, P_(Cy, 0.2, -1.5, 1.3), size="medium", height="chest", yaw=8, dist=3.6, look=G, name="hook").hook(0.9).arc(-10)
Cam(l1, l2, P_(Cy, 0, 10, 4.5), size="wide", height="chest", yaw=0, dist=18, pitch=6, into="cut", look=G, name="westgate").crane(6)
Cam(l2, l3, P_(Hw, 0, -9, 1.5), size="wide", height="chest", yaw=0, dist=5.5, into="cut", look="story_room", name="hall").push(0.3)
Cam(l3, l4, P_(Hw, 0, -4, 2.3), size="wide", height="chest", yaw=0, dist=9, lens=13, into="cut", look="story_room", name="pct").track(0.8)
Cam(l4, l5, P_(Cy, 0, 6, 3.5), size="wide", height="chest", yaw=0, dist=14, pitch=4, into="cut", look=G, name="effect").push(0.2)
Cam(l5, T.dur + 0.15, P_(Cy, 0.9, -1.2, 1.4), size="medium", height="chest", yaw=-10, dist=4.2, into="cut", look=G, name="end").orbit(-12)
ink_outlines()
