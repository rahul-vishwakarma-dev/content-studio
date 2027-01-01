// Shot plan. The voice is the clock: every cut sits on a word of timeline.json (made by sound.py from the voice).
import * as THREE from "three";
import tl from "./timeline.json";
import { World } from "./world";
import { clamp, ease, snap } from "./kit";
export const FRAMES = tl.frames, FPS = 30, WIDTH = 1080, HEIGHT = 1920;
export type Word = { t: string; f0: number; f1: number };
export const LINES = tl.lines as Word[][];
export const C = tl.cuts as { run: number; door: number; clock: number; knock: number; face: number; monster: number };
export const KNOCKS = tl.knocks as number[];
type V = [number, number, number];
const mix = (a: V, b: V, t: number): V => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const thud = (F: number) => KNOCKS.reduce((s, k) => { const d = F - k; return d >= 0 && d < 9 ? s + Math.exp(-d / 2.4) * (d % 2 ? -1 : 1) : s; }, 0);
export const redFlash = (F: number) => F >= C.monster ? Math.max(0, 1 - (F - C.monster) / 5) : 0;

export const update = (w: World, F: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) => {
  const shot = F < C.door ? "run" : F < C.clock ? "door" : F < C.knock ? "clock" : F < C.face ? "knock" : F < C.monster ? "face" : "monster";
  const a = C[shot as keyof typeof C], ends = [C.door, C.clock, C.knock, C.face, C.monster, FRAMES], z = ends.find((e) => e > F)!, t = F - a, q = t / (z - a), k = thud(F);
  const street = shot === "run" || shot === "clock"; w.street.visible = street; w.hall.visible = !street;
  let p: V = [0, 5, 10], l: V = [0, 5, 0], fov = 50, roll = 0;
  const h = w.hero, m = w.monster; h.rest(); w.folk.forEach((c) => c.rest());
  m.root.visible = false; h.root.visible = true; h.root.rotation.y = 0; w.door.rotation.y = 0; w.door.position.z = 0; w.spot.intensity = w.warm.intensity = w.cold.intensity = 0;
  const L = (fill: number, key: number, kp: V, kt: V, kc = "#b9c8ff") => { w.fill.intensity = fill; w.key.intensity = key; w.key.color.set(kc); w.key.position.set(...kp); w.key.target.position.set(...kt); };
  const S = (i: number, sp: V, st: V, c = "#ffc272", ang = .7) => { w.spot.intensity = i; w.spot.position.set(...sp); w.spot.target.position.set(...st); w.spot.color.set(c); w.spot.angle = ang; };
  const Pt = (x: THREE.PointLight, i: number, at: V) => { x.intensity = i; x.position.set(...at); };
  scene.fog = street ? new THREE.Fog("#4c4a9c", 45, 210) : new THREE.Fog("#1a2238", 30, 80);

  if (shot === "run") {                       // everybody runs home; the thing already stands behind the roofs
    h.root.position.set(.3, 0, 6 + t * .1); h.run(F + 2); h.set("worried", F % 50 < 25 ? -.5 : .5); h.head.rotation.y = .18 * Math.sin(F * .18);
    const at: [number, number, number, number][] = [[-4.6, -3, -1, 1], [4.9, -8, 1, 2], [-3.6, -15, -1, 3], [3.4, -19, 1, 4]];
    w.folk.forEach((c, i) => { const [x, zz, s, e] = at[i]; c.root.position.set(x + s * t * .09, 0, zz); c.root.rotation.y = s * 1.25; c.run(F + e * 7, .6); c.set("terror", 0); });
    w.houses.forEach((o, i) => o.lit(t < 10 + (7 - i) * 3.2 || i < 1));
    m.root.visible = true; m.root.position.set(-15.5, 1, -58); m.root.rotation.y = .18; m.root.scale.setScalar(2.35); m.body.rotation.set(0, 0, 0); m.head.rotation.set(.12, 0, .16 * ease(t / 30)); m.armL.rotation.set(0, 0, -.25); m.armR.rotation.set(0, 0, .25); m.foreL.rotation.set(0, 0, 0); m.foreR.rotation.set(0, 0, 0);
    w.hands.rotation.z = .12; L(1.5, 2.3, [-22, 42, 34], [0, 0, 0]); S(260, [6.2, 11, 15], [0, 3, 8]); Pt(w.cold, 70, [-5, 6, 2]);
    p = mix([1.5, 3.5, 15.4], [1.0, 3.9, 16.2], q); l = mix([-.5, 6.4, 0], [-.8, 7.4, 0], ease(q)); fov = 62; roll = .03;
  } else if (shot === "door") {               // the girl throws herself against her own door and turns the lock
    const s = snap(t / 7); w.door.rotation.y = .75 * (1 - s); w.hero.root.position.set(.55, 0, 1.55 + 1.1 * (1 - s)); h.root.rotation.y = Math.PI - 2.5 * ease((t - 9) / 8); h.armL.rotation.x = h.armR.rotation.x = -1.5 * (1 - ease((t - 9) / 8)); if (t > 11) { h.armL.rotation.z = -.55; h.armR.rotation.z = .55; h.armL.rotation.x = h.armR.rotation.x = .35; }
    h.set("worried", t > 18 ? -.8 : .6); h.hips.position.y = .05 * Math.sin(F * .8); roll = -.03; const j = t >= 6 && t < 12 ? .1 * (t % 2 ? -1 : 1) * (1 - (t - 6) / 6) : 0;
    p = mix([2.5 + j, 4.7, 9.6], [1.9 + j, 4.8, 8.6], q); l = [.3, 4.1 + j, .8]; fov = 52; L(.75, 1.3, [5, 14, 16], [0, 3, 0], "#9fb4ff"); Pt(w.warm, 60, [-5.2, 5, 4]); S(90, [3, 11, 9], [.4, 3, .6], "#ffd9a0", .55);
  } else if (shot === "clock") {              // midnight: the hand jumps, the street is empty and dark
    h.root.visible = false; w.folk.forEach((c) => c.root.position.set(0, -50, 0)); w.houses.forEach((o) => o.lit(false)); w.hands.rotation.z = .12 * (1 - snap((t - 3) / 5));
    L(1.3, 2.2, [-24, 50, 0], [0, 10, -60]); S(0, [0, 30, -50], [0, 26, -62]); p = mix([2, 11, -32], [1.4, 15, -40], ease(q)); l = mix([0, 23, -62], [0, 25.4, -62], ease(q)); fov = 50; roll = -.05;
  } else if (shot === "knock") {              // the door jumps with each knock, light under it is cut by two feet
    h.root.position.set(1.5, 0, 6.2); h.root.rotation.y = Math.PI - .25; h.armL.rotation.z = -.25; h.armR.rotation.z = .25; h.hips.rotation.x = -.05; h.hips.position.y = Math.abs(k) * .15;
    w.door.position.z = Math.abs(k) * .16; w.door.rotation.y = Math.abs(k) * .035; L(.5, .8, [4, 14, 16], [0, 3, 0], "#8fa6ff"); Pt(w.warm, 34, [-5.2, 5, 4]); Pt(w.cold, 60, [0, .6, 1.2]); S(70, [0, 11, 8], [0, 4, 0], "#c4d2ff", .5);
    p = mix([-1.2, 4.4, 12.6], [-.8, 4.5, 10.6], ease(q)); l = [0 + k * .1, 4.0 + k * .12, 0]; fov = 50; roll = .025 + k * .02;
  } else if (shot === "face") {               // she knows that voice
    h.root.position.set(0, 0, 4); h.set(t < 7 ? "worried" : "terror", t < 7 ? 0 : 0); h.head.rotation.x = -.05; const s = snap((t - 6) / 6); h.hips.position.y = .12 * s + .03 * Math.sin(F * 2.1); h.armL.rotation.set(-2.5 * s, 0, .38 * s); h.armR.rotation.set(-2.5 * s, 0, -.38 * s);
    L(.7, .7, [-4, 12, 16], [0, 4, 3], "#9fb4ff"); Pt(w.warm, 46, [-3.6, 5.4, 7]); Pt(w.cold, 60, [3.6, 3.2, 1.8]); p = mix([.7, 5.0, 9.6], [.35, 5.0, 8.3], q); l = [0, 4.75, 4]; fov = 48; roll = -.03;
  } else {                                    // the door swings open: it bends down to look in
    const o = snap(t / 9); w.door.rotation.y = -1.75 * o; h.root.position.set(1.55, 0, 7.2); h.root.rotation.y = Math.PI - .2; h.armL.rotation.z = -.5; h.armR.rotation.z = .5; h.hips.rotation.x = -.14; h.hips.position.y = .04 * Math.sin(F * 2.3);
    m.root.visible = true; m.root.scale.setScalar(.92); m.root.position.set(0, 0, -3.4); m.root.rotation.y = 0; const d = snap(t / 13);
    m.body.rotation.x = .78 * d; m.head.rotation.set(-.72 * d, 0, .34 * ease((t - 10) / 14)); m.armL.rotation.set(-1.15, 0, -.1); m.armR.rotation.set(-1.15, 0, .1); m.foreL.rotation.x = -.35; m.foreR.rotation.x = -.35;
    L(.42, .55, [3, 14, 16], [0, 3, 0], "#8fa6ff"); Pt(w.warm, 26, [-5.2, 5, 4]); Pt(w.cold, 85, [0, 7.4, -1.2]); S(150, [-2.5, 4.5, 8.5], [0, 6.2, -.6], "#ffdcb0", .42);
    const sh = t < 9 ? .14 * (t % 2 ? -1 : 1) * (1 - t / 9) : 0; p = mix([-1.1, 3.6, 13.2], [-.7, 3.9, 10.4], ease(q)); l = [sh, 5.1 + sh, 0]; fov = 50; roll = -.05;
  }
  w.gap.visible = shot !== "monster"; 
  cam.position.set(...p); cam.up.set(0, 1, 0); cam.fov = fov; cam.near = .1; cam.far = 900; cam.lookAt(...l); cam.rotateZ(roll); cam.updateProjectionMatrix(); w.root.updateMatrixWorld(true);
};
