// Oops Ahoy engine · THE ACTING: every named action is a pure function of the frame. Units D; hands are [right, up, front] from the hips; right = screen left.
import { local, DIM, type Pose3, type V3, type Face } from "../../kit/character/skeleton";
import { talk, blinkAt, ramp, mix, mix3, clamp } from "../../kit/character/motion";
import { m2D, MAST } from "./layout";
import type { Key, W } from "./script";
const CAM = Math.PI / 2, S = Math.sin;
/** what an action asks for at `t` frames after it began; `p` = the character's own phase */
export type Ask = { R: V3; L: V3; lean?: [number, number]; dy?: number; lift?: number; turn?: number; head?: { turn?: number; tilt?: number; dy?: number }; girth?: number; shift?: V3; roll?: number; face?: Partial<Face>; free?: boolean };
const RR: V3 = [0.5, 0.2, 0.15], RL: V3 = [-0.5, 0.2, 0.15], HR: V3 = [0.5, 0.36, 0.1], HL: V3 = [-0.5, 0.36, 0.1];
const m = (v: V3): V3 => [-v[0], v[1], v[2]];
const up = (t: number, n = 7) => ramp(t, 0, n), hit = (t: number, a: number, n = 5) => ramp(t, a, a + n);
export const ACTIONS: Record<string, (t: number, p: number) => Ask> = {
  idle: () => ({ R: RR, L: RL }),
  hips: () => ({ R: HR, L: HL }),
  slump: () => ({ R: [0.46, 0.06, 0.16], L: [-0.46, 0.06, 0.16], lean: [0.14, 0], head: { dy: -0.05, tilt: 0.08 } }),
  pointL: (t) => ({ R: [1.12, 1.12 + 0.04 * S(t * 0.7), 0.35], L: HL, lean: [0, 0.1], head: { turn: -0.35 } }),
  pointR: (t) => ({ R: HR, L: [-1.12, 1.12 + 0.04 * S(t * 0.7), 0.35], lean: [0, -0.1], head: { turn: 0.35 } }),
  pointUp: (t) => ({ R: [0.62, 1.95 + 0.04 * S(t * 0.7), 0.15], L: HL, head: { tilt: 0.06, dy: 0.02 }, face: { eyesY: -0.05 } }),
  finger: (t) => ({ R: HR, L: [-0.66, 1.3 + 0.05 * S(t * 0.75), 0.5], lean: [0.08, 0] }),
  pointDown: (t) => ({ R: [0.62, 0.18 + 0.05 * S(t * 0.7), 0.62], L: HL, lean: [0.12, 0], head: { dy: -0.03 }, face: { eyesY: 0.07 } }),
  scold: (t) => ({ R: [0.8, 1.15 + 0.12 * S(t * 0.9), 0.6], L: HL, lean: [0.1, 0.12], head: { turn: -0.35, tilt: 0.03 * S(t * 0.9) } }),
  scoldR: (t) => ({ R: HR, L: [-0.8, 1.15 + 0.12 * S(t * 0.9), 0.6], lean: [0.1, -0.12], head: { turn: 0.35, tilt: -0.03 * S(t * 0.9) } }),
  panic: (t, p) => ({ R: [0.74 + 0.06 * S(t * 1.1 + p), 1.72 + 0.14 * S(t * 0.9 + p), 0.25], L: [-0.74 + 0.06 * S(t * 1.1 + p), 1.72 - 0.14 * S(t * 0.9 + p), 0.25], head: { tilt: 0.05 * S(t * 1.2 + p) }, dy: 0.03 * Math.abs(S(t * 0.6)) }),
  freeze: (t) => ({ R: [0.66, 1.22 + 0.018 * S(t * 2.1), 0.35], L: [-0.66, 1.22 - 0.018 * S(t * 2.1), 0.35], lean: [-0.06, 0], head: { tilt: 0.018 * S(t * 2.1) } }),
  shiver: (t) => ({ R: [0.12, 0.72, 0.5], L: [-0.12, 0.62, 0.5], lean: [0.05, 0.025 * S(t * 2.3)], head: { tilt: 0.03 * S(t * 2.3), dy: -0.05 } }),
  shrug: (t) => { const k = hit(t, 0) * (1 - hit(t, 30, 8)); return { R: mix3(RR, [0.95, 0.82, 0.35], k), L: mix3(RL, [-0.95, 0.82, 0.35], k), head: { tilt: 0.12 * k, dy: -0.04 * k } }; },
  think: (t) => ({ R: [0.16, 1.02, 0.5], L: [-0.15, 0.6, 0.45], head: { tilt: 0.09 + 0.02 * S(t * 0.15), turn: -0.12 }, face: { eyesY: -0.04 } }),
  wave: (t) => ({ R: [0.86 + 0.16 * S(t * 0.55), 1.75, 0.2], L: HL, head: { tilt: 0.05 * S(t * 0.55) } }),
  hold: (t) => ({ R: [0.62, 0.72 + 0.02 * S(t * 0.2), 0.6], L: HL }),
  holdL: (t) => ({ R: HR, L: [-0.62, 0.72 + 0.02 * S(t * 0.2), 0.6] }),
  holdUp: (t) => ({ R: [0.72, 1.6 + 0.04 * S(t * 0.4), 0.35], L: HL, head: { turn: -0.2, tilt: 0.04 } }),
  offerL: () => ({ R: [1.08, 0.86, 0.5], L: HL, lean: [0.03, 0.14], head: { turn: -0.35 } }),
  offerR: () => ({ R: HR, L: [-1.08, 0.86, 0.5], lean: [0.03, -0.14], head: { turn: 0.35 } }),
  both: (t) => ({ R: [0.3, 0.62 + 0.015 * S(t * 0.2), 0.66], L: [-0.3, 0.62 + 0.015 * S(t * 0.2), 0.66], lean: [-0.04, 0] }),
  bothUp: (t) => ({ R: [0.4, 1.95 + 0.03 * S(t * 0.4), 0.2], L: [-0.4, 1.95 + 0.03 * S(t * 0.4), 0.2] }),
  lookL: () => ({ R: HR, L: HL, lean: [0, 0.06], head: { turn: -0.55 } }),
  lookR: () => ({ R: HR, L: HL, lean: [0, -0.06], head: { turn: 0.55 } }),
  lookUp: () => ({ R: RR, L: RL, lean: [-0.12, 0], face: { eyesY: -0.08 }, head: { dy: 0.03 } }),
  lookDown: () => ({ R: HR, L: HL, lean: [0.14, 0], face: { eyesY: 0.09 }, head: { dy: -0.05 } }),
  leanL: (t) => ({ R: HR, L: HL, lean: [0.06, 0.32 * up(t)], head: { turn: -0.45 } }),
  leanR: (t) => ({ R: HR, L: HL, lean: [0.06, -0.32 * up(t)], head: { turn: 0.45 } }),
  whisperL: (t) => ({ R: HR, L: [-0.05, 1.32, 0.55], lean: [0.06, 0.3 * up(t)], head: { turn: -0.4 } }),
  whisperR: (t) => ({ R: [0.05, 1.32, 0.55], L: HL, lean: [0.06, -0.3 * up(t)], head: { turn: 0.4 } }),
  laugh: (t) => ({ R: [0.22, 0.55, 0.5], L: [-0.22, 0.6, 0.5], dy: 0.05 * Math.abs(S(t * 0.5)), lean: [-0.08, 0], head: { tilt: 0.08 * S(t * 0.5) } }),
  facepalm: () => ({ R: [0.1, 1.5, 0.56], L: HL, lean: [0.1, 0], head: { dy: -0.04 } }),
  salute: () => ({ R: [0.46, 1.66, 0.22], L: [-0.42, 0.1, 0.05], dy: 0.02 }),
  pray: (t) => ({ R: [0.06, 1.0 + 0.03 * S(t * 0.6), 0.55], L: [-0.06, 1.0 + 0.03 * S(t * 0.6), 0.55], head: { dy: -0.03, tilt: 0.03 * S(t * 0.3) } }),
  jump: (t) => { const j = Math.abs(S(t * 0.3)); return { R: [0.7, 1.3 + 0.5 * j, 0.2], L: [-0.7, 1.3 + 0.5 * j, 0.2], lift: 0.4 * j, dy: -0.12 * (1 - j) }; },
  startle: (t) => { const j = t < 12 ? S((Math.PI * t) / 12) : 0; return { R: [0.72, 1.35, 0.3], L: [-0.72, 1.35, 0.3], lift: 0.4 * j, lean: [-0.08, 0], head: { tilt: 0.02 * S(t * 2) } }; },
  crouch: (t) => ({ R: [0.4, 1.7, 0.2], L: [-0.4, 1.7, 0.2], dy: -0.42 * up(t), lean: [0.12, 0], head: { tilt: 0.02 * S(t * 2.1) } }),
  kneel: (t) => ({ R: [0.55, 0.35, 0.55], L: [-0.55, 0.35, 0.55], dy: -0.45 * up(t), lean: [0.2, 0], face: { eyesY: 0.06 } }),
  sneak: (t) => ({ R: [0.4, 0.95 + 0.06 * S(t * 0.4), 0.5], L: [-0.4, 0.95 - 0.06 * S(t * 0.4), 0.5], dy: -0.16, lean: [0.14, 0.05 * S(t * 0.4)] }),
  dance: (t) => ({ R: [0.75, 1.2 + 0.5 * S(t * 0.42), 0.3], L: [-0.75, 1.2 - 0.5 * S(t * 0.42), 0.3], lift: 0.12 * Math.abs(S(t * 0.42)), lean: [0, 0.12 * S(t * 0.42)], head: { tilt: -0.12 * S(t * 0.42) } }),
  clap: (t) => { const c = 0.08 + 0.3 * Math.abs(S(t * 0.42)); return { R: [c, 1.0, 0.55], L: [-c, 1.0, 0.55], head: { tilt: 0.05 * S(t * 0.42) } }; },
  eat: (t) => { const b = 0.5 + 0.5 * S(t * 0.35); return { R: mix3([0.42, 0.75, 0.6], [0.2, 1.22, 0.62], b), L: HL, head: { dy: 0.02 * S(t * 0.8) } }; },
  stir: (t) => ({ R: [0.18 + 0.12 * Math.cos(t * 0.5), 0.98, 0.62 + 0.08 * S(t * 0.5)], L: [-0.2, 0.62, 0.62], face: { eyesY: 0.06 } }),
  throwR: (t) => { const a = hit(t, 0, 7), b = hit(t, 9, 4); return { R: mix3(mix3(RR, [0.8, 1.55, -0.25], a), [-0.3, 1.15, 0.85], b), L: HL, lean: [0, mix(0.14 * a, -0.2, b)], turn: 0.2 * b }; },
  throwL: (t) => { const a = hit(t, 0, 7), b = hit(t, 9, 4); return { R: HR, L: mix3(mix3(RL, [-0.8, 1.55, -0.25], a), [0.3, 1.15, 0.85], b), lean: [0, mix(-0.14 * a, 0.2, b)], turn: -0.2 * b }; },
  punchR: (t) => { const a = hit(t, 0, 6), b = hit(t, 8, 2), c = hit(t, 18, 9); return { R: HR, L: mix3(mix3(HL, [-0.45, 1.05, -0.2], a), [-1.18, 1.35, 0.3], b * (1 - c)), lean: [0, 0.12 * a - 0.34 * b * (1 - c)], head: { turn: 0.4 } }; },
  punchL: (t) => { const a = hit(t, 0, 6), b = hit(t, 8, 2), c = hit(t, 18, 9); return { R: mix3(mix3(HR, [0.45, 1.05, -0.2], a), [1.18, 1.35, 0.3], b * (1 - c)), L: HL, lean: [0, -0.12 * a + 0.34 * b * (1 - c)], head: { turn: -0.4 } }; },
  tug: (t) => ({ R: [0.62, 1.25 - 0.3 * Math.abs(S(t * 0.25)), 0.4], L: [0.4, 0.95 - 0.3 * Math.abs(S(t * 0.25)), 0.5], lean: [0, -0.16 * Math.abs(S(t * 0.25))] }),
  scrub: (t) => ({ R: [0.35 + 0.18 * S(t * 0.5), 0.5, 0.62], L: [0.05 + 0.18 * S(t * 0.5), 0.85, 0.55], lean: [0.14, 0.05 * S(t * 0.5)] }),
  bow: (t) => ({ R: [0.15, 0.6, 0.5], L: [-0.85, 0.7, -0.1], lean: [0.55 * up(t, 9) * (1 - ramp(t, 24, 34)), 0], dy: -0.06 }),
  sneeze: (t) => { const a = ramp(t, 0, 14), b = hit(t, 15, 2), c = ramp(t, 24, 34); return { R: mix3(RR, [0.2, 1.3, 0.5], a), L: mix3(RL, [-0.5, 0.7, 0.3], a), lean: [-0.2 * a + 0.62 * b * (1 - c), 0], face: t < 15 ? { eyes: "line", mouth: "o", mouthScale: 0.6 + 0.6 * a } : t < 26 ? { eyes: "chevron", mouth: "laugh", mouthOpen: 1 } : {} }; },
  inhale: (t) => { const i = ramp(t, 0, 26); return { R: mix3(HR, [0.98, 0.95, 0.15], i), L: mix3(HL, [-0.98, 0.95, 0.15], i), lean: [-0.22 * i, 0], dy: 0.05 * i, girth: 1 + 0.85 * i, head: { dy: 0.08 * i, tilt: 0.03 * S(t * 2.4) * i }, face: i < 0.45 ? { eyes: "O", mouth: "o", mouthScale: 0.8 } : { eyes: "O", mouth: "line", mouthScale: 0.6 } }; },
  blow: (t) => { const b = hit(t, 0, 3), o = ramp(t, 18, 30); return { R: mix3([0.98, 0.95, 0.15], [0.75, 0.6, -0.4], b), L: mix3([-0.98, 0.95, 0.15], [-0.75, 0.6, -0.4], b), lean: [0.34 * b * (1 - o), 0], girth: mix(1.85, 0.85, ramp(t, 0, 20)), face: { eyes: "chevron", mouth: "o", mouthScale: 1.5 } }; },
  faint: (t) => { const k = ramp(t, 3, 14); return { R: [0.7, 0.9 + 0.4 * k, 0.1], L: [-0.7, 0.9 + 0.4 * k, 0.1], lean: [0, -1.45 * k], dy: -0.9 * k, free: k > 0.1, head: { tilt: 0 } }; },
  faintL: (t) => { const k = ramp(t, 3, 14); return { R: [0.7, 0.9 + 0.4 * k, 0.1], L: [-0.7, 0.9 + 0.4 * k, 0.1], lean: [0, 1.45 * k], dy: -0.9 * k, free: k > 0.1 }; },
  spin: (t) => ({ R: [0.95, 0.95, 0], L: [-0.95, 0.95, 0], turn: t < 21 ? (2 * Math.PI * t) / 21 : 0, lift: 0.15 * Math.abs(S(t * 0.3)) }),
  float: (t, p) => ({ R: [0.62, 1.05 + 0.08 * S(t * 0.12 + p), 0.4], L: [-0.62, 1.05 - 0.08 * S(t * 0.12 + p), 0.4], lift: 0.4 + 0.08 * S(t * 0.1 + p), lean: [0, 0.05 * S(t * 0.08)] }),
  spook: (t, p) => ({ R: [0.55, 1.6 + 0.06 * S(t * 0.5), 0.5], L: [-0.55, 1.6 - 0.06 * S(t * 0.5), 0.5], lift: 0.3 + 0.08 * S(t * 0.12 + p), lean: [0.12, 0] }),
  rise: (t) => { const k = ramp(t, 0, 16); return { R: mix3(RR, [0.8, 1.4, 0.3], k), L: mix3(RL, [-0.8, 1.4, 0.3], k), shift: [0, -3.2 * (1 - k), 0], free: true }; },
  sink: (t) => ({ R: [0.62, 1.95 + 0.1 * S(t * 0.6), 0.1], L: [-0.62, 1.95 - 0.1 * S(t * 0.6), 0.1], shift: [0, -0.075 * t, 0], free: true }),
  fall: (t) => { const y = Math.max(0, 5 - 0.045 * t * t), q = clamp((t - 10.5) / 5); return { R: [0.7, y > 0 ? 1.8 : mix(1.8, 0.3, q), 0.2], L: [-0.7, y > 0 ? 1.8 : mix(1.8, 0.3, q), 0.2], lift: y, dy: y > 0 ? 0 : -0.35 * S(Math.PI * clamp((t - 10.5) / 9)) }; },
  flyR: (t) => { const a = 0.28 * t + 0.03 * t * t; return { R: [0.6, 1.9, 0.2], L: [-0.6, 1.9, 0.2], shift: [0, 0.09 * t + 0.25 * up(t), -a], roll: -0.12 * t, free: true, lean: [0, 0] }; },
  flyL: (t) => { const a = 0.28 * t + 0.03 * t * t; return { R: [0.6, 1.9, 0.2], L: [-0.6, 1.9, 0.2], shift: [0, 0.09 * t + 0.25 * up(t), a], roll: 0.12 * t, free: true }; },
  dragR: (t) => ({ R: [0.95, 1.5, 0.3], L: [0.5, 1.6, 0.4], lean: [0, 0.5 * up(t)], shift: [0, 0, -0.012 * t * t], free: true }),
  sleep: (t) => ({ R: [0.3, 0.42, 0.5], L: [-0.3, 0.42, 0.5], lean: [0.05, 0.1], head: { tilt: 0.2 + 0.03 * S(t * 0.12), dy: 0.02 * S(t * 0.12) } }),
  vanish: () => ({ R: RR, L: RL }),   // not there any more (put a poof on the same word)
  cling: () => ({ R: RR, L: RL }),   // on the mast: its own pose below
};
const B = (ang: number, height: number) => ({ ang, height });
export const FACES: Record<string, Face> = {
  flat: { eyes: "line", mouth: "line", brows: B(0, 0.03), eyesY: 0.02 }, happy: { eyes: "arc", mouth: "smile", brows: B(0.12, 0.05), eyesY: 0.02 }, grin: { eyes: "arc", mouth: "laugh", mouthOpen: 0.9, brows: B(0.14, 0.05), eyesY: 0.02 },
  smirk: { eyes: "moon", lid: 0.38, mouth: "smirk", brows: B(-0.1, 0.04), eyesY: 0.03 }, angry: { eyes: "moon", lid: 0.55, mouth: "line", brows: B(-0.42, -0.02), eyesY: 0.03 }, furious: { eyes: "moon", lid: 0.5, mouth: "teeth", brows: B(-0.5, -0.03), eyesY: 0.03 },
  shock: { eyes: "O", mouth: "o", brows: B(0.2, 0.09), eyesY: 0.02 }, scared: { eyes: "O", mouth: "wavy", brows: B(0.3, 0.09), eyesY: 0.02 }, scream: { eyes: "O", mouth: "laugh", mouthOpen: 1, brows: B(0.3, 0.1), eyesY: 0 },
  sad: { eyes: "moon", lid: 0.5, mouth: "wavy", brows: B(0.32, 0.02), eyesY: 0.03 }, whistling: { eyes: "arc", mouth: "o", mouthScale: 0.75, brows: B(0.14, 0.06), eyesY: 0.02 }, ouch: { eyes: "chevron", mouth: "wavy", brows: B(0.2, 0.02), eyesY: 0.02 },
  curious: { eyes: "O", mouth: "line", mouthScale: 0.7, brows: B(0.1, 0.1), eyesY: 0 }, sly: { eyes: "moon", lid: 0.3, mouth: "smile", brows: B(-0.25, 0.03), eyesY: 0.03 }, tired: { eyes: "moon", lid: 0.7, mouth: "line", brows: B(0.2, 0.0), eyesY: 0.04 },
  asleep: { eyes: "line", mouth: "o", mouthScale: 0.5, brows: B(0.1, 0.02), eyesY: 0.05 }, proud: { eyes: "line", mouth: "smile", brows: B(-0.08, 0.07), eyesY: 0 },
};
const askAt = (k: Key, f: number, p: number): Ask => ACTIONS[k.act](Math.max(0, f - k.f + (k.cut && !["fall", "rise", "sneeze", "inhale", "blow", "faint", "faintL", "flyR", "flyL", "dragR", "spin", "sink", "punchL", "punchR", "throwL", "throwR"].includes(k.act) ? 9 : 0)), p);
const bl = (a = 0, b = 0, k: number) => mix(a, b, k);
const WALK = 0.055;   // metres a frame
export type State = { pose: Pose3; girth: number; key: Key; at: [number, number]; gone: boolean; roll: number };
/** the whole pose of one character at frame f, or null when its track has not begun */
export function stateAt(track: Key[], f: number, phase: number, words: W[], talking: boolean): State | null {
  let i = -1; for (let j = 0; j < track.length; j++) if (track[j].f <= f) i = j; if (i < 0) return null;
  const k = track[i]; if (k.act === "vanish" && (k.cut || f - k.f > 2)) return null; const prev = !k.cut && i > 0 ? track[i - 1] : null, q = prev ? ramp(f, k.f - 1, k.f + 6) : 1, A = askAt(k, f, phase), P = prev ? askAt(prev, f, phase) : A;
  let at = k.at, step = 0, dir = 0;
  if (k.walk && prev) { const d = Math.hypot(k.at[0] - prev.at[0], k.at[1] - prev.at[1]), n = Math.max(1, d / WALK), u = clamp((f - k.f) / n); at = [mix(prev.at[0], k.at[0], u), mix(prev.at[1], k.at[1], u)]; if (u < 1) { step = f - k.f; dir = Math.sign(k.at[1] - prev.at[1]); } }
  if (k.act === "cling") return { pose: cling(f, k), girth: 1, key: k, at, gone: false, roll: 0 };
  const walking = step > 0, g = CAM + mix(P.turn ?? 0, A.turn ?? 0, A.turn && Math.abs(A.turn) > 1 ? 1 : q) - (walking ? 0.55 * dir : 0), w = phase % 2 < 1 ? 1 : -1;
  const lift = bl(P.lift, A.lift, q), sh = mix3(P.shift ?? [0, 0, 0], A.shift ?? [0, 0, 0], q), dy = bl(P.dy, A.dy, q) + (walking ? 0.07 * Math.abs(S(step * 0.42)) : 0);
  const X = m2D(at[0]) + sh[0], Z = m2D(at[1]) + sh[2], c: V3 = local([X, 1.21 + dy + lift + sh[1], Z], g, 0.08 * w, 0, 0), floor: V3 = [X, 0.034 + lift + sh[1], Z];
  const FT = 0.45, FL = DIM.foot * S(FT), free = A.free && q > 0.3;
  let sup = { p: local(floor, g, 0.3 * w, 0, 0), heading: g - 0.6 * w, toe: 0 }, fr = { p: local(floor, g, -0.42 * w, FL, 0.22), heading: g + 0.55 * w, toe: FT };
  if (walking) { const s1 = S(step * 0.42); sup = { p: [floor[0], floor[1] + Math.max(0, 0.32 * Math.cos(step * 0.42)), floor[2] + 0.42 * s1], heading: g, toe: 0.2 }; fr = { p: [floor[0] + 0.1, floor[1] + Math.max(0, -0.32 * Math.cos(step * 0.42)), floor[2] - 0.42 * s1], heading: g, toe: 0.2 }; }
  const lean: [number, number] = [bl(P.lean?.[0], A.lean?.[0], q), bl(P.lean?.[1], A.lean?.[1], q)];
  if (free && !walking) { const lz = lean[1], hang = Math.abs(lz) > 0.8 ? [0.3, 0.05, -Math.sign(lz) * 1.15] : [0.1, -1.12, 0.1 * S(f * 0.8)];
    sup = { p: [c[0] + hang[0], Math.max(0.05 + sh[1], c[1] + hang[1]), c[2] + hang[2] + 0.18 * w], heading: g - 0.5 * w, toe: 0.3 }; fr = { p: [c[0] + hang[0] + 0.15, Math.max(0.05 + sh[1], c[1] + hang[1] + 0.12), c[2] + hang[2] - 0.22 * w], heading: g + 0.5 * w, toe: 0.3 }; }
  const dl = (r: number, u: number, fw: number): V3 => local([0, 0, 0], g, r, u, fw), br = 0.012 * S(f * 0.13 + phase * 2);
  const swing = walking ? 0.3 * S(step * 0.42) : 0, hr = mix3(P.R, A.R, q), hl = mix3(P.L, A.L, q);
  const seedB = Math.floor(phase * 17), blinks = [0, 1, 2, 3].map((j) => Math.floor(f / 97) * 97 + ((seedB + j * 71) % 260));
  let face: Face = { ...(q < 0.45 && prev ? FACES[prev.face] : FACES[k.face]), ...(A.face ?? {}) };
  if (q > 0.35 && q < 0.6 && prev && prev.face !== k.face) face.blink = 1; else if (!["line", "arc", "chevron"].includes(face.eyes)) face.blink = blinkAt(f, blinks);
  if (talking) { const s = talk(f, words); if (s.talking) face = { ...face, mouth: "talk", talk: s.mouth }; }
  const pose: Pose3 = { hips: c, turn: g, lean, head: { turn: g + bl(P.head?.turn, A.head?.turn, q), tilt: bl(P.head?.tilt, A.head?.tilt, q), dy: bl(P.head?.dy, A.head?.dy, q) + br }, footR: w > 0 ? sup : fr, footL: w > 0 ? fr : sup,
    kneePoleR: dl(0.55, 0, 0.7), kneePoleL: dl(-0.55, 0, 0.7), handR: local(c, g, hr[0], hr[1], hr[2] + swing), handL: local(c, g, hl[0], hl[1], hl[2] - swing), elbowPoleR: dl(1, -0.3, -0.3), elbowPoleL: dl(-1, -0.3, -0.3), face };
  const away = Math.abs(at[1] + sh[2] * 0.5) > 4.5 || sh[1] < -6;
  return { pose, girth: bl(P.girth ?? 1, A.girth ?? 1, q), key: k, at, gone: away, roll: bl(P.roll, A.roll, q) };
}
/** holding on to the mast in the gale, feet in the air like a flag */
function cling(f: number, key: Key): Pose3 {
  const t = f - key.f, MX = m2D(MAST[0]), k = ramp(t, 4, 14), fl = S(f * 0.9), g = CAM;
  const hips: V3 = [MX + 0.72, mix(1.2, 2.75, k) + 0.1 * fl * k, mix(-1.05, -2.3, k)], lean: [number, number] = [0, mix(0.22 + 0.05 * fl, 1.32 + 0.1 * S(f * 0.9 + 1), k)];
  const grip = (sd: number): V3 => [MX + 0.38, 2.3 + 0.22 * sd + 0.65 * k, -0.24], foot = (sd: number) => { const w = S(f * 0.9 - 1.6 + 0.8 * sd); return { p: mix3([hips[0] + 0.1, 0.034, -1.05 + 0.32 * sd - 0.2], [hips[0], hips[1] + 0.22 * w - 0.1 * sd, hips[2] - 1.22], k), heading: mix(g - 0.5 * sd, Math.PI, k), toe: 0.3 * k * w }; };
  return { hips, turn: g, lean, bend: [0, 0.1 * fl * k], footR: foot(-1), footL: foot(1), kneePoleR: [1, 0.4, 0], kneePoleL: [1, 0.4, 0], handR: grip(-1), handL: grip(1), elbowPoleR: [1, -0.5, 0], elbowPoleL: [1, -0.5, 0], head: { turn: CAM, tilt: 0 }, face: FACES[key.face] };
}
