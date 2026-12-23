// Oops Ahoy brand art · THE 3D PICTURE: "banner" = both on the sloop; "icon" = the captain's head on flat colour.
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { continueRender, delayRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { buildCharacter, disposeCharacter, type Env } from "../../kit/character/build";
import type { Joints } from "../../kit/character/skeleton";
import { mountWorld } from "./set/world";
import { CAST, captainIcon } from "./acting";
import { banana, peelOnHat } from "./props";
import { BARREL, BANNER_CAM, ICON_CAM, D_SCALE, barrelLid } from "./layout";

/** the icon's ground: flat sea green with one darker wave behind the shoulders */
const ground = (() => { const g = new THREE.Group(), flat = (c: string) => new THREE.MeshBasicMaterial({ color: c, toneMapped: false, fog: false }), wave = new THREE.Shape(); wave.moveTo(-8, -8);
  for (let i = 0; i <= 160; i++) { const x = -8 + i * 0.1; wave.lineTo(x, -0.62 + 0.09 * Math.sin(x * 5)); } wave.lineTo(8, -8);
  const w = new THREE.Mesh(new THREE.ShapeGeometry(wave), flat("#0a8394")); w.position.z = 0.02; g.add(new THREE.Mesh(new THREE.PlaneGeometry(16, 16), flat("#1fbcc4")), w); return g; })();
const T = 40;   // the moment of the sea and the sails
type Kind = "banner" | "icon";
const Inner: React.FC<{ kind: Kind }> = ({ kind }) => {
  const { camera, scene, gl, advance, invalidate } = useThree(), cam = camera as THREE.PerspectiveCamera;
  const W = useMemo(() => { const w = mountWorld(scene, gl);
    for (let i = 0; i < 4; i++) { const b = banana(); b.scale.setScalar(D_SCALE * 0.9); b.position.set(BARREL.at[0] + 0.05 * i, barrelLid() + 0.08 + 0.014 * i, BARREL.at[1] - 0.2 + 0.1 * i); b.rotation.set(Math.PI / 2 - 0.1, 0.25 * (i - 1.5), -1.2 + 0.1 * i); w.ship.deck.add(b); }
    return w; }, [scene, gl]);
  const [handle] = useState(() => delayRender("skies and textures"));
  useEffect(() => { (async () => { try { await W.load(); } catch (e) { console.error(e); }
    advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(handle); }); })(); }, [W, handle, advance]);
  W.float(T);
  const M = W.ship.deck.matrixWorld, at = (p: readonly [number, number, number]) => new THREE.Vector3(...p).applyMatrix4(M);
  const hx = CAST.captain.pose.hips, head: [number, number, number] = [hx[0] * D_SCALE, 2.745 * D_SCALE + ICON_CAM.up, hx[2] * D_SCALE];
  const s = kind === "banner" ? BANNER_CAM : { pos: [head[0] + ICON_CAM.dist, head[1] - 0.15, head[2]] as const, target: head, fov: 2 * THREE.MathUtils.radToDeg(Math.atan(ICON_CAM.view / 2 / ICON_CAM.dist)) };
  cam.position.copy(at(s.pos)); cam.up.set(0, 1, 0).transformDirection(M); cam.lookAt(at(s.target)); cam.fov = s.fov; cam.near = 0.05; cam.far = 2500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const e = W.update(T, cam, { a: "afternoon" });
  const c = W.chars.worldToLocal(cam.position.clone()), k = new THREE.Vector3(...e.character.key.dir).applyQuaternion(W.chars.getWorldQuaternion(new THREE.Quaternion()).invert());
  const env: Env = { cam: [c.x, c.y, c.z], light: [k.x, k.y, k.z], shadow: e.character.shadow, shadowStrength: e.character.shadowStrength, shadowLength: e.character.shadowLength };
  useLayoutEffect(() => {
    const cap = buildCharacter(kind === "icon" ? captainIcon : CAST.captain.pose, CAST.captain.style, env), sail = buildCharacter(CAST.sailor.pose, CAST.sailor.style, env), J = (o: THREE.Object3D) => o.userData.joints as Joints;
    const peel = peelOnHat(); peel.position.copy(J(cap).head).addScaledVector(J(cap).headAxis, 0.78); peel.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), J(cap).headAxis); peel.rotateZ(-0.06);
    const b = banana(); b.position.copy(J(sail).handL); b.rotation.set(0, Math.PI / 2, 0); b.rotateZ(0.06); b.scale.setScalar(1.05);
    const all = kind === "banner" ? [cap, peel, sail, b] : [cap, peel];
    all.forEach((g) => W.chars.add(g)); W.siteLight(W.chars, e);
    if (kind === "icon") {   // only the captain stays: everything outside his group is hidden, and a flat sea-green card stands behind him
      const keep = new Set<THREE.Object3D>(); W.chars.traverse((o) => keep.add(o)); W.chars.traverseAncestors((o) => keep.add(o));
      scene.traverse((o) => { if (!keep.has(o) && !(o as THREE.Light).isLight) o.visible = false; }); W.chars.add(ground);
      ground.position.set(CAST.captain.pose.hips[0] - 3, 2.745, CAST.captain.pose.hips[2]); ground.rotation.y = Math.PI / 2;
    }
    invalidate();
    return () => { all.concat(ground).forEach((g) => W.chars.remove(g)); [cap, sail].forEach(disposeCharacter); };
  });
  return null;
};
export const Scene: React.FC<{ kind: Kind; width: number; height: number }> = ({ kind, width, height }) => (
  <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, stencil: false }} camera={{ fov: 46, near: 0.05, far: 2500 }}><Inner kind={kind} /></ThreeCanvas>
);
