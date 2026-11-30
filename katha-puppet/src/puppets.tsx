// Flat 2D cut-out puppets (shadow-puppet / paper-puppet style): every limb is a separate flat piece
// joined at a visible rivet, so poses are just joint angles. Drawn in code, so deities always keep
// the same, correct, respectful design (no AI image distortion).
import React from "react";

export const INK = "#1b130e";
const SW = 4;
export const GOLD = "#e7b94c";

// joints are hidden: limbs overlap with rounded ends, so the bend reads as a natural elbow/knee
export const Rivet: React.FC<{x?: number; y?: number; r?: number}> = () => null;

export const Dots: React.FC<{pts: [number, number][]; r?: number; c?: string}> = ({pts, r = 4, c = GOLD}) => (
  <g>{pts.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={r} fill={c} />)}</g>
);

const along = (x0: number, y0: number, x1: number, y1: number, n: number): [number, number][] =>
  Array.from({length: n}, (_, i) => [x0 + ((x1 - x0) * (i + 0.5)) / n, y0 + ((y1 - y0) * (i + 0.5)) / n]);

// ---------- one jointed arm: upper arm -> elbow -> forearm -> hand (+ optional held item)
export const Arm: React.FC<{
  a1: number; a2: number; skin: string; sleeve?: string; len1?: number; len2?: number; w?: number; hold?: React.ReactNode; bangle?: boolean;
}> = ({a1, a2, skin, sleeve, len1 = 120, len2 = 112, w = 40, hold, bangle = true}) => (
  <g transform={`rotate(${a1})`}>
    <rect x={-w / 2} y={-8} width={w} height={len1 + 16} rx={w / 2} fill={sleeve || skin} stroke={INK} strokeWidth={SW} />
    {sleeve ? <Dots pts={along(0, 14, 0, len1 - 10, 3)} r={3.5} /> : null}
    <g transform={`translate(0 ${len1}) rotate(${a2})`}>
      <circle cx={0} cy={0} r={w / 2 - 1} fill={sleeve || skin} />
      <rect x={-w / 2 + 3} y={-6} width={w - 6} height={len2 + 10} rx={(w - 6) / 2} fill={skin} stroke={INK} strokeWidth={SW} />
      {bangle ? <rect x={-w / 2 + 1} y={len2 - 26} width={w - 2} height={11} rx={4} fill={GOLD} stroke={INK} strokeWidth={2.5} /> : null}
      <g transform={`translate(0 ${len2 + 6})`}>
        <ellipse cx={0} cy={12} rx={w / 2 + 4} ry={w / 2 + 2} fill={skin} stroke={INK} strokeWidth={SW} />
        <path d={`M ${-w / 2 + 2} 10 q 6 18 ${w / 2 - 2} 22`} fill="none" stroke={INK} strokeWidth={2.5} />
        {hold}
      </g>
      <Rivet r={7} />
    </g>
    <Rivet r={8} />
  </g>
);

// ---------- held items
export const Quill: React.FC<{broken?: boolean}> = ({broken}) => (
  <g transform="translate(6 18) rotate(-25)">
    {broken ? (
      <g>
        <path d="M0 0 L 5 -60 L 12 -62 L 4 2 Z" fill="#c9a26b" stroke={INK} strokeWidth={3} />
        <path d="M5 -60 l -6 -10 l 10 4 l 6 -8 l 2 12 Z" fill="#f4e3c0" stroke={INK} strokeWidth={2} />
      </g>
    ) : (
      <g>
        <path d="M0 0 L 10 -120 L 18 -118 L 4 4 Z" fill="#c9a26b" stroke={INK} strokeWidth={3} />
        <path d="M10 -120 C -20 -170 10 -210 30 -230 C 40 -190 40 -150 18 -118 Z" fill="#f4e3c0" stroke={INK} strokeWidth={3} />
      </g>
    )}
  </g>
);

export const TuskPen: React.FC = () => (
  <g transform="translate(4 16) rotate(-30)">
    <path d="M -9 4 C -12 -40 -2 -90 10 -110 C 16 -80 14 -30 9 4 Z" fill="#fbf3dc" stroke={INK} strokeWidth={3.5} />
    <path d="M -6 -10 L 7 -12" stroke={GOLD} strokeWidth={5} />
  </g>
);

export const Lotus: React.FC<{s?: number}> = ({s = 1}) => (
  <g transform={`translate(0 6) scale(${s})`}>
    <path d="M0 0 C -40 -10 -48 -48 -30 -60 C -18 -40 -6 -30 0 -24 C 6 -30 18 -40 30 -60 C 48 -48 40 -10 0 0 Z" fill="#f29bb3" stroke={INK} strokeWidth={3} />
    <path d="M0 -6 C -14 -30 -10 -62 0 -78 C 10 -62 14 -30 0 -6 Z" fill="#f7c0cf" stroke={INK} strokeWidth={3} />
  </g>
);

export const Ankush: React.FC = () => (
  <g transform="translate(0 10)">
    <rect x={-5} y={-150} width={10} height={170} rx={4} fill="#b4874a" stroke={INK} strokeWidth={3} />
    <path d="M 0 -150 L 0 -185 M 0 -168 C 25 -168 30 -145 18 -135" fill="none" stroke={GOLD} strokeWidth={8} strokeLinecap="round" />
    <path d="M 0 -150 L 0 -185 M 0 -168 C 25 -168 30 -145 18 -135" fill="none" stroke={INK} strokeWidth={2} />
  </g>
);

export const Modak: React.FC = () => (
  <g transform="translate(0 4)">
    <path d="M -24 6 C -26 -14 -8 -30 0 -40 C 8 -30 26 -14 24 6 C 10 14 -10 14 -24 6 Z" fill="#f6dca2" stroke={INK} strokeWidth={3} />
    <path d="M -8 8 C -8 -12 -2 -26 0 -36 M 8 8 C 8 -12 2 -26 0 -36" fill="none" stroke={INK} strokeWidth={2} />
  </g>
);

export const Palm: React.FC = () => (
  <g transform="translate(0 6) rotate(180)">
    <path d="M -26 -10 L -26 -58 Q -22 -66 -16 -58 L -14 -30 L -12 -70 Q -6 -78 0 -70 L 2 -30 L 4 -66 Q 10 -74 16 -66 L 16 -28 L 20 -52 Q 26 -58 30 -50 L 28 -4 Q 20 22 -4 22 Q -26 18 -26 -10 Z" fill="#f2a96a" stroke={INK} strokeWidth={3} />
    <circle cx={0} cy={0} r={6} fill="#c23b30" />
  </g>
);

// ---------- Ganesha: elephant head, gold mukut, four arms, orange dhoti, round belly
export type GPose = {
  head: number; body: number; trunk: number; breath: number;
  lu1: number; lu2: number; ru1: number; ru2: number;   // upper (back) arms
  l1: number; l2: number; r1: number; r2: number;       // lower (front) arms
  tusk: "two" | "broken"; rightHand: "quill" | "quillBroken" | "tusk" | "bless" | "none"; legL?: number; legR?: number;
};

export const Ganesha: React.FC<{p: GPose}> = ({p}) => {
  const skin = "#f2a96a", skinDark = "#d9884a", dhoti = "#e9772a", sash = "#b8322a";
  return (
    <g>
      {/* legs + dhoti */}
      <g transform={`rotate(${p.legL || 0} -45 0)`}>
        <rect x={-85} y={170} width={70} height={190} rx={30} fill={skin} stroke={INK} strokeWidth={SW} />
        <path d="M -95 355 q 35 -20 85 0 l 0 22 l -90 0 Z" fill={skinDark} stroke={INK} strokeWidth={SW} />
        <rect x={-84} y={318} width={68} height={12} rx={4} fill={GOLD} stroke={INK} strokeWidth={2.5} />
      </g>
      <g transform={`rotate(${p.legR || 0} 45 0)`}>
        <rect x={15} y={170} width={70} height={190} rx={30} fill={skin} stroke={INK} strokeWidth={SW} />
        <path d="M 10 355 q 50 -20 85 0 l 0 22 l -85 0 Z" fill={skinDark} stroke={INK} strokeWidth={SW} />
        <rect x={16} y={318} width={68} height={12} rx={4} fill={GOLD} stroke={INK} strokeWidth={2.5} />
      </g>
      <path d="M -135 -10 L 135 -10 L 150 230 Q 0 262 -150 230 Z" fill={dhoti} stroke={INK} strokeWidth={SW} />
      <path d="M -10 -5 L -20 250 M 10 -5 L 25 250" stroke={INK} strokeWidth={2.5} opacity={0.5} />
      <path d="M -150 230 Q 0 262 150 230" fill="none" stroke={GOLD} strokeWidth={10} />
      <Dots pts={[...along(-150, 222, 150, 222, 14)]} r={3.5} c="#fff1c4" />
      <rect x={-10} y={0} width={22} height={260} fill={sash} stroke={INK} strokeWidth={3} />
      <Dots pts={along(1, 20, 1, 245, 9)} r={3} />
      {[ -14, -6, 2, 10].map((x) => <line key={x} x1={x + 2} y1={258} x2={x + 2} y2={280} stroke={GOLD} strokeWidth={3} />)}

      {/* back arms (behind body) */}
      <g transform={`translate(-95 ${-235 + p.breath})`}><Arm a1={p.lu1} a2={p.lu2} skin={skin} len1={120} len2={100} w={36} hold={<g transform="rotate(180)"><Lotus s={0.9} /></g>} /></g>
      <g transform={`translate(95 ${-235 + p.breath})`}><Arm a1={p.ru1} a2={p.ru2} skin={skin} len1={120} len2={100} w={36} hold={<g transform="rotate(180)"><Ankush /></g>} /></g>

      {/* torso + belly */}
      <g transform={`rotate(${p.body} 0 0) translate(0 ${p.breath})`}>
        <path d="M -120 -250 C -150 -150 -165 -40 -120 10 C -60 40 60 40 120 10 C 165 -40 150 -150 120 -250 C 60 -280 -60 -280 -120 -250 Z" fill={skin} stroke={INK} strokeWidth={SW} />
        <path d="M -60 -40 C -40 0 40 0 60 -40" fill="none" stroke={skinDark} strokeWidth={4} />
        <circle cx={0} cy={-52} r={6} fill={skinDark} />
        <path d="M -105 -235 L 95 -10" stroke="#fff3cf" strokeWidth={7} />
        <path d="M -105 -235 L 95 -10" stroke={INK} strokeWidth={1.5} opacity={0.4} />
        <path d="M -95 -238 C -50 -170 50 -170 95 -238" fill="none" stroke={GOLD} strokeWidth={9} />
        <Dots pts={along(-80, -214, 80, -214, 9)} r={4} c="#fff1c4" />
        <circle cx={0} cy={-185} r={11} fill="#c23b30" stroke={INK} strokeWidth={3} />
        <rect x={-140} y={-6} width={280} height={24} rx={8} fill={GOLD} stroke={INK} strokeWidth={3} />
        <Dots pts={along(-130, 6, 130, 6, 16)} r={3.5} c="#8a2b1f" />

        {/* head */}
        <g transform={`translate(0 -270) rotate(${p.head}) translate(0 -95)`}>
          {/* ears */}
          <path d="M -70 -40 C -175 -90 -200 40 -150 90 C -120 120 -80 80 -70 40 Z" fill={skin} stroke={INK} strokeWidth={SW} />
          <path d="M -80 -20 C -150 -50 -165 30 -135 70 C -115 90 -90 60 -82 30 Z" fill="#f6c19a" />
          <path d="M 70 -40 C 175 -90 200 40 150 90 C 120 120 80 80 70 40 Z" fill={skin} stroke={INK} strokeWidth={SW} />
          <path d="M 80 -20 C 150 -50 165 30 135 70 C 115 90 90 60 82 30 Z" fill="#f6c19a" />
          {/* earrings */}
          <circle cx={-150} cy={100} r={13} fill={GOLD} stroke={INK} strokeWidth={3} />
          <circle cx={150} cy={100} r={13} fill={GOLD} stroke={INK} strokeWidth={3} />
          {/* face dome */}
          <path d="M -85 40 C -100 -40 -70 -95 0 -100 C 70 -95 100 -40 85 40 C 70 80 40 95 0 95 C -40 95 -70 80 -85 40 Z" fill={skin} stroke={INK} strokeWidth={SW} />
          {/* tusks: left full, right broken (Ekadanta) */}
          <path d="M -34 62 C -66 86 -80 122 -74 146 C -56 126 -38 104 -22 80 Z" fill="#fbf3dc" stroke={INK} strokeWidth={3.5} />
          {p.tusk === "two"
            ? <path d="M 34 62 C 66 86 80 122 74 146 C 56 126 38 104 22 80 Z" fill="#fbf3dc" stroke={INK} strokeWidth={3.5} />
            : <path d="M 34 62 C 50 72 60 84 64 96 L 56 92 L 52 102 L 44 94 L 22 80 Z" fill="#fbf3dc" stroke={INK} strokeWidth={3.5} strokeLinejoin="round" />}
          {/* trunk: from the centre of the face, straight down, curling at the tip */}
          <g transform={`rotate(${p.trunk} 0 20)`}>
            <path d="M -30 10 C -32 70 -24 120 -16 160 C -10 190 -4 210 14 222 C 34 232 52 218 46 200 C 42 188 28 190 24 198 C 16 186 14 160 18 120 C 22 80 30 40 30 10 Z"
              fill={skin} stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
            {[50, 80, 110, 140].map((y) => <path key={y} d={`M ${-24 + y * 0.04} ${y} q ${24 - y * 0.04} 8 ${46 - y * 0.12} 0`} fill="none" stroke={skinDark} strokeWidth={3} />)}
          </g>
          {/* eyes, brows, tilak */}
          <path d="M -52 8 q 16 -14 30 0 q -15 10 -30 0 Z" fill="#fffaf0" stroke={INK} strokeWidth={3} />
          <circle cx={-37} cy={6} r={6} fill={INK} />
          <path d="M 52 8 q -16 -14 -30 0 q 15 10 30 0 Z" fill="#fffaf0" stroke={INK} strokeWidth={3} />
          <circle cx={37} cy={6} r={6} fill={INK} />
          <path d="M -58 -12 q 18 -12 36 -4 M 58 -12 q -18 -12 -36 -4" fill="none" stroke={INK} strokeWidth={4} strokeLinecap="round" />
          <path d="M -14 -60 L 0 -22 L 14 -60" fill="none" stroke="#c23b30" strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" />
          <circle cx={0} cy={-30} r={6} fill="#ffd23f" />
          {/* mukut (crown) */}
          <path d="M -80 -70 L -70 -150 L -40 -170 L 0 -260 L 40 -170 L 70 -150 L 80 -70 Q 0 -95 -80 -70 Z" fill={GOLD} stroke={INK} strokeWidth={SW} />
          <path d="M -78 -82 Q 0 -108 78 -82" fill="none" stroke="#b07a1e" strokeWidth={10} />
          <Dots pts={along(-66, -90, 66, -90, 12)} r={4} c="#fff4cf" />
          <circle cx={0} cy={-140} r={14} fill="#c23b30" stroke={INK} strokeWidth={3} />
          <circle cx={-42} cy={-120} r={9} fill="#2f8f6a" stroke={INK} strokeWidth={3} />
          <circle cx={42} cy={-120} r={9} fill="#2f8f6a" stroke={INK} strokeWidth={3} />
          <circle cx={0} cy={-262} r={10} fill={GOLD} stroke={INK} strokeWidth={3} />
          <Dots pts={[[-30, -180], [30, -180], [0, -205], [-15, -230], [15, -230]]} r={3.5} c="#fff4cf" />
        </g>
      </g>

      {/* front arms */}
      <g transform={`translate(-118 ${-205 + p.breath})`}>
        <Arm a1={p.l1} a2={p.l2} skin={skin} hold={<Modak />} />
      </g>
      <g transform={`translate(118 ${-205 + p.breath})`}>
        <Arm a1={p.r1} a2={p.r2} skin={skin}
          hold={p.rightHand === "quill" ? <Quill /> : p.rightHand === "quillBroken" ? <Quill broken /> : p.rightHand === "tusk" ? <TuskPen /> : p.rightHand === "bless" ? <Palm /> : null} />
      </g>
    </g>
  );
};

// ---------- Ved Vyas: dark-skinned sage, white jata + long beard, saffron robe, seated cross-legged
export type VPose = {head: number; breath: number; r1: number; r2: number; l1: number; l2: number; eyes: number};

export const Vyasa: React.FC<{p: VPose}> = ({p}) => {
  const skin = "#7a5240", robe = "#e8923a", robe2 = "#c8662a", hair = "#f3efe6";
  return (
    <g>
      {/* crossed legs */}
      <path d="M -210 170 C -220 120 -120 95 0 110 C 120 95 220 120 210 170 C 190 205 -190 205 -210 170 Z" fill={robe2} stroke={INK} strokeWidth={SW} />
      <path d="M -200 168 C -100 150 100 150 200 168" fill="none" stroke={GOLD} strokeWidth={7} />
      <ellipse cx={-150} cy={175} rx={42} ry={20} fill={skin} stroke={INK} strokeWidth={SW} />
      <ellipse cx={150} cy={175} rx={42} ry={20} fill={skin} stroke={INK} strokeWidth={SW} />
      {/* torso robe */}
      <g transform={`translate(0 ${p.breath})`}>
        <path d="M -105 -170 C -140 -60 -150 60 -130 120 L 130 120 C 150 60 140 -60 105 -170 C 50 -195 -50 -195 -105 -170 Z" fill={robe} stroke={INK} strokeWidth={SW} />
        <path d="M -105 -170 L 100 110" stroke={robe2} strokeWidth={26} />
        <Dots pts={along(-100, -160, 95, 100, 10)} r={3.5} />
        {/* rudraksha mala */}
        <path d="M -70 -170 C -60 -60 60 -60 70 -170" fill="none" stroke="#5a2b1a" strokeWidth={3} />
        <Dots pts={[...Array(11)].map((_, i) => { const t = i / 10; const x = -70 + 140 * t; const y = -170 + 330 * t * (1 - t) * 0.95; return [x, y] as [number, number]; })} r={7} c="#6b3a24" />
        {/* head */}
        <g transform={`translate(0 -185) rotate(${p.head}) translate(0 -80)`}>
          <path d="M -70 -10 C -80 -70 -40 -105 0 -105 C 40 -105 80 -70 70 -10 C 66 40 40 70 0 72 C -40 70 -66 40 -70 -10 Z" fill={skin} stroke={INK} strokeWidth={SW} />
          {/* jata bun */}
          <path d="M -50 -95 C -60 -150 -20 -185 0 -190 C 20 -185 60 -150 50 -95 C 25 -108 -25 -108 -50 -95 Z" fill={hair} stroke={INK} strokeWidth={SW} />
          <path d="M -30 -140 q 30 -14 60 0 M -36 -118 q 36 -14 72 0" fill="none" stroke="#bdb6a6" strokeWidth={3} />
          <path d="M -72 -30 C -90 -80 -50 -110 0 -110 C 50 -110 90 -80 72 -30 C 60 -70 30 -84 0 -84 C -30 -84 -60 -70 -72 -30 Z" fill={hair} stroke={INK} strokeWidth={SW} />
          {/* tripundra */}
          <path d="M -32 -58 h 64 M -34 -48 h 68 M -32 -38 h 64" stroke="#f7f1e4" strokeWidth={5} strokeLinecap="round" />
          <circle cx={0} cy={-48} r={5} fill="#c23b30" />
          {/* eyes (closed / open) */}
          {p.eyes < 0.5
            ? <path d="M -42 -10 q 14 9 28 0 M 14 -10 q 14 9 28 0" fill="none" stroke={INK} strokeWidth={4} strokeLinecap="round" />
            : <g><ellipse cx={-28} cy={-12} rx={10} ry={6} fill="#fffaf0" stroke={INK} strokeWidth={2.5} /><circle cx={-27} cy={-12} r={4.5} fill={INK} />
                <ellipse cx={28} cy={-12} rx={10} ry={6} fill="#fffaf0" stroke={INK} strokeWidth={2.5} /><circle cx={27} cy={-12} r={4.5} fill={INK} /></g>}
          <path d="M -46 -26 q 16 -8 32 -2 M 46 -26 q -16 -8 -32 -2" fill="none" stroke={hair} strokeWidth={6} strokeLinecap="round" />
          <path d="M -4 -8 q -6 22 2 26" fill="none" stroke={INK} strokeWidth={3} />
          {/* long beard + moustache */}
          <path d="M -66 10 C -70 90 -40 180 0 215 C 40 180 70 90 66 10 C 40 40 -40 40 -66 10 Z" fill={hair} stroke={INK} strokeWidth={SW} />
          <path d="M -30 60 q -4 60 14 110 M 0 50 v 140 M 30 60 q 4 60 -14 110" fill="none" stroke="#c9c2b2" strokeWidth={3} />
          <path d="M -40 30 C -20 18 -6 22 0 30 C 6 22 20 18 40 30 C 26 44 10 40 0 36 C -10 40 -26 44 -40 30 Z" fill="#fffdf7" stroke={INK} strokeWidth={3} />
        </g>
      </g>
      {/* arms */}
      <g transform={`translate(-112 ${-150 + p.breath})`}><Arm a1={p.l1} a2={p.l2} skin={skin} sleeve={robe} w={42} bangle={false} /></g>
      <g transform={`translate(112 ${-150 + p.breath})`}><Arm a1={p.r1} a2={p.r2} skin={skin} sleeve={robe} w={42} bangle={false} /></g>
    </g>
  );
};

// ---------- low writing desk with palm-leaf manuscript
export const Desk: React.FC<{lines: number; glow: number}> = ({lines, glow}) => (
  <g>
    <rect x={-170} y={0} width={340} height={26} rx={6} fill="#8a4b25" stroke={INK} strokeWidth={SW} />
    <rect x={-150} y={26} width={22} height={275} fill="#6e3a1c" stroke={INK} strokeWidth={SW} />
    <rect x={128} y={26} width={22} height={275} fill="#6e3a1c" stroke={INK} strokeWidth={SW} />
    <rect x={-150} y={180} width={300} height={14} fill="#6e3a1c" stroke={INK} strokeWidth={3} />
    {[0, 1, 2].map((i) => (
      <rect key={i} x={-140 + i * 6} y={-18 - i * 12} width={280} height={30} rx={14} fill={i === 2 ? "#f1d79a" : "#dcbc78"} stroke={INK} strokeWidth={3} />
    ))}
    <g opacity={0.85}>
      {Array.from({length: 4}, (_, i) => {
        const w = Math.max(0, Math.min(1, lines - i)) * 220;
        return <line key={i} x1={-110} y1={-40 + i * 5} x2={-110 + w} y2={-40 + i * 5} stroke="#6b3a1a" strokeWidth={2} />;
      })}
    </g>
    <circle cx={0} cy={-30} r={140} fill={`rgba(255,214,120,${0.12 * glow})`} />
  </g>
);
