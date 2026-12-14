// Studio Reels (owner, Dec 10): two free styles from the skills the owner sent.
//  style "zack": Zack D Films style 3D story (studio/zack.html, procedural three.js, calm narrator, captions, whips)
//  style "vox":  Vox / Johnny Harris map infographic (studio/vox.html, real Esri satellite tiles, archival photos)
// Script = explainers/<id>.json with "format": "studio" (run through pipeline/explainer.mjs / explainer.yml):
// {id, brand: near|truloader, style, caption, speed?, maps?: {id: {bbox:[lonmin,latmin,lonmax,latmax], z}},
//  scenes: [{say, ...shot}]}   zack shot = {set, p}; vox shot = {mode, map, from, to, pins, routes, photo:{query}|file, big, ...}
// Voice: OpenAI (calm narrator) for @getnearapp, free Kokoro for TruLoader. Everything else is free.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { ROOT, run, writeJSON } from './util.mjs';

const dur = f => Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString()) || 0;
const CALM = 'Calm, smooth storyteller narrating a short animated explainer. Warm, curious, clear, unhurried but not slow. Questions rise at the end. Small pauses at commas.';

async function openaiVoice(text, file, style) {
  for (let a = 1; ; a++) {
    try {
      const res = await fetch('https://api.openai.com/v1/audio/speech', { method: 'POST', headers: { Authorization: `Bearer ${process.env.OPENAI_API_KEY}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: 'gpt-4o-mini-tts', voice: 'ash', input: text, instructions: style, response_format: 'mp3' }), signal: AbortSignal.timeout(90000) });
      if (!res.ok) throw new Error(`TTS ${res.status}: ${(await res.text()).slice(0, 200)}`);
      fs.writeFileSync(file, Buffer.from(await res.arrayBuffer())); return;
    } catch (e) { if (a >= 3) throw e; await new Promise(r => setTimeout(r, 3000)); }
  }
}

async function wikiPhoto(title, file) { // the article's lead image (free license on Commons) via the Wikipedia REST summary
  const UA = { 'User-Agent': 'miami-reels-studio/1.0 (github.com/lolerman123456/miami-reels)' };
  const j = await (await fetch(`https://en.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(title.replace(/ /g, '_'))}`, { headers: UA })).json();
  const src = j.originalimage?.source || j.thumbnail?.source; if (!src) throw new Error(`no lead image on "${title}"`);
  const url = j.thumbnail?.source ? j.thumbnail.source.replace(/\/\d+px-/, '/1280px-') : src;
  let r = await fetch(url, { headers: UA }); if (!r.ok) r = await fetch(src, { headers: UA }); if (!r.ok) throw new Error(`image ${r.status}`);
  fs.writeFileSync(file, Buffer.from(await r.arrayBuffer())); return { credit: 'Photo: Wikimedia Commons', title };
}

async function commonsPhoto(query, file) { // first free Wikimedia Commons photo for the query (>= 800 px), saved as jpg
  const UA = { 'User-Agent': 'miami-reels-studio/1.0 (github.com/lolerman123456/miami-reels)' };
  const api = 'https://commons.wikimedia.org/w/api.php?format=json&origin=*&';
  let pages = [];
  for (const q of [query, query.split(' ').slice(0, 3).join(' ')]) {
    for (let a = 0; a < 3 && !pages.length; a++) {
      const r = await fetch(api + `action=query&generator=search&gsrnamespace=6&gsrlimit=15&gsrsearch=${encodeURIComponent(q)}&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=1280`, { headers: UA });
      if (!r.ok) { console.log(`  commons ${r.status} for "${q}"`); await new Promise(x => setTimeout(x, 4000 * (a + 1))); continue; }
      pages = Object.values((await r.json()).query?.pages || {}).sort((a, b) => a.index - b.index); console.log(`  commons "${q}": ${pages.length} results`);
    }
    if (pages.length) break;
  }
  for (const p of pages) {
    const ii = p.imageinfo?.[0]; if (!ii || ii.width < 560 || !/\.(jpe?g|png)$/i.test(ii.url)) continue;
    const res = await fetch(ii.thumburl || ii.url, { headers: UA }); if (!res.ok) { console.log(`  commons download ${res.status} ${p.title}`); continue; }
    fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
    const md = ii.extmetadata || {}; const who = (md.Artist?.value || '').replace(/<[^>]+>/g, '').trim().slice(0, 40);
    return { credit: `Photo: ${who || 'Wikimedia Commons'} / ${(md.LicenseShortName?.value || 'Commons').replace(/<[^>]+>/g, '')}`, title: p.title };
  }
  throw new Error(`no Commons photo for "${query}"`);
}

function chunks(text, maxChars = 26) { // Zack captions: 2-5 words, broken on punctuation, no one-word orphans
  const words = text.split(/\s+/).filter(Boolean), out = []; let cur = [];
  for (const w of words) { cur.push(w); const s = cur.join(' ');
    if (/[,.?!:;]$/.test(w) && cur.length >= 2 || s.length > maxChars - 4 && cur.length >= 3) { out.push(cur); cur = []; } }
  if (cur.length) { if (cur.length === 1 && out.length) out[out.length - 1].push(...cur); else out.push(cur); }
  return out.map(c => c.join(' '));
}

export async function makeStudio(sc, dir, { publish = false } = {}) {
  fs.mkdirSync(dir, { recursive: true });
  const speed = sc.speed || (sc.brand === 'truloader' ? 1.2 : 1.22); // Dec 10: faster, but real pauses (below)
  if (sc.brand === 'truloader') { process.env.KOKORO_VOICE ||= 'am_michael'; process.env.KOKORO_SPEED ||= '1.1';
    const { makeNarration } = await import('./voice.mjs'); await makeNarration({ voice: { provider: 'kokoro' }, scenes: sc.scenes.map(s => ({ text: s.say })) }, dir); }
  // narration: one clip per scene, the shot = the clip
  let t = .25; const parts = [], shots = [], words = [], caps = [];
  for (const [i, s] of sc.scenes.entries()) {
    const raw = sc.brand === 'truloader' ? path.join(dir, 'voice', `${i}.wav`) : path.join(dir, `raw${i}.mp3`);
    if (sc.brand !== 'truloader') await openaiVoice(s.say, raw, sc.voiceStyle || CALM);
    const clip = path.join(dir, `s${i}.wav`), gap = s.gap ?? (/\?\s*$/.test(s.say) ? .5 : /[.!]\s*$/.test(s.say) ? .3 : .08);
    await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', raw, '-af', `atempo=${speed},apad=pad_dur=${gap}`, '-ar', '48000', '-ac', '2', clip]);
    const d = dur(clip); parts.push(clip);
    const { say, ...shot } = s; shots.push({ ...shot, t0: i ? t : 0, t1: t + d });
    const spoken = d - gap - .05, ws = say.split(/\s+/).filter(Boolean), weight = ws.map(w => w.replace(/[^a-z0-9]/gi, '').length + 2), tot = weight.reduce((a, b) => a + b, 0);
    let acc = 0; ws.forEach((w, k) => { const st = t + spoken * acc / tot; acc += weight[k]; words.push({ w, start: +st.toFixed(3), end: +(t + spoken * acc / tot).toFixed(3) }); });
    let c0 = 0; for (const c of chunks(say)) { const n = c.split(' ').length, a = words[words.length - ws.length + c0], b = words[words.length - ws.length + c0 + n - 1]; caps.push({ t0: a.start - .05, t1: b.end + .08, text: c }); c0 += n; }
    t += d;
  }
  const total = t + (sc.tail ?? .6); shots[shots.length - 1].t1 = total;
  const vo = path.join(dir, 'vo.wav'); fs.writeFileSync(path.join(dir, 'parts.txt'), [`file '${path.join(ROOT, 'assets', 'sfx', 'tick.wav')}'`].slice(0, 0).concat(parts.map(p => `file '${p}'`)).join('\n'));
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(dir, 'parts.txt'), '-af', 'adelay=250|250,loudnorm=I=-14:TP=-1.5', vo]);
  // style assets
  const spec = { chars: sc.chars || {}, counter: sc.counter || null, duration: +total.toFixed(3), shots, words, caps, hi: sc.scenes.flatMap(s => s.hi || []), acc: sc.acc || [], brand: sc.style !== 'zack' ? (sc.brand === 'truloader' ? 'TRULOADER' : '@GETNEARAPP') : null, cta: sc.cta || null, versus: sc.versus || null, maps: {} };
  const mixed = shots.some(s => s.style && s.style !== sc.style);
  if (sc.style === 'vox' || mixed) {
    // owner, Dec 14: maps were blurry when the camera zoomed onto a city using the z5 US map -> add a sharp detail map
    // (Esri z10-13) around every close-up camera target; finer maps lie on top of the coarse one in vox.html
    sc.maps = { ...(sc.maps || {}) }; let dn = 0;
    for (const s of shots) for (const v of [s.from, s.to]) { if (!v || v.lon == null) continue; const mz = sc.maps[s.map]?.z || 5, d = (v.d ?? 8) * 2 ** (5 - mz);
      if (d > 3) continue; const span = Math.max(.15, d * 6), z = Math.max(8, Math.min(13, Math.round(Math.log2(8 * 360 / span))));
      if (Object.values(sc.maps).some(m => m.auto && Math.abs(m.c[0] - v.lon) < span / 4 && Math.abs(m.c[1] - v.lat) < span / 4 && m.z >= z)) continue;
      sc.maps[`auto${dn++}`] = { auto: true, c: [v.lon, v.lat], z, bbox: [v.lon - span, v.lat - span * .7, v.lon + span, v.lat + span * .7] }; }
    for (const [id, m] of Object.entries(sc.maps || {})) { const f = path.join(dir, `map-${id}.jpg`); await run('python3', [path.join(ROOT, 'studio', 'tiles.py'), f, ...m.bbox.map(String), String(m.z || 5), m.service || 'World_Imagery']);
      spec.maps[id] = { img: `/@spec/map-${id}.jpg`, meta: JSON.parse(fs.readFileSync(f.replace(/\.jpg$/, '.json'), 'utf8')) }; }
    for (const [i, s] of shots.entries()) if (s.photo?.query || s.photo?.wiki) { const f = path.join(dir, `photo${i}.jpg`);
      try { const p = s.photo.wiki ? await wikiPhoto(s.photo.wiki, f).catch(() => commonsPhoto(s.photo.query || s.photo.wiki, f)) : await commonsPhoto(s.photo.query, f); s.credit ||= p.credit; console.log(`  photo ${i}: ${p.title}`); s.photo = `/@spec/photo${i}.jpg`; }
      catch (e) { console.log(`  photo ${i}: ${e.message} -> text shot`); delete s.photo; s.mode = 'text'; } }
  }
  writeJSON(path.join(dir, 'spec.json'), spec);
  // sound: narration + soft bed + a whoosh on every cut (zack) / swoosh + a boom on the climax (vox)
  const bed = path.join(dir, 'bed.wav'); // owner, Dec 10: no music in the video, they add their own Instagram sound
  if (sc.music) { const { makeBeat } = await import('./beat.mjs'); await makeBeat(bed, total + 1, { bpm: sc.style === 'vox' ? 96 : 104, light: true, seed: sc.id.length }); } else await run('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-t', String(total + 1), bed]);
  const sfx = []; shots.forEach((s, i) => { if (i && (i % 2 === 0 || s.sfx)) sfx.push([sc.style === 'vox' ? 'swoosh' : 'whoosh', s.t0 - .12, .2]); if (s.mode === 'stat') sfx.push(['boom', s.t0, .3]); }); // Dec 10: whooshes not overbearing, every other cut
  const inputs = ['-i', vo, '-i', bed, ...sfx.flatMap(([n]) => ['-i', path.join(ROOT, 'assets', 'sfx', `${n}.wav`)])];
  const fc = [`[1:a]volume=${sc.bed ?? .16}[bed]`, ...sfx.map(([, at, v], k) => `[${k + 2}:a]adelay=${Math.max(0, Math.round(at * 1000))}|${Math.max(0, Math.round(at * 1000))},volume=${sfx[k][2]}[x${k}]`),
    `[0:a][bed]${sfx.map((_, k) => `[x${k}]`).join('')}amix=inputs=${2 + sfx.length}:normalize=0:duration=first,alimiter=limit=.95[a]`];
  const mix = path.join(dir, 'mix.wav'); await run('ffmpeg', ['-y', '-loglevel', 'error', ...inputs, '-filter_complex', fc.join(';'), '-map', '[a]', '-t', String(total), mix]);
  const video = path.join(dir, 'reel.mp4');
  const { renderPage } = await import('../studio/render.mjs');
  if (!mixed) await renderPage(`studio/${sc.style}.html`, path.join(dir, 'spec.json'), video, { audio: mix });
  else { // owner, Dec 14: mix real rendered scenarios (zack 3D / stick) with the maps — render each run of same-style shots, then join
    const segs = []; for (const s of shots) { const st = s.style || sc.style; if (segs.length && segs.at(-1).st === st) segs.at(-1).shots.push(s); else segs.push({ st, shots: [s] }); }
    const parts = [];
    for (const [k, g] of segs.entries()) { const a = g.shots[0].t0, b = g.shots.at(-1).t1, sh = x => +(x - a).toFixed(3);
      const ss = { ...spec, duration: +(b - a).toFixed(3), shots: g.shots.map(s => ({ ...s, t0: sh(s.t0), t1: sh(s.t1) })), words: words.filter(w => w.start >= a - .01 && w.start < b).map(w => ({ ...w, start: sh(w.start), end: sh(w.end) })), caps: caps.filter(c => c.t0 >= a - .1 && c.t0 < b).map(c => ({ ...c, t0: sh(c.t0), t1: sh(c.t1) })), brand: g.st === 'zack' ? null : spec.brand };
      const f = path.join(dir, `seg${k}.json`), o = path.join(dir, `seg${k}.mp4`); writeJSON(f, ss); await renderPage(`studio/${g.st}.html`, f, o, {}); parts.push(o); }
    fs.writeFileSync(path.join(dir, 'segs.txt'), parts.map(p => `file '${p}'`).join('\n'));
    await run('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(dir, 'segs.txt'), '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', '-movflags', '+faststart', video]); }
  console.log(`✔ ${video} (${total.toFixed(1)} s)`);
  const post = { id: `explainer-${sc.id}`, video, caption: sc.caption, brand: sc.brand };
  writeJSON(path.join(dir, 'post.json'), post);
  return post;
}
