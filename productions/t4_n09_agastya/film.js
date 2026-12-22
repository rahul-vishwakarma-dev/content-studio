// "जब ऋषि पूरा समुद्र पी गए": Agastya drinks the ocean (Mahabharata, Vana Parva 103 to 105).
import { W, clamp, lerp, ss, frac, rad, rng, noise, curve, shape, ell, cubicAt, at } from '/studio/storybook2d/ink.js';
import { glow, silhouette } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import * as A from '/studio/storybook2d/ashram.js';
import { vajra, asura, STAND } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor, contact, stage, S } from '/studio/storybook2d/filmkit.js';

const blink = (t, p = 3.1, o = 0) => frac(t / p + o) > 0.965, br = t => Math.sin(t * 2.1) * 1.2;
const dusk = c => { screen(c); N.sky(c, [[0, '#141d2b'], [0.26, '#26384f'], [0.52, '#56616f'], [0.74, '#a08567'], [0.9, '#cf9f5e'], [1, '#cf9f5e']], -200, W + 400, 760); };
const night = c => { screen(c); N.sky(c, [[0, '#0f1622'], [0.3, '#1a283c'], [0.62, '#33425a'], [1, '#5a6473']], -200, W + 400, 760); };
const vig = c => { screen(c); const g = c.createLinearGradient(0, 780, 0, 910); g.addColorStop(0, 'rgba(8,10,12,0)'); g.addColorStop(1, 'rgba(8,10,12,.75)'); c.fillStyle = g; c.fillRect(0, 770, W, 150); };
/** Hands cupped at the mouth, head tipped back by k. */
const drink = (t, k = 1, o = {}) => ({ hand: [lerp(74, 52, k), lerp(-70, -168, k)], hand2: [lerp(62, 40, k), lerp(-66, -164, k)], ha: rad(lerp(-24, -64, k)), ha2: rad(lerp(-24, -70, k)), headA: rad(-22 * k), lean: rad(-4 * k), mouth: 0.9 * k, lid: 0.7 * k, breathe: br(t), blink: blink(t), sway: Math.sin(t * 1.5) * 0.4, ...o });

run('/productions/t4_n09_agastya/', ({ CUT, word, END }) => {
  const EMPTY = word(0, 7) - 0.1, NIGHT = word(1, 7) - 0.1, SIP = word(3, 7) - 0.25, WIN = word(4, 6) - 0.1, REPLY = word(5, 6) - 0.1;

  // 1: the whole sea pours into one small sage
  function shot1(c, t, u, L) {
    const cam = { x: lerp(262, 250, ss(0, L, u)), y: lerp(6, 0, ss(0, L, u)), z: lerp(1.0, 1.04, ss(0, L, u)) }, view = viewer(c, cam), gone = ss(0.2, EMPTY + 0.5, u), end = ss(EMPTY - 0.35, EMPTY + 0.25, u), down = ss(EMPTY + 0.35, EMPTY + 1.1, u);
    dusk(c); view(0.12); N.stars(c, t, 25, 50, 330); glow(c, 400, 560, 330, '240,190,110', 0.5); N.cloud(c, 96, 300, 0.75, t); N.cloud(c, 420, 408, 0.6, t); view(0.3); N.hills(c, 566, '#4b5a70', '#7a7470', 12, 20);
    view(0.9); M.bed(c, t, 590, { a: '#9a8462', b: '#443828', seed: 5 }); M.sea(c, view, t, { horizon: 574, front: 750, n: 6, level: 1 - gone });
    const P = [[430, 760], [640, 470], [420, 150], [213, 424]], s = 0.8; view(1);
    M.rock(c, 128, 812, 350, 100, 6, '#5a5248'); M.rock(c, -10, 850, 190, 130, 9, '#4a443e');
    actor(c, cam, 'agastya', 160, 722, s, drink(t, 1 - down, { wide: 1.6 * down, worry: 3 * down, smile: 0 }), { rgb: '255,206,136', shadow: 0.7 });
    view(1); if (end < 0.999) { M.stream(c, P, 118, 26, t, { from: 0.985 * end, fishes: [[0.1, 1, 1.25, '#c98a45'], [0.42, -1, 1.1, '#b5563c'], [0.7, 1, 1.0, '#8fa56a']] }); glow(c, 213, 426, 70, '200,226,226', 0.55 * (1 - end)); }
    view(1.1); for (const [x, y, w, h, k] of [[470, 930, 220, 130, 3], [330, 950, 150, 70, 8]]) M.rock(c, x, y, w, h, k, '#26231f'); N.motes(c, t, 31, 14, [20, 420, 500, 760]); vig(c);
  }

  // 2: by day under the waves, by night on the shore
  function shot2a(c, t, u, L) {
    const cam = { x: 256, y: lerp(120, -30, ss(0, L, u)), z: 1.03 }, view = viewer(c, cam); dusk(c); view(0.3); glow(c, 380, 90, 200, '244,206,130', 0.6);
    view(1); M.deep(c, t, { y: 250 }); M.waves(c, { y: 262, amp: 18, len: 104, phase: t * 0.2, a: 'rgba(96,142,152,.9)', b: 'rgba(70,116,134,0)', bottom: 330 });
    view(0.7); for (const [x, y, w, h, k] of [[60, 860, 260, 310, 2], [470, 870, 240, 350, 4]]) M.rock(c, x, y, w, h, k, '#1d3246'); for (let i = 0; i < 5; i++) M.fish(c, 470 - u * (70 + i * 9) - i * 30, 430 + (i % 3) * 26 + 6 * Math.sin(t * 2 + i), Math.PI, 0.6, '#5f8a90', t);
    const k = ss(0, L * 0.85, u), sink = lerp(-190, 0, k); stage.draw(c, q => viewer(q, cam)(1), q => { for (const [x, y, s, d, g] of [[420, 716, 0.66, 0.1, 0.8], [96, 726, 0.72, 0.25, 0.9], [262, 790, 0.95, 0, 1]]) { q.save(); q.translate(x, y + sink * (1 + d) + 4 * Math.sin(t * 1.6 + x)); q.scale(s, s); asura(q, { col: '#16202e', rim: 'rgba(120,170,180,.45)', a1: lerp(0.9, -0.35, k) + 0.08 * Math.sin(t * 2 + x), a2: -0.6 + 0.4 * (1 - k), glare: g, club: x === 262 }); q.restore(); } }, { halo: 0.45, rgb: '120,176,186', warm: 0 });
    view(1); for (const [x, sd] of [[262, 1], [96, 2], [420, 3]]) M.bubbles(c, x, 560, t, sd, 7); M.bed(c, t, 800, { a: '#2d4350', b: '#141f2c', things: false }); for (const [x, h] of [[24, 210], [180, 130], [352, 150], [492, 240]]) M.weed(c, x, 850, h, t, '#27463f'); view(1.15); M.rock(c, 20, 940, 260, 140, 12, '#101a26'); M.rock(c, 500, 940, 220, 110, 14, '#101a26'); N.motes(c, t, 44, 26, [10, 300, 500, 860], '190,226,220'); vig(c);
  }
  function shot2b(c, t, u, L) {
    const cam = { x: lerp(262, 246, ss(0, L, u)), y: 0, z: 1.02 }, view = viewer(c, cam), out = ss(L * 0.52, L * 0.6, u), on = 1 - out; night(c);
    view(0.12); N.stars(c, t, 35, 90, 460); M.moon(c, 396, 300, 32); N.cloud(c, 150, 330, 0.7, t); view(0.3); N.hills(c, 560, '#2a374b', '#3c4552', 22, 18); M.sea(c, view, t, { horizon: 572, front: 660, n: 4, tone: 2 }); view(0.6); M.moonPath(c, 398, 584, 668, t, 0.4);
    view(1); V.ground(c, 676, '#4d4a42', '#1c1b1a'); A.hut(c, 118, 716, 0.98, on); c.save(); c.globalAlpha = on; glow(c, 118, 700, 260, '255,184,92', 0.32); c.restore();
    const k = ss(0, L, u); stage.draw(c, q => viewer(q, cam)(1), q => { for (const [x, y, s, g] of [[470, 720, 0.62, 0.8], [342, 746, 0.86, 1]]) { q.save(); q.translate(x - 46 * k, y + 5 * Math.abs(Math.sin(t * 3.4 + x))); q.scale(s, s); q.rotate(0.03 * Math.sin(t * 3.4 + x)); asura(q, { col: '#14131b', rim: 'rgba(150,160,180,.4)', a1: 0.95 + 0.12 * Math.sin(t * 2.6 + x), a2: -0.3, glare: g }); q.restore(); } }, { halo: 0.5, rgb: '150,166,196', warm: 0 });
    view(1); for (const [x, y, s] of [[20, 780, 34], [230, 772, 26], [470, 800, 40]]) N.grass(c, x, y, s, '#232b22', t, x); if (out > 0) for (let i = 0; i < 4; i++) { const q = clamp((u - L * 0.55) / 1.4 - i * 0.12); if (q > 0 && q < 1) { c.save(); c.globalAlpha = (1 - q) * 0.4; shape(c, ell(118 + 10 * Math.sin(q * 6 + i), 640 - q * 120, 9 + q * 20), { fill: '#8d8a88', lw: 0, shade: 0 }); c.restore(); } } vig(c);
  }

  // 3: tall gods bow to a small sage
  const forest = (c, view, t) => { screen(c); N.sky(c, [[0, '#17222d'], [0.35, '#33473f'], [0.7, '#87855c'], [1, '#b99a5e']]); view(0.2); glow(c, 300, 480, 300, '240,204,130', 0.4); view(0.35); A.trunks(c, 3, 610, [[30, 34, 10], [120, 26, -6], [206, 30, 8], [330, 28, -8], [430, 36, 6]], '#4a5a50'); V.haze(c, 430, 640, '214,190,130', 0.3); view(0.6); A.trunks(c, 5, 636, [[-30, 58, 14], [250, 44, -8], [500, 66, -12]], '#3d4238'); V.groves(c, 17, -300, 800, 628, 22, '#34422f'); };
  function shot3(c, t, u, L) {
    const cam = { x: lerp(248, 262, ss(0, L, u)), y: 0, z: lerp(1, 1.03, ss(0, L, u)) }, view = viewer(c, cam), k = ss(0.1, 1.0, u); forest(c, view, t);
    view(0.85); A.hut(c, 420, 664, 1.0); view(1); V.ground(c, 652, '#6a6040', '#26241a');
    const bowed = (d, o = {}) => ({ hand: [lerp(70, 66, k), lerp(-40, -112, k)], hand2: [lerp(50, 60, k), lerp(-40, -110, k)], ha: rad(lerp(20, -78, k)), ha2: rad(lerp(20, -80, k)), lean: rad(20 * ss(0.3 + d, 1.3 + d, u) + 0.6 * Math.sin(t * 1.6 + d * 9)), headA: rad(10 * ss(0.4 + d, 1.3 + d, u)), lid: 0.6 * k, worry: 2.5, breathe: br(t + d), blink: blink(t, 2.7, d), ...o });
    actor(c, cam, 'varuna', 44, 706, 0.74, bowed(0.3)); actor(c, cam, 'agni', 118, 726, 0.76, bowed(0.15)); actor(c, cam, 'indra', 202, 748, 0.8, bowed(0));
    actor(c, cam, 'agastya', 408, 762, 0.84, { sit: 1, hand: [lerp(58, 82, ss(0.6, 1.5, u)), lerp(-30, -112, ss(0.6, 1.5, u))], ha: rad(lerp(150, -84, ss(0.6, 1.5, u))), hand2: [-44, -8], ha2: rad(30), headA: rad(-4), smile: 0.6, breathe: br(t), blink: blink(t, 3.3, 0.4) }, { flip: true, rgb: '255,206,136' });
    view(1); A.fire(c, 292, 812, 0.62, t); view(1.1); for (const [x, y, s] of [[10, 860, 60], [90, 880, 50], [500, 870, 66]]) N.grass(c, x, y, s, '#1f2a1c', t, x); N.motes(c, t, 51, 20, [20, 380, 500, 760]); vig(c);
  }

  // 4: the waves fold into his palm, then he drinks
  function shot4(c, t, u, L) {
    const cut = SIP - CUT[3], cam = { x: 256, y: 0, z: lerp(1, 1.05, ss(0, L, u)) }, view = viewer(c, cam), k = ss(cut - 0.1, cut + 0.55, u), PX = lerp(352, 262, k), PY = lerp(520, 442, k), all = ss(0.1, cut + 0.1, u); dusk(c);
    view(0.12); N.stars(c, t, 25, 50, 330); glow(c, 380, 560, 330, '240,190,110', 0.5); N.cloud(c, 420, 330, 0.75, t); view(0.3); N.hills(c, 566, '#4b5a70', '#7a7470', 12, 20); view(0.9); M.bed(c, t, 588, { a: '#9a8462', b: '#443828', seed: 5 });
    const wet = 1 - ss(cut * 0.62, cut * 1.0, u); M.sea(c, view, t, { horizon: 574, front: 750, n: 6, level: 1 - ss(0.1, cut * 0.92, u) }); view(1);
    M.stream(c, [[470, 800], [580, 560], [450, 380], [PX + 6, PY - 30]], 112, 20, t, { from: 0.985 * (1 - wet), to: ss(-0.25, 0.3, u), fishes: [[0.1, 1, 1.2, '#c98a45'], [0.5, -1, 1, '#b5563c']] });
    const orb = q => { const g = 1 - 0.9 * ss(cut + 0.5, L - 0.1, u), r = (10 + 32 * all) * g; if (r < 3) return; glow(q, 0, -r, r * 4, '150,206,220', 0.55); shape(q, ell(0, -r * 0.8, r, r * 0.92), { fill: '#3f6c8c', lw: 2.4, edge: 10, shadeCol: '14,24,40', line: '#16202e' }); q.save(); q.clip(ell(0, -r * 0.8, r, r * 0.92)); for (let i = 0; i < 4; i++) M.waves(q, { y: -r * 1.2 + i * r * 0.44, amp: r * 0.2, len: r * 0.8, phase: t * 1.3 * (i % 2 ? 1 : -1) + i * 0.4, a: '#5a8aa2', b: '#2c4c6c', seed: i, bottom: r, x0: -r * 1.2, x1: r * 1.2 }); q.restore(); };
    const s = 1.4, hx = (PX - 128) / s, hy = (PY - 902) / s + STAND; // palm in torso space
    actor(c, cam, 'agastya', 128, 902, s, { hand: [hx, hy], ha: rad(lerp(-6, -34, k)), hold: q => at(q, 4, -6, 0, orb), hand2: [lerp(-60, 46, k), lerp(-10, -150, k)], ha2: rad(lerp(100, -50, k)), headA: rad(lerp(4, -14, k)), lid: lerp(0.4, 0.8, k), mouth: 0.8 * k, gazeY: lerp(1, 0, k), smile: 0.4 * (1 - k), breathe: br(t), blink: blink(t, 3.7) }, { rgb: '255,206,136', shadow: 0 });
    view(1); for (let i = 0; i < 22; i++) { const q = frac(i * 0.381 + t * 0.9), r = 210 * (1 - q), a = i * 2.4 + q * 3; if (k < 0.2) shape(c, ell(PX + Math.cos(a) * r * 1.2, PY - 20 + Math.sin(a) * r * 0.7, 1.5 + 3 * (1 - q)), { fill: '#c9d8d2', lw: 1, shade: 0, line: 'rgba(22,32,46,.7)' }); }
    view(1.1); M.rock(c, 60, 960, 420, 120, 6, '#2b2723'); vig(c);
  }

  // 5: nowhere left to hide
  function shot5(c, t, u, L) {
    const win = WIN - CUT[4], k = ss(win - 0.35, win + 0.5, u), cam = { x: lerp(310, 236, ss(win - 0.6, win + 0.7, u)), y: 0, z: 1.03 }, view = viewer(c, cam), hit = u - win - 0.75; dusk(c);
    view(0.12); N.stars(c, t, 25, 40, 330); glow(c, 120, 500, 420, '255,214,140', 0.55); view(0.3); N.hills(c, 566, '#6b6a6c', '#8f8068', 12, 26); view(0.6); M.rock(c, 60, 640, 260, 90, 5, '#7a6b54'); M.rock(c, 540, 640, 300, 130, 8, '#6f624e'); view(1); M.bed(c, t, 616, { a: '#a48d68', b: '#4a3d2c', seed: 9 });
    const fall = q => ss(0.05 + q, 0.6 + q, hit); stage.draw(c, q => viewer(q, cam)(1), q => { for (const [x, y, s, d] of [[508, 706, 0.6, 0.25], [330, 712, 0.62, 0.1], [428, 764, 0.86, 0]]) { const f = fall(d); if (f > 0.99) continue; q.save(); q.globalAlpha = 1 - f; q.translate(x + 44 * k + 70 * f + 3 * Math.sin(t * 13 + x) * (1 - k), y); q.scale(s, s * (1 - 0.35 * f)); q.rotate(0.12 * k + 0.5 * f); asura(q, { col: '#231d26', rim: 'rgba(220,180,130,.55)', a1: lerp(0.2, 0.75, k), a2: -0.7, glare: 1, club: x === 428 }); q.restore(); } }, { halo: 0.7, rgb: '255,214,150', warm: 0.05 });
    view(1); if (hit > 0) for (let i = 0; i < 60; i++) { const q = clamp((hit - (i % 10) * 0.035) / 1.3); if (q <= 0 || q >= 1) continue; const x = 350 + (i * 47) % 200 + q * 90, y = 740 - (i * 83) % 260 - q * 60; c.fillStyle = `rgba(${i % 3 ? '44,34,38' : '255,170,90'},${0.85 * (1 - q)})`; c.beginPath(); c.arc(x, y, 3.4 * (1 - q * 0.5), 0, 7); c.fill(); }
    const step = lerp(-250, 0, k), walk = (d, z = 1) => { const f = Math.sin(u * 8 + d) * (1 - ss(win + 0.3, win + 0.6, u)); return { feet: { near: { x: 26 + 24 * f, y: -5 * Math.max(0, f), a: 0 }, far: { x: -24 - 22 * f, y: -5 * Math.max(0, -f), a: 0 } }, stern: 3, breathe: br(t + d), blink: blink(t, 2.9, d) }; }, up = ss(win + 0.35, win + 0.75, u);
    if (step > -245) { actor(c, cam, 'varuna', 40 + step, 716, 0.74, { ...walk(1), hand: [104, -92], ha: rad(-10) }); actor(c, cam, 'agni', 104 + step, 736, 0.77, { ...walk(2), hand: [106, -104], ha: rad(-14) }); actor(c, cam, 'indra', 188 + step, 764, 0.84, { ...walk(0), hand: [lerp(84, 110, up), lerp(-150, -128, up)], up: 0, ha: rad(lerp(-80, -8, up)), grip: true, hold: q => vajra(q, rad(lerp(8, 80, up)), 1.05), lean: rad(6 * up) }); }
    if (hit > -0.1 && hit < 0.7) { const f = Math.exp(-Math.max(0, hit) * 5) * ss(-0.1, 0, hit); view(1); glow(c, 340, 560, 330, '255,240,190', 0.9 * f); const z = [[292, 488]]; for (let i = 1; i < 7; i++) z.push([292 + i * 32, 488 + i * 12 + (i % 2 ? -26 : 22) + i * 6, 1]); c.save(); c.globalAlpha = f; c.lineJoin = 'miter'; for (const [w, col] of [[11, 'rgba(255,214,120,.6)'], [4.5, '#fff6da']]) { c.lineWidth = w; c.strokeStyle = col; c.beginPath(); z.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.stroke(); } c.restore(); }
    view(1.1); M.coral(c, 470, 890, 1.6, '#5c2f2c'); M.rock(c, 20, 930, 240, 100, 12, '#2b241c'); vig(c);
  }

  // 6: "give it back" ... "it is digested"
  function shot6(c, t, u, L) {
    const cam = { x: 256, y: lerp(-22, 0, ss(0, L, u)), z: lerp(1.12, 1.0, ss(0, L, u)) }, view = viewer(c, cam), r = REPLY - CUT[5], k = ss(r - 0.1, r + 0.5, u), pat = Math.max(0, Math.sin((u - r) * 6.2)) * ss(r + 0.5, r + 0.8, u) * (1 - ss(r + 2.4, r + 2.9, u)), ask = 1 - ss(r, r + 0.4, u); dusk(c);
    view(0.12); N.stars(c, t, 25, 50, 330); glow(c, 300, 560, 380, '244,196,116', 0.5); N.cloud(c, 110, 320, 0.75, t); N.cloud(c, 430, 290, 0.6, t); view(0.3); N.hills(c, 566, '#5b6472', '#86796a', 12, 22); view(0.55); M.rock(c, 300, 628, 190, 60, 5, '#7a6b54'); at(c, 214, 628, 0.22, q => { shape(q, curve([[-62, -22, 1], [-40, 2], [40, 2], [66, -26, 1], [40, -16], [-38, -14]]), { fill: '#6b4a30', lw: 2, edge: 6 }); shape(q, curve([[-3, -14, 1], [3, -14, 1], [2, -84, 1], [-2, -84, 1]]), { fill: '#6b4a30', lw: 1.5, shade: 0 }); shape(q, curve([[4, -80, 1], [34, -52], [8, -26, 1]]), { fill: '#b7a071', lw: 1.6, edge: 5 }); }, 0.8);
    view(1); M.bed(c, t, 640, { a: '#a48d68', b: '#4a3d2c', seed: 5 }); const w = 2.4 * k, god = (d, o = {}) => ({ lean: rad(lerp(7, -3, k)), wide: w, worry: 3 * k, mouth: 0.85 * ss(r + 1.2 + d, r + 1.5 + d, u), hand: [lerp(96, 74, k), lerp(-70, -26, k)], ha: rad(lerp(-4, 50, k)), hand2: [-50, 4], breathe: br(t + d), blink: k < 0.5 && blink(t, 2.9, d), headA: rad(lerp(4, -3, k)), ...o });
    actor(c, cam, 'varuna', 44, 728, 0.72, god(0.4)); actor(c, cam, 'agni', 118, 746, 0.75, god(0.2)); actor(c, cam, 'indra', 202, 768, 0.8, god(0, { hand2: [lerp(78, 30, k), lerp(-52, -20, k)] }));
    actor(c, cam, 'agastya', 392, 780, 0.92, { hand: [44 + 5 * pat, lerp(-20, -38, k) - 2 * pat], ha: rad(196), hand2: [-58, 0], smile: k, lid: 0.5 * k, headA: rad(lerp(6, -5, k)), breathe: br(t) * 1.4, blink: blink(t, 2.8, 0.3), hipY: -2 * pat }, { flip: true, rgb: '255,206,136' });
    view(1); at(c, 300, 806, 0, q => M.fish(q, 0, 0, Math.sin(t * 8) * 0.25, 0.9, '#c98a45', t)); view(1.1); M.coral(c, 24, 890, 1.5, '#5c2f2c'); M.rock(c, 500, 940, 240, 100, 12, '#2b241c'); N.motes(c, t, 95, 18, [0, 420, 520, 780]); vig(c);
  }

  // 7: ages later Ganga comes down and the sea is whole again
  function shot7(c, t, u, L) {
    const cam = { x: 256, y: lerp(26, 0, ss(0, L, u)), z: lerp(1.1, 1, ss(0, L, u)) }, view = viewer(c, cam), fall = ss(-0.15, 0.75, u), fill = ss(0.5, Math.min(L - 1.2, 3.6), u);
    screen(c); N.sky(c, [[0, '#25405c'], [0.3, '#4f7288'], [0.58, '#a39c86'], [0.8, '#dcae6c'], [1, '#e8c280']], -200, W + 400, 760); view(0.12); glow(c, 330, 120, 330, '236,244,240', 0.7); glow(c, 120, 560, 330, '255,214,140', 0.5 + 0.3 * fill); view(0.3); N.hills(c, 566, '#5f7280', '#93836c', 12, 24);
    view(0.9); M.bed(c, t, 590, { a: '#a48d68', b: '#4a3d2c', seed: 5 }); M.sea(c, view, t, { horizon: 574, front: 750, n: 6, level: fill }); view(1);
    M.stream(c, [[372, 20], [300, 190], [392, 380], [330, 690]], 54, 150, t, { to: Math.max(0.02, fall) }); if (fall > 0.9) { glow(c, 330, 690, 150, '226,240,236', 0.6); const r = rng(6); for (let i = 0; i < 60; i++) { const q = frac(r() + t * 0.9), a = r() * Math.PI; shape(c, ell(330 + Math.cos(a) * 130 * q, 706 - Math.sin(a) * 110 * Math.sin(q * Math.PI), 1.6 + r() * 4 * (1 - q)), { fill: '#dfeae4', lw: 0.9, shade: 0, line: 'rgba(22,32,46,.5)' }); } }
    for (const [x, y, s] of [[300, 70, 1.1], [430, 84, 1.0], [366, 46, 1.3]]) N.cloud(c, x, y, s, t);
    if (fill > 0.6) for (let i = 0; i < 3; i++) { const q = frac(t * 0.42 + i / 3), x = lerp(210, 470, (i * 0.37) % 1) + 60 * q, y = 770 - 80 * Math.sin(q * Math.PI); if (q < 0.96) M.fish(c, x, y, lerp(-0.9, 0.9, q), 1.1, ['#c98a45', '#b5563c', '#8fa56a'][i], t); }
    view(1); M.rock(c, 96, 850, 330, 110, 6, '#5a5248'); actor(c, cam, 'agastya', 104, 776, 0.86, { hand: [66, -108], ha: rad(-78), hand2: [60, -106], ha2: rad(-80), headA: rad(-9), smile: 1, breathe: br(t), blink: blink(t, 3.1, 0.3) }, { rgb: '255,226,160' });
    view(1.1); M.rock(c, 500, 960, 240, 110, 3, '#2b2723'); N.motes(c, t, 95, 20, [0, 300, 520, 780]); vig(c);
  }

  return {
    shots: [{ from: 0, draw: shot1 }, { from: CUT[1], draw: shot2a }, { from: NIGHT, draw: shot2b }, { from: CUT[2], draw: shot3 }, { from: CUT[3], draw: shot4 }, { from: CUT[4], draw: shot5 }, { from: CUT[5], draw: shot6 }, { from: CUT[6], draw: shot7 }],
    phrases: [[0, [0, 3, 7]], [0, [7, 9, 12]], [1, [0, 4, 7]], [1, [7, 9, 12]], [2, [0, 3, 7]], [3, [0, 4, 7]], [3, [7, 8, 10]], [4, [0, 3, 6]], [4, [6, 9, 12]], [5, [0, 2, 6]], [5, [6, 8, 12]], [6, [0, 2, 7]], [6, [7, 8, 12]]],
  };
});
