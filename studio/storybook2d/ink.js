// storybook2d / ink — maths, seeded noise and hand-inked shape drawing on Canvas 2D.
// W and H are drawing coordinates (like a viewBox), NOT pixels. Pixels come from render_config.js. H follows the 9:16 output exactly.
import { RENDER } from './render_config.js';
export const W = 512, H = W * RENDER.resolution_y / RENDER.resolution_x, INK = '#2a1c13';
export const TAU = Math.PI * 2;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const frac = x => x - Math.floor(x);
export const rad = d => d * Math.PI / 180;
export function rng(seed) { // mulberry32
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const h1 = (n, s) => { const x = Math.sin(n * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
/** Smooth 1D noise in 0..1. Used for flames and sway so nothing ever pops between frames. */
export function noise(x, seed = 0) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(h1(i, seed), h1(i + 1, seed), u); }

export function canvas(w, h) { const c = document.createElement('canvas'); c.width = Math.ceil(w); c.height = Math.ceil(h); return c; }

/** Smooth closed/open path through points. A point [x, y, 1] is a sharp corner. */
export function curve(pts, closed = true, k = 0.17) {
  const p = new Path2D(), n = pts.length, at = i => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
  const tan = i => { const c = at(i); if (c[2]) return [0, 0]; const a = at(i - 1), b = at(i + 1); return [(b[0] - a[0]) * k, (b[1] - a[1]) * k]; };
  p.moveTo(pts[0][0], pts[0][1]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = at(i), b = at(i + 1), ta = tan(i), tb = tan(i + 1);
    p.bezierCurveTo(a[0] + ta[0], a[1] + ta[1], b[0] - tb[0], b[1] - tb[1], b[0], b[1]);
  }
  if (closed) p.closePath();
  return p;
}
export function poly(pts) { const p = new Path2D(); pts.forEach((q, i) => i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1])); p.closePath(); return p; }
export function ell(x, y, rx, ry = rx, a = 0) { const p = new Path2D(); p.ellipse(x, y, rx, ry, a, 0, TAU); return p; }

/** The house look: flat fill, soft darker edge inside the shape, warm dark contour. */
export function shape(c, path, o = {}) {
  const { fill, line = INK, lw = 2.5, shade = 0.5, shadeCol = '38,24,14', edge = 13 } = o;
  if (fill) { c.fillStyle = fill; c.fill(path); }
  if (fill && shade > 0) {
    c.save(); c.clip(path); c.lineJoin = 'round';
    for (let i = 1; i <= 5; i++) { c.lineWidth = edge * i / 5 * 2; c.strokeStyle = `rgba(${shadeCol},${0.115 * shade})`; c.stroke(path); }
    c.restore();
  }
  if (lw > 0) { c.lineJoin = c.lineCap = 'round'; c.strokeStyle = line; c.lineWidth = lw; c.stroke(path); }
}
export function stroke(c, pts, lw = 1.6, col = INK, k = 0.17) { c.lineJoin = c.lineCap = 'round'; c.strokeStyle = col; c.lineWidth = lw; c.stroke(curve(pts, false, k)); }
export function dots(c, pts, r, col) { c.fillStyle = col; for (const [x, y] of pts) { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); } }
/** n points spread along a polyline. */
export function along(pts, n) {
  const seg = []; let L = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); L += d; }
  return Array.from({ length: n }, (_, j) => { let s = L * (j + 0.5) / n, i = 0; while (i < seg.length - 1 && s > seg[i]) s -= seg[i++]; const t = s / seg[i]; return [lerp(pts[i][0], pts[i + 1][0], t), lerp(pts[i][1], pts[i + 1][1], t)]; });
}
/** Tapered limb from a to b with round ends. */
export function limb(a, b, ra, rb) {
  const an = Math.atan2(b[1] - a[1], b[0] - a[0]), p = new Path2D();
  p.arc(a[0], a[1], ra, an + Math.PI / 2, an - Math.PI / 2); p.arc(b[0], b[1], rb, an - Math.PI / 2, an + Math.PI / 2); p.closePath(); return p;
}
/** Tapering ribbon along a cubic (branches, fronds, shadow arms). */
export function ribbon(p0, p1, p2, p3, w0, w1, n = 14) {
  const L = [], R = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, m = 1 - t, q = k => m * m * m * p0[k] + 3 * m * m * t * p1[k] + 3 * m * t * t * p2[k] + t * t * t * p3[k];
    const d = k => 3 * m * m * (p1[k] - p0[k]) + 6 * m * t * (p2[k] - p1[k]) + 3 * t * t * (p3[k] - p2[k]);
    const x = q(0), y = q(1), dx = d(0), dy = d(1), l = Math.hypot(dx, dy) || 1, w = lerp(w0, w1, Math.pow(t, 0.8)) / 2;
    L.push([x - dy / l * w, y + dx / l * w]); R.unshift([x + dy / l * w, y - dx / l * w]);
  }
  return curve([...L, ...R]);
}
export function cubicAt(p0, p1, p2, p3, t) { const m = 1 - t; return [0, 1].map(k => m * m * m * p0[k] + 3 * m * m * t * p1[k] + 3 * m * t * t * p2[k] + t * t * t * p3[k]); }
/** Two-bone IK. dir = +1 bends the joint towards +x. Returns [joint, reached end]. */
export function ik(h, a, l1, l2, dir = 1) {
  let dx = a[0] - h[0], dy = a[1] - h[1], d = Math.hypot(dx, dy); const m = (l1 + l2) * 0.9995;
  if (d > m) { dx *= m / d; dy *= m / d; d = m; }
  const base = Math.atan2(dy, dx), al = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  const an = base - dir * al; return [[h[0] + Math.cos(an) * l1, h[1] + Math.sin(an) * l1], [h[0] + dx, h[1] + dy]];
}
/**
 * Katputli threads: thin black threads tied to an object at each [x, y] and running straight up out of the frame. Always one screen
 * width, whatever the camera or scale. An object lying low in the frame (a cloud floor) is not hung, so its threads fade out.
 */
export function threads(c, pts) {
  const u = c.canvas.width / W, m = c.getTransform(); c.save(); c.setTransform(u, 0, 0, u, 0, 0); c.strokeStyle = c.fillStyle = '#08080a'; c.lineWidth = 0.95; const a0 = c.globalAlpha;
  for (const [px, py] of pts) {
    const x = (m.a * px + m.c * py + m.e) / u, y = (m.b * px + m.d * py + m.f) / u, k = clamp((430 - y) / 50); if (!k || y < 0) continue;
    c.globalAlpha = a0 * k * 0.92; c.beginPath(); c.moveTo(x, -4); c.lineTo(x, y - 5); c.stroke(); c.beginPath(); c.ellipse(x, y - 2, 1.7, 3.2, 0, 0, TAU); c.stroke(); c.beginPath(); c.arc(x, y - 5.4, 1.5, 0, TAU); c.fill(); // loop and knot
  }
  c.restore();
}
/** Two threads for a round sun or moon. */
export const hangDisc = (c, x, y, r) => threads(c, [-0.42, 0.42].map(q => [x + q * r, y - r * Math.sqrt(1 - q * q)]));
export function at(c, x, y, rot, fn, sx = 1, sy = sx) { c.save(); c.translate(x, y); if (rot) c.rotate(rot); if (sx !== 1 || sy !== 1) c.scale(sx, sy); fn(c); c.restore(); }
