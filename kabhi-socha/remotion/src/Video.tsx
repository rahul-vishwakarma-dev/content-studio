import React from 'react';
import { AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from 'remotion';
import captions from './captions.json';

const FPS = 30;
const f = (s: number) => Math.round(s * FPS);
const YEL = '#FFC928', CORAL = '#FF6A40';

const fontCss = `
@font-face{font-family:Dev;src:url(${staticFile('NotoSansDevanagari-Bold.ttf')})}
@font-face{font-family:Serif;src:url(${staticFile('NotoSerifDevanagari-Bold.ttf')})}
@font-face{font-family:Pop;src:url(${staticFile('Poppins-Bold.ttf')})}`;

type Shot = { img: string; a: number; b: number; zoom?: [number, number]; pan?: [number, number]; tint?: string; shakeAt?: number; overlay?: React.FC<{ t: number }> };

// ---------- overlay graphics
const Ring: React.FC<{ x: number; y: number; r: number; at: number; t: number; color?: string }> = ({ x, y, r, at, t, color = YEL }) => {
  const { fps } = useVideoConfig();
  const k = spring({ frame: f(t - at), fps, config: { damping: 12, stiffness: 120 } });
  if (t < at) return null;
  const pulse = 1 + 0.05 * Math.sin((t - at) * 6);
  return <div style={{ position: 'absolute', left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: '50%', border: `10px solid ${color}`,
    transform: `scale(${k * pulse})`, boxShadow: `0 0 40px ${color}, inset 0 0 30px ${color}88` }} />;
};
const Badge: React.FC<{ text: string; at: number; t: number; color: string; y: number; icon?: string }> = ({ text, at, t, color, y, icon }) => {
  const { fps } = useVideoConfig();
  if (t < at) return null;
  const k = spring({ frame: f(t - at), fps, config: { damping: 11 } });
  return <div style={{ position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center' }}>
    <div style={{ transform: `scale(${k}) rotate(${(1 - k) * -8}deg)`, background: color, color: '#fff', fontFamily: 'Dev', fontSize: 64, padding: '14px 44px', borderRadius: 60,
      boxShadow: '0 20px 50px rgba(0,0,0,.45)', display: 'flex', gap: 18, alignItems: 'center' }}>{icon && <span style={{ fontFamily: 'Pop', fontSize: 70 }}>{icon}</span>}{text}</div></div>;
};
const Chips: React.FC<{ t: number; items: [string, number][] }> = ({ t, items }) => {
  const { fps } = useVideoConfig();
  return <div style={{ position: 'absolute', top: 330, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22 }}>
    {items.map(([s, at], i) => {
      if (t < at) return null; const k = spring({ frame: f(t - at), fps, config: { damping: 13 } });
      return <div key={i} style={{ transform: `translateX(${(1 - k) * (i % 2 ? 400 : -400)}px)`, opacity: k, background: 'rgba(255,255,255,.18)', backdropFilter: 'blur(18px)',
        border: '2px solid rgba(255,255,255,.7)', color: '#fff', fontFamily: 'Dev', fontSize: 66, padding: '12px 46px', borderRadius: 60, textShadow: '0 3px 12px rgba(0,0,0,.6)' }}>✓ {s}</div>;
    })}</div>;
};
const Title: React.FC<{ t: number; at: number; big: string; small?: string; y: number; color?: string }> = ({ t, at, big, small, y, color = YEL }) => {
  const { fps } = useVideoConfig();
  if (t < at) return null; const k = spring({ frame: f(t - at), fps, config: { damping: 14 } });
  return <div style={{ position: 'absolute', top: y, left: 0, right: 0, textAlign: 'center', transform: `scale(${0.6 + 0.4 * k})`, opacity: k }}>
    <div style={{ fontFamily: 'Serif', fontSize: 150, color, WebkitTextStroke: '6px #111', paintOrder: 'stroke', textShadow: '0 10px 40px rgba(0,0,0,.6)', lineHeight: 1.1 }}>{big}</div>
    {small && <div style={{ fontFamily: 'Pop', fontSize: 52, letterSpacing: 10, color: '#fff', marginTop: 10, textShadow: '0 4px 16px rgba(0,0,0,.7)' }}>{small}</div>}</div>;
};
const Arrows: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at) return null;
  return <>{[260, 540, 820].map((x, i) => { const ph = ((t - at) * 0.9 + i * 0.33) % 1;
    return <div key={i} style={{ position: 'absolute', left: x - 40, top: 1150 - ph * 420, opacity: Math.sin(ph * Math.PI), fontSize: 110, color: '#fff', fontFamily: 'Pop', textShadow: '0 0 30px #fff' }}>↑</div>; })}</>;
};

// ---------- shots (photo + continuous camera move + overlay)
const SHOTS: Shot[] = [
  { img: '01_hook', a: 0, b: 1.55, zoom: [1.35, 1.15] },
  { img: '07_macro', a: 1.55, b: 4.15, zoom: [1.05, 1.3], overlay: ({ t }) => <><Ring x={540} y={980} r={170} at={2.9} t={t} /></> },
  { img: '01_hook', a: 4.15, b: 6.05, zoom: [1.1, 1.25], pan: [0, -40], overlay: ({ t }) => <Badge text="सिर्फ़ डिज़ाइन? नहीं!" at={4.85} t={t} color={CORAL} y={420} /> },
  { img: '02_oven', a: 6.05, b: 8.05, zoom: [1.25, 1.08], pan: [60, 0] },
  { img: '03_steam', a: 8.05, b: 10.55, zoom: [1.05, 1.22], overlay: ({ t }) => <Arrows t={t} at={9.2} /> },
  { img: '03_steam', a: 10.55, b: 13.55, zoom: [1.22, 1.4], tint: 'rgba(20,30,90,.45)', overlay: ({ t }) => <Badge text="भाप फँस गई तो?" at={11.6} t={t} color="#3b4bd8" y={420} /> },
  { img: '04_puffed', a: 13.55, b: 18.05, zoom: [1.1, 1.3], shakeAt: 16.15, overlay: ({ t }) => <Badge text="फूल कर टूट गया!" at={16.15} t={t} color={CORAL} y={420} icon="✗" /> },
  { img: '05_roller', a: 18.05, b: 22.05, zoom: [1.08, 1.25], pan: [-50, 0], overlay: ({ t }) => <Badge text="पहले ही छेद!" at={20.4} t={t} color="#18a058" y={420} /> },
  { img: '06_flat', a: 22.05, b: 26.0, zoom: [1.3, 1.12], overlay: ({ t }) => <Arrows t={t} at={22.3} /> },
  { img: '06_flat', a: 26.0, b: 29.3, zoom: [1.12, 1.28], tint: 'rgba(0,0,0,.25)', overlay: ({ t }) => <Chips t={t} items={[['सपाट', 25.7], ['कुरकुरा', 26.35], ['बराबर पका', 27.5]]} /> },
  { img: '07_macro', a: 29.3, b: 33.05, zoom: [1.4, 1.1], overlay: ({ t }) => <><Title t={t} at={30.75} big="डॉकिंग होल्स" small="DOCKING HOLES" y={330} /><Ring x={540} y={980} r={170} at={30.75} t={t} color={CORAL} /></> },
  { img: '08_chai', a: 33.05, b: 36.6, zoom: [1.06, 1.22], pan: [0, 30] },
  { img: '09_end', a: 36.6, b: 40.6, zoom: [1.1, 1.0], overlay: ({ t }) => <EndCard t={t - 36.6} /> },
];

const EndCard: React.FC<{ t: number }> = ({ t }) => {
  const { fps } = useVideoConfig();
  const k = spring({ frame: f(t), fps, config: { damping: 12 } });
  const k2 = spring({ frame: f(t - 1.6), fps, config: { damping: 10 } });
  const press = t > 1.75 && t < 1.95 ? 0.92 : 1;
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 40 }}>
    <Img src={staticFile('icon.png')} style={{ width: 420, height: 420, borderRadius: '50%', transform: `scale(${k}) rotate(${(1 - k) * -40}deg)`, boxShadow: '0 30px 80px rgba(0,0,0,.5)' }} />
    <div style={{ transform: `scale(${k2 * press})`, background: CORAL, color: '#fff', fontFamily: 'Dev', fontSize: 72, padding: '20px 80px', borderRadius: 80, boxShadow: '0 20px 60px rgba(255,106,64,.6)' }}>फॉलो करो</div>
  </AbsoluteFill>;
};

const ShotView: React.FC<{ s: Shot; t: number }> = ({ s, t }) => {
  const l = (t - s.a) / (s.b - s.a);
  const z = interpolate(l, [0, 1], s.zoom || [1.1, 1.2], { easing: Easing.inOut(Easing.cubic) });
  const [px, py] = s.pan || [0, 0];
  let sx = 0, sy = 0;
  if (s.shakeAt && t > s.shakeAt && t < s.shakeAt + 0.5) { const a = (1 - (t - s.shakeAt) / 0.5) * 28; sx = Math.sin(t * 90) * a; sy = Math.cos(t * 70) * a; }
  // cut-in: quick zoom punch + flash
  const inK = interpolate(t - s.a, [0, 0.35], [1, 0], { extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  return <AbsoluteFill>
    <AbsoluteFill style={{ transform: `translate(${px * l + sx}px, ${py * l + sy}px) scale(${z * (1 + 0.12 * inK)})`, filter: inK > 0.01 ? `blur(${inK * 14}px) brightness(${1 + inK * 0.6})` : undefined }}>
      <Img src={staticFile(`img/${s.img}.jpg`)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
    </AbsoluteFill>
    {s.tint && <AbsoluteFill style={{ background: s.tint }} />}
    {s.overlay && <s.overlay t={t} />}
  </AbsoluteFill>;
};

const Captions: React.FC<{ t: number }> = ({ t }) => {
  const { fps } = useVideoConfig();
  if (t < 1.5) return null;
  const c = (captions as any[]).find(c => t >= c.start - 0.05 && t < c.end);
  if (!c) return null;
  const inK = spring({ frame: f(t - c.start + 0.05), fps, config: { damping: 14, stiffness: 180 } });
  return <div style={{ position: 'absolute', left: 50, right: 50, top: 1330, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0 26px', transform: `translateY(${(1 - inK) * 40}px)`, opacity: inK }}>
    {c.words.map((w: any, i: number) => {
      const on = t >= w.t - 0.03;
      const pop = spring({ frame: f(t - w.t + 0.03), fps, config: { damping: 9, stiffness: 220 } });
      return <span key={i} style={{ fontFamily: 'Dev', fontSize: w.hi ? 112 : 96, lineHeight: 1.3, color: on ? (w.hi ? YEL : '#fff') : 'rgba(255,255,255,.35)',
        WebkitTextStroke: '10px #000', paintOrder: 'stroke fill', textShadow: '0 8px 24px rgba(0,0,0,.65)', display: 'inline-block',
        transform: `scale(${on ? 0.85 + 0.15 * pop : 0.92})` }}>{w.w}</span>;
    })}</div>;
};

export const Video: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const si = SHOTS.findIndex(s => t >= s.a && t < s.b);
  const s = SHOTS[si < 0 ? SHOTS.length - 1 : si];
  const flash = SHOTS.slice(1).reduce((m, x) => { const d = t - x.a; return d > -0.05 && d < 0.18 ? Math.max(m, 1 - Math.abs(d) / 0.18) : m; }, 0);
  return <AbsoluteFill style={{ background: '#000' }}>
    <style>{fontCss}</style>
    <ShotView s={s} t={t} />
    {/* cinematic grade: vignette + top/bottom gradients for text legibility */}
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(0,0,0,.55) 100%)' }} />
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(0,0,0,.45) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 58%, rgba(0,0,0,.6) 100%)' }} />
    {/* brand pill + progress */}
    <div style={{ position: 'absolute', top: 0, left: 0, height: 10, width: `${(t / 40.6) * 100}%`, background: YEL, boxShadow: `0 0 20px ${YEL}` }} />
    <div style={{ position: 'absolute', top: 70, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 14, background: 'rgba(0,0,0,.35)', backdropFilter: 'blur(14px)', border: '1.5px solid rgba(255,255,255,.35)',
        color: '#fff', fontFamily: 'Dev', fontSize: 40, padding: '10px 30px', borderRadius: 40 }}>
        <span style={{ width: 46, height: 46, borderRadius: 23, background: YEL, color: '#111', fontFamily: 'Pop', fontSize: 32, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>?</span>कभी सोचा</div></div>
    {t < 1.55 && <Title t={t} at={0.05} big="कभी सोचा है?" y={760} />}
    <Captions t={t} />
    <AbsoluteFill style={{ background: '#fff', opacity: flash * 0.75, mixBlendMode: 'screen' }} />
    <AbsoluteFill style={{ background: '#000', opacity: interpolate(t, [40.1, 40.6], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) }} />
    <Audio src={staticFile('mix.wav')} />
  </AbsoluteFill>;
};
