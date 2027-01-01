// Two places: the night street (houses, clock tower, lamps) and the girl's hall behind his front door.
import * as THREE from "three";
import { box, plastic, tex, rnd, Char, Monster } from "./kit";

const glowPane = plastic("#ffc45e", 1.5), darkPane = plastic("#27345a", .12);
const house = (R: THREE.Object3D, x: number, z: number, ry: number, wall: string, roof: string, door: string) => {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; R.add(g);
  box(g, 11, 9, 9, wall, 0, 4.5, 0, .08); box(g, 11.4, .8, 9.4, "#6e6a7c", 0, .4, 0, .08);
  for (let i = 0; i < 9; i++) box(g, 11.1, .07, .05, "#00000022", 0, 1.2 + i * .9, 4.5, 0).visible = false;
  const sh = new THREE.Shape(); sh.moveTo(-5.4, 0); sh.lineTo(5.4, 0); sh.lineTo(0, 4.6); const rg = new THREE.ExtrudeGeometry(sh, { depth: 12.4, bevelEnabled: true, bevelSize: .12, bevelThickness: .12, bevelSegments: 2 }); rg.translate(0, 0, -6.2);
  const ro = new THREE.Mesh(rg, plastic(roof)); ro.rotation.y = Math.PI / 2; ro.position.y = 9; ro.castShadow = ro.receiveShadow = true; g.add(ro);
  box(g, 1.3, 3.4, 1.3, "#8a5148", 3.2, 12.3, -1.5); 
  const panes: THREE.Mesh[] = [];
  for (const [wx, wy] of [[-3.5, 3.2], [3.5, 3.2], [-3.2, 7], [0, 7], [3.2, 7]]) { box(g, 2.2, 2.3, .3, "#f3ecdd", wx, wy, 4.5, .06); panes.push(box(g, 1.75, 1.85, .2, glowPane, wx, wy, 4.62, 0)); box(g, .14, 1.85, .2, "#f3ecdd", wx, wy, 4.7, 0); box(g, 1.75, .14, .2, "#f3ecdd", wx, wy, 4.7, 0); }
  box(g, 2.9, 5.1, .3, "#f3ecdd", 0, 2.55, 4.5, .06); box(g, 2.3, 4.7, .3, door, 0, 2.35, 4.62, .08); box(g, .25, .25, .25, "#ffd34d", .8, 2.3, 4.85, .1);
  box(g, 4, .35, 2, "#a29db0", 0, .17, 5.5, .06);
  return { g, lit: (on: boolean) => panes.forEach((p) => { p.material = on ? glowPane : darkPane; }) };
};
const lamp = (R: THREE.Object3D, x: number, z: number) => { box(R, .35, 9, .35, "#20242f", x, 4.5, z, .08); box(R, 1, .4, 1, "#20242f", x, .2, z, .1); box(R, 1.1, 1.3, 1.1, plastic("#ffd27a", 2.2), x, 9.5, z, .15); box(R, 1.5, .3, 1.5, "#20242f", x, 10.3, z, .08); };
const tree = (R: THREE.Object3D, x: number, z: number, s: number) => { box(R, .9 * s, 4 * s, .9 * s, "#4d3528", x, 2 * s, z); box(R, 4.2 * s, 2.6 * s, 4.2 * s, "#2f6b4a", x, 4.8 * s, z, .15); box(R, 2.8 * s, 2 * s, 2.8 * s, "#3a7d55", x, 6.8 * s, z, .15); };

export class World {
  root = new THREE.Group(); street = new THREE.Group(); hall = new THREE.Group();
  houses: ReturnType<typeof house>[] = []; hands = new THREE.Group(); door = new THREE.Group(); gap: THREE.Mesh; monster = new Monster(); hero: Char; folk: Char[] = [];
  key: THREE.DirectionalLight; fill: THREE.HemisphereLight; spot: THREE.SpotLight; warm: THREE.PointLight; cold: THREE.PointLight; clockFace: THREE.Mesh; chain = new THREE.Group();
  constructor() {
    const R = this.root, S = this.street, I = this.hall; R.add(S, I);
    // lights, re-aimed for every shot in story.ts
    this.fill = new THREE.HemisphereLight("#8fa6ff", "#3b2f52", 1); this.key = new THREE.DirectionalLight("#b9c8ff", 2); this.key.castShadow = true; this.key.shadow.mapSize.set(2048, 2048);
    const c = this.key.shadow.camera; c.left = -26; c.right = 26; c.top = 30; c.bottom = -26; c.near = 1; c.far = 140; this.key.shadow.bias = -.0006; this.key.shadow.normalBias = .05;
    this.spot = new THREE.SpotLight("#ffc272", 0, 60, .7, .6, 1.2); this.warm = new THREE.PointLight("#ffb25a", 0, 40, 1.4); this.cold = new THREE.PointLight("#7f9dff", 0, 40, 1.4);
    R.add(this.fill, this.key, this.key.target, this.spot, this.spot.target, this.warm, this.cold);
    // ---- street: runs along z, houses on both sides, clock tower at the far end
    const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 20), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, map: tex(1024, 1024, (g) => { const q = g.createLinearGradient(0, 0, 0, 560); q.addColorStop(0, "#0b1238"); q.addColorStop(.6, "#26337f"); q.addColorStop(1, "#6b5bb8"); g.fillStyle = q; g.fillRect(0, 0, 1024, 1024); g.fillStyle = "#fff"; for (let i = 0; i < 260; i++) { g.globalAlpha = .3 + rnd(i) * .7; const s = 1 + rnd(i + 900) * 2; g.fillRect(rnd(i + 300) * 1024, rnd(i + 600) * 480, s, s); } }) })); S.add(sky);
    const moon = new THREE.Mesh(new THREE.CircleGeometry(17, 40), new THREE.MeshBasicMaterial({ color: "#fff6d6", fog: false })); moon.position.set(-47, 84, -190); S.add(moon);
    const ground = box(S, 300, .4, 300, "#3f6b4f", 0, -.3, -40, 0), road = box(S, 11, .2, 220, "#4c4f63", 0, -.06, -40, 0); ground.castShadow = road.castShadow = false;
    for (const s of [-1, 1]) box(S, 3, .4, 220, "#8f8ca3", s * 7, 0, -40, .05); for (let i = 0; i < 16; i++) box(S, .5, .06, 3, "#e9d98a", 0, .06, 20 - i * 7, 0);
    const W = ["#e08a6a", "#6fa3c7", "#d9b65c", "#9a7fc4", "#7fb58a", "#c76f86"], Q = ["#7a3240", "#33456e", "#6b4326", "#452f6b", "#2f5a48", "#6b2f4d"], D = ["#3a6ea5", "#c0483e", "#2f8068", "#d08a2e", "#8a3f74", "#3d5fb0"];
    for (let i = 0; i < 4; i++) { this.houses.push(house(S, -16, 2 - i * 15, Math.PI / 2, W[i % 6], Q[i % 6], D[i % 6]), house(S, 16, 2 - i * 15, -Math.PI / 2, W[(i + 3) % 6], Q[(i + 3) % 6], D[(i + 3) % 6])); }
    for (const z of [8, -10, -28]) { lamp(S, -6.6, z); lamp(S, 6.6, z - 5); } for (const [x, z, s] of [[-10, 11, .9], [10, -6, 1], [-10, -21, 1.1], [10, -36, 1]]) tree(S, x, z, s);
    // clock tower, minute hand on a pivot
    box(S, 9, 32, 9, "#a7768a", 0, 16, -66, .1); box(S, 10.4, 1, 10.4, "#e6d3c0", 0, 32, -66, .1); box(S, 10.4, .8, 10.4, "#e6d3c0", 0, 20.5, -66, .1);
    for (let y = 0; y < 15; y++) for (let x = 0; x < 4; x++) if (rnd(y * 7 + x) > .45 && (y < 9 || y > 13)) box(S, 1.7, .8, .15, rnd(y + x * 5) > .5 ? "#94637a" : "#b9879a", -3.3 + x * 2.2 + (y % 2) * .5 - .25, 1.5 + y * 1.25 + (y > 8 ? 3 : 0), -61.5, .04);
    for (const x of [-2, 2]) { box(S, 2, 3.6, .3, "#e6d3c0", x, 16.3, -61.5, .08); box(S, 1.5, 3.1, .3, glowPane, x, 16.3, -61.35, 0); }
    const rim = new THREE.Mesh(new THREE.TorusGeometry(4.15, .35, 14, 60), plastic("#ffd34d", .25)); rim.position.set(0, 26.3, -61.4); S.add(rim);
    const cone = new THREE.Mesh(new THREE.ConeGeometry(8, 9, 4), plastic("#3c3f78")); cone.rotation.y = Math.PI / 4; cone.position.set(0, 37, -66); S.add(cone);
    this.clockFace = new THREE.Mesh(new THREE.CircleGeometry(4, 48), new THREE.MeshBasicMaterial({ map: tex(512, 512, (g) => { g.fillStyle = "#fff1c4"; g.fillRect(0, 0, 512, 512); g.strokeStyle = "#2a2038"; g.lineWidth = 26; g.beginPath(); g.arc(256, 256, 240, 0, 7); g.stroke(); for (let i = 0; i < 12; i++) { const a = i / 6 * Math.PI; g.lineWidth = i % 3 ? 10 : 22; g.beginPath(); g.moveTo(256 + Math.sin(a) * 176, 256 - Math.cos(a) * 176); g.lineTo(256 + Math.sin(a) * 212, 256 - Math.cos(a) * 212); g.stroke(); } }) }));
    this.clockFace.position.set(0, 26.3, -61.45); S.add(this.clockFace);
    const hk = new THREE.MeshBasicMaterial({ color: "#2a2038" }), hand = (g: THREE.Object3D, w: number, h: number) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, .12), hk); m.position.y = h / 2 - .3; g.add(m); };
    const hour = new THREE.Group(); hand(hour, .5, 2.3); hour.position.set(0, 26.3, -61.3); S.add(hour); hand(this.hands, .34, 3.4); this.hands.position.set(0, 26.3, -61.2); S.add(this.hands);
    // ---- hall: back wall at z = 0 with the front door in it; the girl stands at z > 0, the monster waits at z < 0
    const wall = new THREE.MeshStandardMaterial({ roughness: .9, map: tex(512, 512, (g) => { g.fillStyle = "#4f7f8f"; g.fillRect(0, 0, 512, 512); g.fillStyle = "#5b8d9d"; for (let i = 0; i < 8; i++) g.fillRect(i * 64, 0, 32, 512); }) });
    const wood = new THREE.MeshStandardMaterial({ roughness: .5, map: tex(512, 512, (g) => { for (let i = 0; i < 8; i++) { g.fillStyle = ["#a8693f", "#9c5f38", "#b27347"][i % 3]; g.fillRect(i * 64, 0, 62, 512); g.fillStyle = "#6b3f25"; g.fillRect(i * 64 + 62, 0, 2, 512); } }) });
    box(I, 20, .3, 22, wood, 0, -.15, 10, 0); box(I, 8, 14, .6, wall, -6, 7, 0, 0); box(I, 8, 14, .6, wall, 6, 7, 0, 0); box(I, 4, 6.8, .6, wall, 0, 10.6, 0, 0); box(I, .6, 14, 22, wall, -8, 7, 11, 0); box(I, .6, 14, 22, wall, 8, 7, 11, 0);
    for (const s of [-1, 1]) { box(I, 5.7, .8, .2, "#f1e9da", s * 5.05, .4, .4, .04); box(I, .45, 7.4, .9, "#f1e9da", s * 2.1, 3.7, .05, .06); } box(I, 4.65, .5, .9, "#f1e9da", 0, 7.45, .05, .06);
    this.door.position.set(-1.88, 0, 0); I.add(this.door); const dr = this.door; box(dr, 3.72, 7.1, .34, "#b8392f", 1.88, 3.65, 0, .06);
    for (const [x, y, h] of [[1.0, 5.2, 2.5], [2.76, 5.2, 2.5], [1.0, 1.95, 2.6], [2.76, 1.95, 2.6]]) { box(dr, 1.4, h, .1, "#8e2823", x, y, .17, .04); box(dr, 1.1, h - .3, .12, "#cf4a3d", x, y, .2, .04); }
    const knob = new THREE.Mesh(new THREE.SphereGeometry(.24, 20, 14), new THREE.MeshStandardMaterial({ color: "#ffcf3f", roughness: .25, metalness: .4 })); knob.position.set(3.35, 3.5, .42); knob.castShadow = true; dr.add(knob);
    this.gap = new THREE.Mesh(new THREE.PlaneGeometry(3.7, .14), new THREE.MeshBasicMaterial({ color: "#a8c2ff" })); this.gap.position.set(0, .08, .2); I.add(this.gap);
    box(I, 2.6, 3.2, .2, "#f1e9da", 5.2, 6.2, .36, .05); box(I, 2.2, 2.8, .12, plastic("#5f7fe0", .8), 5.2, 6.2, .44, 0); box(I, .14, 2.8, .2, "#f1e9da", 5.2, 6.2, .48, 0); box(I, 2.2, .14, .2, "#f1e9da", 5.2, 6.2, .48, 0);   // moonlit window
    box(I, 1.9, 2.3, .16, "#d9a441", -5, 6, .38, .05); box(I, 1.5, 1.9, .1, new THREE.MeshStandardMaterial({ map: tex(150, 190, (g) => { g.fillStyle = "#9fd0e8"; g.fillRect(0, 0, 150, 190); g.fillStyle = "#8c3b2e"; g.fillRect(28, 28, 94, 120); g.fillStyle = "#f0bd94"; g.fillRect(42, 50, 66, 66); g.fillStyle = "#1b1416"; g.fillRect(56, 74, 9, 14); g.fillRect(85, 74, 9, 14); g.lineWidth = 5; g.beginPath(); g.arc(75, 92, 14, .3, 2.8); g.stroke(); g.fillStyle = "#e7669a"; g.fillRect(24, 126, 102, 64); }) }), -5, 6, .46, 0);   // mom's picture
    box(I, 4.6, .1, 3, "#c98a3c", 0, .06, 2.6, .04); box(I, 1.4, 3, 1.4, "#7b4d2c", -6.4, 1.5, 1.6, .06); box(I, .5, 1, .5, "#e8dcc0", -6.4, 3.5, 1.6, .1); box(I, 1.3, 1, 1.3, plastic("#ffdb8f", 1.6), -6.4, 4.4, 1.6, .15);
    // ---- people
    this.hero = new Char({ skin: "#f0bd94", top: "#ffb52e", legs: "#ffb52e", hair: "#5a3220", style: "long", pajama: true }); R.add(this.hero.root);
    const F: [string, string, string, "bun" | "cap" | "long" | "bald"][] = [["#8d5a3b", "#e2503f", "#1d1716", "long"], ["#f3cba6", "#f0b429", "#d9752b", "cap"], ["#d9a07c", "#4caf6e", "#9b9b9b", "bun"], ["#b57a52", "#8e5cc2", "#201815", "bald"]];
    F.forEach(([skin, top, hair, style], i) => { const p = new Char({ skin, top, hair, style, legs: ["#39405c", "#5b4636"][i % 2], cap: "#3d6fd0" }); this.folk.push(p); S.add(p.root); });
    R.add(this.monster.root);
  }
}
