// Character library for the cut-out puppet style. Every character is a configuration of the same
// jointed humanoid (or a special build: Ganesha, Hanuman, Ravana, bird, serpent). Deities are drawn in
// code from fixed specs, so they look the same and correct in every video.
import React from "react";
import {INK, GOLD, Dots, Lotus, Modak, Ganesha, GPose, Palm, Quill, TuskPen} from "./puppets";

const SW = 4;
const along = (x0: number, y0: number, x1: number, y1: number, n: number): [number, number][] =>
  Array.from({length: n}, (_, i) => [x0 + ((x1 - x0) * (i + 0.5)) / n, y0 + ((y1 - y0) * (i + 0.5)) / n]);

// ------------------------------------------------------------------ held items
export type Item = "none" | "staff" | "bow" | "arrow" | "flute" | "mace" | "trident" | "chakra" | "lotus" | "sword" | "damaru" | "kamandal"
  | "palm" | "quill" | "tusk" | "modak" | "veena" | "conch" | "lamp" | "mountain" | "mala" | "scroll";

export const Held: React.FC<{item: Item}> = ({item}) => {
  switch (item) {
    case "bow": return (<g transform="translate(0 10)">
      <path d="M 0 -170 C 70 -110 70 110 0 170" fill="none" stroke="#8a4b25" strokeWidth={12} strokeLinecap="round" />
      <path d="M 0 -170 C 70 -110 70 110 0 170" fill="none" stroke={INK} strokeWidth={3} />
      <line x1={0} y1={-170} x2={0} y2={170} stroke="#f4e3c0" strokeWidth={2.5} /></g>);
    case "arrow": return (<g transform="translate(0 10) rotate(-90)"><line x1={-20} y1={0} x2={200} y2={0} stroke="#8a4b25" strokeWidth={7} />
      <path d="M 200 -12 L 230 0 L 200 12 Z" fill="#cfd3d6" stroke={INK} strokeWidth={3} /><path d="M -20 0 l -22 -14 M -20 0 l -22 14" stroke="#c23b30" strokeWidth={6} /></g>);
    case "flute": return (<g transform="translate(0 8) rotate(-70)"><rect x={-20} y={-8} width={230} height={16} rx={8} fill="#c9893a" stroke={INK} strokeWidth={3} />
      <Dots pts={along(40, 0, 190, 0, 5)} r={3.5} c={INK} /><rect x={150} y={-10} width={10} height={20} fill={GOLD} /></g>);
    case "staff": return (<g transform="translate(0 14)"><rect x={-8} y={-230} width={16} height={290} rx={7} fill="#8a5a2b" stroke={INK} strokeWidth={3} /></g>);
    case "mace": return (<g transform="translate(0 14)"><rect x={-7} y={-140} width={14} height={170} rx={5} fill="#b4874a" stroke={INK} strokeWidth={3} />
      <circle cx={0} cy={-175} r={46} fill={GOLD} stroke={INK} strokeWidth={4} /><path d="M -46 -175 h 92 M 0 -221 v 92" stroke="#b07a1e" strokeWidth={4} />
      <Dots pts={[[-22, -197], [22, -197], [-22, -153], [22, -153]]} r={4} c="#fff4cf" /><circle cx={0} cy={-224} r={8} fill={GOLD} stroke={INK} strokeWidth={3} /></g>);
    case "trident": return (<g transform="translate(0 14)"><rect x={-6} y={-200} width={12} height={260} rx={4} fill="#9aa1a6" stroke={INK} strokeWidth={3} />
      <path d="M -50 -260 C -50 -210 -30 -195 0 -195 C 30 -195 50 -210 50 -260 M 0 -200 L 0 -280" fill="none" stroke="#cfd3d6" strokeWidth={12} strokeLinecap="round" />
      <path d="M -50 -260 C -50 -210 -30 -195 0 -195 C 30 -195 50 -210 50 -260 M 0 -200 L 0 -280" fill="none" stroke={INK} strokeWidth={2.5} />
      <path d="M -14 -150 q 14 10 28 0 q -14 12 -28 0" fill="#8a4b25" /></g>);
    case "chakra": return (<g transform="translate(0 -60)"><circle r={48} fill={GOLD} stroke={INK} strokeWidth={4} /><circle r={18} fill="#fff4cf" stroke={INK} strokeWidth={3} />
      {Array.from({length: 12}, (_, i) => <path key={i} d="M 0 -48 L 8 -66 L -8 -66 Z" transform={`rotate(${i * 30})`} fill={GOLD} stroke={INK} strokeWidth={2} />)}</g>);
    case "lotus": return <Lotus s={0.9} />;
    case "sword": return (<g transform="translate(0 14)"><path d="M -8 -10 L -8 -200 L 0 -230 L 8 -200 L 8 -10 Z" fill="#d7dde0" stroke={INK} strokeWidth={3} />
      <rect x={-26} y={-12} width={52} height={12} rx={4} fill={GOLD} stroke={INK} strokeWidth={3} /><rect x={-6} y={0} width={12} height={34} fill="#6e3a1c" stroke={INK} strokeWidth={3} /></g>);
    case "damaru": return (<g transform="translate(0 -20)"><path d="M -34 -40 L 34 -40 L 0 0 Z M -34 40 L 34 40 L 0 0 Z" fill="#b4874a" stroke={INK} strokeWidth={3} />
      <rect x={-36} y={-46} width={72} height={10} rx={3} fill="#c23b30" stroke={INK} strokeWidth={2} /><rect x={-36} y={36} width={72} height={10} rx={3} fill="#c23b30" stroke={INK} strokeWidth={2} /></g>);
    case "kamandal": return (<g transform="translate(0 30)"><path d="M -32 0 C -40 50 40 50 32 0 C 30 -20 -30 -20 -32 0 Z" fill="#8a4b25" stroke={INK} strokeWidth={3} />
      <path d="M -20 -14 C -20 -50 20 -50 20 -14" fill="none" stroke={INK} strokeWidth={4} /><path d="M 32 6 l 30 -14" stroke="#8a4b25" strokeWidth={8} /></g>);
    case "palm": return <Palm />;
    case "quill": return <Quill />;
    case "tusk": return <TuskPen />;
    case "modak": return <Modak />;
    case "veena": return (<g transform="translate(0 0) rotate(-35)"><rect x={-8} y={-200} width={16} height={260} rx={6} fill="#8a4b25" stroke={INK} strokeWidth={3} />
      <circle cx={0} cy={70} r={40} fill="#c9893a" stroke={INK} strokeWidth={3} /><circle cx={0} cy={-200} r={26} fill="#c9893a" stroke={INK} strokeWidth={3} /></g>);
    case "conch": return (<g transform="translate(0 -10)"><path d="M -30 10 C -40 -30 0 -60 30 -40 C 50 -20 30 20 0 26 C -14 28 -26 22 -30 10 Z" fill="#fbf3dc" stroke={INK} strokeWidth={3} />
      <path d="M -10 -20 q 20 -10 30 6" fill="none" stroke={INK} strokeWidth={2} /></g>);
    case "lamp": return (<g transform="translate(0 -6)"><ellipse cx={0} cy={0} rx={34} ry={12} fill="#b07a1e" stroke={INK} strokeWidth={3} />
      <path d="M 0 -50 C 14 -24 12 -6 0 -4 C -12 -6 -14 -24 0 -50 Z" fill="#ffcf5a" /></g>);
    case "mountain": return (<g transform="translate(0 20) rotate(180)"><path d="M -260 0 L -150 -170 L -90 -120 L 0 -260 L 110 -130 L 170 -190 L 270 0 Z" fill="#3f6b45" stroke={INK} strokeWidth={4} />
      <path d="M -150 -170 L -120 -120 L -90 -120 Z M 0 -260 L 30 -200 L -26 -200 Z" fill="#e9efe6" /><ellipse cx={0} cy={4} rx={270} ry={18} fill="#5b4632" stroke={INK} strokeWidth={3} />
      <circle cx={-80} cy={-60} r={22} fill="#2e5534" /><circle cx={60} cy={-80} r={26} fill="#2e5534" /><circle cx={150} cy={-40} r={20} fill="#2e5534" /></g>);
    case "mala": return (<g transform="translate(0 20)">{Array.from({length: 12}, (_, i) => { const a = (i / 12) * Math.PI * 2; return <circle key={i} cx={Math.cos(a) * 28} cy={Math.sin(a) * 34} r={6} fill="#6b3a24" />; })}</g>);
    case "scroll": return (<g transform="translate(0 0)"><rect x={-60} y={-20} width={120} height={40} rx={8} fill="#f1d79a" stroke={INK} strokeWidth={3} />
      <line x1={-40} y1={-6} x2={40} y2={-6} stroke="#8a4b25" strokeWidth={2} /><line x1={-40} y1={6} x2={30} y2={6} stroke="#8a4b25" strokeWidth={2} /></g>);
    default: return null;
  }
};

const UPRIGHT = new Set<string>(["trident", "staff", "mace", "bow", "lotus", "kamandal", "conch"]);

// ------------------------------------------------------------------ arm (seamless elbow)
const Limb: React.FC<{a1: number; a2: number; skin: string; sleeve?: string; len1?: number; len2?: number; w?: number; item?: Item; band?: boolean}> =
  ({a1, a2, skin, sleeve, len1 = 125, len2 = 115, w = 38, item = "none", band = true}) => (
  <g transform={`rotate(${a1})`}>
    <rect x={-w / 2} y={-10} width={w} height={len1 + 18} rx={w / 2} fill={sleeve || skin} stroke={INK} strokeWidth={SW} />
    {band ? <rect x={-w / 2 + 1} y={22} width={w - 2} height={11} rx={4} fill={GOLD} stroke={INK} strokeWidth={2.5} /> : null}
    <g transform={`translate(0 ${len1}) rotate(${a2})`}>
      <circle r={w / 2 - 1} fill={sleeve || skin} />
      <rect x={-w / 2 + 3} y={-6} width={w - 6} height={len2 + 10} rx={(w - 6) / 2} fill={skin} stroke={INK} strokeWidth={SW} />
      <circle r={w / 2 - 3.5} fill={skin} />
      {band ? <rect x={-w / 2 + 3} y={len2 - 24} width={w - 6} height={10} rx={4} fill={GOLD} stroke={INK} strokeWidth={2.5} /> : null}
      <g transform={`translate(0 ${len2 + 6})`}>
        {item === "palm" ? null : <ellipse cx={0} cy={12} rx={w / 2 + 3} ry={w / 2 + 1} fill={skin} stroke={INK} strokeWidth={SW} />}
        {/* long weapons (trident, staff, mace, bow...) stay upright in the hand whatever the arm does, so they never point into a body */}
        {UPRIGHT.has(item) ? <g transform={`rotate(${-(a1 + a2)})`}><Held item={item} /></g> : <Held item={item} />}
      </g>
    </g>
  </g>
);

// ------------------------------------------------------------------ spec + pose
export type Spec = {
  kind?: "human" | "ganesha" | "bird" | "serpent";
  skin: string; hair?: string; hairLong?: boolean;
  crown?: "mukut" | "peacock" | "jata" | "bun" | "none" | "horns" | "veil" | "turban" | "monkey" | "small";
  top?: string; bottom: string; sash?: string; female?: boolean; beard?: string; moustache?: boolean;
  tilak?: "u" | "tri" | "dot" | "none"; heads?: number; tail?: string; monkey?: boolean; snakeNeck?: boolean; moon?: boolean;
  armor?: boolean; child?: boolean; fangs?: boolean; eyes?: "kind" | "angry";
  itemR?: Item; itemL?: Item; wings?: string; aura?: string;
};

export type Pose = {
  head: number; breath: number; armL: [number, number]; armR: [number, number]; legL: number; legR: number;
  itemL?: Item; itemR?: Item; mouth?: "smile" | "sad" | "angry" | "open"; eyesClosed?: boolean; kneel?: number;
  // ganesha-only extras
  tusk?: "two" | "broken"; trunk?: number;
};

const HeadH: React.FC<{c: Spec; p: Pose; dx?: number; scale?: number; dim?: boolean}> = ({c, p, dx = 0, scale = 1, dim}) => {
  const hair = c.hair || "#1b130e";
  const angry = c.eyes === "angry" || p.mouth === "angry";
  return (
    <g transform={`translate(${dx} 0) scale(${scale})`} opacity={dim ? 0.92 : 1}>
      {c.hairLong && [-1, 1].map((sd) => <path key={sd} transform={`scale(${sd} 1)`} d="M 56 -60 C 92 -20 100 80 96 170 C 92 200 70 206 66 180 C 70 110 66 30 50 -10 Z" fill={hair} stroke={INK} strokeWidth={3.5} />)}
      {/* ears */}
      {c.monkey
        ? <><circle cx={-74} cy={-6} r={26} fill={c.skin} stroke={INK} strokeWidth={SW} /><circle cx={74} cy={-6} r={26} fill={c.skin} stroke={INK} strokeWidth={SW} /></>
        : <><ellipse cx={-66} cy={-4} rx={14} ry={22} fill={c.skin} stroke={INK} strokeWidth={SW} /><ellipse cx={66} cy={-4} rx={14} ry={22} fill={c.skin} stroke={INK} strokeWidth={SW} />
            <circle cx={-68} cy={24} r={9} fill={GOLD} stroke={INK} strokeWidth={2.5} /><circle cx={68} cy={24} r={9} fill={GOLD} stroke={INK} strokeWidth={2.5} /></>}
      {/* face */}
      <path d="M -64 -30 C -70 -90 -40 -112 0 -112 C 40 -112 70 -90 64 -30 C 62 30 40 70 0 74 C -40 70 -62 30 -64 -30 Z" fill={c.skin} stroke={INK} strokeWidth={SW} />
      {c.monkey && <path d="M -44 10 C -50 60 -20 80 0 80 C 20 80 50 60 44 10 C 30 0 -30 0 -44 10 Z" fill="#f3c9a0" stroke={INK} strokeWidth={3} />}
      {/* hair line */}
      {!c.monkey && c.crown !== "veil" && <path d="M -66 -40 C -60 -100 -30 -116 0 -116 C 30 -116 60 -100 66 -40 C 50 -70 30 -82 0 -82 C -30 -82 -50 -70 -66 -40 Z" fill={hair} stroke={INK} strokeWidth={3} />}
      {/* eyes */}
      {p.eyesClosed
        ? <path d="M -40 -20 q 13 8 26 0 M 14 -20 q 13 8 26 0" fill="none" stroke={INK} strokeWidth={4} strokeLinecap="round" />
        : <g>
            <path d="M -42 -20 q 14 -12 28 0 q -14 9 -28 0 Z" fill="#fffaf0" stroke={INK} strokeWidth={2.5} /><circle cx={-28} cy={-21} r={5.5} fill={INK} />
            <path d="M 42 -20 q -14 -12 -28 0 q 14 9 28 0 Z" fill="#fffaf0" stroke={INK} strokeWidth={2.5} /><circle cx={28} cy={-21} r={5.5} fill={INK} />
            {c.female && <path d="M -44 -22 l -8 -4 M 44 -22 l 8 -4" stroke={INK} strokeWidth={3} />}
          </g>}
      <path d={angry ? "M -46 -44 l 30 10 M 46 -44 l -30 10" : "M -46 -38 q 16 -10 32 -2 M 46 -38 q -16 -10 -32 -2"} fill="none" stroke={c.beard || hair} strokeWidth={4.5} strokeLinecap="round" />
      {/* nose + mouth */}
      {!c.monkey && <path d="M -3 -14 q -7 22 3 28" fill="none" stroke={INK} strokeWidth={3} />}
      {p.mouth === "sad" ? <path d="M -16 40 q 16 -10 32 0" fill="none" stroke={INK} strokeWidth={3.5} strokeLinecap="round" />
        : p.mouth === "angry" ? <path d="M -18 38 h 36" stroke={INK} strokeWidth={4} strokeLinecap="round" />
        : p.mouth === "open" ? <ellipse cx={0} cy={40} rx={11} ry={9} fill="#7a2a22" stroke={INK} strokeWidth={3} />
        : <path d="M -16 34 q 16 12 32 0" fill="none" stroke={INK} strokeWidth={3.5} strokeLinecap="round" />}
      {c.fangs && <path d="M -12 40 l 4 12 l 4 -11 M 12 40 l -4 12 l -4 -11" fill="#fff" stroke={INK} strokeWidth={2} />}
      {c.moustache && <path d="M -30 26 C -16 16 -4 20 0 24 C 4 20 16 16 30 26 C 18 34 6 30 0 28 C -6 30 -18 34 -30 26 Z" fill={c.beard || hair} stroke={INK} strokeWidth={2.5} />}
      {c.beard && <path d="M -58 20 C -60 90 -30 160 0 190 C 30 160 60 90 58 20 C 36 50 -36 50 -58 20 Z" fill={c.beard} stroke={INK} strokeWidth={SW} />}
      {/* tilak */}
      {c.tilak === "u" && <path d="M -10 -76 L 0 -46 L 10 -76" fill="none" stroke="#f7f1e4" strokeWidth={5} strokeLinecap="round" />}
      {c.tilak === "u" && <line x1={0} y1={-72} x2={0} y2={-52} stroke="#c23b30" strokeWidth={4} />}
      {c.tilak === "tri" && <path d="M -26 -70 h 52 M -28 -61 h 56 M -26 -52 h 52" stroke="#f7f1e4" strokeWidth={4.5} strokeLinecap="round" />}
      {(c.tilak === "tri" || c.tilak === "dot") && <circle cx={0} cy={-58} r={5.5} fill="#c23b30" />}
      {/* crowns */}
      {(c.crown === "mukut" || c.crown === "peacock") && <g>
        <path d="M -66 -78 L -58 -150 L -30 -168 L 0 -240 L 30 -168 L 58 -150 L 66 -78 Q 0 -100 -66 -78 Z" fill={GOLD} stroke={INK} strokeWidth={SW} />
        <path d="M -64 -88 Q 0 -110 64 -88" fill="none" stroke="#b07a1e" strokeWidth={9} />
        <Dots pts={along(-54, -95, 54, -95, 10)} r={3.5} c="#fff4cf" />
        <circle cx={0} cy={-140} r={12} fill="#c23b30" stroke={INK} strokeWidth={3} />
        <circle cx={-34} cy={-122} r={8} fill="#2f8f6a" stroke={INK} strokeWidth={3} /><circle cx={34} cy={-122} r={8} fill="#2f8f6a" stroke={INK} strokeWidth={3} />
        {c.crown === "peacock" && <g transform="translate(30 -190) rotate(25)">
          <path d="M 0 0 C -30 -60 -10 -120 0 -140 C 10 -120 30 -60 0 0 Z" fill="#2f8f6a" stroke={INK} strokeWidth={3} />
          <ellipse cx={0} cy={-100} rx={14} ry={20} fill="#1f5fa8" stroke={INK} strokeWidth={2} /><circle cx={0} cy={-100} r={7} fill="#e7b94c" /></g>}
      </g>}
      {c.crown === "small" && <g><path d="M -50 -92 L -40 -136 L -14 -122 L 0 -150 L 14 -122 L 40 -136 L 50 -92 Q 0 -110 -50 -92 Z" fill={GOLD} stroke={INK} strokeWidth={SW} />
        <circle cx={0} cy={-112} r={8} fill="#c23b30" stroke={INK} strokeWidth={2.5} /></g>}
      {c.crown === "jata" && <g>
        <path d="M -40 -100 C -50 -170 -20 -210 0 -214 C 20 -210 50 -170 40 -100 C 20 -112 -20 -112 -40 -100 Z" fill={hair} stroke={INK} strokeWidth={SW} />
        <path d="M -26 -150 q 26 -12 52 0 M -32 -126 q 32 -12 64 0" fill="none" stroke="#3a2a20" strokeWidth={3} />
        {c.moon && <path d="M 22 -196 a 22 22 0 1 0 22 26 a 16 16 0 1 1 -22 -26 Z" fill="#fff8dc" stroke={INK} strokeWidth={2.5} />}
        {c.moon && <path d="M -10 -210 C -30 -250 10 -270 -6 -300" fill="none" stroke="#7fd3ff" strokeWidth={5} strokeLinecap="round" />}
      </g>}
      {c.crown === "bun" && <path d="M -36 -104 C -44 -150 -16 -176 0 -178 C 16 -176 44 -150 36 -104 C 18 -114 -18 -114 -36 -104 Z" fill={hair} stroke={INK} strokeWidth={SW} />}
      {c.crown === "turban" && <path d="M -70 -60 C -80 -130 -30 -150 0 -150 C 30 -150 80 -130 70 -60 C 40 -80 -40 -80 -70 -60 Z" fill="#e8923a" stroke={INK} strokeWidth={SW} />}
      {c.crown === "horns" && <g><path d="M -50 -96 C -90 -130 -96 -170 -80 -200 C -70 -160 -50 -130 -30 -110 Z M 50 -96 C 90 -130 96 -170 80 -200 C 70 -160 50 -130 30 -110 Z" fill="#e9e2cf" stroke={INK} strokeWidth={SW} /></g>}
      {c.crown === "veil" && <path d="M -86 -20 C -96 -120 -40 -140 0 -140 C 40 -140 96 -120 86 -20 C 96 60 90 160 80 230 L 64 230 C 70 120 66 40 60 -20 C 50 -90 -50 -90 -60 -20 C -66 40 -70 120 -64 230 L -80 230 C -90 160 -96 60 -86 -20 Z" fill={c.top || "#c23b30"} stroke={INK} strokeWidth={SW} />}
      {c.crown === "veil" && <Dots pts={along(-60, -100, 60, -100, 8)} r={3.5} />}
      {c.female && c.crown !== "veil" && <circle cx={0} cy={-58} r={6} fill="#c23b30" />}
    </g>
  );
};

export const Human: React.FC<{c: Spec; p: Pose}> = ({c, p}) => {
  const top = c.top, bottom = c.bottom;
  const kneel = p.kneel || 0;
  const headY = c.child ? -230 : -268;
  return (
    <g>
      {c.wings && <g>{[-1, 1].map((sd) => <path key={sd} transform={`scale(${sd} 1)`} d="M 60 -230 C 260 -380 380 -260 420 -120 C 330 -170 260 -120 200 -60 C 160 -120 100 -150 60 -150 Z" fill={c.wings} stroke={INK} strokeWidth={SW} />)}</g>}
      {c.tail && <path d="M 60 120 C 220 150 260 40 230 -60 C 220 -100 250 -130 280 -110" fill="none" stroke={INK} strokeWidth={30} strokeLinecap="round" />}
      {c.tail && <path d="M 60 120 C 220 150 260 40 230 -60 C 220 -100 250 -130 280 -110" fill="none" stroke={c.tail} strokeWidth={22} strokeLinecap="round" />}
      {kneel > 0 && <g transform="translate(0 0)">
        <path d="M -210 170 C -220 120 -120 95 0 110 C 120 95 220 120 210 170 C 190 205 -190 205 -210 170 Z" fill={c.female ? bottom : (c.top || bottom)} stroke={INK} strokeWidth={SW} />
        <path d="M -200 168 C -100 150 100 150 200 168" fill="none" stroke={GOLD} strokeWidth={7} />
        <ellipse cx={-150} cy={175} rx={42} ry={20} fill={c.skin} stroke={INK} strokeWidth={SW} />
        <ellipse cx={150} cy={175} rx={42} ry={20} fill={c.skin} stroke={INK} strokeWidth={SW} />
      </g>}
      {/* legs */}
      {kneel === 0 && <g>
        {[-1, 1].map((sd) => (
          <g key={sd} transform={`rotate(${sd < 0 ? p.legL : p.legR} ${sd * 40} 0)`}>
            <rect x={sd * 40 - 30} y={150} width={60} height={c.female ? 210 : 220} rx={28} fill={c.skin} stroke={INK} strokeWidth={SW} />
            <path d={`M ${sd * 40 - 40} 365 q 40 -22 ${80} 0 l 0 20 l -80 0 Z`} fill={c.skin} stroke={INK} strokeWidth={SW} />
            <rect x={sd * 40 - 29} y={330} width={58} height={11} rx={4} fill={GOLD} stroke={INK} strokeWidth={2.5} />
          </g>
        ))}
      </g>}
      {/* lower garment */}
      {kneel === 0 && <g>{c.female
        ? <path d="M -120 -20 L 120 -20 L 175 370 Q 0 395 -175 370 Z" fill={bottom} stroke={INK} strokeWidth={SW} />
        : <path d={`M -110 -15 L 110 -15 L 130 ${200 + kneel * 60} Q 0 ${225 + kneel * 60} -130 ${200 + kneel * 60} Z`} fill={bottom} stroke={INK} strokeWidth={SW} />}
      {c.female
        ? <path d="M -175 370 Q 0 395 175 370" fill="none" stroke={GOLD} strokeWidth={12} />
        : <path d={`M -130 ${200 + kneel * 60} Q 0 ${225 + kneel * 60} 130 ${200 + kneel * 60}`} fill="none" stroke={GOLD} strokeWidth={9} />}
      <Dots pts={c.female ? along(-160, 360, 160, 360, 14) : along(-120, 190 + kneel * 60, 120, 190 + kneel * 60, 11)} r={3.5} c="#fff1c4" /></g>}
      {kneel > 0 && <path d="M -110 -15 L 110 -15 L 150 130 L -150 130 Z" fill={c.female ? bottom : (c.top || bottom)} stroke={INK} strokeWidth={SW} />}
      {/* torso */}
      <g transform={`translate(0 ${p.breath})`}>
        {c.female
          ? <path d="M -95 -240 C -115 -150 -110 -60 -100 -10 L 100 -10 C 110 -60 115 -150 95 -240 C 50 -262 -50 -262 -95 -240 Z" fill={top || c.skin} stroke={INK} strokeWidth={SW} />
          : <path d="M -110 -245 C -130 -150 -115 -60 -95 -10 L 95 -10 C 115 -60 130 -150 110 -245 C 55 -268 -55 -268 -110 -245 Z" fill={top || c.skin} stroke={INK} strokeWidth={SW} />}
        {c.armor && <g><path d="M -96 -200 Q 0 -150 96 -200 L 90 -40 Q 0 -10 -90 -40 Z" fill="#b07a1e" stroke={INK} strokeWidth={3} />
          <Dots pts={[...along(-70, -150, 70, -150, 6), ...along(-70, -100, 70, -100, 6)]} r={5} c="#fff1c4" /></g>}
        {!top && !c.armor && <path d="M -40 -150 q 40 18 80 0" fill="none" stroke={INK} strokeWidth={2.5} opacity={0.35} />}
        {c.sash && <path d="M -100 -238 L 92 -20" stroke={c.sash} strokeWidth={30} />}
        {c.sash && <Dots pts={along(-96, -232, 88, -26, 9)} r={3.5} />}
        <path d="M -82 -242 C -40 -180 40 -180 82 -242" fill="none" stroke={GOLD} strokeWidth={9} />
        <Dots pts={along(-66, -222, 66, -222, 8)} r={4} c="#fff1c4" />
        {c.snakeNeck && <path d="M -86 -236 C -40 -170 40 -170 86 -236 C 96 -250 110 -244 104 -226" fill="none" stroke="#3b7a52" strokeWidth={14} strokeLinecap="round" />}
        <rect x={-118} y={-14} width={236} height={22} rx={8} fill={GOLD} stroke={INK} strokeWidth={3} />
        {/* neck + heads */}
        <rect x={-26} y={-290} width={52} height={60} fill={c.skin} stroke={INK} strokeWidth={SW} />
        <g transform={`translate(0 ${headY}) rotate(${p.head}) translate(0 -70)`}>
          {c.heads && c.heads > 1 && Array.from({length: c.heads - 1}, (_, k) => {
            const side = k % 2 === 0 ? -1 : 1, n = Math.floor(k / 2) + 1;
            return <HeadH key={k} c={{...c, crown: "small", beard: undefined}} p={p} dx={side * n * 92} scale={0.86} dim />;
          })}
          <HeadH c={c} p={p} />
        </g>
      </g>
      {/* arms */}
      <g transform={`translate(-112 ${-225 + p.breath})`}><Limb a1={p.armL[0]} a2={p.armL[1]} skin={c.skin} item={p.itemL || c.itemL || "none"} /></g>
      <g transform={`translate(112 ${-225 + p.breath})`}><Limb a1={p.armR[0]} a2={p.armR[1]} skin={c.skin} item={p.itemR || c.itemR || "none"} /></g>
    </g>
  );
};

// Ganesha keeps his own build (elephant head, four arms)
export const GaneshaChar: React.FC<{p: Pose}> = ({p}) => {
  const gp: GPose = {head: p.head, body: 0, trunk: p.trunk || 0, breath: p.breath, lu1: 115, lu2: 45, ru1: -115, ru2: -45,
    l1: p.armL[0], l2: p.armL[1], r1: p.armR[0], r2: p.armR[1], tusk: p.tusk || "broken",
    rightHand: (p.itemR === "quill" ? "quill" : p.itemR === "tusk" ? "tusk" : p.itemR === "palm" ? "bless" : "none") as GPose["rightHand"], legL: p.legL, legR: p.legR};
  return <Ganesha p={gp} />;
};

// Big bird (Jatayu / Garuda / Sampati)
export const Bird: React.FC<{c: Spec; p: Pose}> = ({c, p}) => {
  const flap = p.armL[0] / 60;
  return (
    <g>
      {[-1, 1].map((sd) => (
        <path key={sd} transform={`scale(${sd} 1) rotate(${-flap * 25} 40 -120)`} d="M 40 -150 C 200 -320 420 -260 470 -120 C 380 -150 330 -110 300 -60 C 260 -110 200 -110 160 -60 C 130 -100 80 -110 40 -80 Z" fill={c.wings || "#8a5a2b"} stroke={INK} strokeWidth={SW} />
      ))}
      <path d="M -70 -160 C -100 -40 -70 80 0 120 C 70 80 100 -40 70 -160 C 40 -190 -40 -190 -70 -160 Z" fill={c.bottom} stroke={INK} strokeWidth={SW} />
      <path d="M -40 120 l -20 80 M 40 120 l 20 80" stroke="#e7b94c" strokeWidth={14} strokeLinecap="round" />
      <g transform={`translate(0 -200) rotate(${p.head})`}>
        <circle r={70} fill={c.skin} stroke={INK} strokeWidth={SW} />
        <path d="M 40 -10 L 120 20 L 40 40 Z" fill={GOLD} stroke={INK} strokeWidth={SW} />
        <circle cx={14} cy={-14} r={9} fill={INK} />
        {c.crown === "mukut" && <path d="M -40 -50 L -30 -110 L 0 -140 L 30 -110 L 40 -50 Q 0 -66 -40 -50 Z" fill={GOLD} stroke={INK} strokeWidth={SW} />}
      </g>
    </g>
  );
};

// Serpent (Kaliya / Vasuki / Sheshnag): coiled body with hoods
export const Serpent: React.FC<{c: Spec; p: Pose}> = ({c, p}) => (
  <g>
    <path d="M -260 300 C -260 150 260 150 260 300 C 260 400 -260 400 -260 300 Z" fill={c.bottom} stroke={INK} strokeWidth={SW} />
    <path d="M -160 280 C -100 60 100 -40 0 -200" fill="none" stroke={INK} strokeWidth={70} strokeLinecap="round" />
    <path d="M -160 280 C -100 60 100 -40 0 -200" fill="none" stroke={c.bottom} strokeWidth={60} strokeLinecap="round" />
    {Array.from({length: c.heads || 5}, (_, i) => {
      const a = (i - ((c.heads || 5) - 1) / 2) * 0.42 + p.head / 40;
      return (
        <g key={i} transform={`translate(0 -200) rotate(${a * 57}) translate(0 ${(c.heads || 5) === 1 ? -30 : -150})`}>
          <path d="M -46 40 C -60 -40 -30 -80 0 -82 C 30 -80 60 -40 46 40 Z" fill={c.skin} stroke={INK} strokeWidth={SW} />
          <circle cx={-14} cy={-36} r={6} fill="#ffd23f" /><circle cx={14} cy={-36} r={6} fill="#ffd23f" />
          <path d="M 0 -6 l -6 18 M 0 -6 l 6 18" stroke="#c23b30" strokeWidth={3} />
        </g>
      );
    })}
  </g>
);

export const Puppet: React.FC<{c: Spec; p: Pose}> = ({c, p}) => {
  if (c.kind === "ganesha") return <GaneshaChar p={p} />;
  if (c.kind === "bird") return <Bird c={c} p={p} />;
  if (c.kind === "serpent") return <Serpent c={c} p={p} />;
  return <Human c={c} p={p} />;
};

// ------------------------------------------------------------------ the cast
const BLUE = "#4a7fc1", BLUE2 = "#3d6fae", PEACH = "#f0b88a", TAN = "#d9935e", BROWN = "#8a5a40", ASH = "#c7cfd6", GREEN = "#6fa36b";
export const CAST: Record<string, Spec> = {
  krishna: {skin: BLUE, crown: "peacock", bottom: "#f2c230", sash: "#e8892a", tilak: "u", itemR: "flute", hairLong: true},
  kanha: {skin: BLUE, crown: "peacock", bottom: "#f2c230", sash: "#e8892a", tilak: "u", child: true, itemR: "flute"},
  ram: {skin: BLUE2, crown: "mukut", bottom: "#f2c230", sash: "#c23b30", tilak: "u", itemL: "bow", hairLong: true},
  lakshman: {skin: "#e9c08f", crown: "mukut", bottom: "#e8892a", sash: "#2f8f6a", tilak: "u", itemL: "bow", hairLong: true},
  bharat: {skin: BLUE2, crown: "bun", bottom: "#e8892a", tilak: "u", hairLong: true},
  sita: {skin: "#f2c39b", crown: "veil", top: "#c23b30", bottom: "#c23b30", female: true, itemR: "lotus"},
  hanuman: {skin: "#e8893a", crown: "mukut", monkey: true, bottom: "#c23b30", tail: "#e8893a", itemL: "mace", tilak: "dot"},
  ravana: {skin: "#3c3a3f", crown: "mukut", heads: 10, bottom: "#2b1f33", top: "#221a28", armor: true, moustache: true, fangs: true, eyes: "angry", itemR: "sword", hair: "#111"},
  kumbhakarna: {skin: "#4a4048", crown: "horns", bottom: "#3b2a1a", fangs: true, eyes: "angry", moustache: true},
  shiva: {skin: ASH, crown: "jata", moon: true, bottom: "#7a5a3a", snakeNeck: true, itemR: "trident", itemL: "damaru", tilak: "tri", hair: "#2b2320"},
  parvati: {skin: "#f2c39b", crown: "mukut", top: "#d42f5a", bottom: "#d42f5a", female: true, itemR: "lotus", hairLong: true},
  vishnu: {skin: BLUE, crown: "mukut", bottom: "#f2c230", sash: "#c23b30", tilak: "u", itemR: "chakra", itemL: "conch", hairLong: true},
  lakshmi: {skin: "#f2c39b", crown: "mukut", top: "#d42f5a", bottom: "#d42f5a", female: true, itemR: "lotus", hairLong: true},
  brahma: {skin: "#f0c08a", crown: "mukut", bottom: "#e8923a", beard: "#f3efe6", itemR: "kamandal", tilak: "dot"},
  narad: {skin: PEACH, crown: "bun", bottom: "#f3efe6", top: "#f3efe6", sash: "#e8923a", beard: "#2b2320", itemL: "veena", tilak: "u", hair: "#2b2320"},
  rishi: {skin: BROWN, crown: "bun", top: "#e8923a", bottom: "#e8923a", sash: "#c8662a", beard: "#f3efe6", hair: "#f3efe6", tilak: "tri", itemR: "kamandal"},
  ruru: {skin: "#a8744f", crown: "bun", top: "#f0b048", bottom: "#f3efe6", sash: "#c8662a", hair: "#1c1410", tilak: "tri"},
  vyas: {skin: "#7a5240", crown: "bun", top: "#e8923a", bottom: "#e8923a", sash: "#c8662a", beard: "#f3efe6", hair: "#f3efe6", tilak: "tri", itemR: "mala"},
  arjun: {skin: TAN, crown: "mukut", bottom: "#2f6fa8", armor: true, itemL: "bow", moustache: true},
  karna: {skin: "#e0a870", crown: "mukut", bottom: "#c23b30", armor: true, itemL: "bow", aura: "#ffd36a"},
  bhishma: {skin: PEACH, crown: "mukut", bottom: "#f3efe6", armor: true, beard: "#f3efe6", hair: "#f3efe6", itemL: "bow"},
  yudhishthir: {skin: TAN, crown: "mukut", bottom: "#f2c230", moustache: true, tilak: "dot"},
  bhima: {skin: "#c9875a", crown: "small", bottom: "#c23b30", moustache: true, itemR: "mace"},
  draupadi: {skin: "#a8735a", crown: "veil", top: "#7b2a8a", bottom: "#7b2a8a", female: true, hairLong: true},
  gandhari: {skin: "#f2c39b", crown: "veil", top: "#5a3a7a", bottom: "#5a3a7a", female: true},
  kunti: {skin: "#f2c39b", crown: "veil", top: "#f3efe6", bottom: "#f3efe6", female: true},
  yashoda: {skin: "#f2c39b", crown: "veil", top: "#e8892a", bottom: "#e8892a", female: true},
  urvashi: {skin: "#f6d0b0", crown: "mukut", top: "#2f8fa8", bottom: "#2f8fa8", female: true, hairLong: true},
  devi: {skin: "#f2c39b", crown: "mukut", top: "#c23b30", bottom: "#c23b30", female: true, hairLong: true, itemR: "lotus"},
  woman: {skin: "#d9a074", crown: "veil", top: "#2f8f6a", bottom: "#2f8f6a", female: true},
  king: {skin: TAN, crown: "mukut", bottom: "#7a2a8a", moustache: true},
  indra: {skin: "#f0c08a", crown: "mukut", bottom: "#2f6fa8", sash: "#f2c230", itemR: "sword", moustache: true},
  yama: {skin: "#3e5a4e", crown: "mukut", bottom: "#2b1f33", moustache: true, eyes: "angry", itemR: "mace"},
  shani: {skin: "#2e3550", crown: "mukut", bottom: "#1f2a55", itemR: "sword", eyes: "angry"},
  kuber: {skin: "#e8b26a", crown: "mukut", bottom: "#f2c230", sash: "#2f8f6a", itemR: "mace"},
  chandra: {skin: "#f3efe6", crown: "mukut", bottom: "#c8d6e8", itemR: "lotus"},
  kartikeya: {skin: PEACH, crown: "mukut", bottom: "#c23b30", itemR: "trident"},
  sugriv: {skin: "#b5835a", crown: "mukut", monkey: true, bottom: "#2f6fa8", tail: "#b5835a"},
  jambavan: {skin: "#3b2a20", crown: "none", bottom: "#8a5a2b", beard: "#d9d2c2", itemR: "mace"},
  prahlad: {skin: PEACH, crown: "bun", bottom: "#f2c230", child: true, tilak: "u", itemR: "mala"},
  dhruv: {skin: PEACH, crown: "bun", bottom: "#e8923a", child: true, tilak: "u"},
  child: {skin: PEACH, crown: "bun", bottom: "#e8923a", child: true},
  asura: {skin: "#5a3a5a", crown: "horns", bottom: "#2b1f33", fangs: true, eyes: "angry", moustache: true, itemR: "sword"},
  hunter: {skin: "#6b4a3a", crown: "turban", bottom: "#5b4632", itemL: "bow", moustache: true},
  villager: {skin: "#b07850", crown: "turban", bottom: "#f3efe6", moustache: true},
  ekalavya: {skin: "#6b4a3a", crown: "none", bottom: "#5b4632", itemL: "bow", hairLong: true},
  dronacharya: {skin: PEACH, crown: "bun", top: "#f3efe6", bottom: "#f3efe6", beard: "#f3efe6", hair: "#f3efe6", itemL: "bow"},
  ganesha: {kind: "ganesha", skin: "#f2a96a", bottom: "#e9772a"},
  jatayu: {kind: "bird", skin: "#d8cfc0", bottom: "#7a5232", wings: "#8a5a2b", crown: "mukut"},
  garuda: {kind: "bird", skin: "#e8b26a", bottom: "#c23b30", wings: "#e8892a", crown: "mukut"},
  saanp: {kind: "serpent", skin: "#6b7a3a", bottom: "#55622d", heads: 1},
  kaliya: {kind: "serpent", skin: "#2f5a46", bottom: "#24473a", heads: 5},
  shesh: {kind: "serpent", skin: "#4a6e8a", bottom: "#3a5a72", heads: 7},
};
export const castFor = (name: string): Spec => CAST[name] || CAST.villager;
