# tl-box: "The Trucker Who Invented the Box" (TruLoader, Dec 18) -- Malcom McLean, 1937 dock -> Ideal X 1956 -> today's ports.
# 3D route (kit/rk.py + kit/char3d.py + kit/rk_modern.py), the astronaut-clone look, DAYTIME (contrast with tl-tape's night).
import math, os, json, random
from mathutils import Vector as V, Matrix
from rk import *
import rk
from char3d import Person

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, "timing.json")))
WORDS = [(w["w"], w["s"], w["e"]) for l in TM["lines"] for w in l["words"]]
def W(word, k=1, after=0.0):
    n = 0
    for (w, s, e) in WORDS:
        if s >= after and w.lower().strip(".,?!") == word.lower().strip(".,?!"):
            n += 1
            if n == k: return s
    raise KeyError(word)
DUR = round(TM["video_end"], 2)
setup(dur=DUR)
from rk_modern import *      # after setup()
day_sky(top=(0.12, 0.32, 0.85), horizon=(0.7, 0.8, 0.95), warm=0.25, strength=0.65)

def vis(ob, windows, kids=True):
    """ob visible only inside [(t_on, t_off), ...]"""
    obs = [ob] + (list(ob.children_recursive) if kids else [])
    for o in obs:
        key(o, -1, hide=True)
        for a, b in windows:
            key(o, a, hide=False); key(o, b, hide=True)
    rk._const(obs)

PLANK = M("#7a5a3e", rough=0.85); CONC = M("#8d8a83", rough=0.8)

# ============================================================== SET A: Hoboken dock, 1937 (warm afternoon)
A = V((0, 0, 0))
water(A + V((0, 70, 0)), (700, 110), col="#2a5f78")
box((220, 60, 1.5), A + V((0, -16, -1.5)), PLANK, bevel=0.0, name="a_pier")
for k in range(70): box((0.06, 60, 0.01), A + V((-110 + k * 3.2, -16, 0.0)), M("#5e4430", rough=0.9), bevel=0.0, name="a_seam")
ship(A + V((8, 23.5, 0)), length=90, beam=15, hull="#3a3f46", deck="#6b5a46", tanker=False, name="a_ship")
mast = cyl(0.35, 18, A + V((-6, 21, 3.9)), M("#5a4a3a", rough=0.7), seg=12, name="a_mast")
tube([A + V((-6, 21, 18)), A + V((-6, 16, 12)), A + V((-6, 12.5, 7.5))], 0.18, M("#5a4a3a", rough=0.7), name="a_boom", order=2)
tube([A + V((-6, 12.5, 7.5)), A + V((-6, 12.5, 2.2))], 0.02, M("#2a2c30", rough=0.5), name="a_rope", order=2)
net = ball(1.0, A + V((-6, 12.5, 1.5)), M("#8a7a5a", rough=0.95), scale=(1.1, 1.1, 0.8), name="a_net")
for x in range(-40, 50, 9): cyl(0.28, 0.7, A + V((x, 13.2, 0)), M("#2a2c30", rough=0.5, metal=0.5), seg=16, name="a_bollard")
for x in (-20, 20): tube([A + V((x, 13.2, 0.6)), A + V((x + 3, 16, 1.5)), A + V((x + 5, 16.5, 4.0))], 0.05, M("#c8b48a", rough=0.9), name="a_line")
wh = warehouse(A + V((0, -18, 0)), w=70, d=22, h=11, col="#8a4a3a", doors=6, sign="HOBOKEN PIER 3", name="a_wh")
whg = group("a_whg", wh, at=A + V((0, -18, 0))); whg.rotation_euler.z = math.radians(180)
c8 = board(A + V((14, -17.8, 7.0)), 2.6, 1.4, ["8:00 AM"], yaw=180, bg="#f4f2ec", fg="#1b1d22", name="a_clock8")
c5 = board(A + V((14, -17.8, 7.0)), 2.6, 1.4, ["5:00 PM"], yaw=180, bg="#f4f2ec", fg="#b3261e", name="a_clock5")
vis(c8, [(-1, W("All"))]); vis(c5, [(W("All"), DUR + 1)])
oldt = old_truck(A + V((-8, 3.0, 0)), yaw=0, col="#2f5d4a", name="a_truck")
bales = []
for i in range(6):
    b = bale(A + V((-10.2 + (i % 3) * 1.15, 3.0 + (-0.3 if i < 3 else 0.3), 0.875)), name=f"a_bale{i}"); bales.append(b)
pile = []
for i in range(8):
    b = bale(A + V((-4.6 + (i % 4) * 1.15, 11.6, 0.0 + (i // 4) * 0.72)), name=f"a_pile{i}"); pile.append(b)
# carry cycle: bed bales vanish one by one, pile bales appear one by one (between line 1 and line 2's end)
tA, tB = W("full") - 0.5, W("hand") + 0.3
for i, b in enumerate(bales): vis(b, [(-1, tA + (tB - tA) * (i + 0.5) / 7)])
for i, b in enumerate(pile): vis(b, [(tA + (tB - tA) * (i + 1.0) / 9, DUR + 1)])
for k in range(10):
    box((1.0, 1.0, 1.0), A + V((20 + (k % 4) * 1.05, -6 + (k // 4) * 1.05, 0)), M("#8a6a46", rough=0.85), bevel=0.03, name="a_crate")
for k in range(6): cyl(0.35, 1.0, A + V((26 + (k % 3) * 0.75, -4 + (k // 3) * 0.75, 0)), M("#5a3a2a", rough=0.7), seg=20, name="a_barrel")
for k in range(5):
    g = group(f"a_gull{k}", gull(A + V((-20 + k * 9, 18 + k, 12 + k % 3))), at=A + V((-20 + k * 9, 18 + k, 12 + k % 3)))
    key(g, 0, loc=A + V((-30 + k * 9, 18 + k, 12 + k % 3))); key(g, DUR, loc=A + V((10 + k * 9, 20 + k, 13 + k % 3)))
sun(A + V((0, 0, 50)), energy=3.6, rot=(-38, 12, 150), col=(1.0, 0.84, 0.62), name="a_sun")
light("AREA", A + V((0, -40, 30)), 8100, col=(0.7, 0.8, 1.0), size=60, rot=(50, 0, 0), name="a_fill")
mal = Person("malcom", at=A + V((-5.0, 1.2, 0)), yaw=-25, outfit="#7a5638", hair="#3a2a1e", hat="flatcap", hat_color="#5a4a3c",
             tag_text="", patches=("tag",), seed=3, trim="#d8d2c6")
mal.expr(0, "happy"); mal.pose(0, "hips", dur=0.01); mal.say(W("young") - 0.2, W("Jersey"))
mal.expr(W("waits") - 0.2, "worried"); mal.pose(W("waits"), "cross"); mal.look(W("waits"), yaw=40, pitch=-6)
mal.expr(W("All"), "sleep"); mal.lean_to(W("All"), roll=8); mal.expr(W("Dockworkers"), "worried"); mal.lean_to(W("Dockworkers"), roll=0)
mal.look(W("Dockworkers"), yaw=55); mal.pose(W("one", 1, 16.0), "facepalm"); mal.expr(W("hand"), "sad")
workers = []
for i, (col, hat) in enumerate([("#5a6a7a", "flatcap"), ("#8a3b2a", "flatcap"), ("#4a5a3a", None)]):
    w = Person(f"a_dock{i}", at=A + V((-9.6 + i * 0.4, 1.4 - i * 0.2, 0)), yaw=0, outfit=col, hair="#1b1b1b", hat=hat, hat_color="#3a3a3a", seed=20 + i, collar=True, patches=())
    w.pose(0, "hold2", dur=0.01); w.expr(0, ["determined", "neutral", "angry"][i])
    t = tA + i * 0.9
    while t < tB - 1.5:
        w.walk(t, t + 2.0, A + V((-3.8 + i * 0.6, 10.4, 0)), hz=1.7); w.walk(t + 2.4, t + 4.4, A + V((-9.6 + i * 0.4, 1.6 - i * 0.2, 0)), hz=1.7)
        t += 4.6
    held = bale(V((0, 0, 0)), name=f"a_held{i}"); held.scale = (0.7, 0.7, 0.7); w.hold("R", held, offset=(0.12, -0.05, 0.0))
    workers.append(w)
for i, (x, y, yw, col) in enumerate([(18, -10, 160, "#a85a32"), (24, -12, -150, "#3f5f8a"), (-24, -9, 20, "#6a4a7a"), (-30, 6, 60, "#5a7a4a")]):
    p = Person(f"a_bg{i}", at=A + V((x, y, 0)), yaw=yw, outfit=col, hair="#2a1a12", hat="flatcap" if i % 2 else "fedora", hat_color="#3a3a3a", seed=60 + i, patches=())
    p.pose(0, ["cross", "hips", "hold", "rest"][i], dur=0.01); p.expr(0, ["neutral", "talk", "happy", "smug"][i]); p.say(2 + i, 7 + i)
    if i == 3: p.walk(1.0, 9.0, A + V((x + 9, y - 2, 0)), hz=1.4)

# ============================================================== SET B: the idea -- lift the whole box (golden, dreamy)
B = V((1000, 0, 0))
water(B + V((0, 70, 0)), (500, 110), col="#3a6a8a")
box((160, 50, 1.5), B + V((0, -11, -1.5)), CONC, bevel=0.0, name="b_pier")
ship(B + V((6, 23.5, 0)), length=80, beam=15, hull="#3a3f46", deck="#6b5a46", tanker=False, name="b_ship")
cyl(0.4, 22, B + V((-2, 14, 0)), M("#c8a040", rough=0.5, metal=0.4), seg=16, name="b_cranemast")
tube([B + V((-2, 14, 21)), B + V((-2, 2, 17))], 0.22, M("#c8a040", rough=0.5, metal=0.4), name="b_crane_arm1", order=2)
tube([B + V((-2, 14, 21)), B + V((-2, 23, 17))], 0.22, M("#c8a040", rough=0.5, metal=0.4), name="b_crane_arm2", order=2)
bt = old_truck(B + V((-4.0, 2.0, 0)), yaw=0, col="#2f5d4a", name="b_truck")
idea = container(B + V((-5.0, 2.0, 0.88)), col="#7a5638", length=3.4, name="b_box")
for t, p in [(-1, (-5.0, 2.0, 0.88)), (W("lift") - 0.05, (-5.0, 2.0, 0.88)), (W("whole"), (-5.0, 2.0, 9.0)), (W("onto", 1, 21.0), (-3.0, 18.0, 9.0)), (W("ship", 1, 21.5) + 0.4, (-3.0, 23.0, 4.25))]:
    key(idea, t, loc=B + V(p))
ease_keys(idea)
hook = tube([B + V((-5.0, 2.0, 17)), B + V((-5.0, 2.0, 3.6))], 0.03, M("#2a2c30", rough=0.5), name="b_cable", order=2)
cal37 = board(B + V((-12, 0.0, 0)), 2.0, 1.4, ["1937"], bg="#f4f2ec", fg="#1b1d22", post=1.2, name="b_cal37")
cal56 = board(B + V((-12, -0.04, 0)), 2.0, 1.4, ["1956"], bg="#f4f2ec", fg="#b3261e", post=1.2, name="b_cal56")
vis(cal37, [(-1, W("twenty"))]); vis(cal56, [(W("twenty"), DUR + 1)])
sun(B + V((0, 0, 50)), energy=3.0, rot=(-30, 10, 170), col=(1.0, 0.8, 0.55), name="b_sun")
light("AREA", B + V((0, -40, 30)), 7200, col=(0.85, 0.75, 1.0), size=60, rot=(50, 0, 0), name="b_fill")
malB = Person("malcomB", at=B + V((-9.0, -0.4, 0)), yaw=-10, outfit="#7a5638", hair="#3a2a1e", hat="flatcap", hat_color="#5a4a3c", seed=3, patches=("tag",), trim="#d8d2c6")
malB.expr(0, "neutral"); malB.pose(0, "chin", dur=0.01); malB.expr(W("thinks"), "smug"); malB.pose(W("Why"), "raise"); malB.expr(W("Why"), "happy")
malB.say(W("Why"), W("ship", 1, 21.5) + 0.2); malB.look(W("lift"), yaw=30, pitch=14); malB.pose(W("It"), "cross"); malB.expr(W("takes"), "worried")
malB.expr(W("try"), "determined"); malB.pose(W("try"), "fist"); malB.look(W("It"), yaw=0, pitch=0)
for k in range(4): box((1.0, 1.0, 1.0), B + V((-16 + (k % 2) * 1.05, 4 + (k // 2) * 1.05, 0)), M("#8a6a46", rough=0.85), bevel=0.03, name="b_crate")

# ============================================================== SET C: Newark, April 1956 -- the Ideal X sails
C = V((0, 1000, 0))
water(C + V((0, 80, 0)), (900, 130), col="#2a5a7a")
box((260, 60, 1.5), C + V((0, -16, -1.5)), CONC, bevel=0.0, name="c_pier")
for k in range(26): box((0.3, 60, 0.01), C + V((-130 + k * 10, -16, 0.0)), M("#76736c", rough=0.8), bevel=0.0, name="c_joint")
ideal = ship(C + V((10, 26, 0)), length=160, beam=21, hull="#3a3f46", deck="#6b5a46", tanker=True, name="idealx")
deckbox = []
r = random.Random(56)
for i in range(58):
    row, col_ = i // 10, i % 10
    cb = container(C + V((10 - 62 + col_ * 11.4, 26 - 7.5 + row * 2.75, 4.25)), col=r.choice(["#8a8f96", "#a0a6ad", "#7d838a", "#b3261e"]), length=10.7, name=f"c_box{i}", detail=False)
    cb.parent = ideal; cb.matrix_parent_inverse = Matrix.Translation(ideal.location).inverted(); deckbox.append(cb)
board(C + V((-30, 8, 0)), 7.0, 1.6, ["NEWARK", "APRIL 26, 1956"], bg="#1d2a44", fg="#f4f4f0", post=2.4, name="c_sign")
for x in range(-60, 70, 12): cyl(0.3, 0.7, C + V((x, 14.6, 0)), M("#2a2c30", rough=0.5, metal=0.5), seg=16, name="c_bollard")
for k, x in enumerate((-46, -40, 46)):
    cyl(0.06, 7, C + V((x, 6, 0)), M("#d8d6d0", rough=0.4, metal=0.6), seg=10, name="c_flagpole")
    box((1.8, 0.03, 1.1), C + V((x + 0.95, 6, 5.6)), M(["#b3261e", "#1d2a44", "#f4f2ec"][k], rough=0.6), bevel=0.0, name="c_flag")
key(ideal, -1, loc=C + V((10, 26, 0))); key(ideal, W("leaves"), loc=C + V((10, 26, 0))); key(ideal, W("Five") + 0.3, loc=C + V((48, 26, 0)))
ease_keys(ideal)
for k in range(3): warehouse(C + V((-80 + k * 70, -40, 0)), w=50, d=18, h=12, col=["#7a6a5a", "#8a5a42", "#6a6a72"][k], doors=4, name=f"c_wh{k}")
sun(C + V((0, 0, 50)), energy=3.6, rot=(-48, 8, 130), col=(1.0, 0.95, 0.85), name="c_sun")
light("AREA", C + V((0, -40, 30)), 6750, col=(0.75, 0.85, 1.0), size=70, rot=(50, 0, 0), name="c_fill")
malC = Person("malcomC", at=C + V((-14, 10.6, 0)), yaw=-30, outfit="#2a2f3a", hair="#3a2a1e", hat="fedora", hat_color="#4a3a30", seed=3, patches=("tag",), trim="#f4f2ec")
malC.expr(0, "happy"); malC.pose(0, "hips", dur=0.01); malC.pose(W("leaves"), "wave"); malC.expr(W("fifty"), "grin"); malC.look(W("leaves"), yaw=50)
crowdC = []
for i in range(8):
    p = Person(f"c_crowd{i}", at=C + V((-24 + i * 2.6 + (i % 2) * 0.6, 9.0 + (i % 3) * 0.9, 0)), yaw=180 + (i - 4) * 8,
               outfit=["#5a6a7a", "#8a3b2a", "#2f5d4a", "#c8a040", "#3f5f8a", "#7a4fd0", "#a85a32", "#4a4a52"][i],
               hair=["#1b1b1b", "#7a4a2a", "#3a2a1e", "#b07a3c"][i % 4], hair_style="bun" if i in (2, 5) else "short",
               hat=["fedora", None, "flatcap", None, "fedora", None, "flatcap", "fedora"][i], hat_color="#3a3a3a", seed=80 + i, patches=())
    p.pose(0, ["rest", "hips", "cross", "rest", "hold", "rest", "hips", "cross"][i], dur=0.01); p.expr(0, "neutral")
    p.pose(W("leaves") + 0.1 * i, "wave" if i % 2 == 0 else "raise"); p.expr(W("leaves") + 0.1 * i, "happy" if i % 3 else "grin")
    crowdC.append(p)

# ============================================================== SET D: open sea, five days
D = V((1000, 1000, 0))
water(D, (2000, 2000), col="#1f5a86")
sea = ship(D + V((0, 0, 0)), length=160, beam=21, hull="#3a3f46", deck="#6b5a46", tanker=True, name="sea_ideal")
for i in range(58):
    row, col_ = i // 10, i % 10
    cb = container(D + V((-62 + col_ * 11.4, -7.5 + row * 2.75, 4.25)), col=r.choice(["#8a8f96", "#a0a6ad", "#7d838a", "#b3261e"]), length=10.7, name=f"d_box{i}", detail=False)
    cb.parent = sea; cb.matrix_parent_inverse = Matrix.Translation(sea.location).inverted()
key(sea, W("Five") - 1.0, loc=D + V((-20, 0, 0))); key(sea, W("it", 1, 33.5) + 0.3, loc=D + V((25, 0, 0)))
for k in range(6):
    g = group(f"d_gull{k}", gull(D + V((30 + k * 6, -14 + k * 3, 14 + k))), at=D + V((30 + k * 6, -14 + k * 3, 14 + k)))
    key(g, W("Five") - 1.0, loc=D + V((10 + k * 6, -14 + k * 3, 14 + k))); key(g, W("Houston"), loc=D + V((40 + k * 6, -12 + k * 3, 15 + k)))
sun(D + V((0, 0, 50)), energy=3.8, rot=(-30, 0, -110), col=(1.0, 0.9, 0.75), name="d_sun")
light("AREA", D + V((0, -60, 40)), 9000, col=(0.75, 0.85, 1.0), size=80, rot=(50, 0, 0), name="d_fill")

# ============================================================== SET E: Houston dock -- 58 trucks waiting
E = V((0, 2000, 0))
water(E + V((0, 80, 0)), (800, 130), col="#2f6a7a")
box((300, 60, 1.5), E + V((0, -16, -1.5)), CONC, bevel=0.0, name="e_pier")
road(E + V((0, 7.5, 0.0)), length=300, axis="x", dashes=False, name="e_lane")
hship = ship(E + V((0, 26, 0)), length=160, beam=21, hull="#3a3f46", deck="#6b5a46", tanker=True, name="e_ideal")
for i in range(50):
    row, col_ = i // 10, i % 10
    container(E + V((-62 + col_ * 11.4, 26 - 7.5 + row * 2.75, 4.25)), col=r.choice(["#8a8f96", "#a0a6ad", "#7d838a", "#b3261e"]), length=10.7, name=f"e_box{i}", detail=False)
cr = gantry_crane(E + V((40, 13, 0)), h=26, span=12, boom=30, col="#c8a040", name="e_crane")
lifted = container(E + V((40, 22, 13)), col="#8a8f96", length=10.7, name="e_lift")
key(lifted, -1, loc=E + V((40, 22, 13))); key(lifted, W("Fifty", 2) - 0.2, loc=E + V((40, 22, 13)))
key(lifted, W("hook") - 0.3, loc=E + V((40, 9.0, 13))); key(lifted, W("hook") + 0.2, loc=E + V((40, 9.0, 1.42))); ease_keys(lifted)
trucks = []
for k in range(7):
    x = 40 - k * 22
    tr = semi(E + V((x - 4, 7.5 + (k % 2) * 0.0 - 1.8, 0)), yaw=180, cab=["#c8352f", "#1769ff", "#2f8a52", "#e07a2e", "#7a4fd0", "#d9b02a", "#3f8fa8"][k],
              trailer=["#8a8f96", "#a0a6ad", "#7d838a", "#b3261e", "#8a8f96", "#a0a6ad", "#7d838a"][k], tape=False, length=10.7, name=f"e_truck{k}", lights_on=True)
    trucks.append(tr)
# they drive straight off, west along the lane, in order (each one starts after the one in front, never overlapping)
for k, tr in enumerate(trucks):
    x = 40 - k * 22; y = 7.5 - 1.8
    t0 = W("drive") - 0.3 + k * 0.05
    key(tr["root"], -1, loc=E + V((x - 4, y, 0))); key(tr["root"], t0, loc=E + V((x - 4, y, 0)))
    key(tr["root"], t0 + 6.0, loc=E + V((x - 4 - 120, y, 0))); ease_keys(tr["root"], "LINEAR") if False else None
show(lifted, None, W("drive") - 0.35)
board(E + V((-60, -4, 0)), 6.0, 1.6, ["PORT OF HOUSTON", "MAY 1956"], bg="#1d2a44", fg="#f4f4f0", post=2.4, name="e_sign")
for i in range(7):
    p = Person(f"e_drv{i}", at=E + V((30 - i * 9.5, 2.4 - (i % 2) * 1.2, 0)), yaw=200 - i * 10, outfit=["#5a6a7a", "#2f5d4a", "#8a3b2a", "#3f5f8a", "#c8a040", "#4a4a52", "#a85a32"][i],
               hair=["#1b1b1b", "#7a4a2a", "#3a2a1e", "#b07a3c"][i % 4], hat=["flatcap", "fedora", "cap", None, "flatcap", "cap", None][i], hat_color="#3a3a3a", seed=100 + i, patches=())
    p.pose(0, ["cross", "hips", "rest", "hold", "rest", "cross", "hips"][i], dur=0.01); p.expr(0, ["neutral", "happy", "talk", "smug", "neutral", "happy", "talk"][i])
    p.look(W("waiting"), yaw=40, pitch=6); p.expr(W("hook"), "grin" if i % 2 else "happy"); p.pose(W("drive") + 0.1 * i, "wave" if i % 2 else "raise")
sun(E + V((0, 0, 50)), energy=3.8, rot=(-55, 10, 120), col=(1.0, 0.95, 0.86), name="e_sun")
light("AREA", E + V((0, -50, 35)), 9000, col=(0.75, 0.85, 1.0), size=80, rot=(50, 0, 0), name="e_fill")

# ============================================================== SET F: the cost (an office, 1956)
F = V((1000, 2000, 0))
box((14, 12, 0.05), F + V((0, 3, -0.05)), M("#6a5444", rough=0.4, spec=0.5), bevel=0.0, name="f_floor")
box((14, 0.3, 4.2), F + V((0, 9, 0)), M("#d9cdb4", rough=0.8), bevel=0.0, name="f_wallN")
for sx in (-1, 1): box((0.3, 12, 4.2), F + V((sx * 7, 3, 0)), M("#cfc3a8", rough=0.8), bevel=0.0, name="f_wall")
chart, bars = bar_chart(F + V((0, 7.6, 0)), [("OLD WAY", 1.0, "#5a5f66"), ("BOXES", 0.03, "#e33b2e")], h=2.8, w=3.4, title="COST PER TON",
                        t_grow=(W("Loading") - 0.2, W("ton") + 0.2), name="f_chart")
p1 = board(F + V((-1.05, 7.45, 2.55)), 1.3, 0.5, ["$5.83"], bg="#f4f2ec", fg="#1b1d22", depth=0.02, frame="#f4f2ec", name="f_p1")
p2 = board(F + V((1.05, 7.45, 1.0)), 1.3, 0.5, ["$0.16"], bg="#f4f2ec", fg="#e33b2e", depth=0.02, frame="#f4f2ec", name="f_p2")
vis(p1, [(W("five", 1, 43.0) , DUR + 1)]); vis(p2, [(W("sixteen") - 0.1, DUR + 1)])
for x in (-6.2, -5.4): box((0.75, 0.6, 1.4), F + V((x, 6.5, 0)), M("#6b5a46", rough=0.6), bevel=0.02, name="f_cabinet")
desk(F + V((-3.6, 3.8, 0)), w=2.0, d=0.9, name="f_desk")
cyl(0.15, 0.45, F + V((-4.2, 4.0, 0.8)), M("#2a5a3a", rough=0.4, metal=0.3), seg=20, r2=0.07, name="f_lamp")
box((0.45, 0.32, 0.25), F + V((-3.0, 4.0, 0.8)), M("#3a3a3a", rough=0.4, metal=0.4), bevel=0.03, name="f_typewriter")
light("AREA", F + V((0, 3.5, 3.9)), 600, col=(1, 0.95, 0.85), size=5, name="f_ceil")
light("POINT", F + V((-4.2, 3.8, 1.4)), 120, col=(1, 0.8, 0.5), size=0.2, name="f_lamplight")
acct = Person("accountant", at=F + V((2.6, 6.4, 0)), yaw=-25, outfit="#f4f4f0", hair="#2a1a12", seed=41, trim="#2a2f3a", tag_text="")
acct.pose(0, "hold", dur=0.01); acct.expr(0, "smug"); acct.say(W("Here's"), W("ton") + 0.2); acct.pose(W("Loading"), "point", side=-1); acct.look(W("Loading"), yaw=55)
acct.expr(W("sixteen"), "shocked"); acct.pose(W("sixteen"), "shrug")
pad = box((0.22, 0.03, 0.3), V((0, 0, 0)), M("#f4f2ec", rough=0.7), bevel=0.01, name="f_pad", origin="center"); acct.hold("L", pad)
malF = Person("malcomF", at=F + V((-2.4, 5.6, 0)), yaw=20, outfit="#2a2f3a", hair="#3a2a1e", hat="fedora", hat_color="#4a3a30", seed=3, patches=("tag",), trim="#f4f2ec")
malF.expr(0, "neutral"); malF.pose(0, "cross", dur=0.01); malF.expr(W("crazy"), "smug"); malF.expr(W("sixteen"), "laugh"); malF.pose(W("sixteen"), "fist"); malF.jump(W("cents", 2) - 0.1, F + V((-2.4, 5.6, 0)))

# ============================================================== SET G: a container port today -- and today's trucker
G = V((2000, 2000, 0))
water(G + V((0, 90, 0)), (900, 140), col="#246a8a")
box((360, 90, 1.5), G + V((0, -25, -1.5)), CONC, bevel=0.0, name="g_quay")
road(G + V((0, 2, 0.0)), length=360, axis="x", dashes=True, name="g_lane")
big = ship(G + V((0, 30, 0)), length=230, beam=32, hull="#1f3a5a", deck="#3a3f46", tanker=False, house_at=-0.42, name="g_ship")
container_stack(G + V((-95, 18, 4.25)), nx=14, ny=10, nz=4, seed=7, name="g_deckstack")
for k, x in enumerate((-60, -10, 40)):
    gantry_crane(G + V((x, 12, 0)), h=40, span=16, boom=48, col=["#e04a1f", "#1769ff", "#e04a1f"][k], name=f"g_gantry{k}")
for k in range(5): container_stack(G + V((-150 + k * 62, -52, 0)), nx=4, ny=6, nz=4, seed=20 + k, name=f"g_yard{k}")
gl = container(G + V((-10, 24, 24)), col="#2f8a52", length=12.2, name="g_hoist")
key(gl, -1, loc=G + V((-10, 24, 24))); key(gl, W("Today") - 0.2, loc=G + V((-10, 24, 24))); key(gl, W("world"), loc=G + V((-10, 12, 24))); ease_keys(gl)
mtrucks = []
for k in range(5):
    tr = semi(G + V((-40 + k * 28, -1.8, 0)), yaw=180, cab=["#c8352f", "#1769ff", "#2f8a52", "#e07a2e", "#f4f4f0"][k], trailer=CONTAINER_COLS[k], tape=True, length=12.2, name=f"g_truck{k}", lights_on=True)
    key(tr["root"], -1, loc=G + V((-40 + k * 28, -1.8, 0))); key(tr["root"], W("That") - 0.5, loc=G + V((-40 + k * 28, -1.8, 0)))
    key(tr["root"], DUR, loc=G + V((-40 + k * 28 - 70, -1.8, 0)))
    mtrucks.append(tr)
hero = container(G + V((42, -17, 0)), col="#c8352f", length=12.2, name="g_hero")
board(G + V((60, -6, 0)), 6.4, 1.6, ["PORT", "GATE 4"], bg="#1d2a44", fg="#f4f4f0", post=2.6, name="g_gate")
for k in range(6): cone(G + V((44 + k * 1.6, -6.2, 0)), name="g_cone")
sun(G + V((0, 0, 60)), energy=4.0, rot=(-58, 10, 140), col=(1.0, 0.96, 0.88), name="g_sun")
light("AREA", G + V((0, -60, 40)), 11700, col=(0.75, 0.85, 1.0), size=90, rot=(50, 0, 0), name="g_fill")
dee = Person("dee", at=G + V((26.5, -9.0, 0)), yaw=-20, outfit="#1769ff", hair="#2a1a12", hair_style="bun", hat="cap", hat_color="#1b1d22", seed=9, tag_text="TRUCKER", trim="#f4f4f0")
dee.expr(0, "neutral"); dee.pose(0, "hips", dur=0.01); dee.look(W("Tired", 1, 57.0), yaw=-10); dee.expr(W("Tired", 1, 57.0), "smug"); dee.say(W("Tired", 1, 57.0), W("bio") + 0.2)
ph = phone(V((0, 0, 0)), screen="TruLoader", name="g_phone"); vis(ph, [(W("Find") - 0.2, DUR + 1)]); dee.hold("R", ph, offset=(0, -0.08, 0.04))
dee.pose(W("Find") - 0.1, "hold", side=-1); dee.expr(W("Find"), "grin")
for i, (x, y, yw, col) in enumerate([(20, -16, 30, "#f2c230"), (36, -15, -40, "#e07a2e"), (12, -9, 70, "#2f8a52"), (48, -12, -90, "#5a6a7a")]):
    p = Person(f"g_bg{i}", at=G + V((x, y, 0)), yaw=yw, outfit=col, hair="#2a1a12", hat="hardhat", hat_color=["#f2c230", "#f4f4f0", "#e07a2e", "#f2c230"][i], seed=120 + i, patches=("tag",), tag_text="")
    p.pose(0, ["hold", "point", "hips", "rest"][i], dur=0.01); p.expr(0, ["neutral", "talk", "happy", "neutral"][i]); p.say(49 + i, 53 + i)
    if i in (0, 3): p.walk(49.5, 56.0, G + V((x + (6 if i == 0 else -6), y - 1, 0)), hz=1.5)

# ============================================================== cameras (~38 shots)
def S(t0, t1, keys, into="dissolve"): cam_shot(t0, t1, keys, into=into)
S(0.0, W("It's"), [(0.0, A + V((-40, -14, 14)), A + V((-6, 6, 2)), 22.0), (W("It's"), A + V((-34, -10, 11)), A + V((-6, 6, 2)), 22.0)])
S(W("It's"), W("A"), [(W("It's"), A + V((14, -9.8, 6.4)), A + V((14, -17.8, 7.0)), 30.0), (W("A"), A + V((14, -10.6, 6.6)), A + V((14, -17.8, 7.0)), 30.0)], into="cut")
S(W("A"), W("stuck"), [(W("A"), A + V((-3.4, -2.2, 1.6)), A + V((-5.0, 1.2, 1.45)), 20.0), (W("stuck"), A + V((-3.6, -1.6, 1.6)), A + V((-5.0, 1.2, 1.45)), 20.0)])
S(W("stuck"), W("His"), [(W("stuck"), A + V((18, -8, 6)), A + V((-2, 10, 3)), 22.0), (W("His"), A + V((14, -10, 5)), A + V((-4, 10, 3)), 22.0)])
S(W("His"), W("And"), [(W("His"), A + V((-9.0, -3.2, 2.6)), A + V((-9.0, 3.0, 1.1)), 22.0), (W("And"), A + V((-10.0, -2.6, 2.4)), A + V((-9.4, 3.0, 1.1)), 22.0)])
S(W("And"), W("All"), [(W("And"), A + V((-3.2, -1.5, 1.7)), A + V((-5.0, 1.2, 1.5)), 22.0), (W("All"), A + V((-3.5, -1.2, 1.65)), A + V((-5.0, 1.2, 1.5)), 22.0)], into="cut")
S(W("All"), W("Dockworkers"), [(W("All"), A + V((15.5, -10.2, 6.6)), A + V((14, -17.8, 7.0)), 30.0), (W("Dockworkers"), A + V((15.0, -10.8, 6.8)), A + V((14, -17.8, 7.0)), 30.0)], into="cut")
S(W("Dockworkers"), W("off"), [(W("Dockworkers"), A + V((-16, -3, 2.2)), A + V((-6, 6, 1.2)), 22.0), (W("off"), A + V((-14, -1, 2.0)), A + V((-6, 7, 1.2)), 22.0)])
S(W("off"), W("onto"), [(W("off"), A + V((-6.5, 0.0, 1.5)), A + V((-8.6, 2.4, 1.3)), 20.0), (W("onto"), A + V((-6.2, 0.6, 1.5)), A + V((-8.0, 3.0, 1.3)), 20.0)])
S(W("onto"), W("one", 1, 16.0), [(W("onto"), A + V((2, 6, 1.6)), A + V((-4, 11, 1.2)), 20.0), (W("one", 1, 16.0), A + V((1.5, 6.6, 1.6)), A + V((-4, 11.2, 1.0)), 20.0)])
S(W("one", 1, 16.0), W("And", 1, 18.0), [(W("one", 1, 16.0), A + V((-3.6, -1.3, 1.6)), A + V((-5.0, 1.2, 1.5)), 24.0), (W("And", 1, 18.0), A + V((-3.9, -0.9, 1.6)), A + V((-5.0, 1.2, 1.5)), 24.0)], into="cut")
S(W("And", 1, 18.0), W("Why"), [(W("And", 1, 18.0), B + V((-7.6, -3.0, 1.6)), B + V((-9.0, -0.4, 1.5)), 22.0), (W("Why"), B + V((-7.9, -2.6, 1.6)), B + V((-9.0, -0.4, 1.5)), 22.0)], into="cut")
S(W("Why"), W("lift"), [(W("Why"), B + V((-10.6, -2.4, 1.3)), B + V((-9.0, -0.4, 1.7)), 20.0), (W("lift"), B + V((-10.8, -2.1, 1.3)), B + V((-9.0, -0.4, 1.7)), 20.0)])
S(W("lift"), W("It"), [(W("lift"), B + V((14, -16, 6)), B + V((-4, 10, 5)), 22.0), (W("onto", 1, 21.0), B + V((10, -14, 8)), B + V((-3, 14, 7)), 22.0), (W("It"), B + V((8, -12, 8)), B + V((-3, 18, 5)), 22.0)])
S(W("It"), W("twenty"), [(W("It"), B + V((-7.6, -3.6, 1.6)), B + V((-9.0, -0.4, 1.4)), 22.0), (W("twenty"), B + V((-7.9, -3.2, 1.6)), B + V((-9.0, -0.4, 1.4)), 22.0)])
S(W("twenty"), W("In", 1, 26.0), [(W("twenty"), B + V((-12, -3.8, 1.9)), B + V((-12, 0.0, 1.95)), 20.0), (W("In", 1, 26.0), B + V((-12, -3.4, 1.9)), B + V((-12, 0.0, 1.95)), 20.0)], into="cut")
S(W("In", 1, 26.0), W("an"), [(W("In", 1, 26.0), C + V((-31, -5.0, 3.0)), C + V((-30, 8, 3.2)), 20.0), (W("an"), C + V((-30.5, -4.0, 3.1)), C + V((-30, 8, 3.2)), 20.0)], into="cut")
S(W("an"), W("leaves"), [(W("an"), C + V((-60, -40, 34)), C + V((10, 26, 4)), 24.0), (W("leaves"), C + V((-50, -36, 30)), C + V((10, 26, 4)), 24.0)])
S(W("leaves"), W("with"), [(W("leaves"), C + V((-17, 6.6, 1.6)), C + V((-14, 10.6, 1.5)), 22.0), (W("with"), C + V((-17.4, 7.0, 1.6)), C + V((-14, 10.6, 1.5)), 22.0)])
S(W("with"), W("Five"), [(W("with"), C + V((10, -12, 34)), C + V((20, 26, 5)), 22.0), (W("Five"), C + V((30, -14, 36)), C + V((45, 26, 5)), 22.0)])
S(W("Five"), W("it", 1, 33.5), [(W("Five"), D + V((-90, -80, 46)), D + V((-10, 0, 3)), 22.0), (W("it", 1, 33.5), D + V((-60, -86, 40)), D + V((15, 0, 3)), 22.0)])
S(W("it", 1, 33.5), W("Fifty", 2), [(W("it", 1, 33.5), E + V((-120, -30, 30)), E + V((0, 20, 4)), 26.0), (W("Fifty", 2), E + V((-100, -24, 24)), E + V((0, 20, 4)), 26.0)])
S(W("Fifty", 2), W("waiting"), [(W("Fifty", 2), E + V((60, 1.0, 2.2)), E + V((-60, 5.7, 1.6)), 22.0), (W("waiting"), E + V((58, -0.5, 2.6)), E + V((-60, 5.7, 1.6)), 22.0)])
S(W("waiting"), W("They"), [(W("waiting"), E + V((22, -2.0, 1.7)), E + V((26, 2.4, 1.5)), 22.0), (W("They"), E + V((21.5, -1.5, 1.7)), E + V((26, 2.4, 1.5)), 22.0)], into="cut")
S(W("They"), W("drive"), [(W("They"), E + V((54, -6, 6)), E + V((40, 9, 4)), 24.0), (W("drive"), E + V((52, -5, 5)), E + V((40, 7, 2.5)), 24.0)])
S(W("drive"), W("Here's"), [(W("drive"), E + V((-60, -2.5, 1.8)), E + V((0, 5.7, 1.8)), 22.0), (W("Here's"), E + V((-70, -3.5, 2.2)), E + V((-20, 5.7, 1.8)), 22.0)])
S(W("Here's"), W("Loading"), [(W("Here's"), F + V((3.6, 3.2, 1.7)), F + V((2.6, 6.4, 1.5)), 22.0), (W("Loading"), F + V((3.4, 3.6, 1.7)), F + V((2.6, 6.4, 1.5)), 22.0)], into="cut")
S(W("Loading"), W("five", 1, 43.0), [(W("Loading"), F + V((-1.5, 1.0, 1.9)), F + V((0, 7.6, 2.0)), 22.0), (W("five", 1, 43.0), F + V((-0.8, 2.6, 1.9)), F + V((0, 7.6, 2.0)), 22.0)])
S(W("five", 1, 43.0), W("With", 1, 45.0), [(W("five", 1, 43.0), F + V((-1.0, 5.0, 2.7)), F + V((-1.05, 7.45, 2.75)), 20.0), (W("With", 1, 45.0), F + V((-1.0, 5.3, 2.7)), F + V((-1.05, 7.45, 2.75)), 20.0)], into="cut")
S(W("With", 1, 45.0), W("sixteen"), [(W("With", 1, 45.0), F + V((0.2, 3.0, 1.7)), F + V((0.6, 7.6, 1.4)), 22.0), (W("sixteen"), F + V((0.6, 3.8, 1.6)), F + V((0.9, 7.6, 1.3)), 22.0)])
S(W("sixteen"), W("That"), [(W("sixteen"), F + V((-0.6, 2.6, 1.6)), F + V((-2.4, 5.6, 1.5)), 22.0), (W("That"), F + V((-0.9, 3.0, 1.6)), F + V((-2.4, 5.6, 1.5)), 22.0)], into="cut")
S(W("That"), W("Today"), [(W("That"), G + V((50, -24, 2.2)), G + V((42, -17, 1.4)), 22.0), (W("Today"), G + V((48, -22.5, 2.0)), G + V((42, -17, 1.4)), 22.0)])
S(W("Today"), W("every", 1, 52.0), [(W("Today"), G + V((-120, -40, 40)), G + V((-10, 20, 10)), 24.0), (W("every", 1, 52.0), G + V((-90, -48, 32)), G + V((-10, 20, 10)), 24.0)])
S(W("every", 1, 52.0), W("All"), [(W("every", 1, 52.0), G + V((80, -24, 12)), G + V((-20, 10, 8)), 22.0), (W("All", 1, 54.0), G + V((72, -26, 11)), G + V((-20, 10, 8)), 22.0)])
S(W("All", 1, 54.0), W("Tired", 1, 57.0), [(W("All", 1, 54.0), A + V((-3.4, -1.4, 1.6)), A + V((-5.0, 1.2, 1.5)), 22.0), (W("Tired", 1, 57.0), A + V((-3.7, -1.0, 1.6)), A + V((-5.0, 1.2, 1.5)), 22.0)], into="cut")
S(W("Tired", 1, 57.0), W("Find"), [(W("Tired", 1, 57.0), G + V((28.4, -12.4, 1.7)), G + V((26.5, -9.0, 1.5)), 22.0), (W("Find"), G + V((28.1, -12.0, 1.7)), G + V((26.5, -9.0, 1.5)), 22.0)])
S(W("Find"), W("link"), [(W("Find"), G + V((26.9, -10.9, 1.35)), G + V((26.6, -9.2, 1.15)), 22.0), (W("link"), G + V((26.9, -11.1, 1.35)), G + V((26.6, -9.2, 1.15)), 22.0)], into="cut")
S(W("link"), DUR, [(W("link"), G + V((30, -16, 2.2)), G + V((26.5, -9, 1.6)), 22.0), (DUR, G + V((40, -34, 14)), G + V((10, 0, 4)), 22.0)])
