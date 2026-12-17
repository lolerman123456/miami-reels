# NEAR: next door mood (Fowler & Christakis, BMJ 2008: Framingham Heart Study, 4,739 people 1983-2003; happy next door
# neighbour +34%, happy friend within a mile +25%, coworkers no effect, up to three degrees). Nina and Marco are illustrative.
# Sets: St a sunny townhouse street (gardens, fences, tomato plants, mail carrier), Mp the study's network map room.
from studio import *
from modern import *
from modern_look import *
modern_look(); modern_art()
St, Mp = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
l = [L(i)[0] for i in range(16)]
P_ = lambda o, x, y, z: o + V(x, y, z)
WOOD = M("#f2efe6", "planks")

# ---------------- St: houses face -Y with fronts at y 5; gardens y 0.6..4.8; front fence y 0.5; sidewalk y -0.2..-2.2; road y -7.
box((120, 70, 0.04), St + V(0, 20, -0.02), M("#5f9a3e", "grass"), bevel=0, name="lawn")
box((120, 2.2, 0.14), St + V(0, -1.2, 0), M("#cfc8bb", "stone", scale=1.2), bevel=0.01, name="sidewalk")
box((120, 8.5, 0.05), St + V(0, -6.6, 0), M("#3b3f46", "paint", var=0.04), bevel=0, name="road")
for x in range(-60, 60, 6): box((2.6, 0.18, 0.06), St + V(x, -6.6, 0.01), M("#f4f4f0"), bevel=0, name="lane")
box((120, 2.0, 0.14), St + V(0, -11.8, 0), M("#cfc8bb", "stone", scale=1.2), bevel=0.01, name="sidewalk2")
HOUSES = [(-15.5, "#9fc5e8", 2), (-9.6, "#f6d7a7", 2), (-3.2, "#f4b6b0", 2), (3.4, "#c9e4b4", 2), (9.8, "#e7d3f0", 2), (15.8, "#fbe3a1", 1)]
for k, (x, col, fl) in enumerate(HOUSES):
    house(St + V(x, 8, 0), w=5.8, d=6, h=3.0, wall=col, floors=fl, seed=k + 3, door_color=("#2e4f86", "#8e3b30", "#2f5d50")[k % 3])
    box((1.6, 0.7, 0.22), St + V(x, 4.62, 0), M("#b7ada0", "stone"), bevel=0.02, name="step")
# Nina's door: a dark doorway and a hinged panel in front of the house's own door
box((1.3, 0.1, 2.35), St + V(-3.2, 4.93, 0.25), M("#1b1712"), bevel=0, name="doorway")
dp = [box((1.1, 0.1, 2.2), St + V(-2.65, 4.84, 0.27), M("#8e3b30", "planks", scale=0.3), bevel=0.02, name="ndoor"),
      ball(0.06, St + V(-2.25, 4.76, 1.3), M("#d4a840", "gold"), name="knob")]
ndoor = group(dp, "ndoorpiv", at=St + V(-3.75, 4.84, 0.27))
key_move(ndoor, W(13, "door") - 0.2, W(13, "open"), rot=(0, 0, 100), kind="out")
# fences: front pickets along y 0.5 with gate gaps at Nina (x -3.2) and Marco (x 3.4); a side fence at x 0.1
for x0, x1 in ((-18.6, -4.0), (-2.4, 2.6), (4.2, 18.6)):
    for z in (0.35, 0.85): box((x1 - x0, 0.06, 0.1), St + V((x0 + x1) / 2, 0.5, z), WOOD, bevel=0, name="frail")
    for x in [x0 + 0.24 * k for k in range(int((x1 - x0) / 0.24) + 1)]: box((0.12, 0.05, 1.05), St + V(x, 0.46, 0), WOOD, bevel=0.01, name="picket")
for y in [0.6 + 0.26 * k for k in range(16)]: box((0.05, 0.12, 1.0), St + V(0.1, y, 0), WOOD, bevel=0.01, name="spicket")
for x in (-6.3, 6.6):
    for y in [0.6 + 0.26 * k for k in range(16)]: box((0.05, 0.12, 1.0), St + V(x, y, 0), WOOD, bevel=0.01, name="spicket")
# Marco's tomato garden: stakes, leaves, red tomatoes
for k, (x, y) in enumerate(((4.6, 2.0), (5.4, 2.0), (6.0, 3.2), (4.6, 3.4), (5.3, 3.4))):
    cyl(0.03, 1.4, St + V(x, y, 0), M("#7a5a35", "wood"), seg=6, name="stake")
    for j in range(3): ball(0.22, St + V(x + 0.1 * (j - 1), y, 0.45 + 0.35 * j), M("#3f8a35"), squash=(1, 0.8, 0.8), name="leaf")
    for j in range(3): ball(0.09, St + V(x + 0.18 * (j - 1), y - 0.2, 0.55 + 0.3 * j), M("#e0352b", emit=0.15), name="tomato")
box((1.8, 0.8, 0.32), St + V(1.6, 3.6, 0), M("#7a5a35", "planks"), bevel=0.03, name="bed")
for j in range(5): ball(0.16, St + V(1.0 + 0.3 * j, 3.6, 0.42), M(("#e84393", "#f1c40f", "#ffffff")[j % 3], emit=0.1), name="flower")
basket = box((0.6, 0.45, 0.3), St + V(2.6, 1.6, 0.0), M("#b07a4e", "planks"), bevel=0.03, name="basket")
for j in range(4): ball(0.1, St + V(2.45 + 0.1 * j, 1.6, 0.36), M("#e0352b", emit=0.15), name="btomato")
# Nina's moving boxes at her steps (gone weeks later), her planters appear weeks later
mv = [box((0.7, 0.6, 0.55), St + V(-4.5, 3.6, 0), M("#c9a46a", "planks", scale=0.2), bevel=0.02, name="mbox"),
      box((0.6, 0.55, 0.45), St + V(-4.45, 3.6, 0.55), M("#d6b47a", "planks", scale=0.2), bevel=0.02, name="mbox"),
      box((0.7, 0.6, 0.55), St + V(-1.9, 3.7, 0), M("#c9a46a", "planks", scale=0.2), bevel=0.02, name="mbox")]
for b in mv: show_at(b, None, l[13])
for k, x in enumerate((-4.4, -2.0)):
    pl = plant(St + V(x, 3.9, 0.02), h=1.1, seed=k + 9); show_at(pl, l[13], None)
welcome = board(St + V(-3.2, 4.75, 2.6), 1.6, 0.42, ["WELCOME"], col="#f1c40f", ink=("#8e3b30",), name="welcome")
show_at(welcome, l[13], None)
mailbox = [cyl(0.05, 1.0, St + V(-5.8, -0.05, 0), M("#2b2d33", "metal"), seg=8, name="mbpost"),
           box((0.35, 0.6, 0.35), St + V(-5.8, -0.05, 1.0), M("#2e4f86", "metal"), bevel=0.05, name="mailbox")]
box((0.35, 0.6, 0.35), St + V(7.6, -0.05, 1.0), M("#c0392b", "metal"), bevel=0.05, name="mailbox2"); cyl(0.05, 1.0, St + V(7.6, -0.05, 0), M("#2b2d33", "metal"), seg=8, name="mbpost")
# street: parked cars along the far kerb, lamp posts, trees, a bus-stop board
for k, (x, c) in enumerate(((-20, "#2f6fd6"), (-12, "#f2c230"), (-4.5, "#e8e8e8"), (6, "#2e9a6a"), (14, "#d23c3c"), (22, "#2b2b2b"))):
    car(St + V(x, -9.6, 0.05), rot=90, col=c)
for x in (-12.5, 0.5, 12.8): lamp_post(St + V(x, -2.0, 0.14), lit=False)
for x in (-18, 18): tree(St + V(x, -1.9, 0.14), kind="round", h=5.2, seed=int(x) + 50)
street = board(St + V(-12.5, -2.0, 3.2), 2.4, 0.5, ["MAPLE ST"], col="#2f5d50", ink=("#ffffff",), name="streetsign")
nearb = board(St + V(9.8, 4.85, 4.4), 3.6, 1.1, ["NEAR"], col="#0e1a33", ink=("#4f9bff",), emit=3.0, name="near")
show_at(nearb, W(15, "NEAR") - 0.1, None); pop_in(nearb, W(15, "NEAR") - 0.1)
string_lights(St + V(-6.3, 4.6, 2.6), St + V(0.1, 4.6, 2.6), n=14)
nature(St + V(0, 2.6, 0), size=(36, 4), n=60, seed=5, avoid=[(-4.2, 0.4, -2.2, 4.8), (0.2, 0.4, 6.5, 4.8)])
nature(St + V(0, -15, 0), size=(60, 4), n=30, seed=8)
for x in (-24, -10, 4, 20): tree(St + V(x, -13.6, 0.14), kind="round", h=5.5, seed=x + 70)
for k in range(16): tree(St + V(-48 + k * 6.4, 22 + (k % 3) * 3, 0), kind=("round", "pine")[k % 2], h=9 + (k % 4), seed=k + 20)
skyline(St, n=18, dist=(170, 240), seed=6, color="#9fb2c8"); toon_clouds(St, seed=7)
# people
nina = char("nina", St + V(-6.0, -0.9, Z), face=1, expr="sad")
cup = cyl(0.06, 0.16, nina.root.location + V(0.3, -0.05, 0.92), M("#ffffff"), seg=12, name="cup")
nina.walk(0.0, l[1], St + V(-1.0, -0.9, Z), hz=1.3)
key_move(cup, 0.0, l[1], to=St + V(-0.7, -0.95, 0.92), kind="linear")
nina.move(l[1] - 0.01, l[1], St + V(-3.2, 3.7, Z))                     # at her door (hard cut)
nina.turn(l[1], -1); nina.expr(W(1, "shut"), "worried")
show_at(cup, None, l[1]); cup2 = cyl(0.06, 0.16, St + V(-2.9, -0.95, 0.92), M("#ffffff"), seg=12, name="cup2"); show_at(cup2, l[2], l[4])
nina.move(l[2] - 0.01, l[2], St + V(-3.2, -0.9, Z)); nina.turn(l[2], 1)
nina.walk(W(2, "coffee"), l[4] - 0.3, St + V(1.4, -0.9, Z), hz=1.2); nina.expr(W(2, "ground"), "sad"); nina.tilt(W(2, "ground"), l[3], 8)
key_move(cup2, W(2, "coffee"), l[4] - 0.3, to=St + V(1.7, -0.95, 0.92), kind="linear")
nina.turn(W(4, "leans"), -1); nina.expr(W(4, "Morning"), "shocked")
nina.expr(W(5, "almost"), "worried"); nina.gesture(W(5, "almost"), W(5, "laughs"), "shrug")
nina.expr(W(5, "laughs"), "laugh"); nina.gesture(W(5, "takes"), l[6], "reach")
nina.move(l[13] - 0.01, l[13], St + V(-3.2, -0.25, Z)); nina.turn(l[13], 1); nina.expr(l[13], "happy")
nina.gesture(W(13, "waving"), l[15], "wave"); nina.expr(W(13, "waving"), "grin")
nina.expr(l[15], "grin"); nina.gesture(W(15, "find"), T.dur, "point")
marco = char("marco", St + V(3.4, 1.5, Z), face=-1, expr="happy")
marco.gag(W(3, "whistling"), W(3, "waving"), "notes"); marco.expr(W(3, "whistling"), "whistle"); marco.say(W(3, "whistling"), W(3, "waving"))
marco.gesture(W(3, "waving"), l[4], "wave"); marco.expr(W(3, "waving"), "grin")
marco.walk(l[4], W(4, "fence"), St + V(2.0, 1.0, Z), hz=1.6); marco.tilt(W(4, "fence"), l[5], -10)
marco.say(W(4, "Morning"), l[5]); marco.gesture(W(4, "tomatoes"), W(5, "takes"), "reach"); marco.expr(W(4, "Morning"), "grin")
marco.expr(W(5, "laughs"), "laugh")
tom = ball(0.1, St + V(1.7, 0.55, 1.1), M("#e0352b", emit=0.2), name="handtomato"); show_at(tom, W(4, "tomatoes"), l[6])
pop_in(tom, W(4, "tomatoes")); key_move(tom, W(5, "takes"), W(5, "takes") + 0.5, to=St + V(1.15, -0.6, 1.05))
marco.move(l[13] - 0.01, l[13], St + V(4.2, 2.6, Z)); marco.expr(l[13], "grin"); marco.gesture(W(14, "smiles"), l[15], "raise")
mail = char("mail", St + V(13.0, -1.5, Z), face=-1, expr="happy")
mailbag = box((0.4, 0.2, 0.45), St + V(13.25, -1.62, 0.75), M("#7a5a35", "planks"), bevel=0.04, name="mailbag")
mail.walk(l[3], l[4], St + V(7.2, -1.5, Z), hz=1.4); key_move(mailbag, l[3], l[4], to=St + V(7.45, -1.62, 0.75), kind="linear")
mail.gesture(W(3, "carrier"), l[4], "wave"); mail.expr(W(3, "carrier"), "grin")
mail.move(l[13] - 0.01, l[13], St + V(-1.0, -1.5, Z)); key_move(mailbag, l[13] - 0.01, l[13], to=St + V(-0.75, -1.62, 0.75))
mail.walk(l[13], l[14], St + V(-6.5, -1.5, Z), hz=1.3); key_move(mailbag, l[13], l[14], to=St + V(-6.25, -1.62, 0.75), kind="linear")
mail.turn(W(13, "waving"), 1); mail.gesture(W(13, "carrier"), l[14], "wave"); mail.expr(W(13, "carrier"), "laugh")
newguy = char("newguy", St + V(-13.0, -0.9, Z), face=1, expr="neutral"); newguy.hide(0.0); newguy.show(l[13])
gbox = box((0.6, 0.5, 0.45), St + V(-12.7, -1.0, 0.72), M("#c9a46a", "planks", scale=0.2), bevel=0.02, name="gbox"); show_at(gbox, l[13], None)
newguy.walk(l[13], W(14, "smiles"), St + V(-8.4, -0.9, Z), hz=1.3); key_move(gbox, l[13], W(14, "smiles"), to=St + V(-8.1, -1.0, 0.72), kind="linear")
newguy.expr(W(14, "guy"), "happy"); newguy.expr(W(14, "smiles"), "grin"); newguy.turn(W(14, "smiles"), 1)
# neighbours BEHIND the hero line: on porches, in gardens, across the street
porch = crowd_fill(St + V(-12.5, 3.0, Z), ["crowd_01", "crowd_02"], area=(5, 1.5), seed=11)
porch += crowd_fill(St + V(12.5, 3.0, Z), ["crowd_03", "crowd_04", "crowd_05"], area=(7, 1.5), seed=12)
porch += crowd_fill(St + V(0, -12.0, Z), ["crowd_06", "crowd_07", "crowd_08", "crowd_09"], area=(30, 0.8), seed=13)
liven(porch, 0, T.dur, seed=3)
dog_walker = char("crowd_10", St + V(-20, -12.0, Z), face=1, expr="happy"); dog_walker.walk(0, T.dur, St + V(20, -12.0, Z), hz=1.2)
jog = char("crowd_11", St + V(20, -11.6, Z), face=-1, expr="determined"); jog.walk(0, T.dur, St + V(-24, -11.6, Z), hz=2.2)
# ---------------- Mp: the network map room. Big table with a tiny town, glowing people-dots, links; boards on the back wall y 8.
box((30, 26, 0.06), Mp + V(0, 0, 0), M("#3a3530", "planks", scale=1.4), bevel=0, name="mfloor")
box((30, 0.4, 8), Mp + V(0, 8.2, 0), M("#4a5a72", "paint", var=0.03), bevel=0, name="mback")
for sx in (-15, 15): box((0.4, 26, 8), Mp + V(sx, 0, 0), M("#43526a", "paint", var=0.03), bevel=0, name="mside")
light("AREA", Mp + V(0, 0, 7.4), energy=14000, color=(1, 0.95, 0.88), radius=14, reach=40, name="maparea")
light("POINT", Mp + V(-6, -4, 3.5), energy=900, color=(1, 0.8, 0.55), reach=18, name="mapwarm")
box((12.4, 8.4, 0.9), Mp + V(0, 1, 0), M("#5a4632", "wood"), bevel=0.04, name="table")
box((12, 8, 0.04), Mp + V(0, 1, 0.9), M("#6fae52", "grass"), bevel=0, name="tabletop")
for y in (-1.25, 0.75, 2.75): box((12, 0.22, 0.02), Mp + V(0, y + 0.0, 0.94), M("#d8d2c4"), bevel=0, name="mapstreet")
NODE = {}
for i, x in enumerate([-5 + 1.25 * k for k in range(9)]):
    for j, y in enumerate((-2.25, -0.25, 1.75, 3.75)):
        box((0.5, 0.5, 0.35), Mp + V(x, y, 0.94), M(("#f4b6b0", "#9fc5e8", "#f6d7a7", "#c9e4b4")[(i + j) % 4], "paint"), bevel=0.03, name="minih")
        box((0.56, 0.56, 0.08), Mp + V(x, y, 1.29), M("#8e3b30"), bevel=0.02, name="miniroof")
        NODE[(i, j)] = Mp + V(x, y, 1.75)
grey = M("#9aa3ad", emit=0.3); gold = M("#ffd23f", emit=4.0); red = M("#ff4d5e", emit=2.0)
def node(ij, t_on=None, col=gold):
    g = ball(0.17, NODE[ij], grey, name="ng"); h = ball(0.19, NODE[ij], col, name="nh")
    cyl(0.02, 0.45, NODE[ij] - V(0, 0, 0.46), M("#2b2d33", "metal"), seg=6, name="nstem")
    if t_on is None: show_at(h, -1, -0.5)
    else: show_at(g, None, t_on); show_at(h, t_on, None); pop_in(h, t_on)
    return h
def link(a, b, t_on):
    tb = tube([NODE[a], NODE[b]], 0.035, M("#ffd23f", emit=2.5), name="link"); show_at(tb, t_on, None)
A, B, F, C = (3, 1), (4, 1), (6, 2), (0, 0)
R1, R2, R3 = [(4, 2), (2, 1)], [(5, 3), (6, 0), (1, 2)], [(7, 3), (8, 0), (0, 3), (7, 1)]
quiet = [(i, j) for i in range(9) for j in range(4) if (i, j) not in [A, B, F, C] + R1 + R2 + R3]
for ij in quiet: node(ij)
for ij in [(1, 3), (2, 3), (5, 1), (8, 2)]: tube([NODE[ij], NODE[(ij[0] - 1, ij[1])]], 0.025, M("#7d8794", emit=0.4), name="glink")
node(A, W(9, "neighbor")); node(B, W(9, "thirty")); link(A, B, W(9, "thirty"))
node(F, W(10, "Twenty")); link(A, F, W(10, "Twenty"))
node(C, None)
xm = board(NODE[C] + V(0, -0.2, 0.25), 0.8, 0.5, ["0%"], col="#c0392b", ink=("#ffffff",), name="cx"); show_at(xm, W(11, "No"), l[12]); pop_in(xm, W(11, "No"))
ring = tube([NODE[A] + V(3.1 * math.cos(a * math.pi / 16), 3.1 * math.sin(a * math.pi / 16), -0.7) for a in range(33)], 0.03, M("#4f9bff", emit=3.0), name="milering")
show_at(ring, W(10, "mile") - 0.1, l[11]); pop_in(ring, W(10, "mile") - 0.1)
for k, (grp, src) in enumerate(((R1, A), (R2, R1[0]), (R3, R2[0]))):
    t = W(12, "friends", k + 1)
    for ij in grp: node(ij, t); link(src if k == 0 else grp[0] if ij != grp[0] else src, ij, t)
title = board(Mp + V(0, 7.9, 4.9), 9.0, 1.5, ["FRAMINGHAM", "HEART STUDY"], col="#c0392b", ink=("#ffffff", "#ffd86b"), name="title")
ppl = board(Mp + V(-8.6, 7.9, 2.4), 5.0, 1.8, ["4,739 PEOPLE", "20 YEARS"], col="#1f2a38", ink=("#ffd86b", "#ffffff"), name="ppl")
show_at(ppl, W(6, "five"), None); pop_in(ppl, W(6, "five"))
nb = board(Mp + V(8.6, 7.9, 2.4), 5.0, 1.8, ["NEXT DOOR", "+34%"], col="#1f2a38", ink=("#ffffff", "#7affc0"), name="nb")
show_at(nb, W(9, "thirty"), None); pop_in(nb, W(9, "thirty"))
fr = board(Mp + V(8.6, 7.9, 0.4), 5.0, 1.6, ["FRIEND < 1 MILE", "+25%"], col="#1f2a38", ink=("#ffffff", "#7affc0"), name="fr")
show_at(fr, W(10, "Twenty"), None); pop_in(fr, W(10, "Twenty"))
uni = board(Mp + V(-8.6, 7.9, 4.6), 5.0, 1.2, ["HARVARD + UC SAN DIEGO"], col="#a51c30", ink=("#ffffff",), name="uni")
show_at(uni, W(6, "Harvard"), None); pop_in(uni, W(6, "Harvard"))
steps = board(Mp + V(-8.6, 7.9, 0.4), 5.0, 1.6, ["3 STEPS OUT"], col="#1769ff", ink=("#ffffff",), name="steps")
show_at(steps, W(12, "spreading"), None); pop_in(steps, W(12, "spreading"))
cal = board(Mp + V(0, 7.9, 2.8), 4.2, 1.2, ["1983 - 2003"], col="#2f5d50", ink=("#ffffff",), name="cal")
show_at(cal, W(6, "twenty"), None); pop_in(cal, W(6, "twenty"))
mass = board(Mp + V(0, 7.9, 1.2), 4.2, 1.1, ["MASSACHUSETTS"], col="#34495e", ink=("#ffffff",), name="mass")
show_at(mass, W(7, "Massachusetts"), None); pop_in(mass, W(7, "Massachusetts"))
# office corner (coworkers): two desks at x -10, a happy worker beside a flat one
for k, y in enumerate((-4.5, -7.0)):
    box((2.4, 1.1, 0.76), Mp + V(-10, y, 0), M("#8a6440", "wood"), bevel=0.03, name="odesk")
    box((0.8, 0.06, 0.5), Mp + V(-9.6, y + 0.2, 0.8), M("#1b1d21", "metal"), bevel=0.02, name="omon")
    box((0.7, 0.02, 0.42), Mp + V(-9.6, y + 0.16, 0.84), M("#bfe0ff", emit=2.5), bevel=0, name="omonscr")
cw1 = char("crowd_12", Mp + V(-10.8, -4.0, Z), face=1, expr="grin"); cw1.gesture(l[11], l[12], "raise"); cw1.say(l[11], W(11, "No"))
cw2 = char("crowd_13", Mp + V(-10.8, -6.5, Z), face=1, expr="neutral"); cw2.expr(W(11, "No"), "sleep"); cw2.gag(W(11, "No"), l[12], "zzz")
cwb = board(Mp + V(-10, -2.9, 2.1), 3.0, 0.9, ["COWORKERS: 0%"], col="#c0392b", ink=("#ffffff",), name="cwb")
show_at(cwb, W(11, "coworkers"), None); pop_in(cwb, W(11, "coworkers"))
prof = char("prof", Mp + V(7.4, -3.6, Z), face=-1, expr="determined")
prof.say(l[6], l[13]); prof.gesture(W(6, "Harvard"), W(6, "five"), "point"); prof.gesture(W(8, "mapped"), W(8, "happy"), "raise")
prof.expr(W(9, "thirty"), "grin"); prof.gesture(W(9, "thirty"), l[10], "point"); prof.gesture(W(10, "Twenty"), l[11], "hips")
prof.expr(W(11, "No"), "smug"); prof.gesture(W(11, "No"), l[12], "shrug"); prof.expr(W(12, "spreading"), "shocked"); prof.gesture(W(12, "Friends"), l[13], "raise")
team = crowd_fill(Mp + V(0, -4.6, Z), ["crowd_14", "crowd_15", "crowd_16"], area=(8, 0.8), seed=21)
team += crowd_fill(Mp + V(0, 6.5, Z), ["crowd_01", "crowd_02", "crowd_05"], area=(12, 0.6), seed=22)
liven(team, l[6], l[13], seed=8, gestures=("scratch", "point", "raise", "hips"))
for k, x in enumerate((-13.5, 13.5)): plant(Mp + V(x, 6.5, 0.06), h=1.8, seed=k + 4)
poster(Mp + V(-14.75, 1, 3.0), w=1.6, h=2.0, col="#ffd23f", text="HAPPY?", rot=90, ink="#1f2a38")
poster(Mp + V(14.75, 1, 3.0), w=1.6, h=2.0, col="#1769ff", text="MAP", rot=-90)

D, Mo, G, R_ = "story_day", "story_morning", "story_gold", "story_room"
cams = [
 # 0 hook
 (0.0, W(0, "rub"), nina, dict(size="full", yaw=35, dist=3.6, height="chest"), "hook", Mo),
 (W(0, "rub"), W(0, "scientists"), marco, dict(size="mcu", yaw=-25, dist=1.7, height="eye"), "push", Mo),
 (W(0, "scientists"), l[1], P_(Mp, 0, 1, 1.6), dict(size="wide", yaw=-20, dist=13, height="high"), "crane", R_),
 # 1 new apartment, door shut
 (l[1], W(1, "apartment"), P_(St, -3.2, 4, 2.6), dict(size="wide", yaw=-10, dist=15, height="eye"), "push", Mo),
 (W(1, "apartment"), W(1, "shut"), nina, dict(size="medium", yaw=25, dist=2.6), "push", Mo),
 (W(1, "shut"), l[2], P_(St, -3.2, 4.9, 1.4), dict(size="medium", yaw=0, dist=3.8, height="eye"), "push", Mo),
 # 2 coffee, ground, walks past everyone
 (l[2], W(2, "ground"), P_(St, -2.9, -0.95, 0.95), dict(size="macro", yaw=30, dist=0.9, height="high"), "push", Mo),
 (W(2, "ground"), W(2, "walks"), nina, dict(size="cu", yaw=-20, dist=1.2, height="eye"), "push", Mo),
 (W(2, "walks"), l[3], nina, dict(size="full", yaw=35, dist=4.2), "follow", Mo),
 # 3 Marco whistling, mail carrier
 (l[3], W(3, "whistling"), P_(St, 3.6, 1.8, 1.4), dict(size="wide", yaw=15, dist=10), "arc", Mo),
 (W(3, "whistling"), W(3, "waving"), marco, dict(size="mcu", yaw=-30, dist=1.6, height="eye"), "push", Mo),
 (W(3, "waving"), l[4], mail, dict(size="medium", yaw=40, dist=2.8), "follow", Mo),
 # 4 leans over the fence
 (l[4], W(4, "Morning"), P_(St, 1.7, 0.3, 1.2), dict(size="full", yaw=-20, dist=4.5), "push", Mo),
 (W(4, "Morning"), W(4, "tomatoes"), marco, dict(size="mcu", yaw=-20, dist=1.5, height="eye"), "push", Mo),
 (W(4, "tomatoes"), l[5], P_(St, 1.7, 0.55, 1.1), dict(size="macro", yaw=-50, dist=0.9, height="eye"), "push", Mo),
 # 5 almost says no, laughs, takes one
 (l[5], W(5, "laughs"), nina, dict(size="cu", yaw=30, dist=1.2, height="eye"), "push", Mo),
 (W(5, "laughs"), l[6], P_(St, 1.6, 0.0, 1.2), dict(size="medium", yaw=10, dist=4.0), "arc", Mo),
 # 6 the study
 (l[6], W(6, "Harvard"), P_(Mp, 0, 1, 1.8), dict(size="wide", yaw=0, dist=15, height="eye"), "push", R_),
 (W(6, "Harvard"), W(6, "five"), P_(Mp, -8.6, 7.9, 5.2), dict(size="medium", yaw=5, dist=9, height="eye"), "push", R_),
 (W(6, "five"), W(6, "twenty"), P_(Mp, -8.6, 7.9, 3.3), dict(size="medium", yaw=-5, dist=6.5, height="eye"), "push", R_),
 (W(6, "twenty"), l[7], prof, dict(size="medium", yaw=-35, dist=2.8), "push", R_),
 # 7 Framingham
 (l[7], W(7, "Massachusetts"), P_(Mp, 0, 7.9, 5.6), dict(size="medium", yaw=0, dist=8, height="eye"), "pull", R_),
 (W(7, "Massachusetts"), l[8], P_(Mp, 0, 1, 1.4), dict(size="wide", yaw=35, dist=9, height="high"), "arc", R_),
 # 8 mapped who was friends
 (l[8], W(8, "door"), P_(Mp, -1, 0.5, 1.5), dict(size="medium", yaw=-40, dist=4.5, height="high"), "track", R_),
 (W(8, "door"), W(8, "happy"), P_(Mp, 0, -0.25, 1.4), dict(size="cu", yaw=10, dist=2.4, height="high"), "push", R_),
 (W(8, "happy"), l[9], team[0], dict(size="medium", yaw=20, dist=2.6), "push", R_),
 # 9 next door +34%
 (l[9], W(9, "thirty"), P_(Mp, -0.6, -0.25, 1.7), dict(size="medium", yaw=0, dist=4.5, height="high"), "push", R_),
 (W(9, "thirty"), W(9, "likely"), P_(Mp, 8.6, 7.9, 3.3), dict(size="medium", yaw=-10, dist=6.5, height="eye"), "push", R_),
 (W(9, "likely"), l[10], prof, dict(size="mcu", yaw=-30, dist=1.7, height="eye"), "push", R_),
 # 10 friend within a mile +25%
 (l[10], W(10, "Twenty"), P_(Mp, 0.8, 0.8, 1.0), dict(size="wide", yaw=0, dist=7, height="top"), "crane", R_),
 (W(10, "Twenty"), l[11], P_(Mp, 8.6, 7.9, 1.2), dict(size="medium", yaw=10, dist=6.5, height="eye"), "push", R_),
 # 11 coworkers: no effect
 (l[11], W(11, "No"), P_(Mp, -10.2, -5.0, 1.6), dict(size="medium", yaw=40, dist=6.5, height="eye"), "push", R_),
 (W(11, "No"), W(11, "close"), cw2, dict(size="mcu", yaw=40, dist=1.6, height="eye"), "push", R_),
 (W(11, "close"), l[12], P_(Mp, -1, 0, 1.6), dict(size="medium", yaw=-25, dist=5.0, height="high"), "push", R_),
 # 12 friends of friends of friends
 (l[12], W(12, "friends", 2), P_(Mp, 0, 1, 1.4), dict(size="wide", yaw=-15, dist=9, height="high"), "arc", R_),
 (W(12, "friends", 2), l[13], P_(Mp, 0.5, 1, 1.0), dict(size="wide", yaw=0, dist=8, height="top"), "pull", R_),
 # 13 weeks later: door open, waving
 (l[13], W(13, "open"), P_(St, -3.2, 3.0, 1.4), dict(size="full", yaw=-15, dist=6.5), "push", D),
 (W(13, "open"), W(13, "waving"), nina, dict(size="mcu", yaw=25, dist=1.6, height="eye"), "push", D),
 (W(13, "waving"), l[14], mail, dict(size="medium", yaw=-40, dist=2.8), "follow", D),
 # 14 the new guy smiles back
 (l[14], W(14, "smiles"), newguy, dict(size="medium", yaw=30, dist=2.6), "follow", D),
 (W(14, "smiles"), l[15], newguy, dict(size="cu", yaw=20, dist=1.2, height="eye"), "push", D),
 # 15 the street, NEAR
 (l[15], W(15, "find"), P_(St, -1, 2.5, 1.2), dict(size="wide", yaw=-15, dist=14, height="high"), "crane", G),
 (W(15, "find"), W(15, "NEAR"), nina, dict(size="medium", yaw=30, dist=2.6), "push", G),
 (W(15, "NEAR"), T.dur + 0.15, P_(St, 9.8, 4.85, 4.9), dict(size="medium", yaw=-5, dist=8, height="eye"), "pull", G),
]
follow_of = {}
for i, (t0, t1, at, kw, mv, lk) in enumerate(cams):
    kw.setdefault("height", "high" if kw.get("size") == "wide" else "chest"); c = Cam(t0, t1, at, into="cut", look=lk, name="s%02d" % i, **kw)
    if mv == "hook": c.hook(0.9).arc(-8)
    elif mv == "push": c.push(0.25)
    elif mv == "pull": c.pull(0.3)
    elif mv == "arc": c.arc(16)
    elif mv == "crane": c.crane(8)
    elif mv == "track": c.track(1.2)
    elif mv == "follow": c.follow(at)
    if i == 0: c.follow(nina)
ink_outlines()
