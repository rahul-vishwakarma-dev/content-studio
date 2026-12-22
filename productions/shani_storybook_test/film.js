// "Why does Shani Dev walk with a limp?" — silent 10 s look-development test in the storybook2d style.
import { RENDER } from '/studio/storybook2d/render_config.js';
import { W, H, TAU, clamp, lerp, ss, frac, rad, noise, canvas, curve, ribbon, shape, stroke, rng } from '/studio/storybook2d/ink.js';
import { PuppetStage, Grade, caption, silhouette, diya, glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import { shani, devotee, boy, SHANI } from '/studio/storybook2d/puppets.js';

export const FPS = RENDER.fps, FRAMES = 300;
const PX = RENDER.resolution_x * RENDER.resolution_percentage / 100, S = +(new URLSearchParams(location.search).get('scale') || PX / W); // ?scale= is only for quick stills
const CUT1 = 3.4, CUT2 = 7.8, EPS = 1e-6; // both changes are clean cuts: no frame ever holds two shots
const main = document.getElementById('c'); main.width = Math.round(W * S); main.height = Math.round(H * S);
const C = main.getContext('2d');
let stage, grade, night, deep, lit, blurPlant;

// ---- Shani's walk: feet are planted in world space; the bad (far) leg drags and the body dips over it ------------
const SC = 0.64, STRIDE = 64, START = -246, V0 = 62, STOP = 128, T1 = 5.75, TAIL = 2 * (STOP - START - V0 * T1) / V0; // TAIL: eases to a halt with no speed jump
function travel(t) { const q = START + V0 * Math.min(t, T1); if (t <= T1) return q; const u = clamp((t - T1) / TAIL); return q + (STOP - q) * (2 * u - u * u); }
const PH0 = 0.07;
function gait(t) {
  const D = travel(t), X = D + 3.9 * (Math.sin(TAU * ((D - STOP) / STRIDE + PH0)) - Math.sin(TAU * PH0)), ph = (X - STOP) / STRIDE + PH0, L = STRIDE / SC, GY = SHANI.groundY;
  // good leg (near): long stance, quick high swing. bad leg (far): short stance, slow swing with the toe scraping.
  const foot = (off, s, lead, lift, drag) => { const u = frac(ph + off); if (u < s) return { x: lead - u * L, y: GY, a: 0, st: Math.sin(Math.PI * u / s), u: u / s };
    const v = (u - s) / (1 - s), e = v * v * (3 - 2 * v), from = lead - s * L; return { x: lerp(from, lead, e), y: GY - Math.sin(Math.PI * v) * lift, a: rad(drag ? 27 * Math.sin(Math.PI * Math.min(1, v * 1.1)) : 24 * Math.sin(Math.PI * Math.min(1, v * 1.6)) - 9 * Math.sin(Math.PI * clamp(v * 2 - 1))), st: 0, u: 0 }; };
  const near = foot(0, 0.68, 42, 24, false), far = foot(0.5, 0.52, 14, 5, true), moving = 1 - ss(T1 + 0.15, T1 + TAIL, t);
  const reach = ss(6.05, 6.7, t) * (1 - ss(7.0, 7.6, t)), look = ss(5.9, 6.5, t); // stops, looks down at her, half raises a hand, lets it fall
  const w = far.st > 0 ? Math.pow(Math.sin(Math.PI * Math.pow(far.u, 0.72)), 1.3) : 0, sw = Math.sin(TAU * ph); // sharp drop onto the bad leg, slower recovery
  return { X, pose: { hipY: -6 + 20 * w + near.st, lean: rad(-1.5 + 10 * w), lid: look, headA: rad(-7.5 * w + 0.6 * Math.sin(t * 1.3) + 7 * look), sway: Math.sin(TAU * ph - 0.9) * (0.25 + 0.75 * moving), brow: -1.2 * w, feet: { near, far },
    reach, armN: [rad(22 + 13 * sw * moving - 6 * w + 20 * reach), rad(-12 + 20 * sw * moving - 8 * w + 88 * reach)], armF: [rad(-34 + 8 * sw * moving - 9 * w), rad(-25 + 6 * sw * moving - 3 * w)], bow: rad(-2 - 10 * w) } };
}
const drawShani = (g, s) => x => { x.translate(g.X, 655 - SHANI.groundY * s); x.scale(s, s); shani(x, g.pose); };

// ---- set data ---------------------------------------------------------------------------------------------------
const TX = 352, VT = N.growTree({ seed: 58, leaf: 46, kids: 5, twigs: 8, len: [54, 112], limbs: [
  [[344, 432], [318, 336], [230, 332], [52, 272], 24, 7], [[0, 0.34], [250, 270], [160, 240], [30, 172], 16, 5], [[351, 440], [338, 300], [376, 214], [300, 96], 31, 6], [[2, 0.4], [400, 226], [436, 156], [530, 124], 15, 5], [[358, 448], [394, 368], [470, 344], [620, 292], 22, 7], [[4, 0.32], [440, 296], [520, 252], [610, 190], 13, 4], [[2, 0.6], [300, 190], [226, 150], [104, 92], 12, 4]],
  keep: (x, y) => y < 352 - Math.max(0, 1 - Math.abs(x - 330) / 170) * 74 + 22 * Math.sin(x * 0.045) });
const FORE = N.growTree({ seed: 41, leaf: 54, kids: 4, twigs: 7, len: [44, 84], limbs: [[[-190, -60], [-110, -46], [-52, 4], [70, 26], 24, 6]], from: 0.42, keep: (x, y) => y < 128 && x < 100 });

function village(c, t, cam, o) {
  const S0 = () => c.setTransform(S, 0, 0, S, 0, 0), view = p => { S0(); c.translate(W / 2, 480); c.scale(cam.z, cam.z); c.translate(-(256 + (cam.x - 256) * p), -480 + cam.y); };
  S0(); N.sky(c, [[0, '#19202e'], [0.2, '#26374f'], [0.46, '#4c5466'], [0.7, '#857665'], [1, '#a88b60']]);
  view(0.12); N.stars(c, t, 5, 60, 300, -200, 700); N.star8(c, 322, 34, 10); N.star8(c, 60, 60, 6); N.star8(c, 420, 90, 5);
  view(0.22); N.cloud(c, 18, 250, 0.92, t); N.cloud(c, 470, 210, 0.62, t);
  glow(c, 260, 520, 330, '214,170,112', 0.34);
  view(0.3); N.hills(c, 516, '#41506a', '#6a6d70', 2, 30); V.haze(c, 440, 600, '196,164,118', 0.2);
  view(0.42); V.farTemple(c, 214, 566, 0.62, '#3f4b60'); V.palm(c, 300, 570, 74, '#3f4b60', t); V.palm(c, 318, 572, 56, '#3f4b60', t); V.palm(c, -20, 570, 66, '#3f4b60', t); N.hills(c, 556, '#344259', '#565c60', 7, 16); V.haze(c, 500, 640, '206,166,112', 0.26);
  view(0.6); V.groves(c, 12, -420, 760, 588, 17, '#36403f'); for (const [x, k] of [[-120, 0.72], [-66, 0.56], [178, 0.66], [246, 0.5], [420, 0.62]]) V.farHut(c, x, 594, k, '#3d3a3a', 'rgba(236,180,92,.9)'); V.haze(c, 540, 660, '216,170,108', 0.3);
  view(0.82); V.wall(c, -760, 900, 592, 634); V.house(c, -214, 634); V.house(c, -640, 634, 200, 104); V.well(c, 62, 634);
  view(1); V.ground(c, 632, '#65573f', '#2c261b'); V.pole(c, 96, 312, 640, t);
  for (let i = 0; i < 9; i++) diya(c, -455 + i * 56, 634, 0.72, t, i * 5 + 1, true);
  N.drawLeaves(c, VT.back, deep, t, 0.7);
  N.tree(c, { x: TX, top: 404, base: 652, wt: 48, wb: 66, grown: VT, a: '#6f5d4c', b: '#43352b' });
  V.trunkOffering(c, TX, 486, 25); V.crow(c, 446, 232, 0.8, t);
  V.shrine(c, 500, 650); V.plinth(c, 58, 640, 680, 356);
  for (const [x, y, l, k] of [[70, 262, 50, '#8e2f27'], [470, 196, 64, '#8e2f27']]) V.ribbonTie(c, x, y, l, k, t);
  V.bell(c, 150, 306, 62, 0.95, t); V.bell(c, 194, 292, 108, 1.05, t); V.bell(c, 24, 268, 84, 0.8, t);
  N.drawLeaves(c, VT.front, night, t); N.berries(c, VT.figs, t, 8);
  glow(c, 356, 640, 260, '255,190,96', 0.36); glow(c, 250, 665, 300, '255,180,86', 0.16);
  V.lampRow(c, 316, 548, 650, 6, 0.86, t, 30); 
  V.rangoli(c, 362, 786, 79); V.petals(c, 6, 40, 110, 480, 722, 830); for (const [x, y, s] of [[34, 716, 34], [128, 796, 40], [506, 800, 44], [-90, 700, 36], [-250, 730, 42], [-390, 705, 34]]) N.grass(c, x, y, s, '#3e4a2c', t, x);
  view(0.95); N.motes(c, t, 31, 22, [0, 380, 520, 760]);
  const cast = x => { x.translate(W / 2, 480); x.scale(cam.z, cam.z); x.translate(-cam.x, -480 + cam.y); }, g = gait(t), up = o.woman ? ss(5.95, 6.75, t) * (1 - ss(6.95, 7.55, t)) : 0;
  // his own shadow: thrown forward by the lamps behind him, and rising over the tree when he lifts his hand
  silhouette(c, S, cast, x => { x.translate(g.X + 8, 655); x.transform(1, 0, 0.3, -0.44, 0, 0); x.translate(0, -SHANI.groundY * SC); x.scale(SC, SC); shani(x, g.pose); }, { alpha: 0.85, blur: 1.8, fade: [720, 900] });
  silhouette(c, S, cast, x => { x.translate(TX - 60, 672 - 26 * up); x.scale(0.88, 0.88); x.translate(0, -SHANI.groundY); shani(x, { ...g.pose, hipY: 0, lean: 0.03, headA: 0.16, armN: [2.5 - 0.6 * up, 0.5 + 0.1 * Math.sin(t * 2)], armF: [-2.5 + 0.6 * up, -0.5], bow: 0, plain: true }); }, { alpha: 0.8 * up, blur: 2.6, fade: [520, 640] });
  // puppets
  const contact = (x, r) => { c.save(); c.translate(x, 657); c.scale(1, 0.13); const g = c.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, 'rgba(16,10,6,.65)'); g.addColorStop(1, 'rgba(16,10,6,0)'); c.fillStyle = g; c.fillRect(-r, -r, 2 * r, 2 * r); c.restore(); };
  view(1);
  if (g.X > -500) { contact(g.X, 60); stage.draw(c, x => { x.translate(W / 2, 480); x.scale(cam.z, cam.z); x.translate(-cam.x, -480 + cam.y); }, drawShani(g, SC), { halo: 0.85 }); }
  if (o.woman) {
    view(1); V.lampRow(c, 116, 176, 676, 2, 0.86, t, 60);
    // aarti-like offering, then palms joined at the chest
    const j = ss(5.15, 5.95, t), a = (t - 3.4) * 2.1, off = [84 + 7 * Math.cos(a), -124 + 6 * Math.sin(a)], pr = [56, -126 + Math.sin(t * 1.6) * 0.7], hnd = [lerp(off[0], pr[0], j), lerp(off[1], pr[1], j)];
    const bow = ss(5.6, 6.35, t), P = { hand: hnd, hand2: [hnd[0] + lerp(-5, 4, j), hnd[1] + lerp(9, 1, j)], ha: lerp(-0.34 + 0.1 * Math.sin(a), -0.62, j), headA: rad(1.2 * Math.sin(t * 1.1) + 11 * bow), blink: t > 5.95 || (t > 4.42 && t < 4.54), breathe: Math.sin(t * 2) * 0.8, braid: Math.sin(t * 1.2) * 1.5 };
    stage.draw(c, x => { x.translate(W / 2, 480); x.scale(cam.z, cam.z); x.translate(-cam.x, -480 + cam.y); x.translate(276, 688); x.scale(0.84, 0.84); }, x => devotee(x, P, k => diya(k, 0, 0, 0.85, t * (1 + 0.5 * up), 91)), { halo: 0.85, warm: 0.22 });
    view(1); V.lampRow(c, 392, 470, 684, 2, 0.95, t, 80);
  }
}
function shot1(c, t) {
  const g = gait(t), z = lerp(1.06, 1.02, ss(0, 3, t)), sx = 172; // eased tracking keeps him left of centre
  const cx = START + V0 * t - sx / z + W / 2 / z + 4; village(c, t, { x: cx, y: lerp(34, 28, ss(0, 3, t)), z }, { woman: false });
  c.setTransform(S, 0, 0, S, 0, 0); // near bough, upper right, drifting faster than the set
  c.save(); c.translate(452 - t * 26, 196 - t * 3); c.scale(-1, 1); c.translate(-60, 0); N.drawLeaves(c, FORE.back, deep, t); for (const q of FORE.wood) shape(c, ribbon(...q), { fill: '#4a3b30', lw: 1.8, shade: 0 }); for (const q of FORE.twig) { c.strokeStyle = 'rgba(40,28,18,.8)'; c.lineWidth = 1.5; c.stroke(curve(q, false)); } N.drawLeaves(c, FORE.front, night, t); N.berries(c, FORE.figs, t, 3); c.restore();
  c.save(); c.drawImage(blurPlant, 300 - t * 20, 700, 420, 270); c.restore();
}
function shot2(c, t) { const u = ss(3.2, 8.2, t), p = ss(3.6, 6.3, t); village(c, t, { x: lerp(296, 244, p), y: lerp(8, 2, u), z: lerp(1.01, 1.045, u) }, { woman: true }); } // opens on her alone, then eases left to let him in

// ---- shot 3 -----------------------------------------------------------------------------------------------------
const T3 = N.growTree({ seed: 21, leaf: 37, kids: 5, twigs: 9, len: [50, 108], tones: 5, limbs: [
  [[301, 450], [276, 358], [180, 350], [4, 300], 21, 6], [[0, 0.3], [236, 292], [150, 264], [26, 206], 14, 5], [[306, 458], [315, 316], [280, 232], [336, 124], 25, 5], [[2, 0.36], [352, 256], [420, 218], [528, 188], 14, 4], [[310, 466], [342, 390], [430, 368], [566, 324], 19, 6], [[4, 0.34], [398, 312], [470, 284], [566, 252], 12, 4], [[2, 0.55], [250, 214], [190, 168], [112, 142], 11, 4]],
  keep: (x, y) => y > 74 + 0.0011 * (x - 275) ** 2 && y < 388 - Math.max(0, 1 - Math.abs(x - 292) / 185) * 88 + 22 * Math.sin(x * 0.05 + 1) });
function shot3(c, t) {
  const u = ss(7.2, 10.8, t), z = lerp(1.0, 1.06, u), view = p => { c.setTransform(S, 0, 0, S, 0, 0); const k = 1 + (z - 1) * p; c.translate(256, 580); c.scale(k, k); c.translate(-256 + (u - 0.5) * 18 * (p - 0.8), -580); };
  c.setTransform(S, 0, 0, S, 0, 0); N.sky(c, [[0, '#101722'], [0.25, '#1a2738'], [0.52, '#323b4b'], [0.74, '#525257'], [1, '#6b6153']]);
  view(0.2); N.stars(c, t, 15, 55, 400); N.star8(c, 40, 60, 6); N.star8(c, 470, 46, 7); glow(c, 230, 520, 330, '150,136,120', 0.3);
  // far ridge, lake, near bank: each paler with distance
  view(0.4); N.hills(c, 528, '#33445c', '#2b3a50', 4, 34, 'rgba(24,22,28,.7)'); V.haze(c, 480, 620, '150,146,140', 0.14); view(0.46); V.farTemple(c, 104, 566, 0.42, '#33425a'); V.palm(c, 60, 568, 46, '#33425a', t); V.palm(c, 412, 566, 54, '#33425a', t); V.palm(c, 432, 567, 40, '#33425a', t); view(0.4); glow(c, 256, 566, 300, '120,136,152', 0.22);
  c.fillStyle = 'rgba(160,178,196,.15)'; const r = rng(4); for (let i = 0; i < 22; i++) { const x = r() * 512, y = 566 + r() * 38, w = 14 + r() * 40; c.globalAlpha = 0.4 + 0.6 * noise(t * 0.7, i); c.fillRect(x, y, w, 1.2); } c.globalAlpha = 1;
  view(0.6); N.hills(c, 610, '#1f2c22', '#253022', 9, 16, 'rgba(14,18,14,.7)');
  view(1); V.ground(c, 622, '#45452e', '#20261a'); N.drawLeaves(c, T3.back, deep, t, 0.7);
  N.tree(c, { x: 306, top: 424, base: 632, wt: 36, wb: 52, grown: T3, a: '#7d6850', b: '#493928', seed: 11 });
  N.drawLeaves(c, T3.front, lit, t); N.berries(c, T3.figs, t, 5, 3.8);
  // stone seat, then a wide soft halo behind the child
  V.plinth(c, 150, 420, 640, 0); const pul = 1 + 0.03 * Math.sin(t * 1.5); glow(c, 238, 596, 230, '232,164,82', 0.34); glow(c, 238, 594, 108 * pul, '255,204,120', 0.6); glow(c, 238, 590, 54 * pul, '255,230,176', 0.42);
  c.save(); c.translate(240, 652); c.scale(1, 0.1); const q = c.createRadialGradient(0, 0, 0, 0, 0, 50); q.addColorStop(0, 'rgba(16,10,6,.6)'); q.addColorStop(1, 'rgba(16,10,6,0)'); c.fillStyle = q; c.fillRect(-70, -70, 140, 140); c.restore();
  diya(c, 290, 645, 0.52, t, 3); diya(c, 184, 645, 0.44, t, 12);
  const P = { breathe: Math.sin(t * 2.1) * 1.1, headA: rad(-3 + 5 * ss(8.5, 9.6, t) + Math.sin(t * 0.9)), blink: t > 9.16 && t < 9.28, lift: 2 * Math.sin(t * 0.9) };
  stage.draw(c, x => { x.translate(256, 580); x.scale(z, z); x.translate(-256 + (u - 0.5) * 3.6, -580); x.translate(238, 650); x.scale(0.635, 0.635); }, x => boy(x, P), { halo: 0.95, rgb: '255,206,126', warm: 0.12, cool: 0 });
  view(1); V.petals(c, 17, 10, 60, 420, 676, 730); for (const [x, y, s] of [[64, 680, 28], [386, 684, 28], [452, 664, 34]]) N.grass(c, x, y, s, '#3a472a', t, x);
  view(1.1); N.motes(c, t, 71, 26, [20, 400, 500, 720], '240,226,150');
  // foreground vegetation in two depths; the nearest fronds run off the bottom of the frame
  const f = (x, y, l, a, b, p, w, k) => N.frond(c, x, y, l, a, b, k, t, p, w), M = '#17201a', K = '#070a08';
  view(1.6); f(590, 806, 300, -2.35, -0.7, 1, 6, M); f(-96, 806, 280, -0.85, 0.65, 2, 6, M); f(540, 830, 330, -1.95, -0.8, 21, 6, M); f(-60, 850, 290, -1.25, 0.6, 22, 6, M);
  c.setTransform(S, 0, 0, S, 0, 0); const dk = c.createLinearGradient(0, 730, 0, 900); dk.addColorStop(0, 'rgba(7,10,9,0)'); dk.addColorStop(1, 'rgba(7,10,9,.88)'); c.fillStyle = dk; c.fillRect(0, 730, W, 180);
  view(2.3); f(470, 930, 320, -1.75, -1.1, 3, 9, K); f(580, 880, 330, -2.2, -0.75, 4, 9, K); f(520, 950, 300, -1.45, 0.7, 5, 9, K); f(440, 960, 260, -1.95, -0.5, 6, 8, K); f(600, 940, 360, -2.0, -0.6, 7, 9, K);
  f(30, 930, 300, -1.4, 1.0, 8, 9, K); f(-60, 890, 320, -0.95, 0.75, 9, 9, K); f(-20, 960, 310, -1.65, -0.6, 10, 9, K); f(70, 970, 260, -1.2, 0.5, 11, 8, K); f(-80, 950, 350, -1.15, 0.55, 12, 9, K);
}

const CAPS = [
  { words: [['Why'], ['does'], ['Shani', 1], ['Dev', 1]], t0: -0.2, t1: 1.56, y: 132 }, { words: [['Walk'], ['with'], ['a'], ['limp?', 1]], t0: 1.64, t1: 3.4, y: 132, cutOut: true },
  { words: [['And'], ['those'], ['who'], ['worship', 1]], t0: 3.4, t1: 4.84, y: 132, cutIn: true, veil: 0.56 }, { words: [['On'], ['Saturdays,', 1]], t0: 4.92, t1: 5.9, y: 132, veil: 0.56 }, { words: [['Why'], ['does'], ['he'], ['spare', 1], ['them?']], t0: 5.98, t1: 7.8, y: 132, cutOut: true, veil: 0.56 },
  { words: [['The'], ['answer,', 1]], t0: 7.8, t1: 8.76, y: 722, size: 28, per: 0.1, cutIn: true }, { words: [['Is'], ['an'], ['orphan', 1], ['boy.', 1]], t0: 8.84, t1: 10, y: 722, size: 28, hold: true }];

export function renderFrame(f) {
  const t = f / FPS; (t < CUT1 - EPS ? shot1 : t < CUT2 - EPS ? shot2 : shot3)(C, t);
  grade.apply(C, f); C.setTransform(S, 0, 0, S, 0, 0); for (const k of CAPS) caption(C, t, k);
}
export async function init() {
  const ff = new FontFace('Cinzel', 'url(/fonts/Cinzel.ttf)', { weight: '400 900' }); document.fonts.add(await ff.load());
  stage = new PuppetStage(S); grade = new Grade(S); night = N.leafSprites([...N.NIGHT, N.AUTUMN[1]]); deep = N.leafSprites(N.DEEP, 'rgba(90,100,50,.4)'); lit = N.leafSprites([...N.LIT, N.AUTUMN[0]], 'rgba(236,226,130,.7)');
  const p = canvas(420, 260), x = p.getContext('2d'); x.filter = 'blur(9px)'; const r = rng(2); for (let i = 0; i < 13; i++) { const a = -Math.PI / 2 + (i / 12 - 0.5) * 2.5, l = 90 + r() * 80; x.fillStyle = '#050403'; x.fill(ribbon([200, 250], [200 + Math.cos(a) * l * 0.4, 250 + Math.sin(a) * l * 0.6], [200 + Math.cos(a) * l * 0.8, 250 + Math.sin(a) * l * 0.95], [200 + Math.cos(a) * l * 1.2, 250 + Math.sin(a) * l * 0.95], 30, 5)); } blurPlant = p;
}
window.film = { init, renderFrame, FRAMES, FPS, gait };
