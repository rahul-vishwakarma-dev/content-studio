// "इंद्र का वज्र हड्डियों से बना था": Dadhichi gives his body for the vajra (Mahabharata, Vana Parva 100).
// No bones and no lifeless body are ever drawn: his gift is shown as light.
import { W, clamp, lerp, ss, frac, rad, rng, curve, shape, stroke, ell, at, canvas } from '/studio/storybook2d/ink.js';
import { glow, diya } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import * as A from '/studio/storybook2d/ashram.js';
import { figure, LOOKS, vajra, asura } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor, stage, S } from '/studio/storybook2d/filmkit.js';

const blink = (t, p = 3.1, o = 0) => frac(t / p + o) > 0.965, br = t => Math.sin(t * 2.1) * 1.2;
const night = c => { screen(c); N.sky(c, [[0, '#101826'], [0.3, '#1f3046'], [0.6, '#46536a'], [0.82, '#86786c'], [1, '#a88a62']], -200, W + 400, 760); };
const storm = c => { screen(c); N.sky(c, [[0, '#15141d'], [0.35, '#2c2733'], [0.65, '#5a403c'], [0.88, '#9a5a3a'], [1, '#b0703e']], -200, W + 400, 760); };
const dawn = c => { screen(c); N.sky(c, [[0, '#22354c'], [0.3, '#4b6276'], [0.58, '#a58f7c'], [0.8, '#dba864'], [1, '#e2b46a']], -200, W + 400, 760); };
const vig = c => { screen(c); const g = c.createLinearGradient(0, 780, 0, 910); g.addColorStop(0, 'rgba(8,10,12,0)'); g.addColorStop(1, 'rgba(8,10,12,.75)'); c.fillStyle = g; c.fillRect(0, 770, W, 150); };
const meditate = (t, o = {}) => ({ sit: 1, hand: [72, 18], ha: rad(12), hand2: [-72, 18], ha2: rad(168), blink: true, smile: 0.7, breathe: br(t * 0.7), ...o });

/** One figure as light: drawn whole first, so no joint shows through, then faded out towards the bottom. */
let ghostC;
function ghost(c, cam, who, x, y, s, pose, { alpha = 0.5, flip = false, fade = null, mode = 'source-over' } = {}) {
  const g = ghostC.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, ghostC.width, ghostC.height);
  viewer(g, cam)(1); g.translate(x, y); g.scale(flip ? -s : s, s); figure(g, LOOKS[who], pose);
  if (fade) { screen(g); g.globalCompositeOperation = 'destination-in'; const m = g.createLinearGradient(0, fade[0], 0, fade[1]); m.addColorStop(0, '#000'); m.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = m; g.fillRect(-50, -50, W + 100, 1100); g.globalCompositeOperation = 'source-over'; }
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = alpha; c.globalCompositeOperation = mode; c.drawImage(ghostC, 0, 0); c.restore();
}
/** Soft light rays about (x, y). */
const rays = (c, x, y, r, t, a, rgb = '255,226,150') => { c.save(); c.globalCompositeOperation = 'screen'; c.translate(x, y); for (let i = 0; i < 14; i++) { c.rotate(Math.PI * 2 / 14); const w = 0.05 + 0.03 * Math.sin(t * 1.1 + i * 2.3), g = c.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`); c.fillStyle = g; c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, r, t * 0.05 - w, t * 0.05 + w); c.fill(); } c.restore(); };
const bolt = (c, a, b, f, seed) => { const r = rng(seed), z = [a]; for (let i = 1; i < 8; i++) z.push([lerp(a[0], b[0], i / 8) + (r() - 0.5) * 12, lerp(a[1], b[1], i / 8) + (r() - 0.5) * 30]); z.push(b); c.save(); c.globalAlpha = f; c.lineJoin = 'miter'; for (const [w, col] of [[13, 'rgba(255,214,120,.5)'], [5, '#fff6da']]) { c.lineWidth = w; c.strokeStyle = col; c.beginPath(); z.forEach((q, i) => i ? c.lineTo(...q) : c.moveTo(...q)); c.stroke(); } c.restore(); };
const spear = (c, broken) => { stroke(c, [[0, 90], [0, broken ? -40 : -120]], 6.5); stroke(c, [[0, 90], [0, broken ? -40 : -120]], 4, '#8a6238'); if (broken) shape(c, curve([[-3, -38, 1], [-5, -52, 1], [0, -44, 1], [3, -56, 1], [4, -38, 1]]), { fill: '#8a6238', lw: 1.6, shade: 0 }); };

run('/productions/t4_n16_dadhichi/', ({ CUT, word, END }) => {
  const SAGE = word(0, 3) - 0.1, NAME = word(2, 4) - 0.1, SMILE = word(3, 5) - 0.15, LEAVE = word(4, 4) - 0.45, MORN = word(5, 5) - 0.1;

  // 1: the weapon, and the face inside its light
  function shot1(c, t, u, L) {
    const cam = { x: 256, y: 0, z: lerp(1, 1.05, ss(0, L, u)) }, view = viewer(c, cam), k = ss(SAGE - 0.1, SAGE + 1.1, u), p = 0.9 + 0.1 * Math.sin(t * 2.4); night(c);
    view(0.12); N.stars(c, t, 25, 70, 460); view(0.25); N.cloud(c, 70, 330, 0.9, t); N.cloud(c, 470, 640, 1.1, t); view(1); glow(c, 352, 440, 360, '255,206,120', 0.62 * p); rays(c, 352, 440, 420, t, 0.2);
    ghost(c, cam, 'dadhichi', 418, 700, 1.28, meditate(t), { alpha: 0.74 * k, flip: true, fade: [500, 660] }); glow(c, 400, 420, 170, '255,220,150', 0.24 * k);
    view(0.7); N.cloud(c, 60, 740, 1.5, t); N.cloud(c, 420, 800, 1.6, t);
    actor(c, cam, 'indra', 128, 900, 1.24, { hand: [118, -168], ha: rad(-78), grip: true, hold: q => vajra(q, rad(10 + 5 * Math.sin(t * 1.2)), 1.75), hand2: [-60, 0], headA: rad(-6), gazeY: -1, breathe: br(t), blink: blink(t), sway: Math.sin(t * 1.5) * 0.5 }, { rgb: '255,212,130', shadow: 0 });
    view(1.05); N.cloud(c, 470, 890, 1.3, t); N.cloud(c, 20, 910, 1.2, t); N.motes(c, t, 31, 26, [200, 260, 500, 700]); vig(c);
  }

  // 2: Vritra fills the sky, weapons break on him
  function shot2(c, t, u, L) {
    const cam = { x: 256, y: lerp(-46, 0, ss(0, L * 0.8, u)), z: 1.03 }, view = viewer(c, cam), rise = ss(-0.5, 1.4, u); storm(c);
    view(0.15); glow(c, 300, 620, 420, '255,140,70', 0.5); N.cloud(c, 90, 280, 1.0, t); N.cloud(c, 440, 250, 0.9, t); view(0.3); N.hills(c, 610, '#3d2f36', '#5e4438', 12, 30);
    stage.draw(c, q => viewer(q, cam)(0.8), q => { q.translate(326, 800 + 60 * (1 - rise)); q.scale(1.42, 1.42); asura(q, { col: '#17131c', rim: 'rgba(214,120,74,.5)', a1: 0.35 + 0.08 * Math.sin(t * 1.4), a2: -0.35 + 0.05 * Math.sin(t * 1.2), glare: 0.85 + 0.15 * Math.sin(t * 5), club: false }); }, { halo: 0.7, rgb: '226,120,70', warm: 0 });
    view(0.8); for (let i = 0; i < 3; i++) { const T = 0.5 + i * 1.05, q = (u - T) / 0.42, ex = 262 + i * 26, ey = 452 + i * 44; if (q > 0 && q < 1) { const x = lerp(-30, ex, q), y = lerp(470, ey, q) - 70 * Math.sin(q * Math.PI); at(c, x, y, rad(90) + rad(lerp(-34, 40, q)), k => { stroke(k, [[0, 60], [0, -30]], 6.4); stroke(k, [[0, 60], [0, -30]], 3.8, '#c9a25c'); shape(k, curve([[-9, -28, 1], [0, -58, 1], [9, -28, 1]]), { fill: '#e6dfcc', lw: 2, edge: 3 }); }, 1.1); }
      const h = u - T - 0.42; if (h > 0 && h < 0.8) { glow(c, ex, ey, 90, '255,190,110', 0.9 * (1 - ss(0, 0.35, h))); const r = rng(i + 3); for (let j = 0; j < 9; j++) { const a = r() * 6.3, d = 130 * h * (0.4 + r()); at(c, ex + Math.cos(a) * d, ey + Math.sin(a) * d + 190 * h * h, a + h * 9, k => stroke(k, [[-7, 0], [7, 0]], 3.4 * (1 - h), j % 2 ? '#d6cfbe' : '#c9a25c')); } } }
    view(1); V.ground(c, 716, '#6b4a38', '#231814'); M.rock(c, 470, 760, 160, 60, 5, '#3a2a26');
    const sad = d => { const k = ss(0.4 + d, 2.2 + d, u); return { headA: rad(lerp(-14, 12, k)), lean: rad(lerp(-3, 7, k)), worry: 3, gazeY: lerp(-1, 1, k), hand: [lerp(80, 62, k), lerp(-74, -20, k)], ha: rad(lerp(-50, 60, k)), grip: true, hold: q => at(q, 0, 0, rad(lerp(16, 34, k)), z => spear(z, true), 0.8), hand2: [-56, 2], breathe: br(t + d) * 1.5, blink: blink(t, 2.7, d) }; };
    actor(c, cam, 'varuna', 52, 770, 0.6, sad(0.3)); actor(c, cam, 'agni', 132, 792, 0.63, sad(0.15)); actor(c, cam, 'indra', 226, 818, 0.68, { ...sad(0), hand: [lerp(86, 74, ss(0.4, 2.2, u)), lerp(-70, -34, ss(0.4, 2.2, u))], ha: rad(10), hold: q => at(q, 0, 0, rad(lerp(8, 24, ss(0.4, 2.2, u))), z => spear(z, true), 1.15) });
    view(1.1); for (const [x, y, s] of [[20, 890, 50], [420, 880, 60]]) N.grass(c, x, y, s, '#2a1f1a', t, x); const r = rng(8); for (let i = 0; i < 18; i++) { const q = (r() + t * 0.16) % 1; c.fillStyle = `rgba(255,150,70,${0.7 * (1 - q)})`; c.beginPath(); c.arc(r() * W + 20 * Math.sin(t + i), 800 - q * 460, 1.7, 0, 7); c.fill(); } vig(c);
  }

  const forest = (c, view, t, warm = 1) => { screen(c); N.sky(c, warm ? [[0, '#17222d'], [0.35, '#33473f'], [0.7, '#87855c'], [1, '#b99a5e']] : [[0, '#0f1722'], [0.4, '#1e3038'], [0.75, '#3f5450'], [1, '#6b6a50']]); view(0.2); glow(c, 300, 480, 300, warm ? '240,204,130' : '170,196,190', warm ? 0.4 : 0.25); view(0.35); A.trunks(c, 3, 610, [[30, 34, 10], [120, 26, -6], [206, 30, 8], [330, 28, -8], [430, 36, 6]], warm ? '#4a5a50' : '#2f3f42'); V.haze(c, 430, 640, warm ? '214,190,130' : '150,176,170', 0.3); view(0.6); A.trunks(c, 5, 636, [[-30, 58, 14], [250, 44, -8], [500, 66, -12]], warm ? '#3d4238' : '#26302f'); V.groves(c, 17, -300, 800, 628, 22, warm ? '#34422f' : '#202d2a'); };

  // 3: Indra has come to ask, and cannot say it
  function shot3(c, t, u, L) {
    const n = NAME - CUT[2], cam = { x: lerp(226, 282, ss(n - 0.6, n + 0.9, u)), y: 0, z: lerp(1.05, 1.08, ss(0, L, u)) }, view = viewer(c, cam), ask = ss(0.2, 0.9, u) * (1 - ss(n - 0.5, n + 0.3, u)); forest(c, view, t);
    view(0.85); A.hut(c, 392, 664, 1.05); view(1); V.ground(c, 652, '#6a6040', '#26241a');
    actor(c, cam, 'indra', 128, 780, 0.96, { hand: [lerp(58, 92, ask), lerp(-6, -84, ask)], ha: rad(lerp(80, -10, ask)), hand2: [-52, 4], headA: rad(lerp(12, 2, ask)), lean: rad(3), worry: 4, gazeY: lerp(1.4, 0, ask), lid: 0.4, mouth: 0.4 * ask, breathe: br(t) * 1.3, blink: blink(t, 2.4) });
    actor(c, cam, 'dadhichi', 402, 784, 0.92, meditate(t), { flip: true, rgb: '255,214,150' });
    view(1); A.fire(c, 262, 836, 0.6, t); view(1.1); for (const [x, y, s] of [[10, 870, 60], [500, 880, 66]]) N.grass(c, x, y, s, '#1f2a1c', t, x); N.motes(c, t, 51, 20, [20, 380, 500, 760]); vig(c);
  }

  // 4: he understands before they speak
  function shot4(c, t, u, L) {
    const m = SMILE - CUT[3], k = ss(m, m + 0.6, u), open = ss(m - 0.9, m - 0.6, u), cam = { x: lerp(238, 268, ss(0, L, u)), y: 0, z: lerp(1, 1.05, ss(0, L, u)) }, view = viewer(c, cam); forest(c, view, t);
    view(1); V.ground(c, 690, '#6a6040', '#26241a'); glow(c, 340, 540, 330, '255,206,120', 0.2 + 0.25 * k);
    const bow = (d, o = {}) => ({ hand: [66, -108], ha: rad(-78), hand2: [60, -106], ha2: rad(-80), lean: rad(9 + 0.6 * Math.sin(t * 1.6 + d * 9)), headA: rad(lerp(16, 2, ss(m + 0.4 + d, m + 1 + d, u))), lid: lerp(0.9, 0, k), wide: 1.4 * k, worry: 3, breathe: br(t + d), blink: blink(t, 2.7, d), ...o });
    actor(c, cam, 'agni', 22, 860, 0.95, bow(0.2)); actor(c, cam, 'indra', 112, 890, 1.02, bow(0));
    actor(c, cam, 'dadhichi', 366, 880, 1.42, { sit: 1, hand: [lerp(72, 80, k), lerp(18, -116, k)], ha: rad(lerp(12, -84, k)), hand2: [-72, 18], ha2: rad(168), blink: open < 0.5 || blink(t, 3.4, 0.2), smile: lerp(0.2, 1, k), lid: 0.35, headA: rad(lerp(0, 5, k)), breathe: br(t) }, { flip: true, rgb: '255,214,150' });
    view(1.1); N.motes(c, t, 51, 24, [20, 380, 500, 800]); vig(c);
  }

  // 5: he sits, the lamp grows still, and he becomes light
  function shot5(c, t, u, L) {
    const g = LEAVE - CUT[4], k = ss(g, L - 0.35, u), cam = { x: 256, y: lerp(0, 26, k), z: 1.02 }, view = viewer(c, cam); forest(c, view, t, 0);
    view(1); V.ground(c, 660, '#3f4a40', '#141a18'); glow(c, 256, 640, lerp(230, 420, k), '255,216,140', lerp(0.35, 0.8, k)); rays(c, 256, 560, lerp(200, 520, k), t, 0.16 * k);
    shape(c, ell(256, 802, 150, 17), { fill: '#7b5a34', lw: 2.4, edge: 6 }); for (const q of [120, 90, 58]) { c.beginPath(); c.ellipse(256, 801, q, q * 0.1, 0, 0, 7); c.strokeStyle = 'rgba(40,24,12,.35)'; c.lineWidth = 1.2; c.stroke(); }
    if (k < 0.02) actor(c, cam, 'dadhichi', 256, 796, 1.14, meditate(t, { smile: 1 }), { rgb: '255,220,150', shadow: 0.4 }); else ghost(c, cam, 'dadhichi', 256, 796, 1.14, meditate(t, { smile: 1 }), { alpha: 1 - ss(0.05, 0.92, k) });
    view(1); const r = rng(21); for (let i = 0; i < 90; i++) { const x0 = 256 + (r() - 0.5) * 190, y0 = 510 + r() * 280, d = (y0 - 510) / 280 * 0.3 + r() * 0.25, q = clamp((k * 1.35 - d) / 0.8), z = 1.2 + r() * 2.4; if (q <= 0 || q >= 1) continue; const x = lerp(x0, 256 + (x0 - 256) * 0.25, q) + 14 * Math.sin(q * 7 + i), y = y0 - 420 * q * q - 40 * q; c.fillStyle = `rgba(255,${226 + i % 20},${160 + i % 50},${0.95 * Math.sin(q * Math.PI)})`; c.beginPath(); c.arc(x, y, z, 0, 7); c.fill(); }
    glow(c, 256, lerp(560, 250, k), 60 + 70 * k, '255,240,200', 0.85 * ss(0.15, 0.6, k)); for (const x of [92, 420]) A.lampStand(c, x, 808, 84, t * (1 - 0.7 * k), x); vig(c);
  }

  // 6a: the vajra flies
  function shot6a(c, t, u, L) {
    const cam = { x: lerp(246, 266, ss(0, L, u)), y: 0, z: 1.03 }, view = viewer(c, cam), up = ss(0.15, 0.6, u), hit = u - 0.62, f = ss(0.15, Math.max(1.1, L - 0.62), hit); storm(c);
    view(0.15); glow(c, 260, 600, 420, '255,170,90', 0.4 + 0.4 * ss(0, 0.5, hit)); N.cloud(c, 440, 250, 0.9, t); view(0.3); N.hills(c, 610, '#3d2f36', '#5e4438', 12, 30);
    if (f < 0.99) c.save(), c.globalAlpha = 1 - f, stage.draw(c, q => viewer(q, cam)(0.8), q => { q.translate(356 + 30 * f + (hit > 0 ? 4 * Math.sin(t * 50) * (1 - f) : 0), 800 + 40 * f); q.scale(1.36, 1.36 * (1 - 0.12 * f)); q.rotate(0.1 * f); asura(q, { col: '#17131c', rim: 'rgba(255,190,110,.6)', a1: lerp(0.35, 0.9, ss(0, 0.4, hit)), a2: -0.2, glare: 1 - f, club: false }); }, { halo: 0.7, rgb: '255,190,110', warm: 0 }), c.restore();
    view(0.8); const r = rng(5); if (hit > 0) for (let i = 0; i < 80; i++) { const q = clamp((hit - r() * 0.5) / 1.2), a = r() * 6.3, d = 40 + r() * 150, x = 340 + Math.cos(a) * d * (0.5 + q), y = 520 + Math.sin(a) * d * 1.3 * (0.5 + q) - 60 * q; if (q <= 0 || q >= 1) continue; c.fillStyle = `rgba(${i % 3 ? '40,30,38' : '255,190,100'},${0.9 * (1 - q)})`; c.beginPath(); c.arc(x, y, 4.4 * (1 - q * 0.5), 0, 7); c.fill(); }
    view(1); V.ground(c, 716, '#6b4a38', '#231814');
    actor(c, cam, 'indra', 118, 850, 1.06, { hand: [lerp(70, 112, up), lerp(-176, -146, up)], up: 0, ha: rad(lerp(-100, -26, up)), grip: true, hold: q => vajra(q, rad(lerp(-20, 66, up)), 1.35), hand2: [-60, -10], lean: rad(8 * up), stern: 3, headA: rad(-8), gazeY: -1, breathe: br(t) }, { rgb: '255,216,140' });
    if (hit > -0.06 && hit < 0.9) { const q = ss(-0.06, 0, hit) * (1 - ss(0.35, 0.9, hit)); view(1); glow(c, 372, 500, 340, '255,236,180', 0.55 * q); bolt(c, [292, 464], [452, 396], q, 3 + Math.floor(t * 15)); bolt(c, [292, 464], [424, 606], q * 0.8, 9 + Math.floor(t * 15)); }
    vig(c);
  }
  // 6b: morning, and he is in it
  function shot6b(c, t, u, L) {
    const cam = { x: 256, y: lerp(-14, 0, ss(0, L, u)), z: lerp(1.07, 1, ss(0, L * 0.9, u)) }, view = viewer(c, cam), k = ss(0.05, 1.2, u); dawn(c);
    view(0.2); glow(c, 256, 430, 420, '255,226,150', 0.6); rays(c, 256, 430, 520, t, 0.17); N.cloud(c, 60, 300, 0.8, t); N.cloud(c, 462, 330, 0.7, t); view(0.3); N.hills(c, 640, '#6d7378', '#93826a', 12, 26);
    ghost(c, cam, 'dadhichi', 256, 640, 1.2, meditate(t, { smile: 1 }), { alpha: lerp(0.2, 0.9, k), fade: [540, 650] }); view(1); glow(c, 262, 400, 190, '255,232,170', 0.2); N.cloud(c, 150, 632, 1.0, t); N.cloud(c, 380, 640, 0.95, t);
    view(0.8); V.groves(c, 9, -300, 800, 700, 18, '#4b573e'); view(1); V.ground(c, 712, '#84764c', '#2d2a1c'); A.hut(c, 438, 742, 0.62, 1);
    const fold = (d, o = {}) => ({ hand: [66, -118], ha: rad(-80), hand2: [60, -116], ha2: rad(-82), headA: rad(lerp(4, -16, ss(0.3 + d, 1.1 + d, u))), gazeY: -1.4, smile: 0.8, breathe: br(t + d), blink: blink(t, 2.9, d), sway: Math.sin(t * 1.4 + d) * 0.5, ...o });
    actor(c, cam, 'varuna', 78, 800, 0.58, fold(0.3)); actor(c, cam, 'agni', 158, 816, 0.6, fold(0.15)); actor(c, cam, 'indra', 250, 836, 0.66, fold(0));
    view(1.1); for (const [x, y, s] of [[16, 884, 56], [340, 890, 46], [500, 880, 60]]) N.grass(c, x, y, s, '#33381f', t, x); V.petals(c, 4, 10, 0, 512, 820, 880); N.motes(c, t, 95, 26, [0, 300, 520, 800]); vig(c);
  }

  return {
    setup: () => { ghostC = canvas(W * S, 910.3 * S); },
    shots: [{ from: 0, draw: shot1 }, { from: CUT[1], draw: shot2 }, { from: CUT[2], draw: shot3 }, { from: CUT[3], draw: shot4 }, { from: CUT[4], draw: shot5 }, { from: CUT[5], draw: shot6a }, { from: MORN, draw: shot6b }],
    phrases: [[0, [0, 2, 3]], [0, [3, 6, 10]], [1, [0, 2, 5]], [1, [5, 7, 10]], [2, [0, 2, 4]], [2, [4, 6, 8]], [3, [0, 1, 3]], [3, [3, 5, 8]], [4, [0, 1, 4]], [4, [4, 5, 8]], [5, [0, 3, 5]], [5, [5, 7, 11]]],
  };
});
