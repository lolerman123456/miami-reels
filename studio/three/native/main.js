const q = new URLSearchParams(location.search);
await document.fonts.load('40px AB'); const E = await import('./engine.js'), S = await import(`./${q.get('scene')}/scene.js`);
const eng = E.engine(+q.get('w'), +q.get('h'), +q.get('s')), sc = await S.build(eng);
const gl = eng.R.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info'); window.INFO = { gpu: dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?', fps: sc.fps, frames: sc.frames, story: sc.story, cues: sc.cues, edits: sc.edits };
// Dec 30: a dropped GPU session (context lost) used to leave the last picture on the canvas and save it for every later frame -> refuse to save, render.mjs reopens the page
let lost = false; eng.canvas.addEventListener('webglcontextlost', () => lost = true); const alive = () => { if (lost || gl.isContextLost()) throw new Error('GPU session lost'); };
window.dropGPU = () => gl.getExtension('WEBGL_lose_context').loseContext();
let bad = null, last = null; eng.R.debug.onShaderError = (g, pr, vs, fs) => { bad = 'shader refused: ' + [g.getProgramInfoLog(pr), g.getShaderInfoLog(vs), g.getShaderInfoLog(fs)].join(' | ').slice(0, 800); };
const check = f => { alive(); const e = gl.getError(); if (bad || e) throw new Error(`frame ${f + 1}: ${bad ?? 'GL error ' + e}`); }, sum = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-1', await b.arrayBuffer()))].join();
window.renderFrame = async f => { const a = performance.now(); alive(); eng.frame(sc, f); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); check(f); const b = await new Promise(r => eng.canvas.toBlob(r, 'image/jpeg', .95)); alive(); if (!b) throw new Error('no picture'); const h = await sum(b); if (last && last[0] !== f && last[1] === h) throw new Error('same picture as frame ' + (last[0] + 1)); last = [f, h]; await fetch('/save?f=' + (f + 1), { method: 'POST', body: b }); return performance.now() - a; };
if (q.get('warm')) for (let i = 0; i < 14; i++) { const f = Math.floor((i + .5) / 14 * sc.frames); eng.frame(sc, f, 1); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); check(f); } // every place once, so no shader is built in the middle of the run
window.READY = true;
