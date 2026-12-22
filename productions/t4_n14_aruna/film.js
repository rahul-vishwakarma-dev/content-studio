// "सूर्य के सारथी के पैर क्यों नहीं हैं?": Aruna, Vinata and the two eggs (Mahabharata, Adi Parva 16). He opens and closes the film as its strongest figure.
import { W, TAU, lerp, ss, frac, rad, rng, noise, curve, poly, shape, stroke, dots, ell, at, hangDisc } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import * as A from '/studio/storybook2d/ashram.js';
import * as F from '/studio/storybook2d/fauna.js';
import { figure, LOOKS } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor, contact, stage } from '/studio/storybook2d/filmkit.js';
import { blink, br, talk, namaste, vig, rays, petals, spark, thing, sky, bank, woods, ferns } from '/studio/storybook2d/scene.js';

const DAWN = { rgb: '255,170,100' }, WARM = { rgb: '255,214,146' };
/** Aruna: a man to the waist, dawn cloud below it. */
const half = (c, cam, x, y, s, t, pose, o = {}) => thing(c, cam, x, y, s, k => {
  for (const [a, w, col] of [[0, 1, '#c4532a'], [1, 0.72, '#e08a4a'], [2, 0.42, '#f2bd76']]) { const f = 9 * Math.sin(t * 1.7 + a); shape(k, curve([[-52 * w, -206, 1], [-66 * w, -150], [-50 * w + f, -96], [-74 * w + f, -48], [-34 + f * 1.6, -6, 1], [-10 + f, -40], [18 + f, -14, 1], [30 * w + f, -62], [64 * w, -112], [54 * w, -206, 1]]), { fill: col, lw: a ? 1.4 : 2.6, edge: 10, line: a ? 'rgba(120,40,20,.5)' : undefined }); }
  k.save(); k.beginPath(); k.rect(-500, -900, 1000, 710); k.clip(); figure(k, LOOKS.aruna, pose); k.restore();
}, { shadow: 0, ...DAWN, ...o });
const sun = (c, x, y, r, t, k = 1) => { rays(c, x, y, t, k); glow(c, x, y, r * 3.2, '255,214,130', 0.8 * k); shape(c, ell(x, y, r), { fill: '#f2c04e', lw: 2.6, edge: 16 }); shape(c, ell(x, y, r * 0.8), { fill: '#f8dc8a', lw: 1.6, shade: 0 }); hangDisc(c, x, y, r); };
/** The sun's horses, one behind another. */
const team = (c, cam, x, y, s, run, n = 3) => { for (let i = n - 1; i >= 0; i--) thing(c, cam, x + i * 30 * s, y - i * 20 * s, s, k => F.horse(k, run + i * 0.13, { coat: ['#f0e2c0', '#e6cf9c', '#d9b97c'][i % 3], mane: '#b8602f' }), { shadow: 0, ...WARM }); };
/** Leafy shelter whose light goes through the seasons. */
const nest = (c, view, t, kind = 'day') => woods(c, view, t, { kind, hut: 430 });

run('/productions/t4_n14_aruna/', ({ CUT, word, END }) => {
  const NOT = word(0, 6) - 0.1, BREAK = word(2, 6) - 0.1, TIME = word(4, 6) - 0.1, BORN = word(5, 3) - 0.1, RED = word(6, 6) - 0.2;
  const vin = (c, cam, x, y, s, t, pose, o = {}) => actor(c, cam, 'vinata', x, y, s, { breathe: br(t), blink: blink(t, 3.1, 0.3), ...pose }, { ...WARM, ...o });
  const eggs = (c, cam, t, first, second = {}) => { if (first) thing(c, cam, 268, 836, 1.15, k => F.egg(k, first), WARM); thing(c, cam, 410, 836, 1.15, k => F.egg(k, second), WARM); };

  function shot1(c, t, u, L) {
    const cam = { x: 256, y: lerp(0, 12, ss(0, L, u)), z: lerp(1, 1.07, ss(0, L, u)) }, view = viewer(c, cam), b = 4 * Math.sin(u * 9); sky(c, view, 'dawn', t, 860); view(0.4); sun(c, 210, 470, 118, t); bank(c, view, t, 700, 0.7);
    team(c, cam, 474, 838 + b, 1.0, u * 1.5); thing(c, cam, 122, 884 + b, 1.35, k => { F.chariot(k, 0, true); F.chariot(k, u * 8, false, { col: '#b5502c' }); }, { shadow: 0, ...DAWN });
    view(1); glow(c, 224, 780, 150, '255,150,80', 0.4 + 0.5 * ss(NOT - 0.1, NOT + 0.5, u)); half(c, cam, 224, 868 + b, 1.24, t, { hand: [110, -74 + b], ha: rad(6), grip: true, hand2: [86, -58 + b], ha2: rad(8), grip2: true, headA: rad(-3), smile: 0.6, breathe: br(t), blink: blink(t, 2.8, 0.4) });
    view(1); for (const d of [0, 9]) { const q = [[364, 530 + d * 2 + b], [430, 630 + d], [560, 640 + d]]; stroke(c, q, 5); stroke(c, q, 2.8, '#a8502c'); } bank(c, view, t, 916); N.motes(c, t, 31, 26, [20, 260, 500, 780]); vig(c, 0.5);
  }
  function shot2(c, t, u, L) { // five hundred years: light and leaves change
    const n = Math.min(3, Math.floor(u / L * 4)), cam = { x: 256, y: 0, z: lerp(1.1, 1, ss(0, L, u)) }, view = viewer(c, cam); nest(c, view, t, ['day', 'dusk', 'night', 'dawn'][n]); eggs(c, cam, t, {}); vin(c, cam, 118, 862, 1.08, t, { sit: 1, hand: [86, -34], ha: rad(6), hand2: [-44, -8], ha2: rad(30), headA: rad(8 + n * 2), worry: n * 1.3, lid: 0.3 }, n === 2 ? { rgb: '170,190,220' } : {});
    if (n === 1 || n === 3) petals(c, t * 1.6, 16, n === 1 ? ['#a8683a', '#7d4632'] : undefined); ferns(c, view, t); vig(c);
  }
  function shot3(c, t, u, L) { // impatience
    const b = BREAK - CUT[2], k = ss(0.3, b - 0.2, u), z = ss(b, b + 0.7, u), cam = { x: lerp(256, 246, ss(0, L, u)), y: lerp(0, 24, ss(0, L, u)), z: lerp(1.04, 1.18, ss(0, L, u)) }, view = viewer(c, cam); nest(c, view, t, 'dusk'); view(1); rays(c, 268, 740, t, z, '#ff9a5a'); glow(c, 268, 740, 210, '255,120,60', 0.8 * z); eggs(c, cam, t, { crack: z, lit: z });
    vin(c, cam, 124, 866, 1.14, t, { hipY: 70, hand: [lerp(50, 108, k), lerp(-100, -20 + 4 * Math.sin(u * 9) * (1 - z), k)], ha: rad(4), hand2: [40, -110], ha2: rad(-80), lean: rad(6 * k), headA: rad(8), worry: 4, wide: 2.4 * z, feet: { near: { x: 34, y: 0, a: 0 }, far: { x: -30, y: 0, a: 0 } } }); ferns(c, view, t); vig(c);
  }
  function shot4(c, t, u, L) { // half made, and shining
    const k = ss(-0.1, 0.8, u), cam = { x: 256, y: 6, z: lerp(1.04, 1.12, ss(0, L, u)) }, view = viewer(c, cam); nest(c, view, t, 'dusk'); view(1); rays(c, 290, 640, t, 0.9, '#ffb070'); glow(c, 290, 680, 280, '255,150,80', 0.8);
    c.save(); view(1); c.beginPath(); c.rect(-300, -300, 1200, 1108); c.clip(); half(c, cam, 290, lerp(1010, 924, k), 1.0, t, { hand: [40, -60], ha: rad(150), hand2: [-44, -40], ha2: rad(40), headA: rad(-8), gazeY: -1, worry: 2, breathe: br(t), blink: u < 0.5 || blink(t, 2.6) }, { flip: true }); c.restore(); thing(c, cam, 290, 846, 1.75, k => F.shellHalf(k), WARM);
    vin(c, cam, 104, 874, 1.1, t, { hand: [46, -146], ha: rad(-110), hand2: [40, -100], ha2: rad(-80), headA: rad(6), wide: 2, worry: 5 }); ferns(c, view, t); N.motes(c, t, 33, 26, [120, 400, 480, 780], '255,190,120'); vig(c);
  }
  function shot5(c, t, u, L) { // give the other one time
    const k = ss(TIME - CUT[4] - 0.2, TIME - CUT[4] + 0.6, u), r = ss(0, 1.4, u), cam = { x: 256, y: lerp(0, 8, r), z: lerp(1.08, 1.02, ss(0, L, u)) }, view = viewer(c, cam); nest(c, view, t, 'dawn'); view(1); glow(c, 226, 520, 300, '255,160,90', 0.7); rays(c, 226, 520, t, 0.6, '#ffc080');
    thing(c, cam, 420, 850, 1.25, q => F.egg(q, { lit: k, shadow: 0.5 + 0.5 * Math.sin(t * 2) }), WARM); view(1); glow(c, 420, 770, 160, '255,214,120', 0.8 * k); half(c, cam, 232, lerp(862, 806, r) + 5 * Math.sin(t * 1.6), 1.1, t, { hand: [lerp(80, 118, k), lerp(-110, -52, k)], ha: rad(lerp(-70, 18, k)), hand2: [-66, -20], headA: rad(lerp(-2, 7, k)), smile: 0.5, mouth: u > 0.8 ? talk(u) : 0, breathe: br(t), blink: blink(t, 3) });
    vin(c, cam, 74, 880, 0.88, t, { ...namaste(), headA: rad(-14), gazeY: -1, worry: 4 }); ferns(c, view, t); vig(c);
  }
  function shot6(c, t, u, L) { // Garuda
    const k = ss(BORN - CUT[5] - 0.4, BORN - CUT[5] + 0.3, u), cam = { x: 256, y: 0, z: lerp(1.12, 1, ss(0, L, u)) }, view = viewer(c, cam); nest(c, view, t, 'day'); view(1); rays(c, 256, 560, t, 1.2); glow(c, 256, 560, 420, '255,220,130', 0.9);
    thing(c, cam, 256, lerp(900, 850, k), lerp(0.7, 1.12, k), q => F.garuda(q, t, { hand: [96, -150], ha: rad(-70), grip: true, hand2: [-96, -150], ha2: rad(-110), grip2: true, headA: rad(-5), stern: 2, wide: 1, breathe: br(t), blink: blink(t, 3) }, { flap: lerp(-1.4, 0.2 + 0.4 * Math.sin(t * 4), k) }), { shadow: 0, ...WARM }); for (const [x, f] of [[96, 0], [424, 1]]) thing(c, cam, x, 878, 1.0, q => F.shellHalf(q), { flip: !!f, rot: f ? 0.3 : -0.3, ...WARM });
    view(1); for (let i = 0; i < 16; i++) { const q = frac(t * 0.6 + i / 16), a = i * 2.4; spark(c, 256 + Math.cos(a) * 240 * q, 580 + Math.sin(a) * 260 * q, 6 * (1 - q)); } ferns(c, view, t); vig(c);
  }
  function shot7(c, t, u, L) { // the first red of every morning
    const r = ss(RED - CUT[6] - 0.3, RED - CUT[6] + 1.6, u), rise = ss(0, L, u), cam = { x: 256, y: 0, z: lerp(1.08, 1, ss(0, L, u)) }, view = viewer(c, cam); sky(c, view, 'night', t, 800); screen(c); c.save(); c.globalAlpha = 0.35 + 0.65 * r; const g = c.createLinearGradient(0, 200, 0, 800); g.addColorStop(0, '#3a3a66'); g.addColorStop(0.45, '#a8485a'); g.addColorStop(0.8, '#e8783e'); g.addColorStop(1, '#f6bd6a'); c.fillStyle = g; c.fillRect(0, 0, W, 911); c.restore();
    view(0.4); sun(c, 300, lerp(840, 470, ss(0, L, u)), 104, t, 0.5 + 0.5 * r); view(0.5); N.hills(c, 760, '#6d3f4a', '#8a5648', 12, 40, 'rgba(28,24,26,.55)', -400, 1000, 1000); V.groves(c, 9, -300, 800, 800, 16, '#4a3538'); for (const x of [60, 440]) V.farTemple(c, x, 812, 1.1, '#3f2c34');
    const b = 5 * Math.sin(t * 2), y = lerp(720, 660, rise) + b; view(1); bank(c, view, t, y + 24, 0.8); team(c, cam, 418, y, 0.72, u * 1.2, 4);
    thing(c, cam, 150, y, 0.95, q => F.chariot(q, 0, true, { col: '#b5502c' }), { shadow: 0, ...DAWN }); actor(c, cam, 'surya', 122, y - 56, 0.66, { hand: [60, -110], ha: rad(-80), hand2: [-50, -10], smile: 1, headA: rad(-3), breathe: br(t), blink: blink(t, 3) }, { shadow: 0, ...WARM }); thing(c, cam, 150, y, 0.95, q => F.chariot(q, u * 7, false, { col: '#b5502c' }), { shadow: 0, ...DAWN });
    half(c, cam, 256, y + 12, 0.86, t, { hand: [104, -74], ha: rad(6), grip: true, hand2: [80, -60], ha2: rad(8), grip2: true, headA: rad(-3), smile: 1, breathe: br(t), blink: blink(t, 2.8, 0.4) }); view(1); for (const d of [0, 7]) stroke(c, [[352, y - 68 + d], [400, y - 78 + d], [470, y - 80 + d]], 2.8, '#7a3420'); N.motes(c, t, 39, 30, [20, 300, 500, 800], '255,200,140'); vig(c, 0.6);
  }
  return {
    shots: [shot1, shot2, shot3, shot4, shot5, shot6, shot7].map((draw, i) => ({ from: CUT[i], draw })),
    phrases: [[0, [0, 2, 6]], [0, [6, 8, 10]], [1, [0, 3, 5]], [1, [5, 8, 11]], [2, [0, 2, 5]], [2, [5, 6, 8]], [3, [0, 1, 3]], [3, [3, 5, 10]], [4, [0, 3, 6]], [4, [6, 7, 8]], [4, [8, 10, 12]], [5, [0, 3, 6]], [6, [0, 2, 6]], [6, [6, 9, 11]]],
  };
});
