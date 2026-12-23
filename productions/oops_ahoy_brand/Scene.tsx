// Oops Ahoy brand art · THE 3D PICTURE: "banner" = both on the sloop; "icon" = the captain's head alone on a transparent ground.
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { continueRender, delayRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { buildCharacter, disposeCharacter, type Env } from "../../kit/character/build";
import type { Joints } from "../../kit/character/skeleton";
import { mountWorld } from "./set/world";
import { CAST } from "./acting";
import { banana, peelOnHat } from "./props";
import { BARREL, BANNER_CAM, ICON_CAM, D_SCALE, barrelLid } from "./layout";

const T = 40;   // the moment of the sea and the sails
type Kind = "banner" | "icon";
const Inner: React.FC<{ kind: Kind }> = ({ kind }) => {
  const { camera, scene, gl, advance, invalidate } = useThree(), cam = camera as THREE.PerspectiveCamera;
  const W = useMemo(() => { const w = mountWorld(scene, gl);
    for (let i = 0; i < 7; i++) { const b = banana(); b.scale.setScalar(D_SCALE * 0.9); b.position.set(BARREL.at[0] - 0.12 + 0.06 * (i % 4), barrelLid() + 0.07 + 0.022 * i, BARREL.at[1] - 0.24 + 0.075 * i); b.rotation.set(Math.PI / 2 - 0.1, 0.22 * (i - 3), -1.2 + 0.13 * i); w.ship.deck.add(b); }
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
    const cap = buildCharacter(CAST.captain.pose, CAST.captain.style, env), sail = buildCharacter(CAST.sailor.pose, CAST.sailor.style, env), J = (o: THREE.Object3D) => o.userData.joints as Joints;
    const peel = peelOnHat(); peel.position.copy(J(cap).head).addScaledVector(J(cap).headAxis, 0.45); peel.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), J(cap).headAxis); peel.rotateZ(-0.06);
    const b = banana(); b.position.copy(J(sail).handL); b.rotation.set(0, Math.PI / 2, 0); b.rotateZ(0.06); b.scale.setScalar(1.05);
    const all = kind === "banner" ? [cap, peel, sail, b] : [cap, peel];
    all.forEach((g) => W.chars.add(g)); W.siteLight(W.chars, e);
    if (kind === "icon") {   // only the captain stays: everything outside his group is hidden, the ground comes from CSS
      const keep = new Set<THREE.Object3D>(); W.chars.traverse((o) => keep.add(o)); W.chars.traverseAncestors((o) => keep.add(o));
      scene.traverse((o) => { if (!keep.has(o) && !(o as THREE.Light).isLight) o.visible = false; }); scene.background = null; gl.setClearAlpha(0);
    }
    invalidate();
    return () => { all.forEach((g) => W.chars.remove(g)); [cap, sail].forEach(disposeCharacter); };
  });
  return null;
};
export const Scene: React.FC<{ kind: Kind; width: number; height: number }> = ({ kind, width, height }) => (
  <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, stencil: false, alpha: true }} camera={{ fov: 46, near: 0.05, far: 2500 }}><Inner kind={kind} /></ThreeCanvas>
);
