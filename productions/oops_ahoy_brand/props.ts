// Kela Ashubh · PROPS in D: the banana (whole / peeled and eaten), the peel, dizzy stars and the landing dust. Painted and inked with the kit's own character materials.
import * as THREE from "three";
import { paintMat, inkMat, INK } from "../../kit/character/paint";
import type { V3 } from "../../kit/character/skeleton";
const L: V3 = [0.55, 0.62, -0.56];
const pm = (color: string, shade: V3 = [0.86, 0.68, 0.5]) => paintMat({ color, shade, bright: 0.06, rim: 0.12, sheen: 0.35, paint: 1, light: L, side: THREE.DoubleSide });
const V = (x: number, y: number, z = 0) => new THREE.Vector3(x, y, z);
/** a closed tube along `pts` with an elliptic section: a(t) across `side`, b(t) through it */
function sweep(pts: THREE.Vector3[], a: (t: number) => number, b: (t: number) => number, side: THREE.Vector3, t0 = 0, t1 = 1, n = 26, m = 16) {
  const c = new THREE.CatmullRomCurve3(pts), pos: number[] = [], idx: number[] = [], u = new THREE.Vector3(), v = new THREE.Vector3();
  for (let i = 0; i <= n; i++) { const t = t0 + ((t1 - t0) * i) / n, p = c.getPoint(t), tan = c.getTangent(t); u.copy(side).addScaledVector(tan, -side.dot(tan)).normalize(); v.crossVectors(tan, u);
    const cap = i === 0 || i === n ? 0.001 : 1; for (let j = 0; j < m; j++) { const h = (j / m) * 2 * Math.PI, q = p.clone().addScaledVector(u, Math.cos(h) * a(t) * cap).addScaledVector(v, Math.sin(h) * b(t) * cap); pos.push(q.x, q.y, q.z); } }
  for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const p = i * m + j, q = i * m + ((j + 1) % m); idx.push(p, q, p + m, q, q + m, p + m); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(new Array((pos.length / 3) * 2).fill(0.5), 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const INKW = 0.034;
const inked = (g: THREE.Group, pts: THREE.Vector3[], a: (t: number) => number, b: (t: number) => number, side: THREE.Vector3, mat: THREE.Material, t0 = 0, t1 = 1) =>
  g.add(new THREE.Mesh(sweep(pts, a, b, side, t0, t1), mat), new THREE.Mesh(sweep(pts, (t) => a(t) + INKW, (t) => b(t) + INKW, side, Math.max(0, t0 - 0.02), Math.min(1, t1 + 0.02)), inkMat(INK, THREE.BackSide)));
const YEL = "#FFD21A", CURVE = [V(0, -0.14), V(-0.03, 0.12), V(0.01, 0.42), V(0.13, 0.7), V(0.31, 0.93)], Z = V(0, 0, 1);
const fat = (t: number) => 0.03 + 0.125 * Math.pow(Math.sin(Math.PI * Math.min(1, Math.max(0, 0.06 + t * 0.9))), 0.55);
export function banana(): THREE.Group {
  const g = new THREE.Group(); inked(g, CURVE, fat, fat, Z, pm(YEL));
  const brown = pm("#6B4423"); for (const [t, r] of [[0.0, 0.05], [1, 0.05]] as const) { const p = new THREE.CatmullRomCurve3(CURVE).getPoint(t), m = new THREE.Mesh(new THREE.SphereGeometry(r, 12, 10), brown); m.position.copy(p); g.add(m); }
  for (const s of [-0.05, 0.055]) { const line = new THREE.Mesh(sweep(CURVE.map((p) => p.clone().add(V(s, 0, 0))), () => 0.008, () => fat(0.5) + 0.004, V(1, 0, 0), 0.14, 0.84), pm("#D99A12")); g.add(line); }
  return g;
}
const strip = (g: THREE.Group, az: number, pts: [number, number][], w: number, mat: THREE.Material) => { const c = Math.cos(az), s = Math.sin(az);
  inked(g, pts.map(([r, y]) => V(r * c, y, r * s)), (t) => w * (1 - 0.75 * t * t), () => 0.018, V(-s, 0, c), mat); };
/** peeled: yellow handle, four hanging strips, and the cream flesh that shrinks bite by bite */
export function peeled(left: number): THREE.Group {
  const g = new THREE.Group(), y = pm(YEL), top = 0.36; inked(g, CURVE, fat, fat, Z, y, 0, top);
  if (left > 0.01) inked(g, CURVE, (t) => fat(t) * 0.84, (t) => fat(t) * 0.84, Z, pm("#FFF2C4", [0.92, 0.82, 0.7]), top - 0.04, top + (1 - top) * left);
  const s = new THREE.Group(); s.position.set(0.0, 0.3, 0); for (let i = 0; i < 4; i++) strip(s, 0.5 + (i * Math.PI) / 2, [[0.1, 0], [0.2, 0.09], [0.33, -0.02], [0.37, -0.25]], 0.09, y); g.add(s); return g;
}
export function peel(): THREE.Group { const g = new THREE.Group(), y = pm(YEL);
  inked(g, [V(0, 0.02), V(0.01, 0.12), V(0.05, 0.24)], () => 0.05, () => 0.05, Z, y); const tip = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 10), pm("#6B4423")); tip.position.set(0.05, 0.25, 0); g.add(tip);
  for (let i = 0; i < 4; i++) strip(g, 0.35 + (i * Math.PI) / 2, [[0.0, 0.07], [0.2, 0.1], [0.4, 0.045], [0.62, 0.03]], 0.12, y); return g; }
/** gold stars that circle a dizzy head */
export function stars(t: number, k: number): THREE.Group { const g = new THREE.Group(), sh = new THREE.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 0.045 : 0.1, a = (i / 10) * 2 * Math.PI + Math.PI / 2; sh[i ? "lineTo" : "moveTo"](r * Math.cos(a), r * Math.sin(a)); }
  const geo = new THREE.ShapeGeometry(sh), gold = inkMat("#FFC928", THREE.DoubleSide), ink = inkMat(INK, THREE.DoubleSide);
  for (let i = 0; i < 5; i++) { const a = t * 0.16 + (i / 5) * 2 * Math.PI, s = new THREE.Group(), m = new THREE.Mesh(geo, gold), o = new THREE.Mesh(geo, ink); o.scale.setScalar(1.45); o.position.z = -0.01; s.add(m, o); s.position.set(0.25 * Math.cos(a), 0.05 * Math.sin(a * 2), 0.78 * Math.sin(a)); s.rotation.y = Math.PI / 2; s.scale.setScalar(k); g.add(s); } return g; }
export function dust(a: number): THREE.Group { const g = new THREE.Group(), q = a / 16; if (q <= 0 || q >= 1) return g; const w = pm("#FFF6E6", [0.86, 0.8, 0.86]), ink = inkMat(INK, THREE.BackSide), geo = new THREE.SphereGeometry(1, 16, 12);
  for (let i = 0; i < 16; i++) { const h = (i / 16) * 2 * Math.PI + 0.3, r = 0.45 + 0.85 * Math.sqrt(q), s = 0.15 * Math.sin(Math.PI * Math.pow(q, 0.6)) * (0.75 + 0.4 * ((i * 7) % 5) / 5); const p = V(r * Math.cos(h), 0.08 + (0.12 + 0.16 * (i % 3)) * q, r * Math.sin(h));
    const m = new THREE.Mesh(geo, w), o = new THREE.Mesh(geo, ink); m.position.copy(p); o.position.copy(p); m.scale.setScalar(s); o.scale.setScalar(s + 0.018); g.add(m, o); } return g; }
/** a peel that has landed on the captain's tricorn: the strips clear the turned-up brim and hang over it */
export function peelOnHat(): THREE.Group { const g = new THREE.Group(), y = pm(YEL);
  inked(g, [V(0, 0.1), V(0.0, 0.2), V(0.0, 0.31)], () => 0.075, () => 0.075, Z, y); const tip = new THREE.Mesh(new THREE.SphereGeometry(0.07, 14, 12), pm("#6B4423")); tip.position.set(0, 0.33, 0); g.add(tip);
  // two strips fall over the front of the brim (they must pass outside r = 1), the others lie down along the crown
  for (const pts of [[-0.12, 0.45, 0.13, 0.98, 0.1, 1.2, -0.12, 1.17, -0.34], [0.75, 0.42, 0.1, 0.86, 0.02, 1.0, -0.18, 0.97, -0.38], [-1.35, 0.36, 0.06, 0.6, -0.1, 0.74, -0.25, 0.84, -0.36], [1.9, 0.36, 0.06, 0.6, -0.1, 0.74, -0.25, 0.84, -0.36]])
    strip(g, pts[0], [[0.0, 0.1], [pts[1], pts[2]], [pts[3], pts[4]], [pts[5], pts[6]], [pts[7], pts[8]]], 0.19, y);
  return g; }
