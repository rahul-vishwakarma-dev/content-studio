// "कुछ पल रुके, धरती पर युग बीत गए": Kakudmi and Revati wait in Brahma's hall (Bhagavata Purana 9.3; Vishnu Purana 4.1).
// The wait is never given in minutes: no text does. Twenty-seven suns stand for the twenty-seven chaturyugas.
import { W, INK, TAU, clamp, lerp, ss, frac, rad, rng, noise, curve, poly, shape, stroke, dots, along, ell, at } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import * as A from '/studio/storybook2d/ashram.js';
import { plough } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor } from '/studio/storybook2d/filmkit.js';

const blink = (t, p = 3.1, o = 0) => frac(t / p + o) > 0.965, br = t => Math.sin(t * 2.1) * 1.2, GOLD = '#d9b13f';
const vig = (c, k = 1) => { screen(c); const g = c.createLinearGradient(0, 780, 0, 910); g.addColorStop(0, 'rgba(8,10,12,0)'); g.addColorStop(1, `rgba(8,10,12,${0.75 * k})`); c.fillStyle = g; c.fillRect(0, 770, W, 150); };
const heaven = c => { screen(c); N.sky(c, [[0, '#1b2036'], [0.3, '#3d3f5e'], [0.58, '#84687a'], [0.8, '#cf9a72'], [1, '#e6bb7c']], -200, W + 400, 800); };
const namaste = (o = {}) => ({ hand: [66, -108], ha: rad(-78), hand2: [60, -106], ha2: rad(-80), ...o });
const sun = (c, x, y, r, a = 1) => { c.save(); c.globalAlpha *= a; glow(c, x, y, r * 4, '255,200,110', 0.6); shape(c, ell(x, y, r), { fill: '#f3c560', lw: 1.7, shade: 0.4, edge: r * 0.4 }); c.restore(); };
const bank = (c, view, t, y, seed = 0) => { view(1); for (const [x, d, s] of [[-10, 14, 1.6], [120, 0, 1.7], [262, 10, 1.8], [400, 0, 1.7], [520, 14, 1.6]]) N.cloud(c, x, y + d, s, t + seed); };
/** Pink lotus seat, sitter's ground at y. */
function lotus(c, x, y, s) { at(c, x, y, 0, k => { for (const [n, r, h, col] of [[7, 150, 58, '#c06f7c'], [6, 124, 50, '#d98c92']]) for (let i = 0; i < n; i++) { const u = i / (n - 1) * 2 - 1, a = u * r; shape(k, curve([[a - 26, 22, 1], [a - 30 + u * 14, -6], [a + u * 30, -h + Math.abs(u) * 22, 1], [a + 30 + u * 14, -6], [a + 26, 22, 1]]), { fill: col, lw: 2.2, edge: 9 }); } shape(k, curve([[-150, 14, 1], [-96, 40], [0, 48], [96, 40], [150, 14, 1], [60, 22], [-60, 22]]), { fill: '#6f8256', lw: 2.3, edge: 8 }); }, s); }
/** Gandharva with a veena, as a soft silhouette. */
function gandharva(c, x, y, s, t, flip) { at(c, x, y, 0, k => { k.fillStyle = 'rgba(52,30,66,.96)'; const p = 3 * Math.sin(t * 5); for (const q of [curve([[-52, 0, 1], [-58, -16], [-30, -34], [30, -34], [58, -16], [52, 0, 1]]), curve([[-24, -30, 1], [-30, -82], [-14, -100], [16, -100], [28, -82], [24, -30, 1]]), ell(4, -120, 17, 20), curve([[-12, -132, 1], [4, -168, 1], [20, -132, 1]]), curve([[-14, -120], [-26, -96], [-20, -80], [-8, -100]])]) k.fill(q); k.strokeStyle = 'rgba(52,30,66,1)'; k.lineCap = 'round'; k.lineWidth = 11; k.stroke(curve([[22, -88], [44, -60], [30 + p, -44]], false)); k.stroke(curve([[-22, -88], [-44, -70], [-34, -76 - p]], false)); k.strokeStyle = 'rgba(224,176,96,.95)'; k.lineWidth = 5; k.beginPath(); k.moveTo(-60, -96); k.lineTo(52, -30); k.stroke(); k.fillStyle = 'rgba(224,176,96,.95)'; k.fill(ell(44, -32, 17)); k.fill(ell(-46, -80, 12)); }, flip ? -s : s, s); }
const music = (c, x, y, t) => { for (let i = 0; i < 9; i++) { const q = frac(t * 0.22 + i / 9), a = Math.sin(q * Math.PI), X = x + 90 * Math.sin(i * 2.4 + q * 3), Y = y - 190 * q; at(c, X, Y, q * 3 + i, k => { k.globalAlpha = a * 0.9; for (let j = 0; j < 5; j++) { k.rotate(TAU / 5); k.fillStyle = i % 2 ? '#f0c47a' : '#e79aa0'; k.beginPath(); k.ellipse(0, -5, 2.7, 5, 0, 0, TAU); k.fill(); } }, 1.1); } };
/** The same valley in another age: 0 old palace, 1 ruins, 2 forest, 3 desert, 4 new city. */
function valley(c, age, y, t) {
  const far = ['#74506a', '#4a4650', '#3c5a48', '#a5764c', '#7a4e44'][age]; c.fillStyle = far;
  if (age === 0) { V.farTemple(c, 250, y, 0.95, far); V.farTemple(c, 90, y, 0.5, far); V.palm(c, 400, y, 70, far, t); } else if (age === 1) { for (const [x, h] of [[170, 70], [214, 40], [250, 96], [300, 54], [350, 30]]) { c.fillRect(x, y - h, 20, h); c.fillRect(x - 5, y - h, 30, 7); } } else if (age === 2) { V.groves(c, 12, -40, 560, y, 46, far); V.groves(c, 5, 60, 480, y - 30, 40, far); } else if (age === 3) { c.fill(curve([[-60, y + 4, 1], [80, y - 40], [200, y - 8], [330, y - 54], [470, y - 6], [580, y + 4, 1]])); } else { for (const [x, s] of [[70, 0.6], [180, 0.9], [330, 1.05], [440, 0.65]]) V.farTemple(c, x, y, s, '#8a4e34'); for (const x of [20, 250, 390, 490]) V.farHut(c, x, y, 0.9, far, '#ffd68a'); }
}

run('/productions/t4_n02_kakudmi/', ({ CUT, word, END }) => {
  const EARTH = word(0, 6) - 0.1, UP = word(1, 6) - 0.12, SUNS = word(3, 5) - 0.1, SMALL = word(4, 5) - 0.2, WED = word(5, 1) + 0.1, BALA = word(5, 7) - 0.1;

  // 1: from the edge of heaven, the ages run past
  function shot1(c, t, u, L) {
    const e = EARTH, cam = { x: 256, y: lerp(-10, 14, ss(e - 0.3, e + 0.6, u)), z: lerp(1, 1.05, ss(0, L, u)) }, view = viewer(c, cam), k = ss(e, e + 0.3, u); heaven(c);
    view(0.12); N.stars(c, t, 14, 50, 380); glow(c, 256, 430, 420, '255,214,150', 0.45); view(0.25); N.cloud(c, 50, 330, 0.8, t); N.cloud(c, 474, 380, 0.8, t);
    const w = u < e ? 0 : Math.min(4, Math.floor((u - e) / 0.32)), q = frac((u - e) / 0.32); view(0.7); const g = c.createLinearGradient(0, 680, 0, 910); g.addColorStop(0, 'rgba(214,160,112,0)'); g.addColorStop(0.3, '#d8a878'); g.addColorStop(1, '#a87c62'); c.fillStyle = g; c.fillRect(-200, 680, 900, 300);
    if (k) for (let i = 0; i < 2; i++) { const v = frac((u - e) * 1.9 + i / 2); sun(c, lerp(-20, 532, v), 752 - 40 * Math.sin(v * Math.PI), 12, w < 4 ? 1 : 1 - ss(1.3, 1.6, u - e)); }
    valley(c, w, 838, t); c.fillStyle = ['#5d5038', '#544a3c', '#36452f', '#80664a', '#57503a'][w]; c.fillRect(-200, 838, 900, 120); if (k && w < 4) { c.fillStyle = `rgba(255,232,190,${0.4 * (1 - q)})`; c.fillRect(-200, 690, 900, 260); }
    const look = lerp(-2, 20, k); bank(c, view, t, 616);
    actor(c, cam, 'revati', 366, 612, 0.8, { hand: [lerp(58, 46, k), lerp(-4, -128, k)], ha: rad(lerp(80, -60, k)), hand2: [-52, 4], headA: rad(look * 0.9), lean: rad(4 * k), gazeY: 1.6 * k, wide: 2.4 * k, worry: 3 * k, breathe: br(t + 1), blink: blink(t, 3.3, 0.4), sway: Math.sin(t * 1.5) * 0.6 }, { flip: true, shadow: 0, rgb: '255,212,150' });
    actor(c, cam, 'king', 156, 612, 0.74, { hand: [lerp(64, 104, k), lerp(-2, -56, k)], ha: rad(lerp(80, 30, k)), hand2: [-60, 4], headA: rad(look), lean: rad(6 * k), gazeY: 1.6 * k, wide: 2.8 * k, worry: 3 * k, mouth: 0.9 * k, breathe: br(t), blink: blink(t, 2.8), sway: Math.sin(t * 1.4) * 0.6 }, { shadow: 0, rgb: '255,212,150' });
    view(1.05); N.cloud(c, 60, 632, 1.25, t); N.cloud(c, 256, 638, 1.3, t); N.cloud(c, 456, 632, 1.25, t); N.motes(c, t, 31, 24, [20, 260, 500, 600]); vig(c, 0.5);
  }

  // 2a: a daughter so rare that no portrait will do
  const portrait = (c, x, y, i) => { stroke(c, [[x, y - 76], [x, y - 50]], 2.4); shape(c, poly([[x - 40, y - 52], [x + 40, y - 52], [x + 40, y + 52], [x - 40, y + 52]]), { fill: '#b98a2c', lw: 2.5, edge: 6 }); shape(c, poly([[x - 32, y - 44], [x + 32, y - 44], [x + 32, y + 44], [x - 32, y + 44]]), { fill: ['#7f9a92', '#b98d6a', '#8a86a0'][i], lw: 1.8, edge: 8 }); shape(c, curve([[x - 27, y + 43, 1], [x - 21, y + 20], [x, y + 12], [x + 21, y + 20], [x + 27, y + 43, 1]]), { fill: ['#8e3a30', '#46688a', '#6f7a44'][i], lw: 1.8, edge: 6 }); shape(c, ell(x, y - 4, 13, 16), { fill: ['#c18d60', '#a97850', '#d3a274'][i], lw: 1.8, edge: 5 }); for (const d of [-5, 5]) dots(c, [[x + d, y - 6]], 1.5, INK); stroke(c, [[x - 6, y + 3], [x, y + 1], [x + 6, y + 3]], 2.4, '#2b2222'); shape(c, curve([[x - 14, y - 14, 1], [x - 15, y - 31, 1], [x - 6, y - 23], [x, y - 36, 1], [x + 6, y - 23], [x + 15, y - 31, 1], [x + 14, y - 14, 1]]), { fill: GOLD, lw: 1.8, edge: 4 }); };
  function shot2a(c, t, u, L) {
    const cam = { x: lerp(246, 266, ss(0, L, u)), y: 0, z: 1.03 }, view = viewer(c, cam); screen(c); c.fillStyle = '#241d22'; c.fillRect(0, 0, W, 911); A.hall(c, view, t, { floor: 720 });
    view(0.9); for (let i = 0; i < 3; i++) portrait(c, 156 + i * 100, 338, i);
    actor(c, cam, 'king', 146, 866, 0.96, { hand: [84, lerp(-58, -72, ss(0.2, 0.7, u))], ha: rad(-26), hand2: [-60, 4], headA: rad(-8 + 5 * Math.sin(u * 7) * (u < 1.5 ? 1 : 0)), gazeY: -1, worry: 2, breathe: br(t), blink: blink(t, 2.8) });
    actor(c, cam, 'revati', 372, 870, 1.05, { hand: [46, -40], ha: rad(150), hand2: [30, -36], ha2: rad(20), headA: rad(5), lid: 0.5, smile: 0.8, breathe: br(t + 1), blink: blink(t, 3.1, 0.3), sway: Math.sin(t * 1.4) * 0.6 }, { flip: true }); vig(c);
  }
  // 2b: up the stair of clouds
  function shot2b(c, t, u, L) {
    const cam = { x: 256, y: lerp(22, -12, u / L), z: lerp(1.02, 1.06, u / L) }, view = viewer(c, cam), p = u / L; heaven(c);
    view(0.12); N.stars(c, t, 14, 60, 420); glow(c, 392, 330, 420, '255,226,160', 0.75); view(0.25); N.cloud(c, 60, 300, 0.8, t); view(0.4); c.save(); c.globalAlpha = 0.9; V.farTemple(c, 396, 424, 1.5, '#d8a860'); c.restore(); N.cloud(c, 340, 436, 0.8, t); N.cloud(c, 460, 432, 0.9, t);
    view(1); for (let i = 6; i >= 0; i--) N.cloud(c, 40 + i * 62, 850 - i * 62, lerp(1.45, 0.8, i / 6), t + i);
    for (const [who, d, s, ph] of [['revati', 0, 0.66, 1.4], ['king', 92, 0.64, 0]]) { const x = lerp(96, 172, p) + d, y = lerp(806, 730, p) - d - 10 * Math.abs(Math.sin(u * 5 + ph)), a = Math.sin(u * 5 + ph); actor(c, cam, who, x, y, s, { hand: [66 + 12 * a, -20], hand2: [-56 - 10 * a, 0], lean: rad(5), headA: rad(-12), gazeY: -1.4, smile: 0.6, feet: { near: { x: 24 + 16 * a, y: -8 * Math.max(0, a), a: 0 }, far: { x: -22 - 16 * a, y: -8 * Math.max(0, -a), a: 0 } }, sway: -a, breathe: 0, blink: blink(t, 3, ph) }, { shadow: 0, rgb: '255,220,160' }); }
    view(1.1); N.cloud(c, 30, 900, 1.5, t); N.cloud(c, 470, 910, 1.4, t); N.motes(c, t, 33, 26, [20, 260, 500, 800]); vig(c);
  }

  const brahma = (c, cam, x, y, s, t, o = {}) => { viewer(c, cam)(1); glow(c, x, y - 230 * s, 330 * s, '255,222,150', 0.6); lotus(c, x, y, s * 0.98);
    actor(c, cam, 'brahma', x, y, s, { sit: 1, hand: [62, 6], ha: rad(20), hand2: [-60, 6], ha2: rad(160), breathe: br(t), extra: [{ s: -44, hand: [-104, -118], ha: rad(-100), hold: k => at(k, 0, 6, 0, z => { shape(z, poly([[-24, -30], [24, -30], [24, 6], [-24, 6]]), { fill: '#e2cf9c', lw: 2.1, edge: 5 }); for (const q of [-22, -14, -6]) stroke(z, [[-18, q], [18, q]], 1.3, 'rgba(110,60,30,.7)'); stroke(z, [[0, -31], [0, 7]], 2.2, '#b8392d'); }) }, { s: 44, hand: [104, -118], ha: rad(-80), hold: k => at(k, 0, 10, 0, z => A.jarBody(z), 0.6) }], ...o }, { shadow: 0, rgb: '255,222,150' }); };

  // 3: a song is being sung, so they wait
  function shot3(c, t, u, L) {
    const cam = { x: lerp(262, 250, ss(0, L, u)), y: 0, z: lerp(1.01, 1.05, ss(0, L, u)) }, view = viewer(c, cam); heaven(c); view(0.15); N.stars(c, t, 14, 50, 380); view(0.4); for (const [x, y, s] of [[20, 330, 0.7], [494, 340, 0.7]]) N.cloud(c, x, y, s, t);
    view(0.7); for (const x of [66, 446]) glow(c, x, 440, 120, '255,214,160', 0.5); gandharva(c, 62, 516, 0.96, t); gandharva(c, 450, 516, 0.96, t + 1, true); for (const [x, s] of [[56, 1], [462, 1]]) N.cloud(c, x, 546, s, t); music(c, 100, 470, t); music(c, 420, 470, t + 2);
    brahma(c, cam, 256, 640, 0.86, t, { blink: true, smile: 0.7, headA: rad(2.5 * Math.sin(t * 2.2)) }); bank(c, view, t, 738);
    actor(c, cam, 'king', 112, 866, 0.6, namaste({ headA: rad(-6), gazeY: -1, smile: 0.5, breathe: br(t), blink: blink(t, 2.8) }), { shadow: 0 }); actor(c, cam, 'revati', 402, 868, 0.64, namaste({ headA: rad(-5), gazeY: -1, smile: 0.7, breathe: br(t + 1), blink: blink(t, 3.2, 0.4), sway: Math.sin(t * 1.4) * 0.6 }), { flip: true, shadow: 0 });
    view(1.1); N.cloud(c, 40, 912, 1.3, t); N.cloud(c, 256, 920, 1.3, t); N.cloud(c, 480, 912, 1.3, t); N.motes(c, t, 35, 24, [20, 260, 500, 800]); vig(c);
  }

  // 4: twenty-seven suns
  function shot4(c, t, u, L) {
    const n = SUNS - CUT[3], cam = { x: 256, y: 0, z: lerp(1.03, 1, ss(0, L, u)) }, view = viewer(c, cam), laugh = ss(0.1, 0.4, u) * (1 - ss(1.4, 1.9, u)), shock = ss(n + 0.4, n + 0.9, u); heaven(c); screen(c); c.fillStyle = `rgba(20,20,44,${0.35 * ss(n - 0.3, n + 0.5, u)})`; c.fillRect(0, 0, W, 911); view(0.15); N.stars(c, t, 14, 80, 460);
    view(0.8); for (let i = 0; i < 27; i++) { const k = ss(n + i * 0.066, n + i * 0.066 + 0.14, u), a = lerp(Math.PI * 1.07, -Math.PI * 0.07, i / 26); if (k > 0) sun(c, 256 + 222 * Math.cos(a), 560 - 318 * Math.sin(a), 11.5 * k * (1 + 0.25 * (1 - ss(0.1, 0.5, u - n - i * 0.066))), k); }
    brahma(c, cam, 256, 700, 1.06, t, { smile: 1, mouth: laugh * (0.5 + 0.5 * Math.abs(Math.sin(u * 11))), headA: rad(3 * laugh * Math.sin(u * 11)), hand: [lerp(62, 78, ss(n - 0.3, n + 0.1, u)), lerp(6, -96, ss(n - 0.3, n + 0.1, u))], ha: rad(lerp(20, -82, ss(n - 0.3, n + 0.1, u))), blink: laugh > 0.6 || blink(t, 3) }); bank(c, view, t, 800);
    actor(c, cam, 'king', 96, 1010, 0.86, { hand: [lerp(66, 40, shock), lerp(-108, -132, shock)], ha: rad(-70), hand2: [60, -106], ha2: rad(-80), headA: rad(-14), gazeY: -1.6, wide: 3 * shock, mouth: 0.9 * shock, worry: 3 * shock, breathe: br(t), blink: blink(t, 2.8) }, { shadow: 0 }); actor(c, cam, 'revati', 420, 1010, 0.88, namaste({ headA: rad(-14), gazeY: -1.6, wide: 2.4 * shock, breathe: br(t + 1), blink: blink(t, 3.2, 0.4) }), { flip: true, shadow: 0 });
    N.motes(c, t, 35, 24, [20, 260, 500, 800]); vig(c);
  }

  // 5: giants in a small new world
  function shot5(c, t, u, L) {
    const n = SMALL - CUT[4], cam = { x: lerp(250, 262, ss(0, L, u)), y: lerp(-30, 0, ss(0, n + 0.2, u)), z: lerp(1.12, 1, ss(0, n + 0.3, u)) }, view = viewer(c, cam), dn = ss(n - 0.2, n + 0.4, u); screen(c); N.sky(c, [[0, '#22354c'], [0.3, '#4b6276'], [0.6, '#b0967c'], [0.85, '#e0ae68'], [1, '#e6bb7c']], -200, W + 400, 760);
    view(0.2); glow(c, 380, 520, 340, '255,220,150', 0.5); N.cloud(c, 80, 300, 0.8, t); N.cloud(c, 450, 270, 0.7, t); view(0.45); V.farTemple(c, 60, 640, 1.0, '#b08850'); V.farTemple(c, 250, 640, 1.4, '#c0965a'); V.farTemple(c, 440, 640, 1.1, '#b08850'); for (const x of [10, 130, 180, 330, 380, 500]) V.farHut(c, x, 640, 1, '#8a6a50', '#ffd68a'); V.groves(c, 7, -200, 800, 648, 14, '#5d6246');
    view(0.75); c.fillStyle = '#5b7f8c'; c.fillRect(-200, 648, 1000, 90); for (let i = 0; i < 26; i++) { const x = -60 + (i * 83 + t * 14) % 640, y = 660 + (i * 29) % 66; stroke(c, [[x, y], [x + 26, y - 2], [x + 52, y]], 1.6, 'rgba(236,226,196,.5)'); } view(1); V.ground(c, 706, '#9a8a56', '#4a4228');
    actor(c, cam, 'king', 150, 800, 1.04, { hand: [lerp(80, 58, dn), lerp(-60, -6, dn)], ha: rad(lerp(-20, 70, dn)), hand2: [-60, 4], headA: rad(lerp(-6, 22, dn)), gazeY: lerp(0, 1.6, dn), wide: 2.2, worry: 3, mouth: 0.5, breathe: br(t), blink: blink(t, 2.8) }); actor(c, cam, 'revati', 366, 804, 1.1, { hand: [46, lerp(-30, -120, dn)], ha: rad(lerp(150, -60, dn)), hand2: [-50, 4], headA: rad(lerp(-4, 22, dn)), gazeY: 1.6 * dn, wide: 2, breathe: br(t + 1), blink: blink(t, 3.2, 0.4), sway: Math.sin(t * 1.4) * 0.6 }, { flip: true });
    const up = (d, o = {}) => ({ headA: rad(-24), gazeY: -1.6, wide: 2.4, mouth: 0.7, lean: rad(-5), hand: [50, -122], ha: rad(-50), hand2: [-56, 4], breathe: br(t + d) * 1.5, blink: blink(t, 2.4, d), sway: Math.sin(t * 2 + d) * 0.6, ...o });
    actor(c, cam, 'villager', 262, 852, 0.42, up(0.1), { flip: true }); actor(c, cam, 'villager', 40, 862, 0.42, up(0.5)); actor(c, cam, 'villager', 480, 862, 0.42, up(0.8), { flip: true }); actor(c, cam, 'nachiketa', 212, 868, 0.33, up(0.3, { mouth: 1 })); vig(c, 0.35);
  }

  // 6: the plough touches her shoulder, and she belongs to this age
  function shot6(c, t, u, L) {
    const w = WED - CUT[5], cam = { x: 256, y: 0, z: lerp(1, 1.05, ss(0, L * 0.8, u)) }, view = viewer(c, cam), tap = ss(w - 0.35, w + 0.1, u) * (1 - ss(w + 0.75, w + 1.2, u)), sh = ss(w + 0.1, w + 0.8, u), b = ss(BALA - CUT[5], BALA - CUT[5] + 0.5, u); screen(c); N.sky(c, [[0, '#22354c'], [0.3, '#4b6276'], [0.6, '#b0967c'], [0.85, '#e0ae68'], [1, '#e6bb7c']], -200, W + 400, 760);
    view(0.2); glow(c, 256, 500, 400, '255,220,150', 0.55); view(0.4); V.farTemple(c, 90, 660, 1.1, '#b08850'); V.farTemple(c, 420, 660, 1.2, '#b08850'); V.groves(c, 7, -200, 800, 668, 16, '#5d6246'); view(1); V.ground(c, 700, '#84764c', '#2d2a1c'); V.rangoli(c, 256, 846, 150);
    view(0.9); for (const x of [26, 486]) A.pillar(c, x, 214, 780, 40); const g = [[-20, 214], [90, 262], [180, 226, 1], [256, 270], [332, 226, 1], [422, 262], [532, 214]]; along(g, 46).forEach(([x, y], i) => shape(c, ell(x, y + 2 * Math.sin(t * 1.4 + i * 0.3), 7.5), { fill: i % 3 ? '#d99a30' : '#c4632a', lw: 1.5, shade: 0.3, edge: 4 })); for (const x of [128, 256, 384]) V.bell(c, x, 252, 34, 0.9, t);
    actor(c, cam, 'king', 218, 764, 0.64, namaste({ headA: rad(4), smile: 1, breathe: br(t + 2), blink: blink(t, 3.4, 0.2) }));
    actor(c, cam, 'revati', 120, 868, lerp(1.14, 0.94, sh), namaste({ hand: [lerp(50, 66, sh), lerp(-30, -108, sh)], hand2: [lerp(40, 60, sh), lerp(-30, -106, sh)], headA: rad(lerp(8, 2, sh)), lid: 0.5 * (1 - b), smile: 0.9, breathe: br(t + 1), blink: blink(t, 3.2, 0.4), sway: Math.sin(t * 1.4) * 0.6 }), { rgb: '255,222,150' });
    view(1); glow(c, 160, 620, 200, '255,236,180', 0.7 * ss(w - 0.05, w + 0.15, u) * (1 - ss(w + 0.6, w + 1.3, u)));
    actor(c, cam, 'balarama', 396, 872, 1.0, { hand: [lerp(74, 88, tap), lerp(-44, -142, tap)], ha: rad(-30), grip: true, hold: k => plough(k, rad(lerp(-8, 14, tap)), 1.22), hand2: [-60, 4], headA: rad(lerp(3, 6, tap)), smile: 1, breathe: br(t), blink: blink(t, 3) }, { flip: true, rgb: '255,222,150' });
    view(1.1); const r = rng(12); for (let i = 0; i < 34; i++) { const q = frac(r() + t * 0.16), x = r() * W + 20 * Math.sin(t + i), k = ss(0.3, 1.4, u); if (k > 0) at(c, x, lerp(190, 900, q), t * 1.4 + i, z => { z.globalAlpha = k; shape(z, curve([[-6, 0, 1], [0, -4], [6, 0, 1], [0, 4]]), { fill: ['#d99a30', '#c4632a', '#d98c92'][i % 3], lw: 1, shade: 0 }); }); } vig(c);
  }

  return {
    shots: [{ from: 0, draw: shot1 }, { from: CUT[1], draw: shot2a }, { from: UP, draw: shot2b }, { from: CUT[2], draw: shot3 }, { from: CUT[3], draw: shot4 }, { from: CUT[4], draw: shot5 }, { from: CUT[5], draw: shot6 }],
    phrases: [[0, [0, 3, 6]], [0, [6, 9, 12]], [1, [0, 3, 6]], [1, [6, 9, 13]], [2, [0, 2, 5]], [2, [5, 7, 9]], [3, [0, 2, 3]], [3, [3, 5, 10]], [4, [0, 2, 5]], [4, [5, 7, 11]], [5, [0, 1, 4]], [5, [4, 7, 10]]],
  };
});
