# TruLoader: Two Football Fields (stopping distance; FMCSA "Our Roads, Our Safety": a loaded truck at 65 mph needs nearly
# two football fields to stop, 20-40% farther than a car). Modern: a highway, a football field beside it, a truck-stop lot.
from studio import *
from modern import *
from modern_look import *
modern_look()
H, D = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
l1, l2, l3, l4, l5, l6 = (L(i)[0] for i in range(1, 7))
mroad(H, length=500, width=12)
for s in (-1, 1): box((70, 500, 0.04), H + V(s * 41, 0, -0.02), M("#6aa04a", "grass", scale=3), bevel=0, name="verge")
# a football field right beside the highway: 2 fields end to end = the stopping distance
F0 = H + V(30, 40, 0)
for k in range(2):
    box((49, 110, 0.05), F0 + V(0, k * 110, 0), M("#3f9a45", "grass", scale=2), bevel=0, name="field")
    for yl in range(0, 101, 10):
        box((49, 0.35, 0.06), F0 + V(0, k * 110 - 50 + yl, 0), M("#f4f4f0"), bevel=0, name="yardline")
    for s in (-1, 1):
        cyl(0.15, 6, F0 + V(0, k * 110 + s * 54, 0), M("#f2c230"), seg=10, name="goalpost")
        box((6, 0.25, 0.25), F0 + V(0, k * 110 + s * 54, 3.0), M("#f2c230"), bevel=0, name="crossbar")
for y in range(-200, 260, 26): tree(H + V(-15 - (y % 3) * 4, y, 0), kind="round", h=5, seed=y + 300)
city_block(H, side=-1, n=8, y0=320, step=16, seed=41)
mountains(H, n=12, dist=(330, 460), h=(60, 120), seed=8); toon_clouds(H, seed=9); skyline(H, n=24, dist=(150, 230), seed=5, color="#b9c4d4")
def billboard(at, lines, col="#1f2a38"):
    parts = [cyl(0.25, 7.5, at, M("#5d6672"), seg=12, name="bb_post"), box((10, 0.4, 4.4), at + V(0, 0, 7.3), M(col), bevel=0.05, name="bb_board")]
    for k, (txt, sz, cl) in enumerate(lines):
        parts.append(text3d(txt, at + V(0, -0.25, 10.6 - k * 1.45), size=sz, mat=M(cl, emit=0.3), depth=0.04, name="bb_text"))
    return group(parts, "billboard", at=at)
billboard(H + V(-11, 150, 0), [("80,000 LBS AT 65 MPH", 0.7, "#ffffff"), ("~2 FOOTBALL FIELDS", 1.0, "#ffd86b"), ("TO STOP", 0.8, "#ffffff")])
billboard(H + V(-11, 215, 0), [("A TRUCK NEEDS UP TO", 0.65, "#ffffff"), ("40% MORE ROOM", 1.05, "#ff6b6b"), ("THAN A CAR  (FMCSA)", 0.6, "#ffffff")], col="#3a1f2a")
# the truck: highway speed, then hard braking over the two fields
tk = semi(H + V(3.2, -30, 0.0), rot=180)
key_move(tk, 0.0, l2, to=H + V(3.2, 40, 0.0), kind="linear")
key_move(tk, l2, l4, to=H + V(3.2, 250, 0.0), kind="out")
cr = car(H + V(-3.0, -22, 0.05), rot=0, col="#d23c3c")
key_move(cr, 0.0, l1, to=H + V(3.2, 30, 0.05), kind="inout")
key_move(cr, l1, l4, to=H + V(3.2, 420, 0.05), kind="in")

# ---- D: the truck-stop lot at the end
box((80, 60, 0.06), D + V(0, -10, 0), M("#6b6f76", "paint", var=0.06), bevel=0, name="lot")
for x in range(-30, 34, 5): box((0.15, 9, 0.07), D + V(x, 2, 0), M("#f4f4f0"), bevel=0, name="stall")
semi(D + V(-6.5, 6, 0), rot=0, cab="#2f6fd6"); semi(D + V(6.5, 6, 0), rot=0)
box((20, 8, 6), D + V(0, 30, 0), M("#c9a26a"), bevel=0.05, name="travelcenter")
sign("FUEL  •  FOOD  •  SHOWERS", D + V(0, 25.9, 4.3), w=12, h=1.2, board="#1f2a38", ink="#ffffff", posts=False, size=0.55)
city_block(D, side=1, n=4, y0=50, step=14, seed=51); mountains(D, n=10, dist=(330, 460), h=(60, 110), seed=6); toon_clouds(D, seed=7)
drv = char("driver", D + V(0, -4, Z), face=-1, expr="determined"); drv.hide(0.0); drv.show(l5 - 0.15)
drv.expr(W(5, "clean"), "smug"); drv.expr(W(6, "loads"), "grin"); drv.gesture(W(6, "Find"), T.dur + 1, "point")
ph = phone_in_hand(drv, side=-1, screen="#e8562a"); show_at(ph, l6 - 0.1, None)
end_sign = group([box((7.2, 0.3, 1.8), D + V(0, 25.7, 7.4), M("#0e1b2e"), bevel=0.05, name="tl_board"),
                  text3d("TRULOADER", D + V(0, 25.5, 8.5), size=1.0, mat=M("#ffffff", emit=0.5), depth=0.04),
                  text3d("BETTER LOADS", D + V(0, 25.5, 7.75), size=0.45, mat=M("#e8562a", emit=0.5), depth=0.03)], "tl_sign")
show_at(end_sign, l6 - 0.15, None)

P_ = lambda o, x, y, z: o + V(x, y, z)
def tky(t):
    if t <= l2: return -30 + 70 * t / l2
    u = min(1, (t - l2) / (l4 - l2)); return 40 + 210 * (1 - (1 - u) ** 3)
TP = lambda t0, t1, z=2.4: H + V(3.2, tky((t0 + t1) / 2), z)
S, SL = "story_day", "story_late"
Cam(0.0, W(0, "sixty"), TP(0, W(0, "sixty"), 2.8), size="wide", height="chest", yaw=-160, dist=17, look=S, name="hook").hook(0.9)
Cam(W(0, "sixty"), l1, TP(W(0, "sixty"), l1, 2.0) + V(0, 14, 0), size="wide", height="chest", yaw=-150, dist=13, pitch=-8, into="cut", look=S, name="cutin").push(0.2)
Cam(l1, W(1, "physics"), TP(l1, W(1, "physics"), 2.5), size="wide", height="chest", yaw=100, dist=14, into="cut", look=S, name="side").arc(10)
Cam(W(1, "physics"), l2, TP(W(1, "physics"), l2, 3.0) + V(0, 6, 0), size="wide", height="chest", yaw=180, dist=12, pitch=-4, into="cut", look=S, name="front").push(0.25)
Cam(l2, l3, P_(H, -6, 150, 8.5), size="wide", height="chest", yaw=22, dist=24, pitch=2, into="cut", look=S, name="fields").crane(6)
Cam(l3, l4, P_(H, -11, 215, 9.3), size="wide", height="low", yaw=-5, dist=15, pitch=6, look=S, name="bb40").push(0.2)
Cam(l4, l5, TP(l4 - 0.5, l4, 2.5), size="wide", height="chest", yaw=-150, dist=20, pitch=-10, look=SL, name="gap").crane(6)
Cam(l5, l6, drv, size="full", height="chest", yaw=-15, into="cut", look=SL, name="driver").push(0.2)
Cam(l6, T.dur + 0.15, P_(D, 0, 8, 3.6), size="wide", height="chest", yaw=5, dist=14, pitch=8, look=SL, name="end").pull(0.2)
ink_outlines()
