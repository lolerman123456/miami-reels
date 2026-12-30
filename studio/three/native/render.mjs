// Native three.js scenes (no Blender, no bake). node studio/three/native/render.mjs SCENE OUT [--at 1.0,2.5 | --frames a-b] [--every k/K] [--w 1080 --h 1920] [--samples 16] [--pages 1] [--gpu] [--skip]
import http from 'http'; import crypto from 'crypto'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { fileURLToPath } from 'url'; import { execFileSync } from 'child_process';
const req = createRequire(import.meta.url), here = path.dirname(fileURLToPath(import.meta.url)), av = process.argv.slice(2), opt = (k, d) => av.includes(k) ? av[av.indexOf(k) + 1] : d, [scene, out] = av;
let pw; for (const m of ['playwright', '/opt/node22/lib/node_modules/playwright', process.env.JS + '/playwright']) { try { pw = req(m); break; } catch {} }
const NM = process.env.JS, sim = path.join(process.env.SIM_DIR || out, scene + '.sim.bin'); fs.mkdirSync(out, { recursive: true }); // JS = a node_modules folder with three + @dimforge/rapier3d-compat
const src = ['sim.mjs', 'motion.js'].map(f => path.join(here, scene, f)).filter(f => fs.existsSync(f)), t00 = Date.now();
if (src.length && !fs.existsSync(sim) || src.some(f => fs.statSync(f).mtimeMs > fs.statSync(sim).mtimeMs)) { execFileSync('node', [src[0], sim], { stdio: 'inherit', env: process.env }); console.log(`physics ${((Date.now() - t00) / 1000).toFixed(1)} s`); }
const T = { '.html': 'text/html', '.js': 'text/javascript' }, dirs = { page: here, three: path.join(NM, 'three'), font: path.join(here, '../../../assets/fonts'), stories: path.join(here, '../../stickadv/stories') };
const srv = http.createServer((q, r) => { const u = new URL(q.url, 'http://x');
  if (q.method === 'POST') { const b = []; q.on('data', d => b.push(d)); q.on('end', () => { fs.writeFileSync(path.join(out, u.searchParams.get('f').padStart(4, '0') + '.jpg'), Buffer.concat(b)); r.end('ok'); }); return; }
  const [, k, ...p] = u.pathname.split('/'), f = k === 'sim' ? sim : dirs[k] && path.join(dirs[k], path.normalize('/' + p.join('/')));
  if (!f || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', T[path.extname(f)] || 'application/octet-stream'); fs.createReadStream(f).pipe(r); }).listen(0, '127.0.0.1');
await new Promise(r => srv.on('listening', r));
const launch = () => pw.chromium.launch({ executablePath: process.env.CHROME || undefined, args: ['--no-sandbox', '--ignore-gpu-blocklist', '--disable-frame-rate-limit', '--disable-gpu-watchdog', '--disable-gpu-process-crash-limit', ...(av.includes('--gpu') ? (process.env.GPU_ARGS || '--use-gl=angle --use-angle=gl-egl').split(' ') : ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])] });
let br = await launch(); const open = async () => { const pg = await br.newPage(); pg.on('console', m => { if (!/GPU stall|deprecated/i.test(m.text())) console.log('page:', m.text().slice(0, 1800)); }); pg.on('pageerror', e => { console.log('PAGE ERROR', e.stack?.slice(0, 900)); process.exit(1); });
  await pg.goto(`http://127.0.0.1:${srv.address().port}/page/page.html?scene=${scene}&w=${opt('--w', 1080)}&h=${opt('--h', 1920)}&s=${opt('--samples', 16)}`); await pg.waitForFunction('window.READY', null, { timeout: 200000 }); return pg; };
const pages = await Promise.all(Array.from({ length: +opt('--pages', 1) }, open)), I = await pages[0].evaluate('INFO'); console.log(`ready in ${((Date.now() - t00) / 1000).toFixed(1)} s on ${I.gpu}`);
let L = opt('--at') ? opt('--at').split(',').map(t => Math.round(t * I.fps)) : Array.from({ length: I.frames }, (_, i) => i);
if (opt('--frames')) { const [a, b] = opt('--frames').split('-').map(Number); L = L.filter(f => f + 1 >= a && f + 1 <= b); } if (opt('--every')) { const [k, K] = opt('--every').split('/').map(Number); L = L.filter((_, i) => i % K === k); }
if (av.includes('--skip')) L = L.filter(f => !fs.existsSync(path.join(out, String(f + 1).padStart(4, '0') + '.jpg')));
let ms = 0, redo = 0; const n = L.length, limit = 6 + Math.ceil(n / 25), drop = +opt('--drop', -1); // --drop F: test switch, throws the GPU session away at frame F
await Promise.all(pages.map(async p => { while (L.length) { const f = L.shift(); try { if (f === drop && !redo) await p.evaluate('dropGPU()'); ms += await p.evaluate(f => renderFrame(f), f); }
  catch (e) { L.unshift(f); console.log(`frame ${f + 1}: ${String(e.message).split('\n')[0].slice(0, 160)} -> reopening (${redo + 1})`); if (++redo > limit) { console.log('error: too many lost sessions'); process.exit(1); } await p.close().catch(() => {}); if (!br.isConnected()) br = await launch(); p = await open(); } } }));
// frozen pictures: two neighbours that are byte for byte the same never happen in a moving scene
const H = fs.readdirSync(out).filter(f => /^\d+\.jpg$/.test(f)).sort().map(f => crypto.createHash('md5').update(fs.readFileSync(path.join(out, f))).digest('hex')), same = H.filter((h, i) => i && h === H[i - 1]).length;
console.log(`DONE ${n} frames in ${((Date.now() - t00) / 1000).toFixed(1)} s, ${(ms / n).toFixed(0)} ms each, ${redo} reopened, ${same} frozen`); await br.close(); srv.close(); if (same > 1) process.exit(1);
