# TruLoader: Detention (modern: a distribution-center dock, a semi, a highway with billboards)
from studio import *
from modern import *
from modern_look import *
modern_look()
D, H = V(0, 0, 0), V(1000, 0, 0)
Z = 0.06
# ---- D: the dock
box((90, 70, 0.06), D + V(0, -20, 0), M("#6b6f76", "paint", var=0.06), bevel=0, name="lot")
for x in range(-36, 40, 5): box((0.15, 8, 0.07), D + V(x, -10, 0), M("#f4f4f0"), bevel=0, name="stall")
warehouse(D + V(0, 2, 0), w=46, h=10, doors=6)
hour, minute = wall_clock(D + V(-3.5, 1.82, 7.6), r=1.25)
semi(D + V(3.9, -9.4, 0.0), rot=0)
semi(D + V(-11.4, -10.5, 0.0), rot=0, cab="#2f6fd6")
city_block(D + V(0, 0, 0), side=1, n=5, y0=40, step=14, seed=31); city_block(D + V(0, 0, 0), side=-1, n=5, y0=40, step=14, seed=33)
for x in (-30, -22, 22, 30): tree(D + V(x, -16, Z), kind="round", h=4.5, seed=x + 90)
lamp_post(D + V(-8, -6, Z), lit=False); lamp_post(D + V(12, -6, Z), lit=False)
mountains(D, n=12, dist=(330, 460), h=(60, 120), seed=4); toon_clouds(D, seed=5); skyline(D, n=26, dist=(120, 200), seed=3, color="#b9c4d4")
l1, l2, l3, l4, l5, l6 = (L(i)[0] for i in range(1, 7))
key_move(minute, l1 - 0.05, l2, rot=(0, 4 * 360, 0), kind="inout"); key_move(hour, l1 - 0.05, l2, rot=(0, 120, 0), kind="inout")
hour.rotation_euler = (0, math.radians(240), 0)
drv = char("driver", D + V(-3.2, -3.6, 1.31), face=1, expr="happy")       # on the dock edge
drv.gesture(0.2, 1.4, "wave"); drv.expr(l1, "worried"); drv.gesture(l1 + 0.3, l2, "hips"); drv.gag(l1 + 0.5, l2, "zzz")
drv.expr(l2, "angry"); drv.gag(l2 + 0.2, l3, "steam"); drv.hide(l3)
ph = phone_in_hand(drv, side=1, screen="#9fc4ff"); show_at(ph, 0, l1)
wk = char("worker", D + V(1.4, -3.4, 1.31), face=-1, expr="neutral"); wk.gesture(l1 + 0.2, l2 - 0.2, "shrug"); wk.expr(l2, "shocked"); wk.hide(l3)
st = sign("DETENTION", D + V(-3.2, -2.4, 3.55), w=4.2, h=1.0, board="#c21223", ink="#ffffff", posts=False, size=0.55)
show_at(st, l2 + 0.1, l3)
# ---- H: the highway
mroad(H + V(0, 0, 0), length=400, width=12)
for s in (-1, 1):
    box((60, 400, 0.04), H + V(s * 38, 0, -0.02), M("#6aa04a", "grass", scale=3), bevel=0, name="verge")
for y in range(-150, 160, 22): tree(H + V(-14 - (y % 3) * 4, y, 0), kind="round", h=5, seed=y + 300); tree(H + V(15 + (y % 4) * 3, y + 9, 0), kind="pine", h=6, seed=y + 400)
city_block(H + V(0, 0, 0), side=1, n=6, y0=120, step=16, seed=41); city_block(H + V(0, 0, 0), side=-1, n=6, y0=120, step=16, seed=43)
mountains(H, n=12, dist=(330, 460), h=(60, 120), seed=8); toon_clouds(H, seed=9)
def billboard(at, lines, col="#1f2a38", ink="#ffffff"):
    parts = [cyl(0.25, 7.5, at, M("#5d6672"), seg=12, name="bb_post"),
             box((9.5, 0.4, 4.4), at + V(0, 0, 7.3), M(col), bevel=0.05, name="bb_board")]
    for k, (txt, sz, cl) in enumerate(lines):
        parts.append(text3d(txt, at + V(0, -0.25, 10.6 - k * 1.45), size=sz, mat=M(cl, emit=0.3), depth=0.04, name="bb_text"))
    return group(parts, "billboard", at=at)
billboard(H + V(11, 30, 0), [("DRIVERS LOSE", 0.9, "#ffffff"), ("$1.3 BILLION", 1.25, "#7BE07F"), ("A YEAR TO DETENTION", 0.62, "#ffffff")], col="#1f4a35")
billboard(H + V(-11, 70, 0), [("+15 MIN WAITING", 0.85, "#ffffff"), ("+6% CRASH RATE", 0.95, "#ff6b6b"), ("U.S. DOT AUDIT, 2018", 0.55, "#ffffff")], col="#3a1f2a")
tk = semi(H + V(3.2, -10, 0.0), rot=0)
key_move(tk, l3, T.dur + 0.5, to=H + V(3.2, 85, 0.0), kind="linear")
car(H + V(-3.0, 40, 0.05), rot=180, col="#d23c3c"); car(H + V(-3.0, 80, 0.05), rot=180, col="#f2c230")
# ---- the ending: back at the dock, the driver checks the broker on his phone
drv2 = char("driver", D + V(-7.5, -6.2, Z), face=1, expr="determined"); drv2.hide(0.0); drv2.show(l6 - 0.15)
drv2.expr(W(6, "TruLoader"), "grin"); drv2.gesture(W(6, "TruLoader"), T.dur + 1, "point")
ph2 = phone_in_hand(drv2, side=1, screen="#e8562a"); show_at(ph2, l6 - 0.15, None)
end_sign = group([box((7.2, 0.3, 1.8), D + V(-7.5, -1.8, 9.6), M("#0e1b2e"), bevel=0.05, name="tl_board"),
                  text3d("TRULOADER.COM", D + V(-7.5, -1.98, 10.75), size=0.9, mat=M("#ffffff", emit=0.5), depth=0.04),
                  text3d("CHECK THE BROKER FIRST", D + V(-7.5, -1.98, 9.95), size=0.42, mat=M("#e8562a", emit=0.5), depth=0.03)], "tl_sign")
show_at(end_sign, l6 - 0.15, None)

P_ = lambda o, x, y, z: o + V(x, y, z)
TKY = lambda t: -10 + 95 * (t - l3) / (T.dur + 0.5 - l3)
TP = lambda t0, t1, z=2.5: H + V(3.2, TKY((t0 + t1) / 2) - 4, z)
S, SL = "story_day", "story_late"
Cam(0.0, W(0, "show"), drv, size="full", height="chest", yaw=25, dist=3.4, look=S, name="hook").hook(0.9).arc(-12)
Cam(W(0, "show"), l1, P_(D, -3.5, 1.8, 7.0), size="wide", height="chest", yaw=0, dist=7.5, pitch=6, into="cut", look=S, name="clock8")
Cam(l1, W(1, "still"), P_(D, -3.5, 1.8, 7.4), size="mcu", height="eye", yaw=0, dist=3.6, into="cut", look=S, name="spin").push(0.2)
Cam(W(1, "still"), l2, drv, size="medium", height="chest", yaw=-20, into="cut", look=S, name="waiting").push(0.25)
Cam(l2, l3, P_(D, -3.2, -3.4, 3.0), size="medium", height="chest", yaw=8, dist=4.6, look=S, name="detention").snap(push=0.3)
Cam(l3, W(3, "dollars"), TP(l3, W(3, "dollars")), size="wide", height="chest", yaw=-150, dist=11, into="cut", look=S, name="truck").push(0.2)
Cam(W(3, "dollars"), l4, P_(H, 11, 30, 9.3), size="wide", height="low", yaw=-30, dist=12, pitch=8, look=S, name="bb1").push(0.2)
Cam(l4, W(4, "raised"), TP(l4, W(4, "raised"), 2.2), size="full", height="chest", yaw=100, dist=10, into="cut", look=S, name="truck2").arc(10)
Cam(W(4, "raised"), l5, P_(H, -11, 70, 9.3), size="wide", height="low", yaw=25, dist=12, pitch=8, look=S, name="bb2").push(0.2)
Cam(l5, l6, TP(l5, l6, 2.0), size="wide", height="high", yaw=-170, dist=16, look=SL, name="road").crane(8)
Cam(l6, T.dur + 0.15, P_(D, -7.5, -5.0, 4.8), size="wide", height="chest", yaw=-8, dist=8.5, pitch=12, into="cut", look=SL, name="end").pull(0.25)
ink_outlines()
