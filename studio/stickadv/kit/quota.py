"""quota.py: how much ElevenLabs is left (owner, Dec 28: "remind me the day it runs out so I refill"; another account shares it).
Appends one line per check to state/quota.csv (numbers only, no key) and prints LOW when a refill is due within a day.
  ELEVENLABS_API_KEY=proxy-injected python3 studio/stickadv/kit/quota.py
Vast credit: written by .github/workflows/vast.yml into state/vast-credit.txt after every render."""
import csv, json, os, time, urllib.request
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")); F = os.path.join(ROOT, "state", "quota.csv")
r = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")})
j = json.load(urllib.request.urlopen(r, timeout=30)); left = j["character_limit"] - j["character_count"]; now = time.time()
rows = [(float(a), int(b)) for a, b in csv.reader(open(F))] if os.path.exists(F) else []
with open(F, "a") as f: f.write(f"{now:.0f},{left}\n")
old = [x for x in rows if now - x[0] < 3 * 86400 and x[1] >= left]; rate = 3000.0          # characters a day: at least our own 3 videos
if old and now - old[0][0] > 6 * 3600: rate = max(rate, (old[0][1] - left) / ((now - old[0][0]) / 86400))
days = left / rate; print(f"ElevenLabs: {left} characters left, about {rate:.0f} a day, {days:.1f} days; resets {time.strftime('%b %d', time.gmtime(j['next_character_count_reset_unix']))}")
low = days < 1.5 or left < 4000; print("ELEVENLABS LOW" if low else "ElevenLabs OK")
v = os.path.join(ROOT, "state", "vast-credit.txt")
if os.path.exists(v): c = float(open(v).read().split()[0]); print(f"Vast: ${c:.2f} left"); print("VAST LOW" if c < 1.0 else "Vast OK")
else: print("Vast: not recorded yet")
