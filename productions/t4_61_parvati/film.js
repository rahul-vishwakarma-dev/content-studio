// "शिव जी ने अपनी ही बुराई की": Shiva tests Parvati dressed as a young brahmin (Kalidasa, Kumarasambhava 5; Shiva Purana, Parvati Khanda).
import { W, TAU, lerp, ss, frac, rad, rng, noise, curve, poly, shape, stroke, dots, ell, at } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import { figure, LOOKS, trident } from '/studio/storybook2d/cast.js';
import { run, viewer, screen, actor, contact, stage } from '/studio/storybook2d/filmkit.js';

const blink = (t, p = 3.1, o = 0) => frac(t / p + o) > 0.965, br = t => Math.sin(t * 2.1) * 1.2, GOLD = '#d9b13f';
const vig = (c, k = 1) => { screen(c); const g = c.createLinearGradient(0, 780, 0, 910); g.addColorStop(0, 'rgba(8,10,12,0)'); g.addColorStop(1, `rgba(8,10,12,${0.75 * k})`); c.fillStyle = g; c.fillRect(0, 770, W, 150); };
const namaste = (o = {}) => ({ hand: [66, -108], ha: rad(-78), hand2: [60, -106], ha2: rad(-80), ...o });
const talk = u => 0.2 + 0.55 * Math.abs(Math.sin(u * 8.5));
const staff = (a = 0, s = 1) => k => at(k, 0, 0, a, q => { stroke(q, [[0, 150], [2, 20], [0, -96]], 9); stroke(q, [[0, 150], [2, 20], [0, -96]], 5.8, '#8a5a34'); }, s);

/** Snow slopes under high peaks. */
function snow(c, view, t, { warm = 0 } = {}) {
  screen(c); N.sky(c, [[0, '#17243b'], [0.3, '#34506b'], [0.6, warm ? '#a88f86' : '#7d97a6'], [0.82, warm ? '#e2b27a' : '#b9c4c0'], [1, '#d8d6c8']], -200, W + 400, 720); view(0.12); N.stars(c, t, 21, 46, 330);
  view(0.28); for (const [x, y, w, h] of [[40, 640, 420, 270], [470, 640, 440, 300], [256, 650, 520, 370]]) { shape(c, curve([[x - w / 2, y, 1], [x - w * 0.3, y - h * 0.46, 1], [x - w * 0.2, y - h * 0.5, 1], [x, y - h, 1], [x + w * 0.16, y - h * 0.62, 1], [x + w * 0.26, y - h * 0.56, 1], [x + w / 2, y, 1]]), { fill: '#6f8798', lw: 2.2, edge: 18 }); shape(c, curve([[x - w * 0.15, y - h * 0.62, 1], [x, y - h, 1], [x + w * 0.13, y - h * 0.68, 1], [x + w * 0.07, y - h * 0.6, 1], [x + w * 0.02, y - h * 0.7, 1], [x - w * 0.06, y - h * 0.55, 1]]), { fill: '#eef0ea', lw: 1.7, edge: 8 }); }
  view(0.5); N.hills(c, 632, '#a9bcc4', '#8ba2b0', 6, 26); view(0.7); for (let i = 0; i < 9; i++) { const x = -40 + i * 74 + 16 * Math.sin(i * 5), s = 0.8 + 0.35 * noise(i, 4); if (x > 150 && x < 370) continue; for (const [d, q] of [[0, 32], [-26, 25], [-50, 17]]) { shape(c, curve([[x - q * s, 676 + d * s, 1], [x, 676 + (d - 38) * s, 1], [x + q * s, 676 + d * s, 1]]), { fill: '#3f5d58', lw: 1.9, edge: 7 }); stroke(c, [[x - q * s * 0.55, 676 + (d - 13) * s], [x, 676 + (d - 36) * s], [x + q * s * 0.4, 676 + (d - 19) * s]], 4 * s, '#e9ede8'); } }
  view(1); N.hills(c, 690, '#dfe5e2', '#8a9aa6', 9, 12, 'rgba(28,34,46,.6)', -400, 1000, 1100);
  for (const [x, y, w, h, k] of [[30, 730, 120, 34, 3], [486, 742, 130, 40, 7]]) { M.rock(c, x, y, w, h, k, '#6b7078'); stroke(c, [[x - w * 0.3, y - h * 0.8], [x, y - h * 1.02], [x + w * 0.28, y - h * 0.8]], 7, '#eef0ea'); }
}
const flakes = (c, t, k = 1) => { screen(c); const r = rng(12); for (let i = 0; i < 70; i++) { const s = 0.8 + r() * 2.2, x = frac(r() + t * 0.02 * s) * (W + 40) - 20 + 10 * Math.sin(t + i), y = frac(r() + t * 0.055 * s) * 930; c.globalAlpha = k * (0.4 + 0.4 * r()); dots(c, [[x, y]], s, '#f3f4ee'); } c.globalAlpha = 1; };
const lamp = (c, x, y, t) => { glow(c, x, y - 14, 110, '255,190,100', 0.55 + 0.06 * Math.sin(t * 9)); shape(c, curve([[-17, 0, 1], [17, 0, 1], [10, 12], [-10, 12]].map(([a, b, k]) => [x + a, y + b, k])), { fill: '#a8683a', lw: 2, edge: 5 }); shape(c, curve([[x - 5, y, 1], [x - 6, y - 10], [x + Math.sin(t * 8), y - 25, 1], [x + 6, y - 10], [x + 5, y, 1]]), { fill: '#ffd06a', lw: 1.3, shade: 0, line: 'rgba(150,70,20,.8)' }); };
/** The god behind the disguise: a tall shape of light. */
function vision(c, x, y, s, a) { if (a < 0.01) return; c.save(); c.globalAlpha = a; glow(c, x, y - 230 * s, 330 * s, '190,214,232', 0.8); c.translate(x, y); c.scale(s, s); figure(c, LOOKS.shiva, { hand: [84, -40], ha: rad(-50), hold: k => trident(k, 0.04, 1), hand2: [-66, -10], headA: rad(-2), smile: 0.6 }); c.restore(); }

run('/productions/t4_61_parvati/', ({ CUT, word, END }) => {
  const BHASMA = word(2, 5) - 0.1, SAANP = word(2, 8) - 0.1, KRODH = word(3, 2) - 0.1, SWAYAM = word(5, 1) - 0.1;

  // 1: a brahmin with a god's shape behind him
  function shot1(c, t, u, L) {
    const cam = { x: lerp(250, 262, ss(0, L, u)), y: lerp(4, 16, ss(0, L, u)), z: lerp(1, 1.08, ss(0, L, u)) }, view = viewer(c, cam), k = ss(0.05, 0.5, u); snow(c, view, t);
    view(0.9); vision(c, 356, 850, 1.32, (0.5 + 0.06 * Math.sin(t * 3)) * (0.55 + 0.45 * k)); actor(c, cam, 'brahmin', 168, 858, 1.16, { hand: [78, -40], ha: rad(-40), hold: staff(0.04), hand2: [-40, -20], headA: rad(-3), gaze: 1.6, smile: 1, brow: 3, mouth: u > 0.1 ? talk(u) * 0.6 : 0, breathe: br(t), blink: blink(t, 2.9, 0.3) }, { rgb: '216,228,238' }); flakes(c, t); vig(c);
  }
  // 2: her penance
  function shot2(c, t, u, L) {
    const cam = { x: 256, y: lerp(0, 14, ss(0, L, u)), z: lerp(1, 1.09, ss(0, L, u)) }, view = viewer(c, cam); snow(c, view, t); view(1); M.rock(c, 256, 818, 330, 56, 5, '#767c84'); stroke(c, [[130, 772], [256, 760], [382, 772]], 9, '#eef0ea'); glow(c, 256, 610, 260, '255,214,150', 0.5);
    actor(c, cam, 'parvati', 256, 778, 1.2, { sit: 1, ...namaste(), headA: rad(2), blink: true, breathe: br(t) * 1.4, smile: 0.3 }, { shadow: 0, rgb: '255,220,160' }); view(1); for (const [x, y] of [[206, 634], [312, 634]]) stroke(c, [[x - 12, y + 2], [x, y - 3], [x + 12, y + 3]], 6, '#f3f4ee'); lamp(c, 120, 842, t); lamp(c, 392, 842, t + 2); flakes(c, t, 1.2); vig(c);
  }
  // 3: the stranger's list; each thing appears in the mist
  function shot3(c, t, u, L) {
    const a = ss(BHASMA - CUT[2], BHASMA - CUT[2] + 0.4, u), b = ss(SAANP - CUT[2], SAANP - CUT[2] + 0.4, u), cam = { x: lerp(248, 266, ss(0, L, u)), y: 0, z: 1.05 }, view = viewer(c, cam); snow(c, view, t);
    const sign = (x, y, k, fn) => { if (k < 0.01) return; view(1); c.save(); c.globalAlpha = k; glow(c, x, y, 120, '220,232,240', 0.6); shape(c, ell(x, y, 62 * lerp(0.7, 1, k)), { fill: '#34475a', lw: 2.6, edge: 12 }); c.strokeStyle = GOLD; c.lineWidth = 2.6; c.stroke(ell(x, y, 55 * lerp(0.7, 1, k))); at(c, x, y, 0, fn); c.restore(); };
    sign(176, 330, a, k => { shape(k, curve([[-34, 26, 1], [-18, 0], [0, -14], [18, 0], [34, 26, 1]]), { fill: '#c9c6bd', lw: 2.2, edge: 8 }); for (const y of [-32, -25, -18]) stroke(k, [[-24, y], [0, y - 2], [24, y]], 3.4, '#ece8dc'); });
    sign(330, 330, b, k => { const w = 3 * Math.sin(t * 4), p = [[-34, 26], [-6, 32], [24, 24], [18, 8], [-16, 10], [-22, -6], [0 + w, -12]]; stroke(k, p, 14); stroke(k, p, 10, '#5f7f5a'); shape(k, curve([[-8 + w, -8, 1], [-18 + w, -24], [-4 + w, -42], [12 + w, -34], [18 + w, -20], [8 + w, -8, 1]]), { fill: '#6f9066', lw: 2.2, edge: 5 }); dots(k, [[4 + w, -27]], 2.4, '#1d1517'); });
    actor(c, cam, 'brahmin', 138, 846, 0.98, { hand: [84, lerp(-60, -118, a) + 6 * Math.sin(u * 7)], ha: rad(-50), hold2: staff(0.02), hand2: [-58, -20], headA: rad(-4), smile: 0.6, brow: 2, mouth: u > 0.3 ? talk(u) : 0, breathe: br(t), blink: blink(t, 2.7) }, { rgb: '216,228,238' });
    actor(c, cam, 'parvati', 394, 858, 0.9, { hand: [36, -70], ha: rad(-70), hand2: [-40, 0], headA: rad(2), stern: 2 * b, lid: 0.2, breathe: br(t), blink: blink(t, 3.2, 0.5) }, { flip: true, rgb: '255,220,160' }); flakes(c, t); vig(c);
  }
  // 4: her anger
  function shot4(c, t, u, L) {
    const k = ss(KRODH - CUT[3] - 0.25, KRODH - CUT[3] + 0.15, u), cam = { x: 256, y: lerp(20, 30, ss(0, L, u)), z: lerp(1.04, 1.14, ss(0, L, u)) }, view = viewer(c, cam); snow(c, view, t); view(1); glow(c, 210, 560, 330, '255,170,90', 0.2 + 0.6 * k);
    actor(c, cam, 'brahmin', 424, 876, 0.96, { hand: [lerp(64, 40, k), -50], ha: rad(-60), hand2: [-50, -10], lean: rad(-5 * k), worry: 2 * k, wide: k, breathe: br(t), blink: blink(t, 2.6, 0.2) }, { flip: true, rgb: '216,228,238' });
    actor(c, cam, 'parvati', 190, 890, 1.24, { hand: [lerp(40, 104, k), lerp(-40, -112, k)], ha: rad(lerp(-20, -84, k)), hand2: [-52, 2], ha2: rad(120), headA: rad(-3), stern: 5 * k, wide: 1.2 * k, mouth: u > 0.4 ? talk(u) : 0, sway: Math.sin(t * 3) * k, breathe: br(t) * 1.5, blink: blink(t, 3.4, 0.6) }, { rgb: '255,200,130' }); flakes(c, t); vig(c);
  }
  // 5: he bars the way, and the staff is no longer a staff
  function shot5(c, t, u, L) {
    const walk = ss(0.1, 1.3, u), blockAt = word(4, 6) - CUT[4], k = ss(blockAt - 0.4, blockAt, u), g = ss(blockAt + 0.1, L, u), cam = { x: lerp(246, 270, ss(0, L, u)), y: 0, z: lerp(1.02, 1.08, ss(0, L, u)) }, view = viewer(c, cam); snow(c, view, t); const s = Math.sin(u * 7) * (1 - ss(1.1, 1.4, u));
    actor(c, cam, 'parvati', lerp(70, 168, walk), 860, 1.02, { hand: [40, -30 + 6 * s], hand2: [-46, 4 - 6 * s], stern: 3, lean: rad(4 * (1 - ss(1.2, 1.5, u))), headA: rad(lerp(4, -5, k)), wide: 1.5 * k, sway: s, breathe: br(t), blink: blink(t, 3.1, 0.3) }, { rgb: '255,220,160' });
    view(1); glow(c, 330, 560, 260, '190,216,236', 0.8 * g); actor(c, cam, 'brahmin', lerp(452, 382, k), 866, 1.04, { hand: [lerp(60, 96, k), lerp(-30, -66, k)], ha: rad(-70), hold: q => { if (g < 0.5) staff(0)(q); else trident(q, 0, 0.8); }, hand2: [-70, lerp(0, -50, k)], ha2: rad(200), headA: rad(-3), smile: 1, breathe: br(t), blink: blink(t, 2.8, 0.7) }, { flip: true, rgb: '200,222,240' }); flakes(c, t); vig(c);
  }
  // 6: Shiva himself
  function shot6(c, t, u, L) {
    const r = SWAYAM - CUT[5], k = ss(r - 0.1, r + 0.5, u), cam = { x: 256, y: lerp(20, 4, ss(0, L, u)), z: lerp(1.1, 1, ss(0, L, u)) }, view = viewer(c, cam); snow(c, view, t, { warm: 1 }); view(1); glow(c, 326, 480, 420, '214,230,240', 0.4 + 0.5 * k); for (let i = 0; i < 14; i++) { const q = i / 14 * TAU + t * 0.06; c.save(); c.globalAlpha = 0.13 * k; c.fillStyle = '#eef2e6'; c.beginPath(); c.moveTo(326, 480); c.lineTo(326 + 900 * Math.cos(q - 0.07), 480 + 900 * Math.sin(q - 0.07)); c.lineTo(326 + 900 * Math.cos(q + 0.07), 480 + 900 * Math.sin(q + 0.07)); c.fill(); c.restore(); }
    actor(c, cam, 'shiva', 334, 866, 1.42, { hand: [84, -96], ha: rad(-84), hand2: [-76, -44], ha2: rad(-100), hold2: q => trident(q, 0, 0.94), headA: rad(5), smile: 1, lid: 0.25, mouth: u > word(5, 5) - CUT[5] ? talk(u) * 0.7 : 0, breathe: br(t), blink: blink(t, 3.3, 0.2) }, { flip: true, rgb: '214,232,244' });
    actor(c, cam, 'parvati', 112, 884, 0.94, { hand: [lerp(40, 60, k), lerp(-40, -100, k)], ha: rad(-76), hand2: [lerp(-40, 54, k), lerp(0, -98, k)], ha2: rad(-78), headA: rad(-13), wide: 2 * k, smile: 1, gazeY: -1, breathe: br(t), blink: blink(t, 3.6, 0.5) }, { rgb: '255,224,170' }); flakes(c, t, 1 - 0.7 * k); N.motes(c, t, 95, 24, [20, 380, 500, 800]); vig(c);
  }
  // 7: the wedding
  function shot7(c, t, u, L) {
    const cam = { x: 256, y: lerp(-16, 0, ss(0, L, u)), z: lerp(1.12, 1, ss(0, L, u)) }, view = viewer(c, cam), k = ss(0.4, 1.4, u); snow(c, view, t, { warm: 1 }); view(1); glow(c, 256, 560, 360, '255,220,140', 0.8);
    for (const x of [44, 468]) { stroke(c, [[x, 812], [x, 330]], 13); stroke(c, [[x, 812], [x, 330]], 9, '#a8442f'); for (let y = 360; y < 810; y += 44) stroke(c, [[x - 5, y + 5], [x + 5, y - 5]], 3.4, GOLD); }
    const g = [[44, 336], [150, 392], [256, 404], [362, 392], [468, 336]]; stroke(c, g, 11); stroke(c, g, 7, '#d98a2c'); for (let i = 0; i < 23; i++) { const q = i / 22, x = 44 + 424 * q, y = 336 + 68 * Math.sin(q * Math.PI); shape(c, ell(x, y + 4, 9), { fill: i % 2 ? '#e8a23a' : '#c4532a', lw: 1.5, edge: 3 }); }
    const pose = { headA: rad(1), smile: 1, breathe: br(t), blink: blink(t, 3.1) };
    actor(c, cam, 'shiva', 158, 836, 1.14, { ...pose, hand: [92, -52], ha: rad(-4), hand2: [-72, -44], ha2: rad(-100), hold2: q => trident(q, 0, 0.8) }, { rgb: '226,234,236' }); actor(c, cam, 'parvatiBride', 354, 836, 1.06, { ...pose, hand: [88, -56], ha: rad(6), hand2: [-46, 0], headA: rad(5), lid: 0.4, blink: blink(t, 3.5, 0.4) }, { flip: true, rgb: '255,222,150' });
    view(1); at(c, 256, 852, 0, q => { shape(q, poly([[-50, 0], [50, 0], [40, 26], [-40, 26]]), { fill: '#a8683a', lw: 2.5, edge: 8 }); for (let i = 0; i < 5; i++) { const x = -26 + i * 13, h = 30 + 14 * Math.sin(t * 8 + i * 2); shape(q, curve([[x - 9, 2, 1], [x - 8, -h * 0.4], [x + 3 * Math.sin(t * 7 + i), -h, 1], [x + 8, -h * 0.4], [x + 9, 2, 1]]), { fill: i % 2 ? '#ffca5c' : '#ef8a35', lw: 1.4, shade: 0, line: 'rgba(130,50,20,.7)' }); } }); glow(c, 256, 836, 130, '255,180,90', 0.6);
    for (let i = 0; i < 34; i++) { const q = frac(t * 0.15 + i * 0.381), x = (i * 73) % 520 + 14 * Math.sin(t + i), y = 180 + q * 690; at(c, x, y, t * 1.2 + i, z => shape(z, curve([[-7, 0, 1], [0, -4.4], [7, 0, 1], [0, 4.4]]), { fill: ['#e8a23a', '#c4532a', '#e3a0a0'][i % 3], lw: 1.1, shade: 0.2, edge: 2 })); } vig(c);
  }
  return {
    shots: [shot1, shot2, shot3, shot4, shot5, shot6, shot7].map((draw, i) => ({ from: CUT[i], draw })),
    phrases: [[0, [0, 2, 5]], [0, [5, 6, 8]], [1, [0, 2, 6]], [1, [6, 8, 11]], [2, [0, 1, 3]], [2, [3, 5, 8]], [2, [8, 9, 11]], [3, [0, 2, 4]], [3, [4, 6, 7]], [3, [7, 9, 11]], [4, [0, 1, 3]], [4, [3, 6, 9]], [5, [0, 1, 4]], [5, [4, 5, 9]], [6, [0, 3, 6]], [6, [6, 9, 11]]],
  };
});
