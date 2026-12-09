// "Doc" — documentary-style infographic Reels (owner, Dec 8: "go more in depth … statistics … problem, explain it, then solution …
// scene changes … like Fern / Atrium on YouTube"). Every scene has its own background, layout and visual (title card, giant count-up
// stat, bar comparison, 100-person grid, 24-hour clock, a three.js crowd, marker-highlight statement, line chart, app demo, outro),
// a punch-in transition with a whoosh, a slow camera push, film grain, a chapter label (PROBLEM / WHY / FIX), a progress bar and
// voice captions. pipeline/doc.mjs writes the props and the voice.
import React, { useMemo } from 'react';
import { AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from 'remotion';
import { ThreeCanvas } from '@remotion/three';

type Bg = 'ink' | 'navy' | 'wine' | 'forest' | 'paper' | 'blue' | 'night';
export type DocScene = { kind: 'title' | 'stat' | 'bars' | 'grid' | 'clock' | 'crowd' | 'text' | 'chart' | 'app' | 'outro'; frames: number; bg?: Bg;
  chapter?: string; voice?: string; say?: string; kicker?: string; title?: string; hi?: string; value?: number; prefix?: string; suffix?: string; label?: string; source?: string;
  bars?: { label: string; value: number; display: string }[]; pct?: number; danger?: [number, number][]; points?: number[]; xLabels?: string[]; rows?: string[]; cta?: string };
export type DocProps = { durationInFrames: number; brand: 'near' | 'truloader'; accent: string; accent2: string; handle: string; scenes: DocScene[] };

const SERIF = 'PF, Georgia, serif', SANS = 'InterX, Arial, sans-serif';
const BGS: Record<Bg, [string, string, string]> = { // inner, outer, text
  ink: ['#26232B', '#0C0B0F', '#F4EFE6'], navy: ['#16305C', '#060D1E', '#F4EFE6'], wine: ['#4A1626', '#14060B', '#F7EDE6'], forest: ['#16402F', '#04110C', '#F2F1E6'],
  paper: ['#F4EEE2', '#D9CFBD', '#1B1A1E'], blue: ['#0F4FC9', '#04163F', '#FFFFFF'], night: ['#1E1640', '#07051A', '#F4EFE6'] };
const clampI = (f: number, a: number[], b: number[], e?: (t: number) => number) => interpolate(f, a, b, { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e });

const Grain: React.FC = () => { const f = useCurrentFrame(); return <AbsoluteFill style={{ mixBlendMode: 'overlay', opacity: 0.16, pointerEvents: 'none' }}>
  <svg width="100%" height="100%"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={f % 12} /></filter><rect width="100%" height="100%" filter="url(#g)" /></svg></AbsoluteFill>; };

const Count: React.FC<{ to: number; frames: number; prefix?: string; suffix?: string }> = ({ to, frames, prefix = '', suffix = '' }) => {
  const f = useCurrentFrame(); const v = clampI(f, [6, Math.min(frames * 0.5, 50)], [0, to], Easing.out(Easing.cubic));
  return <>{prefix}{to % 1 ? v.toFixed(1) : Math.round(v).toLocaleString('en-US')}{suffix}</>;
};

const Highlight: React.FC<{ text: string; hi?: string; color: string; size: number; ink: string; frames: number }> = ({ text, hi, color, size, ink, frames }) => {
  const f = useCurrentFrame(); const parts = hi && text.includes(hi) ? text.split(hi) : [text];
  const sweep = clampI(f, [frames * 0.25, frames * 0.25 + 14], [0, 100], Easing.inOut(Easing.cubic));
  return <div style={{ fontFamily: SERIF, fontWeight: 800, fontSize: size, lineHeight: 1.12, color: ink, textAlign: 'center', padding: '0 80px' }}>
    {parts[0]}{parts.length > 1 && <span style={{ position: 'relative', fontStyle: 'italic', whiteSpace: 'nowrap' }}>
      <span style={{ position: 'absolute', left: -8, right: -8, bottom: size * 0.08, height: size * 0.42, background: color, opacity: 0.85, transform: `scaleX(${sweep / 100})`, transformOrigin: 'left', zIndex: 0 }} />
      <span style={{ position: 'relative' }}>{hi}</span></span>}{parts[1]}</div>;
};

const Crowd: React.FC<{ accent: string; frames: number }> = ({ accent, frames }) => {
  const f = useCurrentFrame();
  const people = useMemo(() => Array.from({ length: 26 }, (_, i) => ({ x: ((i * 7919) % 100) / 100 * 10 - 5, z: ((i * 104729) % 100) / 100 * 10 - 8, h: 0.9 + ((i * 31) % 10) / 30, look: i === 13 })), []);
  const turn = clampI(f, [frames * 0.55, frames * 0.7], [0, 1]);
  const a = f / 300;
  return <>
    <ambientLight intensity={0.35} />
    <directionalLight position={[4, 8, 6]} intensity={1.4} />
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -4]}><planeGeometry args={[60, 60]} /><meshStandardMaterial color="#1a1a22" /></mesh>
    <group rotation={[0, a * 0.6 - 0.3, 0]}>
      {people.map((p, i) => <group key={i} position={[p.x, 0, p.z]} scale={p.h}>
        <mesh position={[0, 0.75, 0]}><capsuleGeometry args={[0.28, 0.9, 3, 6]} /><meshStandardMaterial color={p.look ? accent : '#6c6c78'} /></mesh>
        <mesh position={[0, 1.65, 0]} rotation={[p.look ? -0.3 * turn + 0.5 * (1 - turn) : 0.55, 0, 0]}><sphereGeometry args={[0.24, 8, 8]} /><meshStandardMaterial color={p.look ? accent : '#8a8a96'} /></mesh>
        {!(p.look && turn > 0.5) && <mesh position={[0, 1.2, 0.3]} rotation={[-0.6, 0, 0]}><boxGeometry args={[0.18, 0.3, 0.02]} /><meshStandardMaterial color="#9fd3ff" emissive="#7fc4ff" emissiveIntensity={2.2} /></mesh>}
      </group>)}
    </group>
  </>;
};

const Phone: React.FC<{ brand: string; rows: string[]; accent: string; frames: number }> = ({ brand, rows, accent, frames }) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(); const up = spring({ frame: f - 4, fps, config: { damping: 16 } }); const tapped = f > frames * 0.62; const near = brand === 'near';
  return <div style={{ position: 'absolute', left: 230, top: 600, width: 620, height: 1040, transform: `translateY(${(1 - up) * 1300}px)`, borderRadius: 84, background: '#0d0b14', padding: 20, boxShadow: `0 50px 140px ${accent}66` }}>
    <div style={{ width: '100%', height: '100%', borderRadius: 66, background: near ? '#000' : '#0B1220', padding: '64px 34px', boxSizing: 'border-box', fontFamily: SANS, color: '#fff' }}>
      {near ? <><div style={{ fontSize: 54, fontWeight: 800 }}>Encounters</div><div style={{ fontSize: 26, color: '#bbb', marginBottom: 26 }}>You crossed paths with 38 people today</div></>
        : <div style={{ background: '#0066FF', borderRadius: 24, padding: '20px 0', textAlign: 'center', fontSize: 50, fontWeight: 900, marginBottom: 26 }}>TruLoader</div>}
      {rows.slice(0, 4).map((r, i) => { const [a, b] = r.split('|'); const s = spring({ frame: f - 14 - i * 6, fps });
        return <div key={i} style={{ transform: `translateX(${(1 - s) * 500}px)`, background: i === 0 ? (near ? '#2a1530' : '#13254a') : '#121a2e', borderRadius: 26, padding: '22px 24px', marginBottom: 18, display: 'flex', alignItems: 'center', gap: 18 }}>
          {near && <div style={{ width: 80, height: 80, borderRadius: 40, background: ['#2DB2AE', '#7A56A0', '#3A5C9A', '#B26AA6'][i] }} />}
          <div style={{ flex: 1 }}><div style={{ fontSize: 32, fontWeight: 700 }}>{a}</div><div style={{ fontSize: near ? 26 : 46, color: near ? '#aaa' : '#FDC902', fontWeight: near ? 500 : 900 }}>{b}</div></div>
          {i === 0 && <div style={{ padding: '14px 22px', borderRadius: 40, border: `4px solid ${near ? '#F0507F' : '#3ddc84'}`, background: tapped ? (near ? '#F0507F' : '#3ddc84') : 'transparent', fontSize: 28, fontWeight: 700 }}>{tapped ? (near ? 'Sent 👋' : 'Booked ✓') : (near ? 'Say hi' : 'Book')}</div>}
          {i === 0 && f > frames * 0.55 && f < frames * 0.66 && <div style={{ position: 'absolute', right: 70, width: 90, height: 90, borderRadius: 45, background: 'rgba(255,255,255,.35)', transform: `scale(${clampI(f, [frames * 0.55, frames * 0.66], [0.4, 1.4])})` }} />}
        </div>; })}
    </div></div>;
};

const Captions: React.FC<{ text: string; frames: number; accent: string; dark: boolean }> = ({ text, frames, accent, dark }) => {
  const f = useCurrentFrame(); const w = text.split(/\s+/).filter(Boolean); const per = 3, n = Math.ceil(w.length / per);
  const i = Math.min(n - 1, Math.floor(clampI(f, [3, frames - 8], [0, n - 0.001]))); const chunk = w.slice(i * per, i * per + per);
  return <div style={{ position: 'absolute', bottom: 250, left: 60, right: 60, textAlign: 'center', fontFamily: SANS, fontWeight: 900, fontSize: 58, color: dark ? '#1B1A1E' : '#fff', textShadow: dark ? 'none' : '0 4px 14px rgba(0,0,0,.7)' }}>
    {chunk.map((x, k) => <span key={k} style={{ color: /\d|%/.test(x) ? accent : undefined }}>{x} </span>)}</div>;
};

const Scene: React.FC<{ s: DocScene; p: DocProps }> = ({ s, p }) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(); const bg = BGS[s.bg || 'ink'], ink = bg[2], dark = s.bg === 'paper';
  const enter = clampI(f, [0, 6], [0, 1], Easing.out(Easing.cubic)); const half = Math.round(s.frames * 0.5);
  // owner, Dec 9: a cut + sound effect every 2-3 s — punch-in zoom steps that alternate, each with a flash and a click/pop/tick
  const CUT = 72, cuts = Array.from({ length: Math.max(0, Math.floor((s.frames - 20) / CUT)) }, (_, i) => (i + 1) * CUT);
  const nCut = cuts.filter(c => f >= c).length, lastCut = cuts.filter(c => f >= c).pop() ?? -99;
  const push = (s.kind === 'app' ? 1 : [1, 1.1, 1.03, 1.14, 1.06][nCut % 5]) + clampI(f, [0, s.frames], [0, 0.06]);
  const A = p.accent;
  return <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 38%, ${bg[0]}, ${bg[1]} 78%)`, transform: `scale(${(1.14 - 0.14 * enter) * push})`, filter: `blur(${(1 - enter) * 14}px)` }}>
    {s.kind === 'crowd' && <AbsoluteFill><ThreeCanvas width={1080} height={1920} camera={{ position: [0, 5.2 - f * 0.004, 9], fov: 52, rotation: [-0.42, 0, 0] }}><Crowd accent={A} frames={s.frames} /></ThreeCanvas>
      <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(0,0,0,.75) 0%, rgba(0,0,0,0) 35%, rgba(0,0,0,0) 65%, rgba(0,0,0,.8) 100%)' }} /></AbsoluteFill>}
    {s.chapter && <div style={{ position: 'absolute', top: 150, left: 80, fontFamily: SANS, fontWeight: 800, letterSpacing: 6, fontSize: 30, color: A, opacity: clampI(f, [4, 12], [0, 1]) }}>{s.chapter}</div>}
    {s.kind === 'title' && <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', gap: 34 }}>
      {s.kicker && <div style={{ fontFamily: SANS, fontWeight: 800, letterSpacing: 8, fontSize: 32, color: A, opacity: clampI(f, [2, 10], [0, 1]) }}>{s.kicker}</div>}
      <Highlight text={s.title || ''} hi={s.hi} color={A} size={96} ink={ink} frames={s.frames} />
      <div style={{ width: clampI(f, [10, 30], [0, 420]), height: 6, background: A }} /></AbsoluteFill>}
    {s.kind === 'text' && <AbsoluteFill style={{ justifyContent: 'center' }}><Highlight text={s.title || ''} hi={s.hi} color={A} size={86} ink={ink} frames={s.frames} /></AbsoluteFill>}
    {s.kind === 'stat' && <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', gap: 20 }}>
      {[0, 1, 2].map(k => { const r = ((f + k * 20) % 60) / 60; return <div key={k} style={{ position: 'absolute', width: 300 + r * 700, height: 300 + r * 700, borderRadius: '50%', border: `3px solid ${A}`, opacity: (1 - r) * 0.35 }} />; })}
      <div style={{ fontFamily: SERIF, fontWeight: 800, fontSize: 280, color: ink, lineHeight: 1 }}><Count to={s.value || 0} frames={s.frames} prefix={s.prefix} suffix={s.suffix} /></div>
      <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 52, color: A, textAlign: 'center', padding: '0 90px', opacity: clampI(f, [14, 24], [0, 1]) }}>{s.label}</div></AbsoluteFill>}
    {s.kind === 'bars' && <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      {s.title && <div style={{ position: 'absolute', top: 330, fontFamily: SERIF, fontWeight: 800, fontSize: 70, color: ink, textAlign: 'center', padding: '0 80px' }}>{s.title}</div>}
      <div style={{ display: 'flex', alignItems: 'flex-end', gap: 90, height: 760, marginTop: 160 }}>
        {(s.bars || []).map((b, i) => { const mx = Math.max(...(s.bars || []).map(x => x.value)); const g = spring({ frame: f - 8 - i * 12, fps, config: { damping: 18 } });
          return <div key={i} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18 }}>
            <div style={{ fontFamily: SERIF, fontWeight: 800, fontSize: 84, color: i === (s.bars || []).length - 1 ? A : ink, opacity: g }}>{b.display}</div>
            <div style={{ width: 230, height: 620 * (b.value / mx) * g, borderRadius: '18px 18px 0 0', background: i === (s.bars || []).length - 1 ? A : `${ink}55` }} />
            <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 40, color: ink }}>{b.label}</div></div>; })}</div></AbsoluteFill>}
    {s.kind === 'grid' && <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', gap: 50 }}>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(10, 64px)', gap: 18 }}>
        {Array.from({ length: 100 }, (_, i) => { const on = i < Math.round(clampI(f, [8, Math.min(s.frames * 0.5, 45)], [0, s.pct || 0])); return <div key={i} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div style={{ width: 26, height: 26, borderRadius: 13, background: on ? A : `${ink}33` }} /><div style={{ width: 40, height: 34, borderRadius: '18px 18px 6px 6px', marginTop: 3, background: on ? A : `${ink}33` }} /></div>; })}</div>
      <div style={{ fontFamily: SERIF, fontWeight: 800, fontSize: 64, color: ink, textAlign: 'center', padding: '0 80px' }}><Count to={s.pct || 0} frames={s.frames} suffix="%" /> {s.label}</div></AbsoluteFill>}
    {s.kind === 'clock' && <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <svg width={860} height={860} viewBox="-430 -430 860 860">
        <circle r={380} fill="none" stroke={`${ink}33`} strokeWidth={60} />
        {(s.danger || []).map(([a, b], i) => { const t0 = (a / 24) * Math.PI * 2 - Math.PI / 2, t1 = t0 + ((b - a) / 24) * Math.PI * 2 * clampI(f, [10 + i * 10, 34 + i * 10], [0, 1]);
          return <path key={i} d={`M ${380 * Math.cos(t0)} ${380 * Math.sin(t0)} A 380 380 0 ${t1 - t0 > Math.PI ? 1 : 0} 1 ${380 * Math.cos(t1)} ${380 * Math.sin(t1)}`} fill="none" stroke={A} strokeWidth={60} />; })}
        {[0, 6, 12, 18].map(h => { const t = (h / 24) * Math.PI * 2 - Math.PI / 2; return <text key={h} x={290 * Math.cos(t)} y={290 * Math.sin(t) + 14} fill={ink} fontFamily={SANS} fontWeight={800} fontSize={40} textAnchor="middle">{['12AM', '6AM', '12PM', '6PM'][h / 6]}</text>; })}
        <line x1={0} y1={0} x2={0} y2={-300} stroke={ink} strokeWidth={12} strokeLinecap="round" transform={`rotate(${clampI(f, [0, s.frames], [0, 360])})`} />
        <circle r={22} fill={A} /></svg>
      <div style={{ position: 'absolute', bottom: 520, fontFamily: SERIF, fontWeight: 800, fontSize: 60, color: ink, textAlign: 'center', padding: '0 80px' }}>{s.label}</div></AbsoluteFill>}
    {s.kind === 'chart' && (() => { const W = 900, H = 560, pts = s.points || [], n = pts.length; const xy = pts.map((v, i) => [40 + (i / (n - 1)) * (W - 80), H - 40 - v * (H - 100)]);
      const d = xy.map((q, i) => `${i ? 'L' : 'M'}${q[0]},${q[1]}`).join(' '); const dr = clampI(f, [6, s.frames * 0.6], [0, 1], Easing.inOut(Easing.cubic));
      return <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        {s.title && <div style={{ position: 'absolute', top: 330, fontFamily: SERIF, fontWeight: 800, fontSize: 68, color: ink, textAlign: 'center', padding: '0 80px' }}>{s.title}</div>}
        <svg width={W} height={H + 70} style={{ marginTop: 120 }}><line x1={40} y1={H - 40} x2={W - 40} y2={H - 40} stroke={`${ink}88`} strokeWidth={4} />
          <path d={d} fill="none" stroke={A} strokeWidth={12} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - dr} />
          {(s.xLabels || []).map((l, i, a) => <text key={i} x={40 + (i / (a.length - 1)) * (W - 80)} y={H + 10} fill={ink} fontFamily={SANS} fontWeight={700} fontSize={30} textAnchor="middle">{l}</text>)}</svg></AbsoluteFill>; })()}
    {s.kind === 'app' && <>{s.title && <div style={{ position: 'absolute', top: 270, left: 0, right: 0 }}><Highlight text={s.title} hi={s.hi} color={A} size={68} ink={ink} frames={s.frames} /></div>}<Phone brand={p.brand} rows={s.rows || []} accent={A} frames={s.frames} /></>}
    {s.kind === 'outro' && <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', gap: 50 }}>
      <Highlight text={s.title || ''} hi={s.hi} color={A} size={84} ink={ink} frames={s.frames} />
      <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 50, color: '#fff', background: A, padding: '20px 44px', borderRadius: 60, transform: `scale(${spring({ frame: f - 16, fps })})` }}>{s.cta || p.handle}</div></AbsoluteFill>}
    {s.source && <div style={{ position: 'absolute', bottom: 170, left: 0, right: 0, textAlign: 'center', fontFamily: SANS, fontSize: 26, color: dark ? '#55505a' : 'rgba(255,255,255,.6)' }}>Source: {s.source}</div>}
    {s.say && s.kind !== 'title' && s.kind !== 'outro' && <Captions text={(s as any).cap || s.say} frames={s.frames} accent={A} dark={dark} />}
    <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.45) 100%)', pointerEvents: 'none' }} />
    {s.voice && <Audio src={staticFile(s.voice)} />}
    <Audio src={staticFile('whoosh.wav')} volume={0.25} />
    <AbsoluteFill style={{ background: '#fff', opacity: clampI(f, [lastCut, lastCut + 3], [0.3, 0]), pointerEvents: 'none' }} />
    {cuts.map((c, i) => <Sequence key={c} from={c} durationInFrames={15}><Audio src={staticFile(['click.wav', 'pop.wav', 'tick.wav', 'swoosh.wav'][i % 4])} volume={0.35} /></Sequence>)}
    {s.kind === 'stat' && <Sequence from={6} durationInFrames={20}><Audio src={staticFile('count.wav')} volume={0.2} /></Sequence>}
  </AbsoluteFill>;
};

export const Doc: React.FC<DocProps> = (p) => {
  const f = useCurrentFrame(); let at = 0;
  return <AbsoluteFill style={{ background: '#000' }}>
    <style>{`@font-face{font-family:PF;font-weight:800;src:url(${staticFile('Playfair-800.woff2')})}@font-face{font-family:PF;font-style:italic;font-weight:800;src:url(${staticFile('Playfair-800i.woff2')})}@font-face{font-family:InterX;font-weight:100 900;src:url(${staticFile('InterVariable.woff2')})}`}</style>
    {p.scenes.map((s, i) => { const from = at; at += s.frames; return <Sequence key={i} from={from} durationInFrames={s.frames}><Scene s={s} p={p} /></Sequence>; })}
    <div style={{ position: 'absolute', top: 0, left: 0, height: 10, width: `${(f / p.durationInFrames) * 100}%`, background: p.accent }} />
    <div style={{ position: 'absolute', bottom: 100, left: 0, right: 0, textAlign: 'center', fontFamily: SANS, fontWeight: 700, fontSize: 30, color: 'rgba(255,255,255,.7)' }}>{p.handle}</div>
    <Grain />
  </AbsoluteFill>;
};
