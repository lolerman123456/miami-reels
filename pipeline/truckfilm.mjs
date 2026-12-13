// TruLoader stickman trucker films (owner, Dec 6: "use this for relatable truck videos and put truloader in between subtly ...
// like you're trucking and get pulled over ... speed it up 1.3"). No OpenAI (credits are @getnearapp's): hand-written scripts in
// stickman/truck/scripts.json (rotated, least recently used first), the free Kokoro voice, the film (stickman/truck/film.orig.js on the
// stickman skill engine, MIT) re-timed to the voice, 2-word captions, 1.3x. Returns {id, out, caption} for truloader.mjs to post.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { ROOT, run } from './util.mjs';

const dur = f => Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString()) || 0;
const esc = s => s.replace(/\\/g, '').replace(/'/g, '’').replace(/:/g, '\\:').replace(/%/g, '\\%');

export function pickScript(log) {
  const all = JSON.parse(fs.readFileSync(path.join(ROOT, 'stickman', 'truck', 'scripts.json'), 'utf8'));
  const last = id => Math.max(0, ...log.split('\n').filter(l => l.includes(`\ttruloader:truckfilm-${id}\t`)).map(l => Date.parse(l.split('\t')[0]) || 0));
  // Owner, Dec 7: "scenarios have to be two different ones each day" — the scene used longest ago first (pulled over, dock,
  // truck stop, weigh station), then that scene's script used longest ago.
  // Owner, Dec 7: "each day u gotta make new scenarios" — fresh scripts are added daily (stickman/truck/scripts.json, "added":
  // date); one never posted goes first, newest first.
  const unposted = all.filter(s => s.added && !last(s.id)).sort((a, b) => String(b.added).localeCompare(String(a.added)));
  const lastScene = (all.map(s => [s.scene || 'pullover', last(s.id)]).sort((a, b) => b[1] - a[1])[0] || [])[0];
  const fresh = unposted.find(s => (s.scene || s.setting || 'pullover') !== lastScene) || unposted[0];
  if (fresh) return fresh;
  const scenes = [...new Set(all.map(s => s.scene || 'pullover'))];
  const sceneLast = sc => Math.max(0, ...all.filter(s => (s.scene || s.setting || 'pullover') === sc).map(s => last(s.id)));
  const scene = scenes.sort((a, b) => sceneLast(a) - sceneLast(b))[0];
  return all.filter(s => (s.scene || s.setting || 'pullover') === scene).sort((a, b) => last(a.id) - last(b.id))[0];
}

export async function makeTruckFilm(dir, log = '') {
  const s = pickScript(log);
  const film = path.join(dir, 'film');
  fs.cpSync(path.join(ROOT, 'stickman', 'engine'), film, { recursive: true });
  fs.rmSync(path.join(film, 'film.orig.js'), { force: true });
  // free voice (Kokoro), one clip per line
  process.env.KOKORO_VOICE ||= 'am_michael'; process.env.KOKORO_SPEED ||= '1.1'; // owner, Dec 8: speed up; Dec 10: too fast, questions didn't sound like questions
  const { makeNarration } = await import('./voice.mjs');
  await makeNarration({ voice: { provider: 'kokoro' }, scenes: s.lines.map(text => ({ text })) }, dir);
  const starts = []; let at = 0.5; const parts = [];
  for (let i = 0; i < s.lines.length; i++) {
    const wav = path.join(dir, `l${i}.wav`);
    await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(dir, 'voice', `${i}.wav`), '-af', `aresample=48000,apad=pad_dur=${/\?\s*$/.test(s.lines[i]) ? 0.7 : 0.18}`, '-ac', '2', wav]);
    starts.push(+at.toFixed(3)); at += dur(wav); parts.push(wav);
  }
  fs.writeFileSync(path.join(dir, 'parts.txt'), parts.map(p => `file '${p}'`).join('\n'));
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(dir, 'parts.txt'), '-af', 'loudnorm=I=-14:TP=-1.5', path.join(film, 'vo.wav')]);
  const NEW = [0, ...starts, +at.toFixed(3), +(at + 0.5).toFixed(3)];
  if (s.beats) { // owner, Dec 8: any trucker setting (gas station, diner, shop, rest area, cab…), a new cast every time, film.gen.js
    const SK = ['#F6E0C6', '#E2B48A', '#C99068', '#A86F48', '#8A5A3B', '#6B4229', '#4A2E1E'], CL = ['#FF6B5E', '#F6B73C', '#2DB2AE', '#3A5C9A', '#4E9A3F', '#E4893C', '#2F6FDB', '#7A56A0', '#555B6E'];
    const pk = a => a[Math.floor(Math.random() * a.length)];
    const cast = (s.cast || ['man', 'man', 'woman']).map((g, i) => ({ gender: g, skin: pk(SK), hs: g === 'woman' ? pk(['long', 'bun', 'braids', 'afro']) : pk(['short', 'buzz', 'none', 'afro']), hair: pk(['#141010', '#2a1a14', '#4a2e1c', '#8a8a8a']), cloth: pk(CL), leg: pk(['#2C2A49', '#24324a', '#3a3a3a', '#5a4632']) }));
    const spec = { brand: 'truloader', setting: s.setting, night: !!s.night, cast, beats: s.beats, rows: s.rows || ['Dallas, TX → Atlanta, GA|$2.85/mi', 'Dallas, TX → Memphis, TN|$2.40/mi', 'Dallas, TX → Houston, TX|$2.10/mi'] };
    const TIMES = [0, ...starts.slice(1), +at.toFixed(3), +(at + 0.5).toFixed(3)];
    fs.writeFileSync(path.join(film, 'film.js'), fs.readFileSync(path.join(ROOT, 'stickman', 'engine', 'film.gen.js'), 'utf8').replace(/\/\*SPEC\*\/\{[^\n]*?\};/, JSON.stringify(spec) + ';').replace(/\/\*TIMES\*\/\[[^\]]*\]/, JSON.stringify(TIMES)));
  } else fs.writeFileSync(path.join(film, 'film.js'), fs.readFileSync(path.join(ROOT, 'stickman', 'truck', 'film.orig.js'), 'utf8').replace('NEWT=/*NEW*/ORIG', `NEWT=${JSON.stringify(NEW)}`).replace("/*SCENE*/'pullover'", JSON.stringify(s.scene || s.setting || 'pullover')).replace('/*OPTS*/{}', JSON.stringify(s.look || {})));
  const silent = path.join(dir, 'film.mp4');
  const ctl = JSON.parse(fs.readFileSync(path.join(ROOT, 'control.json'), 'utf8')).truloader || {};
  if (s.beats && (s.stick3d ?? ctl.stick3d)) { const { renderStick } = await import('./stick3d.mjs'); await run('python3', [path.join(ROOT, 'stickman', 'scripts', 'build.py'), film, '--out', silent, '--audio-only']).catch(() => {}); if (!fs.existsSync(path.join(film, 'audio.wav'))) throw new Error('no skit audio'); await renderStick(s, [0, ...starts.slice(1), +at.toFixed(3)], +(at + 0.5).toFixed(3), silent, path.join(film, 'audio.wav')); } // owner, Dec 11: Boris-style 3D stickmen
  else await run('python3', [path.join(ROOT, 'stickman', 'scripts', 'build.py'), film, '--out', silent, '--crf', '20']);
  const F = path.join(ROOT, 'assets', 'fonts', 'ArchivoBlack-Regular.ttf'); const dt = [];
  s.lines.forEach((line, i) => {
    const t0 = starts[i], t1 = (starts[i + 1] ?? at) - 0.08, w = line.replace(/["']/g, '').split(/\s+/).filter(Boolean);
    for (let j = 0; j < w.length; j += 2) {
      const C = w.slice(j, j + 2).join(' ').toUpperCase(), a = t0 + (t1 - t0) * j / w.length, b = t0 + (t1 - t0) * Math.min(w.length, j + 2) / w.length;
      const hot = /TRULOADER|\$|\d/.test(C), size = C.length <= 11 ? 86 : C.length <= 15 ? 70 : 58;
      dt.push(`drawtext=fontfile=${F}:text='${esc(C)}':fontsize=${size}:fontcolor=${hot ? '0xFDC902' : 'white'}:borderw=9:bordercolor=0x0B1220:x=(w-tw)/2:y=1420:enable='between(t,${a.toFixed(2)},${b.toFixed(2)})'`);
    }
  });
  // Owner, Dec 7: hook banner on top for the whole video. Dec 9: not always POV: rotate viral hook styles ("Truckers will understand", "Rate this 1-10", "Week 1 vs year 10"...).
  const top = (s.top || (/^POV/i.test(s.lines[0]) && s.lines[0].length <= 30 ? s.lines[0] : "POV: you're a trucker")).replace(/["]/g, '').toUpperCase();
  const words = top.split(/\s+/), rows = top.includes(', ') && top.split(', ').every(x => x.length <= 18) ? top.split(', ').map((x, i, a) => i < a.length - 1 ? x + ',' : x) : []; if (!rows.length) for (const w of words) { const r = rows[rows.length - 1]; if (r && (r + ' ' + w).length <= 18) rows[rows.length - 1] = r + ' ' + w; else rows.push(w); }
  rows.slice(0, 3).forEach((r, i) => dt.unshift(`drawtext=fontfile=${F}:text='${esc(r)}':fontsize=76:fontcolor=0x0B1220:box=1:boxcolor=white@0.95:boxborderw=18:x=(w-tw)/2:y=${400 + i * 112}`));
  dt.unshift(`drawtext=fontfile=${F}:text='TRUCKERS ONLY':fontsize=44:fontcolor=0xFDC902:borderw=6:bordercolor=0x0B1220:x=(w-tw)/2:y=330`);
  const out = path.join(dir, 'reel.mp4');
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', silent, '-filter_complex', `[0:v]${dt.join(',')},setpts=PTS/1.25,fps=30[v];[0:a]atempo=1.25,volume=1.6,alimiter=limit=0.95[a]`, '-map', '[v]', '-map', '[a]',
    '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out]);
  const caption = `${s.caption}\n\nEvery load board in one feed, with a broker check on every load. Try TruLoader free for 3 days: truloader.com\n\n#trucking #truckdriver #truckerlife #truckers #cdl #owneroperator #semitruck #truckinglife #18wheeler #trucker`;
  return { id: `truckfilm-${s.id}`, out, caption };
}
