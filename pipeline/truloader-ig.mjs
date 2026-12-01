// Post one already-rendered TruLoader Reel (from the `videos` release) to Instagram @truloader only.
// Usage: node pipeline/truloader-ig.mjs <release-file-name> "<caption>"
import fs from 'node:fs';
import { publishReel } from './publish.mjs';
const [name, caption] = process.argv.slice(2);
const url = `https://github.com/lolerman123456/miami-reels/releases/download/videos/${name}`;
const file = `/tmp/${name}`;
const r = await fetch(url); if (!r.ok) throw new Error(`download ${r.status}`);
fs.writeFileSync(file, Buffer.from(await r.arrayBuffer()));
process.env.INSTAGRAM_ACCESS_TOKEN = process.env.TRULOADER_IG_TOKEN;
process.env.INSTAGRAM_USER_ID = 'me';
const ig = await publishReel(file, caption, { resumable: true });
console.log('✔ Instagram', ig);
