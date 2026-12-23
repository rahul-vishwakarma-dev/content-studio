// Kela Ashubh · checks without rendering: camera path, planted feet, air between bodies, and the marks of the gag (boot on peel, seat on deck).
import * as THREE from "three";
import { checkCamera } from "../../checkers/camera_check";
import { checkContacts, capsuleAir, plane, type P3 } from "../../checkers/contacts";
import { solvePose, DIM, type Pose3, type V3 } from "../../kit/character/skeleton";
import { cam, FRAMES, HEIGHT, D_SCALE, CUTS, B, BARREL, barrelRadius } from "./layout";
import { captainPose, sailorPose, peelAt } from "./acting";
const m = (p: V3 | THREE.Vector3): P3 => (Array.isArray(p) ? [p[0] * D_SCALE, p[1] * D_SCALE, p[2] * D_SCALE] : [p.x * D_SCALE, p.y * D_SCALE, p.z * D_SCALE]);
const body = (p: Pose3, w = 1) => { const x = p.hips[0] * D_SCALE, z = p.hips[2] * D_SCALE, y = p.hips[1], h = DIM.headR + DIM.inkHead;
  return [{ x, z, y0: y * D_SCALE, y1: (y + 1.3) * D_SCALE, r: 0.365 * w * D_SCALE }, { x, z, y0: (y + 1.5) * D_SCALE, y1: (y + 2.2 - h) * D_SCALE, r: h * D_SCALE }]; };
const air = (A: ReturnType<typeof body>, C: ReturnType<typeof body>) => Math.min(...A.flatMap((a) => C.map((b) => capsuleAir(a, b))));
const barrel = [{ x: BARREL.at[0], z: BARREL.at[1], y0: 0, y1: BARREL.height, r: barrelRadius(BARREL.height / 2) }];
const A = 0.034 * D_SCALE;
const c = checkCamera({ frames: FRAMES, height: HEIGHT, shot: cam, cuts: CUTS, limits: { maxCuts: 4, jumpMetres: 0.9, jumpDegrees: 8 } });
const k = checkContacts({ frames: FRAMES,
  touches: [{ name: "peel on the deck", from: B.land, to: B.contact - 1, point: (F: number) => m(peelAt(F)!.p), surface: plane(0.02), maxGap: 0.01 },
    { name: "captain sits on the deck", from: B.impact + 9, point: (F: number) => { const h = captainPose(F).hips; return m([h[0], h[1] - DIM.rmax, h[2]]); }, surface: plane(0), maxGap: 0.01 }],
  feet: [{ name: "captain right foot, walking", from: B.walk, to: B.contact - 1, minOnGround: 0.3, foot: (F: number) => m(captainPose(F).footR.p), ground: A }, { name: "captain left foot, walking", from: B.walk, to: B.contact - 1, minOnGround: 0.5, foot: (F: number) => m(captainPose(F).footL.p), ground: A },
    { name: "sailor right foot (weight)", from: B.cutC, to: B.contact, foot: (F: number) => m(sailorPose(F).footR.p), ground: A }],
  clear: [{ name: "captain / sailor", air: (F: number) => air(body(captainPose(F), 1.2), body(sailorPose(F))) }, { name: "sailor / barrel", air: (F: number) => air(body(sailorPose(F)), barrel) }] } as Parameters<typeof checkContacts>[0]);
const boot = captainPose(B.contact - 1).footR.p, peel = peelAt(B.contact - 1)!.p, gap = Math.hypot(boot[0] - peel[0], boot[2] - peel[2]) * D_SCALE;
let nan = 0; for (let F = 0; F < FRAMES; F++) for (const p of [captainPose(F), sailorPose(F)]) { const j = solvePose(p, new THREE.Vector3(1, 0, 0)); for (const q of [j.head, j.handR, j.handL, j.kneeR, j.toeL]) if (!isFinite(q.x + q.y + q.z)) nan++; }
console.log(["CAMERA", ...c.lines, "", "CONTACTS", ...k.lines, `boot to peel at the slip: ${(gap * 100).toFixed(1)} cm (max 25)`, `NaN joints: ${nan}`, "", `RESULT: ${c.pass && k.pass && gap < 0.25 && !nan ? "PASS" : "FAIL"}`].join("\n"));
