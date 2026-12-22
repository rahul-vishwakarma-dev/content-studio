// "स्वर्ग का राजा अजगर कैसे बना?": Nahusha (Devi Bhagavata Purana 6.9 for the word "sarpa" and the release; Mahabharata, Udyoga 17 and Vana 178 to 181).
// His kick at the sage and his pursuit of Shachi are left out on purpose.
import { W, TAU, lerp, ss, frac, rad, rng, curve, poly, shape, stroke, dots, along, ell, at } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as A from '/studio/storybook2d/ashram.js';
import { python, pythonBody, pythonHead } from '/studio/storybook2d/beasts.js';
import { figure, LOOKS } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor, contact, stage } from '/studio/storybook2d/filmkit.js';

const blink = (t, p = 3.1, o = 0) => frac(t / p + o) > 0.965, br = t => Math.sin(t * 2.1) * 1.2, GOLD = '#d9b13f';
const vig = (c, k = 1) => { screen(c); const g = c.createLinearGradient(0, 780, 0, 910); g.addColorStop(0, 'rgba(8,10,12,0)'); g.addColorStop(1, `rgba(8,10,12,${0.75 * k})`); c.fillStyle = g; c.fillRect(0, 770, W, 150); };
const heaven = c => { screen(c); N.sky(c, [[0, '#1b2036'], [0.3, '#3d3f5e'], [0.58, '#84687a'], [0.8, '#cf9a72'], [1, '#e6bb7c']], -200, W + 400, 800); };
const namaste = (o = {}) => ({ hand: [66, -108], ha: rad(-78), hand2: [60, -106], ha2: rad(-80), ...o });
const bank = (c, view, t, y, seed = 0) => { view(1); for (const [x, d, s] of [[-10, 14, 1.6], [120, 0, 1.7], [262, 10, 1.8], [400, 0, 1.7], [520, 14, 1.6]]) N.cloud(c, x, y + d, s, t + seed); };
/** An animal placed like an actor. */
const beast = (c, cam, x, y, s, fn, { flip = false, shadow = 0.6, ...light } = {}) => { viewer(c, cam)(1); if (shadow) contact(c, x, y + 4, 215 * s, shadow); stage.draw(c, k => { viewer(k, cam)(1); k.translate(x, y); k.scale(flip ? -s : s, s); }, fn, { halo: 0.8, ...light }); };
const flick = (t, p = 1.5, o = 0) => { const q = frac(t / p + o); return q < 0.3 ? Math.sin(q / 0.3 * Math.PI) * (0.8 + 0.2 * Math.sin(t * 40)) : 0; };
const spark = (c, x, y, r) => { if (r > 0.4) { glow(c, x, y, r * 3.4, '255,224,150', 0.8); dots(c, [[x, y]], r * 0.34, '#fff2c8'); } };
const forest = (c, view, t) => {
  screen(c); N.sky(c, [[0, '#161f27'], [0.35, '#33473f'], [0.7, '#87855c'], [1, '#c2a062']]); view(0.2); glow(c, 256, 430, 380, '240,204,130', 0.45); view(0.35); A.trunks(c, 3, 640, [[20, 34, 10], [110, 26, -6], [206, 28, 8], [320, 28, -8], [430, 36, 6]], '#4a5a50'); V.haze(c, 440, 660, '214,190,130', 0.32);
  view(0.6); A.trunks(c, 5, 668, [[-20, 62, 14], [496, 70, -12]], '#3d4238'); V.groves(c, 17, -300, 800, 660, 24, '#34422f'); view(1); V.ground(c, 676, '#6a6040', '#26241a'); for (const [x, y, s] of [[18, 706, 34], [250, 698, 26], [480, 710, 38]]) N.grass(c, x, y, s, '#2e3b27', t, x);
};
const ferns = (c, view, t) => { view(1.12); for (const [x, a, b, k] of [[-6, -1.15, 0.9, 1], [20, -0.75, 0.7, 2], [518, -1.98, -0.9, 3], [494, -2.4, -0.7, 4]]) N.frond(c, x, 930, 190, a, b, '#1b2619', t, k, 6); for (const [x, y, s] of [[110, 920, 56], [400, 922, 60]]) N.grass(c, x, y, s, '#1f2a1c', t, x); };

run('/productions/t4_n10_nahusha/', ({ CUT, word, END }) => {
  const HEAVEN = word(0, 4) - 0.1, CROWNED = word(1, 4) - 0.12, SARP = word(3, 2) - 0.1, GO = word(3, 5) - 0.1, JA = word(4, 3) - 0.1, FALL = word(4, 5) - 0.1, TURN = word(4, 7), ANSWER = word(5, 3) - 0.15, FREE = word(5, 7) - 0.15;

  // 1: the python, and the crown it still remembers
  function shot1(c, t, u, L) {
    const cam = { x: lerp(250, 262, ss(0, L, u)), y: lerp(0, 22, ss(0, L, u)), z: lerp(1.0, 1.07, ss(0, L, u)) }, view = viewer(c, cam), k = ss(HEAVEN, HEAVEN + 0.5, u); forest(c, view, t);
    view(1); glow(c, 320, 330, 260, '255,214,130', 0.25 + 0.5 * k);
    beast(c, cam, 184, 852, 1.44, q => python(q, t, { rise: 44 + 8 * Math.sin(t * 1.3), head: { x: 84 + 7 * Math.sin(t * 1.1), a: rad(4 + 5 * Math.sin(t * 1.3 + 1) - 7 * k), s: 1.35, tongue: flick(t, 1.35, 0.72), crown: lerp(0.3, 1, k), gaze: 0.2, blink: blink(t, 2.6, 0.62) } }), { rgb: '255,214,140' });
    view(1); if (k) for (let i = 0; i < 10; i++) { const q = frac(t * 0.35 + i / 10), a = i * 2.4; spark(c, 316 + Math.cos(a) * (46 + 50 * q), 372 + Math.sin(a) * 40 - 60 * q, 5.5 * Math.sin(q * Math.PI) * k); }
    ferns(c, view, t); N.motes(c, t, 31, 24, [20, 260, 500, 760]); vig(c);
  }

  // 2a: Indra hides, the throne of heaven is empty
  function shot2a(c, t, u, L) {
    const cam = { x: lerp(246, 264, ss(0, L, u)), y: 0, z: 1.03 }, view = viewer(c, cam), dn = ss(0.35, 0.8, u); heaven(c); view(0.12); N.stars(c, t, 14, 50, 420); view(0.3); V.farTemple(c, 80, 560, 1.1, '#8a6474'); V.farTemple(c, 440, 560, 0.9, '#8a6474'); for (const [x, y, s] of [[60, 340, 0.8], [450, 330, 0.7]]) N.cloud(c, x, y, s, t);
    view(1); glow(c, 176, 560, 300, '255,214,150', 0.5); A.throne(c, 176, 716, 220); bank(c, view, t, 772);
    actor(c, cam, 'indra', 396, 836 + 74 * dn, 0.8, { hand: [54, -84], ha: rad(-60), hand2: [40, -80], ha2: rad(-60), headA: rad(lerp(-4, 8, dn)), lean: rad(9 * dn), wide: 2.4, worry: 3.5, gaze: -1 + 3 * ss(0.9, 1.1, u) * (0.5 + 0.5 * Math.sin(u * 7)), breathe: br(t) * 1.6, blink: blink(t, 2.4) }, { flip: true, shadow: 0, rgb: '255,212,150' });
    view(1.04); N.cloud(c, 330, 872, 1.5, t); N.cloud(c, 452, 860, 1.6, t); N.cloud(c, 60, 906, 1.5, t); N.motes(c, t, 33, 20, [20, 260, 500, 760]); vig(c, 0.7);
  }
  // 2b: the gods seat a king of men on it
  function shot2b(c, t, u, L) {
    const cam = { x: 256, y: lerp(-14, 6, ss(0, L, u)), z: lerp(1, 1.05, ss(0, L, u)) }, view = viewer(c, cam), k = ss(0.6, 1.3, u); heaven(c); view(0.12); N.stars(c, t, 14, 50, 420); view(0.3); V.farTemple(c, 60, 560, 1.2, '#8a6474'); V.farTemple(c, 456, 560, 1.2, '#8a6474');
    view(1); glow(c, 256, 520, 360, '255,222,150', 0.6); A.throne(c, 256, 690, 262); actor(c, cam, 'nahusha', 256, 690, 0.94, { sit: 1, hand: [lerp(66, 84, k), lerp(6, -96, k)], ha: rad(lerp(20, -70, k)), hand2: [-64, 8], ha2: rad(160), headA: rad(-3 - 4 * k), brow: 2 * k, smile: 0.6 + 0.4 * k, breathe: br(t), blink: blink(t, 2.9, 0.1) }, { shadow: 0, rgb: '255,222,150' });
    bank(c, view, t, 782); actor(c, cam, 'agni', 84, 900, 0.7, namaste({ headA: rad(6), lean: rad(8), lid: 0.4, breathe: br(t), blink: blink(t, 2.8) }), { shadow: 0 }); actor(c, cam, 'varuna', 430, 900, 0.7, namaste({ headA: rad(6), lean: rad(8), lid: 0.4, breathe: br(t + 1), blink: blink(t, 3.2, 0.4) }), { flip: true, shadow: 0 });
    view(1.08); const r = rng(9); for (let i = 0; i < 30; i++) { const q = frac(r() + t * 0.2), x = r() * W + 16 * Math.sin(t + i); at(c, x, lerp(200, 880, q), t * 1.6 + i, z => shape(z, curve([[-6, 0, 1], [0, -4], [6, 0, 1], [0, 4]]), { fill: ['#d99a30', '#c4632a', '#d98c92'][i % 3], lw: 1, shade: 0 })); }
    for (const x of [40, 256, 470]) N.cloud(c, x, 926, 1.5, t); vig(c, 0.7);
  }

  /** Open litter: pole height at y = 0. back = seat and canopy behind the rider, else the rail in front. */
  function litter(c, x, y, t, back) { at(c, x, y, 0.012 * Math.sin(t * 5), k => {
    if (back) { for (const q of [-88, 88]) { stroke(k, [[q, 0], [q, -236]], 7.5); stroke(k, [[q, 0], [q, -236]], 4.6, GOLD); } shape(k, curve([[-62, -8, 1], [-70, -96], [-40, -134], [0, -146, 1], [40, -134], [70, -96], [62, -8, 1]]), { fill: '#8e2f27', lw: 2.5, edge: 14 }); shape(k, curve([[-116, -230, 1], [-84, -262], [0, -286, 1], [84, -262], [116, -230, 1]]), { fill: '#a8442f', lw: 2.6, edge: 13 }); shape(k, ell(0, -290, 7, 9), { fill: GOLD, lw: 2, edge: 4 }); for (let i = 0; i < 9; i++) { const q = -104 + i * 26; shape(k, curve([[q - 12, -232, 1], [q + 12, -232, 1], [q, -212 + 2 * Math.sin(t * 4 + i), 1]]), { fill: i % 2 ? '#e0b85a' : '#c4632a', lw: 1.6, edge: 4 }); } const h = [[-116, -232], [116, -232]]; stroke(k, h, 7); stroke(k, h, 4.4, GOLD); }
    else { shape(k, poly([[-108, -14], [108, -14], [102, 22], [-102, 22]]), { fill: '#a67a2c', lw: 2.7, edge: 9 }); dots(k, along([[-98, 4], [98, 4]], 15), 2.4, '#f0dca0'); for (let i = 0; i < 7; i++) { const q = -90 + i * 30; stroke(k, [[q, 22], [q + 2 * Math.sin(t * 5 + i), 40]], 3.4, '#b8392d'); } }
  }); }
  const pole = (c, y) => { const p = [[-60, y], [580, y]]; stroke(c, p, 11); stroke(c, p, 7.4, '#8a5a34'); };
  /** Sages carry the litter; go = 0 when the front sage has stopped. */
  function procession(c, cam, t, { king = {}, front = {}, turn = false, go = 1 } = {}) {
    const view = viewer(c, cam), P = 592 + 3 * Math.sin(t * 10) * go; view(1);
    const carry = (o, ph, look, x, y, s, ex) => { const a = Math.sin(t * 5 + ph) * go; actor(c, cam, look, x, y - 6 * Math.abs(a), s, { hand: [34, -140], ha: rad(-60), hand2: [-54 - 8 * a, 4], lean: rad(9), headA: rad(12), worry: 3, lid: 0.35, sway: -a, feet: { near: { x: 24 + 18 * a, y: -8 * Math.max(0, a), a: 0 }, far: { x: -22 - 18 * a, y: -8 * Math.max(0, -a), a: 0 } }, breathe: br(t + ph), blink: blink(t, 2.8, ph / 7), ...o }, { shadow: 0, ...ex }); };
    view(1); pole(c, P - 14); carry({}, 1.6, 'dadhichi', 122, 794, 0.62); carry({}, 3, 'sage', 478, 790, 0.62); view(1); litter(c, 256, P, t, true); actor(c, cam, 'nahusha', 256, P - 12, 0.62, { sit: 1, hand2: [-62, 6], ha2: rad(150), breathe: br(t), blink: blink(t, 2.7, 0.3), smile: 0.8, ...king }, { shadow: 0, rgb: '255,222,150' }); view(1); litter(c, 256, P, t, false); pole(c, P + 6);
    carry({}, 0, 'sage', 62, 812, 0.66); carry(front, 4.4, 'agastya', 404, 812, 0.66, turn ? { flip: true, rgb: '255,206,136' } : {});
  }
  const road = (c, view, t, v) => { heaven(c); view(0.12); N.stars(c, t, 14, 60, 420); view(0.3); for (const [x, s] of [[70, 1.2], [300, 0.9], [540, 1.3]]) V.farTemple(c, ((x - v * 0.25) % 640 + 640) % 640 - 60, 640, s, '#8a6474'); glow(c, 256, 520, 340, '255,214,150', 0.45); view(0.45); for (let i = 0; i < 6; i++) N.cloud(c, ((i * 128 - v * 0.4) % 768 + 768) % 768 - 128, 662 + (i % 2) * 10, 1.1, t + i); };
  const mist = (c, view, t, v) => { view(1.05); for (let i = 0; i < 6; i++) N.cloud(c, ((i * 128 - v) % 768 + 768) % 768 - 128, 838 + (i % 2) * 14, 1.7, t + i); };

  // 3: sages under the poles
  function shot3(c, t, u, L) {
    const cam = { x: 256, y: 2, z: lerp(0.9, 0.95, ss(0, L, u)) }, view = viewer(c, cam); road(c, view, t, t * 60); procession(c, cam, t, { king: { hand: [80, lerp(-20, -60, ss(0.3, 1, u))], ha: rad(-20), headA: rad(-10), lid: 0.35, brow: 3, lean: rad(-7) } }); mist(c, view, t, t * 60); N.motes(c, t, 35, 20, [20, 260, 500, 760]); vig(c);
  }
  // 4: one word, twice
  function shot4(c, t, u, L) {
    const s = SARP - CUT[3], g = GO - CUT[3], k = ss(s - 0.35, s, u), stop = ss(g - 0.9, g - 0.6, u), shout = (u > 0.1 && u < 0.9) || (u > s && u < s + 0.85) || (u > g && u < g + 1.1) ? 0.45 + 0.55 * Math.abs(Math.sin(u * 9)) : 0, cam = { x: lerp(300, 330, ss(0, L, u)), y: 0, z: lerp(1.2, 1.32, ss(0, L, u)) }, view = viewer(c, cam), v = 702 + 50 * Math.min(u, g - 0.7); road(c, view, t, v);
    procession(c, cam, t, { go: 1 - stop, turn: stop > 0.5, king: { lean: rad(16 * k), hand: [lerp(70, 116, k), lerp(-20, -74 + 9 * Math.sin(u * 12) * k, k)], ha: rad(lerp(-20, 14, k)), headA: rad(8 * k), mouth: shout, smile: 0, stern: 3, wide: 1.5 * k }, front: stop > 0.5 ? { hand: [34, -140], lean: rad(0), headA: rad(-13), stern: 4, lid: 0, worry: 0, gazeY: -1.2, gaze: 1 } : {} });
    mist(c, view, t, v); N.motes(c, t, 35, 20, [20, 260, 500, 760]); vig(c);
  }
  // 5a: Agastya takes him at his word
  function shot5a(c, t, u, L) {
    const j = JA - CUT[4], k = ss(j - 0.3, j + 0.1, u), cam = { x: lerp(262, 250, ss(0, L, u)), y: 0, z: lerp(1, 1.05, ss(0, L, u)) }, view = viewer(c, cam); heaven(c); screen(c); c.fillStyle = `rgba(16,16,36,${0.4 * k})`; c.fillRect(0, 0, W, 911); view(0.12); N.stars(c, t, 14, 80, 460); view(0.3); N.cloud(c, 60, 340, 0.8, t); N.cloud(c, 460, 320, 0.8, t);
    view(1); litter(c, 118, 676, 0, true); actor(c, cam, 'nahusha', 118, 664, 0.62, { sit: 1, hand: [lerp(80, 52, k), lerp(-40, -110, k)], ha: rad(-60), hand2: [-60, -10], headA: rad(-6), lean: rad(-8 * k), wide: 3 * k, worry: 4 * k, mouth: 0.7 * k, breathe: br(t), blink: false }, { shadow: 0 }); view(1); litter(c, 118, 676, 0, false); bank(c, view, t, 762);
    view(1); glow(c, 262, 500, 150, '255,196,110', 0.9 * k); actor(c, cam, 'agastya', 366, 1010, 1.34, { hand: [lerp(60, 82, k), lerp(-30, -150, k)], ha: rad(lerp(10, -82, k)), hand2: [-58, 0], headA: rad(-7), stern: 4, brow: -1, mouth: u > 0.1 ? 0.25 + 0.5 * Math.abs(Math.sin(u * 8)) : 0, breathe: br(t), blink: blink(t, 3.1, 0.35) }, { flip: true, shadow: 0, rgb: '255,206,136' });
    view(1.1); for (const x of [30, 220, 440]) N.cloud(c, x, 916, 1.5, t); N.motes(c, t, 35, 20, [20, 260, 500, 760]); vig(c);
  }
  // 5b: he falls, and lands in the shape of his own word
  function shot5b(c, t, u, L) {
    const m = TURN - FALL, k = ss(m - 0.08, m + 0.06, u), cam = { x: 256, y: 0, z: 1 }, view = viewer(c, cam); screen(c); N.sky(c, [[0, '#12182a'], [0.35, '#2a3148'], [0.7, '#5f5866'], [1, '#8a7258']], -200, W + 400, 911); view(0.2); N.stars(c, t, 14, 60, 600); view(0.35); N.hills(c, 850 - 40 * u, '#33423a', '#28332c', 12, 26, undefined, -400, 1000, 1000);
    view(0.8); const r = rng(4); for (let i = 0; i < 7; i++) { const q = frac(r() + u * 0.8), x = r() * 560 - 20; N.cloud(c, x, lerp(1080, 140, q), 0.7 + r() * 0.6, t); } for (let i = 0; i < 16; i++) { const x = r() * W, q = frac(r() + u * 2.4), y = lerp(980, 160, q); stroke(c, [[x, y], [x, y + 60 + 50 * r()]], 1.6, 'rgba(240,226,196,.28)'); }
    const y = lerp(530, 575, ss(0, L, u)), rot = lerp(-0.5, 0.35, u / L); view(1); glow(c, 256, y, 300, '255,190,120', 0.4 + 0.6 * Math.max(0, 1 - Math.abs(u - m) * 5));
    if (k < 0.5) beast(c, cam, 256, y + 130, 0.92, q => { q.translate(0, -140); q.rotate(rot); q.translate(0, 140); const w = 14 * Math.sin(u * 9); pythonBody(q, [[0, -190], [6, -130], [-46 + w, -70], [44 - w, 0], [-30 + w, 66], [40 - w, 120]], 92, 10, { belly: 0 }); }, { shadow: 0 });
    if (k < 0.5) stage.draw(c, q => { viewer(q, cam)(1); q.translate(256, y + 130); q.scale(0.92, 0.92); q.translate(0, -140); q.rotate(rot); q.translate(0, 140); }, q => { q.save(); q.beginPath(); q.rect(-400, -700, 800, 516); q.clip(); figure(q, LOOKS.nahusha, { hand: [104, -150 + 10 * Math.sin(u * 14)], ha: rad(-50), hand2: [-110, -146 - 10 * Math.sin(u * 14)], ha2: rad(-130), headA: rad(-10), wide: 4, worry: 4, mouth: 1 }); q.restore(); }, { halo: 0.9 });
    else { beast(c, cam, 256, y, lerp(0.7, 1.08, ss(m, m + 0.25, u)), q => { q.rotate(rot * 0.7); const w = 16 * Math.sin(u * 8); pythonBody(q, [[-70, 250], [60 + w, 212], [96, 150], [10, 118], [-104 - w, 86], [-112, 10], [-20, -20], [84 + w, -40], [96, -112], [20, -152]], 10, 58, { belly: 1 }); q.save(); q.translate(22, -152); q.scale(-1.5, 1.5); q.rotate(-0.12); pythonHead(q, { open: 0.8, wide: 2.5, sad: 1, tongue: 0.6 }); q.restore(); }, { shadow: 0, rgb: '255,206,140' });
      const q = u - m; view(1); at(c, 330 + 90 * q, y - 230 - 120 * q + 200 * q * q, 0.5 + q * 5, z => { shape(z, curve([[-27, 6, 1], [-33, -26, 1], [-17, -12, 1], [-9, -38, 1], [3, -15, 1], [15, -34, 1], [21, -10, 1], [35, -22, 1], [30, 8, 1]]), { fill: GOLD, lw: 2.5, edge: 7 }); shape(z, ell(2, -3, 4, 5.5), { fill: '#b8392d', lw: 1.3, shade: 0.3, edge: 2 }); }, 1.25); }
    vig(c);
  }
  // 6: a patient man answers, and the king is free
  function shot6(c, t, u, L) {
    const a = ANSWER - CUT[5], f = FREE - CUT[5], k = ss(f - 0.1, f + 0.5, u), out = ss(f + 0.15, f + 0.7, u), cam = { x: 256, y: 0, z: lerp(1.05, 1, ss(0, f + 0.6, u)) }, view = viewer(c, cam), talk = u > a && u < f ? 0.3 + 0.5 * Math.abs(Math.sin(u * 8)) : 0; forest(c, view, t);
    view(1); glow(c, 356, 600, 380, '255,226,160', 0.9 * k); for (let i = 0; i < 12; i++) if (k) { const q = i / 12 * TAU + t * 0.1; c.save(); c.globalAlpha = 0.16 * k; c.fillStyle = '#ffe9b0'; c.beginPath(); c.moveTo(356, 600); c.lineTo(356 + 900 * Math.cos(q - 0.07), 600 + 900 * Math.sin(q - 0.07)); c.lineTo(356 + 900 * Math.cos(q + 0.07), 600 + 900 * Math.sin(q + 0.07)); c.fill(); c.restore(); }
    if (out < 0.5) beast(c, cam, 372, 812, 0.82 * lerp(1, 0.6, ss(0, 0.5, out)), q => python(q, t, { rise: lerp(20, 44, ss(a, a + 1, u)), head: { x: 74, a: rad(8 + 3 * Math.sin(t * 1.4)), s: 1.3, tongue: u < f ? flick(t, 1.9, 0.3) : 0, crown: 0.35 + 0.65 * k, blink: blink(t, 2.4, 0.2) || k > 0.3, sad: 0.6 } }), { flip: true, rgb: '255,220,150' });
    else { actor(c, cam, 'nahusha', 356, 806 - 26 * ss(f + 0.7, L, u), 0.86 * lerp(0.8, 1, ss(0.5, 1, out)), namaste({ headA: rad(8), lid: 0.35, smile: 1, breathe: br(t), blink: blink(t, 3.2, 0.1), sway: Math.sin(t * 1.6) * 0.7 }), { flip: true, shadow: 0.35, rgb: '255,232,170' }); }
    actor(c, cam, 'yudhishthira', 104, 822, 0.88, { sit: 1, hand: [lerp(62, 86, ss(a - 0.2, a + 0.3, u)), lerp(4, -76 + 7 * Math.sin(u * 5), ss(a - 0.2, a + 0.3, u))], ha: rad(lerp(20, -46, ss(a - 0.2, a + 0.3, u))), hand2: [-58, 8], ha2: rad(150), headA: rad(-6 - 4 * out), mouth: talk, smile: 0.5 + 0.5 * out, gazeY: -0.8, breathe: br(t), blink: blink(t, 2.9) }, { rgb: '255,220,150' });
    view(1); if (out) for (let i = 0; i < 14; i++) { const q = frac(t * 0.3 + i / 14); spark(c, 356 + 120 * Math.sin(i * 2.4 + q), 780 - 420 * q, 6 * Math.sin(q * Math.PI) * out); }
    ferns(c, view, t); N.motes(c, t, 51, 24, [20, 320, 500, 780]); vig(c);
  }

  return {
    shots: [{ from: 0, draw: shot1 }, { from: CUT[1], draw: shot2a }, { from: CROWNED, draw: shot2b }, { from: CUT[2], draw: shot3 }, { from: CUT[3], draw: shot4 }, { from: CUT[4], draw: shot5a }, { from: FALL, draw: shot5b }, { from: CUT[5], draw: shot6 }],
    phrases: [[0, [0, 1, 3]], [0, [3, 4, 8]], [1, [0, 1, 3]], [1, [3, 6, 8]], [1, [8, 9, 12]], [2, [0, 1, 3]], [2, [3, 6, 9]], [3, [0, 1, 2]], [3, [2, 3, 4]], [3, [4, 5, 7]], [4, [0, 2, 3]], [4, [3, 5, 9]], [5, [0, 1, 3]], [5, [3, 4, 7]], [5, [7, 8, 10]]],
  };
});
