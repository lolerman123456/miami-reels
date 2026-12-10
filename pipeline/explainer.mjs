// Documentary infographic Reels (src/Doc.tsx). Was: Explainer / listicle Reels (owner, Dec 8: "not just stickman — map reels, stickman, explainers, infographics…", NEAR in every
// @getnearapp video, TruLoader in every TruLoader video). Script = explainers/<id>.json; voice per scene (OpenAI for @getnearapp,
// free Kokoro for TruLoader); src/Explainer.tsx (Remotion + three.js) draws it.
// node pipeline/explainer.mjs explainers/<id>.json [--publish]
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { ROOT, run, writeJSON } from './util.mjs';

const dur = f => Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString()) || 0;
const BRANDS = {
  near: { handle: '@getnearapp', colors: { bg1: '#0B0820', bg2: '#3B1E6B', accent: '#2DB2AE', hot: '#F0507F', text: '#FFFFFF' } },
  truloader: { handle: 'truloader.com', colors: { bg1: '#05080F', bg2: '#0B2A5C', accent: '#FDC902', hot: '#0066FF', text: '#FFFFFF' } },
};

async function openaiVoice(text, file, style) {
  const res = await fetch('https://api.openai.com/v1/audio/speech', { method: 'POST', headers: { Authorization: `Bearer ${process.env.OPENAI_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ model: 'gpt-4o-mini-tts', voice: 'ash', input: text, instructions: style, response_format: 'mp3' }) });
  if (!res.ok) throw new Error(`TTS ${res.status}: ${(await res.text()).slice(0, 200)}`);
  fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
}

export async function makeExplainer(file, { publish = false } = {}) {
  const sc = JSON.parse(fs.readFileSync(path.resolve(ROOT, file), 'utf8'));
  const brand = BRANDS[sc.brand]; if (!brand) throw new Error('brand must be near or truloader');
  const id = `explainer-${sc.id}`, dir = path.join(ROOT, 'out', 'explainer', id);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  if (sc.format === 'studio') return (await import('./studio.mjs')).makeStudio(sc, dir, { publish }); // owner, Dec 10: Zack D / Vox styles
  for (const [a, b] of [['fonts/ArchivoBlack-Regular.ttf', 'ArchivoBlack.ttf'], ['fonts/Playfair-800.woff2', 'Playfair-800.woff2'], ['fonts/Playfair-800i.woff2', 'Playfair-800i.woff2'], ['fonts/InterVariable.woff2', 'InterVariable.woff2'], ['sfx/whoosh.wav', 'whoosh.wav'], ['sfx/count.wav', 'count.wav'], ['sfx/key.wav', 'click.wav'], ['sfx/pop.wav', 'pop.wav'], ['sfx/tick.wav', 'tick.wav'], ['sfx/swoosh.wav', 'swoosh.wav']]) fs.copyFileSync(path.join(ROOT, 'assets', a), path.join(dir, b));
  const speed = sc.speed || 1.15;
  if (sc.brand === 'truloader') { // free voice for TruLoader (no OpenAI)
    process.env.KOKORO_VOICE ||= 'am_michael'; process.env.KOKORO_SPEED ||= '1.2';
    const { makeNarration } = await import('./voice.mjs');
    await makeNarration({ voice: { provider: 'kokoro' }, scenes: sc.scenes.map(s => ({ text: s.say })) }, dir);
  }
  for (const [i, s] of sc.scenes.entries()) {
    const raw = sc.brand === 'truloader' ? path.join(dir, 'voice', `${i}.wav`) : path.join(dir, `raw${i}.mp3`);
    if (sc.brand !== 'truloader') await openaiVoice(s.say, raw, sc.voiceStyle || 'Viral TikTok explainer: confident, punchy, fast, playful, big emphasis on key words. NOT monotone.');
    const out = path.join(dir, `s${i}.mp3`);
    await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', raw, '-af', `atempo=${speed},loudnorm=I=-14:TP=-1.5,apad=pad_dur=0.15`, '-ar', '48000', out]);
    s.voice = `s${i}.mp3`; s.frames = Math.ceil(dur(out) * 30) + (sc.hold ?? 4);
  }
  // owner, Dec 9: short stickman scenes inside the infographic (stickman/engine/film.gen.js), silent, as long as the scene
  for (const [i, s] of sc.scenes.entries()) if (s.kind === 'stick' && s.stick) await stickClip(s, i, dir, sc.brand);
  const doc = sc.format === 'doc';
  const scenes = doc ? sc.scenes : sc.scenes.map(({ say, ...rest }) => rest);
  const props = doc ? { durationInFrames: scenes.reduce((a, s) => a + s.frames, 0), brand: sc.brand, accent: sc.accent || brand.colors.hot, accent2: brand.colors.accent, handle: brand.handle, scenes } : { durationInFrames: scenes.reduce((a, s) => a + s.frames, 0), brand: sc.brand, kicker: sc.kicker || '', handle: brand.handle,
    total: scenes.filter(s => s.num).length, colors: { ...brand.colors, ...(sc.colors || {}) }, scenes, meter: sc.meter };
  writeJSON(path.join(dir, 'props.json'), props);
  const video = path.join(dir, 'reel.mp4');
  await run('npx', ['remotion', 'render', 'src/index.ts', doc ? 'Doc' : 'Explainer', video, `--props=${path.join(dir, 'props.json')}`, `--public-dir=${dir}`, '--codec=h264', '--crf=20', '--audio-bitrate=192k', '--gl=swangle', '--concurrency=4']);
  console.log(`✔ ${video} (${(props.durationInFrames / 30).toFixed(1)} s)`);
  const post = { id, video, caption: sc.caption, brand: sc.brand };
  writeJSON(path.join(dir, 'post.json'), post);
  if (!publish) return post;
  if (sc.brand === 'near') {
    const { publishReelWithMusic } = await import('./publish.mjs'); const { formatCaption } = await import('./caption.mjs');
    post.posted = await publishReelWithMusic(video, formatCaption(sc.caption), { audioVolume: 14 });
  }
  writeJSON(path.join(dir, 'post.json'), post);
  return post;
}

if (import.meta.url === `file://${process.argv[1]}`) makeExplainer(process.argv[2], { publish: process.argv.includes('--publish') }).catch(e => { console.error(e); process.exit(1); });

async function stickClip(s, i, dir, brand) {
  const film = path.join(dir, `stick${i}`); fs.cpSync(path.join(ROOT, 'stickman', 'engine'), film, { recursive: true });
  const SK = ['#F6E0C6', '#E2B48A', '#C99068', '#A86F48', '#8A5A3B', '#6B4229', '#4A2E1E'], CL = ['#FF6B5E', '#F6B73C', '#2DB2AE', '#3A5C9A', '#4E9A3F', '#E4893C', '#2F6FDB', '#7A56A0'];
  const pk = a => a[Math.floor(Math.random() * a.length)];
  const cast = (s.stick.cast || ['man']).map(g => ({ gender: g, skin: pk(SK), hs: g === 'woman' ? pk(['long', 'bun', 'braids', 'afro']) : pk(['short', 'buzz', 'none', 'afro']), hair: pk(['#141010', '#2a1a14', '#4a2e1c']), cloth: pk(CL), leg: pk(['#2C2A49', '#24324a', '#3a3a3a']) }));
  const beats = s.stick.beats.slice(0, 9); while (beats.length < 9) beats.push(beats[beats.length - 1]);
  const d = s.frames / 30, n = s.stick.beats.length, TIMES = [];
  const real = d - (9 - n) / 30; for (let k = 0; k < 9; k++) TIMES.push(+(k < n ? (k * real) / n : d - (9 - k) / 30).toFixed(3));
  TIMES.push(+d.toFixed(3), +(d + 0.02).toFixed(3));
  const spec = { brand: brand === 'truloader' ? 'truloader' : 'near', setting: s.stick.setting, night: !!s.stick.night, cast, beats, rows: [] };
  fs.writeFileSync(path.join(film, 'film.js'), fs.readFileSync(path.join(film, 'film.gen.js'), 'utf8').replace(/\/\*SPEC\*\/\{[^\n]*?\};/, JSON.stringify(spec) + ';').replace(/\/\*TIMES\*\/\[[^\]]*\]/, JSON.stringify(TIMES)).replace('fadeIn:.25,fadeOut:.5', 'fadeIn:0,fadeOut:0'));
  for (const f of ['film.gen.js', 'film.orig.js']) fs.rmSync(path.join(film, f), { force: true });
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', String(d + 0.1), path.join(film, 'vo.wav')]);
  await run('python3', [path.join(ROOT, 'stickman', 'scripts', 'build.py'), film, '--out', 'clip.mp4', '--crf', '20']);
  fs.copyFileSync(path.join(film, 'clip.mp4'), path.join(dir, `stick${i}.mp4`)); s.clip = `stick${i}.mp4`;
}
