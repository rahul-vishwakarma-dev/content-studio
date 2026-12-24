// Oops Ahoy engine · THE FILM: draws film.json on the clock of timeline.json. Frame order: ship floats, camera rides on it, light and sea, then characters and props.
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { buildCharacter, disposeCharacter, type Env, type Style3 } from "../../kit/character/build";
import type { Joints } from "../../kit/character/skeleton";
import { blobTex } from "../../kit/character/paint";
import { mountWorld } from "./set/world";
import { CAST, WEAR } from "./cast";
import { stateAt } from "./acting";
import { PICS, svgOf } from "./pictures";
import { note, bolt, ball } from "./props";
import { view, mood, propAt } from "./stage";
import { INSIDE } from "./set/places";
import { WIDTH, HEIGHT, D_SCALE, m2D } from "./layout";
import { compile, type Film as FilmData, type Timeline, type W as Word } from "./script";
import FILM from "./film.json";
import TIME from "./timeline.json";
// where the joints of a smaller or bigger character really are: the kit scales the drawing from the feet, not the joints
const sized = (ch: THREE.Object3D): Joints => {
  const j = ch.userData.joints as Joints, q = ch.userData.size as { k: number; pivot: number[] } | undefined; if (!q) return j;
  const o = new THREE.Vector3(...(q.pivot as [number, number, number]));
  return Object.fromEntries(Object.entries(j).map(([k, v]) => [k, v instanceof THREE.Vector3 && !k.endsWith("Axis") ? v.clone().sub(o).multiplyScalar(q.k).add(o) : v])) as unknown as Joints;
};
const GLOW = ["xmastree", "aurora", "stars", "zap", "flames", "trashfire", "sunflare", "hairfire", "halo", "notes", "earth"];   // they shine: the night does not make them dark
const GLASSES = ["specs", "shades", "velvetmask", "ironmask", "maxmask"];   // worn on the face, in front of the nose
export const C = compile(FILM as FilmData, TIME as unknown as Timeline);
if (C.errors.length) throw new Error(C.errors.join("\n"));

// ---------- picture props ----------
const used = new Set<string>(["tail", "splash", "stars"]);
for (const p of C.props) used.add(p.name); for (const t of Object.values(C.tracks)) for (const k of t) for (const n of [k.r, k.l, k.on, k.over]) if (n) used.add(n);
for (const w of Object.keys(C.tracks)) if (CAST[w].hat) used.add(CAST[w].hat!); for (const s of C.shots) if (s.bg) used.add(s.bg);
const MATS: Record<string, THREE.MeshBasicMaterial> = {}, PLANE = new THREE.PlaneGeometry(1, 1);
const loadPics = () => Promise.all([...used].map((n) => new Promise<void>((ok, bad) => { if (!PICS[n]) return bad(new Error(`no picture "${n}"`)); const im = new Image(), big = PICS[n][0] > 2.5 ? 1024 : 512; im.onload = () => {
  const c = document.createElement("canvas"); c.width = c.height = big; c.getContext("2d")!.drawImage(im, 0, 0, big, big); const x = new THREE.CanvasTexture(c); x.colorSpace = THREE.SRGBColorSpace; x.anisotropy = 8; x.generateMipmaps = true;
  MATS[n] = new THREE.MeshBasicMaterial({ map: x, transparent: true, alphaTest: 0.35, side: THREE.DoubleSide, toneMapped: false }); ok(); }; im.onerror = () => bad(new Error(n)); im.src = `data:image/svg+xml,${encodeURIComponent(svgOf(n, big))}`; })));
/** a card held at its grip point; faces the bow. The drawing has a margin of 12 % on each side */
const card = (n: string, s = 1, roll = 0, flip = false): THREE.Group => { const g = new THREE.Group(), [h, gx, gy] = PICS[n], m = new THREE.Mesh(PLANE, MATS[n]), k = h * s * 1.24; m.scale.set(flip ? -k : k, k, 1);
  m.position.set((((50 - gx) * h * s) / 100) * (flip ? -1 : 1), ((gy - 50) * h * s) / 100, 0); const t = new THREE.Group(); t.add(m); t.rotation.z = roll; g.add(t); g.rotation.y = Math.PI / 2; return g; };
let BLOB: THREE.MeshBasicMaterial | null = null;
const blob = (w: number) => { BLOB ??= new THREE.MeshBasicMaterial({ map: blobTex(), color: "#2e2a58", transparent: true, opacity: 0.36, depthWrite: false, toneMapped: false }); const m = new THREE.Mesh(PLANE, BLOB); m.rotation.set(-Math.PI / 2, 0, 0); m.scale.set(w * 0.6, w, 1); m.position.y = 0.045; return m; };
const hash = (s: string) => [...s].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 97, 7);

const Inner: React.FC<{ F: number }> = ({ F }) => {
  const { camera, scene, gl, advance, invalidate } = useThree(), cam = camera as THREE.PerspectiveCamera;
  const W = useMemo(() => { const w = mountWorld(scene, gl), b = bolt(); w.root.add(b); return { ...w, bolt: b }; }, [scene, gl]);
  const [handle] = useState(() => delayRender("skies and textures")), [ready, setReady] = useState(false);
  useEffect(() => { (async () => { await Promise.all([W.load(), loadPics()]); setReady(true);
    requestAnimationFrame(() => { advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(handle); }); }); })(); }, [W, handle, advance]);
  const shot = C.shots.filter((s) => s.f0 <= F).pop()!, md = mood(C, F), line = C.lines.find((l) => F >= l.words[0].f0 && F < l.words[l.words.length - 1].f1);
  const live = shot.cast.map((id) => ({ id, st: stateAt(C.tracks[id], F, hash(id) * 0.37, line?.words ?? [], line?.who === id) })).filter((x) => x.st && !x.st.gone) as { id: string; st: NonNullable<ReturnType<typeof stateAt>> }[];
  const where = (who: string): [number, number, number] => { const x = live.find((l) => l.id === who); return x ? [x.st.at[0], x.st.at[1], CAST[who].style.size ?? 1] : [1, 0, 1]; };
  W.float(F, md.swell); const base = W.go(shot.place);
  const s = view(shot, F, where, C.fx), M = base.matrixWorld, cp = new THREE.Vector3(...s.pos).applyMatrix4(M), tp = new THREE.Vector3(...s.target).applyMatrix4(M);
  const fwd = tp.clone().sub(cp).normalize(), up = new THREE.Vector3(0, 1, 0).applyAxisAngle(fwd, THREE.MathUtils.degToRad(s.roll));
  cam.position.copy(cp); cam.up.copy(up); cam.lookAt(tp); cam.fov = s.fov; cam.near = 0.05; cam.far = 2500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  W.foamOn.v = md.swell > 0.3; const e = W.update(F, cam, md.mix);
  const hit = C.fx.findIndex((b) => b.k === "bolt" && F >= b.f && F < b.f + 7 && F - b.f !== 3); W.bolt.visible = hit >= 0; W.bolt.position.set(-150, 0, [38, -42, 30][Math.max(0, hit) % 3]);
  const c = W.chars.worldToLocal(cam.position.clone()), k = new THREE.Vector3(...e.character.key.dir).applyQuaternion(W.chars.getWorldQuaternion(new THREE.Quaternion()).invert());
  const env: Env = { cam: [c.x, c.y, c.z], light: [k.x, k.y, k.z], shadow: e.character.shadow, shadowStrength: e.character.shadowStrength, shadowLength: e.character.shadowLength };
  useLayoutEffect(() => {
    if (!ready) return;
    const tint = new THREE.Color("#ffffff").lerp(new THREE.Color("#a9b6d6"), e.night); Object.entries(MATS).forEach(([n, m]) => m.color.set("#ffffff").lerp(tint, GLOW.includes(n) ? 0.25 : 1));
    const all: THREE.Object3D[] = [], cs: THREE.Object3D[] = [], own: THREE.Object3D[] = [], put = (o: THREE.Object3D, p: THREE.Vector3 | [number, number, number], to?: THREE.Object3D) => { if (Array.isArray(p)) o.position.set(...p); else o.position.copy(p); (to ?? { add: (x: THREE.Object3D) => all.push(x) }).add(o); return o; };
    if (shot.bg && shot.place === "ship") { const far = shot.bg === "harbour" ? 3 : 2; put(card(shot.bg, far), [m2D(-34), m2D(-0.6), 0]); }
    for (const { id, st } of live) {
      const base: Style3 = st.key.wear ? WEAR[st.key.wear] : CAST[id].style, ch = buildCharacter(st.pose, { ...base, width: (base.width ?? 1) * st.girth }, env), j = sized(ch), g = new THREE.Group(); g.add(ch); cs.push(ch);
      const d = c.clone().sub(j.head), n = d.length(), dir = d.normalize(), z = base.size ?? 1, kc = 1 - (0.42 * z) / n;
      const crown = (u: number) => j.head.clone().addScaledVector(dir, 0.42 * z).addScaledVector(j.headAxis, u * kc * z), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), j.headAxis);
      const wearing = (name: string, u: number) => {
        const h = new THREE.Group(), on = GLASSES.includes(name), near = 1 - (1.05 * z) / n; h.quaternion.copy(q);
        if (on) { h.add(card(name, z * near)); put(h, j.head.clone().addScaledVector(dir, 1.05 * z).addScaledVector(j.headAxis, (name.endsWith("mask") ? 0.02 : 0.1) * near * z), g); }   // over the eyes, clear of the round face
        else { h.add(card(name, z)); put(h, crown(u).addScaledVector(dir, 0.1), g); }
      };
      if (CAST[id].hat && !st.key.wear && st.key.on !== "bald") wearing(CAST[id].hat!, 0.26);
      if (st.key.on && st.key.on !== "bald") wearing(st.key.on, st.key.on === "bandage" ? 0.24 : CAST[id].hat || base.hat ? 0.62 : 0.34);
      if (st.key.over && shot.cam.startsWith("close")) put(card(st.key.over, 0.7, 0.08 * Math.sin(F * 0.2)), crown(0.5).addScaledVector(dir, 0.45).add(new THREE.Vector3(0, 0.05 * Math.sin(F * 0.25), -0.56 * z)), g);   // beside the head: above it would be out of the frame
      else if (st.key.over) put(card(st.key.over, 1, 0.08 * Math.sin(F * 0.2)), crown(CAST[id].hat || base.hat ? 1.05 : 0.8).add(new THREE.Vector3(0.1, 0.05 * Math.sin(F * 0.25), 0)), g);
      const sway = 0.07 * Math.sin(F * 0.31 + hash(id)); if (st.key.r) put(card(st.key.r, 1, sway), j.handR.clone().add(new THREE.Vector3(0.22, 0, 0)), g); if (st.key.l) put(card(st.key.l, 1, -sway), j.handL.clone().add(new THREE.Vector3(0.22, 0, 0)), g);
      if (id === "mermaid") put(card("tail", 1.15, 0.1 * Math.sin(F * 0.18)), [st.pose.hips[0] + 0.45, st.pose.hips[1] + 0.12, st.pose.hips[2]], g);
      if (st.roll) { const h = st.pose.hips, o = new THREE.Group(); g.position.set(-h[0], -h[1] - 0.6, -h[2]); const r = new THREE.Group(); r.add(g); r.rotation.x = st.roll; r.position.set(h[0], h[1] + 0.6, h[2]); o.add(r); all.push(o); } else all.push(g);
      if (st.key.face === "whistling") for (let i = 0; i < 5; i++) { const t = ((F + 100 - st.key.f) % 13) + i * 13, qn = t / 60; if (t > 60 || F - st.key.f < t - 9) continue; const nt = note(i % 3); own.push(nt); nt.rotation.x = 0.3 * Math.sin(t * 0.2 + i); nt.scale.setScalar(Math.min(1, t / 5 + 0.25) * Math.min(1, (60 - t) / 8) * 1.1); put(nt, [j.head.x + 0.8, j.head.y - 0.1 + 1.4 * qn, j.head.z + (st.at[1] >= 0 ? 1 : -1) * (0.5 + 0.7 * Math.sqrt(qn)) + 0.12 * Math.sin(t * 0.25)]); }
    }
    for (const p of C.props) { const a = propAt(p, F); if (!a) continue; put(card(p.name, a.s, a.r, p.flip), a.p); if (p.y < 0.05 && p.x > -4 && a.p[1] > -0.2 && a.p[1] < 1.2) put(blob(PICS[p.name][0] * a.s * 1.1), [a.p[0] - 0.05, 0.045, a.p[2]]); }
    for (const x of C.fx) { const t = F - x.f; if (t < 0) continue; const w = x.arg && isNaN(Number(x.arg)) ? where(x.arg) : [1.3, Number(x.arg) || 0, 1];
      if (x.k === "poof" && t < 16) for (let i = 0; i < 9; i++) { const a = (i / 9) * 2 * Math.PI, r = 1.3 * (1 - Math.exp(-t / 4)), b = ball(i % 2 ? "#FFFFFF" : "#E6EEF8", [0.42, 0.42, 0.42], [0, 0, 0]); own.push(b); b.scale.setScalar(Math.max(0.01, (1 - t / 16) * (0.8 + 0.4 * (i % 3) * 0.5))); put(b, [m2D(w[0]) + 0.9, 1.7 + r * Math.sin(a), m2D(w[1]) + r * Math.cos(a) * 0.8]); }
      if (x.k === "splash" && t < 22) put(card("splash", 1.4 * Math.sin((Math.PI * Math.min(t + 3, 22)) / 22)), [m2D(w[0]) + 0.6, 0, m2D(w[1])]);
      if (x.k === "spark" && t < 26) for (let i = 0; i < 3; i++) put(card("stars", 0.8 + 0.3 * Math.sin(t * 0.6 + i * 2)), [m2D(w[0]) + 0.8, 3.0 + 0.4 * Math.sin(i * 2 + t * 0.1), m2D(w[1]) + (i - 1) * 0.9]); }
    all.forEach((g) => W.chars.add(g)); W.siteLight(W.chars, e); invalidate();
    return () => { all.forEach((g) => W.chars.remove(g)); cs.forEach(disposeCharacter); own.forEach((o) => o.traverse((m) => { if ((m as THREE.Mesh).isMesh) { (m as THREE.Mesh).geometry.dispose(); ((m as THREE.Mesh).material as THREE.Material).dispose(); } })); };
  });
  return null;
};

// ---------- weather and hits drawn over the picture ----------
const rnd = (i: number, j: number) => { const v = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return v - Math.floor(v); };
const Over: React.FC<{ F: number }> = ({ F }) => {
  const md = mood(C, F), out: React.ReactNode[] = []; let flash = 0, bang = -1;
  const roof = INSIDE.includes((C.shots.filter((s) => s.f0 <= F).pop()?.place ?? "ship").split(":")[0]);
  if (md.rain && !roof) for (let i = 0; i < 70; i++) { const p = (F * 0.09 + rnd(i, 1)) % 1, x = -300 + 1500 * rnd(i, 2) + 460 * p, y = -200 + 2300 * p; out.push(<line key={`r${i}`} x1={x} y1={y} x2={x + 26} y2={y + 120} stroke="#e4eefc" strokeOpacity={0.5} strokeWidth={3 + 2 * rnd(i, 3)} strokeLinecap="round" />); }
  const windy = C.fx.some((x) => x.k === "wind" && F >= x.f && F < x.f + 45);
  if ((md.rain && !roof) || windy) for (let i = 0; i < 9; i++) { const p = (F * 0.055 + rnd(i, 4)) % 1, y = 140 + 190 * i + 40 * Math.sin(i), x = -700 + 2300 * p, l = 420 + 260 * rnd(i, 5); out.push(<path key={`w${i}`} d={`M ${x} ${y} q ${l * 0.3} -46 ${l * 0.55} 0 t ${l * 0.45} 0`} fill="none" stroke="#ffffff" strokeOpacity={0.75} strokeWidth={8} strokeLinecap="round" />); }
  for (const x of C.fx) { const t = F - x.f; if (t < 0) continue;
    if (x.k === "breeze" && t < 26) { const d = "M -80 560 C 200 480 380 640 560 600 C 760 560 760 400 640 400 C 540 400 540 560 700 580 C 860 600 980 520 1180 540"; for (const [col, w] of [["#1a101055", 20], ["#ffffff", 11]] as const) out.push(<path key={`b${x.f}${w}`} d={d} pathLength={1} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round" strokeDasharray="0.34 2" strokeDashoffset={0.36 - 1.4 * (t / 26)} />); }
    if (x.k === "bolt" && t < 5) flash = Math.max(flash, [0.8, 0.35, 0.1, 0.45, 0.2][t]); if (x.k === "flash" && t < 6) flash = Math.max(flash, 0.9 - t * 0.16); if (x.k === "bang" && t < 8) bang = t; }
  if (bang >= 0) { const n = 14, R = 330 * (0.7 + 0.3 * Math.min(1, bang / 2)), pts = Array.from({ length: n * 2 }, (_, i) => { const a = (i / (n * 2)) * 2 * Math.PI, q = (i % 2 ? 0.55 : 1) * R * (0.9 + 0.2 * rnd(i, 8)); return `${540 + q * Math.cos(a)},${790 + q * Math.sin(a) * 0.85}`; }).join(" "); out.push(<polygon key="bang" points={pts} fill="#FFD23A" stroke="#1a1010" strokeWidth={14} strokeLinejoin="round" />, <polygon key="bang2" points={pts} fill="#fff" transform="translate(540 790) scale(.55) translate(-540 -790)" />); }
  return <>{md.darkK > 0 && <AbsoluteFill style={{ background: md.dark, opacity: md.darkK, mixBlendMode: "multiply" }} />}<svg width={WIDTH} height={HEIGHT} style={{ position: "absolute" }}>{out}</svg>{flash > 0 && <AbsoluteFill style={{ background: "#f4f8ff", opacity: flash }} />}</>;
};

/** captions: a phrase at a time, the spoken word in yellow; a character's own words are in that character's colour */
type Cue = { ws: Word[]; who: string };
const CHUNKS: Cue[] = C.lines.flatMap((l) => { const out: Cue[] = []; let cur: Word[] = []; const n = (a: Word[]) => a.map((x) => x.t).join(" ").length;
  l.words.forEach((x, i) => { cur.push(x); const nx = l.words[i + 1]; if (!nx || /[,.!?:]$/.test(x.t) || n([...cur, nx]) > 17) { out.push({ ws: cur, who: l.who }); cur = []; } }); return out; });
const Captions: React.FC<{ F: number }> = ({ F }) => {
  const [h] = useState(() => delayRender("caption font"));
  useEffect(() => { const f = new FontFace("Cap", `url(${staticFile("fonts/Montserrat-Variable.ttf")})`, { weight: "100 900" }); f.load().then((x) => { (document.fonts as unknown as { add: (f: FontFace) => void }).add(x); continueRender(h); }); }, [h]);
  const i = CHUNKS.findIndex((c, j) => F >= (j ? c.ws[0].f0 - 2 : 0) && F < Math.min(c.ws[c.ws.length - 1].f1 + 9, CHUNKS[j + 1] ? CHUNKS[j + 1].ws[0].f0 - 2 : 1e9)); if (i < 0) return null;
  const c = CHUNKS[i], own = CAST[c.who]?.color, pop = Math.min(1, 0.86 + 0.05 * (F - c.ws[0].f0 + 2)) || 1, big = c.ws.length === 1 || !!own;
  return <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 420 }}><div style={{ maxWidth: 940, textAlign: "center", fontSize: big ? 112 : 92, lineHeight: 1.12, transform: `scale(${i ? pop : 1})` }}>
    {c.ws.map((w, j) => <span key={j} style={{ fontFamily: "Cap", fontWeight: 900, letterSpacing: -1, WebkitTextStroke: "18px #1a1010", paintOrder: "stroke", display: "inline-block", margin: "0 13px", color: own ?? (F >= w.f0 && F < w.f1 + 2 ? "#ffd23a" : "#ffffff") }}>{w.t}</span>)}</div></AbsoluteFill>;
};
export const Film: React.FC<{ F: number }> = ({ F }) => (
  <AbsoluteFill style={{ backgroundColor: "#cfe3f2" }}>
    <ThreeCanvas width={WIDTH} height={HEIGHT} shadows gl={{ antialias: true, stencil: false }} camera={{ fov: 50, near: 0.05, far: 2500 }}><Inner F={F} /></ThreeCanvas>
    <Over F={F} />
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 70% at 50% 48%, rgba(0,0,0,0) 62%, rgba(20,20,30,0.24) 100%)" }} />
    <Captions F={F} />
  </AbsoluteFill>
);
