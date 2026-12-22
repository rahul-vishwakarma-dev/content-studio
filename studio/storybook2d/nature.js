// storybook2d / nature — sky, hills, Peepal tree, ferns, grass, petals.
import { W, H, TAU, INK, canvas, lerp, rng, noise, curve, ell, shape, stroke, ribbon, cubicAt, at, rad, dots, clamp } from './ink.js';

export function sky(c, stops, x = -200, w = W + 400, h = 700) { const g = c.createLinearGradient(0, 0, 0, h); stops.forEach(([p, k]) => g.addColorStop(p, k)); c.fillStyle = g; c.fillRect(x, -100, w, h + 300); }
export function stars(c, t, seed, n, y1, x0 = -100, x1 = W + 100) {
  const r = rng(seed); for (let i = 0; i < n; i++) { const x = lerp(x0, x1, r()), y = r() * y1, s = 0.7 + r() * 1.3, a = 0.35 + 0.4 * noise(t * 0.8, i); c.fillStyle = `rgba(232,220,186,${a})`; c.beginPath(); c.arc(x, y, s, 0, TAU); c.fill(); }
}
export function star8(c, x, y, r, col = '#c99a4a') { const p = []; for (let i = 0; i < 16; i++) { const q = i % 2 ? r * 0.55 : r, a = i / 16 * TAU; p.push([x + Math.cos(a) * q, y + Math.sin(a) * q, 1]); } shape(c, curve(p), { fill: col, lw: 1, shade: 0.4, edge: 3 }); }
/** Scalloped theatre cloud hanging on two threads. */
export function cloud(c, x, y, s, t = 0) {
  at(c, x + Math.sin(t * 0.5 + x) * 1.5, y, 0, k => {
    k.strokeStyle = 'rgba(20,20,26,.5)'; k.lineWidth = 0.9; k.beginPath(); k.moveTo(-34, -30); k.lineTo(-34, -400); k.moveTo(40, -28); k.lineTo(40, -400); k.stroke();
    for (const q of [-66, -22, 22, 66]) shape(k, curve([[q - 24, 28, 1], [q, 50], [q + 24, 28, 1]]), { fill: '#a96f45', lw: 1.6, shade: 0.5 });
    shape(k, curve([[-96, 30, 1], [-104, 8], [-86, -10], [-70, -10, 1], [-58, -36], [-28, -46], [2, -30, 1], [22, -50], [54, -42], [66, -14, 1], [92, -12], [104, 10], [96, 30, 1], [72, 42], [44, 30, 1], [22, 43], [0, 30, 1], [-22, 43], [-44, 30, 1], [-72, 42]]), { fill: '#5a6470', lw: 2, shade: 0.8 });
    for (const [a, b, r] of [[-50, 14, 22], [-4, 14, 24], [44, 14, 22], [-28, -14, 16], [36, -16, 16]]) { k.strokeStyle = 'rgba(176,186,192,.4)'; k.lineWidth = 3; k.beginPath(); k.arc(a, b, r, Math.PI, TAU); k.stroke(); }
    dots(k, Array.from({ length: 19 }, (_, i) => [-90 + i * 10, 24]), 1.2, 'rgba(232,226,206,.7)');
  }, s);
}
export function hills(c, y, col0, col1, seed, amp = 14, line = 'rgba(28,24,26,.55)', x0 = -400, x1 = 1000, bottom = 700) {
  const p = [[x0, bottom, 1]]; for (let x = x0; x <= x1; x += 60) p.push([x, y - amp * noise(x / 150 + 40, seed) - amp * 0.4 * noise(x / 60 + 40, seed + 3)]); p.push([x1, bottom, 1]);
  const g = c.createLinearGradient(0, y - amp, 0, y + 95); g.addColorStop(0, col0); g.addColorStop(1, col1); shape(c, curve(p), { fill: g, shade: 0, line, lw: 1.8 });
}
// ---- Peepal leaf ----------------------------------------------------------------------------------------------
// Four hand-drawn variants so neighbours never look stamped: [half width, tip bend, lobe asymmetry, length]
const SHAPES = [[48, 0, 0, 60], [44, 5, 4, 63], [51, -4, -5, 56], [36, 3, 5, 61]];
const leafPath = ([w, bend, as, len]) => curve([[as * 0.4, -35, 1], [w * 0.3, -47 + as], [w * 0.77, -42 + as], [w, -19], [w * 0.92 + bend * 0.2, 7], [w * 0.56 + bend * 0.5, len * 0.42], [9 + bend * 0.8, len * 0.68], [bend * 1.5, len, 1], [-8 + bend * 0.7, len * 0.66], [-w * 0.57 + bend * 0.4, len * 0.4], [-w * 0.9, 5], [-w * 0.98, -21], [-w * 0.75, -43 - as], [-w * 0.3, -46 - as]]);
/** Sprites are ordered tone by tone, SHAPES.length per tone. */
export function leafSprites(tones, rim = 'rgba(196,196,96,.6)', ink = '#1c2115') {
  return tones.flatMap(([a, b], ti) => SHAPES.map((sh, si) => {
    const s = canvas(260, 330), c = s.getContext('2d'), heart = leafPath(sh), [w, bend, , len] = sh, r = rng(ti * 9 + si + 1); c.translate(130, 130); c.scale(2.2, 2.2);
    c.save(); c.translate(1.2, 2.4); c.strokeStyle = rim; c.lineWidth = 2.6; c.filter = 'blur(3px)'; c.stroke(heart); c.restore();
    const g = c.createLinearGradient(-35, -45, 30, 50); g.addColorStop(0, a); g.addColorStop(1, b); shape(c, heart, { fill: g, lw: 1.9, line: ink, shade: 0.6, shadeCol: '14,22,10', edge: 11 });
    c.save(); c.clip(heart); for (let i = 0; i < 7; i++) { c.fillStyle = i % 2 ? 'rgba(20,34,16,.16)' : 'rgba(206,210,130,.1)'; c.beginPath(); c.ellipse((r() - 0.5) * 80, (r() - 0.4) * 90, 8 + r() * 20, 5 + r() * 12, r() * 3, 0, TAU); c.fill(); }
    if (si === 3) { c.fillStyle = 'rgba(12,20,10,.28)'; c.fillRect(-60, -60, 60, 160); } c.restore(); // folded, half in shade
    c.strokeStyle = 'rgba(20,28,14,.6)'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(0, -34); c.quadraticCurveTo(-bend * 0.3, 20, bend * 1.6, len - 7); c.stroke();
    c.lineWidth = 0.8; c.strokeStyle = 'rgba(20,28,14,.36)'; for (const [y, q] of [[-26, 0.64], [-10, 0.7], [7, 0.58], [24, 0.36]]) for (const d of [-1, 1]) { c.beginPath(); c.moveTo(0, y + 8); c.quadraticCurveTo(d * w * q * 0.5, y + 2, d * w * q, y - 9 + r() * 4); c.stroke(); }
    return s;
  }));
}
export const NIGHT = [['#739150', '#4f6b38'], ['#658449', '#436033'], ['#829b57', '#5a733b'], ['#597848', '#3b5634']];
export const LIT = [['#c0cc62', '#8c9c44'], ['#aabd58', '#77903e'], ['#cdd470', '#9aa94e'], ['#94a952', '#66803a'], ['#7f984a', '#567036']];
export const DEEP = [['#48633d', '#2f472d'], ['#3e5838', '#283e29']];
export const AUTUMN = [['#a8683a', '#7a4428'], ['#7d4632', '#552e22']];
/** leaves: {x,y,s,r,k(sprite),ph,stem} */
export function drawLeaves(c, list, spr, t, wind = 1) {
  c.imageSmoothingQuality = 'high';
  for (const l of list) {
    const a = l.r + wind * (0.055 * Math.sin(t * 1.25 + l.ph + l.x * 0.012) + 0.03 * Math.sin(t * 2.3 + l.ph * 2)), u = l.s / 100;
    at(c, l.x, l.y - 45 * u, a, k => { k.strokeStyle = 'rgba(30,28,18,.85)'; k.lineWidth = 1.2; k.beginPath(); k.moveTo(0, 12 * u); k.lineTo(l.stem * 0.2, -l.stem); k.stroke(); k.drawImage(spr[l.k], -59 * u, -14 * u, 118.2 * u, 150 * u); }, l.sx || 1, 1);
  }
}
/**
 * Grow a Peepal crown from a few hand-placed limbs. Limbs throw crooked side branches, those throw twigs, and leaves hang
 * from the twigs, so clumps, gaps and overlaps follow the wood. limbs: [p0,p1,p2,p3,w0,w1]; keep(x, y) can veto a leaf.
 * gap: smallest distance between neighbours, in leaf widths.
 * A limb may start on an earlier one: give [index, u] as p0. The last tone is used for the odd turning leaf (`turn`).
 */
export function growTree({ limbs, seed, leaf = 44, kids = 4, len = [70, 130], twigs = 5, tones = 4, backTones = 2, keep = () => true, from = 0.34, turn = 0.02, gap = 0.55 }) {
  const r = rng(seed), rr = (a, b) => a + (b - a) * r(), wood = [], twig = [], back = [], front = [], figs = [], dabs = [];
  const branch = (x, y, ang, L, w) => { const k = rr(-0.5, 0.5), a2 = ang + k, a3 = ang - k * 0.7 + rr(-0.3, 0.3), p1 = [x + Math.cos(ang) * L * 0.3, y + Math.sin(ang) * L * 0.3], p2 = [p1[0] + Math.cos(a2) * L * 0.36, p1[1] + Math.sin(a2) * L * 0.36], p3 = [p2[0] + Math.cos(a3) * L * 0.36, p2[1] + Math.sin(a3) * L * 0.36]; return [[x, y], p1, p2, p3, w, Math.max(1.6, w * 0.3)]; };
  const hang = (x, y, big) => {
    const depth = r(), s = leaf * (0.56 + 0.62 * Math.pow(r(), 1.2)) * big, o = { x, y: y + s * 0.3, s, r: rr(-0.95, 0.95) * (r() < 0.82 ? 0.48 : 1.1), sx: r() < 0.2 ? rr(0.66, 0.82) : rr(0.9, 1.08), ph: r() * TAU, stem: rr(5, 13), d: depth };
    if (!keep(x, o.y)) return; const isBack = depth < 0.36, lay = isBack ? back : front; for (const q of lay) if (Math.hypot(q.x - o.x, (q.y - o.y) * 0.85) < gap * 0.5 * (q.s + s)) return; // spacing keeps each leaf readable
    o.k = (isBack ? Math.floor(r() * backTones) : r() < turn ? tones : Math.floor(r() * tones)) * SHAPES.length + Math.floor(Math.pow(r(), 0.9) * SHAPES.length); if (isBack) o.s *= 0.92; lay.push(o);
  };
  const dress = (b, dir) => { for (let i = 0; i < twigs; i++) { const u = 0.3 + 0.7 * Math.pow(r(), 0.7), [x, y] = cubicAt(b[0], b[1], b[2], b[3], u), a = dir + rr(-1.25, 1.25), L = rr(16, 58), ex = x + Math.cos(a) * L, ey = y + Math.sin(a) * L + 6; const tw = [[x, y], [x + (ex - x) * 0.5, y + (ey - y) * 0.5 - rr(0, 8)], [ex, ey]]; if (keep(ex, ey + 14)) twig.push(tw);
      const n = 1 + Math.floor(r() * 4.6), big = rr(0.8, 1.15); for (let j = 0; j < n; j++) { const v = (j + 1) / n; hang(lerp(x, ex, v) + rr(-9, 9), lerp(y, ey, v) + rr(-5, 9), big); } if (r() < 0.035 && keep(ex, ey + 16)) figs.push([ex, ey + 6]); }
    const e = b[3], q = rr(24, 52); if (keep(e[0], e[1] + q * 1.2) && keep(e[0] - q, e[1] + q) && keep(e[0] + q, e[1] + q)) dabs.push([e[0] + rr(-12, 12), e[1] + rr(-14, 4), q, Math.floor(r() * 1e6)]); };
  const placed = limbs.map(l => l.slice()); placed.forEach(l => { if (l[0].length === 2 && l[0][0] < placed.length && l[0][1] <= 1 && l[0][1] > 0) { const m = placed[l[0][0]]; l[0] = cubicAt(m[0], m[1], m[2], m[3], l[0][1]); } });
  for (const l of placed) { wood.push(l); const n = kids + Math.floor(rr(-1, 1.9)); for (let i = 0; i < n; i++) { const u = clamp(from + (0.99 - from) * (i + rr(0.15, 0.95)) / n), p = cubicAt(l[0], l[1], l[2], l[3], u), q = cubicAt(l[0], l[1], l[2], l[3], Math.max(0, u - 0.05)), t = Math.atan2(p[1] - q[1], p[0] - q[0]), side = r() < 0.5 ? -1 : 1, ang = t + side * rr(0.3, 1.05), w = lerp(l[4], l[5], Math.pow(u, 0.8)) * rr(0.42, 0.68), b = branch(p[0], p[1], ang, rr(...len), w); wood.push(b); dress(b, ang); if (r() < 0.55) { const m = cubicAt(b[0], b[1], b[2], b[3], rr(0.35, 0.7)), c2 = branch(m[0], m[1], ang - side * rr(0.5, 1.1), rr(len[0], len[1]) * 0.6, w * 0.55); wood.push(c2); dress(c2, ang - side * 0.7); } } dress([l[1], l[2], l[3], l[3]], Math.atan2(l[3][1] - l[2][1], l[3][0] - l[2][0])); }
  front.sort((a, b) => a.d - b.d); back.sort((a, b) => a.d - b.d); return { wood, twig, back, front, figs, dabs }; // random depth: no shingled rows
}
/** Loose painted foliage behind the leaves, for a soft uneven silhouette. */
export function foliageMass(c, dabs, col) { for (const [x, y, q, sd] of dabs) { const r = rng(sd), p = []; for (let i = 0; i < 11; i++) { const a = i / 11 * TAU, k = q * (0.6 + r() * 0.6); p.push([x + Math.cos(a) * k * 1.25, y + Math.sin(a) * k * 0.85]); } c.fillStyle = col; c.fill(curve(p)); } }
export function berries(c, spots, t, seed, rOut = 4.6) { // figs in twos and threes
  const r = rng(seed); for (const [x, y] of spots) { const n = 2 + Math.floor(r() * 2), sw = Math.sin(t * 1.1 + x) * 1.2; for (let i = 0; i < n; i++) { const bx = x + (i - 1) * 9 + sw, by = y + 10 + r() * 9; stroke(c, [[x, y - 8], [bx, by]], 0.9, 'rgba(40,28,18,.8)'); shape(c, ell(bx, by, rOut), { fill: '#a5473a', lw: 1.4, shade: 0.5, edge: 4 }); c.fillStyle = 'rgba(255,214,180,.55)'; c.beginPath(); c.arc(bx - 1.4, by - 1.6, 1.1, 0, TAU); c.fill(); } }
}
let bark;
/** Gnarled trunk whose limbs grow out of it: one shared contour first, then the fills, so joints have no seams. */
export function tree(c, { x, top, base, wt, wb, grown, a, b, line = INK, seed = 5 }) {
  const r = rng(seed), y = u => lerp(top, base, u), side = (d, seedK) => [[-0.06, 0.36], [0.05, 0.44], [0.18, 0.48], [0.36, 0.48], [0.52, 0.54], [0.7, 0.66], [0.84, 0.9]].map(([u, w], i) => [x + d * (wt * w + (i ? Math.sin(i * 2.3 + seedK) * wt * 0.05 : 0)), y(u)]);
  const L = side(-1, 1), R = side(1, 4), trunk = curve([...L, [x - wb * 0.62, y(0.95)], [x - wb * 0.98, base + 5, 1], [x - wb * 0.5, base + 1], [x - wb * 0.28, base + 6, 1], [x + wb * 0.05, base + 1], [x + wb * 0.34, base + 7, 1], [x + wb * 0.6, base + 2], [x + wb * 1.08, base + 6, 1], [x + wb * 0.66, y(0.945)], ...R.reverse()]);
  c.strokeStyle = 'rgba(40,28,18,.8)'; c.lineCap = 'round'; for (const t of grown.twig) { c.lineWidth = 1.5; c.stroke(curve(t, false)); }
  const paths = grown.wood.map(q => [ribbon(...q), q]); c.lineJoin = 'round'; c.strokeStyle = line; for (const [p, q] of paths) { c.lineWidth = q[4] > 12 ? 4.6 : 3; c.stroke(p); } c.save(); c.beginPath(); c.rect(x - 400, y(0.12), 800, base - y(0.12) + 40); c.clip(); c.lineWidth = 5; c.stroke(trunk); c.restore(); // no outline inside the fork
  for (const [p, q] of [...paths].reverse()) { const g = c.createLinearGradient(q[0][0], q[0][1], q[3][0], q[3][1]); g.addColorStop(0, q[4] > 22 ? b : a); g.addColorStop(0.2, a); g.addColorStop(1, b); c.fillStyle = g; c.fill(p); if (q[4] > 7) { c.save(); c.clip(p); for (let i = 1; i <= 4; i++) { c.lineWidth = i * 3; c.strokeStyle = 'rgba(34,22,14,.09)'; c.stroke(p); } c.restore(); } if (q[4] > 9) for (const o of [-0.24, 0.02, 0.22]) { const m = q.slice(0, 4).map(v => [v[0] + q[4] * o * 0.6, v[1] + q[4] * o * 0.6]); stroke(c, [0.06, 0.3, 0.55, 0.8].map(u => cubicAt(...m, u)), 0.9, 'rgba(28,18,12,.38)'); } }
  // Trunk goes over the limb bases on its own layer whose top dissolves, so bark runs up into the fork with no joint.
  bark ||= canvas(c.canvas.width, c.canvas.height); const out = c, m = out.getTransform(); c = bark.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, bark.width, bark.height); c.setTransform(m); c.lineCap = c.lineJoin = 'round';
  const g = c.createLinearGradient(x - wb * 0.6, 0, x + wb * 0.6, 0); g.addColorStop(0, b); g.addColorStop(0.42, a); g.addColorStop(1, b); c.fillStyle = g; c.fill(trunk);
  c.save(); c.clip(trunk); for (let i = 1; i <= 5; i++) { c.lineWidth = i * 6; c.strokeStyle = 'rgba(34,22,14,.07)'; c.stroke(trunk); }
  for (let i = 0; i < 15; i++) { const o = (i / 14 - 0.5) * 0.92, p = []; for (let u = r() * 0.1; u < 1.02; u += 0.12) p.push([x + o * lerp(wt, wb * 1.35, Math.pow(u, 3.2)) + Math.sin(u * 7 + i) * 1.8 + (r() - 0.5) * 3, y(u)]); stroke(c, p, 0.8 + r() * 0.9, `rgba(30,20,12,${0.2 + r() * 0.28})`); }
  for (let i = 0; i < 26; i++) { const u = r(), q = x + (r() - 0.5) * wt; stroke(c, [[q, y(u)], [q + 3 + r() * 6, y(u) + 2]], 1, 'rgba(30,20,12,.28)'); }
  const kx = x - wt * 0.1, ky = y(0.36); shape(c, curve([[kx, ky - wt * 0.2], [kx + wt * 0.11, ky - 2], [kx + wt * 0.03, ky + wt * 0.19], [kx - wt * 0.1, ky + wt * 0.05]]), { fill: '#33261c', lw: 1.3, shade: 0.6 }); stroke(c, [[kx - wt * 0.17, ky + 3], [kx, ky + wt * 0.27], [kx + wt * 0.17, ky + 1]], 1, 'rgba(30,20,12,.45)'); c.restore();
  const fade = c.createLinearGradient(0, y(-0.05), 0, y(0.22)); fade.addColorStop(0, 'rgba(0,0,0,0)'); fade.addColorStop(1, '#000'); c.globalCompositeOperation = 'destination-in'; c.fillStyle = fade; c.fillRect(x - 400, y(-0.2), 800, base - y(-0.2) + 40); c.globalCompositeOperation = 'source-over';
  out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.drawImage(bark, 0, 0); out.restore();
}
export function frond(c, x, y, len, ang, bend, col, t, ph, w = 4.4, n = 15) {
  const s = Math.sin(t * 0.8 + ph) * 0.035, P = []; let px = x, py = y, a = ang + s; for (let i = 0; i <= n; i++) { P.push([px, py, a]); a += bend / n * (0.5 + i / n) + s * 0.12; px += Math.cos(a) * len / n; py += Math.sin(a) * len / n; }
  stroke(c, P.map(p => [p[0], p[1]]), w * 0.62, col); c.fillStyle = col;
  for (let i = 2; i <= n; i++) { const [qx, qy, qa] = P[i], l = len * 0.27 * Math.sin(Math.PI * (0.13 + 0.8 * i / n)); for (const d of [-1, 1]) { const k = qa + d * (0.95 - 0.35 * i / n), ex = qx + Math.cos(k) * l, ey = qy + Math.sin(k) * l + l * 0.13, nx = -Math.sin(k) * w * 0.75, ny = Math.cos(k) * w * 0.75, mx = lerp(qx, ex, 0.45), my = lerp(qy, ey, 0.4); c.beginPath(); c.moveTo(qx, qy); c.quadraticCurveTo(mx + nx, my + ny, ex, ey); c.quadraticCurveTo(mx - nx, my - ny, qx, qy); c.fill(); } }
}
export function grass(c, x, y, s, col, t, seed) { const r = rng(seed); for (let i = 0; i < 9; i++) { const a = (i / 8 - 0.5) * 1.5, l = s * (0.7 + r() * 0.5), sw = Math.sin(t * 1.3 + seed + i * 0.3) * 0.05; c.fillStyle = col; const ex = x + Math.sin(a + sw) * l, ey = y - Math.cos(a + sw) * l; c.beginPath(); c.moveTo(x + i - 5.5, y); c.quadraticCurveTo(x + (ex - x) * 0.3 - 1.5, y - l * 0.6, ex, ey); c.quadraticCurveTo(x + (ex - x) * 0.35 + 2, y - l * 0.5, x + i - 2.5, y); c.fill(); } }
export function motes(c, t, seed, n, box, col = '255,226,150') { const r = rng(seed); for (let i = 0; i < n; i++) { const x = lerp(box[0], box[2], r()) + Math.sin(t * 0.5 + i) * 9 + t * 2, y = lerp(box[1], box[3], r()) - t * (2 + r() * 5), a = clamp(noise(t * 0.9 + i * 3.1, seed) * 1.5 - 0.35), s = 0.8 + r() * 1.1; const g = c.createRadialGradient(x, y, 0, x, y, s * 5); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(0.25, `rgba(${col},${a * 0.4})`); g.addColorStop(1, `rgba(${col},0)`); c.fillStyle = g; c.fillRect(x - 8, y - 8, 16, 16); } }
