// Oops Ahoy engine · the few solid 3D props: music notes, puffs, lightning (everything else is a picture prop, pictures.ts).
import * as THREE from "three";
import { paintMat, inkMat, INK } from "../../kit/character/paint";
import type { V3 } from "../../kit/character/skeleton";
const L: V3 = [0.55, 0.62, -0.56], K = 0.034;
const pm = (color: string, shade: V3 = [0.8, 0.68, 0.66], sheen = 0.35) => paintMat({ color, shade, bright: 0.06, rim: 0.12, sheen, paint: 1, light: L, side: THREE.DoubleSide });
const ink = () => inkMat(INK, THREE.BackSide);
const at = (m: THREE.Object3D, p: V3, r: V3 = [0, 0, 0]) => { m.position.set(...p); m.rotation.set(...r); return m; };
/** inked ellipsoid */
export const ball = (c: string, s: V3, p: V3, r: V3 = [0, 0, 0]) => { const g = new THREE.Group(), geo = new THREE.SphereGeometry(1, 24, 18), a = new THREE.Mesh(geo, pm(c)), b = new THREE.Mesh(geo, ink()); a.scale.set(...s); b.scale.set(s[0] + K, s[1] + K, s[2] + K); g.add(a, b); return at(g, p, r); };
/** inked cylinder */
const rod = (c: string, r0: number, r1: number, h: number, p: V3, r: V3 = [0, 0, 0]) => { const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, h, 24), pm(c)), new THREE.Mesh(new THREE.CylinderGeometry(r1 + K, r0 + K, h + 2 * K, 24), ink())); return at(g, p, r); };
/** inked flat cut-out in the picture plane (faces +x, the camera) */
const cut = (c: string, sh: THREE.Shape, depth = 0.08) => { const g = new THREE.Group(), o = { depth, bevelEnabled: false, curveSegments: 20 }, a = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, o), pm(c)), b = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: depth * 0.5, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.045, bevelSegments: 2, curveSegments: 20 }), inkMat(INK, THREE.DoubleSide)); b.position.z = -0.03; g.add(a, b); g.rotation.y = Math.PI / 2; const o2 = new THREE.Group(); o2.add(g); return o2; };

const NOTE = ["#FFD21A", "#35D0C8", "#FF6FA0"];
/** eighth note, ~0.55 D tall */
export function note(c: number): THREE.Group { const s = new THREE.Shape(); s.absellipse(-0.1, -0.2, 0.135, 0.1, 0, 2 * Math.PI, false, 0.35);
  const st = new THREE.Shape(); st.moveTo(-0.035, -0.17); st.lineTo(0.03, -0.17); st.lineTo(0.03, 0.12); st.bezierCurveTo(0.06, 0.04, 0.2, 0.05, 0.17, -0.12); st.bezierCurveTo(0.3, 0.08, 0.08, 0.14, 0.03, 0.34); st.lineTo(-0.035, 0.34);
  const g = new THREE.Group(); g.add(cut(NOTE[c], s), cut(NOTE[c], st)); return g; }
/** lightning far behind the ship (metres; a flat zigzag that faces the bow) */
export function bolt(): THREE.Group { const s = new THREE.Shape(), g = new THREE.Group(); ([[0, 60], [9, 60], [1, 36], [9, 38], [-7, 2], [-2, 27], [-10, 25]] as [number, number][]).forEach((p, i) => (i ? s.lineTo(...p) : s.moveTo(...p)));
  for (const [c, k, x] of [["#8FB4FF", 1.16, -1], ["#FFFDEB", 1, 0]] as const) { const m = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide, fog: false, toneMapped: false })); m.scale.set(k * 1.05, k, 1); m.position.z = x; g.add(m); } g.rotation.y = Math.PI / 2; return g; }
