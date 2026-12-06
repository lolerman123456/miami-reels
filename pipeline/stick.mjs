// Stick-figure roast story Reel for @getnearapp (owner, Dec 6): "This is why you get no girls" style hook, a short Miami story with a
// stick figure (src/Stick.tsx), the viewer gets roasted, and NEAR shows up as the quiet fix near the end — so subtle they barely notice.
// node pipeline/stick.mjs [--dry-run] [--topic "angle"]
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { ROOT, run, writeJSON } from './util.mjs';
import { chatJSON } from './llm.mjs';
import { formatCaption } from './caption.mjs';

const FPS = 30;
const HOOKS = ['This is why you get no girls', 'Women don\'t like you because you look like this', 'This is why she left you on read',
  'This is why you go home alone every weekend', 'This is why nobody texts you back', 'You are the reason she said she has a boyfriend',
  'This is why you\'re single in Miami', 'Bro went to Brickell and came back with nothing'];
const BG = ['room', 'club', 'street', 'beach', 'car', 'phone', 'store', 'rooftop'], MOOD = ['neutral', 'nervous', 'shocked', 'sad', 'smug', 'happy'], POSE = ['sit-phone', 'stand', 'walk', 'shrug', 'facepalm', 'stare', 'point', 'dance'];

const SYSTEM = `You write a 25–32 second stick-figure story Reel for @getnearapp, a Miami account. Format (copy this exactly): a stick-figure guy in Miami,
told in second person ("you"), roasting the viewer for a relatable dating fail, scene by scene, with a time stamp per scene like a night log.
Start with the HOOK line word for word (or very close). Then 6–8 short lines, each ONE short spoken sentence (4–11 words), punchy, funny, a little mean
TO THE VIEWER ONLY. Real Miami places (Brickell, Wynwood, South Beach, Las Olas, a rooftop, a Heat game, LIV, a Publix line).
COHERENT (owner, Dec 6: "it must be coherent"): ONE night in order, times only go forward, 2–3 places max, each line happens where the previous one left off unless the line says you moved; the bg MUST match the place (Publix/grocery → store, rooftop bar → rooftop, club/LIV → club, Brickell/Wynwood sidewalk → street, beach → beach, your apartment → room, Uber → car); the pose and mood act out the sentence (freezing = stare + nervous, she smiles = stand + shocked, walking away = walk + sad). The story: you see someone at a place, you make eye contact, you do nothing, the moment is gone — and you roast him for it.
NEAR (the app that shows you the people who were at the same place as you) appears ONCE, late (second-to-last or third-to-last line), as a "phone"
line: a NEAR notification that makes what it does obvious without selling, e.g. {"app":"NEAR","from":"NEAR","text":"2 people from the rooftop tonight are on NEAR 👀"}
while the spoken line roasts you ("And even your phone is trying to help you."). Never "download", never an ad tone. The viewer barely notices it was a plug.
Never mock women, any group, looks/bodies or appearance-based insults beyond goofy ("you wore cargo shorts to LIV"); never sexual; no manipulation tips.
Never say the time out loud (the time is on screen). Each line has: her (true when she is in the scene with you), say (spoken), mood (neutral|nervous|shocked|sad|smug|happy), bg (${BG.join('|')}), pose (${POSE.join('|')}), time ("11:47 PM"), place (≤2 words), others (0–6 background figures),
chunks: the on-screen caption split into 1–3 word groups in order (all words of "say", in order), each with an optional "hi" = ONE word to color lime.
A "phone" line also has phone: {"app":"Messages"|"NEAR","from":"…","text":"≤12 words","time":"11:52"}.
End line: a punchline roast + the question that makes people comment ("be honest, how many times has this been you?").
Return JSON {"hook":"…","lines":[{"say","bg","pose","time","place","others","chunks":[{"text","hi"}],"phone"?}],"caption":"one line, deadpan"}`;

async function speak(text, file) {
  const res = await fetch('https://api.openai.com/v1/audio/speech', { method: 'POST',
    headers: { Authorization: `Bearer ${process.env.OPENAI_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ model: 'gpt-4o-mini-tts', voice: 'ash', input: text, response_format: 'wav',
      instructions: 'Deadpan, slightly mocking storyteller roasting his friend, like a viral TikTok story narrator. Fast and punchy, clear pauses between sentences.' }) });
  if (!res.ok) throw new Error(`TTS ${res.status}: ${(await res.text()).slice(0, 200)}`);
  fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
}
const probe = f => Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString()) || 0;

export async function makeStick({ topic, dryRun } = {}) {
  const hook = HOOKS[Math.floor(Math.random() * HOOKS.length)];
  const s = await chatJSON([{ role: 'system', content: SYSTEM }, { role: 'user', content: `HOOK: ${hook}\n${topic ? `Angle: ${topic}\n` : ''}Today: ${new Date().toDateString()}` }], 'write');
  if (!Array.isArray(s.lines) || s.lines.length < 6) throw new Error('script too short');
  if (!s.lines.some(l => /NEAR/.test(JSON.stringify(l)))) throw new Error('script forgot NEAR');
  const id = `stick-${new Date().toISOString().slice(0, 10)}-${Date.now() % 1e5}`;
  const dir = path.join(ROOT, 'out', 'stick', id); fs.mkdirSync(dir, { recursive: true });
  const lines = [{ say: s.hook || hook, bg: 'room', pose: 'sit-phone', time: s.lines[0]?.time || '11:42 PM', place: s.lines[0]?.place || 'Brickell', others: 0,
    chunks: (s.hook || hook).toUpperCase().split(' ').reduce((a, w, i) => { if (i % 3 === 0) a.push({ text: w }); else a[a.length - 1].text += ' ' + w; return a; }, []) }, ...s.lines];
  const parts = []; let at = 0; const out = [];
  for (const [i, l] of lines.entries()) {
    const wav = path.join(dir, `l${i}.wav`); await speak(l.say, wav); parts.push(wav);
    const secs = probe(wav) + 0.15, dur = Math.round(secs * FPS);
    const words = l.chunks?.length ? l.chunks : [{ text: l.say }];
    const n = words.reduce((k, c) => k + c.text.split(' ').length, 0); let w = 0;
    out.push({ start: at, dur, bg: BG.includes(l.bg) ? l.bg : 'room', pose: POSE.includes(l.pose) ? l.pose : 'stand', mood: MOOD.includes(l.mood) ? l.mood : 'neutral', hud: { time: (l.time || '').replace(/\s*([AP]M)/i, ' $1').toUpperCase(), place: l.place || 'Miami' },
      others: Math.min(6, Number(l.others) || 0), her: !!l.her && l.bg !== 'phone', phone: l.bg === 'phone' ? l.phone : undefined,
      chunks: words.map(c => { const st = Math.round((w / n) * dur * 0.92); w += c.text.split(' ').length; return { start: st, text: c.text, hi: c.hi || undefined }; }) });
    at += dur;
  }
  // one narration track, 0.15 s of air after each line
  await run('ffmpeg', ['-y', '-loglevel', 'error', ...parts.flatMap(p => ['-i', p]), '-filter_complex',
    parts.map((_, i) => `[${i}:a]apad=pad_dur=0.15,aresample=44100[a${i}]`).join(';') + ';' + parts.map((_, i) => `[a${i}]`).join('') + `concat=n=${parts.length}:v=0:a=1,loudnorm=I=-12[o]`,
    '-map', '[o]', path.join(dir, 'narration.wav')]);
  fs.cpSync(path.join(ROOT, 'assets', 'fonts'), path.join(dir, 'fonts'), { recursive: true });
  const props = { durationInFrames: at + 15, lines: out, narration: 'narration.wav' };
  writeJSON(path.join(dir, 'props.json'), props);
  const video = path.join(dir, 'reel.mp4');
  await run('npx', ['remotion', 'render', 'src/index.ts', 'Stick', video, `--props=${path.join(dir, 'props.json')}`, `--public-dir=${dir}`, '--codec=h264', '--crf=20', '--audio-bitrate=192k']);
  // owner, Dec 6: "speed it up more" — 1.2x like the map Reels
  const fast = path.join(dir, 'fast.mp4');
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', video, '-filter_complex', '[0:v]setpts=PTS/1.2,fps=30[v];[0:a]atempo=1.2[a]', '-map', '[v]', '-map', '[a]',
    '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', fast]);
  fs.renameSync(fast, video);
  const caption = formatCaption(`${s.caption || s.hook}\n\nbe honest, how many times has this been you? 👇\n\n#miami #miamilife #datinginmiami #brickell`);
  const post = { id, kind: 'stick', video, caption, script: s };
  writeJSON(path.join(dir, 'post.json'), post);
  console.log(`✔ ${video}\n\n${lines.map(l => '• ' + l.say).join('\n')}\n\n${caption}`);
  if (dryRun) { console.log('(dry run) not posted'); return post; }
  const { publishReelWithMusic } = await import('./publish.mjs');
  post.posted = await publishReelWithMusic(video, caption, { audioVolume: 25 });
  writeJSON(path.join(dir, 'post.json'), post);
  return post;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const a = process.argv.slice(2);
  makeStick({ dryRun: a.includes('--dry-run'), topic: a.includes('--topic') ? a[a.indexOf('--topic') + 1] : '' }).catch(e => { console.error(e); process.exit(1); });
}
