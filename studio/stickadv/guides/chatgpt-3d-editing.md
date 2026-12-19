# Editing TruLoader 3D videos (guide for ChatGPT / Codex)

You are editing a short (40–60 s) vertical 3D cartoon video for TruLoader. The whole video is code: one Python file per story, run by Blender 5.2. You never open Blender. You edit the file, push, look at a preview contact sheet, repeat, then ask for the full GPU render.

Read `studio/stickadv/guides/truloader-engine.md` (the story rules) before changing what a video says. This file is only about **how to edit the 3D scene safely and keep the clone quality.**

## 1. Where things are

```
studio/stickadv/stories/<id>/
  script.json    narration lines, hook box text, label, voice settings (ElevenLabs Jett)
  voice.wav      the voice (made by Claude; don't edit by hand)
  timing.json    start time of every spoken word (made with the voice; don't edit)
  scene.py       THE VIDEO: sets, characters, props, lights, camera moves, all timed to words
  edit.json      shot list written by the preview/render (commit it, don't hand-edit)
  sources.md     facts + sources
  concept.md     the concept card (hooks, mechanism, integration level)
studio/stickadv/kit/
  rk.py          scene setup, fly() / orbit() / cam_shot() camera moves, materials, box/cyl/ball/text/light helpers
  char3d.py      Person (the round-headed 3D characters): poses, faces, walks, holds, liven()
  rk_modern.py   set builders: trucks, roads, docks, truck stops, diner, signs, weather… (list in §5)
explainers/<id>.json   the caption that gets posted
```

Only edit files inside `studio/stickadv/stories/<id>/` unless you are adding a new builder to `kit/rk_modern.py`. Never touch `.github/`, `control.json`, `pipeline/`, other stories, or anything with keys. The repo is public: never write a token or key anywhere.

## 2. The loop (all from your side, free)

1. Edit `studio/stickadv/stories/<id>/scene.py`.
2. Commit it, then write `requests/preview.json` and commit + push to `main`:
   ```json
   {"story": "<id>", "stills": "auto", "res": 25, "samples": 6, "at": "<current ISO time>"}
   ```
   - `"stills": "auto"` = one still from the middle of every shot. Or exact moments: `"stills": "4.5,12.0,30.2"`.
   - Always change `"at"` so the file actually changes (that's what starts the run).
   - Optional `"blend": true` also uploads a `.blend` file (only useful on a computer with Blender 5.2).
3. Wait ~10–20 min for the **"3D preview stills"** GitHub Action. The contact sheet appears at
   `https://github.com/lolerman123456/miami-reels/releases/download/previews/<id>-sheet.jpg`
   Each tile says the shot number, its time range and the words spoken at that moment.
   If the action fails, open its log: the Python error is printed (usually a typo or a word that isn't in timing.json).
4. Look at every tile (checklist in §7). Fix, repeat.
5. When every tile is right, render the real video on the rented RTX 3090 (≈1–1.5 h, ~$0.30): write `requests/vast.json`, commit + push:
   ```json
   {"kind": "story", "target": "<id>", "target_path": "studio/stickadv/stories/<id>", "id": "<id>", "res": 100, "samples": 32, "procs": 3, "max_price": 0.20, "at": "<current ISO time>"}
   ```
   Result: `https://github.com/lolerman123456/miami-reels/releases/download/videos/explainer-<id>.mp4`.
   Only one full render at a time; never start one while another for the same story is running.
6. To post it, the caption must be in `explainers/<id>.json` and a line `truloader <id>` must be added to `plan/stickadv-ready.txt` (the scheduled slots post the oldest line). Claude normally does this after checking the final video.

## 3. Anatomy of scene.py (copy `stories/tl-idle/scene.py`)

```python
from rk import *            # scene helpers + camera moves
import rk
from char3d import Person
import char3d
char3d.TEMPO = 1.6; char3d.BOUNCE = 0.6        # owner: fast and playful (don't lower these)
TM = json.load(open(os.path.join(HERE, "timing.json")))
def W(word, k=1, after=0.0): ...               # start time (s) of the k-th time `word` is spoken after `after`
DUR = round(TM["video_end"], 2)
setup(dur=DUR)                                  # MUST come before anything else is built
from rk_modern import *                         # MUST be imported after setup()
night_sky(...)  or  day_sky(...)
rk.CAM_ENERGY = 24.0; rk.CAM_EASE = "flow"      # constant, fast camera motion (don't lower)
... sets (each ~1000 m apart: A = V((0,0,0)), B = V((1000,0,0)), C = V((0,1000,0)) ...)
... people, props, lights
... camera moves, one after another, covering 0 → DUR with no gaps
```

**Timing is always tied to words**, never to bare seconds: `W("forklift")`, `W("Now") - 0.2`. A word said more than once: `W("So", 1, W("napkin"))` = the first "So" after "napkin". Never write `W("So", 1, 40.0)`: seconds move every time the voice changes. Matching ignores case and punctuation, so "a"/"A", "so"/"So" are the same word: always anchor those.

## 4. Camera (this is most of the quality)

```python
fly(t0, t1, eyes, targets, lens=22, ease=None, into="dissolve")
#  one smooth move through several camera positions (eyes) looking at targets (one point or a list)
orbit(t0, t1, center, radius, az0, az1, h0=1.7, h1=None, look_z=1.4, lens=22, r1=None, into="dissolve")
#  circle around a subject: az in degrees, 0 = camera south of it looking north, 90 = east; r1/h1 spiral & crane
```
- Every move must cover its time span; the next move starts exactly where the last one ends (`t1` of one = `t0` of the next).
- `into="cut"` for a hard cut (a new place, or a punchline). Default is a short dissolve. Two shots aimed within 2.5 m of each other are cut automatically.
- `lens`: 18–20 wide, 22–26 normal, 28–32 close. Close-ups stay ≥ 1.2 m from a face.
- With `rk.CAM_ENERGY = 24`, any move that is too small gets an automatic orbit so the frame never parks: give the camera room (don't put a small move right against a wall).
- Follow a walking person: build the waypoints from their position, e.g. `[p.pos.at(t) + V((2.8, -2.6, 1.8)) for t in times]` with `ease="linear"`.
- The first frame must already show the hook's contradiction.

## 5. Builders you can use (kit/rk_modern.py)

Trucks & vehicles: `semi(at, yaw, cab, trailer, lights_on, tractor)` (front points +X at yaw 0; `tractor=False` = trailer only), `pickup`, `tanker`, `dump_truck`, `blade_rig`, `pilot_car`, `fire_engine`, `police_car`, `old_truck`, `loader`, `forklift`.
Places: `road`, `ground`, `wet_ground`, `snow_ground`, `water`, `store`, `canopy` + `pump`, `warehouse`, `dock_face`, `diner` + `diner_booth`, `bunk`, `desk`, `container`, `container_stack`, `ship`, `gantry_crane`, `quarry_wall`, `gravel_pile`, `wind_turbine`, `traffic_light`, `utility_pole` + `wires`, `fence`, `mailbox`, `tree`, `pine`, `tufts`, `snowbank`, `cone`, `bale`, `drum`, `puddle`.
Weather & effects: `rain`, `snow`, `exhaust(at, t0, t1)`, `night_sky`, `moon`, `day_sky`, `sun`.
Explaining things: `board(at, w, h, ["LINE 1", "LINE 2"], bg, fg, emit, post)` (all on-screen text: centred on the board; never place loose text), `bar_chart(at, bars, title, t_grow=(t0, t1))`, `fuel_gauge`, `placard`, `un_panel`, `book`, `phone(screen="TruLoader")` (the TruLoader screen; show it only when the concept's integration level allows).
Basic shapes (kit/rk.py): `box(size, at, M(color))`, `cyl(r, h, at, M(color))`, `ball`, `torus`, `tube`, `light("POINT"|"SPOT"|"AREA"|"SUN", at, energy, col)`, `emit_mat(name, col, strength)` + `kmat(mat, t, strength)` to make things glow on cue, `key(obj, t, loc=..., rot=..., scale=..., hide=...)` to animate anything.
New builders go at the end of `kit/rk_modern.py`, follow the same style, and must not change existing ones (other stories use them).

## 6. Characters (kit/char3d.py)

```python
p = Person("luis", at=A + V((2, 4, 0)), yaw=0, outfit="#8a2a2a", hair="#2a1a12", hair_style="short",
           hat="cap", hat_color="#1d2a44", tag_text="LUIS", trim="#f2c230", seed=22)
```
- `yaw` 0 faces -Y (toward a camera in the south), 90 faces +X.
- Hats: cap, police_cap, fedora, flatcap, hardhat, headset. Hair: short, bun, spiky…
- Faces `p.expr(t, k)`: neutral happy grin laugh smug shocked stare angry worried sad sleep determined talk.
- Gestures `p.pose(t, k, side=1)`: rest hips point raise wave shrug hold hold2 chin facepalm reach fist cross headset float salute press.
- Motion: `p.walk(t0, t1, to)`, `p.turn(t, yaw)`, `p.look(t, yaw, pitch)`, `p.say(t0, t1)` (mouth moves), `p.shake(t0, t1)`, `p.rise(t, dz)` (sit), `p.hide(t)` / `p.show(t)`, `p.hold("R", obj)` (a prop rides in the hand).
- Background people: `p.liven(0, DUR, every=1.1)` keeps them gesturing and reacting. Every busy set needs 6+.
- Every spoken line gets at least one reaction on its key word (a face change, a gesture, a prop moving).
- Same person in two sets = two Person objects (different names), shown only while their set is on screen.

## 7. Quality checklist for every contact sheet (this is what makes it look like the clone)

- The subject of each line is clearly in frame and readable at phone size.
- No camera inside a wall, truck, trailer or person (a tile that is one flat colour = camera inside something).
- Nothing drives or stands through anything; people's feet are on the ground; trucks stay in their lanes.
- Faces sit above the captions (captions are about 70% down the frame).
- Every set looks full: something behind, something in front, ground detail, 6+ background people.
- Night shots have strong practical light (lamps, headlights, lit windows); nothing is murky grey.
- White trucks and boards are not blown out by a light pointing straight at them.
- Boards are readable (not cut off by the frame edge) and stay on screen ≥ 1 s.
- No two shots in a row with the same framing; each move shows something new.
- Characters are mid-gesture, not standing stiff.

## 8. Common edits

- **A shot looks empty or hits a wall:** move that `fly()`'s eye points back or up 1–3 m, or aim the target at the subject (`A + V((x, y, 1.5))` is a chest/face height).
- **A board is cut off:** move the camera back or use a wider lens (18–20) for that shot.
- **A character is hidden:** move the person or the camera; check that they're shown (`p.show(t)`) for that time.
- **Something happens too early/late:** change the word it's tied to (`W("word")`) or add a small offset (`W("word") + 0.3`).
- **More energy in a shot:** add a waypoint so the camera travels further, or switch a static shot to `orbit()`.

## 9. What Claude does / keeps doing

Claude writes new scripts + voices (ElevenLabs key lives only on Claude's machine), builds new stories, checks final renders, writes captions and keeps the posting schedule. If you change a script's words, the voice and timing.json must be remade by Claude: ask for it rather than editing timing.json.
