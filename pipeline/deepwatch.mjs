// Deep study of a reference account (owner, Dec 21: "look at onlyindade's last 1000 posts, build a spreadsheet: topics,
// views, comments, music, hook, what gets the most views → a concept list, most engaging to least, and copy the format").
// Official Graph API business_discovery only (our FB_ACCESS_TOKEN, no scraping, no login). Pages back through the media list.
// Then tags every post with mini-model calls (topic, concept/format, hook style, music guess) from the caption.
// Output: state/onlyindade/posts.csv (one row per post), posts.json, concepts.json (concept ranking).
// Run: requests/deepwatch.json {"user":"onlyindade","limit":1000,"at":"..."} → .github/workflows/deepwatch.yml
import fs from 'node:fs';
import path from 'node:path';
import { chatJSON } from './llm.mjs';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const api = 'https://graph.facebook.com/v23.0';
const token = process.env.FB_ACCESS_TOKEN?.trim();
if (!token) { console.error('FB_ACCESS_TOKEN not set'); process.exit(1); }
const req = (() => { try { return JSON.parse(fs.readFileSync(path.join(ROOT, 'requests/deepwatch.json'), 'utf8')); } catch { return {}; } })();
const user = req.user || 'onlyindade';
const limit = Math.min(+req.limit || 1000, 2000);
const outDir = path.join(ROOT, 'state', user);
fs.mkdirSync(outDir, { recursive: true });

const get = async url => {
  for (let i = 0; i < 4; i++) {
    const r = await (await fetch(url)).json();
    if (!r.error) return r;
    // never print the URL (it carries the token)
    console.log(`  Graph error: ${r.error.message?.slice(0, 160)}`);
    if (/limit|rate|try again|temporar/i.test(r.error.message || '')) { await new Promise(s => setTimeout(s, 20000 * (i + 1))); continue; }
    throw new Error(r.error.message);
  }
  throw new Error('Graph API kept failing');
};
const pages = await get(`${api}/me/accounts?fields=instagram_business_account&access_token=${token}`);
const igUser = (pages.data || []).map(p => p.instagram_business_account?.id).find(Boolean);
if (!igUser) { console.error('No Instagram business account on the token'); process.exit(1); }

// view_count is offered on newer API versions for some media; ask for it, drop it if refused
let FIELDS = 'id,caption,media_type,media_product_type,timestamp,like_count,comments_count,permalink,view_count';
const media = [];
let after = '', followers = null;
while (media.length < limit) {
  const page = Math.min(50, limit - media.length);
  const f = `business_discovery.username(${user}){followers_count,media_count,media.limit(${page})${after ? `.after(${after})` : ''}{${FIELDS}}}`;
  let bd;
  try { bd = (await get(`${api}/${igUser}?fields=${encodeURIComponent(f)}&access_token=${token}`)).business_discovery; }
  catch (e) {
    if (FIELDS.includes('view_count') && /view_count|field/i.test(e.message)) { console.log('  (view_count not available, continuing without it)'); FIELDS = FIELDS.replace(',view_count', ''); continue; }
    if (media.length) { console.log(`  stopping at ${media.length} posts (${e.message.slice(0, 80)}); saving what we have`); break; }
    throw e;
  }
  followers ??= bd.followers_count;
  const data = bd.media?.data || [];
  media.push(...data);
  console.log(`  fetched ${media.length} posts`);
  after = bd.media?.paging?.cursors?.after;
  if (!data.length || !after) break;
  await new Promise(s => setTimeout(s, 4000));   // Dec 22: 900 posts at 1.5 s hit the app's hourly request limit
}

const kind = m => m.media_product_type === 'REELS' ? 'Reel' : m.media_type === 'CAROUSEL_ALBUM' ? 'Carousel' : m.media_type === 'VIDEO' ? 'Video' : 'Photo';
const rows = media.map(m => ({ id: m.id, at: m.timestamp, type: kind(m), likes: m.like_count ?? null, comments: m.comments_count ?? null,
  views: m.view_count ?? null, url: m.permalink, caption: (m.caption || '').slice(0, 700) }));

// tag in batches of 40 (mini tier, cheap)
const TAGS = `You label Instagram posts from @${user}, a Miami local news / culture meme page. For each post (from its caption and type) return:
topic (2-5 words, specific, e.g. "store fight", "Palmetto traffic", "Heat win", "iguana", "old Miami nostalgia"),
concept (the repeatable FORMAT, one of a short consistent vocabulary you reuse across posts, e.g. "phone video of local confrontation", "wild driving clip", "breaking local news headline", "POV relatable meme", "Miami ranking/study", "celebrity in Miami", "nostalgia then-vs-now", "weather/sky clip", "event/concert announcement", "sports moment", "animal sighting", "food/business opening", "giveaway/promo", "question to followers"),
hook (the first-line hook style in 2-4 words, e.g. "POV", "question", "breaking:", "only in dade", "number first", "emoji only"),
music ("likely" if it reads like a meme/vibe Reel usually posted with a song, "unlikely" if it is a news clip with its own audio, "unknown"),
local (true if Miami/South Florida specific).
Return JSON {"items":[{"i":index,"topic":"","concept":"","hook":"","music":"","local":true}]}.`;
for (let s = 0; s < rows.length; s += 40) {
  const batch = rows.slice(s, s + 40);
  const list = batch.map((r, k) => `${k}. [${r.type}] ${r.caption.replace(/\s+/g, ' ').slice(0, 300) || '(no caption)'}`).join('\n');
  try {
    const out = await chatJSON([{ role: 'system', content: TAGS }, { role: 'user', content: list }], 'mini');
    for (const it of out.items || []) { const r = batch[it.i]; if (r) Object.assign(r, { topic: it.topic, concept: it.concept, hook: it.hook, music: it.music, local: it.local }); }
  } catch (e) { console.log(`  tagging batch ${s} failed: ${e.message.slice(0, 120)}`); }
  console.log(`  tagged ${Math.min(s + 40, rows.length)}/${rows.length}`);
}

const score = r => (r.views ?? 0) > 0 ? r.views : (r.likes || 0) + 3 * (r.comments || 0);
const by = new Map();
for (const r of rows) { const c = (r.concept || 'untagged').toLowerCase(); (by.get(c) || by.set(c, []).get(c)).push(r); }
const med = a => { const s = [...a].sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : 0; };
const concepts = [...by.entries()].map(([c, a]) => ({
  concept: c, posts: a.length, share: +(a.length / rows.length * 100).toFixed(1),
  median_likes: med(a.map(r => r.likes || 0)), median_comments: med(a.map(r => r.comments || 0)),
  median_views: a.some(r => r.views) ? med(a.map(r => r.views || 0)) : null,
  types: [...new Set(a.map(r => r.type))].join('/'),
  top: [...a].sort((x, y) => score(y) - score(x)).slice(0, 3).map(r => ({ url: r.url, likes: r.likes, comments: r.comments, views: r.views, line: r.caption.split('\n')[0].slice(0, 120) })),
})).filter(c => c.posts >= 3).sort((a, b) => (b.median_views ?? b.median_likes + 3 * b.median_comments) - (a.median_views ?? a.median_likes + 3 * a.median_comments));

const esc = v => `"${String(v ?? '').replace(/"/g, '""')}"`;
const cols = ['at', 'type', 'views', 'likes', 'comments', 'concept', 'topic', 'hook', 'music', 'local', 'url', 'caption'];
fs.writeFileSync(path.join(outDir, 'posts.csv'), [cols.join(','), ...rows.map(r => cols.map(c => esc(c === 'caption' ? r.caption.split('\n')[0] : r[c])).join(','))].join('\n') + '\n');
fs.writeFileSync(path.join(outDir, 'posts.json'), JSON.stringify({ user, followers, fetched: new Date().toISOString(), rows }, null, 1));
fs.writeFileSync(path.join(outDir, 'concepts.json'), JSON.stringify(concepts, null, 1));
console.log(`done: ${rows.length} posts, ${concepts.length} concepts, views on ${rows.filter(r => r.views).length} posts`);
