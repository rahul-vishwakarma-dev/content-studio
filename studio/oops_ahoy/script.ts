// Oops Ahoy engine · a film is data (film.json + timeline.json); this file turns it into shots, tracks, props and effects. sound.py reads the same words.
//
// film.json: { id, title, lines: [ { who, text, gap?, cam?, hr?, bg?, do?, set?, fx? } ] }
//   cam   a new shot: "<preset>[:who|:z]"  wide all two mid:who close:who low:who sky mast top deck:<z>   (+out = pull back instead of pushing in, +fast)
//   in    ship (the default) or a place of set/places.ts, e.g. "snow", "hall:red"; stays until the next `in`
//   hr    day | storm | dawn | night | red | calm(=day with a flat sea).   Without a cut the light blends.
//   do    { "captain": "L hips angry r=banana" , "sailor@3": "panic shock" }   @n = at the n-th word (0 = the first; -1 = the last)
//         tokens: a place (SLOTS) stands there · >place walks there · an action (acting.ts) · a face · r= l= on= over= a picture prop ("0" = nothing) · wear= another style · bye = leaves
//         a shot whose `do` names places contains exactly those characters; otherwise the cast of the shot before stays.
//   set   ["banana z=.4 x=1.6 y=0 s=1 drop@3 out@5"]   picture props on the deck; a cut with `set` clears the old ones ("-" = only clear)
//   fx    ["bolt@-1", "shake@2", "breeze", "notes:who", "splash", "poof:z", "spark:z", "bang"]
import { SLOTS } from "./layout";
export type W = { t: string; f0: number; f1: number };
export type Line = { who: string; text: string; gap?: number; cam?: string; in?: string; hr?: string; bg?: string; do?: Record<string, string>; set?: string[]; fx?: string[] };
export type Film = { id: string; title: string; lines: Line[] };
export type Timeline = { frames: number; lines: { who: string; words: W[] }[] };
export type Key = { f: number; cut: boolean; act: string; face: string; at: [number, number]; walk: boolean; r: string; l: string; on: string; over: string; wear: string };
export type Shot = { f0: number; f1: number; cam: string; cast: string[]; bg: string; place: string };
export type Prop = { name: string; f0: number; f1: number; x: number; y: number; z: number; s: number; r: number; flip: boolean; anims: { k: string; f: number }[] };
export type Fx = { k: string; arg: string; f: number };
export type Hr = { f: number; to: string; cut: boolean };
import { ACTIONS, FACES } from "./acting";

const split = (s: string): [string, number] => { const [a, b] = s.split("@"); return [a, b === undefined ? 0 : Number(b)]; };
export function compile(film: Film, T: Timeline) {
  const shots: Shot[] = [], tracks: Record<string, Key[]> = {}, props: Prop[] = [], fx: Fx[] = [], hrs: Hr[] = [], errors: string[] = [];
  let cast: string[] = [], live: Prop[] = [], bg = "", place = "ship";
  film.lines.forEach((l, i) => {
    const ws = T.lines[i].words, start = i === 0 ? 0 : Math.min(ws[0].f0 - 2, ws[0].f0 - Math.round((l.gap ?? 0.15) * 30 * 0.6)), at = (n: number) => (n === 0 ? start : (ws.at(n) ?? ws[ws.length - 1]).f0);
    const cut = !!l.cam;
    if (cut) { const named = Object.entries(l.do ?? {}).filter(([k, v]) => !k.includes("@") && v.split(" ").some((t) => t in SLOTS)).map(([k]) => k); if (named.length) cast = named;
      if (shots.length) shots[shots.length - 1].f1 = start; if (l.bg !== undefined) bg = l.bg; if (l.in) place = l.in; shots.push({ f0: start, f1: T.frames, cam: l.cam!, cast: [...cast], bg, place });
      if (l.set) { live.forEach((p) => { p.f1 = Math.min(p.f1, start); }); live = []; } }
    if (l.hr) hrs.push({ f: start, to: l.hr, cut });
    const done = new Set<string>();
    for (const [key, spec] of Object.entries(l.do ?? {})) {
      const [who, n] = split(key), f = at(n), tr = (tracks[who] ??= []), p = tr[tr.length - 1], k: Key = p ? { ...p, f, cut: cut && n === 0, walk: false } : { f, cut: true, act: "idle", face: "flat", at: SLOTS.C, walk: false, r: "", l: "", on: "", over: "", wear: "" };
      if (cut && n === 0) { k.r = k.l = k.over = ""; }
      for (const t of spec.split(" ").filter(Boolean)) {
        const eq = t.match(/^(r|l|on|over|wear)=(.*)$/);
        if (eq) (k as unknown as Record<string, string>)[eq[1]] = eq[2] === "0" ? "" : eq[2];
        else if (t in SLOTS) k.at = SLOTS[t]; else if (t[0] === ">" && t.slice(1) in SLOTS) { k.at = SLOTS[t.slice(1)]; k.walk = true; }
        else if (t in ACTIONS) k.act = t; else if (t in FACES) k.face = t;
        else errors.push(`line ${i}: "${t}" is not a place, action or face (${key})`);
      }
      const sh = shots[shots.length - 1]; if (sh && !sh.cast.includes(who)) { sh.cast.push(who); cast.push(who); if (!cut) k.cut = true; }
      tr.push(k); done.add(who);
    }
    if (cut) for (const who of cast) if (!done.has(who) && tracks[who]) { const p = tracks[who][tracks[who].length - 1]; tracks[who].push({ ...p, f: start, cut: true, walk: false }); }
    for (const s of l.set ?? []) { if (s === "-") continue; const [name, ...ts] = s.split(" "), p: Prop = { name, f0: start, f1: 1e9, x: 1.5, y: 0, z: 0, s: 1, r: 0, flip: false, anims: [] };
      for (const t of ts) { const m = t.match(/^([xyzsr])=(-?[\d.]+)$/); if (m) { (p as unknown as Record<string, number>)[m[1]] = Number(m[2]); continue; } if (t === "flip") { p.flip = true; continue; }
        const [k, n] = split(t); if (k === "at") p.f0 = at(n); else p.anims.push({ k, f: at(n) }); }
      const first = p.anims.find((a) => ["drop", "pop", "rise", "inL", "inR"].includes(a.k)); if (first) p.f0 = first.f; props.push(p); live.push(p); }
    for (const s of l.fx ?? []) { const [a, n] = split(s), [k, arg = ""] = a.split(":"); fx.push({ k, arg, f: at(n) }); }
  });
  for (const t of Object.values(tracks)) t.sort((a, b) => a.f - b.f);
  return { frames: T.frames, shots, tracks, props, fx, hrs, errors, lines: film.lines.map((l, i) => ({ who: l.who, words: T.lines[i].words })) };
}
export type Compiled = ReturnType<typeof compile>;
