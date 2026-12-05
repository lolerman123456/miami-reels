// TruLoader viral clip Reel (owner, Dec 5: "find videos online and crop them and repost and put something of ours over it").
// A viral trucking YouTube Short of the week → vertical 1080x1920, our hook bar on top, TruLoader logo + creator credit.
// No OpenAI (the credits are for @getnearapp only): the hook comes from the video's own title.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { ROOT, run } from './util.mjs';
import { searchShorts, download } from './clip.mjs';

export const TRUCK_QUERIES = ['trucker', 'truck driver', 'semi truck', '18 wheeler', 'trucking', 'truck stop', 'jackknife semi', 'semi truck backing',
  'trucker road rage', 'truck dashcam', 'owner operator', 'flatbed load', 'semi truck snow', 'truck driver life', 'oversize load'];
const SEEN = path.join(ROOT, 'state', 'truck-clips-seen.txt');
const BAD = /kid|child|crash victim|dies|died|dead|killed|fatal|funeral|gore|blood|nsfw|#?ad\b|sponsored|tutorial|asmr|toy|lego|rc truck|roblox|minecraft|beamng|ets2|euro truck sim|game/i;
const FONT = path.join(ROOT, 'assets', 'fonts', 'ArchivoBlack-Regular.ttf');

const esc = s => s.replace(/\\/g, '\\\\').replace(/:/g, '\\:').replace(/'/g, '’').replace(/%/g, '\\%');
function hookFrom(title) {
  let t = title.replace(/#\S+/g, '').replace(/[^\p{L}\p{N}\s$!?.,'’&-]/gu, '').replace(/\s+/g, ' ').trim();
  const words = t.split(' ');
  if (words.length > 8) t = words.slice(0, 8).join(' ') + '…';
  return t.toUpperCase() || 'TRUCKERS WILL FEEL THIS';
}
// split the hook in two lines of similar length so each stays big
function twoLines(h) {
  const w = h.split(' '); if (w.length < 4) return [h, ''];
  const mid = Math.ceil(w.length / 2); return [w.slice(0, mid).join(' '), w.slice(mid).join(' ')];
}

export async function makeTruckClip(dir, { url } = {}) {
  const seen = new Set(fs.existsSync(SEEN) ? fs.readFileSync(SEEN, 'utf8').split('\n').map(l => l.trim()).filter(Boolean) : []);
  let cands = url ? [{ url, id: /(?:shorts\/|v=)([\w-]{11})/.exec(url)?.[1] || 'manual', title: '', agency: 'YouTube', views: 0 }]
    : (await searchShorts({ queries: TRUCK_QUERIES })).filter(v => !seen.has(v.id) && !BAD.test(v.title) && v.views >= 20000);
  console.log(`  ${cands.length} trucking Shorts this week`);
  for (const v of cands.slice(0, 6)) {
    const raw = path.join(dir, `raw-${v.id}.mp4`);
    try {
      if (!v.title || v.agency === 'YouTube') { // fill title/creator from the video itself
        try { const m = JSON.parse(execFileSync('yt-dlp', ['-J', '--no-warnings', v.url], { maxBuffer: 64e6 }).toString()); v.title ||= m.title || ''; v.agency = m.uploader || m.channel || v.agency; if (m.duration && m.duration > 180) { console.log(`  skip ${v.id}: ${m.duration}s`); continue; } } catch {}
      }
      console.log(`▶ ${v.title} — ${v.agency} (${v.views.toLocaleString()} views)`);
      await download(v.url, raw);
      const dur = Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', raw]).toString()) || 0;
      if (dur < 7) { console.log(`  skip: only ${dur}s`); fs.appendFileSync(SEEN, v.id + '\n'); continue; }
      const len = Math.min(dur, 45);
      const [l1, l2] = twoLines(hookFrom(v.title));
      const logo = path.join(dir, 'logo-white.png');
      const out = path.join(dir, 'reel.mp4');
      const credit = esc(`Video: ${v.agency}`);
      const dt = (txt, y, size, color = 'white') => `drawtext=fontfile=${FONT}:text='${esc(txt)}':fontsize=${size}:fontcolor=${color}:x=(w-text_w)/2:y=${y}:borderw=0`;
      // fill 1080x1920: video scaled to width and centered over a blurred copy (no black bars, nothing cropped out)
      const vf = [
        `[0:v]split[a][b]`,
        `[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg]`,
        `[b]scale=1080:-2:force_original_aspect_ratio=decrease,scale='min(1080,iw)':-2[fg]`,
        `[bg][fg]overlay=(W-w)/2:(H-h)/2[v0]`,
        `[v0]drawbox=x=40:y=150:w=1000:h=${l2 ? 250 : 150}:color=0x1769FF@0.95:t=fill,${dt(l1, 175, 64)}${l2 ? ',' + dt(l2, 265, 64) : ''},drawbox=x=0:y=1690:w=1080:h=230:color=black@0.55:t=fill,drawtext=fontfile=${FONT}:text='${credit}':fontsize=34:fontcolor=white@0.9:x=(w-text_w)/2:y=1840[v1]`,
        `[1:v]scale=360:-1[lg]`, `[v1][lg]overlay=(W-w)/2:1715[v]`,
      ].join(';');
      await run('ffmpeg', ['-y', '-loglevel', 'error', '-t', String(len), '-i', raw, '-i', logo, '-filter_complex', vf, '-map', '[v]', '-map', '0:a?',
        '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out]);
      fs.appendFileSync(SEEN, v.id + '\n');
      const hook = [l1, l2].filter(Boolean).join(' ');
      const caption = `${hook.charAt(0) + hook.slice(1).toLowerCase()} 😳\n\n🎥 Credit: ${v.agency} (YouTube)\n\nEvery load board in one feed, with a broker check on every load. Try TruLoader free for 3 days: truloader.com\n\n#trucking #truckdriver #truckerlife #semitruck`;
      return { id: `clip-${v.id}`, out, caption, source: v.url };
    } catch (e) { // a download blocked by YouTube (expired cookies) is not the video's fault: don't burn it
      console.log(`  ✖ ${v.id}: ${String(e.message).split('\n')[0]}`);
      if (/download|yt-dlp/i.test(String(e.message))) { console.log('  YouTube blocked the download — the YOUTUBE_COOKIES secret probably needs fresh cookies'); break; }
      fs.appendFileSync(SEEN, v.id + '\n'); }
    finally { fs.rmSync(raw, { force: true }); }
  }
  return null;
}
