// "Explainer" — listicle / infographic Reels for @getnearapp and TruLoader (owner, Dec 8: not just stickman — explainers, infographics,
// countdowns, a 3D background, animated graphs, the app on screen in every video). Built with Remotion + three.js (@remotion/three);
// the graph draws itself manim-style. pipeline/explainer.mjs writes the props and the voice.
import React, { useMemo } from 'react';
import { AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from 'remotion';
import { ThreeCanvas } from '@remotion/three';

export type Scene = { type: 'hook' | 'item' | 'app' | 'chart' | 'outro'; frames: number; num?: number; title: string; sub?: string; emoji?: string;
  voice?: string; words?: string[]; chart?: { label: string; points: number[]; danger?: [number, number][]; xLabels?: string[] }; rows?: string[] };
export type ExplainerProps = { durationInFrames: number; brand: 'near' | 'truloader'; kicker: string; handle: string; total: number;
  colors: { bg1: string; bg2: string; accent: string; hot: string; text: string }; scenes: Scene[]; meter?: string };

const font = 'ArchivoX, Arial Black, Arial, sans-serif';

const Shapes: React.FC<{ c: ExplainerProps['colors'] }> = ({ c }) => {
  const f = useCurrentFrame();
  const items = useMemo(() => Array.from({ length: 14 }, (_, i) => ({ x: ((i * 37) % 13) - 6.5, y: ((i * 53) % 17) - 8.5, z: -6 - (i % 5) * 2, k: i % 3, s: 0.5 + (i % 4) * 0.25, sp: 0.004 + (i % 5) * 0.002 })), []);
  return (<>
    <ambientLight intensity={0.5} />
    <pointLight position={[4, 6, 6]} intensity={60} color={c.accent} />
    <pointLight position={[-5, -4, 4]} intensity={40} color={c.hot} />
    {items.map((m, i) => (
      <mesh key={i} position={[m.x + Math.sin(f * m.sp * 3 + i) * 0.6, m.y + Math.cos(f * m.sp * 2 + i) * 0.8, m.z]} rotation={[f * m.sp * 4, f * m.sp * 3, 0]} scale={m.s}>
        {m.k === 0 ? <icosahedronGeometry args={[1, 0]} /> : m.k === 1 ? <torusGeometry args={[0.8, 0.28, 16, 48]} /> : <octahedronGeometry args={[1, 0]} />}
        <meshStandardMaterial color={i % 2 ? c.accent : c.hot} emissive={i % 2 ? c.accent : c.hot} emissiveIntensity={0.35} metalness={0.4} roughness={0.3} transparent opacity={0.55} />
      </mesh>))}
  </>);
};

const Pop: React.FC<{ delay?: number; children: React.ReactNode; from?: number; style?: React.CSSProperties }> = ({ delay = 0, children, from = 2.2, style }) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig();
  const s = spring({ frame: f - delay, fps, config: { damping: 12, stiffness: 180 } });
  const shake = f - delay < 6 && f >= delay ? Math.sin((f - delay) * 3) * (6 - (f - delay)) * 2 : 0;
  return <div style={{ transform: `translate(${shake}px,0) scale(${interpolate(s, [0, 1], [from, 1])})`, opacity: Math.min(1, s * 2), ...style }}>{children}</div>;
};

const Words: React.FC<{ text: string; frames: number; color: string; hot: string; size: number }> = ({ text, frames, color, hot, size }) => {
  const f = useCurrentFrame(); const w = text.split(/\s+/);
  return <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0 22px', padding: '0 70px' }}>
    {w.map((x, i) => { const at = (i / w.length) * frames * 0.55; const o = interpolate(f, [at, at + 6], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
      const isHot = /^[A-Z]{2,}[!?.,]*$/.test(x);
      return <span key={i} style={{ fontFamily: font, fontSize: size, color: isHot ? hot : color, opacity: o, transform: `translateY(${(1 - o) * 30}px)`, lineHeight: 1.12, textShadow: '0 6px 0 rgba(0,0,0,.35)' }}>{x}</span>; })}
  </div>;
};

const Progress: React.FC<{ total: number; at: number; c: ExplainerProps['colors'] }> = ({ total, at, c }) =>
  <div style={{ position: 'absolute', top: 120, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 18 }}>
    {Array.from({ length: total }, (_, i) => <div key={i} style={{ width: 120, height: 14, borderRadius: 7, background: i < at ? c.hot : 'rgba(255,255,255,.22)' }} />)}
  </div>;

const Phone: React.FC<{ brand: string; rows: string[]; c: ExplainerProps['colors']; frames: number }> = ({ brand, rows, c, frames }) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig();
  const up = spring({ frame: f, fps, config: { damping: 15 } }); const tapped = f > frames * 0.55;
  const near = brand === 'near';
  return <div style={{ position: 'absolute', left: 210, top: 660, width: 660, height: 1080, transform: `translateY(${(1 - up) * 1400}px) rotate(${(1 - up) * -8}deg)`,
    borderRadius: 90, background: '#0d0b14', padding: 22, boxShadow: `0 40px 120px ${c.hot}55` }}>
    <div style={{ width: '100%', height: '100%', borderRadius: 70, background: near ? '#000' : '#0B1220', padding: '70px 40px', boxSizing: 'border-box', fontFamily: 'Arial', color: '#fff' }}>
      {near ? <><div style={{ fontSize: 60, fontWeight: 800 }}>Encounters</div><div style={{ fontSize: 30, color: '#bbb', marginBottom: 30 }}>You crossed paths with 23 people today</div></>
        : <div style={{ background: '#0066FF', borderRadius: 26, padding: '22px 0', textAlign: 'center', fontSize: 54, fontWeight: 900, marginBottom: 30 }}>TruLoader</div>}
      {rows.slice(0, 4).map((r, i) => { const [a, b] = r.split('|'); const s = spring({ frame: f - 10 - i * 5, fps });
        return <div key={i} style={{ transform: `translateX(${(1 - s) * 500}px)`, background: i === 0 ? (near ? '#2a1530' : '#13254a') : '#121a2e', borderRadius: 28, padding: '26px 28px', marginBottom: 20, display: 'flex', alignItems: 'center', gap: 22 }}>
          {near && <div style={{ width: 90, height: 90, borderRadius: 45, background: ['#2DB2AE', '#7A56A0', '#3A5C9A', '#B26AA6'][i] }} />}
          <div style={{ flex: 1 }}><div style={{ fontSize: 36, fontWeight: 700 }}>{a}</div><div style={{ fontSize: near ? 28 : 50, color: near ? '#aaa' : '#FDC902', fontWeight: near ? 500 : 900 }}>{b}</div></div>
          {i === 0 && <div style={{ padding: '16px 26px', borderRadius: 40, border: `4px solid ${near ? '#F0507F' : '#3ddc84'}`, background: tapped ? (near ? '#F0507F' : '#3ddc84') : 'transparent', fontSize: 30, fontWeight: 700 }}>
            {tapped ? (near ? 'Sent 👋' : 'Booked ✓') : (near ? 'Say hi' : 'Book')}</div>}
        </div>; })}
      {near && <div style={{ margin: '40px auto 0', width: 220, textAlign: 'center', background: '#F0507F', borderRadius: 40, padding: '18px 0', fontSize: 40, fontWeight: 900 }}>NEAR</div>}
    </div>
  </div>;
};

const Chart: React.FC<{ ch: NonNullable<Scene['chart']>; c: ExplainerProps['colors']; frames: number }> = ({ ch, c, frames }) => {
  const f = useCurrentFrame(); const W = 900, H = 520, n = ch.points.length;
  const pts = ch.points.map((v, i) => [40 + (i / (n - 1)) * (W - 80), H - 40 - v * (H - 100)]);
  const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ');
  const draw = interpolate(f, [8, frames * 0.6], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic) });
  return <svg width={W} height={H + 80} style={{ position: 'absolute', left: 90, top: 760 }}>
    {(ch.danger || []).map(([a, b], i) => { const x0 = 40 + a * (W - 80), x1 = 40 + b * (W - 80); const o = interpolate(f, [frames * 0.45 + i * 8, frames * 0.55 + i * 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
      return <g key={i} opacity={o}><rect x={x0} y={30} width={x1 - x0} height={H - 70} fill={c.hot} opacity={0.28} rx={16} /><text x={(x0 + x1) / 2} y={70} fill={c.hot} fontFamily={font} fontSize={34} textAnchor="middle">DANGER</text></g>; })}
    <line x1={40} y1={H - 40} x2={W - 40} y2={H - 40} stroke="rgba(255,255,255,.5)" strokeWidth={4} />
    <path d={d} fill="none" stroke={c.accent} strokeWidth={12} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
    {(ch.xLabels || []).map((l, i, a) => <text key={i} x={40 + (i / (a.length - 1)) * (W - 80)} y={H + 10} fill="#fff" fontFamily="Arial" fontWeight={700} fontSize={30} textAnchor="middle">{l}</text>)}
    <text x={40} y={H + 60} fill="rgba(255,255,255,.75)" fontFamily="Arial" fontSize={28}>{ch.label}</text>
  </svg>;
};

const SceneView: React.FC<{ s: Scene; p: ExplainerProps; idx: number }> = ({ s, p, idx }) => {
  const f = useCurrentFrame(), c = p.colors;
  const out = interpolate(f, [s.frames - 6, s.frames], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const items = p.scenes.filter(x => x.num).length;
  return <AbsoluteFill style={{ opacity: out }}>
    {s.type !== 'hook' && s.type !== 'outro' && <Progress total={items} at={s.num || 0} c={c} />}
    {s.type === 'hook' && <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', gap: 40 }}>
      <Pop><div style={{ fontFamily: font, fontSize: 40, color: c.bg1, background: c.hot, padding: '12px 30px', borderRadius: 40 }}>{p.kicker}</div></Pop>
      <Pop delay={6} from={3}><Words text={s.title} frames={s.frames} color={c.text} hot={c.hot} size={104} /></Pop>
      {s.sub && <Pop delay={20}><div style={{ fontFamily: font, fontSize: 46, color: c.accent, textAlign: 'center', padding: '0 80px' }}>{s.sub}</div></Pop>}
    </AbsoluteFill>}
    {(s.type === 'item' || s.type === 'chart' || s.type === 'app') && <>
      <div style={{ position: 'absolute', top: 210, left: 0, right: 0, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 30 }}>
        <Pop from={3}><div style={{ fontFamily: font, fontSize: 200, color: c.hot, lineHeight: 1, textShadow: '0 10px 0 rgba(0,0,0,.35)' }}>#{s.num}</div></Pop>
        {s.emoji && s.type !== 'app' && <Pop delay={8}><div style={{ fontSize: 170, transform: `rotate(${Math.sin(f / 6) * 8}deg)` }}>{s.emoji}</div></Pop>}
      </div>
      <div style={{ position: 'absolute', top: 470, left: 0, right: 0 }}><Words text={s.title} frames={s.frames} color={c.text} hot={c.hot} size={s.type === 'app' ? 58 : 82} /></div>
      {s.type === 'item' && s.sub && <div style={{ position: 'absolute', top: 980, left: 0, right: 0 }}><Pop delay={Math.round(s.frames * 0.4)} from={0.6}>
        <div style={{ margin: '0 90px', padding: '34px 40px', borderRadius: 40, background: 'rgba(255,255,255,.1)', border: `4px solid ${c.accent}`, fontFamily: 'Arial', fontWeight: 800, fontSize: 50, color: c.text, textAlign: 'center' }}>{s.sub}</div></Pop></div>}
      {s.type === 'chart' && s.chart && <Chart ch={s.chart} c={c} frames={s.frames} />}
      {s.type === 'app' && <Phone brand={p.brand} rows={s.rows || []} c={c} frames={s.frames} />}
      {p.meter && s.type !== 'app' && <div style={{ position: 'absolute', bottom: 330, left: 140, right: 140 }}>
        <div style={{ fontFamily: font, color: c.text, fontSize: 34, marginBottom: 10 }}>{p.meter}</div>
        <div style={{ height: 36, borderRadius: 18, background: 'rgba(255,255,255,.18)', overflow: 'hidden' }}>
          <div style={{ height: '100%', width: `${interpolate(f, [0, 20], [((s.num || 1) - 1) / items, (s.num || 1) / items], { extrapolateRight: 'clamp' }) * 100}%`, background: `linear-gradient(90deg, ${c.accent}, ${c.hot})` }} /></div></div>}
    </>}
    {s.type === 'outro' && <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', gap: 50 }}>
      <Words text={s.title} frames={s.frames} color={c.text} hot={c.hot} size={90} />
      <Pop delay={Math.round(s.frames * 0.4)}><div style={{ fontFamily: font, fontSize: 54, color: c.bg1, background: c.hot, padding: '18px 40px', borderRadius: 50 }}>{s.sub || p.handle}</div></Pop>
    </AbsoluteFill>}
    {s.voice && <Audio src={staticFile(s.voice)} />}
  </AbsoluteFill>;
};

export const Explainer: React.FC<ExplainerProps> = (p) => {
  const { width, height } = useVideoConfig(), f = useCurrentFrame();
  let at = 0;
  return <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 30%, ${p.colors.bg2}, ${p.colors.bg1} 75%)` }}>
    <style>{`@font-face{font-family:ArchivoX;src:url(${staticFile('ArchivoBlack.ttf')})}`}</style>
    <ThreeCanvas width={width} height={height} camera={{ position: [0, 0, 8 - f * 0.004], fov: 60 }}><Shapes c={p.colors} /></ThreeCanvas>
    <AbsoluteFill style={{ background: 'rgba(0,0,0,.25)' }} />
    {p.scenes.map((s, i) => { const from = at; at += s.frames; return <Sequence key={i} from={from} durationInFrames={s.frames}><SceneView s={s} p={p} idx={i} /></Sequence>; })}
    <div style={{ position: 'absolute', bottom: 120, left: 0, right: 0, textAlign: 'center', fontFamily: font, fontSize: 34, color: 'rgba(255,255,255,.75)' }}>{p.handle}</div>
  </AbsoluteFill>;
};
