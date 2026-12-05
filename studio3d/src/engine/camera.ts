import * as THREE from "three";
// Camera choreography: one continuous shot along a Catmull-Rom spline of keyed positions + look targets + focus.
export type CamKey = {t: number; pos: [number, number, number]; look: [number, number, number]; fov?: number; focus?: number};
export function cameraAt(keys: CamKey[], sec: number) {
  const ts = keys.map((k) => k.t);
  const total = ts[ts.length - 1];
  const s = Math.min(Math.max(sec, 0), total);
  // linear time through the keys: the camera is already moving on frame 0 (no dead start), lands softly via the last key spacing
  const u = s;
  let i = 0; while (i < ts.length - 2 && u > ts[i + 1]) i++;
  const local = (u - ts[i]) / (ts[i + 1] - ts[i]);
  const tt = (i + local) / (keys.length - 1);
  const pos = new THREE.CatmullRomCurve3(keys.map((k) => new THREE.Vector3(...k.pos)), false, "centripetal").getPoint(tt);
  const look = new THREE.CatmullRomCurve3(keys.map((k) => new THREE.Vector3(...k.look)), false, "centripetal").getPoint(tt);
  const a = keys[i], b = keys[i + 1];
  const fov = (a.fov ?? 40) + ((b.fov ?? 40) - (a.fov ?? 40)) * local;
  const focus = (a.focus ?? 10) + ((b.focus ?? 10) - (a.focus ?? 10)) * local;
  return {pos, look, fov, focus};
}
