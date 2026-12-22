// "यमराज ने एक बच्चे के सामने हाथ जोड़े": Nachiketa waits three nights at Yama's gate (Katha Upanishad 1.1).
// Yama is grave and courteous, never frightening; the boy is brave, never rude. No dead and no torment are drawn.
import { W, INK, clamp, lerp, ss, frac, rad, rng, noise, curve, poly, shape, stroke, dots, along, ell, at } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import * as A from '/studio/storybook2d/ashram.js';
import { mace } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor } from '/studio/storybook2d/filmkit.js';

const blink = (t, p = 3.1, o = 0) => frac(t / p + o) > 0.965, br = t => Math.sin(t * 2.1) * 1.2, GOLD = '#d9b13f';
const vig = c => { screen(c); const g = c.createLinearGradient(0, 780, 0, 910); g.addColorStop(0, 'rgba(8,10,12,0)'); g.addColorStop(1, 'rgba(8,10,12,.75)'); c.fillStyle = g; c.fillRect(0, 770, W, 150); };
const dusk = c => { screen(c); N.sky(c, [[0, '#0f1826'], [0.3, '#1c3040'], [0.6, '#35545a'], [0.85, '#7c7a62'], [1, '#a68a5c']], -200, W + 400, 760); };

/** A flame that floats by itself: one boon. */
function boon(c, x, y, s, t, i) {
  const f = 0.85 + 0.25 * noise(t * 5, i), l = (noise(t * 2.4, i + 7) - 0.5) * 9; glow(c, x, y - 12 * s, 95 * s, '255,206,120', 0.6 * f); glow(c, x, y - 14 * s, 36 * s, '255,240,200', 0.7 * f);
  for (const [w, h, col] of [[11, 42, '#e88f34'], [7.5, 29, '#ffc863'], [4, 17, '#fff3cf']]) { c.fillStyle = col; c.fill(curve([[x + l * s, y - h * f * s, 1], [x + w * 0.85 * s, y - h * 0.4 * s], [x + w * 0.6 * s, y], [x, y + 3 * s], [x - w * 0.6 * s, y], [x - w * 0.85 * s, y - h * 0.4 * s]])); }
}
/** Gate of Yama's city: two carved pillars, a lintel and two leaves. open 0..1 slides light through the middle. */
function gate(c, x, y, s, open) {
  at(c, x, y, 0, k => {
    shape(k, poly([[-206, -470], [206, -470], [206, 0], [-206, 0]]), { fill: '#33424a', lw: 2.6, edge: 22 }); for (let i = 1; i < 9; i++) stroke(k, [[-204, -i * 52], [204, -i * 52]], 1.1, 'rgba(12,18,24,.45)'); for (let i = 0; i < 8; i++) for (let j = -4; j < 5; j++) stroke(k, [[j * 48 + (i % 2) * 24, -i * 52], [j * 48 + (i % 2) * 24, -i * 52 - 52]], 1, 'rgba(12,18,24,.3)');
    const arch = curve([[-112, 0, 1], [-112, -300, 1], [-92, -350], [-40, -382], [0, -412, 1], [40, -382], [92, -350], [112, -300, 1], [112, 0, 1]]); k.save(); k.clip(arch); const g = k.createLinearGradient(0, -400, 0, 0); g.addColorStop(0, '#5a5038'); g.addColorStop(1, '#e0aa58'); k.fillStyle = g; k.fillRect(-120, -420, 240, 430); if (open) glow(k, 0, -150, 260, '255,214,130', 0.6 * open);
    for (const d of [-1, 1]) { const w = 112 * (1 - 0.72 * open), a = d * 112, b = d * (112 - w); shape(k, poly([[a, -420], [b, -420], [b, 0], [a, 0]]), { fill: '#5b3b2a', lw: 2.6, edge: 12 }); for (let i = 0; i < 6; i++) { const q = -34 - i * 62; stroke(k, [[a, q], [b, q]], 6.4); stroke(k, [[a, q], [b, q]], 4, '#9a7430'); dots(k, along([[a - d * 10, q], [b + d * 10, q]], 4), 3.6, GOLD); } if (open < 0.4) { k.strokeStyle = INK; k.lineWidth = 7; k.stroke(ell(b + d * 20, -150, 13)); k.strokeStyle = GOLD; k.lineWidth = 4; k.stroke(ell(b + d * 20, -150, 13)); } }
    k.restore(); shape(k, arch, { lw: 10, line: '#1d1512' }); shape(k, arch, { lw: 5.5, line: '#b98a2c' });
    for (const d of [-1, 1]) A.pillar(k, d * 160, -480, 0, 64); shape(k, poly([[-226, -520], [226, -520], [212, -466], [-212, -466]]), { fill: '#4a5a5e', lw: 2.8, edge: 10 }); dots(k, along([[-206, -492], [206, -492]], 17), 4, '#b98a2c'); shape(k, curve([[-40, -518, 1], [-28, -556], [0, -590, 1], [28, -556], [40, -518, 1]]), { fill: '#4a5a5e', lw: 2.6, edge: 10 }); shape(k, ell(0, -540, 9), { fill: '#b8392d', lw: 1.8, edge: 4 });
  }, s);
}
const steps = (c, x, y, w, n = 3) => { for (let i = 0; i < n; i++) { const q = y + i * 17, r = w + i * 26; shape(c, poly([[x - r, q], [x + r, q], [x + r + 6, q + 18], [x - r - 6, q + 18]]), { fill: ['#6b6f64', '#5d6158', '#4f534c'][i % 3], lw: 2.2, edge: 6 }); } };
function yamalok(c, view, t, { open = 0, gx = 256, gs = 1, far = true } = {}) {
  dusk(c); view(0.12); N.stars(c, t, 33, 80, 480); view(0.2); N.cloud(c, 60, 300, 0.8, t); N.cloud(c, 470, 350, 0.9, t); if (far) { view(0.3); N.hills(c, 640, '#26363f', '#3c4f50', 21, 26); } view(0.6); gate(c, gx, 690, gs, open); view(1); V.ground(c, 690, '#5b5d4e', '#1b1f1f');
}
/** Thin old cow, facing right. */
function cow(c, x, y, s, t, col = '#b9a78c') { at(c, x, y, 0, k => {
  const n = 5 * Math.sin(t * 1.1 + x); for (const [q, f] of [[-46, 1], [38, 1], [-34, 0], [50, 0]]) stroke(k, [[q, -44], [q + 3, -22], [q, 0]], 11), stroke(k, [[q, -44], [q + 3, -22], [q, -1]], 7, f ? '#94846c' : col);
  stroke(k, [[-64, -84], [-76, -56], [-72, -26 + n * 0.4]], 3, INK); shape(k, curve([[-66, -86], [-40, -92], [0, -84], [30, -98], [52, -86], [58, -60], [30, -38], [-10, -34], [-52, -40], [-68, -62]]), { fill: col, lw: 2.3, edge: 12 }); for (const q of [-18, -8, 2, 12]) stroke(k, [[q, -74], [q + 4, -58], [q + 1, -44]], 1.4, 'rgba(60,40,26,.5)');
  at(k, 54, -84, rad(16 + n), h => { shape(h, curve([[-10, 14], [-4, -12], [16, -18], [40, -4], [50, 10], [42, 20], [20, 16], [6, 26]]), { fill: col, lw: 2.2, edge: 8 }); for (const d of [0, 8]) stroke(h, [[6 + d, -14], [4 + d, -30], [14 + d, -38]], 3.6, '#6d5a40'); shape(h, curve([[-2, -8], [-20, -6], [-16, 4], [0, 2]]), { fill: col, lw: 1.7, edge: 3 }); stroke(h, [[18, -4], [24, -2]], 2.2); dots(h, [[44, 8]], 1.8, INK); }); }, s); }
const pot = (k, s = 1) => at(k, 0, 12, 0, A.jarBody, s);
const namaste = (o = {}) => ({ hand: [66, -108], ha: rad(-78), hand2: [60, -106], ha2: rad(-80), ...o });

run('/productions/t4_52_nachiketa/', ({ CUT, word, END }) => {
  const FOLD = word(0, 8) - 0.35, SEND = word(1, 10) - 0.25, NIGHT = word(2, 4) - 0.2, SORRY = word(3, 2) - 0.2, BOONS = word(3, 5) - 0.15, ASK = word(4, 3) - 0.2, REFUSE = word(5, 3) - 0.15, KNOW = word(5, 4) - 0.1;

  // 1: Death bows to a child
  function shot1(c, t, u, L) {
    const cam = { x: lerp(256, 246, ss(0, L, u)), y: 0, z: lerp(1, 1.05, ss(0, L, u)) }, view = viewer(c, cam), k = ss(0.2, 1.1, u); yamalok(c, view, t, { open: 1, gx: 236, gs: 0.84 });
    view(1); steps(c, 96, 838, 96, 2); glow(c, 200, 600, 330, '255,206,120', 0.34); at(c, 478, 884, rad(3), q => mace(q, 0, 1.7));
    actor(c, cam, 'yama', 360, 884, 1.2, namaste({ hand: [lerp(84, 66, k), lerp(-60, -108, k)], hand2: [lerp(40, 60, k), lerp(-60, -106, k)], lean: rad(lerp(0, 8, k)), headA: rad(lerp(-4, 15, k)), lid: lerp(0, 0.8, k), breathe: br(t), blink: blink(t, 2.9), sway: Math.sin(t * 1.3) * 0.4 }), { flip: true, rgb: '255,206,130' });
    actor(c, cam, 'nachiketa', 116, 838, 0.68, { hand: [40, -46], ha: rad(110), hand2: [-44, 4], headA: rad(-12), gazeY: -1.6, smile: 0.3, wide: 0.6 * k, breathe: br(t + 1), blink: blink(t, 3.3, 0.3) }, { rgb: '255,214,150', shadow: 0.3 });
    view(1); N.motes(c, t, 31, 26, [20, 340, 500, 800]); vig(c);
  }

  // 2: anger, at the end of a poor gift
  function shot2(c, t, u, L) {
    const g = SEND - CUT[1], cam = { x: lerp(276, 232, ss(0.3, g + 0.2, u)), y: 0, z: lerp(1.02, 1.06, ss(0, L, u)) }, view = viewer(c, cam), k = ss(g - 0.1, g + 0.18, u); screen(c); N.sky(c, [[0, '#1c2530'], [0.35, '#40443f'], [0.7, '#9a7f54'], [1, '#c39a5a']]);
    view(0.2); glow(c, 330, 500, 300, '250,196,110', 0.45); view(0.35); A.trunks(c, 3, 610, [[30, 34, 10], [120, 26, -6], [330, 28, -8], [440, 36, 6]], '#5c5a48'); V.haze(c, 430, 640, '224,186,120', 0.3); view(0.7); V.groves(c, 17, -300, 800, 636, 20, '#3f452e'); A.hut(c, 454, 668, 0.86);
    view(0.85); V.ground(c, 660, '#7a683f', '#2a2417'); cow(c, 52, 706, 0.82, t); cow(c, 186, 698, 0.76, t + 2, '#a8957a'); cow(c, 298, 704, 0.78, t + 4, '#c2b29a');
    view(1); A.fire(c, 262, 860, 0.74, t);
    const stomp = 3 * Math.exp(-5 * Math.max(0, u - g - 0.15)) * (u > g + 0.15 ? 1 : 0);
    actor(c, cam, 'sage', 384, 868 + stomp, 1.24, { hand: [lerp(72, 112, k), lerp(-48, -128, k)], ha: rad(lerp(-40, -14, k)), hand2: [lerp(-60, -58, k), -6], lean: rad(lerp(2, 9, k)), headA: rad(lerp(8, -2, k)), stern: 4, brow: -2, mouth: (u > 0.4 && u < L - 0.5 ? 0.25 + 0.4 * noise(t * 9, 2) : 0) + 0.3 * k, breathe: br(t) * 1.6, blink: blink(t, 3.4) }, { flip: true, rgb: '255,190,110' });
    actor(c, cam, 'nachiketa', 122, 862, 0.84, { hand: [42, 2], hand2: [-44, 4], headA: rad(lerp(-10, -6, k)), lean: rad(-4 * k), gazeY: -1.4, worry: 2, wide: 1.6 * k, breathe: br(t + 1), blink: blink(t, 2.6, 0.4) }, { rgb: '255,200,130' });
    view(1.1); for (const [x, y, s] of [[10, 884, 56], [500, 886, 60]]) N.grass(c, x, y, s, '#2b2a18', t, x); N.motes(c, t, 52, 18, [20, 380, 500, 760]); vig(c);
  }

  // 3: a closed gate, three moons
  function shot3(c, t, u, L) {
    const n = NIGHT - CUT[2], cam = { x: 256, y: lerp(18, 0, ss(0, L, u)), z: lerp(1.16, 1, ss(0, L * 0.9, u)) }, view = viewer(c, cam), q = clamp((u - n * 0.35) / (L - n * 0.35 - 0.1)) * 3, night = Math.min(2, Math.floor(q)), v = q - night;
    dusk(c); view(0.1); N.stars(c, t, 33, 120, 560); const mx = lerp(-40, 552, v), my = 400 - 172 * Math.sin(Math.PI * v); if (u > n * 0.35) M.moon(c, mx, my, 25); view(0.2); N.cloud(c, 40, 380, 0.7, t); N.cloud(c, 486, 330, 0.7, t);
    view(0.4); N.hills(c, 660, '#1f2d38', '#34474c', 21, 26); view(0.8); gate(c, 256, 742, 0.86, 0); view(1); V.ground(c, 740, '#4c5148', '#161a1b'); steps(c, 256, 742, 116, 3);
    const low = lerp(1, 0.32, ss(n, L - 0.2, u)); for (const x of [96, 416]) { stroke(c, [[x, 812], [x, 716]], 7); stroke(c, [[x, 812], [x, 716]], 4.4, '#b98a2c'); shape(c, curve([[x - 22, 812, 1], [x - 12, 800], [x + 12, 800], [x + 22, 812, 1]]), { fill: '#b98a2c', lw: 2, edge: 5 }); shape(c, curve([[x - 20, 714, 1], [x, 720], [x + 20, 714, 1], [x + 10, 728], [x - 10, 728]]), { fill: '#9c4a30', lw: 2, edge: 5 }); boon(c, x, 713, 0.85 * low, t, x); }
    glow(c, 256, 760, 210, '190,206,190', 0.22); const tired = ss(n, L - 0.4, u);
    actor(c, cam, 'nachiketa', 256, 838, 0.62, { sit: 1, hand: [60, 22], ha: rad(12), hand2: [-60, 22], ha2: rad(168), headA: rad(lerp(-8, 9, tired) + 2 * Math.sin(t * 1.1)), lid: lerp(0, 0.75, tired), worry: 2 * tired, breathe: br(t * 0.7), blink: blink(t, lerp(3, 1.7, tired)) }, { rgb: '220,214,180' });
    vig(c);
  }

  // 4: water for the guest, then three flames
  function shot4(c, t, u, L) {
    const s = SORRY - CUT[3], b = BOONS - CUT[3], cam = { x: lerp(256, 262, ss(0, L, u)), y: 0, z: lerp(1.02, 1.07, ss(0, L, u)) }, view = viewer(c, cam), come = ss(-0.3, s, u), give = ss(b - 0.35, b + 0.05, u); yamalok(c, view, t, { open: 1, gx: 300, gs: 0.84 });
    view(1); glow(c, 300, 560, 300, '255,206,120', 0.3); at(c, 486, 884, rad(3), q => mace(q, 0, 1.65));
    const y = 884, bow = 1 - give;
    actor(c, cam, 'yama', lerp(430, 366, come), y, 1.18, { hand: [lerp(94, 108, give), lerp(-44, -92, give)], ha: rad(lerp(4, -16, give)), hand2: [lerp(74, -60, give), lerp(-34, -10, give)], ha2: rad(lerp(4, 100, give)), hold: give < 0.35 ? q => at(q, 6, -4, 0, z => pot(z, 0.82), 1 - give) : null, lean: rad(lerp(3, 10, come * bow) ), headA: rad(lerp(2, 13, come * bow)), lid: 0.6 * bow, worry: 3 * bow, smile: 0.6 * give, breathe: br(t), blink: blink(t, 2.8), sway: (1 - come) * 1.4 }, { flip: true, rgb: '255,206,130' });
    actor(c, cam, 'nachiketa', 112, 876, 0.8, { hand: [lerp(48, 62, ss(s, s + 0.6, u)), lerp(0, -70, ss(s, s + 0.6, u))], ha: rad(-20), hand2: [-44, 4], headA: rad(-10), gazeY: -1.2, smile: lerp(0.2, 1, give), wide: 1.2 * give, breathe: br(t + 1), blink: blink(t, 3.2, 0.3) }, { rgb: '255,214,150' });
    view(1); for (let i = 0; i < 3; i++) { const k = ss(b + i * 0.24, b + i * 0.24 + 0.4, u); if (k > 0) boon(c, 190 + (i - 1) * 46, lerp(560, 478 - (i === 1 ? 34 : 0), k) + 5 * Math.sin(t * 2 + i * 2), 1.15 * k, t, i + 3); }
    N.motes(c, t, 61, 26, [20, 340, 500, 800]); vig(c);
  }

  // 5: the question
  function shot5(c, t, u, L) {
    const a = ASK - CUT[4], cam = { x: 256, y: 0, z: lerp(1, 1.035, ss(0, L, u)) }, view = viewer(c, cam), k = ss(a, a + 0.5, u); dusk(c); view(0.15); N.stars(c, t, 41, 70, 560); view(0.3); glow(c, 256, 560, 420, '255,196,110', 0.4); view(0.5); gate(c, 256, 900, 1.25, 0.5); screen(c); c.fillStyle = 'rgba(14,20,26,.45)'; c.fillRect(0, 0, W, 911);
    actor(c, cam, 'yama', 404, 1085, 1.68, { hand: [40, -30], hand2: [-50, 0], headA: rad(lerp(10, -3, k)), lean: rad(lerp(5, -2, k)), gazeY: lerp(1.2, 0.6, k), wide: 3.2 * k, brow: 4 * k, breathe: br(t) }, { flip: true, rgb: '255,206,130', shadow: 0 });
    const talk = u > a - 0.1 && u < L - 0.45 ? 0.2 + 0.5 * noise(t * 8, 4) : 0;
    actor(c, cam, 'nachiketa', 110, 1030, 1.46, { hand: [54, -70], ha: rad(-50), hand2: [-44, 4], headA: rad(-7), gazeY: -1, mouth: talk, smile: 0.2, breathe: br(t + 1), blink: blink(t, 3.4, 0.6) }, { rgb: '255,220,150', shadow: 0 });
    view(1); boon(c, 252, 640 + 5 * Math.sin(t * 1.8), 1.9, t, 4); N.motes(c, t, 71, 30, [20, 320, 500, 840]); vig(c);
  }

  // 6a: gold and a kingdom, offered and refused
  function shot6a(c, t, u, L) {
    const f = REFUSE - CUT[5], cam = { x: 256, y: 0, z: lerp(1.05, 1.02, ss(0, L, u)) }, view = viewer(c, cam), k = ss(-0.2, 0.35, u) * (1 - ss(f, f + 0.6, u)); dusk(c); view(0.15); N.stars(c, t, 41, 60, 460); glow(c, 256, 480, 380, '255,200,110', 0.25 + 0.35 * k);
    if (k > 0.01) { c.save(); c.globalAlpha = k; view(0.5); V.farTemple(c, 388, 610, 2.3, '#c79a45'); V.farTemple(c, 130, 610, 1.9, '#b98a3c'); c.restore(); } view(0.6); for (const [x, y, s] of [[60, 640, 1.2], [250, 650, 1.3], [450, 640, 1.2]]) N.cloud(c, x, y, s, t);
    view(1); V.ground(c, 700, '#5b5d4e', '#1b1f1f');
    if (k > 0.01) { c.save(); c.globalAlpha = k; const r = rng(9); for (const [cx, w] of [[92, 84], [420, 92]]) { glow(c, cx, 800, 150, '255,214,110', 0.4 * k); const L2 = []; for (let i = 0; i < 74; i++) { const q = r(); L2.push([cx + (r() - 0.5) * 2 * w * (1 - q), 846 - q * 92]); } L2.sort((a, b) => a[1] - b[1]); for (const [x, y] of L2) shape(c, ell(x, y, 9.5, 5.4, (x - cx) * 0.004), { fill: '#e0b545', lw: 1.5, shade: 0.4, edge: 3 }); }
      at(c, 420, 752, rad(-6), z => { shape(z, curve([[-34, 0, 1], [-46, -44, 1], [-22, -24, 1], [0, -62, 1], [22, -24, 1], [46, -44, 1], [34, 0, 1]]), { fill: GOLD, lw: 2.5, edge: 8 }); stroke(z, [[-34, -4], [0, 2], [34, -4]], 7); stroke(z, [[-34, -4], [0, 2], [34, -4]], 4.4, '#b98a2c'); shape(z, ell(0, -26, 5, 7), { fill: '#b8392d', lw: 1.5, edge: 3 }); }); for (let i = 0; i < 9; i++) { const q = frac(t * 0.6 + i * 0.37); N.star8(c, 40 + (i * 97) % 430, 730 + (i * 53) % 100, 7 * Math.sin(q * Math.PI), '#fff0bd'); } c.restore(); }
    const no = ss(f - 0.15, f + 0.1, u) * (1 - ss(f + 0.55, f + 0.9, u));
    actor(c, cam, 'nachiketa', 250, 868, 1.12, { hand: [lerp(56, 76, no), lerp(-20, -104, no)], ha: rad(lerp(20, -84, no)), hand2: [-44, 4], headA: rad(-4 + 7 * no * Math.sin((u - f) * 13)), blink: no > 0.3, smile: 0.4, breathe: br(t) }, { rgb: '255,220,150' }); vig(c);
  }
  // 6b: the teacher and the pupil
  function shot6b(c, t, u, L) {
    const cam = { x: 256, y: lerp(-8, 0, ss(0, L, u)), z: lerp(1.08, 1, ss(0, L * 0.9, u)) }, view = viewer(c, cam), k = ss(0, 1, u); dusk(c); view(0.1); N.stars(c, t, 41, 120, 560); view(0.3); glow(c, 256, 560, 430, '255,214,140', 0.35 + 0.35 * k); N.cloud(c, 40, 420, 0.8, t); N.cloud(c, 480, 400, 0.8, t); view(0.6); gate(c, 256, 700, 0.9, 1); view(1); V.ground(c, 698, '#6a6750', '#1d201e');
    c.save(); c.globalCompositeOperation = 'screen'; for (let i = 0; i < 3; i++) { const q = frac(t * 0.28 + i / 3), r = 40 + 230 * q; c.strokeStyle = `rgba(255,226,160,${0.4 * (1 - q) * k})`; c.lineWidth = 2; c.stroke(ell(254, 640, r)); } c.restore();
    for (const x of [30, 484]) A.lampStand(c, x, 812, 104, t, x);
    actor(c, cam, 'yama', 392, 862, 1.2, { sit: 1, hand: [72, -112], ha: rad(-84), hand2: [-72, 18], ha2: rad(168), headA: rad(5), smile: 0.8, lid: 0.3, breathe: br(t), blink: blink(t, 3) }, { flip: true, rgb: '255,212,140' });
    actor(c, cam, 'nachiketa', 122, 862, 0.96, namaste({ sit: 1, headA: rad(-7), gazeY: -0.8, smile: 1, breathe: br(t + 1), blink: blink(t, 3.3, 0.4) }), { rgb: '255,220,150' });
    view(1); boon(c, 254, 664 + 5 * Math.sin(t * 1.8), lerp(1.2, 1.9, k), t, 4); N.motes(c, t, 95, 34, [0, 320, 520, 820]); vig(c);
  }

  return {
    shots: [{ from: 0, draw: shot1 }, { from: CUT[1], draw: shot2 }, { from: CUT[2], draw: shot3 }, { from: CUT[3], draw: shot4 }, { from: CUT[4], draw: shot5 }, { from: CUT[5], draw: shot6a }, { from: KNOW, draw: shot6b }],
    phrases: [[0, [0, 3, 4]], [0, [4, 7, 12]], [1, [0, 2, 7]], [1, [7, 9, 12]], [2, [0, 2, 4]], [2, [4, 7, 10]], [3, [0, 2, 4]], [3, [4, 5, 8]], [4, [0, 2, 3]], [4, [3, 6, 9]], [5, [0, 3, 4]], [5, [4, 5, 8]], [6, [0, 2, 5]], [6, [5, 6, 9]]],
  };
});
