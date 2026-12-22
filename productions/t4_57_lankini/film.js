// "एक मुक्का, और लंका का अंत तय हो गया": Hanuman and the guardian of Lanka (Valmiki Ramayana, Sundara Kanda 3: she strikes first,
// he answers with the left fist and without anger, she remembers Brahma's words and lets him in to look for Sita).
// Hanuman faces left throughout, so his near hand is the left one. No mace in this film.
import { W, TAU, lerp, ss, frac, rad, rng, noise, curve, poly, shape, stroke, dots, ell, at } from '/studio/storybook2d/ink.js';
import { glow } from '/studio/storybook2d/light.js';
import * as N from '/studio/storybook2d/nature.js';
import * as V from '/studio/storybook2d/village.js';
import * as M from '/studio/storybook2d/sea.js';
import * as A from '/studio/storybook2d/ashram.js';
import * as K from '/studio/storybook2d/lanka.js';
import { figure, LOOKS } from '/studio/storybook2d/cast.js';
import { devotee } from '/studio/storybook2d/puppets.js';
import { run, viewer, screen, actor, stage } from '/studio/storybook2d/filmkit.js';

const blink = (t, p = 3.1, o = 0) => frac(t / p + o) > 0.965, br = t => Math.sin(t * 2.1) * 1.2;
const vig = (c, k = 1) => { screen(c); const g = c.createLinearGradient(0, 780, 0, 910); g.addColorStop(0, 'rgba(8,10,12,0)'); g.addColorStop(1, `rgba(8,10,12,${0.75 * k})`); c.fillStyle = g; c.fillRect(0, 770, W, 150); };
const namaste = (o = {}) => ({ hand: [66, -108], ha: rad(-78), hand2: [60, -106], ha2: rad(-80), ...o });
const GOLDRIM = { rgb: '255,206,130' };
/** Paved court before the gate. */
const court = (c, y) => { V.ground(c, y, '#7a6238', '#2a2018'); for (const q of [18, 48, 92, 150]) stroke(c, [[-300, y + q], [900, y + q]], 1.3, 'rgba(36,22,10,.4)'); for (let i = -8; i <= 8; i++) stroke(c, [[256 + i * 60, y], [256 + i * 150, 960]], 1.2, 'rgba(36,22,10,.35)'); };
const city = (c, view, t, o = {}) => { screen(c); K.nightSky(c, view, t, o); view(0.35); K.skyline(c, 640, o.dark || 0); view(0.7); K.gate(c, t, { y: 716, ...o }); view(1); court(c, 712); };
/** Spear planted upright in her far hand. */
const planted = { hand2: [-74, -58], ha2: rad(-100), grip2: true, hold2: k => K.spear(k, 0, 0.94) };
/** Ring of dust and light where a blow lands. */
const puff = (c, x, y, q) => { if (q <= 0 || q >= 1) return; glow(c, x, y, 130, '255,226,160', 0.9 * (1 - q)); for (let i = 0; i < 11; i++) { const a = i / 11 * TAU + 0.2, r = 22 + 62 * Math.sqrt(q); c.save(); c.globalAlpha = 1 - q; stroke(c, [[x + Math.cos(a) * r, y + Math.sin(a) * r], [x + Math.cos(a) * (r + 24 * (1 - q)), y + Math.sin(a) * (r + 24 * (1 - q))]], 4.4, '#ffe2a0'); c.restore(); } };

run('/productions/t4_57_lankini/', ({ CUT, word, END }) => {
  const FATE = word(0, 6) - 0.1, GATE = word(1, 6) - 0.12, SLAP = word(2, 7) + 0.1, FIST = word(3, 6) - 0.12, HIT = word(3, 10) + 0.08, BRAHMA = word(4, 2) - 0.12, NOW = word(4, 10) - 0.1, GO = word(4 + 1, 3) - 0.12;

  // 1: a very small fist in front of a very large guardian
  function shot1(c, t, u, L) {
    const cam = { x: lerp(262, 252, ss(0, L, u)), y: 0, z: lerp(1, 1.05, ss(0, L, u)) }, view = viewer(c, cam), k = ss(0.75, 1.15, u), f = ss(FATE, FATE + 0.7, u), hit = 1.25; city(c, view, t, { dark: f, red: 0.7 * f, x: 300, lean: f });
    view(1); const back = ss(hit - 0.05, hit + 0.3, u); actor(c, cam, 'lankini', 176 - 12 * back, 858, 1.2, { ...planted, lean: rad(lerp(13, -5, back)), hand: [lerp(84, 98, back), lerp(-38, -128, back)], ha: rad(lerp(40, -60, back)), headA: rad(lerp(17, 10, back)), gazeY: 1.8, stern: lerp(4, 0, back), wide: 3.4 * back, mouth: 0.9 * back, worry: 3 * back, breathe: br(t) * 1.3, blink: blink(t, 2.9, 0.4) }, GOLDRIM);
    actor(c, cam, 'hanuman', 396, 866, 0.56, { hand: [lerp(40, 108, k), lerp(-90, -170, k)], ha: rad(lerp(-60, -34, k)), grip: true, hand2: [-58, -20], grip2: true, lean: rad(lerp(-6, 9, k)), headA: rad(-20), gazeY: -1.6, smile: 0.7, tail: Math.sin(t * 2.4), breathe: br(t), blink: blink(t, 3.4, 0.2), sway: Math.sin(t * 1.6) * 0.6 }, { flip: true, rgb: '255,220,140' });
    view(1); puff(c, 326, 706, (u - hit + 0.12) / 0.7); if (f) { const r = rng(5); for (let i = 0; i < 22; i++) { const q = frac(r() + t * 0.3); dots(c, [[r() * W + 14 * Math.sin(t * 2 + i), lerp(720, 230, q)]], 2.1 * (1 - q), `rgba(255,150,70,${f * (1 - q)})`); } } N.motes(c, t, 31, 14, [20, 300, 500, 760]); vig(c);
  }

  // 2a: over the moonlit sea to the golden city
  function shot2a(c, t, u, L) {
    const cam = { x: lerp(272, 246, ss(0, L, u)), y: 0, z: 1.03 }, view = viewer(c, cam), k = ss(-0.3, L, u), f = Math.sin(t * 1.7) * 4; screen(c); K.nightSky(c, view, t, { moon: [330, 284, 34] }); view(0.3); shape(c, curve([[-160, 690, 1], [-60, 590], [60, 556], [170, 584], [236, 640], [290, 690, 1]]), { fill: '#33403c', lw: 2.2, edge: 18 }); for (const [x, y, w, h, s] of [[-10, 590, 26, 60, 2], [32, 572, 32, 96, 3], [78, 566, 40, 126, 4], [126, 574, 30, 86, 5], [168, 594, 24, 58, 6]]) K.tower(c, x, y, w, h, 0, s); V.groves(c, 9, -80, 240, 604, 13, '#27342f'); glow(c, 76, 520, 190, '255,204,110', 0.4);
    M.sea(c, view, t * 1.4, { horizon: 664, front: 800, n: 6, tone: 1 }); view(0.6); M.moonPath(c, 332, 676, 770, t, 0.55);
    stage.draw(c, q => viewer(q, cam)(1), q => { q.translate(lerp(440, 262, k), lerp(430, 470, k) + f); q.scale(-lerp(0.92, 0.72, k), lerp(0.92, 0.72, k)); q.rotate(rad(66)); q.translate(0, 230); figure(q, LOOKS.hanuman, { hand: [66, -232], ha: rad(-84), hand2: [-60, -20], ha2: rad(100), headA: rad(-46), feet: { near: { x: 14 + 5 * Math.sin(t * 2.2), y: 4, a: rad(38) }, far: { x: -26 - 5 * Math.sin(t * 2.2), y: -14, a: rad(38) } }, tail: Math.sin(t * 2.4), sway: 1.2 * Math.sin(t * 3), smile: 0.8, breathe: br(t), blink: blink(t) }); }, { halo: 1, ...GOLDRIM, warm: 0.06 });
    view(1.1); M.waves(c, { y: 884, amp: 30, len: 150, phase: t * 0.5, a: '#1b2e46', b: '#0e1a2a' }); vig(c);
  }
  // 2b: tiny in front of the gate
  function shot2b(c, t, u, L) {
    const cam = { x: 256, y: lerp(-24, 8, ss(0, L, u)), z: lerp(1.0, 1.04, ss(0, L, u)) }, view = viewer(c, cam), k = Math.min(1, u / 0.9), a = Math.sin(u * 9) * (k < 1 ? 1 : 0); city(c, view, t, { moon: [440, 262, 28] });
    actor(c, cam, 'hanuman', lerp(430, 336, k), 832 - 5 * Math.abs(a), 0.36, { hand: [66 + 10 * a, -50], hand2: [-50 - 10 * a, -40], lean: rad(lerp(10, 0, k)), headA: rad(lerp(-4, -24, k)), gazeY: -1.6, wide: 1.5, feet: { near: { x: 24 + 18 * a, y: -10 * Math.max(0, a), a: 0 }, far: { x: -22 - 18 * a, y: -10 * Math.max(0, -a), a: 0 } }, tail: Math.sin(t * 2.4), smile: 0.5, breathe: br(t), blink: blink(t, 2.8) }, { flip: true, rgb: '255,220,140' });
    view(1.12); for (const [x, s] of [[-6, 1], [518, -1]]) at(c, x, 930, 0, q => shape(q, poly([[-60, 0], [-60, -420], [34, -420], [44, -400], [30, -380], [30, 0]]), { fill: '#1d1614', lw: 0, edge: 20 }), s, 1); N.motes(c, t, 33, 14, [20, 300, 500, 760]); vig(c);
  }

  // 3: she bars the way and strikes first
  function shot3(c, t, u, L) {
    const s = SLAP - CUT[2], n = ss(-0.15, 0.5, u), k = ss(s - 0.4, s - 0.12, u), h = ss(s - 0.1, s + 0.06, u), r = ss(s + 0.5, s + 0.9, u), cam = { x: lerp(250, 262, ss(0, L, u)), y: 0, z: lerp(1.02, 1.06, ss(0, L, u)) }, view = viewer(c, cam); city(c, view, t, { x: 256, lean: 0.4 * h });
    const hurt = h * (1 - r); actor(c, cam, 'hanuman', 382 + 30 * h, 858, 0.6, { hand: [lerp(66, 40, hurt), lerp(-60, -140, hurt)], ha: rad(lerp(-40, -70, hurt)), hand2: [-60, -30], lean: rad(-13 * hurt), headA: rad(lerp(-14, 6, hurt)), gazeY: -1.2, blink: hurt > 0.4 || blink(t, 2.9), worry: 2 * hurt, smile: 0.5 * (1 - h), tail: Math.sin(t * 2.4) + 1.5 * hurt, breathe: br(t), sway: Math.sin(t * 1.6) * 0.6 - 2 * hurt }, { flip: true, rgb: '255,220,140' });
    actor(c, cam, 'lankini', lerp(60, 158, n), 860, 1.12, { ...planted, lean: rad(lerp(4, 14, h)), hand: [lerp(lerp(108, 30, k), 128, h), lerp(lerp(-112, -190, k), -46, h)], ha: rad(lerp(lerp(-80, -110, k), 22, h)), headA: rad(12), gazeY: 1.6, stern: 5, mouth: u < s - 0.5 && u > 0.5 ? 0.3 + 0.5 * Math.abs(Math.sin(u * 9)) : 0, breathe: br(t), blink: blink(t, 3.1, 0.3), sway: Math.sin(t * 1.4) * 0.5 + 2 * h }, GOLDRIM);
    view(1); puff(c, 330, 716, (u - s) / 0.55); N.motes(c, t, 35, 14, [20, 300, 500, 760]); vig(c);
  }

  // 4a: he is not angry
  function shot4a(c, t, u, L) {
    const k = ss(0.2, 0.9, u), cam = { x: 256, y: 0, z: lerp(1, 1.05, ss(0, L, u)) }, view = viewer(c, cam); screen(c); K.nightSky(c, view, t, { moon: [120, 290, 32] }); view(0.4); K.skyline(c, 700); view(0.8); K.torch(c, 60, 600, 1.4, t); view(1); court(c, 800); glow(c, 270, 460, 320, '255,214,130', 0.45);
    actor(c, cam, 'hanuman', 282, 1060, 1.5, { hand: [lerp(70, 50, k), lerp(-10, -86, k)], ha: rad(lerp(40, -160, k)), hand2: [-60, 0], headA: rad(lerp(4, -3, k)), lid: lerp(0.9, 0.35, ss(0.9, 1.4, u)), smile: 0.4 + 0.6 * k, breathe: br(t) * 1.4, blink: u > 0.35 && u < 0.75, tail: Math.sin(t * 2), sway: Math.sin(t * 1.6) * 0.5 }, { flip: true, rgb: '255,220,140' }); N.motes(c, t, 37, 22, [20, 260, 500, 760]); vig(c);
  }
  // 4b: the left fist, lightly
  function shot4b(c, t, u, L) {
    const h = HIT - FIST, w = ss(0.1, 0.7, u), k = ss(h - 0.14, h, u), b = ss(h, h + 0.35, u), fall = ss(h + 0.15, h + 0.85, u), cam = { x: 256, y: 0, z: lerp(1.03, 1.07, ss(0, h, u)) }, view = viewer(c, cam); city(c, view, t, { x: 230, lean: -0.5 * b });
    view(1); actor(c, cam, 'lankini', lerp(150, 112, fall), 862, 1.1, { hipY: 128 * fall, lean: rad(-16 * b), hand: [lerp(90, 104, b), lerp(-46, -134, b)], ha: rad(lerp(10, -50, b)), hand2: [lerp(-66, -104, b), lerp(-30, -96, b)], ha2: rad(-120), headA: rad(lerp(12, -4, b)), gazeY: lerp(1.5, 0.6, b), wide: 3.6 * b, mouth: 0.9 * b, worry: 4 * b, stern: 4 * (1 - b), breathe: br(t), blink: false, feet: { near: { x: lerp(24, 66, fall), y: 0, a: 0 }, far: { x: lerp(-22, 10, fall), y: 0, a: 0 } }, sway: 2.4 * b }, GOLDRIM);
    if (b) { view(1); at(c, lerp(96, 40, fall), lerp(730, 770, fall), rad(-62 * fall), q => K.spear(q, 0, 0.98)); } else { view(1); at(c, 78, 652, 0, q => K.spear(q, 0, 1.06)); }
    actor(c, cam, 'hanuman', lerp(404, 352, k), 864, 0.74, { hand: [lerp(lerp(60, -10, w), 122, k), lerp(-60, lerp(-90, -128, k), w)], ha: rad(lerp(-20, 0, k)), grip: true, hand2: [-58, -34], grip2: true, lean: rad(lerp(-9 * w, 13, k)), headA: rad(-10), gazeY: -1, smile: 0.4, feet: { near: { x: lerp(24, 42, k), y: 0, a: 0 }, far: { x: -34, y: 0, a: 0 } }, tail: Math.sin(t * 2.4) + k, breathe: br(t), blink: blink(t, 3.2, 0.1), sway: -1.5 * k }, { flip: true, rgb: '255,220,140' });
    view(1); puff(c, 236, 632, (u - h + 0.03) / 0.6); N.motes(c, t, 35, 14, [20, 300, 500, 760]); vig(c);
  }

  const seated = (c, cam, x, y, s, t, o = {}) => actor(c, cam, 'lankini', x, y, s, { sit: 1, hand: [58, -150], ha: rad(-110), hand2: [-66, 18], ha2: rad(80), breathe: br(t) * 1.6, blink: blink(t, 2.6, 0.4), ...o }, GOLDRIM);
  // 5a: on the ground, more stunned than hurt
  function shot5a(c, t, u, L) {
    const cam = { x: 256, y: 0, z: lerp(1.03, 1.08, ss(0, L, u)) }, view = viewer(c, cam); city(c, view, t, { x: 330 }); view(1); at(c, 256, 868, rad(88), q => K.spear(q, 0, 1.1)); seated(c, cam, 226, 838, 1.3, t, { headA: rad(4 * Math.sin(u * 5)), wide: 2.4, worry: 4, mouth: 0.4 }); vig(c);
  }
  /** Pink lotus seat, sitter's ground at y. */
  const lotus = (c, x, y, s) => at(c, x, y, 0, k => { for (const [n, r, h, col] of [[7, 150, 58, '#c06f7c'], [6, 124, 50, '#d98c92']]) for (let i = 0; i < n; i++) { const w = i / (n - 1) * 2 - 1, a = w * r; shape(k, curve([[a - 26, 22, 1], [a - 30 + w * 14, -6], [a + w * 30, -h + Math.abs(w) * 22, 1], [a + 30 + w * 14, -6], [a + 26, 22, 1]]), { fill: col, lw: 2.2, edge: 9 }); } }, s);
  // 5b: the memory. Brahma speaks, a golden vanara passes over the clouds
  function shot5b(c, t, u, L) {
    const v = word(4, 8) - 0.15 - BRAHMA, k = ss(v, v + 0.4, u), cam = { x: lerp(262, 250, ss(0, L, u)), y: 0, z: lerp(1, 1.04, ss(0, L, u)) }, view = viewer(c, cam); screen(c); N.sky(c, [[0, '#2a2740'], [0.3, '#5d4f66'], [0.58, '#a88374'], [0.8, '#e0b27c'], [1, '#f0cf92']], -200, W + 400, 800); view(0.12); N.stars(c, t, 14, 50, 380); view(0.3); for (const [x, y, s] of [[40, 330, 0.7], [480, 350, 0.6]]) N.cloud(c, x, y, s, t);
    if (k) { view(0.6); glow(c, 392, 400, 170, '255,214,110', 0.9 * k); c.save(); c.translate(392, 520); c.scale(-0.52, 0.52); c.globalAlpha = k; stage.draw(c, q => { viewer(q, cam)(0.6); q.translate(396, 540 - 14 * k); q.scale(-0.5, 0.5); }, q => { q.save(); q.globalAlpha = k; figure(q, LOOKS.hanuman, { hand: [70, -210], ha: rad(-80), grip: true, hand2: [-60, -40], grip2: true, tail: Math.sin(t * 2.4), smile: 0.6, headA: rad(-8) }); q.restore(); }, { halo: k, rgb: '255,226,140', warm: 0.5 }); c.restore(); view(0.7); N.cloud(c, 392, 556, 1.15, t); }
    view(1); glow(c, 176, 470, 300, '255,226,156', 0.6); lotus(c, 176, 660, 0.9); actor(c, cam, 'brahma', 176, 660, 0.92, { sit: 1, hand: [lerp(70, 92, k), lerp(-90, -112, k)], ha: rad(lerp(-80, -34, k)), hand2: [-60, 6], ha2: rad(160), breathe: br(t), mouth: 0.25 + 0.4 * Math.abs(Math.sin(u * 7)), smile: 0.5, blink: blink(t, 3), extra: [{ s: -44, hand: [-104, -118], ha: rad(-100), hold: q => at(q, 0, 6, 0, z => { shape(z, poly([[-24, -30], [24, -30], [24, 6], [-24, 6]]), { fill: '#e2cf9c', lw: 2.1, edge: 5 }); for (const g of [-22, -14, -6]) stroke(z, [[-18, g], [18, g]], 1.3, 'rgba(110,60,30,.7)'); }) }, { s: 44, hand: [104, -118], ha: rad(-80), hold: q => at(q, 0, 10, 0, z => A.jarBody(z), 0.6) }] }, { shadow: 0, rgb: '255,222,150' });
    view(1); for (const [x, d, s] of [[-10, 14, 1.6], [120, 0, 1.7], [262, 10, 1.8], [400, 0, 1.7], [520, 14, 1.6]]) N.cloud(c, x, 768 + d, s, t); actor(c, cam, 'lankini', 386, 966, 0.82, namaste({ headA: rad(-14), gazeY: -1.6, lid: 0.2, breathe: br(t), blink: blink(t, 3.2, 0.4) }), { flip: true, shadow: 0, rgb: '255,222,150' }); view(1.1); for (const x of [40, 256, 480]) N.cloud(c, x, 924, 1.4, t); N.motes(c, t, 35, 26, [20, 260, 500, 800]); vig(c, 0.6);
  }
  // 5c: she understands, and the lamps of Lanka go out behind her
  function shot5c(c, t, u, L) {
    const k = ss(0.3, 1.5, u), cam = { x: 256, y: 0, z: lerp(1.05, 1, ss(0, L, u)) }, view = viewer(c, cam); screen(c); K.nightSky(c, view, t, { moon: [420, 262, 28], red: 0.9 * k }); view(0.4); K.skyline(c, 700, k); view(1); court(c, 760); const r = rng(5); for (let i = 0; i < 26; i++) { const q = frac(r() + t * 0.3); dots(c, [[r() * W + 14 * Math.sin(t * 2 + i), lerp(760, 230, q)]], 2.3 * (1 - q), `rgba(255,150,70,${k * (1 - q)})`); }
    seated(c, cam, 170, 846, 1.08, t, { hand: [lerp(58, 70, k), lerp(-150, -96, k)], ha: rad(-60), headA: rad(-10), gazeY: -1, wide: 2.6, worry: 4 }); actor(c, cam, 'hanuman', 404, 858, 0.72, { hand: [62, -20], hand2: [-58, -10], headA: rad(8), gazeY: 1, smile: 0.7, breathe: br(t), blink: blink(t, 3, 0.1), tail: Math.sin(t * 2.4), sway: Math.sin(t * 1.6) * 0.6 }, { flip: true, rgb: '255,220,140' }); vig(c);
  }

  // 6: she opens the gate herself
  function shot6(c, t, u, L) {
    const g = GO - CUT[5], o = ss(g - 0.35, g + 0.6, u), w = ss(g + 0.9, L - 0.2, u), s = word(5, 4) - 0.1 - CUT[5], sita = ss(s - 0.1, s + 0.6, u), cam = { x: 256, y: 0, z: lerp(1, 1.09, ss(g, L, u)) }, view = viewer(c, cam);
    const inside = q => { const G = q.createLinearGradient(0, 440, 0, 720); G.addColorStop(0, '#35503f'); G.addColorStop(0.6, '#a59a5c'); G.addColorStop(1, '#e8c67c'); q.fillStyle = G; q.fillRect(150, 400, 220, 330); glow(q, 256, 610, 150, '255,232,160', 0.9 * sita); A.trunks(q, 3, 690, [[256, 26, 4]], '#4d3a2a'); for (const [x, y, r] of [[200, 480, 46], [256, 456, 54], [312, 482, 46], [228, 512, 34], [286, 512, 34]]) shape(q, ell(x, y, r, r * 0.72), { fill: '#4f7442', lw: 1.8, edge: 12 }); const r = rng(8); for (let i = 0; i < 26; i++) dots(q, [[178 + r() * 156, 436 + r() * 88]], 3.4, i % 2 ? '#d9683a' : '#e8a04a'); V.groves(q, 4, 150, 370, 700, 13, '#3c5638'); if (sita) { q.save(); q.globalAlpha *= sita; at(q, 236, 700, 0, z => devotee(z, { hand: [44, -52], hand2: [36, -48], ha: rad(10), breathe: br(t), headA: rad(10), blink: false, braid: 0 }, () => {}), 0.42); q.restore(); } };
    screen(c); K.nightSky(c, view, t, { moon: [440, 262, 28] }); view(0.35); K.skyline(c, 640); view(1); K.gate(c, t, { y: 716, open: o, inside }); court(c, 712); if (o) { c.save(); c.globalAlpha = 0.5 * o; c.fillStyle = '#ffe0a0'; c.beginPath(); c.moveTo(172, 716); c.lineTo(340, 716); c.lineTo(420, 900); c.lineTo(92, 900); c.fill(); c.restore(); }
    const a = Math.sin(u * 8) * (w > 0.02 && w < 0.98 ? 1 : 0); actor(c, cam, 'hanuman', lerp(408, 336, w), lerp(862, 790, w) - 4 * Math.abs(a), lerp(0.66, 0.42, w), { ...(w > 0.02 ? { hand: [62 + 10 * a, -40], hand2: [-52 - 10 * a, -30], feet: { near: { x: 24 + 18 * a, y: -10 * Math.max(0, a), a: 0 }, far: { x: -22 - 18 * a, y: -10 * Math.max(0, -a), a: 0 } } } : namaste({})), headA: rad(-3), smile: 1, tail: Math.sin(t * 2.4), breathe: br(t), blink: blink(t, 3, 0.1), sway: Math.sin(t * 1.6) * 0.6 }, { flip: true, rgb: '255,226,150' });
    actor(c, cam, 'lankini', 96, 872, 0.98, namaste({ lean: rad(9 * ss(0.1, 0.8, u)), headA: rad(8), lid: 0.4, smile: 0.7, mouth: u > g && u < L - 2.4 ? 0.2 + 0.4 * Math.abs(Math.sin(u * 8)) : 0, breathe: br(t), blink: blink(t, 3.1, 0.3), sway: Math.sin(t * 1.4) * 0.6 }), GOLDRIM); N.motes(c, t, 51, 24, [20, 300, 500, 780]); vig(c);
  }

  // 7: the same night, under the ashoka tree
  function shot7(c, t, u, L) {
    const cam = { x: 256, y: lerp(-24, 0, ss(0, L, u)), z: lerp(1.14, 1, ss(0, L, u)) }, view = viewer(c, cam), k = ss(0.2, 1.1, u); screen(c); K.nightSky(c, view, t, { moon: [420, 250, 28] }); view(0.35); K.skyline(c, 620); view(0.7); V.groves(c, 4, -300, 800, 690, 24, '#263a2c'); glow(c, 220, 560, 330, '255,226,150', 0.35 + 0.3 * k);
    view(1); V.ground(c, 690, '#5d6240', '#1e2016'); c.save(); c.beginPath(); c.rect(-100, 330, 800, 600); c.clip(); A.trunks(c, 3, 730, [[210, 58, 8]], '#4d3a2a'); c.restore(); const r = rng(8); for (const [x, y, q] of [[60, 380, 86], [360, 380, 92], [210, 320, 118], [130, 440, 84], [300, 446, 88], [214, 410, 100]]) shape(c, ell(x, y, q, q * 0.68), { fill: '#48693e', lw: 2.4, edge: 20 }); for (let i = 0; i < 90; i++) { const a = r() * TAU, q = Math.sqrt(r()); dots(c, [[210 + Math.cos(a) * 220 * q, 390 + Math.sin(a) * 110 * q]], 4.2, i % 2 ? '#d9683a' : '#e8a04a'); }
    at(c, 176, 846, 0, z => devotee(z, { hand: [44, -52], hand2: [36, -48], ha: rad(10), breathe: br(t), headA: rad(lerp(12, -2, k)), blink: blink(t, 3, 0.2), braid: Math.sin(t * 1.2) * 1.5 }, () => {}), 1.18);
    actor(c, cam, 'hanuman', lerp(450, 392, ss(-0.2, 0.9, u)), 862, 0.74, namaste({ lean: rad(14 * k), headA: rad(8 * k), lid: 0.4, smile: 1, tail: Math.sin(t * 2.2), breathe: br(t), blink: blink(t, 3, 0.5) }), { flip: true, rgb: '255,226,150' });
    view(1); for (let i = 0; i < 12; i++) { const q = frac(t * 0.13 + i * 0.381); dots(c, [[(i * 67) % 400 + 12 * Math.sin(t + i), 440 + q * 420]], 3.4, '#d9683a'); } N.motes(c, t, 95, 24, [20, 420, 500, 800]); vig(c);
  }

  return {
    shots: [{ from: 0, draw: shot1 }, { from: CUT[1], draw: shot2a }, { from: GATE, draw: shot2b }, { from: CUT[2], draw: shot3 }, { from: CUT[3], draw: shot4a }, { from: FIST, draw: shot4b }, { from: CUT[4], draw: shot5a }, { from: BRAHMA, draw: shot5b }, { from: NOW, draw: shot5c }, { from: CUT[5], draw: shot6 }, { from: CUT[6], draw: shot7 }],
    phrases: [[0, [0, 3, 6]], [0, [6, 9, 12]], [1, [0, 1, 3]], [1, [3, 4, 6]], [1, [6, 7, 8]], [2, [0, 3, 6]], [2, [6, 7, 10]], [3, [0, 3, 6]], [3, [6, 9, 12]], [4, [0, 2, 5]], [4, [5, 6, 8]], [4, [8, 9, 10]], [4, [10, 13, 16]], [5, [0, 1, 3]], [5, [3, 4, 8]], [6, [0, 2, 5]], [6, [5, 8, 13]]],
  };
});
