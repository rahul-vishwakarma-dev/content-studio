// Oops Ahoy · THE ACTING: every pose is a pure function of the frame. Units: D (head widths) in the deck group. PI/2 = facing the bow = the camera.
import { local, DIM, type Pose3, type V3, type Face } from "../../kit/character/skeleton";
import { talk, blinkAt, ramp, mix, mix3, clamp } from "../../kit/character/motion";
import type { Style3 } from "../../kit/character/build";
import { CAPTAIN, CAPTAIN_BARE, SAILOR, COOK } from "./cast";
import { B, FRAMES, LINES, MAST, m2D, type W } from "./layout";

const CAM = Math.PI / 2;
const dl = (turn: number, r: number, u: number, f: number): V3 => local([0, 0, 0], turn, r, u, f);
const FREE_TOE = 0.45, FREE_TOE_LIFT = DIM.foot * Math.sin(FREE_TOE);
type Stance = { at: [number, number]; turn: number; weight?: 1 | -1; dy?: number; lean?: [number, number]; bend?: [number, number]; head?: Pose3["head"]; handR: V3; handL: V3; face: Face };
/** weight on one leg, the free foot open and on its toe (same stance as the kit's example); `at` in metres. A free hand sits at [right, up, front] from the hips */
function stance(o: Stance): Pose3 {
  const g = o.turn, w = o.weight ?? 1, dy = o.dy ?? 0, X = m2D(o.at[0]), Z = m2D(o.at[1]), c = local([X, 1.21 + dy, Z], g, 0.1 * w, 0, 0), floor: V3 = [X, 0.034 + Math.max(0, dy), Z];
  const sup = { p: local(floor, g, 0.3 * w, 0, 0), heading: g - 0.6 * w }, free = { p: local(floor, g, -0.42 * w, FREE_TOE_LIFT, 0.22), heading: g + 0.55 * w, toe: FREE_TOE };
  const kA = dl(g, 0.9 * w, 0, 0.45), kB = dl(g, -0.25 * w, 0, 1);
  return { hips: c, turn: g, lean: o.lean, bend: o.bend, head: o.head, footR: w > 0 ? sup : free, footL: w > 0 ? free : sup, kneePoleR: w > 0 ? kA : kB, kneePoleL: w > 0 ? kB : kA,
    handR: local(c, g, ...o.handR), handL: local(c, g, ...o.handL), elbowPoleR: dl(g, 1, -0.3, -0.3), elbowPoleL: dl(g, -1, -0.3, -0.3), face: o.face };
}
const speaking = (base: Face, f: number, ws: W[]): Face => { const s = talk(f, ws); return s.talking ? { ...base, mouth: "talk", talk: s.mouth } : base; };
const breathe = (f: number, p = 0) => 0.012 * Math.sin(f * 0.13 + p);
/** in over 5 f, held, out over 7 f */
const hold = (f: number, a: number, b: number) => ramp(f, a - 2, a + 3) * (1 - ramp(f, b, b + 7));

const SHOCK: Face = { eyes: "O", mouth: "o", brows: { ang: 0.2, height: 0.09 }, eyesY: 0.02 };
const ANGRY: Face = { eyes: "moon", lid: 0.55, mouth: "line", brows: { ang: -0.42, height: -0.02 }, eyesY: 0.03 };
const FLAT: Face = { eyes: "line", mouth: "line", brows: { ang: 0, height: 0.03 }, eyesY: 0.02 };
const WHISTLE: Face = { eyes: "arc", mouth: "o", mouthScale: 0.75, brows: { ang: 0.14, height: 0.06 }, eyesY: 0.02 };
const SOGGY: Face = { eyes: "moon", lid: 0.5, mouth: "wavy", brows: { ang: 0.28, height: 0.02 }, eyesY: 0.03 };
const REST_R: V3 = [0.56, 0.34, 0.12], REST_L: V3 = [-0.56, 0.34, 0.12], HIP_R: V3 = [0.5, 0.36, 0.1], HIP_L: V3 = [-0.5, 0.36, 0.1];

// ---------- the captain ----------
const CAP_A: [number, number] = [0.45, -0.52], CAP_B: [number, number] = [1.0, -0.52];
/** bean width: he fills with air and lets it all out */
export const girth = (f: number) => (f < B.inhale ? 1.16 : f < B.blow ? mix(1.16, 2.1, ramp(f, B.inhale, B.blow - 7)) : f < B.sky ? mix(2.1, 0.9, ramp(f, B.blow, B.blow + 20)) : 1.16);
export const captainStyle = (f: number): Style3 => (f >= B.coat ? CAPTAIN_BARE : { ...CAPTAIN.style, width: girth(f), hat: f >= B.hat ? null : CAPTAIN.style.hat });
export function captainPose(f: number): Pose3 {
  if (f < B.sea) {   // frozen: only a tremble
    const tr = 0.018 * Math.sin(f * 2.1);
    return stance({ at: CAP_A, turn: CAM, weight: -1, lean: [-0.06, -0.1], head: { turn: CAM + 0.3, tilt: tr }, handR: [0.66, 1.22 + tr, 0.35], handL: [-0.66, 1.22 - tr, 0.35], face: { ...SHOCK, mouth: "wavy" } });
  }
  if (f < B.two) return stance({ at: CAP_A, turn: CAM, handR: HIP_R, handL: HIP_L, face: FLAT });
  if (f < B.close) {   // leans in, one finger up; then the breeze lifts his hat
    const l = ramp(f, B.two + 4, B.two + 12) * (1 - ramp(f, B.whistle, B.whistle + 8)), p = hold(f, B.again, B.whistle - 2), t = f - B.breeze - 8, h = clamp(t / 16);
    let face: Face = f < B.whistle ? { ...ANGRY, brows: { ang: -0.25, height: 0.02 } } : f < B.breeze + 8 ? { ...ANGRY, eyes: "moon", lid: 0.35 } : t < 22 ? { ...FLAT, eyes: "O", eyesY: -0.05, brows: { ang: 0.1, height: 0.1 } } : ANGRY;
    face = speaking({ ...face, blink: blinkAt(f, [B.two + 9]) }, f, LINES[4].words);
    return stance({ at: CAP_B, turn: CAM + 0.12, weight: 1, lean: [0.05, 0.3 * l], head: { turn: CAM + 0.5 * l, tilt: 0.06 * l + breathe(f), hatY: 2.0 * h * (1 - h), hatTilt: 0.5 * Math.sin(Math.PI * h) },
      handR: HIP_R, handL: mix3(HIP_L, [-0.72, 1.3 + 0.05 * Math.sin(f * 0.7), 0.5], p), face });
  }
  if (f < B.nothing) {
    const say = hold(f, B.close + 3, B.watch - 3), me = hold(f, B.watch, B.inhale), i = ramp(f, B.inhale, B.blow - 7), b = ramp(f, B.blow - 3, B.blow + 1), c = i * (1 - b), wob = f > B.blow - 14 && f < B.blow ? 0.03 * Math.sin(f * 2.4) : 0;
    let face: Face = f < B.inhale ? speaking({ ...ANGRY, brows: { ang: -0.3, height: 0.03 } }, f, LINES[6].words) : f < B.blow - 2 ? (i < 0.45 ? { ...SHOCK, mouthScale: 0.8 } : { eyes: "O", mouth: "line", mouthScale: 0.6, brows: { ang: -0.25, height: 0.08 }, eyesY: 0 })
      : f < B.blow + 22 ? { eyes: "chevron", mouth: "o", mouthScale: 1.5, brows: { ang: -0.3, height: 0.02 }, eyesY: 0 } : { ...FLAT, mouth: "o", mouthScale: 0.6 };
    const out: V3 = [0.98, 0.95, 0.15], back: V3 = [0.75, 0.6, -0.4];
    const R = mix3(mix3(mix3(HIP_R, [1.0, 0.95, 0.45], say), [0.18, 0.72, 0.62], me), out, i), L = mix3(HIP_L, [-out[0], out[1], out[2]], i);
    return stance({ at: CAP_B, turn: CAM, weight: 1, lean: [-0.22 * c + 0.34 * b * (1 - ramp(f, B.blow + 20, B.blow + 30)), wob], dy: 0.05 * c, head: { turn: CAM + 0.1 * say, tilt: 0.05 * me + wob, dy: 0.08 * c },
      handR: mix3(R, back, b), handL: mix3(L, [-back[0], back[1], back[2]], b), face });
  }
  if (f < B.sky) return stance({ at: CAP_B, turn: CAM, weight: 1, lean: [0.1, 0], head: { turn: CAM, tilt: 0.05 + breathe(f), dy: -0.03 }, handR: [0.5, 0.1, 0.12], handL: [-0.5, 0.1, 0.12], face: { ...FLAT, blink: blinkAt(f, [B.nothing + 9, B.nothing + 15, B.sky - 10]) } });
  if (f < B.storm) { const u = ramp(f, B.sky + 6, B.sky + 12), z = ramp(f, B.dark, B.dark + 3);
    return stance({ at: CAP_B, turn: CAM, weight: 1, lean: [-0.12 * u, -0.05 * z], head: { turn: CAM, tilt: 0.03 * Math.sin(f * 1.9) * z, faceY: 0 }, handR: mix3([0.5, 0.1, 0.12], [0.7, 1.25, 0.3], z), handL: mix3([-0.5, 0.1, 0.12], [-0.7, 1.25, 0.3], z), face: z > 0.3 ? SHOCK : { ...FLAT, eyes: "O", eyesY: -0.06 } }); }
  if (f < B.cook) {   // holding on to the mast: first his feet are on the deck, then he is a flag, then he is gone
    const g = CAM, MX = m2D(MAST[0]), k = ramp(f, B.lift, B.lift + 9), t = Math.max(0, f - B.gone), fl = Math.sin(f * 0.9), away = 0.28 * t + 0.03 * t * t;
    const hips: V3 = [MX + 0.72, mix(1.2, 2.85, k) + 0.1 * fl * k + 0.07 * t, mix(-1.05, -2.3, k) - away], lean: [number, number] = [0, mix(0.22 + 0.05 * fl, 1.32 + 0.1 * Math.sin(f * 0.9 + 1), k) + 0.22 * t];
    const grip = (sd: 1 | -1): V3 => [MX + 0.38, 2.3 + 0.22 * sd + mix(0, 0.65, k) + 0.07 * t, -0.24 - away];
    const foot = (sd: 1 | -1) => { const w = Math.sin(f * 0.9 - 1.6 + 0.8 * sd); return { p: mix3([hips[0] + 0.1, 0.034, -1.05 + 0.32 * sd - 0.2], [hips[0], hips[1] + 0.22 * w - 0.1 * sd, hips[2] - 1.22], k), heading: mix(g - 0.5 * sd, Math.PI, k), toe: 0.3 * k * w }; };
    const face: Face = f < B.hat - 2 ? { eyes: "chevron", mouth: "wavy", brows: { ang: 0.2, height: 0.02 } } : f < B.lift ? SHOCK : { eyes: "O", mouth: "laugh", mouthOpen: 1, brows: { ang: 0.3, height: 0.1 } };
    return { hips, turn: g, lean, bend: [0, 0.1 * fl * k], footR: foot(-1), footL: foot(1), kneePoleR: mix3(dl(g, 0.3, 0, 1), [1, 0.4, 0], k), kneePoleL: mix3(dl(g, -0.3, 0, 1), [1, 0.4, 0], k),
      handR: grip(-1), handL: grip(1), elbowPoleR: [1, -0.5, 0], elbowPoleL: [1, -0.5, 0], head: { turn: CAM, tilt: 0 }, face };
  }
  const glare = f >= B.stop, up = ramp(f, B.stop + 14, B.stop + 20);
  return glare ? stance({ at: [0.72, -0.62], turn: CAM + 0.2, weight: 1, lean: [0.12 * up, 0.12 * up], head: { turn: CAM + 0.5 * up, tilt: 0.05 * up }, handR: HIP_R, handL: HIP_L, face: up > 0.4 ? ANGRY : { ...FLAT, eyes: "O" } })
    : stance({ at: [0.1, -0.78], turn: CAM, weight: -1, lean: [0.14, 0], head: { turn: CAM + 0.2, tilt: 0.08 + breathe(f), dy: -0.04 }, handR: [0.48, 0.08, 0.15], handL: [-0.48, 0.08, 0.15], face: { ...SOGGY, blink: blinkAt(f, [B.cook + 26, B.cook + 80]) } });
}

// ---------- the sailor ----------
export function sailorPose(f: number): Pose3 {
  const bob = 0.07 * Math.sin(f * 0.42);
  if (f < B.sea) {   // whistling without a care; then he notices the captain
    const n = f >= B.froze + 8, up = ramp(f, B.wake - 4, B.wake + 2);
    return stance({ at: [1.55, 0.42], turn: CAM + 0.05, weight: 1, lean: [0, 0.04], head: { turn: CAM - (n ? 0.45 : 0.1), tilt: n ? 0.02 : bob, dy: breathe(f, 1) }, handR: HIP_R, handL: mix3(HIP_L, [-0.75, 1.0, 0.5], up),
      face: n ? { ...FLAT, eyes: f < B.wake ? "O" : "moon", lid: 0.35, mouth: "smirk", blink: blinkAt(f, [B.froze + 12]) } : WHISTLE });
  }
  if (f < B.two) return stance({ at: [1.3, 0.42], turn: CAM, handR: HIP_R, handL: HIP_L, face: FLAT });
  if (f < B.close) { const wh = f >= B.whistle, l = ramp(f, B.two + 6, B.two + 13) * (1 - ramp(f, B.whistle, B.whistle + 6));
    return stance({ at: [1.05, 0.5], turn: CAM, weight: 1, lean: [0, 0.14 * l], head: { turn: CAM - 0.4 * l, tilt: wh ? bob : -0.05 * l, dy: breathe(f, 1) }, handR: mix3(HIP_R, [0.62, 1.15, 0.4], l), handL: HIP_L, face: wh ? (f < B.breeze + 14 ? WHISTLE : { ...SAILOR.face, mouthOpen: 0.6 }) : { ...SHOCK, mouth: "line" } }); }
  if (f < B.sky) { const sh = f < B.nothing ? 0 : ramp(f, B.nothing + 20, B.nothing + 26);
    return stance({ at: [1.05, 0.5], turn: CAM, weight: 1, head: { turn: CAM - 0.45, tilt: 0.02, dy: breathe(f, 1) }, handR: mix3(REST_R, [0.95, 0.78, 0.35], sh), handL: mix3(REST_L, [-0.95, 0.78, 0.35], sh), face: { ...FLAT, eyes: "moon", lid: 0.4, mouth: sh > 0.5 ? "smirk" : "line", blink: blinkAt(f, [B.nothing + 12]) } }); }
  if (f < B.storm) { const z = ramp(f, B.dark + 3, B.dark + 7);
    return stance({ at: [1.05, 0.5], turn: CAM, weight: 1, lean: [-0.1 * z, 0.05 * z], head: { turn: CAM, tilt: -0.03 * Math.sin(f * 1.7) * z }, handR: mix3(REST_R, [0.68, 1.25, 0.3], z), handL: mix3(REST_L, [-0.68, 1.25, 0.3], z), face: z > 0.3 ? { ...SHOCK, mouth: "wavy" } : { ...FLAT, eyes: "O", eyesY: -0.06 } }); }
  if (f < B.cook) { const fl = 0.04 * Math.sin(f * 1.1), g = ramp(f, B.gone + 1, B.gone + 5);   // bandana held down with one hand; the other reaches after the captain
    return stance({ at: [0.15, 0.45], turn: CAM, weight: 1, lean: [0, 0.3 + fl], head: { turn: CAM - 0.5 * g, tilt: -0.08 }, handL: [-0.42, 1.78, 0.3], handR: mix3([0.7, 0.55, 0.3], [1.02, 1.15, 0.3], g), face: g > 0.3 ? SHOCK : { eyes: "chevron", mouth: "wavy", brows: { ang: 0.2, height: 0.02 } } }); }
  const glare = f >= B.stop, up = ramp(f, B.stop + 17, B.stop + 23);
  return glare ? stance({ at: [0.72, 0.86], turn: CAM - 0.2, weight: -1, lean: [0.12 * up, -0.12 * up], head: { turn: CAM - 0.5 * up, tilt: -0.05 * up }, handR: HIP_R, handL: HIP_L, face: up > 0.4 ? ANGRY : { ...FLAT, eyes: "O" } })
    : stance({ at: [0.1, 0.82], turn: CAM, weight: 1, lean: [0.12, 0], head: { turn: CAM - 0.2, tilt: -0.08 + breathe(f, 2), dy: -0.04 }, handR: [0.48, 0.08, 0.15], handL: [-0.48, 0.08, 0.15], face: { ...SOGGY, blink: blinkAt(f, [B.cook + 40, B.cook + 100]) } });
}

// ---------- the cook ----------
export const COOK_AT: [number, number] = [1.45, 0.1];
export function cookPose(f: number): Pose3 {
  const bob = 0.08 * Math.sin(f * 0.42), stir = f * 0.3;
  if (f < B.stop) { const peek = f > B.roast - 6 ? 0.55 : 0;   // the ladle beats time; at "your dinner" his eyes slide to the roast
    return stance({ at: COOK_AT, turn: CAM, weight: 1, lean: [0, 0.03], head: { turn: CAM - peek, tilt: bob, dy: breathe(f, 1) }, handR: [0.78, 0.75, 0.42], handL: [-0.82, 1.12 + 0.12 * Math.sin(stir), 0.4],
      face: { ...WHISTLE, ...(peek ? { eyes: "moon" as const, lid: 0.35 } : {}) } }); }
  const caught = f >= B.stop + 22, again = f >= B.again2, bite = Math.sin(f * 0.75);
  return stance({ at: COOK_AT, turn: CAM, weight: 1, head: { turn: CAM + (caught && !again ? 0.3 * Math.sign(Math.sin((f - B.stop) * 0.13)) : 0), tilt: again ? bob : 0, dy: caught ? 0 : 0.02 * bite }, handR: again ? [0.5, 0.3, -0.35] : [0.36, 0.5, 0.66], handL: HIP_L,
    face: again ? WHISTLE : caught ? { eyes: "O", mouth: "wavy", brows: { ang: 0.2, height: 0.1 }, eyesY: 0.01 } : { eyes: "arc", mouth: bite > 0 ? "line" : "smile", mouthScale: bite > 0 ? 0.7 : 1.1, brows: { ang: 0.1, height: 0.04 } } });
}
/** who is on stage at frame f */
export const cast = (f: number): { id: string; pose: Pose3; style: Style3 }[] => [{ id: "captain", pose: captainPose(f), style: captainStyle(f) }, { id: "sailor", pose: sailorPose(f), style: SAILOR.style }, ...(f >= B.cook ? [{ id: "cook", pose: cookPose(f), style: COOK.style }] : [])];

// ---------- music notes and loose things (positions in D) ----------
export type Loose = { p: V3; r: number; s: number; c: number };
/** a stream of notes from a mouth: one every `gap` f between a and b, rising and swaying for 42 f */
const stream = (f: number, a: number, b: number, p: V3, dz: number, gap = 11): Loose[] => { const out: Loose[] = []; for (let n = 0, s = a; s < b; n++, s += gap) { const t = f - s; if (t < 0 || t > 42) continue; const q = t / 42;
  out.push({ p: [p[0] + 0.25 * q, p[1] + 0.25 + 1.45 * q, p[2] + dz * (0.55 + 0.75 * Math.sqrt(q)) + 0.14 * Math.sin(t * 0.25 + n)], r: 0.3 * Math.sin(t * 0.2 + n * 2), s: Math.min(1, t / 5 + 0.25) * Math.min(1, (42 - t) / 7) * 1.15, c: n % 3 }); } return out; };
const mouth = (at: [number, number]): V3 => [m2D(at[0]) + 0.7, 2.5, m2D(at[1])];
const cookMouth: V3 = [m2D(COOK_AT[0]) + 0.7, 2.95, m2D(COOK_AT[1]) + 0.15];
export function notesAt(f: number): Loose[] {
  if (f < B.sea) return stream(f, -39, B.froze + 6, mouth([1.55, 0.42]), -1.15, 13);
  if (f >= B.whistle && f < B.close) return stream(f, B.whistle + 2, B.breeze + 12, mouth([1.05, 0.5]), 1);
  if (f >= B.blow && f < B.nothing) return Array.from({ length: 12 }, (_, i) => { const t = Math.max(0, f - B.blow - 1 - (i % 4)), a = (i / 12) * 2 * Math.PI + 0.3, r = 2.6 * (1 - Math.exp(-t / 9)); const m = mouth([1.0, -0.52]);
    return { p: [m[0] + 0.9 * (1 - Math.exp(-t / 9)), m[1] + r * Math.sin(a) * 0.95 + 0.1, m[2] + r * Math.cos(a) * 0.62] as V3, r: 0.4 * Math.sin(t * 0.3 + i), s: Math.min(1.35, t / 4) * clamp((34 - t) / 8), c: i % 3 }; }).filter((n) => n.s > 0.02);
  if (f >= B.nothing && f < B.sky) { const t = f - B.nothing - 5, m = mouth([1.0, -0.52]); if (t < 0) return []; const q = clamp(t / 13), y = mix(m[1], 0.22, q * q);   // one last note drops on the deck
    return [{ p: [m[0] + 0.2 * q, y, m[2] + 0.35 * q], r: 1.45 * q, s: 1, c: 1 }]; }
  if (f >= B.cook && f < B.stop) return stream(f, B.cook - 30, B.stop, cookMouth, 0.8, 13);
  if (f >= B.again2) return stream(f, B.again2, FRAMES, cookMouth, 0.8, 10);
  return [];
}
/** a thing torn off by the wind (hat, coat): from p0 away to screen right */
export const blown = (f: number, a: number, p0: V3): { p: V3; spin: number } | null => { const t = f - a; if (t < 0 || t > 40) return null; return { p: [p0[0] + 0.05 * t, p0[1] + 0.09 * t - 0.002 * t * t, p0[2] - 0.05 * t - 0.0055 * t * t], spin: 0.33 * t }; };
