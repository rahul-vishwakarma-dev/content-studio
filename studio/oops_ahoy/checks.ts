// Oops Ahoy engine · checks without rendering, one film: unknown words, missing pictures, lens inside a body, broken joints, rushed or frozen shots, a weak first second, bodies through each other.
import * as THREE from "three";
import { solvePose } from "../../kit/character/skeleton";
import { compile, type Film, type Timeline } from "./script";
import { stateAt } from "./acting";
import { CAST, WEAR } from "./cast";
import { PICS } from "./pictures";
import { view, FX, PROP_ANIMS } from "./stage";
import { PLACE_NAMES } from "./set/places";
import FILM from "./film.json"; import TIME from "./timeline.json";
const film = FILM as Film, C = compile(film, TIME as unknown as Timeline), bad: string[] = [...C.errors], warn: string[] = [], SOUNDS = "static buzz crack rumble fire tune bigblow sour inhale whoosh pop boing plop thud thunder gale flyoff slideup munch sting ding bell glassring smash meow caw crow oink squeak tweet growl achoo snip knock clap stir steps sad tada".split(" ");
const pic = (n: string, w: string) => { if (n && n !== "bald" && !PICS[n]) bad.push(`${w}: no picture "${n}"`); };
for (const [who, t] of Object.entries(C.tracks)) { if (!CAST[who]) bad.push(`no character "${who}"`); for (const k of t) { for (const n of [k.r, k.l, k.on, k.over]) pic(n, who); if (k.wear && !WEAR[k.wear]) bad.push(`${who}: wear=${k.wear}?`); } }
for (const p of C.props) { pic(p.name, "set"); for (const a of p.anims) if (!PROP_ANIMS.includes(a.k)) bad.push(`${p.name}: "${a.k}"?`); }
for (const x of C.fx) if (!FX.includes(x.k) && !SOUNDS.includes(x.k)) bad.push(`fx "${x.k}"?`);
for (const s of C.shots) if (!PLACE_NAMES.includes(s.place.split(":")[0])) bad.push(`in ${s.place}?`);
if (!C.shots.length || C.shots[0].f0 !== 0) bad.push("the first line needs a cam"); if (!film.lines[0].do) bad.push("nobody on stage in the first second");
const secs = C.frames / 30; if (secs > 50 || secs < 18) bad.push(`${secs.toFixed(1)} s long`); else if (secs > 42) warn.push(`${secs.toFixed(1)} s`);
C.shots.forEach((s, i) => { const d = (s.f1 - s.f0) / 30; if (d > 9) warn.push(`shot ${i} (${s.cam}) lasts ${d.toFixed(1)} s`); if (d < 0.7) warn.push(`shot ${i} (${s.cam}) lasts ${d.toFixed(1)} s`); });
let nan = 0, close = 0, touch = new Set<string>();
for (let F = 0; F < C.frames; F += 2) { const s = C.shots.filter((x) => x.f0 <= F).pop()!, L = s.cast.filter((w) => C.tracks[w] && CAST[w]).map((w) => ({ w, st: stateAt(C.tracks[w], F, 1, [], false) })).filter((x) => x.st && !x.st.gone);
  for (const { st } of L) { const j = solvePose(st!.pose, new THREE.Vector3(1, 0, 0)); for (const q of [j.head, j.handR, j.handL, j.kneeR, j.toeL]) if (!isFinite(q.x + q.y + q.z)) nan++; }
  const v = view(s, F, (w) => { const x = L.find((l) => l.w === w); return x ? [x.st!.at[0], x.st!.at[1], 1] : [1, 0, 1]; }, C.fx); for (const { st } of L) if (Math.hypot(v.pos[0] - st!.at[0], v.pos[2] - st!.at[1]) < 1.0 && v.pos[1] < 1.7) close++;
  for (let a = 0; a < L.length; a++) for (let b = a + 1; b < L.length; b++) if (Math.hypot(L[a].st!.at[0] - L[b].st!.at[0], L[a].st!.at[1] - L[b].st!.at[1]) < 0.36) touch.add(`${L[a].w}/${L[b].w} at ${(F / 30).toFixed(1)} s`.replace(/\.\d s/, " s")); }
if (nan) bad.push(`${nan} broken joints`); if (close) warn.push(`lens closer than 1 m in ${close} looks`); if (touch.size) warn.push(`bodies overlap: ${[...touch].slice(0, 4).join(", ")}`);
console.log(`${film.id}: ${secs.toFixed(1)} s, ${C.shots.length} shots, ${C.lines.reduce((n, l) => n + l.words.length, 0)} words. ${warn.length ? "WARN " + warn.join(" | ") + ". " : ""}${bad.length ? "FAIL " + bad.join(" | ") : "PASS"}`);
if (bad.length) process.exit(1);
