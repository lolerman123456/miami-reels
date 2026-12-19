# ChatGPT autopilot: one new TruLoader 3D video, start to posted

Paste this to ChatGPT/Codex (it needs push access to lolerman123456/miami-reels, branch main). One video per run.

1. Read `studio/stickadv/guides/truloader-engine.md`, `studio/stickadv/guides/chatgpt-3d-editing.md`, `state/tl-hooks.md`.
   Pick a NEW topic (not in `state/tl-hooks.md`, `explainers/`, or `studio/stickadv/stories/`). Use real, checked facts.
2. Make `studio/stickadv/stories/<id>/` (id = `tl-<word>`), copying the layout of `studio/stickadv/stories/tl-skirts/`:
   `concept.md`, `sources.md`, `script.json` (130–160 words; set `"engine": "openai", "oa_voice": "echo", "oa_speed": 1.12, "pause": 0.25`,
   a `"hook"` ≤ 8 words and `"label": "TRUCKERS ONLY"`).
3. Voice: commit `requests/stickvoice.json` = `{"story": "<id>", "at": "<now ISO>"}`. Wait until the bot commits
   `voice.wav` + `timing.json` into the story folder (~5 min), then pull.
4. Write `scene.py` (start from tl-skirts/scene.py: `from rk import *`, new sets, fly()/orbit() camera, anchor every time to words).
5. Check: commit `requests/preview.json` = `{"story": "<id>", "stills": "auto", "res": 25, "samples": 6, "blend": false, "at": "<now>"}`,
   then look at `https://github.com/lolerman123456/miami-reels/releases/download/previews/<id>-sheet.jpg`.
   Fix any camera inside a wall/vehicle, dark or empty frame, blocked subject; repeat until clean.
6. Caption: `explainers/<id>.json` = `{"id": "<id>", "brand": "truloader", "caption": "..."}` (format: copy explainers/tl-skirts.json).
   Add the hook to the log in `state/tl-hooks.md`.
7. Render: commit `requests/vast.json` =
   `{"kind":"story","target":"<id>","target_path":"studio/stickadv/stories/<id>","id":"<id>","res":100,"samples":32,"procs":3,"max_price":0.20,"at":"<now>"}`.
   Only ONE render at a time: first check that no "GPU render (Vast)" run is in progress.

That's it. When the render lands, the workflow adds `truloader <id>` to `plan/stickadv-ready.txt` by itself, and
`.github/workflows/tlqueue.yml` posts the oldest ready video at 12:42pm and 6:42pm New York. Never commit secrets.

## While Claude is out (owner, Dec 19)
ChatGPT runs TruLoader alone. First job: once the "GPU render (Vast)" run for tl-skirts (started Dec 19 ~20:21 UTC) has
finished with success and `https://github.com/lolerman123456/miami-reels/releases/download/videos/explainer-tl-skirts.mp4`
plays, add the line `truloader tl-skirts` to the end of `plan/stickadv-ready.txt` and commit it (that render predates the auto-queue).
Then keep making videos with the steps above, one render at a time, so the ready list never runs empty (2 posts a day).
