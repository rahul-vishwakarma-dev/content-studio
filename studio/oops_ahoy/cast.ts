// Oops Ahoy engine · THE CAST: data only. Invented characters. `hat` = a picture prop that this character always wears.
import type { Style3 } from "../../kit/character/build";
const SH: [number, number, number] = [0.82, 0.78, 0.94];
const BASE = { stripeA: "#E54826", stripeB: "#F9F0E7", bandana: "#E13525", dots: "#FBEDE6", skin: "#FFF3E3", skinShade: SH };
const COAT = (c: string, inner: string, sash: string, btn = "#F2B92E"): Style3["clothes"] => [{ t: "plain", color: c }, { t: "open", s0: 0.46, s1: 1.28, a0: 0.1, a1: 0.32, inner }, { t: "buttons", ang: 0.5, s0: 0.62, s1: 0.94, n: 3, r: 0.045, color: btn }, { t: "buttons", ang: -0.5, s0: 0.62, s1: 0.94, n: 3, r: 0.045, color: btn }, { t: "band", s0: 0.28, s1: 0.46, color: sash }];
export type Who = { style: Style3; hat?: string; color: string };
export const CAST: Record<string, Who> = {
  captain: { color: "#ff9a3a", style: { ...BASE, width: 1.16, size: 1.06, clothes: COAT("#A3223A", "#F8EEDF", "#1E8F72"), hat: { t: "tricorn", color: "#5A1530", trim: "#F2B92E" }, hair: { color: "#2B2024", theta: 0.75 }, mark: { t: "mustache" } } },
  sailor: { color: "#5fe0e6", style: { ...BASE, stripeA: "#0E97A0", stripeB: "#F7F0E8", bandana: "#F0662A", dots: "#FFF6E2", earring: { side: 1 } } },
  cook: { color: "#8fc2ff", hat: "toque", style: { ...BASE, width: 1.24, clothes: [{ t: "plain", color: "#3B78C4" }, { t: "panel", s0: 0, s1: 0.86, a: 0.95, color: "#FFF6E4" }, { t: "band", s0: 0.4, s1: 0.48, color: "#E8B24A" }], hat: null, hair: { color: "#C8622A", theta: 0.72 } } },
  old: { color: "#d8c8a8", hat: "beanie", style: { ...BASE, skin: "#E9BC94", skinShade: [0.8, 0.74, 0.86], clothes: [{ t: "plain", color: "#4A5A78" }, { t: "band", s0: 0.0, s1: 0.2, color: "#38445E" }, { t: "buttons", ang: 0, s0: 0.4, s1: 1.0, n: 3, r: 0.045, color: "#E8D8B0" }], hat: null, hair: { color: "#E8E4DE", theta: 0.8 }, mark: { t: "mustache" } } },
  mate: { color: "#ffe07a", style: { ...BASE, skin: "#A9714B", skinShade: [0.76, 0.7, 0.84], width: 0.95, clothes: [{ t: "stripes", a: "#F2B92E", b: "#FFF6E4" }], hat: { t: "straw", color: "#E8C878", band: "#C23B3B" }, hair: { color: "#231A1E", theta: 0.8 } } },
  redhead: { color: "#ff8f6a", style: { ...BASE, width: 0.92, clothes: [{ t: "plain", color: "#2F8F5B" }, { t: "band", s0: 0.5, s1: 0.6, color: "#F4E3B4" }], hat: null, hair: { color: "#E2521D", theta: 0.72, amp: 0.08, spikes: 14 }, ponytail: { color: "#E2521D", band: "#F4E3B4", az: 2.4 } } },
  lady: { color: "#ff9fd0", hat: "bonnet", style: { ...BASE, skin: "#C98E66", skinShade: [0.78, 0.72, 0.86], width: 0.95, clothes: [{ t: "plain", color: "#8A4FB0" }, { t: "band", s0: 0.42, s1: 0.54, color: "#F6D24A" }], hat: null, hair: { color: "#3A2320", theta: 0.78 }, ponytail: { color: "#3A2320", band: "#F6D24A", az: 2.5 } } },
  priest: { color: "#e8e8f0", style: { ...BASE, clothes: [{ t: "plain", color: "#2E2B38" }, { t: "band", s0: 0.98, s1: 1.09, color: "#FFFFFF" }], hat: null, hair: { color: "#8A8078", theta: 0.6 } } },
  neptune: { color: "#7fe8ff", hat: "crown", style: { ...BASE, skin: "#8FD8CC", skinShade: [0.74, 0.8, 0.94], width: 1.3, size: 1.22, clothes: [{ t: "plain", color: "#2A6FA8" }, { t: "band", s0: 0.3, s1: 0.48, color: "#F2C53D" }], hat: null, hair: { color: "#EAF6F4", theta: 0.72 }, mark: { t: "mustache" } } },
  devil: { color: "#ff6a5a", hat: "horns", style: { ...BASE, skin: "#E8583F", skinShade: [0.74, 0.6, 0.74], width: 0.92, clothes: [{ t: "plain", color: "#3A1626" }, { t: "band", s0: 0.4, s1: 0.5, color: "#F2B92E" }], hat: null } },
  witch: { color: "#b6f07a", hat: "witchhat", style: { ...BASE, skin: "#A8D27A", skinShade: [0.74, 0.78, 0.8], width: 0.9, size: 0.94, clothes: [{ t: "plain", color: "#4B2C6E" }, { t: "band", s0: 0.42, s1: 0.52, color: "#E07A2C" }], hat: null, hair: { color: "#D8D4E4", theta: 0.76 } } },
  ghost: { color: "#c8f4ff", style: { ...BASE, stripeA: "#7FB4C8", stripeB: "#D8F0F4", skin: "#D4F2F6", skinShade: [0.78, 0.86, 0.98], bandana: "#5E94AC", dots: "#D8F0F4" } },
  davy: { color: "#7fe0c0", hat: "seaweed", style: { ...BASE, skin: "#7FC4B0", skinShade: [0.68, 0.78, 0.86], width: 1.2, size: 1.14, clothes: COAT("#1F4650", "#A8D8C8", "#6A4A2A", "#C8E8B0"), hat: { t: "tricorn", color: "#17323A", trim: "#7FC4B0" }, mark: { t: "mustache" } } },
  imp: { color: "#ffd36a", style: { ...BASE, skin: "#F2C79A", size: 0.62, width: 1.2, clothes: [{ t: "plain", color: "#F2C53D" }, { t: "band", s0: 0.35, s1: 0.5, color: "#7A4326" }], hat: null, hair: { color: "#E07A2C", theta: 0.6, amp: 0.12, spikes: 12 }, mark: { t: "mustache" } } },
  skipper: { color: "#ffc07a", hat: "cap", style: { ...BASE, width: 1.12, size: 1.04, clothes: COAT("#27406E", "#F4EEE2", "#1C2C4E"), hat: null, hair: { color: "#5A3A28", theta: 0.75 }, mark: { t: "mustache" } } },
  girl: { color: "#ffb0c8", style: { ...BASE, size: 0.66, width: 1.0, clothes: [{ t: "plain", color: "#E86A8A" }, { t: "band", s0: 0.42, s1: 0.54, color: "#FFF3E3" }], hat: null, hair: { color: "#8A5230", theta: 0.74 }, ponytail: { color: "#8A5230", band: "#FFF3E3", az: 2.4 } } },
  mermaid: { color: "#ffa8dc", style: { ...BASE, skin: "#FFE4D0", width: 0.86, clothes: [{ t: "plain", color: "#2FB59A" }, { t: "band", s0: 0.66, s1: 1.28, color: "#FFE4D0" }, { t: "band", s0: 0.72, s1: 0.92, color: "#B45CC8" }], hat: null, hair: { color: "#E85A9A", theta: 0.72 }, ponytail: { color: "#E85A9A", band: "#F6D24A", az: 2.3, length: 1.2 } } },
};
const over = (w: string, o: Partial<Style3>): Style3 => ({ ...CAST[w].style, ...o });
/** wear=<name> */
export const WEAR: Record<string, Style3> = {
  bare: over("captain", { clothes: [{ t: "stripes", a: "#F0507A", b: "#FFF6F0" }], hat: null }), nohat: over("captain", { hat: null }),
  bald: over("captain", { hat: null, hair: undefined, hairs: 3 }), green: over("captain", { clothes: COAT("#2F9A4F", "#F8EEDF", "#F2B92E"), hat: { t: "tricorn", color: "#1E6B38", trim: "#F2B92E" } }),
  deadcoat: over("sailor", { clothes: COAT("#4E5C7A", "#D8E4EA", "#8A6A3A", "#D8D8D8") }), tailor: over("sailor", { clothes: [{ t: "plain", color: "#0E97A0" }, { t: "open", s0: 0.3, s1: 1.28, a0: 0.2, a1: 0.4, inner: "#FFF3E3" }] }),
  shabby: over("captain", { clothes: [{ t: "plain", color: "#8A7A5A" }, { t: "ribs", s0: 0.5, s1: 0.95, n: 3, color: "#5A4A34" }], hat: null }), sailorbald: over("sailor", { hat: null, hairs: 3 }),
};
