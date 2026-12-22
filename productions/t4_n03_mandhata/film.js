// "जब एक राजा ने बच्चे को जन्म दिया": King Yuvanashva and Mandhata (Mahabharata, Vana Parva 126). The birth is only light.
import { W, TAU, clamp, lerp, ss, frac, rad, curve, shape, limb, rng, at, cubicAt } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import * as A from '/studio/storybook2d/ashram.js';
import { boy } from '/studio/storybook2d/puppets.js';
import { newborn } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor, contact, stage } from '/studio/storybook2d/filmkit.js';

const blink = (t, p = 3.1, o = 0) => frac(t / p + o) > 0.965, br = t => Math.sin(t * 2.1) * 1.2;
const vig = c => { screen(c); const g = c.createLinearGradient(0, 780, 0, 910); g.addColorStop(0, 'rgba(8,10,12,0)'); g.addColorStop(1, 'rgba(8,10,12,.75)'); c.fillStyle = g; c.fillRect(0, 770, W, 150); };
/** Moonlit forest hermitage. */
function grove(c, view, t, { moonAt = 392, hutX = 96 } = {}) {
  screen(c); N.sky(c, [[0, '#0f1723'], [0.3, '#1b2b3d'], [0.62, '#38504f'], [1, '#6f7358']]); view(0.12); N.stars(c, t, 35, 70, 420); if (moonAt) M.moon(c, moonAt, 268, 27); view(0.2); glow(c, 256, 540, 330, '170,190,150', 0.26); N.cloud(c, 190, 300, 0.6, t);
  view(0.35); A.trunks(c, 3, 610, [[-10, 34, 10], [70, 26, -6], [168, 24, 8], [452, 34, -8], [520, 36, 6]], '#33463f'); V.haze(c, 430, 640, '170,180,140', 0.22); view(0.6); A.trunks(c, 5, 636, [[-44, 58, 14], [494, 62, -10]], '#262e29'); V.groves(c, 17, -300, 800, 628, 22, '#25332a'); view(0.85); if (hutX !== null) A.hut(c, hutX, 660, 0.95, 0.85); view(1); V.ground(c, 652, '#4f4b35', '#1c1c16');
}
/** Gold chant motes circling a point; pull (0..1) gathers them into it. */
function chant(c, x, y, t, n, pull = 0, R = 120) { const r = rng(17); for (let i = 0; i < n; i++) { const a = r() * TAU + t * (0.35 + r() * 0.5), q = R * (0.3 + 0.7 * r()) * (1 - pull), X = x + Math.cos(a) * q, Y = y + Math.sin(a) * q * 0.62, s = (1.4 + r() * 2) * (1 - 0.4 * pull), k = 0.55 + 0.45 * Math.sin(t * 3 + i); glow(c, X, Y, s * 6, '255,208,110', 0.75 * k); c.fillStyle = `rgba(255,232,168,${0.95 * k})`; c.beginPath(); c.arc(X, Y, s, 0, TAU); c.fill(); } }
const rays = (c, x, y, r, t, a) => { c.save(); c.globalCompositeOperation = 'screen'; c.translate(x, y); for (let i = 0; i < 16; i++) { c.rotate(TAU / 16); const l = r * (0.75 + 0.25 * Math.sin(t * 1.4 + i * 2.1)), g = c.createLinearGradient(0, 0, 0, -l); g.addColorStop(0, `rgba(255,222,140,${0.36 * a})`); g.addColorStop(1, 'rgba(255,210,120,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(-3, 0); c.lineTo(3, 0); c.lineTo(l * 0.1, -l); c.lineTo(-l * 0.1, -l); c.fill(); } c.restore(); };
/** The young prince (the seated boy in royal silk). He faces left unless flipped. */
function child(c, cam, x, y, s, P, flip = false, a = 1) { c.save(); c.globalAlpha = a; stage.draw(c, k => { viewer(k, cam)(1); k.translate(x, y); k.scale(flip ? -s : s, s); }, k => boy(k, { fig: false, cloth: '#d9a441', ...P }), { halo: 1, rgb: '255,214,136', warm: 0.12, cool: 0 }); c.restore(); }

run('/productions/t4_n03_mandhata/', ({ CUT, word, END }) => {
  const DRINK = word(2, 7) - 0.1, LIGHT = word(3, 6) - 0.15, INDRA = word(4, 4) - 0.25, GIVE = word(4, 6), NAME = word(5, 5) - 0.1;

  function shot1(c, t, u, L) { // the king, and what is in his arms
    const cam = { x: lerp(256, 270, ss(0, L, u)), y: lerp(0, -8, ss(0, L, u)), z: lerp(1.0, 1.05, ss(0, L, u)) }, view = viewer(c, cam), sw = Math.sin(t * 1.7) * 3; grove(c, view, t, { moonAt: 420, hutX: null });
    view(0.85); A.hut(c, 470, 668, 0.9, 0.8); view(1); const s = 1.46, x = 222, y = 926, bx = x + 26 * s, by = y - (200 + 62) * s; rays(c, bx, by, 330, t, 0.8); glow(c, bx, by, 330, '255,196,100', 0.6);
    actor(c, cam, 'king', x, y, s, { hand: [-6 + sw * 0.5, -50 + sw * 0.4], ha: rad(188), hand2: [66 + sw * 0.5, -50 + sw * 0.4], ha2: rad(-28), up2: 0, hold: q => at(q, 40, -14, rad(-7 + sw * 0.6), newborn, 1.12), headA: rad(lerp(8, 17, ss(0.2, 1.3, u))), lid: lerp(-0.2, 0.55, ss(0.3, 1.2, u)), wide: 1.4 * (1 - ss(0.9, 1.6, u)), worry: 3, smile: ss(1.3, 2.1, u), gazeY: 1.6, breathe: br(t), blink: blink(t, 2.4, 0.2), sway: sw * 0.2 }, { rgb: '255,206,126', shadow: 0, warm: 0.3 });
    view(1); glow(c, bx + 26, by + 6, 120, '255,220,140', 0.34); chant(c, bx, by, t, 22, 0, 200); view(1.1); N.motes(c, t, 31, 18, [20, 380, 500, 780], '255,220,140'); vig(c);
  }
  function shot2(c, t, u, L) { // charged water, sleeping sages
    const cam = { x: lerp(222, 262, ss(0, L * 0.7, u)), y: 0, z: lerp(1.02, 1.07, ss(0, L, u)) }, view = viewer(c, cam); grove(c, view, t);
    const nod = d => ({ sit: 1, headA: rad(19 + 2.5 * Math.sin(t * 1.1 + d)), blink: true, lean: rad(4 + 1.2 * Math.sin(t * 1.1 + d)), breathe: 2.2 * Math.sin(t * 1.1 + d), hand: [44, -14], ha: rad(170), hand2: [-30, -12], ha2: rad(20) });
    actor(c, cam, 'sage', 92, 742, 0.84, nod(0)); actor(c, cam, 'sage', 428, 736, 0.8, nod(1.6), { flip: true }); view(1); V.plinth(c, 180, 340, 752, 0);
    shape(c, curve([[216, 734, 1], [226, 722], [262, 718], [298, 722], [306, 734, 1], [300, 762, 1], [262, 768], [222, 762, 1]]), { fill: '#a8332a', lw: 2.2, edge: 8 }); // the queen's red silk
    rays(c, 260, 690, 200, t, 0.7); A.jar(c, 260, 736, 1.12, t, 1.1); chant(c, 260, 672, t, 34, 0, 150); view(1); for (const [x, i] of [[192, 3], [330, 9]]) { glow(c, x, 750, 40, '255,190,96', 0.3); }
    view(1.1); for (const [x, y, s] of [[10, 870, 60], [500, 872, 66], [420, 884, 44]]) N.grass(c, x, y, s, '#18221a', t, x); N.motes(c, t, 51, 14, [20, 380, 500, 760], '255,220,140'); vig(c);
  }
  function shot3(c, t, u, L) { // thirsty, he drinks the wrong water
    const d = DRINK - CUT[2], cam = { x: lerp(250, 238, ss(0, L, u)), y: lerp(0, -14, ss(0, L, u)), z: lerp(1.0, 1.05, ss(0, L, u)) }, view = viewer(c, cam), come = ss(0, 1.0, u), lift = ss(d - 0.9, d, u); grove(c, view, t, { moonAt: 398, hutX: 440 });
    const nod = { sit: 1, headA: rad(20), blink: true, lean: rad(4), breathe: 2.2 * Math.sin(t * 1.1), hand: [44, -14], ha: rad(170), hand2: [-30, -12], ha2: rad(20) }; actor(c, cam, 'sage', 436, 718, 0.6, nod, { flip: true, halo: 0.5 });
    view(1); V.plinth(c, 268, 400, 760, 0); if (lift < 0.02) A.jar(c, 326, 744, 0.92, t, 1);
    const f = Math.sin(u * 8) * (1 - ss(0.75, 1.05, u)), x = lerp(60, 196, come), y = 786, s = 0.98, grab = ss(0.9, d - 0.9, u), jx = (326 - x) / s, jy = (744 - y) / s + 200, hx = lerp(lerp(34, jx - 26, grab), 60, lift), hy = lerp(lerp(-126, jy - 26, grab), -150, lift);
    actor(c, cam, 'king', x, y, s, { hand: [hx, hy], hand2: [lerp(-60, 50, lift), lerp(0, -132, lift)], ha: rad(lerp(lerp(-150, 0, grab), -14, lift)), ha2: rad(lerp(80, -20, lift)), grip2: lift > 0.5, hold: lift >= 0.02 ? q => { glow(q, 14, -10, 90, '255,214,130', 0.5); at(q, 14 + 4 * lift, 26 - 22 * lift, rad(-88 * ss(0.5, 1, lift)), A.jarBody, 0.9); } : null, lean: rad(lerp(9 * grab, -5, lift)), headA: rad(lerp(8, -20, lift)), mouth: lerp(0.4, 0.9, lift), lid: lerp(0.3, 0.9, lift), worry: 3 * (1 - lift), breathe: br(t * 1.4), blink: blink(t, 2.9), feet: { near: { x: 26 + 26 * f, y: -6 * Math.max(0, f), a: 0 }, far: { x: -24 - 24 * f, y: -6 * Math.max(0, -f), a: 0 } } }, { rgb: lift > 0.5 ? '255,212,136' : '190,204,206' });
    view(1); const p = ss(d, L, u); if (lift < 0.5) chant(c, 326, 690, t, 24, 0, 110); else { chant(c, x + 40, y - 330, t, 24, 0.75 * p, 130); glow(c, x + 6, y - 260, 170, '255,206,110', 0.55 * p); }
    view(1.1); for (const [q, w, k] of [[480, 880, 60], [30, 884, 54]]) N.grass(c, q, w, k, '#18221a', t, q); N.motes(c, t, 61, 14, [20, 380, 500, 760], '255,220,140'); vig(c);
  }
  const court = (c, view, t) => { A.hall(c, view, t, { floor: 690 }); };
  const kingSits = (t, o = {}) => ({ sit: 1, hand: [66, -16], ha: rad(150), hand2: [-56, -12], ha2: rad(60), breathe: br(t), blink: blink(t), ...o });
  function shot4(c, t, u, L) { // light opens at his left side
    const q = LIGHT - CUT[3], k = ss(q - 0.7, q + 0.4, u), show = ss(q + 0.1, q + 0.9, u), cam = { x: lerp(246, 262, ss(0, L, u)), y: 0, z: lerp(1.0, 1.04, ss(0, L, u)) }, view = viewer(c, cam); court(c, view, t); view(1); A.throne(c, 204, 768, 300); A.lampStand(c, 34, 806, 190, t, 3);
    actor(c, cam, 'king', 196, 764, 1.0, kingSits(t, { headA: rad(lerp(-5, 13, ss(q - 0.2, q + 0.5, u))), wide: 2 * k, worry: 3 * k, gazeY: k, smile: ss(q + 0.9, q + 1.5, u), hand: [lerp(66, 96, show), lerp(-16, -46, show)], ha: rad(lerp(150, -10, show)) }), { rgb: '255,206,126', warm: 0.26 });
    view(1); const X = 372, Y = 700; rays(c, lerp(262, X, k), Y, 300 * k, t, k); glow(c, lerp(262, X, k), Y, 60 + 230 * k, '255,212,120', 0.9 * k); if (show > 0) { contact(c, X, 786, 70 * show, 0.5); child(c, cam, X, lerp(770, 784, show), 0.98 * lerp(0.7, 1, show), { headA: rad(4 + 2 * Math.sin(t * 1.4)), hand: [-34, -46 - 12 * show], palm: 1, breathe: br(t), blink: show < 0.8 || blink(t, 2.3) }, false, show); }
    view(1); glow(c, X, Y, 150, '255,236,176', 0.95 * k * (1 - 0.8 * show)); chant(c, X, Y - 10, t, Math.round(26 * k), 0, 130); view(1.1); N.motes(c, t, 71, 16, [20, 400, 500, 780], '255,220,140'); vig(c);
  }
  function shot5(c, t, u, L) { // who will feed him? Indra gives his finger
    const q = INDRA - CUT[4], g = ss(GIVE - CUT[4], GIVE - CUT[4] + 0.6, u), come = ss(q - 0.1, q + 0.8, u), cam = { x: lerp(250, 270, ss(q, L, u)), y: lerp(0, -40, ss(q + 0.4, L, u)), z: lerp(1.0, 1.16, ss(q + 0.4, L, u)) }, view = viewer(c, cam); court(c, view, t); view(1); A.lampStand(c, 26, 800, 190, t, 3);
    actor(c, cam, 'king', 112, 776, 0.92, { sit: 1, hand: [lerp(74, 60, g), lerp(-60, -26, g)], ha: rad(lerp(-40, 150, g)), hand2: [-56, -12], ha2: rad(60), headA: rad(8 - 6 * come), worry: 4 * (1 - g), mouth: 0.8 * ss(0.3, 0.6, u) * (1 - ss(q - 0.6, q - 0.3, u)) * (0.6 + 0.4 * Math.sin(t * 15)), wide: 1.4 * come * (1 - g), smile: g, breathe: br(t), blink: blink(t, 2.7) }, { rgb: '255,206,126' });
    const s = 0.92, x = 420, y = 796, cy = 790, cx = 252, FX = 274, FY = cy - 78; view(1); rays(c, x - 10, 650, 330 * come, t, come * (1 - 0.6 * g)); glow(c, x, 650, 300, '255,222,140', 0.6 * come);
    if (come > 0.01) { c.save(); c.globalAlpha = come; const hx = lerp(70, (x - (FX + 34)) / s, g), hy = lerp(-40, (FY - 2 - y) / s + 40, g); actor(c, cam, 'indra', x, y - 26 * (1 - come), s, { sit: 1, lean: rad(13 * g), hand: [hx * Math.cos(rad(13 * g)) + (hy) * Math.sin(rad(13 * g)), hy * Math.cos(rad(13 * g)) - hx * Math.sin(rad(13 * g))], ha: rad(lerp(20, -10, g)), grip: g > 0.3, hold: g > 0.3 ? k => { k.save(); k.rotate(rad(-6)); shape(k, limb([-6, -3], [22 * g, -4], 5.4, 4), { fill: '#d9ac74', lw: 2, edge: 3 }); glow(k, 20 * g, -4, 34, '255,232,160', 0.9 * g); k.restore(); } : null, hand2: [-56, -12], ha2: rad(60), headA: rad(8 * g), lid: 0.35 * g, smile: 1, breathe: br(t), blink: blink(t, 3.3, 0.5) }, { flip: true, rgb: '255,222,140' }); c.restore(); }
    view(1); contact(c, cx, cy + 2, 70, 0.5); const cry = 1 - come; child(c, cam, cx, cy, 0.98, { headA: rad(lerp(5 * Math.sin(t * 7), 3, come)), hand: [lerp(-30, -31, g), lerp(-52, -70, g)], breathe: br(t), blink: cry > 0.5 ? frac(t * 0.9) < 0.6 : blink(t, 2.3), frown: 0.5 * cry }, u > q);
    view(1); if (g > 0) { glow(c, FX + 8, FY, 60, '255,236,170', 0.6 * g); chant(c, FX + 6, FY, t, Math.round(14 * g), 0, 56); } view(1.1); N.motes(c, t, 81, 16, [20, 400, 500, 780], '255,220,140'); vig(c);
  }
  function shot6(c, t, u, L) { // a small king between two kings
    const n = NAME - CUT[5], k = ss(n - 0.1, n + 0.6, u), talk = (1 - ss(n - 1.6, n - 1.3, u)) * ss(0.5, 0.7, u), cam = { x: 256, y: lerp(-26, 0, ss(0, L, u)), z: lerp(1.13, 1.0, ss(0, L, u)) }, view = viewer(c, cam); court(c, view, t); view(1); A.throne(c, 256, 770, 330); rays(c, 256, 660, 380, t, 0.35 + 0.65 * k); glow(c, 256, 660, 300, '255,206,120', 0.4 + 0.3 * k);
    actor(c, cam, 'king', 96, 802, 0.8, { hand: [lerp(70, 62, k), lerp(-30, -110, k)], hand2: [lerp(30, 56, k), lerp(-20, -108, k)], ha: rad(lerp(10, -80, k)), ha2: rad(lerp(10, -82, k)), headA: rad(9), smile: 1, breathe: br(t), blink: blink(t, 2.9) }, { rgb: '255,206,126' });
    actor(c, cam, 'indra', 418, 802, 0.8, { hand: [lerp(60, 96, k), lerp(-90, -118, k)], ha: rad(lerp(-60, -6, k)), hand2: [-56, 4], headA: rad(9), smile: 1, mouth: talk * (0.5 + 0.5 * Math.sin(t * 15)), breathe: br(t), blink: blink(t, 3.4, 0.4) }, { flip: true, rgb: '255,222,140' });
    child(c, cam, 256, 762, 1.24, { crown: k > 0.02, headA: rad(2 + 2 * Math.sin(t * 1.4)), hand: [-34, lerp(-46, -80, k) + Math.sin(t * 2)], palm: 1, breathe: br(t), blink: blink(t, 2.5) }); view(1); glow(c, 256, 610, 130, '255,236,170', 0.8 * Math.max(0, Math.sin(Math.PI * k)));
    for (let i = 0; i < 26; i++) { const q = u - n - (i % 9) * 0.14; if (q < 0) continue; const x = 40 + (i * 73) % 440 + 16 * Math.sin(q * 2 + i), y = 210 + q * (120 + (i * 29) % 70); if (y < 850) at(c, x, y, q * 1.6 + i, z => shape(z, curve([[-7, 0, 1], [0, -4.4], [7, 0, 1], [0, 4.4]]), { fill: ['#d9a441', '#c0702f', '#b8423a'][i % 3], lw: 1.1, shade: 0.2, edge: 2 })); }
    V.lampRow(c, 170, 342, 826, 4, 0.7, t, 30); V.petals(c, 56, 24, 60, 460, 836, 868); view(1.1); N.motes(c, t, 95, 20, [0, 420, 520, 780], '255,220,140'); vig(c);
  }
  function shot7(c, t, u, L) { // grown, and king of the whole earth
    const cam = { x: 256, y: lerp(-20, 0, ss(0, L, u)), z: lerp(1.12, 1, ss(0, L, u)) }, view = viewer(c, cam), k = ss(0.4, 1.3, u); screen(c); N.sky(c, [[0, '#2b3f5c'], [0.3, '#6b7386'], [0.58, '#c79a72'], [0.8, '#ecc07c'], [1, '#f3d493']], -200, W + 400, 720);
    view(0.15); glow(c, 256, 470, 420, '255,224,140', 0.8); rays(c, 256, 470, 520, t, 0.9); N.cloud(c, 70, 330, 0.8, t); N.cloud(c, 452, 350, 0.75, t); view(0.3); N.hills(c, 590, '#8a7f86', '#b08f68', 12, 40); view(0.5); for (const [x, s] of [[60, 1.1], [452, 1.2]]) V.farTemple(c, x, 640, s, '#8d6a58'); for (const x of [128, 380]) V.palm(c, x, 644, 76, '#6d5a4c', t); V.groves(c, 9, -300, 800, 652, 16, '#5d6844');
    view(1); V.ground(c, 676, '#a08a52', '#3a3220'); M.rock(c, 256, 852, 330, 74, 6, '#7a6a50'); const fold = (d) => ({ hand: [66, -108], ha: rad(-78), hand2: [60, -106], ha2: rad(-80), headA: rad(-6), smile: 1, lean: rad(5), breathe: br(t + d), blink: blink(t, 2.8, d) });
    actor(c, cam, 'mandhata', 256, 792, 1.24, { hand: [lerp(74, 86, k), lerp(-20, -134, k)], ha: rad(lerp(40, -84, k)), hand2: [-66, -34], ha2: rad(160), headA: rad(-3), smile: 1, breathe: br(t), blink: blink(t, 3), sway: Math.sin(t * 1.4) * 0.8 }, { rgb: '255,222,140' });
    actor(c, cam, 'king', 62, 872, 0.74, fold(0.2), { rgb: '255,222,140' }); actor(c, cam, 'sage', 452, 872, 0.74, fold(0.6), { flip: true, rgb: '255,222,140' });
    view(1); for (let i = 0; i < 30; i++) { const q = frac(t * 0.16 + i * 0.381), x = (i * 73) % 520 + 14 * Math.sin(t + i), y = 200 + q * 660; at(c, x, y, t * 1.2 + i, z => shape(z, curve([[-7, 0, 1], [0, -4.4], [7, 0, 1], [0, 4.4]]), { fill: ['#d9a441', '#c0702f', '#b8423a'][i % 3], lw: 1.1, shade: 0.2, edge: 2 })); } N.motes(c, t, 95, 20, [0, 420, 520, 780], '255,220,140'); vig(c);
  }
  return {
    shots: [shot1, shot2, shot3, shot4, shot5, shot6, shot7].map((draw, i) => ({ from: CUT[i], draw })),
    phrases: [[0, [0, 3, 7]], [0, [7, 8, 10]], [1, [0, 2, 5]], [1, [5, 7, 12]], [2, [0, 2, 5]], [2, [5, 7, 11]], [3, [0, 2, 6]], [3, [6, 7, 11]], [4, [0, 2, 4]], [4, [4, 6, 10]], [5, [0, 2, 5]], [5, [5, 8, 10]], [6, [0, 1, 4]], [6, [4, 5, 9]]],
  };
});
