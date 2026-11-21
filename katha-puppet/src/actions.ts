// Actions turn a time into joint angles. Angles: 0 = arm hanging down; for the RIGHT arm (viewer's right)
// negative swings it outward/up, for the LEFT arm positive swings it outward/up.
import {Pose, Item} from "./chars";

const S = Math.sin;
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = (x: number) => { const t = clamp(x); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };

export type ActOut = {pose: Pose; dx: number; dy: number; tilt: number; flash?: number; scaleY?: number};

export const ACTIONS = ["idle", "talk", "bless", "namaste", "point", "walk_in", "raise_weapon", "fight", "sad", "angry", "shoot",
  "flute", "lift", "kneel", "write", "break_tusk", "fly", "dance", "think", "listen", "fall", "carry", "meditate"] as const;
export type Action = typeof ACTIONS[number];

export function act(action: string, f: number, tl: number, dur: number, side: number, item?: Item): ActOut {
  const br = S(f / 18) * 4;
  const base: Pose = {head: S(f / 40) * 2, breath: br, armL: [14 + S(f / 31) * 2, -8], armR: [-14 - S(f / 29) * 2, 8], legL: 0, legR: 0, mouth: "smile", trunk: S(f / 22) * 4};
  const o: ActOut = {pose: base, dx: 0, dy: 0, tilt: 0};
  const P = (p: Partial<Pose>) => ({...base, ...p});
  switch (action) {
    case "talk": o.pose = P({armR: [-45 + S(f / 6) * 10, -70 + S(f / 5) * 14], head: S(f / 9) * 3, mouth: (Math.floor(f / 4) % 2) ? "open" : "smile"}); break;
    case "bless": o.pose = P({armR: [-150, -40], itemR: "palm"}); break;
    case "namaste": o.pose = P({armL: [28, -118], armR: [-28, 118], eyesClosed: true, head: 4}); break;
    case "point": o.pose = P({armR: [-92 + S(f / 12) * 3, -4], mouth: "open"}); break;
    case "walk_in": {
      const w = ease(tl / 2.0), st = w < 1 ? S(f / 5) : 0;
      o.pose = P({legL: st * 12, legR: -st * 12, armL: [14 - st * 14, -10], armR: [-14 - st * 14, 10]});
      o.dx = (1 - w) * 700 * (side >= 0 ? 1 : -1); o.dy = -Math.abs(st) * 8; break;
    }
    case "raise_weapon": { const r = ease(tl / 0.6); o.pose = P({armR: [-30 - r * 125, 40 - r * 50], mouth: "angry", itemR: item}); break; }
    case "fight": { const sw = S(f / 4); o.pose = P({armR: [-110 + sw * 50, -20 + sw * 30], armL: [60 + sw * 10, -60], mouth: "angry", legL: 8, legR: -8, itemR: item}); o.dx = S(f / 8) * 14; break; }
    case "sad": o.pose = P({head: 14, armL: [6, -4], armR: [-6, 4], mouth: "sad"}); o.dy = 6; break;
    case "angry": o.pose = P({armL: [40, -100], armR: [-40, 100], mouth: "angry", head: S(f / 3) * 2}); break;
    case "shoot": { const d = (f % 50) / 50; o.pose = P({armL: [-92, 0], armR: [-80 + d * 20, -60 - d * 30], itemL: "bow", head: -4}); break; }
    case "flute": o.pose = P({armL: [70, -150], armR: [-30, 110], itemR: "flute", itemL: "none", eyesClosed: true, head: -6 + S(f / 20) * 3}); break;
    case "lift": { const r = ease(tl / 0.8); o.pose = P({armR: [-175 * r - 14 * (1 - r), -5], itemR: item || "mountain", head: -4}); break; }
    case "carry": o.pose = P({armR: [-175, -5], itemR: item || "mountain", head: -4}); o.dx = S(f / 30) * 30; o.dy = S(f / 15) * 10; break;
    case "kneel": o.pose = P({kneel: 1, armL: [28, -118], armR: [-28, 118], head: 10, eyesClosed: true}); o.dy = 200; break;
    case "write": o.pose = P({armR: [-55 + S(f / 5) * 6, 105 + S(f / 3.3) * 10], armL: [35, -95], head: 6, itemR: item || "quill"}); break;
    case "break_tusk": {
      const snap = dur * 0.35, brk = dur * 0.6;
      const reach = ease((tl - snap - 0.3) / 0.5) * (1 - ease((tl - brk) / 0.4));
      const broken = tl > brk, snapped = tl > snap;
      o.pose = P({tusk: broken ? "broken" : "two", armL: [35, -95], head: broken ? 6 : -4 + reach * 10,
        armR: snapped && !broken ? [-150 * reach - 40 * (1 - reach), 40 * reach + 90 * (1 - reach)] : [-55 + S(f / 4) * 6, 105 + S(f / 2.5) * 10],
        itemR: broken ? "tusk" : snapped ? "none" : "quill"});
      o.flash = Math.max(0, 1 - Math.abs(tl - brk) / 0.25); break;
    }
    case "fly": o.pose = P({armR: [-160, -5], armL: [100, 0], legL: 20, legR: 30, itemL: "mace"}); o.tilt = -25 * (side >= 0 ? 1 : -1); o.dx = (0.5 - clamp(tl / dur)) * 500; o.dy = S(f / 12) * 20; break;
    case "dance": o.pose = P({armL: [120 + S(f / 6) * 20, -60], armR: [-120 - S(f / 6) * 20, 60], legL: S(f / 6) * 14, legR: S(f / 6 + 1) * 14, head: S(f / 6) * 6}); o.dy = -Math.abs(S(f / 6)) * 14; break;
    case "think": o.pose = P({armR: [-30, 140], armL: [20, -80], head: 8 + S(f / 30) * 3, eyesClosed: (f % 90) > 70}); break;
    case "listen": o.pose = P({head: -6 + S(f / 12) * 4}); break;
    case "fall": { const r = ease(tl / 0.8); o.pose = P({mouth: "open", armL: [60 * r, -20], armR: [-60 * r, 20]}); o.tilt = 70 * r * (side >= 0 ? 1 : -1); o.dy = 200 * r; break; }
    case "meditate": o.pose = P({armL: [30, -60], armR: [-30, 60], eyesClosed: true, kneel: 1, itemR: item || "mala"}); o.dy = 200; break;
    default: break;
  }
  if (item && !o.pose.itemR && ["idle", "talk", "point", "listen", "walk_in", "angry"].indexOf(action) >= 0) o.pose.itemR = item;
  return o;
}
