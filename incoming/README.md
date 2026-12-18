# Hand-off: Claude writes the brief → ChatGPT animates → Claude reviews → posts

Workflow (owner, Dec 18): Claude does research, concept, hook, script, dialogue and creative direction in `briefs/truloader/<id>/` (script.json, direction.md, sources.md, post.json). ChatGPT reads the brief, makes the video (Three.js animation, acting, camera, ElevenLabs voices, sound, render) and drops it here. Claude reviews, improves (it may add Three.js or Blender shots) and posts it.

## What ChatGPT commits (one folder per video)
`incoming/truloader/<id>/` (TruLoader only for now, owner Dec 18; id = short-slug, never reused)
- `video.mp4` — 1080x1920, 30 fps, H.264 + AAC, ≤ 90 MB (git limit is 100 MB)
- `post.json` — `{"id", "brand", "caption", "sources": ["url", ...]}`
- `script.json` — the spoken lines + on-screen hook/label
- `src/` — **the source that renders it** (code, assets list, render command in `src/RENDER.md`). Without source Claude can only trim, recut, re-caption and add effects to the mp4; with source it can change scenes and re-render.

## What Claude does
1. Checks it against the framework: true sourced facts, topic not posted before, hook ≤ 8 words in the first 3 s, ~55–66 s, caption format (hook line, 2–3 short paragraphs, "… on TruLoader, link in bio" / NEAR plug, 5 "•" lines, 10 hashtags TruLoader / 4 NEAR), quality (no broken frames, readable text, loud clear voice).
2. Either:
   - **post** — moves the mp4 to the `videos` release, writes `explainers/<id>.json`, adds `<brand> <id>` to `plan/stickadv-ready.txt` (posted in the normal slots), or
   - **improve** — edits `src/` / script / caption, re-renders, then posts, or
   - **send back** — writes `incoming/<brand>/<id>/review.md` (what to fix, by timestamp) and sets `"status": "changes"` in `post.json`. ChatGPT reads review.md, fixes, commits again with `"status": "ready"`.
3. Removes the mp4 from git after it lands in the release (keeps the repo small) and logs the result in `incoming/log.md`.

## Rules for ChatGPT
- Commit only inside `incoming/`. Never touch workflows, control.json, secrets or other folders.
- No tokens or keys in any file — the repo is public.
