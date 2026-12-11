// Dynamic captions for the studio pages (owner, Dec 10, example: "why do many / CREATORS / add / crazy"):
// each beat (2-4 spoken words) builds word by word on its timestamp; small bold white words, ONE huge white
// emphasis word (caps, soft glow), and now and then an italic serif word in glowing yellow. Lines are left-aligned
// with a slight stagger, the block sits where the shot says (cap: 'top'|'mid'|'bottom' or a y share).
// window.Captions.draw(X, words, t, {y, W, H, hi:Set, acc:Set})
(function () {
  const ACC = new Set('crazy never actually really always everything nothing lonely slam slams scream screams fail fail. weird secret lie lying lies hours half one alone shortest problem twist itself trick sound'.split(' '));
  const norm = w => w.toLowerCase().replace(/[^a-z0-9%$+']/g, '');
  let beats = null, cacheKey = null;
  function makeBeats(words, hi, acc) {
    const out = []; let cur = [];
    const push = () => { if (cur.length) out.push(cur); cur = []; };
    for (const w of words) {
      cur.push(w);
      const s = cur.map(x => x.w).join(' ');
      if (/[.?!:;]$/.test(w.w) || (/,$/.test(w.w) && cur.length >= 2) || cur.length >= 4 || s.length > 22) push();
    }
    push();
    // merge one-word beats into the previous one (unless it ends a sentence)
    for (let i = out.length - 1; i > 0; i--) if (out[i].length === 1 && !/[.?!]$/.test(out[i - 1][out[i - 1].length - 1].w) && out[i - 1].length < 4) { out[i - 1].push(...out[i]); out.splice(i, 1); }
    let n = 0;
    return out.map(b => {
      const keys = b.map(x => norm(x.w));
      let big = keys.findIndex(k => hi.has(k));
      if (big < 0) big = keys.findIndex(k => /\d/.test(k));
      if (big < 0) { let best = -1, L = 3; keys.forEach((k, i) => { if (k.length > L && !['about', 'there', 'their', 'which', 'would', 'every', 'because', 'that\'s', 'it\'s'].includes(k)) { L = k.length; best = i; } }); big = best; }
      let it = keys.findIndex((k, i) => i !== big && (acc.has(k) || ACC.has(k)));
      if (it < 0 && (n++ % 3 === 1) && b.length >= 3) { let best = -1, L = 3; keys.forEach((k, i) => { if (i !== big && k.length > L) { L = k.length; best = i; } }); it = best; }
      return { words: b, big, it, t0: b[0].start, t1: b[b.length - 1].end };
    });
  }
  function draw(X, words, t, { y = .68, W = 1080, H = 1920, hi = new Set(), acc = new Set(), x0 = 70, maxW = 940, scale = 1, endAt = Infinity } = {}) {
    const key = words.length + ':' + (words[0] && words[0].start);
    if (key !== cacheKey) { beats = makeBeats(words, hi, acc); cacheKey = key; }
    const bi = beats.findIndex((b, i) => t >= b.t0 - .06 && t < (beats[i + 1] ? beats[i + 1].t0 - .06 : b.t1 + .5));
    if (bi < 0) return; const b = beats[bi]; if (t > endAt) return;
    // lay out: small words share lines, big/italic words take their own line
    const S = { small: 66 * scale, big: 150 * scale, it: 128 * scale };
    const font = k => k === 'big' ? `900 ${S.big}px Montserrat` : k === 'it' ? `italic 800 ${S.it}px "Playfair Display"` : `800 ${S.small}px Montserrat`;
    const items = b.words.map((w, i) => ({ w, kind: i === b.big ? 'big' : i === b.it ? 'it' : 'small', text: i === b.big ? w.w.replace(/[,.;:]$/, '').toUpperCase() : w.w.replace(/[,;:]$/, '').toLowerCase() }));
    items.forEach(it => { X.font = font(it.kind); it.width = X.measureText(it.text).width; if (it.kind !== 'small' && it.width > maxW) { const k = maxW / it.width; it.fs = (it.kind === 'big' ? S.big : S.it) * k; it.width = maxW; } });
    const lines = []; let line = null;
    for (const it of items) {
      if (it.kind !== 'small') { lines.push({ items: [it], h: (it.fs || S[it.kind]) * (it.kind === 'it' ? 1.02 : .98) }); line = null; continue; }
      if (!line || line.w + it.width + 20 > maxW) { line = { items: [], w: 0, h: S.small * 1.15 }; lines.push(line); }
      line.items.push(it); line.w += it.width + 20;
    }
    // a small line followed by a big one sits beside it when it fits (like "add CREATORS")
    const total = lines.reduce((a, l) => a + l.h, 0);
    let cy = H * y - total / 2;
    lines.forEach((l, li) => {
      let cx = x0 + (li % 2 ? 26 : 0) * scale;
      cy += l.h;
      for (const it of l.items) {
        const on = t >= it.w.start - .04; if (!on) { cx += it.width + 20; continue; }
        const k = Math.min(1, (t - it.w.start + .04) / .14), pop = it.kind === 'small' ? 1 : 1 + (1 - k) * .25;
        const fs = it.fs || (it.kind === 'small' ? S.small : it.kind === 'big' ? S.big : S.it);
        X.save(); X.globalAlpha = Math.min(1, k * 1.5);
        X.translate(cx, cy - (1 - k) * 14); X.scale(pop, pop);
        X.font = it.fs ? font(it.kind).replace(/\d+(\.\d+)?px/, `${fs}px`) : font(it.kind); X.textAlign = 'left'; X.textBaseline = 'alphabetic';
        X.lineJoin = 'round'; // dark outline under every word so it reads on light 3D rooms too (owner, Dec 10: yellow barely visible)
        X.strokeStyle = 'rgba(10,10,20,.92)'; X.lineWidth = (it.kind === 'small' ? 9 : 14) * scale; X.strokeText(it.text, 0, 0);
        if (it.kind === 'it') { X.shadowColor = 'rgba(255,140,0,.9)'; X.shadowBlur = 26 * scale; X.fillStyle = '#FFB800'; X.fillText(it.text, 0, 0); X.shadowBlur = 0; X.fillText(it.text, 0, 0); }
        else if (it.kind === 'big') { X.shadowColor = 'rgba(255,255,255,.55)'; X.shadowBlur = 30 * scale; X.fillStyle = '#fff'; X.fillText(it.text, 0, 0); X.shadowColor = 'rgba(0,0,0,.55)'; X.shadowBlur = 18; X.fillText(it.text, 0, 0); }
        else { X.shadowColor = 'rgba(0,0,0,.75)'; X.shadowBlur = 16; X.shadowOffsetY = 3; X.fillStyle = '#fff'; X.fillText(it.text, 0, 0); }
        X.restore(); cx += it.width + 20;
      }
    });
  }
  window.Captions = { draw };
})();
