// Oops Ahoy, whistle film · checks without rendering: camera path, planted feet, air between bodies, NaN joints.
import * as THREE from "three";
import { checkCamera } from "../../checkers/camera_check";
import { checkContacts, capsuleAir, type P3 } from "../../checkers/contacts";
import { solvePose, DIM, type Pose3, type V3 } from "../../kit/character/skeleton";
import { cam, FRAMES, HEIGHT, D_SCALE, CUTS, B, BARREL, barrelRadius } from "./layout";
import { cast, captainPose, sailorPose, cookPose, girth } from "./acting";
const m = (p: V3): P3 => [p[0] * D_SCALE, p[1] * D_SCALE, p[2] * D_SCALE];
const body = (p: Pose3, w = 1) => { const x = p.hips[0] * D_SCALE, z = p.hips[2] * D_SCALE, y = p.hips[1], h = DIM.headR + DIM.inkHead;
  return [{ x, z, y0: y * D_SCALE, y1: (y + 1.3) * D_SCALE, r: 0.365 * w * D_SCALE }, { x, z, y0: (y + 1.5) * D_SCALE, y1: (y + 2.2 - h) * D_SCALE, r: h * D_SCALE }]; };
const air = (A: ReturnType<typeof body>, C: ReturnType<typeof body>) => Math.min(...A.flatMap((a) => C.map((b) => capsuleAir(a, b))));
const barrel = [{ x: BARREL.at[0], z: BARREL.at[1], y0: 0, y1: BARREL.height, r: barrelRadius(BARREL.height / 2) }];
const c = checkCamera({ frames: FRAMES, height: HEIGHT, shot: cam, cuts: CUTS, limits: { maxCuts: 8, jumpMetres: 0.25, jumpDegrees: 3 } });
const k = checkContacts({ frames: FRAMES, touches: [], feet: [{ name: "sailor right foot", from: B.two, to: B.close, foot: (F: number) => m(sailorPose(F).footR.p), ground: 0.034 * D_SCALE }],
  clear: [{ name: "captain / sailor", air: (F: number) => (F >= B.storm && F < B.cook ? 1 : air(body(captainPose(F), Math.max(1, girth(F))), body(sailorPose(F)))) }, { name: "sailor / barrel", air: (F: number) => air(body(sailorPose(F)), barrel) },
    { name: "cook / the others", air: (F: number) => (F < B.cook ? 1 : Math.min(air(body(cookPose(F), 1.24), body(captainPose(F))), air(body(cookPose(F), 1.24), body(sailorPose(F))))) }] } as Parameters<typeof checkContacts>[0]);
let nan = 0; for (let F = 0; F < FRAMES; F++) for (const { pose } of cast(F)) { const j = solvePose(pose, new THREE.Vector3(1, 0, 0)); for (const q of [j.head, j.handR, j.handL, j.kneeR, j.toeL]) if (!isFinite(q.x + q.y + q.z)) nan++; }
console.log(["CAMERA", ...c.lines, "", "CONTACTS", ...k.lines, `NaN joints: ${nan}`, `BEATS ${JSON.stringify(B)}`, "", `RESULT: ${c.pass && k.pass && !nan ? "PASS" : "FAIL"}`].join("\n"));
