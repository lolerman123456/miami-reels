// node studio/three/render.mjs DATA_DIR OUT_DIR [--frames a-b | --at 1.0,2.5] [--w 1080 --h 1920] [--samples 16] [--gpu] [--pages 1]
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { fileURLToPath } from 'url';
const req = createRequire(import.meta.url), here = path.dirname(fileURLToPath(import.meta.url)), av = process.argv.slice(2), opt = (k, d) => av.includes(k) ? av[av.indexOf(k) + 1] : d;
let pw; for (const m of ['playwright', '/opt/node22/lib/node_modules/playwright', 'playwright-core']) { try { pw = req(m); break; } catch {} }
const THREE_DIR = process.env.THREE_DIR || path.dirname(req.resolve('three', { paths: [process.cwd(), here] })), [data, out] = av.map(x => path.resolve(x)); fs.mkdirSync(out, { recursive: true });
const T = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const u = new URL(q.url, 'http://x');
  if (q.method === 'POST') { const b = []; q.on('data', d => b.push(d)); q.on('end', () => { fs.writeFileSync(path.join(out, String(u.searchParams.get('f')).padStart(4, '0') + '.jpg'), Buffer.concat(b)); r.end('ok'); }); return; }
  const [, k, ...p] = u.pathname.split('/'), dir = { page: here, three: THREE_DIR, data }[k], f = dir && path.join(dir, path.basename(p.join('/')));
  if (k === 'data' && /^geo\./.test(p[0])) { const c = pack(+u.searchParams.get('c')); if (p[0] === 'geo.tab') return r.end(Buffer.from(c.tab.buffer)); (async () => { r.setHeader('content-length', c.size); for (const [o, n] of c.runs) { const b = Buffer.allocUnsafe(n); fs.readSync(gfd, b, 0, n, o); if (!r.write(b)) await new Promise(z => r.once('drain', z)); } r.end(); })(); return; }
  if (!f || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', T[path.extname(f)] || 'application/octet-stream'); fs.createReadStream(f).pipe(r); }).listen(0, '127.0.0.1');
await new Promise(r => srv.on('listening', r)); const port = srv.address().port, t0 = Date.now();
const args = ['--no-sandbox', '--ignore-gpu-blocklist', '--disable-frame-rate-limit', ...(av.includes('--gpu') ? (process.env.GPU_ARGS || '--use-gl=angle --use-angle=gl-egl').split(' ') : ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])];
const br = await pw.chromium.launch({ args, executablePath: process.env.CHROME || undefined }), sc = JSON.parse(fs.readFileSync(path.join(data, 'scene.json')));
let list; if (opt('--at')) list = opt('--at').split(',').map(t => Math.round(t * sc.fps)); else { const [a, b] = (opt('--frames', `1-${sc.frames}`)).split('-').map(Number); list = []; for (let i = a; i <= Math.min(b, sc.frames); i++) list.push(i - 1); }
if (opt('--every')) { const [k, K] = opt('--every').split('/').map(Number); list = list.filter((_, i) => i % K === k); }
if (av.includes('--skip')) list = list.filter(f => { const p = path.join(out, String(f + 1).padStart(4, '0') + '.jpg'); return !(fs.existsSync(p) && fs.statSync(p).size > 5000); });
if (!list.length) { console.log('nothing left to draw'); process.exit(0); }
// The frames are drawn in chunks, each in a fresh page that gets only the meshes its frames need (moving arms and legs bake to ~1 MB per frame)
const gfd = fs.openSync(path.join(data, 'geo.bin'), 'r'), afd = fs.openSync(path.join(data, 'anim.bin'), 'r'), F1 = sc.frames + 1, CS = +opt('--chunk', 60), chunks = []; for (let i = 0; i < list.length; i += CS) chunks.push(list.slice(i, i + CS));
const fg = f => { const b = Buffer.alloc(sc.nflip * 4); fs.readSync(afd, b, 0, b.length, 4 * (sc.stat.length * 10 + F1 * sc.move.length * 11 + f * sc.nflip)); return new Float32Array(b.buffer, b.byteOffset, sc.nflip); }, packs = {};
function pack(c) { if (packs[c]) return packs[c]; const need = new Set([...sc.stat, ...sc.move]); for (const f of chunks[c]) for (const g of fg(f)) need.add(g); need.delete(-1);
  const tab = new Float64Array(sc.geo.length).fill(-1), runs = []; let size = 0; for (const i of [...need].sort((a, b) => a - b)) { const [o, nv, ni] = sc.geo[i], n = nv * 20 + ni * 4; tab[i] = size; size += n; const l = runs[runs.length - 1]; if (l && l[0] + l[1] === o && l[1] < 3e7) l[1] += n; else runs.push([o, n]); }
  return packs[c] = { tab, runs, size }; }
const total = list.length; let next = 0, left = total;
let done = 0, gpu = 0, enc = 0; const one = async k => { while (next < chunks.length) { const c = next++, pg = await br.newPage(); pg.on('console', m => { if (!/GPU stall|deprecated/i.test(m.text())) console.log('page:', m.text().slice(0, 1500)); }); pg.on('pageerror', e => console.log('PAGE ERROR', String(e).slice(0, 900)));
  await pg.goto(`http://127.0.0.1:${port}/page/render.html?w=${opt('--w', 1080)}&h=${opt('--h', 1920)}&s=${opt('--samples', 16)}&sm=${opt('--shadow', 2048)}&c=${c}${process.env.THREE_Q || ''}`); await pg.waitForFunction('window.READY', null, { timeout: 400000 });
  if (!c) console.log(`ready in ${((Date.now() - t0) / 1000).toFixed(1)} s, ${chunks.length} chunks, meshes ${(pack(c).size / 1e6).toFixed(0)} MB`, JSON.stringify(await pg.evaluate('INFO')));
  for (const f of chunks[c]) { const [a, b] = await pg.evaluate(f => renderFrame(f), f); gpu += a; enc += b; left--; if (++done % 20 === 1 || left < 2) console.log(`frame ${f + 1}: ${a} ms draw, ${b} ms save, ${((Date.now() - t0) / 1000).toFixed(0)} s so far`); } await pg.close(); } };
await Promise.all(Array.from({ length: +opt('--pages', 1) }, (_, k) => one(k))); console.log(`THREE DONE: ${done} frames in ${((Date.now() - t0) / 1000).toFixed(1)} s (${(gpu / done).toFixed(0)} ms draw + ${(enc / done).toFixed(0)} ms save each)`); await br.close(); srv.close();
