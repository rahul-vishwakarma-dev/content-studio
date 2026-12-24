// Oops Ahoy engine · THE CAST: data only. Invented characters. `hat` = a picture prop that this character always wears.
import type { Style3 } from "../../kit/character/build";
const SH: [number, number, number] = [0.82, 0.78, 0.94];
const BASE = { stripeA: "#E54826", stripeB: "#F9F0E7", bandana: "#E13525", dots: "#FBEDE6", skin: "#FFF3E3", skinShade: SH };
const COAT = (c: string, inner: string, sash: string, btn = "#F2B92E"): Style3["clothes"] => [{ t: "plain", color: c }, { t: "open", s0: 0.46, s1: 1.28, a0: 0.1, a1: 0.32, inner }, { t: "buttons", ang: 0.5, s0: 0.62, s1: 0.94, n: 3, r: 0.045, color: btn }, { t: "buttons", ang: -0.5, s0: 0.62, s1: 0.94, n: 3, r: 0.045, color: btn }, { t: "band", s0: 0.28, s1: 0.46, color: sash }];
export type Who = { style: Style3; hat?: string; color: string };
type C3 = Style3["clothes"][number];
const plain = (color: string): C3 => ({ t: "plain", color }), belt = (color: string): C3 => ({ t: "band", s0: 0.28, s1: 0.42, color }), shirt = (inner: string): C3 => ({ t: "open", s0: 0.46, s1: 1.28, a0: 0.1, a1: 0.32, inner });
const M = (color: string, clothes: C3[], o: Partial<Style3> = {}, hat?: string): Who => ({ color, hat, style: { ...BASE, hat: null, clothes, ...o } });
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
  // ---------- the history films: M(colour of the captions, clothes, more). Everyday people of any century; `hat` = a picture ----------
  brown: M("#ffc890", [plain("#7A5236"), shirt("#F4E3B4"), belt("#4A2E20")], { skin: "#8A5A3E", skinShade: [0.74, 0.68, 0.8], hair: { color: "#1E1618", theta: 0.6 } }),
  gent: M("#cfd6ff", COAT("#2E3450", "#F8EEDF", "#6A2A3A"), { hair: { color: "#6A4A34", theta: 0.74 }, mark: { t: "mustache" } }, "tophat"),
  gent2: M("#ffe0b0", COAT("#5A4632", "#F8EEDF", "#2E6A5A"), { hair: { color: "#C8A060", theta: 0.76 } }),
  cooper: M("#d8d8e8", [plain("#22222E"), shirt("#FFFFFF"), { t: "band", s0: 0.0, s1: 0.1, color: "#16161E" }], { hair: { color: "#1C1A20", theta: 0.72 } }, "shades"),
  steward: M("#8fd0ff", [plain("#2F6FC0"), belt("#FFF3E3"), { t: "buttons", ang: 0, s0: 0.6, s1: 1.0, n: 2, r: 0.045, color: "#F2C53D" }], { width: 0.92, hair: { color: "#8A4A2A", theta: 0.78 }, ponytail: { color: "#8A4A2A", band: "#FFF3E3", az: 2.4 } }, "pillbox"),
  officer: M("#c8e08a", COAT("#6E7A4A", "#E8DEB8", "#7A4A2A"), { width: 1.05, hair: { color: "#4A3426", theta: 0.72 } }, "armycap"),
  hiker: M("#ff9a8a", [plain("#C8402E"), belt("#5A3A26"), { t: "buttons", ang: 0, s0: 0.5, s1: 1.1, n: 3, r: 0.05, color: "#FFF3E3" }], { width: 1.08 }, "bobble"),
  hiker2: M("#a8f0b0", [plain("#E0A030"), belt("#5A3A26")], { width: 1.0, hair: { color: "#4A2E20", theta: 0.8 }, ponytail: { color: "#4A2E20", band: "#C8402E", az: 2.4 } }, "bobblegreen"),
  farmer: M("#ffd890", [{ t: "stripes", a: "#C8483A", b: "#F8E8D8" }, { t: "panel", s0: 0, s1: 0.8, a: 0.9, color: "#3B68A8" }, { t: "buttons", ang: 0.45, s0: 0.72, s1: 0.8, n: 1, r: 0.06, color: "#F2C53D" }, { t: "buttons", ang: -0.45, s0: 0.72, s1: 0.8, n: 1, r: 0.06, color: "#F2C53D" }], { width: 1.12, hat: { t: "straw", color: "#E8C878", band: "#8A4A2A" }, hair: { color: "#B5723A", theta: 0.78 } }),
  wife: M("#ffb8c8", [plain("#C8607A"), { t: "panel", s0: 0, s1: 0.86, a: 0.9, color: "#FFF6E4" }], { hair: { color: "#5A3422", theta: 0.74 }, ponytail: { color: "#5A3422", band: "#FFF3E3", az: 2.5 } }),
  prof: M("#d8f0c0", [plain("#8A6A42"), shirt("#FFF6E4"), belt("#5A3A26")], { hair: { color: "#C8C4BC", theta: 0.66 }, mark: { t: "mustache" } }, "specs"),
  coder: M("#c0e8ff", [plain("#4A7A9A"), { t: "band", s0: 0.98, s1: 1.09, color: "#FFF6E4" }, belt("#2E4A5E")], { width: 0.94, hair: { color: "#C87A3A", theta: 0.78 }, ponytail: { color: "#C87A3A", band: "#FFF3E3", az: 2.4 } }, "specs"),
  pope: M("#ffe08a", [plain("#FBF4E6"), { t: "open", s0: 0, s1: 1.28, a0: 0.16, a1: 0.42, inner: "#C8303A" }, belt("#F2C53D")], { width: 1.1, hair: { color: "#6A4A34", theta: 0.7 } }, "mitre"),
  deadpope: M("#c8e0c0", [plain("#E8DCC0"), { t: "open", s0: 0, s1: 1.28, a0: 0.16, a1: 0.42, inner: "#8A3A4A" }, belt("#C8A03A")], { skin: "#A8C0A0", skinShade: [0.74, 0.76, 0.84], width: 1.02, hairs: 3 }, "mitre"),
  thief: M("#ffe07a", [plain("#F4F0E6"), { t: "open", s0: 0.7, s1: 1.28, a0: 0.12, a1: 0.3, inner: "#6A7A9A" }, belt("#C8C0B0")], { hair: { color: "#1E181C", theta: 0.72 }, mark: { t: "mustache" } }),
  guard: M("#9ab8ff", COAT("#2F4A86", "#2F4A86", "#C8303A"), { width: 1.1, hair: { color: "#7A5236", theta: 0.76 }, mark: { t: "mustache" } }, "kepi"),
  worker: M("#ffc07a", [plain("#5E8AA8"), { t: "panel", s0: 0, s1: 0.86, a: 0.95, color: "#3E6480" }], { width: 1.1, hair: { color: "#C8622A", theta: 0.7 } }),
  governor: M("#ffd8a0", [plain("#5A3A2A"), { t: "band", s0: 0.94, s1: 1.1, color: "#FFFFFF" }, { t: "buttons", ang: 0, s0: 0.45, s1: 0.9, n: 4, r: 0.04, color: "#F2C53D" }, belt("#2E1E1A")], { hair: { color: "#A8743E", theta: 0.76 }, mark: { t: "mustache" } }, "buckle"),
  painter: M("#ffb08a", [{ t: "stripes", a: "#2E4A8A", b: "#FFFFFF" }], { width: 1.0, hair: { color: "#1C181C", theta: 0.6 } }),
  soldier: M("#e0d090", [plain("#A8935E"), belt("#5A3A26"), { t: "buttons", ang: 0, s0: 0.5, s1: 1.1, n: 3, r: 0.045, color: "#F2C53D" }], { hair: { color: "#B5823A", theta: 0.74 } }, "beret"),
  soldier2: M("#c8e0a0", [plain("#8A8450"), belt("#5A3A26")], { width: 1.1, hair: { color: "#3A2A20", theta: 0.74 }, mark: { t: "mustache" } }, "beret"),
  conman: M("#ffb07a", COAT("#B3263A", "#F8EEDF", "#2A3E7A"), { width: 1.06, hair: { color: "#A8522A", theta: 0.72 } }, "bicorne"),
  greenboy: M("#b0f090", [plain("#C8B48A"), belt("#7A5A3A")], { size: 0.66, skin: "#8FCC6A", skinShade: [0.74, 0.8, 0.8], hair: { color: "#3E6A34", theta: 0.68 } }),
  greengirl: M("#b0f090", [plain("#D8C49A"), belt("#5A7A4A")], { size: 0.72, skin: "#8FCC6A", skinShade: [0.74, 0.8, 0.8], hair: { color: "#3E6A34", theta: 0.76 }, ponytail: { color: "#3E6A34", band: "#F2C53D", az: 2.4 } }),
  greenwoman: M("#ffd8a8", [plain("#4E8A6A"), belt("#F4E3B4")], { width: 0.94, skin: "#F8E8D0", hair: { color: "#7A6A34", theta: 0.76 }, ponytail: { color: "#7A6A34", band: "#F2C53D", az: 2.4 } }),
  juliane: M("#fff0a0", [plain("#F2C53D"), { t: "band", s0: 0.42, s1: 0.52, color: "#FFF6E4" }], { width: 0.9, hair: { color: "#E8C060", theta: 0.76 }, ponytail: { color: "#E8C060", band: "#FFF6E4", az: 2.4 } }),
  logger: M("#ffc090", [{ t: "stripes", a: "#A8322A", b: "#3A2A2A" }], { skin: "#C98E66", skinShade: [0.78, 0.72, 0.86], width: 1.12, hat: { t: "straw", color: "#D8B870", band: "#3E6A4A" }, hair: { color: "#231A1E", theta: 0.8 }, mark: { t: "mustache" } }),
  boss: M("#e0c8ff", [plain("#3A3A4E"), shirt("#FFFFFF"), belt("#22222E")], { width: 1.3, hairs: 3, mark: { t: "mustache" } }, "tophat"),
  prisoner: M("#d0d0e8", [plain("#5A5A6E"), { t: "band", s0: 0.94, s1: 1.1, color: "#F8F0E0" }, belt("#3A3A4A")], { hair: { color: "#4A3A30", theta: 0.8 } }),
  king: M("#ffe07a", COAT("#3B4AA8", "#FFF6E4", "#C8303A"), { width: 1.14, hair: { color: "#5A3A26", theta: 0.84 } }, "crown"),
  major: M("#c0d8c0", COAT("#5A6A48", "#E8DEB8", "#8A6A3A"), { skin: "#C8D4D0", skinShade: [0.76, 0.8, 0.9], hair: { color: "#6A5A48", theta: 0.72 } }, "armycap"),
  german: M("#c8d0d8", COAT("#7A828E", "#7A828E", "#3A3E48"), { width: 1.08, hair: { color: "#D8C088", theta: 0.72 } }, "armycap"),
  fakecop: M("#a8c0ff", [plain("#2F4A86"), belt("#16161E"), { t: "buttons", ang: 0, s0: 0.5, s1: 1.1, n: 4, r: 0.04, color: "#F2C53D" }], { hair: { color: "#2A2024", theta: 0.74 }, mark: { t: "mustache" } }, "copcap"),
  fakecop2: M("#a8c0ff", [plain("#2F4A86"), belt("#16161E"), { t: "buttons", ang: 0, s0: 0.5, s1: 1.1, n: 4, r: 0.04, color: "#F2C53D" }], { width: 1.14, hair: { color: "#8A5A30", theta: 0.74 }, mark: { t: "mustache" } }, "copcap"),
  judge: M("#ffd0d0", [plain("#1E1C28"), { t: "band", s0: 0.94, s1: 1.1, color: "#FFFFFF" }], { width: 1.14, hair: { color: "#F4F0E8", theta: 0.86 } }),
  guard2: M("#9ab8ff", COAT("#2F4A86", "#2F4A86", "#C8303A"), { hair: { color: "#2A2024", theta: 0.76 } }, "kepi"),
  jailer: M("#ffc08a", COAT("#5A4A6A", "#F8EEDF", "#A8743E"), { width: 1.2, hair: { color: "#8A6A4A", theta: 0.78 }, mark: { t: "mustache" } }),
  german2: M("#c8d0d8", COAT("#7A828E", "#7A828E", "#3A3E48"), { hair: { color: "#6A4A34", theta: 0.72 } }, "armycap"),
  guard3: M("#ffd0a0", [plain("#5A6A8A"), belt("#22222E")], { width: 0.98, hair: { color: "#A8622E", theta: 0.84, amp: 0.05, spikes: 12 } }),
  oldlady: M("#ffc8f0", [plain("#8A6AB0"), { t: "band", s0: 0.86, s1: 1.0, color: "#FFF6E4" }], { size: 0.92, width: 1.1, hair: { color: "#ECE8F0", theta: 0.8, amp: 0.06, spikes: 10 } }, "specs"),
  boy: M("#a8e8ff", [{ t: "stripes", a: "#3B9AC4", b: "#FFF6E4" }], { size: 0.66, hair: { color: "#E0A040", theta: 0.66, amp: 0.08, spikes: 12 } }),
};
const over = (w: string, o: Partial<Style3>): Style3 => ({ ...CAST[w].style, ...o });
/** wear=<name> */
export const WEAR: Record<string, Style3> = {
  bare: over("captain", { clothes: [{ t: "stripes", a: "#F0507A", b: "#FFF6F0" }], hat: null }), nohat: over("captain", { hat: null }),
  bald: over("captain", { hat: null, hair: undefined, hairs: 3 }), green: over("captain", { clothes: COAT("#2F9A4F", "#F8EEDF", "#F2B92E"), hat: { t: "tricorn", color: "#1E6B38", trim: "#F2B92E" } }),
  deadcoat: over("sailor", { clothes: COAT("#4E5C7A", "#D8E4EA", "#8A6A3A", "#D8D8D8") }), tailor: over("sailor", { clothes: [{ t: "plain", color: "#0E97A0" }, { t: "open", s0: 0.3, s1: 1.28, a0: 0.2, a1: 0.4, inner: "#FFF3E3" }] }),
  shabby: over("captain", { clothes: [{ t: "plain", color: "#8A7A5A" }, { t: "ribs", s0: 0.5, s1: 0.95, n: 3, color: "#5A4A34" }], hat: null }), sailorbald: over("sailor", { hat: null, hairs: 3 }),
};
