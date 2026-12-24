// Oops Ahoy · NEVER WHISTLE ON A SHIP · LAYOUT: where and when, as plain numbers. Metres on the deck: x = bow (towards the camera), y = up, z = starboard (screen left).
// All timing hangs from timeline.json, which sound.py writes from the real voice.
import T from "./timeline.json";
export const FPS = 30, FRAMES = T.frames, WIDTH = 1080, HEIGHT = 1920;
export const D_SCALE = 0.5;
export const m2D = (m: number) => m / D_SCALE;
export type W = { t: string; f0: number; f1: number };
export type Line = { who: string; words: W[] };
export const LINES = T.lines as Line[];
const w = (l: number, i: number) => LINES[l].words.at(i)!, s = (l: number) => w(l, 0).f0, e = (l: number) => w(l, -1).f1;

export const BARREL = { at: [-0.35, 1.3] as [number, number], height: 0.9 };
export const barrelRadius = (y: number, H = BARREL.height) => { const u = Math.min(0.5, Math.max(-0.5, y / H - 0.5)), R = H * 0.34; return R * (1 - 0.56 * u * u); };
export const barrelLid = (H = BARREL.height) => H - 0.015;
export const barrelLidRadius = (H = BARREL.height) => barrelRadius(H, H) * 0.85;
export const MAST: [number, number] = [-0.75, 0];
/** the cook's serving barrel, with the roast on it */
export const TABLE = { at: [1.5, -0.56] as [number, number], height: 0.72 };

export const B = {
  froze: w(0, -1).f0, wake: w(1, 7).f0,
  sea: s(2) - 3,                                   // cut: the ship on a flat sea
  two: s(3) - 3, again: s(4),                      // cut: captain and sailor
  whistle: s(5) - 4, breeze: w(5, 3).f0,           // "one tiny breeze"
  close: s(6) - 3, watch: w(6, 1).f0, inhale: s(7) + 4, blow: w(7, -1).f0,
  nothing: s(8) - 14,                              // cut: silence, then the word
  sky: s(9) - 4, dark: w(9, -1).f0,                // cut: the sky goes black
  storm: s(10) - 3, hat: w(10, 4).f0, coat: w(10, 7).f0, lift: w(10, 8).f0 + 2, gone: w(10, -1).f0 + 8,
  cook: s(11) - 5, roast: w(12, -1).f0,            // cut: calm morning, the cook
  stop: s(13) - 16, end: e(13), again2: e(13) + 26,   // cut: silence, the question, and he whistles again
};
export const CUTS = [B.sea, B.two, B.close, B.nothing, B.sky, B.storm, B.cook, B.stop];

export type Shot = { pos: [number, number, number]; target: [number, number, number]; fov: number; roll: number };
const cl = (x: number) => Math.min(1, Math.max(0, x)), sm = (x: number) => { const t = cl(x); return t * t * (3 - 2 * t); };
const l3 = (a: number[], b: number[], t: number) => [0, 1, 2].map((i) => a[i] + (b[i] - a[i]) * t) as [number, number, number];
export const cam = (F: number): Shot => {
  const q = (a: number, b: number) => cl((F - a) / (b - a));
  if (F < B.sea) { const k = sm(q(0, B.sea)); return { pos: l3([4.95, 1.36, 0.02], [5.5, 1.28, -0.03], k), target: l3([1.2, 1.24, 0.03], [0.9, 1.3, -0.02], k), fov: 50, roll: 0 }; }
  if (F < B.two) { const k = q(B.sea, B.two); return { pos: l3([20, 2.6, 10.5], [18.4, 2.8, 9.2], k), target: [2.0, 4.3, 0], fov: 60, roll: 0 }; }
  if (F < B.close) { const k = q(B.two, B.close); return { pos: l3([5.1, 1.3, 0], [4.1, 1.28, -0.02], k), target: l3([1, 1.12, 0], [1, 1.16, -0.03], k), fov: 50, roll: 0 }; }
  if (F < B.nothing) {   // captain, low angle: push in on his boast, pull out while he fills with air, push on the blow
    const a = sm(q(B.close, B.inhale)), i = sm(q(B.inhale, B.blow)), b = sm(q(B.blow, B.blow + 10));
    return { pos: l3(l3(l3(l3([3.35, 0.95, -0.5], [2.95, 0.95, -0.52], a), [4.1, 0.8, -0.5], i), [3.8, 0.85, -0.5], b), [3.3, 0.9, -0.5], q(B.blow, B.nothing)), target: l3([1, 1.1, -0.52], [1, 1.12, -0.5], i), fov: 50, roll: -1.5 + 3 * i };
  }
  if (F < B.sky) { const k = q(B.nothing, B.sky); return { pos: l3([5.2, 1.2, 0], [4.75, 1.2, 0], k), target: [1, 1.05, 0], fov: 50, roll: 0 }; }
  if (F < B.storm) { const k = sm(q(B.sky, B.storm)); return { pos: l3([4.5, 0.6, -0.03], [4.2, 0.5, -0.03], k), target: l3([0.9, 1.3, -0.03], [0.9, 1.62, -0.03], k), fov: 60, roll: 2 * k }; }
  if (F < B.cook) {
    const k = sm(q(B.storm, B.gone)), sh = F >= B.gone && F < B.gone + 9 ? 0.04 * Math.cos((F - B.gone) * 2.4) * (1 - (F - B.gone) / 9) : 0;
    return { pos: l3([3.6, 1.4, -0.14], [4.0, 1.5, -0.5], k).map((v, i) => (i === 1 ? v + sh : v)) as [number, number, number], target: l3([-0.6, 1.3, -0.14], [-0.6, 1.45, -0.5], k), fov: 63, roll: 3 * Math.sin(F * 0.06) };
  }
  if (F < B.stop) { const k = q(B.cook, B.stop); return { pos: l3([5.0, 1.3, -0.05], [4.15, 1.3, -0.12], k), target: l3([1.4, 1.1, -0.05], [1.4, 1.12, -0.12], k), fov: 50, roll: 0 }; }
  const k = q(B.stop, FRAMES); return { pos: l3([4.85, 1.25, 0], [4.35, 1.28, 0.02], k), target: l3([1.3, 1.1, 0], [1.4, 1.18, 0.04], k), fov: 50, roll: 0 };
};
/** strength of the swell and of the storm light (0-1) */
export const storm = (F: number) => (F >= B.cook ? 0 : sm((F - B.sky - 6) / 16));
export const swell = (F: number) => (F >= B.cook ? 0.5 : 0.18 + 1.65 * sm((F - B.sky - 4) / 40));
export const BOLTS = [B.dark, B.hat - 9, B.gone + 3];   // lightning
