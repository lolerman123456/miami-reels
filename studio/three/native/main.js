const q = new URLSearchParams(location.search);
await document.fonts.load('40px AB'); const E = await import('./engine.js'), S = await import(`./${q.get('scene')}/scene.js`);
const eng = E.engine(+q.get('w'), +q.get('h'), +q.get('s')), sc = await S.build(eng);
const gl = eng.R.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info'); window.INFO = { gpu: dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?', fps: sc.fps, frames: sc.frames };
// Dec 30: a dropped GPU session (context lost) used to leave the last picture on the canvas and save it for every later frame -> refuse to save, render.mjs reopens the page
let lost = false; eng.canvas.addEventListener('webglcontextlost', () => lost = true); const alive = () => { if (lost || gl.isContextLost()) throw new Error('GPU session lost'); };
window.dropGPU = () => gl.getExtension('WEBGL_lose_context').loseContext();
window.renderFrame = async f => { const a = performance.now(); alive(); eng.frame(sc, f); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); alive(); const b = await new Promise(r => eng.canvas.toBlob(r, 'image/jpeg', .95)); alive(); if (!b) throw new Error('no picture'); await fetch('/save?f=' + (f + 1), { method: 'POST', body: b }); return performance.now() - a; };
window.READY = true;
