// storybook2d / beasts — animals drawn in the same ink and paint as the puppets. Everything faces right; use at(..., -s, s) to face left.
import { INK, TAU, lerp, rng, curve, shape, stroke, dots, ell, at, limb } from './ink.js';

/** Points spaced evenly along a smooth line, each with its direction: [x, y, angle]. */
function walk(pts, step) {
  const p = []; for (let i = 0; i < pts.length - 1; i++) { const a = pts[Math.max(0, i - 1)], b = pts[i], c = pts[i + 1], d = pts[Math.min(pts.length - 1, i + 2)]; for (let j = 0; j < 14; j++) { const t = j / 14, f = k => 0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t * t * t); p.push([f(0), f(1)]); } } p.push(pts.at(-1).slice(0, 2));
  const out = []; let left = 0; for (let i = 1; i < p.length; i++) { const dx = p[i][0] - p[i - 1][0], dy = p[i][1] - p[i - 1][1], l = Math.hypot(dx, dy); let s = left; while (s < l) { out.push([p[i - 1][0] + dx * s / l, p[i - 1][1] + dy * s / l, Math.atan2(dy, dx)]); s += step; } left = s - l; } return out;
}
const SKIN = { base: '#7d7a42', dark: '#4a4526', light: '#a9a25c', belly: '#d8c68c' };
/** One stretch of python along pts; w0 and w1 are the widths at its ends. belly = -1 or 1: side of the pale belly, 0 = hidden. */
export function pythonBody(c, pts, w0, w1 = w0, { belly = 1, col = SKIN } = {}) {
  const P = walk(pts, 4), n = P.length - 1, W = i => lerp(w0, w1, i / n), side = (k, u = 0.5) => P.map(([x, y, a], i) => [x - Math.sin(a) * W(i) * u * k, y + Math.cos(a) * W(i) * u * k]), path = new Path2D(), A = side(-1), B = side(1);
  A.forEach((q, i) => i ? path.lineTo(...q) : path.moveTo(...q)); path.arc(P[n][0], P[n][1], w1 / 2, P[n][2] - Math.PI / 2, P[n][2] + Math.PI / 2); B.reverse().forEach(q => path.lineTo(...q)); path.arc(P[0][0], P[0][1], w0 / 2, P[0][2] + Math.PI / 2, P[0][2] - Math.PI / 2); path.closePath();
  shape(c, path, { fill: col.base, lw: 0, shade: 0 }); c.save(); c.clip(path); c.lineJoin = c.lineCap = 'round';
  const line = (q, w, k) => { c.strokeStyle = k; c.lineWidth = w; c.beginPath(); q.forEach((z, i) => i ? c.lineTo(...z) : c.moveTo(...z)); c.stroke(); }, wm = Math.max(w0, w1), wa = (w0 + w1) / 2;
  if (belly) { line(side(belly, 0.5), wa * 0.44, col.belly); for (let i = 2; i < n; i += 3) { const [x, y, a] = P[i], w = W(i); c.strokeStyle = 'rgba(80,60,30,.4)'; c.lineWidth = 1.1; c.beginPath(); c.moveTo(x - Math.sin(a) * w * 0.5 * belly, y + Math.cos(a) * w * 0.5 * belly); c.lineTo(x - Math.sin(a) * w * 0.29 * belly, y + Math.cos(a) * w * 0.29 * belly); c.stroke(); } line(side(belly, 0.28), 1.5, 'rgba(50,36,18,.7)'); }
  const o = belly ? -0.12 * belly : 0, gap = Math.max(5, Math.round(wa * 0.2)); // saddle marks
  for (let i = Math.round(gap / 2); i < n; i += gap) { const [x, y, a] = P[i], w = W(i); at(c, x - Math.sin(a) * w * o, y + Math.cos(a) * w * o, a, k => { shape(k, curve([[-w * 0.3, 0, 1], [-w * 0.12, -w * 0.24], [w * 0.14, -w * 0.22], [w * 0.31, 0, 1], [w * 0.12, w * 0.2], [-w * 0.14, w * 0.22]]), { fill: col.dark, lw: 1.4, shade: 0 }); shape(k, ell(0, 0, w * 0.13, w * 0.09), { fill: col.light, lw: 0, shade: 0 }); }); }
  const r = rng(Math.round(pts[0][0] * 7 + pts[0][1])); c.fillStyle = 'rgba(40,34,16,.35)'; for (let i = 0; i < n; i += 2) for (let j = 0; j < 3; j++) { const [x, y, a] = P[i], w = W(i), u = (r() - 0.5) * 0.9; c.beginPath(); c.arc(x - Math.sin(a) * w * u, y + Math.cos(a) * w * u, 1.1, 0, TAU); c.fill(); }
  for (let i = 1; i <= 5; i++) { c.lineWidth = wm * 0.3 * i / 5 * 2; c.strokeStyle = 'rgba(30,22,10,.075)'; c.stroke(path); }
  line(side(belly ? -belly : -1, 0.33), wm * 0.07, 'rgba(236,226,160,.28)'); c.restore(); c.lineJoin = 'round'; c.strokeStyle = INK; c.lineWidth = 2.7; c.stroke(path);
}
/** Python head, neck joint at 0,0. open 0..1 mouth, tongue 0..1, lid 0..1, crown = strength of the golden crown mark. */
export function pythonHead(c, { open = 0, tongue = 0, blink = false, gaze = 0, gazeY = 0, crown = 0, wide = 0, sad = 0, col = SKIN } = {}) {
  if (tongue) { const l = 34 * tongue, y = 10 + 8 * open; stroke(c, [[74, y], [92 + l * 0.6, y + 3], [98 + l, y - 4]], 3.2, '#8e2f27'); stroke(c, [[92 + l * 0.6, y + 3], [98 + l, y + 10]], 2.6, '#8e2f27'); }
  // open at the neck end: no ink line there, so head and neck read as one animal
  at(c, 6, 12, 0.34 * open, k => { if (open > 0.05) shape(k, curve([[0, -6, 1], [40, -8], [76, -8, 1], [70, 6], [30, 12], [0, 10, 1]]), { fill: '#7a2f2c', lw: 1.6, shade: 0.4 }); const j = [[80, -4, 1], [76, 9], [48, 18], [14, 16], [-12, 9], [-32, 4]]; shape(k, curve([[-32, -8, 1], [22, 2], [56, 0], ...j]), { fill: col.belly, lw: 0, edge: 7 }); stroke(k, j, 2.7); });
  const o = [[-28, -17], [-10, -26], [8, -37], [32, -40], [58, -29], [84, -14], [93, -1], [86, 11, 1]]; shape(c, curve([...o, [58, 13], [28, 14], [2, 11], [-28, 8, 1]]), { fill: col.base, lw: 0, edge: 13 });
  shape(c, curve([[-28, -15, 1], [-8, -22], [8, -33], [30, -36], [52, -28], [34, -24], [10, -18], [-28, -8, 1]]), { fill: col.dark, lw: 0, shade: 0 }); shape(c, curve([[34, -4, 1], [14, 2], [-4, 5], [-28, 5, 1], [-28, -1, 1], [6, -8]]), { fill: col.dark, lw: 0, shade: 0 }); stroke(c, o, 2.7);
  stroke(c, [[-6, 12], [20, 12], [52, 10], [76, 11], [90, 5]], 2); for (let i = 0; i < 6; i++) stroke(c, [[36 + i * 8.5, 11], [38 + i * 8.5, 4]], 1, 'rgba(60,44,20,.6)'); dots(c, [[82, -7]], 2.2, INK);
  if (blink) stroke(c, [[33, -13], [43, -9], [53, -13]], 2.6);
  else { const r = 9.5 + wide; shape(c, ell(43, -14, r, r * 0.94), { fill: '#e8b84a', lw: 2.2, shade: 0.3, edge: 3 }); shape(c, ell(43 + gaze * 3, -14 + gazeY * 3, 2.9, 7.4), { fill: '#1d1517', lw: 0, shade: 0 }); dots(c, [[45.5 + gaze * 3, -18]], 1.7, '#fff3d8'); }
  stroke(c, sad ? [[29, -18], [40, -28 - 2 * sad], [54, -28 - 4 * sad]] : [[30, -24], [43, -27], [56, -20]], 3.6);
  if (crown) at(c, 14, -37, -0.06, k => { k.globalAlpha *= crown; for (const [f, w] of [['rgba(255,214,120,.35)', 9], [null, 0]]) { const p = curve([[-27, 2, 1], [-33, -28, 1], [-17, -14, 1], [-9, -40, 1], [3, -17, 1], [15, -36, 1], [21, -12, 1], [35, -24, 1], [30, 5, 1]]); if (f) { k.strokeStyle = f; k.lineWidth = w; k.stroke(p); } else shape(k, p, { fill: '#e2bd55', lw: 2.2, line: '#6d4a18', edge: 6 }); } dots(k, [[-33, -29], [-9, -41], [15, -37], [35, -25]], 3.2, '#fff0c0'); shape(k, ell(2, -7, 4, 5.5), { fill: '#b8392d', lw: 1.3, shade: 0.3, edge: 2 }); });
}
/** The whole python resting in a coiled heap, ground at y = 0, about 340 wide; head = {x, y, a} plus the pythonHead options. */
export function python(c, t = 0, { head = {}, rise = 0, col = SKIN } = {}) {
  const b = Math.sin(t * 1.5) * 1.8, hx = head.x ?? 92, hy = head.y ?? -196 - rise + b;
  pythonBody(c, [[-120, -14], [-190, -10], [-232, -22], [-258, -8]], 34, 7, { belly: 0, col });
  for (const [y, rx, ry, w] of [[-34, 146, 25, 66], [-84, 116, 21, 60], [-128, 84, 17, 54]]) { // each loop: far half first, then the near half
    pythonBody(c, [[rx, y], [rx * 0.72, y - ry * 1.5], [0, y - ry * 2.1], [-rx * 0.72, y - ry * 1.5], [-rx, y]], w * 0.82, w * 0.82, { belly: 0, col });
    pythonBody(c, [[-rx, y], [-rx * 0.74, y + ry * 0.8], [0, y + ry * 1.25 + b * 0.4], [rx * 0.74, y + ry * 0.8], [rx, y]], w, w, { belly: 1, col });
  }
  pythonBody(c, [[-46, -132], [-30, -176 - rise * 0.3], [6, -206 - rise * 0.7], [44, -208 - rise + b], [hx - 8, hy + 2]], 52, 42, { belly: 1, col });
  at(c, hx, hy, head.a || 0, k => pythonHead(k, { ...head, col }), head.s || 1.12);
}
const GIRGIT = { base: '#6f8a4a', dark: '#46592f', light: '#a9b765', belly: '#cfc58a' };
/** Chameleon head, neck joint at 0,0. The eye turret holds a human-looking eye. */
export function lizardHead(c, { open = 0, blink = false, gaze = 0, gazeY = 0, sad = 0, wide = 0, crown = 0, col = GIRGIT } = {}) {
  at(c, 6, 20, 0.3 * open, k => { if (open > 0.05) shape(k, curve([[0, -8, 1], [50, -10], [96, -12, 1], [84, 6], [30, 10]]), { fill: '#7a2f2c', lw: 1.6, shade: 0.4 }); const j = [[100, -10, 1], [94, 8], [62, 19], [28, 20], [4, 12]]; shape(k, curve([[4, -10, 1], [40, -2], [70, -4], ...j]), { fill: col.belly, lw: 0, edge: 7 }); stroke(k, j, 2.7); });
  const o = [[-20, -34], [-22, -66], [-2, -92, 1], [26, -76], [56, -52], [92, -26], [109, -6], [102, 12, 1]]; shape(c, curve([...o, [66, 17], [30, 18], [-18, 20, 1]]), { fill: col.base, lw: 0, edge: 15 }); stroke(c, o, 2.8);
  stroke(c, [[-14, -60], [10, -70], [50, -46], [88, -22]], 2, 'rgba(40,52,24,.55)'); for (let i = 0; i < 6; i++) dots(c, [[-8 + i * 15, -70 + i * 11.5 + (i ? 0 : -4)]], 2.6, col.light);
  const r = rng(6); c.fillStyle = 'rgba(40,52,24,.4)'; for (let i = 0; i < 34; i++) { const x = -10 + r() * 96, y = lerp(-54 + x * 0.42, 10, r()); c.beginPath(); c.arc(x, y, 1.4, 0, TAU); c.fill(); }
  stroke(c, [[0, 16], [30, 17], [70, 14], [103, 8]], 2.2); dots(c, [[94, -9]], 2.4, INK);
  shape(c, ell(34, -24, 26 + wide, 24 + wide), { fill: col.light, lw: 2.4, edge: 8 }); for (const q of [19.5, 15.5]) { c.strokeStyle = 'rgba(60,72,30,.45)'; c.lineWidth = 1.2; c.stroke(ell(34, -24, q + wide, q - 1 + wide)); }
  if (blink) stroke(c, [[20, -23], [34, -18], [48, -23]], 3); else { shape(c, curve([[19, -23, 1], [34, -36 - wide], [49, -23, 1], [34, -13]]), { fill: '#f3ead0', lw: 2, shade: 0 }); dots(c, [[34 + gaze * 5, -24 + gazeY * 4]], 7.4, '#6b3f22'); dots(c, [[34 + gaze * 5, -24 + gazeY * 4]], 4, '#1d1517'); dots(c, [[36.4 + gaze * 5, -27 + gazeY * 4]], 1.9, '#fff3d8'); stroke(c, [[17, -23], [34, -37 - wide], [51, -23]], 2.8); }
  stroke(c, sad ? [[14, -40], [30, -52 - 3 * sad], [48, -51 - 6 * sad]] : [[14, -46], [32, -54], [50, -44]], 4);
  if (crown) at(c, 0, -84, -0.32, k => { k.globalAlpha *= crown; shape(k, curve([[-27, 2, 1], [-33, -28, 1], [-17, -14, 1], [-9, -40, 1], [3, -17, 1], [15, -36, 1], [21, -12, 1], [35, -24, 1], [30, 5, 1]]), { fill: '#e2bd55', lw: 2.2, line: '#6d4a18', edge: 6 }); });
}
/** Giant chameleon, ground at y = 0, about 470 wide with its curled tail. rise lifts the chest, step moves the legs (radians). */
export function lizard(c, t = 0, { head = {}, rise = 0, step = 0, hang = 0, col = GIRGIT } = {}) {
  const b = Math.sin(t * 1.6) * 2.2, q = Math.sin(t * 1.1) * 5;
  const leg = (x, y, far, ph) => { const m = far ? '#5a713c' : col.base, a = Math.sin(step + ph) * (step ? 1 : 0), kx = x + (far ? 24 : -26), ky = y + 40, fx = x + (far ? 30 : 4) + a * 14, fy = lerp(-6, y + 84, hang) - Math.max(0, a) * 8; shape(c, limb([x, y], [kx, ky], 19, 12), { fill: m, lw: 2.6, edge: 8 }); shape(c, limb([kx, ky], [fx, fy], 12, 8), { fill: m, lw: 2.6, edge: 6 }); for (const d of [-13, 2, 17]) { shape(c, limb([fx, fy], [fx + d + 6, fy + 5], 6, 4), { fill: m, lw: 2, edge: 3 }); } };
  pythonBody(c, [[-120, -78 + b * 0.5], [-176, -72], [-226, -84 + q * 0.4], [-250, -126 + q], [-224, -164 + q], [-184, -154 + q], [-180, -120 + q], [-208, -112 + q]], 50, 9, { belly: 0, col });
  leg(-84, -76, true, 2); leg(70, -80 - rise, true, 0);
  const B = [[-138, -82], [-112, -128 + b], [-50, -164 + b], [16, -164 + b - rise * 0.6], [78, -146 + b - rise], [122, -124 + b - rise]], U = [[124, -72 + b - rise], [80, -52 - rise * 0.7], [0, -40], [-80, -46], [-130, -62]];
  for (let i = 0; i < 17; i++) { const u = i / 16 * (B.length - 1.001), k = Math.floor(u), f = u - k, x = lerp(B[k][0], B[k + 1][0], f), y = lerp(B[k][1], B[k + 1][1], f), h = 10 + 9 * Math.sin(i / 16 * Math.PI); shape(c, curve([[x - 8, y + 6, 1], [x - 5, y - h, 1], [x + 9, y + 6, 1]]), { fill: col.light, lw: 1.7, shade: 0 }); }
  shape(c, curve([...B, ...U]), { fill: col.base, lw: 2.8, edge: 20 }); c.save(); c.clip(curve([...B, ...U])); shape(c, curve([[130, -78 - rise], [60, -74 - rise * 0.6], [-20, -62], [-140, -66], [-140, -20], [130, -20]]), { fill: col.belly, lw: 0, edge: 6 });
  for (let i = 0; i < 6; i++) { const x = -96 + i * 38, y = -104 - rise * Math.max(0, i - 2) / 4; shape(c, curve([[x - 12, y - 56], [x + 4, y - 40], [x - 6, y + 6], [x - 14, y + 26], [x - 24, y], [x - 18, y - 34]]), { fill: 'rgba(66,86,42,.62)', lw: 0, shade: 0 }); } const r = rng(3); for (let i = 0; i < 70; i++) dots(c, [[-130 + r() * 250, -150 + r() * 80 - rise * 0.5]], 1 + 1.6 * r(), r() > 0.4 ? 'rgba(200,208,130,.55)' : 'rgba(44,58,26,.5)'); c.restore(); stroke(c, [[-128, -66], [-60, -58 + b * 0.4], [40, -62], [112, -76 - rise]], 1.4, 'rgba(50,44,20,.45)');
  leg(-104, -78, false, 0); leg(88, -86 - rise, false, 2);
  const hx = 116, hy = -104 + b - rise; at(c, hx, hy, head.a || 0, k => lizardHead(k, { ...head, col }), head.s || 1.1);
  stroke(c, [[hx - 10, hy + 26], [hx - 20, hy + 2], [hx - 12, hy - 30]], 1.6, 'rgba(46,58,26,.5)');
}
/** White humped cow, ground at y = 0, about 300 wide. walk = phase in radians (0 = standing); garland, bell and painted horns. */
export function cow(c, t = 0, { walk = 0, headA = 0, blink = false, worry = 0, garland = true, rope = true, plain = false, coat = '#ece2cb' } = {}) {
  const far = '#cdbf9f', b = Math.sin(t * 1.7) * 1, tl = Math.sin(t * 1.3) * 7, leg = (x, y, col, ph) => { const a = walk ? Math.sin(walk + ph) : 0, f = [x + a * 15, -8 - Math.max(0, Math.cos(walk + ph)) * (walk ? 8 : 0)], k = [x + 3 + a * 9, -48]; shape(c, limb([x, y], k, 17, 9), { fill: col, lw: 2.5, edge: 7 }); shape(c, limb(k, f, 8.4, 7), { fill: col, lw: 2.5, edge: 5 }); shape(c, curve([[f[0] - 9, f[1] - 4, 1], [f[0] + 8, f[1] - 4, 1], [f[0] + 13, f[1] + 8, 1], [f[0] - 10, f[1] + 8, 1]]), { fill: '#5a4636', lw: 2, edge: 3 }); };
  stroke(c, [[-122, -150], [-140, -120], [-137 + tl, -66]], 7.4); stroke(c, [[-122, -150], [-140, -120], [-137 + tl, -66]], 4.4, coat); shape(c, curve([[-141 + tl, -70, 1], [-148 + tl * 1.4, -48], [-137 + tl * 1.6, -30, 1], [-128 + tl * 1.3, -48], [-133 + tl, -70, 1]]), { fill: '#4a3a2e', lw: 1.9, edge: 4 });
  leg(-84, -92, far, 2.6); leg(66, -90, far, 0.4);
  shape(c, curve([[-122, -148], [-96, -162 + b], [-30, -156 + b], [22, -160], [40, -190], [66, -186], [84, -160], [112, -152], [118, -112], [96, -84], [40, -72], [-30, -68 + b], [-84, -76], [-120, -104]]), { fill: coat, lw: 2.8, edge: 22 }); stroke(c, [[-82, -150], [-96, -120], [-88, -92]], 1.3, 'rgba(90,66,40,.35)'); stroke(c, [[58, -150], [72, -120], [62, -90]], 1.3, 'rgba(90,66,40,.35)');
  if (!plain) { shape(c, curve([[-66, -164, 1], [18, -164, 1], [24, -112], [18, -92, 1], [-66, -90, 1], [-72, -118]]), { fill: '#a8442f', lw: 2.4, edge: 10 }); const h = [[-67, -96], [-24, -94], [18, -98]]; stroke(c, h, 7); stroke(c, h, 4.6, '#d9b13f'); for (const [x, y] of [[-48, -132], [-22, -130], [4, -134]]) { shape(c, ell(x, y, 7), { fill: '#e0b85a', lw: 1.4, shade: 0 }); dots(c, [[x, y]], 2.4, '#8e2f27'); } }
  leg(-102, -96, coat, 0); leg(84, -92, coat, 3.1);
  c.save(); c.translate(104, -142); c.rotate(headA);
  shape(c, curve([[-22, -10, 1], [16, -46], [44, -52, 1], [52, -20], [38, 6], [26, 44], [4, 58], [-16, 34, 1]]), { fill: coat, lw: 0, edge: 12 }); stroke(c, [[-20, -12], [14, -45], [40, -54]], 2.6); stroke(c, [[42, 2], [34, 26], [22, 48], [2, 58], [-14, 36]], 2.6); for (const q of [[[24, 4], [22, 26], [10, 46]], [[12, 6], [10, 24], [0, 38]]]) stroke(c, q, 1.1, 'rgba(90,66,40,.4)');
  shape(c, curve([[28, -64], [14, -76], [-6, -72], [-14, -60, 1], [4, -54], [24, -54]]), { fill: far, lw: 2.2, edge: 6 });
  for (const [d, col] of [[9, '#b5572f'], [0, '#c4632a']]) { shape(c, curve([[34 + d, -76, 1], [24 + d, -100], [36 + d, -128, 1], [40 + d, -102], [48 + d, -80, 1]]), { fill: col, lw: 2.3, edge: 5 }); shape(c, ell(36 + d, -127, 3.6), { fill: '#d9b13f', lw: 1.3, shade: 0 }); }
  shape(c, curve([[26, -74], [48, -82], [66, -70], [84, -44], [98, -22], [96, -6], [80, -2], [58, -12], [38, -24], [26, -46]]), { fill: coat, lw: 2.6, edge: 12 }); shape(c, curve([[80, -40], [96, -28], [101, -12], [92, -2], [78, -4], [72, -20]]), { fill: '#c9a48a', lw: 2, edge: 6 }); dots(c, [[94, -20]], 2.6, '#4a3026'); stroke(c, [[72, -9], [84, -8], [94, -9]], 1.8, '#5a3a2c');
  if (blink) stroke(c, [[50, -52], [58, -48], [66, -50]], 2.6); else { shape(c, ell(58, -52, 8.4, 7.4), { fill: '#33231b', lw: 1.8, shade: 0 }); dots(c, [[60.6, -54.6]], 2.3, '#fff3d8'); } stroke(c, worry ? [[46, -60], [57, -66], [68, -65]] : [[47, -58], [58, -62], [68, -56]], 2.4); shape(c, ell(52, -70, 4, 5), { fill: '#b8392d', lw: 1, shade: 0 });
  if (rope) { const n = [[-14, 16], [12, 14], [40, -6]]; stroke(c, n, 7); stroke(c, n, 4.4, '#b98a4a'); shape(c, curve([[8, 14, 1], [22, 13, 1], [27, 36, 1], [4, 37, 1]]), { fill: '#d9b13f', lw: 2.1, edge: 5 }); dots(c, [[15, 40]], 3.2, '#7a4b1c'); }
  if (garland) { const n = [[-20, -6], [-2, 40], [22, 44], [46, 2]]; for (let i = 0; i < 13; i++) { const u = i / 12 * 3, k = Math.min(2, Math.floor(u)), f = u - k; shape(c, ell(lerp(n[k][0], n[k + 1][0], f), lerp(n[k][1], n[k + 1][1], f) + 5 * Math.sin(f * Math.PI), 5.4), { fill: i % 2 ? '#e0962f' : '#c4632a', lw: 1.2, shade: 0 }); } }
  c.restore();
}
