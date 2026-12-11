// Owner, Dec 11: the relatable stickman skits in the new Boris-style 3D look (studio/stick.html) instead of the 2D engine.
// Converts a stickman/truck/scripts.json skit (setting, beats {cam, acts}) into a stick.html spec and renders a silent film.
import fs from 'node:fs';
import path from 'node:path';
const PLACE = { diner: 'diner', cab: 'cab', dock: 'dock', shop: 'shop', office: 'office', restarea: 'restarea', rest: 'restarea' };
const POSE = { talk: 'idle', phone: 'phone', wave: 'wave', point: 'point', facepalm: 'headhands', crossarms: 'cross', shrug: 'shrug', dance: 'cheer', laugh: 'idle', cheer: 'cheer', sit: 'sit', drive: 'drive', hips: 'hips', slump: 'slump' };
const FACE = { cringe: 'worried', awkward: 'worried', confused: 'thinking', sleep: 'tired', mad: 'angry', proud: 'smug' };
const TOPS = ['#2c64c9', '#dd4336', '#26c8be', '#f6b73c', '#7a56a0', '#4e9a3f', '#e4893c'];
export function stickSpec(s, times, total) {
  const n = (s.cast || ['man', 'man']).length, place = PLACE[s.setting] || 'truckstop', mood = s.night ? 'night' : 'day';
  const chars = {}; const off = Math.floor(Math.random() * TOPS.length); for (let i = 0; i < n; i++) chars['c' + i] = { top: TOPS[(off + i) % TOPS.length] };
  const xs = n === 1 ? [0] : n === 2 ? [-.45, .45] : [-.7, 0, .7];
  const state = {}; // carry acts forward
  const shots = s.beats.map((b, i) => {
    for (const [k, a] of Object.entries(b.acts || {})) state[k] = { ...state[k], ...a };
    const t0 = i ? times[i] : 0, t1 = times[i + 1] ?? total;
    const member = k => { const a = state[k] || {}; return { c: 'c' + k, x: xs[k] ?? 0, pose: POSE[a.act] || (place === 'cab' && k == 0 ? 'drive' : 'idle'), face: FACE[a.mood] || a.mood || 'neutral', item: a.item, flip: xs[k] > 0 }; };
    const sh = { t0, t1, place, mood };
    if (b.cam === 'phone') return { ...sh, framing: 'ms', cast: [member(0)], insert: { title: 'TRULOADER', rows: (s.rows || []).map(r => r.split('|')), pick: 0, pickAt: 1 } };
    if (/^\d$/.test(b.cam)) { const k = +b.cam - 1; return { ...sh, framing: 'mcu', cast: [{ ...member(k), x: 0, flip: k > 0 }] }; }
    if (b.cam === 'hero') return { ...sh, framing: 'ms', cast: [{ ...member(0), x: 0, flip: false }] };
    return { ...sh, framing: 'ws', camX: 0, cast: Object.keys(chars).map((_, k) => member(k)) };
  });
  if (shots[0]) shots[0].title = null;
  return { chars, counter: null, duration: total, shots, words: [], caps: [], hi: [], acc: [], brand: null, maps: {} };
}
export async function renderStick(s, times, total, out, audio = null) {
  const spec = stickSpec(s, times, total), f = path.join(path.dirname(out), 'stick-spec.json');
  fs.writeFileSync(f, JSON.stringify(spec));
  const { renderPage } = await import('../studio/render.mjs');
  await renderPage('studio/stick.html', f, out, { audio });
}
