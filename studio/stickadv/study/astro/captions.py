"""word-by-word captions in the reference style: one word at a time, white bold with a thick black outline, ~68% down."""
import json, sys
words = [w for s in json.load(open(sys.argv[1])) for w in s["w"]]
def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
out = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: W,Inter ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,2,5,40,40,0,1", "",
       "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for i, (w, a, b) in enumerate(words):
    nxt = words[i + 1][1] if i + 1 < len(words) else b + 0.4
    out.append(f"Dialogue: 0,{ts(a)},{ts(max(b, nxt))},W,,0,0,0,,{{\\pos(540,1310)}}{w.strip()}")
open(sys.argv[2], "w").write("\n".join(out)); print(len(words), "words")
