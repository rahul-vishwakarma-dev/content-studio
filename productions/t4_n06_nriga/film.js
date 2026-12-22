// "लाखों गाय दान कीं, फिर भी गिरगिट बना": King Nriga in the well (Bhagavata Purana 10.64; Mahabharata, Anushasana: the thousand years).
// Krishna lifts him with the left hand alone, so he faces left at the well: his near hand is the left one.
import { W, TAU, lerp, ss, frac, rad, rng, curve, poly, shape, stroke, dots, ell, at } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as A from '/studio/storybook2d/ashram.js';
import * as K from '/studio/storybook2d/kuan.js';
import { lizard, cow } from '/studio/storybook2d/beasts.js';
import { run, viewer, screen, actor, contact, stage } from '/studio/storybook2d/filmkit.js';

const blink = (t, p = 3.1, o = 0) => frac(t / p + o) > 0.965, br = t => Math.sin(t * 2.1) * 1.2, WARM = { rgb: '255,220,150' };
const vig = (c, k = 1) => { screen(c); const g = c.createLinearGradient(0, 780, 0, 910); g.addColorStop(0, 'rgba(8,10,12,0)'); g.addColorStop(1, `rgba(8,10,12,${0.75 * k})`); c.fillStyle = g; c.fillRect(0, 770, W, 150); };
const namaste = (o = {}) => ({ hand: [66, -108], ha: rad(-78), hand2: [60, -106], ha2: rad(-80), ...o });
/** An animal placed like an actor. */
const beast = (c, cam, x, y, s, fn, { flip = false, shadow = 0.6, r = 190, ...light } = {}) => { viewer(c, cam)(1); if (shadow) contact(c, x, y + 4, r * s, shadow); stage.draw(c, k => { viewer(k, cam)(1); k.translate(x, y); k.scale(flip ? -s : s, s); }, fn, { halo: 0.8, ...light }); };
const spark = (c, x, y, r) => { if (r > 0.4) { glow(c, x, y, r * 3.4, '255,224,150', 0.8); dots(c, [[x, y]], r * 0.34, '#fff2c8'); } };
const line = (c, p, w = 5.4, col = '#c49a5a') => { stroke(c, p, w); stroke(c, p, w - 2.4, col); };
/** Sunlit forest edge near Dwarka. */
const grove = (c, view, t, y = 690) => {
  screen(c); N.sky(c, [[0, '#24323a'], [0.32, '#4d6a68'], [0.66, '#b3a56e'], [1, '#e2c07a']]); view(0.2); glow(c, 340, 400, 360, '255,226,150', 0.5); view(0.35); A.trunks(c, 3, y - 40, [[20, 32, 10], [120, 24, -6], [226, 26, 8], [330, 26, -8], [440, 34, 6]], '#5d6a58'); V.haze(c, 440, y - 20, '230,206,140', 0.34);
  view(0.6); A.trunks(c, 5, y - 10, [[-14, 56, 14], [510, 60, -12]], '#4a4a3a'); V.groves(c, 17, -300, 800, y - 16, 26, '#466038'); view(1); V.ground(c, y, '#8f8050', '#33301f'); for (const [x, d, s] of [[18, 26, 34], [250, 16, 24], [488, 28, 36]]) N.grass(c, x, y + d, s, '#435a30', t, x);
};
const ferns = (c, view, t) => { view(1.12); for (const [x, a, b, k] of [[-6, -1.15, 0.9, 1], [518, -1.98, -0.9, 3]]) N.frond(c, x, 930, 180, a, b, '#22301c', t, k, 6); for (const [x, y, s] of [[80, 922, 50], [430, 924, 54]]) N.grass(c, x, y, s, '#26341f', t, x); };
/** Inside the well: round brick wall, mouth of sky at the top, a little water below. light -1..1 leans the shaft. */
const deep = (c, view, t, { mouth = 262, floor = 800, night = 0, lean = 0, grow = 1, a = 0.42 } = {}) => {
  screen(c); c.fillStyle = '#17110f'; c.fillRect(0, 0, W, 911); view(0.85); K.bricks(c, -40, 552, mouth - 70, 900, { seed: 4 });
  shape(c, ell(256, mouth - 8, 178, 50), { fill: '#3a2d25', lw: 2.4, shade: 0 }); glow(c, 256, mouth - 10, 240, night ? '120,150,210' : '255,232,170', night ? 0.35 : 0.65);
  K.shaft(c, 256 + lean * 40, mouth + 4, floor + 40, 120, 210, night ? a * 0.35 : a * 1.5, lean * 90); shape(c, ell(256, mouth - 16, 160, 42), { fill: night ? '#2b3a5c' : '#e9d9a0', lw: 2.2, shade: 0 });
  for (const [x, l, s] of [[104, 190, 1], [146, 100, 2], [372, 120, 3], [410, 220, 4], [438, 90, 5]]) K.creeper(c, x, mouth - 4, l * grow, t, s);
  view(1); const g = c.createLinearGradient(0, floor - 60, 0, floor + 110); g.addColorStop(0, '#5a4a36'); g.addColorStop(1, '#1c1613'); shape(c, curve([[-60, floor - 40, 1], [120, floor - 66], [256, floor - 72], [392, floor - 66], [572, floor - 40, 1], [572, 960, 1], [-60, 960, 1]]), { fill: g, lw: 2.2, shade: 0 }); const r = rng(12); for (let i = 0; i < 20; i++) shape(c, ell(r() * W, floor - 34 + r() * 120, 8 + r() * 13, 4 + r() * 5), { fill: ['#6b5a46', '#57483a', '#7a684e'][i % 3], lw: 1.5, edge: 4 });
};
/** Audience hall floor and pillars. */
const court = (c, view, t, y = 716) => { screen(c); c.fillStyle = '#241d22'; c.fillRect(0, 0, W, 911); A.hall(c, view, t, { floor: y }); };
/** Cloud-and-gold edge of something being remembered. */
const memory = c => { screen(c); const g = c.createRadialGradient(256, 520, 250, 256, 520, 520); g.addColorStop(0, 'rgba(255,220,150,0)'); g.addColorStop(1, 'rgba(236,190,110,.34)'); c.fillStyle = g; c.fillRect(0, 0, W, 911); };

run('/productions/t4_n06_nriga/', ({ CUT, word, END }) => {
  const EYE = word(0, 9) - 0.15, STUCK = word(1, 7) - 0.12, LIFT = word(2, 6) - 0.25, KING = word(2, 8) - 0.12, TWO = word(3, 8) - 0.12, NO = word(4, 7) - 0.1, FREE = word(5, 9) - 0.12;

  // 1: a giant chameleon at the bottom of a well
  function shot1(c, t, u, L) {
    const k = ss(EYE - 0.2, EYE + 0.5, u), cam = { x: lerp(256, 300, ss(0, L, u)), y: 0, z: lerp(1, 1.14, ss(0, L, u)) }, view = viewer(c, cam); deep(c, view, t);
    view(1); glow(c, 392, 610, 230, '255,226,150', 0.35 + 0.3 * k);
    beast(c, cam, 208, 836, 1.08, q => lizard(q, t, { rise: 26 + 7 * Math.sin(t * 1.2), step: u * 1.4, head: { a: rad(-24 + 5 * Math.sin(t * 1.1) - 6 * k), s: 1.34, gazeY: -0.7, gaze: 0.3 + 0.5 * Math.sin(t * 0.9), sad: 0.6, wide: 1.6 * k, crown: k, blink: blink(t, 2.7, 0.55) } }), { rgb: '255,226,160' });
    view(1); for (let i = 0; i < 9; i++) { const q = frac(t * 0.35 + i / 9), a = i * 2.4; spark(c, 402 + Math.cos(a) * (40 + 40 * q), 560 + Math.sin(a) * 36 - 50 * q, 5 * Math.sin(q * Math.PI) * k); }
    N.motes(c, t, 31, 26, [120, 280, 400, 780]); vig(c);
  }

  // 2a: the princes find him and pull
  function shot2a(c, t, u, L) {
    const s = Math.sin(u * 5), pull = 0.5 + 0.5 * s, cam = { x: lerp(248, 262, ss(0, L, u)), y: 0, z: lerp(1, 1.05, ss(0, L, u)) }, view = viewer(c, cam); grove(c, view, t);
    actor(c, cam, 'pradyumna', 462, 748, 0.74, { hand: [80, -30], ha: rad(50), hand2: [-58, -10], lean: rad(17), headA: rad(20), gazeY: 2, wide: 2.6, mouth: 0.5, worry: 3, breathe: br(t), blink: blink(t, 3.2, 0.4) }, { flip: true, ...WARM });
    view(1); contact(c, 330, 846, 190, 0.6); K.parapet.back(c, 336, 742, 146, 36); 
    K.parapet.front(c, 336, 742, 146, 36, 88);
    const tug = (who, x, y, sc, ph) => actor(c, cam, who, x - 7 * pull, y, sc, { hand: [94, -72], ha: rad(6), grip: true, hand2: [70, -60], ha2: rad(6), grip2: true, lean: rad(-13 - 6 * pull), headA: rad(8), worry: 3, stern: 2, mouth: 0.4 * pull, feet: { near: { x: 48, y: 0, a: 0 }, far: { x: -34, y: 0, a: 0 } }, breathe: br(t + ph), blink: blink(t, 2.8, ph), sway: s }, WARM);
    tug('pradyumna', 84, 838, 0.92, 0.2); view(1); line(c, [[330, 740], [312, 700], [254 - 7 * pull, 588], [150 - 7 * pull, 604], [96, 650], [70, 846]], 6.4); tug('samba', 178, 862, 0.96, 0.6);
    ferns(c, view, t); N.motes(c, t, 33, 22, [20, 300, 500, 760]); vig(c);
  }
  // 2b: the well cut open. Ropes taut, nothing moves
  function shot2b(c, t, u, L) {
    const cam = { x: 256, y: lerp(-14, 10, ss(0, L, u)), z: lerp(1.0, 1.03, ss(0, L, u)) }, view = viewer(c, cam), s = Math.sin(u * 6), j = 1.6 * Math.sin(u * 31) * ss(0.2, 0.6, u);
    screen(c); N.sky(c, [[0, '#24323a'], [0.4, '#6d8478'], [0.75, '#d9c27e'], [1, '#e2c07a']], -100, W + 200, 440); view(0.5); V.groves(c, 17, -300, 800, 392, 20, '#466038'); view(1); const g = c.createLinearGradient(0, 388, 0, 911); g.addColorStop(0, '#7d6a44'); g.addColorStop(0.12, '#54432f'); g.addColorStop(1, '#231a16'); c.fillStyle = g; c.fillRect(-60, 388, 640, 600); stroke(c, [[-60, 388], [580, 388]], 2.4); const r = rng(7); for (let i = 0; i < 34; i++) { const x = r() > 0.5 ? r() * 112 : 400 + r() * 112; shape(c, ell(x, 420 + r() * 460, 7 + r() * 12, 5 + r() * 6), { fill: ['#6b5a46', '#46382c', '#7a684e'][i % 3], lw: 1.4, edge: 4 }); }
    K.bricks(c, 134, 378, 396, 880, { h: 25, w: 42, sag: 12, seed: 6, dark: 0.55 }); K.shaft(c, 256, 384, 850, 110, 124, 0.6); for (const x of [130, 382]) { shape(c, poly([[x - 11, 352], [x + 11, 352], [x + 11, 890], [x - 11, 890]]), { fill: '#7d6a50', lw: 2.4, edge: 6 }); for (let y = 378; y < 890; y += 26) stroke(c, [[x - 10, y], [x + 10, y]], 1.4, 'rgba(30,20,14,.6)'); }
    for (const [x, x2, d] of [[142, 222, 1], [370, 286, -1]]) { line(c, [[x - 76 * d, 318], [x - 22 * d, 306], [x - 6 * d, 340], [x + d * 4, 366]], 4.6); line(c, [[x + d * 4, 362], [(x + x2) / 2 + j, 570], [x2, 776]], 4.6); }
    const tug = (who, x, sc, flip, ph) => actor(c, cam, who, x, 390, sc, { hand: [88, -44], ha: rad(24), grip: true, hand2: [66, -36], ha2: rad(24), grip2: true, lean: rad(-16 - 4 * Math.sin(u * 6 + ph)), headA: rad(16), worry: 4, stern: 2, mouth: 0.6, feet: { near: { x: 46, y: 0, a: 0 }, far: { x: -34, y: 0, a: 0 } }, breathe: br(t + ph), blink: blink(t, 2.8, ph) }, { flip, shadow: 0.3, ...WARM });
    tug('pradyumna', 36, 0.36, false, 0); tug('samba', 88, 0.37, false, 1); tug('samba', 476, 0.36, true, 2); tug('pradyumna', 424, 0.37, true, 3);
    beast(c, cam, 262 + j * 0.4, 862, 0.5, q => { lizard(q, t, { rise: 6, head: { a: rad(-14 + 3 * Math.sin(t * 1.3)), s: 1.3, gazeY: -0.6, sad: 1, blink: blink(t, 2.2, 0.3) } }); for (const x of [-66, 40]) line(q, [[x - 4, -168], [x + 10, -110], [x, -46]], 8); }, { shadow: 0.7, rgb: '255,226,160' });
    N.motes(c, t, 35, 14, [110, 420, 290, 420]); vig(c);
  }

  // 3a: one left hand
  function shot3a(c, t, u, L) {
    const l = LIFT - CUT[2], reach = ss(0.2, l - 0.1, u), up = ss(l, KING - CUT[2], u), cam = { x: 256, y: 0, z: lerp(1, 1.05, ss(0, L, u)) }, view = viewer(c, cam); grove(c, view, t);
    view(1); glow(c, 190, 640 - 60 * up, 260, '255,226,150', 0.3 + 0.5 * up); contact(c, 178, 862, 200, 0.6); K.parapet.back(c, 178, 742, 158, 40);
    c.save(); view(1); c.beginPath(); c.rect(-200, 0, 912, 742); c.ellipse(178, 742, 136, 34, 0, 0, Math.PI); c.clip(); stage.draw(c, k => { viewer(k, cam)(1); k.translate(158, lerp(1010, 690, up)); k.scale(0.66, 0.66); }, q => { lizard(q, t, { rise: 10, hang: 0.5 * up, head: { a: rad(-16), s: 1.3, gazeY: -0.5, gaze: 0.6, sad: 0.6, wide: 1.6 * up, blink: blink(t, 2.4, 0.1) } }); }, { halo: 0.9, rgb: '255,232,170' }); c.restore();
    view(1); K.parapet.front(c, 178, 742, 158, 40, 92);
    actor(c, cam, 'krishna', 400, 866, 1.02, { hand: [lerp(lerp(66, 122, reach), 122, up), lerp(lerp(-20, 16, reach), -34, up)], ha: rad(lerp(40, 6, up)), hand2: [-58, 2], lean: rad(lerp(lerp(0, 17, reach), 7, up)), headA: rad(lerp(10, 4, up)), gazeY: 1, smile: 0.9, breathe: br(t), blink: blink(t, 3, 0.1), sway: Math.sin(t * 1.4) * 0.6 }, { flip: true, ...WARM });
    ferns(c, view, t); N.motes(c, t, 37, 26, [20, 300, 500, 760]); vig(c);
  }
  const rays = (c, x, y, t, a) => { for (let i = 0; i < 12; i++) { const q = i / 12 * TAU + t * 0.1; c.save(); c.globalAlpha = 0.17 * a; c.fillStyle = '#ffe9b0'; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 900 * Math.cos(q - 0.07), y + 900 * Math.sin(q - 0.07)); c.lineTo(x + 900 * Math.cos(q + 0.07), y + 900 * Math.sin(q + 0.07)); c.fill(); c.restore(); } };
  // 3b: scales into silk
  function shot3b(c, t, u, L) {
    const k = ss(0.15, 0.55, u), cam = { x: 256, y: 0, z: lerp(1.02, 1.06, ss(0, L, u)) }, view = viewer(c, cam); grove(c, view, t); view(1); contact(c, 60, 800, 130, 0.5); K.parapet.back(c, 44, 704, 110, 28); K.parapet.front(c, 44, 704, 110, 28, 66);
    glow(c, 190, 620, 360, '255,232,170', 0.5 + 0.5 * (1 - Math.abs(2 * k - 1))); rays(c, 190, 620, t, 0.5 + 0.5 * k);
    if (k < 0.5) beast(c, cam, 186, 852, 0.7, q => lizard(q, t, { rise: 60 * k, head: { a: rad(-20), s: 1.3, sad: 0, wide: 2, crown: 1 } }), { rgb: '255,240,190', warm: 0.7 * k });
    else actor(c, cam, 'nriga', 176, 858, lerp(0.86, 0.98, ss(0.5, 1, k)), namaste({ headA: rad(-4), gazeY: -0.8, wide: 1.4, smile: 0.8, breathe: br(t), blink: blink(t, 2.6, 0.2), sway: Math.sin(t * 1.5) * 0.7 }), { rgb: '255,236,180' });
    actor(c, cam, 'krishna', 390, 862, 1.02, { hand: [lerp(100, 74, k), lerp(-50, -124, k)], ha: rad(lerp(0, -80, k)), hand2: [-58, 2], headA: rad(5), gazeY: 0.6, smile: 1, breathe: br(t), blink: blink(t, 3, 0.4), sway: Math.sin(t * 1.4) * 0.6 }, { flip: true, ...WARM });
    view(1); for (let i = 0; i < 16; i++) { const q = frac(t * 0.4 + i / 16); spark(c, 186 + 120 * Math.sin(i * 2.4 + q), 850 - 440 * q, 6.5 * Math.sin(q * Math.PI)); } ferns(c, view, t); N.motes(c, t, 37, 26, [20, 300, 500, 760]); vig(c);
  }

  // 4a: the king remembers giving one cow
  function shot4a(c, t, u, L) {
    const g = ss(word(3, 5) - 0.4 - CUT[3], word(3, 5) + 0.2 - CUT[3], u), cam = { x: lerp(262, 250, ss(0, L, u)), y: 0, z: lerp(1.01, 1.05, ss(0, L, u)) }, view = viewer(c, cam); court(c, view, t);
    actor(c, cam, 'nriga', 112, 862, 1.04, { hand: [lerp(74, 104, g), lerp(-110, -44, g)], ha: rad(lerp(-60, 8, g)), hand2: [-60, 0], headA: rad(lerp(-6, 6, g)), worry: 3, lid: 0.3, mouth: u < 0.9 || g > 0.6 ? 0.25 + 0.4 * Math.abs(Math.sin(u * 8)) : 0, breathe: br(t), blink: blink(t, 2.8, 0.3) }, WARM);
    beast(c, cam, 384, 868, 0.9, q => cow(q, t, { headA: rad(4 * Math.sin(t * 1.2)), blink: blink(t, 2.5, 0.2) }), { flip: true, r: 150, ...WARM }); memory(c); N.motes(c, t, 41, 20, [20, 300, 500, 760]); vig(c);
  }
  // 4b: two owners, one rope
  function shot4b(c, t, u, L) {
    const s = Math.sin(u * 4.4), cam = { x: 256, y: 0, z: lerp(1.04, 1, ss(0, L, u)) }, view = viewer(c, cam); court(c, view, t);
    actor(c, cam, 'nriga', 226, 812, 0.94, { hand: [84, -96], ha: rad(-50), hand2: [-84, -92], ha2: rad(-130), headA: rad(3 * s), worry: 5, wide: 2, breathe: br(t), blink: blink(t, 2.8) }, { shadow: 0.4, ...WARM });
    beast(c, cam, 246 + 6 * s, 846, 0.78, q => cow(q, t, { headA: rad(-4 + 5 * s), worry: 1, blink: blink(t, 2, 0.4) }), { r: 150, ...WARM });
    const pull = (who, x, flip, d) => actor(c, cam, who, x, 878, 0.94, { hand: [92, -62], ha: rad(6), grip: true, hand2: [66, -50], ha2: rad(6), grip2: true, lean: rad(-8 - 5 * d), headA: rad(6), stern: 5, mouth: 0.3 + 0.5 * Math.abs(Math.sin(u * 7 + d)), feet: { near: { x: 42, y: 0, a: 0 }, far: { x: -30, y: 0, a: 0 } }, breathe: br(t), blink: blink(t, 3, 0.3 + 0.2 * d) }, { flip, ...WARM });
    view(1); line(c, [[330 + 6 * s, 742], [250, 690], [162 - 5 * s, 629]], 5.6); line(c, [[330 + 6 * s, 742], [366, 690], [372 - 5 * s, 618]], 5.6); pull('brahmin', 66, false, s); pull('brahmin2', 460, true, -s); memory(c); vig(c);
  }

  // 5: a hundred thousand for one, and still no
  function shot5(c, t, u, L) {
    const n = NO - CUT[4], k = ss(n - 0.05, n + 0.35, u), o = ss(0.2, 0.8, u), cam = { x: 256, y: lerp(-8, 6, ss(0, L, u)), z: lerp(1.05, 1, ss(0, L, u)) }, view = viewer(c, cam);
    screen(c); N.sky(c, [[0, '#34304a'], [0.35, '#7d5f68'], [0.66, '#d99a68'], [1, '#f0cf8c']], -200, W + 400, 520); view(0.2); glow(c, 256, 470, 320, '255,220,150', 0.7); view(0.35); N.hills(c, 486, '#8a6a5c', '#6a5a48', 12, 22, undefined, -400, 1000, 560); V.farTemple(c, 430, 482, 0.7, '#7a5650'); view(1); V.ground(c, 500, '#b59a58', '#4a4024');
    const r = rng(21); for (let j = 0; j < 9; j++) { const q = j / 8, y = lerp(512, 742, q * q), s = lerp(0.075, 0.46, q * q), n = Math.round(lerp(26, 5, q)); view(lerp(0.4, 1, q)); for (let i = 0; i < n; i++) { const x = (i + 0.5 + (j % 2) * 0.5) / n * 640 - 64 + (r() - 0.5) * 16, f = r() > 0.5 ? 1 : -1, ph = r() * 6; if (q < 0.55) { c.fillStyle = ['#e2d3b0', '#d3bf98', '#eadfc6'][i % 3]; at(c, x, y, 0, z => { z.fill(ell(0, -20 * s * 5, 22 * s * 5, 11 * s * 5)); z.fill(ell(24 * s * 5, -30 * s * 5, 9 * s * 5, 7 * s * 5)); z.fillRect(-16 * s * 5, -14 * s * 5, 5 * s * 5, 14 * s * 5); z.fillRect(12 * s * 5, -14 * s * 5, 5 * s * 5, 14 * s * 5); }, f, 1); } else at(c, x, y, 0, z => cow(z, t + ph, { plain: true, garland: false, headA: rad(3 * Math.sin(t + ph)), blink: blink(t, 2.6, ph / 6), coat: ['#ece2cb', '#dcc6a0', '#efe7d6'][i % 3] }), f * s, s); } }
    actor(c, cam, 'nriga', 256, 836, 0.86, { hand: [lerp(70, 112, o), lerp(-40, -104, o)], ha: rad(lerp(20, -16, o)), hand2: [lerp(-64, -112, o), lerp(-20, -100, o)], ha2: rad(-164), headA: rad(3 * Math.sin(u * 3)), worry: 4, mouth: u < n ? 0.3 + 0.4 * Math.abs(Math.sin(u * 8)) : 0.2, breathe: br(t), blink: blink(t, 2.8) }, WARM);
    const away = (who, x, flip, ph) => { const f = k > 0.5 ? !flip : flip; actor(c, cam, who, x + (flip ? 1 : -1) * 10 * k, 890, 0.98, { hand: k > 0.5 ? [30, -76] : [52, -40], ha: rad(k > 0.5 ? 160 : 10), hand2: k > 0.5 ? [34, -62] : [-54, 0], ha2: rad(k > 0.5 ? 20 : 90), headA: rad(k > 0.5 ? -9 : -3), blink: k > 0.5 || blink(t, 3, ph), stern: 5, breathe: br(t + ph) }, { flip: f, ...WARM }); }; away('brahmin', 72, false, 0.2); away('brahmin2', 442, true, 0.6); N.motes(c, t, 43, 20, [20, 300, 500, 760]); vig(c);
  }

  // 6a: a thousand years at the bottom, day over night over day
  function shot6a(c, t, u, L) {
    const p = u * 0.8, d = frac(p), night = Math.floor(p * 2) % 2, cam = { x: 256, y: 0, z: lerp(1.02, 1.08, ss(0, L, u)) }, view = viewer(c, cam); deep(c, view, t, { night, lean: lerp(-1, 1, frac(p * 2)), grow: lerp(0.35, 1.5, u / L), a: 0.5 });
    view(0.85); const q = frac(p * 2), x = lerp(120, 392, q), y = 250 - 14 * Math.sin(q * Math.PI); c.save(); c.clip(ell(256, 246, 160, 42)); glow(c, x, y, 60, night ? '200,214,240' : '255,210,120', 0.9); shape(c, ell(x, y, 15), { fill: night ? '#e6e2cc' : '#f3c560', lw: 1.7, shade: 0.4, edge: 5 }); c.restore();
    beast(c, cam, 262, 836, 0.92, z => lizard(z, t, { head: { a: rad(10 + 3 * Math.sin(t)), s: 1.3, sad: 1, gazeY: 0.5, crown: 0.4, blink: blink(t, 1.7, 0.4) } }), { rgb: night ? '170,190,230' : '255,226,160' }); N.motes(c, t, 45, 20, [120, 300, 400, 760]); vig(c);
  }
  // 6b: free. He bows and rises
  function shot6b(c, t, u, L) {
    const k = ss(0.7, L, u), cam = { x: 256, y: 0, z: lerp(1.06, 1, ss(0, L, u)) }, view = viewer(c, cam); grove(c, view, t); view(1); glow(c, 176, 540 - 60 * k, 420, '255,232,170', 0.7); rays(c, 176, 540 - 60 * k, t, 1); contact(c, 190, 862, 190, 0.6); K.parapet.back(c, 190, 770, 130, 34); K.parapet.front(c, 190, 770, 130, 34, 78);
    actor(c, cam, 'nriga', 176, 738 - 50 * k, 0.8, namaste({ lean: rad(10 * (1 - ss(0.4, 1.2, u))), headA: rad(8 * (1 - k)), lid: 0.4, smile: 1, breathe: br(t), blink: blink(t, 3.2, 0.1), sway: Math.sin(t * 1.6) * 0.9 }), { shadow: 0, rgb: '255,236,180' }); view(1); for (const [x, s] of [[126, 0.8], [226, 0.8], [176, 1]]) N.cloud(c, x, 752 - 50 * k, s, t);
    actor(c, cam, 'krishna', 406, 868, 0.98, { hand: [74, -124], ha: rad(-80), hand2: [-58, 2], headA: rad(-5), gazeY: -0.8, smile: 1, breathe: br(t), blink: blink(t, 3, 0.4), sway: Math.sin(t * 1.4) * 0.6 }, { flip: true, ...WARM });
    view(1); for (let i = 0; i < 14; i++) { const q = frac(t * 0.3 + i / 14); spark(c, 176 + 120 * Math.sin(i * 2.4 + q), 780 - 420 * q, 6 * Math.sin(q * Math.PI)); } ferns(c, view, t); N.motes(c, t, 51, 24, [20, 320, 500, 780]); vig(c);
  }

  return {
    shots: [{ from: 0, draw: shot1 }, { from: CUT[1], draw: shot2a }, { from: STUCK, draw: shot2b }, { from: CUT[2], draw: shot3a }, { from: KING, draw: shot3b }, { from: CUT[3], draw: shot4a }, { from: TWO, draw: shot4b }, { from: CUT[4], draw: shot5 }, { from: CUT[5], draw: shot6a }, { from: FREE, draw: shot6b }],
    phrases: [[0, [0, 2, 3]], [0, [3, 5, 6]], [0, [6, 9, 12]], [1, [0, 1, 4]], [1, [4, 5, 7]], [1, [7, 8, 12]], [2, [0, 1, 3]], [2, [3, 5, 7]], [2, [7, 9, 13]], [3, [0, 1, 2]], [3, [2, 5, 8]], [3, [8, 11, 15]], [4, [0, 2, 4]], [4, [4, 5, 7]], [4, [7, 8, 11]], [5, [0, 1, 5]], [5, [5, 7, 11]]],
  };
});
