# TruLoader: 72% (ATA: trucks haul ~72.7% of US domestic freight tonnage; ~3.5 million truck drivers). Modern: a supermarket,
# a city loading zone at golden hour, a highway.
from studio import *
from modern import *
from modern_look import *
modern_look()
ST, C, H = V(0, 0, 0), V(1000, 0, 0), V(0, 1000, 0)
Z = 0.06
l1, l2, l3, l4, l5 = (L(i)[0] for i in range(1, 6))
# ---- ST: a supermarket
box((22, 22, 0.06), ST, M("#e6e2da", "stone", scale=0.8), bevel=0, name="floor")
for s in (-1, 1): box((0.3, 22, 5), ST + V(s * 11, 0, 0), M("#f0ede6"), bevel=0, name="wall")
box((22, 0.3, 5), ST + V(0, 11, 0), M("#f0ede6"), bevel=0, name="backwall")
cols = ["#e74c3c", "#f1c40f", "#2ecc71", "#3498db", "#e67e22", "#9b59b6", "#ecf0f1"]
r_ = rnd(3)
for a in range(4):
    x = -7.5 + a * 5
    box((1.4, 14, 2.0), ST + V(x, 1, Z), M("#c8ccd2", "metal", rough=0.4), bevel=0.02, name="shelf")
    mb = []
    for side in (-1, 1):
        for lvl in range(3):
            for k in range(22):
                mb.append(box((0.08, 0.5, 0.42), ST + V(x + side * 0.74, -5.5 + k * 0.6, Z + 0.15 + lvl * 0.62), M(r_.choice(cols)), bevel=0.01, name="product"))
for k, (t, x) in enumerate([("PRODUCE", -7.5), ("DAIRY", -2.5), ("PHARMACY", 2.5), ("SNACKS", 7.5)]):
    box((3.2, 0.1, 0.7), ST + V(x, -6.3, 3.4), M("#1f2a38"), bevel=0.02, name="aislesign")
    text3d(t, ST + V(x, -6.37, 3.75), size=0.36, mat=M("#ffffff", emit=0.3), depth=0.01)
for k in range(5): light("AREA", ST + V(-8 + k * 4, 0, 4.8), energy=350, color=(1, .98, .94), radius=3, reach=18)
pct = group([box((4.4, 0.15, 2.2), ST + V(0, 9.6, 2.4), M("#e8562a"), bevel=0.04, name="pctboard"),
             text3d("72%", ST + V(0, 9.5, 3.8), size=1.3, mat=M("#ffffff", emit=0.4), depth=0.04),
             text3d("OF US FREIGHT TONNAGE", ST + V(0, 9.5, 2.75), size=0.32, mat=M("#ffffff", emit=0.4), depth=0.02)], "pct")
show_at(pct, W(1, "seventy") - 0.1, None)
shop = char("shopper", ST + V(-5.0, -6.0, Z), face=1, expr="happy")
cart = group([box((0.6, 0.9, 0.55), ST + V(-4.2, -6.0, 0.4), M("#c8ccd2", "metal", rough=0.3), bevel=0.03, name="cart"),
              box((0.5, 0.8, 0.3), ST + V(-4.2, -6.0, 0.7), M("#e74c3c"), bevel=0.02, name="groceries")], "cart", at=ST + V(-4.2, -6.0, 0))
shop.walk(0.0, l1, ST + V(-5.0, -1.0, Z), hz=1.2); key_move(cart, 0.0, l1, to=ST + V(-4.2, -1.0, 0), kind="linear")
shop.expr(W(1, "seventy"), "shocked")
# items pop over the aisles on "Food. Fuel. Medicine. The phone…"
for k, (word, txt, x) in enumerate([("Food", "FOOD", -7.5), ("Fuel", "FUEL", -2.5), ("Medicine", "MEDICINE", 2.5), ("phone", "PHONES", 7.5)]):
    tag = group([box((2.4, 0.12, 0.9), ST + V(x, -5.6, 2.6), M("#1769ff"), bevel=0.03, name="tag"),
                 text3d(txt, ST + V(x, -5.68, 3.05), size=0.42, mat=M("#ffffff", emit=0.5), depth=0.02)], "tag", at=ST + V(x, -5.6, 2.6))
    pop_in(tag, W(2, word)); show_at(tag, W(2, word), l3)
shop.hide(l3)
# ---- C: a city loading zone (a semi unloading behind the store)
mroad(C, length=120, width=10)
city_block(C, side=1, n=6, y0=-30, step=14, seed=61); city_block(C, side=-1, n=6, y0=-30, step=14, seed=63)
semi(C + V(3.0, 2, 0.0), rot=180)
for k in range(4): box((0.9, 0.9, 0.9), C + V(6.6, -6 + k * 1.1, 0.16), M("#c49a5e", "wood"), bevel=0.04, name="pallet")
drv = char("driver", C + V(6.2, -9.5, 0.16), face=-1, expr="determined"); drv.hide(0.0); drv.show(l3 - 0.15)
drv.gesture(W(3, "million"), l4, "point"); drv.expr(W(3, "moving"), "smug")
bb = group([box((6.5, 0.3, 2.0), C + V(-6.5, 10, 6.5), M("#0e1b2e"), bevel=0.04, name="bb"),
            text3d("3.5 MILLION", C + V(-6.5, 9.8, 7.8), size=0.8, mat=M("#ffd86b", emit=0.5), depth=0.03),
            text3d("TRUCK DRIVERS", C + V(-6.5, 9.8, 6.95), size=0.5, mat=M("#ffffff", emit=0.4), depth=0.02),
            cyl(0.2, 6.5, C + V(-6.5, 10.2, 0), M("#5d6672"), seg=10, name="post")], "bb3")
show_at(bb, l3 - 0.15, l4)
# ---- H: a highway, a car keeping its distance
mroad(H, length=400, width=12)
for s in (-1, 1): box((70, 400, 0.04), H + V(s * 41, 0, -0.02), M("#6aa04a", "grass", scale=3), bevel=0, name="verge")
for y in range(-150, 160, 24): tree(H + V(-15, y, 0), kind="pine", h=6, seed=y + 500); tree(H + V(16, y + 10, 0), kind="round", h=5, seed=y + 600)
mountains(H, n=12, dist=(330, 460), h=(60, 120), seed=8); toon_clouds(H, seed=9)
tk = semi(H + V(3.2, -20, 0.0), rot=180); key_move(tk, l4 - 0.2, l5 + 0.2, to=H + V(3.2, 40, 0.0), kind="linear")
cr = car(H + V(-3.0, -40, 0.05), rot=0, col="#2f6fd6"); key_move(cr, l4 - 0.2, l5 + 0.2, to=H + V(-3.0, 30, 0.05), kind="linear")
# ---- back at the loading zone: driver checks TruLoader
drv2 = char("driver", C + V(1.0, -9.5, 0.16), face=1, expr="happy"); drv2.hide(0.0); drv2.show(l5 - 0.15)
drv2.expr(W(5, "TruLoader"), "grin"); drv2.gesture(W(5, "TruLoader"), T.dur + 1, "point")
ph = phone_in_hand(drv2, side=1, screen="#e8562a"); show_at(ph, l5 - 0.15, None)
tl = group([box((6.2, 0.3, 1.6), C + V(-1.0, 10, 6.5), M("#0e1b2e"), bevel=0.04, name="tlb"),
            text3d("TRULOADER", C + V(-1.0, 9.8, 7.5), size=0.85, mat=M("#ffffff", emit=0.5), depth=0.03),
            text3d("LOADS WORTH YOUR TIME", C + V(-1.0, 9.8, 6.8), size=0.36, mat=M("#e8562a", emit=0.5), depth=0.02),
            cyl(0.2, 6.5, C + V(-1.0, 10.2, 0), M("#5d6672"), seg=10, name="post")], "tl")
show_at(tl, l5 - 0.15, None)
P_ = lambda o, x, y, z: o + V(x, y, z)
I, SG, S = "story_day", "story_gold", "story_day"
Cam(0.0, l1, shop, size="full", height="chest", yaw=20, look=I, name="hook").follow(shop).hook(0.9)
Cam(l1, l2, P_(ST, 0, 9.6, 3.2), size="wide", height="chest", yaw=0, dist=9, into="cut", look=I, name="pct").push(0.3)
Cam(l2, l3, P_(ST, 0, -5.6, 2.8), size="wide", height="chest", yaw=0, dist=13, pitch=2, lens=13, into="cut", look=I, name="items").track(1.5)
Cam(l3, l4, P_(C, 2.5, -6, 3.0), size="wide", height="chest", yaw=12, dist=11, pitch=6, into="cut", look=SG, name="zone").arc(12)
Cam(l4, l5, P_(H, 0, 10, 2.5), size="wide", height="chest", yaw=-160, dist=24, pitch=-5, into="cut", look=S, name="hwy").crane(6)
Cam(l5, T.dur + 0.15, P_(C, 0.5, -8, 3.2), size="wide", height="chest", yaw=-6, dist=8.0, pitch=8, into="cut", look=SG, name="end").pull(0.2)
ink_outlines()
