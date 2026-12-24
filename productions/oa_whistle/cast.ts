// Oops Ahoy, whistle film · THE CAST: data only. Invented characters.
import type { Style3 } from "../../kit/character/build";
import type { Face } from "../../kit/character/skeleton";
const SKIN = "#FFF3E3";
const BASE = { stripeA: "#E54826", stripeB: "#F9F0E7", bandana: "#E13525", dots: "#FBEDE6", skin: SKIN, skinShade: [0.82, 0.78, 0.94] as [number, number, number] };
/** captain: maroon coat, cream shirt, gold buttons, green sash, big moustache */
export const CAPTAIN: { style: Style3; face: Face } = {
  style: { ...BASE, width: 1.16, size: 1.06,
    clothes: [{ t: "plain", color: "#A3223A" }, { t: "open", s0: 0.46, s1: 1.28, a0: 0.1, a1: 0.32, inner: "#F8EEDF" }, { t: "buttons", ang: 0.5, s0: 0.62, s1: 0.94, n: 3, r: 0.045, color: "#F2B92E" },
      { t: "buttons", ang: -0.5, s0: 0.62, s1: 0.94, n: 3, r: 0.045, color: "#F2B92E" }, { t: "band", s0: 0.28, s1: 0.46, color: "#1E8F72" }],
    hat: { t: "tricorn", color: "#5A1530", trim: "#F2B92E" }, hair: { color: "#2B2024", theta: 0.75 }, mark: { t: "mustache" } },
  face: { eyes: "moon", lid: 0.42, mouth: "line", brows: { ang: -0.1, height: 0 }, eyesY: 0.035 },
};
/** young sailor: teal stripes and an orange polka-dot bandana, so the yellow of the banana is the only yellow in frame */
export const SAILOR: { style: Style3; face: Face } = {
  style: { ...BASE, stripeA: "#0E97A0", stripeB: "#F7F0E8", bandana: "#F0662A", dots: "#FFF6E2", earring: { side: 1 } },
  face: { eyes: "arc", mouth: "laugh", mouthOpen: 0.9, brows: { ang: 0.14, height: 0.05 }, eyesY: 0.02 },
};
/** what is left of the captain when the wind has taken his coat: a red and white bathing suit */
export const CAPTAIN_BARE: Style3 = { ...CAPTAIN.style, clothes: [{ t: "stripes", a: "#F0507A", b: "#FFF6F0" }], hat: null };
/** the cook: blue shirt, cream apron, ginger hair; his tall hat is a prop (props.ts) */
export const COOK: { style: Style3; face: Face } = {
  style: { ...BASE, width: 1.24, clothes: [{ t: "plain", color: "#3B78C4" }, { t: "panel", s0: 0, s1: 0.86, a: 0.95, color: "#FFF6E4" }, { t: "band", s0: 0.4, s1: 0.48, color: "#E8B24A" }], hat: null, hair: { color: "#C8622A", theta: 0.72 } },
  face: { eyes: "arc", mouth: "o", brows: { ang: 0.12, height: 0.06 }, eyesY: 0.02 },
};
