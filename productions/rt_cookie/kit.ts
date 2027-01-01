// Blocky toy-plastic kit, second version: more detail on people, faces that talk, a monster with knees, elbows and moods.
// Structure follows the MIT skill github.com/playlikemen/roblox-reels-skill. Everything drawn here is original: no Roblox logo, avatar, face or sound.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
export type V = [number, number, number];
const mats = new Map<string, THREE.MeshStandardMaterial>();
export const plastic = (c: string, glow = 0, rough = 0.5, metal = 0) => {
  const k = `${c}|${glow}|${rough}|${metal}`;
  if (!mats.has(k)) mats.set(k, new THREE.MeshStandardMaterial({ color: c, roughness: rough, metalness: metal, emissive: glow ? c : "#000000", emissiveIntensity: glow }));
  return mats.get(k)!;
};
const geos = new Map<string, THREE.BufferGeometry>();
const memo = (k: string, f: () => THREE.BufferGeometry) => { if (!geos.has(k)) geos.set(k, f()); return geos.get(k)!; };
export const rgeo = (w: number, h: number, d: number, r: number) => memo(`${w}|${h}|${d}|${r}`, () => r > 0 ? new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.05, h / 2.05, d / 2.05)) : new THREE.BoxGeometry(w, h, d));
type M = string | THREE.Material;
export const mesh = (p: THREE.Object3D, g: THREE.BufferGeometry, c: M, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(g, typeof c === "string" ? plastic(c) : c); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; p.add(m); return m; };
export const box = (p: THREE.Object3D, w: number, h: number, d: number, c: M, x = 0, y = 0, z = 0, r = 0.06) => mesh(p, rgeo(w, h, d, r), c, x, y, z);
export const cyl = (p: THREE.Object3D, r1: number, r2: number, h: number, c: M, x = 0, y = 0, z = 0) => mesh(p, memo(`c${r1}|${r2}|${h}`, () => new THREE.CylinderGeometry(r1, r2, h, 32)), c, x, y, z);
export const ball = (p: THREE.Object3D, r: number, c: M, x = 0, y = 0, z = 0) => mesh(p, memo(`b${r}`, () => new THREE.SphereGeometry(r, 24, 16)), c, x, y, z);
export const tex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep?: [number, number]) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t;
};
export const pic = (t: THREE.Texture, rough = .8) => new THREE.MeshStandardMaterial({ map: t, roughness: rough });
export const rnd = (i: number) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
export const clamp = (x: number) => Math.min(1, Math.max(0, x));
export const ease = (x: number) => { const t = clamp(x); return t * t * t * (t * (t * 6 - 15) + 10); };
export const snap = (x: number) => { const t = clamp(x) - 1; return 1 + 2.4 * t * t * t + 1.4 * t * t; };
export const mixV = (a: V, b: V, t: number): V => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const DOWN = new THREE.Vector3(0, -1, 0);

// ---------- faces ----------
export type Face = "calm" | "worried" | "terror" | "smile" | "happy" | "sad" | "sick" | "awe";
const F: Record<Face, { R: number; pr: number; inn: number; out: number; lid?: number }> = {
  calm: { R: 54, pr: 31, inn: 132, out: 134 }, worried: { R: 56, pr: 29, inn: 108, out: 144 }, terror: { R: 68, pr: 18, inn: 88, out: 122 }, smile: { R: 54, pr: 33, inn: 122, out: 130 },
  happy: { R: 58, pr: 37, inn: 104, out: 118 }, sad: { R: 54, pr: 34, inn: 112, out: 152, lid: .28 }, sick: { R: 54, pr: 20, inn: 128, out: 150, lid: .42 }, awe: { R: 64, pr: 34, inn: 88, out: 100 } };
const faces = new Map<string, THREE.Texture>();
export const face = (e: Face, lx = 0, ly = 0, blink = false, talk = 0, kid = false) => {
  lx = Math.round(lx * 4) / 4; ly = Math.round(ly * 4) / 4; const k = `${e}|${lx}|${ly}|${blink}|${talk}|${kid}`;
  if (!faces.has(k)) faces.set(k, tex(512, 512, (g) => {
    const p = F[e], ink = "#1b1416"; g.lineCap = g.lineJoin = "round";
    if (kid) { g.fillStyle = "#b5633f88"; for (const [x, y] of [[96, 306], [124, 322], [152, 304], [360, 304], [388, 322], [416, 306]]) { g.beginPath(); g.arc(x, y, 7, 0, 7); g.fill(); } }
    g.fillStyle = e === "sick" ? "#6fae5555" : "#ff7a6a3c"; for (const x of [112, 400]) { g.beginPath(); g.ellipse(x, 318, 46, 28, 0, 0, 7); g.fill(); }
    for (const s of [-1, 1]) {
      const x = 256 + s * 88, y = 226, R = p.R;
      if (blink) { g.strokeStyle = ink; g.lineWidth = 15; g.beginPath(); g.moveTo(x - 42, y + 6); g.quadraticCurveTo(x, y + 28, x + 42, y + 6); g.stroke(); }
      else {
        g.save(); g.fillStyle = "#fff"; g.beginPath(); g.ellipse(x, y, R, R * 1.18, 0, 0, 7); g.fill(); g.clip();
        g.fillStyle = "#c9d6ee"; g.fillRect(x - 80, y - 90, 160, 34); const px = x + lx * (R - p.pr), py = y + ly * (R * 1.1 - p.pr) + 2;
        g.fillStyle = "#5b3518"; g.beginPath(); g.ellipse(px, py, p.pr, p.pr * 1.15, 0, 0, 7); g.fill(); g.fillStyle = ink; g.beginPath(); g.ellipse(px, py, p.pr * .68, p.pr * .8, 0, 0, 7); g.fill();
        g.fillStyle = "#fff"; g.beginPath(); g.arc(px - p.pr * .36, py - p.pr * .42, p.pr * .32, 0, 7); g.arc(px + p.pr * .34, py + p.pr * .4, p.pr * .15, 0, 7); g.fill();
        if (p.lid) { g.fillStyle = e === "sick" ? "#a9c08a" : "#d9a37c"; g.fillRect(x - 80, y - R * 1.2, 160, R * 2.4 * p.lid); g.fillStyle = ink; g.fillRect(x - 80, y - R * 1.2 + R * 2.4 * p.lid, 160, 9); } g.restore();
        g.strokeStyle = ink; g.lineWidth = 10; g.beginPath(); g.ellipse(x, y, R, R * 1.18, 0, 0, 7); g.stroke();
      }
      g.strokeStyle = "#3a2317"; g.lineWidth = 21; g.beginPath(); g.moveTo(256 + s * 40, p.inn); g.quadraticCurveTo(256 + s * 92, Math.min(p.inn, p.out) - 10, 256 + s * 142, p.out); g.stroke();
    }
    g.fillStyle = "#00000026"; g.beginPath(); g.ellipse(256, 300, 20, 11, 0, 0, 7); g.fill();
    g.strokeStyle = ink; g.lineWidth = 13; const my = 384;
    const open = (rx: number, ry: number, tongue = true, teeth = true) => { g.save(); g.beginPath(); g.ellipse(256, my, rx, ry, 0, 0, 7); g.fillStyle = "#3b1018"; g.fill(); g.clip(); if (tongue) { g.fillStyle = "#e0606a"; g.beginPath(); g.ellipse(256, my + ry * .75, rx * .7, ry * .5, 0, 0, 7); g.fill(); } if (teeth) { g.fillStyle = "#fff"; g.fillRect(256 - rx, my - ry, rx * 2, ry * .42); } g.restore(); g.beginPath(); g.ellipse(256, my, rx, ry, 0, 0, 7); g.stroke(); };
    if (talk === 1) open(38, 24); else if (talk === 2) open(30, 42);
    else if (e === "terror") open(52, 62); else if (e === "awe") open(26, 34, true, false);
    else if (e === "happy") { g.save(); g.beginPath(); g.moveTo(176, 350); g.quadraticCurveTo(256, 372, 336, 350); g.quadraticCurveTo(326, 446, 256, 446); g.quadraticCurveTo(186, 446, 176, 350); g.fillStyle = "#3b1018"; g.fill(); g.clip(); g.fillStyle = "#fff"; g.fillRect(170, 345, 172, 36); g.fillStyle = "#e0606a"; g.beginPath(); g.ellipse(256, 440, 48, 26, 0, 0, 7); g.fill(); g.restore(); g.stroke(); }
    else if (e === "smile") { g.beginPath(); g.moveTo(196, 366); g.quadraticCurveTo(256, 420, 316, 366); g.stroke(); }
    else if (e === "sad") { g.beginPath(); g.moveTo(206, 400); g.quadraticCurveTo(256, 356, 306, 400); g.stroke(); }
    else if (e === "worried") { g.beginPath(); g.moveTo(196, 388); g.bezierCurveTo(216, 362, 236, 404, 256, 382); g.bezierCurveTo(276, 360, 296, 404, 316, 380); g.stroke(); }
    else if (e === "sick") { g.beginPath(); g.moveTo(180, 384); g.bezierCurveTo(206, 346, 230, 420, 256, 384); g.bezierCurveTo(282, 346, 306, 420, 332, 380); g.stroke(); g.fillStyle = "#7ed957"; g.beginPath(); g.ellipse(318, 410, 12, 24, 0, 0, 7); g.fill(); }
    else { g.beginPath(); g.moveTo(212, 380); g.quadraticCurveTo(256, 396, 300, 380); g.stroke(); }
  }));
  return faces.get(k)!;
};

// ---------- people ----------
export type Look = { skin: string; top: string; legs: string; hair: string; style: "boy" | "bun" | "long" | "short" | "bald"; hat?: "cap" | "chef" | "top" | "beanie"; hatC?: string; apron?: boolean; sash?: boolean; tash?: boolean; hoodie?: boolean; stripe?: string; dress?: boolean; glasses?: boolean; size?: number };
export class Char {
  root = new THREE.Group(); hips = new THREE.Group(); head = new THREE.Group(); armL = new THREE.Group(); armR = new THREE.Group(); legL = new THREE.Group(); legR = new THREE.Group(); handL = new THREE.Group(); handR = new THREE.Group();
  fm = new THREE.MeshStandardMaterial({ transparent: true, roughness: .55, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false });
  skinM: THREE.MeshStandardMaterial; skin0: THREE.Color;
  constructor(public L: Look) {
    const { top, legs, hair } = L, hi = this.hips, sk = new THREE.MeshStandardMaterial({ color: L.skin, roughness: .55 }); this.skinM = sk; this.skin0 = new THREE.Color(L.skin);
    this.root.add(hi); this.root.scale.setScalar(L.size ?? 1); hi.position.y = 2;
    for (const [g, s] of [[this.legL, -1], [this.legR, 1]] as const) { g.position.set(s * .5, 0, 0); hi.add(g); box(g, .97, 1.75, .97, legs, 0, -.85, 0, .1); box(g, 1, .2, 1, new THREE.Color(legs).multiplyScalar(.75).getStyle(), 0, -1.45, 0, .06);
      box(g, 1.02, .36, 1.3, "#f4f4f0", 0, -1.82, .14, .12); box(g, 1, .3, 1.2, L.hoodie ? "#2b62d9" : "#37313d", 0, -1.62, .1, .12); if (L.hoodie) for (let i = 0; i < 2; i++) box(g, .5, .06, .1, "#ffffff", 0, -1.5, .5 - i * .18, .02); }
    const shirt = L.stripe ? pic(tex(256, 256, (g) => { g.fillStyle = top; g.fillRect(0, 0, 256, 256); g.fillStyle = L.stripe!; for (let i = 0; i < 4; i++) g.fillRect(0, i * 64 + 18, 256, 24); }), .75) : plastic(top, 0, .7);
    box(hi, 2, 2, 1.04, shirt, 0, 1, 0, .12);
    if (L.dress) box(hi, 2.25, 1, 1.3, shirt, 0, -.2, 0, .16);
    if (!L.hoodie && !L.dress) box(hi, 2.04, .24, 1.08, "#2c2430", 0, .1, 0, .05), box(hi, .36, .26, .08, plastic("#ffcf3f", 0, .3, .5), 0, .1, .55, .03);
    if (L.hoodie) {
      const dk = new THREE.Color(top).multiplyScalar(.72).getStyle(); box(hi, 2.06, .28, 1.1, dk, 0, .14, 0, .08); box(hi, 1.3, .62, .12, dk, 0, .55, .52, .06); box(hi, 1.5, .5, 1.2, dk, 0, 2.02, -.16, .2);
      for (const s of [-1, 1]) { box(hi, .09, .62, .09, "#ffffff", s * .24, 1.62, .55, .04); box(hi, .12, .14, .12, "#dfe6f2", s * .24, 1.28, .55, .04); }
      const sh = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5, r = i % 2 ? .17 : .38; i ? sh.lineTo(Math.sin(a) * r, Math.cos(a) * r) : sh.moveTo(0, r); } mesh(hi, new THREE.ExtrudeGeometry(sh, { depth: .05, bevelEnabled: true, bevelSize: .02, bevelThickness: .02 }), "#ffd83a", 0, 1.1, .54);
    } else { for (const s of [-1, 1]) box(hi, .5, .2, .12, "#ffffff", s * .28, 1.92, .5, .04).rotation.z = s * .5; for (let i = 0; i < 2; i++) box(hi, .13, .13, .08, "#fff6df", 0, 1.45 - i * .45, .54, .03); }
    if (L.apron) { box(hi, 1.6, 2.1, .12, "#fbfaf4", 0, .6, .56, .05); box(hi, .9, .5, .1, "#e9e5d8", 0, .35, .64, .04); }
    if (L.sash) { const s = box(hi, .4, 2.65, 1.14, "#e8352c", 0, 1, 0, .05); s.rotation.z = .74; cyl(hi, .3, .3, .1, plastic("#ffcf3f", 0, .3, .5), .5, .55, .6).rotation.x = Math.PI / 2; }
    for (const [g, h, s] of [[this.armL, this.handL, -1], [this.armR, this.handR, 1]] as const) { g.position.set(s * 1.5, 1.72, 0); hi.add(g); box(g, .95, 1.5, .97, shirt, 0, -.5, 0, .11); if (L.hoodie) box(g, 1, .24, 1.02, new THREE.Color(top).multiplyScalar(.72).getStyle(), 0, -1.2, 0, .08); box(g, .88, .58, .9, sk, 0, -1.48, 0, .18); h.position.set(0, -1.75, 0); g.add(h); }
    const H = this.head; H.position.y = 2; hi.add(H); box(H, 1.66, 1.52, 1.52, sk, 0, .79, 0, .34); for (const s of [-1, 1]) box(H, .2, .42, .34, sk, s * .86, .74, 0, .1);
    const f = new THREE.Mesh(new THREE.PlaneGeometry(1.38, 1.38), this.fm); f.position.set(0, .8, .778); H.add(f);
    const hm = plastic(hair, 0, .65), h = (w: number, hh: number, d: number, x: number, y: number, z: number, rz = 0, rx = 0) => { const m = box(H, w, hh, d, hm, x, y, z, .14); m.rotation.z = rz; m.rotation.x = rx; };
    if (L.style !== "bald") { h(1.78, .46, 1.7, 0, 1.52, -.03); h(1.78, 1.2, .44, 0, 1.05, -.68); h(.2, .66, .8, -.84, 1.2, -.34); h(.2, .66, .8, .84, 1.2, -.34); }
    if (L.style === "boy") { h(.52, .5, .34, -.52, 1.36, .74, .35); h(.5, .6, .34, -.06, 1.38, .78, .2); h(.5, .44, .34, .42, 1.42, .74, -.15); h(.34, .36, .34, .72, 1.36, .62, -.4); }
    if (L.style === "boy" && !L.hat) { h(.42, .62, .42, .2, 1.86, -.1, -.45, -.3); h(.38, .52, .38, -.28, 1.86, -.15, .35, -.3); }
    if (L.style === "short") { h(.9, .34, .3, -.34, 1.48, .74, .08); h(.8, .3, .3, .42, 1.5, .74, -.1); }
    if (L.style === "bun") { ball(H, .52, hm, 0, 2.05, -.35); h(1.7, .28, .3, 0, 1.5, .72); }
    if (L.style === "long") { h(1.84, 2.1, .5, 0, .5, -.72); for (const s of [-1, 1]) h(.26, 1.7, .8, s * .9, .62, -.3); h(.9, .46, .32, -.4, 1.42, .74, .22); h(.86, .4, .32, .42, 1.45, .74, -.2); }
    const hc = L.hatC ?? "#2b62d9";
    if (L.hat === "cap") { box(H, 1.86, .6, 1.8, hc, 0, 1.72, -.06, .26); box(H, 1.3, .13, .55, new THREE.Color(hc).multiplyScalar(.8).getStyle(), 0, 1.56, -1.12, .06).rotation.x = -.1; ball(H, .1, "#ffffff", 0, 2.05, -.06); box(H, .9, .2, .1, "#ffd83a", 0, 1.56, .84, .04); }
    if (L.hat === "beanie") { box(H, 1.86, .75, 1.8, hc, 0, 1.72, -.02, .3); box(H, 1.92, .3, 1.86, new THREE.Color(hc).multiplyScalar(.75).getStyle(), 0, 1.42, -.02, .1); ball(H, .3, "#ffffff", 0, 2.25, 0); }
    if (L.hat === "chef") { cyl(H, .82, .78, .7, "#ffffff", 0, 1.95, 0); for (let i = 0; i < 6; i++) ball(H, .5, "#ffffff", Math.cos(i * 1.05) * .5, 2.5, Math.sin(i * 1.05) * .5); ball(H, .62, "#ffffff", 0, 2.7, 0); }
    if (L.hat === "top") { cyl(H, 1.25, 1.25, .12, "#241d33", 0, 1.7, 0); cyl(H, .88, .8, 1.5, "#241d33", 0, 2.45, 0); cyl(H, .84, .83, .3, "#e8352c", 0, 1.95, 0); }
    if (L.tash) for (const s of [-1, 1]) { const m = box(H, .5, .2, .2, hair === "#f3cba6" ? "#777" : hair, s * .24, .46, .84, .09); m.rotation.z = -s * .22; }
    if (L.glasses) { for (const s of [-1, 1]) { const t = mesh(H, new THREE.TorusGeometry(.26, .045, 10, 28), "#2a2233", s * .3, .87, .84); t.castShadow = false; } box(H, .16, .05, .05, "#2a2233", 0, .88, .85, .02); }
    this.set("calm");
  }
  set(e: Face, lx = 0, ly = 0, blink = false, talk = 0) { const t = face(e, lx, ly, blink, talk, !!this.L.hoodie); if (this.fm.map !== t) { this.fm.map = t; this.fm.needsUpdate = true; } this.skinM.color.copy(this.skin0); if (e === "sick") this.skinM.color.lerp(new THREE.Color("#8fc46a"), .5); }
  at(x: number, y: number, z: number, ry = 0) { this.root.visible = true; this.root.position.set(x, y, z); this.root.rotation.y = ry; return this; }
  rest() { for (const g of [this.hips, this.head, this.armL, this.armR, this.legL, this.legR]) g.rotation.set(0, 0, 0); this.hips.position.y = 2; this.root.visible = false; }
  run(f: number, sp = .55, amp = .9) { const s = Math.sin(f * sp) * amp; this.legL.rotation.x = s; this.legR.rotation.x = -s; this.armL.rotation.x = -s; this.armR.rotation.x = s; this.hips.position.y = 2 + Math.abs(Math.cos(f * sp)) * .2; this.hips.rotation.x = amp * .14; }
  sit() { this.hips.position.y = .5; this.legL.rotation.set(-1.5, -.18, 0); this.legR.rotation.set(-1.5, .18, 0); }
  /** both hands in front of the chest, `up` lifts them */
  hold(up = 0) { this.armL.rotation.set(-1.25 - up, 0, .42); this.armR.rotation.set(-1.25 - up, 0, -.42); }
  breathe(f: number, k = 1) { this.hips.position.y += Math.sin(f * .11 + k * 2) * .025; this.head.rotation.z += Math.sin(f * .05 + k) * .02; }
}

// ---------- the monster ----------
export type Mouth = "grin" | "smile" | "sad" | "o" | "laugh" | "flat";
const mouths = new Map<Mouth, THREE.Texture>();
const mouthTex = (m: Mouth) => { if (!mouths.has(m)) mouths.set(m, tex(512, 256, (g) => {
  g.lineCap = g.lineJoin = "round";
  if (m === "grin" || m === "laugh") { const d = m === "laugh" ? 246 : 200; g.fillStyle = "#3d0510"; g.beginPath(); g.moveTo(10, 20); g.quadraticCurveTo(256, 90, 502, 20); g.quadraticCurveTo(470, d, 256, d); g.quadraticCurveTo(42, d, 10, 20); g.fill(); g.save(); g.clip(); if (m === "laugh") { g.fillStyle = "#d9566b"; g.beginPath(); g.ellipse(256, 236, 130, 52, 0, 0, 7); g.fill(); } g.fillStyle = "#fff7df"; for (let i = 0; i < 9; i++) { const x = 14 + i * 54, y = 22 + 34 * Math.sin((i + .5) / 9 * Math.PI); g.beginPath(); g.roundRect(x, y - 14, 47, 58, 10); g.fill(); if (m === "grin") { g.beginPath(); g.roundRect(x + 24, d - 44 * Math.sin((i + .9) / 9 * Math.PI), 47, 60, 10); g.fill(); } } g.restore(); }
  else if (m === "o") { g.fillStyle = "#3d0510"; g.beginPath(); g.ellipse(256, 120, 66, 82, 0, 0, 7); g.fill(); g.fillStyle = "#fff7df"; g.beginPath(); g.roundRect(222, 42, 32, 34, 8); g.roundRect(260, 42, 32, 34, 8); g.fill(); }
  else { g.strokeStyle = "#0c0814"; g.lineWidth = 30; const p = () => { g.beginPath(); if (m === "smile") { g.moveTo(90, 74); g.quadraticCurveTo(256, 210, 422, 74); } else if (m === "sad") { g.moveTo(130, 160); g.quadraticCurveTo(256, 64, 382, 160); } else { g.moveTo(150, 112); g.lineTo(362, 112); } g.stroke(); }; p(); g.strokeStyle = "#f3a6b4"; g.lineWidth = 10; p(); if (m === "smile") { g.fillStyle = "#fff7df"; g.beginPath(); g.roundRect(196, 138, 42, 48, 9); g.roundRect(276, 138, 42, 48, 9); g.fill(); } }
})); return mouths.get(m)!; };
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _q = new THREE.Quaternion();
export class Monster {
  root = new THREE.Group(); hips = new THREE.Group(); torso = new THREE.Group(); head = new THREE.Group(); armL = new THREE.Group(); armR = new THREE.Group(); foreL = new THREE.Group(); foreR = new THREE.Group(); handL = new THREE.Group(); handR = new THREE.Group();
  legL = new THREE.Group(); legR = new THREE.Group(); kneeL = new THREE.Group(); kneeR = new THREE.Group(); pup: THREE.Group[] = []; lid: THREE.Mesh[] = []; mm: THREE.MeshBasicMaterial; cook = new THREE.Group();
  constructor() {
    const fur = pic(tex(256, 256, (g) => { g.fillStyle = "#3a3160"; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 1500; i++) { const x = rnd(i) * 256, y = rnd(i + 5000) * 256, l = 8 + rnd(i + 9000) * 12; g.strokeStyle = ["#2e2650", "#473c74", "#554a88", "#332a58"][i % 4]; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 2 - rnd(i + 77) * 4, y + l); g.stroke(); } }), .8), deep = plastic("#231c3c", 0, .6), claw = plastic("#e9dfc8", 0, .4), belly = plastic("#6d5fa6", 0, .75);
    this.root.add(this.hips); this.hips.add(this.torso); this.hips.position.y = 6;
    for (const [l, kn, s] of [[this.legL, this.kneeL, -1], [this.legR, this.kneeR, 1]] as const) { l.position.set(s * .8, 0, 0); this.hips.add(l); box(l, 1, 3.3, 1, fur, 0, -1.5, 0, .25); kn.position.y = -3; l.add(kn); box(kn, .9, 3, .9, fur, 0, -1.4, 0, .25); box(kn, 1.35, .6, 2, deep, 0, -2.7, .45, .22); for (let i = -1; i < 2; i++) box(kn, .28, .3, .4, claw, i * .4, -2.8, 1.45, .1); }
    const T = this.torso; box(T, 2.7, 4.4, 1.7, fur, 0, 2, 0, .5); box(T, 1.9, 3, .3, belly, 0, 1.7, .78, .14); for (let i = 0; i < 3; i++) box(T, 1.5, .1, .1, "#8f82c4", 0, .9 + i * .75, .95, .04); box(T, 3.7, 1.1, 1.8, fur, 0, 3.8, 0, .5);
    const pt = box(T, .8, .8, .12, "#b5734f", -.75, 3, .92, .05); pt.rotation.z = .15; for (const [x, y, r] of [[-.75, 3.44, 0], [-.75, 2.56, 0], [-1.2, 3, 1.57], [-.3, 3, 1.57]]) box(T, .3, .07, .08, "#f4e9cf", x, y, .99, .02).rotation.z = r + .8;
    for (const [a, fo, h, s] of [[this.armL, this.foreL, this.handL, -1], [this.armR, this.foreR, this.handR, 1]] as const) { a.position.set(s * 2.1, 3.8, 0); T.add(a); box(a, .8, 3.9, .8, fur, 0, -1.8, 0, .28); fo.position.y = -3.6; a.add(fo); box(fo, .74, 3.5, .74, fur, 0, -1.6, 0, .25); h.position.y = -3.7; fo.add(h); box(h, 1.35, 1, .75, deep, 0, .1, 0, .25); for (let i = 0; i < 4; i++) { const f = box(h, .27, .95, .32, deep, -.5 + i * .333, -.7, .08, .11); box(f, .18, .22, .22, claw, 0, -.52, .04, .07); } const th = box(h, .28, .75, .32, deep, -s * .78, -.25, .2, .11); th.rotation.z = -s * .6; }
    const H = this.head; H.position.set(0, 4.3, .3); T.add(H); box(H, 2.7, 2.5, 2.2, fur, 0, 1.2, 0, .6);
    for (let i = 0; i < 5; i++) { const t = box(H, .3, .8 + .25 * (i % 2), .3, fur, -.6 + i * .3, 2.6, -.1, .12); t.rotation.z = (2 - i) * .18; }
    for (const s of [-1, 1]) {
      const ho = cyl(H, .07, .26, 1.1, claw, s * .98, 2.75, -.1); ho.rotation.z = -s * .35; const ear = box(H, .5, .75, .3, fur, s * 1.5, 1.6, -.1, .14); ear.rotation.z = -s * .5; box(ear, .25, .45, .1, "#c77f9b", 0, 0, .14, .05);
      const w = mesh(H, new THREE.SphereGeometry(.52, 28, 20), new THREE.MeshStandardMaterial({ color: "#fffbe8", roughness: .25, emissive: "#fff3c4", emissiveIntensity: .55 }), s * .62, 1.62, .98); w.scale.z = .42; w.castShadow = false;
      const pg = new THREE.Group(); pg.position.set(s * .62, 1.62, 1.19); H.add(pg); const pu = mesh(pg, new THREE.CircleGeometry(.2, 28), new THREE.MeshBasicMaterial({ color: "#150a10" }), 0, 0, .03); pu.castShadow = pu.receiveShadow = false; const gl = mesh(pg, new THREE.CircleGeometry(.065, 16), new THREE.MeshBasicMaterial({ color: "#ffffff" }), -.07, .08, .04); gl.castShadow = gl.receiveShadow = false; this.pup.push(pg);
      this.lid.push(box(H, 1.2, .5, .34, fur, s * .62, 2.2, 1.14, .14));
    }
    this.mm = new THREE.MeshBasicMaterial({ transparent: true, map: mouthTex("grin") }); const mo = new THREE.Mesh(new THREE.PlaneGeometry(2.05, 1.02), this.mm); mo.position.set(0, .5, 1.115); H.add(mo);
    // cook's clothes
    T.add(this.cook); box(this.cook, 2.4, 3.6, .2, "#fbfaf4", 0, 1.3, 1.02, .08); const he = new THREE.Shape(); he.moveTo(0, -.4); he.bezierCurveTo(-.75, .1, -.4, .55, 0, .22); he.bezierCurveTo(.4, .55, .75, .1, 0, -.4); mesh(this.cook, new THREE.ExtrudeGeometry(he, { depth: .06, bevelEnabled: false }), "#e8352c", 0, 2.1, 1.12);
    const hat = new THREE.Group(); hat.position.set(0, 2.55, 0); H.add(hat); cyl(hat, 1, .95, .9, "#ffffff", 0, .3, 0); for (let i = 0; i < 7; i++) ball(hat, .6, "#ffffff", Math.cos(i * .9) * .7, 1.05, Math.sin(i * .9) * .7); ball(hat, .8, "#ffffff", 0, 1.3, 0); hat.userData.cook = true; this.hat = hat;
    for (const m of this.pup) m.traverse((o) => { o.castShadow = false; });
  }
  hat: THREE.Group;
  rest() { for (const g of [this.hips, this.torso, this.head, this.armL, this.armR, this.foreL, this.foreR, this.handL, this.handR, this.legL, this.legR, this.kneeL, this.kneeR]) g.rotation.set(0, 0, 0); this.hips.position.set(0, 6, 0); this.root.visible = false; this.cook.visible = this.hat.visible = false; this.mood("grin"); }
  at(x: number, y: number, z: number, ry = 0, s = 1) { this.root.visible = true; this.root.position.set(x, y, z); this.root.rotation.y = ry; this.root.scale.setScalar(s); return this; }
  /** lx, ly: where the pupils look; drop and tilt: eyelids (tilt > 0 is sad, < 0 is angry) */
  mood(m: Mouth, lx = 0, ly = 0, drop = 0, tilt = 0, big = 1) { const t = mouthTex(m); if (this.mm.map !== t) { this.mm.map = t; this.mm.needsUpdate = true; } this.pup.forEach((p, i) => { const s = i ? 1 : -1; p.position.set(s * .62 + lx * .26, 1.62 + ly * .24, 1.19 - .05 * (lx * lx + ly * ly)); p.scale.setScalar(big); this.lid[i].position.y = 2.24 - drop * .5; this.lid[i].rotation.z = -s * tilt; }); }
  /** standing or crouching with both feet on the ground */
  stand(h: number, lean: number) { this.hips.position.y = h; const a = Math.acos(Math.min(1, h / 6)); for (const [l, k] of [[this.legL, this.kneeL], [this.legR, this.kneeR]] as const) { l.rotation.x = -a; k.rotation.x = 2 * a; } this.torso.rotation.x = lean; }
  sit() { this.hips.position.y = .6; this.legL.rotation.set(-1.52, -.3, 0); this.legR.rotation.set(-1.52, .3, 0); this.torso.rotation.x = .12; }
  /** two-bone reach: puts the palm at a world point; `out` pushes the elbow sideways */
  reach(side: "L" | "R", to: V, out = 1) {
    const arm = side === "L" ? this.armL : this.armR, fo = side === "L" ? this.foreL : this.foreR, s = side === "L" ? -1 : 1; this.root.updateMatrixWorld(true);
    const t = this.torso.worldToLocal(_a.set(...to)).sub(arm.position), A = 3.6, B = 3.9, d = Math.min(Math.max(t.length(), .6), A + B - .02), dir = t.clone().normalize();
    const x = (A * A - B * B + d * d) / (2 * d), h = Math.sqrt(Math.max(0, A * A - x * x)), pole = new THREE.Vector3(s * out, -.55, -.35); pole.addScaledVector(dir, -pole.dot(dir)).normalize();
    const e = dir.clone().multiplyScalar(x).addScaledVector(pole, h); arm.quaternion.setFromUnitVectors(DOWN, _b.copy(e).normalize()); _q.setFromUnitVectors(DOWN, dir.multiplyScalar(d).sub(e).normalize()); fo.quaternion.copy(arm.quaternion).invert().multiply(_q);
  }
}

// ---------- food ----------
const cookieHalf = (side: number) => memo(`ck${side}`, () => {
  const sh = new THREE.Shape(), cut = (i: number) => .14 + [.05, -.06, .07, -.05, .04, -.03][i], R = .62, a0 = Math.acos(.14 / R), n = 6; // the break line sits right of the middle, so the left half is the bigger one
  const pts: [number, number][] = []; const from = side < 0 ? a0 : -a0, sweep = side < 0 ? 2 * Math.PI - 2 * a0 : 2 * a0; for (let i = 0; i <= 28; i++) { const a = from + sweep * i / 28; pts.push([Math.cos(a) * R * (1 + .015 * Math.sin(i * 2.3)), Math.sin(a) * R * (1 + .015 * Math.sin(i * 2.3))]); }
  const y0 = pts[pts.length - 1][1], y1 = pts[0][1]; for (let i = 0; i < n; i++) pts.push([cut(i), y0 + (y1 - y0) * (i + .5) / n]); pts.forEach((p, i) => i ? sh.lineTo(...p) : sh.moveTo(...p));
  return new THREE.ExtrudeGeometry(sh, { depth: .13, bevelEnabled: true, bevelSize: .035, bevelThickness: .035, bevelSegments: 3 });
});
/** a cookie in two pieces that fit together; face to +z */
export const makeCookie = () => { const g = new THREE.Group(), L = new THREE.Group(), R = new THREE.Group(); g.add(L, R); const dough = plastic("#d99a4e", 0, .8); mesh(L, cookieHalf(-1), dough); mesh(R, cookieHalf(1), dough);
  for (const [x, y, s] of [[-.32, .24, 1], [-.1, -.3, 1.1], [-.42, -.12, .8], [-.06, .36, .9], [-.14, .02, 1], [.34, .2, 1], [.3, -.22, .9]]) { const c = box(x > .14 ? R : L, .16 * s, .14 * s, .1, "#4a2413", x, y, .18, .04); c.rotation.z = x * 7; } return { g, L, R }; };
export const plate = (p: THREE.Object3D, x: number, y: number, z: number, s = 1) => { const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); p.add(g); const w = plastic("#f6f4ee", 0, .25); cyl(g, .95, .62, .14, w, 0, .07, 0); cyl(g, .66, .66, .05, plastic("#dfe6f0", 0, .25), 0, .14, 0); const r = mesh(g, memo("rim", () => new THREE.TorusGeometry(.93, .045, 10, 40)), plastic("#3f7fd0", 0, .3), 0, .15, 0); r.rotation.x = Math.PI / 2; return g; };
export const chicken = (p: THREE.Object3D, x: number, y: number, z: number, s = 1) => { const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); p.add(g); const sk = plastic("#c8752b", 0, .28), c = cyl(g, 1.7, 1.45, .16, plastic("#dfe4ea", 0, .2, .7), 0, .08, 0); c.scale.z = .75; for (let i = 0; i < 9; i++) { const a = i * .7, l = ball(g, .34, plastic(i % 2 ? "#5cab3f" : "#78c654"), Math.cos(a) * 1.25, .22, Math.sin(a) * .9); l.scale.y = .5; } const b = ball(g, .9, sk, 0, .85, 0); b.scale.set(1.15, .8, .9); const b2 = ball(g, .6, plastic("#d98a3a", 0, .28), .25, 1.15, .15); b2.scale.set(1.2, .6, .9);
  for (const q of [-1, 1]) { const d = ball(g, .42, sk, .85, .8, q * .62); d.scale.set(1.25, .85, .85); d.rotation.z = .5; const bo = cyl(g, .1, .1, .7, "#fdf6e6", 1.5, 1.12, q * .62); bo.rotation.z = -1.05; ball(g, .16, "#fdf6e6", 1.8, 1.25, q * .55); ball(g, .16, "#fdf6e6", 1.82, 1.22, q * .7); const w = ball(g, .32, sk, -.55, .8, q * .78); w.scale.set(1.3, .6, .6); } return g; };
/** many cakes at once: [x, y, z, colour] */
export const cakes = (p: THREE.Object3D, at: [number, number, number, string][]) => { const mk = (g: THREE.BufferGeometry, y: number, col: (c: string, i: number) => string, rough = .6) => { const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ roughness: rough }), at.length), M = new THREE.Matrix4(); at.forEach(([x, yy, z, c], i) => { m.setMatrixAt(i, M.makeTranslation(x, yy + y, z)); m.setColorAt(i, new THREE.Color(col(c, i))); }); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; p.add(m); };
  mk(new THREE.CylinderGeometry(.58, .58, .42, 24), .21, (_, i) => i % 3 ? "#e8b56a" : "#7a4526"); mk(new THREE.CylinderGeometry(.62, .62, .2, 24), .48, (c) => c, .35); mk(new THREE.TorusGeometry(.44, .09, 8, 20).rotateX(Math.PI / 2), .6, () => "#fffaf0", .4); mk(new THREE.SphereGeometry(.14, 14, 10), .7, () => "#e0202e", .2); };
