// TruLoader performance → state/tlstats.json + state/tlstats.md (owner, Dec 18: "test new hooks each video, check what gets views and adjust").
// Facebook Page Reels (plays, reach, avg watch time) + Instagram @truloader Reels (views, reach, likes, shares, saves),
// each matched to its video id, hook and first spoken line, so the next scripts copy what works.
//   node pipeline/tlstats.mjs [days=30]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

const GRAPH = 'https://graph.facebook.com/v23.0';
const PAGE_ID = process.env.TRULOADER_FB_PAGE_ID || '605976209261182';
const days = Number(process.argv[2] || 30), since = Date.now() - days * 86400e3;
async function graph(p, params = {}) {
  const u = new URL(`${GRAPH}/${p}`); for (const [k, v] of Object.entries(params)) u.searchParams.set(k, v);
  const j = await (await fetch(u)).json().catch(() => ({}));
  if (j.error) throw new Error(`${p.split('?')[0].replace(/^https?:\/\/[^/]+\/v[\d.]+\//, '')}: ${j.error.message}`.replace(/access_token=[^&\s]+/g, 'access_token=***').slice(0, 300));
  return j;
}
const user = process.env.TRULOADER_FB_TOKEN; if (!user) throw new Error('TRULOADER_FB_TOKEN missing');
const pages = await graph('me/accounts', { fields: 'id,name,access_token,instagram_business_account{id,username}', limit: '100', access_token: user }).catch(() => ({ data: [] }));
const page = (pages.data || []).find(p => p.id === PAGE_ID);
const ptoken = page?.access_token || user;

// our videos: explainers/*.json (truloader) + their story scripts
const ours = [];
for (const f of fs.readdirSync(path.join(ROOT, 'explainers')).filter(f => f.endsWith('.json'))) {
  try {
    const e = JSON.parse(fs.readFileSync(path.join(ROOT, 'explainers', f), 'utf8'));
    if (e.brand !== 'truloader') continue;
    let hook = '', first = '', voice = '';
    const sp = path.join(ROOT, 'studio/stickadv/stories', e.id, 'script.json');
    if (fs.existsSync(sp)) { const s = JSON.parse(fs.readFileSync(sp, 'utf8')); hook = s.hook || ''; first = s.lines?.[0]?.text || ''; voice = s.engine === 'eleven' ? 'eleven:' + (s.el_voice || '') : (s.oa_voice || s.engine || ''); }
    ours.push({ id: e.id, cap: (e.caption || '').split('\n')[0].trim(), hook, first, voice });
  } catch {}
}
const norm = s => (s || '').toLowerCase().replace(/[^a-z0-9 ]/g, '').replace(/\s+/g, ' ').trim().slice(0, 40);
const match = cap => ours.find(o => o.cap && norm(cap).startsWith(norm(o.cap).slice(0, 30)));
const ins = async (id, tok, metric) => {
  const out = {};
  try { const j = await graph(`${id}/${metric ? 'insights' : 'video_insights'}`, metric ? { metric, access_token: tok } : { access_token: tok });
        for (const x of j.data || []) out[x.name] = x.values?.[0]?.value ?? x.total_value?.value; } catch (e) { out.error = e.message.slice(0, 120); }
  return out;
};

const fb = [];
try {
  for (let url = null, n = 0; n < 4; n++) {
    const j = await graph(`${PAGE_ID}/video_reels`, { fields: 'id,description,created_time,permalink_url', limit: '50', access_token: ptoken, ...(url ? { after: url.slice(6) } : {}) });
    for (const v of j.data || []) {
      if (Date.parse(v.created_time) < since) continue;
      const m = await ins(v.id, ptoken);
      fb.push({ id: v.id, at: v.created_time, url: v.permalink_url ? `https://www.facebook.com${v.permalink_url}` : '', cap: (v.description || '').split('\n')[0].slice(0, 90),
                plays: m.blue_reels_play_count ?? m.fb_reels_total_plays ?? null, reach: m.post_impressions_unique ?? null,
                avg_ms: m.post_video_avg_time_watched ?? null, total_ms: m.post_video_view_time ?? null, raw: m });
    }
    if (!j.paging?.next || (j.data || []).some(v => Date.parse(v.created_time) < since)) break;
    url = j.paging.cursors?.after ? `after:${j.paging.cursors.after}` : null; if (!url) break;
  }
} catch (e) { console.log('Facebook reels:', String(e.message).replace(/access_token=[^&\s]+/g, 'access_token=***').replace(/EAA[A-Za-z0-9]+/g, '***')); }

const ig = [];
const igAcc = (pages.data || []).map(p => p.instagram_business_account).find(a => a?.username === 'truloader');
if (igAcc) {
  try {
    const j = await graph(`${igAcc.id}/media`, { fields: 'id,caption,media_product_type,timestamp,permalink,like_count,comments_count', limit: '50', access_token: user });
    for (const m of j.data || []) {
      if (Date.parse(m.timestamp.replace(/([+-]\d\d)(\d\d)$/, '$1:$2')) < since) continue;
      const x = await ins(m.id, user, 'views,reach,saved,shares,total_interactions,ig_reels_avg_watch_time');
      const k = await ins(m.id, user, 'reels_skip_rate'); if (k.error && !ig.length) console.log('skip rate:', k.error.replace(/EAA[A-Za-z0-9]+/g, '***'));  // share of viewers who leave in the first 3 s
      ig.push({ id: m.id, at: m.timestamp, url: m.permalink, cap: (m.caption || '').split('\n')[0].slice(0, 90), likes: m.like_count, comments: m.comments_count,
                views: x.views ?? null, reach: x.reach ?? null, shares: x.shares ?? null, saves: x.saved ?? null, avg_ms: x.ig_reels_avg_watch_time ?? null, skip: k.reels_skip_rate ?? null });
    }
  } catch (e) { console.log('Instagram:', String(e.message).replace(/access_token=[^&\s]+/g, 'access_token=***').replace(/EAA[A-Za-z0-9]+/g, '***')); }
} else console.log('Instagram @truloader not visible to the token');

// Anything holding a fresh post back (copyright check, publishing state): newest 8 posts on each side.
const clean = e => String(e.message || e).replace(/access_token=[^&\s]+/g, '***').replace(/EAA[A-Za-z0-9]+/g, '***').slice(0, 160);
for (const r of ig.slice(0, 8)) {
  try { const c = await graph(r.id, { fields: 'copyright_check_information', access_token: user }); r.copyright = c.copyright_check_information || null; } catch (e) { r.copyright = clean(e); }
  console.log('IG state', r.at, r.cap.slice(0, 40), r.views, JSON.stringify(r.copyright));
}
for (const r of fb.slice(0, 8)) {
  try { const c = await graph(r.id, { fields: 'status,published,views,length', access_token: ptoken }); r.state = c.status; r.published = c.published; r.plays ??= c.views ?? null; } catch (e) { r.state = clean(e); }
  console.log('FB state', r.at, r.cap.slice(0, 40), r.plays, r.published, JSON.stringify(r.state));
}

for (const r of [...fb, ...ig]) { const o = match(r.cap); if (o) Object.assign(r, { video: o.id, hook: o.hook, first: o.first, voice: o.voice }); }
const out = { at: new Date().toISOString(), days, page: page?.name, fb, ig };
fs.mkdirSync(path.join(ROOT, 'state'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'state', 'tlstats.json'), JSON.stringify(out, null, 1) + '\n');
const sec = ms => ms == null ? '?' : (ms / 1000).toFixed(1) + 's';
const md = [`# TruLoader performance (last ${days} days, pulled ${out.at.slice(0, 16)}Z)`, '',
  '## Facebook Page Reels (sorted by plays)', '', '| date | video | plays | reach | avg watch | hook | first line |', '|---|---|---|---|---|---|---|',
  ...[...fb].sort((a, b) => (b.plays || 0) - (a.plays || 0)).map(r => `| ${r.at.slice(0, 10)} | ${r.video || '?'} | ${r.plays ?? '?'} | ${r.reach ?? '?'} | ${sec(r.avg_ms)} | ${r.hook || ''} | ${(r.first || r.cap).slice(0, 70)} |`),
  '', '## Instagram @truloader (sorted by views)', '', '| date | video | views | reach | likes | shares | saves | avg watch | skip rate | hook |', '|---|---|---|---|---|---|---|---|---|---|',
  ...[...ig].sort((a, b) => (b.views || 0) - (a.views || 0)).map(r => `| ${r.at.slice(0, 10)} | ${r.video || '?'} | ${r.views ?? '?'} | ${r.reach ?? '?'} | ${r.likes ?? '?'} | ${r.shares ?? '?'} | ${r.saves ?? '?'} | ${sec(r.avg_ms)} | ${r.skip == null ? '?' : (+r.skip).toFixed(1) + '%'} | ${r.hook || r.cap.slice(0, 50)} |`)];
fs.writeFileSync(path.join(ROOT, 'state', 'tlstats.md'), md.join('\n') + '\n');

// Data loop (owner, Dec 28): rank every video 48 h+ old so the night build makes more of what wins and stops what flops.
{
  const fam = {};
  try { for (const l of fs.readFileSync(path.join(ROOT, 'state', 'tl-hooks.md'), 'utf8').split('\n')) { const m = l.match(/^\|\s*(tl-[a-z0-9-]+)\s*\|\s*([^|]*)\|\s*([^|]*)\|/); if (m) fam[m[1]] = { hook: m[2].trim(), family: m[3].trim().split('·').slice(0, 2).join('·').trim() }; } } catch {}
  const old = ig.filter(r => r.video && Date.now() - Date.parse(r.at.replace(/([+-]\d\d)(\d\d)$/, '$1:$2')) > 48 * 3600e3 && r.views != null);
  const score = r => (r.views || 0) * (1 + 20 * ((r.shares || 0) + (r.saves || 0)) / Math.max(1, r.views || 0));
  const ranked = [...old].sort((a, b) => score(b) - score(a));
  const q = Math.max(1, Math.round(ranked.length / 4));
  const row = r => `| ${r.video} | ${r.views} | ${r.shares ?? '?'} | ${r.saves ?? '?'} | ${(((r.shares || 0) + (r.saves || 0)) * 1000 / Math.max(1, r.views)).toFixed(1)} | ${fam[r.video]?.hook || r.hook || ''} | ${fam[r.video]?.family || ''} |`;
  const hd = ['| video | views | shares | saves | sh+sv per 1k | hook | type |', '|---|---|---|---|---|---|---|'];
  const loop = [`# TruLoader data loop (Instagram, videos 48 h+ old, pulled ${out.at.slice(0, 16)}Z)`, '',
    'Score = views x (1 + 20 x (shares+saves)/views). Night build: copy the TOPIC TYPE and hook shape of the winners, never their topic; avoid the flop types for the next 5 videos.', '',
    '## Make more like these (top quarter)', '', ...hd, ...ranked.slice(0, q).map(row), '',
    '## Stop / change these (bottom quarter)', '', ...hd, ...ranked.slice(-q).reverse().map(row), '',
    '## All', '', ...hd, ...ranked.map(row)];
  fs.writeFileSync(path.join(ROOT, 'state', 'tl-loop.md'), loop.join('\n') + '\n');
}
console.log(md.join('\n'));
