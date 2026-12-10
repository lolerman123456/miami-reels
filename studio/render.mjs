// Frame-exact renderer for the studio pages (studio/zack.html = Zack D style 3D story, studio/vox.html = Vox map
// infographic). Serves the repo over local HTTP (WebGL textures must not come from file://), sets window.SPEC, then for
// every frame calls window.draw(t) and pipes a JPEG of the page into ffmpeg. Owner, Dec 10: free tools only.
//   node studio/render.mjs <page.html> <spec.json> <out.mp4> [--audio mix.wav] [--frames 0,45,90 --sheet out.jpg]
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
let chromium = null, puppeteer = null; // playwright here (cloud sessions), puppeteer on GitHub runners (in package.json)
try { ({ chromium } = require('playwright')); } catch { puppeteer = (await import('puppeteer')).default; }

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const MIME = { '.html': 'text/html', '.js': 'application/javascript', '.mjs': 'application/javascript', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.json': 'application/json', '.ttf': 'font/ttf', '.woff2': 'font/woff2' };

export async function renderPage(page, specFile, out, { audio = null, frames = null, sheet = null, fps = 30 } = {}) {
  const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
  const specDir = path.dirname(path.resolve(specFile));
  const srv = http.createServer((req, res) => {
    const u = decodeURIComponent((req.url || '/').split('?')[0]);
    const fp = u.startsWith('/@spec/') ? path.join(specDir, u.slice(7)) : path.join(ROOT, u);
    if (fs.existsSync(fp) && fs.statSync(fp).isFile()) { res.writeHead(200, { 'Content-Type': MIME[path.extname(fp).toLowerCase()] || 'application/octet-stream' }); fs.createReadStream(fp).pipe(res); }
    else { res.writeHead(404); res.end(); }
  });
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const port = srv.address().port;
  const args = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'];
  let browser = null;
  if (chromium) try { browser = await chromium.launch({ args }); } catch (e) { console.log('playwright browser missing, using puppeteer'); chromium = null; }
  if (!browser) { puppeteer ||= (await import('puppeteer')).default; browser = await puppeteer.launch({ headless: true, args }); }
  const pg = chromium ? await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 }) : await browser.newPage();
  if (!chromium) await pg.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  pg.on('console', m => { if (m.type() === 'error') console.log('page:', m.text()); });
  pg.on('pageerror', e => console.log('page error:', e.message));
  await pg.goto(`http://127.0.0.1:${port}/${page}`);
  await pg.evaluate(s => window.boot(s), spec);
  await (chromium ? pg.waitForFunction(() => window.READY === true, null, { timeout: 180000 }) : pg.waitForFunction(() => window.READY === true, { timeout: 180000 }));
  const total = Math.ceil(spec.duration * fps);
  const list = frames || [...Array(total).keys()];
  const shots = [];
  let ff = null;
  if (!frames) {
    ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', ...(audio ? ['-i', audio] : []),
      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', ...(audio ? ['-c:a', 'aac', '-b:a', '192k', '-shortest'] : []), '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  }
  const t0 = Date.now();
  for (const [k, f] of list.entries()) {
    await pg.evaluate(t => window.draw(t), f / fps);
    const buf = await pg.screenshot({ type: 'jpeg', quality: 92 });
    if (ff) { if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
    else shots.push(buf);
    if (k % 150 === 0) console.log(`  frame ${f}/${total} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
  }
  await browser.close(); srv.close();
  if (ff) { ff.stdin.end(); await new Promise((r, j) => ff.on('close', c => c ? j(new Error('ffmpeg ' + c)) : r())); }
  else if (sheet) {
    const dir = path.join(path.dirname(sheet), 'sheet-frames'); fs.mkdirSync(dir, { recursive: true });
    shots.forEach((b, i) => fs.writeFileSync(path.join(dir, `${String(i).padStart(3, '0')}.jpg`), b));
    const cols = Math.min(6, shots.length);
    await new Promise((r, j) => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(dir, '%03d.jpg'), '-vf', `scale=270:480,tile=${cols}x${Math.ceil(shots.length / cols)}`, '-frames:v', '1', sheet]).on('close', c => c ? j(new Error('sheet')) : r()));
  }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const [page, spec, out] = process.argv.slice(2);
  const arg = k => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
  const frames = arg('--frames')?.split(',').map(Number) || null;
  await renderPage(page, spec, out, { audio: arg('--audio'), frames, sheet: arg('--sheet') });
}
