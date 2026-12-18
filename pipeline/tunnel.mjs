// Temporarily expose one local file at a public HTTPS URL (Cloudflare quick tunnel, no account).
// Used because Instagram-Login tokens can only publish videos from a public video_url.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn, execFileSync } from 'node:child_process';
import { ROOT } from './util.mjs';

export async function serveFilePublicly(file) {
  const { urls, close } = await serveFilesPublicly([file]);
  return { url: urls[0], close };
}

// Dec 18: Instagram stopped fetching from trycloudflare quick tunnels (carousels: "Media download has failed", Reels: 2207077),
// while the TruLoader posts served from GitHub release URLs kept working. So media now goes up to the public "ighost" release
// first (unique names, deleted again after the post); the tunnel is only the fallback.
const REPO = process.env.GITHUB_REPOSITORY || 'lolerman123456/miami-reels';
async function releaseHost(files) {
  const gh = (...a) => execFileSync('gh', a, { stdio: ['ignore', 'pipe', 'pipe'], env: process.env }).toString();
  try { gh('release', 'view', 'ighost', '-R', REPO); }
  catch { gh('release', 'create', 'ighost', '-R', REPO, '--title', 'ighost', '--notes', 'Temporary media for Instagram posts (deleted after posting).'); }
  const tag = crypto.randomBytes(6).toString('hex'), names = [];
  for (const [i, f] of files.entries()) {
    const name = `${tag}-${i}-${path.basename(f).replace(/[^A-Za-z0-9._-]/g, '_')}`, tmp = path.join(path.dirname(f), name);
    fs.copyFileSync(f, tmp);
    for (let k = 1; ; k++) {
      try { gh('release', 'upload', 'ighost', tmp, '--clobber', '-R', REPO); break; }
      catch (e) { if (k >= 4) throw e; await new Promise(r => setTimeout(r, k * 10000)); }
    }
    fs.rmSync(tmp, { force: true }); names.push(name);
  }
  const urls = names.map(n => `https://github.com/${REPO}/releases/download/ighost/${n}`);
  for (let i = 0; i < 20; i++) {
    try { if ((await fetch(urls[0], { method: 'HEAD', redirect: 'follow' })).ok) break; } catch {}
    await new Promise(r => setTimeout(r, 3000));
  }
  console.log(`  (media hosted on the ighost release: ${names.length} file(s))`);
  return { urls, close: () => { for (const n of names) { try { gh('release', 'delete-asset', 'ighost', n, '-y', '-R', REPO); } catch {} } } };
}

// Same, for several files at once (carousel slides): one tunnel, one URL per file.
export async function serveFilesPublicly(files) {
  if (process.env.GH_TOKEN && process.env.IG_HOST !== 'tunnel') {
    try { return await releaseHost(files); }
    catch (e) { console.log(`  (release hosting failed: ${String(e.message).slice(0, 200)}; using a tunnel)`); }
  }
  const secret = crypto.randomBytes(16).toString('hex');
  const routes = new Map(files.map((f, i) => [`/${secret}/${i}-${path.basename(f)}`, f]));
  const TYPES = { '.mp4': 'video/mp4', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png' };

  const server = http.createServer((req, res) => {
    const file = routes.get(req.url);
    if (!file) { res.writeHead(404); return res.end(); }
    const size = fs.statSync(file).size;
    const range = /bytes=(\d*)-(\d*)/.exec(req.headers.range || '');
    let start = 0, end = size - 1, code = 200;
    if (range) { start = range[1] ? +range[1] : 0; end = range[2] ? +range[2] : size - 1; code = 206; }
    res.writeHead(code, {
      'Content-Type': TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream',
      'Content-Length': end - start + 1, 'Accept-Ranges': 'bytes',
      ...(code === 206 ? { 'Content-Range': `bytes ${start}-${end}/${size}` } : {}),
    });
    if (req.method === 'HEAD') return res.end();
    fs.createReadStream(file, { start, end }).pipe(res);
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;

  const bin = process.env.CLOUDFLARED_BIN || path.join(ROOT, 'tools', 'cloudflared');
  // Oct 25 + Oct 29: quick tunnels sometimes fail to start ("cloudflared exited 1") and the post was lost; try up to 3 times
  let cf, base;
  for (let attempt = 1; ; attempt++) {
    cf = spawn(bin,
      ['tunnel', '--no-autoupdate', '--url', `http://127.0.0.1:${port}`], { stdio: ['ignore', 'pipe', 'pipe'] });
    let timer;
    try {
      base = await new Promise((resolve, reject) => {
        timer = setTimeout(() => reject(new Error('Tunnel did not start')), 60000);
        const onData = d => {
          const m = /https:\/\/[a-z0-9-]+\.trycloudflare\.com/.exec(String(d));
          if (m) { clearTimeout(timer); resolve(m[0]); }
        };
        cf.stdout.on('data', onData); cf.stderr.on('data', onData);
        cf.on('exit', c => reject(new Error('cloudflared exited ' + c)));
      });
      break;
    } catch (e) {
      clearTimeout(timer); cf.kill();
      // Oct 28: a failed tunnel left the local server listening, so node never exited after the post went out
      // and the Posts job hung for 2 h, blocking the next carousel
      if (attempt >= 3) { server.close(); throw e; }
      console.log(`  (tunnel attempt ${attempt} failed: ${e.message}; retrying)`);
      await new Promise(r => setTimeout(r, 5000 * attempt));
    }
  }

  const urls = [...routes.keys()].map(r => base + r);
  // wait until the tunnel actually serves the files (DNS for new tunnels can take a few seconds)
  for (let i = 0; i < 30; i++) {
    try { if ((await fetch(urls[0], { method: 'HEAD' })).ok) break; } catch {}
    await new Promise(r => setTimeout(r, 2000));
  }
  return { urls, close: () => { cf.kill(); server.close(); } };
}
