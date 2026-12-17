# NEAR: never laugh alone (Robert Provine: ~30x more laughter in social than solitary settings; only ~10-20% of
# pre-laugh comments were remotely humorous; speakers laugh more than listeners). Jay and Rosa are illustrative.
# Sets: Hm Jay's dark apartment (TV glow), Rp Rosa's bright watch party, Ml a sunny mall plaza where Provine listens in.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Hm, Rp, Ml = V(0, 0, 0), V(1000, 0, 0), V(2000, 0, 0)
Z = 0.06
l = [L(i)[0] for i in range(16)]
P_ = lambda o, x, y, z: o + V(x, y, z)


def room(O, wall, floor, lit):
    box((12, 12, 0.06), O + V(0, 0, 0), M(floor, "planks", scale=1.3), bevel=0, name="floor")
    box((12, 0.3, 4.2), O + V(0, 4.2, 0), M(wall, "paint", var=0.04), bevel=0, name="wall")
    for sx in (-6, 6): box((0.3, 12, 4.2), O + V(sx, 0, 0), M(wall, "paint", var=0.04), bevel=0, name="side")
    box((12, 12, 0.2), O + V(0, 0, 4.2), M("#efe8dc", "paint"), bevel=0, name="ceil")
    box((5.4, 0.12, 1.0), O + V(0, 4.0, 0.0), M("#5a3d26", "wood"), bevel=0.02, name="tvstand")
    box((3.2, 0.12, 1.85), O + V(0, 3.98, 1.25), M("#0d0f14", "metal"), bevel=0.04, name="tv")
    # couch facing the TV: seat + back + arms (back toward camera side is low so faces stay visible)
    cm = M("#7a5ad0" if lit else "#3b4a6b", "fabric")
    box((3.6, 1.0, 0.45), O + V(0, 1.2, 0), cm, bevel=0.1, name="couchseat")
    box((3.6, 0.3, 0.9), O + V(0, 0.75, 0), cm, bevel=0.1, name="couchback")
    for sx in (-1.95, 1.95): box((0.3, 1.0, 0.7), O + V(sx, 1.2, 0), cm, bevel=0.08, name="couchrarm")
    box((2.6, 1.4, 0.06), O + V(0, 0, 0.01), M("#c8a46a", "fabric"), bevel=0, name="rug")
    for k, x in enumerate((-5.0, 5.0)): plant(O + V(x, 3.4, 0.06), h=1.6, seed=k + 3)
    poster(O + V(-5.83, 1.0, 2.2), w=1.3, h=1.7, col="#ff7a59", text="COMEDY", rot=90)


# ---------------- Hm: Jay alone, Friday night. Dark room, the TV is the only light.
room(Hm, "#2c3247", "#4a3b2e", False)
tvh = board(Hm + V(0, 3.9, 1.35), 3.0, 1.65, ["HA HA", "COMEDY NIGHT"], col="#1b4f9e", ink=("#ffd86b", "#ffffff"), emit=3.0, name="tvscreen")
light("AREA", Hm + V(0, 3.3, 2.1), energy=600, color=(0.45, 0.6, 1.0), radius=2.5, reach=14, name="tvglow")
light("POINT", Hm + V(-4.5, -1, 2.2), energy=60, color=(1, 0.75, 0.45), reach=8, name="lamp")
box((1.8, 0.1, 1.4), Hm + V(-5.82, -1.5, 1.5), M("#0a1022"), bevel=0, rot=(0, 0, 90), name="window")
for k in range(10): box((0.12, 0.05, 0.14), Hm + V(-5.76, -2.2 + (k % 5) * 0.32, 1.7 + (k // 5) * 0.5), M("#ffd27a", emit=3.0), bevel=0, name="citylight")
cyl(0.15, 1.4, Hm + V(-4.5, -1, 0.06), M("#2b2d33", "metal"), seg=12, name="lampstand")
ball(0.32, Hm + V(-4.5, -1, 1.55), M("#ffe1a8", emit=2.0), name="lampshade")
box((0.8, 0.5, 0.42), Hm + V(1.0, 0.1, 0.06), M("#5a3d26", "wood"), bevel=0.02, name="sidetable")
for k in range(3): cyl(0.1, 0.12, Hm + V(0.8 + 0.2 * k, 0.1, 0.48), M("#e8e0d0"), seg=12, name="pizzabox" if k == 0 else "cup")
jay = char("jay", Hm + V(-0.4, 0.15, Z), face=1, expr="neutral")
remote = phone_in_hand(jay, side=1, screen="#1b1d22")
jay.expr(W(2, "joke"), "neutral"); jay.expr(W(2, "smiles"), "happy"); jay.expr(W(2, "sound"), "neutral")
jay.gesture(W(1, "comedy"), l[2], "hold"); jay.tilt(W(2, "sound"), l[3], -6)
show_at(remote, None, l[3])
cat = art_card("cat", Hm + V(1.6, 1.0, 0.51), h=0.35, billboard=True)
# ---------------- Rp: Rosa's watch party. Bright, string lights, snacks, 6 friends around Jay.
room(Rp, "#f2d7b6", "#9a6a44", True)
tvr = board(Rp + V(0, 3.9, 1.35), 3.0, 1.65, ["HA HA", "COMEDY NIGHT"], col="#1b4f9e", ink=("#ffd86b", "#ffffff"), emit=3.0, name="tvscreen2")
light("AREA", Rp + V(0, -1, 3.9), energy=2200, color=(1, 0.9, 0.75), radius=6, reach=20, name="partylight")
string_lights(Rp + V(-5.8, 3.9, 3.6), Rp + V(5.8, 3.9, 3.6), n=26)
string_lights(Rp + V(-5.8, -2, 3.7), Rp + V(-5.8, 3.9, 3.7), n=18)
box((2.2, 0.8, 0.75), Rp + V(3.9, 1.2, 0.06), M("#8a6440", "wood"), bevel=0.03, name="snacktable")
for k, c in enumerate(("#e74c3c", "#f1c40f", "#3498db", "#2ecc71", "#9b59b6")): cyl(0.07, 0.16, Rp + V(3.2 + k * 0.32, 1.2, 0.81), M(c), seg=12, name="cup")
cyl(0.32, 0.06, Rp + V(4.2, 1.35, 0.81), M("#e8b050"), seg=24, name="pizza")
rosa = char("rosa", Rp + V(1.35, 0.2, Z), face=-1, expr="happy")
jayp = char("jay", Rp + V(-0.15, 0.05, Z), face=1, expr="happy")
pals = [char("crowd_%02d" % i, Rp + V(x, y, Z), face=f, expr="grin") for i, (x, y, f) in
        zip(range(1, 6), ((-1.55, 0.35, 1), (-2.6, 0.7, 1), (2.6, 0.75, -1), (3.4, 1.9, -1), (-3.4, 1.9, 1)))]
for p in pals: p.expr(W(4, "Same"), "laugh"); p.bounce(W(4, "Same"), l[5], 0.05, 3.0, 2)
jayp.expr(W(3, "six"), "happy"); jayp.expr(W(4, "crying"), "laugh"); jayp.bounce(W(4, "crying"), l[5], 0.08, 3.2, 2)
jayp.gesture(W(4, "crying"), l[5], "cover"); jayp.tilt(W(4, "Rolling"), l[5], 22)
rosa.say(W(3, "Rosa's"), W(3, "six") + 0.4); rosa.gesture(W(3, "Rosa's"), W(3, "six"), "wave"); rosa.expr(W(4, "Same"), "laugh"); rosa.bounce(W(4, "Same"), l[5], 0.05, 2.8, 2)
rosa.expr(W(5, "room"), "smug"); rosa.gesture(W(5, "room"), l[6], "point")
for p in pals + [rosa, jayp]:
    p.expr(l[14], "laugh"); p.bounce(l[14], T.dur, 0.04, 2.6, 2)
jayp.say(W(15, "Find"), T.dur); jayp.gesture(W(15, "NEAR"), T.dur, "point")
nearb = board(Rp + V(-3.6, 4.0, 2.2), 2.6, 0.9, ["NEAR"], col="#0e1a33", ink=("#4f9bff",), emit=3.0, name="near")
show_at(nearb, W(15, "NEAR") - 0.1, None); pop_in(nearb, W(15, "NEAR") - 0.1)
# ---------------- Ml: sunny mall plaza. Shopfronts at y 10, benches, groups chatting; Provine with a notebook.
box((70, 50, 0.06), Ml + V(0, 0, 0), M("#cfc3ae", "stone", scale=1.4), bevel=0, name="plaza")
for k, (x, c) in enumerate(((-12, "#e8d7c3"), (-4, "#d7e5f0"), (4, "#f2e0c8"), (12, "#e1f0d7"))):
    box((7.6, 4, 6), Ml + V(x, 12, 0), M(c, "paint", var=0.05), bevel=0.05, name="shop")
    box((6.4, 0.1, 2.6), Ml + V(x, 9.97, 0.06), M("#9fd2f0", "glass") if False else M("#9fd2f0", emit=0.3), bevel=0, name="shopglass")
    box((7.8, 1.2, 0.12), Ml + V(x, 9.6, 3.0), M(("#e74c3c", "#2f6fd6", "#f39c12", "#2ecc71")[k], "fabric"), bevel=0.02, rot=(-12, 0, 0), name="awning")
for x in (-8, 0, 8): glass_tower(Ml + V(x, 40, 0), 12, 10, 34 + 6 * (x % 3), seed=int(x) + 30)
for x in (-6, 6): bench(Ml + V(x, 3.5, 0.06))
for k, (x, y) in enumerate(((-15, 4), (15, 4), (-9, 8), (9, 8))): tree(Ml + V(x, y, 0.06), kind="round", h=5.5, seed=k + 9)
nature(Ml + V(0, -4, 0), size=(40, 10), n=40, seed=6)
groups = []
for k, (cx, cy) in enumerate(((-7.5, 5.5), (6.5, 6.0), (-1.5, 8.2))):
    g = crowd_fill(Ml + V(cx, cy, Z), ["crowd_%02d" % i for i in range(6 + 3 * k, 9 + 3 * k)], area=(2.4, 1.0), seed=40 + k)
    groups += g
liven(groups, l[6], T.dur, seed=12, gestures=("raise", "wave", "point", "shrug"))
for p in groups[:3]: p.expr(W(10, "later"), "laugh"); p.bounce(W(10, "later"), W(10, "Andre"), 0.05, 3.0, 2)
for p in groups[3:6]: p.expr(W(10, "Andre"), "laugh"); p.bounce(W(10, "Andre"), l[11], 0.05, 3.0, 2)
talker = groups[0]; talker.say(W(11, "talking"), l[12]); talker.expr(W(11, "talking"), "laugh"); talker.bounce(W(11, "talking"), l[12], 0.07, 3.4, 2)
prof = char("prof", Ml + V(1.8, 1.0, Z), face=-1, expr="determined")
pad = phone_in_hand(prof, side=1, screen="#f4f1e6")
prof.gesture(W(7, "wrote"), l[8], "hold"); prof.expr(W(8, "twist"), "smug"); prof.gesture(W(8, "twist"), l[9], "raise")
prof.expr(W(9, "Fewer"), "shocked"); prof.gesture(W(12, "signal"), l[13], "point"); prof.expr(W(12, "signal"), "happy")
B = lambda at, lines, col, ink, nm: board(at, 4.6, 1.5, lines, col=col, ink=ink, name=nm)
b30 = B(Ml + V(-4, 9.85, 3.4), ["30x MORE LAUGHS", "WITH OTHERS"], "#1f2a38", ("#ffd86b", "#ffffff"), "b30"); show_at(b30, W(0, "thirty") - 0.1 if False else l[6], None)
b5 = B(Ml + V(4, 9.85, 3.4), ["UNDER 1 IN 5", "AFTER A JOKE"], "#c0392b", ("#ffffff", "#ffd86b"), "b5"); show_at(b5, W(9, "Fewer"), None); pop_in(b5, W(9, "Fewer"))
bl = B(Ml + V(12, 9.85, 3.4), ['"SEE YOU', 'GUYS LATER"'], "#2f5d50", ("#ffffff", "#ffffff"), "blater"); show_at(bl, W(10, "later"), None); pop_in(bl, W(10, "later"))
bs = B(Ml + V(-12, 9.85, 3.4), ["SPEAKERS LAUGH", "MORE"], "#1769ff", ("#ffffff", "#ffffff"), "bspeak"); show_at(bs, W(11, "talking"), None); pop_in(bs, W(11, "talking"))
bsig = board(Ml + V(1.0, 9.85, 0.9), 3.6, 1.1, ["IT'S A SIGNAL"], col="#f1c40f", ink=("#1f2a38",), name="bsig"); show_at(bsig, W(12, "signal"), None); pop_in(bsig, W(12, "signal"))
title = board(Ml + V(0, 9.85, 5.0), 5.6, 0.8, ["ROBERT PROVINE"], col="#6d5a43", ink=("#ffffff",), name="title"); show_at(title, W(6, "Provine"), None); pop_in(title, W(6, "Provine"))
skyline(Ml, n=14, dist=(170, 240), seed=8, color="#a9bcd4"); toon_clouds(Ml, seed=9)

N, G, D, R_ = "story_night", "story_gold", "story_day", "story_room"
cams = [
 # 0 hook: the stat, cut to the laughing party then the lonely couch
 (0.0, W(0, "laugh"), jayp, dict(size="mcu", yaw=20, dist=1.7, height="eye"), "hook", R_),
 (W(0, "laugh"), W(0, "alone"), P_(Rp, 0, 0.6, 1.4), dict(size="wide", yaw=0, dist=5.4, height="eye"), "push", R_),
 (W(0, "alone"), W(0, "counted"), jay, dict(size="full", yaw=-15, dist=3.8), "push", N),
 (W(0, "counted"), l[1], prof, dict(size="mcu", yaw=-25, dist=1.6, height="eye"), "push", D),
 # 1 Friday, alone, couch, TV
 (l[1], W(1, "couch"), P_(Hm, 0, 0.5, 1.4), dict(size="wide", yaw=0, dist=5.2, height="high"), "crane", N),
 (W(1, "couch"), W(1, "comedy"), jay, dict(size="medium", yaw=25, dist=2.4), "push", N),
 (W(1, "comedy"), l[2], P_(Hm, 0, 3.9, 2.15), dict(size="medium", yaw=0, dist=4.5, height="eye"), "push", N),
 # 2 smiles, no sound
 (l[2], W(2, "smiles"), jay, dict(size="cu", yaw=10, dist=1.15, height="eye"), "push", N),
 (W(2, "smiles"), l[3], P_(Hm, -0.2, 0.4, 1.0), dict(size="wide", yaw=35, dist=4.5, height="eye"), "pull", N),
 # 3 next week, Rosa's, six people
 (l[3], W(3, "Rosa's"), P_(Rp, 0, 0.6, 1.4), dict(size="wide", yaw=-20, dist=5.3, height="high"), "crane", R_),
 (W(3, "Rosa's"), W(3, "six"), rosa, dict(size="medium", yaw=-30, dist=2.4), "push", R_),
 (W(3, "six"), l[4], P_(Rp, 0, 1.0, 1.2), dict(size="wide", yaw=15, dist=6.0, height="eye"), "arc", R_),
 # 4 same joke, crying laughing, rolling
 (l[4], W(4, "crying"), P_(Rp, 0, 3.9, 2.15), dict(size="medium", yaw=0, dist=4.5, height="eye"), "push", R_),
 (W(4, "crying"), W(4, "Rolling"), jayp, dict(size="cu", yaw=-15, dist=1.2, height="eye"), "push", R_),
 (W(4, "Rolling"), l[5], P_(Rp, -0.3, 0.3, 0.9), dict(size="full", yaw=35, dist=4.2), "arc", R_),
 # 5 not the joke, the room
 (l[5], W(5, "joke"), P_(Hm, -0.2, 0.4, 1.0), dict(size="full", yaw=0, dist=4.5), "push", N),
 (W(5, "joke"), l[6], rosa, dict(size="mcu", yaw=-35, dist=1.6, height="eye"), "push", R_),
 # 6 Provine listens in
 (l[6], W(6, "Provine"), P_(Ml, 0, 5, 3.0), dict(size="wide", yaw=0, dist=16, height="high"), "crane", D),
 (W(6, "Provine"), W(6, "malls"), prof, dict(size="medium", yaw=-25, dist=2.6), "push", D),
 (W(6, "malls"), l[7], P_(Ml, -7.5, 5.5, 1.4), dict(size="medium", yaw=-35, dist=4.0, height="high"), "arc", D),
 # 7 every laugh in the notebook
 (l[7], W(7, "before"), prof, dict(size="mcu", yaw=30, dist=1.4, height="eye"), "push", D),
 (W(7, "before"), l[8], P_(Ml, 6.5, 6.0, 1.4), dict(size="medium", yaw=-20, dist=5.0), "push", D),
 # 8 the twist
 (l[8], W(8, "jokes"), prof, dict(size="cu", yaw=-10, dist=1.1, height="eye"), "push", D),
 (W(8, "jokes"), l[9], P_(Ml, -1.5, 8.2, 1.4), dict(size="medium", yaw=0, dist=5.5), "push", D),
 # 9 under 1 in 5
 (l[9], l[10], P_(Ml, 4, 9.85, 4.15), dict(size="medium", yaw=0, dist=7.0, height="eye"), "push", D),
 # 10 see you guys later, look it's Andre
 (l[10], W(10, "later"), P_(Ml, -7.5, 5.5, 1.4), dict(size="medium", yaw=-25, dist=3.6), "push", D),
 (W(10, "later"), W(10, "Andre"), P_(Ml, 12, 9.85, 4.15), dict(size="medium", yaw=-10, dist=7.0, height="eye"), "push", D),
 (W(10, "Andre"), l[11], P_(Ml, 6.5, 6.0, 1.4), dict(size="medium", yaw=30, dist=3.6), "arc", D),
 # 11 the speaker laughs more
 (l[11], W(11, "more"), talker, dict(size="mcu", yaw=20, dist=1.6, height="eye"), "push", D),
 (W(11, "more"), l[12], P_(Ml, -12, 9.85, 4.15), dict(size="medium", yaw=5, dist=7.0, height="eye"), "push", D),
 # 12 it's a signal
 (l[12], W(12, "signal"), P_(Ml, 0, 4, 1.6), dict(size="wide", yaw=-30, dist=12, height="high"), "arc", D),
 (W(12, "signal"), W(12, "with"), P_(Ml, 1.0, 9.85, 1.45), dict(size="medium", yaw=0, dist=4.5, height="eye"), "push", D),
 (W(12, "with"), l[13], prof, dict(size="mcu", yaw=-20, dist=1.5, height="eye"), "push", D),
 # 13 alone, no one to send it to
 (l[13], W(13, "barely"), P_(Hm, -0.2, 0.4, 1.2), dict(size="wide", yaw=20, dist=5.0, height="high"), "crane", N),
 (W(13, "barely"), l[14], jay, dict(size="cu", yaw=-20, dist=1.2, height="eye"), "push", N),
 # 14 you need people to watch with
 (l[14], W(14, "people"), P_(Rp, 0, 0.8, 1.3), dict(size="wide", yaw=-10, dist=5.2, height="eye"), "arc", G),
 (W(14, "people"), l[15], jayp, dict(size="medium", yaw=20, dist=2.4), "push", G),
 # 15 NEAR
 (l[15], W(15, "NEAR"), P_(Rp, 0, 0.8, 1.3), dict(size="wide", yaw=15, dist=5.0, height="high"), "pull", G),
 (W(15, "NEAR"), T.dur + 0.15, P_(Rp, -3.6, 4.0, 2.65), dict(size="medium", yaw=10, dist=5.0, height="eye"), "pull", G),
]
for i, (t0, t1, at, kw, mv, lk) in enumerate(cams):
    kw.setdefault("height", "high" if kw.get("size") == "wide" else "chest"); c = Cam(t0, t1, at, into="cut", look=lk, name="s%02d" % i, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.25)
    elif mv == "pull": c.pull(0.3)
    elif mv == "arc": c.arc(16)
    elif mv == "crane": c.crane(8)
    elif mv == "track": c.track(1.2)
ink_outlines()
