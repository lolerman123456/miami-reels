// TruLoader comments (owner, Dec 28: "pinned comments and replies, you do that, not me").
// For every TruLoader post of the last 72 h (Instagram @truloader + the Facebook Page):
//   1. a first comment from the account: the caption's comment question (the APIs cannot PIN a comment; it is the first one).
//   2. short replies to real viewer comments (questions, stories, pushback), written by the mini model from the video's own caption facts.
// Only comment ids are stored (state/tl-engage.json) — never viewers' names or text: the repo is public.
//   node pipeline/tlengage.mjs [hours=72]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const GRAPH = 'https://graph.facebook.com/v23.0';
const PAGE_ID = process.env.TRULOADER_FB_PAGE_ID || '605976209261182';
const HOURS = Number(process.argv[2] || 72), since = Date.now() - HOURS * 3600e3;
const MAX_REPLIES = Number(process.env.TL_MAX_REPLIES || 12);
const clean = s => String(s).replace(/access_token=[^&\s]+/g, 'access_token=***').replace(/EAA[A-Za-z0-9]+/g, '***');
async function graph(p, params = {}, method = 'GET') {
  const u = new URL(`${GRAPH}/${p}`);
  const body = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) (method === 'GET' ? u.searchParams : body).set(k, v);
  const j = await (await fetch(u, method === 'GET' ? {} : { method, body })).json().catch(() => ({}));
  if (j.error) throw new Error(clean(`${p.split('?')[0]}: ${j.error.message}`).slice(0, 240));
  return j;
}
const SF = path.join(ROOT, 'state', 'tl-engage.json');
const st = fs.existsSync(SF) ? JSON.parse(fs.readFileSync(SF, 'utf8')) : {};
st.first ||= {}; st.replied ||= []; st.skipped ||= [];
const done = new Set([...st.replied, ...st.skipped]);

// our captions (facts for the replies + the comment question)
const ours = [];
for (const f of fs.readdirSync(path.join(ROOT, 'explainers')).filter(f => f.endsWith('.json'))) {
  try { const e = JSON.parse(fs.readFileSync(path.join(ROOT, 'explainers', f), 'utf8')); if (e.brand === 'truloader' && e.caption) ours.push(e); } catch {}
}
const norm = s => (s || '').toLowerCase().replace(/[^a-z0-9 ]/g, '').replace(/\s+/g, ' ').trim();
const match = cap => ours.find(o => norm(cap).slice(0, 30) && norm(cap).startsWith(norm(o.caption.split('\n')[0]).slice(0, 30)));
const question = cap => {
  const body = cap.split(/\n\s*•/)[0].split('\n').map(l => l.trim()).filter(Boolean);
  return [...body].reverse().find(l => l.endsWith('?') && l.length < 140) || '';
};

let chatJSON = null;
if (process.env.OPENAI_API_KEY) ({ chatJSON } = await import('./llm.mjs'));
const SYSTEM = `You run the comments for TruLoader, a trucking media page (animated videos about the trucking rules drivers get wrong).
You get the video's caption (the facts) and ONE viewer comment. Decide whether to reply and write the reply.
Reply to: questions, a driver's own story, pushback or a correction, "didn't know that", jokes worth a short laugh back.
Do NOT reply (reply ""): spam, links, scams, bots, insults or hate, politics, emoji-only or one-word comments, anything sexual, anything about a private person.
Reply rules: 1 or 2 short sentences, under 28 words, plain trucker-to-trucker voice, no hashtags, at most one emoji, never "Great question".
Facts only from the caption or plain, well-known FMCSA rules; if unsure or it depends on the state or company, say so and point them to FMCSA or their safety dept. Never give legal advice, never promise anything, never invent numbers, never argue.
If they say the video is wrong and they may be right, thank them and say you'll double-check. Don't mention TruLoader unless they ask about it (then: "It's free to search: all your load boards in one, link in bio"; the optional Pro plan only adds extra features; never say DAT or Truckstop are included).
Return JSON {"reply": "..."} (empty string to skip).`;
async function writeReply(cap, text) {
  if (!chatJSON) return '';
  const j = await chatJSON([{ role: 'system', content: SYSTEM }, { role: 'user', content: `CAPTION:\n${cap.split(/\n\s*•/)[0]}\n\nCOMMENT:\n${text.slice(0, 500)}` }], 'mini');
  return String(j.reply || '').trim().slice(0, 220);
}

const user = process.env.TRULOADER_FB_TOKEN; if (!user) throw new Error('TRULOADER_FB_TOKEN missing');
const pages = await graph('me/accounts', { fields: 'id,access_token,instagram_business_account{id,username}', limit: '100', access_token: user }).catch(() => ({ data: [] }));
const page = (pages.data || []).find(p => p.id === PAGE_ID); const ptoken = page?.access_token || user;
const igAcc = (pages.data || []).map(p => p.instagram_business_account).find(a => a?.username === 'truloader');
let replies = 0; const report = [];

async function handle(kind, postId, cap, list, firstPost, replyTo) {
  const o = match(cap); const full = o?.caption || cap;
  if (!st.first[postId]) {
    const q = question(full);
    if (q) { try { const r = await firstPost(q); st.first[postId] = r.id || true; report.push(`${kind} first comment on ${o?.id || postId}`); } catch (e) { report.push(`${kind} first comment failed: ${e.message}`); st.first[postId] = 'failed'; } }
  }
  for (const c of list) {
    if (done.has(c.id) || c.mine || c.answered) continue;
    if (replies >= MAX_REPLIES || !chatJSON) return;   // no OpenAI (key or credits): leave the comment for a later run
    try {
      const msg = await writeReply(full, c.text || '');
      if (!msg) { st.skipped.push(c.id); done.add(c.id); continue; }
      await replyTo(c.id, msg); st.replied.push(c.id); done.add(c.id); replies++;
    } catch (e) { report.push(`${kind} reply failed: ${e.message.split('\n')[0]}`); if (/credits|OpenAI/i.test(e.message)) chatJSON = null; }
  }
}

if (igAcc) {
  try {
    const j = await graph(`${igAcc.id}/media`, { fields: 'id,caption,timestamp', limit: '25', access_token: user });
    for (const m of j.data || []) {
      if (Date.parse(m.timestamp.replace(/([+-]\d\d)(\d\d)$/, '$1:$2')) < since) continue;
      const cs = await graph(`${m.id}/comments`, { fields: 'id,text,username,replies{username}', limit: '50', access_token: user }).catch(e => (report.push(`ig comments: ${e.message}`), { data: [] }));
      const list = (cs.data || []).map(c => ({ id: c.id, text: c.text, mine: c.username === 'truloader', answered: (c.replies?.data || []).some(r => r.username === 'truloader') }));
      await handle('ig', m.id, m.caption || '', list,
        q => graph(`${m.id}/comments`, { message: q, access_token: user }, 'POST'),
        (cid, msg) => graph(`${cid}/replies`, { message: msg, access_token: user }, 'POST'));
    }
  } catch (e) { report.push(`instagram: ${e.message}`); }
} else report.push('Instagram @truloader not visible to the token');

try {
  const j = await graph(`${PAGE_ID}/video_reels`, { fields: 'id,description,created_time', limit: '25', access_token: ptoken });
  for (const v of j.data || []) {
    if (Date.parse(v.created_time) < since) continue;
    const cs = await graph(`${v.id}/comments`, { fields: 'id,message,from{id},comments{from{id}}', limit: '50', access_token: ptoken }).catch(e => (report.push(`fb comments: ${e.message}`), { data: [] }));
    const list = (cs.data || []).map(c => ({ id: c.id, text: c.message, mine: c.from?.id === PAGE_ID, answered: (c.comments?.data || []).some(r => r.from?.id === PAGE_ID) }));
    await handle('fb', v.id, v.description || '', list,
      q => graph(`${v.id}/comments`, { message: q, access_token: ptoken }, 'POST'),
      (cid, msg) => graph(`${cid}/comments`, { message: msg, access_token: ptoken }, 'POST'));
  }
} catch (e) { report.push(`facebook: ${e.message}`); }

st.replied = st.replied.slice(-3000); st.skipped = st.skipped.slice(-3000);
fs.mkdirSync(path.dirname(SF), { recursive: true }); fs.writeFileSync(SF, JSON.stringify(st, null, 1) + '\n');
console.log(`replies posted: ${replies}`); for (const r of report) console.log(clean(r));
