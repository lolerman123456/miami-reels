// Stick-figure story Reels (owner, Dec 6 — like "Inkwell Dilemmas"): a white stick figure on dark blue scenes, a HUD with the
// time + Miami place top-left, big word-by-word captions (one word in lime), and phone close-ups with a lock-screen notification.
// Script + timings come from pipeline/stick.mjs.
import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export type StickLine = {
  start: number; dur: number; bg: 'room' | 'club' | 'street' | 'beach' | 'car' | 'phone';
  pose: 'sit-phone' | 'stand' | 'walk' | 'shrug' | 'facepalm' | 'stare' | 'point' | 'dance';
  hud: { time: string; place: string };
  chunks: { start: number; text: string; hi?: string }[]; // word groups, start relative to line
  phone?: { app: string; from: string; text: string; time: string };
  others?: number; // other stick figures in the scene (club, street)
};
export type StickProps = { durationInFrames: number; lines: StickLine[]; narration: string | null; music?: string | null };

const BLUE = '#2b3a6b', DEEP = '#1a2347', FIG = '#e8ecf7', LIME = '#b6f23a';
const FONT = 'Montserrat, Arial Black, sans-serif';
const useFonts = () => {
  React.useEffect(() => {
    const f = new FontFace('Montserrat', `url(${staticFile('fonts/Montserrat-900.woff2')})`, { weight: '900' });
    f.load().then((x) => (document as any).fonts.add(x)).catch(() => {});
    const m = new FontFace('Mono', `url(${staticFile('fonts/RobotoCondensed-var.woff2')})`, { weight: '100 900' });
    m.load().then((x) => (document as any).fonts.add(x)).catch(() => {});
  }, []);
};

// limb angles (deg) per pose: [armL, foreL, armR, foreR, legL, shinL, legR, shinR], torso lean
const POSES: Record<StickLine['pose'], { a: number[]; lean: number; sit?: boolean; phone?: boolean }> = {
  'sit-phone': { a: [150, 60, 30, 120, 95, 0, 85, 0], lean: -8, sit: true, phone: true },
  stand: { a: [115, 75, 65, 105, 110, 95, 70, 85], lean: 0 },
  walk: { a: [120, 100, 60, 80, 115, 95, 65, 85], lean: 4 },
  shrug: { a: [160, 250, 20, 290, 110, 95, 70, 85], lean: 0 },
  facepalm: { a: [130, 300, 70, 100, 110, 95, 70, 85], lean: 8 },
  stare: { a: [110, 80, 70, 100, 108, 95, 72, 85], lean: -3 },
  point: { a: [115, 75, 10, 0, 110, 95, 70, 85], lean: 0 },
  dance: { a: [210, 260, -30, -80, 110, 80, 70, 100], lean: 0 },
};

const Limb: React.FC<{ x: number; y: number; ang: number; len: number; w?: number }> = ({ x, y, ang, len, w = 34 }) => (
  <rect x={x - w / 2} y={y - w / 2} width={len + w} height={w} rx={w / 2} fill={FIG} transform={`rotate(${ang} ${x} ${y})`} />
);
const end = (x: number, y: number, ang: number, len: number) => [x + Math.cos((ang * Math.PI) / 180) * len, y + Math.sin((ang * Math.PI) / 180) * len];

const Figure: React.FC<{ pose: StickLine['pose']; x: number; y: number; s?: number; t: number; dim?: boolean }> = ({ pose, x, y, s = 1, t, dim }) => {
  const P = POSES[pose]; const bob = Math.sin(t / 9) * (pose === 'dance' ? 14 : 3);
  const wig = pose === 'walk' || pose === 'dance' ? Math.sin(t / 5) * 18 : 0;
  const a = P.a.map((v, i) => v + (i % 2 === 0 ? (i < 4 ? wig : -wig) : 0));
  const hip: [number, number] = [0, P.sit ? 60 : 120], neck: [number, number] = [P.lean, -110];
  const [eL, eLy] = end(neck[0], neck[1] + 20, a[0], 95), [hL, hLy] = end(eL, eLy, a[0] + a[1] - 90, 85);
  const [eR, eRy] = end(neck[0], neck[1] + 20, a[2], 95), [hR, hRy] = end(eR, eRy, a[2] + a[3] - 90, 85);
  const [kL, kLy] = end(hip[0], hip[1], P.sit ? 180 : a[4], 110), [kR, kRy] = end(hip[0], hip[1], P.sit ? 170 : a[6], 110);
  return (
    <g transform={`translate(${x},${y + bob}) scale(${s})`} opacity={dim ? 0.45 : 1}>
      <Limb x={hip[0]} y={hip[1]} ang={P.sit ? 180 : a[4]} len={110} /><Limb x={kL} y={kLy} ang={P.sit ? 90 : a[5]} len={110} />
      <Limb x={hip[0]} y={hip[1]} ang={P.sit ? 170 : a[6]} len={110} /><Limb x={kR} y={kRy} ang={P.sit ? 95 : a[7]} len={110} />
      <Limb x={neck[0]} y={neck[1]} ang={Math.atan2(hip[1] - neck[1], hip[0] - neck[0]) * 180 / Math.PI} len={Math.hypot(hip[0] - neck[0], hip[1] - neck[1])} w={40} />
      <Limb x={neck[0]} y={neck[1] + 20} ang={a[0]} len={95} /><Limb x={eL} y={eLy} ang={a[0] + a[1] - 90} len={85} />
      <Limb x={neck[0]} y={neck[1] + 20} ang={a[2]} len={95} /><Limb x={eR} y={eRy} ang={a[2] + a[3] - 90} len={85} />
      {P.phone && <rect x={(hL + hR) / 2 - 40} y={(hLy + hRy) / 2 - 70} width={80} height={140} rx={16} fill="#dfe8ff" transform={`rotate(-25 ${(hL + hR) / 2} ${(hLy + hRy) / 2})`} />}
      <circle cx={neck[0]} cy={neck[1] - 85} r={88} fill={FIG} />
      <circle cx={neck[0] - 18} cy={neck[1] - 85} r={8} fill="#1b1f2e" /><circle cx={neck[0] + 18} cy={neck[1] - 85} r={8} fill="#1b1f2e" />
      {pose === 'facepalm' && <ellipse cx={neck[0] + 6} cy={neck[1] - 80} rx={40} ry={28} fill={FIG} stroke="#c9d0e4" strokeWidth={4} />}
    </g>
  );
};

const Background: React.FC<{ bg: StickLine['bg']; t: number }> = ({ bg, t }) => {
  if (bg === 'club') return (<AbsoluteFill style={{ background: `radial-gradient(circle at 50% 30%, #3b2a7a, ${DEEP})` }}>
    {[0, 1, 2, 3].map((i) => <div key={i} style={{ position: 'absolute', left: 120 + i * 260, top: -200, width: 60, height: 1400, background: ['#ff3fa4', '#3fd0ff', LIME, '#ffd23f'][i], opacity: 0.18 + 0.12 * Math.sin(t / 6 + i), transform: `rotate(${Math.sin(t / 20 + i) * 25}deg)`, transformOrigin: 'top', filter: 'blur(18px)' }} />)}
    <div style={{ position: 'absolute', bottom: 0, width: '100%', height: 520, background: '#151b36' }} /></AbsoluteFill>);
  if (bg === 'street') return (<AbsoluteFill style={{ background: `linear-gradient(#141c3d, ${BLUE})` }}>
    {Array.from({ length: 9 }).map((_, i) => <div key={i} style={{ position: 'absolute', bottom: 520, left: i * 125 - 20, width: 110, height: 300 + ((i * 137) % 400), background: '#1d2754', boxShadow: 'inset 0 0 0 2px #26336a' }} />)}
    <div style={{ position: 'absolute', bottom: 0, width: '100%', height: 520, background: '#232c55' }} /></AbsoluteFill>);
  if (bg === 'beach') return (<AbsoluteFill style={{ background: 'linear-gradient(#1d2b5e, #3b4f8f 60%, #c9b98a 60%)' }}>
    <div style={{ position: 'absolute', top: 260, right: 160, width: 160, height: 160, borderRadius: 80, background: '#f2e7c4', opacity: 0.85 }} /></AbsoluteFill>);
  if (bg === 'car') return (<AbsoluteFill style={{ background: DEEP }}><div style={{ position: 'absolute', top: 300, left: 60, right: 60, height: 520, borderRadius: 60, background: '#2a3566', border: '14px solid #121733' }} /></AbsoluteFill>);
  return (<AbsoluteFill style={{ background: `linear-gradient(${BLUE}, ${DEEP})` }}>
    <div style={{ position: 'absolute', top: 380, right: 0, width: 260, height: 520, background: '#1a2045' }} />
    <div style={{ position: 'absolute', bottom: 0, left: 300, width: 900, height: 600, borderRadius: '120px 0 0 0', background: '#3a4a86' }} /></AbsoluteFill>);
};

const Phone: React.FC<{ p: NonNullable<StickLine['phone']>; t: number }> = ({ p, t }) => {
  const { fps } = useVideoConfig(); const s = spring({ frame: t, fps, config: { damping: 16 } });
  const n = spring({ frame: t - 12, fps, config: { damping: 14 } });
  return (<AbsoluteFill style={{ background: `radial-gradient(circle, #2c2f6b, #0d0f24)` }}>
    <div style={{ position: 'absolute', left: 110, top: 160, width: 860, height: 1640, borderRadius: 110, background: 'linear-gradient(#2a2c6e, #1b1840)', border: '14px solid #2b2f4a', transform: `scale(${0.9 + 0.1 * s}) rotate(-3deg)`, opacity: s }}>
      <div style={{ position: 'absolute', top: 40, left: 330, width: 200, height: 56, borderRadius: 30, background: '#05060f' }} />
      <div style={{ position: 'absolute', top: 170, width: '100%', textAlign: 'center', color: '#e7e9ff', fontFamily: FONT, fontSize: 44 }}>Saturday, December 6</div>
      <div style={{ position: 'absolute', top: 230, width: '100%', textAlign: 'center', color: '#e7e9ff', fontFamily: FONT, fontSize: 230, letterSpacing: -6 }}>{p.time}</div>
      <div style={{ position: 'absolute', top: 560, left: 50, right: 50, padding: '28px 34px', borderRadius: 40, background: 'rgba(40,42,70,0.92)', display: 'flex', gap: 28, transform: `translateY(${(1 - n) * -60}px)`, opacity: n }}>
        <div style={{ width: 96, height: 96, borderRadius: 24, background: p.app === 'NEAR' ? '#1769FF' : '#34c759', color: 'white', fontFamily: FONT, fontSize: p.app === 'NEAR' ? 30 : 54, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>{p.app === 'NEAR' ? 'NEAR' : '💬'}</div>
        <div style={{ color: 'white', fontFamily: 'Arial, sans-serif' }}><div style={{ fontSize: 40, fontWeight: 700 }}>{p.from}<span style={{ float: 'right', fontWeight: 400, opacity: 0.6, fontSize: 32, marginLeft: 120 }}>now</span></div><div style={{ fontSize: 40, marginTop: 6, lineHeight: 1.25 }}>{p.text}</div></div>
      </div>
    </div></AbsoluteFill>);
};

const Line: React.FC<{ l: StickLine }> = ({ l }) => {
  const t = useCurrentFrame(); const { fps } = useVideoConfig();
  const chunk = [...l.chunks].reverse().find((c) => t >= c.start);
  const pop = chunk ? spring({ frame: t - chunk.start, fps, config: { damping: 11, stiffness: 220 } }) : 0;
  const zoom = 1 + t * 0.0012;
  return (<AbsoluteFill>
    {l.bg === 'phone' && l.phone ? <Phone p={l.phone} t={t} /> : (<AbsoluteFill style={{ transform: `scale(${zoom})` }}>
      <Background bg={l.bg} t={t} />
      <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0 }}>
        {Array.from({ length: l.others || 0 }).map((_, i) => <Figure key={i} pose={l.bg === 'club' ? 'dance' : 'walk'} x={150 + i * (780 / Math.max(1, (l.others || 1) - 1 || 1))} y={1230} s={0.55} t={t + i * 7} dim />)}
        <Figure pose={l.pose} x={l.pose === 'sit-phone' ? 400 : 540} y={l.pose === 'sit-phone' ? 1080 : 1150} s={1.05} t={t} />
      </svg></AbsoluteFill>)}
    {l.bg !== 'phone' && <div style={{ position: 'absolute', left: 36, top: 150, color: 'white', fontFamily: 'Mono, monospace' }}>
      <div style={{ color: '#ff4d4d', fontSize: 34, letterSpacing: 3 }}>● {l.hud.place.toUpperCase()}</div>
      <div style={{ fontSize: 130, fontWeight: 800, lineHeight: 1 }}>{l.hud.time}</div></div>}
    {chunk && <div style={{ position: 'absolute', top: 1500, width: '100%', textAlign: 'center', transform: `scale(${0.7 + 0.3 * pop})` }}>
      <span style={{ fontFamily: FONT, fontWeight: 900, fontSize: 110, color: 'white', textTransform: 'uppercase', WebkitTextStroke: '6px #0b0d1c', paintOrder: 'stroke', textShadow: '0 8px 0 #0b0d1c' }}>
        {chunk.text.split(' ').map((w, i) => <span key={i} style={{ color: chunk.hi && w.replace(/[^\w']/g, '').toLowerCase() === chunk.hi.toLowerCase() ? LIME : 'white' }}>{w} </span>)}
      </span></div>}
  </AbsoluteFill>);
};

export const Stick: React.FC<StickProps> = (p) => {
  useFonts();
  return (<AbsoluteFill style={{ background: DEEP }}>
    {p.lines.map((l, i) => <Sequence key={i} from={l.start} durationInFrames={l.dur}><Line l={l} /></Sequence>)}
    {p.narration && <Audio src={staticFile(p.narration)} />}
    {p.music && <Audio src={staticFile(p.music)} volume={0.12} />}
  </AbsoluteFill>);
};
