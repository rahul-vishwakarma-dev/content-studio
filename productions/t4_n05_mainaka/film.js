// "जब पहाड़ उड़ा करते थे": the winged mountains, and Mainaka who repays Vayu's son (Valmiki Ramayana, Sundara Kanda 1).
import { W, clamp, lerp, ss, frac, rad, rng, curve, shape, stroke, ell, at } from '/studio/storybook2d/ink.js';
import { glow, diya } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import { figure, LOOKS, vajra, mace } from '/studio/storybook2d/cast.js';
import { devotee, boy } from '/studio/storybook2d/puppets.js';
import { run, viewer, screen, actor, contact, stage } from '/studio/storybook2d/filmkit.js';

const blink = (t, p = 3.1, o = 0) => frac(t / p + o) > 0.965, br = t => Math.sin(t * 2.1) * 1.2;
const day = c => { screen(c); N.sky(c, [[0, '#1d2f46'], [0.3, '#40596e'], [0.6, '#8f8a80'], [0.82, '#cda06a'], [1, '#dcae66']], -200, W + 400, 760); };
const night = c => { screen(c); N.sky(c, [[0, '#0f1622'], [0.3, '#1a283c'], [0.62, '#33425a'], [1, '#5a6473']], -200, W + 400, 760); };
const vig = c => { screen(c); const g = c.createLinearGradient(0, 780, 0, 910); g.addColorStop(0, 'rgba(8,10,12,0)'); g.addColorStop(1, 'rgba(8,10,12,.75)'); c.fillStyle = g; c.fillRect(0, 770, W, 150); };

/** Painted wing, root at 0,0, opening to the right. f: -1 (down) to 1 (up). */
function wing(c, f, [a, b, d]) {
  const el = [92, -40 - 46 * f], tip = [214, -64 - 104 * f], bone = u => u < 0.45 ? [lerp(0, el[0], u / 0.45), lerp(0, el[1], u / 0.45)] : [lerp(el[0], tip[0], (u - 0.45) / 0.55), lerp(el[1], tip[1], (u - 0.45) / 0.55)];
  const feather = (u, len, w, col) => { const [x, y] = bone(u), ang = lerp(rad(100), rad(4), Math.pow(u, 1.5)) - 0.36 * f * u; at(c, x, y, ang, k => { shape(k, curve([[-4, -w * 0.6, 1], [len * 0.45, -w], [len * 0.9, -w * 0.66], [len, 0, 1], [len * 0.88, w * 0.7], [len * 0.4, w], [-4, w * 0.6, 1]]), { fill: col, lw: 1.9, edge: 5 }); stroke(k, [[4, 0], [len * 0.9, 0]], 1, 'rgba(40,26,18,.5)'); }); };
  for (let i = 0; i < 11; i++) feather(0.08 + i * 0.092, lerp(84, 122, i / 10), 11, i % 2 ? a : b); for (let i = 0; i < 10; i++) feather(0.05 + i * 0.088, lerp(46, 62, i / 9), 9, d); for (let i = 0; i < 9; i++) feather(0.03 + i * 0.09, 27, 7.5, i % 2 ? b : a);
  shape(c, curve([[-14, 12, 1], [-8, -14], [el[0] * 0.5, el[1] * 0.5 - 13], [el[0], el[1] - 13], [tip[0] * 0.8, lerp(el[1], tip[1], 0.7) - 8], [tip[0] + 6, tip[1], 1], [el[0] + 6, el[1] + 7], [el[0] * 0.5, el[1] * 0.5 + 10]]), { fill: b, lw: 2.2, edge: 6 });
}
const FEATHER = { grey: ['#c9b48c', '#a98f68', '#8b6f52'], red: ['#c48a5c', '#9c5f40', '#d9b98a'], gold: ['#e8c66c', '#c9973c', '#f1dfa8'] };
/** A living mountain. Origin at the middle of its foot; about 300 wide and 260 high. o: flap, wings (0..1), torn (rock roots below), gold. */
function mountain(c, o = {}) {
  const gold = o.gold, w = o.wings ?? 1, col = gold ? '#c79a3e' : o.col || '#74706a', fe = FEATHER[gold ? 'gold' : o.fe || 'grey'];
  if (w > 0.02) for (const s of [-1, 1]) { c.save(); c.translate(s * 84, -116); c.scale(s * w, w); wing(c, o.flap || 0, fe); c.restore(); }
  if (o.torn) shape(c, curve([[-140, -8, 1], [-112, 26], [-84, 18, 1], [-58, 62], [-30, 34, 1], [2, 82], [34, 36, 1], [62, 58], [92, 16, 1], [118, 24], [140, -8, 1]]), { fill: gold ? '#7d5a26' : '#4f443a', lw: 2.6, edge: 14 });
  shape(c, curve([[-152, 0, 1], [-128, -44], [-96, -84, 1], [-78, -92], [-52, -160, 1], [-34, -178], [-6, -256, 1], [10, -262], [36, -196, 1], [54, -184], [84, -112, 1], [104, -96], [132, -40], [152, 0, 1], [70, 10], [-70, 10]]), { fill: col, lw: 3, edge: 24 });
  shape(c, curve([[-6, -256, 1], [10, -262], [32, -206, 1], [18, -214, 1], [8, -190, 1], [-4, -212, 1], [-20, -194, 1], [-28, -200, 1]]), { fill: gold ? '#fbeebc' : '#e9e2d0', lw: 2, edge: 6 });
  for (const q of [[[-2, -206], [-22, -150], [-14, -96], [-40, -30]], [[14, -196], [28, -140], [18, -84], [44, -24]], [[-60, -140], [-82, -80], [-76, -36]], [[64, -146], [80, -92], [100, -50]], [[-28, -78], [-58, -20]], [[52, -80], [78, -20]]]) { stroke(c, q, 2.2, 'rgba(40,28,22,.5)'); stroke(c, q.map(([x, y]) => [x + 3, y]), 1.2, 'rgba(255,240,210,.22)'); }
  const r = rng(7); for (let i = 0; i < 26; i++) { const x = (r() * 2 - 1) * 126, y = -4 - r() * 58 * (1 - Math.abs(x) / 180), h = 17 + r() * 13; shape(c, curve([[x - h * 0.34, y, 1], [x - h * 0.12, y - h * 0.6], [x, y - h, 1], [x + h * 0.12, y - h * 0.6], [x + h * 0.34, y, 1]]), { fill: gold ? '#7f8a42' : i % 2 ? '#4c6144' : '#3f543d', lw: 1.5, edge: 4 }); }
}
const peak = (c, cam, p, x, y, s, o, l = {}) => stage.draw(c, q => viewer(q, cam)(p), q => { q.translate(x, y); if (o.rot) q.rotate(o.rot); q.scale(s, s); mountain(q, o); }, { halo: 0.75, rgb: '255,214,150', warm: 0.08, ...l });
const flap = (t, o = 0) => Math.sin(t * 3.0 + o) * 0.8 + 0.1;
/** Wind drawn as long painted ribbons. */
const wind = (c, list, t, a) => { c.save(); c.globalAlpha = a; for (const [x, y, l, d] of list) { const q = frac(t * 0.6 + d), P = Array.from({ length: 8 }, (_, i) => [x + (i / 7 - 0.5) * l + (q - 0.5) * 110, y + 11 * Math.sin(i * 0.9 + t * 3 + d * 9)]), A = Math.sin(q * Math.PI); stroke(c, P, 5, `rgba(24,34,46,${0.35 * A})`); stroke(c, P, 3, `rgba(226,232,222,${0.85 * A})`); } c.restore(); };

run('/productions/t4_n05_mainaka/', ({ CUT, word, END }) => {
  const HIT = word(2, 3) - 0.05, HIDE = word(3, 6) - 0.1, SAY = word(5, 3) - 0.1, REST = word(5, 8) - 0.1;

  // 1: a mountain on the wing over a tiny village
  function shot1(c, t, u, L) {
    const cam = { x: 256, y: lerp(16, 0, ss(0, L, u)), z: lerp(1, 1.04, ss(0, L, u)) }, view = viewer(c, cam), f = flap(t), k = ss(-0.6, L, u); day(c);
    view(0.12); N.stars(c, t, 25, 24, 260); glow(c, 380, 560, 360, '255,206,130', 0.5); view(0.25); N.cloud(c, 60, 320, 0.9, t); N.cloud(c, 450, 290, 0.8, t); view(0.3); N.hills(c, 668, '#5d6a74', '#8b8170', 12, 20);
    peak(c, cam, 0.5, lerp(20, 60, k), 590 + 6 * f, 0.24, { flap: flap(t, 2), torn: 1, fe: 'red', col: '#7c6a5c' }, { halo: 0.4 }); peak(c, cam, 0.5, lerp(480, 452, k), 512 - 5 * f, 0.2, { flap: flap(t, 4), torn: 1 }, { halo: 0.4 });
    view(1); V.ground(c, 724, '#6b6a44', '#262a1c'); for (const [x, y, s] of [[60, 748, 0.34], [176, 764, 0.4], [330, 752, 0.36], [430, 776, 0.42]]) at(c, x, y, 0, q => V.house(q, -118, 0), s); for (const [x, h] of [[24, 90], [290, 80], [500, 96]]) V.palm(c, x, 756, h, '#3a4634', t);
    peak(c, cam, 1.1, lerp(232, 268, k), 556 - 9 * f, 0.98, { flap: f, torn: 1, fe: 'red', rot: 0.03 * Math.sin(t * 1.5) });
    view(1.1); const r = rng(12); for (let i = 0; i < 16; i++) { const q = (r() + t * 0.35) % 1; at(c, 150 + r() * 220, 600 + q * 180, t * 3 + i, p => shape(p, curve([[-4, 3, 1], [0, -4, 1], [5, 3, 1]]), { fill: '#5a4c40', lw: 1.2, shade: 0 }), 0.6 + r() * 0.7); } for (const [x, y, s] of [[10, 890, 54], [260, 900, 44], [500, 886, 60]]) N.grass(c, x, y, s, '#222a1c', t, x); N.motes(c, t, 31, 14, [20, 560, 500, 780]); vig(c);
  }

  // 2: its shadow slides over the houses
  function shot2(c, t, u, L) {
    const k = ss(0, L * 0.75, u), cam = { x: lerp(246, 266, k), y: lerp(-10, 0, k), z: 1.03 }, view = viewer(c, cam), fear = ss(0.7, 1.5, u), sh = Math.sin(t * 26) * 1.1 * fear; day(c);
    view(0.12); glow(c, 380, 560, 360, '255,206,130', 0.4); view(0.3); N.hills(c, 610, '#5d6a74', '#8b8170', 12, 20); view(0.6); V.groves(c, 17, -300, 800, 640, 20, '#3d4b38');
    view(1); V.ground(c, 668, '#7d6a48', '#2a231a'); V.house(c, -40, 690, 236, 128); at(c, 440, 684, 0, q => V.house(q, -118, 0), 0.86); V.well(c, 306, 716);
    peak(c, cam, 1, lerp(-40, 262, k), lerp(436, 424, k), 0.76, { flap: flap(t) * 0.6 + 0.3, torn: 1 }, { halo: 0.3 });
    view(1); c.save(); const X = lerp(-240, 256, k), g = c.createRadialGradient(0, 0, 40, 0, 0, 330); g.addColorStop(0, 'rgba(12,14,24,.62)'); g.addColorStop(0.65, 'rgba(12,14,24,.46)'); g.addColorStop(1, 'rgba(12,14,24,0)'); c.translate(X, 720); c.scale(1, 0.55); c.fillStyle = g; c.fillRect(-340, -340, 680, 760); c.restore();
    for (const x of [40, 158, 372]) diya(c, x, 706, 0.8, t * (1 + 2 * fear), x);
    contact(c, 178, 818, 70); contact(c, 270, 822, 44); const look = rad(lerp(2, -20, fear));
    stage.draw(c, q => { viewer(q, cam)(1); q.translate(178 + sh, 816); q.scale(0.96, 0.96); }, q => devotee(q, { hand: [lerp(40, 52, fear), lerp(-70, -92, fear)], hand2: [lerp(34, 44, fear), lerp(-64, -80, fear)], ha: rad(-30), headA: look, blink: blink(t, 2.7), breathe: br(t) * 1.6, braid: Math.sin(t * 1.2) * 1.5 }, () => {}), { halo: 0.85 });
    actor(c, cam, 'villager', 400 - sh, 822, 0.78, { hand: [lerp(50, 70, fear), lerp(-10, -176, fear)], ha: rad(lerp(60, -20, fear)), hand2: [lerp(-50, 40, fear), lerp(0, -150, fear)], ha2: rad(-30), headA: look, wide: 2 * fear, worry: 4 * fear, gazeY: -1.5 * fear, mouth: 0.7 * fear, lean: rad(-7 * fear), hipY: 4 * fear, breathe: br(t) * 1.6 }, { flip: true });
    view(1); const r = rng(4); for (let i = 0; i < 26; i++) { const q = clamp((u - 0.9 - r() * 0.6) / 1.5), x = r() * W; if (q > 0 && q < 1) { c.save(); c.globalAlpha = 0.45 * (1 - q); shape(c, ell(x + (r() - 0.5) * 60 * q, 850 - 90 * q, 10 + 30 * q, 7 + 18 * q), { fill: '#a89674', lw: 0, shade: 0 }); c.restore(); } } view(1.1); for (const [x, y, s] of [[8, 890, 54], [500, 892, 60]]) N.grass(c, x, y, s, '#222a1c', t, x); vig(c);
  }

  // 3: Indra's vajra; the wings become clouds
  function shot3(c, t, u, L) {
    const h = u - (HIT - CUT[2]), cam = { x: lerp(246, 266, ss(0, L, u)), y: 0, z: 1.03 }, view = viewer(c, cam), up = ss(-0.6, -0.1, h), off = i => ss(0.1 + i * 0.18, 0.7 + i * 0.18, h), fall = i => ss(0.3 + i * 0.18, 1.5 + i * 0.18, h); day(c);
    view(0.12); glow(c, 360, 520, 380, '255,206,130', 0.5); view(0.3); N.hills(c, 700, '#5d6a74', '#8b8170', 12, 20); view(0.6); N.cloud(c, 470, 270, 0.9, t);
    [[446, 520, 700, 0.42, 'grey', '#7a746c'], [300, 610, 740, 0.4, 'red', '#7c6a5c'], [404, 690, 792, 0.62, 'grey', '#74706a']].forEach(([x, y0, y1, s, fe, col], i) => {
      const o = off(i), y = lerp(y0, y1, fall(i)) - 6 * flap(t, i) * (1 - fall(i)); peak(c, cam, 1, x, y, s, { flap: flap(t, i * 2) * (1 - o), wings: 1 - o, torn: fall(i) < 0.9, fe, col });
      view(1); if (o > 0.05) { c.save(); c.globalAlpha = o * (1 - 0.55 * ss(1.4, 2.6, h - i * 0.2)); for (const d of [-1, 1]) N.cloud(c, x + d * (110 * s + 60 * o + 14 * h), lerp(y0, y0 - 40, o) - 120 * s, 0.75 * s + 0.35 * o, t); c.restore(); }
      const q = clamp((h - 1.2 - i * 0.18) / 1.2); if (q > 0 && q < 1) for (let j = 0; j < 7; j++) { c.save(); c.globalAlpha = 0.5 * (1 - q); shape(c, ell(x + (j - 3) * 46 * s * (1 + q), y1 + 4 - 20 * q, 16 + 20 * q, 10 + 12 * q), { fill: '#b3a284', lw: 0, shade: 0 }); c.restore(); }
    });
    view(0.9); N.cloud(c, 60, 760, 1.5, t); N.cloud(c, 190, 800, 1.2, t);
    actor(c, cam, 'indra', 116, 796, 1.02, { hand: [lerp(74, 112, up), lerp(-172, -150, up)], ha: rad(lerp(-96, -30, up)), grip: true, hold: q => vajra(q, rad(lerp(-16, 62, up)), 1.35), hand2: [-60, -8], stern: 3, lean: rad(lerp(-4, 7, up)), breathe: br(t), blink: blink(t) }, { rgb: '255,216,140', shadow: 0 });
    const f = ss(-0.05, 0.02, h) * (1 - ss(0.3, 0.8, h)); if (f > 0.01) { view(1); glow(c, 350, 500, 420, '255,240,190', 0.8 * f); c.save(); c.globalAlpha = f; const r = rng(3 + Math.floor(t * 14)); for (const e of [[440, 440], [300, 560], [410, 620]]) { const z = [[272, 482]]; for (let i = 1; i < 7; i++) z.push([lerp(272, e[0], i / 7) + (r() - 0.5) * 26, lerp(482, e[1], i / 7) + (r() - 0.5) * 34]); z.push(e); for (const [w, col] of [[10, 'rgba(255,214,120,.5)'], [4, '#fff6da']]) { c.lineJoin = 'miter'; c.lineWidth = w; c.strokeStyle = col; c.beginPath(); z.forEach((q, i) => i ? c.lineTo(...q) : c.moveTo(...q)); c.stroke(); } } c.restore(); }
    view(1.1); N.cloud(c, 30, 900, 1.5, t); N.cloud(c, 470, 910, 1.4, t); vig(c);
  }

  // 4: the wind carries Mainaka down under the waves
  function shot4(c, t, u, L) {
    const h = HIDE - CUT[3], k = ss(h - 0.7, h + 1.0, u), cam = { x: 256, y: lerp(0, -30, k), z: 1.03 }, view = viewer(c, cam), y = lerp(520, 800, k), SEA = lerp(620, 300, ss(h - 0.4, h + 1.0, u)); day(c);
    view(0.12); glow(c, 380, 500, 340, '255,206,130', 0.5); view(0.25); N.cloud(c, 90, 330, 0.9, t); N.cloud(c, 440, 280, 0.8, t);
    view(1); if (SEA < 610) { M.deep(c, t, { y: SEA }); view(0.8); for (const [x, yy, w, hh, q] of [[30, 890, 260, 220, 2], [500, 900, 260, 260, 4]]) M.rock(c, x, yy, w, hh, q, '#1d3246'); } else M.sea(c, view, t, { horizon: 600, front: 760, n: 5 });
    peak(c, cam, 1, lerp(230, 262, ss(0, h, u)) + 5 * Math.sin(t * 1.4), y - 10 * flap(t) * (1 - k), 0.74, { gold: 1, flap: lerp(flap(t), -0.7, k), torn: 1 - k > 0.2, rot: rad(lerp(8, 0, k)) }, { halo: 1, rgb: '255,220,140' });
    view(1); wind(c, [[180, 420, 260, 0], [330, 470, 240, 0.3], [220, 540, 280, 0.55], [350, 360, 220, 0.8]].map(([x, yy, l, d]) => [x, yy + 150 * k, l, d]), t, 1 - ss(h, h + 0.7, u));
    if (SEA < 610) { view(1); c.save(); c.globalAlpha = 0.3; const g = c.createLinearGradient(0, SEA, 0, 910); g.addColorStop(0, 'rgba(70,130,146,0)'); g.addColorStop(1, '#1d4058'); c.fillStyle = g; c.fillRect(-60, SEA, W + 120, 700); c.restore(); M.waves(c, { y: SEA + 10, amp: 18, len: 104, phase: t * 0.2, a: 'rgba(96,142,152,.75)', b: 'rgba(70,116,134,0)', bottom: SEA + 90 }); for (const [x, s] of [[180, 1], [262, 2], [350, 3]]) M.bubbles(c, x, 700, t, s, 9); for (let i = 0; i < 6; i++) M.fish(c, 520 - ((t * 46 + i * 70) % 620), 520 + (i % 3) * 40 + 6 * Math.sin(t * 2 + i), Math.PI, 0.7, i % 2 ? '#c98a45' : '#5f8a90', t); for (const [x, hh] of [[24, 190], [140, 110], [392, 130], [492, 210]]) M.weed(c, x, 880, hh * k, t, '#27463f'); }
    vig(c);
  }

  // Hanuman in flight: the body leans into the wind, legs trail behind
  const HAN = (c, cam, x, y, s, t, o = {}) => { const f = Math.sin(t * 1.7) * 4; stage.draw(c, q => viewer(q, cam)(1), q => { q.translate(x, y + f); q.rotate(rad(o.tilt ?? 62)); q.scale(s, s); q.translate(0, 230); figure(q, LOOKS.hanuman, { hand: [66, -232], ha: rad(-84), hand2: [-52, -82], ha2: rad(-120), grip2: true, hold2: k => mace(k, rad(-34), 0.9), headA: rad(-44), feet: { near: { x: 14 + 5 * Math.sin(t * 2.2), y: 4, a: rad(38) }, far: { x: -26 - 5 * Math.sin(t * 2.2), y: -14, a: rad(38) } }, tail: Math.sin(t * 2.4), sway: 1.2 * Math.sin(t * 3), smile: 0.8, breathe: br(t), blink: blink(t), ...o.pose }); }, { halo: 1, rgb: '255,206,126', warm: 0.06 }); };
  const moonSea = (c, view, t, u) => { night(c); view(0.12); N.stars(c, t, 35, 80, 470); M.moon(c, 392, 300, 34); view(0.25); N.cloud(c, 110 - u * 14, 330, 0.8, t); N.cloud(c, 470 - u * 14, 430, 0.7, t); };

  // 5: the son of the wind over the moonlit sea
  function shot5(c, t, u, L) {
    const cam = { x: lerp(244, 268, ss(0, L, u)), y: 0, z: 1.03 }, view = viewer(c, cam); moonSea(c, view, t, u * 2); M.sea(c, view, t * 1.5, { horizon: 660, front: 800, n: 6, tone: 1 }); view(0.6); M.moonPath(c, 392, 674, 760, t, 0.5);
    view(1); wind(c, [[150, 430, 240, 0], [120, 560, 280, 0.35], [340, 640, 240, 0.7]], t * 1.4, 0.6); HAN(c, cam, lerp(196, 262, ss(-0.3, L, u)), 520, 1.0, t); view(1.1); M.waves(c, { y: 884, amp: 30, len: 150, phase: t * 0.5, a: '#1b2e46', b: '#0e1a2a' }); vig(c);
  }

  // 6: the golden peak rises, and he touches it with one hand
  function shot6(c, t, u, L) {
    const n = CUT[6] - CUT[5], tap = word(6, 4) - CUT[5], fly = word(6, 8) - CUT[5], cam = u < n ? { x: 256, y: lerp(10, 0, ss(0, n, u)), z: lerp(1.07, 1, ss(0, n, u)) } : { x: 256, y: lerp(-40, 0, ss(fly - 0.4, L - 0.6, u)), z: lerp(1.3, 1, ss(fly - 0.4, L - 0.6, u)) }, view = viewer(c, cam), up = ss(0.0, 1.2, u), r = REST - CUT[5], touch = ss(tap - 0.6, tap + 0.1, u) * (1 - ss(fly - 0.5, fly, u)), go = ss(fly - 0.1, L + 0.2, u); moonSea(c, view, t, u); M.sea(c, view, t, { horizon: 660, front: 760, n: 4, tone: 1 });
    const mx = 344, my = lerp(1040, 838, up); view(1); glow(c, mx, my - 150, 330, '255,214,120', 0.55 * up); peak(c, cam, 1, mx, my, 0.98, { gold: 1, wings: 0.62, flap: 0.5 + 0.12 * Math.sin(t * 1.6) }, { halo: 1, rgb: '255,220,140' });
    HAN(c, cam, lerp(lerp(60, 172, ss(-0.2, r - 0.5, u)) + 74 * touch, 470, go), lerp(lerp(440, 432, up) + 108 * touch, 300, go), 0.72 * (1 - 0.35 * go), t, { tilt: lerp(lerp(56, 42, touch), 58, go), pose: { hand: [lerp(66, 118, touch), lerp(-232, -120, touch)], ha: rad(lerp(-84, 6, touch)), smile: 1, headA: rad(lerp(-44, -22, touch)) } }); if (touch > 0.05) { view(1); glow(c, mx + 2, my - 250, 90, '255,236,180', 0.6 * touch); }
    view(1); for (let i = 0; i < 3; i++) M.waves(c, { y: 800 + i * 34, amp: 20 + i * 4, len: 120 + i * 16, phase: t * (i % 2 ? -0.22 : 0.26) + i * 0.4, a: ['#355371', '#2c4766', '#243c59'][i], b: ['#223852', '#1b2e46', '#14243a'][i], seed: i + 4 }); const q = rng(9); for (let i = 0; i < 40; i++) { const p = (q() + t * 0.5) % 1, x = mx + (q() - 0.5) * 290; c.fillStyle = `rgba(214,226,222,${0.7 * (1 - p) * (0.35 + 0.65 * (1 - ss(1.2, 2.2, u)))})`; c.beginPath(); c.arc(x, 806 - 60 * Math.sin(p * Math.PI) * (0.4 + q()), 2.4, 0, 7); c.fill(); } N.motes(c, t, 95, 22, [180, 480, 500, 800]); vig(c);
  }

  return {
    shots: [{ from: 0, draw: shot1 }, { from: CUT[1], draw: shot2 }, { from: CUT[2], draw: shot3 }, { from: CUT[3], draw: shot4 }, { from: CUT[4], draw: shot5 }, { from: CUT[5], draw: shot6 }],
    phrases: [[0, [0, 3, 6]], [0, [6, 8, 10]], [1, [0, 2, 3]], [1, [3, 5, 9]], [2, [0, 3, 5]], [2, [5, 7, 10]], [3, [0, 1, 3]], [3, [3, 6, 10]], [4, [0, 2, 4]], [4, [4, 5, 8]], [5, [0, 1, 3]], [5, [3, 5, 8]], [5, [8, 9, 11]], [6, [0, 3, 7]], [6, [7, 8, 13]]],
  };
});
