// storybook2d / filmkit — what every full film shares: canvas, camera, cuts from the voice, captions, follow line.
// A film gives its folder, its shots [{from: seconds, draw(c, t, start, end)}] and its caption phrases; see productions/t4_n09_agastya/film.js.
import { RENDER } from './render_config.js';
import { W, H, lerp } from './ink.js';
import { PuppetStage, Grade, caption } from './light.js';
import { figure, LOOKS } from './cast.js';
import { drawThumb } from './thumb.js';

export const FPS = RENDER.fps, FONT = 'Noto Serif Devanagari KK';
const PX = RENDER.resolution_x * RENDER.resolution_percentage / 100;
export const S = +(new URLSearchParams(location.search).get('scale') || PX / W);
const main = document.getElementById('c'); main.width = Math.round(W * S); main.height = Math.round(H * S);
export const C = main.getContext('2d');
export let stage, grade;

export const screen = c => c.setTransform(S, 0, 0, S, 0, 0);
/** Camera: x, y shift and zoom z about (256, 480). p < 1 is farther away. */
export const viewer = (c, cam) => p => { screen(c); const z = 1 + (cam.z - 1) * p; c.translate(W / 2, 480); c.scale(z, z); c.translate(-(256 + (cam.x - 256) * p), -480 + cam.y * p); };
export const contact = (c, x, y, r, a = 0.65) => { c.save(); c.translate(x, y); c.scale(1, 0.13); const g = c.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, `rgba(16,10,6,${a})`); g.addColorStop(1, 'rgba(16,10,6,0)'); c.fillStyle = g; c.fillRect(-r, -r, 2 * r, 2 * r); c.restore(); };
/** Puts one cast member on the ground at (x, y). flip = faces left. */
export function actor(c, cam, who, x, y, s, pose, { flip = false, shadow = 0.6, ...light } = {}) {
  viewer(c, cam)(1); if (shadow) contact(c, x, y + 2, (pose.sit ? 122 : 86) * s, shadow);
  stage.draw(c, k => { viewer(k, cam)(1); k.translate(x, y); k.scale(flip ? -s : s, s); }, k => figure(k, LOOKS[who], pose), { halo: 0.9, ...light });
}

/** phrases: [line, [first word, first word of the big row, end]]. */
function layCaptions(TR, SCRIPT, CUT, phrases) {
  const word = (l, w) => TR.lines[l].words[w][1];
  const fit = (txt, size) => { C.font = `800 100px "${FONT}"`; const w = txt.reduce((a, q) => a + C.measureText(q).width, 0) + 40 * (txt.length - 1); return Math.min(size, 452 / w * 100); };
  const last = TR.lines.at(-1).end, start = phrases.map(([l, r]) => r[0] ? word(l, r[0]) - 0.1 : CUT[l]);
  const caps = phrases.flatMap(([l, r], i) => {
    const t0 = start[i], more = i + 1 < start.length, t1 = more ? start[i + 1] : last + 0.45;
    const row = (a, b, y, size, veil) => { const w = TR.lines[l].words.slice(a, b), txt = w.map(q => q[0]); return { words: txt.map(q => [q, TR.lines[l].key.includes(q)]), times: w.map(q => q[1]), t0, t1, y, size: fit(txt, size), veil, track: 0, weight: 800, font: FONT, cutIn: true, cutOut: more }; };
    return [row(r[0], r[1], 118, 36, 0.55), row(r[1], r[2], 172, 46, 0)];
  });
  const f = SCRIPT.follow.split(' ');
  caps.push({ words: f.map(q => [q, q === 'Follow']), t0: last + 0.6, t1: 1e9, y: 150, size: fit(f, 30), per: 0.05, veil: 0.55, track: 0, weight: 800, font: FONT, hold: true });
  return caps;
}

/** make({CUT, word, END}) returns {shots, phrases, setup?}. */
export async function run(here, make) {
  const get = async f => (await fetch(here + f)).json(), TR = await get('voice/track.json'), SCRIPT = await get('script.json');
  const END = TR.frames / FPS, CUT = [...TR.cuts, END], word = (l, w) => TR.lines[l].words[w][1], { shots, phrases, setup } = make({ CUT, word, END, TR });
  for (const [l, r] of phrases) if (r[2] > TR.lines[l].words.length) throw new Error(`phrase ${l} ${r}: line has ${TR.lines[l].words.length} words`);
  let caps;
  const renderFrame = (f, words = true) => {
    const t = f / FPS + 1e-6; let i = shots.length - 1; while (i && t < shots[i].from) i--;
    const a = shots[i].from, b = shots[i + 1]?.from ?? END; screen(C); shots[i].draw(C, t, t - a, b - a);
    grade.apply(C, f); screen(C); if (words) for (const k of caps) caption(C, t, k);
  };
  const renderThumb = () => { renderFrame(Math.round((SCRIPT.thumb.at ?? 1) * FPS), false); drawThumb(C, S, FONT, SCRIPT.thumb.text); };
  const init = async () => {
    document.fonts.add(await new FontFace(FONT, 'url(/fonts/NotoSerifDevanagari-Variable.ttf)', { weight: '100 900' }).load());
    stage = new PuppetStage(S); grade = new Grade(S); setup?.(); caps = layCaptions(TR, SCRIPT, CUT, phrases);
  };
  window.film = { init, renderFrame, renderThumb, FRAMES: TR.frames, FPS };
}
