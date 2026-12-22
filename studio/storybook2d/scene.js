// storybook2d / scene — small things most films use: breathing, folded hands, skies, light rays, falling petals, an animal on the ground.
import { W, TAU, lerp, frac, rad, rng, noise, curve, shape, dots, stroke, at, ell } from './ink.js';
import { glow } from './light.js';
import * as N from './nature.js';
import * as M from './sea.js';
import * as V from './village.js';
import * as A from './ashram.js';
import { viewer, screen, contact, stage } from './filmkit.js';

export const GOLD = '#d9b13f', blink = (t, p = 3.1, o = 0) => frac(t / p + o) > 0.965, br = t => Math.sin(t * 2.1) * 1.2, talk = u => 0.2 + 0.55 * Math.abs(Math.sin(u * 8.5));
export const namaste = (o = {}) => ({ hand: [66, -108], ha: rad(-78), hand2: [60, -106], ha2: rad(-80), ...o });
export const vig = (c, k = 1) => { screen(c); const g = c.createLinearGradient(0, 780, 0, 910); g.addColorStop(0, 'rgba(8,10,12,0)'); g.addColorStop(1, `rgba(8,10,12,${0.75 * k})`); c.fillStyle = g; c.fillRect(0, 770, W, 150); };
const SKY = {
  dawn: [[0, '#26375a'], [0.3, '#6a6a88'], [0.58, '#c98a6c'], [0.8, '#eab46c'], [1, '#f3d08c']], dusk: [[0, '#1b2036'], [0.3, '#3d3f5e'], [0.58, '#84687a'], [0.8, '#cf9a72'], [1, '#e6bb7c']],
  night: [[0, '#0f1730'], [0.35, '#24345a'], [0.7, '#57688a'], [1, '#9aa0a4']], day: [[0, '#2f4d68'], [0.35, '#5f8494'], [0.7, '#b8b490'], [1, '#e2c68a']], war: [[0, '#241a26'], [0.35, '#5a3a3a'], [0.7, '#a8684a'], [1, '#d99a5c']],
};
export const sky = (c, view, kind, t = 0, h = 760) => { screen(c); N.sky(c, SKY[kind], -200, W + 400, h); if (kind === 'night' || kind === 'dusk') { view(0.12); N.stars(c, t, 14, kind === 'night' ? 90 : 44, 520); } };
export const bank = (c, view, t, y, p = 1) => { view(p); for (const [x, d, s] of [[-10, 14, 1.6], [120, 0, 1.7], [262, 10, 1.8], [400, 0, 1.7], [520, 14, 1.6]]) N.cloud(c, x, y + d, s, t); };
export const rays = (c, x, y, t, k, col = '#ffe9b0', n = 14) => { for (let i = 0; i < n; i++) { const q = i / n * TAU + t * 0.07; c.save(); c.globalAlpha = 0.15 * k; c.fillStyle = col; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 900 * Math.cos(q - 0.07), y + 900 * Math.sin(q - 0.07)); c.lineTo(x + 900 * Math.cos(q + 0.07), y + 900 * Math.sin(q + 0.07)); c.fill(); c.restore(); } };
export const petals = (c, t, n, cols = ['#e8a23a', '#c4532a', '#e3a0a0']) => { for (let i = 0; i < n; i++) { const q = frac(t * 0.15 + i * 0.381), x = (i * 73) % 520 + 14 * Math.sin(t + i); at(c, x, 190 + q * 690, t * 1.2 + i, z => shape(z, curve([[-7, 0, 1], [0, -4.4], [7, 0, 1], [0, 4.4]]), { fill: cols[i % cols.length], lw: 1.1, shade: 0.2, edge: 2 })); } };
export const spark = (c, x, y, r) => { if (r > 0.4) { glow(c, x, y, r * 3.4, '255,224,150', 0.8); dots(c, [[x, y]], r * 0.34, '#fff2c8'); } };
/** Anything drawn with its feet at 0,0, lit like a puppet. */
export const thing = (c, cam, x, y, s, fn, { flip = false, shadow = 0.5, r = 120, rot = 0, ...light } = {}) => { viewer(c, cam)(1); if (shadow) contact(c, x, y + 3, r * s, shadow); stage.draw(c, k => { viewer(k, cam)(1); k.translate(x, y); if (rot) k.rotate(rot); k.scale(flip ? -s : s, s); }, fn, { halo: 0.8, ...light }); };
export const dust = (c, t, y, col = 'rgba(226,170,110,.16)', n = 16) => { const r = rng(8); for (let i = 0; i < n; i++) { const q = frac(r() + t * 0.18), x = lerp(-80, W + 80, frac(r() + t * 0.05)); c.fillStyle = col; c.fill(ell(x, y - 70 * q, 50 + 70 * q, 18 + 26 * q)); } };
export const rope = (c, pts, w = 6) => { stroke(c, pts, w + 3); stroke(c, pts, w, '#c9a56a'); };
/** Snow slopes under high peaks. */
export function snow(c, view, t, { warm = 0 } = {}) {
  screen(c); N.sky(c, [[0, '#17243b'], [0.3, '#34506b'], [0.6, warm ? '#a88f86' : '#7d97a6'], [0.82, warm ? '#e2b27a' : '#b9c4c0'], [1, '#d8d6c8']], -200, W + 400, 720); view(0.12); N.stars(c, t, 21, 46, 330);
  view(0.28); for (const [x, y, w, h] of [[40, 640, 420, 270], [470, 640, 440, 300], [256, 650, 520, 370]]) { shape(c, curve([[x - w / 2, y, 1], [x - w * 0.3, y - h * 0.46, 1], [x - w * 0.2, y - h * 0.5, 1], [x, y - h, 1], [x + w * 0.16, y - h * 0.62, 1], [x + w * 0.26, y - h * 0.56, 1], [x + w / 2, y, 1]]), { fill: '#6f8798', lw: 2.2, edge: 18 }); shape(c, curve([[x - w * 0.15, y - h * 0.62, 1], [x, y - h, 1], [x + w * 0.13, y - h * 0.68, 1], [x + w * 0.07, y - h * 0.6, 1], [x + w * 0.02, y - h * 0.7, 1], [x - w * 0.06, y - h * 0.55, 1]]), { fill: '#eef0ea', lw: 1.7, edge: 8 }); }
  view(0.5); N.hills(c, 632, '#a9bcc4', '#8ba2b0', 6, 26); view(0.7); for (let i = 0; i < 9; i++) { const x = -40 + i * 74 + 16 * Math.sin(i * 5), s = 0.8 + 0.35 * noise(i, 4); if (x > 150 && x < 370) continue; for (const [d, q] of [[0, 32], [-26, 25], [-50, 17]]) { shape(c, curve([[x - q * s, 676 + d * s, 1], [x, 676 + (d - 38) * s, 1], [x + q * s, 676 + d * s, 1]]), { fill: '#3f5d58', lw: 1.9, edge: 7 }); stroke(c, [[x - q * s * 0.55, 676 + (d - 13) * s], [x, 676 + (d - 36) * s], [x + q * s * 0.4, 676 + (d - 19) * s]], 4 * s, '#e9ede8'); } }
  view(1); N.hills(c, 690, '#dfe5e2', '#8a9aa6', 9, 12, 'rgba(28,34,46,.6)', -400, 1000, 1100);
  for (const [x, y, w, h, k] of [[30, 730, 120, 34, 3], [486, 742, 130, 40, 7]]) { M.rock(c, x, y, w, h, k, '#6b7078'); stroke(c, [[x - w * 0.3, y - h * 0.8], [x, y - h * 1.02], [x + w * 0.28, y - h * 0.8]], 7, '#eef0ea'); }
}
export const flakes = (c, t, k = 1) => { screen(c); const r = rng(12); for (let i = 0; i < 70; i++) { const s = 0.8 + r() * 2.2, x = frac(r() + t * 0.02 * s) * (W + 40) - 20 + 10 * Math.sin(t + i), y = frac(r() + t * 0.055 * s) * 930; c.globalAlpha = k * (0.4 + 0.4 * r()); dots(c, [[x, y]], s, '#f3f4ee'); } c.globalAlpha = 1; };
/** Open woodland at warm evening (or any sky kind). */
export function woods(c, view, t, { kind = 'day', y = 700, hut = null, green = '#466038', soil = ['#8f8050', '#33301f'] } = {}) {
  sky(c, view, kind, t); view(0.3); glow(c, 330, 430, 340, '255,226,150', kind === 'night' ? 0.15 : 0.45); view(0.35); A.trunks(c, 3, y - 40, [[20, 32, 10], [120, 24, -6], [236, 24, 8], [350, 26, -8], [452, 34, 6]], kind === 'night' ? '#33463f' : '#5d6a58'); V.haze(c, 440, y - 20, '230,206,140', kind === 'night' ? 0.1 : 0.32);
  view(0.6); A.trunks(c, 5, y - 10, [[-14, 56, 14], [512, 60, -12]], '#3f4236'); V.groves(c, 17, -300, 800, y - 16, 26, green); if (hut !== null) { view(0.85); A.hut(c, hut, y + 6, 0.95, 0.8); } view(1); V.ground(c, y, ...soil); for (const [x, d, s] of [[18, 26, 34], [250, 14, 22], [488, 28, 36]]) N.grass(c, x, y + d, s, '#435a30', t, x);
}
/** Dusty plain of a battle, with far banners. */
export function field(c, view, t, y = 700) {
  sky(c, view, 'war', t); view(0.2); glow(c, 256, 520, 380, '255,170,90', 0.5); view(0.35); N.hills(c, y - 60, '#6d4a44', '#8a5f4c', 12, 26); view(0.55); for (let i = 0; i < 11; i++) { const x = -60 + i * 62, h = 90 + 40 * noise(i, 3); stroke(c, [[x, y - 14], [x + 4, y - 14 - h]], 3.4, '#3a2a28'); shape(c, curve([[x + 4, y - 14 - h, 1], [x + 34, y - 6 - h + 4 * Math.sin(t * 4 + i), 1], [x + 5, y + 10 - h, 1]]), { fill: i % 2 ? '#7a3a30' : '#8a6a3a', lw: 1.6, edge: 3 }); }
  view(1); V.ground(c, y, '#9a7248', '#33241a'); view(0.8); dust(c, t, y + 10);
}
export const ferns = (c, view, t) => { view(1.12); for (const [x, a, b, k] of [[-6, -1.15, 0.9, 1], [518, -1.98, -0.9, 3]]) N.frond(c, x, 930, 180, a, b, '#22301c', t, k, 6); for (const [x, y, s] of [[80, 922, 50], [430, 924, 54]]) N.grass(c, x, y, s, '#26341f', t, x); };
/** Royal hall. */
export const court = (c, view, t, y = 700) => { screen(c); c.fillStyle = '#241d22'; c.fillRect(0, 0, W, 911); A.hall(c, view, t, { floor: y }); };
