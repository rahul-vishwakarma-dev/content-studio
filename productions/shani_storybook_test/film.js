// "Why does Shani Dev walk with a limp?" — silent 10 s look-development test in the storybook2d style.
import { W, H, TAU, clamp, lerp, ss, frac, rad, noise, canvas, curve, ribbon, shape, stroke, rng } from '/studio/storybook2d/ink.js';
import { PuppetStage, Grade, caption, diya, glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import { shani, devotee, boy, SHANI } from '/studio/storybook2d/puppets.js';

export const FPS = 30, FRAMES = 300;
const S = +(new URLSearchParams(location.search).get('scale') || 1080 / W);
const CUT1 = 3.4, CUT2 = 7.8, EPS = 1e-6; // both changes are clean cuts: no frame ever holds two shots
const main = document.getElementById('c'); main.width = Math.round(W * S); main.height = Math.round(H * S);
const C = main.getContext('2d');
let stage, grade, night, deep, lit, blurPlant;

// ---- Shani's walk: feet are planted in world space; the bad (far) leg drags and the body dips over it ------------
const SC = 0.86, STRIDE = 86, START = -300, V0 = 74, STOP = 158, T1 = 5.9, TAIL = 2 * (STOP - START - V0 * T1) / V0; // TAIL: eases to a halt with no speed jump
function travel(t) { const q = START + V0 * Math.min(t, T1); if (t <= T1) return q; const u = clamp((t - T1) / TAIL); return q + (STOP - q) * (2 * u - u * u); }
const PH0 = 0.07;
function gait(t) {
  const D = travel(t), X = D + 5.2 * (Math.sin(TAU * ((D - STOP) / STRIDE + PH0)) - Math.sin(TAU * PH0)), ph = (X - STOP) / STRIDE + PH0, L = STRIDE / SC, GY = SHANI.groundY;
  // good leg (near): long stance, quick high swing. bad leg (far): short stance, slow swing with the toe scraping.
  const foot = (off, s, lead, lift, drag) => { const u = frac(ph + off); if (u < s) return { x: lead - u * L, y: GY, a: 0, st: Math.sin(Math.PI * u / s), u: u / s };
    const v = (u - s) / (1 - s), e = v * v * (3 - 2 * v), from = lead - s * L; return { x: lerp(from, lead, e), y: GY - Math.sin(Math.PI * v) * lift, a: rad(drag ? 27 * Math.sin(Math.PI * Math.min(1, v * 1.1)) : 24 * Math.sin(Math.PI * Math.min(1, v * 1.6)) - 9 * Math.sin(Math.PI * clamp(v * 2 - 1))), st: 0, u: 0 }; };
  const near = foot(0, 0.68, 42, 24, false), far = foot(0.5, 0.52, 14, 5, true), moving = 1 - ss(T1 + 0.15, T1 + TAIL, t);
  const w = far.st > 0 ? Math.pow(Math.sin(Math.PI * Math.pow(far.u, 0.72)), 1.3) : 0, sw = Math.sin(TAU * ph); // sharp drop onto the bad leg, slower recovery
  return { X, pose: { hipY: -6 + 20 * w + near.st, lean: rad(-1.5 + 10 * w), headA: rad(-7.5 * w + 0.6 * Math.sin(t * 1.3)), sway: Math.sin(TAU * ph - 0.9) * (0.25 + 0.75 * moving), brow: -1.2 * w, feet: { near, far },
    armN: [rad(22 + 13 * sw * moving - 6 * w), rad(-12 + 20 * sw * moving - 8 * w)], armF: [rad(-34 + 8 * sw * moving - 9 * w), rad(-25 + 6 * sw * moving - 3 * w)], bow: rad(-2 - 10 * w) } };
}
const drawShani = (g, s) => x => { x.translate(g.X, 655 - SHANI.groundY * s); x.scale(s, s); shani(x, g.pose); };

// ---- set data ---------------------------------------------------------------------------------------------------
const TX = 352, VT = N.growTree({ seed: 58, leaf: 50, kids: 4, twigs: 6, len: [64, 128], limbs: [
  [[342, 392], [312, 306], [214, 316], [92, 262], 34, 9], [[346, 386], [306, 276], [262, 244], [168, 142], 29, 8], [[352, 388], [336, 262], [372, 184], [318, 52], 30, 7], [[358, 386], [392, 272], [384, 214], [462, 118], 27, 7], [[362, 394], [404, 322], [470, 318], [598, 236], 33, 9], [[0, 0.42], [196, 256], [120, 246], [14, 196], 17, 5], [[4, 0.42], [470, 262], [508, 196], [590, 150], 15, 5], [[2, 0.45], [310, 180], [240, 120], [214, 28], 14, 5]],
  keep: (x, y) => y < 330 - Math.max(0, 1 - Math.abs(x - 330) / 150) * 70 + 26 * Math.sin(x * 0.045) }) ;
const FORE = N.growTree({ seed: 41, leaf: 60, kids: 4, twigs: 5, len: [44, 84], limbs: [[[-190, -60], [-110, -46], [-52, 4], [70, 26], 24, 6]], from: 0.42, keep: (x, y) => y < 128 && x < 100 });

function village(c, t, cam, o) {
  const S0 = () => c.setTransform(S, 0, 0, S, 0, 0), view = p => { S0(); c.translate(W / 2, 480); c.scale(cam.z, cam.z); c.translate(-(256 + (cam.x - 256) * p), -480 + cam.y); };
  S0(); N.sky(c, [[0, '#19202e'], [0.2, '#26374f'], [0.46, '#4c5466'], [0.7, '#857665'], [1, '#a88b60']]);
  view(0.12); N.stars(c, t, 5, 60, 300, -200, 700); N.star8(c, 322, 34, 10); N.star8(c, 60, 60, 6); N.star8(c, 420, 90, 5);
  view(0.22); N.cloud(c, 18, 250, 0.92, t); N.cloud(c, 470, 210, 0.62, t);
  glow(c, 260, 520, 330, '214,170,112', 0.34);
  view(0.34); N.hills(c, 520, '#34435a', '#5b6064', 2, 26); N.hills(c, 556, '#2c3a50', '#4d5458', 7, 18);
  view(0.82); V.wall(c, -760, 900, 592, 634); V.house(c, -214, 634); V.house(c, -640, 634, 200, 104); V.well(c, 62, 634);
  view(1); V.ground(c, 632, '#65573f', '#2c261b'); V.pole(c, 96, 312, 640, t);
  for (let i = 0; i < 9; i++) diya(c, -455 + i * 56, 634, 0.72, t, i * 5 + 1, true);
  N.foliageMass(c, VT.dabs, 'rgba(32,46,34,.5)'); N.drawLeaves(c, VT.back, deep, t, 0.7);
  N.tree(c, { x: TX, top: 352, base: 652, wt: 64, wb: 84, grown: VT, a: '#6f5d4c', b: '#43352b' });
  V.trunkOffering(c, TX, 486, 34); V.crow(c, 446, 232, 0.8, t);
  V.shrine(c, 500, 650); V.plinth(c, 58, 640, 680, 356);
  for (const [x, y, l, k] of [[70, 262, 50, '#8e2f27'], [262, 150, 84, '#b58a32'], [470, 196, 64, '#8e2f27'], [340, 150, 58, '#b58a32']]) V.ribbonTie(c, x, y, l, k, t);
  V.bell(c, 150, 306, 62, 0.95, t); V.bell(c, 194, 292, 108, 1.05, t); V.bell(c, 24, 268, 84, 0.8, t);
  N.drawLeaves(c, VT.front, night, t); N.berries(c, VT.figs, t, 8);
  glow(c, 356, 640, 260, '255,190,96', 0.36); glow(c, 250, 665, 300, '255,180,86', 0.16);
  V.lampRow(c, 316, 548, 650, 6, 0.86, t, 30); 
  V.rangoli(c, 362, 786, 79); V.petals(c, 6, 40, 110, 480, 722, 830); for (const [x, y, s] of [[34, 716, 34], [128, 796, 40], [506, 800, 44], [-90, 700, 36], [-250, 730, 42], [-390, 705, 34]]) N.grass(c, x, y, s, '#3e4a2c', t, x);
  view(0.95); N.motes(c, t, 31, 22, [0, 380, 520, 760]);
  if (o.woman) shadowHand(c, t, view);
  // puppets
  const contact = (x, r) => { c.save(); c.translate(x, 657); c.scale(1, 0.13); const g = c.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, 'rgba(16,10,6,.65)'); g.addColorStop(1, 'rgba(16,10,6,0)'); c.fillStyle = g; c.fillRect(-r, -r, 2 * r, 2 * r); c.restore(); };
  const g = gait(t); view(1);
  if (g.X > -500) { contact(g.X, 82); stage.draw(c, x => { x.translate(W / 2, 480); x.scale(cam.z, cam.z); x.translate(-cam.x, -480 + cam.y); }, drawShani(g, SC), { halo: 0.85 }); }
  if (o.woman) {
    view(1); V.lampRow(c, 116, 176, 676, 2, 0.86, t, 60);
    // aarti-like offering, then palms joined at the chest
    const j = ss(5.0, 5.75, t), a = (t - 3.4) * 2.1, off = [84 + 7 * Math.cos(a), -124 + 6 * Math.sin(a)], pr = [50, -136 + Math.sin(t * 1.6) * 0.7], hnd = [lerp(off[0], pr[0], j), lerp(off[1], pr[1], j)];
    const bow = ss(5.3, 6.1, t), P = { hand: hnd, hand2: [hnd[0] + lerp(-5, 4, j), hnd[1] + lerp(9, 1, j)], ha: lerp(-0.42 + 0.12 * Math.sin(a), -1.32, j), headA: rad(1.2 * Math.sin(t * 1.1) + 11 * bow), blink: t > 5.6 || (t > 4.42 && t < 4.54), breathe: Math.sin(t * 2) * 0.8, braid: Math.sin(t * 1.2) * 1.5 };
    stage.draw(c, x => { x.translate(W / 2, 480); x.scale(cam.z, cam.z); x.translate(-cam.x, -480 + cam.y); x.translate(272, 688); x.scale(0.98, 0.98); }, x => devotee(x, P), { halo: 0.85, warm: 0.22 });
    view(1); V.lampRow(c, 392, 470, 684, 2, 0.95, t, 80);
  }
}
/** Saturn's dread: the shadow of a great hand slides across the trunk above the worshipper, then withdraws. */
let shC, shB; function shadowHand(c, t, view) {
  const a = ss(5.75, 6.45, t) * (1 - ss(6.95, 7.5, t)); if (a <= 0) return; shC ||= canvas(W / 2, H / 2); shB ||= canvas(W / 2, H / 2);
  const x = shC.getContext('2d'), dx = -58 * (1 - a), curl = 0.12 * Math.sin(t * 2.4); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, 400, 500); x.scale(0.5, 0.5); x.translate(dx, 40 - 10 * (1 - a)); x.fillStyle = '#0d0a0c';
  x.fill(ribbon([120, 440], [190, 352], [250, 348], [322, 384], 62, 34)); x.fill(curve([[306, 366], [336, 362], [366, 380], [372, 404], [348, 414], [318, 406], [302, 388]]));
  for (const [bx, by, ang, l, w] of [[364, 384, -0.05, 84, 14], [362, 397, 0.42, 96, 14], [350, 406, 0.86, 94, 14], [334, 407, 1.28, 78, 13], [314, 398, 1.95, 56, 14]]) { const g = ang + curl, h = g + 0.62; const k = [bx + Math.cos(g) * l * 0.5, by + Math.sin(g) * l * 0.5], e = [k[0] + Math.cos(h) * l * 0.55, k[1] + Math.sin(h) * l * 0.55]; x.fill(ribbon([bx - Math.cos(g) * 8, by - Math.sin(g) * 8], k, k, e, w, 3.5)); }
  const y = shB.getContext('2d'); y.clearRect(0, 0, 400, 500); y.filter = 'blur(2px)'; y.drawImage(shC, 0, 0); y.filter = 'none';
  view(1); c.save(); c.globalAlpha = 0.78 * a; c.globalCompositeOperation = 'multiply'; c.drawImage(shB, 0, 0, W, H); c.restore();
}

function shot1(c, t) {
  const g = gait(t), z = lerp(1.16, 1.1, ss(0, 3, t)), sx = 172; // eased tracking keeps him left of centre
  const cx = -300 + V0 * t - sx / z + W / 2 / z + 4; village(c, t, { x: cx, y: lerp(46, 38, ss(0, 3, t)), z }, { woman: false });
  c.setTransform(S, 0, 0, S, 0, 0); // near bough, upper right, drifting faster than the set
  c.save(); c.translate(452 - t * 26, 196 - t * 3); c.scale(-1, 1); c.translate(-60, 0); N.foliageMass(c, FORE.dabs, 'rgba(30,44,32,.5)'); N.drawLeaves(c, FORE.back, deep, t); for (const q of FORE.wood) shape(c, ribbon(...q), { fill: '#4a3b30', lw: 1.8, shade: 0 }); for (const q of FORE.twig) { c.strokeStyle = 'rgba(40,28,18,.8)'; c.lineWidth = 1.5; c.stroke(curve(q, false)); } N.drawLeaves(c, FORE.front, night, t); N.berries(c, FORE.figs, t, 3); c.restore();
  c.save(); c.drawImage(blurPlant, -110 - t * 14, 668, 460, 290); c.restore();
}
function shot2(c, t) { const u = ss(3.2, 8.2, t); village(c, t, { x: lerp(230, 246, u), y: lerp(6, 0, u), z: lerp(0.965, 1.01, u) }, { woman: true }); }

// ---- shot 3 -----------------------------------------------------------------------------------------------------
const T3 = N.growTree({ seed: 7, leaf: 40, kids: 4, twigs: 7, len: [58, 120], tones: 5, limbs: [
  [[298, 412], [264, 334], [176, 344], [38, 286], 31, 8], [[301, 406], [254, 296], [196, 276], [70, 190], 27, 7], [[306, 408], [286, 290], [312, 214], [252, 104], 27, 6], [[311, 406], [342, 296], [338, 222], [446, 128], 25, 6], [[314, 412], [360, 334], [430, 344], [560, 268], 30, 8], [[0, 0.45], [130, 306], [60, 236], [-34, 226], 16, 5], [[4, 0.36], [430, 290], [470, 214], [560, 190], 15, 5], [[1, 0.6], [166, 200], [130, 160], [118, 100], 13, 4]],
  keep: (x, y) => y < 372 - Math.max(0, 1 - Math.abs(x - 285) / 170) * 92 + 24 * Math.sin(x * 0.05 + 1) });
function shot3(c, t) {
  const u = ss(7.2, 10.8, t), z = lerp(1.0, 1.06, u), view = p => { c.setTransform(S, 0, 0, S, 0, 0); const k = 1 + (z - 1) * p; c.translate(256, 580); c.scale(k, k); c.translate(-256 + (u - 0.5) * 18 * (p - 0.8), -580); };
  c.setTransform(S, 0, 0, S, 0, 0); N.sky(c, [[0, '#101722'], [0.25, '#1a2738'], [0.52, '#323b4b'], [0.74, '#525257'], [1, '#6b6153']]);
  view(0.2); N.stars(c, t, 15, 55, 400); N.star8(c, 40, 60, 6); N.star8(c, 470, 46, 7); glow(c, 230, 520, 330, '150,136,120', 0.3);
  // far ridge, lake, near bank: each paler with distance
  view(0.4); N.hills(c, 528, '#33445c', '#2b3a50', 4, 34, 'rgba(24,22,28,.7)'); glow(c, 256, 566, 300, '120,136,152', 0.22);
  c.fillStyle = 'rgba(160,178,196,.15)'; const r = rng(4); for (let i = 0; i < 22; i++) { const x = r() * 512, y = 566 + r() * 38, w = 14 + r() * 40; c.globalAlpha = 0.4 + 0.6 * noise(t * 0.7, i); c.fillRect(x, y, w, 1.2); } c.globalAlpha = 1;
  view(0.6); N.hills(c, 610, '#1f2c22', '#253022', 9, 16, 'rgba(14,18,14,.7)');
  view(1); V.ground(c, 622, '#45452e', '#20261a'); N.foliageMass(c, T3.dabs, 'rgba(34,50,30,.55)'); N.drawLeaves(c, T3.back, deep, t, 0.7);
  N.tree(c, { x: 306, top: 372, base: 632, wt: 52, wb: 74, grown: T3, a: '#7d6850', b: '#493928', seed: 11 });
  N.drawLeaves(c, T3.front, lit, t); N.berries(c, T3.figs, t, 5, 3.8);
  // stone seat, then a wide soft halo behind the child
  V.plinth(c, 126, 440, 640, 0); const pul = 1 + 0.03 * Math.sin(t * 1.5); glow(c, 208, 590, 250, '232,164,82', 0.34); glow(c, 208, 580, 128 * pul, '255,204,120', 0.6); glow(c, 208, 576, 66 * pul, '255,230,176', 0.42);
  c.save(); c.translate(210, 652); c.scale(1, 0.1); const q = c.createRadialGradient(0, 0, 0, 0, 0, 62); q.addColorStop(0, 'rgba(16,10,6,.6)'); q.addColorStop(1, 'rgba(16,10,6,0)'); c.fillStyle = q; c.fillRect(-70, -70, 140, 140); c.restore();
  diya(c, 268, 642, 0.62, t, 3); diya(c, 146, 643, 0.5, t, 12);
  const P = { breathe: Math.sin(t * 2.1) * 1.1, headA: rad(-3 + 5 * ss(8.5, 9.6, t) + Math.sin(t * 0.9)), blink: t > 9.16 && t < 9.28, lift: 2 * Math.sin(t * 0.9) };
  stage.draw(c, x => { x.translate(256, 580); x.scale(z, z); x.translate(-256 + (u - 0.5) * 3.6, -580); x.translate(208, 650); x.scale(0.82, 0.82); }, x => boy(x, P), { halo: 0.95, rgb: '255,206,126', warm: 0.12, cool: 0 });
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
  { words: [['And'], ['those'], ['who'], ['worship', 1]], t0: 3.4, t1: 4.84, y: 132, cutIn: true }, { words: [['On'], ['Saturdays,', 1]], t0: 4.92, t1: 5.9, y: 132 }, { words: [['Why'], ['does'], ['he'], ['spare', 1], ['them?']], t0: 5.98, t1: 7.8, y: 132, size: 25, cutOut: true },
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
