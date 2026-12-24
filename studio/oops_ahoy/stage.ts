// Oops Ahoy engine · camera, light and picture-prop movement as pure functions of the frame. Metres.
import { WIDTH, HEIGHT, m2D } from "./layout";
import type { Compiled, Prop, Shot, Fx } from "./script";
import { INSIDE } from "./set/places";
import type { Hour } from "./set/lights";
export { WIDTH, HEIGHT };
export const cl = (x: number) => Math.min(1, Math.max(0, x)), sm = (x: number) => { const t = cl(x); return t * t * (3 - 2 * t); };
type V = [number, number, number];
const l3 = (a: V, b: V, k: number): V => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
export type View = { pos: V; target: V; fov: number; roll: number };
/** `where(who)` = the character's place on deck now [x, z] and size */
export function view(s: Shot, F: number, where: (who: string) => [number, number, number], fx: Fx[]): View {
  const [name, ...mods] = s.cam.split("+"), [kind, arg = ""] = name.split(":"), raw = cl((F - s.f0) / Math.max(1, s.f1 - s.f0)), fast = mods.includes("fast");
  let k = fast ? sm((F - s.f0) / 14) : raw * 0.75 + 0.25 * sm(raw); if (mods.includes("out")) k = 1 - k;
  const w = arg && isNaN(Number(arg)) ? where(arg) : ([1, Number(arg) || 0, 1] as [number, number, number]), h = w[2]; let v: View;
  const inside = INSIDE.includes(s.place.split(":")[0]);
  if (kind === "wide" && s.place !== "ship") v = inside ? { pos: l3([8.6, 2.3, 0], [7.6, 2.0, 0], k), target: [0, 1.5, 0], fov: 50, roll: 0 } : { pos: l3([12, 2.5, 4], [9.5, 2.2, 3], k), target: [0, 1.7, 0], fov: 52, roll: 0 };
  else if (kind === "wide") v = { pos: l3([21, 2.8, 11], [18, 2.6, 9], k), target: [2, 4.0, 0], fov: 60, roll: 0 };
  else if (kind === "all") v = { pos: l3([5.95, 1.4, 0], [5.35, 1.35, 0], k), target: [1, 1.08, 0], fov: 50, roll: 0 };
  else if (kind === "mid") v = { pos: l3([w[0] + 3.0, 1.05 * h, w[1]], [w[0] + (fast ? 1.9 : 2.5), 1.12 * h, w[1]], k), target: [w[0], 1.06 * h, w[1]], fov: 50, roll: 0 };
  else if (kind === "close") v = { pos: l3([w[0] + 2.1, 1.25 * h, w[1]], [w[0] + (fast ? 1.45 : 1.75), 1.25 * h, w[1]], k), target: [w[0], 1.18 * h, w[1]], fov: 50, roll: 0 };
  else if (kind === "low") v = { pos: l3([w[0] + 2.9, 0.5, w[1]], [w[0] + 2.45, 0.42, w[1]], k), target: [w[0], 1.12 * h, w[1]], fov: 55, roll: 2 * k };
  else if (kind === "sky") v = { pos: l3([4.6, 0.6, 0], [4.2, 0.5, 0], k), target: l3([0.9, 1.35, 0], [0.9, 1.75, 0], sm(raw)), fov: 62, roll: 2 * raw };
  else if (kind === "mast") v = { pos: l3([3.6, 1.4, -0.2], [4.0, 1.5, -0.5], sm(raw)), target: l3([-0.6, 1.3, -0.2], [-0.6, 1.45, -0.5], sm(raw)), fov: 63, roll: 3 * Math.sin(F * 0.06) };
  else if (kind === "top") v = { pos: l3([4.6, 3.0, 0], [4.2, 2.8, 0], k), target: [0.95, 0.75, 0], fov: 50, roll: 0 };
  else if (kind === "deck") v = { pos: l3([4.6, 1.55, w[1]], [4.2, 1.45, w[1]], k), target: [1.55, 0.5, w[1]], fov: 52, roll: 0 };
  else v = { pos: l3([5.0, 1.32, 0], [4.25, 1.3, 0], k), target: l3([1, 1.1, 0], [1, 1.14, 0], k), fov: 50, roll: 0 };   // two
  for (const e of fx) if ((e.k === "shake" || e.k === "bang" || e.k === "bolt") && F >= e.f && F < e.f + 11) { const q = F - e.f, a = (e.k === "bolt" ? 0.02 : 0.045) * (1 - q / 11); v.pos = [v.pos[0], v.pos[1] + a * Math.cos(q * 2.4), v.pos[2] + a * 0.7 * Math.sin(q * 3.1)]; }
  return v;
}
type Mood = { hour: Hour; swell: number; dark: string; rain: number };
const MOODS: Record<string, Mood> = { day: { hour: "afternoon", swell: 0.45, dark: "", rain: 0 }, calm: { hour: "afternoon", swell: 0.18, dark: "", rain: 0 }, dawn: { hour: "dawn", swell: 0.5, dark: "", rain: 0 }, red: { hour: "dawn", swell: 0.4, dark: "rgba(235,70,40,0.34)", rain: 0 }, storm: { hour: "night", swell: 1.8, dark: "", rain: 1 }, gloom: { hour: "night", swell: 0.7, dark: "", rain: 0 }, night: { hour: "night", swell: 0.4, dark: "rgba(24,30,92,0.42)", rain: 0 } };
export function mood(C: Compiled, F: number) {
  let i = -1; C.hrs.forEach((h, j) => { if (h.f <= F) i = j; }); const h = C.hrs[i] ?? { f: 0, to: "day", cut: true }, b = MOODS[h.to] ?? MOODS.day, a = h.cut || i < 1 ? b : MOODS[C.hrs[i - 1].to] ?? b, k = h.cut ? 1 : sm((F - h.f) / 18);
  return { mix: { a: a.hour, b: b.hour, k }, swell: a.swell + (b.swell - a.swell) * (h.cut ? 1 : sm((F - h.f) / 36)), dark: b.dark, darkK: b.dark ? k : 0, rain: b.rain && k > 0.6 ? 1 : 0, stormy: b.rain, f: h.f };
}
/** where a picture prop is now (D), its scale and roll; null = not there */
export function propAt(p: Prop, F: number): { p: V; s: number; r: number } | null {
  if (F < p.f0 || F >= p.f1) return null;
  let [x, y, z] = [m2D(p.x), m2D(p.y), m2D(p.z)], s = p.s, r = (p.r * Math.PI) / 180; const S = Math.sin, seed = p.x * 7 + p.z * 13;
  for (const { k, f } of p.anims) { const t = F - f; if (t < 0) continue;
    if (k === "drop") { const h = 7 - 0.055 * t * t; y += h > 0 ? h : 0.5 * Math.abs(S((t - 11.3) * 0.35)) * Math.max(0, 1 - (t - 11.3) / 18); }
    else if (k === "pop") s *= t < 4 ? 0.2 + 0.26 * t : 1 + 0.25 * Math.exp(-(t - 4) / 4) * Math.cos((t - 4) * 0.9);
    else if (k === "rise") y -= m2D(1.7) * (1 - sm(t / 16)); else if (k === "inL") z += 5 * (1 - sm(t / 18)); else if (k === "inR") z -= 5 * (1 - sm(t / 18));
    else if (k === "out") { if (t > 5) return null; s *= 1 - t / 6; } else if (k === "gone") return null;
    else if (k === "outL" || k === "outR") { const d = k === "outL" ? 1 : -1; z += d * (0.08 * t + 0.016 * t * t); if (t > 40) return null; } else if (k === "roll") { z += 0.09 * t; r += 0.12 * t; }
    else if (k === "blowR") { z -= 0.1 * t + 0.02 * t * t; y += 0.1 * t; r -= 0.2 * t; if (t > 40) return null; } else if (k === "blowL") { z += 0.1 * t + 0.02 * t * t; y += 0.1 * t; r += 0.2 * t; if (t > 40) return null; }
    else if (k === "spin") r += 0.25 * t; else if (k === "shake") r += 0.09 * S(t * 1.7); else if (k === "bob") y += 0.12 * S(F * 0.13 + seed); else if (k === "sway") r += 0.14 * S(F * 0.12 + seed);
    else if (k === "hop") y += 0.45 * Math.abs(S(t * 0.28)); else if (k === "swim") { z += 1.3 * S(F * 0.05 + seed); y += 0.12 * S(F * 0.17); } else if (k === "flyby") { z = 5.5 - 0.17 * t; y += 0.35 * S(t * 0.16); } else if (k === "circle") { z += 1.5 * Math.cos(t * 0.09); y += 0.5 * S(t * 0.09); }
    else if (k === "up") { y += 0.02 * t * t; if (t > 40) return null; } else if (k === "sink") y -= 0.055 * t; else if (k === "tip") r += 1.5 * sm(t / 8); else if (k === "tipL") r -= 1.5 * sm(t / 8); else if (k === "grow") s *= 1 + 0.7 * sm(t / 14); else if (k === "ring") r += 0.35 * S(t * 0.6) * Math.exp(-t / 40);
    else if (k === "fallover") { y -= 0.05 * t * t; r += 0.1 * t; if (t > 26) return null; } else if (k === "walkL") { z += 0.06 * t; y += 0.06 * Math.abs(S(t * 0.5)); } else if (k === "walkR") { z -= 0.06 * t; y += 0.06 * Math.abs(S(t * 0.5)); } else if (k === "near") { x += 0.02 * t; s *= 1 + 0.006 * t; } }
  return { p: [x, y, z], s, r };
}
export const PROP_ANIMS = ["drop", "pop", "rise", "inL", "inR", "out", "gone", "outL", "outR", "roll", "blowR", "blowL", "spin", "shake", "bob", "sway", "hop", "swim", "flyby", "circle", "up", "sink", "tip", "tipL", "grow", "ring", "fallover", "walkL", "walkR", "near"];
export const FX = ["bolt", "shake", "breeze", "wind", "splash", "poof", "spark", "bang", "flash", "none"];
