// Shot plan. The voice is the clock: every cut sits on a word of timeline.json (made by sound.py from the voice).
import * as THREE from "three";
import tl from "./timeline.json";
import { World } from "./world";
import { clamp, ease, mixV, snap, V, Char } from "./kit";
export const FRAMES = tl.frames, FPS = 30, WIDTH = 1080, HEIGHT = 1920;
export type Word = { t: string; f0: number; f1: number };
export const LINES = tl.lines as Word[][];
const C = tl.cuts as Record<string, number>, ORDER = Object.entries(C).sort((a, b) => a[1] - b[1]);
const thud = (F: number) => tl.knocks.reduce((s, k) => { const d = F - k; return d >= 0 && d < 9 ? s + Math.exp(-d / 2.4) * (d % 2 ? -1 : 1) : s; }, 0);
const speaking = (F: number) => LINES.some((l) => l.some((x) => F >= x.f0 && F < x.f1));
export const redFlash = (F: number) => F >= C.rise && F < C.sorry ? Math.max(0, 1 - (F - C.rise) / 5) : 0;
const HALL = new Set(["table", "close", "whisper", "hide", "k1", "k2", "k3", "cookie", "walk", "open", "rise", "sorry", "look", "brk", "give", "joy", "sit", "sad"]), STEP = new Set(["baker", "cakes", "mayor", "roast", "empty", "fist"]), FEAST = new Set(["party", "cook", "taste", "town", "offer"]);

export const update = (w: World, F: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) => {
  let n = 0; while (n + 1 < ORDER.length && ORDER[n + 1][1] <= F) n++;
  const [shot, a] = ORDER[n], z = n + 1 < ORDER.length ? ORDER[n + 1][1] : FRAMES, t = F - a, q = clamp(t / (z - a)), e = ease(q), k = thud(F);
  const hall = HALL.has(shot), step = STEP.has(shot), feast = FEAST.has(shot), street = !hall && !step;
  w.street.visible = street || shot === "open" || shot === "rise"; w.street.position.z = street ? 0 : -72; w.hall.visible = hall; w.step.visible = step; w.feast.visible = feast; w.hide.visible = ["hide", "k2", "sorry"].includes(shot); w.lonely.visible = shot === "alone" || shot === "wide"; w.rowPlates.visible = shot === "plates" || shot === "hook" || w.lonely.visible;
  for (const s of ["bakery", "mayor", "home"] as const) w.kinds[s].visible = s === (shot === "baker" || shot === "cakes" ? "bakery" : shot === "mayor" || shot === "roast" ? "mayor" : "home"); w.cakePile.visible = shot === "cakes"; w.roast.visible = shot === "roast"; w.empty.visible = shot === "empty"; w.stepDoor.rotation.y = 0; w.stepDoor.position.z = .1;
  { const d = shot === "baker" || shot === "cakes" ? ["#7a4526", "#96592f"] : shot === "mayor" || shot === "roast" ? ["#2f3b74", "#40509a"] : ["#b8392f", "#d9503f"]; w.doorM.color.set(d[0]); w.doorP.color.set(d[1]); }
  const { boy, mom, baker, mayor, folk, monster: m, cookie: ck } = w; for (const c of [boy, mom, baker, mayor, ...folk]) c.rest(); m.rest();
  ck.g.visible = w.dish.visible = w.hookFood.visible = w.crumb.visible = w.spoon.visible = w.ladle.visible = false; ck.g.scale.setScalar(1); ck.g.rotation.set(0, 0, 0); ck.L.visible = ck.R.visible = true; ck.L.position.set(0, 0, 0); ck.R.position.set(0, 0, 0); ck.L.rotation.set(0, 0, 0); ck.R.rotation.set(0, 0, 0);
  w.door.rotation.y = 0; w.door.position.z = 0; w.spot.intensity = w.warm.intensity = w.cold.intensity = w.rim.intensity = 0; w.houses.forEach((h) => h.lit(true)); w.hand.rotation.z = 0;
  const L = (fill: number, key: number, kp: V, kt: V, kc = "#b9c8ff") => { w.fill.intensity = fill; w.key.intensity = key; w.key.color.set(kc); w.key.position.set(...kp); w.key.target.position.set(...kt); };
  const S = (i: number, sp: V, st: V, c = "#ffc272", ang = .7) => { w.spot.intensity = i * .4; w.spot.position.set(...sp); w.spot.target.position.set(...st); w.spot.color.set(c); w.spot.angle = ang; };
  const Pt = (x: THREE.PointLight, i: number, at: V) => { x.intensity = i * .4; x.position.set(...at); };
  const Rim = (i: number, at: V, c = "#8fb0ff") => { w.rim.intensity = i; w.rim.position.set(...at); w.rim.target.position.set(0, 3, 0); w.rim.color.set(c); };
  const room = (warm = 60) => { L(.95, .7, [5, 14, 16], [0, 3, 2], "#c9c4ff"); Pt(w.warm, warm, [-5.4, 5.2, 4]); S(150, [3.5, 12, 13], [0, 3, 4], "#ffd9a8", .6); };
  let p: V = [0, 5, 10], l: V = [0, 5, 0], p2: V | null = null, l2: V | null = null, fov = 50, roll = 0;
  const blink = (o = 0) => (F + o) % 83 < 4, talk = speaking(F) ? 1 + Math.floor(F / 3) % 2 : 0;
  const inHands = (c: Char, o: THREE.Object3D, up = 0, fwd = .25, dy = .1) => { c.root.updateMatrixWorld(true); const A = c.handL.getWorldPosition(new THREE.Vector3()), B = c.handR.getWorldPosition(new THREE.Vector3()); o.visible = true; o.position.copy(A.add(B).multiplyScalar(.5)); o.position.y += dy + up; o.position.x += Math.sin(c.root.rotation.y) * fwd; o.position.z += Math.cos(c.root.rotation.y) * fwd; };
  const pop = snap(Math.min(1, (t + 4) / 9)); scene.fog = hall ? new THREE.Fog("#1a2238", 40, 120) : new THREE.Fog("#4c4a9c", 45, 210);
  const night = () => { L(1.9, 2.5, [-22, 42, 34], [0, 0, 0]); Rim(1.6, [14, 20, -40]); };

  if (shot === "hook") {                              // frame 0 is the thumbnail
    night(); boy.at(-.1, 0, 8); boy.hold(-.42); boy.set("worried", 0, 0, false, talk); boy.breathe(F); boy.head.rotation.x = -.06; w.hookFood.scale.setScalar(.85); inHands(boy, w.hookFood, 0, .2, .12);
    m.at(0, 0, -17, 0, 2.2); m.stand(3 - .25 * e, .9 + .08 * e); m.head.rotation.x = -.62 + .03 * Math.sin(F * .2); m.head.rotation.z = .07; m.mood("grin", 0, -.75, .15, -.28); m.reach("L", [-9.6, 11.6, -4], 1); m.reach("R", [9.6, 11.6, -6], 1);
    S(250, [3, 7, 17], [0, 7, 4], "#ffd0a0", .6); Pt(w.cold, 420, [-2, 7, 2]); p = [.5, 2.5, 16.6]; l = [0, 6.15, 0]; p2 = [.3, 2.5, 15.9]; l2 = [0, 6.3, 0];
  } else if (shot === "clock") {
    night(); w.hand.rotation.z = .16 * (1 - ease(t / 12)); p = [3.5, 15, -34]; p2 = [2.2, 17.5, -40]; l = [0, 26, -62]; fov = 42; roll = -.04;
  } else if (shot === "plates") {
    night(); m.at(.8, 0, -24, 0, 1.5); m.stand(5.9, .1); m.legL.rotation.x = -.35 * Math.sin(t * .28); m.legR.rotation.x = .35 * Math.sin(t * .28); m.mood("grin", -.5, -.6); S(200, [-4, 7, 8], [-10, .5, 2]); p = [-8.3, 1.75, 8]; p2 = [-8.5, 1.65, 7]; l = [-10.7, 1.25, -6]; fov = 52;
  } else if (shot === "big") {
    night(); m.at(0, 0, -20, 0, 2); m.stand(5.9, .25); m.head.rotation.x = .12; m.head.rotation.z = -.1 + .2 * e; m.mood("grin", .2 - .4 * e, -.5, .2, -.3, 1.05); m.reach("L", [-8, 12, -14]); m.reach("R", [8, 12, -14]); S(900, [5, 14, -2], [0, 22, -18], "#ffb27a", .6); Pt(w.cold, 260, [-6, 20, -12]); p = [1.8, 19, -2.5]; p2 = [1.2, 19.4, -4.6]; l = [0, 22.2, -18]; fov = 46;
  } else if (step) {
    L(1.5, 2.1, [-12, 22, 26], [0, 3, 2], "#c3ccff"); Pt(w.warm, 50, [-3, 6, 4.5]); Pt(w.cold, 26, [3, 6, 4.5]); w.cold.color.set("#ffc27a"); S(230, [6, 10, 16], [0, 3, 3], "#ffd9a8", .5);
    if (shot === "baker") { baker.at(-.1, 0, 6.2, .12); baker.hold(-.35); baker.set("smile", 0, 0, blink()); baker.breathe(F); baker.hips.position.y += .12 * Math.abs(Math.sin(t * .3)); inHands(baker, w.hookFood, 0, .2, .1); w.hookFood.visible = false; w.oneCake.visible = true; w.oneCake.position.copy(w.hookFood.position); p = [1.2, 3.8, 16.6]; p2 = [.8, 4, 15.6]; l = [0, 5.9, 2]; }
    if (shot === "cakes") { baker.at(1.75, 0, 5.4, -.25 + .1 * Math.sin(t * .2)); baker.set("happy"); baker.armL.rotation.set(-.3, 0, -1.9 - .12 * Math.sin(t * .4)); baker.armR.rotation.set(0, 0, .15); baker.hips.position.y += .12 * Math.abs(Math.sin(t * .3)); w.cakePile.scale.y = pop; w.cakePile.rotation.z = .02 * Math.sin(t * .3); p = [-1.2, 1.7, 15]; p2 = [-1.5, 2.6, 16]; l = [.2, 4.2, 1]; l2 = [.2, 4.7, 1]; fov = 54; }
    if (shot === "mayor") { mayor.at(0, 0, 6.2, -.1); mayor.hold(-.4); mayor.set("smile", .3, 0, blink(30)); mayor.head.rotation.x = -.12; mayor.breathe(F); w.hookFood.scale.setScalar(.85); inHands(mayor, w.hookFood, 0, .25, .1); p = [-1.2, 3.4, 16.4]; p2 = [-.9, 3.6, 15.4]; l = [0, 5.9, 2]; }
    if (shot === "roast") { w.roast.rotation.y = .5 + t * .02; w.roast.scale.setScalar(1.5 * pop); mayor.at(-2.6, 0, 1.9, .9); mayor.set("happy", .5, -.5); mayor.armR.rotation.set(-1.3, 0, .2); S(260, [3, 9, 9], [0, 1.5, 2.4], "#ffe0b0", .5); p = [1.2, 4.1, 11]; p2 = [.9, 3.7, 10.2]; l = [-.2, 2.7, 2.3]; }
    if (shot === "empty") { m.at(0, 0, 8.4, Math.PI, 1.6); m.stand(6, 0); m.legL.rotation.z = -.04; m.legR.rotation.z = .04; const d = Math.max(0, 1 - t / 5); m.legR.rotation.x = -.5 * d; S(330, [1.5, 8, 7], [.2, 1, 2.2], "#ffe2b8", .36); Pt(w.cold, 0, [0, 0, 0]); p = [0, 1.9, 14.2]; p2 = [0, 1.8, 13]; l = [0, 2.1, 2]; fov = 46; w.empty.rotation.x = .5; w.empty.position.set(0, 1.45, 2.4); roll = .02 * d; }
    if (shot === "fist") { m.at(3.4, 0, 6.4, Math.PI - .25, 1); m.stand(4.6, .45); m.head.rotation.x = -.1; m.mood("grin", -.3, 0, .2, -.3); const b = Math.max(0, Math.cos((F - tl.knocks[0]) / 6 * 2 * Math.PI)); m.reach("R", [0, 5.6, 2.4 - b * .9], .7); w.stepDoor.position.z = .1 - Math.abs(k) * .1; p = [-5.6, 3.6, 11.4]; p2 = [-5.2, 3.8, 10.8]; l = [.9, 5.4, 2.6]; fov = 54; }
  } else if (shot === "table") {
    room(); boy.at(-.95, 0, 6, .15); boy.hold(-.1); boy.set("sad", .2, .5, blink()); boy.breathe(F); boy.head.rotation.x = .12; mom.at(1.05, 0, 5.2, -.3); mom.set("worried", -.5, .4); mom.armL.rotation.set(-2.4, 0, .5); mom.armR.rotation.set(-2.4, 0, -.5); mom.breathe(F, 2); w.dish.scale.setScalar(.62); inHands(boy, w.dish, 0, .3, .05); w.dish.rotation.x = .75; p = [.5, 4.3, 14.6]; p2 = [.3, 4.2, 13.6]; l = [0, 3.5, 5.5];
  } else if (shot === "close") {
    room(); boy.at(-.2, 0, 6, .05); boy.hold(-.1); boy.set("worried", 0, 0, blink(), talk); boy.breathe(F); w.dish.scale.setScalar(.62); inHands(boy, w.dish, 0, .3, .05); w.dish.rotation.x = .9; p = [.2, 4.1, 11.4]; p2 = [.1, 4.1, 10.6]; l = [-.15, 3.5, 6]; w.dish.visible = true;
  } else if (shot === "whisper") {
    room(44); mom.at(.95, 0, 5.6, -.75); mom.set("worried", -.6, .2, false, talk); mom.armL.rotation.set(-2.3, 0, .3); mom.hips.rotation.x = .12; boy.at(-.95, 0, 6, .55); boy.set("worried", .7, -.4); boy.head.rotation.x = -.12; boy.head.rotation.y = .25; p = [0, 4.4, 12.6]; p2 = [0, 4.4, 11.8]; l = [0, 4.2, 5.8];
  } else if (shot === "hide" || shot === "k2") {
    L(.9, .5, [4, 14, -4], [0, 3, 9], "#a9b8ff"); S(120, [-2, 9, 0], [0, 3, 9.5], "#bcd0ff", .6); Pt(w.warm, 40, [5, 6, 5]); const d = shot === "hide" ? 1 - snap(clamp(t / 9)) : 0, j = Math.abs(k) * .22;
    boy.at(-.75, -.25 - d * 2.6 + j, 9.9, Math.PI - .05); mom.at(.95, -1 - d * 3 + j, 10.1, Math.PI + .1); const f = shot === "k2" ? "terror" : "worried"; boy.set(f, 0, 0, false); mom.set(f, -.2, 0); for (const c of [boy, mom]) { c.breathe(F); }
    if (shot === "hide") { p = [.3, 4.2, 1.6]; p2 = [.1, 4, 2.6]; l = [0, 3.7, 9]; fov = 50; } else { p = [.1, 3.8, 4.4]; p2 = [.1, 3.8, 4.9]; l = [.05, 3.7, 9.8]; fov = 54; roll = .03; }
  } else if (shot === "k1" || shot === "k3") {
    L(.6, .6, [4, 14, 16], [0, 3, 0], "#8fa6ff"); Pt(w.warm, 40, [-5.4, 5.2, 4]); Pt(w.cold, 90, [0, .7, 1.4]); w.cold.color.set("#9db8ff"); S(110, [0, 11, 9], [0, 4, 0], "#c4d2ff", .45); w.door.position.z = Math.abs(k) * .22; w.door.rotation.y = -Math.abs(k) * .05;
    if (shot === "k1") { p = [.9, 4, 12.5]; p2 = [.7, 4, 11.9]; l = [0, 4.2, 0]; } else { p = [1.9, 4, 7.6]; p2 = [1.7, 3.9, 6]; l = [.75, 3.9, 0]; roll = -.07; }
  } else if (shot === "cookie") {
    room(44); boy.at(0, 0, 6); boy.hold(0); boy.set("worried", 0, .55, blink(40)); boy.head.rotation.x = .1; boy.breathe(F); inHands(boy, ck.g, 0, .35, .12); ck.g.rotation.set(-.3, .15 * Math.sin(t * .1), .2); ck.g.scale.setScalar(.72 * pop); p = [.3, 3.9, 11.6]; p2 = [.15, 3.7, 10.5]; l = [0, 3.3, 6.5];
  } else if (shot === "walk" || shot === "open") {
    L(.5, .5, [4, 14, 16], [0, 3, 0], "#8fa6ff"); Pt(w.warm, 40, [-5.4, 5.2, 5]); w.cold.color.set("#9db8ff"); const o = shot === "open" ? ease((t - 3) / 15) : 0; Pt(w.cold, 90 + 160 * o, [0, 2 + 3 * o, -1.5 + o]); S(70, [2.5, 9, 12], [0, 3, 5], "#ffdcb0", .5); w.door.rotation.y = -2 * o;
    const zz = shot === "walk" ? 8.4 - t * .09 : 7 - .3 * o; boy.at(shot === "walk" ? .7 : .75, 0, zz, Math.PI); if (shot === "walk") boy.run(t, .5, .55); else { boy.hold(.1); boy.breathe(F); } p = shot === "walk" ? [-.9, 5, 16.5] : [-1.7, 5.2, 16]; p2 = shot === "walk" ? [-1, 5, 15.8] : [-1.6, 5, 14.6]; l = [.1, 4.2, 0]; fov = 50;
    if (shot === "open") { const r = ease((t - 10) / 16); m.at(0, 0, -5.6 + .9 * r, 0, .9); m.stand(3.1, 1); m.head.rotation.x = -.8; m.head.rotation.z = .12 * Math.sin(t * .12); m.mood("flat", 0, -.25, .1, -.15, .9); m.reach("L", [-2.2, 5.6, -.6]); m.reach("R", [2.2, 5.6, -.6]); }
  } else if (shot === "rise") {
    L(.7, .6, [4, 14, 16], [0, 5, 2], "#9fb0ff"); w.door.rotation.y = -2; w.cold.color.set("#9db8ff"); Pt(w.cold, 200, [0, 6, .8]); Pt(w.warm, 50, [-5.4, 5.2, 6]); S(300, [2.5, 2.5, 13], [0, 8, 3], "#ffd0a0", .6); const r = snap(clamp((t + 2) / 14)); m.at(0, 0, 3.4, 0, .92); m.stand(2.2 + 3.3 * r, 1.1 - .85 * r); m.head.rotation.x = -.5 + .75 * r; m.mood("grin", 0, -.8, .1, -.2); m.reach("L", [-3.4, 6.2 - r, 6.6]); m.reach("R", [3.4, 6.2 - r, 6.6]);
    boy.at(-.3, 0, 9.4, Math.PI); boy.hold(0); boy.head.rotation.x = -.5; p = [1.3, 1.7, 16.2]; p2 = [1.2, 1.5, 15.6]; l = [.15, 6.3, 4]; fov = 54; roll = k * .01; p[1] += Math.max(0, .2 - t * .03) * (t % 2 ? -1 : 1);
  } else if (shot === "sorry") {
    L(1, .5, [4, 14, -4], [0, 3, 8], "#b9c0ff"); S(95, [-2.4, 9, 0], [0, 3, 6.4], "#cfdcff", .5); Pt(w.warm, 50, [5, 6, 4]); boy.at(0, 0, 6, Math.PI); boy.hold(.05); boy.set("sad", 0, -.6, blink(), talk); boy.head.rotation.x = -.3; boy.breathe(F); inHands(boy, ck.g, 0, .35, .15); ck.g.rotation.set(.5, Math.PI, .2); ck.g.scale.setScalar(.72);
    mom.at(2, -1.5 + .15 * Math.sin(t * .2), 10.1, Math.PI + .25); mom.set("terror", .2, 0); p = [.6, 5.4, .9]; p2 = [.4, 5.1, 1.6]; l = [.15, 3.5, 6.4]; fov = 50;
  } else if (shot === "look" || shot === "brk") {
    L(.9, .7, [4, 14, 16], [0, 5, 2], "#b0baff"); w.door.rotation.y = -2; w.cold.color.set("#9db8ff"); Pt(w.cold, 110, [0, 6, .6]); Pt(w.warm, 60, [-4.4, 5.2, 8]); S(210, [3, 10, 15], [0, 5, 5], "#ffd9a8", .5); m.at(0, 0, 1.8, 0, .92);
    if (shot === "look") { m.stand(3.3, .8); m.head.rotation.x = -.45 + .12 * e; m.head.rotation.z = .16 * ease(t / 16); m.mood("o", -.1, -.85, .05, .18, 1.35); m.reach("L", [-2.6, 2.6, 6]); m.reach("R", [2.6, 2.6, 6]); boy.at(-.15, 0, 9.3, Math.PI); boy.hold(.45); boy.head.rotation.x = -.2; inHands(boy, ck.g, .25, .3, .25); ck.g.rotation.set(-.2, 0, .2); ck.g.position.x += .25; ck.g.scale.setScalar(.8); p = [1.7, 5, 15.4]; p2 = [1.5, 5, 14.4]; l = [0, 5.2, 5]; }
    else { const br = F - tl.snap, g = br < 0 ? 0 : snap(Math.min(1, br / 7)), st = br < 0 ? .03 * Math.sin(t * 1.9) * clamp(t / 10) : 0; m.stand(3.3, .8); m.head.rotation.x = -.35; m.mood("flat", 0, -.9, .1, .1, 1.3); if (br > 12) m.mood("smile", 0, -.9, 0, .15, 1.3);
      ck.g.visible = true; ck.g.position.set(.1, 4.6 + st, 8); ck.g.scale.setScalar(1.45); ck.L.position.x = -.26 * g; ck.R.position.x = .3 * g; ck.L.rotation.z = .16 * g; ck.R.rotation.z = -.22 * g; m.reach("L", [-1.35 - .44 * g, 4.75, 7.5], 1.2); m.reach("R", [1.45 + .5 * g, 4.75, 7.5], 1.2);
      if (br >= 0) { w.crumb.visible = true; w.crumb.position.set(.3, 4.6 + br * .03 - br * br * .011, 8.4); w.crumb.rotation.set(br * .3, br * .4, 0); } p = [.2, 6.1, 15]; p2 = [.15, 6, 13.8]; l = [.05, 5.6, 6]; fov = 44; }
  } else if (shot === "give") {
    room(60); S(230, [6, 12, 13], [0, 3, 5], "#ffd9a8", .6); w.door.rotation.y = -2; m.at(-2.1, 0, 2.6, .5, .85); m.sit(); m.torso.rotation.x = .3; m.head.rotation.x = -.05; m.head.rotation.y = .15; m.mood("smile", .5, -.5, .1, .2, 1.25); const g = ease(t / 12), h: V = mixV([-1, 3, 6.4], [-.1, 2.9, 7.6], g); m.reach("R", [h[0] - .25, h[1] - .1, h[2] - .35], .9); m.reach("L", [-2.9, 2.5, 6.4], .8);
    ck.g.visible = true; ck.R.visible = false; ck.g.position.set(h[0] + .2, h[1] + .35, h[2] + .35); ck.g.rotation.set(-.15, .3, .15); ck.g.scale.setScalar(.95); boy.at(2.1, 0, 7.4, -1.9); boy.armL.rotation.set(-1.3 * g, 0, .3); boy.armR.rotation.set(-1.3 * g, 0, -.3); boy.set("awe"); boy.head.rotation.x = -.12; p = [.9, 4.7, 17.6]; p2 = [.8, 4.6, 16.8]; l = [.15, 3.7, 5]; fov = 46;
  } else if (shot === "joy") {
    room(60); boy.at(0, 0, 6); boy.hold(0); boy.set(t < 9 ? "awe" : "happy", 0, t < 9 ? .5 : -.1, false); boy.hips.position.y += t > 9 ? .14 * Math.abs(Math.sin(t * .35)) : 0; inHands(boy, ck.g, 0, .4, .12); ck.R.visible = false; ck.g.position.x += .12; ck.g.rotation.set(-.25, 0, .1); ck.g.scale.setScalar(.9); p = [.3, 4, 11.4]; p2 = [.1, 3.9, 10.2]; l = [.05, 3.5, 6.2];
  } else if (shot === "sit" || shot === "sad") {
    room(70); w.warm.color.set("#ffb25a"); m.at(1.2, 0, 2.8, -.12, .82); m.sit(); boy.at(-1.75, 0, 5.4, .2); boy.sit(); boy.hold(.5); inHands(boy, ck.g, 0, .2, .2); ck.R.visible = false; ck.g.scale.setScalar(.6);
    if (shot === "sit") { const c = Math.abs(Math.sin(t * .33)); boy.set("happy", .5, -.4); boy.head.rotation.x = -.1 - .08 * c; boy.head.rotation.y = .35; m.head.rotation.x = .1 * c; m.head.rotation.y = -.2; m.mood("smile", -.5, -.6, .1, .15, 1.15); m.reach("L", [.1, 1.5, 6.2], .5); m.reach("R", [2.8, 2.4, 5.6], .8); p = [-.2, 4.2, 17.5]; p2 = [-.15, 4.1, 16.4]; l = [0, 3.5, 4]; fov = 44; }
    else { m.head.rotation.x = .12 + .1 * e; m.head.rotation.z = .1; m.mood("sad", -.1, -.7, .5, .42, 1.25); m.reach("L", [-.4, 2.2, 6], .8); m.reach("R", [2.6, 2.2, 5.6], .8); S(200, [-3, 8, 13], [1.2, 5, 4], "#ffd0a0", .5); p = [.5, 5, 13]; p2 = [.8, 5, 11.4]; l = [1.1, 4.7, 4]; fov = 42; }
  } else if (shot === "alone" || shot === "wide") {
    L(1.2, 1.9, [-22, 42, 20], [0, 0, -12], "#9fb4ff"); Rim(1.4, [14, 20, -60]); w.houses.forEach((h) => h.lit(false)); m.at(0, 0, -14.5, 0, 1.15); m.sit(); m.torso.rotation.x = .25; m.head.rotation.x = .2; m.mood("sad", 0, -.6, .5, .42, 1.1); m.reach("L", [-1.5, .9, -10]); m.reach("R", [1.5, .9, -10]); S(900, [3, 24, -6], [0, 2, -14], "#bcd0ff", .42);
    if (shot === "alone") { p = [1.8, 3.4, 3.4]; p2 = [1.3, 3.2, 1.4]; l = [0, 4.6, -13]; fov = 48; } else { p = [0, 15, 4]; p2 = [0, 21, 11]; l = [0, 2, -15]; l2 = [0, 3, -18]; fov = 52; }
  } else if (feast) {
    L(1.35, 1.5, [-18, 40, 30], [0, 2, -6], "#ffd9c0"); Rim(1.2, [14, 20, -40], "#ffc9a0"); w.warm.color.set("#ffb25a"); w.cold.color.set("#ffb25a"); Pt(w.warm, 110, [0, 7, 1]); Pt(w.cold, 130, [0, 7.5, -10]); S(420, [5, 15, 4], [0, 6, -16], "#ffe0b8", .6);
    const seat: [Char, number, number][] = [[boy, -1, 0], [baker, -1, 1], [folk[0], -1, 2], [folk[2], -1, 3], [mom, 1, 0], [mayor, 1, 1], [folk[1], 1, 2], [folk[3], 1, 3], [folk[4], 1, 4]], sick = shot === "town" || shot === "offer";
    seat.forEach(([c, s, i], n2) => { c.at(s * 3.45, 1.3, 3.3 - i * 3.6, -s * Math.PI / 2); c.sit(); c.breathe(F, n2); if (sick) { const late = t > n2 * 2 || shot === "offer"; c.set(late ? "sick" : "smile", 0, 0); c.head.rotation.y = s * .75; c.armL.rotation.set(late ? -1.9 : -.9, 0, .7); c.armR.rotation.set(late ? -1.9 : -.9, 0, -.7); c.head.rotation.z = late ? .1 * Math.sin(t * .5 + n2) : 0; } else { c.set(n2 % 2 ? "happy" : "smile", .3, 0, blink(n2 * 17)); c.head.rotation.y = s * .6; c.armR.rotation.set(-2.4 + .4 * Math.sin(F * .25 + n2 * 1.7), 0, .2); c.armL.rotation.set(-1, 0, .3); c.hips.position.y += .07 * Math.abs(Math.sin(F * .21 + n2)); } });
    m.at(0, 0, -18.4, 0, 1); m.stand(4.6, .22); m.cook.visible = m.hat.visible = true; const sw = F * .22, lx = Math.sin(sw) * .6; m.head.rotation.z = .07 * Math.sin(F * .2); m.head.rotation.x = .05; m.mood("laugh", 0, -.4, 0, 0, 1.2); m.reach("R", [1 + lx, 6.5, -14.9], .9); m.reach("L", [-3.1, 4.9, -14.4], .9); w.ladle.visible = true; w.ladle.position.set(.55 + lx, 5.1, -14.2); w.ladle.rotation.set(0, 0, -.12);
    w.steam.forEach((o, i) => { const u = (F * .03 + i / 6) % 1, r = .25 + .3 * Math.sin(Math.PI * u); o.position.set(Math.sin(i * 2.4) * .95, 4.3 + u * .75, -14.2 + Math.cos(i * 2.4) * .8); o.scale.setScalar(u > .93 ? .01 : r); });
    if (shot === "party") { p = [1.6, 9.6, 15.5]; p2 = [.3, 7.4, 9.5]; l = [0, 4.6, -8]; l2 = [0, 5.4, -12]; fov = 54; }
    if (shot === "cook") { p = [2.2, 6.6, -4.4]; p2 = [1.5, 6.8, -5.6]; l = [0, 7.6, -17]; fov = 54; }
    if (shot === "taste") { mom.root.visible = false; const il = F >= tl.ill, g = ease(t / 9); boy.head.rotation.y = 0; boy.armR.rotation.set(-1.9 * g, 0, -.5); boy.armL.rotation.set(-1, 0, .3); boy.set(il ? "sick" : t < 8 ? "smile" : "happy", il ? .3 * Math.sin(t) : 0, 0); if (il) { boy.head.rotation.z = .07 * Math.sin(t * 1.3); } w.spoon.visible = true; w.spoon.position.set(-2.2 - .25 * g, 4.2, 3); w.spoon.rotation.set(1.1, 0, .9); if (il) w.spoon.position.set(-1.7, 3.3, 2.6); S(150, [3, 10, 8], [-3.4, 4, 3.3], "#ffe0b8", .5); p = [2.9, 4.9, 4.6]; p2 = [2.1, 4.8, 4.3]; l = [-3.4, 4.1, 3.2]; fov = 46; }
    if (shot === "town") { p = [0, 7, 10.5]; p2 = [0, 6.7, 9.6]; l = [0, 5, -6]; fov = 52; }
    if (shot === "offer") { const g = snap(clamp(t / 11)); m.stand(4.6, .22 + .2 * g); m.head.rotation.x = -.15; m.head.rotation.z = .12; m.mood("laugh", 0, 0, 0, 0, 1.35); const h: V = mixV([1.6, 6.5, -15], [1.7, 6.6, -12], g); m.reach("R", h, 1); m.reach("L", [-3.1, 4.9, -14.4], .9); w.ladle.position.set(h[0] - .5, h[1] + .1, h[2] + 1.1); w.ladle.rotation.set(-1.15, 0, .25); const gp = w.ladle.position; w.steam[0].position.set(gp.x + .27, gp.y - .12, gp.z + 1.05); w.steam[0].scale.set(1.2, .8, 1.2); { const d = (t * .05) % 1; w.steam[1].position.set(gp.x + .5, gp.y - .5 - d * 1.6, gp.z + 1.4); w.steam[1].scale.set(.22, .34, .22); } S(460, [4, 12, 0], [0, 8, -15], "#ffe0b8", .6); p = [.5, 7.4, -1.8]; p2 = [.4, 7.5, -2.6]; l = [.25, 7.7, -16]; fov = 52; }
  }
  if (shot !== "baker") w.oneCake.visible = false; if (!feast) w.warm.color.set("#ffb25a");
  const u = shot === "party" || shot === "wide" ? e : q, P = p2 ? mixV(p, p2, u) : p, Q = l2 ? mixV(l, l2, u) : l, sh = Math.abs(k) * .05;
  cam.position.set(P[0] + Math.sin(F * .045) * .03, P[1] + Math.sin(F * .06) * .03 + sh, P[2]); cam.up.set(0, 1, 0); cam.lookAt(...Q); cam.rotateZ(roll); if (Math.abs(cam.fov - fov) > 1e-4) { cam.fov = fov; } cam.near = .1; cam.far = 900; cam.updateProjectionMatrix();
};
