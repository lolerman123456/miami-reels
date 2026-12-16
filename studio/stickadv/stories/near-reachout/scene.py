# NEAR: Just Text Them (Liu, Rim, Min & Min 2022, JPSP "The surprise of reaching out": 13 experiments, 5,900+ people;
# senders underestimated how much recipients appreciated a note/text/small gift; the more surprising, the bigger the gap).
# Sets: night apartment, study room with a guess-vs-actual chart, morning park coffee cart.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
Ap, Lb, Pk = V(0, 0, 0), V(1000, 0, 0), V(0, 1000, 0)
Z = 0.06
l = [L(i)[0] for i in range(16)]
P_ = lambda o, x, y, z: o + V(x, y, z)
# ---- Ap: night apartment living room (window wall with city lights behind the couch)
box((14, 12, 0.06), Ap + V(0, 2, 0), M("#9a7652", "planks", scale=0.5), bevel=0, name="floor")
box((14, 0.3, 4.0), Ap + V(0, 7, 0), M("#3b4a6b"), bevel=0, name="back")
for s in (-1, 1): box((0.3, 12, 4.0), Ap + V(s * 7, 2, 0), M("#45567a"), bevel=0, name="side")
box((14, 12, 0.2), Ap + V(0, 2, 4.0), M("#2b3550"), bevel=0, name="ceil")
for x in (-4.5, 0, 4.5):
    box((3.6, 0.1, 2.2), Ap + V(x, 6.82, 1.0), M("#101a33", emit=0.2), bevel=0, name="win")
    for k in range(14): box((0.12, 0.05, 0.16), Ap + V(x - 1.6 + (k * 0.53) % 3.2, 6.76, 1.2 + (k * 0.37) % 1.8), M("#ffd86b", emit=2.5), bevel=0, name="citylight")
    box((3.8, 0.15, 0.12), Ap + V(x, 6.75, 3.2), M("#f4f4f0"), bevel=0, name="sill")
couch = box((3.6, 1.1, 0.5), Ap + V(0, 2.8, 0), M("#c0392b", "fabric"), bevel=0.08, name="couch")
box((3.6, 0.35, 1.0), Ap + V(0, 3.3, 0), M("#a93226", "fabric"), bevel=0.08, name="couch_back")
for s in (-1, 1): box((0.35, 1.1, 0.75), Ap + V(s * 1.95, 2.8, 0), M("#a93226", "fabric"), bevel=0.08, name="arm")
for k, c in enumerate(["#f1c40f", "#16a085"]): box((0.5, 0.2, 0.45), Ap + V(-1.2 + k * 2.4, 3.05, 0.5), M(c, "fabric"), bevel=0.1, name="pillow")
box((1.8, 0.8, 0.4), Ap + V(0, 1.2, 0), M("#5a3a24", "wood"), bevel=0.03, name="table")
for j in range(3): cyl(0.05, 0.12, Ap + V(-0.5 + j * 0.3, 1.2, 0.4), M(["#e84393", "#2980b9", "#f4f4f0"][j]), seg=10, name="mug")
cyl(0.18, 0.06, Ap + V(0.5, 1.1, 0.4), M("#e8562a"), seg=16, name="pizza")
box((0.12, 0.12, 1.5), Ap + V(-2.8, 3.2, 0), M("#2b2d33", "metal"), bevel=0, name="lamp_pole")
cyl(0.3, 0.35, Ap + V(-2.8, 3.2, 1.5), M("#ffd86b", emit=1.5), seg=16, name="lampshade")
light("POINT", Ap + V(-2.8, 3.0, 1.6), energy=220, color=(1, .8, .55), reach=7)
light("POINT", Ap + V(1.5, 0.5, 2.6), energy=110, color=(.55, .65, 1), reach=8)
for x in (-6.2, 6.2): plant(Ap + V(x, 5.5, Z), h=1.6, seed=int(x + 9))
poster(Ap + V(-6.83, 2.5, 1.9), w=1.1, h=1.4, col="#e84393", rot=90)
string_lights(Ap + V(-6.8, 6.5, 3.6), Ap + V(6.8, 6.5, 3.6), n=24)
photo = board(Ap + V(-4.5, 6.6, 1.0), 1.6, 0.9, ["SAM + ME", "2019"], col="#f4f4f0", ink=("#1f2a38", "#e84393"), name="photo")
you = char("you", Ap + V(-1.0, 1.9, Z), face=1, expr="neutral")
ph = phone_in_hand(you); show_at(ph, 0.0, l[4])
scr = board(Ap + V(2.2, 1.0, 1.1), 2.4, 1.3, ["SAM", "hey, been thinking", "about you"], col="#1f2a38", ink=("#4f9bff", "#ffffff"), name="screen")
show_at(scr, W(2, "type") - 0.05, W(2, "delete") + 0.4)
dele = board(Ap + V(2.2, 0.98, 1.1), 2.4, 1.3, ["DELETED"], col="#c0392b", ink=("#ffffff",), name="del"); show_at(dele, W(2, "delete") + 0.4, l[3])
you.expr(W(1, "Sam"), "happy"); you.expr(W(1, "haven't"), "sad"); you.gesture(W(2, "type"), W(2, "Then"), "hold")
you.expr(W(2, "delete"), "worried"); you.gesture(W(3, "weird"), W(3, "busy"), "scratch"); you.gesture(W(3, "busy"), W(3, "forgot"), "shrug")
you.gag(W(3, "forgot"), l[4], "sweat"); you.expr(W(4, "lying"), "shocked")
you.expr(W(14, "almost"), "determined")
# ---- Lb: the study room with a guess vs actual chart
box((14, 12, 0.06), Lb, M("#b8a07a", "planks", scale=0.5), bevel=0, name="lab_floor")
box((14, 0.3, 4.4), Lb + V(0, 5, 0), M("#e6ecef"), bevel=0, name="lab_wall")
for s in (-1, 1): box((0.3, 12, 4.4), Lb + V(s * 7, 0, 0), M("#dfe6ea"), bevel=0, name="lab_side")
box((14, 12, 0.2), Lb + V(0, 0, 4.4), M("#f4f4f0"), bevel=0, name="lab_ceil")
board(Lb + V(0, 4.8, 3.5), 6.4, 0.7, ["THE SURPRISE OF REACHING OUT · 2022"], col="#1f2a38", ink=("#ffd86b",))
n13 = board(Lb + V(-3.6, 4.8, 1.4), 2.4, 1.4, ["13", "EXPERIMENTS"], col="#2980b9", ink=("#ffffff", "#ffd86b"), name="n13")
n59 = board(Lb + V(4.6, 4.8, 1.4), 2.4, 1.4, ["5,900+", "PEOPLE"], col="#16a085", ink=("#ffffff", "#ffd86b"), name="n59")
pop_in(n13, W(5, "thirteen")); show_at(n13, W(5, "thirteen"), None); pop_in(n59, W(5, "five")); show_at(n59, W(5, "five"), None)
# chart: guess bar (short) and actual bar (tall)
box((0.1, 0.1, 2.2), Lb + V(-1.6, 4.75, 0.3), M("#1f2a38"), bevel=0, name="axis")
box((3.6, 0.1, 0.1), Lb + V(0.1, 4.75, 0.3), M("#1f2a38"), bevel=0, name="axis2")
gb = box((0.9, 0.2, 0.7), Lb + V(-0.7, 4.75, 0.4), M("#e8562a", emit=0.4), bevel=0.02, name="guess")
ab = box((0.9, 0.2, 1.9), Lb + V(0.8, 4.75, 0.4), M("#2e9a6a", emit=0.4), bevel=0.02, name="actual")
gl = board(Lb + V(-0.7, 4.7, 1.15), 1.2, 0.35, ["GUESS"], col="#ffffff", ink=("#1f2a38",), name="gl")
al = board(Lb + V(0.8, 4.7, 2.35), 1.2, 0.35, ["ACTUAL"], col="#ffffff", ink=("#1f2a38",), name="al")
for o in (gb, gl): pop_in(o, W(8, "guessed")); show_at(o, W(8, "guessed"), None)
for o in (ab, al): pop_in(o, W(9, "loved")); show_at(o, W(9, "loved"), None)
gift = box((0.4, 0.4, 0.4), Lb + V(0.2, 0.6, 0.78), M("#e84393"), bevel=0.03, name="gift")
box((0.42, 0.06, 0.42), Lb + V(0.2, 0.6, 0.79), M("#ffd86b"), bevel=0, name="ribbon")
box((1.8, 0.8, 0.75), Lb + V(0.2, 0.6, 0), M("#8a6440", "wood"), bevel=0.03, name="desk")
show_at(gift, W(6, "gift") - 0.1, None); pop_in(gift, W(6, "gift"))
for k in range(3): light("POINT", Lb + V(-3.5 + k * 3.5, 0, 4.0), energy=380, color=(1, .93, .82), reach=9)
for x in (-6.0, 6.0): plant(Lb + V(x, 4.2, Z), h=1.5, seed=int(x + 5))
prof = char("prof", Lb + V(-2.6, 2.2, Z), face=1, expr="smug")
prof.say(l[5], l[6]); prof.gesture(W(5, "led"), W(5, "thirteen"), "raise"); prof.gesture(W(5, "thirteen"), l[6], "point")
prof.gesture(W(8, "guessed"), W(8, "Every"), "point"); prof.expr(W(8, "Every"), "grin"); prof.gesture(W(10, "twist"), W(10, "gap"), "raise")
snd = char("sender", Lb + V(-0.9, 0.0, Z), face=1, expr="worried"); gt = char("getter", Lb + V(1.4, 0.0, Z), face=-1, expr="neutral")
for p in (snd, gt): p.hide(0.0); p.show(l[6] - 0.05)
snd.gesture(W(6, "quick"), W(6, "gift"), "reach"); snd.expr(W(7, "rated"), "worried"); snd.gesture(W(7, "How"), l[8], "shrug")
gt.expr(W(9, "loved"), "laugh"); gt.gesture(W(9, "loved"), l[10], "wave"); gt.gag(W(9, "loved"), l[10], "heart"); snd.expr(W(9, "expected"), "shocked")
gt.expr(W(11, "surprise"), "grin"); gt.gag(W(11, "gift"), l[12], "sparkle")
obs = crowd_fill(Lb + V(-5.3, 4.0, Z), ["crowd_%02d" % i for i in range(13, 17)], area=(1.0, 0.8), seed=4); liven(obs, l[5], l[12], seed=3)
# ---- Pk: morning park with a coffee cart, city behind
box((70, 70, 0.05), Pk, M("#6aa04a", "grass", scale=3), bevel=0, name="lawn")
box((6, 60, 0.04), Pk + V(0, 0, 0.01), M("#c8b48c", "dirt"), bevel=0, name="path")
cart = box((2.4, 1.2, 1.1), Pk + V(2.6, 3.2, 0), M("#1769ff"), bevel=0.05, name="cart")
box((2.8, 1.6, 0.08), Pk + V(2.6, 3.2, 2.4), M("#f4f4f0"), bevel=0.02, name="awning")
for sx in (-1, 1): box((0.08, 0.08, 1.3), Pk + V(2.6 + sx * 1.3, 2.5, 1.1), M("#2b2d33", "metal"), bevel=0, name="pole")
board(Pk + V(2.6, 2.55, 1.4), 2.2, 0.7, ["COFFEE"], col="#ffd86b", ink=("#1f2a38",), name="coffee")
barista = char("barista", Pk + V(2.6, 4.2, Z), face=-1, expr="happy")
sam = char("sam", Pk + V(-0.6, 1.4, Z), face=1, expr="neutral")
line_ppl = crowd_fill(Pk + V(-2.6, 3.0, Z), ["crowd_%02d" % i for i in range(1, 5)], area=(1.6, 2.4), seed=12)
park = crowd_fill(Pk + V(0, 13, Z), ["crowd_%02d" % i for i in range(5, 13)], area=(16, 5), seed=21)
liven(line_ppl + park + [barista], 0, T.dur, seed=8)
for x in (-9, -5, 7, 11): tree(Pk + V(x, 9, Z), kind="round", h=5, seed=x + 30)
for x in (-7, 8): bench(Pk + V(x, 5, Z))
for x in (-4.5, 6): lamp_post(Pk + V(x, 5.5, Z), lit=False)
nature(Pk + V(-10, 3, Z), size=(10, 14), n=120, seed=61, avoid=()); nature(Pk + V(11, 3, Z), size=(10, 14), n=120, seed=62)
for k in range(6): glass_tower(Pk + V(-50 + k * 20, 90, 0), w=12, d=12, h=30 + (k * 13) % 30, seed=k + 3)
toon_clouds(Pk, seed=5)
sph = phone_in_hand(sam); show_at(sph, W(13, "buzzes") - 0.05, None)
note = board(Pk + V(-0.6, 0.8, 1.9), 1.9, 0.7, ["YOU", "hey, been thinking about you"], col="#1f2a38", ink=("#4f9bff", "#ffffff"), size=0.2, name="note")
show_at(note, W(13, "name") - 0.05, l[14]); pop_in(note, W(13, "name"))
sam.expr(W(12, "Waiting"), "sleep"); sam.gesture(W(12, "coffee"), l[13], "hips")
sam.expr(W(13, "buzzes"), "shocked"); sam.gag(W(13, "buzzes"), W(13, "name"), "exclaim"); sam.expr(W(13, "grinning"), "laugh"); sam.gesture(W(13, "grinning"), l[14], "hold"); sam.gag(W(13, "idiot"), l[14] + 1, "heart")
# ending back in the apartment: you send it
you.expr(W(15, "send"), "grin"); you.gesture(W(15, "send"), W(15, "want"), "point"); show_at(ph, W(15, "send"), None)
you.gesture(W(15, "NEAR"), T.dur, "wave")
nr = board(Ap + V(2.2, 1.0, 1.1), 2.4, 1.3, ["NEAR", "who's around tonight"], col="#1769ff", ink=("#ffffff", "#ffd86b"), name="near"); show_at(nr, W(15, "NEAR") - 0.05, None); pop_in(nr, W(15, "NEAR"))
sent = board(Ap + V(2.2, 1.0, 1.1), 2.4, 1.3, ["SENT"], col="#2e9a6a", ink=("#ffffff",), name="sent"); show_at(sent, W(15, "send"), W(15, "NEAR") - 0.05)
R, D = "story_room", "story_morning"
cams = [
 (0.0, W(0, "scrolling"), P_(Ap, -1.0, 2.2, 1.4), dict(size="wide", yaw=-15, dist=6.5), "hook", R),
 (W(0, "scrolling"), l[1], you, dict(size="mcu", yaw=25, dist=1.8), "push", R),
 (l[1], W(1, "college"), P_(Ap, -4.5, 6.6, 1.45), dict(size="medium", yaw=10, dist=2.6), "push", R),
 (W(1, "college"), l[2], you, dict(size="medium", yaw=-30, dist=2.6), "arc", R),
 (l[2], W(2, "delete"), P_(Ap, 2.2, 1.0, 1.75), dict(size="medium", yaw=0, dist=2.6), "push", R),
 (W(2, "delete"), l[3], you, dict(size="cu", yaw=20, dist=1.2), "push", R),
 (l[3], W(3, "busy"), P_(Ap, 0, 2.5, 1.5), dict(size="wide", yaw=35, dist=5.5), "arc", R),
 (W(3, "busy"), l[4], you, dict(size="mcu", yaw=-40, dist=1.8), "push", R),
 (l[4], l[5], you, dict(size="cu", yaw=5, dist=1.0), "push", R),
 (l[5], W(5, "thirteen"), P_(Lb, 0, 3, 2.6), dict(size="wide", yaw=0, dist=8), "push", R),
 (W(5, "thirteen"), W(5, "five"), P_(Lb, -3.6, 4.8, 2.1), dict(size="medium", yaw=-15, dist=3.6), "push", R),
 (W(5, "five"), l[6], P_(Lb, 4.6, 4.8, 2.1), dict(size="medium", yaw=15, dist=3.6), "push", R),
 (l[6], W(6, "gift"), snd, dict(size="medium", yaw=-30, dist=2.6), "push", R),
 (W(6, "gift"), l[7], P_(Lb, 0.2, 0.6, 0.98), dict(size="medium", yaw=25, dist=2.2, height="high"), "push", R),
 (l[7], l[8], P_(Lb, 0.2, 0.2, 1.3), dict(size="wide", yaw=-20, dist=5.2), "arc", R),
 (l[8], W(8, "Every"), P_(Lb, 0.1, 4.75, 1.3), dict(size="medium", yaw=0, dist=4.2), "push", R),
 (W(8, "Every"), l[9], prof, dict(size="mcu", yaw=-30, dist=1.9), "push", R),
 (l[9], W(9, "loved"), P_(Lb, 0.1, 4.75, 1.4), dict(size="medium", yaw=15, dist=4.4), "push", R),
 (W(9, "loved"), W(9, "senders"), gt, dict(size="mcu", yaw=30, dist=1.9), "push", R),
 (W(9, "senders"), l[10], snd, dict(size="mcu", yaw=-30, dist=1.9), "push", R),
 (l[10], W(10, "gap"), P_(Lb, 0, 1.5, 1.6), dict(size="wide", yaw=25, dist=6.5), "arc", R),
 (W(10, "gap"), l[11], prof, dict(size="medium", yaw=-10, dist=2.8), "push", R),
 (l[11], l[12], gt, dict(size="medium", yaw=40, dist=2.6), "orbit", R),
 (l[12], W(12, "Waiting"), P_(Pk, 0, 4, 2.2), dict(size="wide", yaw=-20, dist=13), "crane", D),
 (W(12, "Waiting"), l[13], sam, dict(size="medium", yaw=-35, dist=2.8), "push", D),
 (l[13], W(13, "name"), sam, dict(size="mcu", yaw=20, dist=1.8), "push", D),
 (W(13, "name"), W(13, "grinning"), P_(Pk, -0.6, 0.8, 1.9), dict(size="medium", yaw=0, dist=3.2), "push", D),
 (W(13, "grinning"), l[14], sam, dict(size="medium", yaw=-25, dist=2.6), "arc", D),
 (l[14], l[15], you, dict(size="mcu", yaw=-15, dist=1.8), "push", R),
 (l[15], W(15, "want"), P_(Ap, 2.2, 1.0, 1.75), dict(size="medium", yaw=-10, dist=2.8), "push", R),
 (W(15, "want"), W(15, "NEAR"), P_(Ap, 0, 2.5, 1.5), dict(size="wide", yaw=-30, dist=6), "arc", R),
 (W(15, "NEAR"), T.dur + 0.15, you, dict(size="medium", yaw=25, dist=3.2), "orbit", R),
]
for i, (t0, t1, at, kw, mv, lk) in enumerate(cams):
    kw.setdefault("height", "chest"); c = Cam(t0, t1, at, into="cut", look=lk, name="s%02d" % i, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.2)
    elif mv == "arc": c.arc(14)
    elif mv == "crane": c.crane(6)
    elif mv == "orbit": c.orbit(-14)
ink_outlines()
