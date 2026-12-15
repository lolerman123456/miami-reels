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
