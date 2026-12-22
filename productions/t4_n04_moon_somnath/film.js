// "चाँद घटता-बढ़ता क्यों है?": Chandra, Rohini and Daksha's curse (Mahabharata, Shalya 35; Shiva Purana, Kotirudra 14; Prabhasa is Somnath).
import { W, TAU, lerp, ss, frac, rad, rng, noise, curve, poly, shape, stroke, dots, ell, at, hangDisc } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import { figure, LOOKS, trident } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor, contact, stage } from '/studio/storybook2d/filmkit.js';

const blink = (t, p = 3.1, o = 0) => frac(t / p + o) > 0.965, br = t => Math.sin(t * 2.1) * 1.2, GOLD = '#d9b13f';
const vig = (c, k = 1) => { screen(c); const g = c.createLinearGradient(0, 780, 0, 910); g.addColorStop(0, 'rgba(8,10,12,0)'); g.addColorStop(1, `rgba(8,10,12,${0.75 * k})`); c.fillStyle = g; c.fillRect(0, 770, W, 150); };
const namaste = (o = {}) => ({ hand: [66, -108], ha: rad(-78), hand2: [60, -106], ha2: rad(-80), ...o });
const talk = u => 0.2 + 0.55 * Math.abs(Math.sin(u * 8.5));
const night = (c, view, t, y = 760) => { screen(c); N.sky(c, [[0, '#0f1730'], [0.35, '#24345a'], [0.7, '#57688a'], [1, '#9aa0a4']], -200, W + 400, y); view(0.12); N.stars(c, t, 41, 90, 560); };
/** Moon disc at (x, y); p = lit part, 1 full to 0 new. */
function moon(c, x, y, r, p, k = 1) {
  glow(c, x, y, r * 3.4, '226,230,236', (0.15 + 0.6 * p) * k); shape(c, ell(x, y, r), { fill: '#2c3753', lw: 2.4, shade: 0.3, edge: 12 }); hangDisc(c, x, y, r); if (p < 0.02) return;
  c.save(); c.clip(ell(x, y, r - 1)); const q = new Path2D(), e = (1 - 2 * p) * r; q.arc(x, y, r, -Math.PI / 2, Math.PI / 2); q.ellipse(x, y, Math.abs(e), r, 0, Math.PI / 2, -Math.PI / 2, e > 0); c.fillStyle = '#f3ecd4'; c.fill(q); c.clip(q); for (const [a, b, s] of [[-0.3, -0.25, 0.2], [0.28, 0.3, 0.17], [0.15, -0.42, 0.12], [-0.36, 0.34, 0.13], [0.55, -0.1, 0.12]]) { c.fillStyle = 'rgba(150,140,120,.32)'; c.fill(ell(x + a * r, y + b * r, s * r)); } c.restore();
}
const bank = (c, view, t, y) => { view(1); for (const [x, d, s] of [[-10, 14, 1.6], [120, 0, 1.7], [262, 10, 1.8], [400, 0, 1.7], [520, 14, 1.6]]) N.cloud(c, x, y + d, s, t); };
/** A Shivling on its base, with three ash lines, leaves and a flower. */
function ling(c, x, y, s) { at(c, x, y, 0, k => { shape(k, curve([[-74, 0, 1], [-66, -20], [66, -20], [74, 0, 1]]), { fill: '#6f6a68', lw: 2.6, edge: 9 }); shape(k, curve([[-58, -20, 1], [-68, -40], [58, -40], [104, -34, 1], [98, -24], [54, -20, 1]]), { fill: '#7f7a76', lw: 2.6, edge: 8 }); shape(k, curve([[-34, -38, 1], [-36, -92], [-24, -122], [0, -132], [24, -122], [36, -92], [34, -38, 1]]), { fill: '#4e4d55', lw: 2.8, edge: 14 }); for (const q of [-98, -91, -84]) stroke(k, [[-24, q], [0, q + 4], [24, q]], 3.4, '#ece8dc'); dots(k, [[0, -90]], 4.4, '#b8392d'); for (const d of [-1, 0, 1]) at(k, d * 9, -132, d * 0.8, z => shape(z, curve([[0, 0, 1], [-7, -11], [0, -24, 1], [7, -11]]), { fill: '#5d8048', lw: 1.6, edge: 3 })); }, s); }

run('/productions/t4_n04_moon_somnath/', ({ CUT, word, END }) => {
  const CURSE = word(3, 8) - 0.1, DOWN = word(5, 2) - 0.1, UP = word(5, 5) - 0.1, PLACE = word(5, 8) - 0.15;
  const SARI = ['#a8433f', '#3f6f78', '#b5823a', '#6d4472', '#4d7a4a', '#a85a7a', '#4d5f96', '#b5613a', '#7d7a3a'];
  const wives = SARI.map((cloth, i) => ({ ...LOOKS.revati, cloth, scarf: SARI[(i + 4) % 9], woman: SARI[(i + 2) % 9] }));

  // 1: the moon god watches himself fade
  function shot1(c, t, u, L) {
    const cam = { x: 256, y: lerp(0, 16, ss(0, L, u)), z: lerp(1, 1.07, ss(0, L, u)) }, view = viewer(c, cam), p = lerp(0.96, 0.24, ss(0.3, L - 0.3, u)); night(c, view, t); view(0.6); moon(c, 262, 440, 190, p);
    actor(c, cam, 'chandra', 246, 880, 1.3, { hand: [78, -124 + 4 * Math.sin(t * 2)], ha: rad(-70), hand2: [-58, -10], headA: rad(lerp(-10, -3, ss(0.4, 1.6, u))), gazeY: -1, wide: 2, worry: 4, mouth: 0.25, breathe: br(t) * 1.4, blink: blink(t, 2.9, 0.4) }, { rgb: '226,232,240', shadow: 0 }); bank(c, view, t, 872); N.motes(c, t, 31, 26, [20, 260, 500, 760], '226,232,240'); vig(c, 0.7);
  }
  // 2: twenty-seven sisters: three rows of nine
  function shot2(c, t, u, L) {
    const cam = { x: lerp(244, 268, ss(0, L, u)), y: 0, z: lerp(1.06, 1, ss(0, L, u)) }, view = viewer(c, cam), n = 27 * ss(0.1, 1.5, u); night(c, view, t); view(0.3); moon(c, 256, 268, 62, 1);
    for (let row = 0; row < 3; row++) { const y = 566 + row * 118, s = 0.44 + row * 0.045; view(1); for (let i = 0; i < 6; i++) N.cloud(c, -10 + i * 108, y + 4, 1.05, t + row); stage.draw(c, k => viewer(k, cam)(1), k => { for (let i = 0; i < 9; i++) if (row * 9 + i < n) { const x = 256 + (i - 4) * (52 + row * 3), hop = 7 * Math.sin(Math.min(1, n - row * 9 - i) * Math.PI); at(k, x, y - hop, 0, z => figure(z, wives[(i + row * 4) % 9], { ...namaste({ hand: [44, -100], hand2: [38, -98] }), headA: rad(3), smile: 1, breathe: br(t + i), blink: blink(t, 3, i / 9 + row / 5) }), i > 4 ? -s : s, s); } }, { rgb: '240,224,180' }); }
    view(1.05); for (let i = 0; i < 6; i++) N.cloud(c, -20 + i * 112, 884, 1.5, t); N.motes(c, t, 33, 24, [20, 260, 500, 800], '236,232,214'); vig(c, 0.6);
  }
  // 3: only Rohini
  function shot3(c, t, u, L) {
    const cam = { x: 256, y: lerp(4, 16, ss(0, L, u)), z: lerp(1, 1.08, ss(0, L, u)) }, view = viewer(c, cam); night(c, view, t); view(0.4); moon(c, 262, 420, 118, 1); view(0.8); c.save(); stage.draw(c, k => viewer(k, cam)(0.8), k => { for (const [x, i, f] of [[34, 0, 1], [84, 3, 1], [430, 4, -1], [482, 7, -1]]) at(k, x, 742, 0, z => figure(z, wives[i], { hand: [30, -20], hand2: [-30, -10], headA: rad(14), worry: 4, lid: 0.5, breathe: br(t + i), blink: blink(t, 3, i / 9) }), 0.52 * f, 0.52); }, { halo: 0.3, rgb: '150,166,200' }); screen(c); c.fillStyle = 'rgba(14,20,42,.42)'; c.fillRect(0, 0, W, 911); c.restore();
    bank(c, view, t, 800); view(1); glow(c, 262, 600, 280, '255,226,170', 0.7); const pose = { breathe: br(t), smile: 1 };
    actor(c, cam, 'chandra', 186, 846, 1.06, { ...pose, hand: [84, -56], ha: rad(-6), hand2: [-56, -4], headA: rad(3), blink: blink(t, 3.1, 0.2) }, { shadow: 0, rgb: '232,234,236' }); actor(c, cam, 'revati', 336, 846, 0.98, { ...pose, hand: [80, -60], ha: rad(8), hand2: [-44, 0], headA: rad(5), lid: 0.4, blink: blink(t, 3.6, 0.6) }, { flip: true, shadow: 0, rgb: '255,222,160' }); view(1.05); for (const x of [30, 180, 340, 490]) N.cloud(c, x, 896, 1.5, t); N.motes(c, t, 35, 26, [60, 300, 460, 780]); vig(c, 0.6);
  }
  // 4: a father's curse
  function shot4(c, t, u, L) {
    const s = CURSE - CUT[3], k = ss(s - 0.4, s, u), fade = ss(s, s + 1.0, u), cam = { x: 256, y: lerp(0, 12, ss(0, L, u)), z: lerp(1, 1.08, ss(s - 0.4, L, u)) }, view = viewer(c, cam); night(c, view, t); screen(c); c.fillStyle = `rgba(30,10,20,${0.35 * k})`; c.fillRect(0, 0, W, 911); view(0.3); moon(c, 404, 330, 72, lerp(1, 0.3, fade)); bank(c, view, t, 800);
    actor(c, cam, 'revati', 44, 846, 0.72, { hand: [44, -128], ha: rad(-100), hand2: [-36, 0], headA: rad(16), worry: 5, lid: 0.6, breathe: br(t) * 1.6 }, { shadow: 0 });
    view(1); glow(c, 300, 560, 210, '255,120,70', 0.7 * k); if (k > 0.1) for (let i = 0; i < 3; i++) { const y0 = 580 + i * 12, pts = [[266, y0 - 34]]; for (let j = 1; j < 6; j++) pts.push([266 + j * 22, y0 - 30 + 13 * Math.sin(t * 30 + j * 2.6 + i * 2)]); c.globalAlpha = k * (1 - 0.6 * ss(s + 0.8, s + 1.5, u)); stroke(c, pts, 5, 'rgba(255,120,60,.6)'); stroke(c, pts, 2, '#ffe2b0'); c.globalAlpha = 1; }
    actor(c, cam, 'chandra', 412, 852, 1.0, { hand: [lerp(60, 48, k), lerp(-20, -118, k)], ha: rad(-90), hand2: [-60, lerp(0, -40, k)], lean: rad(-9 * k), headA: rad(-5 * k), wide: 3 * k, worry: 5 * k, mouth: 0.6 * k, breathe: br(t), blink: k ? false : blink(t, 3) }, { flip: true, shadow: 0, halo: lerp(0.9, 0.25, fade), rgb: '226,232,240' });
    if (fade) stage.draw(c, q => { viewer(q, cam)(1); q.translate(412, 852); q.scale(-1, 1); }, q => { q.globalAlpha = 0.5 * fade; q.filter = 'grayscale(1) brightness(.6)'; figure(q, LOOKS.chandra, { hand: [48, -118], ha: rad(-90), hand2: [-60, -40], lean: rad(-9), headA: rad(-5), wide: 3, worry: 5, mouth: 0.6, breathe: br(t) }); q.filter = 'none'; q.globalAlpha = 1; }, { halo: 0, warm: 0 });
    actor(c, cam, 'daksha', 170, 868, 1.2, { hand: [lerp(50, 104, k), lerp(-60, -112, k)], ha: rad(lerp(-80, -8, k)), grip: false, hand2: [-62, -4], headA: rad(-2), stern: 5, wide: 1, mouth: u > 0.6 ? talk(u) : 0, breathe: br(t) * 1.4, blink: blink(t, 3.4, 0.5) }, { shadow: 0, rgb: '255,170,110' }); view(1.05); for (const x of [30, 180, 340, 490]) N.cloud(c, x, 908, 1.5, t); vig(c, 0.7);
  }
  const shore = (c, view, t) => { view(0.4); M.sea(c, view, t, { horizon: 590, front: 716, n: 6 }); view(1); V.ground(c, 742, '#a8926a', '#3d3528'); for (let i = 0; i < 3; i++) stroke(c, Array.from({ length: 12 }, (_, j) => [-20 + j * 50, 744 + i * 4 + 5 * Math.sin(j * 1.3 + t * 1.2 + i)]), 3 - i * 0.7, 'rgba(236,238,228,.7)'); };
  // 5: worship by the sea
  function shot5(c, t, u, L) {
    const cam = { x: lerp(268, 250, ss(0, L, u)), y: 0, z: lerp(1.1, 1, ss(0, L, u)) }, view = viewer(c, cam); night(c, view, t, 700); view(0.25); moon(c, 150, 330, 46, 0.12); shore(c, view, t); view(1); glow(c, 366, 730, 250, '255,206,130', 0.75); ling(c, 366, 838, 1.16);
    for (const x of [276, 470]) { glow(c, x, 838, 70, '255,190,100', 0.6); shape(c, curve([[x - 13, 846, 1], [x + 13, 846, 1], [x + 8, 855], [x - 8, 855]]), { fill: '#a8683a', lw: 1.8, edge: 4 }); shape(c, curve([[x - 4, 846, 1], [x - 5, 838], [x + Math.sin(t * 9 + x), 826, 1], [x + 5, 838], [x + 4, 846, 1]]), { fill: '#ffd06a', lw: 1.2, shade: 0, line: 'rgba(150,70,20,.8)' }); }
    actor(c, cam, 'chandra', 146, 836, 1.06, { sit: 1, ...namaste(), lean: rad(6), headA: rad(9), lid: 0.8, worry: 2, breathe: br(t), blink: blink(t, 2.2) || u > 1.2 }, { halo: 0.45, rgb: '220,228,238' }); view(1); for (let i = 0; i < 9; i++) { const q = frac(t * 0.22 + i / 9); at(c, 366 + 50 * Math.sin(i * 2.4), 650 + 130 * q, t + i, z => shape(z, curve([[-6, 0, 1], [0, -4], [6, 0, 1], [0, 4]]), { fill: i % 2 ? '#f0e6cc' : '#e8a23a', lw: 1, shade: 0 })); } N.motes(c, t, 51, 22, [220, 500, 500, 820]); vig(c);
  }
  // 6: fifteen days down, fifteen days up
  function shot6(c, t, u, L) {
    const d = DOWN - CUT[5], b = UP - CUT[5], e = PLACE - CUT[5], p = u < b ? lerp(1, 0.03, ss(d, b - 0.1, u)) : lerp(0.03, 1, ss(b, e - 0.1, u)), cam = { x: 256, y: lerp(12, 0, ss(0, e, u)), z: lerp(1.07, 1, ss(0, e, u)) }, view = viewer(c, cam); night(c, view, t, 700); view(0.4); moon(c, 118, 372, 78, p, 1.2); for (let i = 0; i < 15; i++) { const a = -2.6 + i / 14 * 5.2 - Math.PI / 2, on = u < b ? i < 15 * (1 - ss(d, b - 0.1, u)) : i < 15 * ss(b, e - 0.1, u); dots(c, [[118 + Math.cos(a) * 104, 372 + Math.sin(a) * 104]], 4.4, on ? '#f3ecd4' : 'rgba(120,134,170,.6)'); }
    shore(c, view, t); view(1); glow(c, 344, 520, 340, '206,224,240', 0.7); actor(c, cam, 'shiva', 346, 850, 1.3, { hand: [84, -98], ha: rad(-84), hand2: [-74, -44], ha2: rad(-100), hold2: q => trident(q, 0, 0.9), headA: rad(4), smile: 1, lid: 0.2, mouth: u > 0.3 && u < e ? talk(u) * 0.8 : 0, breathe: br(t), blink: blink(t, 3.3, 0.2) }, { flip: true, rgb: '214,232,244' });
    actor(c, cam, 'chandra', 118, 872, 0.86, { ...namaste(), headA: rad(-10), gazeY: -1, smile: ss(b, e, u), worry: 3 * (1 - ss(b, e, u)), breathe: br(t), blink: blink(t, 3) }, { halo: 0.3 + 0.7 * p, rgb: '226,232,240' }); N.motes(c, t, 53, 22, [20, 420, 500, 800], '236,236,220'); vig(c);
  }
  // 7: Somnath, under a full moon
  function shot7(c, t, u, L) {
    const cam = { x: 256, y: lerp(-22, 0, ss(0, L, u)), z: lerp(1.14, 1, ss(0, L, u)) }, view = viewer(c, cam); night(c, view, t, 700); view(0.3); moon(c, 256, 330, 88, 1, 1.2); shore(c, view, t); view(1); glow(c, 256, 640, 330, '255,212,140', 0.6);
    const st = '#c9a470', dk = '#a8845a', box = (x0, x1, y0, y1, f) => shape(c, poly([[x0, y1], [x0, y0], [x1, y0], [x1, y1]]), { fill: f, lw: 2.5, edge: 9 }); box(96, 416, 786, 812, dk); box(116, 396, 762, 786, st); box(140, 372, 668, 762, st);
    shape(c, curve([[168, 668, 1], [172, 610], [196, 540], [232, 478], [256, 462, 1], [280, 478], [316, 540], [340, 610], [344, 668, 1]]), { fill: st, lw: 2.8, edge: 18 }); for (const y of [640, 608, 576, 544, 512]) { const w = 88 * Math.sqrt((y - 455) / 213); stroke(c, [[256 - w, y], [256, y + 7], [256 + w, y]], 2, 'rgba(90,56,30,.65)'); } for (const d of [-1, 1]) { shape(c, curve([[256 + d * 78, 668, 1], [256 + d * 82, 630], [256 + d * 98, 604, 1], [256 + d * 114, 630], [256 + d * 116, 668, 1]]), { fill: dk, lw: 2.3, edge: 8 }); }
    shape(c, ell(256, 456, 20, 8), { fill: GOLD, lw: 2.2, edge: 4 }); shape(c, curve([[247, 450, 1], [246, 436], [256, 420, 1], [266, 436], [265, 450, 1]]), { fill: GOLD, lw: 2.2, edge: 4 }); stroke(c, [[256, 424], [256, 372]], 3.4, '#7a4a26'); shape(c, curve([[257, 374, 1], [290, 382 + 3 * Math.sin(t * 4)], [318, 388 + 5 * Math.sin(t * 4 + 1), 1], [288, 398 + 3 * Math.sin(t * 4)], [257, 402, 1]]), { fill: '#c4532a', lw: 2, edge: 5 });
    shape(c, curve([[226, 762, 1], [226, 716], [240, 696], [256, 690, 1], [272, 696], [286, 716], [286, 762, 1]]), { fill: '#3a2418', lw: 2.6, edge: 8 }); glow(c, 256, 738, 60, '255,190,100', 0.9); ling(c, 256, 761, 0.3); for (const x of [158, 186, 326, 354]) { box(x - 7, x + 7, 672, 762, dk); } for (const x of [120, 176, 336, 392]) { glow(c, x, 782, 34, '255,190,100', 0.7); dots(c, [[x, 780]], 3.6, '#ffe2a0'); }
    actor(c, cam, 'chandra', 78, 872, 0.62, { ...namaste(), smile: 1, headA: rad(-6), breathe: br(t), blink: blink(t, 3) }, { rgb: '232,236,240' }); N.motes(c, t, 55, 26, [20, 420, 500, 800], '236,236,220'); vig(c);
  }
  return {
    shots: [{ from: 0, draw: shot1 }, { from: CUT[1], draw: shot2 }, { from: CUT[2], draw: shot3 }, { from: CUT[3], draw: shot4 }, { from: CUT[4], draw: shot5 }, { from: CUT[5], draw: shot6 }, { from: PLACE, draw: shot7 }],
    phrases: [[0, [0, 1, 3]], [0, [3, 4, 10]], [1, [0, 2, 4]], [1, [4, 7, 9]], [2, [0, 2, 5]], [2, [5, 6, 8]], [3, [0, 1, 4]], [3, [4, 6, 8]], [3, [8, 9, 11]], [4, [0, 3, 5]], [4, [5, 7, 10]], [5, [0, 2, 5]], [5, [5, 7, 8]], [5, [8, 10, 12]]],
  };
});
