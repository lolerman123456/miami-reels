import { chatJSON } from './llm.mjs';
// Write the next map Reel: an informational South Florida explainer (no jokes, no fake rankings).
// 1. plan  — pick a topic + which sources to pull (news, Wikipedia articles, Zillow rent data)
// 2. write — a script that may ONLY use facts from those sources, with exact coordinates for each place
// 3. check — a fact-checker removes any number/claim not in the sources
import fs from 'node:fs';
import path from 'node:path';
import { ROOT, readJSON, writeJSON } from './util.mjs';
import { fetchNews, searchNews, fetchArticles } from './news.mjs';
import { wikiArticle, rentFacts } from './facts.mjs';
import { STYLE, REMINDER, toneLines, sanitize, memeTells, HANDLES_RULE, cleanCollabs } from './style.mjs';

const FORMATS = `FORMATS (pick the one that fits the best available material). OWNER'S RULE: default to what's UPCOMING or HAPPENING
RIGHT NOW that people can go to, eat, see or use (events, parties, concerts, openings, deals, free things, guides with prices and
dates), ending with a tag-a-friend question. These get shared; the account's best Reel was an upcoming-events list. History and
crime stories only rarely, when the owner asks.
- EVENTS / GUIDE (preferred): 4–5 specific things happening soon (or places to go) with exact dates, times, prices and venues.
  Each item scene = what + when + where + price, in 2–4 SHORT separate sentences (max ~12 words each), e.g. "Monday night, it's
  free. Bingo After Dark at the Improv in Dania Beach. Just RSVP." Never pad an item with background (acreage, founding year,
  a mall's history, redevelopment plans): if a place has no event with a date, drop it and use fewer items (3 is fine).
  Never use Wikipedia trivia in an event item (a city's population/census, a team's titles, an arena's capacity): only the event itself.
  Every item needs its own day/date; an item without a date ("on view in October", "this season") is dropped.
  Outro = one short, real question ending in "?" ("Which one are you hitting first?"), then the tag-a-friend line.
  Hook = one or two short punchy sentences ("Here's everything happening in South Florida this week. And we're starting with the free stuff.").
  Owner-approved hook styles (Oct 4): "5 THINGS TO DO IN SOUTH FLORIDA THIS WEEKEND", "SOUTH FLORIDA CONCERTS YOU'LL REGRET MISSING THIS MONTH",
  "THE PARTIES NOBODY'S TELLING YOU ABOUT", "WHERE SOUTH FLORIDA IS GOING OUT THIS FRIDAY", "CHEAPEST NIGHTS OUT THIS WEEK (UNDER $20)",
  "SAVE THIS: EVERY BIG EVENT COMING TO SOUTH FLORIDA IN <MONTH>", "TOP 5 HALLOWEEN PARTIES IN SOUTH FLORIDA + WHAT TO WEAR TO EACH".
  Weekly stats (Oct 26): the most-shared Reels were weekend/holiday plan guides that open with the FREE stuff (block parties, free
  Halloween events: 300+ reach, 9–11 shares); single-venue Reels (one museum, one stadium) and lists without dates did worst.
  Also: new restaurant openings, concerts, festivals, pop-ups. Say "South Florida" or "Florida", not "Miami", unless the place is actually in Miami (owner, Oct 4).
- STORY (preferred): a true, gripping story tied to ONE real South Florida place people can see on the map. Famous people who
  lived or died there, crimes and how they were solved, disasters, scandals, mysteries, celebrity mansions, record-breaking
  moments, weird history. Hook with a curiosity question the place answers, e.g. "Did you know one of the world's greatest
  designers was killed on these steps?" (Versace mansion, Ocean Drive), then tell the story in order: who, what happened,
  what happened next, what the place is now. Respectful and factual about deaths and crimes.
- NEW BUILD: something being built, approved or opening in South Florida (tallest towers, stadiums, stations, bridges, big
  projects). What it is, where, how tall/big/expensive, when it opens, what was there before, what it changes.
- HISTORY: the real story of one place (a landmark, island, building, neighborhood, road). How it started, key moments, what it is now.
- DID YOU KNOW: 4–5 genuinely surprising facts about one city, neighborhood or landmark.
- RENT CHECK: what typical rent costs right now in 4–5 South Florida cities/ZIPs vs a year ago, 5 years ago and 2015 (Zillow data).
- BY THE NUMBERS: one big place or system (PortMiami, MIA, Brightline, the Everglades, I-95, a stadium) told through its numbers.
- TOP LIST (only when the owner asks for a top 5 / ranking / "cheapest", "most expensive" list): exactly 5 items counted
  down from #5 to #1, each item a specific real place (a named city, neighborhood or property, never a vague "Miami").
  Rank by a real number from the sources when there is one (price, rent, crime rate). When the owner's ranking is a
  matter of taste (e.g. "most attractive people"), pick specific, unexpected real cities and present them as a straight
  countdown with no disclaimers, and back each pick with REAL facts about that city (what's there, population, beaches,
  nightlife, gyms, a university, events). Never invent a study, survey, poll, score or statistic to justify a pick.
- CASE FILE: a true crime, mystery or dark-history story (unsolved murders, serial killers, disappearances, what was found
  somewhere). Tell it in order with names of convicted/public figures, dates and places, what investigators found, and
  where it stands now. Factual and respectful to victims; no gore; never name private people who aren't in the sources;
  never state as fact a guilt that was never proven.`;

const NARRATOR = `WHO IS TALKING
A South Florida local who knows a lot about the area, talking to camera like a good explainer video. Clear, calm,
conversational, informative. No roasting, no hype, no meme jokes. Interesting, specific information said normally, with the
occasional dry line that comes straight out of a fact.

HOW IT SOUNDS
- Plain spoken English, contractions, normal sentences. Like explaining something cool to a friend.
- Go in depth: every scene gives real substance — a number, a date, a name, a before/after, a comparison that makes the number
  feel real ("that's taller than anything in Florida", "that's about seven hundred dollars more than five years ago").
- Flow like a story: context → the interesting fact → why it matters or what it means for people who live here.
- HOOK (first 3 seconds): a curiosity question the video answers (\"Did you know one of the world's greatest designers died here?\") or the single most surprising real fact, e.g. "This tower going up in downtown Miami
  is about to be the tallest building in Florida." / "Rent in Brickell is up over fourteen hundred dollars since 2015."
- Outro: a real question people will answer in the comments (would you live there, did you know this, what should we cover next).

FACTS — THE MOST IMPORTANT RULE
- Use ONLY facts that appear in the SOURCES you're given. Never invent a number, date, height, price, name or quote.
- If a source says "about" or "planned", keep that wording. If you're not sure, leave it out.
- Never mention "sources" in the script; state facts plainly like a person who knows them.
- Talk like a person: short separate sentences, never one long run-on sentence with colons and stacked clauses.
- Numbers are spoken as words in "text" ("one thousand forty-nine feet", "three thousand eight hundred dollars a month").

BANNED — sounds like AI: "It's not X, it's Y", "That's not X, that's Y", "If not X, then Y", "X isn't just Y",
"The result? …", "Here's the thing", "Let's be real", "Picture this", "Imagine", "Welcome to", "Plot twist", em-dashes,
triples, neat morals, and these words: vibes, iconic, hidden gem, paradise, bustling, nestled, "in the heart of", game-changer,
"a testament to", "boasts", "stands as", literally, absolutely, ultimate.`;

const FORMAT = `FORMAT
- Scenes: hook, then 3–5 "item" scenes (each one place or one fact), then outro. No ranks, except TOP LIST: exactly 5 items
  with "rank": 5,4,3,2,1 in that order (say "number five", … "and number one").
- LENGTH: 140–190 spoken words total (≈55–70 seconds); TOP LIST 170–230. Hook 12–26 words. Items 25–45 words each. Outro 8–16 words.
- Go deep: every item has at least one hard number or date and one specific detail (a name, a street, what it sold for, who
  built it, what happened next). No filler, no repeating the same kind of joke, no generic lines.
- "stats" (items): 1–2 key numbers from the sources that the narrator says in that scene, shown as big counting-up cards:
  [{"value": "$173M" | "1,100 TONS" | "28 YEARS" | "+61%", "label": "≤22 chars, what it is"}]. Only numbers in the sources.
- "source" (items): short name of where that scene's facts come from ("Miami Herald", "Wikipedia", "Zillow", "FBI").
- "hit" (optional, 1–2 per video, dramatic moments only): "explosion" (a huge reveal), "crash" (a crime, a collapse, a
  shock). Leave it out otherwise.
- "text" = exactly what the narrator says. "caption" = same line for the screen (digits, $, ft). Include caption when they differ.
- On-screen: "overlay" = place name in caps (≤18 chars). "badge" = the key stat for that scene, ≤14 chars
  ("1,049 FT", "$3,831/MO", "OPENS 2028", "BUILT 1925", "+61% SINCE '15"). "sub" = ≤26-char line of context.

LOCATIONS: real Florida spots (South Florida preferred). When a source gives coordinates for a place, use EXACTLY those. Otherwise give the accurate
lat/lon of the exact building/landmark. h = aim height in meters (towers 60–150, low areas 5–20).

SHOTS: type is dive (hook only), flyto, orbit, push, zoomin, pullout (outro only). flyto = the camera zooms out from the
previous scene's place and flies fast to this one, then circles slowly: use it for most items that are a different place
than the previous scene (not for the first item after the hook if it is the same place). range: 500–900 low-rise/beaches,
1400–1800 high-rise skylines (Brickell, Downtown, Sunny Isles, Fort Lauderdale beach — closer puts the camera inside buildings),
1500–2500 wide areas/highways. pitch -25 to -40 (-32 or steeper near skyscrapers). Vary heading 0–359. Orbit: add degrees (50–120) and dir (1 or -1).

OUTPUT strictly this JSON:
{
  "title": "…",
  "sources": ["outlet or Wikipedia article or 'Zillow Observed Rent Index'", …],
  "collaborators": ["handles from the COLLABORATORS list, or empty"],
  "igCaption": "ONE punchy line in the style of the reference account (≤110 chars, plain words, 0–1 emoji; never mention, tag or @ any other account), then for events one short line with the date, venue and price, then exactly 4 hashtags",
  "scenes": [
    { "kind": "hook", "text": "…", "overlay": ["LINE 1 ≤18 chars", "LINE 2 ≤18 chars"], "emojis": ["4 emojis"],
      "location": {"name": "…", "lat": 0, "lon": 0, "h": 0}, "shot": {"type": "dive", "range": 1600, "pitch": -32, "heading": 200} },
    { "kind": "item", "text": "…", "caption": "…", "overlay": "PLACE", "badge": "KEY STAT", "sub": "…", "emoji": "1 emoji",
      "stats": [{"value": "…", "label": "…"}], "source": "…", "location": {…}, "shot": {"type": "flyto", "range": 800, "pitch": -32, "heading": 140, "degrees": 40, "dir": 1} },
    …,
    { "kind": "outro", "text": "…", "overlay": "SHORT CTA + EMOJI", "sub": "…", "location": {…}, "shot": {"type": "pullout", …} }
  ]
}`;

const CHECKER = `You are a fact-checker for a short informational video. You get SOURCES and a draft script (JSON).
For every claim in "text", "caption", "badge", "sub", "overlay" and "igCaption" — especially every number, date, height, price,
ranking ("tallest", "first", "biggest") and name — confirm it is supported by the SOURCES.
- Supported: keep it (match the source's exact number; keep hedges like "about", "planned", "expected").
- Not supported or contradicted: fix it to what the source says, or remove it and smooth the sentence.
- NEVER mention sources, "sourced", "these sources", "based on", "according to the data" in text/caption — the viewer never sees the sources. Just state the fact plainly, or cut it.
- Keep the voice normal and conversational; cut quirky lists or personification jokes; one dry fact-based line is fine. Keep all JSON fields (including rank, stats, source, hit), locations and shots. Every "stats" value must match the sources exactly, else fix or drop that stat. Keep 140–190 spoken words (TOP LIST up to 230). If the hook is the owner's line, keep its wording and only fix a fact the sources contradict.
Return ONLY the corrected JSON, plus a field "removed": ["short notes of anything you had to fix or cut"].`;

// AI-sounding sentence shapes (checked on the spoken script; any hit → rewrite). Also used by carousel.mjs.
const AI_TELLS = [
  /\b(it|that|this)(['’]s| is) not\b[^.!?]{0,60}[,;—-]\s*(it|that|this)(['’]s| is)\b/i,
  /\b(it|that|this)(['’]s| is)n['’]t\b[^.!?]{0,60}[,;—-]\s*(it|that|this)(['’]s| is)\b/i,
  /\bisn['’]t just\b/i, /\bif not\b[^.!?]{0,40},\s*then\b/i, /\bnot because\b[^.!?]{0,60}\bbut because\b/i,
  /\bless \w+[^.!?]{0,30}\bmore \w+/i, /\b(the (result|catch|worst part|best part|twist))\?/i,
  /\b(plot twist|spoiler|one word|picture this|here['’]s the thing|let['’]s be (real|honest)|welcome to|and honestly\?)/i, /—/,
];
export const aiTells = text => AI_TELLS.filter(r => r.test(text)).map(r => (text.match(r) || [''])[0]);

export const BANNED = /\b(vibes?|iconic|hidden gem|paradise|bustling|nestled|in the heart of|whether you're|let's dive|buckle up|faint of heart|it's giving|main character|npcs?|emotional damage|lives rent free|chaos|chaotic|unhinged|hits different|literally|absolutely|ultimate|real mvp|let that sink in|no cap|game[- ]changer|a testament to|boasts|stands as)\b/i;

export async function generateEpisode({ topic, hook, num: forcedNum } = {}) {
  const epRoot = path.join(ROOT, 'episodes');
  const existing = fs.existsSync(epRoot) ? fs.readdirSync(epRoot).filter(d => fs.existsSync(path.join(epRoot, d, 'episode.json'))).sort() : [];
  const past = existing.map(d => readJSON(path.join(epRoot, d, 'episode.json')).title);
  // items from the last 3 Reels (owner, Oct 5: Superblue/Brightline showed up in 3 Reels in a row) — never repeat them
  const recentItems = [...new Set(existing.slice(-3).flatMap(d => (readJSON(path.join(epRoot, d, 'episode.json')).scenes || []).filter(x => x.kind === 'item').map(x => x.overlay).filter(Boolean)))];
  const AVOID = recentItems.length ? `\nAlready covered in the last 3 Reels — do NOT use these places/events again: ${recentItems.join(', ')}\n` : '';
  // a batch of runs at once passes its own number so two runs never share an episode id
  const num = forcedNum ? String(forcedNum).padStart(3, '0') : String(Math.max(0, ...existing.map(d => parseInt(d, 10) || 0)) + 1).padStart(3, '0');
  const HOOK = hook ? `\nOWNER'S HOOK — the hook scene's "text" must be this line, word for word (finish a "starting with…" line with the first item's name). Only change a word if a fact in it is contradicted by the sources:\n"${hook}"\n` : '';

  // 1. plan
  const local = await fetchNews('local', { hours: 72, max: 50 }).catch(() => []);
  // owner, Dec 8: events for every niche across all of Florida, not only South Florida nightlife
  const QS = ['Florida tech conference OR meetup OR hackathon December', 'Orlando events this weekend', 'Tampa events this weekend', 'Florida festival December 2026', 'Jacksonville OR Gainesville OR Tallahassee events this week', 'Florida food festival OR market OR car show', 'Miami tech week OR startup event'];
  const extra = (await Promise.all(QS.sort(() => Math.random() - 0.5).slice(0, 4).map(q => searchNews(q, { days: 10, max: 8 }).catch(() => [])))).flat();
  const news = [...local, ...extra].slice(0, 90);
  const plan = await chat([{ role: 'system', content: `You plan informational Instagram Reels for @getnearapp, a South Florida account.\n\n${FORMATS}\n\n` +
    // owner, Oct 29: "from now on we're strictly saying social parties or stuff or clubs in Miami or South Florida for the map Reels"
    'OWNER, Dec 21 (overrides the Florida-wide rule below): MIAMI / MIAMI-DADE ONLY, one specific thing per Reel (one event, opening or Miami moment), and NEVER the same topic or a weekly roundup/"holiday plans this week" guide again (12 of those flopped Dec 18-21); it must differ from every Reel in the last 7 days. ' + 'Pick ONE topic people would send to a friend. UPCOMING EVENTS FOR EVERY NICHE ACROSS ALL OF FLORIDA (owner, Dec 8: "don\'t do just clubs or parties, do tech events, events for all niches, Florida as a whole"): rotate between niches so back-to-back Reels differ — tech and startup meetups, AI/crypto conferences, hackathons, business and networking events, career fairs, art and design, food and wine festivals, markets, fitness/run clubs and races, sports games, gaming and anime cons, car shows, comedy, music and concerts, festivals, family and holiday events, college events, nightlife only sometimes — anywhere in Florida (Miami, Fort Lauderdale, West Palm, Orlando, Tampa, St. Pete, Jacksonville, Gainesville, Tallahassee…), with dates, prices, venues, from the headlines. Name the city. Never news, crime, history, real estate, prices or infrastructure. EVERY event must still be ahead of today (dates on or after today); never a holiday or event that already happened (Nov 4: a Día de los Muertos Reel went out two days after it ended). ' +
    'Don\'t repeat past videos. Return JSON: {"format":"…","angle":"one sentence","wikipedia":["up to 5 exact English Wikipedia article titles to pull facts from"],' +
    '"rent":["up to 12 South Florida city names or 5-digit ZIPs for Zillow rent data, only for rent/cost topics"],"news":[indexes of the relevant headlines],' +
    '"search":["up to 4 Google News searches for facts the other sources will not have: recent sales, events, crime data, case updates"]}' },
    { role: 'user', content: `Today: ${new Date().toDateString()}\n${topic ? `The account owner asked for: ${topic}\n` : ''}${HOOK}${AVOID}` +
      `Past videos:\n${past.map(t => '- ' + t).join('\n') || '(none)'}\n\nRecent Florida headlines and event listings:\n${news.map((n, i) => `${i}. ${n.source} — ${n.title}${n.summary ? ' — ' + n.summary : ''}`).join('\n')}` }], 'mini');
  console.log(`  plan: [${plan.format}] ${plan.angle}`);

  // 2. gather sources
  const sources = [];
  for (const i of plan.news || []) if (news[i]) sources.push(`NEWS (${news[i].source}, ${new Date(news[i].date).toDateString()}): ${news[i].title}${news[i].summary ? ' — ' + news[i].summary : ''}`);
  for (const t of (plan.wikipedia || []).slice(0, 5)) {
    const w = await wikiArticle(t).catch(e => { console.log(`  (wikipedia "${t}": ${e.message})`); return null; });
    // event/guide Reels: Wikipedia only for map coordinates — its text became filler (census counts, titles won) on Oct 5
    if (w && /EVENTS|GUIDE/i.test(plan.format || '')) { if (w.lat) sources.push(`LOCATION "${w.title}" — coordinates ${w.lat}, ${w.lon} (for the map only)`); }
    else if (w) sources.push(`WIKIPEDIA "${w.title}"${w.lat ? ` — coordinates ${w.lat}, ${w.lon}` : ''}:\n${w.text}`);
  }
  for (const q of (plan.search || []).slice(0, 4)) {
    const hits = await searchNews(q, { days: 400, max: 12 }).catch(() => []);
    hits.forEach(n => sources.push(`NEWS (${n.source}, ${new Date(n.date).toDateString()}): ${n.title}`));
  }
  // events/guides need real listings (names, dates, venues, prices): headlines alone make the fact-check strip everything
  if (/EVENT|GUIDE/i.test(plan.format || '')) (await fetchArticles('events', { days: 14, max: 10, chars: 1800 }).catch(() => []))
    .forEach(a => sources.push(`ARTICLE (${a.source}, ${new Date(a.date).toDateString()}): ${a.title}\n${a.body}`));
  if (plan.rent?.length) (await rentFacts(plan.rent).catch(e => { console.log(`  (rent data: ${e.message})`); return []; })).forEach(r => sources.push(`RENT DATA: ${r}`));
  console.log(`  sources: ${sources.length} (${sources.map(s => s.split(/[:\n]/)[0]).join('; ').slice(0, 300)})`);
  if (!sources.length) throw new Error('No sources found for the planned topic');
  const SOURCES = `SOURCES (the only facts you may use):\n\n${sources.join('\n\n')}`;

  // 3. write → fact-check, retry on AI-sounding copy or bad length
  let episode;
  for (let attempt = 1; attempt <= 3; attempt++) {
    const draft = await chat([{ role: 'system', content: `${NARRATOR}\n\n${STYLE}\n\n${toneLines()}\n\n${HANDLES_RULE()}\n\n${FORMAT}` },
      { role: 'user', content: `Format: ${plan.format}\nAngle: ${plan.angle}\n${topic ? `Owner's request: ${topic}\n` : ''}${HOOK}${AVOID}\n${SOURCES}\n\nWrite the episode.\n${REMINDER}` }]);
    episode = sanitize(await chat([{ role: 'system', content: `${CHECKER}\n\n${STYLE}` }, { role: 'user', content: `${SOURCES}\n\nDRAFT:\n${JSON.stringify(draft)}\n\n${REMINDER}` }], 'mini'));
    if (episode.removed?.length) console.log(`  fact-check fixed: ${episode.removed.join(' | ').slice(0, 400)}`);
    const spoken = (episode.scenes || []).map(s => s.text).join(' ');
    const checked = (episode.scenes || []).filter((s, i) => !(hook && i === 0)).map(s => s.text).join(' '); // the owner's own hook is never rewritten
    const words = spoken.split(/\s+/).length;
    try { validate(episode); } catch (e) { console.log(`  attempt ${attempt}: ${e.message}`); continue; }
    const bad = checked.match(BANNED) || checked.match(/\b(sourced|these sources|the sources|based on (the|these) (sources|data))\b/i); const tells = [...aiTells(checked), ...memeTells(checked)];
    if ((bad || tells.length) && attempt < 3) { console.log(`  attempt ${attempt}: sounds like AI (${[bad?.[0], ...tells].filter(Boolean).join(' | ')}) — rewriting`); continue; }
    const top = /TOP/i.test(plan.format || '');
    if ((words < 120 || words > (top ? 250 : 210)) && attempt < 3) { console.log(`  attempt ${attempt}: ${words} words — rewriting`); continue; }
    console.log(`  script: ${words} words`);
    break;
  }
  // last resort: park any scene with a bad location on the nearest good one instead of failing the run
  const good = episode.scenes?.find(s => inFlorida(s.location)) || { location: { name: 'Downtown Miami', lat: 25.7743, lon: -80.1937, h: 90 } };
  if (good) for (const s of episode.scenes) if (!inFlorida(s.location)) { console.log(`  (moved "${s.location?.name || s.location}" camera to ${good.location.name})`); s.location = { ...good.location }; if (s.shot && s.shot.range < 1400) s.shot.range = 1600; }
  validate(episode);
  delete episode.removed;
  episode.collaborators = cleanCollabs(episode.collaborators);
  if (!/TOP/i.test(plan.format || '')) for (const s of episode.scenes) delete s.rank;
  // flyto needs a different previous place; otherwise a normal arrival
  episode.scenes.forEach((s, i) => {
    const p = episode.scenes[i - 1]?.location;
    if (s.shot?.type === 'flyto' && (!p || (Math.abs(p.lat - s.location.lat) < 0.002 && Math.abs(p.lon - s.location.lon) < 0.002))) s.shot.type = 'arrive';
    if (s.stats && !Array.isArray(s.stats)) delete s.stats;
    if (s.hit && !['explosion', 'crash', 'impact'].includes(s.hit)) delete s.hit;
  });
  episode.format = plan.format;
  await nearMention(episode, plan);
  // events/guides do best with a trending sound → they go to the owner's Buffer instead of auto-posting (pipeline/buffer.mjs)
  if (/EVENT|GUIDE/i.test(plan.format || '')) {
    episode.music = episode.tiktok = true;
    // the owner posts these: OpenAI's voice reads questions like questions (Kokoro keeps them flat)
    episode.voice ??= { provider: 'openai', voice: 'ash' };
  }
  const credit = (episode.sources || []).length ? `\n\nSources: ${episode.sources.join(', ')}` : '';
  // max 4 hashtags
  let n = 0; episode.igCaption = (episode.igCaption || '').replace(/#\w+/g, t => (++n <= 4 ? t : '')).replace(/[ \t]+$/gm, '').trim();
  const cap = episode.igCaption || ''; const h = cap.search(/(^|\s)#\w/);
  episode.igCaption = h >= 0 ? `${cap.slice(0, h).trim()}${credit}\n\n${cap.slice(h).trim()}` : cap + credit;

  const slug = episode.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40);
  episode.id = `${num}-${slug}`;
  const dir = path.join(epRoot, episode.id);
  writeJSON(path.join(dir, 'episode.json'), episode);
  console.log(`✔ New episode: ${episode.title} → ${path.relative(ROOT, dir)}`);
  for (const s of episode.scenes) console.log(`   ${s.kind}${s.badge ? ' [' + s.badge + ']' : ''}: ${s.text}`);
  return dir;
}

// Owner's rule (Oct 1): every Reel (never crime/tragedy) carries one quiet NEAR mention (the app shows you who walked
// past you during the day). It must CONNECT to the topic in one well-built sentence (a real comparison or link, e.g. money
// you never knew was yours ~ people you pass every day without noticing), never a bolted-on "if you see someone, download
// NEAR". It goes BEFORE the outro's last sentence so the video still ends on the call to action, not on the app.
async function nearMention(episode, plan) {
  if (/CASE FILE|CRIME|STORY/i.test(plan.format || '')) return;
  const outro = episode.scenes.find(s => s.kind === 'outro');
  if (!outro) return;
  try {
    const r = await chat([{ role: 'system', content: 'You write ONE sentence for the outro of a South Florida Reel that mentions the NEAR app, which shows you the people who walked past you during the day — the sentence must make the whole concept clear (someone you saw but never talked to → NEAR shows you who they were), e.g. for a party Reel: "Saw someone at the party and never got their name? That is exactly what NEAR is for.". The sentence must genuinely connect the video topic to what NEAR does through a real parallel or link (for example, for a video about unclaimed money: "Most of what is yours in this city goes unnoticed, like money sitting in a state account or the people you cross paths with every day, and that second one is what NEAR is for."). Owner, Dec 6: "bake NEAR more into each video" — make it a clear, confident pitch, not a whisper: name NEAR, say what it does, and end with a soft call to action like "get NEAR before you go out tonight" or "it is free on the App Store". No hype words, no emojis, numbers as words, 18–34 words, one complete sentence (not a run-on). If the topic is serious, sad or about crime, reply SKIP. Reply JSON {"line":"…"} or {"line":"SKIP"}.' },
      { role: 'user', content: `Title: ${episode.title}\nOutro so far: ${outro.text}` }], 'mini');
    const line = String(r.line || '').trim();
    if (!line || /^SKIP/i.test(line) || line.split(/\s+/).length > 38) return;
    // keep the outro's final sentence (the call to action) last
    const insert = t => {
      const parts = t.trim().match(/[^.!?]+[.!?]+["')]*\s*/g) || [t.trim()];
      const last = parts.length > 1 ? parts.pop() : '';
      return `${parts.join('').trim()} ${line} ${last}`.replace(/\s+/g, ' ').trim();
    };
    outro.text = insert(outro.text);
    if (outro.caption) outro.caption = insert(outro.caption);
    console.log(`  NEAR mention: ${line}`);
  } catch (e) { console.log(`  (NEAR mention skipped: ${e.message.slice(0, 80)})`); }
  // owner, Oct 4: also a very subtle one in the MIDDLE of event/party/nightlife Reels, so viewers catch the concept
  // ("if you're at the party, open your phone and see who's on NEAR") — one short aside tacked onto a middle item
  
  const items = episode.scenes.filter(s => s.kind === 'item');
  // owner, Dec 6: NEAR in more of the video — an aside on two items (second and second-to-last), not just one
  // owner, Dec 8: "subtly say it a lot" — an aside on every other item
  for (const mid of [...new Set(items.filter((_, i) => i % 2 === 1 || i === items.length - 2))]) {
  try {
    const r = await chat([{ role: 'system', content: 'Write ONE very short spoken aside (8–16 words) for the middle of a Florida events Reel, tacked onto this item, that subtly plants the NEAR app (it shows you the people who were at the same place as you). It must sound natural and specific to this item, like a friend tip, e.g. "If you go, open NEAR and see who else is in the room." or "Lock eyes with someone there? They might be on NEAR." No "download", no hype, no emojis, numbers as words. Reply JSON {"line": "…"}.' },
      { role: 'user', content: `Reel: ${episode.title}\nThis item: ${mid.text}` }], 'mini');
    const aside = String(r.line || '').trim();
    if (!aside || aside.split(/\s+/).length > 18 || !/NEAR/.test(aside) || /NEAR/.test(mid.text)) continue;
    mid.text = `${mid.text.trim()} ${aside}`;
    if (mid.caption) mid.caption = `${mid.caption.trim()} ${aside}`;
    console.log(`  NEAR aside: ${aside}`);
  } catch (e) { console.log(`  (NEAR aside skipped: ${e.message.slice(0, 80)})`); }
  }
}

async function chat(messages, tier = 'write') {
  return chatJSON(messages, tier); // pipeline/llm.mjs (low reasoning effort, usage logged)
}

const inFlorida = l => l && l.lat > 24.3 && l.lat < 31.1 && l.lon > -87.7 && l.lon < -79.8;

function validate(ep) {
  if (!ep?.title || !Array.isArray(ep.scenes) || ep.scenes.length < 4) throw new Error('Bad episode: ' + JSON.stringify(ep).slice(0, 300));
  for (const s of ep.scenes) {
    const { lat, lon } = s.location || {};
    if (!inFlorida(s.location)) throw new Error(`Location outside Florida: ${JSON.stringify(s.location)}`);
    if (!s.text || !s.shot?.type) throw new Error('Scene missing text/shot: ' + JSON.stringify(s));
  }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const arg = n => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : null; };
  await generateEpisode({ topic: arg('--topic'), hook: arg('--hook'), num: arg('--num') });
}
