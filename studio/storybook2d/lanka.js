// storybook2d / lanka — the golden city by night: towers, battlement wall and the great gate.
import { TAU, lerp, rng, noise, curve, poly, shape, stroke, dots, along, ell, at } from './ink.js';
import { glow } from './light.js';
import * as N from './nature.js';
import * as M from './sea.js';

const GOLD = '#d9b13f';
export const nightSky = (c, view, t, { moon = [396, 268, 30], red = 0 } = {}) => {
  N.sky(c, [[0, '#0f1622'], [0.3, '#1b2940'], [0.62, '#3a435c'], [1, '#75635c']], -200, 912, 780); if (red) { c.fillStyle = `rgba(120,30,20,${0.5 * red})`; c.fillRect(-200, -60, 1000, 1000); }
  view(0.1); N.stars(c, t, 35, 80, 470); if (moon) M.moon(c, ...moon); view(0.2); N.cloud(c, 96, 300, 0.7, t); N.cloud(c, 470, 360, 0.6, t);
};
/** Domed golden tower, foot at x, y. dark 0..1 puts its lamps out. */
export function tower(c, x, y, w, h, dark = 0, seed = 1) {
  const col = '#a57c34', r = rng(seed); shape(c, poly([[x - w / 2, y], [x - w * 0.44, y - h], [x + w * 0.44, y - h], [x + w / 2, y]]), { fill: col, lw: 2, edge: w * 0.2 });
  shape(c, curve([[x - w * 0.56, y - h, 1], [x - w * 0.6, y - h - w * 0.34], [x - w * 0.2, y - h - w * 0.74], [x, y - h - w * 1.16, 1], [x + w * 0.2, y - h - w * 0.74], [x + w * 0.6, y - h - w * 0.34], [x + w * 0.56, y - h, 1]]), { fill: '#c4963c', lw: 2, edge: w * 0.18 }); stroke(c, [[x, y - h - w * 1.12], [x, y - h - w * 1.42]], 2.6, GOLD);
  for (const q of [0, 0.5]) { const b = y - h + 3 + q * h; stroke(c, [[x - w * 0.54, b], [x + w * 0.54, b]], 5); stroke(c, [[x - w * 0.54, b], [x + w * 0.54, b]], 2.8, GOLD); }
  for (let i = 0; i * 34 < h - 30; i++) for (const d of w > 44 ? [-0.2, 0.2] : [0]) { const X = x + d * w, Y = y - h + 34 + i * 34, on = (1 - dark) * (0.75 + 0.25 * r()); shape(c, curve([[X - 5, Y, 1], [X - 5, Y - 9], [X, Y - 15, 1], [X + 5, Y - 9], [X + 5, Y, 1]]), { fill: '#33241c', lw: 1.2, shade: 0 }); if (on > 0.05) { c.save(); c.globalAlpha *= on; shape(c, curve([[X - 4, Y, 1], [X - 4, Y - 9], [X, Y - 14, 1], [X + 4, Y - 9], [X + 4, Y, 1]]), { fill: '#ffcf74', lw: 0, shade: 0 }); glow(c, X, Y - 6, 17, '255,196,100', 0.5); c.restore(); } }
}
export function skyline(c, y, dark = 0) { for (const [x, w, h, s] of [[20, 44, 120, 2], [96, 36, 190, 3], [168, 50, 150, 4], [256, 62, 220, 5], [340, 50, 160, 6], [410, 36, 200, 7], [488, 46, 130, 8]]) tower(c, x, y, w, h, dark, s); }
/** Wall torch with a live flame. */
export function torch(c, x, y, s, t, lean = 0) { stroke(c, [[x, y + 40 * s], [x, y]], 9 * s); stroke(c, [[x, y + 40 * s], [x, y]], 5.6 * s, '#7a5230'); shape(c, poly([[x - 11 * s, y - 6 * s], [x + 11 * s, y - 6 * s], [x + 7 * s, y + 8 * s], [x - 7 * s, y + 8 * s]]), { fill: '#b98a2c', lw: 2, edge: 3 }); glow(c, x, y - 24 * s, 150 * s, '255,170,80', 0.55 + 0.08 * noise(t * 6 + x, 2)); for (const [h, w, col] of [[52, 14, '#d0602c'], [38, 9, '#f0a53c'], [22, 5, '#ffe9ae']]) { const f = 0.85 + 0.3 * noise(t * 7 + x + h, 3), q = lean * 26 + (noise(t * 4 + x, h) - 0.5) * 14; shape(c, curve([[x - w * s, y - 6 * s, 1], [x - w * 1.1 * s, y - h * 0.4 * f * s], [x + q * s, y - h * f * s, 1], [x + w * 1.1 * s, y - h * 0.4 * f * s], [x + w * s, y - 6 * s, 1]]), { fill: col, lw: h > 50 ? 1.7 : 0, shade: 0.2, edge: 4 }); } }
/** Battlement wall with the gate in the middle. open 0..1 swings the leaves; inside(c) paints what is seen through the arch. */
export function gate(c, t, { x = 256, y = 760, open = 0, inside, lean = 0 } = {}) {
  const W = 190, H = 290, top = y - H - 92, wall = [[x - 420, y + 6]]; for (let q = x - 420, i = 0; q < x + 420; q += 30, i++) { const h = i % 2 ? 24 : 0; wall.push([q, top + h], [q + 30, top + h]); } wall.push([x + 420, y + 6]);
  shape(c, poly(wall), { fill: '#8f6c34', lw: 2.8, edge: 20 }); for (let j = 0; j < 9; j++) { const Y = top + 48 + j * 40; stroke(c, [[x - 420, Y], [x + 420, Y]], 1.3, 'rgba(50,30,14,.45)'); for (let i = 0; i < 15; i++) { const X = x - 420 + i * 60 + (j % 2) * 30; stroke(c, [[X, Y], [X, Y + 40]], 1.2, 'rgba(50,30,14,.35)'); } } const fr = [[x - 420, top + 40], [x + 420, top + 40]]; stroke(c, fr, 11); stroke(c, fr, 7.4, GOLD); dots(c, along(fr, 44), 2, '#7a4b1c');
  const arch = (g) => curve([[x - W / 2 - g, y, 1], [x - W / 2 - g, y - H * 0.62], [x - W * 0.3 - g * 0.8, y - H * 0.88 - g * 0.7], [x, y - H - g * 1.3, 1], [x + W * 0.3 + g * 0.8, y - H * 0.88 - g * 0.7], [x + W / 2 + g, y - H * 0.62], [x + W / 2 + g, y, 1]]);
  shape(c, arch(26), { fill: '#b98a2c', lw: 2.8, edge: 12 }); shape(c, arch(12), { fill: '#8e2f27', lw: 2.2, edge: 6 }); c.save(); c.clip(arch(0)); c.fillStyle = '#171019'; c.fillRect(x - W, y - H - 20, W * 2, H + 40); if (open > 0.02 && inside) inside(c);
  for (const s of [-1, 1]) { const e = x + s * W / 2, k = 1 - 0.8 * open, P = (u, v) => [e - s * W / 2 * k * u, y - H * v - s * 0 + 26 * open * u * (0.5 - v)]; shape(c, poly([P(0, -0.02), P(1, -0.02), P(1, 1.06), P(0, 1.06)]), { fill: '#a5752c', lw: 2.6, edge: 12 * k }); for (let i = 0; i < 5; i++) { const v = 0.08 + i * 0.19; shape(c, poly([P(0.16, v), P(0.84, v), P(0.84, v + 0.13), P(0.16, v + 0.13)]), { fill: '#c4963c', lw: 1.8, edge: 6 * k }); const m = P(0.5, v + 0.065); shape(c, ell(m[0], m[1], 9 * k, 9), { fill: GOLD, lw: 1.6, edge: 3 }); } const h = P(0.9, 0.44); c.strokeStyle = '#2a1c13'; c.lineWidth = 5; c.stroke(ell(h[0], h[1], 8 * k, 10)); c.strokeStyle = '#8a5a24'; c.lineWidth = 2.6; c.stroke(ell(h[0], h[1], 8 * k, 10)); }
  c.restore(); shape(c, arch(0), { lw: 2.8 }); shape(c, curve([[x, y - H - 74, 1], [x + 9, y - H - 52], [x, y - H - 32, 1], [x - 9, y - H - 52]]), { fill: '#b8392d', lw: 2, edge: 4 });
  for (const d of [-1, 1]) torch(c, x + d * 158, y - 196, 1.05, t + d, lean);
}
/** Guardian's spear, held at the middle, point up. */
export function spear(c, a = 0, s = 1) { at(c, 0, 0, a, k => { stroke(k, [[0, 190], [0, -190]], 9.5); stroke(k, [[0, 190], [0, -190]], 6, '#7a4a2c'); for (const y of [-172, -150, 60, 176]) stroke(k, [[-5, y], [5, y]], 3.6, GOLD); shape(k, curve([[-7, -186, 1], [-19, -212], [0, -262, 1], [19, -212], [7, -186, 1]]), { fill: '#d8c9a0', lw: 2.4, edge: 6 }); stroke(k, [[0, -192], [0, -250]], 1.4, '#8a5a24'); for (const d of [-1, 1]) shape(k, curve([[0, -176, 1], [d * 13, -166], [d * 9, -144, 1], [0, -160]]), { fill: '#b8392d', lw: 1.6, edge: 3 }); }, s); }
