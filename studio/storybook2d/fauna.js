// storybook2d / fauna — winged birds, cobras, a horse, a chariot and an egg. Everything faces right with its feet at 0,0.
import { INK, TAU, lerp, rad, curve, poly, shape, stroke, dots, along, ell, limb, at } from './ink.js';
import { figure, LOOKS } from './cast.js';
const GOLD = '#d9b13f';

/** One wing: a fan of feathers from the shoulder at 0,0. a0..a1 are the angles of the first and last feather. */
export function wing(c, len, a0, a1, { cols = ['#8a6a48', '#a8845a', '#c9a470'], n = 10, tip = null, gone = 0 } = {}) {
  for (const [row, k, w] of [[0, 1, 15], [1, 0.66, 14], [2, 0.38, 12]]) for (let i = 0; i < n; i++) {
    const u = i / (n - 1), a = lerp(a0, a1, u), W2 = w * 0.4 + len * 0.055 * (0.5 + 0.5 * k), L = len * k * (0.72 + 0.28 * Math.sin(Math.PI * (0.25 + 0.6 * u))) * (1 - 0.75 * gone * (0.6 + 0.4 * Math.sin(i * 4 + row)));
    at(c, Math.cos(a) * 6, Math.sin(a) * 6, a, q => { shape(q, curve([[0, -w * 0.45, 1], [L * 0.6, -W2], [L * 0.94, -W2 * 0.55], [L, W2 * 0.2], [L * 0.9, W2 * 0.7], [L * 0.6, W2], [0, w * 0.45, 1]]), { fill: gone > 0.5 ? '#4a4340' : cols[row], lw: 1.9, edge: 5 }); stroke(q, [[4, 0], [L * 0.86, 0]], 1, 'rgba(50,28,16,.5)'); if (tip && row === 0) stroke(q, [[L * 0.8, -W2 * 0.8], [L, 0], [L * 0.8, W2 * 0.8]], 3.4, tip); });
  }
}
/** Great vulture. fly: legs tucked, body level. flap -1..1. */
export function bird(c, t, { flap = 0, fly = true, cols, body = '#7d6248', neck = '#c99a70', tip = null, gone = 0, blink = false, open = 0, headA = 0, spread = 1, sad = 0 } = {}) {
  const lift = fly ? 0 : -78, w = (x, y, s, far) => at(c, x, y, 0, q => { const up = -1.25 - 0.55 * flap; if (spread > 0.5) wing(q, 210 * s, far ? up + 0.15 : up - 0.5, far ? up + 1.1 : up - 1.75, { cols, tip, gone }); else wing(q, 130 * s, 2.5, 3.05, { cols, n: 6, tip, gone }); });
  c.save(); c.translate(0, lift); c.rotate(fly ? -0.12 : -0.5);
  w(20, -14, 0.88, true);
  for (let i = -2; i <= 2; i++) at(c, -74, 4, Math.PI + i * 0.17, q => shape(q, curve([[0, -8, 1], [44, -12], [74, 0, 1], [44, 12], [0, 8, 1]]), { fill: gone > 0.5 ? '#4a4340' : (cols || ['#8a6a48'])[0], lw: 2, edge: 5 }));
  shape(c, curve([[-86, 4], [-50, -30], [10, -36], [58, -22], [74, 2], [48, 28], [-10, 34], [-62, 22]]), { fill: body, lw: 2.7, edge: 14 }); for (let i = 0; i < 16; i++) { const x = -50 + (i % 6) * 18 + (i > 7 ? 8 : 0), y = -14 + Math.floor(i / 6) * 13; stroke(c, [[x - 5, y - 3], [x, y + 3], [x + 5, y - 3]], 1.2, 'rgba(40,24,16,.5)'); }
  for (let i = 0; i < 7; i++) shape(c, curve([[52 + i * 4, -26 + i * 7, 1], [66 + i * 3, -34 + i * 8, 1], [64 + i * 2, -18 + i * 7, 1]]), { fill: '#e6d8bc', lw: 1.5, edge: 3 });
  const n = [[60, -8], [88, -30], [104, -54]]; stroke(c, n, 25); stroke(c, n, 20, neck);
  at(c, 108, -64, headA + 0.12, q => { shape(q, curve([[-20, 8], [-22, -12], [-4, -24], [18, -18], [26, -4], [18, 12], [-4, 16]]), { fill: neck, lw: 2.5, edge: 8 }); if (open) shape(q, curve([[20, 6, 1], [44, 12 + 6 * open], [22, 14, 1]]), { fill: '#a8803a', lw: 1.8, edge: 3 }); shape(q, curve([[18, -14, 1], [42, -12], [58, 2], [54, 18, 1], [42, 6], [20, 8, 1]]), { fill: '#d9a83c', lw: 2.3, edge: 6 }); if (blink) stroke(q, [[0, -6], [7, -3], [14, -6]], 2.2); else { shape(q, ell(8, -7, 6.4, 5.4), { fill: '#f1e6cc', lw: 1.6, shade: 0 }); dots(q, [[10, -7 + sad]], 2.9, '#1d1517'); } stroke(q, [[-2, -13 - sad], [8, -15 + sad], [18, -11 + sad * 2]], 2.6); });
  w(-4, -18, 1, false); c.restore();
  if (!fly) for (const x of [-6, 22]) { stroke(c, [[x, -52], [x + 4, -26], [x, -4]], 9); stroke(c, [[x, -52], [x + 4, -26], [x, -4]], 5.6, '#c9973c'); for (const d of [-10, 4, 16]) stroke(c, [[x, -4], [x + d, 0]], 4, INK); }
}
/** Cobra rising out of its coil. */
export function naga(c, t, { h = 150, col = '#5f7f5a', belly = '#d9c48c', sway = 0, tongue = 0, fork = 0, crown = true, headA = 0, blink = false, mouth = 0, coil = true, wide = 1 } = {}) {
  const S = Math.sin(t * 1.6) * 6 + sway, body = [[-6, -10], [-30, -h * 0.34], [-6 + S * 0.5, -h * 0.64], [10 + S, -h]];
  if (coil) for (const [y, rx] of [[-6, 74], [-24, 56], [-40, 38]]) { shape(c, ell(-4, y, rx, 17), { fill: col, lw: 2.5, edge: 9 }); for (let i = -3; i <= 3; i++) stroke(c, [[-4 + i * rx * 0.24 - 4, y - 2], [-4 + i * rx * 0.24, y + 8], [-4 + i * rx * 0.24 + 5, y - 1]], 1.3, 'rgba(24,40,28,.55)'); }
  stroke(c, body, 35); stroke(c, body, 30, col); stroke(c, body.map(([x, y]) => [x + 8, y]), 11, belly); for (let i = 1; i < 9; i++) { const [x, y] = along(body, 10)[i]; stroke(c, [[x + 3, y], [x + 13, y + 1]], 1.2, 'rgba(110,80,40,.7)'); }
  at(c, 10 + S, -h, headA, q => { shape(q, curve([[-10, 34, 1], [-44 * wide, 6], [-46 * wide, -30], [-24, -58], [4, -64], [26, -50], [32 * wide, -20], [22, 12], [14, 34, 1]]), { fill: col, lw: 2.7, edge: 13 }); shape(q, curve([[2, 30, 1], [-10, 0], [-6, -30], [8, -34], [20, -18], [14, 14], [12, 32, 1]]), { fill: belly, lw: 1.6, edge: 6 }); for (const y of [-14, -2, 10, 22]) stroke(q, [[-6, y], [14, y + 1]], 1.2, 'rgba(110,80,40,.7)'); for (const [x, y] of [[-24, -26], [-30, -8]]) shape(q, ell(x, y, 5.5, 7.5), { fill: '#e6c66a', lw: 1.4, shade: 0 });
    if (tongue) { const L = 34 * tongue, e = [62 + L * 0.5, -46], k = lerp(0, 9, fork); stroke(q, [[54, -46], e], 5, INK); stroke(q, [[54, -46], e], 2.8, '#c4392f'); for (const d of fork ? [-1, 1] : [0]) { stroke(q, [e, [62 + L, -46 + d * k]], 4.6, INK); stroke(q, [e, [62 + L, -46 + d * k]], 2.6, '#c4392f'); } }
    if (mouth) shape(q, curve([[24, -44, 1], [52, -40 + 8 * mouth], [28, -32, 1]]), { fill: '#7a2f2a', lw: 1.8, edge: 3 }); shape(q, curve([[-12, -50, 1], [-2, -72], [26, -76], [54, -62], [60, -50], [48, -42], [16, -38]]), { fill: col, lw: 2.6, edge: 9 }); if (blink) stroke(q, [[22, -60], [29, -57], [36, -60]], 2.2); else { shape(q, ell(29, -60, 6.4, 5.6), { fill: '#f0d98c', lw: 1.7, shade: 0 }); stroke(q, [[30, -64], [30, -56]], 2.8, '#1d1517'); } stroke(q, [[18, -67], [30, -70], [39, -65]], 2.4); dots(q, [[53, -54]], 1.6, INK);
    if (crown) { shape(q, curve([[-6, -70, 1], [-12, -88, 1], [0, -81, 1], [8, -98, 1], [16, -82, 1], [29, -90, 1], [26, -73, 1]]), { fill: GOLD, lw: 2.1, edge: 5 }); dots(q, [[9, -80]], 2.4, '#b8392d'); } });
}
/** Harnessed horse. run = gallop phase in turns, 0 still. */
export function horse(c, run = 0, { coat = '#ece2cb', mane = '#8a5a34', harness = '#a8442f' } = {}) {
  const g = run ? 1 : 0, a = run * TAU, leg = (x, ph, far) => { const s = Math.sin(a + ph) * g, k = [x + 26 * s, -52 - 8 * Math.max(0, s)], f = [x + 40 * s - 16 * g * Math.max(0, Math.cos(a + ph)), -6 - 24 * g * Math.max(0, Math.cos(a + ph))], col = far ? '#cfc4a8' : coat; shape(c, limb([x, -92], k, 15, 9), { fill: col, lw: 2.4 }); shape(c, limb(k, f, 9, 6.4), { fill: col, lw: 2.4 }); shape(c, curve([[f[0] - 9, f[1] + 6, 1], [f[0] - 7, f[1] - 5], [f[0] + 7, f[1] - 5], [f[0] + 13, f[1] + 6, 1]]), { fill: '#5b3a22', lw: 2, edge: 3 }); };
  c.save(); c.translate(0, -5 * g * Math.abs(Math.sin(a))); leg(-58, 0.6, true); leg(50, 2.6, true);
  const w = 8 * Math.sin(a); shape(c, curve([[-84, -128, 1], [-112 - 14 * g, -122 - 10 * g], [-136 - 22 * g, -82 + w], [-120 - 20 * g, -50 + w, 1], [-104, -84], [-78, -108, 1]]), { fill: mane, lw: 2.4, edge: 7 });
  shape(c, curve([[-88, -126], [-50, -146], [10, -138], [52, -152], [80, -196, 1], [112, -178, 1], [92, -128], [78, -92], [30, -78], [-30, -82], [-78, -76], [-96, -100]]), { fill: coat, lw: 2.8, edge: 16 }); leg(-70, 0, false); leg(62, 2, false);
  at(c, 98, -190, 0.5 + 0.06 * w * 0.2, q => { shape(q, curve([[-22, 6, 1], [-18, -20], [0, -30], [30, -20], [62, -6], [68, 8], [56, 18], [24, 14], [0, 20]]), { fill: coat, lw: 2.6, edge: 10 }); shape(q, curve([[-10, -26, 1], [-10, -50, 1], [4, -30, 1]]), { fill: coat, lw: 2.2, edge: 4 }); shape(q, ell(18, -10, 4.6, 4), { fill: '#1d1517', lw: 1.2, shade: 0 }); dots(q, [[60, 2]], 2.2, '#5b3a22'); stroke(q, [[46, 12], [58, 10]], 1.7); for (const b of [[[34, -20], [30, 14]], [[-6, -26], [4, 18]], [[2, -20], [34, -4]]]) { stroke(q, b, 5.4); stroke(q, b, 3, harness); } shape(q, curve([[-2, -30, 1], [-8, -58], [6, -70, 1], [14, -52], [8, -28, 1]]), { fill: '#b8392d', lw: 1.9, edge: 4 }); });
  for (let i = 0; i < 6; i++) { const x = 84 - i * 9, y = -204 + i * 13; shape(c, curve([[x, y - 6, 1], [x - 22 - 8 * g, y + 2 + w * 0.4], [x - 26 - 10 * g, y + 22 + w * 0.5, 1], [x - 4, y + 12, 1]]), { fill: mane, lw: 1.9, edge: 4 }); }
  for (const b of [[[46, -150], [60, -112], [50, -84]], [[-6, -140], [-2, -110], [-6, -80]], [[54, -124], [-6, -116], [-92, -112]]]) { stroke(c, b, 8); stroke(c, b, 5, harness); } dots(c, [[56, -124], [-4, -112]], 4, GOLD); shape(c, curve([[-42, -146, 1], [6, -141, 1], [10, -108, 1], [-38, -108, 1]]), { fill: '#2f6b66', lw: 2.2, edge: 7 }); stroke(c, [[-38, -114], [8, -114]], 3, GOLD); c.restore();
}
/** Chariot car. back = everything behind the riders, else the side panel and wheel in front. Floor is at y = -62. */
export function chariot(c, spin = 0, back = false, { col = '#8e2f27', wheel = [0, 0, 0], flag = 0 } = {}) {
  if (back) { stroke(c, [[-84, -60], [-92, -330]], 9); stroke(c, [[-84, -60], [-92, -330]], 5.6, GOLD); shape(c, curve([[-92, -328, 1], [-130, -322 + flag], [-168, -312 + flag * 1.6, 1], [-132, -300 + flag], [-92, -290, 1]]), { fill: '#d98a2c', lw: 2.4, edge: 7 }); stroke(c, [[70, -56], [150, -78], [250, -108]], 10); stroke(c, [[70, -56], [150, -78], [250, -108]], 6.4, '#8a5a34'); return; }
  shape(c, curve([[-98, -58, 1], [-104, -112], [-74, -118, 1], [-20, -104], [40, -126], [72, -164, 1], [96, -150, 1], [84, -58, 1]]), { fill: col, lw: 2.9, edge: 16 }); const e = [[-104, -114], [-74, -119], [-20, -105], [40, -127], [74, -166], [96, -152]]; stroke(c, e, 9); stroke(c, e, 5.8, GOLD); shape(c, poly([[-104, -62], [92, -62], [88, -46], [-100, -46]]), { fill: GOLD, lw: 2.4, edge: 5 }); for (const x of [-66, -22, 26, 62]) { shape(c, ell(x, -82, 11), { fill: '#e6c66a', lw: 1.8, edge: 4 }); dots(c, [[x, -82]], 4, '#2f6b66'); }
  if (wheel) at(c, -8 + wheel[0], -42 + wheel[1], spin + (wheel[2] || 0), q => { c.lineCap = 'round'; for (const [r, l, k] of [[41, 14, INK], [41, 9, '#a87442']]) { q.strokeStyle = k; q.lineWidth = l; q.stroke(ell(0, 0, r)); } for (let i = 0; i < 8; i++) { const a = i / 8 * TAU, p = [[0, 0], [Math.cos(a) * 38, Math.sin(a) * 38]]; stroke(q, p, 7); stroke(q, p, 4, GOLD); } shape(q, ell(0, 0, 11), { fill: '#b8392d', lw: 2.2, edge: 4 }); });
}
/** Egg on a nest. crack 0..1, lit 0..1. */
export function egg(c, { crack = 0, lit = 0, nest = true, shadow = 0 } = {}) {
  if (nest) { shape(c, curve([[-70, -8, 1], [-60, -30], [60, -30], [70, -8, 1], [40, 6], [-40, 6]]), { fill: '#a87a3a', lw: 2.5, edge: 9 }); for (let i = 0; i < 13; i++) stroke(c, [[-62 + i * 10, -26], [-54 + i * 9, -4]], 2, i % 2 ? '#d9b36a' : '#7a5428'); }
  shape(c, curve([[0, -146], [36, -104], [46, -62], [30, -24], [0, -14], [-30, -24], [-46, -62], [-36, -104]]), { fill: lit ? '#f2d9a8' : '#e2d2ae', lw: 2.8, edge: 15 }); for (const [x, y, q] of [[-18, -70, 5], [14, -96, 4], [22, -54, 6], [-8, -44, 4], [-22, -98, 3]]) dots(c, [[x, y]], q, 'rgba(150,100,60,.35)');
  if (shadow) { c.globalAlpha = 0.3 * shadow; shape(c, curve([[-22, -44, 1], [-28, -84], [0, -112], [26, -84], [20, -44, 1]]), { fill: '#5b2f22', lw: 0, shade: 0 }); c.globalAlpha = 1; }
  if (crack) { const p = [[-40, -86], [-22, -98], [-10, -80], [6, -100], [20, -82], [40, -94]].slice(0, 1 + Math.ceil(5 * crack)); stroke(c, p, 9, 'rgba(255,120,60,.75)', 0); stroke(c, p, 4, '#fff0c0', 0); }
}
/** Lower half of a broken shell. */
export function shellHalf(c) { shape(c, curve([[-46, -62, 1], [-30, -78, 1], [-16, -60, 1], [2, -80, 1], [18, -60, 1], [34, -76, 1], [46, -62, 1], [30, -24], [0, -12], [-30, -24]]), { fill: '#e2d2ae', lw: 2.7, edge: 13 }); }
/** Golden pot of amrita. */
export function kalash(c, s = 1) { at(c, 0, 0, 0, k => { shape(k, curve([[-16, 0, 1], [-34, -22], [-34, -46], [-15, -64, 1], [15, -64, 1], [34, -46], [34, -22], [16, 0, 1]]), { fill: GOLD, lw: 2.6, edge: 10 }); shape(k, curve([[-20, -64, 1], [-23, -76, 1], [23, -76, 1], [20, -64, 1]]), { fill: '#e6c66a', lw: 2.2, edge: 4 }); stroke(k, [[-34, -34], [0, -28], [34, -34]], 4, '#b8392d'); for (const a of [-0.7, 0, 0.7]) at(k, 0, -74, a, q => shape(q, curve([[0, 0, 1], [-9, -16], [0, -36, 1], [9, -16]]), { fill: '#5d8048', lw: 1.7, edge: 4 })); }, s); }
/** Garuda in man's shape, with gold wings behind him. */
export function garuda(c, t, pose = {}, { flap = Math.sin(t * 2.4) * 0.35, len = 250 } = {}) { const o = { cols: ['#b8642f', '#d98a3a', '#e8b655'], n: 11 }; for (const d of [-1, 1]) at(c, d * 26, -300, 0, q => wing(q, len, -1.35 - 0.3 * flap, 0.35 - 0.3 * flap, o), d, 1); figure(c, LOOKS.garuda, pose); }
/** Scorpion. lit 0..1 = blue glow of the poison in the sting. */
export function scorpion(c, t, lit = 0) {
  const s = Math.sin(t * 1.8) * 4, col = '#5b4030', tail = [[-40, -20], [-76, -34], [-88, -74], [-60, -104 + s], [-26, -100 + s]]; for (const x of [-26, -8, 10, 28]) for (const d of [0, 7]) stroke(c, [[x + d, -18], [x + d - 14, -30], [x + d - 22, 0]], 4.6);
  for (const [i, [x, y]] of along(tail, 8).entries()) shape(c, ell(x, y, 13 - i * 0.7, 11 - i * 0.6), { fill: col, lw: 2.2, edge: 5 }); shape(c, curve([[-30, -112 + s, 1], [-6, -106 + s], [6, -84 + s, 1], [-14, -92 + s], [-30, -90 + s, 1]]), { fill: lit ? '#4f7fd0' : '#7a5230', lw: 2.2, edge: 4 });
  shape(c, curve([[-48, -18], [-24, -36], [16, -38], [50, -28], [56, -14], [28, -4], [-28, -4]]), { fill: col, lw: 2.6, edge: 9 }); for (const x of [-24, -6, 12, 28]) stroke(c, [[x, -34], [x + 5, -20], [x, -6]], 1.6, 'rgba(20,12,8,.6)');
  for (const d of [0, 16]) { stroke(c, [[44, -20 - d * 0.4], [70, -34 - d], [84, -26 - d]], 9); stroke(c, [[44, -20 - d * 0.4], [70, -34 - d], [84, -26 - d]], 5.6, col); shape(c, curve([[80, -36 - d, 1], [104, -46 - d], [126, -34 - d, 1], [106, -32 - d], [122, -22 - d, 1], [98, -14 - d], [82, -20 - d]]), { fill: '#6d4d38', lw: 2.2, edge: 5 }); } dots(c, [[44, -28], [36, -31]], 2.4, '#e6c66a');
}
