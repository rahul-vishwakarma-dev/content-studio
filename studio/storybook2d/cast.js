// storybook2d / cast — one jointed adult rig that every king, sage and god is dressed from. Faces right; origin on the ground under the hips.
// figure(c, look, pose): `look` is who it is (LOOKS below), `pose` is what the body does. Nothing here knows about time.
import { INK, TAU, curve, poly, ell, shape, stroke, dots, along, limb, ik, at, rad, lerp } from './ink.js';
import { hand, cuff, pin, jewel, boyHead } from './puppets.js';

const GOLD = '#d9b13f', GOLD2 = '#b98a2c', RED = '#b8392d', UA = 62, FA = 62;
export const STAND = 200, SIT = 40; // hip height
export const LOOKS = {
  agastya: { skin: '#b98256', far: '#a5714a', cloth: '#a8713c', hem: '#7a4a26', scarf: '#c08a4c', hair: 'jata', hairCol: '#5a4a40', beard: '#d9d0bd', w: 1.12, belly: 12, beads: true, legs: 'short' },
  sage: { skin: '#c49468', far: '#ae7f56', cloth: '#c9a25c', hem: '#96642e', scarf: '#b5763c', hair: 'jata', hairCol: '#8d8478', beard: '#cfc6b4', w: 0.94, belly: 0, beads: true, legs: 'short' },
  dadhichi: { skin: '#cf9f73', far: '#b9895f', cloth: '#d2a04e', hem: '#8a4a2a', scarf: '#e0c48c', hair: 'jata', hairCol: '#b4aa9a', beard: '#ece4d2', w: 0.9, belly: 0, beads: true, legs: 'short' },
  villager: { skin: '#b98458', far: '#a3724a', cloth: '#cfc3a4', hem: '#8a4a34', scarf: '#6f8a80', hair: 'long', hairCol: '#2b2222', tache: true, w: 0.94, belly: 4, beads: false, legs: 'short' },
  hanuman: { skin: '#b57a42', far: '#9c6636', cloth: '#a03a2c', hem: GOLD, scarf: '#c98a35', hair: 'long', hairCol: '#5e3a22', crown: 'king', w: 1.06, belly: 0, gold: true, legs: 'short', muzzle: '#e2b780', tail: true },
  yama: { skin: '#74806c', far: '#637060', cloth: '#93382d', hem: GOLD, scarf: '#4a2f33', hair: 'long', hairCol: '#211c20', tache: true, crown: 'deva', w: 1.12, belly: 3, gold: true, legs: 'long', noose: true },
  nachiketa: { skin: '#cf9f6e', far: '#b98a5b', cloth: '#ece2c8', hem: '#c0813a', scarf: '#d9a24a', hair: 'long', hairCol: '#3d2a20', w: 0.76, belly: 0, legs: 'short', kid: 1.62 },
  king: { skin: '#c18d60', far: '#ab794f', cloth: '#d9c9a0', hem: GOLD, scarf: '#7d8050', hair: 'long', hairCol: '#2b2222', tache: true, crown: 'king', w: 0.98, belly: 0, gold: true, legs: 'long' },
  shiva: { skin: '#a9b4b8', far: '#94a0a6', cloth: '#c98f45', hem: '#5b3a22', hair: 'jata', hairCol: '#4a3830', w: 1.06, belly: 0, beads: true, legs: 'short', shiva: true },
  parvati: { skin: '#d3a274', far: '#bb8a5e', cloth: '#b7793f', hem: '#7a4a26', scarf: '#d3a35c', hair: 'long', hairCol: '#2a2020', w: 0.8, belly: 0, beads: true, legs: 'long', woman: '#8a4a2e' },
  parvatiBride: { skin: '#d3a274', far: '#bb8a5e', cloth: '#a82f2f', hem: GOLD, scarf: '#d8a03e', hair: 'long', hairCol: '#2a2020', w: 0.8, belly: 0, gold: true, legs: 'long', woman: '#2f6b52' },
  chandra: { skin: '#dfe3e0', far: '#c6ccce', cloth: '#7f97b8', hem: '#e6d9a8', scarf: '#e8e4d4', hair: 'long', hairCol: '#2a2c3a', crown: 'deva', w: 0.96, belly: 0, gold: true, legs: 'long' },
  daksha: { skin: '#c48c5c', far: '#ad784c', cloth: '#a8442f', hem: GOLD, scarf: '#d39a3a', hair: 'long', hairCol: '#9a9088', beard: '#d8cfbe', crown: 'king', w: 1.08, belly: 10, gold: true, legs: 'long' },
  dasharatha: { skin: '#c8946a', far: '#b07f56', cloth: '#c9a25c', hem: '#8e2f27', scarf: '#7a3f55', hair: 'long', hairCol: '#8d8478', beard: '#d6ccb8', crown: 'king', w: 1, belly: 4, gold: true, legs: 'long' },
  kaikeyi: { skin: '#d3a274', far: '#bb8a5e', cloth: '#8c3348', hem: GOLD, scarf: '#c98a35', hair: 'long', hairCol: '#2a2020', w: 0.86, belly: 0, gold: true, legs: 'long', woman: '#2f5f66' },
  vinata: { skin: '#cf9f73', far: '#b9895f', cloth: '#b0673a', hem: GOLD, scarf: '#e0b85a', hair: 'long', hairCol: '#2a2020', w: 0.82, belly: 0, gold: true, legs: 'long', woman: '#7a2f3a' },
  aruna: { skin: '#d08a55', far: '#b97544', cloth: '#c4532a', hem: GOLD, scarf: '#e08a3a', hair: 'long', hairCol: '#4a2418', crown: 'king', w: 1, belly: 0, gold: true, legs: 'long' },
  surya: { skin: '#e2ab62', far: '#cb934e', cloth: '#d9862a', hem: '#8e2f27', scarf: '#b8392d', hair: 'long', hairCol: '#4a2a1e', tache: true, crown: 'deva', w: 1, belly: 0, gold: true, legs: 'long' },
  garuda: { skin: '#d9a45a', far: '#c08d48', cloth: '#a8442f', hem: GOLD, scarf: '#3f6b52', hair: 'long', hairCol: '#5e3a22', crown: 'king', w: 1.06, belly: 0, gold: true, legs: 'short', beak: '#e0b23c' },
  ram: { skin: '#7397ad', far: '#61859b', cloth: '#dba63a', hem: '#a8442f', scarf: '#a8442f', hair: 'long', hairCol: '#1f1c26', crown: 'deva', w: 0.98, belly: 0, gold: true, legs: 'long' },
  vishnu: { skin: '#6c8ea8', far: '#5b7b94', cloth: '#e0b040', hem: '#a8442f', scarf: '#b5572f', hair: 'long', hairCol: '#1f1c26', crown: 'deva', w: 1.02, belly: 0, gold: true, legs: 'long' },
  ravana: { skin: '#a8764c', far: '#92653f', cloth: '#5d2f4a', hem: GOLD, scarf: '#8e2f27', hair: 'long', hairCol: '#1f1a1e', tache: true, crown: 'king', w: 1.14, belly: 4, gold: true, legs: 'long', heads: true },
  kartavirya: { skin: '#cf9a68', far: '#b88556', cloth: '#d9a441', hem: '#3f6b66', scarf: '#2f6b66', hair: 'long', hairCol: '#2b2222', tache: true, crown: 'king', w: 1.06, belly: 0, gold: true, legs: 'long' },
  dhruva: { skin: '#cf9f6e', far: '#b98a5b', cloth: '#d99a3a', hem: '#8e2f27', scarf: '#b5572f', hair: 'long', hairCol: '#2d221c', w: 0.76, belly: 0, legs: 'short', kid: 1.62 },
  vanara: { skin: '#a8764a', far: '#92653d', cloth: '#7d6a3a', hem: '#5b3a22', scarf: '#8a9a6a', hair: 'long', hairCol: '#5e3a22', w: 0.94, belly: 3, legs: 'short', muzzle: '#d9b080', tail: true, bare: true },
  mandhata: { skin: '#c8946a', far: '#b07f56', cloth: '#d9a441', hem: '#8e2f27', scarf: '#8e2f27', hair: 'long', hairCol: '#2b2222', tache: true, crown: 'king', w: 1, belly: 0, gold: true, legs: 'long' },
  nahusha: { skin: '#c99262', far: '#b07d50', cloth: '#6d4472', hem: GOLD, scarf: '#b5572f', hair: 'long', hairCol: '#2b2222', tache: true, crown: 'king', w: 1.02, belly: 4, gold: true, legs: 'long' },
  yudhishthira: { skin: '#cf9f6e', far: '#b98a5b', cloth: '#b98f58', hem: '#6f5230', scarf: '#d9c39a', hair: 'jata', hairCol: '#33261f', tache: true, w: 0.98, belly: 0, beads: true, legs: 'short' },
  revati: { skin: '#d3a274', far: '#bb8a5e', cloth: '#a8433f', hem: GOLD, scarf: '#d8a03e', hair: 'long', hairCol: '#2a2020', w: 0.8, belly: 0, gold: true, legs: 'long', woman: '#3f6f5a' },
  lankini: { skin: '#94855f', far: '#7f714f', cloth: '#355c48', hem: GOLD, scarf: '#8e3a2c', hair: 'long', hairCol: '#1f1a1e', w: 1.06, belly: 0, gold: true, legs: 'long', woman: '#a8782f', helm: true },
  krishna: { skin: '#6c8ea8', far: '#5b7b94', cloth: '#dba63a', hem: '#a8442f', scarf: '#b5572f', hair: 'long', hairCol: '#1f1c26', crown: 'deva', feather: true, w: 0.98, belly: 0, gold: true, legs: 'long' },
  nriga: { skin: '#c8946a', far: '#b07f56', cloth: '#e0cfa6', hem: '#3f6b66', scarf: '#3f6b66', hair: 'long', hairCol: '#4a3a30', tache: true, crown: 'king', w: 1, belly: 3, gold: true, legs: 'long' },
  pradyumna: { skin: '#c08d62', far: '#a97a52', cloth: '#4d6f8f', hem: GOLD, scarf: '#c98a35', hair: 'long', hairCol: '#2b2222', crown: 'king', w: 0.9, belly: 0, gold: true, legs: 'long' },
  samba: { skin: '#cf9f73', far: '#b9895f', cloth: '#a8504a', hem: GOLD, scarf: '#e0c48c', hair: 'long', hairCol: '#2b2222', crown: 'king', w: 0.88, belly: 0, gold: true, legs: 'long' },
  brahmin: { skin: '#c99a6e', far: '#b3855a', cloth: '#ece0c2', hem: '#a8442f', scarf: '#d08a3a', hair: 'jata', hairCol: '#33261f', tache: true, w: 0.94, belly: 6, beads: true, legs: 'short' },
  brahmin2: { skin: '#b98256', far: '#a5714a', cloth: '#e6d3a4', hem: '#6f5230', scarf: '#8a9a6a', hair: 'jata', hairCol: '#7d7064', beard: '#d6ccb8', w: 0.92, belly: 0, beads: true, legs: 'short' },
  brahma: { skin: '#d8a56c', far: '#c08f58', cloth: '#efe0bd', hem: '#b8392d', scarf: '#d98f3c', hair: 'long', hairCol: '#e9e2d4', beard: '#f3eee2', crown: 'king', w: 1.02, belly: 3, gold: true, legs: 'long', faces: true },
  balarama: { skin: '#ecd6b2', far: '#d6bd97', cloth: '#3f629c', hem: GOLD, scarf: '#5b83b8', hair: 'long', hairCol: '#2b2222', crown: 'deva', w: 1.04, belly: 0, gold: true, legs: 'long' },
  indra: { skin: '#d9ac74', far: '#c0935e', cloth: '#d8b25a', hem: '#a8442f', scarf: '#a8442f', hair: 'long', hairCol: '#2b2222', crown: 'deva', w: 1, belly: 0, gold: true, legs: 'long' },
  agni: { skin: '#c9804f', far: '#b26d40', cloth: '#a8442f', hem: GOLD, scarf: '#d39a3a', hair: 'long', hairCol: '#4a2a1e', tache: true, crown: 'deva', w: 0.97, belly: 0, gold: true, legs: 'long' },
  varuna: { skin: '#7f9aa3', far: '#6d8790', cloth: '#3f6f78', hem: GOLD, scarf: '#c7b98c', hair: 'long', hairCol: '#26282e', crown: 'deva', w: 0.97, belly: 0, gold: true, legs: 'long' },
};
/** pose: sit, hipY, lean, headA, breathe, hand:[x,y] / hand2:[x,y] (torso space, hips at 0,0), ha / ha2 (hand angle), grip / grip2, up / up2 (1 = elbow above),
 *  feet:{near,far:{x,y,a}}, sway, blink, gaze, lid, brow, smile, mouth (0..1 open), hold(c) drawn in the near hand, hold2(c) in the far hand. */
export function figure(c, L, p) {
  const b = p.breathe || 0, HY = -(p.sit ? SIT : STAND) + (p.hipY || 0), w = L.w, sway = (p.sway || 0) * 5;
  const arm = (sx, h, col, near, x) => {
    const s = [sx, -114 + b], a = ik(s, h, UA, FA, 1), z = ik(s, h, UA, FA, -1), up = near ? p.up : p.up2; let [e, q] = (a[0][1] > z[0][1]) !== !!up ? a : z;
    const an = (x ? x.ha : near ? p.ha : p.ha2) ?? Math.atan2(q[1] - e[1], q[0] - e[0]), hx = q[0] + Math.cos(an) * 7, hy = q[1] + Math.sin(an) * 7, hold = x ? x.hold : near ? p.hold : p.hold2;
    shape(c, limb(s, e, 15, 11.5), { fill: col, lw: 2.6 }); if (L.gold) cuff(c, s, e, 13.5, 0.5, 5); if (L.beads) dots(c, [0.46, 0.54].flatMap(u => [-9, -3, 3, 9].map(k => [lerp(s[0], e[0], u) + k * (e[1] - s[1]) / UA, lerp(s[1], e[1], u) - k * (e[0] - s[0]) / UA])), 2.6, '#6a3a22');
    if (hold) at(c, hx + Math.cos(an) * 6, hy + Math.sin(an) * 6, 0, hold);
    hand(c, hx, hy, an, 1, col, near ? p.grip : p.grip2);
    shape(c, limb(e, q, 12, 8.8), { fill: col, lw: 2.6 }); if (L.gold) { cuff(c, e, q, 10, 0.84, 4.5); cuff(c, e, q, 10, 0.72, 2.4, RED); } else dots(c, [-7, -2, 3, 8].map(k => [lerp(e[0], q[0], 0.86) + k * (q[1] - e[1]) / FA, lerp(e[1], q[1], 0.86) - k * (q[0] - e[0]) / FA]), 2.4, '#6a3a22'); pin(c, e[0], e[1], 2.3);
  };
  c.save(); c.translate(0, HY);
  if (L.tail) { const q = (p.tail || 0) * 14, T = [[-30, 2], [-84, 22 + q], [-138, -8 + q], [-154, -78], [-128, -132 - q], [-140, -186 - q], [-184, -204 - q]]; stroke(c, T, 17); stroke(c, T, 12.4, L.skin); stroke(c, T.map(([x, y]) => [x + 2, y + 3]), 3, 'rgba(60,32,20,.3)'); shape(c, curve([[-172, -212 - q, 1], [-196, -226 - q], [-218, -212 - q, 1], [-206, -194 - q], [-176, -192 - q, 1]]), { fill: L.hairCol, lw: 2.3, edge: 5 }); }
  if (!p.sit) legs(c, L, p, -HY, sway);
  c.save(); c.rotate(p.lean || 0);
  if (L.scarf) shape(c, curve([[-46 * w, -126 + b, 1], [-62 * w, -96], [-70 * w + sway, -40], [-74 * w + sway * 1.6, 26, 1], [-54 * w + sway * 1.6, 34, 1], [-46 * w, -30], [-34 * w, -100, 1]]), { fill: L.scarf, lw: 2.3, edge: 8 });
  for (const x of p.extra || []) arm(x.s * w, x.hand, L.far, x.s > 0, x); // a deity's second pair of arms, behind the first
  arm(-50 * w, p.hand2 || [-66 * w, 6], L.far, false);
  // neck and torso
  shape(c, curve([[-6, -160, 1], [-8, -134 + b], [-16, -121 + b, 1], [36, -121 + b, 1], [24, -136 + b], [22, -156, 1]]), { fill: L.skin, lw: 2.4, edge: 8 });
  shape(c, curve([[-52, -128 + b], [-18, -133 + b], [10, -131 + b], [36, -133 + b], [53, -126 + b], [56, -106 + b], [50, -66], [46 + L.belly, -32], [47 + L.belly * 0.7, -4, 1], [-44 - L.belly * 0.4, -4, 1], [-43 - L.belly * 0.7, -34], [-46, -66], [-56, -106 + b]].map(q => [q[0] * w, q[1], q[2]])), { fill: L.skin, lw: 2.7, edge: 15 });
  if (!L.woman) stroke(c, [[-38 * w, -87], [-28 * w, -78], [-13 * w, -76], [-2, -82]], 1.3, 'rgba(60,32,20,.4)'); if (!L.woman) stroke(c, [[8, -82], [20 * w, -76], [33 * w, -78], [42 * w, -87]], 1.3, 'rgba(60,32,20,.4)');
  if (L.belly) stroke(c, [[-14, -22], [8, -17], [30, -22]], 1.4, 'rgba(60,32,20,.45)'); shape(c, ell(8, -27, 2.2, 1.6), { fill: 'rgba(60,32,20,.6)', lw: 0, shade: 0 });
  if (L.woman) { shape(c, curve([[-53 * w, -127 + b, 1], [-18, -132 + b], [4, -120 + b], [28, -132 + b], [54 * w, -126 + b, 1], [58 * w, -104 + b], [52 * w, -74, 1], [6, -68], [-48 * w, -74, 1], [-58 * w, -104 + b]]), { fill: L.woman, lw: 2.5, edge: 13 }); const q = [[-48 * w, -76], [6, -70], [52 * w, -76]]; stroke(c, q, 5.6); stroke(c, q, 3.4, GOLD); }
  else { stroke(c, [[-40 * w, -124 + b], [2, -76], [44 * w, -12]], 3.4, INK); stroke(c, [[-40 * w, -124 + b], [2, -76], [44 * w, -12]], 1.8, '#efe3c6'); } // sacred thread
  if (L.gold) { const n = [[-28, -128 + b], [-8, -110 + b], [16, -108 + b], [40, -128 + b]]; stroke(c, n, 11); stroke(c, n, 7.6, GOLD); dots(c, along(n, 13), 1.3, '#7a4b1c'); jewel(c, 5, -96 + b, 8.5); }
  if (L.beads) { for (const [d, n] of [[34, 15], [62, 21]]) { const l = Array.from({ length: n }, (_, i) => { const u = i / (n - 1) * 2 - 1; return [5 + u * 36 * w, -128 + b + d * (1 - u * u)]; }); for (const [x, y] of l) shape(c, ell(x, y, 3.7), { fill: '#7a4226', lw: 1.1, shade: 0.4, edge: 2 }); } }
  if (L.scarf) { shape(c, curve([[-54 * w, -122 + b, 1], [-36 * w, -133 + b], [-20 * w, -130 + b, 1], [2, -84], [30 * w, -40], [48 * w + L.belly, -8, 1], [24 * w, -2, 1], [-8 * w, -44], [-40 * w, -92]]), { fill: L.scarf, lw: 2.3, edge: 8 }); stroke(c, [[-40 * w, -122 + b], [-10 * w, -70], [34 * w, -8]], 1.1, 'rgba(50,24,14,.45)'); stroke(c, [[-26 * w, -128 + b], [6 * w, -72], [42 * w, -16]], 2, L.gold ? GOLD : L.hem); }
  c.restore();
  if (p.sit) lap(c, L, w, sway);
  c.rotate(p.lean || 0);
  // waist sash
  const bw = 1 + L.belly / 60; shape(c, curve([[-50 * w * bw, -14, 1], [0, -7], [51 * w * bw, -14, 1], [53 * w * bw, 3, 1], [0, 10], [-52 * w * bw, 3, 1]]), { fill: L.gold ? GOLD : L.hem, lw: 2.4, edge: 5 }); if (L.gold) dots(c, along([[-46 * w, -5], [0, 1], [47 * w, -5]], 17), 1.4, '#80551f');
  if (L.noose && !p.sit) for (const [x, y, rx, ry] of [[-34, 26, 15, 25], [-30, 28, 15, 25], [-26, 30, 15, 25]]) { c.strokeStyle = INK; c.lineWidth = 6.4; c.stroke(ell(x, y, rx, ry, 0.12)); c.strokeStyle = '#c9a56a'; c.lineWidth = 3.8; c.stroke(ell(x, y, rx, ry, 0.12)); }
  c.save(); c.translate(8, -144); c.rotate(p.headA || 0); if (L.kid) { c.translate(0, b * 0.6); c.scale(-L.kid, L.kid); boyHead(c, { ...p, gaze: -(p.gazeY || 0), frown: 0 }, L.skin); } else { c.translate(-8, 144 + b * 0.6); if (L.heads) for (const i of [4, 3, 2, 1, -5, -4, -3, -2, -1]) { c.save(); c.translate(Math.sign(i) * (14 + Math.abs(i) * 33), Math.abs(i) * 1.5 - 26); c.scale(i < 0 ? -0.8 : 0.8, 0.8); head(c, L, { ...p, mouth: 0 }); c.restore(); } (L.faces ? threeFaces : head)(c, L, p); } c.restore();
  arm(51 * w, p.hand || [68 * w, 4], L.skin, true);
  c.restore();
}
function legs(c, L, p, G, sway) {
  const f = p.feet || {}, N = f.near || { x: 24, y: 0, a: 0 }, F = f.far || { x: -22, y: 0, a: 0 }, w = L.w, foot = (q, col) => at(c, q.x, G + (q.y || 0), q.a || 0, k => { shape(k, curve([[-15, 0, 1], [-17, -13], [-9, -24], [8, -22], [25, -13], [37, -5], [35, 0, 1]]), { fill: col, lw: 2.5, edge: 8 }); stroke(k, [[25, -7], [23, -2]], 1.1); stroke(k, [[19, -9], [18, -4]], 1); if (L.gold) band(k, -17, -20, 15); });
  const top = L.legs === 'short' ? 64 : 20;
  for (const [q, col, hx] of [[F, L.far, -20], [N, L.skin, 20]]) { if (top > 40) shape(c, limb([lerp(hx * w, q.x, 0.55) + 3, G - 96], [q.x - 3, G + (q.y || 0) - 20], 17, 11), { fill: col, lw: 2.5 }); foot(q, col); }
  if (L.woman) return skirt(c, L, G, sway);
  const y = G - top, l = F.x - 26 + sway, r = N.x + 24 + sway;
  shape(c, curve([[-50 * w, -6, 1], [-60 * w, 24], [lerp(-62 * w, l, 0.6), y * 0.55], [l - 4, y - 6, 1], [lerp(l, r, 0.22), y + 5], [lerp(l, r, 0.44), y - 8, 1], [lerp(l, r, 0.56), y - 8, 1], [lerp(l, r, 0.8), y + 6], [r + 4, y - 5, 1], [lerp(62 * w, r, 0.6), y * 0.55], [60 * w, 24], [51 * w, -6, 1]]), { fill: L.cloth, lw: 2.7, edge: 17 });
  for (const h of [[[l - 3, y - 10], [lerp(l, r, 0.22), y], [lerp(l, r, 0.44), y - 13]], [[lerp(l, r, 0.56), y - 13], [lerp(l, r, 0.8), y + 1], [r + 3, y - 9]]]) { stroke(c, h, 7.6); stroke(c, h, 5, L.hem); }
  for (const [u, v] of [[-34, 0.14], [-14, 0.34], [30, 0.72], [44, 0.9]]) stroke(c, [[u * w, 12], [lerp(u * w, lerp(l, r, v), 0.6), y * 0.55], [lerp(l, r, v), y - 16]], 1.2, 'rgba(60,34,18,.42)');
  shape(c, curve([[-4, 6, 1], [9, 6, 1], [14 + sway * 0.6, y * 0.5], [20 + sway, y - 22, 1], [4 + sway, y - 14], [-10 + sway, y - 22, 1], [-6 + sway * 0.6, y * 0.5]]), { fill: L.scarf || L.hem, lw: 2.2, edge: 6 }); stroke(c, [[3, 14], [5 + sway * 0.6, y * 0.5], [5 + sway, y - 24]], 1.1, 'rgba(50,24,14,.5)');
}
/** Pleated sari skirt to the ground. */
function skirt(c, L, G, sway) {
  const w = L.w, y = G - 7; shape(c, curve([[-50 * w, -6, 1], [-66 * w, 26], [-68 * w, y * 0.5], [-72 * w + sway, y - 4, 1], [-20 + sway, y + 4], [30 + sway, y + 4], [74 * w + sway, y - 4, 1], [66 * w, y * 0.5], [64 * w, 26], [51 * w, -6, 1]]), { fill: L.cloth, lw: 2.7, edge: 17 });
  for (const [a, b] of [[-34, -52], [-18, -28], [30, 38], [42, 56]]) stroke(c, [[a * w, 10], [(a + b) / 2 * w + sway * 0.4, y * 0.5], [b * w + sway, y - 14]], 1.2, 'rgba(50,14,14,.45)');
  shape(c, curve([[-10, 4, 1], [18, 4, 1], [26 + sway * 0.5, y * 0.5], [34 + sway, y - 12, 1], [10 + sway, y - 8], [-14 + sway, y - 12, 1], [-10 + sway * 0.5, y * 0.5]]), { fill: L.scarf, lw: 2.1, edge: 7 }); for (const q of [-2, 6, 14]) stroke(c, [[q, 10], [q * 1.4 + sway * 0.5, y * 0.5], [q * 2 + sway, y - 14]], 1.1, 'rgba(70,34,10,.5)');
  const h = [[-71 * w + sway, y - 10], [-20 + sway, y - 3], [30 + sway, y - 3], [73 * w + sway, y - 10]]; stroke(c, h, 8.4); stroke(c, h, 5.6, L.hem); dots(c, along(h, 21), 1.3, '#80551f');
}
/** Brahma: three of his four faces, two in profile and one towards us. */
function threeFaces(c, L, p) {
  const side = { ...p, mouth: 0 }; c.save(); c.translate(6, 0); c.save(); c.translate(-4, 0); c.scale(-0.92, 0.92); c.translate(6, -14); head(c, L, side); c.restore(); c.save(); c.translate(6, 0); c.scale(0.92, 0.92); c.translate(6, -14); head(c, L, side); c.restore();
  const m = p.mouth || 0, s = p.smile || 0; shape(c, curve([[-26, -222, 1], [30, -222, 1], [33, -196], [27, -168], [2, -152], [-23, -168], [-29, -196]]), { fill: L.skin, lw: 2.6, edge: 11 });
  shape(c, curve([[-29, -192, 1], [-22, -176], [-10, -170], [2, -172], [14, -170], [26, -176], [33, -192, 1], [30, -150], [18, -116], [2, -98, 1], [-14, -116], [-26, -150]]), { fill: L.beard, lw: 2.4, edge: 9 }); for (const q of [[[-14, -160], [-10, -134], [-2, -108]], [[2, -156], [2, -130], [2, -106]], [[18, -160], [14, -134], [6, -108]]]) stroke(c, q, 1.1, 'rgba(120,104,84,.45)');
  shape(c, ell(2, -163, 7 + s * 2, 1.2 + 5 * m), { fill: '#6b2b26', lw: 1.4, shade: 0 }); for (const d of [-1, 1]) shape(c, curve([[2, -174, 1], [2 + d * 11, -175], [2 + d * 22, -168 - s * 4, 1], [2 + d * 11, -168]]), { fill: L.beard, lw: 1.5, edge: 3 });
  stroke(c, [[1, -200], [-1, -184], [2, -180], [6, -182]], 1.7);
  for (const d of [-1, 1]) { const x = 2 + d * 13; stroke(c, [[x - 8, -207.5 - (d < 0 ? 0 : 1)], [x, -211], [x + 8, -207.5 - (d < 0 ? 1 : 0)]], 4); stroke(c, [[x - 8, -207.5], [x, -211], [x + 8, -207.5]], 2.6, L.beard); if (p.blink) stroke(c, [[x - 7, -197], [x, -193.5], [x + 7, -197]], 2.2); else { shape(c, curve([[x - 8, -197, 1], [x, -201.5], [x + 8, -197, 1], [x, -193.5]]), { fill: '#f1e6cc', lw: 1.5, shade: 0 }); dots(c, [[x + (p.gaze || 0), -197.3]], 2.7, '#1d1517'); stroke(c, [[x - 9, -197], [x, -202.5], [x + 9, -197]], 1.9); } }
  shape(c, curve([[2, -221, 1], [5, -215], [2, -208, 1], [-1, -215]]), { fill: RED, lw: 0.8, shade: 0 });
  shape(c, curve([[-28, -238, 1], [-26, -262], [-14, -288], [2, -318, 1], [18, -288], [30, -262], [32, -238, 1]]), { fill: GOLD, lw: 2.5, edge: 9 }); for (const [y, q] of [[-256, 25], [-274, 18], [-290, 10]]) { const l = [[2 - q, y], [2, y + 4], [2 + q, y]]; stroke(c, l, 3.4, INK); stroke(c, l, 1.8, '#f0d98c'); } shape(c, ell(2, -264, 5, 7), { fill: RED, lw: 1.5, shade: 0.3, edge: 3 });
  shape(c, curve([[-32, -242, 1], [36, -242, 1], [34, -221, 1], [2, -217], [-30, -221, 1]]), { fill: GOLD2, lw: 2.4, edge: 5 }); dots(c, along([[-26, -231], [30, -231]], 13), 1.9, '#f6e6b4'); c.restore();
}
const band = (k, x0, y, x1) => { stroke(k, [[-12, y], [4, y - 1.5]], 6); stroke(k, [[-12, y], [4, y - 1.5]], 3.6, GOLD); };
/** Cross-legged lap, hips at 0,0 and ground at SIT. */
function lap(c, L, w, sway) {
  shape(c, curve([[-104, SIT, 1], [-112, SIT - 18], [-92, 2], [-48, -14], [48, -14], [94, 2], [114, SIT - 18], [104, SIT, 1]]), { fill: L.cloth, lw: 2.8, edge: 16 });
  shape(c, curve([[-92, SIT - 2, 1], [-58, SIT - 24], [6, SIT - 26], [44, SIT - 8], [18, SIT + 2], [-60, SIT + 3]]), { fill: L.skin, lw: 2.3, edge: 8 }); shape(c, curve([[90, SIT - 2, 1], [62, SIT - 22], [18, SIT - 24], [-10, SIT - 8], [14, SIT + 3], [60, SIT + 3]]), { fill: L.far, lw: 2.3, edge: 8 });
  for (const q of [[[-30, -8], [-64, 6], [-94, 16]], [[30, -8], [66, 6], [96, 16]], [[-14, -8], [-44, 8], [-80, 22]], [[16, -8], [46, 8], [80, 22]]]) stroke(c, q, 1.2, 'rgba(60,34,18,.42)');
  for (const s of [-1, 1]) { const h = [[s * 104, SIT - 5], [s * 84, SIT - 12], [s * 52, 9]]; stroke(c, h, 6.4); stroke(c, h, 4, L.hem); }
  shape(c, curve([[-12, 0, 1], [14, 0, 1], [20 + sway, 16], [13 + sway, SIT - 6, 1], [-11 + sway, SIT - 6, 1], [-18 + sway, 16]]), { fill: L.scarf || L.hem, lw: 2, edge: 5 });
}
function head(c, L, p) {
  const skin = L.skin, hc = L.hairCol, fine = 'rgba(250,236,210,.28)', dark = 'rgba(40,26,20,.4)', jata = L.hair === 'jata';
  if (jata) { shape(c, curve([[0, -224, 1], [-28, -214], [-42, -184], [-46, -148], [-52, -112], [-44, -96, 1], [-34, -108], [-28, -94, 1], [-18, -112], [-8, -146], [0, -172, 1]]), { fill: hc, lw: 2.5, edge: 10 }); for (const o of [0, 9, 18]) stroke(c, [[-8 - o * 0.6, -210 + o], [-24 - o * 0.7, -176], [-29 - o * 0.7, -140], [-30 - o * 0.6, -106]], 1.1, dark); }
  else { shape(c, curve([[2, -226, 1], [-26, -214], [-40, -182], [-43, -148], [-38, -122], [-24, -114], [-12, -122], [-8, -146], [0, -170, 1]]), { fill: hc, lw: 2.5, edge: 10 }); for (const o of [0, 9, 18]) stroke(c, [[-6 - o * 0.5, -212 + o], [-20 - o * 0.7, -180], [-24 - o * 0.6, -146], [-22 - o * 0.5, -124]], 1, 'rgba(140,116,104,.35)'); }
  shape(c, curve([[-6, -226, 1], [36, -226, 1], [43, -214], [43, -203, 1], [50, -191], [58, -179, 1], [55, -174], [46, -173, 1], [49, -167, 1], [46, -163, 1], [48, -157, 1], [43, -152, 1], [44, -143], [36, -136], [22, -137], [6, -145], [-6, -156], [-9, -186]]), { fill: skin, lw: 2.6, edge: 13 });
  const by = -(p.brow || 0), bc = L.beard || hc; stroke(c, [[14, -210 - (p.worry || 0)], [24, -213.5 + by], [39, -208 + (p.stern || 0)]], L.beard ? 4 : 3, L.beard ? INK : hc); if (L.beard) stroke(c, [[14, -210 - (p.worry || 0)], [24, -213.5 + by], [39, -208 + (p.stern || 0)]], 2.8, bc);
  const g = p.gaze || 0, gy = p.gazeY || 0, lid = p.lid || 0, wide = p.wide || 0;
  if (p.blink) stroke(c, [[16, -199], [27, -196], [38, -200]], 2.4);
  else { shape(c, curve([[17, -199, 1], [25, -203.5 - wide], [33, -203 - wide], [39, -199, 1], [30, -195.5 + wide * 0.5], [23, -196 + wide * 0.5]]), { fill: '#f1e6cc', lw: 1.5, shade: 0 }); dots(c, [[31 + g, -199 + gy + lid * 1.2]], 2.7, '#1d1517'); dots(c, [[32 + g, -200.6 + gy]], 0.9, '#fff3d8'); shape(c, curve([[16, -200, 1], [25, -205 - wide], [34, -204.5 - wide], [40, -200, 1], [33, -201.4 - wide + lid * 3.4], [24, -201.4 - wide + lid * 3.4]]), { fill: skin, lw: 1.1, shade: 0 }); stroke(c, [[15, -199], [25, -204.5 - wide], [34, -204 - wide], [41, -199]], 2); }
  stroke(c, [[45, -178], [49, -177]], 1.5);
  const s = p.smile || 0, m = p.mouth || 0;
  if (L.beard) {
    shape(c, curve([[2, -190, 1], [10, -172], [22, -165], [45, -164, 1], [49, -150], [44, -128], [34, -104], [20, -84, 1], [8, -102], [-3, -130], [-8, -158], [-7, -186, 1]]), { fill: L.beard, lw: 2.4, edge: 9 });
    for (const q of [[[4, -168], [8, -136], [18, -98]], [[16, -160], [19, -132], [22, -100]], [[28, -158], [29, -134], [26, -106]], [[38, -156], [38, -138], [32, -114]]]) stroke(c, q, 1.1, 'rgba(90,74,56,.45)');
    if (m) shape(c, ell(41, -159.5, 5, 1 + 4 * m), { fill: '#4b2020', lw: 1.4, shade: 0 });
    shape(c, curve([[49, -171, 1], [38, -172], [26, -166], [14, -158 - s * 5, 1], [26, -158], [40, -162 + s], [50, -165, 1]]), { fill: L.beard, lw: 1.7, edge: 4 }); if (!m) stroke(c, [[31, -157.5 - s * 1.5], [40, -156.5 + s * 1.5], [47, -159 - s * 2]], 1.6, '#7d3f30');
    if (s > 0.3) stroke(c, [[12, -181], [17, -176], [24, -175]], 1.2, 'rgba(90,40,24,.5)');
  } else {
    if (L.tache) shape(c, curve([[47, -170, 1], [36, -171], [26, -166.5], [17, -169 - s * 2], [13, -175, 1], [13, -167], [22, -163], [34, -164.5]]), { fill: hc, lw: 1.1, shade: 0 });
    if (m) shape(c, ell(41, -160, 4.6, 1 + 3.6 * m), { fill: '#5b2422', lw: 1.4, shade: 0 }); else stroke(c, [[34, -160 - s * 2], [40, -159 + s], [47, -162]], 1.9, '#7d2f2a');
  }
  if (L.muzzle) { // vanara face: warm muzzle over the human profile
    shape(c, curve([[14, -183], [30, -186], [46, -186], [58, -180], [65, -170], [64, -158], [55, -147], [38, -139], [20, -143], [10, -157], [9, -172]]), { fill: L.muzzle, lw: 2.3, edge: 9 }); shape(c, ell(60, -176, 5, 3.6, 0.5), { fill: '#7a4a30', lw: 1.3, shade: 0 });
    if (m) shape(c, ell(52, -158, 7, 1.5 + 3.5 * m), { fill: '#5b2422', lw: 1.5, shade: 0 }); else stroke(c, [[28, -160 - s * 5], [42, -154 + s], [54, -156], [63, -162 - s]], 2, '#6d2f22'); stroke(c, [[60, -172], [59, -165]], 1.3, 'rgba(90,46,28,.7)');
    for (const q of [[[4, -152], [0, -140], [8, -132]], [[12, -144], [11, -133], [20, -130]]]) stroke(c, q, 3, L.hairCol);
  }
  if (L.shiva) { // crescent in the locks, third eye, cobra round the neck
    shape(c, curve([[33, -219, 1], [36, -213], [33, -207, 1], [30, -213]]), { fill: '#f1e6cc', lw: 1.2, shade: 0 }); dots(c, [[33, -213]], 1.4, '#b8392d');
  }
  if (L.beak) { shape(c, curve([[36, -186, 1], [54, -186], [70, -174], [66, -154, 1], [56, -164], [40, -163, 1]]), { fill: L.beak, lw: 2.4, edge: 6 }); if (m) shape(c, curve([[42, -162, 1], [58, -160], [50, -150 - 0 * m], [40, -153, 1]]), { fill: '#b98a2c', lw: 1.8, edge: 3 }); else stroke(c, [[40, -166], [52, -167], [62, -163]], 1.6, '#7a4a1c'); dots(c, [[52, -179]], 1.5, '#5b3a22'); }
  // ear
  shape(c, curve([[-2, -196], [6, -199], [8, -188], [3, -178], [-2, -182]]), { fill: skin, lw: 1.6, shade: 0.5, edge: 3 }); if (L.gold) { shape(c, ell(2, -169, 6), { fill: GOLD, lw: 1.7, shade: 0.4, edge: 3 }); dots(c, [[2, -169]], 2, RED); } else shape(c, ell(1, -174, 3.4), { fill: '#7a4226', lw: 1.1, shade: 0 });
  if (jata) {
    shape(c, curve([[38, -213, 1], [32, -230], [14, -238], [-10, -234], [-29, -218], [-34, -196], [-20, -192, 1], [-6, -204], [6, -213], [22, -216]]), { fill: hc, lw: 2.4, edge: 8 }); for (const q of [[[30, -220], [10, -226], [-22, -206]], [[24, -230], [4, -232], [-26, -214]]]) stroke(c, q, 1.1, L.beard && hc !== '#5a4a40' ? dark : fine);
    shape(c, curve([[-12, -232], [-19, -250], [-9, -268], [9, -272], [25, -262], [27, -245], [18, -233]]), { fill: hc, lw: 2.4, edge: 8 }); for (const q of [[[-14, -246], [4, -252], [24, -246]], [[-12, -258], [4, -264], [20, -258]]]) stroke(c, q, 1.2, dark);
    for (let i = 0; i < 7; i++) shape(c, ell(-12 + i * 5.2, -234 - 2.4 * Math.sin(i / 6 * Math.PI), 3.2), { fill: '#7a4226', lw: 1, shade: 0 });
    if (L.shiva) { shape(c, curve([[22, -282, 1], [34, -270], [35, -252], [22, -240, 1], [26, -254], [26, -268]]), { fill: '#f6edcf', lw: 1.8, shade: 0.2, edge: 3 }); const sn = [[-12, -130], [4, -118], [34, -118], [56, -112], [66, -120]]; stroke(c, sn, 11); stroke(c, sn, 7.4, '#5f7f5a'); shape(c, curve([[60, -114, 1], [55, -128], [61, -142], [73, -142], [79, -130], [71, -114, 1]]), { fill: '#6f9066', lw: 2, edge: 5 }); dots(c, [[71, -132]], 1.7, '#1d1517'); }
    for (const y of [-221.5, -218, -214.6]) stroke(c, [[16, y], [27, y - 0.6], [38, y + 0.6]], 1.5, '#eadfc8');
  } else {
    if (L.woman) { // parted hair, bun, forehead jewel and a long braid
      const br = [[-34, -168], [-44, -130], [-42, -88], [-50 + (p.sway || 0) * 4, -36]]; stroke(c, br, 17); stroke(c, br, 12.6, hc); for (let i = 1; i < 9; i++) { const y = -166 + i * 15; stroke(c, [[-50, y - 3], [-42, y + 4], [-35, y - 3]], 1.1, 'rgba(160,126,100,.5)'); } shape(c, ell(-50 + (p.sway || 0) * 4, -30, 7, 9), { fill: GOLD, lw: 1.8, edge: 4 });
      shape(c, curve([[40, -212, 1], [36, -230], [14, -240], [-14, -234], [-34, -212], [-40, -182], [-30, -164], [-16, -170], [-10, -190], [0, -208], [20, -217]]), { fill: hc, lw: 2.4, edge: 8 }); for (const q of [[[28, -224], [4, -224], [-24, -196]], [[18, -232], [-8, -228], [-32, -200]]]) stroke(c, q, 1, 'rgba(160,126,100,.45)');
      shape(c, ell(-34, -218, 19, 17), { fill: hc, lw: 2.3, edge: 7 }); for (let i = 0; i < 9; i++) { const a = i / 9 * TAU; shape(c, ell(-34 + Math.cos(a) * 17, -218 + Math.sin(a) * 15, 4.2), { fill: '#f0e2bd', lw: 1.1, shade: 0 }); }
      const tk = [[10, -238], [24, -230], [33, -218]]; stroke(c, tk, 4.4); stroke(c, tk, 2.6, GOLD); jewel(c, 34, -217, 5); shape(c, ell(54, -176, 2.6), { fill: GOLD, lw: 1.1, shade: 0 });
      if (L.helm) { shape(c, curve([[-22, -226, 1], [-26, -252, 1], [-8, -244, 1], [2, -274, 1], [14, -250, 1], [30, -268, 1], [32, -242, 1], [48, -242, 1], [42, -216, 1], [12, -232]]), { fill: '#b9832e', lw: 2.5, edge: 7 }); stroke(c, [[-20, -231], [12, -238], [41, -222]], 2, '#f0d98c'); shape(c, ell(12, -248, 4.4, 6), { fill: RED, lw: 1.5, shade: 0.3, edge: 3 }); }
    }
    else if (L.crown === 'king') { const pk = [[-10, -228], [-17, -252], [-5, -244], [2, -268], [13, -250], [21, -278], [30, -250], [40, -266], [44, -244], [53, -250], [47, -228]]; shape(c, curve(pk.map((q, i) => [...q, i % 2 || i === 0 || i === 10 ? 1 : 1]), true), { fill: GOLD, lw: 2.5, edge: 7 }); for (const i of [1, 3, 5, 7, 9]) shape(c, ell(pk[i][0], pk[i][1] - 2, 3), { fill: '#f0e0b4', lw: 1.3, shade: 0 }); shape(c, ell(21, -249, 4.6, 6.5), { fill: RED, lw: 1.5, shade: 0.3, edge: 3 }); dots(c, [[3, -246], [38, -247]], 2.6, '#4d7a72'); }
    else if (L.bare) { for (const q of [[[34, -222], [10, -234], [-24, -220]], [[20, -226], [-8, -230], [-34, -200]]]) stroke(c, q, 6, hc); }
    else if (!L.crown) { shape(c, curve([[-12, -218, 1], [-18, -240], [4, -262], [34, -256], [50, -236], [44, -216, 1], [18, -222]]), { fill: L.hem, lw: 2.5, edge: 9 }); for (const q of [[[-14, -228], [14, -244], [44, -242]], [[-10, -222], [16, -232], [46, -228]], [[-6, -250], [16, -254], [36, -250]]]) stroke(c, q, 1.3, 'rgba(40,18,12,.5)'); }
    else { shape(c, curve([[-6, -240, 1], [-10, -262], [2, -288], [15, -306], [20, -326, 1], [25, -306], [38, -288], [50, -262], [47, -240, 1]]), { fill: GOLD, lw: 2.5, edge: 9 }); for (const [y, r] of [[-258, 27], [-276, 21], [-292, 13]]) { const l = [[20 - r, y], [20, y + 4], [20 + r, y]]; stroke(c, l, 3.4, INK); stroke(c, l, 1.8, '#f0d98c'); dots(c, along(l, 7), 1.2, '#8a5a24'); } shape(c, ell(20, -267, 4.4, 6), { fill: RED, lw: 1.5, shade: 0.3, edge: 3 }); shape(c, curve([[-8, -244, 1], [-26, -262], [-30, -244], [-22, -224], [-8, -226, 1]]), { fill: GOLD, lw: 2.1, edge: 5 }); shape(c, ell(-19, -243, 3.4), { fill: '#4d7a72', lw: 1.2, shade: 0 }); }
    if (L.feather) at(c, -4, -282, -0.32 + (p.sway || 0) * 0.03, k => { stroke(k, [[2, 30], [0, 0], [-4, -40]], 2, '#6d5a2a'); shape(k, curve([[0, 8, 1], [-17, -16], [-22, -46], [-6, -70], [12, -50], [12, -18]]), { fill: '#4d7a4a', lw: 2.2, edge: 7 }); for (const y of [0, -10, -20]) for (const d of [-1, 1]) stroke(k, [[-1, y], [d * 11 - 2, y - 13]], 1, 'rgba(230,220,140,.5)'); shape(k, ell(-5, -44, 11, 13), { fill: '#c9a13c', lw: 1.5, shade: 0 }); shape(k, ell(-5, -43, 7.4, 9), { fill: '#3f7f8a', lw: 1, shade: 0 }); shape(k, ell(-5, -41, 4, 5), { fill: '#2a2f66', lw: 0, shade: 0 }); });
    if (L.crown) {
    shape(c, curve([[-11, -244, 1], [49, -244, 1], [47, -225, 1], [20, -221], [-10, -225, 1]]), { fill: GOLD2, lw: 2.4, edge: 5 }); dots(c, along([[-6, -234], [44, -234]], 12), 1.9, '#f6e6b4');
    }
    shape(c, curve([[27, -219, 1], [30, -214], [27, -208, 1], [24, -214]]), { fill: RED, lw: 0.8, shade: 0 });
  }
}
/** Shiva's trident, held on the shaft, points up. */
export function trident(c, a = 0, s = 1, len = 190) { at(c, 0, 0, a, k => { stroke(k, [[0, len], [0, -120]], 9); stroke(k, [[0, len], [0, -120]], 5.6, GOLD2); shape(k, curve([[-6, -116, 1], [-32, -132], [-34, -176, 1], [-22, -148], [-6, -136, 1], [-7, -168], [0, -194, 1], [7, -168], [6, -136, 1], [22, -148], [34, -176, 1], [32, -132], [6, -116, 1]]), { fill: GOLD, lw: 2.4, edge: 6 }); shape(k, curve([[-14, -92, 1], [14, -76, 1], [14, -92, 1], [-14, -76, 1]]), { fill: RED, lw: 1.8, edge: 4 }); }, s); }
/** Hanuman's mace, held at the grip, head up. */
export function mace(c, a = 0, s = 1) { at(c, 0, 0, a, k => { stroke(k, [[0, 34], [0, -84]], 10); stroke(k, [[0, 34], [0, -84]], 6.6, GOLD2); for (const y of [-14, 12, 30]) stroke(k, [[-5, y], [5, y]], 3, '#f0dca0'); shape(k, curve([[-9, -80, 1], [-31, -94], [-36, -118], [-22, -140], [0, -148], [22, -140], [36, -118], [31, -94], [9, -80, 1]]), { fill: GOLD, lw: 2.6, edge: 12 }); for (const x of [-19, 0, 19]) stroke(k, [[x * 0.4, -83], [x * 1.25, -116], [x * 0.4, -145]], 1.6, '#80551f'); shape(k, curve([[-6, -146, 1], [0, -164, 1], [6, -146, 1]]), { fill: '#f0dca0', lw: 1.8, edge: 3 }); }, s); }
/** Balarama's plough, held at the middle of the shaft, share at the top. */
export function plough(c, a = 0, s = 1) { at(c, 0, 0, a, k => { stroke(k, [[0, 128], [0, 0], [2, -104]], 11); stroke(k, [[0, 128], [0, 0], [2, -104]], 7.2, '#8a5a34'); for (const y of [-60, 40, 100]) stroke(k, [[-5, y], [5, y]], 3.4, GOLD); shape(k, curve([[-9, -96, 1], [-8, -118], [14, -136], [44, -138], [70, -120, 1], [46, -122], [26, -112], [12, -92, 1]]), { fill: '#a87442', lw: 2.6, edge: 7 }); shape(k, curve([[42, -140, 1], [66, -136], [88, -108, 1], [62, -118], [44, -121, 1]]), { fill: GOLD, lw: 2.2, edge: 5 }); }, s); }
/** Indra's vajra: two-ended thunderbolt, held in the middle. */
export function vajra(c, a = 0, s = 1) { at(c, 0, 0, a, k => { for (const d of [-1, 1]) { shape(k, curve([[-5, d * 7, 1], [-15, d * 18], [-12, d * 32], [0, d * 44, 1], [12, d * 32], [15, d * 18], [5, d * 7, 1]]), { fill: '#e2c66a', lw: 2, edge: 5 }); stroke(k, [[0, d * 10], [0, d * 40]], 1.6, '#8a5a24'); stroke(k, [[-6, d * 14], [-7, d * 28]], 1.1, '#8a5a24'); stroke(k, [[6, d * 14], [7, d * 28]], 1.1, '#8a5a24'); } shape(k, ell(0, 0, 7, 9), { fill: GOLD2, lw: 1.8, edge: 3 }); }, s); }
/** Asura as one dark cut-out with ember eyes. Faces left. a1, a2: near and far upper-arm angles, up = positive. */
export function asura(c, o = {}) {
  const { col = '#1d1a24', rim = 'rgba(150,120,110,.35)', a1 = 0.7, a2 = -0.5, glare = 1, club = true, horn = 1 } = o, parts = [], add = q => parts.push(q);
  const arm = (x, a, far) => { const s = [x, -262], e = [x + (far ? 1 : -1) * Math.cos(a) * 70, -262 - Math.sin(a) * 70], h = [e[0] + (far ? 16 : -16), e[1] - 66]; add(limb(s, e, 24, 15)); add(limb(e, h, 16, 10)); add(ell(h[0], h[1], 14)); for (const q of [-9, 0, 9]) add(curve([[h[0] + q - 4, h[1] - 6, 1], [h[0] + q * 1.3, h[1] - 24, 1], [h[0] + q + 5, h[1] - 6, 1]])); if (club && !far) add(curve([[h[0] - 5, h[1] + 34, 1], [h[0] - 9, h[1] - 40], [h[0] - 27, h[1] - 66], [h[0] - 25, h[1] - 100], [h[0], h[1] - 116], [h[0] + 23, h[1] - 100], [h[0] + 25, h[1] - 66], [h[0] + 9, h[1] - 40], [h[0] + 6, h[1] + 34, 1]])); };
  arm(46, a2, true); arm(-46, a1, false);
  for (const d of [-1, 1]) { add(limb([d * 24, -130], [d * 38, -66], 29, 18)); add(limb([d * 38, -66], [d * 33, -10], 19, 12)); add(curve([[d * 33 - 40, 0, 1], [d * 33 - 24, -18], [d * 33 + 14, -20], [d * 33 + 16, 0, 1]])); }
  add(curve([[-66, -268], [-24, -292], [28, -292], [68, -268], [70, -216], [48, -160], [62, -92, 1], [40, -104], [26, -72, 1], [8, -100], [-10, -66, 1], [-28, -102], [-50, -78, 1], [-52, -120], [-48, -160], [-70, -216]]));
  add(curve([[-28, -276, 1], [-50, -300, 1], [-45, -314], [-44, -334], [-16, -352], [20, -352], [44, -330], [62, -300], [56, -282, 1], [70, -262, 1], [40, -262, 1], [18, -272, 1]])); // jaw and mane
  for (const [x, d] of [[-24, -1], [20, 1]]) add(curve([[x - 10, -338, 1], [x + d * 24, -354], [x + d * 27 * horn, -396, 1], [x + d * 9, -368], [x + 10, -344, 1]]));
  c.lineJoin = 'round'; c.lineWidth = 4.4; c.strokeStyle = rim; for (const q of parts) c.stroke(q); c.fillStyle = col; for (const q of parts) c.fill(q); // rim first, so no joint shows inside
  for (const y of [-196, -180]) stroke(c, [[-40, y], [-2, y + 8], [40, y]], 2, 'rgba(190,150,110,.16)'); stroke(c, [[-50, -146], [0, -138], [50, -146]], 5, 'rgba(176,132,64,.4)');
  for (const x of [-32, -10]) { const g = c.createRadialGradient(x, -318, 0, x, -318, 22); g.addColorStop(0, `rgba(255,140,52,${0.7 * glare})`); g.addColorStop(1, 'rgba(255,110,40,0)'); c.fillStyle = g; c.fillRect(x - 24, -344, 48, 52); shape(c, curve([[x - 8, -322, 1], [x, -324], [x + 7, -316, 1], [x - 1, -313]]), { fill: `rgba(255,${lerp(90, 206, glare)},${lerp(50, 110, glare)},1)`, lw: 0, shade: 0 }); }
}
/** Newborn in a silk wrap, head to the right. Origin: middle of the bundle. */
export function newborn(c, o = {}) {
  shape(c, curve([[-52, 4], [-34, -17], [6, -22], [30, -14], [34, 10], [8, 23], [-32, 20]]), { fill: '#b8423a', lw: 2.4, edge: 10 }); for (const q of [[[-40, -8], [-10, 6], [24, 14]], [[-46, 6], [-18, 14], [6, 20]], [[-16, -19], [2, -4], [30, 4]]]) stroke(c, q, 1.2, 'rgba(60,14,14,.5)'); const h = [[12, -20], [22, 0], [14, 21]]; stroke(c, h, 6); stroke(c, h, 3.8, GOLD);
  shape(c, ell(40, -8, 21, 20), { fill: '#e0b37f', lw: 2.2, edge: 8 }); shape(c, curve([[27, -23, 1], [38, -32], [54, -24], [61, -8, 1], [52, -17], [40, -20]]), { fill: '#3d2a20', lw: 1.8, edge: 5 }); for (const x of [36, 49]) stroke(c, [[x - 5, -6], [x, -3.6], [x + 5, -6]], 1.8); stroke(c, [[39, 3], [43, 5], [47, 3]], 1.5, '#8a3f30'); c.fillStyle = 'rgba(206,96,66,.28)'; c.fill(ell(32, 1, 4.4, 3.2)); c.fill(ell(53, 1, 4.4, 3.2));
}
