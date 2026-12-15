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
