// storybook2d / kuan — the old brick well, from outside (parapet) and cut open (section).
import { INK, TAU, lerp, rng, curve, poly, shape, stroke, dots, ell, at } from './ink.js';
import { glow } from './light.js';

const BRICK = ['#6a5140', '#5e4839', '#735a45', '#544236'];
/** Courses of curved brick filling x0..x1, y0..y1. dark 0..1 deepens towards the bottom. */
export function bricks(c, x0, x1, y0, y1, { h = 30, w = 56, sag = 16, seed = 1, dark = 0.7 } = {}) {
  const r = rng(seed), mid = (x0 + x1) / 2, half = (x1 - x0) / 2, Y = (x, y) => y + sag * (1 - ((x - mid) / half) ** 2); c.save(); c.beginPath(); c.rect(x0, y0 - 40, x1 - x0, y1 - y0 + 80); c.clip(); c.fillStyle = '#2f241e'; c.fillRect(x0, y0 - 40, x1 - x0, y1 - y0 + 80);
  for (let j = -1, y = y0 - h; y < y1 + h; y += h, j++) for (let x = x0 - (j % 2 ? w / 2 : 0); x < x1; x += w) { const a = x + 2, b = x + w - 2, m = (a + b) / 2; shape(c, curve([[a, Y(a, y) + 2, 1], [m, Y(m, y) + 1], [b, Y(b, y) + 2, 1], [b, Y(b, y) + h - 2, 1], [m, Y(m, y) + h - 1], [a, Y(a, y) + h - 2, 1]]), { fill: BRICK[Math.floor(r() * 4)], lw: 1.5, shade: 0.4, edge: 5 }); if (r() > 0.86) shape(c, ell(m + 8 * r(), Y(m, y) + h * 0.7, 12, 5), { fill: 'rgba(84,110,58,.6)', lw: 0, shade: 0 }); }
  let g = c.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, 'rgba(12,8,8,.8)'); g.addColorStop(0.28, 'rgba(12,8,8,.1)'); g.addColorStop(0.72, 'rgba(12,8,8,.1)'); g.addColorStop(1, 'rgba(12,8,8,.8)'); c.fillStyle = g; c.fillRect(x0, y0 - 40, x1 - x0, y1 - y0 + 80); g = c.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, 'rgba(10,8,10,0)'); g.addColorStop(1, `rgba(10,8,10,${dark})`); c.fillStyle = g; c.fillRect(x0, y0 - 40, x1 - x0, y1 - y0 + 80); c.restore();
}
/** Creeper hanging from (x, y), length l. */
export function creeper(c, x, y, l, t, seed = 0, col = '#55703f') { const n = Math.round(l / 17), p = Array.from({ length: n + 1 }, (_, i) => [x + Math.sin(t * 1.1 + seed + i * 0.6) * i * 0.8 + 5 * Math.sin(i * 1.3 + seed), y + i * 17]); stroke(c, p, 3, '#3a4a2a'); p.forEach(([a, b], i) => i && at(c, a, b, (i % 2 ? 0.7 : -0.7) + Math.sin(t * 1.3 + i) * 0.08, k => shape(k, curve([[0, 0, 1], [i % 2 ? 9 : -9, -7], [i % 2 ? 22 : -22, 0, 1], [i % 2 ? 9 : -9, 7]]), { fill: i % 3 ? col : '#6d8a4c', lw: 1.4, edge: 3 }))); }
/** Shaft of daylight from (x, y0) down to y1. */
export function shaft(c, x, y0, y1, w0, w1, a = 0.3, lean = 0) { c.save(); c.globalAlpha = a; for (const [k, q] of [[1, 0.45], [0.66, 0.5], [0.36, 0.55]]) { const g = c.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, `rgba(255,232,170,${q})`); g.addColorStop(1, 'rgba(255,220,150,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(x - w0 * k, y0); c.lineTo(x + w0 * k, y0); c.lineTo(x + lean + w1 * k, y1); c.lineTo(x + lean - w1 * k, y1); c.fill(); } c.restore(); }
const stoneRing = (c, x, y, rx, ry, a0, a1, n, h) => { for (let i = 0; i < n; i++) { const a = lerp(a0, a1, i / n), b = lerp(a0, a1, (i + 1) / n), P = (q, k) => [x + Math.cos(q) * rx * k, y + Math.sin(q) * ry * k]; const [p, q, u, v] = [P(a, 1), P(b, 1), P(b, 0.8), P(a, 0.8)]; shape(c, poly([p, q, u, v]), { fill: i % 2 ? '#a08a68' : '#8f7a5a', lw: 1.9, edge: 5 }); if (h) shape(c, poly([p, [p[0], p[1] + h], [q[0], q[1] + h], q]), { fill: i % 2 ? '#7d6a50' : '#6f5d46', lw: 1.9, edge: 7 }); } };
/** Round parapet from outside, rim centre at (x, y). Call back first, then whatever stands in the well, then front. */
export const parapet = {
  back(c, x, y, rx = 150, ry = 38) { shape(c, ell(x, y, rx * 0.86, ry * 0.86), { fill: '#120d10', lw: 2, shade: 0 }); stoneRing(c, x, y, rx, ry, Math.PI, TAU, 9, 0); },
  front(c, x, y, rx = 150, ry = 38, h = 84) { stoneRing(c, x, y, rx, ry, 0, Math.PI, 9, h); const n = 9; for (const u of [0.36, 0.7]) stroke(c, Array.from({ length: n + 1 }, (_, i) => { const a = Math.PI * i / n; return [x + Math.cos(a) * rx, y + Math.sin(a) * ry + h * u]; }), 1.6, 'rgba(30,20,14,.6)'); },
};
