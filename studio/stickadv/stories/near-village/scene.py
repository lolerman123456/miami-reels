# NEAR: Everybody Knew Everybody (built on the kit example's town square)
from studio import *
from mathutils import Matrix
from studio import _constant, _attr_mat, _jit, _rgb, _is_pbr, _art     # not exported by "import *" (leading underscore)

TH, OF, SH, KB, RG = V(0, 0, 0), V(1000, 0, 0), V(0, 1000, 0), V(-1000, 0, 0), V(0, -1000, 0)
TN, BS, PL, FR = V(1000, 1000, 0), V(-1000, 1000, 0), V(1000, -1000, 0), V(-1000, -1000, 0)
Z = 0.06            # top of plazas and roads: where feet stand outdoors
# round 3: hand-painted materials (three flat tones per brick/stone/plank, dark mortar, bricks 3x real size, no photo
# textures), matte two-band toon bodies, fuller house fronts, peach distance haze beyond 20 m
use_painted(True)
OPTS["toon"] = True
OPTS["house_extras"] = True
OPTS["win_glow"], OPTS["win_col"] = 1.3, "#ffbf70"
haze(0.34, start=10, depth=90, falloff="LINEAR")
OPTS["win_lit_frac"] = 0.4        # round 3, push 2: half the plain windows glow warm in the golden light
# ---- v3 look round (2026-12-07): the painted, inked look. The round 3 scene is kept as scene_v2_backup.py.
try: bpy.context.scene.eevee.shadow_pool_size = "2048"       # v3: the palace with the ornate throne needs more than 1536 MB of shadow pages
except Exception: pass
use_v3_look(patch=0.1)             # crisp dark joints, paving setts, matte tinted cut-outs, timber / brick / stone house fronts
ink_comp()                         # ink lines inside the shapes (every crease, stone and plank), from the render passes
haze(0.3, start=14, depth=130, falloff="LINEAR"); haze_reach(400)      # pass 3: the haze starts nearer, so the street, the far houses and the hill town sit in three layers (was start=18, depth=220)
OPTS["paint_drawn"] = 0.5          # pass 3: bricks, stones and setts are drawn in patches with flat paint between (every brick drawn read as a tiled texture)
OPTS["win_dress"] = True           # pass 3: curtains and blinds behind the glass, four glass blues
OPTS["head_shade"] = 0.8           # pass 3: the white heads take more of the form shade
OPTS["char_sun_shadow"] = True     # pass 3: every figure casts a round sun shadow (the flat cards cast thin streaks)
OPTS["win_lit_frac"] = 0.0         # daylight: windows are dark glass
OPTS["paint_ground"] = 0.36        # pass 2: walls darken more toward the ground
# pass 4: warm cream heads with a heavier outline, flagstone ground, bigger drawn bricks, quiet curtains, the v4 throne,
# a flat-shaded bronze statue, lanterns that glow
OPTS["head_warm"] = True; OPTS["ink_grow"] = 11; OPTS["head_shade"] = 0.7
OPTS["paint_cobble"] = "stones"; OPTS["brick_k"] = 1.7
OPTS["win_dress"] = 2; OPTS["throne_v4"] = True; OPTS["statue_toon"] = True; OPTS["lantern_v4"] = True
# ---- round v3b (2026-12-07): the art route (painted sheets and drawn cut-outs from kit/art_v3b/). Only with
# STUDIO_V3B=1 (kit/render.py --v3b); without it this file builds the pass 4 scene exactly as before.
V3B = os.environ.get("STUDIO_V3B") == "1"
if V3B:             # v3c: art round 2 (see kit/studio.py "v3c"): smaller, calmer brick; smaller, calmer, lighter cobbles; the hero props in the calm finish
    OPTS["art_calm"] = {"brick": (0.62, 0.74), "cobble": (0.66, 0.85, 1.12)}
    OPTS["art_swap"] = {"coat_stand": ("coat_stand_b", 0.9), "drum": "drum_b", "dog": "dog_b"}
    OPTS["art_blob"] = 0.6; OPTS["art_blob_len"] = 0.95      # pass 3: a softer, longer cast shadow (0.92 read as a black blob under the feet)
    use_art(sheets={"brick": ("brick_wall", 2.9), "cobble": ("cobble_ground", 1.7)}, round=2)
CAST_V3 = {"voigt": "voigt_v3", "kaiser": "kaiser_v3"}       # pass 2: finished costumes (cast.json keeps the v2 ones)
CAST_V3.update({"crowd_%02d" % i_: "crowd_%02d_v3" % i_ for i_ in range(1, 17)})      # pass 4: the crowd in finished clothes (collars, vests, belts, folds, muted cloth)
_char_kit = char
_SOLDIER_K = (1.0, 0.96, 1.03, 0.98, 1.02, 0.95, 1.04, 0.97, 1.0, 1.02)       # pass 3: a narrower spread (0.9 to 1.08 read as big and small heads alternating)      # v3c: the soldiers differ in height (with four tunics and three faces)
def char(name, *a, **k):
    if V3B and name.startswith("grenadier_") and "scale" not in k and len(a) < 3: k["scale"] = _SOLDIER_K[(int(name[-2:]) - 1) % 10]
    return _char_kit(CAST_V3.get(name, name), *a, **k)
V3_LIT = False
PAD = 6 / FPS       # a dissolve shows both shots for 4 frames each side of the edit: people enter this early / leave this late
# ---------------------------------------------------------------- helpers
def _n(w):
    return "".join(ch for ch in w.lower() if ch.isalnum())


def W(i, word, k=1):
    """start of `word` (the k-th time) inside script line i"""
    hits = [w for w in T.words if w["line"] == i and w["n"] == _n(word)]
    if len(hits) < k:
        raise KeyError(f"'{word}' #{k} not in line {i}: {[w['w'] for w in T.words if w['line'] == i]}")
    return hits[k - 1]["s"]


def WE(i, word, k=1):
    hits = [w for w in T.words if w["line"] == i and w["n"] == _n(word)]
    return hits[k - 1]["e"]


def ct(t):
    """the time of the frame a cut at t lands on"""
    return round(t * FPS) / FPS


def tele(c, t, to):
    """jump a character to `to` exactly on the cut at t (hidden by the cut).
    A walk before it must end by ce(t) and a walk after it must start at ct(t) or later: moves run in start order."""
    tc = ct(t)
    c.move(tc - 0.02, tc - 0.01, V(to))


def ce(t):
    """end time for a walk that is followed by a jump on the cut at t"""
    return ct(t) - 0.03


def on_cut(t):
    return ct(t) - 0.005


def window_vis(c, t_on=None, t_off=None, props=(), early_off=False):
    """visible from the edit at t_on to the edit at t_off. A dissolve shows the outgoing and the incoming shot together
    for a few frames, so a person appears PAD early and leaves PAD late (every set is only seen by its own shots).
    early_off=True leaves PAD early instead: for the ending, where the incoming shot already shows 'today'."""
    on = on_cut(t_on) - PAD if (t_on is not None and t_on > 0) else None
    off = None if t_off is None else (on_cut(t_off) - PAD if early_off else on_cut(t_off) + PAD)
    if on is not None:
        c.show(on)
    if off is not None:
        c.hide(off)
    for p in props:
        show_at(p, on, off)


def attach(objs, c, local, unflip=False):
    """a prop held by a character: parented to its camera-facing root (local metres, -y = toward the camera)"""
    g = group(objs, "held")
    g.parent = getattr(c, "flip", c.root)     # the mirrored child (kit fix), so held props swap sides with the person
    g.matrix_parent_inverse = Matrix()
    g.location = local
    if unflip and c.face0 < 0:
        g.scale = (-1, 1, 1)
    return g


def wallify(m):
    """the kit's brick/stone pattern uses object X and Y only, so on a wall (X/Z) it shows as vertical stripes.
    Turning the texture mapping 90 degrees about X puts the courses on the wall.
    (v2: a Poly Haven texture is box-mapped already, so it is left alone.)"""
    if _is_pbr(m):
        return m
    for n in m.node_tree.nodes:
        if n.type == "MAPPING":
            n.inputs["Rotation"].default_value = (math.radians(-90), 0, 0)
    return m


BRICK = wallify(M("#a26150", "brick", scale=0.9, key="wall_brick_red_v3"))     # pass 2: a quarter less saturated (was #a34d3a)
BRICK_Y = wallify(M("#c99a5e", "brick", scale=0.9, key="wall_brick_yellow"))
CREAM = M("#efe4cc")
if V3B: CREAM = art_mat("stone", "#efe4cc", scale=0.45, key="trim_cream_v3b") or CREAM      # v3b: the pale trim bands are drawn stone blocks
STONE = wallify(M("#b9ab92", "stone", scale=1.4, key="wall_stone"))
DSTONE = M("#8f8a82", "stone", scale=1.2)
SLATE = M("#4b5262", "brick", scale=0.45, color2="#3a404c")
if V3B: SLATE = art_mat("tiles", "#566078") or SLATE      # v3b: drawn roof tiles in slate blue (the old call asked for 'brick')
COPPER = M("#5e9a86", "paint", var=0.12)
if V3B: COPPER = art_mat("tiles", "#5e9a86", scale=0.7, key="roof_copper_v3b") or COPPER      # v3b: drawn roof scales in copper green
GOLD = M("#d9ac3c", "gold")
COBBLE = M("#c4aa7c", "cobble", scale=0.78)       # v3: warm paving setts (was #a29684 blob cobbles)
INK = M("#151517")
PAPER = M("#f2ecdc")
RWOOD = M("#6b4423", "wood", scale=0.3)
GUNM = M("#2a2c31", "metal", rough=0.35)
STEEL = M("#d6dbe2", "metal", rough=0.15)
NAVY = M("#22409a", "fabric")
REDC = M("#d63a2c", "fabric")
BRONZE = M("#86592e", "metal")
PUFF = M("#f6f6f6", "paint", var=0.05, emit=0.5)
PLANK = M("#8a6440", "planks", scale=0.4)

def art_first(*names):
    """v3c: the first of these picture names that is in the art pack (None when none is, or outside the art look)"""
    if not V3B: return None
    for n_ in names:
        if os.path.exists(os.path.join(ART_DIR, n_ + ".png")): return n_
    return None


def puff_burst(at, t, n=9, size=0.12, seed=3):
    """a cartoon puff of smoke (a costume swap, a slammed door)"""
    rr = rnd(seed)
    for i in range(n):
        a = i / n * 6.28 + rr.uniform(-0.3, 0.3)
        p0 = V(at) + V(math.cos(a) * 0.3, -0.12, 0.3 + rr.uniform(0, 1.3))
        r_ = size * rr.uniform(0.7, 1.1)
        b = (art_card("puff", p0, h=r_ * 2.6, billboard=True, shadow=False) if V3B else None) or ball(r_, p0, PUFF, seg=10, name="puff")       # v3c stage 3: drawn puffs (3D white balls before)
        b.scale = (0.001,) * 3; b.keyframe_insert("scale", frame=max(1, fr(t) - 1))
        b.scale = (0.4,) * 3
        key_move(b, t, t + 0.45, to=p0 + V(math.cos(a) * 0.35, -0.1, 0.2), scale=(1.2, 1.2, 1.2), kind="out")
        b.scale = (0.001,) * 3; b.keyframe_insert("scale", frame=fr(t + 0.55))


def ground(O, size=(140, 70), col=PAL["grass"]):
    """a flat grass slab with its top at z 0 under a whole outdoor set (the bumpy terrain stays lower, for the far hills)"""
    return box((size[0], size[1], 0.4), O + V(0, 0, -0.4), M(col, "grass", scale=3), bevel=0, name="ground")
def town_hall(O):
    FYl, W_, D_, H_ = 2.0, 26.0, 12.0, 11.0
    cy = FYl + D_ / 2
    box((W_, D_, H_), O + V(0, cy, 0), BRICK, bevel=0.06, name="th_main")
    box((W_ + 0.5, D_ + 0.5, 0.5), O + V(0, cy, 0), STONE, bevel=0.04, name="th_plinth")
    for z in (3.9, 7.4):
        box((W_ + 0.24, D_ + 0.24, 0.26), O + V(0, cy, z), CREAM, bevel=0.03, name="th_band")
    box((W_ + 0.4, D_ + 0.4, 0.45), O + V(0, cy, H_ - 0.45), CREAM, bevel=0.04, name="th_cornice")
    prism([(-D_ / 2 - 0.5, H_ - 0.05), (D_ / 2 + 0.5, H_ - 0.05), (0, H_ + 5.2)], W_ + 0.8, O + V(0, cy, 0), SLATE, axis="X", name="th_roof")
    step = [(-3, 0), (3, 0), (3, 1.5), (2.2, 1.5), (2.2, 2.8), (1.3, 2.8), (1.3, 4.0), (0.45, 4.0), (0.45, 5.0),
            (-0.45, 5.0), (-0.45, 4.0), (-1.3, 4.0), (-1.3, 2.8), (-2.2, 2.8), (-2.2, 1.5), (-3, 1.5)]
    for gx in (-10.6, 7.6):
        prism(step, 1.0, O + V(gx, FYl + 0.3, H_ - 0.1), BRICK, name="gable")
        window(O + V(gx, FYl - 0.21, H_ + 0.9), w=0.8, h=1.3, frame="#efe4cc")
    xs = [-11.9, -9.6, 0.4, 2.8, 5.2, 7.6, 10.0, 12.2]
    for z, h in ((1.4, 1.8), (4.6, 2.0), (8.1, 1.9)):
        for x in xs:
            if z == 1.4 and x in (-9.6, 7.6):
                continue
            window(O + V(x, FYl, z), w=1.0, h=h, frame="#efe4cc", shutters=None)
            prism([(-0.6, 0), (0.6, 0), (0, 0.55)], 0.14, O + V(x, FYl - 0.04, z + h + 0.12), CREAM, name="arch")
    for dx in (-9.6, 7.6):
        door(O + V(dx, FYl - 0.02, 0.5), w=1.4, h=2.5, color="#5a3220", frame="#efe4cc")
        prism([(-0.85, 0), (0.85, 0), (0, 0.8)], 0.16, O + V(dx, FYl - 0.06, 3.1), CREAM, name="arch")
        box((2.4, 0.9, 0.25), O + V(dx, FYl - 0.45, 0), STONE, bevel=0.03, name="step")
        box((2.0, 0.5, 0.5), O + V(dx, FYl - 0.25, 0), STONE, bevel=0.03, name="step")
    # the tower, in front of the facade, with the main door and the clock
    TW, TH_ = 5.6, 27.0
    TF = FYl - 2.2
    tcy = TF + TW / 2
    box((TW, TW, TH_), O + V(-4, tcy, 0), BRICK, bevel=0.05, name="tower")
    box((TW + 0.4, TW + 0.4, 0.5), O + V(-4, tcy, 0), STONE, bevel=0.04, name="tower_plinth")
    for z in (3.9, 7.4, 11.0, 17.6, 23.4):
        box((TW + 0.24, TW + 0.24, 0.26), O + V(-4, tcy, z), CREAM, bevel=0.03, name="tower_band")
    box((TW + 0.6, TW + 0.6, 0.5), O + V(-4, tcy, TH_ - 0.5), CREAM, bevel=0.04, name="tower_cornice")
    for sx in (-1, 1):
        for sy in (-1, 1):
            c0 = O + V(-4 + sx * 2.75, tcy + sy * 2.75, TH_)
            cyl(0.42, 2.0, c0, BRICK, seg=12, name="turret")
            cone(0.56, 2.3, c0 + V(0, 0, 2.0), COPPER, seg=12, name="turret_roof")
    roof = cone(4.3, 9.5, O + V(-4, tcy, TH_), COPPER, seg=4, name="tower_roof")
    roof.rotation_euler = (0, 0, math.radians(45))
    cyl(0.06, 1.6, O + V(-4, tcy, TH_ + 9.4), GOLD, seg=8, name="finial")
    ball(0.24, O + V(-4, tcy, TH_ + 11.0), GOLD, seg=12, name="finial_ball")
    for wx in (-4.9, -3.1):
        for wz in (12.3, 18.6):
            window(O + V(wx, TF, wz), w=0.7, h=2.3, frame="#efe4cc")
            prism([(-0.45, 0), (0.45, 0), (0, 0.5)], 0.14, O + V(wx, TF - 0.04, wz + 2.42), CREAM, name="arch")
    window(O + V(-4, TF, 4.6), w=1.4, h=2.2, frame="#efe4cc")
    prism([(-0.8, 0), (0.8, 0), (0, 0.8)], 0.14, O + V(-4, TF - 0.04, 6.95), CREAM, name="arch")
    door(O + V(-4, TF - 0.02, 0.5), w=2.0, h=3.1, color="#5a3220", frame="#efe4cc")
    prism([(-1.25, 0), (1.25, 0), (0, 1.3)], 0.2, O + V(-4, TF - 0.08, 3.68), CREAM, name="arch")
    box((3.6, 1.0, 0.25), O + V(-4, TF - 0.5, 0), STONE, bevel=0.03, name="step")
    box((3.2, 0.5, 0.5), O + V(-4, TF - 0.25, 0), STONE, bevel=0.03, name="step")
    lantern(O + V(-5.6, TF - 0.2, 2.9)); lantern(O + V(-2.4, TF - 0.2, 2.9))
    cz = 20.6
    cf = O + V(-4, TF - 0.08, cz)
    cyl(1.75, 0.12, cf + V(0, 0.03, 0), M("#2d2a28", "metal"), axis="Y", seg=40, origin="center", name="clock_rim")
    cyl(1.55, 0.12, cf, M("#f4ecd8", emit=0.15), axis="Y", seg=40, origin="center", name="clock_face")
    for k in range(12):
        a = math.radians(k * 30)
        box((0.16 if k % 3 == 0 else 0.09, 0.04, 0.32 if k % 3 == 0 else 0.2), cf + V(1.27 * math.sin(a), -0.08, 1.27 * math.cos(a)),
            INK, bevel=0, origin="center", rot=(0, k * 30, 0), name="tick")
    hour = group([box((0.15, 0.04, 0.85), cf + V(0, -0.12, -0.12), INK, bevel=0, name="hour")], "hour_hand", at=cf)
    minute = group([box((0.09, 0.04, 1.32), cf + V(0, -0.16, -0.12), INK, bevel=0, name="minute")], "minute_hand", at=cf)
    hour.rotation_euler = (0, math.radians(-60), 0)
    ball(0.1, cf + V(0, -0.2, 0), GOLD, seg=10, name="clock_pin")
    return TF, cf

TF, CLOCK = town_hall(TH)
box((50, 36, 0.06), TH + V(0, -16, 0), COBBLE, bevel=0, name="plaza")
box((6, 40, 0.07), TH + V(0, -54, 0), COBBLE, bevel=0, name="road_south")
terrain(TH + V(0, 0, -0.4), size=(320, 320), hills=0.6, seed=3)
ground(TH + V(0, -12, 0), size=(130, 110))
house_row(TH + V(-28.5, -33, 0), n=8, facing=90, seed=4, lit=V3_LIT)
house_row(TH + V(28.5, 1, 0), n=6, facing=-90, seed=9, lit=V3_LIT)
house_row(TH + V(-34, 24, 0), n=14, seed=6, lit=V3_LIT)
for (x, y) in [(-19, -6), (-19, -16), (-19, -26), (19, -16), (19, -26)]:      # pass 4: (19, -6) out (it sat behind the tourist's hat)
    cyl(1.0, 0.5, TH + V(x, y, 0), STONE, seg=20, name="planter")
    tree(TH + V(x, y, 0.5), kind="round", h=5.6, seed=int(x * 3 + y))
for x in (-14.5, 2.5, 12.5):
    lamp_post(TH + V(x, -2.6, Z), lit=False)
bench(TH + V(-14, -10, Z)); bench(TH + V(11, -9.6, Z), rot=180)
FT = TH + V(9, -16, 0)
cyl(2.4, 0.55, FT, STONE, seg=32, name="fountain"); cyl(2.15, 0.05, FT + V(0, 0, 0.47), M(PAL["water"], "water"), seg=32, name="fountain_water")
cyl(0.3, 1.7, FT, STONE, seg=16, name="fountain_column"); cyl(0.9, 0.22, FT + V(0, 0, 1.7), STONE, r2=0.6, seg=24, name="fountain_bowl")
ball(0.22, FT + V(0, 0, 2.05), GOLD, seg=12, name="fountain_ball")
cart(TH + V(20, -30, Z), rot=20); barrel(TH + V(22.4, -28.6, Z)); barrel(TH + V(23.1, -29.4, Z)); crate(TH + V(17.6, -31.2, Z), rot=15)
for (x, y) in [(-22, -3), (21.5, -3.5), (-22, -32)]:
    bush(TH + V(x, y, Z), r=0.8)
mountains(TH, n=14, dist=(330, 460), h=(80, 150), seed=4)
toon_clouds(TH, seed=5)
scatter(TH + V(0, -52, 0), size=(90, 26), n=320, seed=11, avoid=[(-3.5, -90, 3.5, -30)])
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
