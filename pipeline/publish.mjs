// Publish to Instagram via the Graph API: Reels (publishReel), carousels (publishCarousel), stories (publishStory).
//   node pipeline/publish.mjs out/001-rudest-cities.mp4 [episodes/001-rudest-cities]
import fs from 'node:fs';
import { formatCaption } from './caption.mjs';
import path from 'node:path';
import { readJSON, ROOT, run } from './util.mjs';
import { serveFilePublicly, serveFilesPublicly } from './tunnel.mjs';

const VERSION = 'v23.0';

export async function publishReel(videoFile, caption, opts = {}) {
  caption = formatCaption(caption); // hashtags at the bottom after 5 dots (owner, Oct 8)
  try {
    return await publishReelOnce(videoFile, caption, opts);
  } catch (e) {
    // Oct 16: Instagram returned status ERROR for a normal viral Reel (same format as ones that posted) → retry once with a fresh container
    if (!/Processing failed|processing timed out/.test(e.message)) throw e;
    console.log(`▶ Instagram: ${e.message} — retrying once in 60 s`);
    await new Promise(r => setTimeout(r, 60000));
    return publishReelOnce(videoFile, caption, opts);
  }
}

async function publishReelOnce(videoFile, caption, { collaborators = [], resumable = false, videoUrl = null } = {}) {
  const token = process.env.INSTAGRAM_ACCESS_TOKEN;
  const igUser = process.env.INSTAGRAM_USER_ID;
  if (!token || !igUser) throw new Error('Set INSTAGRAM_ACCESS_TOKEN and INSTAGRAM_USER_ID in .env');

  // Instagram-Login tokens (IGAA…) use graph.instagram.com; Facebook-Login tokens (EAA…) use graph.facebook.com
  const host = token.startsWith('IG') ? 'graph.instagram.com' : 'graph.facebook.com';
  const api = `https://${host}/${VERSION}`;

  let create, tunnel;
  try {
    if (host === 'graph.instagram.com' && videoUrl) {
      console.log('▶ Instagram: creating Reel container from public URL');
      create = await call(`${api}/${igUser}/media`, { media_type: 'REELS', video_url: videoUrl, caption, share_to_feed: 'true', access_token: token });
    } else if (host === 'graph.instagram.com' && !resumable) {
      // Instagram Login only accepts a public video_url → serve the file through a temporary tunnel
      console.log('▶ Instagram: opening temporary public link');
      tunnel = await serveFilePublicly(videoFile);
      console.log('▶ Instagram: creating Reel container');
      create = await withCollabs(collaborators, extra => call(`${api}/${igUser}/media`, {
        media_type: 'REELS', video_url: tunnel.url, caption, share_to_feed: 'true', access_token: token, ...extra,
      }));
    } else {
      console.log('▶ Instagram: creating Reel container');
      create = await call(`${api}/${igUser}/media`, {
        media_type: 'REELS', upload_type: 'resumable', caption, share_to_feed: 'true', access_token: token,
      });
      console.log('▶ Instagram: uploading video');
      const data = fs.readFileSync(videoFile);
      const up = await fetch(create.uri || `https://rupload.facebook.com/ig-api-upload/${VERSION}/${create.id}`, {
        method: 'POST',
        headers: { Authorization: `OAuth ${token}`, offset: '0', file_size: String(data.length) },
        body: data,
      });
      if (!up.ok) throw new Error(`Upload failed ${up.status}: ${await up.text()}`);
    }

    console.log('▶ Instagram: waiting for processing');
    let done = false;
    for (let i = 0; i < 90 && !done; i++) {
      const s = await (await fetch(`${api}/${create.id}?fields=status_code,status&access_token=${token}`)).json();
      if (s.status_code === 'FINISHED') done = true;
      else if (s.status_code === 'ERROR' || s.status_code === 'EXPIRED') throw new Error('Processing failed: ' + JSON.stringify(s));
      else await new Promise(r => setTimeout(r, 10000));
    }
    if (!done) throw new Error('Instagram processing timed out');
  } finally {
    tunnel?.close();
  }

  return finish(api, igUser, token, create.id, path.basename(videoFile));
}

// Map Reels with a trending song (owner, Oct 5): the Instagram Audio API only works with a Facebook-Login token
// (FB_ACCESS_TOKEN, NEAR Social Publisher app, Jacobo's account with access to the "NEAR APP" Page linked to @getnearapp).
// Picks a trending song from /ig_audio not used in the last 20 music posts, keeps the voice on top (song at 35% — owner Oct 5: 14 was inaudible).
// Dec 4: Jacobo's token now also sees @truloader (Page "Ggg") → pick the account by username (default getnearapp), never "the first one".
// videoUrl: an already-public copy (release link) — skips the tunnel and the re-encode.
export async function publishReelWithMusic(videoFile, caption, { collaborators = [], audioVolume = 35, igUsername = 'getnearapp', videoUrl = null, token: tok = null, song: wanted = null, images = null, pickOnly = false } = {}) {
  caption = formatCaption(caption); // hashtags at the bottom after 5 dots (owner, Oct 8)
  const token = (tok || process.env.FB_ACCESS_TOKEN)?.trim(); // Oct 12: the pasted secret had trailing whitespace — URLs drop it, POST bodies don't ("Cannot parse access token")
  if (!token) throw new Error('FB_ACCESS_TOKEN not set');
  const api = `https://graph.facebook.com/${VERSION}`;
  const pages = await (await fetch(`${api}/me/accounts?fields=instagram_business_account{id,username}&access_token=${token}`)).json();
  const igUser = (pages.data || []).map(p => p.instagram_business_account).find(a => a?.username === igUsername)?.id;
  if (!igUser) throw new Error(`@${igUsername} is not linked to the token's Pages: ` + JSON.stringify(pages.error || (pages.data || []).map(p => p.instagram_business_account?.username)).slice(0, 200));
  const list = await (await fetch(`${api}/ig_audio?audio_type=music&user_id=${igUser}&access_token=${token}`)).json();
  const songs = list.audio || list.data || [];
  if (!songs.length) throw new Error('No trending audio: ' + JSON.stringify(list.error || list).slice(0, 200));
  const logFile = path.join(ROOT, 'posted.log');
  const used = new Set((fs.existsSync(logFile) ? fs.readFileSync(logFile, 'utf8') : '').split('\n').filter(l => l.includes('\taudio:')).slice(-20).map(l => l.split('\taudio:')[1].split('\t')[0]));
  // random pick among the top unused ones: runs that overlap (Oct 12, the 7pm shareslop and the 8pm Reel) can't see each other's
  // audio: lines, so always taking the first unused song gave both the same one
  // Oct 14: a worship song landed on a nightlife Reel — skip religious/kids tracks, and songs whose title was used recently (same song, new id)
  // Oct 27: a song titled "Fucking Shit, Holy Shit" landed on the Halloween raves Reel — skip explicit titles too
  const OFF = /worship|gospel|christ|jesus|hymn|praise|lullab|nursery|kids|bible|\d+ ?hz|frequenc|meditat|sleep|relax|healing|ambient|rain sounds|white noise|f+u+c+k|\bsh[i1]t|b[i1]tch|\bn[i1]gg|\bpuss|\bd[i1]ck|\bcock|\bcunt|\bhoe?s?\b|\bthot|\bass\b|\bslut|\bwhore|explicit/i;
  const usedTitles = new Set((fs.existsSync(logFile) ? fs.readFileSync(logFile, 'utf8') : '').split('\n').filter(l => l.includes('\taudio:')).slice(-20).map(l => (l.split('\t')[2] || '').toLowerCase()));
  // Owner, Dec 5: "the music needs to be trending, not the garbage instrumentals". The /ig_audio list mixes real hits with
  // library filler (instrumentals, slowed edits, deep house, foreign-film tracks): drop those, then prefer known hit artists.
  const FILLER = /instrumental|slowed|sped ?up|reverb|lo-?fi|deep house|type beat|\bbeat\b|karaoke|cover\b|remix|version\)|\(from "|8d|nightcore|piano|acoustic|ambient|chill/i;
  const HITS = /drake|kendrick|travis scott|future|lil baby|21 savage|j\. ?cole|nicki|cardi|megan thee|gunna|lil uzi|playboi carti|young thug|rod wave|nba youngboy|glorilla|sexyy red|central cee|a\$ap|tyler, the creator|don toliver|jung kook|bts|blackpink|rosé|bruno mars|lil baby|drake|future|travis scott|kendrick|21 savage|metro boomin|gunna|lil uzi|post malone|morgan wallen|luke combs|zach bryan|jelly roll|bailey zimmerman|chris stapleton|kane brown|luke bryan|jason aldean|shaboozey|beyonc|sza|doja|cardi|megan thee|glorilla|sexyy red|rod wave|youngboy|nba|lil wayne|kanye|ye\b|j\. ?cole|eminem|50 cent|snoop|ice cube|pitbull|bad bunny|karol g|peso pluma|taylor swift|sabrina carpenter|chappell|billie eilish|olivia rodrigo|the weeknd|bruno mars|ariana|dua lipa|rihanna|usher|chris brown|tyla|tems|burna|wizkid|rema|central cee|benson boone|teddy swims|tommy richman|hozier|imagine dragons|linkin park|ac\/dc|queen|lynyrd|creedence|kenny chesney|alan jackson|george strait|toby keith|tim mcgraw|cody johnson|riley green|warren zeiders|oliver anthony|hardy\b|ernest|thomas rhett|dierks|eric church|miranda lambert|carrie underwood|lainey wilson|megan moroney|ella langley/i;
  // Dec 7: Don Toliver landed on almost every post — skip artists used in the last 4 music posts
  const recentArtists = (fs.existsSync(logFile) ? fs.readFileSync(logFile, 'utf8') : '').split('\n').filter(l => l.includes('\taudio:')).slice(-4).map(l => ((l.split('\t')[2] || '').split(' — ')[1] || '').toLowerCase().split(/,|&| feat/)[0].trim()).filter(Boolean);
  const ok = a => { const t = `${a.title || ''} ${a.display_artist || a.artist || ''}`; return !used.has(String(a.audio_id)) && !recentArtists.some(r => String(a.display_artist || a.artist || '').toLowerCase().includes(r)) && !OFF.test(t) && !FILLER.test(t)
    && !usedTitles.has(`${a.title || ''} — ${a.display_artist || a.artist || ''}`.toLowerCase()); };
  const hits = songs.filter(a => ok(a) && HITS.test(a.display_artist || a.artist || ''));
  console.log(`  Instagram offers ${songs.length} songs; hit artists: ${hits.length}. First 25: ${songs.slice(0, 25).map(a => `${a.title} — ${a.display_artist || a.artist || '?'}`).join(' | ')}`);
  console.log(`  song fields: ${Object.keys(songs[0] || {}).join(', ')}`);
  // Owner, Dec 7: "check the top 100 and choose a song from there" — first look up today's iTunes US Top 100 songs in Instagram's
  // library (search_query) and only accept a result by the same artist; then known hit artists; @truloader never gets library filler.
  let chart = [];
  try {
    // owner, Dec 9: "use famous rappers" — the US Hip-Hop/Rap top 100 first, then the overall top 100
    const rap = await (await fetch('https://itunes.apple.com/us/rss/topsongs/limit=100/genre=18/json')).json().catch(() => ({}));
    const all = await (await fetch('https://itunes.apple.com/us/rss/topsongs/limit=100/json')).json().catch(() => ({}));
    const feed = { feed: { entry: [...(rap.feed?.entry || []), ...(all.feed?.entry || [])] } };
    chart = (feed.feed?.entry || []).map(e => ({ t: e['im:name'].label.replace(/\s*[\[(].*$/, '').trim(), a: e['im:artist'].label }))
      .filter(c => !OFF.test(`${c.t} ${c.a}`) && !/christmas|santa|jingle|snow|holiday|navidad/i.test(c.t));
  } catch (e) { console.log(`  top 100 chart unavailable: ${e.message}`); }
  const norm = x => String(x || '').toLowerCase().replace(/[^a-z0-9 ]/g, '');
  let charted = null;
  if (wanted) { // the owner asked for a specific song (Dec 9: "use Janice STFU")
    const r = await (await fetch(`${api}/ig_audio?audio_type=music&user_id=${igUser}&search_query=${encodeURIComponent(wanted)}&access_token=${token}`)).json().catch(() => ({}));
    const key = norm(wanted).split(' ').filter(w => w.length > 2);
    const all = (r.audio || r.data || []);
    console.log(`  search "${wanted}": ${all.slice(0, 8).map(a => `${a.title} — ${a.display_artist || a.artist}`).join(' | ')}`);
    charted = all.find(a => key.every(k => norm(`${a.title} ${a.display_artist || a.artist}`).includes(k))) || all.find(a => key.some(k => norm(a.title).includes(k))) || null;
    if (!charted) throw new Error(`song "${wanted}" not found in Instagram's library`);
  }
  for (const c of (charted ? [] : chart.slice(0, 50)).sort(() => Math.random() - 0.5).slice(0, 12)) {
    const r = await (await fetch(`${api}/ig_audio?audio_type=music&user_id=${igUser}&search_query=${encodeURIComponent(`${c.t} ${c.a.split(/,|&| feat/i)[0]}`)}&access_token=${token}`)).json().catch(() => ({}));
    const lead = norm(c.a.split(/,|&| feat/i)[0]).trim();
    const m = (r.audio || r.data || []).find(a => ok(a) && norm(a.display_artist || a.artist).includes(lead) && norm(a.title).startsWith(norm(c.t).split(' ')[0]));
    if (m) { charted = m; console.log(`  top 100 match: ${c.t} — ${c.a}`); break; }
  }
  // Instagram's own trending list, by an artist who is on today's Top 100 (Dec 7: @truloader got Don Toliver / Jung Kook but no exact match)
  if (!charted) { const arts = chart.map(c => norm(c.a.split(/,|&| feat/i)[0]).trim()).filter(a => a.length > 2);
    const onChart = songs.filter(a => ok(a) && arts.some(x => norm(a.display_artist || a.artist).includes(x)));
    if (onChart.length) { charted = onChart[Math.floor(Math.random() * Math.min(onChart.length, 4))]; console.log(`  chart artist in Instagram's list: ${charted.display_artist}`); } }
  const clean = songs.slice(0, 30).filter(ok);
  const fresh = hits.length ? hits : clean;
  if (!charted && !fresh.length) { // nothing new: allow an artist used recently rather than no song at all
    const loose = songs.filter(a => !used.has(String(a.audio_id)) && !OFF.test(`${a.title || ''} ${a.display_artist || a.artist || ''}`) && HITS.test(a.display_artist || a.artist || ''));
    if (loose.length) { charted = loose[Math.floor(Math.random() * Math.min(loose.length, 4))]; console.log(`  hit artist (repeat allowed): ${charted.display_artist}`); } }
  const song = charted || (fresh.length ? fresh[Math.floor(Math.random() * Math.min(fresh.length, 6))] : (songs.find(a => !OFF.test(`${a.title || ""} ${a.display_artist || a.artist || ""}`)) || songs[0]));
  console.log(`▶ Instagram: trending song "${song.title}" by ${song.display_artist || '?'} (${song.audio_id})`);
  if (pickOnly) return song;   // Dec 22: the session carousel path only needs the chosen song
  const audio = JSON.stringify({ audio_id: String(song.audio_id), audio_volume: audioVolume, video_volume: 100 });
  if (images) { // Dec 22 (owner: "carousels must be carousels"): a real carousel with the song attached to the carousel container
    const tun = await serveFilesPublicly(images);
    try {
      const kids = [];
      for (const url of tun.urls) kids.push((await call(`${api}/${igUser}/media`, { image_url: url, is_carousel_item: 'true', access_token: token })).id);
      for (const id of kids) await waitReady(api, token, id);
      console.log(`▶ Instagram @${igUsername}: creating carousel container (with music)`);
      const c = await withCollabs(collaborators, extra => call(`${api}/${igUser}/media`, {
        media_type: 'CAROUSEL', children: kids.join(','), caption, audio_configuration: JSON.stringify({ audio_id: String(song.audio_id), audio_volume: 100 }), access_token: token, ...extra }));
      await waitReady(api, token, c.id);
      const link = await finish(api, igUser, token, c.id, path.basename(path.dirname(images[0])));
      fs.appendFileSync(logFile, `${new Date().toISOString()}\taudio:${song.audio_id}\t${song.title} — ${song.display_artist || ''}\t${path.basename(path.dirname(images[0]))}\n`);
      return link;
    } finally { tun.close(); }
  }
  // Oct 5: the resumable upload of the full-quality file failed ("ProcessingFailedError"); send a compressed copy
  // (same settings as the public watch link) through a temporary public link instead, like the Instagram-Login path
  const small = path.join((await import('node:os')).tmpdir(), path.basename(videoFile, '.mp4') + '-ig.mp4'); // outside out/ so later steps don't pick it up
  if (!videoUrl) await run('ffmpeg', ['-loglevel', 'error', '-y', '-i', videoFile, '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', '4500k', '-maxrate', '5500k',
    '-bufsize', '11M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', small]);
  let create, tunnel;
  try {
    if (!videoUrl) { console.log('▶ Instagram: opening temporary public link'); tunnel = await serveFilePublicly(small); }
    console.log(`▶ Instagram @${igUsername}: creating Reel container (with music)`);
    create = await withCollabs(collaborators, extra => call(`${api}/${igUser}/media`, {
      media_type: 'REELS', video_url: videoUrl || tunnel.url, caption, share_to_feed: 'true', audio_configuration: audio, access_token: token, ...extra,
    }));
    console.log('▶ Instagram: waiting for processing');
    await waitReady(api, token, create.id);
  } finally { tunnel?.close(); }
  const link = await finish(api, igUser, token, create.id, path.basename(videoFile));
  fs.appendFileSync(logFile, `${new Date().toISOString()}\taudio:${song.audio_id}\t${song.title} — ${song.display_artist || ''}\t${path.basename(videoFile, '.mp4')}\n`);
  return link;
}

// Music Reels: post with a trending song when the Audio API is set up (control.json "igMusic" not false + FB_ACCESS_TOKEN),
// else (or if it fails) hand them to the owner like before. Returns true if posted.
export async function postMusicReel(videoFile, episode) {
  let on = true;
  try { on = readJSON(path.join(ROOT, 'control.json')).igMusic !== false; } catch {}
  // owner went hands-off (Oct 10): a hand-off means nothing gets posted, so without music the Reel still goes out (plain Reel,
  // Instagram-Login token). Oct 10 7pm/8pm: the FB token expired after 2 h and both slots were lost to the hand-off.
  const plain = async why => {
    console.log(`  (${why} — posting it without music)`);
    try { await publishReel(videoFile, episode.igCaption, { collaborators: episode.collaborators }); return true; }
    catch (e) { console.log(`  (plain post failed too: ${e.message.slice(0, 300)}; handing it to the owner)`); return false; }
  };
  if (!on || !process.env.FB_ACCESS_TOKEN) return plain(`music off: igMusic=${on}, FB_ACCESS_TOKEN ${process.env.FB_ACCESS_TOKEN ? 'set' : 'missing'}`);
  try { await publishReelWithMusic(videoFile, episode.igCaption, { collaborators: episode.collaborators }); return true; }
  catch (e) { return plain(`music post failed: ${e.message.slice(0, 300)}`); }
}

// Carousel of 2–10 JPEGs (Instagram only accepts JPEG for images).
export async function publishCarousel(imageFiles, caption, label, { collaborators = [] } = {}) {
  caption = formatCaption(caption); // hashtags at the bottom after 5 dots (owner, Oct 8)
  const { api, igUser, token } = auth();
  const tunnel = await serveFilesPublicly(imageFiles);
  try {
    console.log(`▶ Instagram: creating carousel (${imageFiles.length} slides)`);
    const children = [];
    for (const url of tunnel.urls) {
      // a slide can also be a video (hook + clip posts): Instagram fetches it the same way
      const media = /\.mp4$/i.test(url) ? { media_type: 'VIDEO', video_url: url } : { image_url: url };
      const c = await call(`${api}/${igUser}/media`, { ...media, is_carousel_item: 'true', access_token: token });
      children.push(c.id);
    }
    for (const id of children) await waitReady(api, token, id);
    const create = await withCollabs(collaborators, extra => call(`${api}/${igUser}/media`, {
      media_type: 'CAROUSEL', children: children.join(','), caption, access_token: token, ...extra,
    }));
    await waitReady(api, token, create.id);
    return await finish(api, igUser, token, create.id, label || path.basename(path.dirname(imageFiles[0])));
  } finally {
    tunnel.close();
  }
}

// Story from a 9:16 JPEG or MP4 (≤60 s).
export async function publishStory(file, label) {
  // owner (Sep 29): they repost other people's stories, so the bot only adds one every so often
  // (control.json "storiesPerDay" / "storyGapHours"; leave storiesPerDay out for a story with every post)
  let c = {};
  try { c = readJSON(path.join(ROOT, 'control.json')); } catch {}
  if (c.storiesPerDay != null) {
    const ny = d => new Date(d).toLocaleDateString('en-CA', { timeZone: 'America/New_York' });
    const log = fs.existsSync(path.join(ROOT, 'posted.log')) ? fs.readFileSync(path.join(ROOT, 'posted.log'), 'utf8') : '';
    const stories = log.split('\n').filter(l => l.split('\t')[1]?.startsWith('story:')).map(l => Date.parse(l.split('\t')[0])).filter(Boolean);
    const today = stories.filter(t => ny(t) === ny(Date.now()));
    const gap = (c.storyGapHours ?? 5) * 3600e3;
    if (today.length >= c.storiesPerDay) { console.log(`(story skipped: already ${today.length} today, limit ${c.storiesPerDay})`); return null; }
    if (stories.length && Date.now() - Math.max(...stories) < gap) { console.log(`(story skipped: last one was under ${c.storyGapHours ?? 5}h ago)`); return null; }
  }
  const { api, igUser, token } = auth();
  if (file.endsWith('.mp4')) {
    // stories max out at 60 s: post a trimmed, lighter copy of longer Reels
    const short = file.replace(/\.mp4$/, '.story.mp4');
    await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', file, '-t', '58', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22',
      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', short]);
    file = short;
  }
  const tunnel = await serveFilePublicly(file);
  try {
    const video = file.endsWith('.mp4');
    console.log(`▶ Instagram: creating story (${video ? 'video' : 'image'})`);
    const create = await call(`${api}/${igUser}/media`, {
      media_type: 'STORIES', [video ? 'video_url' : 'image_url']: tunnel.url, access_token: token,
    });
    await waitReady(api, token, create.id);
    return await finish(api, igUser, token, create.id, `story:${label || path.basename(file)}`);
  } finally {
    tunnel.close();
  }
}

// Invite collaborators (up to 3 usernames); if Instagram rejects them, post without instead of failing.
async function withCollabs(list, make) {
  const users = [...new Set(list || [])].filter(Boolean).slice(0, 3);
  if (!users.length) return make({});
  try {
    const r = await make({ collaborators: JSON.stringify(users) });
    console.log(`  collaborator invites: ${users.map(u => '@' + u).join(', ')}`);
    return r;
  } catch (e) {
    console.log(`  (collaborators rejected: ${e.message.slice(0, 160)}; posting without)`);
    return make({});
  }
}

function auth() {
  const token = process.env.INSTAGRAM_ACCESS_TOKEN;
  const igUser = process.env.INSTAGRAM_USER_ID;
  if (!token || !igUser) throw new Error('Set INSTAGRAM_ACCESS_TOKEN and INSTAGRAM_USER_ID in .env');
  const host = token.startsWith('IG') ? 'graph.instagram.com' : 'graph.facebook.com';
  return { api: `https://${host}/${VERSION}`, igUser, token };
}

async function waitReady(api, token, id) {
  for (let i = 0; i < 90; i++) {
    const s = await (await fetch(`${api}/${id}?fields=status_code,status&access_token=${token}`)).json();
    if (!s.status_code || s.status_code === 'FINISHED') return;
    if (s.status_code === 'ERROR' || s.status_code === 'EXPIRED') throw new Error('Processing failed: ' + JSON.stringify(s));
    await new Promise(r => setTimeout(r, 5000));
  }
  throw new Error('Instagram processing timed out');
}

// Owner's rule: keep feed posts at least an hour apart, including ones the owner posts by hand from the app.
// Before publishing, look at the account's latest post; if it's under MIN_GAP old, wait out the rest.
// Posts we didn't make (manual ones) are added to posted.log so the record stays complete.
const MIN_GAP = Number(process.env.MIN_POST_GAP_MIN || 60) * 60e3;
async function spacing(api, igUser, token) {
  // POST_NOT_BEFORE (epoch s, set for scheduled map Reels): don't post before the slot — Oct 6 the 4pm Reel went out at 2:52 and
  // the 8pm one at 7:16, in the same second as the 7pm shareslop (both waited out the same gap, then published together, same song).
  // So: wait for the slot, then re-check the account after a random 20–150 s jitter until nothing new posted in the last hour.
  const notBefore = (+process.env.POST_NOT_BEFORE || 0) * 1000;
  try {
    for (let round = 0; round < 6; round++) {
      const j = await (await fetch(`${api}/${igUser}/media?fields=timestamp,permalink&limit=5&access_token=${token}`)).json();
      const posts = (j.data || []).map(p => ({ t: Date.parse(p.timestamp.replace(/([+-]\d\d)(\d\d)$/, '$1:$2')), url: p.permalink })).filter(p => p.t);
      const logFile = path.join(ROOT, 'posted.log');
      const log = fs.existsSync(logFile) ? fs.readFileSync(logFile, 'utf8') : '';
      for (const p of posts.filter(p => p.url && !log.includes(p.url.replace(/\/$/, '')) && Date.now() - p.t < 2 * 86400e3).reverse())
        fs.appendFileSync(logFile, `${new Date(p.t).toISOString()}\tmanual (posted from the app)\t${p.url}\n`);
      const last = Math.max(0, ...posts.map(p => p.t));
      const wait = Math.max(last + MIN_GAP, notBefore - 120e3) - Date.now();
      if (wait <= 0 && round > 0) return;
      const jitter = 20e3 + Math.random() * 130e3;
      if (wait > 0) console.log(`⏸ last post ${Math.round((Date.now() - last) / 60e3)} min ago${notBefore > Date.now() ? `, slot at ${new Date(notBefore).toISOString()}` : ''}; waiting ${Math.ceil(wait / 60e3)} min`);
      await new Promise(r => setTimeout(r, Math.max(0, wait) + jitter)); // then look again: another run may have posted meanwhile
    }
  } catch (e) { console.log(`  (couldn't check the last post time: ${e.message}; posting now)`); }
}

async function finish(api, igUser, token, creationId, label) {
  if (!String(label).startsWith('story:')) await spacing(api, igUser, token);
  // a freshly created container sometimes isn't visible yet ("Media Not Found", subcode 2207006) → retry a few times
  let pub;
  for (let i = 0; ; i++) {
    try { pub = await call(`${api}/${igUser}/media_publish`, { creation_id: creationId, access_token: token }); break; }
    catch (e) { if (i >= 3 || !/2207006|Media Not Found/.test(e.message)) throw e; await new Promise(r => setTimeout(r, 15000)); }
  }
  const info = await (await fetch(`${api}/${pub.id}?fields=permalink&access_token=${token}`)).json();
  console.log(`✔ Posted: ${info.permalink || pub.id}`);
  fs.appendFileSync(path.join(ROOT, 'posted.log'), `${new Date().toISOString()}\t${label}\t${info.permalink || pub.id}\n`);
  return info.permalink || pub.id;
}

// Instagram sometimes can't download one file from the temporary tunnel link ("Media download has failed", 2207052 /
// 9004): retry a few times before failing the whole post (Sep 30: one slide out of 8 sank the 12pm carousel).
async function call(url, params) {
  for (let attempt = 1; ; attempt++) {
    const res = await fetch(url, { method: 'POST', body: new URLSearchParams(params) });
    const json = await res.json();
    if (res.ok && !json.error) return json;
    const err = json.error || json;
    if (attempt < 4 && (err.error_subcode === 2207052 || err.code === 9004 || err.is_transient)) {
      console.log(`  (Instagram couldn't fetch the media, retry ${attempt}/3)`);
      await new Promise(r => setTimeout(r, attempt * 10000));
      continue;
    }
    throw new Error(`${url.split('?')[0]} → ${JSON.stringify(err)}`);
  }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const [video, epDir] = process.argv.slice(2);
  if (!video) { console.error('Usage: node pipeline/publish.mjs out/<id>.mp4 [episodes/<id>]'); process.exit(1); }
  const dir = epDir || path.join(ROOT, 'episodes', path.basename(video, '.mp4'));
  const ep = readJSON(path.join(dir, 'episode.json'));
  const { wantsMusic, handToOwner, postToTikTok } = await import('./buffer.mjs');
  const ai = ep.scenes?.some(s => s.image);
  if (wantsMusic(ep)) { // posted with a trending song via the Audio API, else the owner posts it; TikTok gets a Buffer reminder
    if (await postMusicReel(video, ep)) await publishStory(video).catch(e => console.log(`(story skipped: ${e.message})`));
    else await handToOwner(video, ep);
    const logTxt = fs.existsSync(path.join(ROOT, 'posted.log')) ? fs.readFileSync(path.join(ROOT, 'posted.log'), 'utf8') : '';
    if (!logTxt.includes(`tiktok:${path.basename(dir)}\t`)) await postToTikTok({ video: video, text: ep.igCaption, label: path.basename(dir), ai }); // already reminded when it rendered
    process.exit(0);
  }
  await publishReel(video, ep.igCaption, { collaborators: ep.collaborators });
  await publishStory(video).catch(e => console.log(`(story skipped: ${e.message})`));
  if (ep.tiktok) await postToTikTok({ video, text: ep.igCaption, label: path.basename(dir), ai }); // TikTok: upcoming/viral only
}

// Owner, Dec 21: "slideshows must go out with trending music, non-negotiable". The Graph API can't attach music to a
// carousel or a photo, only to a Reel, so a slideshow becomes a vertical Reel (each slide ~3 s on a blurred fill, a slow
// push-in, quick crossfades) posted with a trending song via publishReelWithMusic. Falls back to the plain carousel.
export async function slidesToReel(slides, outFile, { secs = 3.0, coverSecs = 3.4 } = {}) {
  const n = slides.length, fade = 0.3, fps = 30;
  const durs = slides.map((_, i) => (i === 0 ? coverSecs : secs));
  const args = ['-y', '-loglevel', 'error'];
  for (let i = 0; i < n; i++) args.push('-loop', '1', '-t', String(durs[i] + fade), '-i', slides[i]);
  args.push('-f', 'lavfi', '-t', '1', '-i', 'anullsrc=r=44100:cl=stereo');
  const parts = [];
  for (let i = 0; i < n; i++) {
    const fr = Math.round((durs[i] + fade) * fps);
    parts.push(`[${i}:v]split=2[b${i}][f${i}];[b${i}]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.12[bb${i}];` +
      `[f${i}]scale=1080:-2,zoompan=z='min(1.0+0.0007*on,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${fr}:s=1080x1350:fps=${fps}[ff${i}];` +
      `[bb${i}][ff${i}]overlay=(W-w)/2:(H-h)/2,format=yuv420p,setsar=1,fps=${fps},trim=duration=${durs[i] + fade}[v${i}]`);
  }
  let last = 'v0', off = 0;
  for (let i = 1; i < n; i++) { off += durs[i - 1]; parts.push(`[${last}][v${i}]xfade=transition=fade:duration=${fade}:offset=${off.toFixed(2)}[x${i}]`); last = `x${i}`; }
  const total = durs.reduce((a, b) => a + b, 0) + fade;
  args.push('-filter_complex', parts.join(';'), '-map', `[${last}]`, '-map', `${n}:a`, '-af', `apad=whole_dur=${total.toFixed(2)}`,
    '-t', total.toFixed(2), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', String(fps),
    '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', outFile);
  await run('ffmpeg', args);
  return outFile;
}

// Slideshow = a real carousel (owner, Dec 22: "carousels must be carousels") with a trending song on the carousel when Instagram
// accepts it (control.json "carouselMusic" not false); if it refuses, the plain carousel. slidesToReel stays unused for now.
export async function publishSlideshow(slides, caption, label, { collaborators = [] } = {}) {
  let on = true;
  try { on = readJSON(path.join(ROOT, 'control.json')).carouselMusic !== false; } catch {}
  // 1) the account's own session (IG_SESSIONID secret, owner Dec 22): instagrapi album_upload_with_music = a real carousel with a song
  if (on && (process.env.IG_USERNAME || process.env.IG_SESSIONID) && slides.every(f => /\.jpe?g$/i.test(f))) {
    try {
      let want = '';
      try { const s = await publishReelWithMusic(null, caption, { pickOnly: true }); want = `${s.title}|${s.display_artist || s.artist || ''}`; } catch (e) { console.log(`  (song pick: ${e.message.slice(0, 160)})`); }
      const os = await import('node:os');
      const capFile = path.join(os.tmpdir(), `${label}-caption.txt`); fs.writeFileSync(capFile, formatCaption(caption));
      const { spawnSync } = await import('node:child_process');
      const r = spawnSync('python3', [path.join(ROOT, 'pipeline/igcarousel.py'), '--caption-file', capFile, '--song', want, ...slides], { encoding: 'utf8', env: process.env, timeout: 600000 });
      if (r.stderr) console.log(r.stderr.split('\n').filter(l => !/sessionid/i.test(l)).slice(-8).join('\n'));
      const res = JSON.parse((r.stdout || '').trim().split('\n').pop() || '{}');
      if (res.ok) {
        const log = path.join(ROOT, 'posted.log'), now = new Date().toISOString();
        fs.appendFileSync(log, `${now}\t${label}\t${res.url}\n`);
        if (res.audio_id) fs.appendFileSync(log, `${now}\taudio:${res.audio_id}\t${res.song}\t${label}\n`);
        console.log(`  posted ${label} as a carousel with "${res.song}" (session) ${res.url}`);
        return res.url;
      }
      console.log(`  (session carousel failed: ${res.error || r.status})`);
    } catch (e) { console.log(`  (session carousel failed: ${e.message.slice(0, 200)})`); }
  }
  if (on && process.env.FB_ACCESS_TOKEN && slides.every(f => /\.jpe?g$/i.test(f))) {
    try { const link = await publishReelWithMusic(null, caption, { collaborators, images: slides }); console.log(`  posted ${label} as a carousel with music`); return link; }
    catch (e) { console.log(`  (carousel with music refused: ${e.message.slice(0, 400)} — posting the plain carousel)`); }
  }
  return publishCarousel(slides, caption, label, { collaborators });
}
