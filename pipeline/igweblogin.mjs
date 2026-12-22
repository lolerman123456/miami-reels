// Browser login for @getnearapp (owner, Dec 22: "find a way to get that number printed"). The phone-API login can't show the
// "tap the matching number" Instagram asks for, but instagram.com shows it on the login page. This logs in with a real
// browser (Playwright), prints any number the approval screen shows (the owner taps it in the app), waits up to 10 min for
// the approval, then saves the session cookies ENCRYPTED to state/ig-web.enc for pipeline/igcarousel.py.
// Never prints cookies or the password. Secrets: IG_USERNAME, IG_PASSWORD (+ OPENAI_API_KEY as extra key material).
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { chromium } from 'playwright-core';
import http from 'node:http';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const user = process.env.IG_USERNAME?.trim(), pass = process.env.IG_PASSWORD;
if (!user || !pass) { console.log('IG_USERNAME / IG_PASSWORD not set'); process.exit(1); }
const sleep = ms => new Promise(r => setTimeout(r, ms));

const browser = await chromium.launch({ channel: 'chrome', headless: true });
const ctx = await browser.newContext({
  locale: 'en-US', timezoneId: 'America/New_York', viewport: { width: 520, height: 900 },
  userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
});
const page = await ctx.newPage();

// Dec 22 (owner: "you try the bot but I do the captcha"): a password-protected remote screen. GET / = a phone page that shows
// the bot's browser and sends taps/typing back; cloudflared (started by the workflow) makes it reachable. Password = VIEW_PASS secret,
// typed on the page (never in the URL or the log).
const VIEW = (process.env.VIEW_PASS || '').trim();
if (VIEW) {
  const ok = req => req.headers['x-k'] === VIEW;
  const body = req => new Promise(r => { let b = ''; req.on('data', d => b += d); req.on('end', () => { try { r(JSON.parse(b || '{}')); } catch { r({}); } }); });
  http.createServer(async (req, res) => {
    try {
      if (req.url === '/') { res.writeHead(200, { 'content-type': 'text/html' }); return res.end(`<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><body style="margin:0;background:#111;color:#eee;font:16px system-ui">
<div id=lg style="padding:20px"><p>Password</p><input id=pw type=password style="font-size:18px;padding:8px"><button onclick="k=pw.value;lg.remove();go()" style="font-size:18px">Open</button></div>
<img id=im style="width:100%;display:block;touch-action:manipulation"><div style="padding:8px;display:flex;gap:6px"><input id=tx placeholder="type here" style="flex:1;font-size:16px;padding:8px"><button onclick="snd('/type',{t:tx.value});tx.value=''">Type</button><button onclick="snd('/key',{k:'Enter'})">Enter</button><button onclick="snd('/key',{k:'Backspace'})">⌫</button></div>
<script>let k='';const snd=(u,b)=>fetch(u,{method:'POST',headers:{'x-k':k},body:JSON.stringify(b||{})});
function go(){const f=async()=>{const r=await fetch('/shot',{headers:{'x-k':k}});if(r.ok){im.src=URL.createObjectURL(await r.blob())}setTimeout(f,700)};f()}
im.onclick=e=>{const b=im.getBoundingClientRect();snd('/click',{x:(e.clientX-b.left)/b.width,y:(e.clientY-b.top)/b.height})};</script>`); }
      if (!ok(req)) { res.writeHead(403); return res.end('no'); }
      const vp = page.viewportSize();
      if (req.url === '/shot') { const jpg = await page.screenshot({ type: 'jpeg', quality: 60 }); res.writeHead(200, { 'content-type': 'image/jpeg', 'cache-control': 'no-store' }); return res.end(jpg); }
      const b = await body(req);
      if (req.url === '/click') await page.mouse.click(b.x * vp.width, b.y * vp.height);
      if (req.url === '/type') await page.keyboard.type(String(b.t || ''), { delay: 40 });
      if (req.url === '/key') await page.keyboard.press(String(b.k || 'Enter'));
      res.writeHead(204); res.end();
    } catch (e) { res.writeHead(500); res.end(); }
  }).listen(8080, () => console.log('  remote screen ready on :8080 (link printed by the tunnel step)'));
}
const visible = async () => (await page.evaluate(() => document.body?.innerText || '')).replace(/\s+/g, ' ').trim();
try {
  // Dec 22: Instagram refused the login page from a GitHub address (ERR_HTTP_RESPONSE_CODE_FAILURE) → retry, keep the screen up
  let opened = false;
  for (let t = 1; t <= 6 && !opened; t++) {
    const resp = await page.goto('https://www.instagram.com/accounts/login/', { waitUntil: 'domcontentloaded', timeout: 60000 }).catch(e => { console.log(`  try ${t}: ${e.message.split('\n')[0].slice(0, 120)}`); return null; });
    if (resp) { console.log(`  try ${t}: HTTP ${resp.status()}`); opened = resp.ok(); }
    if (!opened) await sleep(20000 * t);
  }
  if (!opened) { console.log('  Instagram keeps refusing this server; the remote screen stays up 3 more minutes'); await sleep(180000); throw new Error('login page refused'); }
  await sleep(4000);
  for (const t of ['Allow all cookies', 'Allow essential and optional cookies', 'Accept All']) {
    const b = page.getByRole('button', { name: t }); if (await b.count()) { await b.first().click().catch(() => {}); await sleep(1500); }
  }
  console.log(`  login page: ${page.url().replace(/\?.*$/, '')} :: ${(await visible()).slice(0, 240)}`);
  // Dec 22: the first try timed out on input[name=username]; accept any username/email box and any password box
  const userBox = page.locator('input[name="username"], input[name="email"], input[autocomplete="username"], input[aria-label*="username" i], input[aria-label*="email" i], input[type="text"]').first();
  const passBox = page.locator('input[name="password"], input[name="pass"], input[type="password"]').first();
  await userBox.waitFor({ timeout: 30000 }).catch(async () => { console.log(`  no username box; page says: ${(await visible()).slice(0, 400)}`); throw new Error('login form not found'); });
  await userBox.fill(user);
  await passBox.fill(pass);
  await sleep(800);
  await page.keyboard.press('Enter');
  console.log('  submitted the login form');
  let shown = '', done = false;
  for (let i = 0; i < 180 && !done; i++) {           // up to ~15 min
    await sleep(5000);
    const url = page.url(), text = await visible();
    const cookies = await ctx.cookies('https://www.instagram.com');
    if (cookies.some(c => c.name === 'sessionid' && c.value)) { done = true; break; }
    // the approval screen: "Check your notifications … tap the number 58" (any 2-digit number on a short page)
    const m = text.match(/(?:tap|select|choose)[^.]{0,80}?\b(\d{2})\b/i) || (/notification|approve|confirm it'?s you|another device/i.test(text) && text.match(/\b(\d{2})\b/));
    const line = `${url.replace(/\?.*$/, '')} :: ${text.slice(0, 220)}`;
    if (m && m[1] !== shown) { shown = m[1]; console.log(`  NUMBER TO TAP ON THE PHONE: ${shown}`); }
    if (i % 6 === 0) console.log(`  page: ${line.replace(new RegExp(pass.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g'), '***')}`);
    if (/incorrect|wrong password|sorry, your password/i.test(text)) { console.log('  Instagram says the password is wrong'); break; }
    // "Save your login info?" / "Turn on notifications?" → not now
    for (const t of ['Not now', 'Not Now', 'Save info']) { const b = page.getByRole('button', { name: t }); if (await b.count()) await b.first().click().catch(() => {}); }
  }
  const cookies = (await ctx.cookies('https://www.instagram.com')).filter(c => /instagram\.com$/.test(c.domain.replace(/^\./, '')));
  if (!cookies.some(c => c.name === 'sessionid' && c.value)) { console.log('  no session: login not approved in time'); process.exit(1); }
  const key = pass + '|' + (process.env.OPENAI_API_KEY || '');
  const r = spawnSync('openssl', ['enc', '-aes-256-cbc', '-pbkdf2', '-iter', '200000', '-salt', '-pass', 'env:IGPW'],
    { input: JSON.stringify({ at: new Date().toISOString(), ua: await page.evaluate(() => navigator.userAgent), cookies }), env: { ...process.env, IGPW: key } });
  if (r.status) { console.log('  could not encrypt the session'); process.exit(1); }
  fs.mkdirSync(path.join(ROOT, 'state'), { recursive: true });
  fs.writeFileSync(path.join(ROOT, 'state', 'ig-web.enc'), r.stdout.toString('base64') + '\n');
  console.log(`  logged in on the web; ${cookies.length} cookies saved (encrypted) to state/ig-web.enc`);
} finally {
  await browser.close();
}
