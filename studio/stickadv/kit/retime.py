"""retime.py STORY SPEED [lead:seconds] [line:word:seconds ...]  Speed a finished narration up (pitch kept) and open short gaps after a word, e.g. room for a scream.
Line and word are counted from 0; the gap opens after that word. Rewrites voice.wav and timing.json.
lead:SECONDS keeps the narrator quiet at the very start (a character's own sound opens the video)."""
import json, os, subprocess, sys, wave
import numpy as np
d, sp = sys.argv[1], float(sys.argv[2]); lead = sum(float(x[5:]) for x in sys.argv[3:] if x.startswith("lead:")); gaps = [(int(a), int(b), float(c)) for a, b, c in (x.split(":") for x in sys.argv[3:] if not x.startswith("lead:"))]
tj, wv = os.path.join(d, "timing.json"), os.path.join(d, "voice.wav"); t = json.load(open(tj, encoding="utf-8"))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wv, "-af", f"atempo={sp}", "-ac", "1", "-ar", "48000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, "<i2").astype(float); flat = [(i, j, w) for i, l in enumerate(t["lines"]) for j, w in enumerate(l["words"])]; cuts = []
for i, j, s in gaps:
    k = next(n for n, f in enumerate(flat) if f[:2] == (i, j)); a, b = flat[k][2]["s"] / sp, flat[k + 1][2]["s"] / sp      # quietest 20 ms between the two words
    lo, hi = int(48000 * (a + .6 * (b - a))), int(48000 * b); e = np.convolve(np.abs(x[lo:hi]), np.ones(960) / 960, "same"); cuts.append(((lo + int(e.argmin())) / 48000, s))
cuts.sort(); sh = lambda v: round(lead + v / sp + sum(s for c, s in cuts if v / sp >= c - 1e-6), 3); out, p = [np.zeros(int(lead * 48000))], 0
for c, s in cuts: k = int(c * 48000); out += [x[p:k], np.zeros(int(s * 48000))]; p = k
out.append(x[p:]); y = np.concatenate(out)
for l in t["lines"]:
    for w in l["words"]:
        s0 = sh(w["s"]); w["e"] = round(max(s0 + .04, min(sh(w["e"]), s0 + (w["e"] - w["s"]) / sp)), 3); w["s"] = s0
    l["start"], l["end"] = sh(l["start"]), sh(l["end"])
t["voice_end"], t["video_end"] = sh(t["voice_end"]), round(sh(t["voice_end"]) + .35, 3); t["words_per_minute"] = round(len(flat) / t["voice_end"] * 60)
with wave.open(wv, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(y.astype("<i2").tobytes())
json.dump(t, open(tj, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("gaps at", [round(c, 2) for c, _ in cuts], "video", t["video_end"], "s,", t["words_per_minute"], "words/min")
