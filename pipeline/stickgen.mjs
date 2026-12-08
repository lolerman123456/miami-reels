// Generated stickman mini-movies for @getnearapp (owner, Dec 8: "each one is a new mini movie, new concept, setting, people, races,
// ethnicities, stop looping … attack the person: 'this is why you have no friends' … for women and men"). Every run: a setting not used
// recently, a fresh random cast (skin tones, hair, genders, outfits), and a NEW 9-beat story written by the LLM, drawn by
// stickman/engine/film.gen.js and re-timed to the voice. node pipeline/stickgen.mjs [--dry-run]
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { ROOT, run, writeJSON } from './util.mjs';
import { chatJSON } from './llm.mjs';
import { formatCaption } from './caption.mjs';

const SETTINGS = { coffee: 'a coffee shop', gym: 'a gym', beach: 'the beach', office: 'the office', party: 'a house party', grocery: 'a grocery store',
  campus: 'a college campus', park: 'a park / run club', rooftop: 'a rooftop', restaurant: 'a restaurant / brunch', library: 'a library / study spot',
  club: 'a club', mall: 'a mall', dogpark: 'a dog park' };
const CITIES = ['Miami', 'Fort Lauderdale', 'Orlando', 'Tampa', 'St. Pete', 'West Palm', 'Jacksonville', 'Gainesville', 'Boca', 'Wynwood', 'Brickell', 'Coral Gables'];
const SKINS = ['#F6E0C6', '#EFD3B0', '#E2B48A', '#C99068', '#A86F48', '#8A5A3B', '#6B4229', '#4A2E1E', '#3B2519'];
const HAIRC = ['#141010', '#2a1a14', '#4a2e1c', '#7a4a24', '#c58a3c', '#e0c080', '#8a8a8a', '#5a1f2a'];
const CLOTH = ['#FF6B5E', '#F6B73C', '#2DB2AE', '#7A56A0', '#3A5C9A', '#F0507F', '#4E9A3F', '#E4893C', '#2F6FDB', '#B26AA6', '#1F8F5A', '#D94F4F', '#555B6E'];
const pick = a => a[Math.floor(Math.random() * a.length)];
const HOOKS = ['This is why you have no friends.', "This is why nobody invites you out.", 'This is why your group chat is dead.', "This is why you're always alone on weekends.", "This is why nobody remembers your name."];

function makeCast(heroGender) {
  const n = 3 + Math.floor(Math.random() * 2), used = new Set();
  return Array.from({ length: n }, (_, i) => {
    const g = i === 0 ? heroGender : pick(['woman', 'man']);
    let skin; do skin = pick(SKINS); while (used.has(skin) && used.size < SKINS.length); used.add(skin);
    const hs = g === 'woman' ? pick(['long', 'long', 'bun', 'braids', 'afro', 'short']) : pick(['short', 'short', 'buzz', 'afro', 'none', 'braids']);
    return { gender: g, skin, hs, hair: pick(HAIRC), cloth: pick(CLOTH), leg: pick(['#2C2A49', '#1d2a44', '#3a3a3a', '#5a4632', '#24324a']) };
  });
}

const SYSTEM = `You write a 30-second stickman roast mini-movie for @getnearapp (Florida). Second person ("you"), roasting the viewer for being
socially awkward, hyped TikTok energy: short punchy sentences, CAPS on emphasis words, "..." for pauses, at most 13 words a line.
It must be a NEW, specific, funny situation that fits the setting (not freezing in front of a crush again): e.g. you wave back at someone
who was waving at the person behind you, you only talk about yourself, you never text first, you leave the group chat on read, you bail
on every plan, you stand in the corner on your phone, you forget names, you overshare, you one-up every story… Make it relatable for the
hero's gender. Never insult women, men or any group, nothing sexual, no manipulation tips. NEAR = the app that shows you the people who
were at the same place as you, so you can say hi later. It is mentioned ONLY in line 7, casually.
The cast (index 0 = "you"): {CAST}. Setting: {SETTING} in {CITY}.
9 lines in this order: 1 the hook, word for word: "{HOOK}" · 2 setting + who's there · 3-6 the awkward story building up (4 lines) ·
7 the NEAR line (someone, or you next time, opens NEAR, sees who was there, says hi) · 8 how it ends · 9 a question that makes people comment.
For each line also give the shot: "cam": "hero" | "wide" | "two" | "1".."4" (a close-up of that cast member) | "phone" (ONLY on line 7: the NEAR
screen), and "acts": what each visible cast member does, {"<index>": {"act": idle|talk|laugh|phone|wave|point|facepalm|crossarms|shrug|dance|hug|walkaway|arrive,
"mood": neutral|happy|laugh|awkward|sad|shock|cringe|smug|angry|confused, "look": hero|away|down}}. Acting must match the line. Someone who walkaway's is gone
until they arrive. Vary shots (no two identical in a row).
Also: "rows": 4 short place names in {CITY} for the NEAR screen (the first is this place), "rowTitle": e.g. "Was at the gym too", "caption": one deadpan line,
"title": 3-5 word name of this story.
Return JSON {"title":"…","lines":[9 strings],"beats":[9 × {"cam":"…","acts":{…}}],"rows":[4],"rowTitle":"…","caption":"…"}`;

const VOICE = { man: 'ash', woman: 'ash' };
const VOICE_STYLE = 'Hype, energetic young Florida creator roasting a friend on TikTok. Loud, punchy, playful, big emphasis on key words, fast pace, real laughter in the voice. NOT monotone.';
async function speak(text, file) {
  const res = await fetch('https://api.openai.com/v1/audio/speech', { method: 'POST', headers: { Authorization: `Bearer ${process.env.OPENAI_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ model: 'gpt-4o-mini-tts', voice: pick(['ash', 'coral', 'ballad', 'sage', 'verse']), input: text, instructions: VOICE_STYLE, response_format: 'mp3' }) });
  if (!res.ok) throw new Error(`TTS ${res.status}: ${(await res.text()).slice(0, 200)}`);
  fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
}
const dur = f => Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString()) || 0;
const esc = s => s.replace(/\\/g, '').replace(/'/g, '’').replace(/:/g, '\\:').replace(/%/g, '\\%');

export async function makeStickGen({ dryRun } = {}) {
  const logF = path.join(ROOT, 'state', 'stickgen.log');
  const log = fs.existsSync(logF) ? fs.readFileSync(logF, 'utf8').trim().split('\n').filter(Boolean).map(l => l.split('\t')) : [];
  const recentSet = log.slice(-8).map(l => l[1]), recentTitles = log.slice(-20).map(l => l[3]).filter(Boolean), recentHooks = log.slice(-3).map(l => l[4]);
  const setting = pick(Object.keys(SETTINGS).filter(s => !recentSet.includes(s)));
  const heroGender = (log[log.length - 1]?.[2] === 'woman') ? 'man' : 'woman';            // alternate who "you" is
  const cast = makeCast(heroGender), city = pick(CITIES), hook = pick(HOOKS.filter(h => !recentHooks.includes(h)));
  const castTxt = cast.map((c, i) => `${i}: ${i === 0 ? 'YOU, ' : ''}${c.gender}`).join('; ');
  const night = ['club', 'party', 'rooftop'].includes(setting) ? true : Math.random() < .2;
  const s = await chatJSON([{ role: 'system', content: SYSTEM.replace('{CAST}', castTxt).replace('{SETTING}', SETTINGS[setting]).replace(/\{CITY\}/g, city).replace('{HOOK}', hook) },
    { role: 'user', content: `Stories already used (write something different): ${recentTitles.join(' | ') || 'none'}` }], 'write');
  if (!Array.isArray(s.lines) || s.lines.length !== 9 || !Array.isArray(s.beats) || s.beats.length !== 9 || !/NEAR/.test(s.lines[6])) throw new Error('bad story: ' + JSON.stringify(s).slice(0, 300));
  s.beats[6].cam = 'phone';
  s.beats.forEach((b, i) => { if (i !== 6 && b.cam === 'phone') b.cam = 'wide'; if (/^\d$/.test(b.cam) && +b.cam >= cast.length) b.cam = 'wide'; });
  const id = `stickgen-${new Date().toISOString().slice(0, 10)}-${Date.now() % 1e5}`;
  const dir = path.join(ROOT, 'out', 'stickgen', id), film = path.join(dir, 'film');
  fs.mkdirSync(dir, { recursive: true });
  fs.cpSync(path.join(ROOT, 'stickman', 'engine'), film, { recursive: true });
  const starts = []; let at = 0.4; const parts = [];
  for (const [i, line] of s.lines.entries()) {
    const mp3 = path.join(dir, `l${i}.mp3`), wav = path.join(dir, `l${i}.wav`);
    await speak(line, mp3);
    await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', mp3, '-af', 'atempo=1.2,aresample=48000,apad=pad_dur=0.12', '-ac', '2', wav]);
    starts.push(+at.toFixed(3)); at += dur(wav); parts.push(wav);
  }
  fs.writeFileSync(path.join(dir, 'parts.txt'), parts.map(p => `file '${p}'`).join('\n'));
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(dir, 'parts.txt'), path.join(film, 'vo.wav')]);
  const TIMES = [0, ...starts.slice(1), +at.toFixed(3), +(at + 0.5).toFixed(3)];
  const spec = { setting, night, cast, beats: s.beats, rows: (s.rows || []).map(r => String(r).slice(0, 28)), rowTitle: String(s.rowTitle || 'Was here too').slice(0, 24), count: 12 + Math.floor(Math.random() * 30) };
  const js = fs.readFileSync(path.join(film, 'film.gen.js'), 'utf8').replace(/\/\*SPEC\*\/\{[^\n]*?\};/, JSON.stringify(spec) + ';').replace(/\/\*TIMES\*\/\[[^\]]*\]/, JSON.stringify(TIMES));
  fs.writeFileSync(path.join(film, 'film.js'), js); for (const f of ['film.gen.js', 'film.orig.js']) fs.rmSync(path.join(film, f), { force: true });
  const silent = path.join(dir, 'film.mp4');
  await run('python3', [path.join(ROOT, 'stickman', 'scripts', 'build.py'), film, '--out', silent, '--crf', '20']);
  const F = path.join(ROOT, 'assets', 'fonts', 'ArchivoBlack-Regular.ttf'); const dt = [];
  s.lines.forEach((line, i) => {
    const t0 = i === 0 ? 0.4 : starts[i], t1 = (starts[i + 1] ?? at) - 0.08, w = line.replace(/"/g, '').split(/\s+/).filter(Boolean);
    for (let j = 0; j < w.length; j += 2) {
      const c = w.slice(j, j + 2).join(' '), a = t0 + (t1 - t0) * j / w.length, b = t0 + (t1 - t0) * Math.min(w.length, j + 2) / w.length;
      const hot = /\b[A-Z]{2,}\b/.test(c), C = c.toUpperCase(), size = C.length <= 11 ? 86 : C.length <= 15 ? 70 : 58;
      dt.push(`drawtext=fontfile=${F}:text='${esc(C)}':fontsize=${size}:fontcolor=${hot ? '0xF0507F' : 'white'}:borderw=9:bordercolor=0x1c1a2b:x=(w-tw)/2:y=1500:enable='between(t,${a.toFixed(2)},${b.toFixed(2)})'`);
    }
  });
  { const words = hook.replace(/\.$/, '').toUpperCase().split(' '), rows = []; for (const w of words) { const r = rows[rows.length - 1]; if (r && (r + ' ' + w).length <= 20) rows[rows.length - 1] = r + ' ' + w; else rows.push(w); }
    rows.slice(0, 3).forEach((r, i) => dt.unshift(`drawtext=fontfile=${F}:text='${esc(r)}':fontsize=64:fontcolor=0x1c1a2b:box=1:boxcolor=white@0.95:boxborderw=16:x=(w-tw)/2:y=${140 + i * 96}`)); }
  const video = path.join(dir, 'reel.mp4');
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', silent, '-filter_complex', `[0:v]${dt.join(',')},setpts=PTS/1.25,fps=30[v];[0:a]atempo=1.25,volume=1.8,alimiter=limit=0.95[a]`, '-map', '[v]', '-map', '[a]',
    '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', video]);
  const caption = formatCaption(`${s.caption || s.lines[0]}\n\nbe honest, is this you? 👇\n\n#florida #relatable #stickman #friends`);
  const post = { id, kind: 'stickgen', video, caption, story: s, spec };
  writeJSON(path.join(dir, 'post.json'), post);
  console.log(`✔ ${video}\n${setting} / ${city} / ${heroGender} / ${s.title}\n${s.lines.map(l => '• ' + l).join('\n')}`);
  fs.mkdirSync(path.join(ROOT, 'state'), { recursive: true });
  fs.appendFileSync(logF, `${new Date().toISOString()}\t${setting}\t${heroGender}\t${s.title || ''}\t${hook}\n`);
  if (dryRun) { console.log('(dry run) not posted'); return post; }
  const { publishReelWithMusic } = await import('./publish.mjs');
  post.posted = await publishReelWithMusic(video, caption, { audioVolume: 14 });
  writeJSON(path.join(dir, 'post.json'), post);
  return post;
}

if (import.meta.url === `file://${process.argv[1]}`) makeStickGen({ dryRun: process.argv.includes('--dry-run') }).catch(e => { console.error(e); process.exit(1); });
