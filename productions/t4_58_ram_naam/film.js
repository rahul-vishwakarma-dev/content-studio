// "जब हनुमान श्री राम के सामने खड़े हो गए": a folk telling about the name of Ram, so the line says "कहते हैं". Hanuman never lifts a weapon: folded hands throughout.
import { W, TAU, lerp, ss, frac, rad, rng, noise, curve, poly, shape, stroke, dots, ell, at } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import * as A from '/studio/storybook2d/ashram.js';
import * as F from '/studio/storybook2d/fauna.js';
import { figure, LOOKS } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor, contact, stage } from '/studio/storybook2d/filmkit.js';
import { bow } from '/studio/storybook2d/puppets.js';
import { mace } from '/studio/storybook2d/cast.js';
import { blink, br, talk, namaste, vig, rays, petals, spark, thing, sky, woods, ferns, court, dust } from '/studio/storybook2d/scene.js';

const GOLD = { rgb: '255,222,140' }, COOL = { rgb: '200,222,240' };
const plain = (c, view, t, kind = 'dusk') => { sky(c, view, kind, t, 760); view(0.3); N.hills(c, 610, '#6a5a68', '#8f705f', 12, 34); view(0.5); for (const [x, s] of [[70, 1.1], [446, 1.2]]) V.farTemple(c, x, 668, s, '#5d4a50'); V.groves(c, 9, -300, 800, 684, 16, '#4d5a40'); view(1); V.ground(c, 696, '#94764a', '#33261a'); };
/** Ram with his bow; draw 0..1, arrow of light. */
const ram = (c, cam, x, y, s, t, k, pose = {}, o = {}) => actor(c, cam, 'ram', x, y, s, { hand: [lerp(80, 128, k), lerp(-40, -112, k)], ha: rad(lerp(-60, 0, k)), grip: true, hold: q => at(q, 2, 0, rad(4), z => { bow(z, 0, 0, Math.PI); if (k > 0.5) { stroke(z, [[-7, -94], [-46 * k, 0], [-7, 94]], 1.6, '#efe3c6'); glow(z, 30, 0, 60, '255,226,140', 0.7); stroke(z, [[-46, 0], [44, 0]], 4.4, '#ffe9ac'); shape(z, poly([[40, -9], [62, 0], [40, 9]]), { fill: '#ffe9ac', lw: 1.6, shade: 0 }); } }), hand2: [lerp(-60, 58, k), lerp(0, -112, k)], ha2: rad(lerp(80, 0, k)), grip2: k > 0.5, breathe: br(t), blink: blink(t, 3.1, 0.6), ...pose }, { ...COOL, ...o });
const hanu = (c, cam, x, y, s, t, pose = {}, o = {}) => actor(c, cam, 'hanuman', x, y, s, { ...namaste(), tail: Math.sin(t * 2), breathe: br(t), blink: blink(t, 3.2, 0.2), ...pose }, { ...GOLD, ...o });
const rings = (c, x, y, t, k) => { for (let i = 0; i < 4; i++) { const q = frac(t * 0.42 + i / 4), r = 60 + 250 * q; c.save(); c.globalAlpha = k * Math.sin(q * Math.PI) * 0.8; c.strokeStyle = '#ffe2a0'; c.lineWidth = 5 * (1 - q) + 1.4; c.stroke(ell(x, y, r)); c.restore(); } glow(c, x, y, 330, '255,220,140', 0.6 * k); };

run('/productions/t4_58_ram_naam/', ({ CUT, word, END }) => {
  const VOW = word(1, 9) - 0.15, TRUTH = word(2, 7) - 0.1, JAP = word(3, 6) - 0.1, STOP = word(4, 3) - 0.1, NAME = word(5, 6) - 0.1;

  function shot1(c, t, u, L) {
    const k = ss(0.1, 0.9, u), cam = { x: 256, y: lerp(0, 12, ss(0, L, u)), z: lerp(1, 1.07, ss(0, L, u)) }, view = viewer(c, cam); plain(c, view, t); view(1); glow(c, 220, 560, 280, '255,220,150', 0.5);
    actor(c, cam, 'king', 66, 846, 0.8, { hand: [44, -120], ha: rad(-90), hand2: [38, -112], ha2: rad(-90), lean: rad(8), hipY: 36, headA: rad(6), wide: 2.4, worry: 5, breathe: br(t) * 2, blink: blink(t, 2.3) }, { halo: 0.5 }); hanu(c, cam, 210, 868, 1.24, t, { headA: rad(-2), worry: 2, wide: 1 }); ram(c, cam, 432, 860, 1.02, t, k, { stern: 1.5, worry: 1.5, headA: rad(2) }, { flip: true }); dust(c, t, 916, 'rgba(226,190,140,.1)'); vig(c);
  }
  function shot2(c, t, u, L) { // an insult, and a promise
    const v = VOW - CUT[1], k = ss(v - 0.3, v + 0.4, u), cam = { x: lerp(238, 274, ss(v - 0.8, v + 0.4, u)), y: 0, z: 1.05 }, view = viewer(c, cam); court(c, view, t); view(1); glow(c, 400, 540, 240, '210,226,240', 0.5 * k);
    actor(c, cam, 'king', 62, 860, 0.86, { hand: [40, -30], ha: rad(150), headA: rad(lerp(-6, 14, k)), worry: 4 * k, breathe: br(t), blink: blink(t, 2.9) }, { halo: 0.5 }); actor(c, cam, 'sage', 226, 868, 1.02, { hand: [lerp(108, 70, k), lerp(-108, -100, k)], ha: rad(lerp(-6, -60, k)), hand2: [-60, -60], ha2: rad(-90), headA: rad(lerp(0, -4, k)), stern: 5, mouth: talk(u) * (1 - k), breathe: br(t) * 1.4, blink: blink(t, 3) }, { flip: k < 0.5, rgb: '255,150,100' });
    actor(c, cam, 'ram', 412, 868, 1.12, { hand: [lerp(50, 84, k), lerp(-10, -120, k)], ha: rad(lerp(60, -80, k)), hand2: [-64, -56], ha2: rad(-90), grip2: true, hold2: q => bow(q, 0, 0, 0), headA: rad(3), stern: 2, mouth: k ? talk(u) * 0.6 : 0, breathe: br(t), blink: blink(t, 3.2) }, { flip: true, ...COOL }); vig(c);
  }
  function shot3(c, t, u, L) { // protection first, the truth after
    const v = TRUTH - CUT[2], k = ss(v, v + 0.6, u), cam = { x: 256, y: lerp(0, -20, k), z: lerp(1.02, 1.14, ss(v - 0.4, L, u)) }, view = viewer(c, cam); woods(c, view, t, { kind: 'dusk' });
    actor(c, cam, 'king', 122, 872, 1.0, { sit: 1, ...namaste(), lean: rad(lerp(16, 6, k)), headA: rad(lerp(-6, 10, k)), worry: 5, lid: 0.7 * k, mouth: talk(u) * (1 - k), breathe: br(t), blink: blink(t, 2.6) }, GOLD); hanu(c, cam, 346, 868, 1.22, t, { hand: [lerp(104, 70, k), lerp(-40, -96, k)], ha: rad(lerp(30, -80, k)), hand2: [-60, 0], ha2: undefined, headA: rad(lerp(14, 4, k)), smile: 0.8 * (1 - k), wide: 3 * k, worry: 4 * k }, { flip: true }); ferns(c, view, t); vig(c);
  }
  function shot4(c, t, u, L) { // no mace, only the name
    const v = JAP - CUT[3], k = ss(v - 0.4, v + 0.6, u), cam = { x: 256, y: 0, z: lerp(1.02, 1.09, ss(0, L, u)) }, view = viewer(c, cam); plain(c, view, t); view(1); rings(c, 256, 590, t, k); actor(c, cam, 'king', 74, 858, 0.74, { sit: 1, ...namaste(), headA: rad(-4), worry: 4, breathe: br(t), blink: blink(t, 2.6) }, { halo: 0.5 });
    thing(c, cam, 412, 866, 1.25, q => at(q, 0, -14, rad(-82), z => mace(z, 0, 1.0)), { ...GOLD, r: 80 }); hanu(c, cam, 250, 866, 1.26, t, { headA: rad(lerp(3, -3, k)), blink: k > 0.4, smile: k, mouth: k * talk(u * 0.6) * 0.5 }); view(1); for (let i = 0; i < 14; i++) { const q = frac(t * 0.3 + i / 14), a = i * 2.4; spark(c, 256 + Math.cos(a) * (70 + 190 * q), 590 + Math.sin(a) * (70 + 190 * q), 5 * k * (1 - q)); } vig(c);
  }
  function shot5(c, t, u, L) { // the arrows stop in the air
    const v = STOP - CUT[4], cam = { x: lerp(268, 250, ss(0, L, u)), y: 0, z: lerp(1.08, 1, ss(0, L, u)) }, view = viewer(c, cam); plain(c, view, t); view(1); rings(c, 150, 600, t, 1); hanu(c, cam, 146, 866, 1.12, t, { blink: true, smile: 0.7, mouth: talk(u * 0.6) * 0.4, headA: rad(-3) }); ram(c, cam, 446, 860, 0.9, t, u < v + 0.6 ? 1 : lerp(1, 0.4, ss(v + 0.6, v + 1.4, u)), { wide: 1.6 * ss(v, v + 0.5, u), smile: 0.6 * ss(v + 0.6, v + 1.2, u) }, { flip: true });
    for (let i = 0; i < 5; i++) { const s = i * 0.13, p = 1 - Math.pow(1 - ss(-0.1 + s, v + 0.25 + s * 0.5, u), 2), fall = ss(v + 1.0 + s, v + 2.0 + s, u), x = lerp(400, 262 + (i % 2) * 22, p), y = lerp(560, 486 + i * 48, p) + (850 - 486 - i * 48) * fall; view(1); c.save(); c.globalAlpha = 1 - 0.4 * fall; at(c, x, y, Math.PI + 0.08 * Math.sin(t * 2 + i) + 0.8 * fall, z => { glow(z, 0, 0, 56, '255,226,140', 0.8); stroke(z, [[-52, 0], [30, 0]], 7); stroke(z, [[-52, 0], [30, 0]], 4.4, '#ffe9ac'); shape(z, poly([[28, -9], [50, 0], [28, 9]]), { fill: '#ffe9ac', lw: 2, shade: 0 }); for (const d of [-1, 1]) stroke(z, [[-40, 0], [-56, d * 9]], 3.6, '#d9863a'); }); c.restore(); } if (u > v + 1) petals(c, t, 14); vig(c);
  }
  function shot6(c, t, u, L) { // the sage forgives
    const k = ss(0.4, 1.1, u), cam = { x: 256, y: 0, z: lerp(1.02, 1.07, ss(0, L, u)) }, view = viewer(c, cam); plain(c, view, t, 'dawn'); view(1); glow(c, 250, 620, 280, '255,220,150', 0.5); actor(c, cam, 'sage', 348, 866, 1.14, { hand: [lerp(60, 106, k), lerp(-120, -62, k)], ha: rad(lerp(-80, 24, k)), hand2: [-60, -10], headA: rad(8), smile: 1, mouth: talk(u) * 0.5, breathe: br(t), blink: blink(t, 3) }, { flip: true, ...GOLD });
    actor(c, cam, 'king', 158, 872, 1.02, { sit: 1, ...namaste(), lean: rad(12), headA: rad(4), lid: 0.5, smile: k, breathe: br(t), blink: blink(t, 2.6) }, GOLD); vig(c);
  }
  function shot7(c, t, u, L) { // greater than Ram, the name of Ram
    const k = ss(0.1, 0.9, u), cam = { x: 256, y: 0, z: lerp(1.12, 1, ss(0, L, u)) }, view = viewer(c, cam); plain(c, view, t, 'dawn'); view(1); rays(c, 256, 540, t, 1); glow(c, 256, 560, 380, '255,226,150', 0.8);
    actor(c, cam, 'ram', 348, 862, 1.2, { hand: [lerp(80, 122, k), lerp(-70, -112, k)], ha: rad(lerp(-20, -16, k)), hand2: [-64, -56], ha2: rad(-90), grip2: true, hold2: q => bow(q, 0, 0, 0), headA: rad(5), smile: 1, breathe: br(t), blink: blink(t, 3.2) }, { flip: true, ...COOL }); hanu(c, cam, 164, 868, 1.12, t, { headA: rad(-6), lid: 0.5, smile: 1, lean: rad(5) }); petals(c, t, 26); N.motes(c, t, 39, 26, [20, 300, 500, 780]); vig(c);
  }
  return {
    shots: [{ from: 0, draw: shot1 }, { from: CUT[1], draw: shot2 }, { from: CUT[2], draw: shot3 }, { from: CUT[3], draw: shot4 }, { from: CUT[4], draw: shot5 }, { from: CUT[5], draw: shot6 }, { from: NAME, draw: shot7 }],
    phrases: [[0, [0, 2, 6]], [0, [6, 8, 11]], [1, [0, 2, 5]], [1, [5, 7, 9]], [1, [9, 11, 15]], [2, [0, 2, 7]], [2, [7, 11, 13]], [3, [0, 3, 6]], [3, [6, 7, 10]], [4, [0, 3, 9]], [5, [0, 2, 6]], [5, [6, 8, 10]], [5, [10, 13, 16]]],
  };
});
