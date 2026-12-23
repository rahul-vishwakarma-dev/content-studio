// Kela Ashubh · LAYOUT: where and when, as plain numbers (read by the scene and by checks.ts). Metres on the deck: x = bow (towards the camera), y = up, z = starboard (screen left).
// All timing hangs from timeline.json, which sound.py writes from the real voice.
import T from "./timeline.json";
export const FPS = 30, FRAMES = T.frames, WIDTH = 1080, HEIGHT = 1920;
export const D_SCALE = 0.5;
export const m2D = (m: number) => m / D_SCALE;
export type W = { t: string; r: string; f0: number; f1: number };
export const LINES = T.lines as W[][];
const w = (l: number, i: number) => LINES[l][i];

export const BARREL = { at: [-0.35, 1.3] as [number, number], height: 0.9 };
export const barrelRadius = (y: number, H = BARREL.height) => { const u = Math.min(0.5, Math.max(-0.5, y / H - 0.5)), R = H * 0.34; return R * (1 - 0.56 * u * u); };
export const barrelLid = (H = BARREL.height) => H - 0.015;
export const barrelLidRadius = (H = BARREL.height) => barrelRadius(H, H) * 0.85;

export const SAILOR_AT: [number, number] = [1.3, 0.46];
export const CAP_FROM: [number, number] = [0.35, -0.86];
export const PEEL_AT: [number, number] = [1.42, -0.46];

export const B = {
  notice: w(0, 7).f0,                 // "अशुभ": the captain sees the banana
  cutB: w(1, 0).f0 - 2, point: w(1, 2).f0,
  cutC: w(2, 0).f0 - 2, bites: [w(2, 0).f0 + 4, w(2, 1).f0 + 3, w(2, 2).f0 + 3], toss: w(2, 4).f0 + 2, land: w(2, 6).f1,
  cutD: w(2, 7).f1 + 3,
  walk: w(2, 7).f1 - 1,
  contact: T.contact,                 // the boot meets the peel (walk + 3 steps)
  impact: T.impact,                   // the captain hits the deck
  say: w(3, 0).f0,
};
export const CUTS = [B.cutB, B.cutC, B.cutD, B.contact];

export type Shot = { pos: [number, number, number]; target: [number, number, number]; fov: number; roll: number };
const cl = (x: number) => Math.min(1, Math.max(0, x)), sm = (x: number) => { const t = cl(x); return t * t * (3 - 2 * t); };
const l3 = (a: number[], b: number[], t: number) => [0, 1, 2].map((i) => a[i] + (b[i] - a[i]) * t) as [number, number, number];
export const cam = (F: number): Shot => {
  if (F < B.cutB) {   // hook: the banana and his grin, then a pull-back that finds the captain
    const k = 1 - Math.pow(1 - cl((F + 3) / 30), 3), d = F / B.cutB;
    return { pos: l3(l3([3.1, 1.5, 0.75], [4.75, 1.3, 0.5], k), [4.4, 1.3, 0.3], sm(d) * k), target: l3([1.3, 1.38, 0.52], [0.9, 1.08, -0.1], k), fov: 50, roll: 0 };
  }
  if (F < B.cutC) {   // captain, low angle, push in
    const k = (F - B.cutB) / (B.cutC - B.cutB);
    return { pos: l3([2.95, 0.95, -0.35], [2.3, 0.98, -0.5], k), target: l3([0.35, 1.18, -0.72], [0.35, 1.22, -0.78], k), fov: 50, roll: -2 + 3 * k };
  }
  if (F < B.cutD) {   // the sailor eats and throws the peel
    const k = (F - B.cutC) / (B.cutD - B.cutC);
    return { pos: l3([4.0, 1.3, 0.75], [4.3, 1.25, 0.2], k), target: l3([1.2, 1.12, 0.36], [1.15, 0.9, -0.05], sm(k)), fov: 46, roll: 0 };
  }
  if (F < B.contact) {   // at deck height behind the peel: the captain comes
    const k = (F - B.cutD) / (B.contact - B.cutD);
    return { pos: l3([2.75, 0.2, -0.2], [2.55, 0.22, -0.28], k), target: l3([1.2, 0.62, -0.56], [1.2, 0.72, -0.52], k), fov: 62, roll: 2 - k };
  }
  const t = F - B.contact, n = FRAMES - B.contact, a = F - B.impact, sh = a >= 0 && a < 9 ? 0.045 * Math.cos(a * 2.4) * (1 - a / 9) : 0;   // shake only on the impact
  const k = sm(t / n), p = l3([4.75, 1.35, 0.05], [3.75, 1.05, -0.05], k), q = l3([1.3, 1.1, -0.1], [1.35, 0.78, -0.08], sm((t - 8) / 30));
  p[1] += sh; q[1] += sh;
  return { pos: p, target: q, fov: 50, roll: 0 };
};
