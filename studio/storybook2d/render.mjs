// Renders a storybook2d film to numbered JPEG frames.
// node studio/storybook2d/render.mjs <production folder> <out dir> [--from 0] [--to 300] [--only 1,40,90] [--workers 4] [--scale 2.109375] | --thumb (writes only thumb.jpg)
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
import { RENDER } from './render_config.js';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), [prod, out, ...rest] = process.argv.slice(2);
const opt = (k, d) => { const i = rest.indexOf('--' + k); return i < 0 ? d : rest[i + 1]; };
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf' };
const srv = http.createServer((q, r) => { const p = path.join(ROOT, path.normalize(decodeURIComponent(q.url.split('?')[0]))); if (!p.startsWith(ROOT) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
await new Promise(ok => srv.listen(0, '127.0.0.1', ok));
fs.mkdirSync(out, { recursive: true });
const scale = opt('scale', ''), url = `http://127.0.0.1:${srv.address().port}/${prod}/index.html${scale ? '?scale=' + scale : ''}`;
const only = opt('only', ''), frames = rest.includes('--thumb') ? ['thumb'] : only ? only.split(',').map(Number) : Array.from({ length: +opt('to', 300) - +opt('from', 0) }, (_, i) => i + +opt('from', 0));
// Pixel size read from the JPEG header itself, so a wrong canvas can never reach the encoder.
const jpegSize = b => { for (let i = 2; i < b.length;) { const m = b[i + 1], l = b.readUInt16BE(i + 2); if (m >= 0xc0 && m <= 0xc3) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)]; i += 2 + l; } };
const want = scale ? null : [RENDER.resolution_x, RENDER.resolution_y].map(v => v * RENDER.resolution_percentage / 100);
const queue = [...frames], t0 = Date.now(); let failed = false;
const workers = Math.min(+opt('workers', os.cpus().length), frames.length);
await Promise.all(Array.from({ length: workers }, async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined, args: ['--no-sandbox', '--disable-gpu'] }), p = await b.newPage();
  p.on('pageerror', e => { failed = true; console.error('PAGE ERROR', e.message); });
  await p.goto(url); await p.waitForFunction(() => window.film); await p.evaluate(() => film.init());
  while (queue.length && !failed) { const f = queue.shift(); const d = await p.evaluate(f => { f === 'thumb' ? film.renderThumb() : film.renderFrame(f); return document.getElementById('c').toDataURL('image/jpeg', 0.97); }, f); const buf = Buffer.from(d.split(',')[1], 'base64'), got = jpegSize(buf); if (want && (got[0] !== want[0] || got[1] !== want[1])) throw new Error(`frame ${f} is ${got}, expected ${want}`); fs.writeFileSync(path.join(out, (f === 'thumb' ? f : String(f).padStart(4, '0')) + '.jpg'), buf); }
  await b.close();
}));
srv.close(); console.log(`${frames.length} frames in ${((Date.now() - t0) / 1000).toFixed(1)} s with ${workers} workers${want ? `, each ${want.join(' x ')} px off the canvas` : ''}`); process.exit(failed ? 1 : 0);
