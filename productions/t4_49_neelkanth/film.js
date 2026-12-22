// "साँप-बिच्छू में ज़हर कहाँ से आया?": Shiva drinks the halahala (Bhagavata Purana 8.7.18-46: he takes it in his palm; the drops go to snakes, scorpions and some plants). He is never shown in pain.
import { W, TAU, lerp, ss, frac, rad, rng, noise, curve, poly, shape, stroke, dots, ell, at } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import * as A from '/studio/storybook2d/ashram.js';
import * as F from '/studio/storybook2d/fauna.js';
import { figure, LOOKS } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor, contact, stage } from '/studio/storybook2d/filmkit.js';
import { blink, br, talk, namaste, vig, rays, spark, thing, sky, bank, woods, ferns, snow, flakes, rope } from '/studio/storybook2d/scene.js';
import { asura, trident } from '/studio/storybook2d/cast.js';

const COOL = { rgb: '190,214,240' }, POISON = '70,130,235';
/** Shiva; blue 0..1 tints his throat. */
const shiva = (c, cam, x, y, s, pose, blue = 0, o = {}) => thing(c, cam, x, y, s, k => {
  figure(k, LOOKS.shiva, pose); if (!blue) return; k.save(); k.translate(0, pose.sit ? -40 : -200); k.rotate(pose.lean || 0); const b = pose.breathe || 0; k.globalAlpha = 0.82 * blue; shape(k, curve([[-3, -146, 1], [-7, -134 + b], [-10, -124 + b, 1], [31, -124 + b, 1], [23, -136 + b], [22, -144, 1]]), { fill: '#2f63c9', lw: 1.2, edge: 5 }); k.globalAlpha = 1; glow(k, 9, -132, 44, POISON, 0.9 * blue); k.restore();
}, { ...COOL, r: 110, ...o });
const smoke = (c, x, y, t, k, h = 420) => { for (let i = 0; i < 26; i++) { const q = frac(t * 0.16 + i / 26), a = Math.sin(i * 2.4 + q * 4), X = x + a * (20 + 150 * q), Y = y - h * q, r = 26 + 70 * q; const g = c.createRadialGradient(X, Y, 0, X, Y, r); g.addColorStop(0, `rgba(38,60,140,${0.5 * k * (1 - q)})`); g.addColorStop(1, 'rgba(20,30,80,0)'); c.fillStyle = g; c.fillRect(X - r, Y - r, 2 * r, 2 * r); } };
const drop = (c, x, y, s = 1) => { glow(c, x, y, 46 * s, POISON, 0.95); shape(c, curve([[x, y - 17 * s, 1], [x + 8 * s, y], [x, y + 9 * s], [x - 8 * s, y]]), { fill: '#3f74dc', lw: 1.8, edge: 4 }); };
/** The mass of poison he gathers. */
const orb = (c, x, y, r, t) => { if (r < 1) return; glow(c, x, y, r * 3.4, POISON, 0.95); shape(c, curve(Array.from({ length: 9 }, (_, i) => { const a = i / 9 * TAU + t * 0.6, q = r * (1 + 0.14 * Math.sin(t * 5 + i * 2)); return [x + Math.cos(a) * q, y + Math.sin(a) * q]; })), { fill: '#24408f', lw: 2, edge: 7 }); dots(c, [[x - r * 0.3, y - r * 0.3]], r * 0.22, '#8fb4f5'); };
const plant = (c, t, lit) => { stroke(c, [[0, 0], [3, -40], [-3, -92]], 8); stroke(c, [[0, 0], [3, -40], [-3, -92]], 5, '#4f6b38'); for (const [y, d] of [[-20, 1], [-40, -1], [-60, 1], [-78, -1]]) shape(c, curve([[0, y, 1], [d * 26, y - 22], [d * 58, y - 14, 1], [d * 40, y + 2], [d * 20, y + 4]]), { fill: '#587848', lw: 2, edge: 5 }); for (const y of [-14, -32, -50, -68]) for (const d of [-1, 1]) stroke(c, [[0, y], [d * 11, y - 5]], 2.2); shape(c, curve([[-7, -88, 1], [-13, -120], [-32, -146, 1], [-8, -138], [6, -154, 1], [16, -136], [34, -140, 1], [16, -116], [4, -88, 1]]), { fill: lit ? '#8fa8ea' : '#e6ddf0', lw: 2.3, edge: 7 }); };

run('/productions/t4_49_neelkanth/', ({ CUT, word, END }) => {
  const FALL = word(0, 10) - 0.2, SMOKE = word(1, 6) - 0.2, DRINK = word(3, 7) - 0.1, B2 = word(4, 4) - 0.1, B3 = word(4, 5) - 0.1, B4 = word(4, 8) - 0.1, NEEL = word(5, 8) - 0.1;
  const snake = (c, cam, x, y, s, t, o = {}, l = {}) => thing(c, cam, x, y, s, k => F.naga(k, t, { crown: false, ...o }), { ...COOL, ...l });

  function shot1(c, t, u, L) {
    const cam = { x: lerp(256, 272, ss(0, L, u)), y: lerp(0, 14, ss(0, L, u)), z: lerp(1, 1.08, ss(0, L, u)) }, view = viewer(c, cam); snow(c, view, t); const q = frac(Math.max(0, u - FALL + 1.1) / 1.1), X = 322, Y = 640;
    shiva(c, cam, 176, 872, 1.32, { hand: [106, -20], ha: rad(4), hand2: [-74, -44], ha2: rad(-100), hold2: k => trident(k, 0, 0.95), headA: rad(8), lid: 0.25, smile: 0.5, breathe: br(t), blink: blink(t, 3) }, 0.0); view(1); orb(c, X + 8, Y - 16, 21, t); drop(c, X + 18, lerp(Y + 10, 742, u > 0.2 ? q : 0), 1.15 * (1 - 0.4 * ss(0.9, 1, q)));
    snake(c, cam, 404, 874, 0.9, t, { h: 96, headA: rad(-24), tongue: 0.5 + 0.5 * Math.sin(t * 6), fork: 1 }, { flip: true }); flakes(c, t, 0.7); vig(c);
  }
  function shot2(c, t, u, L) { // the churned sea gives up its poison first
    const k = ss(SMOKE - CUT[1] - 0.2, SMOKE - CUT[1] + 0.8, u), cam = { x: 256, y: lerp(-18, 10, ss(0, L, u)), z: 1.05 }, view = viewer(c, cam); sky(c, view, 'dusk', t, 760); screen(c); c.fillStyle = `rgba(14,18,60,${0.4 * k})`; c.fillRect(0, 0, W, 911); view(0.5); M.sea(c, view, t * (1.6 - k), { horizon: 610, front: 730, n: 5, tone: k });
    view(1); const r = 0.03 * Math.sin(t * 4) * (1 - k); at(c, 256, 790, r, z => { shape(z, curve([[-104, 0, 1], [-88, -120], [-62, -170], [-54, -250], [-24, -300], [-6, -372, 1], [26, -310], [48, -240], [70, -160], [92, -104], [106, 0, 1]]), { fill: '#6b655e', lw: 3, edge: 22 }); for (const p of [[[-40, -40], [-30, -150], [-8, -250]], [[34, -30], [30, -130], [16, -220]]]) stroke(z, p, 1.8, 'rgba(30,22,20,.6)'); for (const [x, y, q] of [[-66, -118, 9], [48, -190, 9], [-20, -268, 7], [66, -96, 9]]) N.grass(z, x, y, q * 2, '#4f6b48', t, x); });
    const slack = 26 * k, v = d => [[256 + d * 84, 700], [256 + d * 150, 706 + slack], [256 + d * 214, 690 + slack * 1.6], [256 + d * 320, 684]]; for (const y of [676, 696, 716]) { stroke(c, [[168, y], [256, y + 13], [344, y]], 19); stroke(c, [[168, y], [256, y + 13], [344, y]], 14, '#6d8a5a'); } for (const d of [-1, 1]) { stroke(c, v(d), 19); stroke(c, v(d), 14, '#6d8a5a'); }
    const back = 16 * k; for (const [who, x, s] of [['indra', 62, 0.6], ['varuna', 14, 0.56]]) actor(c, cam, who, x - back, 822, s, { hand: [lerp(96, 60, k), lerp(-66, -150, k)], ha: rad(lerp(0, -70, k)), hand2: [lerp(80, 40, k), lerp(-60, -140, k)], lean: rad(lerp(-10, -16, k)), headA: rad(-4), wide: 3 * k, worry: 4 * k, mouth: 0.7 * k, breathe: br(t), blink: blink(t, 3, x) }, { shadow: 0 });
    for (const [x, s, i] of [[448, 0.6, 0], [500, 0.56, 1]]) thing(c, cam, x + back, 822, s, z => asura(z, { club: false, a1: lerp(-0.2, 0.9, k), a2: lerp(-0.4, 0.8, k) }), { flip: true, shadow: 0, halo: 0.4, rgb: '255,150,110' }); view(1); glow(c, 256, 760, 260, POISON, 0.8 * k); smoke(c, 256, 800, t, 1.6 * k, 520);
    view(1.05); M.waves(c, { y: 836, amp: 20, len: 120, phase: t * 0.8, a: k > 0.5 ? '#223a78' : '#2f4a68', b: '#10182e' }); vig(c);
  }
  function shot3(c, t, u, L) { // everyone comes to him
    const cam = { x: 256, y: 0, z: lerp(1.14, 1, ss(0, L, u)) }, view = viewer(c, cam); snow(c, view, t, { warm: 1 }); screen(c); c.fillStyle = 'rgba(120,40,20,.18)'; c.fillRect(0, 0, W, 911); view(1); glow(c, 256, 560, 340, '200,220,240', 0.7); M.rock(c, 256, 780, 330, 60, 5, '#767c84');
    shiva(c, cam, 256, 742, 1.42, { sit: 1, hand: [60, -130], ha: rad(-88), hand2: [-50, -10], ha2: rad(30), headA: rad(3), lid: 0.2, smile: 0.7, breathe: br(t), blink: u < 0.7 || blink(t, 3) }, 0, { shadow: 0 }); const fold = i => ({ ...namaste(), headA: rad(-14), gazeY: -1, worry: 4, breathe: br(t + i), blink: blink(t, 2.8, i / 5) });
    for (const [who, x, y, s, f] of [['indra', 56, 880, 0.66, 0], ['agni', 132, 902, 0.62, 0], ['varuna', 384, 902, 0.62, 1], ['chandra', 458, 880, 0.66, 1]]) actor(c, cam, who, x, y, s, fold(x), { flip: !!f }); flakes(c, t); vig(c);
  }
  function shot4(c, t, u, L) { // he gathers it all in one palm, and drinks
    const d = DRINK - CUT[3], g = ss(0.1, d - 0.5, u), k = ss(d - 0.3, d + 0.4, u), blue = ss(d + 0.6, d + 1.3, u), cam = { x: lerp(256, 244, k), y: lerp(6, -14, k), z: lerp(1.02, 1.13, ss(0, L, u)) }, view = viewer(c, cam); snow(c, view, t);
    const s = 1.42, x = 210, y = 926, hx = lerp(78, 56, k), hy = lerp(-44, -150, k); view(1); if (g < 1) smoke(c, 420, 760, t, 1.4 * (1 - g), 420); for (let i = 0; i < 14; i++) { const q = frac(t * 0.8 + i / 14); if (g < 1 && u < d) dots(c, [[lerp(540, x + hx * s, q), lerp(330 + i * 34, y - (200 - hy) * s, q)]], 5 * (1 - q) + 2, 'rgba(70,120,230,.75)'); }
    actor(c, cam, 'parvati', 452, 890, 0.94, { hand: [48, -112], ha: rad(-100), hand2: [40, -40], ha2: rad(150), headA: rad(4), worry: 1.5, breathe: br(t), blink: blink(t, 3.2, 0.5) }, { flip: true, ...COOL });
    shiva(c, cam, x, y, s, { hand: [hx, hy], ha: rad(lerp(-10, -70, k)), hand2: [-72, -30], ha2: rad(-100), hold2: q => trident(q, 0, 0.9), headA: rad(lerp(4, -13, k)), mouth: 0.5 * k * (1 - blue), lid: 0.8 * k * (1 - blue), smile: blue, breathe: br(t), blink: k < 0.3 && blink(t, 3) }, blue, { halo: 1 }); view(1); orb(c, x + (hx + 13) * s, y - (200 - hy + 14) * s, 24 * g * (1 - ss(d + 0.1, d + 0.7, u)), t); flakes(c, t, 0.8); vig(c);
  }
  function shot5(c, t, u, L) { // three drops
    const a = CUT[4], p = [0.35, B2 - a, B3 - a, B4 - a], cam = { x: 256, y: 10, z: lerp(1.02, 1.08, ss(0, L, u)) }, view = viewer(c, cam); woods(c, view, t, { kind: 'night', soil: ['#4f4b35', '#1c1c16'], green: '#2b3a30' }); const lit = i => ss(p[i] - 0.05, p[i] + 0.3, u);
    thing(c, cam, 104, 846, 1.12, k => F.naga(k, t, { h: 130, crown: false, headA: rad(-14 * (1 - lit(1))), tongue: lit(1) * (0.5 + 0.5 * Math.sin(t * 7)), fork: 1 }), { rgb: lit(1) ? '110,160,255' : '190,200,220', halo: 0.5 + 0.9 * lit(1) }); thing(c, cam, 268, 872, 1.02, k => F.scorpion(k, t, lit(2) > 0.4), { rgb: lit(2) ? '110,160,255' : '190,200,220', halo: 0.5 + 0.9 * lit(2) }); thing(c, cam, 428, 850, 1.25, k => plant(k, t, lit(3) > 0.4), { rgb: lit(3) ? '110,160,255' : '190,200,220', halo: 0.5 + 0.9 * lit(3), r: 60 });
    view(1); for (const [x, y, i] of [[136, 640, 1], [262, 740, 2], [430, 640, 3]]) { const q = ss(p[i] - 0.9, p[i], u); if (q < 1) drop(c, x, lerp(250 + 12 * i, y, q * q), 1.3); else glow(c, x, y + 40, 120, POISON, 0.7 * (1 - ss(p[i] + 0.3, p[i] + 1.4, u)) + 0.25); } ferns(c, view, t); N.motes(c, t, 35, 20, [20, 300, 500, 780], '150,180,240'); vig(c);
  }
  function shot6(c, t, u, L) { // Neelkanth
    const k = ss(NEEL - CUT[5] - 0.2, NEEL - CUT[5] + 0.6, u), cam = { x: 256, y: lerp(0, 10, ss(0, L, u)), z: lerp(1, 1.08, ss(0, L, u)) }, view = viewer(c, cam); snow(c, view, t, { warm: 1 }); view(1); rays(c, 256, 520, t, 0.4 + 0.6 * k, '#dfe9ff'); glow(c, 256, 540, 360, '200,220,245', 0.6 + 0.3 * k); M.rock(c, 256, 848, 340, 60, 5, '#767c84');
    shiva(c, cam, 246, 812, 1.66, { sit: 1, hand: [58, -122], ha: rad(-88), hand2: [-50, -10], ha2: rad(30), headA: rad(2), lid: 0.35, smile: 1, breathe: br(t), blink: blink(t, 3) }, 0.75 + 0.25 * k, { shadow: 0, halo: 1 }); for (const [who, x, f] of [['indra', 44, 0], ['agni', 468, 1]]) actor(c, cam, who, x, 896, 0.62, { ...namaste(), headA: rad(-12), smile: 1, breathe: br(t), blink: blink(t, 3, x) }, { flip: !!f });
    for (let i = 0; i < 12; i++) { const q = frac(t * 0.14 + i / 12); view(1); at(c, (i * 97) % 500 + 10, 200 + q * 660, t + i, z => shape(z, curve([[-8, 0, 1], [0, -5], [8, 0, 1], [0, 5]]), { fill: i % 2 ? '#f0e6cc' : '#7f9a5a', lw: 1.1, shade: 0 })); } vig(c);
  }
  return {
    shots: [shot1, shot2, shot3, shot4, shot5, shot6].map((draw, i) => ({ from: CUT[i], draw })),
    phrases: [[0, [0, 3, 7]], [0, [7, 10, 14]], [1, [0, 3, 6]], [1, [6, 7, 9]], [2, [0, 1, 3]], [2, [3, 5, 11]], [3, [0, 3, 5]], [3, [5, 8, 10]], [4, [0, 1, 3]], [4, [3, 4, 6]], [4, [6, 9, 12]], [5, [0, 2, 5]], [5, [5, 6, 7]], [5, [7, 9, 11]]],
  };
});
