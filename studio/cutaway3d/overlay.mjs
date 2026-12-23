// Puts the channel's captions, badges, brand pill, progress bar and follow card on rendered 3D frames.
// node studio/cutaway3d/overlay.mjs <production> <frames in> <frames out> [thumb.jpg]
// Reads voice/track.json and script.json ("overlay": badges, flashes [line, seconds] or [line, word, true], replace; "thumb": frame or at [line, seconds], text).
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), [prod, from, to, thumb] = process.argv.slice(2);
const json = f => JSON.parse(fs.readFileSync(path.join(prod, f), 'utf8')), TR = json('voice/track.json'), SC = json('script.json');
const b64 = f => fs.readFileSync(path.join(ROOT, f)).toString('base64'), fonts = 'kabhi-socha/remotion/public/fonts/';
const FONTS = [['Dev', b64(fonts + 'NotoSansDevanagari-Bold.ttf')], ['Pop', b64(fonts + 'Poppins-Bold.ttf')]], LOGO = b64('kabhi-socha/remotion/public/logo.png');

function page([TR, SC, FONTS, LOGO]) {
  const W = 1080, H = 1920, cv = document.createElement('canvas'), c = cv.getContext('2d'); cv.width = W; cv.height = H;  c.imageSmoothingQuality = 'high';
  const YEL = '#FFC928', END = TR.frames / 30, O = SC.overlay || {}, clamp = x => Math.max(0, Math.min(1, x));
  const spring = (x, d = 11, f = 1.9) => x <= 0 ? 0 : 1 - Math.exp(-d * x) * Math.cos(2 * Math.PI * f * x);
  const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
  let logo; const groups = [];
  TR.lines.forEach((l, li) => {                     // up to 3 words at a time, never across a comma or full stop
    let ws = l.words.map(([w, a]) => ({ w, a, hi: l.key.includes(w) })); const r = (O.replace || {})[li];
    if (r) ws.splice(r[0], r[1] - r[0], { w: r[2], a: ws[r[0]].a, hi: true });
    let g = []; const push = () => { if (g.length) groups.push({ ws: g, li }); g = []; };
    ws.forEach((w, i) => { g.push(w); const left = ws.length - 1 - i; if (/[,।?!]$/.test(w.w) || g.length === 3 && left !== 1 || g.length === 2 && left === 2) push(); }); push();
  });
  groups.forEach((g, i) => { g.t0 = g.ws[0].a - 0.05; g.t1 = Math.min(groups[i + 1] ? groups[i + 1].ws[0].a - 0.05 : 1e9, TR.lines[g.li].end + 0.35); });
  const stroke = (s, x, y, col, w) => { c.lineJoin = 'round'; c.lineWidth = w; c.strokeStyle = '#0B0F22'; c.strokeText(s, x, y); c.fillStyle = col; c.fillText(s, x, y); };
  const shadow = (b, y = 8, a = 0.5) => { c.shadowColor = `rgba(0,0,0,${a})`; c.shadowBlur = b; c.shadowOffsetY = y; };
  const pill = (x, y, w, h, fill, line) => { c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, h / 2); c.fillStyle = fill; c.fill(); c.shadowColor = 'transparent'; if (line) { c.lineWidth = line[1]; c.strokeStyle = line[0]; c.stroke(); } };
  const at = (x, y, k, r, f) => { c.save(); c.translate(x, y); c.rotate(r); c.scale(k, k); f(); c.restore(); };
  const captions = t => {
    const g = groups.find(g => t >= g.t0 && t < g.t1); if (!g) return;
    const size = w => w.hi ? 118 : 100, gap = 26; let total = 0;
    const m = g.ws.map(w => { c.font = `${size(w)}px Dev`; const q = c.measureText(w.w).width; total += q; return q; }); total += gap * (g.ws.length - 1);
    const fit = Math.min(1, 960 / total), k = 0.8 + 0.2 * spring(t - g.t0, 16, 2.2);
    at(W / 2, 1415, k * fit, 0, () => { let x = -total / 2; g.ws.forEach((w, i) => { const on = t >= w.a - 0.04, p = on ? 0.86 + 0.14 * spring(t - w.a + 0.04, 13, 2.6) : 0.94;
      at(x + m[i] / 2, 0, p, 0, () => { c.font = `${size(w)}px Dev`; c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.globalAlpha = on ? 1 : 0.45; shadow(18); stroke(w.w, 0, 0, w.hi ? YEL : '#fff', 22); }); x += m[i] + gap; }); });
  };
  const badge = (b, t) => {
    const t0 = TR.lines[b.line].words[b.word][1] - 0.05, t1 = b.end ? TR.cuts[b.line] + b.end : Math.min((TR.cuts[b.line + 1] ?? END) - 0.05, ...O.badges.filter(o => o.line === b.line && o.word > b.word).map(o => TR.lines[o.line].words[o.word][1] - 0.05)); if (t < t0 || t > t1) return;   // without `end` it stays until the next badge or the next line
    const k = spring(t - t0) * clamp((t1 - t) / 0.12); c.font = '66px Dev, Pop'; let w = c.measureText(b.text).width + 100; if (b.sub) { c.font = '30px Pop'; c.letterSpacing = '5px'; w = Math.max(w, c.measureText(b.sub).width + 90); c.letterSpacing = '0px'; c.font = '66px Dev, Pop'; }
    at(W / 2, 330, k * Math.min(1, 980 / w), (1 - k) * -0.12, () => { shadow(36, 16); pill(0, 0, w, b.sub ? 168 : 122, b.color, ['#fff', 6]); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.font = '66px Dev, Pop'; c.fillText(b.text, 0, b.sub ? 2 : 22);
      if (b.sub) { c.font = '30px Pop'; c.letterSpacing = '5px'; c.fillStyle = YEL; c.fillText(b.sub, 0, 54); c.letterSpacing = '0px'; } });
  };
  const brand = () => { c.font = '40px Dev'; const w = c.measureText('कभी सोचा').width + 116; pill(W / 2, 172, w, 72, 'rgba(11,15,34,.72)', ['rgba(255,255,255,.55)', 2]); c.beginPath(); c.arc(W / 2 - w / 2 + 40, 172, 25, 0, 7); c.fillStyle = YEL; c.fill();
    c.fillStyle = '#10183A'; c.font = '34px Pop'; c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.fillText('?', W / 2 - w / 2 + 40, 184); c.fillStyle = '#fff'; c.font = '40px Dev'; c.textAlign = 'left'; c.fillText('कभी सोचा', W / 2 - w / 2 + 80, 186); };
  const follow = t => { const t0 = TR.lines.at(-1).end + 0.12, k = spring(t - t0); if (k <= 0) return;
    at(W / 2, 1440, k, 0, () => { c.font = '78px Dev'; const s = 'फॉलो करो', w = c.measureText(s).width + 260; shadow(40, 18); pill(0, 0, w, 156, '#FF5A36', ['#fff', 8]); c.save(); c.beginPath(); c.arc(-w / 2 + 84, 0, 62, 0, 7); c.clip(); c.drawImage(logo, -w / 2 + 22, -62, 124, 124); c.restore(); c.fillStyle = '#fff'; c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillText(s, -w / 2 + 170, 26); }); };
  const base = img => { c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.drawImage(img, 0, 0, W, H);
    for (const [y0, y1, a] of [[0, 420, 0.42], [H, 1180, 0.55]]) { const g = c.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, `rgba(8,10,28,${a})`); g.addColorStop(1, 'rgba(8,10,28,0)'); c.fillStyle = g; c.fillRect(0, Math.min(y0, y1), W, Math.abs(y1 - y0)); } };
  window.init = async () => { for (const [n, d] of FONTS) document.fonts.add(await new FontFace(n, `url(data:font/ttf;base64,${d})`).load()); logo = await load('data:image/png;base64,' + LOGO); };
  window.draw = async (src, f) => { base(await load(src)); const t = f / 30;
    for (const [l, s, word] of O.flashes || []) { const d = t - (word ? TR.lines[l].words[s][1] : TR.cuts[l] + s); if (d >= 0 && d < 0.14) { c.fillStyle = `rgba(255,250,225,${0.32 * (1 - d / 0.14)})`; c.fillRect(0, 0, W, H); } }
    brand(); (O.badges || []).forEach(b => badge(b, t)); if (t < TR.lines.at(-1).end + 0.12) captions(t); follow(t); c.fillStyle = YEL; c.fillRect(0, 0, W * (f + 1) / TR.frames, 12); return cv.toDataURL('image/jpeg', 0.97); };
  window.thumb = async src => { base(await load(src)); const [a, b] = SC.thumb.text; brand(); c.textAlign = 'center'; c.textBaseline = 'alphabetic';
    const line = (s, y, size, col) => { c.font = `${size}px Dev`; const k = Math.min(1, 1000 / c.measureText(s).width); at(W / 2, y, k, -0.03, () => { shadow(40, 14, 0.7); stroke(s, 0, 0, col, 34); }); }; line(a, 1330, 230, YEL); line(b, 1545, 200, '#fff'); return cv.toDataURL('image/jpeg', 0.95); };
}
const src = f => 'data:image/jpeg;base64,' + fs.readFileSync(path.join(from, String(f).padStart(4, '0') + '.jpg')).toString('base64'), save = (p, d) => fs.writeFileSync(p, Buffer.from(d.split(',')[1], 'base64'));
fs.mkdirSync(to, { recursive: true }); const queue = fs.readdirSync(from).filter(f => /^\d+\.jpg$/.test(f)).map(f => parseInt(f)).sort((a, b) => a - b), n = queue.length;
await Promise.all(Array.from({ length: Math.min(4, os.cpus().length) }, async (_, i) => {
  const b = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined, args: ['--no-sandbox', '--disable-gpu'] }), p = await b.newPage(); await p.evaluate(page, [TR, SC, FONTS, LOGO]); await p.evaluate(() => init());
  if (!i && thumb) save(thumb, await p.evaluate(s => window.thumb(s), src(SC.thumb.frame ?? Math.round((TR.cuts[SC.thumb.at[0]] + SC.thumb.at[1]) * 30))));
  while (queue.length) { const f = queue.shift(); save(path.join(to, String(f).padStart(4, '0') + '.jpg'), await p.evaluate(([s, f]) => draw(s, f), [src(f), f])); }
  await b.close();
}));
console.log(`${n} frames captioned`);
