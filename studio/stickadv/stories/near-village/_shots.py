
# ====================================================================== people
P = lambda o, x, y, z: o + V(x, y, z)
S, SL, SG = "story_day", "story_late", "story_gold"
LOOKS["v3_tower"] = dict(LOOKS["story_day"])
t_but = W(6, "But"); t_near = W(9, "That's")
hero = char("voigt_poor", TH + V(-12.0, -6.0, Z), face=1, expr="happy")
hero.walk(0.0, W(1, "You"), TH + V(-6.5, -6.0, Z), hz=1.3)
hero.gesture(0.3, W(0, "face"), "wave"); hero.expr(W(0, "knew"), "grin")
hero.walk(W(2, "The"), W(5, "So"), TH + V(1.0, -6.4, Z), hz=1.2)
hero.expr(W(3, "Scientists"), "smug"); hero.expr(W(5, "everybody"), "laugh")
hero.gesture(W(5, "everybody"), W(6, "But"), "raise")
# the modern half: he stands alone in the square
tele(hero, t_but, TH + V(-2.0, -7.5, Z))
hero.expr(on_cut(t_but), "sad"); hero.expr(W(7, "twelve"), "worried")
hero.expr(W(8, "stopped"), "sad")
hero.expr(t_near + 0.3, "determined"); hero.gesture(W(9, "around"), T.dur + 1, "wave"); hero.expr(W(9, "small"), "grin")

baker = char("shopkeeper", TH + V(-3.5, -7.2, Z), face=-1, expr="happy")
baker.gesture(W(2, "baker"), W(2, "mayor"), "wave")
mayor = char("mayor", TH + V(1.8, -5.2, Z), face=-1, expr="smug")
mayor.gesture(W(2, "mayor"), W(2, "kid"), "raise"); mayor.expr(W(2, "mayor"), "happy")
kid = char("newsboy", TH + V(4.6, -7.0, Z), face=-1, expr="grin")
kid.gesture(W(2, "kid"), W(3, "Scientists"), "raise")
for c_ in (baker, mayor, kid):
    c_.expr(W(5, "everybody"), "laugh")
    window_vis(c_, None, t_but)

# the town crowd: 1900 = little groups that talk and wave; now = strangers who walk past each other
rr = rnd(7); crowd = []
for i in range(16):
    nm = "crowd_%02d" % (i + 1)
    x, y = rr.choice([-1, 1]) * rr.uniform(2.5, 9), rr.uniform(-13, -3)
    c_ = char(nm, TH + V(x, y, Z), face=1 if x < 0 else -1, expr="happy")
    c_.gesture(rr.uniform(0.2, 2.0), rr.uniform(3, 5), "wave")
    c_.expr(W(5, "everybody") + rr.uniform(0, .3), "laugh")
    # after the cut: walk across, no one looks up
    tele(c_, t_but, TH + V(-15 if i % 2 else 15, y + 4.5, Z))
    c_.expr(on_cut(t_but), "neutral")
    c_.walk(ct(t_but) + 0.05, W(8, "We"), TH + V(15 if i % 2 else -15, y + 4.5, Z), hz=rr.uniform(1.2, 1.6), phase=rr.uniform(0, 1))
    c_.turn(ct(t_but) + 0.04, 1 if i % 2 else -1)
    # NEAR: they stop, turn and wave back
    c_.walk(W(8, "We") + 0.02, t_near + 1.4, TH + V(rr.uniform(-6, 4), rr.uniform(-12, -9.5), Z), hz=1.3)
    c_.turn(t_near + 1.45, 1 if rr.random() < .5 else -1)
    c_.expr(t_near + 1.5, "happy"); c_.gesture(t_near + 1.6, T.dur + 1, "wave")
    crowd.append(c_)

# ====================================================================== shots
c = []
c.append(Cam(0.0, W(0, "knew"), hero, size="full", height="chest", yaw=25, dist=2.8, pitch=-4, screen=(0.5, 0.52), look=S, name="hook").follow(hero).hook(0.9).arc(-12))
c.append(Cam(W(0, "knew"), W(1, "You"), P(TH, -2, -10, 1.4), size="wide", height="chest", yaw=-20, dist=10, look=S, name="faces").arc(18, shape="tail"))
c.append(Cam(W(1, "You"), W(2, "The"), P(TH, -4.5, -3.0, 13.0), size="set", yaw=-32, dist=24, look="v3_tower", name="tower").crane(-8, rise=-3))
c.append(Cam(W(2, "The"), W(2, "mayor"), baker, size="medium", height="eye", yaw=-18, into="cut", look=S, name="baker").push(0.3))
c.append(Cam(W(2, "mayor"), W(2, "kid"), mayor, size="medium", height="eye", yaw=20, into="cut", look=S, name="mayor").push(0.3))
c.append(Cam(W(2, "kid"), W(2, "You"), kid, size="medium", height="chest", yaw=-24, into="cut", look=S, name="kid").arc(12))
c.append(Cam(W(2, "You"), W(3, "Scientists"), hero, size="full", height="chest", yaw=30, look=S, name="every_day").follow(hero).arc(-14))
c.append(Cam(W(3, "Scientists"), W(4, "And"), hero, size="cu", height="eye", yaw=-10, into="cut", look=S, name="brain").push(0.4))
c.append(Cam(W(4, "And"), W(5, "So"), P(TH, 0, -11, 1.2), size="set", yaw=10, dist=26, pitch=14, look=S, name="village").crane(10, shape="tail"))
c.append(Cam(W(5, "So"), t_but, P(TH, -1, -7, 1.3), size="wide", height="chest", yaw=-30, dist=6.5, look=S, name="everybody").orbit(-20))
c.append(Cam(t_but, W(6, "We"), hero, size="full", height="chest", yaw=0, into="cut", look=SL, name="now").push(0.3))
c.append(Cam(W(6, "We"), W(7, "In"), P(TH, -2, -6, 1.3), size="wide", height="eye", yaw=35, dist=9, look=SL, name="strangers").track(-3))
c.append(Cam(W(7, "In"), W(7, "By"), hero, size="mcu", height="eye", yaw=-20, into="cut", look=SL, name="1990").push(0.2))
c.append(Cam(W(7, "By"), W(8, "The"), hero, size="cu", height="eye", yaw=15, into="cut", look=SL, name="2021").push(0.35))
c.append(Cam(W(8, "The"), t_near, P(TH, -2, -9, 1.2), size="set", yaw=-10, dist=18, pitch=10, look=SL, name="square").crane(8))
c.append(Cam(t_near, W(9, "so"), hero, size="full", height="chest", yaw=-25, into="cut", look=SG, name="near").arc(16, shape="tail"))
c.append(Cam(W(9, "so"), T.dur + 0.15, P(TH, -1, -9, 1.4), size="wide", height="chest", yaw=20, dist=8, look=SG, name="end").pull(0.3).orbit(10))

# big stat cards over the shots (3D text on a board in front of the camera is risky; the finish adds captions)
ink_outlines()
