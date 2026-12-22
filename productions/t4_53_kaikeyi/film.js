// "कैकेयी ने पहले दशरथ की जान बचाई थी": the two boons (Valmiki Ramayana, Ayodhya Kanda 9; the hand in the wheel is the popular telling, so the line says "कहते हैं").
import { W, TAU, lerp, ss, frac, rad, rng, noise, curve, poly, shape, stroke, dots, ell, at } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import * as A from '/studio/storybook2d/ashram.js';
import * as F from '/studio/storybook2d/fauna.js';
import { figure, LOOKS, asura as asuraShape0 } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor, contact, stage } from '/studio/storybook2d/filmkit.js';
import { bow } from '/studio/storybook2d/puppets.js';
import { blink, br, talk, namaste, vig, rays, petals, spark, thing, dust, woods, field, ferns, court } from '/studio/storybook2d/scene.js';

LOOKS.ramVan = { ...LOOKS.ram, crown: undefined, hair: 'jata', cloth: '#c9a25c', hem: '#7a5a34', scarf: '#a8814a', gold: false, beads: true };
const asuraShape = (c, i) => asuraShape0(c, { a1: 0.8 + 0.2 * i, a2: -0.4 }), bowOf = c => bow(c, 0, 0, 0);
const WARM = { rgb: '255,210,140' }, RED = { rgb: '255,180,110' };
/** Chariot with its riders: riders(cam, floor y) is drawn between the back and the front. */
function car(c, cam, x, y, s, spin, riders, o = {}) { thing(c, cam, x, y, s, k => F.chariot(k, 0, true, o), { r: 190 }); riders(y - 62 * s); thing(c, cam, x, y, s, k => F.chariot(k, spin, false, o), { shadow: 0 }); }

run('/productions/t4_53_kaikeyi/', ({ CUT, word, END }) => {
  const HIT = word(1, 7) - 0.15, OFF = word(2, 4) - 0.1, HAND = word(2, 9) - 0.1, GIVE = word(4, 2) - 0.1, LATER = word(4, 7) - 0.1, RAM = word(5, 6) - 0.1;

  // 1: she drives, he is slumped behind her
  function shot1(c, t, u, L) {
    const j = 4 * Math.sin(u * 13), cam = { x: 256, y: lerp(0, 8, ss(0, L, u)), z: lerp(1, 1.06, ss(0, L, u)) }, view = viewer(c, cam); field(c, view, t * 1.6);
    thing(c, cam, 492, 872, 1.2, k => F.horse(k, u * 1.7, { coat: '#d9c7a4' }), { ...RED });
    car(c, cam, 196, 866 + j, 1.4, u * 9, y => {
      actor(c, cam, 'dasharatha', 104, y + 8, 0.86, { sit: 1, lean: rad(-14), headA: rad(24 + 3 * Math.sin(t * 2)), blink: true, worry: 3, hand: [30, -20], ha: rad(150), hand2: [-50, 0], breathe: br(t) }, { shadow: 0, ...RED });
      actor(c, cam, 'kaikeyi', 226, y + 26, 1.2, { hand: [104, -84 + 5 * Math.sin(u * 9)], ha: rad(6), grip: true, hand2: [84, -70 + 5 * Math.sin(u * 9 + 1)], ha2: rad(6), grip2: true, lean: rad(7), headA: rad(-3), stern: 3, wide: 1, breathe: br(t), blink: blink(t, 2.7, 0.3), sway: -2 }, { shadow: 0, ...WARM });
    }, { flag: 10 * Math.sin(t * 7) });
    viewer(c, cam)(1); for (const d of [0, 8]) { const q = [[356, 466 + d * 2 + 5 * Math.sin(u * 9)], [430, 606 + d], [560, 676 + d]]; stroke(c, q, 5); stroke(c, q, 2.8, '#a8703c'); } dust(c, t * 2.4, 900, 'rgba(226,170,110,.2)'); vig(c);
  }
  // 2: the king is struck
  function shot2(c, t, u, L) {
    const h = HIT - CUT[1], k = ss(h - 0.1, h + 0.5, u), cam = { x: lerp(246, 264, ss(0, L, u)), y: 0, z: lerp(1.03, 1.08, ss(0, L, u)) }, view = viewer(c, cam); field(c, view, t);
    for (const [x, y, s, i] of [[470, 742, 0.72, 0], [398, 722, 0.56, 1], [520, 716, 0.5, 2]]) thing(c, cam, x - 10 * Math.sin(u + i), y, s, q => asuraShape(q, i), { flip: true, halo: 0.3, rgb: '255,120,70' });
    car(c, cam, 178, 866, 1.3, 0.3, y => actor(c, cam, 'dasharatha', 176, y + 20, 1.12, { hand: [lerp(112, 78, k), lerp(-110, -44, k)], ha: rad(lerp(-4, 60, k)), grip: k < 0.4, hand2: [lerp(20, 20, k), lerp(-112, -66, k)], ha2: rad(lerp(0, -20, k)), hold: k < 0.3 ? q => bowOf(q) : null, lean: rad(lerp(-4, 14, k)), headA: rad(lerp(-3, 22, k)), stern: 4 * (1 - k), worry: 5 * k, lid: 0.7 * k, mouth: 0.5 * k, breathe: br(t) * 1.6, blink: k > 0.9 && blink(t, 1.7) }, { shadow: 0, ...WARM }));
    if (k >= 0.3) thing(c, cam, lerp(300, 352, k), lerp(700, 862, ss(h + 0.1, h + 0.8, u)), 1.1, bowOf, { shadow: 0, rot: rad(80 * k) }); const q = (u - h + 0.45) / 0.45; view(1);
    if (q > 0 && q < 1) { const x = lerp(520, 240, q), y = lerp(500, 612, q); stroke(c, [[x + 60, y - 24], [x, y]], 4, '#ffe2a0'); glow(c, x, y, 60, '255,190,110', 0.8); } if (u > h) glow(c, 236, 620, 150, '255,170,90', 0.9 * (1 - ss(h, h + 0.5, u))); dust(c, t, 910); vig(c);
  }
  // 3: her hand at the hub
  function shot3(c, t, u, L) {
    const o = ss(OFF - CUT[2], OFF - CUT[2] + 0.35, u), h = ss(HAND - CUT[2] - 0.25, HAND - CUT[2] + 0.25, u), w = o * (1 - h), cam = { x: lerp(256, 268, h), y: lerp(0, 20, h), z: lerp(1, 1.13, ss(0, L, u)) }, view = viewer(c, cam), S = 2.1, X = 344, Y = 868, hub = [X - 8 * S, Y - 42 * S]; field(c, view, t);
    thing(c, cam, X, Y, S, q => { F.chariot(q, 0, true); F.chariot(q, u * (h ? 5 : 2), false, { wheel: [-16 * w, 5 * w + 2 * Math.sin(u * 26) * w, 0] }); }, { rot: rad(-2.4 * w), r: 170, ...RED });
    view(1); glow(c, ...hub, 150, '255,222,150', 0.75 * h); const s = 1.32, x = 128, y = 884, HIP = 84 * h + 20, ln = rad(lerp(8, 24, h)), dx = (hub[0] - 22 - x) / s, dy = (hub[1] - y) / s + 200 - HIP;
    actor(c, cam, 'kaikeyi', x, y, s, { hipY: HIP, lean: ln, hand: [lerp(80, dx * Math.cos(ln) + dy * Math.sin(ln), h), lerp(-90, dy * Math.cos(ln) - dx * Math.sin(ln), h)], ha: rad(lerp(-20, -10, h)) - ln * h, hand2: [-56, 10], headA: rad(lerp(4, -8, h)), wide: 2 * o * (1 - h), stern: 3 * h, worry: 2 * w, breathe: br(t), blink: blink(t, 2.8, 0.2), feet: { near: { x: lerp(24, 60, h), y: 0, a: 0 }, far: { x: -30, y: 0, a: 0 } } }, WARM);
    view(1); if (h) for (let i = 0; i < 9; i++) { const a = i / 9 * TAU + t * 2; spark(c, hub[0] + Math.cos(a) * 58, hub[1] + Math.sin(a) * 58, 4 * h); } dust(c, t * 2, 910); vig(c);
  }
  // 4: safe under the trees
  function shot4(c, t, u, L) {
    const cam = { x: lerp(270, 250, ss(0, L, u)), y: 0, z: 1.04 }, view = viewer(c, cam), g = ss(0.3, 1, u); woods(c, view, t, { kind: 'dusk' }); thing(c, cam, 384, 780, 1.1, q => { F.chariot(q, 0.4, true); F.chariot(q, 0.4, false); }, { flip: true });
    thing(c, cam, 70, 772, 0.72, q => F.horse(q, 0), { flip: false }); actor(c, cam, 'dasharatha', 350, 866, 1.12, { sit: 1, lean: rad(-10), headA: rad(-4), hand: [40, -4], ha: rad(150), hand2: [-50, 4], worry: 2, smile: 0.6 * g, lid: 0.4, breathe: br(t), blink: blink(t, 2.4) }, { flip: true, ...WARM });
    actor(c, cam, 'kaikeyi', 172, 872, 1.12, { sit: 1, lean: rad(8), hand: [lerp(80, 104, g), lerp(-50, -84, g)], ha: rad(-10), hand2: [84, -60], ha2: rad(-6), hold: q => A.jarBody(q), headA: rad(4), smile: 0.6, breathe: br(t), blink: blink(t, 3, 0.4) }, WARM); ferns(c, view, t); N.motes(c, t, 33, 26, [20, 300, 500, 780]); vig(c);
  }
  // 5: two boons, kept for later
  function shot5(c, t, u, L) {
    const g = ss(GIVE - CUT[4], GIVE - CUT[4] + 0.5, u), k = ss(LATER - CUT[4] - 0.5, LATER - CUT[4] + 0.3, u), cam = { x: 256, y: 10, z: lerp(1.02, 1.12, ss(0, L, u)) }, view = viewer(c, cam); woods(c, view, t, { kind: 'dusk' });
    actor(c, cam, 'dasharatha', 392, 900, 1.28, { hand: [92, -66], ha: rad(-8), hand2: [-60, -4], headA: rad(4), smile: 0.7, mouth: u < LATER - CUT[4] - 0.9 ? talk(u) * 0.5 : 0, breathe: br(t), blink: blink(t, 2.9) }, { flip: true, ...WARM }); actor(c, cam, 'kaikeyi', 124, 900, 1.26, { hand: [lerp(66, 98, k), lerp(-30, -84, k)], ha: rad(lerp(40, 0, k)), grip: k > 0.85, hand2: [-52, 0], headA: rad(3), smile: 1, mouth: k ? talk(u) * 0.6 : 0, breathe: br(t), blink: blink(t, 3.2, 0.5) }, WARM);
    view(1); for (const d of [-1, 1]) { const x = lerp(262, 248, k) + d * lerp(22, 9, k), y = lerp(548, 552, k) - 12 * Math.sin(t * 2 + d) * (1 - k); spark(c, x, y, 17 * g * (1 - 0.45 * k)); } N.motes(c, t, 35, 26, [20, 300, 500, 780]); vig(c);
  }
  // 6: years later the same two lights send Ram away
  function shot6(c, t, u, L) {
    const r = ss(RAM - CUT[5] - 0.2, RAM - CUT[5] + 2.6, u), cam = { x: lerp(248, 262, ss(0, L, u)), y: 0, z: lerp(1.1, 1, ss(0, L, u)) }, view = viewer(c, cam); court(c, view, t); view(1); A.throne(c, 128, 772, 270); glow(c, 430, 560, 240, '255,226,170', 0.6);
    actor(c, cam, 'dasharatha', 124, 768, 0.9, { sit: 1, hand: [50, -120], ha: rad(-110), hand2: [-50, -8], lean: rad(8), headA: rad(24), blink: true, worry: 5, breathe: br(t) * 1.5 }, { rgb: '255,150,110' }); for (const d of [-1, 1]) { view(1); glow(c, 128 + d * 106, 560, 80, '255,70,50', 0.9); dots(c, [[128 + d * 106, 560 + 5 * Math.sin(t * 2 + d)]], 7, '#ffb09a'); }
    actor(c, cam, 'kaikeyi', 206, 876, 0.86, { hand: [46, -40], ha: rad(150), hand2: [30, -36], ha2: rad(20), headA: rad(10), lid: 0.6, worry: 2, breathe: br(t), blink: blink(t, 3) }, { halo: 0.5, rgb: '255,140,110' });
    const a = Math.sin(u * 5) * (r < 0.98 ? 1 : 0); actor(c, cam, 'ramVan', lerp(344, 440, r), lerp(872, 850, r), lerp(1.02, 0.92, r), { hand: [60, -20 + 6 * a], hand2: [-70, -60], ha2: rad(-90), grip2: true, hold2: q => at(q, 0, 0, 0, bowOf, 0.9), headA: rad(3), smile: 0.6, lid: 0.3, breathe: br(t), blink: blink(t, 3.1), feet: { near: { x: 20 + 20 * a, y: -6 * Math.max(0, a), a: 0 }, far: { x: -20 - 20 * a, y: -6 * Math.max(0, -a), a: 0 } } }, { rgb: '255,226,170' }); N.motes(c, t, 37, 20, [20, 300, 500, 780]); vig(c);
  }
  return {
    shots: [shot1, shot2, shot3, shot4, shot5, shot6].map((draw, i) => ({ from: CUT[i], draw })),
    phrases: [[0, [0, 3, 6]], [0, [6, 8, 13]], [1, [0, 3, 5]], [1, [5, 7, 12]], [2, [0, 2, 6]], [2, [6, 9, 13]], [3, [0, 3, 8]], [4, [0, 2, 5]], [4, [5, 7, 11]], [5, [0, 2, 6]], [5, [6, 8, 11]]],
  };
});
