// storybook2d / light — puppet halo, flames, glow, aged-page grade, narrative captions.
import { W, H, TAU, canvas, clamp, lerp, rng, ss, noise, at, curve, shape } from './ink.js';

export function glow(c, x, y, r, rgb, a, mode = 'screen') {
  c.save(); c.globalCompositeOperation = mode; const g = c.createRadialGradient(x, y, 0, x, y, r);
  for (let i = 0; i <= 8; i++) { const u = i / 8; g.addColorStop(u, `rgba(${rgb},${(a * Math.exp(-4.2 * u * u) * (1 - u * u)).toFixed(4)})`); } // soft gaussian falloff
  c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.restore();
}
/** Clay lamp. `i` seeds its own slow flicker. */
export function diya(c, x, y, s, t, i, stand = false) {
  const f = 0.82 + 0.3 * noise(t * 5.5, i) + 0.1 * noise(t * 11, i + 50), lean = (noise(t * 2.6, i + 9) - 0.5) * 7;
  glow(c, x + 15 * s, y - 13 * s, 96 * s, '236,142,58', 0.26 * f); glow(c, x + 16 * s, y - 15 * s, 34 * s, '255,206,120', 0.4 * f);
  if (stand) { c.strokeStyle = 'rgba(48,30,18,.75)'; c.lineWidth = 1.5 * s; c.stroke(curve([[x - 9 * s, y + 5 * s, 1], [x - 14 * s, y + 18 * s, 1], [x + 14 * s, y + 18 * s, 1], [x + 9 * s, y + 5 * s, 1]], false)); }
  shape(c, curve([[x - 21 * s, y - 5 * s, 1], [x - 8 * s, y + 1 * s], [x + 8 * s, y], [x + 21 * s, y - 8 * s, 1], [x + 12 * s, y + 5 * s], [x, y + 8.5 * s], [x - 13 * s, y + 5 * s]]), { fill: '#9c4a30', lw: 1.9 * s, shade: 0.7, edge: 5 * s });
  at(c, x + 17 * s, y - 7 * s, 0, k => {
    const fl = (w, h, col) => { k.fillStyle = col; k.fill(curve([[lean * s, -h * f * s, 1], [w * 0.8 * s, -h * 0.42 * s], [w * 0.45 * s, 0], [-w * 0.45 * s, 0], [-w * 0.8 * s, -h * 0.42 * s]])); };
    fl(5, 21, '#f0a53c'); fl(3, 14, '#ffe9ae');
  });
}
/** Offscreen stage for puppets: draws, tints with scene light, then lays an amber paper-lantern halo behind. */
export class PuppetStage {
  constructor(S) { this.S = S; this.c = canvas(W * S, H * S); this.x = this.c.getContext('2d'); this.s = canvas(W / 2, H / 2); this.b = canvas(W / 2, H / 2); }
  draw(ctx, view, fn, { halo = 0.8, rgb = '236,178,92', warmY = [560, 720], warm = 0.2, cool = 0.16 } = {}) {
    const { x, c, s, b, S } = this; x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, c.width, c.height);
    x.setTransform(S, 0, 0, S, 0, 0); view(x); fn(x);
    x.setTransform(S, 0, 0, S, 0, 0); x.globalCompositeOperation = 'source-atop';
    let g = x.createLinearGradient(0, warmY[0], 0, warmY[1]); g.addColorStop(0, 'rgba(232,160,70,0)'); g.addColorStop(1, `rgba(232,160,70,${warm})`); x.fillStyle = g; x.fillRect(0, 0, W, H);
    g = x.createLinearGradient(0, 100, 0, 480); g.addColorStop(0, `rgba(28,38,62,${cool})`); g.addColorStop(1, 'rgba(28,38,62,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    x.globalCompositeOperation = 'source-over';
    const sx = s.getContext('2d'); sx.globalCompositeOperation = 'source-over'; sx.clearRect(0, 0, s.width, s.height); sx.drawImage(c, 0, 0, s.width, s.height);
    sx.globalCompositeOperation = 'source-in'; sx.fillStyle = `rgb(${rgb})`; sx.fillRect(0, 0, s.width, s.height);
    const bx = b.getContext('2d'); bx.clearRect(0, 0, b.width, b.height);
    bx.filter = 'blur(9px)'; bx.globalAlpha = 0.75; bx.drawImage(s, 0, 0); bx.filter = 'blur(2.6px)'; bx.globalAlpha = 0.8; bx.drawImage(s, 0, 0); bx.filter = 'none'; bx.globalAlpha = 1;
    ctx.save(); ctx.setTransform(S, 0, 0, S, 0, 0); ctx.globalAlpha = ctx.globalAlpha * halo; ctx.drawImage(b, 0, 0, W, H); ctx.restore();
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(c, 0, 0); ctx.restore();
  }
}
/** Aged-page grade: paper mottling, bloom, warm lifted blacks, vignette, fine grain. */
export class Grade {
  constructor(S) {
    this.S = S; const r = rng(77), w = 270, h = 480;
    const paper = this.paper = canvas(w, h), px = paper.getContext('2d'); px.fillStyle = '#808080'; px.fillRect(0, 0, w, h);
    for (let i = 0; i < 900; i++) { const x = r() * w, y = r() * h, q = 6 + r() * 46, v = r() > 0.5 ? 255 : 0; const g = px.createRadialGradient(x, y, 0, x, y, q); g.addColorStop(0, `rgba(${v},${v},${v},.06)`); g.addColorStop(1, `rgba(${v},${v},${v},0)`); px.fillStyle = g; px.fillRect(x - q, y - q, 2 * q, 2 * q); }
    // Grain is generated at full output size, never enlarged.
    this.grain = [0, 1, 2, 3].map(() => { const c = canvas(W * S, H * S), k = c.getContext('2d'), d = k.createImageData(c.width, c.height); for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (r() + r() + r() - 1.5) * 92; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } k.putImageData(d, 0, 0); return c; });
    this.small = canvas(W / 4, H / 4); this.small2 = canvas(W / 4, H / 4);
  }
  apply(c, f, { vig = 1, bloom = 0.3 } = {}) {
    const { S, small, small2 } = this; c.save(); c.setTransform(S, 0, 0, S, 0, 0);
    let k = small.getContext('2d'); k.globalCompositeOperation = 'source-over'; k.drawImage(c.canvas, 0, 0, small.width, small.height); k.globalCompositeOperation = 'multiply'; k.drawImage(small, 0, 0);
    k = small2.getContext('2d'); k.filter = 'blur(5px)'; k.drawImage(small, 0, 0); k.filter = 'none';
    c.globalCompositeOperation = 'screen'; c.globalAlpha = bloom; c.drawImage(small2, 0, 0, W, H);
    c.globalCompositeOperation = 'soft-light'; c.globalAlpha = 0.55; c.drawImage(this.paper, 0, 0, W, H);
    c.globalAlpha = 1; c.globalCompositeOperation = 'multiply'; c.fillStyle = '#f6e9d4'; c.fillRect(0, 0, W, H);
    c.globalCompositeOperation = 'saturation'; c.globalAlpha = 0.08; c.fillStyle = '#808080'; c.fillRect(0, 0, W, H); c.globalAlpha = 1; c.globalCompositeOperation = 'multiply';
    c.save(); c.translate(W / 2, H * 0.52); c.scale(1, 1.62); let g = c.createRadialGradient(0, 0, 120, 0, 0, 345);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.45, `rgba(180,177,170,${vig})`); g.addColorStop(0.8, `rgba(80,80,80,${vig})`); g.addColorStop(1, `rgba(42,43,45,${vig})`); c.fillStyle = g; c.fillRect(-W, -H, 2 * W, 2 * H); c.restore();
    c.globalCompositeOperation = 'screen'; g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0f131a'); g.addColorStop(0.6, '#121212'); g.addColorStop(1, '#13110d'); c.fillStyle = g; c.fillRect(0, 0, W, H);
    c.globalCompositeOperation = 'overlay'; c.globalAlpha = 0.13; c.drawImage(this.grain[Math.floor(f / 2) % 4], 0, 0, W, H); c.restore();
  }
}
/** Narrative caption. words: [text, key?]. `times` gives each word its spoken second. The whole phrase is readable at once; words brighten in turn. `veil` darkens the art behind. */
/** Blurred silhouette of a puppet, multiplied over the set: cast shadows and the looming shadow. */
let silA, silB; export function silhouette(ctx, S, view, fn, { alpha = 0.6, blur = 5, col = '#0d0b10', fade } = {}) {
  if (alpha <= 0.002) return; silA ||= canvas(W / 2, H / 2); silB ||= canvas(W / 2, H / 2); const x = silA.getContext('2d'), y = silB.getContext('2d');
  x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, silA.width, silA.height); x.save(); x.scale(0.5, 0.5); view(x); fn(x); x.restore();
  x.globalCompositeOperation = 'source-in'; x.fillStyle = col; x.fillRect(0, 0, silA.width, silA.height);
  if (fade) { const g = x.createLinearGradient(0, fade[0] / 2, 0, fade[1] / 2); g.addColorStop(0, '#000'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.globalCompositeOperation = 'destination-in'; x.fillStyle = g; x.fillRect(0, 0, silA.width, silA.height); }
  y.clearRect(0, 0, silB.width, silB.height); y.filter = `blur(${blur}px)`; y.drawImage(silA, 0, 0); y.filter = 'none';
  ctx.save(); ctx.setTransform(S, 0, 0, S, 0, 0); ctx.globalAlpha = alpha; ctx.globalCompositeOperation = 'multiply'; ctx.drawImage(silB, 0, 0, W, H); ctx.restore();
}
export function caption(c, t, { words, t0, t1, y, size = 26, hold = false, per = 0.13, pre = 0.12, veil = 0.36, cutIn = false, cutOut = false, font = 'Cinzel', weight = 700, track = 0.055, times }) {
  if (t < t0 - 1e-6 || (t >= t1 - 1e-6 && !hold)) return;
  const fade = (cutIn ? 1 : ss(t0 - pre, t0 + 0.16, t)) * (hold || cutOut ? 1 : 1 - ss(t1 - 0.16, t1, t)); // cutIn/cutOut: full strength right up to a shot change
  c.save(); c.font = `${weight} ${size}px "${font}"`; c.letterSpacing = `${size * track}px`; // Devanagari needs track 0, or the headline breaks
  c.textBaseline = 'alphabetic'; c.textAlign = 'left';
  const gap = size * 0.4, ws = words.map(w => c.measureText(w[0]).width); let x = (W - ws.reduce((a, b) => a + b, 0) - gap * (words.length - 1)) / 2;
  { c.save(); c.globalAlpha = fade * veil; c.translate(W / 2, y - size * 0.35); c.scale(1, 0.27); const R = 290, g = c.createRadialGradient(0, 0, 0, 0, 0, R); g.addColorStop(0, 'rgba(9,11,15,1)'); g.addColorStop(0.55, 'rgba(9,11,15,.72)'); g.addColorStop(1, 'rgba(9,11,15,0)'); c.fillStyle = g; c.fillRect(-R, -R, 2 * R, 2 * R); c.restore(); }
  words.forEach(([txt, key], i) => {
    const ts = times ? times[i] : t0 + i * per, on = ss(ts - 0.04, ts + 0.16, t), col = key ? [122, 208, 197] : [250, 243, 226], m = col.map(v => Math.round(lerp(v * (times ? 0.88 : 0.93), v, on)));
    c.globalAlpha = fade * lerp(0.9, 1, on); c.shadowColor = 'rgba(8,6,4,.95)'; c.shadowBlur = 9; c.shadowOffsetY = 3;
    c.lineWidth = 2.4; c.lineJoin = 'round'; c.strokeStyle = 'rgba(16,12,8,.75)'; c.strokeText(txt, x, y); c.shadowColor = 'transparent';
    c.fillStyle = `rgb(${m})`; c.fillText(txt, x, y); x += ws[i] + gap;
  }); c.restore();
}
