// Blocky toy-plastic building blocks. Structure (6-block body, drawn face textures, one posed world) follows the MIT skill
// github.com/playlikemen/roblox-reels-skill; the look here is our own: soft plastic, round edges, no ink lines.
// Everything is original: no Roblox logo, avatar, face or sound.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

const mats = new Map<string, THREE.MeshStandardMaterial>();
export const plastic = (c: string, glow = 0, rough = 0.55) => {
  const k = `${c}|${glow}|${rough}`;
  if (!mats.has(k)) mats.set(k, new THREE.MeshStandardMaterial({ color: c, roughness: rough, metalness: 0, emissive: glow ? c : "#000000", emissiveIntensity: glow }));
  return mats.get(k)!;
};
const geos = new Map<string, THREE.BufferGeometry>();
export const rgeo = (w: number, h: number, d: number, r: number) => {
  const k = `${w}|${h}|${d}|${r}`;
  if (!geos.has(k)) geos.set(k, r > 0 ? new RoundedBoxGeometry(w, h, d, 3, r) : new THREE.BoxGeometry(w, h, d));
  return geos.get(k)!;
};
export const box = (p: THREE.Object3D, w: number, h: number, d: number, c: string | THREE.Material, x = 0, y = 0, z = 0, r = 0.06) => {
  const m = new THREE.Mesh(rgeo(w, h, d, r), typeof c === "string" ? plastic(c) : c);
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; p.add(m); return m;
};
export const tex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
export const rnd = (i: number) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
export const clamp = (x: number) => Math.min(1, Math.max(0, x));
export const ease = (x: number) => { const t = clamp(x); return t * t * t * (t * (t * 6 - 15) + 10); };
/** quick out with a small overshoot */
export const snap = (x: number) => { const t = clamp(x) - 1; return 1 + 2.4 * t * t * t + 1.4 * t * t; };

export type Face = "calm" | "worried" | "terror" | "sleepy";
const faces = new Map<string, THREE.Texture>();
/** see-through face picture: big eyes that can look to a side, brows and a mouth */
export const face = (e: Face, look = 0, blink = false) => {
  const k = `${e}|${look}|${blink}`;
  if (!faces.has(k)) faces.set(k, tex(512, 512, (g) => {
    g.lineCap = g.lineJoin = "round"; const ink = "#1b1416";
    for (const s of [-1, 1]) {
      const x = 256 + s * 88, y = 226, R = e === "terror" ? 66 : 54, ry = e === "sleepy" ? 40 : R * 1.18;
      if (blink) { g.strokeStyle = ink; g.lineWidth = 15; g.beginPath(); g.moveTo(x - 42, y + 6); g.quadraticCurveTo(x, y + 28, x + 42, y + 6); g.stroke(); }
      else {
        g.fillStyle = "#fff"; g.strokeStyle = ink; g.lineWidth = 10; g.beginPath(); g.ellipse(x, y, R, ry, 0, 0, 7); g.fill(); g.stroke();
        const pr = e === "terror" ? 20 : 31, px = x + look * (R - pr - 8);
        g.fillStyle = ink; g.beginPath(); g.ellipse(px, y + 2, pr, pr * 1.15, 0, 0, 7); g.fill();
        g.fillStyle = "#fff"; g.beginPath(); g.arc(px - pr * .35, y - pr * .4, pr * .3, 0, 7); g.fill();
      }
      g.strokeStyle = "#3a2317"; g.lineWidth = 20; g.beginPath();
      const inner = e === "calm" || e === "sleepy" ? 134 : e === "worried" ? 112 : 96, outer = e === "calm" || e === "sleepy" ? 134 : e === "worried" ? 142 : 126;
      g.moveTo(256 + s * 40, inner); g.lineTo(256 + s * 140, outer); g.stroke();
    }
    g.strokeStyle = ink; g.fillStyle = "#3b1018"; g.lineWidth = 13; g.beginPath();
    if (e === "terror") { g.ellipse(256, 388, 52, 62, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = "#e0606a"; g.beginPath(); g.ellipse(256, 426, 32, 20, 0, 0, 7); g.fill(); g.fillStyle = "#fff"; g.fillRect(224, 334, 64, 15); }
    else if (e === "worried") { g.moveTo(196, 384); g.bezierCurveTo(216, 358, 236, 400, 256, 378); g.bezierCurveTo(276, 356, 296, 400, 316, 376); g.stroke(); }
    else { g.moveTo(212, 374); g.quadraticCurveTo(256, e === "calm" ? 400 : 374, 300, 374); g.stroke(); }
  }));
  return faces.get(k)!;
};

export type Look = { skin: string; top: string; legs: string; hair: string; style: "boy" | "bun" | "cap" | "long" | "bald"; cap?: string; pajama?: boolean };
/** Our own blocky townsperson, 5.4 units tall, looking along +z. */
export class Char {
  root = new THREE.Group(); hips = new THREE.Group(); head = new THREE.Group();
  armL = new THREE.Group(); armR = new THREE.Group(); legL = new THREE.Group(); legR = new THREE.Group();
  fm = new THREE.MeshStandardMaterial({ transparent: true, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -2 });
  constructor(public L: Look) {
    const { skin, top, legs, hair } = L; this.root.add(this.hips);
    for (const [g, x] of [[this.legL, -.5], [this.legR, .5]] as const) { g.position.set(x, 2, 0); this.hips.add(g); box(g, .97, 2, .97, legs, 0, -1, 0, .09); box(g, 1, .42, 1.14, L.pajama ? "#f4f4f4" : "#2a2a33", 0, -1.79, .06, .1); }
    const shirt = L.pajama ? new THREE.MeshStandardMaterial({ roughness: .7, map: tex(256, 256, (g) => { g.fillStyle = top; g.fillRect(0, 0, 256, 256); g.fillStyle = "#ffffff55"; for (let i = 0; i < 4; i++) g.fillRect(i * 64 + 20, 0, 18, 256); }) }) : plastic(top);
    box(this.hips, 2, 2, 1, shirt, 0, 3, 0, .1);
    if (L.pajama) { for (let i = 0; i < 3; i++) box(this.hips, .18, .18, .08, "#fff6c9", 0, 3.6 - i * .55, .52, .03); for (const s of [-1, 1]) box(this.hips, .52, .22, .1, "#ffffff", s * .3, 3.92, .5, .04).rotation.z = s * .5; }
    for (const [g, s] of [[this.armL, -1], [this.armR, 1]] as const) { g.position.set(s * 1.5, 3.75, 0); this.hips.add(g); box(g, .95, 1.55, .97, shirt, 0, -.52, 0, .09); box(g, .9, .6, .92, skin, 0, -1.48, 0, .14); }
    this.head.position.y = 4; this.hips.add(this.head);
    box(this.head, 1.62, 1.5, 1.5, skin, 0, .78, 0, .32);
    const f = new THREE.Mesh(new THREE.PlaneGeometry(1.34, 1.34), this.fm); f.position.set(0, .8, .765); this.head.add(f);
    const H = (w: number, h: number, d: number, x: number, y: number, z: number, rz = 0, rx = 0) => { const m = box(this.head, w, h, d, hair, x, y, z, .12); m.rotation.z = rz; m.rotation.x = rx; };
    if (L.style !== "bald") { H(1.74, .46, 1.66, 0, 1.52, -.03); H(1.74, 1.2, .44, 0, 1.05, -.66); H(.22, .7, .9, -.8, 1.2, -.3); H(.22, .7, .9, .8, 1.2, -.3); }
    if (L.style === "boy") { H(.5, .42, .36, -.5, 1.42, .68, .35); H(.5, .46, .36, -.05, 1.45, .7, .2); H(.46, .36, .36, .42, 1.48, .68, -.1); H(.4, .6, .4, .2, 1.85, -.15, -.45, -.3); H(.36, .5, .36, -.25, 1.85, -.2, .3, -.3); }
    if (L.style === "bun") H(.85, .8, .85, 0, 2.0, -.35);
    if (L.style === "long") { H(1.8, 2.2, .5, 0, .5, -.7); H(.26, 1.7, .9, -.84, .7, -.25); H(.26, 1.7, .9, .84, .7, -.25); H(.62, .5, .3, -.56, 1.36, .7, .16); H(.6, .36, .32, .02, 1.45, .72, -.05); H(.56, .58, .3, .58, 1.33, .7, -.16);
      for (const s of [-1, 1]) { const b = box(this.head, .55, .42, .3, "#e8413c", .5 + s * .3, 1.95, .2, .1); b.rotation.z = s * .4; } box(this.head, .22, .24, .34, "#b92c2c", .5, 1.93, .2, .06); }
    if (L.style === "cap") { box(this.head, 1.78, .55, 1.72, L.cap!, 0, 1.56, 0, .18); box(this.head, 1.4, .14, .8, L.cap!, 0, 1.4, 1.1, .06); }
    this.set("calm");
  }
  set(e: Face, look = 0, blink = false) { const t = face(e, look, blink); if (this.fm.map !== t) { this.fm.map = t; this.fm.needsUpdate = true; } }
  rest() { for (const g of [this.hips, this.head, this.armL, this.armR, this.legL, this.legR]) g.rotation.set(0, 0, 0); this.hips.position.y = 0; }
  run(f: number, sp = .55, amp = .95) { const s = Math.sin(f * sp) * amp; this.legL.rotation.x = s; this.legR.rotation.x = -s; this.armL.rotation.x = -s; this.armR.rotation.x = s; this.hips.position.y = Math.abs(Math.cos(f * sp)) * .22; this.hips.rotation.x = .16; }
}

/** The Knocker: our own monster. Far too tall, long arms with block fingers, white ring eyes and a wide block-tooth grin. */
export class Monster {
  root = new THREE.Group(); body = new THREE.Group(); head = new THREE.Group(); armL = new THREE.Group(); armR = new THREE.Group(); foreL = new THREE.Group(); foreR = new THREE.Group(); jaw = new THREE.Group();
  constructor() {
    const skin = plastic("#1d1a2b", 0, .42), deep = "#12101c"; this.root.add(this.body);
    for (const s of [-1, 1]) { box(this.body, .8, 6, .8, skin, s * .75, 3, 0, .2); box(this.body, 1.1, .5, 1.7, deep, s * .75, .25, .35, .15); }
    box(this.body, 2.5, 4.4, 1.5, skin, 0, 7.9, 0, .35); for (let i = 0; i < 4; i++) box(this.body, 1.9, .18, .2, "#3a3454", 0, 6.9 + i * .72, .74, .07);
    box(this.body, 3.5, .9, 1.6, skin, 0, 9.9, 0, .35);
    for (const [a, fo, s] of [[this.armL, this.foreL, -1], [this.armR, this.foreR, 1]] as const) {
      a.position.set(s * 2, 9.8, 0); this.body.add(a); box(a, .7, 3.8, .7, skin, 0, -1.8, 0, .2); fo.position.y = -3.6; a.add(fo); box(fo, .62, 3.6, .62, skin, 0, -1.7, 0, .18);
      box(fo, 1.15, .95, .6, deep, 0, -3.7, 0, .2); for (let i = 0; i < 4; i++) box(fo, .21, 1.1, .24, deep, -.42 + i * .28, -4.5, .05, .08);
    }
    this.head.position.set(0, 10.4, .35); this.body.add(this.head);
    box(this.head, 2.5, 2.3, 2, skin, 0, 1.15, 0, .5);
    for (const s of [-1, 1]) {
      const ring = new THREE.Mesh(new THREE.CircleGeometry(.44, 32), new THREE.MeshBasicMaterial({ color: "#fffbe6", fog: false })); ring.position.set(s * .58, 1.52, 1.012); this.head.add(ring);
      const pu = new THREE.Mesh(new THREE.CircleGeometry(.13, 20), new THREE.MeshBasicMaterial({ color: "#1a0508", fog: false })); pu.position.set(s * .55, 1.47, 1.022); this.head.add(pu);
      const ho = box(this.head, .3, 1.1, .3, deep, s * .85, 2.5, -.1, .08); ho.rotation.z = -s * .35;
    }
    const mouth = new THREE.Mesh(new THREE.PlaneGeometry(1.95, .74), new THREE.MeshBasicMaterial({ transparent: true, fog: false, map: tex(512, 194, (g) => {
      g.fillStyle = "#3d0510"; g.beginPath(); g.moveTo(10, 14); g.quadraticCurveTo(256, 84, 502, 14); g.quadraticCurveTo(470, 190, 256, 190); g.quadraticCurveTo(42, 190, 10, 14); g.fill(); g.save(); g.clip();
      g.fillStyle = "#fff7df"; for (let i = 0; i < 9; i++) { const x = 14 + i * 54, y = 18 + 34 * Math.sin((i + .5) / 9 * Math.PI); g.fillRect(x, y - 14, 46, 62); g.fillRect(x + 24, 190 - 46 * Math.sin((i + .9) / 9 * Math.PI), 46, 60); } g.restore(); }) }));
    mouth.position.set(0, .52, 1.018); this.head.add(mouth);
    this.root.traverse((o) => { o.castShadow = true; });
  }
}
