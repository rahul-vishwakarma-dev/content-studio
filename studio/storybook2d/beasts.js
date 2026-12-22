// storybook2d / beasts — animals drawn in the same ink and paint as the puppets. Everything faces right; use at(..., -s, s) to face left.
import { INK, TAU, lerp, rng, curve, shape, stroke, dots, ell, at } from './ink.js';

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
