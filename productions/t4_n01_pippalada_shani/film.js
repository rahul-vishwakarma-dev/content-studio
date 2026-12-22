// "एक बच्चे ने शनिदेव को गिरा दिया": Pippalada and Shani, the first full film in the storybook2d style.
// Cuts, captions and actions all follow voice/track.json, so a new voice only needs mix.py and a new render.
import { drawThumb } from '/studio/storybook2d/thumb.js';
import { RENDER } from '/studio/storybook2d/render_config.js';
import { W, H, TAU, clamp, lerp, ss, frac, rad, noise, curve, ribbon, shape, stroke, rng, ell, at } from '/studio/storybook2d/ink.js';
import { PuppetStage, Grade, caption, silhouette, diya, glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import { shani, devotee, boy, bow, SHANI } from '/studio/storybook2d/puppets.js';

const HERE = '/productions/t4_n01_pippalada_shani/';
const TR = await (await fetch(HERE + 'voice/track.json')).json(), SCRIPT = await (await fetch(HERE + 'script.json')).json();
export const FPS = RENDER.fps, FRAMES = TR.frames;
const PX = RENDER.resolution_x * RENDER.resolution_percentage / 100, S = +(new URLSearchParams(location.search).get('scale') || PX / W);
const main = document.getElementById('c'); main.width = Math.round(W * S); main.height = Math.round(H * S);
const C = main.getContext('2d'), CUT = [...TR.cuts, 1e9], EPS = 1e-6, FONT = 'Noto Serif Devanagari KK';
const word = (l, w) => TR.lines[l].words[w][1]; // second at which a word is spoken
let stage, grade, night, deep, lit, dusk;

const screen = c => c.setTransform(S, 0, 0, S, 0, 0);
/** Camera: x, y shift and zoom z about (256, 480). p < 1 is farther away. */
const viewer = (c, cam) => p => { screen(c); const z = 1 + (cam.z - 1) * p; c.translate(W / 2, 480); c.scale(z, z); c.translate(-(256 + (cam.x - 256) * p), -480 + cam.y * p); };
const contact = (c, x, y, r, a = 0.65) => { c.save(); c.translate(x, y); c.scale(1, 0.13); const g = c.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, `rgba(16,10,6,${a})`); g.addColorStop(1, 'rgba(16,10,6,0)'); c.fillStyle = g; c.fillRect(-r, -r, 2 * r, 2 * r); c.restore(); };
const nightSky = c => { screen(c); N.sky(c, [[0, '#121a27'], [0.25, '#1e2c40'], [0.52, '#3a4356'], [0.76, '#625d59'], [1, '#83704f']]); };

// ---- Shani: standing scale is the approved iteration 03 size ------------------------------------------------------
const SC = 0.64, SX = 142, SY = 706;
/** k = 1 on one knee, 0 standing. */
const kneel = (t, k, o = {}) => ({ hipY: 97 * k + Math.sin(t * 2.1) * 1.2, lean: rad(3 * k), headA: rad(-2), sway: Math.sin(t * 1.5) * 0.25, brow: 0, blink: frac(t / 3.1) > 0.965,
  feet: { near: { x: lerp(40, 88, k), y: 225, a: 0 }, far: { x: lerp(-12, -96, k), y: 225, a: rad(48 * k) } }, armN: [rad(24), rad(38)], armF: [rad(-30), rad(-16)], bow: rad(8), ...o });
const tumble = t => ({ hipY: 0, lean: rad(-8), headA: rad(-14 + 4 * Math.sin(t * 9)), sway: Math.sin(t * 11), brow: 3, feet: { near: { x: 74 + 8 * Math.sin(t * 10), y: 168, a: rad(20) }, far: { x: -66, y: 186 - 8 * Math.sin(t * 9), a: rad(52) } },
  armN: [rad(118 + 10 * Math.sin(t * 10)), rad(146)], armF: [rad(-122), rad(-150 + 10 * Math.sin(t * 9))], bow: rad(30) });
const put = (x, y, s, r, pose) => c => { c.translate(x, y); c.rotate(r); c.scale(s, s); c.translate(0, -SHANI.groundY); shani(c, pose); };
/** Tail of cold light behind the falling planet-god. */
function streak(c, x0, y0, x1, y1, w, a) {
  c.save(); c.globalCompositeOperation = 'screen'; const g = c.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, 'rgba(120,150,200,0)'); g.addColorStop(0.7, `rgba(132,160,206,${0.3 * a})`); g.addColorStop(1, `rgba(196,212,236,${0.6 * a})`);
  c.fillStyle = g; const n = Math.hypot(x1 - x0, y1 - y0), px = -(y1 - y0) / n, py = (x1 - x0) / n;
  for (const [k, o] of [[1, 0], [0.62, 0.1], [0.3, -0.12]]) c.fill(curve([[x0 + px * w * o * 3, y0 + py * w * o * 3, 1], [lerp(x0, x1, 0.6) + px * w * 0.55 * k, lerp(y0, y1, 0.6) + py * w * 0.55 * k], [x1 + px * w * k, y1 + py * w * k], [x1 + (x1 - x0) / n * w * 0.7 * k, y1 + (y1 - y0) / n * w * 0.7 * k], [x1 - px * w * k, y1 - py * w * k], [lerp(x0, x1, 0.6) - px * w * 0.55 * k, lerp(y0, y1, 0.6) - py * w * 0.55 * k]]));
  c.restore();
}
/** Scalloped, hand-inked dust that rolls out from the landing point. */
function dust(c, x, y, u) { if (u <= 0 || u >= 1) return; const r = rng(12); for (let i = 0; i < 16; i++) { const d = i % 2 ? 1 : -1, v = 0.4 + r() * 0.8, e = 1 - (1 - u) ** 2.4, q = (9 + r() * 15) * (0.55 + e), X = x + d * (24 + 128 * v * e), Y = y - 6 - r() * 30 * e; c.save(); c.globalAlpha = (1 - u) ** 1.3 * 0.75; shape(c, curve([[X - q, Y + q * 0.35, 1], [X - q * 0.9, Y - q * 0.3], [X - q * 0.2, Y - q * 0.72], [X + q * 0.6, Y - q * 0.5], [X + q, Y + q * 0.35, 1]]), { fill: '#a08c6c', lw: 1.3, line: 'rgba(48,34,22,.6)', shade: 0.4, edge: 5 }); c.restore(); } }

// ---- set 1: the great Peepal at the village edge -------------------------------------------------------------------
const TX = 404;
const T1 = N.growTree({ seed: 133, leaf: 45, kids: 5, twigs: 8, len: [54, 112], limbs: [
  [[391, 462], [374, 346], [276, 318], [120, 262], 31, 7], [[0, 0.4], [270, 262], [190, 214], [40, 178], 16, 5], [[404, 466], [390, 300], [420, 196], [352, 70], 40, 7], [[2, 0.42], [340, 210], [250, 150], [150, 96], 15, 5], [[418, 462], [436, 366], [530, 330], [660, 286], 31, 7], [[4, 0.3], [490, 280], [560, 220], [640, 150], 15, 5]],
  keep: (x, y) => y < 356 - Math.max(0, 1 - Math.abs(x - 380) / 190) * 70 + 20 * Math.sin(x * 0.043) && x > 34 + 26 * Math.sin(y * 0.05) });
function roots(c, x, y, list) { for (const [dx, dy, w, b] of list) { const p = ribbon([x + dx * 0.12, y - 34], [x + dx * 0.36, y - 14 - b], [x + dx * 0.66, y + dy * 0.2 - b * 0.5], [x + dx, y + dy], w, 3); shape(c, p, { fill: '#56442f', lw: 2.4, shade: 0.6, edge: 6 }); stroke(c, [[x + dx * 0.25, y - 20 - b * 0.4], [x + dx * 0.55, y - 6 - b * 0.4], [x + dx * 0.85, y + dy * 0.72]], 1, 'rgba(28,18,12,.45)'); } }
function peepal(c, t, cam, { wind = 1, lamps = true } = {}) {
  const view = viewer(c, cam); nightSky(c);
  view(0.12); N.stars(c, t, 25, 62, 380, -120, 640); N.star8(c, 58, 206, 7); N.star8(c, 196, 60, 5); N.star8(c, 300, 236, 5);
  view(0.2); N.cloud(c, 96, 292, 0.66, t); glow(c, 120, 560, 340, '196,160,112', 0.32);
  view(0.3); N.hills(c, 536, '#3a4a62', '#5d6066', 12, 34); V.haze(c, 460, 620, '190,160,120', 0.18);
  view(0.44); V.farTemple(c, 60, 578, 0.5, '#38455b'); V.palm(c, 176, 580, 64, '#38455b', t); V.palm(c, 200, 581, 46, '#38455b', t); N.hills(c, 572, '#2f3c50', '#4c524f', 17, 14); V.haze(c, 520, 650, '200,162,112', 0.24);
  view(0.62); V.groves(c, 27, -300, 760, 606, 15, '#2f3a37'); for (const [x, k] of [[-40, 0.6], [22, 0.5], [120, 0.62], [250, 0.5]]) V.farHut(c, x, 611, k, '#363436', 'rgba(236,180,92,.9)');
  view(1); V.ground(c, 626, '#575036', '#252319');
  N.drawLeaves(c, T1.back, deep, t, 0.7 * wind);
  N.tree(c, { x: TX, top: 410, base: 650, wt: 62, wb: 96, grown: T1, a: '#776148', b: '#453629', seed: 8 });
  roots(c, TX, 650, [[-150, 22, 22, 10], [-96, 40, 16, 4], [150, 26, 20, 8]]);
  N.drawLeaves(c, T1.front, night, t, wind); N.berries(c, T1.figs, t, 15);
  V.plinth(c, 306, 520, 676, 0);
  if (lamps) { glow(c, 410, 660, 230, '255,190,96', 0.34); diya(c, 326, 681, 0.62, t, 3); diya(c, 494, 681, 0.62, t, 9); }
  for (const [x, y, s] of [[24, 690, 30], [262, 744, 34], [498, 770, 42], [-30, 760, 44]]) N.grass(c, x, y, s, '#38432a', t, x + 60);
  V.petals(c, 26, 22, 40, 480, 722, 800);
}
function nearFerns(c, t, dx = 0) { screen(c); const g = c.createLinearGradient(0, 760, 0, 910); g.addColorStop(0, 'rgba(7,10,9,0)'); g.addColorStop(1, 'rgba(7,10,9,.85)'); c.fillStyle = g; c.fillRect(0, 750, W, 170);
  const f = (x, y, l, a, b, p, k) => N.frond(c, x + dx, y, l, a, b, k, t, p, 7); f(560, 930, 250, -2.0, -0.7, 1, '#141c16'); f(520, 960, 230, -1.6, 0.6, 2, '#0a0e0b'); f(-50, 930, 240, -1.1, 0.7, 3, '#141c16'); f(-8, 965, 230, -1.5, -0.5, 4, '#0a0e0b'); }
const boyAt = (c, cam, x, y, s, P, halo = 0.95) => stage.draw(c, k => { viewer(k, cam)(1); k.translate(x, y); k.scale(s, s); }, k => boy(k, P), { halo, rgb: '255,206,126', warm: 0.12, cool: 0 });
const childGlow = (c, x, y, t, a = 1) => { const q = 1 + 0.03 * Math.sin(t * 1.5); glow(c, x, y, 170 * q, '232,164,82', 0.36 * a); glow(c, x, y, 84 * q, '255,204,120', 0.5 * a); };

// ---- shot 1: he falls out of the sky, lands on one knee and looks up at a child -------------------------------------
const LAND = 0.62;
function shot1(c, t) {
  const L = CUT[1], cam = { x: lerp(248, 262, ss(0, L, t)), y: lerp(10, 2, ss(0, L, t)), z: lerp(1.0, 1.035, ss(0, L, t)) }, view = viewer(c, cam), hit = t - LAND;
  peepal(c, t, cam, { wind: 1 + 2.6 * Math.exp(-Math.max(0, hit) * 2.2) * (hit > 0) });
  childGlow(c, 412, 618, t); boyAt(c, cam, 412, 676, 0.62, { breathe: Math.sin(t * 2.1), headA: rad(-3 + 2 * Math.sin(t)), blink: t > 2.5 && t < 2.62, lift: 0 });
  view(1);
  if (hit < 0) {
    const u = (t + 0.02) / LAND, e = Math.pow(u, 1.5), y = lerp(-148, 0, e), x = lerp(66, 0, e), r = rad(lerp(-15, 0, e));
    streak(c, SX + x - 176, SY + y - 640, SX + x - lerp(46, 0, e), SY + y - 190, 66, 1); contact(c, SX, SY + 2, lerp(30, 74, e), 0.5 * e);
    stage.draw(c, k => viewer(k, cam)(1), put(SX + x, SY + y, SC, r, tumble(t)), { halo: 1, rgb: '168,190,226' });
  } else {
    const sq = Math.exp(-hit * 6) * Math.cos(hit * 11), up = ss(0.7, 1.6, hit); // weight sinks, settles, then the head comes up
    glow(c, SX, SY - 20, 200, '150,176,220', 0.5 * Math.exp(-hit * 3)); contact(c, SX, SY + 2, 84);
    const P = kneel(t, 1, { headA: rad(lerp(17, -7, up)), lean: rad(3 + 9 * sq + 7 * (1 - up)), brow: 3 * up, lid: 1 - up, armN: [rad(lerp(34, 46, up)), rad(lerp(14, 58, up))] }); P.hipY += 10 * sq;
    silhouette(c, S, k => viewer(k, cam)(1), k => { k.translate(SX, SY); k.transform(1, 0, 0.34, -0.36, 0, 0); k.translate(0, -SHANI.groundY * SC); k.scale(SC, SC); shani(k, P); }, { alpha: 0.7, blur: 1.8, fade: [760, 900] });
    stage.draw(c, k => viewer(k, cam)(1), put(SX, SY, SC, 0, P), { halo: 0.9 }); view(1); dust(c, SX, SY + 6, hit / 1.3);
  }
  view(1); N.motes(c, t, 31, 18, [0, 420, 520, 780]); fallingLeaves(c, t - LAND, 41, 14, [220, 520], 330); nearFerns(c, t);
}
function fallingLeaves(c, t, seed, n, xs, y0) { if (t < 0) return; const r = rng(seed); for (let i = 0; i < n; i++) { const d = r() * 1.2, x = lerp(xs[0], xs[1], r()), v = 60 + r() * 46, s = 17 + r() * 13, q = t - d, spr = lit[Math.floor(r() * lit.length)], ph = r() * TAU, y = y0 + v * q; if (q < 0 || y > 770) continue; at(c, x + 22 * Math.sin(q * 1.9 + ph), y, 0.9 * Math.sin(q * 2.3 + ph), k => k.drawImage(spr, -s * 0.6, -s * 0.5, s * 1.2, s * 1.5), 0.5 + 0.5 * Math.abs(Math.cos(q * 1.7 + ph)), 1); } }

// ---- shots 2 and 3: under the tree, close ---------------------------------------------------------------------------
const T2 = N.growTree({ seed: 77, leaf: 62, kids: 5, twigs: 8, len: [70, 140], tones: 5, limbs: [
  [[233, 410], [212, 246], [90, 190], [-90, 150], 58, 12], [[0, 0.4], [96, 120], [10, 50], [-60, -40], 24, 8], [[262, 416], [252, 200], [290, 60], [230, -120], 76, 12], [[292, 410], [316, 250], [440, 200], [620, 150], 58, 12], [[3, 0.35], [420, 130], [500, 70], [580, -20], 24, 8], [[2, 0.5], [190, 20], [120, -50], [60, -130], 22, 8]],
  keep: (x, y) => y < 262 - Math.max(0, 1 - Math.abs(x - 262) / 200) * 60 + 26 * Math.sin(x * 0.04) });
function shot2(c, t0) {
  const L = CUT[2] - CUT[1], t = t0 - CUT[1], d = ss(0, 2.7, t), cam = { x: 256, y: lerp(168, 0, d), z: lerp(1.0, 1.05, ss(0, L, t)) }, view = viewer(c, cam); nightSky(c);
  view(0.12); N.stars(c, t0, 35, 50, 420); view(0.3); N.hills(c, 552, '#33445c', '#3a4250', 22, 26); glow(c, 256, 560, 320, '170,140,104', 0.3); view(0.5); V.groves(c, 37, -200, 720, 612, 18, '#27322f');
  view(1); V.ground(c, 628, '#4c4a30', '#20221a'); N.drawLeaves(c, T2.back, deep, t0, 0.7);
  N.tree(c, { x: 262, top: 300, base: 640, wt: 128, wb: 172, grown: T2, a: '#7a654b', b: '#43352a', seed: 19 });
  roots(c, 262, 640, [[-250, 44, 46, 26], [-160, 84, 34, 10], [250, 40, 46, 28], [176, 86, 34, 10]]);
  N.drawLeaves(c, T2.front, lit, t0); N.berries(c, T2.figs, t0, 25, 6);
  childGlow(c, 256, 640, t0, 1.15); contact(c, 256, 716, 74); const lift = 26 * ss(3.1, 3.9, t);
  boyAt(c, cam, 256, 716, 0.86, { breathe: Math.sin(t0 * 2.1), headA: rad(lerp(-9, 3, ss(3, 3.8, t)) + Math.sin(t0)), blink: (t > 1.9 && t < 2.02) || (t > 4.2 && t < 4.32), lift });
  view(1); diya(c, 140, 738, 0.8, t0, 4); diya(c, 374, 742, 0.8, t0, 14); V.petals(c, 36, 18, 110, 420, 740, 800); fallingLeaves(c, t, 51, 9, [30, 480], 210);
  for (const [x, y, s] of [[44, 740, 40], [470, 744, 40]]) N.grass(c, x, y, s, '#3a472a', t0, x); view(1.1); N.motes(c, t0, 71, 26, [20, 380, 500, 760], '240,226,150'); nearFerns(c, t0);
}
function shawl(c, x, y, t) { // a mother's shawl, left folded over the step
  const s = Math.sin(t * 1.3) * 2; shape(c, curve([[x - 62, y - 24, 1], [x - 30, y - 36], [x + 8, y - 31], [x + 50, y - 35], [x + 66, y - 22, 1], [x + 60, y - 2], [x + 52 + s, y + 44, 1], [x + 24 + s, y + 37], [x - 4 + s, y + 48, 1], [x - 18, y + 4], [x - 44, y - 6], [x - 68, y - 4, 1]]), { fill: '#9b423b', lw: 2.4, edge: 11 });
  for (const q of [[[x - 40, y - 28], [x - 8, y - 18], [x + 6 + s, y + 36]], [[x, y - 29], [x + 22, y - 12], [x + 28 + s, y + 30]], [[x + 34, y - 31], [x + 44, y - 8], [x + 44 + s, y + 30]]]) stroke(c, q, 1.3, 'rgba(50,14,14,.55)'); const h = [[x - 5 + s, y + 43], [x + 24 + s, y + 32], [x + 52 + s, y + 39]]; stroke(c, h, 6); stroke(c, h, 3.8, '#d9b13f');
}
function shot3(c, t0) { // the shawl, the child, and the slow grey star above them both
  const L = CUT[3] - CUT[2], t = t0 - CUT[2], cam = { x: lerp(262, 250, ss(0, L, t)), y: 0, z: lerp(1.0, 1.025, ss(0, L, t)) }, view = viewer(c, cam), a = ss(0.9, 2.1, t); nightSky(c);
  view(0.12); N.stars(c, t0, 45, 90, 520); N.star8(c, 60, 250, 6); N.star8(c, 330, 214, 5);
  glow(c, 172, 330, 250, '112,136,186', 0.5 * a); glow(c, 172, 330, 60, '190,206,236', 0.25 * a);
  c.save(); c.globalAlpha = 0.62 * a; stage.draw(c, k => viewer(k, cam)(0.12), put(172, 470 + 3 * Math.sin(t0), 0.45, 0, kneel(t0, 0, { headA: rad(9), lid: 1, armN: [rad(16), rad(22)] })), { halo: 0.8, rgb: '150,176,224', warm: 0, cool: 0.5 }); c.restore();
  screen(c); view(0.14); for (const [x, k] of [[120, 1], [236, 0.8]]) { c.save(); c.globalAlpha = 0.9; N.cloud(c, x, 474 + (k < 1) * 14, 0.72 * k, t0 * 0.6); c.restore(); }
  view(0.3); N.hills(c, 574, '#33445c', '#3a4250', 32, 26); V.haze(c, 520, 640, '150,140,130', 0.16); view(0.5); V.groves(c, 47, -200, 720, 628, 16, '#27322f');
  view(1); V.ground(c, 640, '#4c4a30', '#20221a'); shape(c, ribbon([540, 760], [470, 560], [500, 330], [560, 120], 190, 120), { fill: '#54432f', lw: 3, shade: 0.7, edge: 18 }); for (const o of [0, 26, 54]) stroke(c, [[456 + o, 700], [440 + o, 520], [462 + o, 330], [500 + o, 200]], 1.2, 'rgba(28,18,12,.45)');
  V.plinth(c, 40, 560, 704, 0); glow(c, 150, 700, 190, '255,186,92', 0.36); shawl(c, 146, 702, t0); diya(c, 232, 700, 0.9, t0, 6); childGlow(c, 372, 630, t0);
  boyAt(c, cam, 372, 704, 0.92, { fig: false, hand: [-34, -30], breathe: Math.sin(t0 * 2.1), headA: rad(lerp(-12, 17, ss(1.0, 2.0, t))), gaze: ss(1.0, 1.8, t), blink: t > 0.6 && t < 0.72 });
  view(1); V.petals(c, 46, 16, 40, 470, 750, 810); view(1.1); N.motes(c, t0, 81, 18, [20, 420, 500, 760]); nearFerns(c, t0);
}

// ---- shot 4: one look, and the planet comes down --------------------------------------------------------------------
const FALL = word(3, 7) - 0.12;
function shot4a(c, t0) {
  const t = t0 - CUT[3], a = ss(0.1, 0.9, t), cam = { x: 256, y: 0, z: lerp(1.0, 1.06, ss(0, 2.4, t)) }, view = viewer(c, cam); nightSky(c);
  view(0.12); N.stars(c, t0, 55, 60, 700); view(0.4); shape(c, curve([[214, 990, 1], [268, 860], [292, 720], [282, 610], [300, 500], [292, 390], [262, 290], [232, 200], [214, 60], [600, 60, 1], [640, 990, 1]]), { fill: '#3b3026', lw: 3, shade: 0.8, edge: 30 }); for (const o of [-110, -60, -14, 40, 88]) stroke(c, [[430 + o, 940], [416 + o, 700], [428 + o, 480], [404 + o, 300], [360 + o, 120]], 1.8, 'rgba(18,12,8,.5)');
  view(0.7); N.drawLeaves(c, T2.front.filter(l => l.y < 236), dusk, t0, 1 + 2.2 * a);
  view(1); glow(c, 268, 600, 330, '226,120,58', 0.3 + 0.32 * a); glow(c, 268, 590, 170, '255,176,92', 0.42 * a);
  boyAt(c, cam, 284, 880, 2.35, { fig: false, hand: [-30, -34], breathe: Math.sin(t0 * 2.6) * 1.5, headA: rad(lerp(-8, 15, ss(0.35, 1.1, t))), gaze: ss(0.3, 0.9, t), frown: a, blink: t > 0.1 && t < 0.22 });
  view(1.1); N.motes(c, t0, 91, 30, [20, 360, 500, 860], '255,190,120'); nearFerns(c, t0);
}
function shot4b(c, t0) {
  const t = t0 - FALL, L = CUT[4] - FALL, u = clamp(t / (L + 0.35)), e = Math.pow(u, 1.35), cam = { x: lerp(238, 274, u), y: lerp(26, -20, u), z: 1.02 }, view = viewer(c, cam);
  screen(c); N.sky(c, [[0, '#121a27'], [0.3, '#22314a'], [0.6, '#465068'], [0.82, '#7a6d63'], [1, '#9a8058']], -200, W + 400, 820);
  view(0.12); N.stars(c, t0, 65, 110, 640); N.star8(c, 420, 230, 9); N.star8(c, 70, 330, 6); N.star8(c, 460, 480, 5);
  view(0.3); N.cloud(c, 420, 340, 0.8, t0); N.cloud(c, 40, 440, 0.7, t0);
  view(0.36); glow(c, 330, 760, 330, '214,170,112', 0.4); N.hills(c, 742, '#33435b', '#4c5157', 42, 46, undefined, -400, 1000, 1000); V.farTemple(c, 108, 772, 0.5, '#2c384b'); view(0.5); N.hills(c, 800, '#263243', '#2f3634', 47, 26, undefined, -400, 1000, 1100); for (const [x, k] of [[90, 0.6], [150, 0.5], [400, 0.55]]) V.farHut(c, x, 806, k, '#24242a', 'rgba(236,180,92,.9)');
  view(1); const x = lerp(196, 366, e), y = lerp(540, 872, e), s = lerp(0.6, 0.42, u); streak(c, x - 190, y - 640, x, y - 190 * s, 92 * s, 1);
  stage.draw(c, k => viewer(k, cam)(1), put(x, y, s, rad(lerp(-24, 26, u)), tumble(t0)), { halo: 1, rgb: '168,190,226', warm: 0.05 });
  view(1.5); N.cloud(c, 470 - 30 * u, 690 - 90 * u, 1.05, t0); N.cloud(c, -10 - 20 * u, 640 - 90 * u, 0.95, t0);
}

// ---- shot 5: the condition ------------------------------------------------------------------------------------------
function shot5(c, t0) {
  const t = t0 - CUT[4], L = CUT[5] - CUT[4], cam = { x: 270, y: -34, z: lerp(1.13, 1.16, ss(0, L, t)) }, view = viewer(c, cam), p = ss(0.35, 0.95, t), nod = ss(L - 1.2, L - 0.5, t);
  peepal(c, t0, cam); view(1); childGlow(c, 412, 618, t0, 1.1);
  boyAt(c, cam, 412, 676, 0.62, { fig: p < 0.05, palm: p >= 0.05 ? 1 : 0, hand: [lerp(-30, -42, p), lerp(-50, -84, p) + Math.sin(t0 * 1.6)], breathe: Math.sin(t0 * 2.1), headA: rad(3), frown: 0.35 * (1 - nod), blink: t > 1.7 && t < 1.82 });
  view(1); contact(c, SX - 8, SY + 2, 84); at(c, 150, 738, Math.PI / 2 + 0.05, k => bow(k, 0, 0, 0), 0.6);
  const j = ss(0.2, 1.0, t), P = kneel(t0, 1, { plain: true, open: j > 0.3 ? 0.9 - 0.5 * j : 0, headA: rad(-7 + 19 * nod), lid: nod, lean: rad(3 + 5 * nod), armN: [rad(lerp(46, 14, j)), rad(lerp(58, 128, j))], armF: [rad(lerp(-30, 52, j)), rad(lerp(-16, 112, j))] });
  silhouette(c, S, k => viewer(k, cam)(1), k => { k.translate(SX - 8, SY); k.transform(1, 0, 0.34, -0.36, 0, 0); k.translate(0, -SHANI.groundY * SC); k.scale(SC, SC); shani(k, P); }, { alpha: 0.7, blur: 1.8, fade: [760, 900] });
  stage.draw(c, k => viewer(k, cam)(1), put(SX - 8, SY, SC, 0, P), { halo: 0.9 });
  view(1); V.lampRow(c, 232, 300, 742, 2, 0.8, t0, 60); N.motes(c, t0, 31, 18, [0, 420, 520, 780]); nearFerns(c, t0);
}

// ---- shot 6: children at peace, Shani walks on -----------------------------------------------------------------------
const S6 = 0.42, STRIDE = 42, V6 = 31;
/** The limp: near leg takes the weight, far leg drags. Feet stay planted while the body moves over them. */
function limp(t) {
  const D = V6 * t, ph = D / STRIDE, L = STRIDE / S6, GY = SHANI.groundY;
  const foot = (off, s, lead, lift, drag) => { const u = frac(ph + off); if (u < s) return { x: lead - u * L, y: GY, a: 0, u: u / s, st: 1 }; const v = (u - s) / (1 - s), e = v * v * (3 - 2 * v); return { x: lerp(lead - s * L, lead, e), y: GY - Math.sin(Math.PI * v) * lift, a: rad((drag ? 27 : 20) * Math.sin(Math.PI * v)), u: 0, st: 0 }; };
  const near = foot(0, 0.68, 42, 24, false), far = foot(0.5, 0.52, 14, 5, true), w = far.st ? Math.pow(Math.sin(Math.PI * far.u), 1.3) : 0, sw = Math.sin(TAU * ph);
  return { D, pose: { hipY: -4 + 18 * w, lean: rad(-1.5 + 9 * w), headA: rad(-6 * w), sway: Math.sin(TAU * ph - 0.9), brow: 0, feet: { near, far }, armN: [rad(20 + 13 * sw), rad(-8 + 18 * sw)], armF: [rad(-32 + 8 * sw), rad(-22)], bow: rad(-3 - 8 * w) } };
}
function shot6(c, t0) {
  const t = t0 - CUT[5], L = FRAMES / FPS - CUT[5], cam = { x: lerp(262, 256, ss(0, L, t)), y: lerp(-14, 0, ss(0, L, t)), z: lerp(1.09, 1.0, ss(0, L, t)) }, view = viewer(c, cam);
  screen(c); N.sky(c, [[0, '#1b2433'], [0.24, '#2c3d56'], [0.5, '#585c69'], [0.74, '#96806a'], [1, '#b99762']]);
  view(0.12); N.stars(c, t0, 75, 50, 300); N.star8(c, 96, 226, 8); N.star8(c, 420, 206, 6); view(0.2); N.cloud(c, 396, 300, 0.7, t0); glow(c, 256, 560, 340, '226,178,112', 0.4);
  view(0.3); N.hills(c, 540, '#44546d', '#6a6d70', 52, 30); V.haze(c, 460, 620, '210,172,122', 0.24); view(0.44); V.farTemple(c, 256, 590, 0.66, '#414e63'); V.palm(c, 340, 592, 70, '#414e63', t0); V.palm(c, 362, 593, 50, '#414e63', t0); V.palm(c, 160, 592, 58, '#414e63', t0); view(0.6); V.groves(c, 57, -300, 760, 606, 15, '#37423f');
  view(0.84); V.wall(c, -300, 860, 598, 636); V.house(c, -112, 638, 210, 112); V.house(c, 430, 638, 220, 116); V.well(c, 178, 640);
  view(1); V.ground(c, 636, '#6b5c42', '#2e281c'); const g = limp(t + 0.4), x = 214 + g.D;
  contact(c, x, 672, 40, 0.5); silhouette(c, S, k => viewer(k, cam)(1), k => { k.translate(x, 671); k.transform(1, 0, 0.3, -0.3, 0, 0); k.translate(0, -SHANI.groundY * S6); k.scale(S6, S6); shani(k, g.pose); }, { alpha: 0.5, blur: 1.6, fade: [690, 770] });
  stage.draw(c, k => viewer(k, cam)(1), put(x, 671, S6, 0, g.pose), { halo: 0.8 });
  view(1); V.lampRow(c, 20, 500, 700, 7, 0.62, t0, 30); glow(c, 256, 720, 300, '255,186,92', 0.34);
  V.rangoli(c, 262, 792, 66); contact(c, 128, 772, 78); contact(c, 392, 776, 56);
  const give = ss(0.5, 1.4, t), b = Math.sin(t0 * 2) * 0.8, hd = [lerp(58, 92, give), lerp(-96, -84, give) + Math.sin(t0 * 1.7)];
  stage.draw(c, k => { viewer(k, cam)(1); k.translate(128, 770); k.scale(0.84, 0.84); }, k => devotee(k, { hand: hd, hand2: [hd[0] - 6, hd[1] + 10], ha: -0.15, headA: rad(9 + 1.5 * Math.sin(t0)), blink: frac(t0 / 2.7) > 0.95, breathe: b, braid: Math.sin(t0 * 1.2) * 1.5 }, k => shape(k, ell(2, -3, 7), { fill: '#d39a3a', lw: 1.6, shade: 0.4, edge: 3 })), { halo: 0.85, warm: 0.22 });
  boyAt(c, cam, 392, 774, 0.74, { fig: false, hand: [lerp(-28, -46, give), lerp(-44, -58, give)], breathe: Math.sin(t0 * 2.3), headA: rad(2 + 3 * Math.sin(t0 * 1.3)), blink: frac(t0 / 2.3 + 0.4) > 0.95 }, 0.9);
  view(1); V.petals(c, 56, 30, 60, 460, 800, 850); view(1.1); N.motes(c, t0, 95, 20, [0, 420, 520, 780]);
}

// ---- captions: whole phrase readable at once, each word brightens as it is spoken --------------------------------------
const PHRASES = [[0, [0, 6, 11]], [1, [0, 5, 8]], [1, [8, 11, 12]], [2, [0, 6, 10]], [3, [0, 4, 7]], [3, [7, 9, 12]], [4, [0, 2, 5]], [4, [5, 8, 10]], [5, [0, 2, 4]], [5, [4, 6, 9]], [6, [0, 2, 7]], [6, [7, 9, 13]]];
let CAPS = [];
function layCaptions() {
  const fit = (txt, size) => { C.font = `800 100px "${FONT}"`; const w = txt.reduce((a, q) => a + C.measureText(q).width, 0) + 40 * (txt.length - 1); return Math.min(size, 452 / w * 100); };
  const last = TR.lines.at(-1).end, start = PHRASES.map(([l, r]) => r[0] ? word(l, r[0]) - 0.1 : CUT[l]);
  CAPS = PHRASES.flatMap(([l, r], i) => { const t0 = start[i], t1 = i + 1 < start.length ? start[i + 1] : last + 0.45, hard = i + 1 < start.length; const row = (a, b, y, size, veil) => { const w = TR.lines[l].words.slice(a, b), txt = w.map(q => q[0]); return { words: txt.map(q => [q, TR.lines[l].key.includes(q)]), times: w.map(q => q[1]), t0, t1, y, size: fit(txt, size), veil, track: 0, weight: 800, font: FONT, cutIn: true, cutOut: hard }; };
    return [row(r[0], r[1], 118, 36, 0.55), row(r[1], r[2], 172, 46, 0)]; });
  const f = SCRIPT.follow.split(' '); CAPS.push({ words: f.map(q => [q, q === 'Follow']), t0: last + 0.6, t1: 1e9, y: 150, size: fit(f, 30), per: 0.05, veil: 0.55, track: 0, weight: 800, font: FONT, hold: true });
}
export function renderFrame(f, words = true) {
  const t = f / FPS + EPS; if (t < CUT[1]) shot1(C, t); else if (t < CUT[2]) shot2(C, t); else if (t < CUT[3]) shot3(C, t); else if (t < FALL) shot4a(C, t); else if (t < CUT[4]) shot4b(C, t); else if (t < CUT[5]) shot5(C, t); else shot6(C, t);
  grade.apply(C, f); screen(C); if (words) for (const k of CAPS) caption(C, t, k);
}
export function renderThumb() { renderFrame(Math.round((SCRIPT.thumb.at ?? 1) * FPS), false); drawThumb(C, S, FONT, SCRIPT.thumb.text); }
export async function init() {
  document.fonts.add(await new FontFace(FONT, 'url(/fonts/NotoSerifDevanagari-Variable.ttf)', { weight: '100 900' }).load());
  stage = new PuppetStage(S); grade = new Grade(S); night = N.leafSprites([...N.NIGHT, N.AUTUMN[1]]); deep = N.leafSprites(N.DEEP, 'rgba(90,100,50,.4)'); lit = N.leafSprites([...N.LIT, N.AUTUMN[0]], 'rgba(236,226,130,.7)'); dusk = N.leafSprites([...N.NIGHT, N.DEEP[0], N.AUTUMN[1]]); layCaptions();
}
window.film = { init, renderFrame, renderThumb, FRAMES, FPS };
