// Kela Ashubh · THE FILM: five shots on the kit's sloop. Same frame order as the kit's example: ship floats → camera rides on it → light and sea → characters and props.
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { buildCharacter, disposeCharacter, type Env } from "../../kit/character/build";
import type { Joints } from "../../kit/character/skeleton";
import { mountWorld } from "./set/world";
import { CAST, left, peelAt } from "./acting";
import { banana, peeled, peel, stars, dust } from "./props";
import { cam as shot, WIDTH, HEIGHT, LINES, B, BARREL, D_SCALE, barrelLid } from "./layout";

const Inner: React.FC = () => {
  const F = useCurrentFrame(), { camera, scene, gl, advance, invalidate } = useThree(), cam = camera as THREE.PerspectiveCamera;
  const W = useMemo(() => { const w = mountWorld(scene, gl);
    for (let i = 0; i < 4; i++) { const b = banana(); b.scale.setScalar(D_SCALE * 0.85); b.position.set(BARREL.at[0] + 0.05 * i, barrelLid() + 0.07 + 0.012 * i, BARREL.at[1] - 0.2 + 0.1 * i); b.rotation.set(Math.PI / 2 - 0.1, 0.25 * (i - 1.5), -1.2 + 0.1 * i); w.ship.deck.add(b); }
    return w; }, [scene, gl]);
  const [handle] = useState(() => delayRender("skies and textures"));
  useEffect(() => { (async () => { try { await W.load(); } catch (e) { console.error(e); }
    advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(handle); }); })(); }, [W, handle, advance]);
  W.float(F);
  const s = shot(F), M = W.ship.deck.matrixWorld, cp = new THREE.Vector3(...s.pos).applyMatrix4(M), tp = new THREE.Vector3(...s.target).applyMatrix4(M);
  const fwd = tp.clone().sub(cp).normalize(), up = new THREE.Vector3(0, 1, 0).applyAxisAngle(fwd, THREE.MathUtils.degToRad(s.roll));
  cam.position.copy(cp); cam.up.copy(up); cam.lookAt(tp); cam.fov = s.fov; cam.near = 0.05; cam.far = 2500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const e = W.update(F, cam, { a: "afternoon" });
  const c = W.chars.worldToLocal(cam.position.clone()), k = new THREE.Vector3(...e.character.key.dir).applyQuaternion(W.chars.getWorldQuaternion(new THREE.Quaternion()).invert());
  const env: Env = { cam: [c.x, c.y, c.z], light: [k.x, k.y, k.z], shadow: e.character.shadow, shadowStrength: e.character.shadowStrength, shadowLength: e.character.shadowLength };
  useLayoutEffect(() => {
    const cs = CAST.map((x) => buildCharacter(x.pose(F), x.style, env)), all: THREE.Object3D[] = [...cs], cap = cs[0].userData.joints as Joints, sail = cs[1].userData.joints as Joints;
    if (F < B.toss + 1) {   // the banana stands in his left hand, its curve in the picture plane
      const b = F < B.cutC ? banana() : peeled(left(F)); b.position.copy(sail.handL); b.rotation.set(0, F < B.cutC ? Math.PI / 2 : -Math.PI / 2, 0); b.rotateZ(F < B.cutC ? 0.1 + 0.05 * Math.sin(F * 0.35) : 0.12); b.scale.setScalar(F < B.cutC ? 1.12 : 1); all.push(b); }
    const pl = peelAt(F); if (pl) { const o = peel(); o.position.set(...pl.p); o.rotation.set(pl.air ? pl.spin : 0, 0.3, pl.air ? pl.spin * 0.4 : 0); all.push(o); }
    const a = F - B.impact; if (a > 0) { const d = dust(a); d.position.set(cap.spine(0).p.x, 0, cap.spine(0).p.z); all.push(d); }
    if (a > 6 && F < B.say + 6) { const st = stars(a, Math.min(1, (a - 6) / 5) * Math.min(1, (B.say + 6 - F) / 5)); st.position.copy(cap.head).add(new THREE.Vector3(0, 0.95, 0)); all.push(st); }
    all.forEach((g) => W.chars.add(g)); W.siteLight(W.chars, e); invalidate();
    return () => { all.forEach((g) => W.chars.remove(g)); cs.forEach(disposeCharacter); all.slice(cs.length).forEach((o) => o.traverse((m) => { if ((m as THREE.Mesh).isMesh) { (m as THREE.Mesh).geometry.dispose(); ((m as THREE.Mesh).material as THREE.Material).dispose(); } })); };
  });
  return null;
};

/** Hindi captions: a phrase at a time, the spoken word in yellow; the crash gets its own word */
type Cue = { t: string; f0: number; f1: number };
const ENDS = [[3, 7, 10], [2, 4], [3, 6, 8], [1, 4, 5]];   // caption breaks, by sense
const CHUNKS: Cue[][] = LINES.flatMap((l, i) => ENDS[i].map((e, j) => l.slice(j ? ENDS[i][j - 1] : 0, e)));
const Captions: React.FC = () => {
  const F = useCurrentFrame(), [h] = useState(() => delayRender("caption font"));
  useEffect(() => { const f = new FontFace("Hindi", `url(${staticFile("fonts/NotoSerifDevanagari-Variable.ttf")})`, { weight: "100 900" }); f.load().then((x) => { (document.fonts as unknown as { add: (f: FontFace) => void }).add(x); continueRender(h); }); }, [h]);
  const i = CHUNKS.findIndex((c, j) => F >= c[0].f0 - 2 && F < Math.min(c[c.length - 1].f1 + 8, CHUNKS[j + 1] ? CHUNKS[j + 1][0].f0 - 2 : 1e9)), a = F - B.impact;
  const base: React.CSSProperties = { fontFamily: "Hindi", fontWeight: 900, WebkitTextStroke: "14px #1a1010", paintOrder: "stroke", display: "inline-block" };
  if (a >= 0 && a < 24) return <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 430 }}><span style={{ ...base, fontSize: 170, color: "#ff4b2e", transform: `rotate(-6deg) scale(${a < 3 ? 0.6 + 0.2 * a : 1.06 - 0.002 * a})` }}>धड़ाम!</span></AbsoluteFill>;
  if (i < 0) return null;
  return <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 430 }}><div style={{ maxWidth: 960, textAlign: "center", fontSize: i === CHUNKS.length - 1 ? 150 : 92, lineHeight: 1.35 }}>
    {CHUNKS[i].map((w, j) => <span key={j} style={{ ...base, color: F >= w.f0 && F < w.f1 + 2 ? "#ffd23a" : "#ffffff", margin: "0 12px" }}>{w.t}</span>)}</div></AbsoluteFill>;
};
export const Film: React.FC<{ captions?: boolean }> = ({ captions = true }) => (
  <AbsoluteFill style={{ backgroundColor: "#cfe3f2" }}>
    <ThreeCanvas width={WIDTH} height={HEIGHT} shadows gl={{ antialias: true, stencil: false }} camera={{ fov: 50, near: 0.05, far: 2500 }}><Inner /></ThreeCanvas>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 70% at 50% 48%, rgba(0,0,0,0) 62%, rgba(40,20,10,0.24) 100%)" }} />
    {captions && <Captions />}
  </AbsoluteFill>
);
