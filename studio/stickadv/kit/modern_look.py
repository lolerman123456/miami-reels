from studio import *
def modern_look():
    use_painted(True); OPTS["toon"] = True; OPTS["house_extras"] = True
    OPTS["win_glow"], OPTS["win_col"] = 1.3, "#ffbf70"
    use_v3_look(patch=0.1); ink_comp()
    haze(0.25, start=18, depth=160, falloff="LINEAR"); haze_reach(400)
    OPTS["head_warm"] = True; OPTS["head_shade"] = 0.7; OPTS["char_sun_shadow"] = True
def _n(w): return "".join(ch for ch in w.lower() if ch.isalnum())
def W(i, word, k=1):
    hits = [w for w in T.words if w["line"] == i and w["n"] == _n(word)]
    if len(hits) < k: raise KeyError(f"'{word}' #{k} not in line {i}: {[w['w'] for w in T.words if w['line'] == i]}")
    return hits[k - 1]["s"]
def L(i): return T.line(i)

def modern_art(grass=True):
    """Dec 15 owner (screens of the glowing medieval stick Shorts): the kit's hand-drawn art route on modern sets —
    painted sheets on grass/stone/wood, drawn trees, bushes, flowers, pigeons, inked edges, drawn hands. Call right after
    modern_look()."""
    OPTS["art_calm"] = {"cobble": (0.66, 0.85, 1.12)}
    OPTS["art_blob"] = 0.6; OPTS["art_blob_len"] = 0.95
    OPTS["paint_drawn"] = 0.5; OPTS["win_dress"] = 2; OPTS["head_warm"] = True; OPTS["ink_grow"] = 11
    use_art(sheets={"cobble": ("cobble_ground", 1.7)}, round=2)

def nature(center, size=(30, 20), n=60, seed=1, avoid=()):
    """drawn flowers, tufts, daisies, weeds and pigeons over a patch of ground (the 'alive' look)"""
    art_scatter(["tuft_flowers", "tuft_daisies", "tuft_a", "weed", "tuft_flowers"], center, size=size, n=n, h=(0.2, 0.42), seed=seed, avoid=avoid)
    art_scatter(["pigeon_peck", "pigeon_walk", "pigeon_look", "pigeon_stand"], center, size=(size[0] * 0.6, size[1] * 0.6), n=max(3, n // 12), h=(0.25, 0.32), seed=seed + 7, avoid=avoid)


def ricks_look(pbr_soft=0.25, haze_k=0.22):
    """Owner Dec 17 (StyleRicksClipskit + ricks-clips-checker): the Rick's Clips look on the modern kit.
    Real CC0 Poly Haven textures (wood grain, plaster, brick, fabric) instead of flat paint, soft real light with GI and
    haze, crisp pixels, unlit pure-white cartoon figures drawn by kit/chars_ricks.py (no drawn cream hands), bright frame.
    Pair with script.json "look": "ricks" (finish.py: the Ricks glow + grade + 1-in-5 frame hold)."""
    use_painted(False); OPTS["toon"] = False; OPTS["house_extras"] = True
    OPTS["shade"] = False; OPTS["ricks_chars"] = True; OPTS["art_hands"] = False
    OPTS["win_glow"], OPTS["win_col"] = 1.6, "#ffcf8a"
    OPTS["filter_size"] = 0.8
    use_pbr(True, soft=pbr_soft)
    haze(haze_k, start=22, depth=220, falloff="LINEAR"); haze_reach(500)
    OPTS["head_warm"] = False; OPTS["char_sun_shadow"] = True
    OPTS["art_sharp"] = True          # deep focus is their rule (139 of 164 shots)
    LOOKS["rk_room"] = dict(LOOKS["story_room"], world=0.95, zen=(0.42, 0.36, 0.30), hor=(0.48, 0.40, 0.33))
    LOOKS["rk_stage"] = dict(LOOKS["story_room"], world=0.75, zen=(0.18, 0.16, 0.42), hor=(0.30, 0.22, 0.55))
    LOOKS["rk_night"] = dict(LOOKS["story_night"], world=1.6)
