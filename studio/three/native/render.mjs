// Native three.js scenes (no Blender, no bake). node studio/three/native/render.mjs SCENE OUT [--at 1.0,2.5 | --frames a-b] [--every k/K] [--w 1080 --h 1920] [--samples 16] [--pages 1] [--gpu] [--skip]
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { fileURLToPath } from 'url'; import { execFileSync } from 'child_process';
const req = createRequire(import.meta.url), here = path.dirname(fileURLToPath(import.meta.url)), av = process.argv.slice(2), opt = (k, d) => av.includes(k) ? av[av.indexOf(k) + 1] : d, [scene, out] = av;
let pw; for (const m of ['playwright', '/opt/node22/lib/node_modules/playwright', process.env.JS + '/playwright']) { try { pw = req(m); break; } catch {} }
const NM = process.env.JS, sim = path.join(process.env.SIM_DIR || out, scene + '.sim.bin'); fs.mkdirSync(out, { recursive: true }); // JS = a node_modules folder with three + @dimforge/rapier3d-compat
const src = ['sim.mjs', 'motion.js'].map(f => path.join(here, scene, f)), t00 = Date.now();
if (!fs.existsSync(sim) || src.some(f => fs.statSync(f).mtimeMs > fs.statSync(sim).mtimeMs)) { execFileSync('node', [src[0], sim], { stdio: 'inherit', env: process.env }); console.log(`physics ${((Date.now() - t00) / 1000).toFixed(1)} s`); }
const T = { '.html': 'text/html', '.js': 'text/javascript' }, dirs = { page: here, three: path.join(NM, 'three'), font: path.join(here, '../../../assets/fonts') };
const srv = http.createServer((q, r) => { const u = new URL(q.url, 'http://x');
  if (q.method === 'POST') { const b = []; q.on('data', d => b.push(d)); q.on('end', () => { fs.writeFileSync(path.join(out, u.searchParams.get('f').padStart(4, '0') + '.jpg'), Buffer.concat(b)); r.end('ok'); }); return; }
  const [, k, ...p] = u.pathname.split('/'), f = k === 'sim' ? sim : dirs[k] && path.join(dirs[k], path.normalize('/' + p.join('/')));
  if (!f || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', T[path.extname(f)] || 'application/octet-stream'); fs.createReadStream(f).pipe(r); }).listen(0, '127.0.0.1');
await new Promise(r => srv.on('listening', r));
const br = await pw.chromium.launch({ executablePath: process.env.CHROME || undefined, args: ['--no-sandbox', '--ignore-gpu-blocklist', '--disable-frame-rate-limit', ...(av.includes('--gpu') ? (process.env.GPU_ARGS || '--use-gl=angle --use-angle=gl-egl').split(' ') : ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])] });
const open = async () => { const pg = await br.newPage(); pg.on('console', m => { if (!/GPU stall|deprecated/i.test(m.text())) console.log('page:', m.text().slice(0, 1800)); }); pg.on('pageerror', e => { console.log('PAGE ERROR', e.stack?.slice(0, 900)); process.exit(1); });
  await pg.goto(`http://127.0.0.1:${srv.address().port}/page/page.html?scene=${scene}&w=${opt('--w', 1080)}&h=${opt('--h', 1920)}&s=${opt('--samples', 16)}`); await pg.waitForFunction('window.READY', null, { timeout: 200000 }); return pg; };
const pages = await Promise.all(Array.from({ length: +opt('--pages', 1) }, open)), I = await pages[0].evaluate('INFO'); console.log(`ready in ${((Date.now() - t00) / 1000).toFixed(1)} s on ${I.gpu}`);
let L = opt('--at') ? opt('--at').split(',').map(t => Math.round(t * I.fps)) : Array.from({ length: I.frames }, (_, i) => i);
if (opt('--frames')) { const [a, b] = opt('--frames').split('-').map(Number); L = L.filter(f => f + 1 >= a && f + 1 <= b); } if (opt('--every')) { const [k, K] = opt('--every').split('/').map(Number); L = L.filter((_, i) => i % K === k); }
if (av.includes('--skip')) L = L.filter(f => !fs.existsSync(path.join(out, String(f + 1).padStart(4, '0') + '.jpg')));
let ms = 0; const n = L.length; await Promise.all(pages.map(async p => { while (L.length) ms += await p.evaluate(f => renderFrame(f), L.shift()); }));
console.log(`DONE ${n} frames in ${((Date.now() - t00) / 1000).toFixed(1)} s, ${(ms / n).toFixed(0)} ms each`); await br.close(); srv.close();
