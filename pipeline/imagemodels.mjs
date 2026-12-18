// OpenAI image model picker. gpt-image-1 / -1-mini / -1.5 were shut down (Oct 23 and Dec 1, 2026): every AI image failed
// from Nov 12 on ("model does not exist"). Instead of hard-coding names that get retired, ask the API which gpt-image
// models this key can use and try them in order: cheap (mini / flare) first, or the best (sunburst / full) first for hq.
let cache = null;

async function available() {
  if (cache) return cache;
  try {
    const res = await fetch('https://api.openai.com/v1/models', { headers: { Authorization: `Bearer ${process.env.OPENAI_API_KEY}` } });
    if (res.ok) cache = (await res.json()).data.map(m => m.id).filter(id => /^(gpt-image|chatgpt-image|dall-e)/.test(id));
  } catch {}
  if (!cache?.length) cache = ['gpt-image-2.5-flare', 'gpt-image-2.5-sunburst', 'gpt-image-2', 'gpt-image-1-mini', 'gpt-image-1'];
  return cache;
}

const version = id => parseFloat((id.match(/(\d+(?:\.\d+)?)/) || [0, 0])[1]);
const dated = id => /\d{4}-\d{2}-\d{2}$/.test(id);   // dated snapshots after their alias

export async function imageModels({ hq = false } = {}) {
  const env = hq ? [process.env.OPENAI_IMAGE_MODEL_HQ, process.env.OPENAI_IMAGE_MODEL] : [process.env.OPENAI_IMAGE_MODEL];
  const ids = (await available()).filter(id => !id.startsWith('dall-e'));
  const cheap = id => /mini|flare|fast/.test(id);
  const rank = id => (hq ? (cheap(id) ? 1 : 0) : (cheap(id) ? 0 : 1)) * 1000 - version(id) * 10 + (dated(id) ? 1 : 0);
  const order = [...ids].sort((a, b) => rank(a) - rank(b));
  return [...new Set([...env.filter(Boolean), ...order])];
}

// POST /images/generations; if a model rejects the size/quality options, retry it once with the defaults
export async function generate(model, prompt, { size = '1024x1536', quality = 'medium' } = {}) {
  const call = body => fetch('https://api.openai.com/v1/images/generations', {
    method: 'POST', headers: { Authorization: `Bearer ${process.env.OPENAI_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ model, prompt, n: 1, ...body }) });
  let res = await call({ size, quality });
  if (res.status === 400) {
    const t = await res.text();
    if (!/size|quality|param/i.test(t) || /does not exist|not found/i.test(t)) return { error: `400 ${t.slice(0, 200).replace(/\s+/g, ' ')}` };
    res = await call({});
  }
  if (!res.ok) return { error: `${res.status} ${(await res.text()).slice(0, 200).replace(/\s+/g, ' ')}` };
  const d = (await res.json()).data?.[0];
  if (d?.b64_json) return { buf: Buffer.from(d.b64_json, 'base64') };
  if (d?.url) { const r = await fetch(d.url); if (r.ok) return { buf: Buffer.from(await r.arrayBuffer()) }; }
  return { error: 'no image in response' };
}
