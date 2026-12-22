// "Why does Shani Dev walk with a limp?" — silent 10 s look-development test in the storybook2d style.
import { W, H, TAU, clamp, lerp, ss, frac, rad, noise, canvas, curve, ribbon, shape, stroke, rng } from '/studio/storybook2d/ink.js';
import { PuppetStage, Grade, caption, diya, glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import { shani, devotee, boy, SHANI } from '/studio/storybook2d/puppets.js';

export const FPS = 30, FRAMES = 300;
const S = +(new URLSearchParams(location.search).get('scale') || 1080 / W);
const CUT1 = 3.4, CUT2 = 7.8, X2 = 0.2; // clean cut inside the same set, then a soft dissolve (half-length X2)
const main = document.getElementById('c'); main.width = Math.round(W * S); main.height = Math.round(H * S);
const C = main.getContext('2d'), alt = canvas(main.width, main.height), A = alt.getContext('2d');
let stage, grade, night, deep, lit, autumn, blurPlant;

// ---- Shani's walk: feet are planted in world space; the bad (far) leg drags and the body dips over it ------------
const SC = 0.86, STRIDE = 90, V0 = 69, STOP = 168, T1 = 6.43, TAIL = 0.7;
function travel(t) { const q = -300 + V0 * Math.min(t, T1); if (t <= T1) return q; const rest = STOP - (-300 + V0 * T1), u = clamp((t - T1) / TAIL); return q + rest * (2 * u - u * u) * 1; }
function gait(t) {
  const D = travel(t), X = D + 4.2 * (Math.sin(TAU * ((D - STOP) / STRIDE + 0.05)) - Math.sin(TAU * 0.05)), ph = (X - STOP) / STRIDE + 0.05, L = STRIDE / SC, GY = SHANI.groundY;
  const foot = (off, s, lead, lift, drag) => { const u = frac(ph + off); if (u < s) return { x: lead - u * L, y: GY, a: 0, st: Math.sin(Math.PI * u / s) };
    const v = (u - s) / (1 - s), e = v * v * (3 - 2 * v), from = lead - s * L; return { x: lerp(from, lead, e), y: GY - Math.sin(Math.PI * v) * lift, a: rad(drag ? 20 * Math.sin(Math.PI * Math.min(1, v * 1.15)) : 24 * Math.sin(Math.PI * Math.min(1, v * 1.6)) - 9 * Math.sin(Math.PI * clamp(v * 2 - 1))), st: 0 }; };
  const near = foot(0, 0.66, 41, 21, false), far = foot(0.5, 0.56, 17, 7, true), w = Math.pow(far.st, 1.4), moving = 1 - ss(T1 + 0.2, T1 + TAIL, t), sw = Math.sin(TAU * ph);
  return { X, pose: { hipY: -5 + 15 * w + near.st, lean: rad(-1 + 6.5 * w), headA: rad(-4.5 * w + 0.6 * Math.sin(t * 1.3)), sway: Math.sin(TAU * ph - 0.9) * (0.25 + 0.75 * moving), feet: { near, far },
    armN: [rad(20 + 15 * sw * moving), rad(-14 + 20 * sw * moving)], armF: [rad(-36 + 9 * sw * moving), rad(-26 + 7 * sw * moving)], bow: rad(-2 - 6.5 * w) } };
}
const drawShani = (g, s) => x => { x.translate(g.X, 655 - SHANI.groundY * s); x.scale(s, s); shani(x, g.pose); };

// ---- set data ---------------------------------------------------------------------------------------------------
const TX = 352, BO = [
  [[334, 352], [290, 300], [200, 262], [60, 262], 27, 9], [[338, 350], [290, 270], [230, 210], [110, 170], 25, 7], [[344, 348], [320, 250], [290, 190], [250, 60], 24, 8], [[352, 348], [352, 250], [372, 160], [366, 20], 24, 9],
  [[362, 348], [392, 260], [430, 190], [500, 120], 25, 9], [[368, 352], [410, 300], [470, 262], [600, 236], 27, 10], [[330, 356], [270, 320], [190, 300], [90, 306], 18, 6], [[232, 214], [200, 180], [180, 130], [120, 90], 13, 5]];
const VL = { back: N.cluster([[120, 120, 110, 60, 20], [290, 60, 130, 60, 24], [440, 90, 110, 70, 20], [30, 200, 60, 40, 9]], 21, 50, 2), front: N.cluster([[50, 215, 80, 45, 15], [150, 185, 60, 45, 12], [110, 292, 70, 28, 10], [212, 268, 36, 42, 8], [240, 130, 50, 40, 9], [330, 100, 60, 45, 9], [430, 160, 45, 55, 10], [505, 260, 34, 50, 8], [560, 200, 50, 60, 9], [330, 200, 20, 16, 2]], 4, 47, 4) };
const FORE = N.cluster([[40, 20, 60, 30, 9], [80, 62, 44, 34, 8], [8, 74, 34, 28, 6], [112, 112, 20, 16, 3]], 13, 62, 4);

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
  N.drawLeaves(c, VL.back, deep, t, 0.7);
  N.tree(c, { x: TX, top: 340, base: 652, wt: 62, wb: 122, boughs: BO, a: '#6e5c4b', b: '#42342a' });
  V.trunkOffering(c, TX, 486, 34); V.crow(c, 446, 232, 0.8, t);
  V.shrine(c, 500, 650); V.plinth(c, 58, 640, 680, 356);
  for (const [x, y, l, k] of [[70, 262, 50, '#8e2f27'], [262, 150, 84, '#b58a32'], [470, 196, 64, '#8e2f27'], [340, 150, 58, '#b58a32']]) V.ribbonTie(c, x, y, l, k, t);
  V.bell(c, 150, 306, 62, 0.95, t); V.bell(c, 194, 292, 108, 1.05, t); V.bell(c, 24, 268, 84, 0.8, t);
  N.drawLeaves(c, VL.front, night, t); N.berries(c, [[132, 322], [218, 306], [86, 318], [250, 196], [392, 172], [494, 304], [320, 218], [28, 250]], t, 8);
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
    const j = ss(5.35, 6.0, t), a = (t - 3.4) * 2.1, off = [70 + 9 * Math.cos(a), -112 + 8 * Math.sin(a)], pr = [47, -118 + Math.sin(t * 1.6) * 0.8], hnd = [lerp(off[0], pr[0], j), lerp(off[1], pr[1], j)];
    const bow = ss(5.5, 6.3, t), P = { hand: hnd, hand2: [hnd[0] + lerp(-5, 4, j), hnd[1] + lerp(9, 1, j)], ha: lerp(-0.5 + 0.12 * Math.sin(a), -1.45, j), headA: rad(1.5 * Math.sin(t * 1.1) + 8 * bow), blink: t > 5.75 || (t > 4.42 && t < 4.54), breathe: Math.sin(t * 2) * 0.8, braid: Math.sin(t * 1.2) * 1.5 };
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
  c.save(); c.translate(452 - t * 26, 196 - t * 3); c.scale(-1, 1); c.translate(-60, 0); shape(c, ribbon([-190, -60], [-110, -40], [-40, 10], [96, 60], 30, 6), { fill: '#4a3b30', lw: 2.3 }); N.drawLeaves(c, FORE, night, t); N.berries(c, [[60, 92], [100, 118], [20, 98]], t, 3); c.restore();
  c.save(); c.drawImage(blurPlant, -110 - t * 14, 668, 460, 290); c.restore();
}
function shot2(c, t) { const u = ss(3.2, 8.2, t); village(c, t, { x: lerp(292, 254, u), y: lerp(2, -3, u), z: lerp(1.0, 1.045, u) }, { woman: true }); }

// ---- shot 3 -----------------------------------------------------------------------------------------------------
const B3 = [[[292, 362], [230, 300], [130, 290], [-20, 296], 25, 8], [[296, 358], [250, 280], [190, 230], [120, 176], 23, 7], [[302, 356], [280, 270], [262, 210], [226, 130], 21, 7], [[310, 354], [308, 260], [330, 190], [334, 110], 22, 7], [[318, 356], [350, 280], [390, 230], [452, 150], 23, 7], [[324, 360], [370, 310], [430, 288], [540, 280], 25, 8], [[290, 368], [240, 336], [190, 316], [110, 322], 15, 5], [[326, 366], [370, 334], [410, 326], [480, 336], 14, 5]];
const L3 = { back: N.cluster([[256, 130, 170, 60, 30], [90, 220, 110, 60, 20], [430, 220, 100, 60, 20]], 3, 38, 2), front: N.cluster([[60, 250, 78, 52, 25], [140, 185, 66, 48, 20], [232, 138, 66, 42, 19], [336, 134, 66, 40, 19], [430, 176, 58, 46, 18], [486, 262, 48, 58, 17], [110, 345, 46, 26, 9], [166, 300, 36, 30, 7], [448, 338, 34, 26, 6], [300, 246, 46, 26, 6], [380, 250, 30, 24, 4], [18, 310, 26, 30, 6]], 12, 41, 5), red: N.cluster([[88, 262, 10, 8, 1], [146, 366, 14, 6, 2], [150, 142, 10, 8, 1], [462, 302, 10, 8, 1]], 8, 42, 2) };
function shot3(c, t) {
  const u = ss(7.4, 10.6, t), z = lerp(1.0, 1.085, u), view = p => { c.setTransform(S, 0, 0, S, 0, 0); const k = 1 + (z - 1) * p; c.translate(256, 560); c.scale(k, k); c.translate(-256 + (u - 0.5) * 16 * (p - 0.8), -560); };
  c.setTransform(S, 0, 0, S, 0, 0); N.sky(c, [[0, '#151c2a'], [0.22, '#22324a'], [0.5, '#484c5c'], [0.72, '#7a6a5b'], [1, '#947a58']]);
  view(0.2); N.stars(c, t, 15, 55, 380); N.star8(c, 60, 74, 6); N.star8(c, 452, 60, 8); N.cloud(c, 474, 214, 0.7, t); N.cloud(c, 20, 200, 0.55, t); glow(c, 256, 470, 300, '205,164,112', 0.36);
  view(0.45); N.hills(c, 512, '#2c3d5c', '#24344e', 4, 30, 'rgba(24,18,20,.85)');
  c.fillStyle = 'rgba(150,170,190,.16)'; const r = rng(4); for (let i = 0; i < 20; i++) { const x = r() * 512, y = 548 + r() * 40, w = 14 + r() * 40; c.globalAlpha = 0.4 + 0.6 * noise(t * 0.7, i); c.fillRect(x, y, w, 1.2); } c.globalAlpha = 1;
  N.hills(c, 594, '#25331f', '#2a3420', 9, 12, 'rgba(18,20,12,.7)');
  view(1); V.ground(c, 606, '#5d5a35', '#39402a'); N.drawLeaves(c, L3.back, deep, t, 0.7);
  N.tree(c, { x: 308, top: 352, base: 610, wt: 46, wb: 92, boughs: B3, a: '#8a7256', b: '#57432f', seed: 11 });
  N.drawLeaves(c, L3.red, autumn, t); N.drawLeaves(c, L3.front, lit, t); N.berries(c, [[116, 302], [196, 252], [62, 372], [252, 222], [344, 228], [408, 268], [470, 318], [140, 400], [30, 268], [300, 208]], t, 5, 4.2);
  // stone seat, roots, offering lamp
  V.plinth(c, 112, 470, 622, 0); glow(c, 206, 585, 175, '255,204,124', 0.52); glow(c, 214, 560, 80, '255,226,170', 0.3);
  c.save(); c.translate(212, 636); c.scale(1, 0.1); const q = c.createRadialGradient(0, 0, 0, 0, 0, 78); q.addColorStop(0, 'rgba(16,10,6,.6)'); q.addColorStop(1, 'rgba(16,10,6,0)'); c.fillStyle = q; c.fillRect(-80, -80, 160, 160); c.restore();
  diya(c, 282, 624, 0.8, t, 3); diya(c, 128, 626, 0.62, t, 12);
  const P = { breathe: Math.sin(t * 2.1) * 1.1, headA: rad(-3 + 5 * ss(8.5, 9.6, t) + Math.sin(t * 0.9)), blink: t > 9.16 && t < 9.28, lift: 2 * Math.sin(t * 0.9) };
  stage.draw(c, x => { const k = z; x.translate(256, 560); x.scale(k, k); x.translate(-256 + (u - 0.5) * 3.2, -560); x.translate(208, 633); x.scale(1.14, 1.14); }, x => boy(x, P), { halo: 1, rgb: '255,212,138', warm: 0.1, cool: 0 });
  view(1); V.petals(c, 17, 12, 60, 420, 660, 720); for (const [x, y, s] of [[70, 668, 30], [372, 672, 30], [440, 650, 34]]) N.grass(c, x, y, s, '#46552e', t, x);
  view(1.1); N.motes(c, t, 71, 30, [20, 380, 500, 720], '240,238,160');
  c.setTransform(S, 0, 0, S, 0, 0); const dk = c.createLinearGradient(0, 700, 0, 900); dk.addColorStop(0, 'rgba(8,11,6,0)'); dk.addColorStop(1, 'rgba(8,11,6,.8)'); c.fillStyle = dk; c.fillRect(0, 700, W, 210);
  view(1.9); const f = (x, y, l, a, b, p, k = '#0a0d07') => N.frond(c, x, y, l, a, b, k, t, p, 6.4);
  f(560, 770, 250, -2.45, -0.75, 1, '#18210f'); f(-50, 760, 210, -0.95, 0.7, 2, '#18210f');
  f(420, 850, 250, -1.95, -1.15, 3); f(540, 820, 270, -2.1, -0.9, 4); f(470, 870, 210, -1.45, 0.8, 5); f(400, 880, 190, -2.35, -0.9, 6); f(540, 890, 230, -2.6, -0.5, 7);
  f(20, 850, 215, -1.25, -0.8, 8); f(70, 870, 190, -0.95, 0.9, 9); f(-20, 830, 220, -1.0, 0.85, 10); f(110, 890, 150, -1.5, -0.8, 11); f(10, 890, 190, -0.7, 0.6, 12); f(60, 910, 200, -1.45, -0.5, 13); f(150, 930, 170, -1.2, 0.8, 14); f(330, 930, 170, -1.9, -0.8, 15); f(500, 920, 230, -1.75, -0.7, 16); f(-10, 900, 230, -1.35, 0.6, 17);
}

const CAPS = [
  { words: [['Why'], ['does'], ['Shani', 1], ['Dev', 1]], t0: -0.32, t1: 1.5, y: 134, per: 0.17 }, { words: [['Walk'], ['with'], ['a'], ['limp?', 1]], t0: 1.58, t1: 3.4, y: 134 },
  { words: [['And'], ['those'], ['who'], ['worship', 1]], t0: 3.54, t1: 4.9, y: 437 }, { words: [['On'], ['Saturdays,', 1]], t0: 4.98, t1: 5.9, y: 437 }, { words: [['Why'], ['does'], ['he'], ['spare', 1], ['them?']], t0: 6.0, t1: 7.78, y: 134 },
  { words: [['The'], ['answer,', 1]], t0: 8.0, t1: 8.72, y: 690, size: 26 }, { words: [['Is'], ['an'], ['orphan', 1], ['boy.', 1]], t0: 8.8, t1: 10, y: 690, size: 26, hold: true }];

export function renderFrame(f) {
  const t = f / FPS; const mix = (a, b, k) => { a(C, t); if (k > 0) { b(A, t); C.save(); C.setTransform(1, 0, 0, 1, 0, 0); C.globalAlpha = k; C.drawImage(alt, 0, 0); C.restore(); } };
  if (t < CUT1 - 1e-6) shot1(C, t); else if (t < CUT2 - X2) shot2(C, t); else if (t < CUT2 + X2) mix(shot2, shot3, ss(CUT2 - X2, CUT2 + X2, t)); else shot3(C, t);
  grade.apply(C, f); C.setTransform(S, 0, 0, S, 0, 0); for (const k of CAPS) caption(C, t, k);
}
export async function init() {
  const ff = new FontFace('Cinzel', 'url(/fonts/Cinzel.ttf)', { weight: '400 900' }); document.fonts.add(await ff.load());
  stage = new PuppetStage(S); grade = new Grade(S); night = N.leafSprites(N.NIGHT); deep = N.leafSprites(N.DEEP, 'rgba(90,100,50,.4)'); lit = N.leafSprites(N.LIT, 'rgba(236,226,130,.85)'); autumn = N.leafSprites(N.AUTUMN);
  const p = canvas(420, 260), x = p.getContext('2d'); x.filter = 'blur(9px)'; const r = rng(2); for (let i = 0; i < 13; i++) { const a = -Math.PI / 2 + (i / 12 - 0.5) * 2.5, l = 90 + r() * 80; x.fillStyle = '#050403'; x.fill(ribbon([200, 250], [200 + Math.cos(a) * l * 0.4, 250 + Math.sin(a) * l * 0.6], [200 + Math.cos(a) * l * 0.8, 250 + Math.sin(a) * l * 0.95], [200 + Math.cos(a) * l * 1.2, 250 + Math.sin(a) * l * 0.95], 30, 5)); } blurPlant = p;
}
window.film = { init, renderFrame, FRAMES, FPS, gait };
