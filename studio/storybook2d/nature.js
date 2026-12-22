// storybook2d / nature — sky, hills, Peepal tree, ferns, grass, petals.
import { W, H, TAU, INK, canvas, lerp, rng, noise, curve, ell, shape, stroke, ribbon, cubicAt, at, rad, dots, clamp } from './ink.js';

export function sky(c, stops, x = -200, w = W + 400, h = 700) { const g = c.createLinearGradient(0, 0, 0, h); stops.forEach(([p, k]) => g.addColorStop(p, k)); c.fillStyle = g; c.fillRect(x, -100, w, h + 300); }
export function stars(c, t, seed, n, y1, x0 = -100, x1 = W + 100) {
  const r = rng(seed); for (let i = 0; i < n; i++) { const x = lerp(x0, x1, r()), y = r() * y1, s = 0.7 + r() * 1.3, a = 0.35 + 0.4 * noise(t * 0.8, i); c.fillStyle = `rgba(232,220,186,${a})`; c.beginPath(); c.arc(x, y, s, 0, TAU); c.fill(); }
}
export function star8(c, x, y, r, col = '#c99a4a') { const p = []; for (let i = 0; i < 16; i++) { const q = i % 2 ? r * 0.55 : r, a = i / 16 * TAU; p.push([x + Math.cos(a) * q, y + Math.sin(a) * q, 1]); } shape(c, curve(p), { fill: col, lw: 1, shade: 0.4, edge: 3 }); }
/** Scalloped theatre cloud hanging on two threads. */
export function cloud(c, x, y, s, t = 0) {
  at(c, x + Math.sin(t * 0.5 + x) * 1.5, y, 0, k => {
    k.strokeStyle = 'rgba(20,20,26,.5)'; k.lineWidth = 0.9; k.beginPath(); k.moveTo(-34, -30); k.lineTo(-34, -400); k.moveTo(40, -28); k.lineTo(40, -400); k.stroke();
    for (const q of [-66, -22, 22, 66]) shape(k, curve([[q - 24, 28, 1], [q, 50], [q + 24, 28, 1]]), { fill: '#a96f45', lw: 1.6, shade: 0.5 });
    shape(k, curve([[-96, 30, 1], [-104, 8], [-86, -10], [-70, -10, 1], [-58, -36], [-28, -46], [2, -30, 1], [22, -50], [54, -42], [66, -14, 1], [92, -12], [104, 10], [96, 30, 1], [72, 42], [44, 30, 1], [22, 43], [0, 30, 1], [-22, 43], [-44, 30, 1], [-72, 42]]), { fill: '#5a6470', lw: 2, shade: 0.8 });
    for (const [a, b, r] of [[-50, 14, 22], [-4, 14, 24], [44, 14, 22], [-28, -14, 16], [36, -16, 16]]) { k.strokeStyle = 'rgba(176,186,192,.4)'; k.lineWidth = 3; k.beginPath(); k.arc(a, b, r, Math.PI, TAU); k.stroke(); }
    dots(k, Array.from({ length: 19 }, (_, i) => [-90 + i * 10, 24]), 1.2, 'rgba(232,226,206,.7)');
  }, s);
}
export function hills(c, y, col0, col1, seed, amp = 14, line = 'rgba(28,24,26,.55)', x0 = -400, x1 = 1000, bottom = 700) {
  const p = [[x0, bottom, 1]]; for (let x = x0; x <= x1; x += 60) p.push([x, y - amp * noise(x / 150 + 40, seed) - amp * 0.4 * noise(x / 60 + 40, seed + 3)]); p.push([x1, bottom, 1]);
  const g = c.createLinearGradient(0, y - amp, 0, y + 95); g.addColorStop(0, col0); g.addColorStop(1, col1); shape(c, curve(p), { fill: g, shade: 0, line, lw: 1.8 });
}
// ---- Peepal leaf ----------------------------------------------------------------------------------------------
const heart = curve([[0, -36, 1], [14, -47], [36, -42], [47, -20], [43, 6], [27, 32], [9, 52], [0, 78, 1], [-9, 52], [-27, 32], [-43, 6], [-47, -20], [-36, -42], [-14, -47]]);
export function leafSprites(tones, rim = 'rgba(196,196,96,.75)', ink = '#1c2115') {
  return tones.map(([a, b]) => {
    const s = canvas(260, 330), c = s.getContext('2d'); c.translate(130, 130); c.scale(2.2, 2.2);
    c.save(); c.translate(1.2, 3); c.strokeStyle = rim; c.lineWidth = 3.4; c.filter = 'blur(3px)'; c.stroke(heart); c.restore();
    const g = c.createLinearGradient(-35, -45, 30, 50); g.addColorStop(0, a); g.addColorStop(1, b); shape(c, heart, { fill: g, lw: 2, line: ink, shade: 0.55, shadeCol: '14,22,10', edge: 10 });
    c.strokeStyle = 'rgba(20,28,14,.6)'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(0, -36); c.quadraticCurveTo(2, 20, 0, 70); c.stroke();
    c.lineWidth = 0.8; c.strokeStyle = 'rgba(20,28,14,.4)'; for (const [y, w] of [[-26, 31], [-10, 33], [7, 27], [24, 17]]) for (const d of [-1, 1]) { c.beginPath(); c.moveTo(0, y + 8); c.quadraticCurveTo(d * w * 0.5, y + 2, d * w, y - 9); c.stroke(); }
    c.save(); c.clip(heart); c.strokeStyle = 'rgba(214,222,140,.4)'; c.lineWidth = 3; c.beginPath(); c.arc(6, -6, 34, -0.9, 0.9); c.stroke(); c.restore(); return s;
  });
}
export const NIGHT = [['#4f6f46', '#2f4a30'], ['#46653f', '#29422c'], ['#5b7a4a', '#38532f'], ['#3f5c44', '#243a2a']];
export const LIT = [['#8caa50', '#5a7d36'], ['#7b9c48', '#4c6d32'], ['#9ab65c', '#688a3e'], ['#638546', '#3e5d30'], ['#567842', '#36532e']];
export const DEEP = [['#34492f', '#1f3020'], ['#2d402c', '#1a291d']];
export const AUTUMN = [['#a8683a', '#7a4428'], ['#7d4632', '#552e22']];
/** leaves: {x,y,s,r,k(sprite),ph,stem} */
export function drawLeaves(c, list, spr, t, wind = 1) {
  c.imageSmoothingQuality = 'high';
  for (const l of list) {
    const a = l.r + wind * (0.055 * Math.sin(t * 1.25 + l.ph + l.x * 0.012) + 0.03 * Math.sin(t * 2.3 + l.ph * 2)), u = l.s / 100;
    at(c, l.x, l.y - 45 * u, a, k => { k.strokeStyle = 'rgba(30,28,18,.85)'; k.lineWidth = 1.2; k.beginPath(); k.moveTo(0, 12 * u); k.lineTo(l.stem * 0.2, -l.stem); k.stroke(); k.drawImage(spr[l.k], -59 * u, -14 * u, 118.2 * u, 150 * u); });
  }
}
/** Leaves gathered in clusters: spots = [x, y, radiusX, radiusY, count]. */
export function cluster(spots, seed, size, tones) {
  const r = rng(seed), out = []; for (const [x, y, rx, ry, n] of spots) for (let i = 0; i < n; i++) { const a = r() * TAU, q = Math.sqrt(r()); out.push({ x: x + Math.cos(a) * q * rx, y: y + Math.sin(a) * q * ry, s: size * (0.72 + r() * 0.5), r: (r() - 0.5) * 0.75, k: Math.floor(r() * tones), ph: r() * TAU, stem: 6 + r() * 9 }); }
  return out.sort((a, b) => a.y - b.y);
}
export function berries(c, spots, t, seed, rOut = 4.6) { // figs in twos and threes
  const r = rng(seed); for (const [x, y] of spots) { const n = 2 + Math.floor(r() * 2), sw = Math.sin(t * 1.1 + x) * 1.2; for (let i = 0; i < n; i++) { const bx = x + (i - 1) * 9 + sw, by = y + 10 + r() * 9; stroke(c, [[x, y - 8], [bx, by]], 0.9, 'rgba(40,28,18,.8)'); shape(c, ell(bx, by, rOut), { fill: '#a5473a', lw: 1.4, shade: 0.5, edge: 4 }); c.fillStyle = 'rgba(255,214,180,.55)'; c.beginPath(); c.arc(bx - 1.4, by - 1.6, 1.1, 0, TAU); c.fill(); } }
}
/** Trunk + fan of boughs. boughs: [p0,p1,p2,p3,w0,w1]. */
export function tree(c, { x, top, base, wt, wb, boughs, a, b, line = INK, seed = 5, knot = true }) {
  const bark = (w, y0, y1) => { const g = c.createLinearGradient(x - w, 0, x + w, 0); g.addColorStop(0, b); g.addColorStop(0.45, a); g.addColorStop(1, b); return g; };
  for (const q of boughs) {
    const g = c.createLinearGradient(q[0][0], q[0][1], q[3][0], q[3][1]); g.addColorStop(0, a); g.addColorStop(1, b);
    shape(c, ribbon(...q), { fill: g, lw: 2.2, line, shade: 0.7, edge: 7 });
    for (const o of [-0.22, 0.16]) { const m = q.slice(0, 4).map(p => [p[0] + q[4] * o * 0.7, p[1] + q[4] * o * 0.35]); stroke(c, [0.03, 0.3, 0.55, 0.8].map(u => cubicAt(...m, u)), 0.9, 'rgba(28,18,12,.4)'); }
  }
  const y = u => lerp(top, base, u), trunk = curve([[x - wt / 2, top, 1], [x - wt * 0.56, y(0.35)], [x - wt * 0.7, y(0.68)], [x - wb * 0.4, y(0.9)], [x - wb * 0.66, base + 4, 1], [x + wb * 0.7, base + 4, 1], [x + wb * 0.42, y(0.9)], [x + wt * 0.72, y(0.68)], [x + wt * 0.57, y(0.35)], [x + wt / 2, top, 1]]);
  shape(c, trunk, { fill: bark(wb * 0.55), lw: 2.8, line, shade: 0.8, edge: 14 });
  c.save(); c.clip(trunk); const r = rng(seed);
  for (let i = 0; i < 9; i++) { const o = (i / 8 - 0.5) * 0.86, p = []; for (let u = 0.02 + r() * 0.12; u < 0.98; u += 0.16) p.push([x + o * lerp(wt, wb, Math.pow(u, 3)) + (r() - 0.5) * 3, y(u)]); stroke(c, p, 0.8 + r() * 0.6, `rgba(30,20,12,${0.22 + r() * 0.25})`); }
  if (knot) { shape(c, ell(x - wt * 0.12, y(0.42), wt * 0.13, wt * 0.19), { fill: '#33261c', lw: 1.4, shade: 0.6 }); stroke(c, [[x - wt * 0.26, y(0.45)], [x - wt * 0.12, y(0.51)], [x + wt * 0.03, y(0.45)]], 1, 'rgba(30,20,12,.5)'); }
  c.restore();
}
export function frond(c, x, y, len, ang, bend, col, t, ph, w = 4.4, n = 15) {
  const s = Math.sin(t * 0.8 + ph) * 0.035, P = []; let px = x, py = y, a = ang + s; for (let i = 0; i <= n; i++) { P.push([px, py, a]); a += bend / n * (0.5 + i / n) + s * 0.12; px += Math.cos(a) * len / n; py += Math.sin(a) * len / n; }
  stroke(c, P.map(p => [p[0], p[1]]), w * 0.62, col); c.fillStyle = col;
  for (let i = 2; i <= n; i++) { const [qx, qy, qa] = P[i], l = len * 0.27 * Math.sin(Math.PI * (0.13 + 0.8 * i / n)); for (const d of [-1, 1]) { const k = qa + d * (0.95 - 0.35 * i / n), ex = qx + Math.cos(k) * l, ey = qy + Math.sin(k) * l + l * 0.13, nx = -Math.sin(k) * w * 0.75, ny = Math.cos(k) * w * 0.75, mx = lerp(qx, ex, 0.45), my = lerp(qy, ey, 0.4); c.beginPath(); c.moveTo(qx, qy); c.quadraticCurveTo(mx + nx, my + ny, ex, ey); c.quadraticCurveTo(mx - nx, my - ny, qx, qy); c.fill(); } }
}
export function grass(c, x, y, s, col, t, seed) { const r = rng(seed); for (let i = 0; i < 9; i++) { const a = (i / 8 - 0.5) * 1.5, l = s * (0.7 + r() * 0.5), sw = Math.sin(t * 1.3 + seed + i * 0.3) * 0.05; c.fillStyle = col; const ex = x + Math.sin(a + sw) * l, ey = y - Math.cos(a + sw) * l; c.beginPath(); c.moveTo(x + i - 5.5, y); c.quadraticCurveTo(x + (ex - x) * 0.3 - 1.5, y - l * 0.6, ex, ey); c.quadraticCurveTo(x + (ex - x) * 0.35 + 2, y - l * 0.5, x + i - 2.5, y); c.fill(); } }
export function motes(c, t, seed, n, box, col = '255,226,150') { const r = rng(seed); for (let i = 0; i < n; i++) { const x = lerp(box[0], box[2], r()) + Math.sin(t * 0.5 + i) * 9 + t * 2, y = lerp(box[1], box[3], r()) - t * (2 + r() * 5), a = clamp(noise(t * 0.9 + i * 3.1, seed) * 1.5 - 0.35), s = 0.8 + r() * 1.1; const g = c.createRadialGradient(x, y, 0, x, y, s * 5); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(0.25, `rgba(${col},${a * 0.4})`); g.addColorStop(1, `rgba(${col},0)`); c.fillStyle = g; c.fillRect(x - 8, y - 8, 16, 16); } }
