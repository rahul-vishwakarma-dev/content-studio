// Oops Ahoy · NEVER WHISTLE ON A SHIP · THE FILM. Same frame order as the kit's example: ship floats → camera rides on it → light and sea → characters and props.
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { buildCharacter, disposeCharacter, type Env } from "../../kit/character/build";
import type { Joints } from "../../kit/character/skeleton";
import { makeHat } from "../../kit/character/hats";
import { mountWorld } from "./set/world";
import { deckBarrel } from "./set/props";
import { CAPTAIN } from "./cast";
import { cast, notesAt, blown } from "./acting";
import { note, roast, drumstick, ladle, toque, coat, seaweed, bolt } from "./props";
import { cam as shot, storm, swell, BOLTS, WIDTH, HEIGHT, LINES, B, TABLE, D_SCALE, barrelLid, type W as Word } from "./layout";

const Inner: React.FC = () => {
  const F = useCurrentFrame(), { camera, scene, gl, advance, invalidate } = useThree(), cam = camera as THREE.PerspectiveCamera;
  const W = useMemo(() => { const w = mountWorld(scene, gl), table = deckBarrel(TABLE.height, "#b97a38"); table.position.set(TABLE.at[0], 0, TABLE.at[1]); table.rotation.y = 1; w.ship.deck.add(table);
    const b = bolt(); w.root.add(b); return { ...w, table, bolt: b }; }, [scene, gl]);
  const [handle] = useState(() => delayRender("skies and textures"));
  useEffect(() => { (async () => { try { await W.load(); } catch (e) { console.error(e); }
    advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(handle); }); })(); }, [W, handle, advance]);
  W.float(F, swell(F));
  const s = shot(F), M = W.ship.deck.matrixWorld, cp = new THREE.Vector3(...s.pos).applyMatrix4(M), tp = new THREE.Vector3(...s.target).applyMatrix4(M);
  const fwd = tp.clone().sub(cp).normalize(), up = new THREE.Vector3(0, 1, 0).applyAxisAngle(fwd, THREE.MathUtils.degToRad(s.roll));
  cam.position.copy(cp); cam.up.copy(up); cam.lookAt(tp); cam.fov = s.fov; cam.near = 0.05; cam.far = 2500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  W.foamOn.v = F >= B.sky;   // no churned water round a ship that does not move
  const e = W.update(F, cam, F >= B.cook ? { a: "dawn" } : { a: "afternoon", b: "night", k: storm(F) });
  W.table.visible = F >= B.cook;
  const hit = BOLTS.findIndex((b) => F >= b && F < b + 7 && F - b !== 3); W.bolt.visible = hit >= 0; W.bolt.position.set(-150, 0, [38, -42, 30][Math.max(0, hit)]);
  const c = W.chars.worldToLocal(cam.position.clone()), k = new THREE.Vector3(...e.character.key.dir).applyQuaternion(W.chars.getWorldQuaternion(new THREE.Quaternion()).invert());
  const env: Env = { cam: [c.x, c.y, c.z], light: [k.x, k.y, k.z], shadow: e.character.shadow, shadowStrength: e.character.shadowStrength, shadowLength: e.character.shadowLength };
  useLayoutEffect(() => {
    const who = cast(F), cs = who.map((x) => buildCharacter(x.pose, x.style, env)), props: THREE.Object3D[] = [], shared: THREE.Object3D[] = [];
    const J = (id: string) => cs[who.findIndex((x) => x.id === id)]?.userData.joints as Joints | undefined;
    const add = (o: THREE.Object3D, p: THREE.Vector3 | [number, number, number], sc = 1) => { if (Array.isArray(p)) o.position.set(...p); else o.position.copy(p); o.scale.setScalar(sc); props.push(o); return o; };
    /** the point `u` D above the centre of a head (the kit draws heads 0.42 D closer to the lens) */
    const crown = (j: Joints, u: number) => { const d = c.clone().sub(j.head), n = d.length(), t = d.normalize(), kc = 1 - 0.42 / n; return { p: j.head.clone().addScaledVector(t, 0.42).addScaledVector(j.headAxis, u * kc), q: new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), j.headAxis), kc }; };
    for (const n of notesAt(F)) add(note(n.c), n.p, n.s).rotation.x = n.r;
    const hat = blown(F, B.hat, [-0.6, 3.3, -0.9]); if (hat && F < B.cook) { const h = makeHat(CAPTAIN.style.hat!, env.light), g = new THREE.Group(); g.add(h); g.position.set(...hat.p); g.rotation.set(hat.spin, Math.PI / 2, 0); shared.push(g); }
    const co = blown(F, B.coat, [-0.4, 2.0, -1.2]); if (co && F < B.cook) add(coat(), co.p).rotation.x = -co.spin;
    if (F >= B.cook) {
      const ck = J("cook")!, h = crown(ck, 0.33), t = add(toque(), h.p, h.kc * 1.02); t.quaternion.copy(h.q);
      const lid = barrelLid(TABLE.height) / D_SCALE; add(roast(F >= B.stop), [TABLE.at[0] / D_SCALE, lid, TABLE.at[1] / D_SCALE], 1.1);
      if (F < B.stop) add(ladle(), ck.handL).rotation.x = 0.15 + 0.12 * Math.sin(F * 0.3); else if (F < B.again2) add(drumstick(), ck.handR).rotation.x = 0.5;
      const cp2 = J("captain")!, w = crown(cp2, 0.5), sw = add(seaweed(), w.p, w.kc * 1.35); sw.quaternion.copy(w.q);
    }
    const all = [...cs, ...props, ...shared]; all.forEach((g) => W.chars.add(g)); W.siteLight(W.chars, e); invalidate();
    return () => { all.forEach((g) => W.chars.remove(g)); cs.forEach(disposeCharacter); props.forEach((o) => o.traverse((m) => { if ((m as THREE.Mesh).isMesh) { (m as THREE.Mesh).geometry.dispose(); ((m as THREE.Mesh).material as THREE.Material).dispose(); } })); };
  });
  return null;
};

// ---------- weather drawn over the picture ----------
const rnd = (i: number, j: number) => { const v = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return v - Math.floor(v); };
const Weather: React.FC = () => {
  const F = useCurrentFrame(), k = F >= B.storm && F < B.cook ? 1 : 0, br = F - B.breeze, out: React.ReactNode[] = [];
  if (br >= 0 && br < 26) { const q = br / 26, d = "M -80 560 C 200 480 380 640 560 600 C 760 560 760 400 640 400 C 540 400 540 560 700 580 C 860 600 980 520 1180 540";   // one tiny breeze with a curl
    for (const [col, w] of [["#1a101055", 20], ["#ffffff", 11]] as const) out.push(<path key={w} d={d} pathLength={1} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round" strokeDasharray="0.34 2" strokeDashoffset={0.36 - 1.4 * q} />); }
  if (k) { for (let i = 0; i < 70; i++) { const p = (F * 0.09 + rnd(i, 1)) % 1, x = -300 + 1500 * rnd(i, 2) + 460 * p, y = -200 + 2300 * p; out.push(<line key={`r${i}`} x1={x} y1={y} x2={x + 26} y2={y + 120} stroke="#e4eefc" strokeOpacity={0.5} strokeWidth={3 + 2 * rnd(i, 3)} strokeLinecap="round" />); }
    for (let i = 0; i < 9; i++) { const p = ((F - B.storm) * 0.055 + rnd(i, 4)) % 1, y = 140 + 190 * i + 40 * Math.sin(i), x = -700 + 2300 * p, l = 420 + 260 * rnd(i, 5); out.push(<path key={`w${i}`} d={`M ${x} ${y} q ${l * 0.3} -46 ${l * 0.55} 0 t ${l * 0.45} 0`} fill="none" stroke="#ffffff" strokeOpacity={0.75} strokeWidth={8} strokeLinecap="round" />); } }
  const fl = BOLTS.map((b) => [0.8, 0.35, 0.1, 0.45, 0.2][F - b] ?? 0).reduce((a, b) => Math.max(a, b), 0);
  return <><svg width={WIDTH} height={HEIGHT} style={{ position: "absolute" }}>{out}</svg>{fl > 0 && <AbsoluteFill style={{ background: "#f4f8ff", opacity: fl }} />}</>;
};

/** captions: a phrase at a time, the spoken word in yellow; the captain's own words are orange */
type Cue = { ws: Word[]; who: string };
const CHUNKS: Cue[] = LINES.flatMap((l) => { const out: Cue[] = []; let cur: Word[] = []; const n = (a: Word[]) => a.map((x) => x.t).join(" ").length;
  l.words.forEach((x, i) => { cur.push(x); const nx = l.words[i + 1]; if (!nx || /[,.!?:]$/.test(x.t) || n([...cur, nx]) > 17) { out.push({ ws: cur, who: l.who }); cur = []; } }); return out; });
const Captions: React.FC = () => {
  const F = useCurrentFrame(), [h] = useState(() => delayRender("caption font"));
  useEffect(() => { const f = new FontFace("Cap", `url(${staticFile("fonts/Montserrat-Variable.ttf")})`, { weight: "100 900" }); f.load().then((x) => { (document.fonts as unknown as { add: (f: FontFace) => void }).add(x); continueRender(h); }); }, [h]);
  const i = CHUNKS.findIndex((c, j) => F >= c.ws[0].f0 - 2 && F < Math.min(c.ws[c.ws.length - 1].f1 + 9, CHUNKS[j + 1] ? CHUNKS[j + 1].ws[0].f0 - 2 : 1e9)); if (i < 0) return null;
  const c = CHUNKS[i], cap = c.who === "captain", pop = Math.min(1, 0.86 + 0.05 * (F - c.ws[0].f0 + 2)), big = c.ws.length === 1 || cap;
  return <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 420 }}><div style={{ maxWidth: 940, textAlign: "center", fontSize: big ? 118 : 92, lineHeight: 1.12, transform: `scale(${pop})` }}>
    {c.ws.map((w, j) => <span key={j} style={{ fontFamily: "Cap", fontWeight: 900, letterSpacing: -1, WebkitTextStroke: "18px #1a1010", paintOrder: "stroke", display: "inline-block", margin: "0 13px", color: cap ? "#ff9a3a" : F >= w.f0 && F < w.f1 + 2 ? "#ffd23a" : "#ffffff" }}>{w.t}</span>)}</div></AbsoluteFill>;
};
export const Film: React.FC<{ captions?: boolean }> = ({ captions = true }) => (
  <AbsoluteFill style={{ backgroundColor: "#cfe3f2" }}>
    <ThreeCanvas width={WIDTH} height={HEIGHT} shadows gl={{ antialias: true, stencil: false }} camera={{ fov: 50, near: 0.05, far: 2500 }}><Inner /></ThreeCanvas>
    <Weather />
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 70% at 50% 48%, rgba(0,0,0,0) 62%, rgba(20,20,30,0.24) 100%)" }} />
    {captions && <Captions />}
  </AbsoluteFill>
);
