import { renderExplainer } from '/tmp/claude-0/ev/core/render/render-video.mjs';
const [sid, wav] = process.argv.slice(2);
await renderExplainer({ target: `styles/${sid}/demo/index.html`, aspect: '9:16', fps: 30, scale: 1, outMp4: `/tmp/claude-0/${sid}.mp4`, audioPath: wav });
