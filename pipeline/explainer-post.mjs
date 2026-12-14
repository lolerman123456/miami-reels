// Post an already-rendered explainer/Doc Reel from the `videos` release (no re-render), owner Dec 9: "post it".
// node pipeline/explainer-post.mjs <script.json> [song]
import fs from 'node:fs';
import path from 'node:path';
import { ROOT } from './util.mjs';
const [script, song] = process.argv.slice(2);
const sc = JSON.parse(fs.readFileSync(path.resolve(ROOT, script), 'utf8'));
const name = `explainer-${sc.id}.mp4`, url = `https://github.com/lolerman123456/miami-reels/releases/download/videos/${name}`, file = `/tmp/${name}`;
const r = await fetch(url); if (!r.ok) throw new Error(`download ${r.status}`); fs.writeFileSync(file, Buffer.from(await r.arrayBuffer()));
const { publishReelWithMusic } = await import('./publish.mjs');
const { formatCaption } = await import('./caption.mjs');
const log = (l) => fs.appendFileSync(path.join(ROOT, 'posted.log'), `${new Date().toISOString()}\t${l}\n`);
if (sc.brand === 'near') {
  const ig = await publishReelWithMusic(file, formatCaption(sc.caption), { audioVolume: 14, videoUrl: url, song: song || null });
  console.log('✔ @getnearapp', ig); log(`explainer:${sc.id}\t${ig?.permalink || ig?.url || JSON.stringify(ig).slice(0, 120)}`);
} else {
  const { postPageReel } = await import('./truloader.mjs');
  if (!process.env.SKIP_FB) { const fb = await postPageReel(file, sc.caption); console.log('✔ Facebook', fb.url); log(`truloader:explainer-${sc.id}\t${fb.url}`); }
  try { // Dec 14: no allowed song for @truloader must not fail the run after Facebook already posted
  const ig = await publishReelWithMusic(file, sc.caption, { igUsername: 'truloader', videoUrl: url, token: process.env.TRULOADER_FB_TOKEN, audioVolume: 12, song: song || null });
  console.log('✔ @truloader', ig); log(`truloader-ig:explainer-${sc.id}\t${ig?.permalink || ig?.url || ''}`); } catch (e) { console.log(`⚠ @truloader Instagram skipped: ${e.message}`); }
}
