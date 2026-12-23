// Kela Ashubh · THE ACTING: every pose is a pure function of the frame. Units: D (head widths) in the deck group. PI/2 = facing the bow = the camera.
import { local, DIM, type Pose3, type V3, type Face } from "../../kit/character/skeleton";
import { stepWalk, talk, blinkAt, faceChange, ramp, mix, mix3, clamp, type StepPlan } from "../../kit/character/motion";
import { CAPTAIN, SAILOR } from "./cast";
import { SAILOR_AT, CAP_FROM, PEEL_AT, B, LINES, m2D, type W } from "./layout";

const D2 = (p: [number, number]): [number, number] => [m2D(p[0]), m2D(p[1])];
const CAM = Math.PI / 2;
const dl = (turn: number, r: number, u: number, f: number): V3 => local([0, 0, 0], turn, r, u, f);
const FREE_TOE = 0.45, FREE_TOE_LIFT = DIM.foot * Math.sin(FREE_TOE);
type Stance = { at: [number, number]; turn: number; weight?: 1 | -1; dy?: number; lean?: [number, number]; bend?: [number, number]; head?: Pose3["head"]; handR: V3; handL: V3; face: Face };
/** weight on one leg, the free foot open and on its toe (same stance as the kit's example) */
function stance(o: Stance): Pose3 {
  const g = o.turn, w = o.weight ?? 1, dy = o.dy ?? 0, c = local([o.at[0], 1.21 + dy, o.at[1]], g, 0.1 * w, 0, 0), floor: V3 = [o.at[0], 0.034 + Math.max(0, dy), o.at[1]];
  const sup = { p: local(floor, g, 0.3 * w, 0, 0), heading: g - 0.6 * w }, free = { p: local(floor, g, -0.42 * w, FREE_TOE_LIFT, 0.22), heading: g + 0.55 * w, toe: FREE_TOE };
  const kA = dl(g, 0.9 * w, 0, 0.45), kB = dl(g, -0.25 * w, 0, 1);
  return { hips: c, turn: g, lean: o.lean, bend: o.bend, head: o.head, footR: w > 0 ? sup : free, footL: w > 0 ? free : sup, kneePoleR: w > 0 ? kA : kB, kneePoleL: w > 0 ? kB : kA,
    handR: local(c, g, ...o.handR), handL: local(c, g, ...o.handL), elbowPoleR: dl(g, 1, -0.3, -0.3), elbowPoleL: dl(g, -1, -0.3, -0.3), face: o.face };
}
/** mouth from the word times; the Hindi words carry a roman spelling `r` for the mouth shapes */
const speaking = (base: Face, f: number, ws: W[]): Face => { const s = talk(f, ws.map((w) => ({ t: w.r, f0: w.f0, f1: w.f1 }))); return s.talking ? { ...base, mouth: "talk", talk: s.mouth } : base; };
const breathe = (f: number, p = 0) => 0.012 * Math.sin(f * 0.13 + p);

// ---------- the captain ----------
const FROM = D2(CAP_FROM), PEEL = D2(PEEL_AT), HEAD = Math.atan2(PEEL[0] - FROM[0], PEEL[1] - FROM[1]), DIST = Math.hypot(PEEL[0] - FROM[0], PEEL[1] - FROM[1]);
export const STEPS = 3;
export const CAP_WALK: StepPlan = { f0: B.walk, origin: FROM, heading: HEAD, L: (DIST - 0.14) / (STEPS - 1), width: 0.17, steps: STEPS, height: 1.21, drop: 0.16 };
const ANGRY: Face = { eyes: "moon", lid: 0.55, mouth: "line", brows: { ang: -0.42, height: -0.02 }, eyesY: 0.03 };
const SHOCK: Face = { eyes: "O", mouth: "o", brows: { ang: 0.2, height: 0.09 }, eyesY: 0.02 };
const SIT_Y = 0.37;
export function captainPose(f: number): Pose3 {
  if (f < B.walk) {
    const see = ramp(f, B.notice - 2, B.notice + 6), a = ramp(f, B.point - 8, B.point), s = ramp(f, B.point, B.point + 4), r = ramp(f, B.cutC, B.cutC + 10), shout = f >= B.cutB - 4 && f < B.cutC;
    let face: Face = f < B.notice - 4 ? CAPTAIN.face : faceChange(CAPTAIN.face, SHOCK, clamp((f - B.notice + 4) / 9));
    if (f >= B.cutB - 4) face = ANGRY;
    face = speaking({ ...face, blink: blinkAt(f, [22, B.cutC + 20, B.cutC + 60]) }, f, shout ? LINES[1].slice(1) : []);
    const rest: V3 = [0.56, 0.36, 0.12], back: V3 = [0.42, 0.95, -0.25], out: V3 = [1.02, 1.12, 0.45];
    const pop = shout ? 0.05 * Math.sin(Math.PI * clamp((f - B.point) / 8)) : 0;
    return stance({ at: FROM, turn: CAM - 0.2, weight: -1, lean: [0.12 * s * (1 - r), 0.1 * s * (1 - r)], bend: [0, 0.03],
      head: { turn: mix(CAM + 0.35, CAM - 0.55, see), tilt: 0.05 * see + breathe(f), dy: pop }, handR: mix3(mix3(mix3(rest, back, a), out, s), rest, r), handL: [-0.5, 0.34, 0.12], face });
  }
  if (f < B.contact) {
    const w = stepWalk(CAP_WALK, f), sw = 0.34 * w.forwardR;
    return { hips: w.hips, turn: HEAD, lean: [0.1, 0], footR: w.footR, footL: w.footL, handR: local(w.hips, HEAD, 0.55, 0.42, 0.12 - sw), handL: local(w.hips, HEAD, -0.55, 0.42, 0.12 + sw),
      elbowPoleR: dl(HEAD, 1, -0.3, -0.4), elbowPoleL: dl(HEAD, -1, -0.3, -0.4), kneePoleR: dl(HEAD, 0.2, 0, 1), kneePoleL: dl(HEAD, -0.2, 0, 1), head: { turn: CAM - 0.35, tilt: 0.05 }, face: ANGRY };
  }
  // the slip: feet shoot forward and up, the body goes back, he lands sitting; one small bounce
  const t = f - B.contact, N = B.impact - B.contact, q = clamp(t / N), a = f - B.impact, g = HEAD - 0.45 * ramp(t, 0, N);
  const y = a < 0 ? 1.2 + 2.2 * q - (1.2 + 2.2 - SIT_Y) * q * q : SIT_Y + (a < 8 ? 0.16 * Math.sin((Math.PI * a) / 8) : 0);
  const x = 0.55 * q, hips: V3 = [PEEL[0] + Math.sin(HEAD) * (x - 0.35), y, PEEL[1] + Math.cos(HEAD) * (x - 0.35)];
  const tip = a < 0 ? 1.15 * Math.sin((Math.PI / 2) * clamp(q * 1.25)) : mix(1.0, 0.16, ramp(a, 0, 7)), sit = ramp(t, N - 3, N + 5), flail = Math.sin(t * 1.3);
  const foot = (sd: 1 | -1) => ({ p: mix3(local(hips, g, 0.24 * sd, 0.42 + 0.14 * sd * flail, 0.98), ([...[local([hips[0], 0, hips[2]], g, 0.34 * sd, 0.13, 1.12)]][0]) as V3, sit), heading: g + -0.35 * sd, toe: -1.0 });
  const f0R = local([hips[0], 0.05, hips[2]], HEAD, 0.17, 0, 0.35), start = 1 - ramp(t, 0, 4), fR = foot(1), fL = foot(-1);
  const talkK = ramp(f, B.say - 7, B.say), shake = Math.sin(f * 0.9) * 0.05 * talkK;
  let face: Face = a < 0 ? SHOCK : a < 14 ? { eyes: "chevron", mouth: "wavy", brows: { ang: 0.2, height: 0.03 }, eyesY: 0.02 } : { eyes: "ring", mouth: "wavy", brows: { ang: 0.18, height: 0.05 }, eyesY: 0.02 };
  if (f >= B.say - 3) face = speaking(ANGRY, f, LINES[3]);
  const air = (sd: 1 | -1): V3 => local(hips, g, 0.8 * sd, 1.35 + 0.25 * flail * sd, 0.15), rest = (sd: 1 | -1): V3 => local(hips, g, 0.62 * sd, -SIT_Y + 0.1, -0.12);
  const finger = local(hips, g, 1.0, 1.42 + shake, 0.4), hatUp = clamp(t / (N + 12));
  return { hips, turn: g, lean: [-Math.sin(g) * tip, -Math.cos(g) * tip], bend: [0.05 * sit, 0], footR: { ...fR, p: mix3(fR.p, f0R, start) }, footL: { ...fL, p: mix3(fL.p, local([hips[0], 0.05, hips[2]], HEAD, -0.17, 0, -0.1), start) },
    kneePoleR: dl(g, 0.3, 1, 0.3), kneePoleL: dl(g, -0.3, 1, 0.3), handR: mix3(mix3(air(1), rest(1), sit), finger, talkK), handL: mix3(air(-1), rest(-1), sit), elbowPoleR: dl(g, 1, -0.4, -0.2), elbowPoleL: dl(g, -1, 0.1, -0.6),
    head: { turn: mix(CAM, CAM - 0.55, talkK), tilt: a > 0 ? 0.12 * Math.sin(a * 0.35) * (1 - talkK) + 0.04 * Math.sin(f * 0.8) * talkK : 0, hatY: 4.6 * hatUp * (1 - hatUp), hatTilt: 0.32 * ramp(t, 4, N + 12) }, face };
}

// ---------- the sailor and his banana ----------
const S = D2(SAILOR_AT);
const HAPPY = SAILOR.face, CHEW: Face = { eyes: "arc", mouth: "smile", brows: { ang: 0.1, height: 0.03 }, eyesY: 0.02 };
/** worked out for a right-handed sailor, then mirrored at the end: the banana hand is his LEFT one, so the banana sits between the two faces */
export function sailorPose(f: number): Pose3 {
  const eating = f >= B.cutC && f < B.toss - 8, after = f >= B.contact;
  let handR: V3 = [0.72, 1.36 + 0.03 * Math.sin(f * 0.35), 0.42], handL: V3 = [-0.52, 0.36, 0.14], face: Face = HAPPY, tilt = 0.06 * Math.sin(f * 0.16), turn = CAM + 0.1, dy = 0, look = CAM - 0.1, lean: [number, number] = [0, 0.05];
  if (f >= B.cutC && f < B.contact) {
    const near = Math.max(...B.bites.map((b) => Math.max(0, 1 - Math.abs(f - b) / 5)));
    const away: V3 = [0.5, 0.92, 0.66], mouth: V3 = [0.2, 0.86, 0.82], wind: V3 = [0.75, 0.7, 0.35], thrown: V3 = [0.15, 1.85, -0.2];
    handR = mix3(away, mouth, near); const since = Math.min(...B.bites.map((b) => (f >= b ? f - b : 99)));
    face = near > 0.45 ? { ...HAPPY, eyes: "arc", mouthOpen: 1 } : since < 30 ? { ...CHEW, mouth: f % 6 < 3 ? "line" : "smile", mouthScale: f % 6 < 3 ? 0.7 : 1.1 } : CHEW;
    handR = mix3(mix3(handR, wind, ramp(f, B.toss - 9, B.toss - 3)), thrown, ramp(f, B.toss - 3, B.toss + 1)); handR = mix3(handR, [0.56, 0.34, 0.12], ramp(f, B.toss + 5, B.toss + 14));
    if (f >= B.toss - 8) face = CHEW; tilt = 0.1 * near + 0.03 * Math.sin(f * 0.3); lean = [0.06 * near, 0]; look = CAM;
  } else if (after) {
    const t = f - B.contact, j = f - B.impact, sh = ramp(f, B.say + 14, B.say + 22);
    dy = j >= 0 && j < 10 ? 0.22 * Math.sin((Math.PI * j) / 10) : 0; look = CAM + 0.6;
    face = f < B.say + 10 ? SHOCK : faceChange(SHOCK, { ...CHEW, brows: { ang: 0.24, height: 0.07 } }, clamp((f - B.say - 10) / 9)); face = { ...face, blink: Math.max(face.blink ?? 0, blinkAt(f, [B.say + 30])) };
    const up = ramp(t, 2, 8); handR = mix3(mix3([0.56, 0.34, 0.12], [0.62, 1.2, 0.3], up), [0.95, 0.78, 0.35], sh); handL = mix3(mix3([-0.56, 0.34, 0.12], [-0.62, 1.2, 0.3], up), [-0.95, 0.78, 0.35], sh);
    lean = [-0.05 * up, 0.12 * up * (1 - sh)]; tilt = 0.1 * sh; if (sh > 0) look = mix(CAM + 0.6, CAM, sh);
  }
  return stance({ at: S, turn, weight: 1, dy, lean, bend: [0, 0.02], head: { turn: look, tilt, dy: breathe(f, 1) + (eating && f % 6 < 3 ? -0.012 : 0) }, handR: [-handL[0], handL[1], handL[2]], handL: [-handR[0], handR[1], handR[2]], face: { ...face, blink: Math.max(face.blink ?? 0, blinkAt(f, [44, B.cutC + 48])) } });
}
/** how much flesh is left (1 → 0 in three bites) */
export const left = (f: number) => 1 - B.bites.filter((b) => f >= b).length / 3;
/** the thrown peel: a ballistic arc from the hand to its mark on the deck, with 2 turns; then it lies still until the boot sends it off */
export function peelAt(f: number): { p: V3; spin: number; air: boolean } | null {
  if (f < B.toss + 1) return null;
  const rel = sailorPose(B.toss + 1).handL, to: V3 = [PEEL[0], 0.05, PEEL[1]], q = clamp((f - B.toss - 1) / (B.land - B.toss - 1));
  if (f >= B.contact) { const t = (f - B.contact) / 24, k = clamp(t); return { p: [PEEL[0] + 0.9 * k, 0.05 + 3.2 * k * (1 - k), PEEL[1] - 1.5 * k], spin: 9 * k, air: k < 1 }; }
  return { p: [mix(rel[0], to[0], q), mix(rel[1], to[1], q) + 3.0 * q * (1 - q), mix(rel[2], to[2], q)], spin: 4 * Math.PI * (1 - q), air: q < 1 };
}
export const CAST = [{ id: "captain", pose: captainPose, style: CAPTAIN.style }, { id: "sailor", pose: sailorPose, style: SAILOR.style }];
