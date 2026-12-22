// storybook2d / thumb — the thumbnail: one picture of the film, a little brighter, with two big lines of Hindi.
// The lines sit inside the 3:4 middle that Instagram shows in the grid. script.json: "thumb": {"text": [small line, big line], "at": seconds}.
import { W } from './ink.js';

export function drawThumb(c, S, font, [a, b]) {
  const cv = c.canvas, copy = new OffscreenCanvas(cv.width, cv.height); copy.getContext('2d').drawImage(cv, 0, 0);
  c.setTransform(1, 0, 0, 1, 0, 0); c.filter = 'brightness(1.16) saturate(1.18)'; c.drawImage(copy, 0, 0); c.filter = 'none'; c.setTransform(S, 0, 0, S, 0, 0);
  const g = c.createLinearGradient(0, 60, 0, 350); g.addColorStop(0, 'rgba(8,10,16,.72)'); g.addColorStop(0.6, 'rgba(8,10,16,.5)'); g.addColorStop(1, 'rgba(8,10,16,0)'); c.fillStyle = g; c.fillRect(0, 0, W, 350);
  const row = (txt, y, max, col) => { c.font = `900 100px "${font}"`; const s = Math.min(max, 466 / c.measureText(txt).width * 100); c.font = `900 ${s}px "${font}"`; c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.lineJoin = 'round'; c.strokeStyle = 'rgba(14,10,12,.95)'; c.lineWidth = s * 0.2; c.strokeText(txt, W / 2, y); c.fillStyle = col; c.fillText(txt, W / 2, y); };
  row(a, 184, 60, '#faf3e2'); row(b, 268, 86, '#ffd257'); c.textAlign = 'left';
}
