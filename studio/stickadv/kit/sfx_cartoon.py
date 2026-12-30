"""Cartoon sound effects for the native 2.5D videos (owner Dec 30: "sound effects for everything"). All synthesized here, no files.
make(kind, d) -> mono float array at 48 kHz, already at its mix level. The scene writes story/cues.json: [{"t", "k", "d"?, "v"?}, …] (action.js does it for every act)."""
import numpy as np
SR = 48000
def _t(d): return np.arange(int(SR * d)) / SR
def _n(n, seed=1): return np.random.default_rng(seed).standard_normal(n)
def _lp(x, k): return np.convolve(x, np.ones(k) / k, "same")
def _bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def _norm(y): return y / (np.abs(y).max() + 1e-9)
def _osc(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def _fade(y, a=.004, b=.02):
    n = len(y); i, j = max(1, int(a * SR)), max(1, int(b * SR)); y = y.copy(); y[:i] *= np.linspace(0, 1, i)[:n]; y[-j:] *= np.linspace(1, 0, j)[-n:]; return y
def _sweep_noise(d, f0, f1, q=.35, seed=1, k=12):
    """noise through a band that slides from f0 to f1 Hz"""
    n = int(SR * d); y = np.zeros(n); x = _n(n, seed); w = np.hanning(max(8, 2 * n // k + 2)); h = len(w) // 2
    for i in range(k + 1):
        c = f0 * (f1 / f0) ** (i / k); a = i * n // k - h; s, e = max(0, a), min(n, a + len(w)); seg = np.zeros(n)
        if e > s: seg[s:e] = x[s:e] * w[s - a:e - a]; y += _bp(seg, c * (1 - q), c * (1 + q))
    return _norm(y)
def patter(d):
    y = np.zeros(int(SR * (d + .1)))
    for i, t in enumerate(np.arange(0, d, .062)):
        m = int(.045 * SR); q = np.arange(m) / SR; b = np.sin(2 * np.pi * (230 if i % 2 else 290) * q * (1 - 4 * q)) * np.exp(-q / .010) + .5 * _lp(_n(m, i), 5) * np.exp(-q / .006); j = int(t * SR); y[j:j + m] += b[:len(y) - j]
    return y
def boing(d):
    t = _t(.42); f = 190 + 260 * t / .42 + 60 * np.sin(2 * np.pi * 17 * t) * np.exp(-t / .2); return _fade((_osc(f) + .4 * _osc(2 * f)) * np.exp(-t / .13))
def thud(d): t = _t(.32); return _fade(_osc(58 + 90 * np.exp(-t / .03)) * np.exp(-t / .07) + .5 * _lp(_n(len(t), 3), 20) * np.exp(-t / .025) * 3)
def whirl(d): t = _t(d); r = 9 + 16 * t / d; return _fade(_sweep_noise(d, 700, 2600, .4, 5) * (.35 + .65 * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(r) / SR))) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5)
def fling(d): t = _t(d); u = t / d; f = 480 + 900 * np.sin(np.pi * np.minimum(1, u * 1.05)) ; return _fade(_osc(f * (1 + .012 * np.sin(2 * np.pi * 9 * t))) * .7 + .35 * _sweep_noise(d, 900, 2400, .4, 8), .01, .05) * (1 - .4 * u)
def fall(d): t = _t(d); return _fade(_osc(1250 * (320 / 1250) ** (t / d) * (1 + .02 * np.sin(2 * np.pi * 11 * t))), .02, .03)
def slideup(d): t = _t(.24); return _fade(_osc(420 * (1500 / 420) ** (t / .24)), .01, .03)
def rattle(d): t = _t(d); return _fade(_norm(_bp(_n(len(t), 9), 900, 4200)) * (np.sin(2 * np.pi * 24 * t) > .2) * .9, .01, .03)
def swish(d): return _fade(_sweep_noise(.20, 900, 3200, .4, 4) * np.sin(np.linspace(0, np.pi, int(SR * .20))) ** 1.5)
def slide(d): t = _t(d); return _fade(_norm(_bp(_n(len(t), 6), 500, 2600)) * (1 - t / d) ** .8, .01, .04)
def screech(d): t = _t(.22); return _fade(np.tanh(2 * _osc(1500 - 1700 * t + 60 * np.sin(2 * np.pi * 47 * t))) * .5 + .4 * _norm(_bp(_n(len(t), 2), 1800, 5000)), .01, .05)
def _ring(fs, d, dec, seed=1, click=.3):
    t = _t(d); y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / (dec * k)) for f, a, k in fs); return _fade(_norm(y + click * _n(len(t), seed) * np.exp(-t / .003)), .0008, .02)
def clang(d): return _norm(np.pad(_ring([(311, 1, 1), (523, .8, .9), (877, .6, .7), (1409, .5, .5), (2210, .3, .4)], .75, .20), (0, 0)) + np.pad(thud(0), (0, int(.43 * SR)))[:int(.75 * SR)] * .9)
def clonk(d): return _ring([(420, 1, 1), (1010, .5, .7), (1730, .25, .5)], .22, .035)
def bonk(d): t = _t(.30); return _fade(_osc(330 - 260 * t) * np.exp(-t / .07) + .4 * _osc(660 - 520 * t) * np.exp(-t / .04))
def ding(d): return _ring([(1568, 1, 1), (3136, .35, .6), (4700, .12, .4)], .9, .22, click=.05)
def pluck(d): t = _t(.13); return _fade(_osc(620 + 5200 * t) * np.exp(-t / .035))
def shimmer(d):
    y = np.zeros(int(.6 * SR))
    for i, f in enumerate([2637, 3136, 3951, 5274]): b = _ring([(f, 1, 1)], .4, .09, click=0); j = int(i * .045 * SR); y[j:j + len(b)] += b[:len(y) - j]
    return _norm(y)
def slap(d): t = _t(.20); return _fade(_norm(_bp(_n(len(t), 12), 700, 7000)) * np.exp(-t / .016) + .6 * _osc(170 - 300 * t) * np.exp(-t / .04), .0005, .02)
def splat(d):
    t = _t(.42); y = _norm(_lp(_n(len(t), 14), 9)) * np.exp(-t / .05); r = np.random.default_rng(3)
    for _ in range(12): a = r.uniform(.03, .30); j = int(a * SR); m = min(len(t) - j, int(.035 * SR)); q = np.arange(m) / SR; f = r.uniform(350, 1100); y[j:j + m] += .45 * np.sin(2 * np.pi * (f * q + 9000 * q * q)) * np.exp(-q / .012)
    return _fade(y, .001, .03)
def squeegee(d): t = _t(d); f = 880 + 420 * t / d + 50 * np.sin(2 * np.pi * 23 * t) + 30 * _lp(_n(len(t), 5), 900) * 30; return _fade(np.tanh(1.6 * _osc(f)) * .55 + .35 * _norm(_bp(_n(len(t), 8), 1500, 5200)), .03, .05) * np.sin(np.pi * t / d) ** .4
def creak(d): t = _t(d); f = 260 + 60 * np.sin(2 * np.pi * 2.1 * t); return _fade(np.sign(_osc(f)) * (_osc(np.full(len(t), 38.)) > .3) * .6, .02, .05)
def inflate(d): t = _t(d); return _fade(_osc(180 * (900 / 180) ** (t / d)) * .8 + .3 * _norm(_bp(_n(len(t), 2), 2000, 6000)), .02, .02)
def zip(d): t = _t(.30); return _fade(_norm(_bp(_n(len(t), 3), 2200, 7800)) * (.4 + .6 * (np.sin(2 * np.pi * (60 + 160 * t / .3) * t) > 0)) * (.5 + t), .005, .01)
def peel(d): t = _t(.26); return _fade(_norm(_bp(_n(len(t), 4), 1200, 6000)) * (np.random.default_rng(6).random(len(t) // 240 + 1).repeat(240)[:len(t)]) * (.4 + 2 * t), .01, .02)
def hiss(d): t = _t(.7); return _fade(_norm(_bp(_n(len(t), 4), 2500, 9000)) * np.exp(-t / .22), .01, .1)
def honk(d): t = _t(.55); return _fade(np.tanh(2 * sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (277, 349, 415)) / 3) * .8, .02, .08)
def passby(d): t = _t(1.1); e = np.exp(-((t - .42) / .20) ** 2); return _fade(_norm(_lp(_n(len(t), 5), 26)) * e + .35 * _osc(170 - 70 * np.tanh((t - .42) * 8)) * e)
def twang(d): t = _t(.75); f = 175 + 38 * np.sin(2 * np.pi * 13 * t) * np.exp(-t / .4); return _fade((_osc(f) + .6 * _osc(2.01 * f) + .4 * _osc(3.02 * f)) * np.exp(-t / .22), .001)
def poof(d): t = _t(.13); return _fade(_osc(900 - 4600 * t) * np.exp(-t / .03) + .3 * _n(len(t), 7) * np.exp(-t / .006), .001)
K = {"patter": (patter, .16), "boing": (boing, .15), "thud": (thud, .34), "whirl": (whirl, .17), "fling": (fling, .10), "fall": (fall, .07), "slideup": (slideup, .08), "rattle": (rattle, .08), "swish": (swish, .13), "slide": (slide, .13),
     "screech": (screech, .07), "clang": (clang, .24), "clonk": (clonk, .16), "bonk": (bonk, .20), "ding": (ding, .13), "pluck": (pluck, .10), "shimmer": (shimmer, .07), "slap": (slap, .30), "splat": (splat, .30), "squeegee": (squeegee, .08),
     "creak": (creak, .05), "inflate": (inflate, .11), "zip": (zip, .13), "peel": (peel, .13), "hiss": (hiss, .07), "honk": (honk, .09), "pass": (passby, .30), "twang": (twang, .19), "pop": (poof, .16)}
def make(kind, d=None):
    f, v = K[kind]; y = f(max(.12, float(d or .5))); return _norm(np.nan_to_num(y)) * v
