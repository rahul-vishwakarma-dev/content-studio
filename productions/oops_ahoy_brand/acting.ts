// Oops Ahoy brand art · THE TWO POSES, in D. PI/2 = facing the camera.
import { local, DIM, type Pose3, type V3 } from "../../kit/character/skeleton";
import { CAPTAIN, SAILOR } from "./cast";
import { CAPTAIN_AT, SAILOR_AT, D_SCALE } from "./layout";
const CAM = Math.PI / 2;
function stand(at: [number, number], o: { turn: number; look: number; tilt: number; lean?: [number, number]; handR: V3; handL: V3; face: Pose3["face"] }): Pose3 {
  const x = at[0] / D_SCALE, z = at[1] / D_SCALE, g = o.turn, c: V3 = [x, 1.21, z], dl = (r: number, u: number, f: number) => local([0, 0, 0], g, r, u, f), toe = 0.45;
  return { hips: c, turn: g, lean: o.lean, bend: [0, 0.03], head: { turn: o.look, tilt: o.tilt }, face: o.face,
    footR: { p: local([x, 0.034, z], g, 0.3, 0, 0), heading: g - 0.6 }, footL: { p: local([x, 0.034, z], g, -0.42, DIM.foot * Math.sin(toe), 0.22), heading: g + 0.55, toe },
    kneePoleR: dl(0.9, 0, 0.45), kneePoleL: dl(-0.25, 0, 1), handR: local(c, g, ...o.handR), handL: local(c, g, ...o.handL), elbowPoleR: dl(1, -0.3, -0.3), elbowPoleL: dl(-1, -0.3, -0.3) };
}
/** the captain has just felt something land on his hat */
export const captain = stand(CAPTAIN_AT, { turn: CAM - 0.1, look: CAM - 0.12, tilt: 0.07, handR: [0.72, 1.0, 0.4], handL: [-0.72, 0.95, 0.4],
  face: { eyes: "O", mouth: "o", brows: { ang: 0.2, height: 0.09 }, eyesY: 0.02 } });
/** the sailor holds up the evidence and laughs */
export const sailor = stand(SAILOR_AT, { turn: CAM + 0.1, look: CAM + 0.12, tilt: 0.1, lean: [0, 0.04], handR: [0.3, 0.42, 0.42], handL: [-0.58, 1.08, 0.42], face: { ...SAILOR.face, mouthOpen: 1 } });
export const CAST = { captain: { pose: captain, style: CAPTAIN.style }, sailor: { pose: sailor, style: SAILOR.style } };
