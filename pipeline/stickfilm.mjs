// Stickman film Reels for @getnearapp (owner, Dec 6: "create more vids like that and post 2 of these a day").
// Same 9-beat film as the approved Wynwood one (stickman/engine/film.orig.js, built with the stickman skill, MIT): you freeze in front
// of her, your boy finds her on NEAR. Each day: a new roast script + place, a hyped OpenAI voice, the film re-timed to the voice,
// 2-word captions, 1.25x speed, posted with a trending song. node pipeline/stickfilm.mjs [--dry-run]
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { ROOT, run, writeJSON } from './util.mjs';
import { chatJSON } from './llm.mjs';
import { formatCaption } from './caption.mjs';

const BEATS = `9 lines, in this order (the animation is fixed, so each line MUST fit its beat):
1. HOOK: pick ONE of these word for word (not the same as the past hooks): "This is why you get no women." / "Women don't like you because of this." / "This is why she left you on read." / "This is why you go home alone every weekend."
2. Setting: day + Miami place + she is right there (e.g. "Saturday night. Wynwood. She is RIGHT there.")
3. She looks at you, and you look away / at your shoes / at your phone.
4. Your boys go crazy hyping you, and you freeze ("Statue mode.").
5. She walks right past you, and she's gone.
6. Now you're home, staring at the ceiling, replaying it.
7. Meanwhile your boy opens NEAR, sees she was at the same place, and sends her a pin. (the ONLY NEAR mention, said casually)
8. Same girl, same night, he just didn't fumble.
9. Ending question that makes people comment ("Be honest. This is you, right?")`;

const SYSTEM = `You write a 30-second stickman roast story for @getnearapp, a Miami account. Second person ("you"), roasting the viewer for freezing
when a girl noticed him. Hyped, punchy, funny TikTok energy: short sentences, emphasis words in CAPS, "..." for dramatic pauses, at most 13 words per line.
${BEATS}
Use a different Miami place than these recent ones: {RECENT}. Places: Brickell, South Beach, Wynwood, Las Olas, Coconut Grove, Little Havana, a rooftop in Brickell,
the Heat game, Bayside, Miami Beach boardwalk, Design District, LIV line, Calle Ocho.
Never insult women or any group, nothing sexual, no manipulation tips. NEAR = the app that shows you people who were at the same place as you.
Also: "rows": 4 short place names near the chosen place (the first is where she was), "time": a night time like "9:41 PM", "caption": one deadpan line.
Return JSON {"lines":["…" x9],"place":"…","rows":["…","…","…","…"],"time":"…","caption":"…"}`;

const VOICE_STYLE = 'Hype, energetic young Miami guy roasting his friend on TikTok. Loud, punchy, playful, big emphasis on key words, fast pace, real laughter in the voice. NOT monotone.';
async function speak(text, file) {
  const res = await fetch('https://api.openai.com/v1/audio/speech', { method: 'POST', headers: { Authorization: `Bearer ${process.env.OPENAI_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ model: 'gpt-4o-mini-tts', voice: 'ash', input: text, instructions: VOICE_STYLE, response_format: 'mp3' }) });
  if (!res.ok) throw new Error(`TTS ${res.status}: ${(await res.text()).slice(0, 200)}`);
  fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
}
const dur = f => Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString()) || 0;
const esc = s => s.replace(/\\/g, '').replace(/'/g, '’').replace(/:/g, '\\:').replace(/%/g, '\\%');

export async function makeStickFilm({ dryRun } = {}) {
  const log = fs.existsSync(path.join(ROOT, 'state', 'stickfilm.log')) ? fs.readFileSync(path.join(ROOT, 'state', 'stickfilm.log'), 'utf8').trim().split('\n').filter(Boolean) : [];
  const recent = log.slice(-6).map(l => l.split('\t')[1]).filter(Boolean);
  const s = await chatJSON([{ role: 'system', content: SYSTEM.replace('{RECENT}', recent.join(', ') || 'none') }, { role: 'user', content: `Today: ${new Date().toDateString()}. Past hooks: ${log.slice(-6).map(l => l.split('\t')[2]).join(' | ')}` }], 'write');
  if (!Array.isArray(s.lines) || s.lines.length !== 9 || !/NEAR/.test(s.lines[6])) throw new Error('script does not fit the 9 beats: ' + JSON.stringify(s).slice(0, 300));
  const id = `stickfilm-${new Date().toISOString().slice(0, 10)}-${Date.now() % 1e5}`;
  const dir = path.join(ROOT, 'out', 'stickfilm', id), film = path.join(dir, 'film');
  fs.mkdirSync(dir, { recursive: true });
  fs.cpSync(path.join(ROOT, 'stickman', 'engine'), film, { recursive: true });
  // voice: each line, 1.2x, .15 s air → vo.wav; line starts drive the re-timing
  const starts = []; let at = 0.5; const parts = [];
  for (const [i, line] of s.lines.entries()) {
    const mp3 = path.join(dir, `l${i}.mp3`), wav = path.join(dir, `l${i}.wav`);
    await speak(line, mp3);
    await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', mp3, '-af', 'atempo=1.2,aresample=48000,apad=pad_dur=0.15', '-ac', '2', wav]);
    starts.push(+at.toFixed(3)); at += dur(wav); parts.push(wav);
  }
  fs.writeFileSync(path.join(dir, 'parts.txt'), parts.map(p => `file '${p}'`).join('\n'));
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(dir, 'parts.txt'), path.join(film, 'vo.wav')]);
  const NEW = [0, ...starts, +at.toFixed(3), +(at + 0.6).toFixed(3)];
  let js = fs.readFileSync(path.join(film, 'film.orig.js'), 'utf8').replace('NEWT=/*NEW*/ORIG', `NEWT=${JSON.stringify(NEW)}`);
  const rows = (s.rows || []).slice(0, 4).map(r => String(r).replace(/'/g, '’').slice(0, 26));
  ['Wynwood Walls', 'Panther Coffee', 'NW 2nd Ave', 'Wynwood Marketplace'].forEach((r, i) => { if (rows[i]) js = js.replace(`'${r}'`, `'${rows[i]}'`); });
  if (s.time) js = js.replace("'9:41 PM'", `'${String(s.time).slice(0, 8)}'`);
  fs.writeFileSync(path.join(film, 'film.js'), js); fs.rmSync(path.join(film, 'film.orig.js'));
  const silent = path.join(dir, 'film.mp4');
  await run('python3', [path.join(ROOT, 'stickman', 'scripts', 'build.py'), film, '--out', silent, '--crf', '20']);
  // captions: 2 words at a time, key (CAPS) word in NEAR pink, then 1.25x
  const F = path.join(ROOT, 'assets', 'fonts', 'ArchivoBlack-Regular.ttf'); const dt = [];
  s.lines.forEach((line, i) => {
    const t0 = starts[i], t1 = (starts[i + 1] ?? at) - 0.08, w = line.replace(/"/g, '').split(/\s+/).filter(Boolean);
    for (let j = 0; j < w.length; j += 2) {
      const c = w.slice(j, j + 2).join(' '), a = t0 + (t1 - t0) * j / w.length, b = t0 + (t1 - t0) * Math.min(w.length, j + 2) / w.length;
      const hot = /\b[A-Z]{2,}\b/.test(c);
      const C = c.toUpperCase(), size = C.length <= 11 ? 86 : C.length <= 15 ? 70 : 58;
      dt.push(`drawtext=fontfile=${F}:text='${esc(C)}':fontsize=${size}:fontcolor=${hot ? '0xF0507F' : 'white'}:borderw=9:bordercolor=0x1c1a2b:x=(w-tw)/2:y=1380:enable='between(t,${a.toFixed(2)},${b.toFixed(2)})'`);
    }
  });
  const video = path.join(dir, 'reel.mp4');
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', silent, '-filter_complex', `[0:v]${dt.join(',')},setpts=PTS/1.25,fps=30[v];[0:a]atempo=1.25,volume=1.8,alimiter=limit=0.95[a]`, '-map', '[v]', '-map', '[a]',
    '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', video]);
  const caption = formatCaption(`${s.caption || s.lines[0]}\n\nbe honest, how many times has this been you? 👇\n\n#miami #miamilife #datinginmiami #stickman`);
  const post = { id, kind: 'stickfilm', video, caption, script: s };
  writeJSON(path.join(dir, 'post.json'), post);
  console.log(`✔ ${video}\n${s.lines.map(l => '• ' + l).join('\n')}\n\n${caption}`);
  fs.mkdirSync(path.join(ROOT, 'state'), { recursive: true });
  fs.appendFileSync(path.join(ROOT, 'state', 'stickfilm.log'), `${new Date().toISOString()}\t${s.place || ''}\t${s.lines[0]}\n`);
  if (dryRun) { console.log('(dry run) not posted'); return post; }
  const { publishReelWithMusic } = await import('./publish.mjs');
  post.posted = await publishReelWithMusic(video, caption, { audioVolume: 14 });
  writeJSON(path.join(dir, 'post.json'), post);
  return post;
}

if (import.meta.url === `file://${process.argv[1]}`) makeStickFilm({ dryRun: process.argv.includes('--dry-run') }).catch(e => { console.error(e); process.exit(1); });
