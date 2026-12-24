// Carousel posts (+ a story teaser for each): write → render JPEG slides → post.
//   node pipeline/carousel.mjs brief|news|world|feature [--dry-run] [--topic "..."]
// brief = morning South Florida news, world = US + world tonight, feature = rotating culture/opinion/follow-up post.
import fs from 'node:fs';
import path from 'node:path';
import puppeteer from 'puppeteer';
import { ROOT, readJSON, writeJSON, step } from './util.mjs';
import { fetchNews, searchNews, fetchArticles, fetchViral } from './news.mjs';
import { getPhoto, newPost } from './photos.mjs';
import { chatJSON } from './llm.mjs';
import { aiTells, BANNED } from './generate.mjs';
import { wikiArticle, rentFacts, gasFacts } from './facts.mjs';
import { referenceBlock } from './reference.mjs';
import { STYLE, REMINDER, toneLines, sanitize, memeTells, HANDLES_RULE, cleanCollabs } from './style.mjs';
import { HOOK_RULES, WRITING_RULES } from './hookrules.mjs';

const HANDLE = '@getnearapp';
const TAGS = ['#miami', '#miamidade', '#305', '#southflorida', '#miaminews', '#florida', '#dade', '#miamilife',
  '#hialeah', '#browardcounty', '#fortlauderdale', '#onlyinmiami', '#onlyindade', '#getnearmiami'];

// Feature posts rotate by New York weekday (0 = Sunday). All informational, from real sources — no jokes.
// wiki/rent: the writer first picks Wikipedia articles / Zillow rent places to pull facts from.
const FEATURES = [
  { name: 'THE WEEK IN DADE', ask: 'Recap the 5–6 biggest South Florida stories of the week from our recent posts and the headlines below, one slide each: what happened and what happens next.' },
  { name: 'DID YOU KNOW', wiki: true, ask: 'A "did you know" carousel: 5–6 genuinely surprising, true facts about ONE South Florida city, neighborhood, landmark or institution, taken from the Wikipedia sources. Each slide = one fact with the number/date/name that makes it land.' },
  { name: 'RENT CHECK', rent: true, ask: 'A rent carousel from the Zillow rent data: one slide per city/ZIP with the typical rent now vs a year ago, 5 years ago and 2015, plus the dollar and percent change. Close with the biggest jump.' },
  { name: 'THE HISTORY OF', wiki: true, ask: 'The real history of ONE South Florida place (a landmark, island, building, neighborhood or road), told in 5–6 slides from its start to today, each slide a key moment with its date. Use the Wikipedia sources.' },
  { name: 'THE FOLLOW-UP', ask: 'A follow-up carousel: pick the 4–5 biggest stories from our recent posts (listed below) that have new developments in the headlines, and say what happened next. Tag each slide UPDATE. If fewer than 4 have updates, fill with the biggest current South Florida stories.' },
  { name: 'NEW IN SOUTH FLORIDA', wiki: true, ask: 'What is being built, approved or opening in South Florida (towers, stations, parks, stadiums, big projects), from the headlines and Wikipedia sources: what it is, where, how big/tall/expensive, when it opens.' },
  { name: 'BY THE NUMBERS', wiki: true, ask: 'ONE big South Florida place or system (PortMiami, MIA, Brightline, the Everglades, Hard Rock Stadium, I-95, a famous building) told through 5–6 real numbers from the Wikipedia sources, one number per slide with what it means.' },
];

const KINDS = {
  // owner: no roundups. Each news carousel is ONE big story told in depth, slides connected.
  brief: { kicker: 'THE DADE BRIEF ☕', feed: 'local', pick: 'the single biggest South Florida (Miami-Dade, Broward, Palm Beach, the Keys) story that many people here will care about: a major crime, disaster, big money, prices/rent, a big development, a major court case. Owner, Dec 20 (screenshot of @boardroom "MIAMI WAS JUST NAMED THE NO. 1 WINTER DESTINATION IN AMERICA", 1.2k likes / 525 shares): when one is in the headlines, PREFER a proud, shareable Miami/Florida ranking or study ("Miami named No. 1 ...", "Florida ranked ...", best/most/worst lists from a real outlet or study) told as one bold statement headline on the cover over an aerial city photo. Never a small business closing, a minor traffic item or a neighborhood-only story.', ask: 'The morning news carousel: ONE South Florida story told in depth across 5–6 connected slides (what happened, the key details and numbers, why it happened, who it affects here, what happens next).' },
  // several a day (control.json carousels.news = [hours]): the most viral South Florida story right now, one per post
  news: { kicker: 'MIAMI NEWS 🚨', feed: 'local', pick: 'the single most viral South Florida story right now: the one people are sharing, commenting on and arguing about (a shocking crime or arrest, a wild video, a disaster, a celebrity moment in Miami, a pop-culture moment taking over the city (a big game/movie launch, a viral trend, lines around the block), a traffic/road project that changes daily commutes (a new expressway, toll or lane closure with a date), anything about Palmetto / I-95 / Dolphin Expressway traffic people will relate to (rankings, records, wild commute numbers; Oct 21: @onlyindade top posts this week were Palmetto traffic), a big local team win (Canes, Heat, Dolphins, Panthers, Inter Miami), a then-vs-now Miami nostalgia angle on a current story (Oct 24: @onlyindade top posts this week were old-Miami history and a home prices story), a famous athlete or celebrity with a surprising local job or move, a big price or rent shock, a major court case, a huge development). Never a small business closing, a minor traffic item, a routine meeting or a neighborhood-only story. Go NICHE and specific like @onlyindade (owner, Sep 30): prefer hyper-local stories people gossip about, e.g. a teacher, professor, coach, cop or official arrested (with the charge and the mugshot photo from the outlet), fraud and scam schemes with the dollar amount, sexual assault or abuse charges (never name or picture a victim), wild arrests, polarizing local fights (landlords, HOAs, school boards, viral customer fights). Always \"accused\" / \"charged\" / \"police say\" unless convicted; the person must be named in the news reports, never a private person from social media. It must be a DIFFERENT story from the ones we already posted (listed below).', ask: 'A news carousel: ONE viral South Florida story told in depth across 5–6 connected slides (what happened, the key details and numbers, how it started, who it affects here, what happens next).' },
  world: { kicker: 'NEWS FROM AROUND THE WORLD 🌎', feed: 'world', pick: 'the single most serious story in the world today: the deadliest, most dangerous or most consequential (war, disaster, attack, crisis). Pick the one with the most facts in the headlines.', ask: 'The night news carousel: ONE world story, the most serious one today, told in depth across 5–6 connected slides (what happened, the scale in numbers, how it started, who is affected, what the world is doing, what happens next, and a Florida/US angle only if there honestly is one).' },
  feature: { feed: 'local' },
  // owner, Oct 20: "ragebait" Did-You-Know covers about famous people in the NEAR NEWS look — TRUE facts only (from the
  // person's Wikipedia article, checked before writing) with their real Wikipedia photo; never satire about real people
  celeb: { kicker: 'NEAR NEWS', ask: 'A "did you know" ragebait carousel about ONE famous person: a TRUE fact about them that sounds fake and makes people argue in the comments, told in 3–4 connected slides using ONLY their Wikipedia article (the fact with its year/number → how it happened → what came after and why people still bring it up). COVER in the owner\'s template: top "DID YOU KNOW THAT", main = the person\'s name as fans know it, highlight = the shocking part (2–4 words, the big blue line), bottom = the rest of the sentence ending with "?", e.g. "DID YOU KNOW THAT / RICK ROSS / WAS A CORRECTIONAL OFFICER / BEFORE HE STARTED RAPPING?". Sector ENTERTAINMENT (SPORTS for athletes). Never add anything the article does not state, no jokes, no guesses, and no crime claim unless the article states the conviction or charge as fact. Caption: one punchy line that makes people comment or tag a friend, e.g. "Rick Ross really went from CO to the Boss 😭". Every slide credits "Wikipedia" as its source.' },
  // TikTok-first: things people can actually go to in the next 7 days (the raves Reel was our top post)
  // everyday share bait (owner): food deals, free stuff, giveaways, food drives — things people send to a friend
  deals: { kicker: 'FREE & CHEAP IN SOUTH FLORIDA 🍔', feed: 'local', ask: 'A "deals and free stuff" carousel for South Florida: the 5–6 best deals, freebies, giveaways and community food drives/distributions happening now or in the next 7 days (fast-food app deals and free-item days, national food day deals, free events, giveaways, church or food bank food drives with the place, date and time). One slide each (5–6 slides): what you get, the price or "FREE", WHO by name (the chain, brand, church or group; never "participating chains"), where (city for local ones), the exact dates, and how to get it (app, code, bring ID, first come). Only deals and drives stated in the headlines, still valid now or upcoming; never guess a price or date. Tags are DEALS. Tag the chain or organization if it is in the collaborators list. Not only food: parking (ParkMobile promos, free or $1 parking), transit and Brightline deals, free museum or attraction days, coupons and promo codes people here can use. The cover leads with the single best deal as a hook (e.g. "$1 PARKING ALL WEEKEND", "FREE CHICK-FIL-A TUESDAY"), or an owner-approved hook (Oct 4): "FREE FOOD IN SOUTH FLORIDA THIS WEEK 🍔", "7 FREE THINGS TO DO THIS WEEKEND", "FREE ENTRY: SPOTS THAT COST $0 THIS MONTH", "RESTAURANTS GIVING STUFF AWAY THIS WEEK", "BIRTHDAY FREEBIES IN SOUTH FLORIDA (SAVE THIS) 🎂". Say South Florida, not Miami, unless the place is in Miami. Caption ends with "send this to someone who needs it".' },
  // owner, Oct 29: "we're strictly social now, Miami social" — relatable nightlife posts people send to their friends,
  // e.g. "HOW TO KNOW YOU'RE THE ONE EVERYONE IS LOOKING AT IN THE CLUB"; invented people in crazy AI party photos
  // owner, Dec 22: copy @onlyindade's best concepts (850-post study, state/onlyindade/): Miami celebrity moments, today's weather/sky,
  // proud Miami rankings, sports moments, animal sightings, then-vs-now nostalgia, one-question posts. Always a real story from today's feeds.
  dade: { kicker: 'ONLY IN DADE 🌴', feed: 'local', pick: 'the most talked-about MIAMI / MIAMI-DADE moment right now that fits one of @onlyindade\'s best concepts, in this order of preference: (1) a celebrity seen or doing something in Miami this week, (2) today\'s weather or sky (a storm, a cold front, a wild sunset, flooding) people are posting about, (3) Miami named No. 1 / ranked in a real outlet\'s list or study, (4) a big Heat, Dolphins, Canes, Panthers or Inter Miami moment, (5) a wild animal sighting in a neighborhood (iguanas, gators, manatees, a bear), (6) an old-Miami place in the news (closing, demolished, coming back) told as then vs now. Never crime, arrests, politics or tragedy here (those go in the news slots). It must be a DIFFERENT story from the ones we already posted (listed below).', ask: 'An ONLY IN DADE carousel like @onlyindade: ONE Miami moment in 3–4 connected slides (what happened, the details people will talk about, the reaction), a real photo on every slide, a cover headline people would screenshot and send, and a caption that is ONE short punchy line plus a question that gets comments (e.g. "Who else saw this? 👀").' },
  // owner, Dec 20: "stop with the club stuff, just Miami life and how life is in Florida, or how-to; no jokes that sound AI, look at onlyindade"
  social: { kicker: 'ONLY IN FLORIDA 🌴', ask: 'A relatable everyday Miami / South Florida life carousel people SEND to friends and family, in the voice of @onlyindade: how life actually is here, never clubs, parties, nightlife or dating. Pick ONE fresh idea different from our recent posts and rotate the concept every time (owner, Dec 20: "just different concepts"): a list, a how-to, a then-vs-now, a cost comparison between Florida cities, a local custom explained, a "you know you\'re from here when" moment. Shapes for example: "THINGS EVERY MIAMI KID GREW UP WITH" (cafecito at 3:05, the Publix sub line, Abuela\'s ventanita orders), "HOW TO SURVIVE A MIAMI SUMMER" (car seats, the 4pm storm, AC at 72), "SIGNS YOU\'VE LIVED IN FLORIDA TOO LONG" (60 degrees is a jacket, hurricane prep is a grocery run), "HOW TO DRIVE ON THE PALMETTO", "HOW TO GET A CAFECITO LIKE A LOCAL", "FLORIDA THINGS TOURISTS DON\'T UNDERSTAND" (king tides, iguanas falling in the cold, toll-by-plate letters), "WHAT A $2,500 APARTMENT GETS YOU IN MIAMI VS ORLANDO", "HOW TO SPEND A FREE SUNDAY IN SOUTH FLORIDA". 4–5 slides, one item each: the headline is the item itself (short, specific, instantly recognizable to anyone who lives here), the body is 1–2 plain, true lines a local would actually say. Practical how-to items must be correct and useful (real places, real rules, no made-up prices). No punchlines, no forced jokes, no puns, no memes: the humor comes only from how true it is. Never mean, never about a real private person, ethnicity, religion, nationality or body type. Sector FLORIDA LIFE on every slide; source empty. Photos: a realistic, natural AI "prompt" for every slide and the cover showing that everyday moment with invented people (who, doing what, where in South Florida, the light), like a real phone photo, e.g. "a man in flip-flops ordering at a Little Havana coffee window at 3pm, sun glare, tiny cafecito cups on the counter"; "query" empty. Cover: top = the setup ("THINGS EVERY", "SIGNS YOU", "HOW TO"), main + highlight + bottom finish ONE short sentence, the highlight the 1–3 words people react to. Caption: one plain line that makes people tag someone, e.g. "send this to your cousin who moved to Orlando". Emojis allowed but few.' },
  upcoming: { kicker: 'THIS WEEK IN SOUTH FLORIDA 🎟️', feed: 'local', ask: 'An "upcoming in South Florida" carousel: the 5–6 best things happening in the next 7 days that people can actually go to (concerts, festivals, parties, restaurant openings, free events, big games, pop-ups). Cover hook in the owner-approved style (Oct 4): "THIS IS COMING TO SOUTH FLORIDA AND NOBODY\'S TALKING ABOUT IT 👀", "WHERE SOUTH FLORIDA IS GOING OUT THIS WEEKEND", "SAVE THIS: EVERY BIG EVENT THIS WEEK". Say South Florida, not Miami, unless the place is in Miami. One slide each: what it is, the exact date and time, the venue and city, the price if known, and one line on why it is worth going. Use events whose dates are in the headlines and fall within the next 7 days (or ongoing ones, like an exhibit or season that is open this week); skip anything already over. Always return 5–6 slides. Order by date. Headlines name the event; tags are EVENTS. Caption ends asking who they are taking (tag a friend).' },
};

// social posts aren't news: no headlines/sources, a relatable voice (still no em dashes and no AI-sounding formulas)
const SOCIAL_SYSTEM = `You write relatable everyday Miami and South Florida life carousels for @getnearapp (audience 18–35 who live here). Copy the tone of @onlyindade: plain, local, matter-of-fact, specific. No clubs, parties or nightlife. You sound like someone who grew up here describing it straight, never like a comedian or an AI trying to be funny.

Rules:
- Every line must feel like real everyday life in South Florida (real neighborhoods, real places and habits: Publix, the ventanita, the Palmetto, I-95, the Turnpike, hurricane season, the beach on a Tuesday, Abuela's house). Specific details beat general ones. No jokes, puns or punchlines.
- Short. Headlines ≤ 55 characters, all about the reader. Body ≤ 120 characters, one or two lines, no filler.
- Write like a person, not AI. Banned: em or en dashes, "It's not X, it's Y", "not just X", "Here's the thing", "Let's be real", "Plot twist", "energy", "vibe check", "starter pack", "main character energy", "nobody asked", hashtags in the text, "we've all been there", "be honest".
- Never mean, never about real people, groups, ethnicities, religions, nationalities or bodies; nothing sexual, no drugs, no drunk driving.

The cover is a scroll-stopping hook in stacked all caps lines: top (small setup), main, highlight (1–3 words in giant blue), bottom (the payoff). The four lines read as ONE sentence.

Return JSON: {"sector":"FLORIDA LIFE","cover":{"top":"...","main":"...","highlight":"...","bottom":"...","blur":false,"photo":{"query":"","prompt":"..."},"emojis":["2-4 emojis"]},"slides":[{"tag":"FLORIDA LIFE","headline":"...","highlight":"2-3 word phrase copied exactly from the headline to color blue","body":"...","source":"","photo":{"query":"","prompt":"..."},"emoji":"1 emoji","chip":"short label ≤16 chars, e.g. SIGN #1"}],"caption":"...","hashtags":["2 specific hashtags"],"collaborators":[]}
4 to 5 slides. EVERY slide must have tag, headline, highlight, body, photo and emoji.`;

const SYSTEM = `You write carousel posts for @getnearapp, a South Florida Instagram account: local news, real facts and useful information, community first. You're the friend who always knows what's going on and explains it clearly.

Rules:
- Facts: use ONLY facts in the headlines/sources given to you. Never invent names, numbers, dates, quotes or outcomes. If a detail isn't in the sources, leave it out.
- Crime/accusations: say "police say"/"according to" as the source did; don't name people who haven't been charged.
- Informative first. Interesting because of the facts. Humor only as the house style allows (one dry line from the fact, never quirky lists).
- Every news slide credits its outlet in "source" (outlet name exactly as given; "Wikipedia" or "Zillow" for those).
- Headlines: specific and clear, ≤ 70 characters, sentence case, with the key number/name. Body: 1–2 sentences, ≤ 190 characters, that EXPLAIN the headline with hard specifics (a number, a name, a place, a date, a price, a comparison like "vs 90 minutes by car"). Never vague filler like "this could change things", "it's a big deal", "many people", "experts say", "in the future". Each body picks up from the previous slide (it uses what the reader just learned) and sets up the next headline.
- Write like a person talking normally, not AI. Banned: "It's not X, it's Y", "That's not X, that's Y", "If not X, then Y", "X isn't just Y", "The result? …", "Plot twist", "Here's the thing", "Let's be real", "Welcome to", em-dashes, neat morals, triples, and never mention "sources" in the text.
- STORY: if the post is about ONE topic (anything except the daily brief/world roundups), the slides are ONE continuous story:
  what happened → the key details → how it started → who it affects here → what happens next. Each slide adds the NEXT piece.
  Connect slides naturally, but DON'T FORCE IT (owner, Sep 30): no stock linking openers on every headline ("THAT'S…",
  "AND THAT'S AFTER…", "THAT ALSO MEANS…", "WHICH PUTS…"); use a link only when it reads like a person telling the story.
  NEVER repeat the hook: slide 1 starts where the cover stops and gives the next fact, and no later slide re-says the cover
  or slide 1 in other words. Read only the headlines in order and they must tell the whole story, each one a new fact.
  Include the why (causes named in the headlines/sources) and who it affects when the sources have it, not only numbers.
- HOOK & SUBSTANCE (owner: never boring): the cover and slide 1 lead with the most surprising concrete detail (the shocking number, the famous name, the wild moment, the price), not the dry procedural angle ("lawsuit filed", "officials discuss", "report released"). Every slide adds at least one NEW hard fact the reader didn't have yet; no slide just restates or summarizes. Build tension: each slide should make the reader want the next one, and the last slide lands the stakes (what it means for people here, or what happens next, with a date if reported).
- SECTOR: pick ONE section label for the post from: EVENTS, FOOD, DEALS, ECONOMY, TRAFFIC, WEATHER, REAL ESTATE, CRIME, DEVELOPMENT, TRANSIT,
  HISTORY, SPORTS, HEALTH, EDUCATION, CITY HALL, WORLD, USA (events/parties/concerts → EVENTS, restaurants/food → FOOD, freebies → DEALS). Single-topic posts use that same label on every slide.
  Never use labels like UPDATE, FACT, MONEY, NEWS.
- Caption (owner, Oct 10: copy @onlyindade): ONE punchy line, ≤110 characters, plain words, 0–1 emoji, that makes people comment or send it (e.g. "A wife looked through her husband's phone and ended up calling the cops on him", "Imagine explaining to your mom how you lost $110,000 on your birthday"). No second line, no question list. Don't list sources in the caption (we add them).

- VOICE (owner, Dec 22: "look at how @onlyindade types, ours feel bland and repeat unnecessary verbiage"): write like their top carousels,
  plain and local, the way people in Dade text each other. Their best carousel lines (850-post study): "A 4-month-old can't tell anyone
  what happened, so her X-rays did." · "She watched that balcony for two weeks and walked away with a dog. Best neighbor in Dade, no
  contest 🐶" · "Your plate frame is no longer a crime 🙌" · "Aventura is underwater 😬" · "DADE COUNTY IS HEADED TO THE UFC! 🥊" ·
  "Florida flipped a bunch of new laws on today, and a few of them hit close to home in the 305." Short sentences, the human angle
  first, a local reaction ("in the 305", "Dade", "Best … in Dade"), one emoji at most per slide. Every slide says something NEW: no
  restating the last slide, no filler words ("officials say that", "according to reports", "in a recent development", "it is worth
  noting", "this comes as", "residents are"), no headline that just repeats the cover. If a slide has nothing new, drop it: 3 strong
  slides beat 5 padded ones. Credit sources in the "source" field, not in the sentences.

The cover is a scroll-stopping hook in this exact stacked style (all caps on the image):
  top: small setup line (e.g. "POLICE SAY", "DID YOU KNOW", "NOBODY TALKS ABOUT", "RENT IN")
  main: big line that opens the curiosity gap (e.g. "WHAT THE AVERAGE")
  highlight: 1–3 punchy words in giant blue letters (e.g. "FLORIDA MAN")
  bottom: the payoff that forces the swipe (e.g. "LOOKS LIKE")
  The four lines must read as ONE sentence with a payoff, e.g. "GAS IN FLORIDA / JUST HIT / $4.22 / UP $1.26 FROM LAST YEAR" or "THIS TOWER IN MIAMI / WILL BE THE / TALLEST IN FLORIDA / AT 1,049 FEET". Never repeat a word across lines (not "GAS ... GAS").
  Build the hook around the single most clickable story or idea in the post (a specific shocking detail, not a summary like "stories to know").
  The hook must be true to the slides — never promise something the post doesn't deliver, never claim a study/number that isn't in the sources.
  blur: true when the cover photo should be blurred with a big "?" (mystery hooks), else false.

Every cover and slide needs a photo: {"query":"Wikimedia Commons search for a real stock photo (place, landmark, road, building, vehicle, object, scene — e.g. 'Brightline train Miami', 'Palmetto Expressway traffic', 'police car Miami-Dade', 'Cuban coffee cafecito')","prompt":"AI photo description, used only if no stock photo looks good (e.g. 'police cruiser lights reflecting on a wet Hialeah street at night')"}
  Stock photos are preferred (AI images are budgeted), so write queries likely to find a real, good-looking photo. Never plan a real photo of a person to illustrate a news story.

Return JSON: {"sector":"one label from the SECTOR list","cover":{"top":"...","main":"...","highlight":"...","bottom":"...","blur":false,"photo":{...},"emojis":["2-4 emojis"],"logos":["domains of the brands/orgs in the post, list posts only, max 6"]},"slides":[{"tag":"SECTOR label from the list","headline":"...","highlight":"2-3 word phrase copied exactly from the headline to color blue","body":"...","place":"neighborhood/city or country, optional","source":"outlet or empty for opinion slides","photo":{...},"color":"#hex brand/team color when the slide is about one brand, team or org (Dolphins #008E97, Dunkin #FF671F), else omit","emoji":"1 emoji for the slide","chip":"key fact ≤16 chars: date, price or number (TUE 9/29, $52+, FREE, 7-0 VOTE)","logo":"official website domain of the brand/team/org the slide is about (dunkindonuts.com, miamidolphins.com, miamidade.gov), else omit; never for people"}],"caption":"...","hashtags":["2 specific hashtags for this post"],"collaborators":["handles from the COLLABORATORS list, or empty"]}
3 to 7 slides. EVERY slide must have tag, headline, highlight, body, photo, emoji and chip. Slides must look alive (owner's rule): brand colors, logos, emojis and fact chips wherever they fit.`;

const nyDate = (d = new Date()) => d.toLocaleDateString('en-CA', { timeZone: 'America/New_York' });

function recentPosts(days = 7) {
  const dir = path.join(ROOT, 'posts');
  if (!fs.existsSync(dir)) return [];
  const since = nyDate(new Date(Date.now() - days * 864e5));
  return fs.readdirSync(dir).filter(d => d.slice(0, 10) >= since && !d.endsWith('-preview')).sort()
    .map(d => { try { return readJSON(path.join(dir, d, 'post.json')); } catch { return null; } }).filter(Boolean);
}

// celeb: the person's free-licensed Wikipedia photos (lead image first, then article images named after them), never fair-use files
async function wikiPhotos(title) {
  const get = async params => (await fetch('https://en.wikipedia.org/w/api.php?' + new URLSearchParams({ format: 'json', ...params }), {
    headers: { 'User-Agent': 'getnearapp-bot/1.0 (https://github.com/lolerman123456/miami-reels)' }, signal: AbortSignal.timeout(20000) })).json();
  const page = Object.values((await get({ action: 'query', prop: 'pageimages|images', piprop: 'name', imlimit: '50', redirects: '1', titles: title })).query?.pages || {})[0];
  if (!page) return [];
  const surname = title.replace(/\s*\(.*\)$/, '').split(' ').pop().toLowerCase();
  const files = [page.pageimage && `File:${page.pageimage}`, ...(page.images || []).map(i => i.title)
    .filter(t => /\.(jpe?g|png)$/i.test(t) && t.toLowerCase().replace(/_/g, ' ').includes(surname))].filter(Boolean);
  const out = [];
  for (const f of [...new Set(files.map(f => f.replace(/_/g, ' ')))].slice(0, 6)) {
    const info = Object.values((await get({ action: 'query', prop: 'imageinfo', iiprop: 'url|extmetadata', iiurlwidth: '1400', titles: f })).query?.pages || {})[0]?.imageinfo?.[0];
    const lic = info?.extmetadata?.LicenseShortName?.value || '';
    if (!info?.thumburl || !lic || /fair use|non-free/i.test(lic)) continue;
    out.push({ url: info.thumburl, credit: `Photo: Wikimedia Commons (${lic})` });
    if (out.length >= 3) break;
  }
  return out;
}

// celeb: pick people + one surprising fact, then keep the first one whose Wikipedia article really states it and has a free photo
async function celebStory(topic) {
  // previews count too (owner, Oct 20: sees every celeb post before it goes out), so a skipped one isn't picked again
  const dir = path.join(ROOT, 'posts'), since = nyDate(new Date(Date.now() - 45 * 864e5));
  const recent = (fs.existsSync(dir) ? fs.readdirSync(dir) : []).filter(d => d.slice(0, 10) >= since && /-celeb-/.test(d))
    .map(d => { try { return readJSON(path.join(dir, d, 'post.json')).person; } catch { return null; } }).filter(Boolean);
  // Oct 20: a named person ("Rick Ross ...") came back as someone else — the owner's pick goes in the system prompt
  const pick = await chat([{ role: 'system', content: (topic ? `The owner named the subject: "${topic}". EVERY candidate must be that exact person (different true facts about them if needed); never anyone else.\n` : '') + 'Pick famous people for a "did you know" Instagram post for a South Florida audience (18–35). Each candidate needs ONE true, documented fact that sounds fake or starts an argument in the comments: a surprising old job, their real name, their real age, where they really grew up, a record, money, a weird early career, a famous rejection, an unexpected Miami/Florida connection. It must be something their English Wikipedia article states plainly. Prefer people tied to Miami / South Florida / Florida (rappers, singers, athletes, actors, e.g. Rick Ross, DJ Khaled, Pitbull, Trick Daddy, Flo Rida, Denzel Curry, Gloria Estefan, Camila Cabello, Dwyane Wade, Udonis Haslem, Lionel Messi), then any huge celebrity. Never: minors, deaths, illness or tragedy, sexual topics, non-famous relatives, unproven accusations, or race, religion or nationality as the hook. BORING = REJECT (owner, Oct 22: "who cares if her name is that"): real/full names, nicknames, birthdays, birthplaces, schools, siblings, heights, star signs, first albums, generic awards. GOOD = a reaction like "no way" or an argument in the comments: a surprising old job, a huge money number, a famous rejection or failure, jail time or a conviction the article states, a wild early-career detail, an unexpected Miami connection. Score each candidate\'s "shock" 1–10 honestly; only list ones that are 8+. Return JSON {"candidates":[{"wikipedia":"exact English Wikipedia title","fact":"the fact in one plain sentence","why":"why people will argue about it","shock":n}]} with up to 6 candidates, best first.' },
    { role: 'user', content: `${topic ? `The owner asked for: ${topic}. All candidates must be about that.\n` : ''}Already posted (pick other people): ${recent.join(', ') || '(none)'}` }]);
  for (const c of (pick.candidates || []).filter(c => !(Number(c.shock) < 8)).slice(0, 6)) {
    if (/\b(real|full|birth|legal) name\b|\bnamed\b|\bborn (in|on)\b|\bbirthday\b/i.test(c.fact)) { console.log(`  ✗ ${c.wikipedia}: trivia (${c.fact})`); continue; }
    const w = await wikiArticle(c.wikipedia, { chars: 40000 }).catch(() => null);
    if (!w || recent.includes(w.title)) continue;
    // Oct 22: the picker's facts came with made-up specifics ("1993 cocaine charges") → the fact is now rewritten from the article's own sentence
    const v = await chat([{ role: 'system', content: 'Find the sentence in this Wikipedia article that states the suggested fact, or, if the article states it differently or not at all, the article\'s single most shocking non-trivial fact of the same kind (surprising old job, jail time or conviction, huge money number, famous rejection, wild early-career detail, unexpected Miami connection). Never trivia: real/full names, nicknames, birthdays, birthplaces, schools, siblings, awards. Reply JSON {"found": true|false, "quote": "the exact sentence copied from the article", "fact": "the fact in one plain sentence, using ONLY what the quote says (no added years, numbers or details)", "shock": 1-10}.' },
      { role: 'user', content: `Suggested fact: ${c.fact}\n\nArticle "${w.title}":\n${w.text}` }]).catch(() => null);
    const norm = s => String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
    if (!v?.found || !v.quote || !norm(w.text).includes(norm(v.quote).slice(0, 80))) { console.log(`  ✗ ${w.title}: "${c.fact}" isn't in the article`); continue; }
    if (Number(v.shock) < 8 || /\b(real|full|birth|legal) name\b|\bnamed\b|\bborn (in|on)\b|\bbirthday\b/i.test(v.fact)) { console.log(`  ✗ ${w.title}: too weak (${v.shock}/10: ${v.fact})`); continue; }
    c.fact = v.fact;
    const photos = await wikiPhotos(w.title).catch(() => []);
    if (!photos.length) { console.log(`  ✗ ${w.title}: no free photo`); continue; }
    return { person: w.title, fact: c.fact, quote: v.quote, wiki: w, photos };
  }
  return null;
}

// A brand's logo from its site icon (apple-touch-icon or Google's favicon service); kept only if it is big enough to look sharp.
export async function getLogo(domain, dir, name) {
  domain = String(domain || '').replace(/^https?:\/\//, '').replace(/\/.*$/, '').trim();
  if (!/^[a-z0-9.-]+\.[a-z]{2,}$/i.test(domain)) return null;
  const sharp = (await import('sharp')).default;
  // our own logo library first (assets/logos/<domain>.png: clean, full-size logos for the chains we post about most)
  const ALIAS = { 'dunkin.com': 'dunkindonuts.com', 'burgerking.com': 'bk.com', 'chickfila.com': 'chick-fil-a.com', 'pilotcompany.com': 'pilotflyingj.com' };
  const key = ALIAS[domain.replace(/^www\./, '').toLowerCase()] || domain.replace(/^www\./, '').toLowerCase();
  const lib = path.join(ROOT, 'assets/logos', `${key}.png`);
  if (fs.existsSync(lib)) { const file = `${name}.png`; fs.copyFileSync(lib, path.join(dir, file)); return file; }
  let best = null;
  for (const url of [`https://www.${domain.replace(/^www\./, '')}/apple-touch-icon.png`, `https://${domain}/apple-touch-icon.png`, `https://www.google.com/s2/favicons?domain=${domain}&sz=256`]) {
    try {
      const res = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0' }, redirect: 'follow', signal: AbortSignal.timeout(12000) });
      if (!res.ok || !/image/.test(res.headers.get('content-type') || '')) continue;
      const buf = Buffer.from(await res.arrayBuffer());
      const m = await sharp(buf).metadata();
      if (m.width >= 96 && (!best || m.width > best.w)) best = { buf, w: m.width };
    } catch {}
  }
  if (!best) { console.log(`  (no sharp logo for ${domain})`); return null; }
  const file = `${name}.png`;
  await sharp(best.buf).resize(480, 480, { fit: 'inside', kernel: 'lanczos3' }).png().toFile(path.join(dir, file));
  return file;
}

async function bingArticles(q) {
  try {
    const x = await (await fetch(`https://www.bing.com/news/search?q=${encodeURIComponent(q)}&format=rss`, { headers: { 'User-Agent': 'Mozilla/5.0' }, signal: AbortSignal.timeout(15000) })).text();
    return x.split('<item>').slice(1, 7).map(it => {
      const link = (/<link>([^<]+)/.exec(it)?.[1] || '').replace(/&amp;/g, '&');
      const url = new URL(link, 'https://www.bing.com').searchParams.get('url') || link;
      const source = /<News:Source>([^<]+)/.exec(it)?.[1] || new URL(url).hostname.replace(/^www\./, '');
      return { url, source };
    }).filter(a => /^https?:/.test(a.url));
  } catch { return []; }
}

// keep only real photos that fit a news slide: mugshots, the scene, the place, the accused — no logos/text cards/graphics,
// no victims or children (a cheap low-detail vision check)
async function realPhotosOnly(list, story) {
  if (!list.length || !process.env.OPENAI_API_KEY) return list;
  const sharp = (await import('sharp')).default;
  const got = [];
  for (const p of list) {
    try {
      const res = await fetch(p.url, { headers: { 'User-Agent': 'Mozilla/5.0' }, signal: AbortSignal.timeout(15000) });
      const buf = Buffer.from(await res.arrayBuffer());
      if (res.ok && buf.length > 20000) got.push({ ...p, b64: (await sharp(buf).resize(512, 512, { fit: 'inside' }).jpeg().toBuffer()).toString('base64') });
    } catch {}
  }
  if (!got.length) return [];
  const r = await chat([{ role: 'user', content: [{ type: 'text', text: `News story: ${story}\nWhich of these images are REAL photos that fit an Instagram news slide about it (a mugshot/booking photo, the accused, the scene, the building/place, police at the scene)? Exclude logos, text cards, graphics, generic stock, unrelated images, any victim, any child. Reply JSON {"keep": [indexes, best first]}.` },
    ...got.flatMap((g, i) => [{ type: 'text', text: `Image ${i} (${g.credit})` }, { type: 'image_url', image_url: { url: `data:image/jpeg;base64,${g.b64}`, detail: 'low' } }])] }]).catch(() => ({ keep: got.map((_, i) => i) }));
  return (r.keep || []).map(i => got[i]).filter(Boolean).map(({ b64, ...p }) => p);
}

// an article's lead image (og:image) — for crime stories usually the booking photo
async function ogImage(url) {
  try {
    const html = await (await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0' }, redirect: 'follow', signal: AbortSignal.timeout(15000) })).text();
    const m = /<meta[^>]+(?:property|name)=["'](?:og:image|twitter:image)["'][^>]+content=["']([^"']+)/i.exec(html)
      || /<meta[^>]+content=["']([^"']+)["'][^>]+(?:property|name)=["'](?:og:image|twitter:image)["']/i.exec(html);
    const img = m?.[1]?.replace(/&amp;/g, '&');
    return img && /^https?:/.test(img) && !/logo|placeholder|default|favicon/i.test(img) ? img : null;
  } catch { return null; }
}

async function newsPhoto(p, dir, name) {
  try {
    const res = await fetch(p.url, { headers: { 'User-Agent': 'Mozilla/5.0' }, signal: AbortSignal.timeout(20000) });
    if (!res.ok) return null;
    const buf = Buffer.from(await res.arrayBuffer());
    if (buf.length < 20000) return null; // tiny placeholder/logo
    const file = path.join(dir, `${name}.jpg`); fs.writeFileSync(file, buf);
    return { file, credit: p.credit, kind: 'news' };
  } catch { return null; }
}

// deals/upcoming: pick the 6–7 most specific items from the broad search, then search each one by name so every slide can
// say exactly who, what, where, when and how much (the first preview said "participating chains").
async function digDeeper(news, what) {
  const plan = await chat([{ role: 'system', content: `From these headlines, pick the 6–7 most shareable specific ${what}. Reply JSON {"items":[{"name":"…","search":"a Google News search that finds the details"}]}.` },
    { role: 'user', content: news.slice(0, 120).map(n => `- ${n.date ? new Date(n.date).toDateString() : '?'} — ${n.source} — ${n.title}`).join('\n') }]).catch(() => ({ items: [] }));
  const more = [];
  for (const it of (plan.items || []).slice(0, 7)) more.push(...await searchNews(it.search, { days: 14, max: 8 }).catch(() => []));
  news.unshift(...more);
  console.log(`  details: ${(plan.items || []).map(i => i.name).join('; ')} (${more.length} headlines)`);
}

export async function writeCarousel(kind, { topic, preview } = {}) {
  const spec = KINDS[kind];
  if (!spec) throw new Error(`Unknown carousel kind "${kind}" (brief|news|world|feature|upcoming|deals|celeb|social)`);
  const ownTopic = topic;
  let storyPhotos = [], storyText = '';
  const weekday = new Date(new Date().toLocaleString('en-US', { timeZone: 'America/New_York' })).getDay();
  const feature = kind === 'feature' ? FEATURES[weekday] : null;
  const kicker = feature ? `${feature.name}` : spec.kicker;

  step(`Writing ${kind} carousel${feature ? ` (${feature.name})` : ''}`);
  const news = kind === 'celeb' || kind === 'social' ? [] : await fetchNews(spec.feed);
  const extra = [];
  let celeb = null;
  if (kind === 'celeb') {
    celeb = await celebStory(topic);
    if (!celeb) throw new Error('No celeb fact checked out against Wikipedia');
    console.log(`  person: ${celeb.person} — ${celeb.fact}\n  article: "${celeb.quote}"\n  photos: ${celeb.photos.map(p => p.credit).join(', ')}`);
    extra.push(`WIKIPEDIA "${celeb.person}" (the ONLY source for this post):\n${celeb.wiki.text}`);
    storyPhotos = celeb.photos;
    topic = `${celeb.person}: ${celeb.fact} (the article says: "${celeb.quote}")`;
  } else if (topic && kind !== 'social') {
    // owner's topic: pull topic-specific headlines + any matching data source
    const found = await searchNews(`${topic} Florida`).catch(() => []);
    news.unshift(...found);
    if (/\b(gas|fuel|pump|gallon)\b/i.test(topic)) (await gasFacts().catch(() => [])).forEach(g => extra.push(`EIA GAS PRICE DATA: ${g}`));
    if (/\brent\b/i.test(topic)) (await rentFacts(['Miami', 'Hialeah', 'Fort Lauderdale', '33131', 'Doral', 'West Palm Beach']).catch(() => [])).forEach(r => extra.push(`ZILLOW RENT DATA: ${r}`));
    console.log(`  topic sources: ${found.length} headlines, ${extra.length} data`);
  }
  // brief/world: pick ONE story, then pull every headline about it so the slides can go deep
  if (spec.pick && !topic) {
    // news: add what people are sharing/searching right now (local subreddits, Google Trends Florida) as [TRENDING] signals
    const trending = (kind === 'news' || kind === 'dade') ? await fetchViral().catch(() => []) : [];
    if (trending.length) console.log(`  trending: ${trending.length} (${trending.slice(0, 4).map(t => t.title.slice(0, 40)).join('; ')})`);
    const TREND = trending.length ? `\n\nTRENDING RIGHT NOW (what South Florida is sharing and searching; a signal only, not a source):\n${trending.map(t => `- ${t.source}: ${t.title}${t.summary ? ' — ' + t.summary : ''}`).join('\n')}\n\nPrefer a headline story that is ALSO trending above. A trending item with no news headline can be picked only if the searches will find real reporting on it; never a private person, a lost pet, a personal post or an unconfirmed Reddit claim.` : '';
    // owner, Oct 10: copy what works for @onlyindade (their top carousels this week — story type and hook style, never their facts)
    const ref = kind === 'world' ? '' : referenceBlock({ type: 'Carousel' });
    const REF = ref + (ref ? '\nPrefer the story that is most like these in TYPE (a relatable local moment, a wild arrest, money lost, a neighbor fight).' : '');
    // owner, Dec 24: "do news but try to get videos for those news": show the picker what the agencies and TV stations uploaded
    // (real footage) so it prefers a story that has a video, which then goes in as slide 2
    let VIDS = '';
    if (kind === 'news' || kind === 'brief') {
      try {
        const { recentAgencyVideos, CHANNELS: AG, STATIONS } = await import('./clip.mjs');
        const vids = (await recentAgencyVideos({ days: 4, channels: [...AG, ...STATIONS] })).slice(0, 60);
        if (vids.length) VIDS = `\n\nVIDEO AVAILABLE (police/agency and TV station uploads, last 4 days): a story that matches one of these has real footage we can post as slide 2. When two stories are close, PICK THE ONE WITH VIDEO.\n${vids.map(v => `- [${v.agency}] ${v.title}`).join('\n')}`;
        console.log(`  video uploads to match: ${vids.length}`);
      } catch (e) { console.log(`  (video list skipped: ${e.message.slice(0, 120)})`); }
    }
    const choice = await chat([{ role: 'system', content: `Pick ${spec.pick}\n` +
      // owner (Sep 29): stories must not be boring — a hook and real substance, not procedure
      'BORING TEST: skip stories that are only procedure or paperwork (a lawsuit filed, a meeting, a proposal, a study, a statement, a vote scheduled) unless there is a vivid, surprising detail people would repeat to a friend (a shocking number, a wild moment, a famous name, a big price, a real danger, a twist). Pick the story with the strongest "wait, what?" detail AND enough reported facts to fill 5–6 slides (what happened, key numbers, how it started, who it hits here, what happens next). ' +
      `Return JSON {"story":"one sentence","hook":"the single most surprising, specific detail in the headlines (a number, name, place or moment) that the cover should lead with","search":["2–4 Google News searches to find more reporting on that exact story"],"wikipedia":["0–2 exact English Wikipedia titles for background (a country, a conflict, a place)"],"photos":[indexes of headlines marked [PHOTO] that are about this exact story, best first — mugshots and real scene photos first],"articles":[indexes of ALL headlines about this exact story],"accused":"full name of the person accused/charged/arrested, or empty"}\nPHOTOS MATTER (owner: no AI images): when two stories are close, pick the one with a [PHOTO] headline or a named accused person (their booking photo is public).` },
      { role: 'user', content: `Headlines:\n${news.map((n, i) => `${i}. ${n.source} — ${n.title}${n.image ? ' [PHOTO]' : ''}${n.summary ? ' — ' + n.summary : ''}`).join('\n')}${VIDS}\n\nAlready posted (pick something else unless there is a big new development):\n${recentPosts(2).map(p => '- ' + [p.cover?.main, p.cover?.highlight].filter(Boolean).join(' ') + ': ' + (p.slides || []).map(x => x.headline).join('; ')).join('\n') || '(none)'}${TREND}${REF}` }]);
    console.log(`  story: ${choice.story}`);
    // the outlets' own news photos (mugshots, scenes, people in the story) are what make people stop scrolling
    storyText = `${choice.story} ${choice.hook || ''}`.trim();
    storyPhotos = (choice.photos || []).map(i => news[i]).filter(n => n?.image).slice(0, 6).map(n => ({ url: n.image, credit: `Photo: ${n.source}` }));
    // owner (Oct 2): real photos — the articles' own lead images (often the mugshot) — instead of AI
    for (const n of (choice.articles || []).map(i => news[i]).filter(n => /^https?:/.test(n?.link || '') && !/news\.google\./.test(n.link)).slice(0, 6)) {
      const img = await ogImage(n.link);
      if (img && !storyPhotos.some(x => x.url === img)) storyPhotos.push({ url: img, credit: `Photo: ${n.source}` });
    }
    const bingQs = [...(choice.accused ? [`${choice.accused} arrested`, `${choice.accused} mugshot`] : []), ...(choice.search || []).slice(0, 2)];
    // Google News links hide the article, so also look the story up on Bing News (direct links) for more real photos
    for (const q of bingQs) {
      if (storyPhotos.length >= 6) break;
      for (const a of await bingArticles(q)) {
        const img = await ogImage(a.url);
        if (img && !storyPhotos.some(x => x.url === img)) storyPhotos.push({ url: img, credit: `Photo: ${a.source}` });
        if (storyPhotos.length >= 6) break;
      }
    }
    storyPhotos = await realPhotosOnly(storyPhotos, storyText);
    if (storyPhotos.length) console.log(`  real photos: ${storyPhotos.map(p => p.credit).join(', ')}`);
    if (storyPhotos.length) console.log(`  news photos: ${storyPhotos.map(p => p.credit).join(', ')}`);
    const more = [];
    for (const q of (choice.search || []).slice(0, 4)) more.push(...await searchNews(q, { days: 3, max: 15 }).catch(() => []));
    news.splice(0, news.length, ...more, ...news);
    for (const t of (choice.wikipedia || []).slice(0, 2)) { const w = await wikiArticle(t, { chars: 3000 }).catch(() => null); if (w) extra.push(`WIKIPEDIA "${w.title}" (background):\n${w.text}`); }
    topic = `ONE story, in depth: ${choice.story}. Use only headlines about this story.${choice.hook ? ` Lead the cover and slide 1 with the hook: ${choice.hook}` : ''}`;
  }
  if (kind === 'deals' && !topic) {
    const qs = ['free food deal this week', "McDonald's deal this week", 'Chick-fil-A free', 'fast food deals this week', 'national food day deals free', 'Miami free giveaway this weekend', 'South Florida food drive this week', 'Feeding South Florida food distribution', 'Miami free event this week', 'Starbucks Dunkin deal this week', 'ParkMobile promo Miami', 'Miami parking deal free parking', 'Miami coupon code this week', 'Miami free admission day', 'Brightline deal discount', 'Miami-Dade free transit rides', 'Miami Beach free trolley event'];
    const found = [];
    for (const q of qs) found.push(...await searchNews(q, { days: 7, max: 12 }).catch(() => []));
    news.splice(0, news.length, ...found, ...news.slice(0, 15));
    console.log(`  deal sources: ${found.length} headlines`);
    for (const a of await fetchArticles('deals', { chars: 3000 }).catch(() => [])) extra.push(`ARTICLE (${a.source}, ${new Date(a.date).toDateString()}): ${a.title}\n${a.body}`);
    await digDeeper(news, 'deals, freebies, giveaways or food drives (name the chain or organization, e.g. "Krispy Kreme free coffee National Coffee Day")');
  }
  if (kind === 'upcoming' && !topic) {
    // event listings: search the next week's things to do across South Florida
    const qs = ['Miami events this weekend', 'things to do in Miami this week', 'Fort Lauderdale events this weekend', 'Miami concert festival this week', 'South Florida free events this weekend', 'Miami new opening pop-up'];
    const found = [];
    for (const q of qs) found.push(...await searchNews(q, { days: 10, max: 15 }).catch(() => []));
    news.splice(0, news.length, ...found, ...news.slice(0, 20));
    console.log(`  event sources: ${found.length} headlines`);
    for (const a of await fetchArticles('events', { chars: 3000 }).catch(() => [])) extra.push(`ARTICLE (${a.source}, ${new Date(a.date).toDateString()}): ${a.title}\n${a.body}`);
    await digDeeper(news, 'events or openings in South Florida in the next 7 days (name the event and venue, e.g. "Rolling Loud Miami 2026 dates tickets")');
  }
  if (feature?.wiki || feature?.rent) {
    const plan = await chat([{ role: 'system', content: 'Plan the fact sources for a South Florida Instagram carousel. Return JSON {"wikipedia":["up to 4 exact English Wikipedia article titles"],"rent":["up to 6 South Florida city names or 5-digit ZIPs"]}. Only fill "rent" for rent posts.' },
      { role: 'user', content: `Carousel: ${feature.name}\n${topic || feature.ask}\nDon't repeat these recent posts:\n${recentPosts().map(p => '- ' + (p.kicker || '') + ': ' + p.slides.map(x => x.headline).join('; ')).join('\n')}` }]);
    for (const t of (plan.wikipedia || []).slice(0, 4)) { const w = await wikiArticle(t, { chars: 5000 }).catch(() => null); if (w) extra.push(`WIKIPEDIA "${w.title}":\n${w.text}`); }
    if (feature.rent) (await rentFacts(plan.rent?.length ? plan.rent : ['Miami', 'Hialeah', 'Fort Lauderdale', '33131', '33139', 'West Palm Beach']).catch(() => [])).forEach(r => extra.push(`ZILLOW RENT DATA: ${r}`));
    console.log(`  fact sources: ${extra.map(e => e.split(/[:\n]/)[0]).join('; ')}`);
  }
  const recent = recentPosts();
  const ask = [
    kind === 'celeb' ? `${spec.ask}\nThe person and the fact (checked against the article): ${topic}` :
    kind === 'social' ? `${spec.ask}${topic ? `\nThe account owner asked for this idea — use it: ${topic}` : ''}` :
    topic ? `${spec.pick ? spec.ask + '\n' : ''}The account owner asked for this — follow it: ${topic}` : (feature ? feature.ask : spec.ask),
    kind === 'world' ? 'COVER: the small top line is always "NEWS FROM AROUND THE WORLD" (we add it). Leave "top" empty and make main + highlight + bottom a complete sentence on their own, with its own subject, e.g. main "A NOR\'EASTER PUTS", highlight "50 MILLION", bottom "FROM MAINE TO VIRGINIA IN ITS PATH".' : '',
    kind === 'social' ? '' : 'PHOTOS must stop the scroll: ask for striking, dramatic, specific pictures (the actual person, scene, vehicle, building or moment). Optionally, on AT MOST ONE slide or the cover, and only when it adds meaning, add "mark" to draw on the photo: "circle" (point out the key detail), "arrow" (point at it), "x" (something destroyed, cancelled, banned or a public figure who lost/was ousted), or "stamp: WANTED" / "stamp: ON THE RUN" / "stamp: ARRESTED" / "stamp: CLOSED" / "stamp: SOLD OUT" style labels (few words). Be creative but never mark a private person, a victim or a child, and most posts need no mark.',
    `Today (New York): ${new Date().toLocaleDateString('en-US', { timeZone: 'America/New_York', weekday: 'long', month: 'long', day: 'numeric' })}`,
    ['deals', 'upcoming'].includes(kind) ? 'LIST POST: ignore the rule that headlines chain with transitions (no "THAT\'S…", "AND…", "SO…"). Each headline names the thing itself, e.g. "DUNKIN\': FREE COFFEE TUESDAY" or "KAROL G POP-UP IN WYNWOOD, OCT. 3–4". Take dates, times, venues and prices from the ARTICLE texts. 5–6 DIFFERENT items: never two slides about the same place, event, restaurant or chain. For a national chain the place is "all locations" or "in the app" (only chains with South Florida locations). Prefer South Florida items; skip online shopping deals (Amazon, shipped items).' : '',
    kind === 'deals' ? `Headlines (date — outlet — headline — summary). Only use deals, freebies and drives that are still valid now or coming up in the next 7 days; skip expired ones:\n${news.map(n => `- ${n.date ? new Date(n.date).toDateString() : '?'} — ${n.source} — ${n.title}${n.summary ? ' — ' + n.summary : ''}`).join('\n')}` :
    kind === 'celeb' || kind === 'social' ? '' :
    kind === 'upcoming' ? `Headlines (date — outlet — headline — summary). Only use events whose date is stated and falls in the next 7 days:\n${news.map(n => `- ${n.date ? new Date(n.date).toDateString() : '?'} — ${n.source} — ${n.title}${n.summary ? ' — ' + n.summary : ''}`).join('\n')}` :
    `Headlines (date — outlet — headline — summary). Only use headlines from the last 3 days about THIS exact event; a search can return an older, similar event (last winter's storm, a past case): ignore those, and if two headlines disagree, leave the detail out:\n${news.map(n => `- ${n.date ? new Date(n.date).toDateString() : '?'} — ${n.source} — ${n.title}${n.summary ? ' — ' + n.summary : ''}`).join('\n')}`,
    extra.length ? `Fact sources:\n\n${extra.join('\n\n')}` : '',
    recent.length ? `Our posts from the last week (don't repeat these unless there's an update — then tag it UPDATE):\n${recent.flatMap(p => p.slides.map(s => `- ${p.date}: ${s.headline}`)).join('\n')}` : '',
  ].filter(Boolean).join('\n\n');

  let post;
  const TRIES = 5;
  for (let attempt = 1; attempt <= TRIES; attempt++) {
    post = await chat([{ role: 'system', content: kind === 'social' ? SOCIAL_SYSTEM : `${SYSTEM}\n\n${HOOK_RULES}\n\n${WRITING_RULES}\n\n${STYLE}\n\n${toneLines()}\n\n${HANDLES_RULE()}` }, { role: 'user', content: kind === 'social' ? ask : `${ask}\n\n${REMINDER}` }], 'write');
    const n = post?.slides?.length || 0;
    const copy = JSON.stringify([post?.caption, ...(post?.slides || []).map(x => [x.headline, x.body])]);
    const tells = [...aiTells(copy), ...memeTells(copy), ...(copy.match(BANNED) || []).slice(0, 1)];
    if (tells.length && attempt < TRIES) { console.log(`  attempt ${attempt}: sounds like AI (${tells.join(' | ')}) — rewriting`); post = null; continue; }
    const incomplete = (post?.slides || []).filter(s => !s?.headline || !s?.body || !s?.photo).length;
    const CONNECT = /^(that|that's|thats|which|and|so|but|because|the reason|for |on top|meanwhile|now|still|plus|this|it|here|what|those|even|then|since|after|as a result)/i;
    const loose = (kind === 'feature' || topic) && kind !== 'celeb' && kind !== 'social' ? (post?.slides || []).slice(1).filter(x => !CONNECT.test(String(x.headline || '').trim())).length : 0;
    if (loose > 0 && attempt < TRIES) { console.log(`  attempt ${attempt}: ${loose} headlines don't connect — rewriting`); post = null; continue; }
    const listDupes = ['deals', 'upcoming'].includes(kind) ? n - new Set((post?.slides || []).map(x => String(x.headline || '').split(/[:,]| IN | AT /i)[0].trim().toLowerCase())).size : 0;
    if ((listDupes > 0 || (['deals', 'upcoming'].includes(kind) && n < 5)) && attempt < TRIES) { console.log(`  attempt ${attempt}: list needs 5–6 different items (${n} slides, ${listDupes} repeats) — rewriting`); post = null; continue; }
    if (kind === 'social' && n > 5) post.slides = post.slides.slice(0, 5);
    if (post?.cover?.highlight && post.cover.photo && n >= 3 && n <= 8 && !incomplete) break;
    console.log(`  attempt ${attempt}: bad shape (${n} slides, ${incomplete} incomplete${n ? '' : `, got ${JSON.stringify(post || {}).slice(0, 160)}`}) — retrying`);
    post = null;
  }
  if (!post) throw new Error('Could not write carousel');
  // boring check (owner, Sep 29): rate the hook and the substance; a weak draft gets one rewrite with the editor's notes
  if (!['deals', 'upcoming', 'social'].includes(kind)) {
    const ed = await chat([{ role: 'system', content: 'You are a tough Instagram news editor for a South Florida account (18–35 audience). Rate this carousel draft 1–10 on HOOK (would the cover make someone stop scrolling? check it for the four hook killers: DELAY (topic not in the first words), CONFUSION (needs a second read), IRRELEVANCE (nothing for a South Florida viewer), DISINTEREST (no concrete A-vs-B gap, no open question); name any killer you find in the fix notes) and SUBSTANCE (does every slide add a new concrete fact, and does the story build to real stakes?). Reply JSON {"hook": n, "substance": n, "fix": "specific notes: which surprising fact from the draft/headlines should lead, which slides are filler and what fact should replace them"}.' },
      { role: 'user', content: `DRAFT:\n${JSON.stringify({ cover: post.cover, slides: post.slides.map(s => ({ headline: s.headline, body: s.body })) })}` }]).catch(() => null);
    if (ed) console.log(`  editor: hook ${ed.hook}/10, substance ${ed.substance}/10${ed.fix ? ' — ' + String(ed.fix).slice(0, 200) : ''}`);
    if (ed && (Number(ed.hook) < 7 || Number(ed.substance) < 7)) {
      const again = await chat([{ role: 'system', content: `${SYSTEM}\n\n${HOOK_RULES}\n\n${WRITING_RULES}\n\n${STYLE}\n\n${toneLines()}\n\n${HANDLES_RULE()}` },
        { role: 'user', content: `${ask}\n\nYOUR DRAFT:\n${JSON.stringify(post)}\n\nEDITOR (hook ${ed.hook}/10, substance ${ed.substance}/10): ${ed.fix}\nRewrite the whole post so the hook is sharper and every slide carries a new hard fact. Same facts only from the headlines/sources, same JSON shape.\n\n${REMINDER}` }], 'write').catch(() => null);
      if (again?.cover?.highlight && again.cover.photo && again.slides?.length >= 3 && again.slides.every(s => s?.headline && s?.body && s?.photo)) { console.log('  rewritten after editor notes'); post = again; }
    }
  }
  const checked = kind === 'social' ? null : await chat([{ role: 'system', content: 'You fact-check an Instagram carousel (JSON) against the given headlines and sources. Fix or remove any number, date, name, "tallest/first/biggest" claim or outcome that is not supported. Keep the slides connected, but cut forced linking openers ("THAT\'S…", "AND THAT\'S AFTER…", "THAT ALSO MEANS…") and any slide that repeats the cover/hook in other words. Remove quirky lists, personification and meme-caption jokes; keep at most one dry, fact-based line per slide; keep it informative. Never mention "sources" in the text. Keep every JSON field and the same structure. Return only the corrected JSON plus "removed": [short notes].' },
    { role: 'user', content: `${ask}\n\nDRAFT:\n${JSON.stringify(post)}\n\n${STYLE}\n${REMINDER}` }]).catch(() => null);
  if (checked?.slides?.length >= 3 && checked.cover?.highlight) {
    if (checked.removed?.length) console.log(`  fact-check fixed: ${checked.removed.join(' | ').slice(0, 400)}`);
    delete checked.removed; post = checked;
  }
  // the cover must read as ONE clear sentence (the owner saw a broken one); a cheap check + fix
  const lines = c => [kind === 'world' ? 'NEWS FROM AROUND THE WORLD:' : c.top, c.main, c.highlight, c.bottom].filter(Boolean).join(' / ');
  const cv = await chat([{ role: 'system', content: 'You check an Instagram carousel cover made of stacked lines. Read them in order as one sentence. If it is not a clear, complete, grammatical sentence with a subject (or starts with a dangling verb like "PUTS"), rewrite main/highlight/bottom (and top, unless it is fixed) so it is, keeping the same facts, all caps, highlight 1–3 words. Reply JSON {"ok": true|false, "top": "", "main": "", "highlight": "", "bottom": ""}.' },
    { role: 'user', content: `${kind === 'world' ? 'The top line is fixed: NEWS FROM AROUND THE WORLD (do not include it in main).\n' : ''}${kind === 'celeb' ? 'This is a DID YOU KNOW question: top stays "DID YOU KNOW THAT", main is ONLY the person\'s name, and highlight MUST start with a verb (WAS, WORKED, GOT, LEARNED, WENT, MADE, TURNED DOWN…) so it reads e.g. "DID YOU KNOW THAT / DJ KHALED / WAS A RADIO HOST / BEFORE HE GOT FAMOUS?". If any word is missing (like "WAS A"), it is NOT ok — fix it.\n' : ''}Cover: ${lines(post.cover)}\nFirst slide: ${post.slides?.[0]?.headline}` }]).catch(() => null);
  // the highlight is its own line: drop it from main if the fix repeated it there ("MIAMI GETS KAROL G / KAROL G")
  if (cv?.main && cv.highlight && cv.main.toUpperCase().includes(cv.highlight.toUpperCase())) cv.main = cv.main.replace(new RegExp(`\\s*${cv.highlight.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\s*$`, 'i'), '').trim() || cv.main;
  if (cv && cv.ok === false && cv.main && cv.highlight) {
    console.log(`  cover fixed: "${lines(post.cover)}" → "${lines(cv)}"`);
    Object.assign(post.cover, { ...(kind === 'world' ? {} : { top: cv.top || '' }), main: cv.main, highlight: cv.highlight, bottom: cv.bottom || '' });
  }
  // celeb: never post a cover that doesn't read as a question (Oct 22: two went out missing "WAS A" / "'S REAL NAME IS")
  if (kind === 'celeb') {
    Object.assign(post.cover, { top: 'DID YOU KNOW THAT', main: String(post.cover.main || '').trim() });
    const VERB = /^(WAS|WERE|IS|HAS|HAD|USED|WORKED|GOT|LEARNED|WENT|MADE|TURNED|SPENT|STARTED|LIVED|GREW|SOLD|PAID|EARNED|LOST|DROPPED|QUIT|BEGAN|SERVED|PLAYED|SLEPT|ONCE|NEVER|ALMOST|ACTUALLY|STILL|ONLY|OWNS|OWNED|BOUGHT|WROTE|TURNED|BECAME|SANG|STUDIED|DID|COULD|WOULD|CAN|HELPED|DATED|MARRIED|HOLDS|HELD|RAN|BUILT|FAILED|BROKE)\b/i;
    const words = t => String(t || '').trim().split(/\s+/).filter(Boolean).length;
    // any verb works ("SET", "SIGNED"…): known ones or an -ED word; short lines so the cover reads at a glance
    const ok = () => { const h = String(post.cover.highlight || '').trim(); return (VERB.test(h) || /^(SET|PUT|WON|HIT|TOOK|GAVE|SIGNED|\w+ED)\b/i.test(h)) && words(h) <= 5 && words(post.cover.bottom) <= 7 && /\?\s*$/.test(String(post.cover.bottom || h)); };
    // Oct 22: single rewrites kept cramming every detail into the bottom line → ask for several short options, keep the first that reads right
    const set = c => { Object.assign(post.cover, { main: c.main, highlight: c.highlight, bottom: c.bottom || '' }); if (post.cover.bottom) { if (!/\?\s*$/.test(post.cover.bottom)) post.cover.bottom += '?'; } else if (!/\?\s*$/.test(post.cover.highlight)) post.cover.highlight += '?'; };
    const options = async why => {
      const r = await chat([{ role: 'system', content: 'Write 4 options for a DID YOU KNOW Instagram cover that reads as ONE short question a person can read in one second. main = ONLY the person\'s name as fans know it; highlight = 2–5 words that START with a verb (the shocking part, shown big in blue); bottom = 2–6 words ending with "?". All caps. Leave details for the slides. Say ONLY what the Wikipedia sentence says (same numbers, no added facts). Examples: "RICK ROSS / WAS A CORRECTIONAL OFFICER / BEFORE HE STARTED RAPPING?", "TRICK DADDY / SERVED 15 MONTHS / IN PRISON BEFORE FAME?", "MARK WAHLBERG / SERVED 45 DAYS / IN JAIL AS A TEEN?". Reply JSON {"options":[{"main":"","highlight":"","bottom":""}]}.' },
        { role: 'user', content: `${why}\nCover now: DID YOU KNOW THAT / ${post.cover.main} / ${post.cover.highlight} / ${post.cover.bottom}\nWikipedia: "${celeb?.quote}"` }]).catch(() => null);
      const before = { ...post.cover };
      for (const c of r?.options || []) { if (!c?.main || !c.highlight) continue; set(c); if (ok()) return true; }
      Object.assign(post.cover, before);
      return false;
    };
    if (!ok() && await options('The cover is too long or does not read as a question.')) console.log(`  celeb cover fixed: ${lines(post.cover)}`);
    if (!ok()) throw new Error(`celeb cover still doesn't read as a question: ${lines(post.cover)}`);
    // the cover fixes can bend the fact (Oct 22 preview: "sentenced to 45 days" when he was sentenced to 3 months and served 45) → checked against the article's sentence
    const check = () => chat([{ role: 'system', content: 'Does this Instagram cover question say exactly what the Wikipedia sentence says (same numbers, same meaning, nothing added)? A shorter cover that leaves details out is fine. Reply JSON {"accurate": true|false, "why": "short"}.' },
      { role: 'user', content: `Cover: ${lines(post.cover)}\nWikipedia: "${celeb?.quote}"` }]).catch(() => null);
    let fc = await check();
    for (let i = 0; i < 2 && fc?.accurate === false; i++) {
      console.log(`  celeb cover not accurate: ${lines(post.cover)} (${fc.why})`);
      if (await options(`The cover is NOT accurate: ${fc.why}`)) fc = await check();
    }
    if (!fc || fc.accurate !== true) throw new Error(`celeb cover isn't accurate: ${lines(post.cover)}`);
  }
  post = sanitize(post);
  post.collaborators = cleanCollabs(post.collaborators);
  // the writer kept copying the JSON example's ECONOMY onto event/food lists (Oct 5–6): upcoming/deals only get fitting labels
  if (/^(upcoming|deals)$/.test(kind) && !/^(EVENTS|FOOD|DEALS|SPORTS)$/.test(String(post.sector || '').toUpperCase())) post.sector = kind === 'deals' ? 'DEALS' : 'EVENTS';
  if (kind === 'celeb') post.sector = String(post.sector || '').toUpperCase() === 'SPORTS' ? 'SPORTS' : 'ENTERTAINMENT';
  if (kind === 'social') post.sector = 'FLORIDA LIFE';
  const SECTORS = /^(NIGHTLIFE|FLORIDA LIFE|ENTERTAINMENT|FOOD|DEALS|EVENTS|ECONOMY|TRAFFIC|WEATHER|REAL ESTATE|CRIME|DEVELOPMENT|TRANSIT|HISTORY|SPORTS|HEALTH|EDUCATION|CITY HALL|WORLD|USA)$/;
  const single = kind === 'feature' || !!topic;
  for (const x of post.slides) {
    if (single && post.sector) x.tag = post.sector;
    if (!SECTORS.test(String(x.tag || '').toUpperCase())) x.tag = post.sector || 'NEWS';
    x.tag = String(x.tag).toUpperCase();
  }
  post.slides = post.slides.slice(0, ALIVE.includes(kind) ? 7 : 5); // owner, Oct 2: people won't read long news carousels

  const sources = [...new Set(post.slides.map(s => s.source).filter(Boolean))];
  // max 4 hashtags: 2 of the post's own + #miami #southflorida
  const tags = [...new Set([...(post.hashtags || []).map(t => '#' + String(t).replace(/^#/, '').replace(/\s/g, '')).slice(0, 2), '#miami', '#southflorida'])].slice(0, 4);
  post.igCaption = [
    post.caption,
    sources.length ? `📰 Sources: ${sources.join(', ')}` : '',
    tags.join(' '),
  ].filter(Boolean).join('\n\n');
  post.kind = kind;
  post.kicker = kicker;
  if (celeb) Object.assign(post, { person: celeb.person, wikiUrl: celeb.wiki.url });
  post.date = nyDate();
  const hour = new Date().toLocaleString('en-US', { timeZone: 'America/New_York', hour: '2-digit', hour12: false });
  post.id = `${post.date}-${kind}${['news', 'celeb', 'social', 'dade'].includes(kind) ? '-' + hour : ''}${ownTopic && !spec.pick ? '-custom' : ''}${preview ? '-preview' : ''}`;
  const dir = path.join(ROOT, 'posts', post.id);
  fs.mkdirSync(dir, { recursive: true });
  step('Finding photos');
  newPost();
  // world carousels: fixed cover title, lead story's photo behind it (owner's format)
  // world: the story's own hook, with "NEWS FROM AROUND THE WORLD" as the small top line (owner's format)
  if (kind === 'world') Object.assign(post.cover, { top: 'NEWS FROM AROUND THE WORLD', blur: false });
  // owner's own topic (no story pick): still look for real photos of it
  if (topic && !storyPhotos.length && !ALIVE.includes(kind) && kind !== 'celeb' && kind !== 'social') {
    for (const a of await bingArticles(topic)) {
      const img = await ogImage(a.url);
      if (img && !storyPhotos.some(x => x.url === img)) storyPhotos.push({ url: img, credit: `Photo: ${a.source}` });
      if (storyPhotos.length >= 6) break;
    }
    storyPhotos = await realPhotosOnly(storyPhotos, topic);
    if (storyPhotos.length) console.log(`  real photos: ${storyPhotos.map(p => p.credit).join(', ')}`);
  }
  // owner (Oct 2): if the agency released video of this story, it goes in as slide 2 and the carousel shrinks to 4 slides
  // Dec 22 (owner): a video isn't required and often music is better: photo-only carousels can carry a trending song (videos
  // can't), which lands them on the Reels tab. So the video slide goes in only when the story IS a video people are talking about.
  const VIDEO_STORY = /\b(video|footage|caught on (camera|video)|bodycam|body cam|dashcam|surveillance|viral clip|filmed|recorded)\b/i;
  let musicFirst = !!(process.env.IG_USERNAME || process.env.IG_SESSIONID);
  try { if (JSON.parse(fs.readFileSync(path.join(ROOT, 'control.json'), 'utf8')).carouselMusic === false) musicFirst = false; } catch {}
  if ((storyText || topic) && !ALIVE.includes(kind) && kind !== 'celeb' && kind !== 'social' && (!musicFirst || VIDEO_STORY.test(storyText || topic))) {
    const { videoForStory } = await import('./clip.mjs');
    const v = await videoForStory(storyText || topic, dir);
    if (v) {
      post.video = { file: path.basename(v.file), agency: v.agency, url: v.url };
      post.slides = post.slides.slice(0, 2);
      post.igCaption = post.igCaption.replace(/\n\n(#)/, `\n\n🎥 Video: ${v.agency}\n\n$1`);
    }
  }
  // real photos first (owner, Oct 2: "too much AI is annoying"): the outlets' photos, reused across slides before any AI
  const real = [];
  for (const [i, sp] of storyPhotos.entries()) { const np = await newsPhoto(sp, dir, `news-${i}`); if (np) real.push(np); }
  // news-style posts with real photos: no AI at all — the real photos carry every slide, and the post gets shorter so a
  // photo doesn't repeat too often (1 photo → cover + 3 slides)
  if (real.length && !ALIVE.includes(kind) && !post.video) post.slides = post.slides.slice(0, Math.max(3, real.length * 2));
  let r = 0;
  for (const [i, item] of [post.cover, ...post.slides].entries()) {
    const reuse = real.length && (i < real.length || !ALIVE.includes(kind)) ? real[r++ % real.length] : null;
    const photo = reuse || await getPhoto(item.photo, dir, i ? `photo-${i}` : 'photo-cover',
      { context: i ? item.headline : [item.top, item.main, item.highlight, item.bottom].filter(Boolean).join(' '),
        ...(kind === 'social' ? { aiFirst: true, hq: !i } : { aiFirst: false }) }); // social: crazy AI party photos, cover on the full model
    if (photo) { item.photoFile = path.basename(photo.file); item.credit = photo.credit; }
    console.log(`  ${i ? '#' + i : 'cover'}: ${photo ? photo.credit : 'no photo'}`);
  }
  // no cover photo (AI budget spent, no stock fit): the best slide photo carries the cover rather than skipping the post
  if (!post.cover.photoFile) { const s = post.slides.find(x => x.photoFile); if (s) { post.cover.photoFile = s.photoFile; post.cover.credit = s.credit; console.log(`  cover: reusing ${s.credit}`); } }
  // never a slide without a picture (owner, Oct 3: "3 photos and then the following slides stopped having photos"):
  // drop photo-less slides while at least 3 remain, otherwise reuse this post's photos
  const bare = post.slides.filter(x => !x.photoFile && !x.video);
  if (bare.length) {
    if (post.slides.length - bare.length >= 3) { post.slides = post.slides.filter(x => x.photoFile || x.video); console.log(`  dropped ${bare.length} slide(s) without a photo`); }
    else { const pool = [post.cover, ...post.slides].filter(x => x.photoFile); bare.forEach((x, i) => { if (pool.length) { const src = pool[i % pool.length]; x.photoFile = src.photoFile; x.credit = src.credit; } }); }
  }
  // brand/team/org logos on white cards (owner: every slideshow should look alive, like the Coffee Day one)
  for (const [i, item] of post.slides.entries()) if (item.logo) item.logoFile = await getLogo(item.logo, dir, `logo-${i + 1}`);
  post.cover.logoFiles = [];
  for (const [i, d] of (post.cover.logos || []).slice(0, 6).entries()) { const f = await getLogo(d, dir, `logo-c${i}`); if (f) post.cover.logoFiles.push(f); }
  writeJSON(path.join(dir, 'post.json'), post);
  console.log(`✔ ${kicker}: ${[post.cover.top, post.cover.main, post.cover.highlight, post.cover.bottom].filter(Boolean).join(' / ')}`);
  for (const s of post.slides) console.log(`   [${s.tag}] ${s.headline}${s.source ? ` (${s.source})` : ''}`);
  return dir;
}

// ---------- rendering (template: full-bleed photo, stacked caps, blue highlight, blue handle bar) ----------
const BLUE = '#1769FF';
const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const font = (file, weight, style = 'normal') => `@font-face { font-family: 'Montserrat'; font-weight: ${weight}; font-style: ${style};
  src: url('data:font/woff2;base64,${fs.readFileSync(path.join(ROOT, 'assets/fonts', file)).toString('base64')}'); }`;
const CSS = `
${font('Montserrat-700.woff2', 700)} ${font('Montserrat-800.woff2', 800)} ${font('Montserrat-900.woff2', 900)} ${font('Montserrat-800i.woff2', 800, 'italic')}
* { margin: 0; box-sizing: border-box; }
body { width: 1080px; height: var(--h); overflow: hidden; background: #000; color: #fff; font-family: 'Montserrat', 'Noto Color Emoji', sans-serif; }
.bg { position: absolute; inset: 0; background-size: cover; background-position: center; }
.shade { position: absolute; inset: 0; }
.caps { font-weight: 900; text-transform: uppercase; letter-spacing: -1px; line-height: .98; text-shadow: 0 4px 24px rgba(0,0,0,.45); }
.blue { color: ${BLUE}; }
.bar { position: absolute; left: 0; right: 0; bottom: 0; height: 118px; background: ${BLUE}; display: flex; align-items: center;
  justify-content: space-between; padding: 0 56px; font-weight: 800; }
.brand { font-style: italic; font-size: 42px; }
.more { font-size: 34px; display: flex; align-items: center; gap: 22px; }
.credit { position: absolute; right: 20px; top: 20px; font-size: 19px; font-weight: 700; color: rgba(255,255,255,.85);
  background: rgba(0,0,0,.45); padding: 6px 12px; border-radius: 8px; max-width: 700px; }
.tag { display: inline-block; padding: 10px 22px; border-radius: 10px; font-weight: 900; font-size: 30px; letter-spacing: 1px; }
.chip { display: inline-block; padding: 10px 24px; border-radius: 14px; font-weight: 900; font-size: 32px; margin-left: 14px; }
.count { position: absolute; left: 24px; top: 20px; font-size: 26px; font-weight: 900; background: rgba(0,0,0,.5); padding: 6px 16px; border-radius: 20px; }
.logo { position: absolute; background: #fff; border-radius: 28px; box-shadow: 0 18px 50px rgba(0,0,0,.45); display: flex; align-items: center; justify-content: center; padding: 22px; }
.logo img { width: 100%; height: 100%; object-fit: contain; }
.bgemoji { position: absolute; right: -60px; bottom: 60px; font-size: 420px; opacity: .14; transform: rotate(-12deg); }
`;
const arrow = `<svg width="64" height="24" viewBox="0 0 64 24"><path d="M0 12h58M48 2l12 10-12 10" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const bar = (right, style = '') => `<div class="bar"${style ? ` style="${style}"` : ''}><span class="brand">getnearapp</span><span class="more">${right}</span></div>`;
// slide themes (owner: every slideshow should look alive): the brand/team color from the writer, else the section's color
const SECTOR_COLORS = { NIGHTLIFE: '#D6168B', 'FLORIDA LIFE': '#0FA36B', DEALS: '#FF6B1A', EVENTS: '#8A2BE2', FOOD: '#E8590C', SPORTS: '#008E97', CRIME: '#C8102E', WEATHER: '#0A84C6', TRAFFIC: '#E0A100',
  TRANSIT: '#2F9E44', ECONOMY: '#1E9E5A', 'REAL ESTATE': '#B8860B', DEVELOPMENT: '#E8590C', HISTORY: '#8B5A2B', HEALTH: '#E03E7A',
  EDUCATION: '#5F3DC4', 'CITY HALL': '#364FC7', WORLD: '#1C7ED6', USA: '#1C3F94', NEWS: BLUE };
const hexOk = c => /^#[0-9a-f]{6}$/i.test(String(c || ''));
const shade = (hex, f) => '#' + [1, 3, 5].map(i => Math.round(parseInt(hex.slice(i, i + 2), 16) * f).toString(16).padStart(2, '0')).join('');
const themeOf = (s, post) => hexOk(s.color) ? s.color : SECTOR_COLORS[String(s.tag || post?.sector || 'NEWS').toUpperCase()] || BLUE;
// widest size (px) that fits `text` on one line of `width` px in Montserrat Black caps
const fit1 = (text, max, width = 980) => Math.min(max, Math.floor(width / (String(text).length * 0.74 + 0.3)));

function dataUrl(dir, file) {
  if (!file || !fs.existsSync(path.join(dir, file))) return null;
  const ext = path.extname(file).slice(1).replace('jpg', 'jpeg');
  return `data:image/${ext};base64,${fs.readFileSync(path.join(dir, file)).toString('base64')}`;
}

// optional graphic marker on the photo ("mark" on the cover or a slide), used sparingly and only when it adds meaning
const MARK_RED = '#FF2A2A';
const markSVG = (mark, top, h) => {
  if (!mark) return '';
  const box = `position:absolute;left:50%;top:${top}px;width:${h}px;height:${h}px;transform:translateX(-50%)`;
  const stamp = t => `<div style="position:absolute;left:50%;top:${top + h * 0.38}px;transform:translateX(-50%) rotate(-8deg);border:10px solid ${MARK_RED};color:${MARK_RED};font-family:'Montserrat';font-weight:900;font-size:${Math.round(h * 0.17)}px;letter-spacing:4px;padding:6px 26px;background:rgba(0,0,0,.35);white-space:nowrap">${esc(t)}</div>`;
  if (mark === 'x') return `<svg style="${box}" viewBox="0 0 100 100"><path d="M14 14L86 86M86 14L14 86" stroke="${MARK_RED}" stroke-width="10" stroke-linecap="round"/></svg>`;
  if (mark === 'circle') return `<svg style="${box}" viewBox="0 0 100 100"><ellipse cx="50" cy="50" rx="40" ry="34" fill="none" stroke="${MARK_RED}" stroke-width="5"/></svg>`;
  if (mark === 'arrow') return `<svg style="position:absolute;left:12%;top:${top + h * 0.1}px;width:${h * 0.5}px;height:${h * 0.5}px" viewBox="0 0 100 100"><path d="M8 8L70 70M70 70L70 34M70 70L34 70" stroke="${MARK_RED}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>`;
  if (/^stamp:/i.test(mark)) return stamp(mark.slice(6).trim().toUpperCase().slice(0, 18));
  return '';
};
// Oct 10: the writer sometimes puts the whole line in "main" AND repeats it as "highlight" ("WHERE SOUTH FLORIDA IS GOING OUT…" + "WHERE SOUTH FLORIDA")
// — split the line around the highlight so it reads once: top+before / HIGHLIGHT / after+bottom
// where a highlight starts in a line, matching whole words only — Oct 13 the cover "SOUTH FLORIDA GOES" + highlight "OUT"
// matched inside "S-OUT-H" and printed "S / OUT / H FLORIDA GOES THIS WEEK"
function wordIndex(text, word) {
  const w = String(word || '').trim(); if (!w) return -1;
  const m = new RegExp(`(^|[^\\p{L}\\p{N}])(${w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})(?![\\p{L}\\p{N}])`, 'iu').exec(String(text || ''));
  return m ? m.index + m[1].length : -1;
}
function splitCover(c0) {
  const c = { ...c0 }, hl = String(c.highlight || '').trim();
  if (!hl) return c;
  const t = String(c.main || ''); const k = wordIndex(t, hl);
  if (k < 0) return c;
  const before = t.slice(0, k).trim(), after = t.slice(k + hl.length).trim();
  c.main = ''; c.top = [c.top, before].filter(Boolean).join(' '); c.bottom = [after, c.bottom].filter(Boolean).join(' ');
  return c;
}
function coverHTML(post, dir, h, o = {}) { // o: textBottom / barBottom / barText (shareslop Reels keep clear of Instagram's caption overlay)
  const c = splitCover(post.cover); const img = dataUrl(dir, c.photoFile);
  // o.big (shareslop, owner Oct 6: "a lil bigger"): never smaller than the floor — long lines wrap instead of shrinking
  const fs = (t, max) => o.big ? fit1(t, Math.round(max * 1.25), o.safe ? 820 : 1040) : fit1(t, max); // one line each; shareslop lines are written short so they come out big
  return `
    ${img && o.fit ? `<div class="bg" style="background-image:url('${img}');filter:blur(30px) brightness(.6);transform:scale(1.15)"></div><div class="bg" style="background:url('${img}') center ${o.fit}px/1080px auto no-repeat"></div>` // owner Oct 14: the 2:3 AI photo was side-cropped in the 9:16 Reel — show it whole, blurred copy behind
    : img ? `<div class="bg" style="background-image:url('${img}');${c.blur ? 'filter:blur(26px);transform:scale(1.12)' : ''}"></div>` : `<div class="bg" style="background:radial-gradient(circle at 50% 30%, #2a3a66, #05070d)"></div>`}
    <div class="shade" style="background:${o.fit ? 'linear-gradient(to bottom, rgba(0,0,0,0) 30%, rgba(0,0,0,.5) 50%, rgba(0,0,0,.78) 66%, rgba(0,0,0,.6) 88%, rgba(0,0,0,.45) 100%)' : o.textBottom ? 'linear-gradient(to bottom, rgba(0,0,0,0) 30%, rgba(0,0,0,.55) 48%, rgba(0,0,0,.9) 66%, #000 82%)' : 'linear-gradient(to bottom, rgba(0,0,0,0) 40%, rgba(0,0,0,.3) 56%, rgba(0,0,0,.82) 84%)'}"></div>
    ${c.blur ? `<div class="caps" style="position:absolute;left:0;right:0;top:${h * 0.22}px;text-align:center;font-size:${h > 1400 ? 300 : 250}px">?</div>` : ''}
    ${img ? markSVG(c.mark, h * 0.08, h * 0.42) : ''}
    ${c.credit && !c.blur ? `<div class="credit">${esc(c.credit)}</div>` : ''}
    ${post.kicker && ALIVE.includes(post.kind) ? `<div style="position:absolute;left:30px;top:24px;background:${BLUE};border-radius:14px;padding:10px 22px;font-weight:900;font-size:30px;letter-spacing:1px">${esc(post.kicker)}</div>` : ''}
    <div style="position:absolute;left:${o.safe ? 110 : 40}px;right:${o.safe ? 150 : 40}px;bottom:${o.textBottom ?? (h > 1400 ? 220 : 150)}px;text-align:center">
      ${(c.logoFiles || []).length && ALIVE.includes(post.kind) ? `<div style="display:flex;gap:18px;justify-content:center;margin-bottom:26px">${c.logoFiles.map(f => dataUrl(dir, f)).filter(Boolean).map(u => `<div style="background:#fff;border-radius:18px;width:${c.logoFiles.length > 4 ? 140 : 170}px;height:${c.logoFiles.length > 4 ? 100 : 120}px;padding:12px;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 30px rgba(0,0,0,.4)"><img src="${u}" style="width:100%;height:100%;object-fit:contain"></div>`).join('')}</div>` : ''}
      ${(c.emojis || []).length && !(c.logoFiles || []).length && ALIVE.includes(post.kind) ? `<div style="font-size:64px;margin-bottom:14px;letter-spacing:12px">${c.emojis.slice(0, 4).map(esc).join('')}</div>` : ''}
      ${post.kind === 'celeb' ? `<div style="display:inline-block;background:${BLUE};border:4px solid #fff;border-radius:16px;padding:8px 28px;font-weight:900;font-size:46px;letter-spacing:1px;margin-bottom:24px;box-shadow:0 8px 30px rgba(0,0,0,.4)">NEARNEWS</div>` : ''}
      ${c.top ? `<div class="caps" style="font-size:${fs(c.top, 68)}px;margin-bottom:10px">${esc(c.top)}</div>` : ''}
      ${c.main ? `<div class="caps" style="font-size:${fs(c.main, 104)}px">${esc(c.main)}</div>` : ''}
      <div class="caps blue" style="font-size:${fs(c.highlight, 168)}px;margin:4px 0">${esc(c.highlight)}</div>
      ${c.bottom ? `<div class="caps" style="font-size:${fs(c.bottom, 104)}px">${esc(c.bottom)}</div>` : ''}
    </div>
    ${o.barBottom && !o.fit ? `<div class="shade" style="top:auto;height:${o.barBottom}px;background:#000"></div>` : ''}
    ${bar(o.barText ? esc(o.barText) : h > 1400 ? `new post on our page ${arrow}` : `swipe for more ${arrow}`, [o.barBottom ? `bottom:${o.barBottom}px` : '', o.safe ? 'padding:0 150px 0 110px' : ''].filter(Boolean).join(';'))}`;
}

// shareslop Reel frame (owner, Oct 6: "use the same NEAR news format"): the news cover look at 1080x1920, text and the blue
// getnearapp bar (with the send-it CTA) lifted above Instagram's caption overlay
export async function renderShareCover(cover, dir, file, cta, h = 1920) { // h 1350 = 4:5 photo post (owner posts it with a song, Oct 6)
  const browser = await launch();
  try {
    const page = await browser.newPage();
    await page.setViewport({ width: 1080, height: h });
    const o = h > 1400 ? { textBottom: 450, barBottom: 330, barText: cta, big: true, fit: 110, safe: true } : { textBottom: 170, barText: cta, big: true }; // safe (owner Oct 16, still cropped): taller phones crop ~55 px off each side of a 9:16 Reel and the like/comment buttons cover the right — keep text and bar inside
    await page.setContent(`<html><head><meta charset="utf-8"><style>${CSS}</style></head><body style="--h:${h}px">${coverHTML({ cover, kind: 'news' }, dir, h, o)}</body></html>`, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: file, type: 'jpeg', quality: 93 });
    return file;
  } finally { await browser.close(); }
}

// classic news look (owner likes it for news: easy on the eyes): full photo on top, black below, blue accents
function newsSlideHTML(s, i, n, dir) {
  const img = dataUrl(dir, s.photoFile);
  const hl = String(s.headline || ''); const k = wordIndex(hl, s.highlight);
  const headline = k >= 0 ? `${esc(hl.slice(0, k))}<span class="blue">${esc(hl.slice(k, k + s.highlight.length))}</span>${esc(hl.slice(k + s.highlight.length))}` : esc(hl);
  const size = Math.max(52, Math.min(84, Math.floor(84 * Math.sqrt(48 / Math.max(48, hl.length)))));
  const red = /CRIME|BREAKING|UPDATE/.test(s.tag || '');
  return `
    <div class="bg" style="background:linear-gradient(to bottom, #0e1c3d 860px, #081226 100%)"></div>
    ${img ? `<div class="bg" style="background-image:url('${img}');bottom:auto;height:860px;filter:saturate(1.2) contrast(1.05)"></div>` : `<div class="bg" style="background:radial-gradient(circle at 50% 20%, #2a4a8f, #081226)"></div>`}
    <div class="shade" style="bottom:auto;height:862px;background:linear-gradient(to bottom, rgba(14,28,61,0) 38%, rgba(14,28,61,.6) 60%, rgba(14,28,61,.9) 78%, #0e1c3d 100%)"></div>
    ${img ? markSVG(s.mark, 90, 460) : ''}
    ${s.credit ? `<div class="credit">${esc(s.credit)}</div>` : ''}
    <div style="position:absolute;left:60px;right:60px;bottom:150px">
      <span class="tag" style="background:${red ? '#FF3B3B' : BLUE}">${esc(s.tag || 'NEWS')}</span>
      <div class="caps" style="font-size:${size}px;margin-top:26px">${headline}</div>
      <div style="margin-top:26px;font-size:42px;font-weight:700;line-height:1.32;color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.6)">${esc(s.body)}</div>
      <div style="margin-top:24px;font-size:28px;font-weight:800;color:rgba(255,255,255,.6)">${[s.place ? '📍 ' + esc(s.place) : '', s.source ? 'Source: ' + esc(s.source) : ''].filter(Boolean).join('  ·  ')}</div>
    </div>
    ${bar(i + 1 < n ? `${i + 1}/${n} ${arrow}` : `${i + 1}/${n}`)}`;
}

// two looks (owner): deals / upcoming get the colorful Coffee Day style; news, brief, world, feature keep the classic news look
const ALIVE = ['deals', 'upcoming'];
const slideHTML = (s, i, n, dir, post) => (ALIVE.includes(post?.kind) ? aliveSlideHTML : newsSlideHTML)(s, i, n, dir, post);

function aliveSlideHTML(s, i, n, dir, post) {
  const img = dataUrl(dir, s.photoFile), logo = dataUrl(dir, s.logoFile);
  const theme = themeOf(s, post), accent = '#FFD24A';
  const hl = String(s.headline || ''); const k = wordIndex(hl, s.highlight);
  const headline = k >= 0 ? `${esc(hl.slice(0, k))}<span style="color:${accent}">${esc(hl.slice(k, k + s.highlight.length))}</span>${esc(hl.slice(k + s.highlight.length))}` : esc(hl);
  const size = Math.max(52, Math.min(84, Math.floor(84 * Math.sqrt(48 / Math.max(48, hl.length)))));
  const red = /CRIME|BREAKING|UPDATE/.test(s.tag || '');
  return `
    <div class="bg" style="background:radial-gradient(circle at 50% 75%, ${theme} 0%, ${shade(theme, 0.45)} 60%, ${shade(theme, 0.22)} 100%)"></div>
    ${s.emoji ? `<div class="bgemoji">${esc(s.emoji)}</div>` : ''}
    ${img ? `<div class="bg" style="background-image:url('${img}');bottom:auto;height:700px"></div>` : ''}
    <div class="shade" style="bottom:auto;height:720px;background:linear-gradient(to bottom, rgba(0,0,0,0) 45%, ${shade(theme, 0.45)} 100%)"></div>
    ${img ? markSVG(s.mark, 90, 460) : ''}
    ${s.credit ? `<div class="credit">${esc(s.credit)}</div>` : ''}
    <div class="count">${i + 1}/${n}</div>
    <div style="position:absolute;left:60px;right:60px;bottom:150px">
      ${logo ? `<div class="logo" style="position:relative;float:right;margin:-40px 0 0 24px;width:230px;height:130px;padding:16px"><img src="${logo}"></div>` : ''}
      <span class="tag" style="background:${red ? '#FF3B3B' : '#fff'};color:${red ? '#fff' : shade(theme, 0.6)}">${s.emoji ? esc(s.emoji) + ' ' : ''}${esc(s.tag || 'NEWS')}</span>${s.chip ? `<span class="chip" style="background:${accent};color:#111">${esc(String(s.chip).toUpperCase().slice(0, 18))}</span>` : ''}
      <div class="caps" style="font-size:${size}px;margin-top:26px">${headline}</div>
      <div style="margin-top:26px;font-size:42px;font-weight:700;line-height:1.32;color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.6)">${esc(s.body)}</div>
      <div style="margin-top:24px;font-size:28px;font-weight:800;color:rgba(255,255,255,.7)">${[s.place ? '📍 ' + esc(s.place) : '', s.source ? 'Source: ' + esc(s.source) : ''].filter(Boolean).join('  ·  ')}</div>
    </div>
    ${bar(i + 1 < n ? `${i + 1}/${n} ${arrow}` : `${i + 1}/${n}`)}`;
}

function ctaHTML(post, dir) {
  const img = dataUrl(dir, post.cover.photoFile);
  return `
    ${ALIVE.includes(post.kind) ? `<div class="bg" style="background:radial-gradient(circle at 50% 30%, #3d86ff 0%, ${BLUE} 45%, #0b3fb3 100%)"></div>
    <div class="bgemoji" style="opacity:.12">📍</div>` : img ? `<div class="bg" style="background-image:url('${img}');filter:blur(30px) brightness(.6) saturate(1.2);transform:scale(1.15)"></div>` : ''}
    <div style="position:absolute;left:60px;right:60px;top:300px;text-align:center">
      <div style="font-size:150px">📍</div>
      <div class="caps" style="font-size:120px;margin-top:20px">STAY <span style="color:#FFD24A">NEAR.</span></div>
      ${post.kind === 'social' ? `<div style="margin-top:40px;font-size:42px;font-weight:700;line-height:1.35">Wish you knew who else around you is from here? <b style="font-weight:900;color:#FFD24A">NEAR</b> shows you who is nearby.</div>
      <div style="margin-top:50px;font-size:34px;font-weight:800;color:rgba(255,255,255,.75)">Download NEAR: link in our bio 📍<br>Follow <b>@getnearapp</b> for real Florida life.</div>` : `<div style="margin-top:40px;font-size:42px;font-weight:700;line-height:1.35">Follow <b style="font-weight:900;color:#FFD24A">@getnearapp</b> for what South Florida is actually talking about.</div>
      <div style="margin-top:50px;font-size:34px;font-weight:800;color:rgba(255,255,255,.75)">Got an only-in-Miami moment?<br>Tag us or DM us to get featured.</div>`}
    </div>
    ${bar(`follow for more ${arrow}`)}`;
}

async function launch() {
  const local = '/opt/pw-browsers/chromium-1194/chrome-linux/chrome';
  return puppeteer.launch({
    headless: true, args: ['--no-sandbox'],
    ...(process.env.PUPPETEER_EXECUTABLE_PATH ? { executablePath: process.env.PUPPETEER_EXECUTABLE_PATH }
      : !process.env.CI && fs.existsSync(local) ? { executablePath: local } : {}),
  });
}

export async function renderCarousel(dir) {
  const post = readJSON(path.join(dir, 'post.json'));
  step(`Rendering ${post.slides.length + 2} slides + story`);
  const browser = await launch();
  const shoot = async (html, file, height) => {
    const page = await browser.newPage();
    await page.setViewport({ width: 1080, height });
    await page.setContent(`<html><head><meta charset="utf-8"><style>${CSS}</style></head><body style="--h:${height}px">${html}</body></html>`, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: file, type: 'jpeg', quality: 92 });
    await page.close();
    return file;
  };
  try {
    const n = post.slides.length;
    const slides = [await shoot(coverHTML(post, dir, 1350), path.join(dir, '00-cover.jpg'), 1350)];
    for (let i = 0; i < n; i++) slides.push(await shoot(slideHTML(post.slides[i], i, n, dir, post), path.join(dir, `${String(i + 1).padStart(2, '0')}.jpg`), 1350));
    if (post.video && fs.existsSync(path.join(dir, post.video.file))) slides.splice(1, 0, path.join(dir, post.video.file)); // cover, video, 2 slides
    else slides.push(await shoot(ctaHTML(post, dir), path.join(dir, '99-cta.jpg'), 1350));
    const story = await shoot(coverHTML(post, dir, 1920), path.join(dir, 'story.jpg'), 1920);
    return { post, slides, story };
  } finally {
    await browser.close();
  }
}

async function chat(messages, tier = 'mini') {
  return chatJSON(messages, tier); // pipeline/llm.mjs: mini model by default, the writer model only for the copy itself
}

async function tiktokWorthy(post, kind) {
  const control = readJSON(path.join(ROOT, 'control.json'));
  if (control.tiktokSlideshows === false) return console.log('  (TikTok: slideshows off, Reels only)'), false; // owner, Sep 30: slideshows don't perform
  const cap = control.tiktokSlideshowsPerDay ?? 3;
  const log = fs.existsSync(path.join(ROOT, 'posted.log')) ? fs.readFileSync(path.join(ROOT, 'posted.log'), 'utf8') : '';
  const today = log.split('\n').filter(l => l.includes(`tiktok:${post.date}-`)).length; // slideshows already sent today
  if (today >= cap) return console.log(`  (TikTok: already ${today} slideshows today)`), false;
  // owner, Oct 8: slideshows back on TikTok, "only social stuff" → control.json tiktokSlideshowKinds (events / free stuff), no news
  if (Array.isArray(control.tiktokSlideshowKinds)) return control.tiktokSlideshowKinds.includes(kind) || (console.log(`  (TikTok: ${kind} isn't a social slideshow)`), false);
  if (kind === 'upcoming' || kind === 'deals') return true;
  if (kind === 'world') return false;
  const r = await chat([{ role: 'system', content: 'Rate 1–10 how well this South Florida carousel would do on TikTok with 18–35 year olds in Miami. High: things happening now or coming up that people can go to, and genuinely viral stories people share and argue about (a wild video, a shocking local moment, a celebrity in Miami, a huge price shock). Low: politics, court procedure, routine crime, world news, dry data. Reply JSON {"score": n, "why": "short"}.' },
    { role: 'user', content: JSON.stringify({ cover: post.cover, slides: post.slides.map(x => x.headline) }) }]).catch(() => ({ score: 0 }));
  console.log(`  TikTok score ${r.score}/10: ${r.why || ''}`);
  return Number(r.score) >= (control.tiktokMinScore ?? 6);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const args = process.argv.slice(2);
  if (args.includes('--ai-photos')) process.env.AI_PHOTOS = '1';
  const topicArg = args.includes('--topic') ? args[args.indexOf('--topic') + 1] : null;
  const kind = args.find(a => !a.startsWith('--') && a !== topicArg) || 'brief';
  const ti = args.indexOf('--topic');
  // owner, Oct 20 ("show me it before"): post a preview the owner approved, exactly as previewed — its post.json is in
  // the repo and its rendered slides are in the "slides" release (out-<id>-NN.jpg)
  if (args.includes('--publish-preview')) {
    const id = args[args.indexOf('--publish-preview') + 1];
    const pdir = path.join(ROOT, 'posts', id);
    const post = readJSON(path.join(pdir, 'post.json'));
    const get = async f => {
      const res = await fetch(`https://github.com/lolerman123456/miami-reels/releases/download/slides/out-${id}-${f}`, { signal: AbortSignal.timeout(60000) });
      if (!res.ok) return null;
      fs.writeFileSync(path.join(pdir, f), Buffer.from(await res.arrayBuffer())); return path.join(pdir, f);
    };
    const names = ['00-cover.jpg', ...post.slides.map((_, i) => `${String(i + 1).padStart(2, '0')}.jpg`), '99-cta.jpg'];
    const slides = []; for (const f of names) { const p = await get(f); if (!p) throw new Error(`preview slide ${f} missing`); slides.push(p); }
    const story = await get('story.jpg');
    const label = id.replace(/-preview$/, '');
    const { publishSlideshow, publishStory } = await import('./publish.mjs');
    await publishSlideshow(slides, post.igCaption, label, { collaborators: post.collaborators });
    if (story) await publishStory(story, label).catch(e => console.log(`(story skipped: ${e.message})`));
    writeJSON(path.join(pdir, 'post.json'), { ...post, approved: true, posted: new Date().toISOString() });
    process.exit(0);
  }
  const dir = args.includes('--render-only') ? path.resolve(ROOT, args[args.indexOf('--render-only') + 1])
    : await writeCarousel(kind, { topic: ti >= 0 ? args[ti + 1] : null, preview: args.includes('--dry-run') });
  const { post, slides, story } = await renderCarousel(dir);
  if (args.includes('--dry-run') || args.includes('--render-only')) console.log(`(dry run) ${slides.length} slides in ${path.relative(ROOT, dir)}`);
  else {
    // never post a blank carousel (owner archived one): the cover and most slides must have a picture
    const withPhoto = post.slides.filter(x => x.photoFile).length;
    if (!post.cover.photoFile || withPhoto < Math.ceil(post.slides.length / 2)) {
      console.log(`✖ Not posting: ${post.cover.photoFile ? '' : 'no cover photo, '}${withPhoto}/${post.slides.length} slides have photos`);
      process.exit(1);
    }
    const { publishSlideshow, publishStory } = await import('./publish.mjs');
    await publishSlideshow(slides, post.igCaption, post.id, { collaborators: post.collaborators }); // Dec 21: slideshows go out as music Reels
    await publishStory(story, post.id).catch(e => console.log(`(story skipped: ${e.message})`));
    // TikTok (owner): only upcoming things and very viral stories. Upcoming carousels always go; others are rated and only
    // strong ones go, at most control.json tiktokSlideshowsPerDay (default 3) a day, as Buffer reminders (owner adds music).
    if (await tiktokWorthy(post, kind)) {
      const { postToTikTok } = await import('./buffer.mjs');
      await postToTikTok({ images: slides, text: post.igCaption, label: post.id, ai: [post.cover, ...post.slides].some(x => /^AI /.test(x?.credit || '')) });
    }
  }
}
