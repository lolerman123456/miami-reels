// Fern-style 3D documentary engine. One shotlist JSON in, frames out.
// Every scene is built from code (three.js): faceless mannequins, dark sets, red suspects,
// evidence boards, maps, counters, typewriter stamps and Shorts captions.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const W = 1080, H = 1920;
const gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
gl.setPixelRatio(1); gl.setSize(W, H, false);
gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0;
gl.outputColorSpace = THREE.SRGBColorSpace;
gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
const PM = new THREE.PMREMGenerator(gl);
const ENV = PM.fromScene(new RoomEnvironment(), 0.04).texture;
const SPARK = (() => { const s = new THREE.Scene(); s.background = new THREE.Color(0x30333a); let q = 3; const r = () => (q = (q * 1664525 + 1013904223) % 4294967296) / 4294967296;
  for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(.6 + r(), .6 + r(), .1), new THREE.MeshBasicMaterial({ color: new THREE.Color().setHSL(.6 * r(), .15, .6 + r() * .4).multiplyScalar(4) }));
    const a = r() * 6.28, b = (r() - .3) * 2.2; m.position.set(Math.cos(a) * 6, b * 3, Math.sin(a) * 6); m.lookAt(0, 0, 0); s.add(m); }
  return PM.fromScene(s, 0).texture; })();

const out = document.createElement('canvas'); out.width = W; out.height = H; document.body.appendChild(out);
const g = out.getContext('2d');

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => (t = clamp(t), t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);
const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);
const rng = s => () => (s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296;
const V = (a) => new THREE.Vector3(...a);
const vlerp = (a, b, t) => V(a).lerp(V(b), t);
function mat(color, rough = .7, metal = 0, extra = {}) { return new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal, ...extra }); }
function tex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
function glowTex(color) { return tex(256, 256, (c, w) => { const gr = c.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); gr.addColorStop(0, color); gr.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = gr; c.fillRect(0, 0, w, w); }); }
function shadowy(o) { o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; }
function spot(sc, color, intensity, pos, target, angle = .5, shadow = true) {
  const l = new THREE.SpotLight(color, intensity, 0, angle, .6, 1.2); l.position.set(...pos); l.target.position.set(...target);
  l.castShadow = shadow; l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -0.0005; sc.add(l, l.target); return l;
}

// ---------- the faceless mannequin ----------
function mannequin(o = {}) {
  const skin = mat(o.skin ?? 0xe9e7e2, .32, 0, { envMap: ENV, envMapIntensity: .6 });
  const coat = mat(o.coat ?? 0x1b1e24, .85), pants = mat(o.pants ?? 0x141619, .9), shoe = mat(0x0a0a0a, .4);
  const cap = (r, l, m) => new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 6, 16), m);
  const root = new THREE.Group(), hips = new THREE.Group(); hips.position.y = .95; root.add(hips);
  const limb = (parent, x, y, r1, l1, r2, l2, m1, m2, endMesh) => {
    const p1 = new THREE.Group(); p1.position.set(x, y, 0); parent.add(p1);
    const a = cap(r1, l1, m1); a.position.y = -(l1 / 2 + r1 * .6); p1.add(a);
    const p2 = new THREE.Group(); p2.position.y = -(l1 + r1 * 1.1); p1.add(p2);
    const b = cap(r2, l2, m2); b.position.y = -(l2 / 2 + r2 * .5); p2.add(b);
    if (endMesh) { endMesh.position.y = -(l2 + r2 * 1.6); p2.add(endMesh); }
    return [p1, p2];
  };
  const foot = new THREE.Mesh(new THREE.BoxGeometry(.1, .07, .24), shoe); foot.geometry.translate(0, 0, .05);
  const [legL, kneeL] = limb(hips, .1, 0, .078, .34, .066, .36, pants, pants, foot);
  const [legR, kneeR] = limb(hips, -.1, 0, .078, .34, .066, .36, pants, pants, foot.clone());
  const torso = cap(.17, .3, coat); torso.scale.set(1.15, 1, .72); torso.position.y = .32; hips.add(torso);
  if (o.longCoat !== false) { const c = new THREE.Mesh(new THREE.CylinderGeometry(.2, .26, .78, 20), coat); c.scale.z = .74; c.position.y = .14; hips.add(c); }
  const neckP = new THREE.Group(); neckP.position.y = .6; hips.add(neckP);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(.045, .05, .1, 12), skin); neck.position.y = .03; neckP.add(neck);
  const head = new THREE.Mesh(new THREE.SphereGeometry(.118, 32, 24), skin); head.scale.set(.88, 1.16, .96); head.position.y = .19; neckP.add(head);
  if (o.hat) { const h = new THREE.Mesh(new THREE.CylinderGeometry(.1, .11, .08, 20), mat(o.hatColor ?? 0x111318, .6)); h.position.y = .3; const b = new THREE.Mesh(new THREE.CylinderGeometry(.13, .13, .012, 20), h.material); b.position.set(0, .265, .03); neckP.add(h, b); }
  const hand = new THREE.Mesh(new THREE.SphereGeometry(.048, 16, 12), skin);
  const [armL, elbowL] = limb(hips, .235, .5, .056, .25, .05, .23, coat, coat, hand);
  const [armR, elbowR] = limb(hips, -.235, .5, .056, .25, .05, .23, coat, coat, hand.clone());
  armL.rotation.z = .08; armR.rotation.z = -.08;
  shadowy(root);
  const J = { root, hips, legL, legR, kneeL, kneeR, armL, armR, elbowL, elbowR, neckP, torso };
  J.walk = (ph, amp = 1) => {
    const s = Math.sin(ph);
    legL.rotation.x = -.42 * s * amp; legR.rotation.x = .42 * s * amp;
    kneeL.rotation.x = (.08 + .55 * Math.max(0, Math.sin(ph + 1.7))) * amp; kneeR.rotation.x = (.08 + .55 * Math.max(0, Math.sin(ph + 1.7 + Math.PI))) * amp;
    armL.rotation.x = .32 * s * amp; armR.rotation.x = -.32 * s * amp; elbowL.rotation.x = elbowR.rotation.x = -.22;
    hips.position.y = .95 + .022 * Math.abs(Math.cos(ph)) * amp;
  };
  J.stand = () => { J.walk(0, 0); elbowL.rotation.x = elbowR.rotation.x = -.08; };
  J.sit = () => { hips.position.y = .5; legL.rotation.x = legR.rotation.x = -Math.PI / 2; kneeL.rotation.x = kneeR.rotation.x = Math.PI / 2;
    armL.rotation.x = armR.rotation.x = -.55; elbowL.rotation.x = elbowR.rotation.x = -.9; neckP.rotation.x = .35; torso.rotation.x = .1; };
  J.stand();
  return J;
}
// silhouette version: black body, red outline, red haze behind
function suspect(o = {}) {
  const J = mannequin({ ...o, coat: 0x050505, pants: 0x050505, skin: 0x070707 });
  const red = new THREE.MeshBasicMaterial({ color: o.glow ?? 0xff1a12, side: THREE.BackSide });
  const shells = [];
  J.root.traverse(m => { if (m.isMesh) shells.push(m); });
  shells.forEach(m => { const s = new THREE.Mesh(m.geometry, red); s.scale.setScalar(1.07); m.add(s); });
  const haze = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('rgba(255,30,20,0.55)'), blending: THREE.AdditiveBlending, depthWrite: false }));
  haze.scale.set(2.2, 3.2, 1); haze.position.set(0, 1.1, -.5); J.root.add(haze);
  return J;
}

// ---------- 2D overlays ----------
const F = { type: '"Special Elite", monospace', bold: '"Archivo Black", Impact, sans-serif' };
function paperTag(text, x, y, rot, a, size = 38) {
  if (a <= 0) return;
  g.save(); g.translate(x, y); g.rotate(rot); const s = .6 + .4 * easeOut(a); g.scale(s, s); g.globalAlpha = clamp(a * 2);
  g.font = `${size}px ${F.type}`; const w = g.measureText(text).width + size * 1.1, h = size * 1.55;
  g.fillStyle = '#e3dcae'; g.beginPath(); const r = rng(text.length * 97);
  g.moveTo(-w / 2, -h / 2); for (let i = 0; i <= 10; i++) g.lineTo(-w / 2 + w * i / 10, -h / 2 + (r() - .5) * 5);
  for (let i = 0; i <= 4; i++) g.lineTo(w / 2 + (r() - .5) * 6, -h / 2 + h * i / 4);
  for (let i = 10; i >= 0; i--) g.lineTo(-w / 2 + w * i / 10, h / 2 + (r() - .5) * 5);
  for (let i = 4; i >= 0; i--) g.lineTo(-w / 2 + (r() - .5) * 6, -h / 2 + h * i / 4);
  g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 18; g.shadowOffsetY = 6; g.fill(); g.shadowColor = 'transparent';
  g.fillStyle = '#16140f'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 0, 3);
  g.restore();
}
function typewriter(lines, x, y, lt, start = .2, size = 44) {
  g.save(); g.font = `${size}px ${F.type}`; g.textBaseline = 'alphabetic'; g.shadowColor = 'rgba(0,0,0,.9)'; g.shadowBlur = 12;
  let chars = Math.floor((lt - start) * 22);
  lines.forEach((ln, i) => { const shown = ln.slice(0, clamp(chars, 0, ln.length)); chars -= ln.length + 4;
    g.fillStyle = i === 0 ? '#f2efe6' : '#ff3b2f'; g.fillText(shown, x, y + i * size * 1.35); });
  g.restore();
}
function bigCounter(txt, sub, y, a) {
  if (a <= 0) return; g.save(); g.globalAlpha = clamp(a * 3); g.textAlign = 'center';
  const bg = g.createRadialGradient(W / 2, y - 20, 0, W / 2, y - 20, 460); bg.addColorStop(0, 'rgba(0,0,0,.75)'); bg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = bg; g.fillRect(0, y - 300, W, 500);
  g.font = `150px ${F.bold}`; g.lineWidth = 14; g.strokeStyle = 'rgba(0,0,0,.85)'; g.strokeText(txt, W / 2, y); g.fillStyle = '#fff'; g.fillText(txt, W / 2, y);
  if (sub) { g.font = `44px ${F.type}`; g.fillStyle = '#ff3b2f'; g.fillText(sub, W / 2, y + 70); }
  g.restore();
}
function captions(shot, lt) {
  const words = shot._words; if (!words?.length) return;
  let i = -1; for (let k = 0; k < words.length; k++) if (lt >= words[k][1]) i = k;
  if (i < 0 || lt > shot._capEnd) return;
  const c0 = Math.floor(i / 3) * 3, chunk = words.slice(c0, c0 + 3);
  const age = lt - words[c0][1], s = 1 + .12 * (1 - easeOut(age / .12));
  g.save(); g.translate(W / 2, 1250); g.scale(s, s); g.font = `76px ${F.bold}`; g.textAlign = 'left'; g.textBaseline = 'middle';
  const parts = chunk.map(w => w[0].toUpperCase()); const sp = 22;
  const total = parts.reduce((a, p) => a + g.measureText(p).width, 0) + sp * (parts.length - 1);
  if (total > W - 140) { const k = (W - 140) / total; g.scale(k, k); }
  let x = -total / 2;
  parts.forEach((p, k) => { g.lineWidth = 16; g.lineJoin = 'round'; g.strokeStyle = '#000'; g.strokeText(p, x, 0);
    g.fillStyle = (c0 + k === i) ? '#ffffff' : 'rgba(255,255,255,.72)'; if (shot.redWords?.includes(p.replace(/[^A-Z0-9$,]/g, ''))) g.fillStyle = '#ff3b2f';
    g.fillText(p, x, 0); x += g.measureText(p).width + sp; });
  g.restore();
}
function project(cam, at) { const v = V(at).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H, v.z]; }

// ---------- scenes ----------
const SCENES = {};

SCENES.city = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x04060a); sc.fog = new THREE.FogExp2(0x0b1220, .028);
  const cam = new THREE.PerspectiveCamera(40, W / H, .1, 300); const r = rng(7);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 260), mat(0x0b0d11, .18, .7, { envMap: ENV, envMapIntensity: .25 })); ground.rotation.x = -Math.PI / 2; ground.position.z = -100; ground.receiveShadow = true; sc.add(ground);
  for (const x of [-5.2, 5.2]) { const sw = new THREE.Mesh(new THREE.BoxGeometry(3, .14, 260), mat(0x17191d, .8)); sw.position.set(x, .07, -100); sw.receiveShadow = true; sc.add(sw); }
  const winDraw = lit => (c, w, h) => { c.fillStyle = lit ? '#000' : '#15171b'; c.fillRect(0, 0, w, h);
    for (let y = 14; y < h; y += 42) for (let x = 12; x < w; x += 34) { const on = r() < .3; c.fillStyle = lit ? (on ? `hsl(${32 + r() * 14},85%,${52 + r() * 22}%)` : '#000') : '#090a0c'; c.fillRect(x, y, 18, 26); } };
  for (const side of [-1, 1]) for (let z = 6; z > -150;) {
    const w = 6 + r() * 4, h = 9 + r() * 20, d = 9;
    const lit = tex(256, 512, winDraw(true)), fac = tex(256, 512, winDraw(false));
    [lit, fac].forEach(t => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(d / 13, h / 22); });
    const b = new THREE.Mesh(new THREE.BoxGeometry(d, h, w), mat(0xffffff, .85, 0, { map: fac, emissiveMap: lit, emissive: 0xffffff, emissiveIntensity: 2.4 }));
    b.position.set(side * (6.8 + d / 2), h / 2, z - w / 2); sc.add(b);
    if (r() < .55) { const roof = new THREE.Mesh(new THREE.ConeGeometry(w * .62, 3.5, 4), mat(0x101215, .9)); roof.rotation.y = Math.PI / 4; roof.scale.set(d / w, 1, 1); roof.position.set(b.position.x, h + 1.7, b.position.z); sc.add(roof); }
    z -= w + .4;
  }
  const spire = new THREE.Group(); spire.add(new THREE.Mesh(new THREE.BoxGeometry(5, 46, 5), mat(0x0d0f13, .9)));
  const cone = new THREE.Mesh(new THREE.ConeGeometry(3.4, 30, 8), mat(0x0d0f13, .9)); cone.position.y = 38; spire.add(cone); spire.position.set(0, 23, -165); sc.add(spire);
  const pool = glowTex('rgba(255,190,110,0.9)');
  for (let z = 2; z > -120; z -= 13) for (const x of [-4.2, 4.2]) {
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(.06, .08, 4.6, 8), mat(0x0a0a0a, .5)); pole.position.set(x, 2.3, z); sc.add(pole);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(.2, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffd8a0 })); bulb.position.set(x, 4.6, z); sc.add(bulb);
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: pool, blending: THREE.AdditiveBlending, depthWrite: false, opacity: .55 })); halo.scale.set(2.6, 2.6, 1); halo.position.copy(bulb.position); sc.add(halo);
    const refl = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 9), new THREE.MeshBasicMaterial({ map: pool, blending: THREE.AdditiveBlending, transparent: true, opacity: .35, depthWrite: false })); refl.rotation.x = -Math.PI / 2; refl.position.set(x * .9, .02, z + 3.5); sc.add(refl);
  }
  for (const z of [-2, -15, -28]) { const p = new THREE.PointLight(0xffc488, 14, 22, 1.6); p.position.set(z === -15 ? 4.2 : -4.2, 4.4, z); sc.add(p); }
  const moon = new THREE.DirectionalLight(0x6d86ff, .35); moon.position.set(-20, 40, 10); sc.add(moon);
  const man = mannequin({ hat: true }); man.root.rotation.y = Math.PI; sc.add(man.root);
  return { sc, cam, update(lt, p) {
    const z = 9 - lt * .9; cam.position.set(.6, 1.65 + p * .25, z); cam.lookAt(0, 4.5 + p, z - 60);
    const mz = 1 - lt * 1.25; man.root.position.set(4, .14, mz); man.walk(-mz / 1.45 * Math.PI * 2);
  }, overlay(lt) { if (s.stamp) typewriter([].concat(s.stamp), 70, 1560, lt); } };
};

SCENES.vault = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x020202); sc.fog = new THREE.Fog(0x020203, 8, 38);
  const cam = new THREE.PerspectiveCamera(40, W / H, .1, 100); const L = 34;
  const conc = tex(512, 512, (c, w, h) => { c.fillStyle = '#3a3b3d'; c.fillRect(0, 0, w, h); const r = rng(5); for (let i = 0; i < 9000; i++) { c.fillStyle = `rgba(${r() < .5 ? 0 : 255},${r() < .5 ? 0 : 255},${r() < .5 ? 0 : 255},.04)`; c.fillRect(r() * w, r() * h, 2, 2); } c.strokeStyle = 'rgba(0,0,0,.35)'; c.lineWidth = 3; for (let y = 0; y < h; y += 128) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); } });
  conc.wrapS = conc.wrapT = THREE.RepeatWrapping; conc.repeat.set(10, 1);
  const room = new THREE.Mesh(new THREE.BoxGeometry(4.2, 3.2, L), mat(0x8a8a8a, .9, 0, { map: conc, side: THREE.BackSide })); room.position.set(0, 1.6, -L / 2 + 4); room.receiveShadow = true; sc.add(room);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(4.2, L), mat(0x1c1d1f, .35, .3, { envMap: ENV, envMapIntensity: .3 })); floor.rotation.x = -Math.PI / 2; floor.position.set(0, .005, -L / 2 + 4); floor.receiveShadow = true; sc.add(floor);
  for (let z = 2; z > -L + 4; z -= 4) { const strip = new THREE.Mesh(new THREE.BoxGeometry(.25, .04, 1.8), new THREE.MeshBasicMaterial({ color: 0xdfe9ff })); strip.position.set(0, 3.17, z); sc.add(strip); }
  [-4, -14].forEach((z, i) => { const l = spot(sc, 0xcfdcff, 60, [0, 3.1, z], [0, 0, z - 1.5], .95, i === 0); });
  const amb = new THREE.HemisphereLight(0x8090a0, 0x050505, .25); sc.add(amb);
  const dz = -L + 4.2;
  if (s.door !== false) {
    const metal = mat(0x9a9ea4, .32, .95, { envMap: ENV, envMapIntensity: 1.2 });
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 3.2), mat(0x2a2c30, .5, .6, { envMap: ENV })); wall.position.set(0, 1.6, dz + .01); sc.add(wall);
    const door = new THREE.Group(); door.position.set(0, 1.45, dz + .25);
    const disk = new THREE.Mesh(new THREE.CylinderGeometry(1.25, 1.25, .4, 64), metal); disk.rotation.x = Math.PI / 2; door.add(disk);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(1.33, .09, 16, 64), metal); door.add(ring);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(.16, .16, .25, 24), metal); hub.rotation.x = Math.PI / 2; hub.position.z = .3; door.add(hub);
    const wheel = new THREE.Group(); wheel.position.z = .38; door.add(wheel);
    wheel.add(new THREE.Mesh(new THREE.TorusGeometry(.48, .035, 12, 48), metal));
    for (let i = 0; i < 3; i++) { const sp = new THREE.Mesh(new THREE.CylinderGeometry(.025, .025, .96, 8), metal); sp.rotation.z = i * Math.PI / 3; wheel.add(sp); }
    for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2, b = new THREE.Mesh(new THREE.CylinderGeometry(.05, .05, .1, 12), metal); b.rotation.x = Math.PI / 2; b.position.set(Math.cos(a) * 1.1, Math.sin(a) * 1.1, .22); door.add(b); }
    sc.add(shadowy(door));
    spot(sc, 0xfff1dc, 90, [0, 3, dz + 4], [0, 1.4, dz], .55, false);
  }
  const man = s.man !== false ? mannequin({ hat: s.hat }) : null; if (man) { man.root.rotation.y = Math.PI; sc.add(man.root); }
  const guards = [];
  if (s.guards) for (const x of [-1.35, 1.35]) { const gd = mannequin({ coat: 0x1d2433, pants: 0x161b25, longCoat: false, hat: true, hatColor: 0x0f1420 }); gd.root.position.set(x, 0, -9); gd.root.rotation.y = -Math.sign(x) * Math.PI / 2; gd.armL.rotation.x = gd.armR.rotation.x = .1; sc.add(gd.root); guards.push(gd); }
  return { sc, cam, update(lt, p) {
    const c0 = s.cam0 ?? [.5, 1.55, 3.2], c1 = s.cam1 ?? [-.3, 1.4, -3.5];
    cam.position.copy(vlerp(c0, c1, ease(p))); cam.lookAt(0, 1.35, dz);
    if (man) { const z = (s.manZ ?? -1) - lt * 1.15; man.root.position.set(.15, 0, z); man.walk(-z / 1.4 * Math.PI * 2); }
    guards.forEach((gd, i) => { gd.neckP.rotation.y = man ? clamp((man.root.position.z - gd.root.position.z) * .25, -.6, .6) * (i ? 1 : -1) : 0; });
  } };
};

SCENES.pen = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x050403);
  const cam = new THREE.PerspectiveCamera(32, W / H, .01, 50);
  const man = mannequin({ coat: 0x1e2128, longCoat: true }); sc.add(man.root);
  const blinds = tex(512, 1024, (c, w, h) => { c.fillStyle = '#000'; c.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 44) { const gr = c.createLinearGradient(0, y, 0, y + 30); gr.addColorStop(0, 'rgba(255,214,160,0)'); gr.addColorStop(.5, 'rgba(255,214,160,.85)'); gr.addColorStop(1, 'rgba(255,214,160,0)'); c.fillStyle = gr; c.fillRect(0, y, w, 30); } });
  const win = new THREE.Mesh(new THREE.PlaneGeometry(3, 4), new THREE.MeshBasicMaterial({ map: blinds, transparent: true, opacity: .35 })); win.position.set(-1.2, 1.8, -3.2); sc.add(win);
  const key = spot(sc, 0xffd2a0, 30, [1.6, 2.4, 1.6], [0, 1.4, 0], .5, true);
  const rim = new THREE.DirectionalLight(0x7f9dff, 1.6); rim.position.set(-2, 2, -2); sc.add(rim);
  sc.add(new THREE.AmbientLight(0x202020, .4));
  const gold = mat(0xd4af37, .25, 1, { envMap: ENV, envMapIntensity: 1.5 });
  const pen = new THREE.Group(); pen.position.set(-.085, .95 + .36, .175);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(.0095, .0095, .14, 20), mat(0x050505, .15, .2, { envMap: ENV, envMapIntensity: 1 })); pen.add(body);
  const top = new THREE.Mesh(new THREE.CylinderGeometry(.0105, .0105, .03, 20), gold); top.position.y = .055; pen.add(top);
  const clip = new THREE.Mesh(new THREE.BoxGeometry(.004, .07, .004), gold); clip.position.set(0, .03, .012); pen.add(clip);
  const led = new THREE.Mesh(new THREE.SphereGeometry(.0035, 12, 8), new THREE.MeshBasicMaterial({ color: 0xff2010 })); led.position.set(0, .073, .006); pen.add(led);
  const ledGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('rgba(255,40,20,1)'), blending: THREE.AdditiveBlending, depthWrite: false })); ledGlow.scale.set(.04, .04, 1); led.add(ledGlow);
  const pocket = new THREE.Mesh(new THREE.BoxGeometry(.11, .012, .02), mat(0x16181d, .9)); pocket.position.set(-.085, .95 + .32, .168); sc.add(pocket);
  sc.add(pen);
  return { sc, cam, update(lt, p) {
    const pp = pen.position, k = ease(clamp((p - .15) / .8));
    cam.position.set(lerp(pp.x + .07, .2, k), lerp(pp.y + .03, 1.6, k), lerp(pp.z + .42, 2.7, k));
    cam.lookAt(lerp(pp.x, 0, k), lerp(pp.y + .02, 1.5, k), lerp(pp.z, 0, k));
    const on = Math.floor(lt * 2) % 2 === 0; led.visible = on;
  }, overlay(lt) {
    g.save(); g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = 5; const m = 90, L = 70;
    [[m, 300, 1, 1], [W - m, 300, -1, 1], [m, 1500, 1, -1], [W - m, 1500, -1, -1]].forEach(([x, y, dx, dy]) => { g.beginPath(); g.moveTo(x, y + dy * L); g.lineTo(x, y); g.lineTo(x + dx * L, y); g.stroke(); });
    g.font = `46px ${F.type}`; g.fillStyle = '#fff'; g.fillText('REC', m + 70, 360); if (Math.floor(lt * 2) % 2 === 0) { g.fillStyle = '#ff2a1a'; g.beginPath(); g.arc(m + 40, 345, 15, 0, 7); g.fill(); }
    const sec = Math.floor(lt); g.fillStyle = '#fff'; g.textAlign = 'right'; g.fillText(`00:00:${String(sec).padStart(2, '0')}`, W - m - 10, 360); g.restore();
  } };
};

SCENES.suspects = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x000000);
  const cam = new THREE.PerspectiveCamera(38, W / H, .1, 60);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), mat(0x050505, .15, .8, { envMap: ENV, envMapIntensity: .15 })); floor.rotation.x = -Math.PI / 2; sc.add(floor);
  const spots = s.positions ?? [[0, 0, 1.2], [-.72, 0, 0], [.72, 0, 0], [-1.4, 0, -1.6], [1.4, 0, -1.6]];
  const figs = spots.map((p, i) => { const f = suspect({ hat: i % 2 === 1 }); f.root.position.set(...p); f.root.rotation.y = (i % 2 ? -1 : 1) * .15 * (i > 0); f.root.scale.setScalar(.95 + (i * 37 % 10) / 100); sc.add(f.root); return f; });
  return { sc, cam, update(lt, p) { cam.position.set(lerp(-.3, .25, ease(p)), lerp(1.3, 1.2, p), lerp(7.4, 6.4, ease(p))); cam.lookAt(0, 1.15, 0);
    figs.forEach((f, i) => { f.root.visible = lt > (s.revealStart ?? .1) + i * (s.revealGap ?? .22); }); },
    figs };
};

SCENES.boxes = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x030303); sc.fog = new THREE.Fog(0x030303, 4, 14);
  const cam = new THREE.PerspectiveCamera(38, W / H, .05, 50);
  const cols = 16, rows = 10, dw = .3, dh = .2, gap = .02, x0 = -(cols * (dw + gap)) / 2, y0 = .35;
  const plate = tex(256, 170, (c, w, h) => { const gr = c.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#b9bcc0'); gr.addColorStop(1, '#7d8186'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    const r = rng(9); for (let i = 0; i < 400; i++) { c.fillStyle = `rgba(255,255,255,${r() * .08})`; c.fillRect(0, r() * h, w, 1); }
    c.fillStyle = '#1b1c1e'; c.beginPath(); c.arc(w * .78, h / 2, 14, 0, 7); c.fill(); c.fillRect(w * .78 - 4, h / 2, 8, 24); c.strokeStyle = 'rgba(0,0,0,.5)'; c.lineWidth = 6; c.strokeRect(3, 3, w - 6, h - 6); });
  const dmat = mat(0x9a9da2, .38, .85, { map: plate, envMap: ENV, envMapIntensity: .55 });
  const back = new THREE.Mesh(new THREE.BoxGeometry(cols * (dw + gap) + .3, rows * (dh + gap) + .3, .4), mat(0x2b2d30, .5, .7, { envMap: ENV })); back.position.set(0, y0 + rows * (dh + gap) / 2, -.22); sc.add(back);
  const holes = new THREE.Mesh(new THREE.PlaneGeometry(cols * (dw + gap), rows * (dh + gap)), new THREE.MeshBasicMaterial({ color: 0x000000 })); holes.position.set(0, back.position.y, -.015); sc.add(holes);
  const doors = [];
  for (let r_ = 0; r_ < rows; r_++) for (let c = 0; c < cols; c++) {
    const piv = new THREE.Group(); piv.position.set(x0 + c * (dw + gap) + gap / 2, y0 + r_ * (dh + gap) + gap / 2 + dh / 2, 0);
    const d = new THREE.Mesh(new THREE.BoxGeometry(dw, dh, .025), dmat); d.position.x = dw / 2; d.castShadow = true; piv.add(d); sc.add(piv); doors.push(piv);
  }
  const order = doors.map((_, i) => i); const rr = rng(11); for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(rr() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
  const nOpen = s.open ?? 0, openT = order.slice(0, nOpen).map((idx, k) => [idx, lerp(.08, .8, Math.pow(k / Math.max(1, nOpen - 1), .6))]);
  spot(sc, 0xdfe6ff, 50, [-2.2, 3.4, 3], [0, 1.4, 0], .6, true);
  const fill = new THREE.PointLight(0xffb070, 3, 8); fill.position.set(2, .6, 2); sc.add(fill);
  sc.add(new THREE.AmbientLight(0x404040, .3));
  let opened = 0;
  return { sc, cam, update(lt, p) {
    const c0 = s.cam0 ?? [1.6, 1.75, 1.6], c1 = s.cam1 ?? [-.2, 1.45, 3.9];
    cam.position.copy(vlerp(c0, c1, ease(p))); cam.lookAt(lerp(1.0, 0, ease(p)), 1.45, 0);
    opened = 0; openT.forEach(([idx, t0]) => { const k = easeOut((p - t0) / .07); doors[idx].rotation.y = -1.85 * k; if (p >= t0) opened++; });
  }, overlay(lt, p) {
    if (s.counter === 'open') bigCounter(`${opened}`, `OF 160 BOXES EMPTIED`, 470, p * 8);
    if (s.counter === 'total') bigCounter('160', 'SAFE DEPOSIT BOXES', 470, (p - .15) * 6);
  } };
};

SCENES.diamonds = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x010102);
  const cam = new THREE.PerspectiveCamera(36, W / H, .05, 50);
  const prof = [[0, -.43], [.5, 0], [.5, .04], [.33, .17], [0, .17]].map(([x, y]) => new THREE.Vector2(x, y));
  const gem = new THREE.LatheGeometry(prof, 8); gem.computeVertexNormals();
  const dm = new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 1, roughness: .04, envMap: ENV, envMapIntensity: 2.2, flatShading: true });
  const velvet = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), mat(0x0b0c16, 1)); velvet.rotation.x = -Math.PI / 2; velvet.receiveShadow = true; sc.add(velvet);
  const r = rng(21), gems = [];
  const single = s.variant === 'single';
  const n = single ? 1 : 70;
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(gem, dm); const sz = single ? .5 : .07 + r() * .07; m.scale.setScalar(sz); m.castShadow = true;
    const a = r() * Math.PI * 2, d = Math.sqrt(r()) * .9;
    const rest = single ? [0, .55, 0] : [Math.cos(a) * d, sz * .2 + (1 - d) * .18 * r(), Math.sin(a) * d];
    gems.push({ m, rest, t0: single ? -9 : r() * .6, spin: (r() - .5) * 8, ax: V([r() - .5, 1, r() - .5]).normalize() }); sc.add(m);
  }
  if (!single) { const goldM = mat(0xd9a52e, .22, 1, { envMap: ENV, envMapIntensity: 1.6 });
    for (let i = 0; i < 5; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(.36, .1, .16), goldM); b.position.set(-.9 + i * .42 + r() * .1, .05, .55 + r() * .3); b.rotation.y = r() - .5; b.castShadow = true; sc.add(b); } }
  const star = tex(128, 128, (c, w) => { c.translate(w / 2, w / 2); for (const [a, l] of [[0, 60], [Math.PI / 2, 60], [Math.PI / 4, 26], [-Math.PI / 4, 26]]) { c.save(); c.rotate(a); const gr = c.createLinearGradient(-l, 0, l, 0); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(.5, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(-l, -2, l * 2, 4); c.restore(); } });
  const twinkles = gems.slice(0, single ? 1 : 14).map((o, i) => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: star, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false })); sc.add(sp); return { sp, o, ph: i * 1.7 }; });
  const key = spot(sc, 0xffffff, single ? 25 : 70, [0, 4, 1], [0, 0, 0], .45, true);
  const sparkle = new THREE.PointLight(0x9fc4ff, 6, 6); sparkle.position.set(-1.5, 1.2, 1.5); sc.add(sparkle);
  return { sc, cam, update(lt, p) {
    const ang = lerp(-.4, .5, p);
    if (single) { cam.position.set(Math.sin(ang) * 2.4, 1, Math.cos(ang) * 2.4); cam.lookAt(0, .5, 0); key.intensity = 25 * (1 - ease(clamp((p - .45) / .55))); sparkle.intensity = 6 * (1 - ease(p)); }
    else { cam.position.set(Math.sin(ang) * 2.6, lerp(2.2, 1.4, ease(p)), Math.cos(ang) * 2.6); cam.lookAt(0, .1, 0); }
    gems.forEach(o => { const t = lt - o.t0; const y = Math.max(o.rest[1], o.rest[1] + 3.5 - 4.9 * Math.max(0, t) ** 2);
      o.m.position.set(o.rest[0], t < 0 ? 9 : y, o.rest[2]); o.m.setRotationFromAxisAngle(o.ax, lt * (y > o.rest[1] + .01 || single ? o.spin || 1.2 : 0) + o.spin); });
    sparkle.position.set(Math.sin(lt * 2) * 1.6, 1.2, Math.cos(lt * 2) * 1.6);
    twinkles.forEach(t => { const f = Math.max(0, Math.sin(lt * 3.1 + t.ph)) ** 6 * (single ? 1 - p : 1); t.sp.position.copy(t.o.m.position).y += t.o.m.scale.x * .15; t.sp.scale.setScalar((single ? .5 : .22) * f + .001); });
  }, overlay(lt, p) { if (s.counter) { const v = Math.round(100000000 * easeOut(clamp(p / .7))); bigCounter('$' + v.toLocaleString('en-US'), 'ESTIMATED HAUL', 450, p * 6); } } };
};

SCENES.map = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x020304);
  const cam = new THREE.PerspectiveCamera(38, W / H, .05, 60);
  const MW = 6, MH = 10, TW = 1200, TH = 2000;
  const P = { a: [.56, .14], b: [.5, .86], drop: [.53, .7] };
  const route = [[.56, .14], [.58, .3], [.55, .46], [.54, .6], [.53, .7], [.5, .86]];
  const base = tex(TW, TH, (c, w, h) => { c.fillStyle = '#0d1117'; c.fillRect(0, 0, w, h); const r = rng(4);
    c.strokeStyle = 'rgba(120,140,160,.08)'; c.lineWidth = 2; for (let x = 0; x < w; x += 80) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); } for (let y = 0; y < h; y += 80) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); }
    c.strokeStyle = 'rgba(170,180,190,.22)'; for (let i = 0; i < 70; i++) { c.lineWidth = 1 + r() * 2; c.beginPath(); let x = r() * w, y = r() * h; c.moveTo(x, y); for (let k = 0; k < 4; k++) { x += (r() - .5) * 400; y += (r() - .5) * 400; c.quadraticCurveTo(x + (r() - .5) * 200, y + (r() - .5) * 200, x, y); } c.stroke(); }
    c.strokeStyle = '#2b4a63'; c.lineWidth = 34; c.lineCap = 'round'; c.beginPath(); c.moveTo(-50, h * .02); c.bezierCurveTo(w * .3, h * .08, w * .45, h * .1, w * .52, h * .13); c.bezierCurveTo(w * .62, h * .16, w * .78, h * .09, w + 50, h * .05); c.stroke();
    c.strokeStyle = 'rgba(200,205,210,.55)'; c.lineWidth = 12; c.beginPath(); route.forEach(([x, y], i) => i ? c.lineTo(x * w, y * h) : c.moveTo(x * w, y * h)); c.stroke();
    for (const [k, name] of [['a', 'ANTWERP'], ['b', 'BRUSSELS']]) { const [x, y] = P[k]; c.fillStyle = 'rgba(230,230,230,.16)'; c.beginPath(); c.arc(x * w, y * h, 90, 0, 7); c.fill(); c.fillStyle = '#eee'; c.beginPath(); c.arc(x * w, y * h, 14, 0, 7); c.fill(); c.font = `64px ${F.type}`; c.fillText(name, x * w + 40, y * h - 30); }
    c.font = `52px ${F.type}`; c.fillStyle = 'rgba(220,220,220,.8)'; c.fillText('E19', .6 * w, .4 * h); });
  const live = document.createElement('canvas'); live.width = TW; live.height = TH; const lc = live.getContext('2d');
  const liveT = new THREE.CanvasTexture(live); liveT.colorSpace = THREE.SRGBColorSpace;
  const mapMesh = new THREE.Mesh(new THREE.PlaneGeometry(MW, MH), mat(0xffffff, .9, 0, { map: base })); mapMesh.rotation.x = -Math.PI / 2; mapMesh.receiveShadow = true; sc.add(mapMesh);
  const over = new THREE.Mesh(new THREE.PlaneGeometry(MW, MH), new THREE.MeshBasicMaterial({ map: liveT, transparent: true, depthWrite: false })); over.rotation.x = -Math.PI / 2; over.position.y = .003; sc.add(over);
  const toW = ([u, v]) => [(u - .5) * MW, 0, (v - .5) * MH];
  const bag = new THREE.Mesh(new THREE.IcosahedronGeometry(.1, 4), mat(0x0a0a0a, .25, .1, { envMap: ENV, envMapIntensity: .8 }));
  { const pos = bag.geometry.attributes.position, r = rng(2); for (let i = 0; i < pos.count; i++) { const k = 1 + (r() - .5) * .12; pos.setXYZ(i, pos.getX(i) * k, pos.getY(i) * k * 1.15, pos.getZ(i) * k); } bag.geometry.computeVertexNormals(); }
  const dw = toW(P.drop); bag.position.set(dw[0], .11, dw[2]); bag.castShadow = true; sc.add(bag);
  const lamp = spot(sc, 0xffffff, 40, [0, 7, 2], [0, 0, 0], .9, true);
  sc.add(new THREE.AmbientLight(0xffffff, .25));
  const pts = route.map(toW);
  return { sc, cam, update(lt, p) {
    const k = ease(clamp(p / .75)); const segs = pts.length - 1, f = k * (segs - .9), i = Math.floor(f), fr = f - i;
    const head = vlerp(pts[Math.min(i, segs)], pts[Math.min(i + 1, segs)], fr);
    lc.clearRect(0, 0, TW, TH); lc.strokeStyle = '#ff2b1f'; lc.lineWidth = 16; lc.lineCap = 'round'; lc.shadowColor = '#ff2b1f'; lc.shadowBlur = 24; lc.beginPath();
    route.slice(0, i + 1).forEach(([x, y], j) => j ? lc.lineTo(x * TW, y * TH) : lc.moveTo(x * TW, y * TH));
    lc.lineTo((head.x / MW + .5) * TW, (head.z / MH + .5) * TH); lc.stroke();
    if (p > .72) { const q = (p - .72) / .28; lc.lineWidth = 10; lc.beginPath(); lc.arc(P.drop[0] * TW, P.drop[1] * TH, 70 + 30 * Math.sin(lt * 6), 0, 7 * easeOut(q * 2)); lc.stroke(); }
    liveT.needsUpdate = true; bag.visible = p > .74; bag.scale.setScalar(easeOut((p - .74) / .08));
    const kc = ease(clamp((p - .05) / .75)), fc = kc * (segs - .9), ic = Math.floor(fc), ch = vlerp(pts[Math.min(ic, segs)], pts[Math.min(ic + 1, segs)], fc - ic);
    cam.position.set(ch.x + .5, 4.8, ch.z + 4.0); cam.lookAt(ch.x, 0, ch.z - .2);
  }, overlay(lt, p) { if (s.tag && p > .78) { const [x, y] = project(this.cam, [dw[0], .45, dw[2]]); paperTag(s.tag, x, y - 60, -.04, (p - .78) * 6); } } };
};

SCENES.board = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x000000);
  const cam = new THREE.PerspectiveCamera(36, W / H, .05, 40);
  const boardT = tex(1024, 1536, (c, w, h) => { c.fillStyle = '#121212'; c.fillRect(0, 0, w, h); const r = rng(8); for (let i = 0; i < 20000; i++) { c.fillStyle = `rgba(255,255,255,${r() * .035})`; c.fillRect(r() * w, r() * h, 2, 2); } });
  const board = new THREE.Mesh(new THREE.PlaneGeometry(6, 9), mat(0xffffff, .95, 0, { map: boardT })); board.receiveShadow = true; sc.add(board);
  const draw = {
    sandwich: (c, w, h) => { c.fillStyle = '#c99a5b'; c.beginPath(); c.ellipse(w / 2, h / 2, w * .38, h * .2, -.1, 0, 7); c.fill(); c.fillStyle = '#e6c38e'; c.beginPath(); c.ellipse(w / 2, h / 2 - 8, w * .34, h * .14, -.1, 0, 7); c.fill();
      for (let i = 0; i < 4; i++) { c.fillStyle = '#9b2a2a'; c.beginPath(); c.arc(w * (.3 + i * .13), h / 2 - 6, 30, 0, 7); c.fill(); c.fillStyle = 'rgba(255,230,230,.5)'; for (let k = 0; k < 6; k++) { c.beginPath(); c.arc(w * (.3 + i * .13) + Math.cos(k) * 15, h / 2 - 6 + Math.sin(k * 2) * 15, 3, 0, 7); c.fill(); } }
      c.fillStyle = '#e8e3d6'; c.beginPath(); c.arc(w * .82, h * .45, 70, 0, 7); c.fill(); },
    dna: (c, w, h) => { c.lineWidth = 7; for (let y = 30; y < h - 30; y += 4) { const a = y / 38; const x1 = w / 2 + Math.sin(a) * w * .22, x2 = w / 2 - Math.sin(a) * w * .22; c.fillStyle = '#2a8bd8'; c.fillRect(x1, y, 7, 4); c.fillStyle = '#d83a2a'; c.fillRect(x2, y, 7, 4); if (y % 28 < 4) { c.strokeStyle = 'rgba(40,40,40,.6)'; c.beginPath(); c.moveTo(x1, y); c.lineTo(x2, y); c.stroke(); } } },
    bag: (c, w, h) => { c.fillStyle = '#111'; c.beginPath(); c.ellipse(w / 2, h * .58, w * .3, h * .3, 0, 0, 7); c.fill(); c.beginPath(); c.moveTo(w * .42, h * .3); c.lineTo(w * .5, h * .15); c.lineTo(w * .58, h * .3); c.fill(); c.fillStyle = 'rgba(255,255,255,.12)'; c.beginPath(); c.ellipse(w * .4, h * .5, 30, 60, .4, 0, 7); c.fill(); },
    vault: (c, w, h) => { c.fillStyle = '#7d8187'; c.beginPath(); c.arc(w / 2, h / 2, h * .38, 0, 7); c.fill(); c.strokeStyle = '#3c3f43'; c.lineWidth = 14; c.beginPath(); c.arc(w / 2, h / 2, h * .2, 0, 7); c.stroke(); for (let i = 0; i < 3; i++) { c.save(); c.translate(w / 2, h / 2); c.rotate(i * Math.PI / 3); c.fillRect(-4, -h * .2, 8, h * .4); c.restore(); } },
    tape: (c, w, h) => { c.fillStyle = '#151515'; c.fillRect(w * .15, h * .3, w * .7, h * .4); c.fillStyle = '#ddd'; c.fillRect(w * .25, h * .36, w * .5, h * .1); c.fillStyle = '#333'; c.beginPath(); c.arc(w * .36, h * .58, 30, 0, 7); c.arc(w * .64, h * .58, 30, 0, 7); c.fill(); },
  };
  const card = (kind, pos, rot, size = 1.5) => {
    const t = tex(640, 520, (c, w, h) => { c.fillStyle = '#f3f0e8'; c.fillRect(0, 0, w, h); c.fillStyle = '#cfcbc0'; c.fillRect(24, 24, w - 48, h - 48); const k = draw[kind]; c.save(); c.translate(24, 24); k(c, w - 48, h - 48); c.restore();
      c.globalCompositeOperation = 'saturation'; c.fillStyle = 'rgba(0,0,0,.3)'; c.fillRect(0, 0, w, h); c.globalCompositeOperation = 'source-over'; });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size * .8125), mat(0xffffff, .8, 0, { map: t })); m.position.set(...pos); m.rotation.z = rot; m.castShadow = true; sc.add(m);
    const pin = new THREE.Mesh(new THREE.SphereGeometry(.045, 16, 12), mat(0xd01a12, .3)); pin.position.set(pos[0], pos[1] + size * .34, pos[2] + .05); sc.add(pin); return pin.position.clone();
  };
  const items = s.cards ?? [['bag', [-1.2, 2.4, .02], .06], ['sandwich', [1, 1.1, .02], -.05], ['dna', [-.9, -.6, .02], .04], ['vault', [1.3, -2, .02], .07], ['tape', [-1.1, -2.9, .02], -.06]];
  const pins = items.map(([k, p, r]) => card(k, p, r));
  const red = mat(0xc4140e, .5);
  for (let i = 0; i < pins.length - 1; i++) { const a = pins[i], b = pins[i + 1], mid = a.clone().lerp(b, .5); mid.z += .05; mid.y -= .15;
    const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, mid, b), 24, .008, 6), red); tube.castShadow = true; sc.add(tube); }
  spot(sc, 0xfff0d8, 45, [1, 2.5, 4.5], [0, 0, 0], .55, true);
  sc.add(new THREE.AmbientLight(0xffffff, .08));
  const path = s.path ?? [[1, 1.1], [-.9, -.6]];
  return { sc, cam, update(lt, p) {
    const n = path.length - 1, f = ease(p) * n, i = Math.min(Math.floor(f), n - 1), fr = ease(f - i);
    const x = lerp(path[i][0], path[i + 1][0], fr), y = lerp(path[i][1], path[i + 1][1], fr);
    cam.position.set(x + .45, y - .35, lerp(4.4, 3.8, p)); cam.lookAt(x, y, 0);
  } };
};

SCENES.cell = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x000000);
  const cam = new THREE.PerspectiveCamera(38, W / H, .05, 40);
  const room = new THREE.Mesh(new THREE.BoxGeometry(4, 3, 4), mat(0x3b3c3e, .95, 0, { side: THREE.BackSide })); room.position.y = 1.5; room.receiveShadow = true; sc.add(room);
  const bench = new THREE.Mesh(new THREE.BoxGeometry(1.8, .08, .5), mat(0x2a2522, .8)); bench.position.set(0, .45, -1.5); bench.castShadow = bench.receiveShadow = true; sc.add(bench);
  const man = mannequin({ coat: 0x5a5f66, pants: 0x4a4e55, longCoat: false }); man.sit(); man.root.position.set(0, 0, -1.55); sc.add(man.root);
  const barM = mat(0x16171a, .4, .8, { envMap: ENV });
  for (let i = -6; i <= 6; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(.025, .025, 3, 10), barM); b.position.set(i * .17, 1.5, .9); b.castShadow = true; sc.add(b); }
  const top = spot(sc, 0xfff2e0, 40, [0, 2.9, -.2], [0, .5, -1.5], .6, true);
  const win = spot(sc, 0x9db4ff, 25, [1.6, 2.6, 2.5], [-.3, .8, -1.6], .35, true);
  return { sc, cam, update(lt, p) { cam.position.set(lerp(.25, .08, p), lerp(1.3, 1.2, p), lerp(2.6, 1.25, ease(p))); cam.lookAt(0, .85, -1.5); },
    overlay(lt) { if (s.stamp) typewriter([].concat(s.stamp), 70, 1560, lt, .4, 52); } };
};

// ---------- NEAR social scenes (Dec 14) ----------
const BLUE = 0x1769ff;
function lonely(o = {}) { const J = mannequin({ coat: o.coat ?? 0x1b1e24, longCoat: false, ...o });
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(o.glow || 'rgba(23,105,255,0.6)'), blending: THREE.AdditiveBlending, depthWrite: false })); halo.scale.set(1.8, 2.8, 1); halo.position.set(0, 1.1, -.4); J.root.add(halo); return J; }
function phone(J, color = 0x9fc4ff) { const ph = new THREE.Mesh(new THREE.BoxGeometry(.07, .13, .01), new THREE.MeshBasicMaterial({ color }));
  J.armR.rotation.x = -.9; J.elbowR.rotation.x = -1.2; J.neckP.rotation.x = .45; const hy = J.hips.position.y + .3; ph.position.set(-.12, hy, .36); ph.rotation.x = -.6; J.root.add(ph);
  const gl2 = new THREE.PointLight(color, 1.6, 1.4, 2); gl2.position.set(-.1, hy + .12, .45); J.root.add(gl2); return ph; }
function floorRoom(sc, color = 0x0c0d10) { const f = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), mat(color, .2, .6, { envMap: ENV, envMapIntensity: .2 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; sc.add(f); }
SCENES.bar = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x07050a); sc.fog = new THREE.FogExp2(0x120818, .03); sc.add(new THREE.HemisphereLight(0x8a6aff, 0x100510, .7));
  const cam = new THREE.PerspectiveCamera(38, W / H, .1, 60); floorRoom(sc); const r = rng(11);
  const counter = new THREE.Mesh(new THREE.BoxGeometry(6, 1.05, .7), mat(0x1a0f0a, .5, .2)); counter.position.set(0, .52, -2.6); sc.add(counter);
  const neon = new THREE.Mesh(new THREE.BoxGeometry(5.6, .05, .05), new THREE.MeshBasicMaterial({ color: 0xff2fa0 })); neon.position.set(0, 2.6, -3.2); sc.add(neon);
  for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(.05, .05, .3, 10), new THREE.MeshBasicMaterial({ color: [0x5fe08a, 0xffb347, 0x6fc3ff][i % 3] })); b.position.set(-2.4 + i * .6, 1.75, -3.1); sc.add(b); }
  const groups = [[-2.2, 0, -.6], [1.9, 0, -.2], [-.6, 0, 1.6], [2.4, 0, 2.2]];
  const figs = []; groups.forEach(([x, , z], gi) => { for (let k = 0; k < 3; k++) { const a = k / 3 * Math.PI * 2 + gi; const m = mannequin({ coat: [0x3a1e2c, 0x1d2a3a, 0x2c2c2c][k], longCoat: false });
    m.root.position.set(x + Math.cos(a) * .55, 0, z + Math.sin(a) * .55); m.root.lookAt(x, 0, z); m.armL.rotation.x = -.4 - r() * .3; sc.add(m.root); figs.push(m); } });
  const me = lonely(); me.root.position.set(0, 0, -1.7); me.root.rotation.y = Math.PI * .1; if (s.phone !== false) phone(me); sc.add(me.root);
  const pk = new THREE.PointLight(0xff2fa0, 30, 9, 1.6); pk.position.set(-2, 2.4, -2); sc.add(pk);
  const bl = new THREE.PointLight(0x3a6dff, 22, 9, 1.6); bl.position.set(2.5, 2.2, 1); sc.add(bl);
  spot(sc, 0xfff0dd, 40, [0, 4, -.5], [0, 0, -1.7], .35, true);
  return { sc, cam, update(lt, p) { const k = ease(p); cam.position.set(lerp(4.5, 1.4, k), lerp(3.4, 2.0, k), lerp(8, 3.6, k)); cam.lookAt(0, 1.0, -1.2);
    figs.forEach((f, i) => { f.hips.position.y = .95 + .02 * Math.sin(lt * 7 + i); f.neckP.rotation.y = .3 * Math.sin(lt * 1.3 + i); }); } };
};
SCENES.room = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x020306);
  const cam = new THREE.PerspectiveCamera(38, W / H, .05, 40);
  const room = new THREE.Mesh(new THREE.BoxGeometry(5, 3, 5), mat(0x1a1c22, .95, 0, { side: THREE.BackSide })); room.position.y = 1.5; room.receiveShadow = true; sc.add(room);
  const bed = new THREE.Mesh(new THREE.BoxGeometry(1.6, .45, 2.1), mat(0x2b3040, .9)); bed.position.set(0, .22, -1.2); sc.add(bed);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.1), new THREE.MeshBasicMaterial({ map: tex(256, 200, (c, w, h) => { c.fillStyle = '#05070f'; c.fillRect(0, 0, w, h); for (let i = 0; i < 70; i++) { c.fillStyle = `hsl(${35 + Math.random() * 20},90%,${50 + Math.random() * 25}%)`; c.fillRect(Math.random() * w, h * .35 + Math.random() * h * .65, 4, 6); } }) }));
  win.position.set(1.6, 1.7, -2.49); sc.add(win);
  const me = mannequin({ coat: 0x2a2f3a, longCoat: false }); me.sit(); me.root.position.set(0, .2, -.6); me.root.rotation.y = 0; sc.add(me.root); phone(me);
  const moon = new THREE.DirectionalLight(0x5070c0, .5); moon.position.set(2, 3, -2); sc.add(moon);
  return { sc, cam, update(lt, p) { const k = ease(p); cam.position.set(lerp(-1.8, -1.0, k), lerp(2.3, 1.7, k), lerp(2.4, 1.9, k)); cam.lookAt(.2, .9, -.9); },
    overlay(lt) { if (s.clock) { g.save(); g.font = `120px ${F.bold}`; g.textAlign = 'center'; g.fillStyle = '#ff3b2f'; g.shadowColor = '#ff3b2f'; g.shadowBlur = 30; g.fillText(s.clock, W / 2, 420); g.restore(); } } };
};
SCENES.crowd = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x05070b); sc.fog = new THREE.FogExp2(0x0b1220, .05);
  const cam = new THREE.PerspectiveCamera(36, W / H, .1, 80); floorRoom(sc, 0x101216); const r = rng(5);
  const walkers = []; for (let i = 0; i < 26; i++) { const m = mannequin({ hat: r() < .3, coat: [0x1b1e24, 0x2a2d33, 0x3a2f28][i % 3] }); const dir = r() < .5 ? 1 : -1;
    m.root.rotation.y = dir > 0 ? Math.PI / 2 : -Math.PI / 2; m._d = dir; m._x = (r() - .5) * 14; m._z = -6 + r() * 9; m._sp = .9 + r() * .6; if (Math.abs(m._z) < .7) m._z += 1.5; sc.add(m.root); walkers.push(m); }
  const me = lonely(s.red ? { glow: 'rgba(255,40,30,0.6)' } : {}); me.root.position.set(0, 0, 0); sc.add(me.root); if (s.phone) phone(me);
  spot(sc, 0xfff0dd, 60, [0, 6, 1], [0, 0, 0], .25, true); const amb = new THREE.HemisphereLight(0x6a7fb0, 0x0, .5); sc.add(amb);
  return { sc, cam, update(lt, p) { const k = ease(p); cam.position.set(0, lerp(9, 2.2, k), lerp(9, 5.2, k)); cam.lookAt(0, .9, 0);
    walkers.forEach(m => { const x = ((m._x + m._d * m._sp * lt + 9) % 18 + 18) % 18 - 9; m.root.position.set(x, 0, m._z); m.walk(lt * m._sp * 4.5); }); } };
};
SCENES.near = (s) => {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0x03060f); sc.fog = new THREE.FogExp2(0x061230, .06);
  const cam = new THREE.PerspectiveCamera(38, W / H, .1, 60); floorRoom(sc, 0x0a0f1c);
  const spots2 = [[-1.6, 0, .4], [1.5, 0, -.2], [0, 0, -1.6], [-.6, 0, 1.9], [1.2, 0, 1.6]];
  const ppl = spots2.map((p, i) => { const m = lonely(); m.root.position.set(...p); m.root.lookAt(0, 0, 0); sc.add(m.root); if (i === 0) phone(m); return m; });
  const pin = tex(128, 160, (c) => { c.fillStyle = '#1769ff'; c.beginPath(); c.arc(64, 60, 50, 0, 7); c.fill(); c.beginPath(); c.moveTo(24, 90); c.lineTo(64, 155); c.lineTo(104, 90); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(64, 60, 20, 0, 7); c.fill(); });
  const pins = ppl.map(m => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: pin, depthWrite: false })); sp.scale.set(.32, .4, 1); sp.position.set(m.root.position.x, 2.05, m.root.position.z); sc.add(sp); return sp; });
  const lines = new THREE.Group(); sc.add(lines); const lm = new THREE.LineBasicMaterial({ color: BLUE, transparent: true, opacity: .9 });
  ppl.slice(1).forEach(m => { const gm = new THREE.BufferGeometry().setFromPoints([V([-1.6, 1.1, .4]), m.root.position.clone().setY(1.1)]); lines.add(new THREE.Line(gm, lm)); });
  const amb = new THREE.HemisphereLight(0x4a78ff, 0x000000, .9); sc.add(amb); spot(sc, 0x9fc0ff, 40, [0, 6, 2], [0, 0, 0], .5, true);
  return { sc, cam, update(lt, p) { const k = ease(p); cam.position.set(lerp(-4, 0, k), lerp(5, 8, k), lerp(8, 9.5, k)); cam.lookAt(0, .4, 0);
    pins.forEach((sp, i) => { const a = clamp((lt - .3 - i * .2) * 4); sp.material.opacity = a; sp.position.y = 2.05 + (1 - easeOut(a)) * .5 + .04 * Math.sin(lt * 3 + i); });
    lm.opacity = clamp((lt - 1.4) * 2) * .9; },
    overlay(lt, p) { const a = clamp((lt - .6) * 3); if (a <= 0) return; g.save(); g.globalAlpha = a; g.textAlign = 'center';
      g.font = `150px ${F.bold}`; g.fillStyle = '#fff'; g.shadowColor = '#1769ff'; g.shadowBlur = 40; g.fillText('NEAR', W / 2, 400);
      g.shadowBlur = 0; g.font = `44px ${F.type}`; g.fillStyle = '#9fc0ff'; g.fillText(s.line || 'see who else is in the room', W / 2, 475); g.restore(); } };
};

// ---------- timeline ----------
let SHOTS = [], cur = { i: -1 };
function prep(list) {
  SHOTS = list.shots; let t = 0;
  SHOTS.forEach(sh => { sh._start = t; t += sh.dur;
    const words = (sh.vo || '').split(/\s+/).filter(Boolean);
    if (sh.words) sh._words = sh.words; else { const a = sh.voStart ?? .15, b = sh.dur - (sh.voEndPad ?? .25); sh._words = words.map((w, k) => [w, a + (b - a) * k / Math.max(1, words.length)]); }
    sh._capEnd = sh.dur - .05; });
  return t;
}
function build(i) {
  if (cur.i === i) return cur;
  if (cur.s) cur.s.sc.traverse(o => { o.geometry?.dispose?.(); });
  const sh = SHOTS[i]; const s = SCENES[sh.scene](sh); cur = { i, s, sh }; return cur;
}
function drawShot(i, lt) {
  const { s, sh } = build(i); const p = clamp(lt / sh.dur);
  s.update(lt, p); gl.render(s.sc, s.cam);
  g.globalAlpha = 1; g.drawImage(gl.domElement, 0, 0);
  s.overlay?.call(s, lt, p);
  (sh.tags || []).forEach(tg => { const [x, y, z] = project(s.cam, tg.at); if (z < 1) paperTag(tg.text, x + (tg.dx || 0), y + (tg.dy || 0), tg.rot ?? -.03, (lt - tg.t) * 4, tg.size); });
  if (sh.counter && typeof sh.counter === 'object') { const c = sh.counter; const v = Math.round(lerp(c.from, c.to, easeOut(clamp(p / (c.by || .6))))); bigCounter((c.prefix || '') + v.toLocaleString('en-US') + (c.suffix || ''), c.label, c.y || 470, p * 6); }
  if (sh.title) typewriter([].concat(sh.title), 70, 330, lt, .1, 52);
  if (!window.NOCAP) captions(sh, lt);
  const fin = sh.fadeIn ? clamp(lt / sh.fadeIn) : 1, fout = sh.fadeOut ? clamp((sh.dur - lt) / sh.fadeOut) : 1, a = 1 - Math.min(fin, fout);
  if (a > 0) { g.fillStyle = `rgba(0,0,0,${a})`; g.fillRect(0, 0, W, H); }
}
window.FERN = {
  async load(list) { await Promise.all([new FontFace('Special Elite', 'url(/studio/fern/special-elite.woff2)').load(), new FontFace('Archivo Black', 'url(/studio/fern/archivo-black.woff2)').load()]).then(fs => fs.forEach(f => document.fonts.add(f))); return prep(list); },
  frame(i, lt, q = .92) { drawShot(i, lt); return out.toDataURL('image/jpeg', q); },
  scenes: Object.keys(SCENES),
};
window.FERN_READY = true;
