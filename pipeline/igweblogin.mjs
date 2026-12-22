// Browser login for @getnearapp (owner, Dec 22: "find a way to get that number printed"). The phone-API login can't show the
// "tap the matching number" Instagram asks for, but instagram.com shows it on the login page. This logs in with a real
// browser (Playwright), prints any number the approval screen shows (the owner taps it in the app), waits up to 10 min for
// the approval, then saves the session cookies ENCRYPTED to state/ig-web.enc for pipeline/igcarousel.py.
// Never prints cookies or the password. Secrets: IG_USERNAME, IG_PASSWORD (+ OPENAI_API_KEY as extra key material).
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { chromium } from 'playwright-core';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const user = process.env.IG_USERNAME?.trim(), pass = process.env.IG_PASSWORD;
if (!user || !pass) { console.log('IG_USERNAME / IG_PASSWORD not set'); process.exit(1); }
const sleep = ms => new Promise(r => setTimeout(r, ms));

const browser = await chromium.launch({ channel: 'chrome', headless: true });
const ctx = await browser.newContext({
  locale: 'en-US', timezoneId: 'America/New_York', viewport: { width: 1280, height: 900 },
  userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
});
const page = await ctx.newPage();
const visible = async () => (await page.evaluate(() => document.body?.innerText || '')).replace(/\s+/g, ' ').trim();
try {
  await page.goto('https://www.instagram.com/accounts/login/', { waitUntil: 'domcontentloaded', timeout: 60000 });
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
  for (let i = 0; i < 120 && !done; i++) {           // up to ~10 min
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
