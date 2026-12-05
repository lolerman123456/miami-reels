// "Top 5 upcoming in South Florida" Reel with REAL footage (owner, Dec 5: the carousels were trash; "videos of the top places this
// month… Art Basel, and then a skyline view or drone shot from the internet, actual clips not the map").
// 1. pick 5 upcoming events/places (mini LLM, from event articles + headlines) with a footage search for each
// 2. download a short piece of a YouTube video for each (drone / crowd / venue footage), crop vertical
// 3. voice each line (OpenAI ash), overlay "#5 ART BASEL · DEC 3–7 · MIAMI BEACH", hook on top of the first clip
// 4. post as a Reel with a trending song (publishReelWithMusic), caption via formatCaption
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { ROOT, run, writeJSON } from './util.mjs';
import { chatJSON } from './llm.mjs';
import { fetchArticles, fetchNews } from './news.mjs';
import { ytdlpArgs } from './clip.mjs';
import { formatCaption } from './caption.mjs';

const FONT = path.join(ROOT, 'assets', 'fonts', 'ArchivoBlack-Regular.ttf');
const esc = s => String(s).replace(/\\/g, '\\\\').replace(/:/g, '\\:').replace(/'/g, '’').replace(/%/g, '\\%').replace(/[^\x20-\x7E’–—·]/g, '');
const probe = f => Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString()) || 0;

async function speak(text, file) {
  const res = await fetch('https://api.openai.com/v1/audio/speech', { method: 'POST',
    headers: { Authorization: `Bearer ${process.env.OPENAI_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ model: 'gpt-4o-mini-tts', voice: 'ash', input: text, response_format: 'mp3',
      instructions: 'Hyped young Miami guy telling friends where to go this month. Fast, punchy, excited, clear.' }) });
  if (!res.ok) throw new Error(`TTS ${res.status}: ${(await res.text()).slice(0, 200)}`);
  fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
}

// footage: best match among the first YouTube results, a few seconds from the middle (drone/skyline shots are mid-video)
async function footage(query, out, secs) {
  const list = JSON.parse(execFileSync('yt-dlp', [...ytdlpArgs(), '--flat-playlist', '-J', `ytsearch8:${query}`], { maxBuffer: 64e6 }).toString()).entries || [];
  const ok = list.filter(v => v.id && v.duration && v.duration >= 20 && v.duration <= 1800 && !/reaction|podcast|interview|news|vlog|review|tiktok compilation/i.test(v.title || ''));
  for (const v of ok.slice(0, 3)) {
    const start = Math.max(5, Math.floor(v.duration * 0.3)), raw = out.replace(/\.mp4$/, '-raw.mp4');
    try {
      await run('yt-dlp', [...ytdlpArgs(), '--remote-components', 'ejs:github', '-f', 'bv*[height<=1080][ext=mp4]/bv*[height<=1080]/b', '--merge-output-format', 'mp4',
        '--download-sections', `*${start}-${start + Math.ceil(secs) + 2}`, '-o', raw, `https://www.youtube.com/watch?v=${v.id}`]);
      return { raw, title: v.title, channel: v.channel || v.uploader || 'YouTube' };
    } catch (e) { console.log(`  (footage ${v.id}: ${String(e.message).split('\n')[0]})`); fs.rmSync(raw, { force: true }); }
  }
  return null;
}

export async function makeTop5({ topic, dryRun } = {}) {
  const today = new Date();
  const arts = await fetchArticles('events', { days: 21, max: 12, chars: 1500 }).catch(() => []);
  const news = await fetchNews('local', { hours: 120, max: 60 }).catch(() => []);
  const plan = await chatJSON([{ role: 'system', content: 'You plan a 30-second Instagram Reel for @getnearapp, a South Florida social account: "top 5 places/events to go this month". ' +
    'STRICTLY SOCIAL: big events, festivals, parties, clubs, concerts, art fairs, pop-ups, rooftops, new hot spots — things people go to. Every event must be on or after today (ongoing is fine). Use only what the sources say for dates/venues. ' +
    'Ranked #5 → #1 (#1 = biggest). Hook: ≤7 words, shocking/curiosity, all caps, e.g. "MIAMI IS ABOUT TO GO CRAZY THIS MONTH", "DON\'T MISS THESE 5 IN SOUTH FLORIDA". ' +
    'For each item: name (≤3 words, caps), when (short, e.g. "DEC 3–7"), where (city or venue, ≤3 words), say (one spoken sentence, ≤14 words, hype, no filler), ' +
    'footage (a YouTube search that finds REAL footage of that event or place: drone, crowd, venue, aftermovie — e.g. "Art Basel Miami Beach 2025 drone", "Club Space Miami aftermovie"). ' +
    'Return JSON {"hook":"…","hookSay":"spoken hook","items":[{"name","when","where","say","footage"}],"caption":"one punchy line","outroSay":"short: send this to who you are taking"}' },
    { role: 'user', content: `Today: ${today.toDateString()}\n${topic ? `Owner's angle: ${topic}\n` : ''}\nEVENT ARTICLES:\n${arts.map(a => `- ${a.source} (${new Date(a.date).toDateString()}): ${a.title}\n${a.body}`).join('\n')}\n\nHEADLINES:\n${news.map(n => `- ${n.title}`).join('\n')}` }], 'mini');
  if ((plan.items || []).length < 5) throw new Error('planner returned fewer than 5 items');
  console.log(`▶ ${plan.hook}\n${plan.items.map((x, i) => `  #${5 - i} ${x.name} — ${x.when} — ${x.where} [${x.footage}]`).join('\n')}`);

  const id = `top5-${today.toISOString().slice(0, 10)}-${Date.now() % 1e5}`;
  const dir = path.join(ROOT, 'out', 'top5', id); fs.mkdirSync(dir, { recursive: true });
  const segs = [], credits = [];
  const lines = [{ say: plan.hookSay || plan.hook, hook: plan.hook, item: plan.items[0], rank: null }, ...plan.items.slice(0, 5).map((x, i) => ({ say: x.say, item: x, rank: 5 - i }))];
  for (const [i, l] of lines.entries()) {
    const voice = path.join(dir, `v${i}.mp3`); await speak(l.say, voice);
    const dur = Math.max(2.2, probe(voice) + 0.25);
    const f = await footage(l.item.footage, path.join(dir, `f${i}.mp4`), dur);
    if (!f) throw new Error(`no footage for ${l.item.name}`);
    if (l.rank) credits.push(f.channel);
    const top = l.rank ? `#${l.rank} ${l.item.name}` : '';
    const sub = l.rank ? `${l.item.when} · ${l.item.where}` : '';
    const [h1, h2] = (() => { if (l.rank) return ['', '']; const w = l.hook.split(' '); const m = Math.ceil(w.length / 2); return [w.slice(0, m).join(' '), w.slice(m).join(' ')]; })();
    const dt = (t, y, size, color = 'white', box = '') => `drawtext=fontfile=${FONT}:text='${esc(t)}':fontsize=${size}:fontcolor=${color}:x=(w-text_w)/2:y=${y}${box}`;
    const over = l.rank
      ? `${dt(top, 1260, 92, 'white', ':box=1:boxcolor=0x1769FF@0.95:boxborderw=26')},${dt(sub, 1420, 52, 'white', ':borderw=4:bordercolor=black@0.7')}`
      : `${dt(h1, 700, 96, 'white', ':box=1:boxcolor=0x1769FF@0.95:boxborderw=24')},${dt(h2, 860, 96, 'white', ':box=1:boxcolor=0x1769FF@0.95:boxborderw=24')}`;
    const seg = path.join(dir, `s${i}.mp4`);
    // punch-in zoom like the map Reels; voice on top
    await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', f.raw, '-i', voice, '-filter_complex',
      `[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,zoompan=z='min(1.12,1+0.004*on)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,${over},drawtext=fontfile=${FONT}:text='@getnearapp':fontsize=34:fontcolor=white@0.85:x=(w-text_w)/2:y=1800[v];[1:a]apad,atrim=0:${dur},aresample=44100[a]`,
      '-map', '[v]', '-map', '[a]', '-t', String(dur), '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '44100', '-ac', '2', seg]);
    fs.rmSync(f.raw, { force: true });
    segs.push(seg);
  }
  const list = path.join(dir, 'list.txt'); fs.writeFileSync(list, segs.map(s => `file '${s}'`).join('\n'));
  const out = path.join(dir, 'reel.mp4');
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out]);
  const caption = formatCaption(`${plan.caption}\n\n${plan.items.slice(0, 5).map((x, i) => `#${5 - i} ${x.name} — ${x.when}, ${x.where}`).join('\n')}\n\n${plan.outroSay || 'Send this to who you\'re taking 👀'}\n\n🎥 Footage: ${[...new Set(credits)].join(', ')} (YouTube)\n\n#miami #southflorida #miamievents #thingstodoinmiami`);
  const post = { id, kind: 'top5', video: out, caption, plan };
  writeJSON(path.join(dir, 'post.json'), post);
  console.log(`✔ ${out}\n\n${caption}`);
  if (dryRun) { console.log('(dry run) not posted'); return post; }
  const { publishReelWithMusic } = await import('./publish.mjs');
  const res = await publishReelWithMusic(out, caption, { audioVolume: 30 });
  post.posted = res; writeJSON(path.join(dir, 'post.json'), post);
  return post;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const a = process.argv.slice(2);
  makeTop5({ dryRun: a.includes('--dry-run'), topic: a.includes('--topic') ? a[a.indexOf('--topic') + 1] : '' })
    .catch(e => { console.error(e); process.exit(1); }).finally(() => fs.rmSync(path.join(ROOT, '.yt-cookies.txt'), { force: true }));
}
