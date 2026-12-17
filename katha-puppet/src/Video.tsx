import React from "react";
import {AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing, continueRender, delayRender} from "remotion";
import {Desk, INK, GOLD} from "./puppets";
import {Puppet, castFor, Item} from "./chars";
import {act} from "./actions";

type Word = {w: string; t: number; e: number};
type Actor = {who: string; pos?: string; action?: string; item?: Item; scale?: number};
type Seg = {start: number; end: number; words: Word[]; en: string; bg: string; cast?: Actor[]; prop?: string; img?: string};
export type Props = {hero?: string; heroItem?: Item; coverBg?: string; title: string; subtitle: string; cta: string; cta_line: string; segments: Seg[]; ctaStart: number; duration: number; part?: number; series_name?: string; theme?: string; cover?: {bg?: string; cast?: Actor[]}};

const fontsReady = (() => {
  if (typeof document === "undefined") return null;
  const h = delayRender("fonts");
  const fs = [
    new FontFace("KSerif", `url(${staticFile("fonts/NotoSerifDevanagari-Bold.ttf")})`),
    new FontFace("Cinzel", `url(${staticFile("fonts/Cinzel.ttf")})`),
  ];
  Promise.all(fs.map((f) => f.load().then((x) => document.fonts.add(x)))).then(() => continueRender(h));
  return h;
})();

const W = 1080, H = 1920;
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = (x: number) => Easing.inOut(Easing.cubic)(clamp(x));

// ---------------------------------------------------------------- backgrounds (flat layered, glowing)
const PALETTES: Record<string, {top: string; bot: string; glow: string; shape: string}> = {
  palace: {top: "#140c06", bot: "#3a220d", glow: "#ffb54a", shape: "#5a3614"},
  forest: {top: "#06120d", bot: "#123426", glow: "#5fe0a0", shape: "#1f5a40"},
  divine: {top: "#0d0818", bot: "#2b1546", glow: "#f6c75a", shape: "#4a2a6e"},
  cta: {top: "#120a04", bot: "#3b1d08", glow: "#ffcf5a", shape: "#6b3a12"},
  night: {top: "#03060f", bot: "#0f1a33", glow: "#7fb0ff", shape: "#1d2d52"},
  sky: {top: "#0a1430", bot: "#2a4a7a", glow: "#ffe08a", shape: "#3a5a8a"},
  mountain: {top: "#0a0f14", bot: "#22303a", glow: "#a8d8ff", shape: "#34485a"},
  river: {top: "#04101a", bot: "#0f3346", glow: "#6fd6e8", shape: "#1a4a5e"},
  battle: {top: "#140404", bot: "#3a0e0a", glow: "#ff6a3a", shape: "#5a1a12"},
  fire: {top: "#140404", bot: "#3a140a", glow: "#ff8a3a", shape: "#5a2412"},
  sea: {top: "#04101a", bot: "#0f3346", glow: "#6fd6e8", shape: "#1a4a5e"},
  dawn: {top: "#1a0d14", bot: "#5a2a2a", glow: "#ffb070", shape: "#6a3a3a"},
};

const Particles: React.FC<{f: number; color: string; n?: number}> = ({f, color, n = 46}) => (
  <svg width={W} height={H} style={{position: "absolute"}}>
    {Array.from({length: n}, (_, i) => {
      const sx = (i * 977) % W, speed = 0.4 + ((i * 37) % 10) / 10;
      const y = (H - ((f * speed * 1.6 + i * 211) % (H + 100))) ;
      const x = sx + Math.sin((f + i * 40) / 50) * 22;
      const r = 2 + (i % 4);
      const o = 0.35 + 0.45 * Math.abs(Math.sin((f + i * 13) / 30));
      return <circle key={i} cx={x} cy={y} r={r} fill={color} opacity={o} />;
    })}
  </svg>
);

const S2 = (f: number, i: number) => Math.sin(f / 20 + i) * 10;

const Backdrop: React.FC<{kind: string; f: number}> = ({kind, f}) => {
  const p = PALETTES[kind] || PALETTES.forest;
  return (
    <AbsoluteFill style={{background: `linear-gradient(${p.top}, ${p.bot})`}}>
      <svg width={W} height={H} style={{position: "absolute"}}>
        <defs>
          <radialGradient id={`g${kind}`} cx="50%" cy="58%" r="45%">
            <stop offset="0%" stopColor={p.glow} stopOpacity={0.55} />
            <stop offset="100%" stopColor={p.glow} stopOpacity={0} />
          </radialGradient>
        </defs>
        {/* hanging vines / temple fringe at the top */}
        {Array.from({length: 13}, (_, i) => {
          const x = i * 90 + 10, len = 380 + ((i * 131) % 260);
          return <path key={i} d={`M ${x} -10 L ${x + 30} ${len} L ${x + 60} -10`} fill="none" stroke={p.glow} strokeOpacity={0.22} strokeWidth={2} />;
        })}
        <rect x={0} y={0} width={W} height={H} fill={`url(#g${kind})`} />
        {kind === "forest" && Array.from({length: 9}, (_, i) => {
          const x = i * 135 - 20, h = 520 + ((i * 97) % 220), sway = Math.sin((f + i * 30) / 70) * 6;
          return <path key={i} d={`M ${x} 1500 L ${x + 70 + sway} ${1500 - h} L ${x + 140} 1500 Z`} fill={p.shape} opacity={0.75} />;
        })}
        {(kind === "mountain" || kind === "sky") && [[-100, 620], [260, 820], [620, 700], [900, 860]].map(([x, h], i) => (
          <path key={i} d={`M ${x} 1500 L ${x + 260} ${1500 - h} L ${x + 520} 1500 Z`} fill={p.shape} opacity={0.8} />))}
        {(kind === "night" || kind === "sky") && <circle cx={820} cy={420} r={70} fill="#fff6d8" opacity={0.85} />}
        {(kind === "river" || kind === "sea") && Array.from({length: 6}, (_, i) => <path key={i} d={`M 0 ${1530 + i * 40} q 270 ${-20 + S2(f, i)} 540 0 t 540 0`} fill="none" stroke={p.glow} strokeOpacity={0.35} strokeWidth={4} />)}
        {(kind === "battle" || kind === "fire") && Array.from({length: 7}, (_, i) => {
          const x = i * 170, h = 180 + 60 * Math.sin(f / 4 + i);
          return <path key={i} d={`M ${x} 1500 C ${x + 30} ${1500 - h} ${x + 60} ${1500 - h * 0.6} ${x + 80} ${1500 - h * 1.2} C ${x + 100} ${1500 - h * 0.5} ${x + 140} ${1500 - h * 0.7} ${x + 160} 1500 Z`} fill={p.glow} opacity={0.35} />;
        })}
        {kind === "palace" && Array.from({length: 5}, (_, i) => {
          const x = i * 230 - 40;
          return <path key={i} d={`M ${x} 1500 L ${x} 900 Q ${x + 100} 760 ${x + 200} 900 L ${x + 200} 1500`} fill="none" stroke={p.shape} strokeWidth={26} opacity={0.8} />;
        })}
        {(kind === "divine" || kind === "cta") && Array.from({length: 18}, (_, i) => {
          const a = (i / 18) * Math.PI * 2 + f / 400;
          return <path key={i} d={`M 540 1060 L ${540 + Math.cos(a) * 1400} ${1060 + Math.sin(a) * 1400} L ${540 + Math.cos(a + 0.08) * 1400} ${1060 + Math.sin(a + 0.08) * 1400} Z`} fill={p.glow} opacity={0.07} />;
        })}
        {/* ground */}
        <path d={`M 0 1500 Q 540 1460 1080 1500 L 1080 1920 L 0 1920 Z`} fill="#000" opacity={0.45} />
        <ellipse cx={540} cy={1505} rx={460} ry={40} fill={p.glow} opacity={0.12} />
        {/* diya flames on the sides */}
        {[110, 970].map((x, i) => {
          const fl = 1 + 0.12 * Math.sin(f / 3 + i * 2);
          return (
            <g key={x} transform={`translate(${x} 1440)`}>
              <ellipse cx={0} cy={40} rx={46} ry={14} fill="#7a3a12" stroke={INK} strokeWidth={3} />
              <path d={`M 0 ${-60 * fl} C 22 -20 18 25 0 30 C -18 25 -22 -20 0 ${-60 * fl} Z`} fill="#ffcf5a" opacity={0.95} />
              <path d={`M 0 ${-30 * fl} C 9 -6 8 18 0 22 C -8 18 -9 -6 0 ${-30 * fl} Z`} fill="#fff6d8" />
              <circle cx={0} cy={0} r={90} fill="#ffb54a" opacity={0.12} />
            </g>
          );
        })}
      </svg>
      <Particles f={f} color={p.glow} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- captions: 2-3 words at a time, cinema serif
const Caption: React.FC<{segs: Seg[]; t: number; f: number; fps: number}> = ({segs, t}) => {
  const words = segs.flatMap((s) => s.words);
  const groups: Word[][] = [];
  let cur: Word[] = [];
  words.forEach((w, i) => {
    cur.push(w);
    const end = /[,।!?]$/.test(w.w) || cur.length >= 3 || i === words.length - 1;
    if (end) { groups.push(cur); cur = []; }
  });
  // hook: the whole first line is on screen from frame 0 (no black, no waiting for the voice) so the scroller reads it at once
  const hook = segs.length > 1 && t < segs[1].start - 0.05;
  const g = hook ? segs[0].words : groups.find((gr, i) => t >= gr[0].t - 0.05 && t < (groups[i + 1] ? groups[i + 1][0].t - 0.05 : gr[gr.length - 1].e + 0.6));
  if (!g || !g.length) return null;
  const k = hook ? 1 : clamp((t - g[0].t + 0.05) / 0.25);
  const text = g.map((w) => w.w).join(" ");
  return (
    <div style={{position: "absolute", top: hook ? 280 : 300, left: 60, width: W - 120, textAlign: "center", lineHeight: 1.25, opacity: k, transform: `translateY(${(1 - k) * 18}px)`}}>
      <span style={{fontFamily: "KSerif", fontSize: hook ? 84 : 92, color: "#fff4dc", letterSpacing: 1,
        textShadow: `0 0 18px rgba(0,0,0,.9), 0 0 40px rgba(255,200,110,.35), 0 4px 0 ${INK}`}}>{text}</span>
    </div>
  );
};

// ---------------------------------------------------------------- generic cast staging
const SLOTS: Record<number, number[]> = {1: [540], 2: [320, 770], 3: [230, 540, 850]};
const POS: Record<string, number> = {left: 300, center: 540, right: 780, "far-left": 200, "far-right": 880};
type Placed = {node: React.ReactNode; flash: number; desk?: {x: number; y: number}};

function stageXs(seg: Seg): number[] {
  const cast = (seg.cast && seg.cast.length ? seg.cast : [{who: "rishi"}]).slice(0, 3) as Actor[];
  return cast.map((a, k) => (a.pos && POS[a.pos] !== undefined ? POS[a.pos] : SLOTS[cast.length][k]));
}

const WEAPONS = new Set<string>(["mace", "sword", "trident", "bow", "chakra", "staff", "axe", "vajra"]);

function stage(seg: Seg, f: number, tl: number, dur: number): Placed[] {
  const cast = (seg.cast && seg.cast.length ? seg.cast : [{who: "rishi", action: "talk"}]).slice(0, 3);
  const xs = SLOTS[cast.length];
  return cast.map((a, k) => {
    const c = castFor(a.who);
    const x0 = a.pos && POS[a.pos] !== undefined ? POS[a.pos] : xs[k];
    const side = x0 >= 540 ? 1 : -1;
    // a raised/fighting arm uses the character's own weapon even if it normally sits in the left hand (Hanuman's mace)
    const armed = a.action === "raise_weapon" || a.action === "fight";
    const fromLeft = armed && !a.item && !(c.itemR && WEAPONS.has(c.itemR)) && c.itemL && WEAPONS.has(c.itemL) ? c.itemL : undefined;
    const o = act(a.action || "idle", f + k * 17, tl, dur, side, a.item || fromLeft);
    if (fromLeft) o.pose = {...o.pose, itemL: "none"};
    let s = (a.scale || 1) * (cast.length === 1 ? 0.86 : cast.length === 2 ? 0.72 : 0.6) * (c.child ? 0.78 : 1);
    if (c.kind === "bird") s *= 0.8;
    const y = 1150 + (1 - s / 0.86) * 260 + o.dy;
    const writes = a.action === "write" || a.action === "break_tusk";
    const x = writes ? x0 - 90 : x0 + o.dx;
    return {
      flash: o.flash || 0,
      desk: writes ? {x: x + 230 * s / 0.86, y: y + 40} : undefined,
      node: <g key={k} transform={`translate(${x} ${y}) rotate(${o.tilt}) scale(${s})`}><Puppet c={c} p={o.pose} /></g>,
    };
  });
}

// ---------------------------------------------------------------- composition
// painted backdrop (optional): slow cinematic push-in/pan + vignette so the puppets read clearly on top
const Painted: React.FC<{src: string; tl: number; dur: number; k: number}> = ({src, tl, dur, k}) => {
  const p = clamp(tl / Math.max(1, dur));
  const z = 1.06 + 0.10 * p, dx = (k % 2 ? 1 : -1) * 28 * (p - 0.5);
  return (
    <AbsoluteFill>
      <Img src={staticFile(src)} style={{width: W, height: H, objectFit: "cover", transform: `translateX(${dx}px) scale(${z})`}} />
      <AbsoluteFill style={{background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(0,0,0,.55) 100%), linear-gradient(rgba(0,0,0,.35), rgba(0,0,0,0) 30%, rgba(0,0,0,0) 60%, rgba(0,0,0,.45))"}} />
    </AbsoluteFill>
  );
};

const PartBadge: React.FC<{n: number; big?: boolean}> = ({n, big}) => (
  <div style={{display: "inline-block", fontFamily: "KSerif", fontSize: big ? 92 : 46, color: "#2a1405", background: "linear-gradient(#ffe7a3,#f2b84b)",
    padding: big ? "6px 46px 2px" : "2px 22px 0", borderRadius: 60, border: `${big ? 6 : 4}px solid ${INK}`, boxShadow: "0 6px 0 rgba(0,0,0,.45), 0 0 30px rgba(255,200,90,.6)"}}>भाग {n}</div>
);

export const Katha: React.FC<Props> = (p) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const segs = p.segments;
  let i = segs.findIndex((s, k) => t < (segs[k + 1] ? segs[k + 1].start : p.ctaStart));   // t before the first word -> segment 0 (never a black frame)
  const CTA = segs.length;
  if (t >= p.ctaStart || i < 0) i = CTA;
  const segStart = i === CTA ? p.ctaStart : segs[Math.max(0, i)].start;
  const segEnd = i === CTA ? p.duration : (segs[i + 1] ? segs[i + 1].start : p.ctaStart);
  const tl = t - segStart, dur = segEnd - segStart;
  const kind = i === CTA ? "cta" : (segs[i].bg || "forest");
  const heroSeg: Seg = {start: 0, end: 0, words: [], en: "", bg: "cta", cast: [{who: p.hero || "ganesha", action: "bless"}]};
  const placed = stage(i === CTA ? heroSeg : segs[i], f, tl, dur);
  const flash = Math.max(0, ...placed.map((q) => q.flash));
  const fadeIn = i === 0 ? 1 : clamp(tl / 0.35), fadeOut = clamp((segEnd - t) / 0.3);
  const vis = Math.min(fadeIn, i === CTA ? 1 : fadeOut);
  // a new framing roughly every 3 s (YouTube Shorts retention: visual change every ~3 s): wide -> close on a character -> medium
  const xsOn = (i === CTA ? [540] : stageXs(segs[i]));
  const shotLen = 3.0, sh = Math.floor(tl / shotLen), into = tl - sh * shotLen;
  const shot = (k: number) => {
    if (k % 3 === 0) return {z: 1.0, x: 540, y: 1050};
    const fx = xsOn[(k >> 1) % xsOn.length];
    return k % 3 === 1 ? {z: 1.32, x: fx, y: 880} : {z: 1.14, x: fx, y: 980};
  };
  const a0 = shot(Math.max(0, sh - 1)), a1 = shot(sh), m = sh === 0 ? 1 : ease(into / 0.35);
  const cam = {z: a0.z + (a1.z - a0.z) * m, x: a0.x + (a1.x - a0.x) * m, y: a0.y + (a1.y - a0.y) * m};
  const push = cam.z * (1 + 0.03 * ease(into / shotLen));
  const glow = PALETTES[kind].glow;

  return (
    <AbsoluteFill style={{background: "#000"}}>
      <AbsoluteFill style={{opacity: vis, transformOrigin: `${cam.x}px ${cam.y}px`, transform: `scale(${push})`}}>
        {i !== CTA && segs[i].img ? <Painted src={segs[i].img as string} tl={tl} dur={dur} k={i} /> : <Backdrop kind={kind} f={f} />}
        <svg width={W} height={H} style={{position: "absolute", filter: `drop-shadow(0 0 22px ${glow}) drop-shadow(0 0 6px ${glow})`}}>
          {placed.map((q) => q.node)}
          {placed.filter((q) => q.desk).map((q, k) => <g key={"d" + k} transform={`translate(${q.desk!.x} ${q.desk!.y})`}><Desk lines={1 + tl * 0.5} glow={1} /></g>)}
        </svg>
        {flash ? <AbsoluteFill style={{background: `radial-gradient(circle at 55% 52%, rgba(255,240,200,${flash}), rgba(255,200,120,${flash * 0.3}) 40%, transparent 70%)`}} /> : null}
      </AbsoluteFill>
      {/* brand + title strip */}
      <div style={{position: "absolute", top: 120, width: W, textAlign: "center", fontFamily: "KSerif", fontSize: 40, color: GOLD, opacity: 0.85, textShadow: "0 2px 8px #000"}}>{p.theme && i !== CTA ? `॥ कथा कोश · ${p.theme} ॥` : "॥ कथा कोश ॥"}</div>
      {p.part && i !== CTA ? <div style={{position: "absolute", top: 180, width: W, textAlign: "center"}}><PartBadge n={p.part} /></div> : null}
      {i !== CTA && <Caption segs={segs} t={t} f={f} fps={fps} />}
      {i === CTA && (
        <div style={{position: "absolute", top: 230, width: W, textAlign: "center", opacity: clamp(tl / 0.5)}}>
          <div style={{fontFamily: "KSerif", fontSize: 150, color: GOLD, textShadow: `0 0 30px rgba(255,190,80,.7), 0 6px 0 ${INK}`}}>{p.cta}</div>
          <div style={{fontFamily: "KSerif", fontSize: 50, color: "#fff4dc", marginTop: 10, textShadow: "0 2px 10px #000"}}>{p.cta_line}</div>
        </div>
      )}
      <Audio src={staticFile("mix.wav")} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- cover / thumbnail (first frame look, big readable title)
export const Cover: React.FC<Props> = (p) => {
  // thumbnail = the story's key moment (who + what they do), not a lone waving hero
  const sc = p.cover && p.cover.cast && p.cover.cast.length ? p.cover : {bg: p.coverBg || "divine", cast: [{who: p.hero || "ganesha", action: "bless", item: p.heroItem}] as Actor[]};
  // frozen moment: ignore stage positions (keeps everyone in frame) and entrance moves
  const cast = (sc.cast || []).slice(0, 3).map((a) => ({...a, pos: undefined, action: a.action === "walk_in" ? "talk" : a.action}));
  const seg: Seg = {start: 0, end: 0, words: [], en: "", bg: sc.bg || "divine", cast};
  const placed = stage(seg, 40, 1.0, 2.0);
  const kind = PALETTES[sc.bg || ""] ? (sc.bg as string) : "divine";
  const glow = PALETTES[kind].glow;
  return (
    <AbsoluteFill>
      <Backdrop kind={kind} f={40} />
      <svg width={W} height={H} style={{position: "absolute", filter: `drop-shadow(0 0 26px ${glow}) drop-shadow(0 0 6px ${glow})`}}>
        <g transform={`translate(540 1330) scale(${cast.length > 1 ? 1.12 : 1.05}) translate(-540 -1250)`}>
          {placed.map((q) => q.node)}
          {placed.filter((q) => q.desk).map((q, k) => <g key={"d" + k} transform={`translate(${q.desk!.x} ${q.desk!.y})`}><Desk lines={3} glow={1} /></g>)}
        </g>
      </svg>
      <div style={{position: "absolute", top: 300, width: W, textAlign: "center"}}>
        <div style={{fontFamily: "KSerif", fontSize: 40, color: GOLD, opacity: 0.9}}>{p.theme ? `॥ कथा कोश · ${p.theme} ॥` : "॥ कथा कोश ॥"}</div>
        {p.part ? <div style={{margin: "26px 0 6px"}}><PartBadge n={p.part} big /></div> : null}
        <div style={{fontFamily: "KSerif", fontSize: 132, lineHeight: 1.15, color: "#ffe19a", padding: "0 50px",
          textShadow: `0 0 28px rgba(255,190,80,.6), 0 7px 0 ${INK}, 0 0 4px ${INK}`}}>{p.part && p.series_name ? p.series_name : p.title}</div>
        <div style={{fontFamily: "Cinzel", fontSize: 54, color: "#fff4dc", marginTop: 14, letterSpacing: 3, textShadow: "0 3px 10px #000"}}>{p.subtitle}</div>
      </div>
    </AbsoluteFill>
  );
};
