// "Hypergamy, explained for dummies" -- 20 s NEAR test in the 2.5D fast kit (owner's zip, Dec 18). Not posted.
import {makeLook} from '/cartoon/look.js';

const CAPS = [[0.0, 0.54, "HYPERGAMY"], [0.54, 0.96, "IS A"], [0.96, 1.5, "FANCY WORD"], [1.5, 2.09, "FOR DATING"], [2.09, 2.66, "UP"], [2.66, 3.2, "PICKING A"], [3.2, 3.69, "PARTNER WITH"], [3.69, 4.37, "MORE MONEY"], [4.37, 5.0, "STATUS"], [5.11, 5.45, "OR EDUCATION"], [5.45, 6.18, "THAN YOU"], [6.18, 6.54, "FOR MOST"], [6.54, 7.33, "OF HISTORY"], [7.43, 7.9, "WOMEN MARRIED"], [7.9, 8.39, "UP"], [8.73, 8.96, "MEN HELD"], [8.96, 9.33, "THE JOBS"], [9.33, 9.78, "AND THE"], [9.78, 10.25, "CASH"], [10.29, 10.4, "BUT"], [10.4, 10.66, "RESEARCHERS"], [10.66, 11.16, "CHECKED A"], [11.16, 11.55, "HUNDRED AND"], [11.55, 11.74, "TWENTY"], [11.74, 12.33, "COUNTRIES"], [12.39, 13.0, "IN MANY"], [13.0, 13.59, "OF THEM"], [13.59, 13.8, "WHEN A"], [13.8, 14.1, "COUPLE'S"], [14.1, 14.29, "EDUCATION"], [14.29, 14.99, "DIFFERS"], [15.23, 15.51, "THE WIFE"], [15.51, 16.18, "NOW HAS"], [16.18, 16.9, "MORE PLOT"], [16.9, 17.5, "TWIST"], [17.74, 18.19, "NOW IT'S"], [18.19, 18.48, "OFTEN THE"], [18.48, 19.25, "GUYS MARRYING"], [19.25, 19.47, "UP"]];
const SECONDS = 19.94;
const T = s => s / 1.15;          // voice sped up 1.15x

const L = makeLook({bg: '#f3d9e6', fog: '#f1dbe6', fogDensity: 0.02, exposure: 1.05, focus: 2.6, blur: 6.0,
                    bloom: [0.32, 0.5, 0.9], seed: 31});
const {THREE, scene, camera, rnd, tex, line, brush, shade, paint, add, box, at, mix, smooth, INK} = L;

// ---------- painted textures ----------
const font = (px) => `900 ${px}px "Arial Rounded MT Bold", "Nunito", "Arial Black", "DejaVu Sans", sans-serif`;
const border = (g, w, h, k = 10) => { line(g, k, k, w - k, k, k); line(g, w - k, k, w - k, h - k, k + 2); line(g, w - k, h - k, k, h - k, k + 2); line(g, k, h - k, k, k, k); };
const floorTex = tex(1024, 1024, (g, w, h) => {
  const n = 8, s = w / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { g.fillStyle = shade((i + j) % 2 ? '#f7e6c9' : '#e98aa8', (rnd() - 0.5) * 0.05); g.fillRect(i * s, j * s, s, s); }
  brush(g, w, h, '#ffffff', 40, 50, 0.08);
  for (let i = 0; i <= n; i++) { line(g, i * s, 0, i * s, h, 4); line(g, 0, i * s, w, i * s, 4); }
}, [5, 5]);
const wallTex = tex(1024, 1024, (g, w, h) => {
  g.fillStyle = '#7d5fc4'; g.fillRect(0, 0, w, h); brush(g, w, h, '#8c6fd4', 120, 60, 0.3); brush(g, w, h, '#6a4fb0', 80, 50, 0.25);
  for (let x = 0; x < w; x += 128) { g.fillStyle = 'rgba(255,255,255,0.06)'; g.fillRect(x, 0, 60, h); }
}, [4, 1]);
const sign = (txt, bg, fg, sub) => tex(1024, sub ? 420 : 300, (g, w, h) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h); brush(g, w, h, shade(bg, 0.08), 30, 80, 0.3);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = fg;
  g.font = font(txt.length > 9 ? 120 : 150); g.fillText(txt, w / 2, sub ? h * 0.38 : h * 0.52);
  if (sub) { g.font = font(62); g.fillStyle = '#ffd84a'; g.fillText(sub, w / 2, h * 0.76); }
  border(g, w, h);
});
const step = tex(512, 256, (g, w, h) => { g.fillStyle = '#ffe9a8'; g.fillRect(0, 0, w, h); brush(g, w, h, '#fff4cc', 20, 40, 0.4); line(g, 0, 8, w, 8, 8); line(g, 0, h - 8, w, h - 8, 8); });

const M = {
  floor: paint({map: floorTex, roughness: 0.5}), wall: paint({map: wallTex}), step: paint({map: step}),
  gold: paint({color: '#f2c230', roughness: 0.35, metalness: 0.3}), cash: paint({color: '#5cb56a'}), cashBand: paint({color: '#f4f0d8'}),
  book: ['#e2483d', '#3b8fd9', '#4cab6a', '#f2b632', '#9b5fc0'].map(c => paint({color: c, roughness: 0.6})),
  page: paint({color: '#fbf6e6'}), desk: paint({color: '#b5835a'}), black: paint({color: '#2b211c'}),
  globe: paint({map: tex(1024, 512, (g, w, h) => {
    g.fillStyle = '#58a9e6'; g.fillRect(0, 0, w, h); g.fillStyle = '#6cc070';
    for (const [x, y, rx, ry] of [[200, 180, 120, 90], [260, 330, 60, 110], [520, 170, 110, 70], [560, 320, 70, 100], [800, 220, 120, 80], [860, 400, 60, 40]]) { g.beginPath(); g.ellipse(x, y, rx, ry, 0.3, 0, 7); g.fill(); }
    for (let y = 64; y < h; y += 64) line(g, 0, y, w, y, 2, 'rgba(43,33,28,0.35)');
  })}),
};
const neon = (txt, col) => { const m = new THREE.MeshBasicMaterial({map: sign(txt, '#2b1d3a', col), toneMapped: false}); m.color.multiplyScalar(1.15); return m; };

// ---------- light: bright warm key + soft fill, like a TV studio ----------
scene.add(new THREE.HemisphereLight('#fff4ea', '#b48aa8', 1.35));
const key = new THREE.DirectionalLight('#ffe9d2', 1.5); key.position.set(3, 6, 5); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048); key.shadow.camera.left = -16; key.shadow.camera.right = 20; key.shadow.camera.top = 8; key.shadow.camera.bottom = -6; scene.add(key);
const rimL = new THREE.PointLight('#ff8fc4', 1.2, 14); rimL.position.set(-2.5, 3.2, 1.5); scene.add(rimL);
const rimR = new THREE.PointLight('#8fc4ff', 1.0, 14); rimR.position.set(8, 3.2, 1.5); scene.add(rimR);

// ---------- the studio: pink checker floor, purple wall, a neon sign, big golden stairs ----------
add(new THREE.PlaneGeometry(40, 20), M.floor, [6, 0, -3], [-Math.PI / 2, 0, 0], false);
box(40, 5, 0.2, M.wall, [6, 2.5, -5.2], 0.01);
add(new THREE.PlaneGeometry(2.6, 0.76), neon('HYPERGAMY', '#ff7ab8'), [0, 3.0, -5.08], [0, 0, 0], false);
// stairs (4 steps), each 0.32 high, rising toward -z
const STEP_H = 0.32, STEP_D = 0.55;
for (let i = 0; i < 4; i++) box(2.2, STEP_H * (i + 1), STEP_D, M.step, [0, STEP_H * (i + 1) / 2, -0.4 - i * STEP_D], 0.02);
const stepTop = i => STEP_H * (i + 1);
const stepZ = i => -0.4 - i * STEP_D;
for (const x of [-1.25, 1.25]) for (let i = 0; i < 4; i++) box(0.06, 0.9, 0.06, M.gold, [x, stepTop(i) + 0.45, stepZ(i)], 0.01);
// plants + lamps for life
for (const [x, z] of [[-2.4, -1.0], [2.4, -1.0], [4.2, -2], [8.6, -2]]) {
  box(0.35, 0.4, 0.35, paint({color: '#e8e1d2'}), [x, 0.2, z], 0.02);
  add(new THREE.SphereGeometry(0.42, 18, 14), paint({color: '#4cab6a'}), [x, 0.75, z]);
}
for (const x of [-3.2, 3.2, 7.0, 11.0]) { const m = new THREE.MeshBasicMaterial({color: '#fff2c8', toneMapped: false}); m.color.multiplyScalar(1.2); add(new THREE.SphereGeometry(0.16, 18, 14), m, [x, 3.6, -5.0]); }

// podiums: MONEY / STATUS / EDUCATION (x = 6)
const POD = [['MONEY', '#5cb56a', 0.7, 4.9], ['STATUS', '#f2b632', 1.0, 6.0], ['EDUCATION', '#3b8fd9', 0.85, 7.1]];
const podSigns = POD.map(([label, col, h, x]) => {
  box(0.9, h, 0.9, paint({color: col, roughness: 0.4}), [x, h / 2, -1.6], 0.03);
  const m = new THREE.MeshBasicMaterial({map: sign(label, col, '#ffffff'), toneMapped: false});
  add(new THREE.PlaneGeometry(0.88, 0.26), m, [x, h * 0.55, -1.14], [0, 0, 0], false);
  return m;
});
add(new THREE.PlaneGeometry(3.4, 0.7), neon('MORE THAN YOU', '#ffd84a'), [6.0, 3.1, -5.08], [0, 0, 0], false);

// research corner (x = -6): desk, globe, board
box(1.6, 0.75, 0.8, M.desk, [-6, 0.375, -1.5], 0.02);
const globe = add(new THREE.SphereGeometry(0.28, 32, 24), M.globe, [-6.4, 1.08, -1.5]);
box(0.06, 0.3, 0.06, M.gold, [-6.4, 0.9, -1.5], 0.01);
for (let k = 0; k < 4; k++) box(0.42, 0.06, 0.3, M.book[k], [-5.6, 0.78 + k * 0.065, -1.4], 0.005);
add(new THREE.PlaneGeometry(2.4, 1.0), new THREE.MeshBasicMaterial({map: sign('120', '#1f3f78', '#ffffff', 'COUNTRIES'), toneMapped: false}), [-6, 2.6, -5.08]);

// books comparison corner (x = 12)
const pile = (x, n, z = -1.2) => { const out = []; for (let k = 0; k < n; k++) out.push(box(0.5, 0.11, 0.36, M.book[k % 5], [x + (rnd() - 0.5) * 0.04, 0.055 + k * 0.115, z], 0.006)); return out; };
const herBooks = pile(11.45, 9), hisBooks = pile(12.55, 4);
add(new THREE.PlaneGeometry(3.0, 0.75), neon('EDUCATION', '#7ad7ff'), [12, 3.0, -5.08], [0, 0, 0], false);

// props
const cash = box(0.26, 0.12, 0.14, M.cash, [0, 0, 0], 0.01); cash.add(box(0.06, 0.125, 0.145, M.cashBand, [0, 0, 0], 0.005));
const capTop = box(0.42, 0.03, 0.42, M.black, [0, 0, 0], 0.005), capBase = box(0.24, 0.1, 0.24, M.black, [0, 0, 0], 0.01);
const tassel = box(0.02, 0.16, 0.02, M.gold, [0, 0, 0], 0.002);
cash.visible = false; [capTop, capBase, tassel].forEach(o => { o.visible = false; });

// ---------- people ----------
const mia = L.person({seed: 4, hair: '#2b211c', top: '#ff6fa8', topShade: '#d94c86', apron: null, hat: false, buttons: false, zip: false, face: 'smirk', holding: 'none'}, [0, 0, 0.6]);
const leo = L.person({seed: 9, hair: '#6b4228', top: '#3b6fd9', topShade: '#2a4fa8', apron: null, hat: false, buttons: true, tie: '#e2483d', face: 'smirk', holding: 'none'}, [0, stepTop(3), stepZ(3)]);
const rich = [['#5cb56a', '#3f8a4c', '#2b211c'], ['#f2b632', '#c48c1c', '#7a4a2a'], ['#3b8fd9', '#2a63a8', '#3a2a1e']].map(([top, sh, hair], i) =>
  L.person({seed: 20 + i, hair, top, topShade: sh, apron: null, hat: false, buttons: i !== 1, tie: i === 1 ? '#2b211c' : null, face: 'smirk', holding: 'none'}, [POD[i][3], POD[i][2], -1.6]));
const prof = L.person({seed: 40, hair: '#9a9a9a', top: '#f6f3ee', topShade: '#d3cad8', apron: null, hat: false, buttons: true, tie: '#1f3f78', face: 'happy', holding: 'none'}, [-5.2, 0, -0.9]);
const mia2 = L.person({seed: 4, hair: '#2b211c', top: '#ff6fa8', topShade: '#d94c86', apron: null, hat: false, buttons: false, face: 'happy', holding: 'none'}, [11.45, 0, -0.5]);
const leo2 = L.person({seed: 9, hair: '#6b4228', top: '#3b6fd9', topShade: '#2a4fa8', apron: null, hat: false, buttons: true, tie: '#e2483d', face: 'tired', holding: 'none'}, [12.6, 0, -0.5]);

// long hair + a bow for Mia (drawn on her canvas after each pose)
function girl(m) {
  L.redraw(m, c => {
    const g = c.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0);
    const HX = 700, HY = 860;
    for (const s of [-1, 1]) {
      g.beginPath(); g.moveTo(HX + s * 200, HY - 120);
      g.bezierCurveTo(HX + s * 330, HY + 40, HX + s * 320, HY + 330, HX + s * 250, HY + 460);
      g.lineTo(HX + s * 175, HY + 430); g.bezierCurveTo(HX + s * 240, HY + 260, HX + s * 250, HY + 60, HX + s * 170, HY - 40); g.closePath();
      g.fillStyle = '#2b211c'; g.fill(); g.lineWidth = 10; g.strokeStyle = '#1a1410'; g.stroke();
    }
    g.fillStyle = '#ff3d8b';
    for (const s of [-1, 1]) { g.beginPath(); g.moveTo(HX + 150, HY - 205); g.lineTo(HX + 150 + s * 70, HY - 245); g.lineTo(HX + 150 + s * 70, HY - 165); g.closePath(); g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke(); }
  });
}
function put(m, x, y, z) { m.position.set(x, y + m.geometry.parameters.height / 2, z); }
const headY = m => m.position.y + m.geometry.parameters.height / 2 - 0.748;   // head centre in metres
const blink = (t, w) => Math.abs(((t + w) % 2.7) - 1.3) < 0.04;

// ---------- shots (word times / 1.15) ----------
const W = x => T(x);
L.play({
  seconds: SECONDS, fps: 30, fade: 0.18,
  captions: CAPS,
  shots: [
    {from: 0, to: W(3.06), fade: 0, zoom: {start: 1.05, punches: [[0, 0.25, 0.5], [W(2.16), 0.18, 0.35]]}, focusOn: () => mia.position.toArray(),
     camera(t, k) {     // "Hypergamy ... dating up": Mia at the bottom, Leo at the top of the golden stairs
       camera.position.set(...mix([0.8, 1.05, 4.3], [0.5, 1.15, 3.8], smooth(k))); camera.lookAt(-0.05, 1.1, -0.5);
       const up = smooth(at(t, W(2.16), W(2.9)));
       put(mia, -0.2, up * stepTop(0), mix([0.6], [stepZ(0) + 0.05], up)[0]); put(leo, 0.25, stepTop(3), stepZ(3));
       L.face(mia); L.face(leo);
       cash.visible = false;
       L.act(mia, {face: t > W(1.1) ? 'happy' : 'smirk', tilt: -6, lean: -2, blink: blink(t, 0), bob: -Math.abs(Math.sin(t * 9)) * 12 * up});
       girl(mia);
       L.act(leo, {face: 'smirk', wave: t > W(2.1) ? 30 + 14 * Math.sin(t * 17) : undefined, blink: blink(t, 1)});
     }},
    {from: W(3.06), to: W(7.10), zoom: {start: 1.0, creep: 0.12, punches: [[W(4.42), 0.12, 0.3], [W(5.02), 0.12, 0.3], [W(5.94), 0.14, 0.3]]},
     focusOn: () => [6, 1.2, -1.6],
     camera(t, k) {     // "more money, status, or education": the camera slides across three podiums, each lights up
       const x = 4.6 + 2.8 * smooth(k);
       camera.position.set(x, 1.55, 2.2); camera.lookAt(x * 0.6 + 6 * 0.4, 1.3, -1.6);
       const on = [W(4.42), W(5.02), W(5.94)];
       rich.forEach((m, i) => { put(m, POD[i][3], POD[i][2], -1.6); L.face(m);
         const lit = t > on[i];
         L.act(m, {face: lit ? 'happy' : 'smirk', wave: lit ? 30 + 14 * Math.sin(t * 15 + i) : undefined, lean: lit ? 4 : 0, blink: blink(t, i * 0.7)});
         podSigns[i].color.setScalar(lit ? 1.25 : 0.55); });
     }},
    {from: W(7.10), to: W(10.04), zoom: {start: 1.0, punches: [[W(8.54), 0.2, 0.4]]}, focusOn: () => mia.position.toArray(),
     camera(t, k) {     // "For most of history, women married up": the stairs again, wide and warm
       camera.position.set(...mix([-2.4, 2.2, 4.2], [-1.7, 1.8, 3.4], smooth(k))); camera.lookAt(0, 1.2, -1.0);
       cash.visible = false;
       const climb = smooth(at(t, W(7.4), W(9.0)));
       const s = Math.min(2, Math.floor(climb * 3));
       put(mia, -0.25, stepTop(s) * (climb > 0.02 ? 1 : 0), stepZ(s) + 0.1); put(leo, 0.25, stepTop(3), stepZ(3));
       L.face(mia); L.face(leo);
       L.act(mia, {face: 'happy', walk: t * 9.5 * (climb < 1 ? 1 : 0), bob: -Math.abs(Math.sin(t * 9.5)) * 14 * (climb < 1 ? 1 : 0), blink: blink(t, 0.3)}); girl(mia);
       L.act(leo, {face: 'smirk', lean: 3, blink: blink(t, 1.2)});
     }},
    {from: W(10.04), to: W(11.84), fade: 0, zoom: {start: 1.25, punches: [[W(11.24), 0.2, 0.3]]}, focusOn: () => leo.position.toArray(),
     camera(t, k) {     // "Men held the jobs and the cash": close on Leo flashing a stack of cash
       put(leo, 0.25, stepTop(3), stepZ(3));
       camera.position.set(...mix([1.4, 2.1, 0.6], [1.1, 2.1, 0.3], smooth(k))); camera.lookAt(0.25, stepTop(3) + 1.0, stepZ(3));
       L.face(leo);
       const hand = [0.62, stepTop(3) + 0.95 + 0.05 * Math.sin(t * 6), stepZ(3) + 0.12];
       L.act(leo, {face: 'smirk', reach: hand, tilt: 6, blink: blink(t, 0.5)});
       cash.position.set(hand[0], hand[1], hand[2] + 0.02); cash.rotation.set(0, 0, 0.2 * Math.sin(t * 6)); cash.visible = true;
     }},
    {from: W(11.84), to: W(14.25), zoom: {start: 1.0, punches: [[W(12.84), 0.2, 0.4]]}, focusOn: () => prof.position.toArray(),
     camera(t, k) {     // "researchers checked 120 countries": the professor spins the globe
       cash.visible = false;
       camera.position.set(...mix([-4.0, 1.5, 2.4], [-4.6, 1.4, 1.8], smooth(k))); camera.lookAt(-5.9, 1.25, -1.4);
       globe.rotation.y = t * 2.4;
       put(prof, -5.2, 0, -0.9); L.face(prof);
       L.act(prof, {face: t > W(13.28) ? 'happy' : 'smirk', reachL: [-6.15, 1.1, -1.3], tilt: -5, blink: blink(t, 0.2)});
     }},
    {from: W(14.25), to: W(16.43), zoom: {start: 1.0, punches: [[W(16.21), 0.18, 0.35]]}, focusOn: () => [12, 0.9, -0.6],
     camera(t, k) {     // "when a couple's education differs": two piles of books, hers is taller
       camera.position.set(...mix([12.1, 1.45, 5.6], [12.0, 1.4, 5.0], smooth(k))); camera.lookAt(12, 0.9, -0.8);
       const grow = smooth(at(t, W(15.0), W(16.3)));
       herBooks.forEach((b, i) => { b.visible = i < 4 + Math.round(grow * 5); });
       put(mia2, 11.0, 0, -0.4); put(leo2, 13.0, 0, -0.4); L.face(mia2); L.face(leo2);
       L.act(mia2, {face: 'happy', tilt: 6, blink: blink(t, 0.1)}); girl(mia2);
       L.act(leo2, {face: 'tired', tilt: -4, blink: blink(t, 0.9)});
     }},
    {from: W(16.43), to: W(19.16), zoom: {start: 1.15, punches: [[W(17.63), 0.22, 0.35]]}, focusOn: () => mia2.position.toArray(),
     camera(t, k) {     // "the wife now has more": she pops on a graduation cap, he shrugs
       camera.position.set(...mix([11.9, 1.4, 4.0], [11.9, 1.35, 3.5], smooth(k))); camera.lookAt(11.85, 1.0, -0.5);
       herBooks.forEach(b => { b.visible = true; });
       put(mia2, 11.2, 0, -0.5); put(leo2, 12.55, 0, -0.5); L.face(mia2); L.face(leo2);
       const pop = smooth(at(t, W(17.5), W(17.85)));
       const hy = headY(mia2) + 0.2 + (1 - pop) * 0.6;
       capTop.position.set(11.2, hy + 0.05, -0.42); capBase.position.set(11.2, hy - 0.02, -0.42); tassel.position.set(11.37, hy - 0.06, -0.26);
       capTop.rotation.set(0, 0.3, 0.12); capBase.rotation.set(0, 0.3, 0.12);
       [capTop, capBase, tassel].forEach(o => { o.visible = t > W(17.3); });
       L.act(mia2, {face: pop > 0.5 ? 'happy' : 'smirk', wave: pop > 0.5 ? 30 + 14 * Math.sin(t * 16) : undefined, blink: blink(t, 0.4)}); girl(mia2);
       L.act(leo2, {face: t > W(18.3) ? 'shock' : 'tired', lean: t > W(18.3) ? -6 : 0, blink: blink(t, 1.4)});
     }},
    {from: W(19.16), to: SECONDS + 0.1, fade: 0, zoom: {start: 1.0, punches: [[W(19.16), 0.3, 0.35], [W(21.26), 0.18, 0.3]]}, focusOn: () => leo.position.toArray(),
     camera(t, k) {     // "Plot twist. Now it's often the guys marrying up": swapped -- Mia on top, Leo climbing
       [capTop, capBase, tassel].forEach(o => { o.visible = false; });
       camera.position.set(...mix([-1.6, 0.9, 3.2], [-1.2, 1.1, 2.6], smooth(k))); camera.lookAt(0, 1.1, -0.8);
       const climb = smooth(at(t, W(20.4), W(22.1)));
       const s = Math.min(2, Math.floor(climb * 3));
       put(mia, 0.55, stepTop(3), stepZ(3)); put(leo, -0.5, climb > 0.02 ? stepTop(s) : 0, climb > 0.02 ? stepZ(s) + 0.1 : 0.6);
       L.face(mia); L.face(leo);
       L.act(mia, {face: 'smirk', lean: 3, tilt: 8, blink: blink(t, 0.2)}); girl(mia);
       L.act(leo, {face: t < W(20.4) ? 'shock' : 'happy', walk: climb > 0 && climb < 1 ? t * 9.5 : undefined, bob: climb > 0 && climb < 1 ? -Math.abs(Math.sin(t * 9.5)) * 14 : 0, blink: blink(t, 0.8)});
     }},
  ],
  world(t) {},
});
