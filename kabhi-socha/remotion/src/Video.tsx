import React from 'react';
import { AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing, delayRender, continueRender } from 'remotion';

// Load every font before the first frame is captured (otherwise big serif titles can render invisible).
const fontWait = delayRender('fonts');
Promise.all([['Dev', 'fonts/NotoSansDevanagari-Bold.ttf'], ['KSerif', 'fonts/NotoSerifDevanagari-Bold.ttf'], ['Pop', 'fonts/Poppins-Bold.ttf']]
  .map(([n, u]) => new FontFace(n, `url(${staticFile(u)})`).load().then(ff => { (document.fonts as any).add(ff); })))
  .then(() => continueRender(fontWait)).catch((e) => { console.error(e); continueRender(fontWait); });

// Props come from public/ep.json, written by kabhi-socha/ks_run.py for each episode.
export type Word = { w: string; t: number; hi?: boolean };
export type Shot = { img: string; a: number; b: number; zoom: [number, number]; pan: [number, number]; tint?: string;
  badge?: string; color?: string; title?: string; sub?: string; chips?: { text: string; t: number }[]; shake?: boolean; end?: boolean };
export type EpProps = { dur: number; shots: Shot[]; captions: { start: number; end: number; words: Word[] }[]; cover: { q: string; img: string }; coverHold: number };

const FPS = 30;
const f = (s: number) => Math.round(s * FPS);
const YEL = '#FFC928', CORAL = '#FF6A40', NAVY = '#10183A';
const COLORS: Record<string, string> = { coral: CORAL, green: '#18a058', blue: '#3b4bd8', yellow: '#e0a800' };
const fontCss = `
@font-face{font-family:Dev;src:url(${staticFile('fonts/NotoSansDevanagari-Bold.ttf')})}
@font-face{font-family:KSerif;src:url(${staticFile('fonts/NotoSerifDevanagari-Bold.ttf')})}
@font-face{font-family:Pop;src:url(${staticFile('fonts/Poppins-Bold.ttf')})}`;

const Badge: React.FC<{ text: string; at: number; t: number; color: string }> = ({ text, at, t, color }) => {
  const { fps } = useVideoConfig();
  if (t < at) return null;
  const k = spring({ frame: f(t - at), fps, config: { damping: 11 } });
  return <div style={{ position: 'absolute', left: 0, right: 0, top: 400, display: 'flex', justifyContent: 'center' }}>
    <div style={{ transform: `scale(${k}) rotate(${(1 - k) * -8}deg)`, background: color, color: '#fff', fontFamily: 'Dev', fontSize: 64, padding: '14px 44px', borderRadius: 60,
      boxShadow: '0 20px 50px rgba(0,0,0,.45)', maxWidth: 940, textAlign: 'center' }}>{text}</div></div>;
};
const Chips: React.FC<{ t: number; items: { text: string; t: number }[] }> = ({ t, items }) => {
  const { fps } = useVideoConfig();
  return <div style={{ position: 'absolute', top: 360, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22 }}>
    {items.map((c, i) => {
      if (t < c.t) return null; const k = spring({ frame: f(t - c.t), fps, config: { damping: 13 } });
      return <div key={i} style={{ transform: `translateX(${(1 - k) * (i % 2 ? 400 : -400)}px)`, opacity: k, background: 'rgba(255,255,255,.18)', backdropFilter: 'blur(18px)',
        border: '2px solid rgba(255,255,255,.7)', color: '#fff', fontFamily: 'Dev', fontSize: 62, padding: '12px 46px', borderRadius: 60, textShadow: '0 3px 12px rgba(0,0,0,.6)' }}>✓ {c.text}</div>;
    })}</div>;
};
const Title: React.FC<{ t: number; at: number; big: string; small?: string }> = ({ t, at, big, small }) => {
  const { fps } = useVideoConfig();
  if (t < at) return null; const k = spring({ frame: f(t - at), fps, config: { damping: 14 } });
  return <div style={{ position: 'absolute', top: 340, left: 40, right: 40, textAlign: 'center', transform: `scale(${0.6 + 0.4 * k})`, opacity: k }}>
    <div style={{ fontFamily: 'KSerif', fontSize: 140, color: YEL, WebkitTextStroke: '6px #111', paintOrder: 'stroke', textShadow: '0 10px 40px rgba(0,0,0,.6)', lineHeight: 1.15 }}>{big}</div>
    {small && <div style={{ fontFamily: 'Pop', fontSize: 44, letterSpacing: 8, color: '#fff', marginTop: 10, textShadow: '0 4px 16px rgba(0,0,0,.7)' }}>{small}</div>}</div>;
};

// Cover: also the thumbnail. Everything that matters sits in the centre square (y 420-1500) so WhatsApp/Insta crops keep it.
export const CoverCard: React.FC<{ q: string; img: string; k?: number }> = ({ q, img, k = 1 }) => (
  <AbsoluteFill style={{ background: '#000' }}>
    <style>{fontCss}</style>
    <Img src={staticFile(`img/${img}.jpg`)} style={{ width: '100%', height: '100%', objectFit: 'cover', transform: 'scale(1.08)', filter: 'saturate(1.25) contrast(1.08)' }} />
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 52%, rgba(0,0,0,0) 30%, rgba(0,0,0,.65) 100%)' }} />
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(0,0,0,0) 40%, rgba(0,0,0,.55) 62%, rgba(0,0,0,0) 80%)' }} />
    <div style={{ position: 'absolute', left: 60, right: 60, top: 1010, textAlign: 'center', transform: `scale(${k})` }}>
      <span style={{ fontFamily: 'Dev', fontSize: 132, lineHeight: 1.2, color: YEL, WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', textShadow: '0 12px 40px rgba(0,0,0,.7)' }}>{q}</span>
    </div>
    <div style={{ position: 'absolute', right: 150, top: 520, width: 190, height: 190, borderRadius: 95, background: CORAL, color: '#fff', fontFamily: 'Pop', fontSize: 150,
      display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 20px 60px rgba(0,0,0,.5)', transform: `rotate(12deg) scale(${k})`, border: '8px solid #fff' }}>?</div>
    <div style={{ position: 'absolute', top: 440, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 14, background: 'rgba(0,0,0,.55)', border: '2px solid rgba(255,255,255,.5)', color: '#fff', fontFamily: 'Dev', fontSize: 44, padding: '10px 32px', borderRadius: 44 }}>
        <span style={{ width: 52, height: 52, borderRadius: 26, background: YEL, color: '#111', fontFamily: 'Pop', fontSize: 36, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>?</span>कभी सोचा</div></div>
  </AbsoluteFill>);

const ShotView: React.FC<{ s: Shot; t: number }> = ({ s, t }) => {
  const l = (t - s.a) / Math.max(0.01, s.b - s.a);
  const z = interpolate(l, [0, 1], s.zoom, { easing: Easing.inOut(Easing.cubic), extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  let sx = 0, sy = 0;
  if (s.shake && s.badge && t > s.a + 0.6 && t < s.a + 1.1) { const a = (1 - (t - s.a - 0.6) / 0.5) * 24; sx = Math.sin(t * 90) * a; sy = Math.cos(t * 70) * a; }
  const inK = interpolate(t - s.a, [0, 0.35], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const at = s.a + 0.6;
  return <AbsoluteFill>
    <AbsoluteFill style={{ transform: `translate(${s.pan[0] * l + sx}px, ${s.pan[1] * l + sy}px) scale(${z * (1 + 0.12 * inK)})`, filter: inK > 0.01 ? `blur(${inK * 14}px) brightness(${1 + inK * 0.6})` : undefined }}>
      <Img src={staticFile(`img/${s.img}.jpg`)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
    </AbsoluteFill>
    {s.tint && <AbsoluteFill style={{ background: s.tint }} />}
    {s.badge && <Badge text={s.badge} at={at} t={t} color={COLORS[s.color || 'coral'] || CORAL} />}
    {s.title && <Title t={t} at={at} big={s.title} small={s.sub} />}
    {s.chips && <Chips t={t} items={s.chips} />}
  </AbsoluteFill>;
};

const Captions: React.FC<{ t: number; caps: EpProps['captions'] }> = ({ t, caps }) => {
  const { fps } = useVideoConfig();
  const c = caps.find(c => t >= c.start - 0.05 && t < c.end);
  if (!c) return null;
  const inK = spring({ frame: f(t - c.start + 0.05), fps, config: { damping: 14, stiffness: 180 } });
  return <div style={{ position: 'absolute', left: 50, right: 50, top: 1330, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0 26px', transform: `translateY(${(1 - inK) * 40}px)`, opacity: inK }}>
    {c.words.map((w, i) => {
      const on = t >= w.t - 0.03;
      const pop = spring({ frame: f(t - w.t + 0.03), fps, config: { damping: 9, stiffness: 220 } });
      return <span key={i} style={{ fontFamily: 'Dev', fontSize: w.hi ? 108 : 94, lineHeight: 1.3, color: on ? (w.hi ? YEL : '#fff') : 'rgba(255,255,255,.35)',
        WebkitTextStroke: '10px #000', paintOrder: 'stroke fill', textShadow: '0 8px 24px rgba(0,0,0,.65)', display: 'inline-block', transform: `scale(${on ? 0.85 + 0.15 * pop : 0.92})` }}>{w.w}</span>;
    })}</div>;
};

const EndCard: React.FC<{ t: number }> = ({ t }) => {
  const { fps } = useVideoConfig();
  const k = spring({ frame: f(t), fps, config: { damping: 12 } });
  const k2 = spring({ frame: f(t - 1.2), fps, config: { damping: 10 } });
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 40 }}>
    <Img src={staticFile('logo.png')} style={{ width: 400, height: 400, borderRadius: '50%', border: '10px solid #fff', transform: `scale(${k}) rotate(${(1 - k) * -40}deg)`, boxShadow: '0 30px 80px rgba(0,0,0,.5)' }} />
    <div style={{ transform: `scale(${k2})`, background: CORAL, color: '#fff', fontFamily: 'Dev', fontSize: 72, padding: '20px 80px', borderRadius: 80, boxShadow: '0 20px 60px rgba(255,106,64,.6)' }}>फॉलो करो</div>
  </AbsoluteFill>;
};

export const Video: React.FC<EpProps> = (p) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const si = p.shots.findIndex(s => t >= s.a && t < s.b);
  const s = p.shots[si < 0 ? p.shots.length - 1 : si];
  const flash = p.shots.slice(1).reduce((m, x) => { const d = t - x.a; return d > -0.05 && d < 0.18 ? Math.max(m, 1 - Math.abs(d) / 0.18) : m; }, 0);
  const coverK = interpolate(t, [p.coverHold - 0.25, p.coverHold], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return <AbsoluteFill style={{ background: '#000' }}>
    <style>{fontCss}</style>
    <ShotView s={s} t={t} />
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(0,0,0,.55) 100%)' }} />
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(0,0,0,.45) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 58%, rgba(0,0,0,.6) 100%)' }} />
    {s.end && <EndCard t={t - s.a} />}
    <div style={{ position: 'absolute', top: 0, left: 0, height: 10, width: `${(t / p.dur) * 100}%`, background: YEL, boxShadow: `0 0 20px ${YEL}` }} />
    <div style={{ position: 'absolute', top: 70, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 14, background: 'rgba(0,0,0,.35)', backdropFilter: 'blur(14px)', border: '1.5px solid rgba(255,255,255,.35)',
        color: '#fff', fontFamily: 'Dev', fontSize: 40, padding: '10px 30px', borderRadius: 40 }}>
        <span style={{ width: 46, height: 46, borderRadius: 23, background: YEL, color: '#111', fontFamily: 'Pop', fontSize: 32, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>?</span>कभी सोचा</div></div>
    {t >= p.coverHold && <Captions t={t} caps={p.captions} />}
    <AbsoluteFill style={{ background: '#fff', opacity: flash * 0.75, mixBlendMode: 'screen' }} />
    {coverK > 0 && <AbsoluteFill style={{ opacity: coverK }}><CoverCard q={p.cover.q} img={p.cover.img} k={interpolate(t, [0, 0.3], [1.12, 1], { extrapolateRight: 'clamp' })} /></AbsoluteFill>}
    <AbsoluteFill style={{ background: '#000', opacity: interpolate(t, [p.dur - 0.5, p.dur], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) }} />
    <Audio src={staticFile('mix.wav')} />
  </AbsoluteFill>;
};
