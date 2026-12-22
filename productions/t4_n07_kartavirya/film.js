// "रावण को किसने कैद किया था?": Kartavirya binds Ravana, Pulastya asks for him (Valmiki Ramayana, Uttara Kanda 31-33). Named Kartavirya only, so nobody thinks of the Pandava Arjuna.
import { W, TAU, lerp, ss, frac, rad, rng, noise, curve, poly, shape, stroke, dots, ell, at } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import * as A from '/studio/storybook2d/ashram.js';
import * as F from '/studio/storybook2d/fauna.js';
import { figure, LOOKS } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor, contact, stage } from '/studio/storybook2d/filmkit.js';
import { blink, br, talk, namaste, vig, rays, petals, thing, sky, woods, field, ferns, court, rope, dust } from '/studio/storybook2d/scene.js';

LOOKS.pulastya = { ...LOOKS.sage, hairCol: '#e6dfcf', cloth: '#ece2c8', scarf: '#b5572f' };
const WARM = { rgb: '255,210,140' }, RED = { rgb: '255,130,90' };
/** Fan of arms behind the shoulders, n on each side. */
const arms = (t, n, R, a0 = -1.35, a1 = 0.75) => Array.from({ length: n * 2 }, (_, i) => { const d = i % 2 ? 1 : -1, q = Math.floor(i / 2) / (n - 1), a = lerp(a0, a1, q) + 0.04 * Math.sin(t * 1.7 + i); return { s: d * 47, hand: [d * (47 + Math.cos(a) * R), -114 + Math.sin(a) * R], ha: d > 0 ? a : Math.PI - a }; });
/** Rope wound round the arms and chest of a standing or sitting figure (hip at -hip). */
const bound = (k, hip) => { for (const y of [-92, -74, -56, -38]) rope(k, [[-76, y - hip - 4], [-10, y - hip + 9], [74, y - hip - 2]], 8); };
const captive = (c, cam, x, y, s, pose, o = {}, tied = 1) => thing(c, cam, x, y, s, k => { figure(k, LOOKS.ravana, { hand: [62, -20], ha: rad(120), hand2: [-62, -20], ha2: rad(60), ...pose }); if (tied) bound(k, pose.sit ? 40 : 200); }, { ...RED, ...o });
const king = (c, cam, x, y, s, t, pose, o = {}, n = 7, R = 138) => actor(c, cam, 'kartavirya', x, y, s, { extra: arms(t, n, R), breathe: br(t), blink: blink(t, 3, 0.4), ...pose }, { ...WARM, ...o });
const river = (c, view, t, y, tone) => { view(0.7); V.groves(c, 11, -300, 800, y - 6, 22, '#4c6440'); view(1); M.waves(c, { y, amp: 9, len: 120, phase: t * 0.7, a: '#5d8a92', b: '#24465a' }); };

run('/productions/t4_n07_kartavirya/', ({ CUT, word, END }) => {
  const FLOW = word(2, 5) - 0.1, LOSE = word(3, 5) - 0.12, FREE = word(5, 5) - 0.1, FRIEND = word(5, 8) - 0.1;

  function shot1(c, t, u, L) {
    const cam = { x: 256, y: lerp(0, 14, ss(0, L, u)), z: lerp(1, 1.08, ss(0, L, u)) }, view = viewer(c, cam), j = 2.4 * Math.sin(u * 23) * ss(0.3, 0.8, u) * (1 - ss(1.5, 2, u)); court(c, view, t); view(1); A.pillar(c, 256, 210, 800, 92); king(c, cam, 416, 852, 0.84, t, { hand: [40, -60], ha: rad(150), hand2: [-30, -50], headA: rad(8), smile: 0.7 }, { flip: true }, 6, 128);
    captive(c, cam, 206 + j, 862, 1.12, { headA: rad(2 + 2 * Math.sin(t * 2)), stern: 5, wide: 1.4, mouth: 0.4 + 0.3 * Math.sin(u * 8), breathe: br(t) * 2, blink: blink(t, 2.7) }); dust(c, t, 916, 'rgba(226,170,110,.1)'); vig(c);
  }
  function shot2(c, t, u, L) { // a thousand arms and a river
    const cam = { x: lerp(270, 246, ss(0, L, u)), y: 0, z: lerp(1.08, 1, ss(0, L, u)) }, view = viewer(c, cam); sky(c, view, 'day', t, 700); view(0.4); N.hills(c, 610, '#6d8478', '#8a9a72', 12, 34); river(c, view, t, 640); view(1); glow(c, 256, 480, 340, '255,230,160', 0.6); const k = ss(0, 1, u);
    king(c, cam, 256, 930, 1.32, t, { hand: [lerp(60, 128, k), -70], ha: rad(-10), hand2: [lerp(-60, -128, k), -70], ha2: rad(190), headA: rad(-3), smile: 1 }, { shadow: 0 }, 12, 150); view(1); M.waves(c, { y: 800, amp: 13, len: 104, phase: t * 0.9, a: '#4f8290', b: '#1d3a4c', seed: 4 }); petals(c, t, 8, ['#e6eef0', '#bcd8dc']); vig(c);
  }
  function shot3(c, t, u, L) { // upstream, Ravana at worship
    const f = FLOW - CUT[2], k = ss(f - 0.6, f + 1.4, u), cam = { x: lerp(248, 264, ss(0, L, u)), y: 0, z: 1.03 }, view = viewer(c, cam); sky(c, view, 'dusk', t, 700); view(0.4); N.hills(c, 620, '#5d5868', '#84705f', 14, 30); view(1); V.ground(c, 700, '#a8926a', '#3d3528');
    thing(c, cam, 394, 800, 0.9, z => { shape(z, curve([[-62, 0, 1], [-54, -18], [54, -18], [62, 0, 1]]), { fill: '#6f6a68', lw: 2.6, edge: 7 }); shape(z, curve([[-28, -17, 1], [-30, -66], [0, -98], [30, -66], [28, -17, 1]]), { fill: '#4e4d55', lw: 2.7, edge: 12 }); for (const y of [-70, -63, -56]) stroke(z, [[-20, y], [0, y + 4], [20, y]], 3, '#ece8dc'); }, WARM);
    const w = ss(f - 0.1, f + 0.8, u); captive(c, cam, 170, 822, 1.02, { sit: 1, ...(w < 0.5 ? namaste() : { hand: [96, -60], ha: rad(-20), hand2: [-70, -60], ha2: rad(200) }), blink: w < 0.3, wide: 3 * w, stern: 5 * w, mouth: 0.7 * w, headA: rad(lerp(8, 2, w)), breathe: br(t) }, {}, 0);
    const y = lerp(884, 806, k); view(1); M.waves(c, { y, amp: 10, len: 96, phase: t, a: '#5d8a92', b: '#1f3d50', seed: 2 }); for (let i = 0; i < 11; i++) { const q = i / 11, x = lerp(300 + (i * 31) % 170, -80 + i * 22, ss(f + 0.1 + q * 0.4, L + 0.6, u)), Y = lerp(806 + (i % 3) * 7, y + 6 + (i % 4) * 10, ss(f - 0.3, f + 0.3, u)); at(c, x, Y + 3 * Math.sin(t * 3 + i), i + t * 0.4 * k, z => { for (let j = 0; j < 5; j++) at(z, 0, 0, j / 5 * TAU, e => shape(e, curve([[0, 0, 1], [6, -6], [13, 0], [6, 6]]), { fill: i % 2 ? '#e8a23a' : '#d9607a', lw: 1.4, edge: 2 })); dots(z, [[0, 0]], 3.4, '#f8e2a0'); }); } vig(c);
  }
  function shot4(c, t, u, L) { // he comes to fight, and loses
    const h = LOSE - CUT[3], k = ss(0, 0.6, u), d = ss(h - 0.1, h + 0.5, u), cam = { x: 256, y: 0, z: lerp(1.02, 1.08, ss(0, L, u)) }, view = viewer(c, cam); field(c, view, t * 1.5); king(c, cam, lerp(420, 380, k), 858, 1.06, t, { hand: [lerp(110, 122, d), lerp(-140, -76, d)], ha: rad(lerp(-60, 6, d)), grip: true, hand2: [-70, -90], ha2: rad(-120), grip2: true, lean: rad(8), headA: rad(4), stern: 3, smile: d }, { flip: true }, 7, 142);
    captive(c, cam, lerp(60, 130, k) - 14 * d, 862, 1.06, { hipY: 104 * d, lean: rad(lerp(12, 20, d)), hand: [lerp(112, 70, d), lerp(-120, 34, d)], ha: rad(lerp(-30, 60, d)), grip: true, hand2: [-90, lerp(-80, 30, d)], ha2: rad(lerp(-140, 90, d)), grip2: true, headA: rad(lerp(-4, 22, d)), stern: 5 * (1 - d), worry: 4 * d, mouth: 0.8 * (1 - d) + 0.3, wide: 2 * (1 - d), breathe: br(t) * 2, feet: { near: { x: lerp(40, 62, d), y: 0, a: 0 }, far: { x: -30, y: 0, a: 0 } } }, {}, 0);
    const q = u - h + 0.1; view(1); if (q > 0 && q < 0.6) glow(c, 256, 640, 220, '255,226,160', 1 - q / 0.6); else if (u < h) glow(c, 256, 600, 90 + 30 * Math.sin(u * 16), '255,200,120', 0.6 * k); dust(c, t * 2, 916, 'rgba(226,170,110,.22)'); vig(c);
  }
  function shot5(c, t, u, L) { // through the city
    const cam = { x: lerp(246, 266, ss(0, L, u)), y: 0, z: 1.04 }, view = viewer(c, cam), a = Math.sin(u * 6), x = lerp(270, 210, ss(0, L, u)); sky(c, view, 'day', t, 700); view(0.6); V.farTemple(c, 110, 660, 1.3, '#a8845a'); V.farTemple(c, 420, 664, 1.1, '#a8845a'); view(0.85); V.house(c, 70, 716, 210, 116); V.house(c, 452, 716, 210, 116); view(1); V.ground(c, 712, '#b08f5a', '#41301f');
    for (const [who, X, f] of [['villager', 40, 0], ['brahmin', 474, 1]]) actor(c, cam, who, X, 790, 0.68, { hand: [70, -110], ha: rad(-20), headA: rad(3), smile: 1, wide: 1.4, breathe: br(t + X), blink: blink(t, 3, X) }, { flip: !!f, ...WARM });
    king(c, cam, x + 178, 866, 0.92, t, { hand: [60, -56], ha: rad(10), grip: true, headA: rad(2), smile: 0.8, feet: { near: { x: 22 - 18 * a, y: -6 * Math.max(0, -a), a: 0 }, far: { x: -20 + 18 * a, y: -6 * Math.max(0, a), a: 0 } } }, { flip: true }, 6, 120); view(1); rope(c, [[x + 122, 632], [x + 80, 676], [x + 30, 650]], 6);
    captive(c, cam, x - 50, 872, 1.02, { lean: rad(7), headA: rad(17), lid: 0.6, worry: 3, breathe: br(t), blink: blink(t, 2.8), feet: { near: { x: 22 + 18 * a, y: -6 * Math.max(0, a), a: 0 }, far: { x: -20 - 18 * a, y: -6 * Math.max(0, -a), a: 0 } } }, { flip: true }); vig(c);
  }
  function shot6(c, t, u, L) { // a grandfather's request
    const f = FREE - CUT[5], k = ss(f, f + 0.6, u), cam = { x: 256, y: 0, z: lerp(1, 1.05, ss(0, L, u)) }, view = viewer(c, cam); court(c, view, t); view(1); glow(c, 256, 560, 320, '255,220,150', 0.4); king(c, cam, 420, 858, 0.92, t, { hand: [lerp(50, 96, k), lerp(-60, -70, k)], ha: rad(lerp(150, 6, k)), headA: rad(5), smile: 0.4 + 0.6 * k }, { flip: true }, 6, 120);
    captive(c, cam, 276, 836, 0.82, { headA: rad(lerp(20, 4, k)), lid: 0.5 * (1 - k), worry: 3 * (1 - k), smile: k, breathe: br(t), blink: blink(t, 2.8) }, { halo: 0.6 }, k < 0.1); if (k >= 0.1) { view(1); const y = lerp(610, 846, k * k); for (const d of [0, 9, 18]) rope(c, [[212, y - d], [276, y + 12 - d], [340, y - d]], 7); }
    actor(c, cam, 'pulastya', 96, 872, 1.02, { ...namaste(), lean: rad(6), headA: rad(-2), worry: 2 * (1 - k), smile: k, mouth: u < f - 0.3 ? talk(u) * 0.7 : 0, breathe: br(t), blink: blink(t, 3.1) }, WARM); vig(c);
  }
  function shot7(c, t, u, L) { // friends
    const k = ss(0.1, 0.7, u), cam = { x: 256, y: 0, z: lerp(1.1, 1, ss(0, L, u)) }, view = viewer(c, cam); court(c, view, t); view(1); rays(c, 256, 560, t, 0.7); glow(c, 256, 580, 340, '255,220,140', 0.7);
    king(c, cam, 398, 862, 1.04, t, { hand: [lerp(80, 128, k), lerp(-40, -78, k)], ha: rad(0), grip: k > 0.8, headA: rad(3), smile: 1 }, { flip: true }, 7, 136); captive(c, cam, 118, 862, 1.04, { hand: [lerp(80, 128, k), lerp(-40, -78, k)], ha: rad(0), grip: k > 0.8, hand2: [-60, 0], headA: rad(2), smile: 1, breathe: br(t), blink: blink(t, 2.8) }, WARM, 0); actor(c, cam, 'pulastya', 256, 800, 0.62, { hand: [66, -140], ha: rad(-80), headA: rad(-2), smile: 1, breathe: br(t), blink: blink(t, 3) }, { halo: 0.5, ...WARM }); petals(c, t, 22); vig(c);
  }
  return {
    shots: [{ from: 0, draw: shot1 }, { from: CUT[1], draw: shot2 }, { from: CUT[2], draw: shot3 }, { from: CUT[3], draw: shot4 }, { from: CUT[4], draw: shot5 }, { from: CUT[5], draw: shot6 }, { from: FRIEND, draw: shot7 }],
    phrases: [[0, [0, 3, 6]], [0, [6, 8, 12]], [1, [0, 3, 4]], [1, [4, 6, 9]], [2, [0, 3, 5]], [2, [5, 8, 13]], [3, [0, 2, 4]], [3, [4, 5, 7]], [4, [0, 2, 4]], [4, [4, 7, 10]], [5, [0, 3, 5]], [5, [5, 6, 8]], [5, [8, 10, 13]]],
  };
});
