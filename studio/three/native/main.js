const q = new URLSearchParams(location.search);
await document.fonts.load('40px AB'); const E = await import('./engine.js'), S = await import(`./${q.get('scene')}/scene.js`);
const eng = E.engine(+q.get('w'), +q.get('h'), +q.get('s')), sc = await S.build(eng);
const gl = eng.R.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info'); window.INFO = { gpu: dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?', fps: sc.fps, frames: sc.frames };
window.renderFrame = async f => { const a = performance.now(); eng.frame(sc, f); const b = await new Promise(r => eng.canvas.toBlob(r, 'image/jpeg', .95)); await fetch('/save?f=' + (f + 1), { method: 'POST', body: b }); return performance.now() - a; };
window.READY = true;
