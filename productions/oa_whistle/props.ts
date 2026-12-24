// Oops Ahoy · PROPS in D: music notes, the roast and its bones, drumstick, ladle, the cook's hat, the captain's loose coat, seaweed, lightning.
// Painted and inked with the kit's own character materials.
import * as THREE from "three";
import { paintMat, inkMat, INK } from "../../kit/character/paint";
import type { V3 } from "../../kit/character/skeleton";
const L: V3 = [0.55, 0.62, -0.56], K = 0.034;
const pm = (color: string, shade: V3 = [0.8, 0.68, 0.66], sheen = 0.35) => paintMat({ color, shade, bright: 0.06, rim: 0.12, sheen, paint: 1, light: L, side: THREE.DoubleSide });
const ink = () => inkMat(INK, THREE.BackSide);
const at = (m: THREE.Object3D, p: V3, r: V3 = [0, 0, 0]) => { m.position.set(...p); m.rotation.set(...r); return m; };
/** inked ellipsoid */
const ball = (c: string, s: V3, p: V3, r: V3 = [0, 0, 0]) => { const g = new THREE.Group(), geo = new THREE.SphereGeometry(1, 24, 18), a = new THREE.Mesh(geo, pm(c)), b = new THREE.Mesh(geo, ink()); a.scale.set(...s); b.scale.set(s[0] + K, s[1] + K, s[2] + K); g.add(a, b); return at(g, p, r); };
/** inked cylinder */
const rod = (c: string, r0: number, r1: number, h: number, p: V3, r: V3 = [0, 0, 0]) => { const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, h, 24), pm(c)), new THREE.Mesh(new THREE.CylinderGeometry(r1 + K, r0 + K, h + 2 * K, 24), ink())); return at(g, p, r); };
/** inked flat cut-out in the picture plane (faces +x, the camera) */
const cut = (c: string, sh: THREE.Shape, depth = 0.08) => { const g = new THREE.Group(), o = { depth, bevelEnabled: false, curveSegments: 20 }, a = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, o), pm(c)), b = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: depth * 0.5, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.045, bevelSegments: 2, curveSegments: 20 }), inkMat(INK, THREE.DoubleSide)); b.position.z = -0.03; g.add(a, b); g.rotation.y = Math.PI / 2; const o2 = new THREE.Group(); o2.add(g); return o2; };

const NOTE = ["#FFD21A", "#35D0C8", "#FF6FA0"];
/** eighth note, ~0.55 D tall */
export function note(c: number): THREE.Group { const s = new THREE.Shape(); s.absellipse(-0.1, -0.2, 0.135, 0.1, 0, 2 * Math.PI, false, 0.35);
  const st = new THREE.Shape(); st.moveTo(-0.035, -0.17); st.lineTo(0.03, -0.17); st.lineTo(0.03, 0.12); st.bezierCurveTo(0.06, 0.04, 0.2, 0.05, 0.17, -0.12); st.bezierCurveTo(0.3, 0.08, 0.08, 0.14, 0.03, 0.34); st.lineTo(-0.035, 0.34);
  const g = new THREE.Group(); g.add(cut(NOTE[c], s), cut(NOTE[c], st)); return g; }
/** the roast on its plate; eaten = a bare rib cage. Origin on the barrel lid */
export function roast(eaten: boolean): THREE.Group { const g = new THREE.Group(); g.add(rod("#F4EBDD", 0.5, 0.56, 0.05, [0, 0.04, 0]));
  if (!eaten) { g.add(ball("#D9822B", [0.34, 0.27, 0.42], [0, 0.32, 0.02]), ball("#E09236", [0.15, 0.14, 0.22], [0.2, 0.28, 0.3], [0.5, 0, 0]), ball("#E09236", [0.15, 0.14, 0.22], [0.2, 0.28, -0.26], [-0.5, 0, 0]));
    for (const s of [1, -1]) g.add(rod("#FFF3DC", 0.04, 0.04, 0.2, [0.24, 0.42, 0.52 * s], [0.9 * s, 0, 0]), ball("#FFF3DC", [0.065, 0.055, 0.065], [0.24, 0.49, 0.61 * s])); }
  else { g.add(rod("#FFF3DC", 0.035, 0.035, 0.72, [0, 0.17, 0], [Math.PI / 2, 0, 0])); for (let i = -2; i <= 2; i++) { const t = new THREE.TorusGeometry(0.17 - 0.02 * Math.abs(i), 0.024, 8, 20, Math.PI), a = new THREE.Mesh(t, pm("#FFF3DC")), b = new THREE.Mesh(new THREE.TorusGeometry(0.17 - 0.02 * Math.abs(i), 0.05, 8, 20, Math.PI), ink()); for (const m of [a, b]) { m.position.set(0, 0.15, i * 0.13); g.add(m); } } }
  return g; }
export function drumstick(): THREE.Group { const g = new THREE.Group(); g.add(rod("#FFF3DC", 0.045, 0.045, 0.3, [0, -0.02, 0]), ball("#FFF3DC", [0.07, 0.06, 0.07], [-0.0, -0.17, 0.04]), ball("#FFF3DC", [0.07, 0.06, 0.07], [0, -0.17, -0.04]), ball("#D9822B", [0.17, 0.24, 0.17], [0, 0.3, 0])); return g; }
export function ladle(): THREE.Group { const g = new THREE.Group(); g.add(rod("#B07A45", 0.04, 0.04, 0.9, [0, 0.3, 0]), ball("#9AA4B2", [0.18, 0.12, 0.18], [0.06, 0.8, 0])); return g; }
/** tall white cook's hat; origin = the crown of the head */
export function toque(): THREE.Group { const g = new THREE.Group(), c = "#FFFDF6"; for (const [y, z, r] of [[0.52, 0, 0.3], [0.44, 0.27, 0.24], [0.44, -0.27, 0.24], [0.4, 0.12, 0.27], [0.4, -0.12, 0.27]] as V3[]) g.add(ball(c, [r, r * 0.88, r], [0, y, z])); g.add(rod(c, 0.37, 0.36, 0.34, [0, 0.12, 0])); return g; }
/** the captain's empty coat, arms out */
export function coat(): THREE.Group { const s = new THREE.Shape(); ([[-0.16, 0.5], [-0.8, 0.42], [-0.82, 0.16], [-0.36, 0.14], [-0.46, -0.62], [-0.06, -0.55], [0, 0.2], [0.06, -0.55], [0.46, -0.62], [0.36, 0.14], [0.82, 0.16], [0.8, 0.42], [0.16, 0.5]] as [number, number][]).forEach((p, i) => (i ? s.lineTo(...p) : s.moveTo(...p))); const g = cut("#A3223A", s); for (const y of [0.3, 0.1, -0.1]) g.add(ball("#F2B92E", [0.04, 0.045, 0.045], [0.1, y, 0.16])); return g; }
/** seaweed over a wet head; origin = the crown */
export function seaweed(): THREE.Group { const g = new THREE.Group(); ([[0, 0.06, 0, 0.3, 0.07, 0.34, 0], [0.12, -0.05, 0.3, 0.09, 0.24, 0.07, 0.25], [0.14, 0.0, -0.2, 0.08, 0.17, 0.06, -0.3], [0.1, 0.1, 0.1, 0.12, 0.09, 0.16, 0.2]] as number[][]).forEach(([x, y, z, a, b, c, r]) => g.add(ball("#3E9A5B", [a, b, c], [x, y, z], [r, 0, 0]))); return g; }
/** lightning far behind the ship (metres; a flat zigzag that faces the bow) */
export function bolt(): THREE.Group { const s = new THREE.Shape(), g = new THREE.Group(); ([[0, 60], [9, 60], [1, 36], [9, 38], [-7, 2], [-2, 27], [-10, 25]] as [number, number][]).forEach((p, i) => (i ? s.lineTo(...p) : s.moveTo(...p)));
  for (const [c, k, x] of [["#8FB4FF", 1.16, -1], ["#FFFDEB", 1, 0]] as const) { const m = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide, fog: false, toneMapped: false })); m.scale.set(k * 1.05, k, 1); m.position.z = x; g.add(m); } g.rotation.y = Math.PI / 2; return g; }
