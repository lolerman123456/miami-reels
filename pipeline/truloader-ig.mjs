// Post one already-rendered TruLoader Reel (from the `videos` release) to Instagram @truloader only.
// Dec 4: @truloader is linked to a Page ("Ggg") that Jacobo's Facebook token sees → post with a trending song
// (song at 50%, our beat/voice at 100%); if that fails, post it without music through the Instagram-Login token.
// Usage: node pipeline/truloader-ig.mjs <release-file-name> "<caption>"
import fs from 'node:fs';
import { publishReel, publishReelWithMusic } from './publish.mjs';
const [name, caption] = process.argv.slice(2);
const url = `https://github.com/lolerman123456/miami-reels/releases/download/videos/${name}`;
const file = `/tmp/${name}`;
const r = await fetch(url); if (!r.ok) throw new Error(`download ${r.status}`);
fs.writeFileSync(file, Buffer.from(await r.arrayBuffer()));
const fbToken = process.env.TRULOADER_FB_TOKEN || process.env.FB_ACCESS_TOKEN;
if (fbToken) {
  try {
    const ig = await publishReelWithMusic(file, caption, { igUsername: 'truloader', videoUrl: url, token: fbToken, audioVolume: 12 }) // owner, Dec 8: a faint trending sound under the voice;
    console.log('✔ Instagram (music)', ig);
    process.exit(0);
  } catch (e) { console.log('▶ music post failed, posting without music:', e.message.slice(0, 300)); }
}
if (!process.env.TRULOADER_IG_TOKEN) throw new Error('no Instagram token');
process.env.INSTAGRAM_ACCESS_TOKEN = process.env.TRULOADER_IG_TOKEN;
process.env.INSTAGRAM_USER_ID = 'me';
const ig = await publishReel(file, caption, { videoUrl: url });
console.log('✔ Instagram', ig);
