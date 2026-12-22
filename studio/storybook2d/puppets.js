// storybook2d / puppets — jointed cut-out characters. Each takes a pose object; nothing here knows about time.
import { INK, TAU, curve, poly, ell, shape, stroke, dots, along, limb, ik, at, rad, lerp } from './ink.js';

const GOLD = '#d9b13f', GOLD2 = '#b98a2c', RED = '#b8392d';
const pin = (c, x, y, r = 2.6) => shape(c, ell(x, y, r), { fill: '#cdb45a', lw: 1.5, shade: 0 });
const band = (c, a, b, w, col = GOLD) => { c.lineCap = 'butt'; c.strokeStyle = INK; c.lineWidth = w + 3; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); c.strokeStyle = col; c.lineWidth = w; c.stroke(); };
/** Bracelet across a limb at parameter u. */
const cuff = (c, a, b, r, u, w, col) => { const x = lerp(a[0], b[0], u), y = lerp(a[1], b[1], u), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l * r, ny = (b[0] - a[0]) / l * r; band(c, [x + nx, y + ny], [x - nx, y - ny], w, col); };
const jewel = (c, x, y, r) => { shape(c, ell(x, y, r), { fill: '#e6cb78', lw: 1.7, shade: 0.4, edge: 4 }); dots(c, Array.from({ length: 10 }, (_, i) => [x + Math.cos(i / 10 * TAU) * r * 0.72, y + Math.sin(i / 10 * TAU) * r * 0.72]), r * 0.09, '#8a5a24'); shape(c, ell(x, y, r * 0.38), { fill: '#bf5a2c', lw: 1, shade: 0 }); shape(c, curve([[x, y + r + 1, 1], [x + r * 0.42, y + r * 2.1], [x - r * 0.42, y + r * 2.1]]), { fill: GOLD, lw: 1.4, shade: 0 }); };
/** Mitten hand: grip = fist, else fingers held together along `a`. */
function hand(c, x, y, a, s, col, grip) {
  at(c, x, y, a, k => {
    if (grip) { shape(k, curve([[-8, -8], [5, -10], [12, -3], [11, 7], [2, 11], [-8, 8]]), { fill: col, lw: 2.3, edge: 6 }); stroke(k, [[0, -3], [6, -4], [10, -2]], 1.3); stroke(k, [[-1, 2], [5, 1], [10, 3]], 1.3); }
    else { shape(k, curve([[-7, -7], [6, -8], [20, -5], [27, 0], [20, 5], [6, 8], [-7, 7]]), { fill: col, lw: 2.1, edge: 5 }); stroke(k, [[9, 0.5], [23, 0.5]], 1); shape(k, curve([[0, -6], [8, -12], [13, -10], [9, -4]]), { fill: col, lw: 1.7, shade: 0.2, edge: 3 }); }
  }, s);
}

export const SHANI = { skin: '#5f6977', skinFar: '#535c69', cloth: '#475b94', thigh: 98, shin: 100, groundY: 225 };
/** pose: hipY, lean, headA, feet:{near,far:{x,y,a}}, armN:[shoulder,elbow], armF:[…], blink, brow */
export function shani(c, p) {
  const { skin, skinFar, cloth, thigh, shin } = SHANI, b = p.lean, HY = p.hipY || 0;
  const rot = ([x, y]) => [x * Math.cos(b) - y * Math.sin(b), HY + x * Math.sin(b) + y * Math.cos(b)];
  const leg = (hx, f, col) => {
    const h = rot([hx, 24]), foot = [f.x, f.y], an = [foot[0] - 4 + Math.sin(f.a) * 13, foot[1] - 15], [k, e] = ik(h, an, thigh, shin, 1);
    const dx = e[0] - an[0], dy = e[1] - an[1];
    shape(c, limb(h, k, 22, 16), { fill: col, lw: 2.7 }); shape(c, limb(k, e, 16.5, 10.5), { fill: col, lw: 2.7 }); stroke(c, [[k[0] + 6, k[1] + 12], [lerp(k[0], e[0], 0.45) + 5, lerp(k[1], e[1], 0.45)]], 1.2, 'rgba(30,24,24,.45)'); pin(c, k[0], k[1]);
    at(c, foot[0] + dx, foot[1] + dy, f.a, q => { shape(q, curve([[-15, 0, 1], [-17, -13], [-8, -21], [6, -19], [22, -11], [33, -5], [31, 0, 1]]), { fill: col, lw: 2.7, edge: 8 }); stroke(q, [[25, -7], [23, -2]], 1.1); stroke(q, [[19, -9], [18, -4]], 1); });
    cuff(c, k, e, 12.5, 0.83, 5);
  };
  const arm = (sx, sy, [a1, a2], col, near) => {
    const s = [sx, sy], e = [s[0] + Math.sin(a1) * 62, s[1] + Math.cos(a1) * 62], w = [e[0] + Math.sin(a2) * 62, e[1] + Math.cos(a2) * 62], hd = [w[0] + Math.sin(a2) * 10, w[1] + Math.cos(a2) * 10];
    if (!near) bow(c, hd[0] - 1, hd[1] - 2, p.bow || 0);
    shape(c, limb(s, e, 18, 13.5), { fill: col, lw: 2.7 }); cuff(c, s, e, 16.5, 0.52, 6); shape(c, ell(lerp(s[0], e[0], 0.52), lerp(s[1], e[1], 0.52), 3.6), { fill: RED, lw: 1.2, shade: 0 });
    hand(c, hd[0], hd[1], Math.PI / 2 - a2, 1.08, col, true);
    shape(c, limb(e, w, 14, 9.5), { fill: col, lw: 2.7 }); cuff(c, e, w, 11, 0.86, 5.5); pin(c, e[0], e[1]); if (near) pin(c, s[0] + 1, s[1] + 1);
  };
  leg(-17, p.feet.far, skinFar); leg(18, p.feet.near, skin);
  c.save(); c.translate(0, HY); c.rotate(b);
  arm(-60, -113, p.armF, skinFar, false);
  // red uttariya tail behind the hip
  shape(c, curve([[-46, -8, 1], [-66, 30], [-74 + (p.sway || 0) * 5, 78], [-62 + (p.sway || 0) * 7, 104, 1], [-54, 78], [-40, 40], [-34, 0, 1]]), { fill: RED, lw: 2.4 }); band(c, [-74 + (p.sway || 0) * 6, 92], [-55 + (p.sway || 0) * 6, 94], 4);
  // neck + torso
  shape(c, curve([[-4, -158, 1], [-6, -132], [-14, -120, 1], [36, -120, 1], [24, -134], [21, -154, 1]]), { fill: skin, lw: 2.5 });
  shape(c, curve([[-64, -128], [-18, -134], [10, -130], [38, -134], [62, -126], [66, -104], [57, -66], [50, -34], [50, -6, 1], [-46, -6, 1], [-47, -34], [-55, -66], [-70, -104]]), { fill: skin, lw: 2.9, edge: 18 });
  stroke(c, [[-46, -78], [-30, -68], [-10, -72], [-3, -80]], 1.5, 'rgba(32,26,26,.6)'); stroke(c, [[3, -80], [12, -71], [34, -68], [48, -79]], 1.5, 'rgba(32,26,26,.6)'); stroke(c, [[1, -60], [2, -34]], 1.1, 'rgba(32,26,26,.35)');
  shape(c, ell(2, -24, 1.8, 2.6), { fill: '#3c3f49', lw: 0.8, shade: 0 });
  shape(c, curve([[-63, -112, 1], [-50, -128, 1], [2, -62], [49, -24, 1], [49, -6, 1], [30, -10], [-20, -62]]), { fill: '#8d3129', lw: 2.2, edge: 8 });
  dots(c, along([[-52, -112], [-4, -58], [42, -16]], 15), 1.3, '#e2c070');
  // collar + pendant necklace
  c.lineCap = 'round'; const col = curve([[-28, -130], [-8, -114], [14, -112], [40, -130]], false); c.strokeStyle = INK; c.lineWidth = 10; c.stroke(col); c.strokeStyle = GOLD; c.lineWidth = 7; c.stroke(col); dots(c, along([[-25, -127], [-8, -114.5], [14, -112.5], [37, -127]], 13), 1.2, '#7a4b1c');
  const m = [[-34, -122], [-16, -92], [8, -86], [30, -94], [44, -122]]; stroke(c, m, 3.4); stroke(c, m, 1.8, GOLD); shape(c, curve([[8, -90, 1], [15, -82], [8, -70, 1], [1, -82]]), { fill: RED, lw: 1.7, shade: 0.3, edge: 3 });
  // dhoti
  const sw = (p.sway || 0) * 5;
  shape(c, curve([[-50, -2, 1], [-60, 20], [-63, 60], [-66 + sw, 100, 1], [-44 + sw, 112], [-26 + sw, 110], [-4 + sw * 0.5, 80, 1], [6 + sw * 0.5, 80, 1], [28 + sw, 112], [46 + sw, 114], [68 + sw, 102, 1], [64, 58], [61, 20], [52, -2, 1]]), { fill: cloth, lw: 2.8, edge: 16 });
  const hem = [[[-64 + sw, 97], [-44 + sw, 108], [-26 + sw, 106], [-5 + sw * 0.5, 77]], [[7 + sw * 0.5, 77], [28 + sw, 108], [46 + sw, 110], [66 + sw, 99]]]; for (const h of hem) { stroke(c, h, 6.6); stroke(c, h, 4.2, GOLD); }
  for (const h of [[[-54, 48], [-34, 68], [-10, 52]], [[12, 52], [34, 68], [56, 48]]]) dots(c, along(h, 9), 1.5, '#d8dbe0');
  for (const [x, y] of [[-46, 28], [-24, 34], [24, 34], [46, 28], [-40, 84], [36, 86], [52, 80]]) { dots(c, [[x, y - 3], [x, y + 3], [x - 3, y], [x + 3, y]], 1, 'rgba(222,196,120,.8)'); }
  for (const x of [-38, -22, 24, 40]) stroke(c, [[x, 2], [x * 1.1, 30], [x * 1.22 + sw * 0.4, 62]], 1, 'rgba(18,22,48,.4)');
  shape(c, poly([[-3, 0], [5, 0], [14 + sw * 1.3, 122], [-9 + sw * 1.3, 122]]), { fill: GOLD, lw: 2.3, edge: 5 }); stroke(c, [[1, 10], [2 + sw * 1.3, 118]], 1, GOLD2); band(c, [-7 + sw * 1.3, 113], [12 + sw * 1.3, 113], 4, RED);
  shape(c, curve([[-53, -12, 1], [0, -7], [54, -12, 1], [56, 4, 1], [0, 9], [-55, 4, 1]]), { fill: GOLD, lw: 2.6, edge: 5 }); dots(c, along([[-48, -4], [0, 1], [50, -4]], 19), 1.3, '#80551f'); shape(c, ell(1, 1, 7.5), { fill: RED, lw: 2, shade: 0.4, edge: 4 });
  arm(60, -113, p.armN, skin, true);
  c.save(); c.translate(8, -144); c.rotate(p.headA || 0); c.translate(-8, 144); shaniHead(c, p, skin); c.restore();
  c.restore();
}
function bow(c, x, y, a) { at(c, x, y, a, k => { k.strokeStyle = 'rgba(226,216,190,.75)'; k.lineWidth = 1; k.beginPath(); k.moveTo(5, -92); k.lineTo(5, 84); k.stroke(); shape(k, curve([[6, -98, 1], [-7, -58], [-7, -14], [-4, 0], [-8, 18], [-7, 54], [6, 92, 1], [-1, 54], [-1, 18], [2, 0], [-1, -14], [-1, -58]]), { fill: '#a4742c', lw: 2.4, edge: 3 }); for (const q of [-56, -30, 28, 52]) band(k, [-9, q], [1, q], 3, RED); }); }
function shaniHead(c, p, skin) {
  // hair falling behind
  shape(c, curve([[2, -226, 1], [-26, -214], [-40, -182], [-43, -148], [-38, -122], [-24, -114], [-12, -122], [-8, -146], [0, -170, 1]]), { fill: '#332a2b', lw: 2.6, edge: 10 });
  for (const o of [0, 9, 18]) stroke(c, [[-6 - o * 0.5, -212 + o], [-20 - o * 0.7, -180], [-24 - o * 0.6, -146], [-22 - o * 0.5, -124]], 1, 'rgba(120,104,100,.35)');
  // face, looking right
  shape(c, curve([[-6, -226, 1], [36, -226, 1], [43, -214], [43, -203, 1], [49, -192], [57, -180, 1], [54, -174], [45, -173, 1], [49, -167, 1], [46, -163, 1], [48, -157, 1], [43, -152, 1], [44, -143], [36, -136], [22, -137], [6, -145], [-6, -156], [-9, -186]]), { fill: skin, lw: 2.7, edge: 13 });
  stroke(c, [[13, -211], [22, -216 - (p.brow || 0)], [34, -213], [41, -208]], 4, '#2b2326');
  if (p.blink) stroke(c, [[16, -199], [27, -196], [38, -200]], 2.4);
  else { shape(c, curve([[14, -199, 1], [24, -205], [33, -204], [40, -199, 1], [30, -194], [22, -195]]), { fill: '#f1e6cc', lw: 1.9, shade: 0 }); dots(c, [[31 + (p.gaze || 0), -199.6]], 3.7, '#1d1517'); dots(c, [[32.2 + (p.gaze || 0), -201]], 1.1, '#fff3d8'); stroke(c, [[12, -199], [23, -206], [34, -205], [42, -199]], 2.4); }
  stroke(c, [[45, -178], [49, -177]], 1.5);
  shape(c, curve([[45, -171, 1], [34, -174], [22, -167], [16, -172], [13, -180, 1], [9, -172], [15, -162], [28, -161], [40, -166]]), { fill: '#2b2326', lw: 1.2, shade: 0 });
  stroke(c, [[39, -161], [45, -162]], 1.8, '#4b2c2c'); stroke(c, [[12, -148], [24, -141], [35, -141]], 1.1, 'rgba(30,24,28,.45)');
  shape(c, curve([[36, -222, 1], [39.5, -216], [37, -209, 1], [33.5, -216]]), { fill: RED, lw: 0.8, shade: 0 });
  jewel(c, 5, -188, 11);
  // crown: red plume, five tiers, spire
  shape(c, curve([[-4, -246, 1], [-26, -256, 1], [-36, -276, 1], [-28, -274, 1], [-26, -290, 1], [-20, -272], [-8, -262], [0, -258, 1]]), { fill: RED, lw: 2.3, edge: 6 }); dots(c, along([[-26, -256], [-36, -276], [-28, -274], [-26, -290]], 11), 1.2, '#f0dcae'); dots(c, [[-18, -264], [-22, -268], [-14, -260], [-17, -270], [-22, -261]], 1.1, '#f0dcae');
  const tier = (y, w0, w1, h, g) => { shape(c, curve([[20 - w0, y, 1], [20 - w1, y - h, 1], [20, y - h - 2.5], [20 + w1, y - h, 1], [20 + w0, y, 1], [20, y + 2.5]]), { fill: GOLD, lw: 2.5, edge: 6 }); dots(c, along([[20 - w0 + 4, y - 3.2], [20 + w0 - 4, y - 3.2]], Math.round(w0 / 2.2)), 1, '#f6e6a8'); if (g) shape(c, ell(20, y - h * 0.52, g), { fill: RED, lw: 1.6, shade: 0.3, edge: 3 }); };
  shape(c, curve([[11, -300, 1], [12, -314], [20, -336, 1], [28, -314], [29, -300, 1]]), { fill: GOLD, lw: 2.4, edge: 5 }); stroke(c, [[20, -328], [20, -304]], 1, GOLD2);
  tier(-284, 16, 18, 17, 2.8); tier(-266, 22, 24, 18, 3.6); tier(-246, 27, 29, 20, 5.2); for (const x of [2, 38]) shape(c, ell(x, -257, 2.4), { fill: '#3f7a63', lw: 1.1, shade: 0 });
  shape(c, curve([[-9, -246, 1], [48, -246, 1], [47, -226, 1], [20, -222], [-9, -226, 1]]), { fill: GOLD2, lw: 2.5, edge: 5 }); dots(c, along([[-5, -240], [44, -240]], 13), 1.7, '#f6e6b4'); stroke(c, [[-7, -234], [46, -234]], 1.1); dots(c, along([[-5, -229], [44, -229]], 9), 1.6, RED);
}

/** Seated worshipper, facing right. Origin: middle of the seat on the ground. pose: hand:[x,y], hand2, ha (hand angle), headA, blink, breathe */
export function devotee(c, p) {
  const skin = '#bd8e62', far = '#a87b53', sari = '#a63a35', blouse = '#47744e', b = p.breathe || 0, UA = 46, FA = 44;
  const arm = (s, h, col, near) => { const [e, w] = ik(s, h, UA, FA, -1); shape(c, limb(s, e, 11, 8.5), { fill: col, lw: 2.3, edge: 8 }); if (near) cuff(c, s, e, 10.5, 0.5, 4); const a = Math.atan2(w[1] - e[1], w[0] - e[0]); hand(c, w[0] + Math.cos(p.ha) * 3, w[1] + Math.sin(p.ha) * 3, p.ha, 0.74, col, false); shape(c, limb(e, w, 8.5, 6.2), { fill: col, lw: 2.3, edge: 7 }); for (const u of [0.72, 0.81, 0.9]) cuff(c, e, w, 7, u, 2.3, u === 0.81 ? RED : GOLD); pin(c, e[0], e[1], 2); if (near) pin(c, s[0], s[1], 2); };
  arm([22, -141 + b], [p.hand2[0], p.hand2[1]], far, false);
  // torso
  shape(c, curve([[-30, -136 + b, 1], [26, -142 + b], [33, -120 + b], [32, -98], [22, -78], [24, -40, 1], [-34, -40, 1], [-28, -84], [-34, -112]]), { fill: skin, lw: 2.4 }); stroke(c, [[14, -74], [18, -62]], 1.1, 'rgba(70,40,24,.5)');
  shape(c, curve([[-34, -138 + b, 1], [-14, -148 + b], [2, -138 + b], [18, -148 + b], [30, -140 + b], [37, -116 + b], [32, -97 + b, 1], [4, -92 + b], [-30, -98 + b, 1], [-37, -118]]), { fill: blouse, lw: 2.4, edge: 11 }); stroke(c, [[-29, -101 + b], [4, -96 + b], [31, -101 + b]], 2.6, GOLD);
  // neck, necklace
  shape(c, curve([[-16, -172, 1], [-17, -152], [-20, -146, 1], [2, -136], [18, -147, 1], [9, -154], [9, -168, 1]]), { fill: skin, lw: 2.2, edge: 7 }); const nl = [[-20, -146 + b], [0, -134 + b], [19, -146 + b]]; stroke(c, nl, 6.4); stroke(c, nl, 4, GOLD); dots(c, along(nl, 8), 0.9, '#7a4b1c');
  // folded legs in the red sari
  shape(c, curve([[-80, 0, 1], [-82, -24], [-66, -48], [-34, -58], [8, -58], [34, -50], [62, -46], [82, -32], [86, -12], [80, 0, 1]]), { fill: sari, lw: 2.8, edge: 15 });
  stroke(c, [[-58, -8], [-60, -26], [-40, -42]], 1.5, 'rgba(50,14,14,.6)'); stroke(c, [[-50, -8], [10, -11], [46, -14], [56, -26], [42, -44]], 1.7, 'rgba(50,14,14,.7)'); for (const q of [-26, -4, 18]) stroke(c, [[q, -54], [q + 9, -36], [q + 6, -16]], 1.1, 'rgba(50,14,14,.4)');
  const hm = [[-76, -4.5], [0, -5.5], [78, -4.5]]; stroke(c, hm, 5.6); stroke(c, hm, 3.6, GOLD); dots(c, along([[-70, -16], [-62, -30], [-48, -40]], 5), 1.2, '#efd9a4'); dots(c, along([[56, -36], [74, -28], [78, -14]], 5), 1.2, '#efd9a4');
  // pallu
  shape(c, curve([[-36, -138 + b, 1], [-10, -146 + b, 1], [6, -112], [28, -72], [34, -52, 1], [18, -50], [-4, -78], [-30, -104], [-44, -88], [-56, -44], [-62, -14, 1], [-82, -12, 1], [-74, -56], [-60, -102]]), { fill: '#b0423a', lw: 2.5, edge: 9 }); const pl = [[-38, -132 + b], [-60, -98], [-72, -56], [-79, -15]]; stroke(c, pl, 5.4); stroke(c, pl, 3.4, GOLD); dots(c, along([[-10, -122], [8, -92], [24, -62]], 7), 1.2, '#efd9a4');
  // head
  c.save(); c.translate(-3, -160); c.rotate(p.headA || 0); c.translate(3, 160 + b * 0.6);
  shape(c, curve([[-22, -214, 1], [-2, -222], [14, -214], [19, -204], [18, -197, 1], [22, -189], [26, -183, 1], [19, -179, 1], [22, -175, 1], [19, -172, 1], [21, -168, 1], [17, -164, 1], [17, -157], [9, -152], [-6, -155], [-20, -166], [-26, -190]]), { fill: skin, lw: 2.4, edge: 11 });
  // hair cap, parting and braid
  shape(c, curve([[16, -213, 1], [2, -226], [-20, -224], [-34, -206], [-35, -180], [-26, -162], [-16, -166], [-14, -186], [-12, -202], [2, -210]]), { fill: '#2a2020', lw: 2.2, edge: 7 }); stroke(c, [[10, -217], [-8, -214], [-22, -200]], 1, 'rgba(140,110,90,.45)');
  stroke(c, [[2, -200], [9, -203], [17, -200]], 2.3, '#2a2020');
  if (p.blink) { stroke(c, [[3, -192], [9, -189.5], [16, -192]], 2.1); stroke(c, [[5, -190], [4, -187.5]], 1); } else { shape(c, curve([[1, -192, 1], [8, -196], [16, -192, 1], [9, -189]]), { fill: '#f3e8d0', lw: 1.6, shade: 0 }); dots(c, [[11, -192.5]], 2.4, '#1d1517'); stroke(c, [[-2, -192], [8, -197], [17, -193]], 1.9); }
  shape(c, ell(17, -204.5, 1.9), { fill: RED, lw: 0.5, shade: 0 }); shape(c, ell(21, -182, 2), { fill: GOLD, lw: 1, shade: 0 }); stroke(c, [[14, -171.5], [20, -171.5]], 1.7, '#7d2f2a'); jewel(c, -9, -184, 7);
  c.restore();
  const bx = p.braid || 0; shape(c, curve([[-32, -196], [-20, -178], [-19, -140], [-20 + bx, -96], [-24 + bx * 1.5, -58, 1], [-34 + bx * 1.5, -60, 1], [-38 + bx, -98], [-38, -144], [-38, -178]]), { fill: '#2a2020', lw: 2.2, edge: 7 });
  for (let i = 0; i < 8; i++) { const y = -164 + i * 13; stroke(c, [[-36 + bx * i / 8, y - 4], [-28 + bx * i / 8, y + 3], [-21 + bx * i / 8, y - 4]], 1.1, 'rgba(150,116,92,.5)'); } shape(c, curve([[-35 + bx * 1.5, -61, 1], [-23 + bx * 1.5, -59, 1], [-28 + bx * 1.8, -38, 1]]), { fill: RED, lw: 1.7, shade: 0 }); for (const y of [-158, -132, -106]) dots(c, [[-28, y], [-31, y + 3], [-25, y + 3]], 2, '#e9dfc4');
  arm([24, -138 + b], p.hand, skin, true);
}

/** Orphan boy, seated cross-legged and facing left. Origin: middle of the seat. pose: breathe, headA, blink, lift */
export function boy(c, p) {
  const skin = '#d0a673', far = '#b98f60', cloth = '#d8c79c', b = p.breathe || 0;
  // far arm rests on the knee
  let [e, w] = ik([13, -73 + b], [35, -28], 27, 25, 1); 
  shape(c, limb([13, -73 + b], e, 7.5, 5.8), { fill: far, lw: 2, edge: 5 }); shape(c, limb(e, w, 5.8, 4.6), { fill: far, lw: 2, edge: 5 }); shape(c, ell(w[0] + 1, w[1] + 1, 5.5, 4.8), { fill: far, lw: 1.8, edge: 3 });
  shape(c, curve([[-19, -79 + b], [0, -83 + b], [18, -79 + b], [23, -62], [20, -40], [22, -20, 1], [-22, -20, 1], [-20, -42], [-24, -62]]), { fill: skin, lw: 2.3, edge: 10 });
  // light cotton shawl over one shoulder
  shape(c, curve([[4, -83 + b, 1], [18, -80 + b], [24, -64], [4, -44], [-20, -26, 1], [-23, -40, 1], [-6, -58]]), { fill: cloth, lw: 2, edge: 7 }); stroke(c, [[10, -78 + b], [2, -58], [-20, -36]], 1, 'rgba(90,66,40,.55)'); stroke(c, [[17, -72], [2, -50], [-19, -31]], 1, 'rgba(90,66,40,.45)');
  // crossed legs in a cream dhoti
  shape(c, curve([[-50, 0, 1], [-57, -12], [-47, -26], [-22, -30], [22, -30], [47, -26], [57, -12], [50, 0, 1]]), { fill: cloth, lw: 2.5, edge: 10 });
  shape(c, curve([[-46, -1, 1], [-30, -12], [4, -13], [24, -4], [10, 1], [-30, 2]]), { fill: skin, lw: 2, edge: 6 }); shape(c, curve([[44, -1, 1], [32, -11], [10, -12], [-4, -5], [8, 1], [30, 2]]), { fill: skin, lw: 2, edge: 6 });
  for (const q of [[[-14, -28], [-30, -20], [-46, -16]], [[14, -28], [30, -20], [46, -16]], [[0, -28], [1, -14]]]) stroke(c, q, 1.1, 'rgba(90,66,40,.55)'); const bl = [[-22, -27], [0, -25], [22, -27]]; stroke(c, bl, 6); stroke(c, bl, 3.8, '#b98a3c');
  // neck and head (large, childlike)
  shape(c, curve([[-9, -92, 1], [-9, -80 + b], [0, -77 + b], [10, -80 + b], [10, -92, 1]]), { fill: skin, lw: 1.9, edge: 5 }); const th = [[-11, -80 + b], [0, -72 + b], [11, -80 + b]]; stroke(c, th, 1.4, '#7a3a2a'); shape(c, ell(-1, -71 + b, 2.6), { fill: '#a87034', lw: 1.2, shade: 0 });
  c.save(); c.translate(2, -86 + b); c.rotate(p.headA || 0);
  shape(c, curve([[4, -52], [22, -48], [31, -30], [31, -8], [24, 10], [15, 11], [11, -4], [8, -24]]), { fill: '#3d2a20', lw: 2.2, edge: 8 });
  shape(c, curve([[-14, -51], [4, -55], [20, -46], [23, -26], [18, -8], [6, 0], [-8, 1], [-18, -3], [-21, -9, 1], [-23, -12, 1], [-21, -14, 1], [-23, -16.5, 1], [-22, -19, 1], [-28, -23, 1], [-25, -28], [-23, -33, 1], [-23, -43]]), { fill: skin, lw: 2.3, edge: 10 });
  shape(c, curve([[-23, -41, 1], [-20, -54], [-2, -61], [18, -56], [29, -38], [28, -16], [21, -6], [18, -18], [15, -32], [4, -43], [-10, -45]]), { fill: '#3d2a20', lw: 2.2, edge: 7 }); shape(c, ell(7, -66, 10.5, 9.5), { fill: '#3d2a20', lw: 2.2, edge: 5 }); stroke(c, [[-1, -59], [7, -57], [15, -60]], 3, '#b8392d'); stroke(c, [[1, -70], [7, -73], [13, -69]], 1, 'rgba(180,140,100,.5)'); for (const q of [[[-14, -52], [2, -53], [18, -42]], [[-6, -57], [10, -54], [23, -36]]]) stroke(c, q, 0.9, 'rgba(180,140,100,.4)');
  stroke(c, [[-21, -36], [-15, -38.5], [-8, -36]], 2, '#3d2a20');
  if (p.blink) stroke(c, [[-20, -28], [-14, -26], [-8, -28.5]], 1.9); else { shape(c, curve([[-21, -28, 1], [-15, -32.5], [-8, -28, 1], [-14, -24.5]]), { fill: '#f7ecd4', lw: 1.6, shade: 0 }); dots(c, [[-16, -28.2]], 3, '#1d1517'); dots(c, [[-17, -29.4]], 0.9, '#fff'); stroke(c, [[-22, -29], [-15, -33.5], [-6, -28]], 1.8); }
  stroke(c, [[-21, -12.3], [-15, -11.4]], 1.5, '#7d3f30'); c.fillStyle = 'rgba(196,96,62,.25)'; c.fill(ell(-9, -15, 6, 4.2)); shape(c, curve([[7, -28], [13, -30], [14, -21], [8, -17]]), { fill: skin, lw: 1.6, shade: 0.5, edge: 3 }); dots(c, [[9, -15]], 1.8, GOLD); c.restore();
  // near arm holds a small peepal fig
  const h = [-30, -50 - (p.lift || 0)]; [e, w] = ik([-15, -72 + b], h, 27, 25, 1); shape(c, ell(h[0] - 6, h[1] - 4, 5), { fill: '#b0402f', lw: 1.6, shade: 0.4, edge: 3 });
  shape(c, limb([-15, -72 + b], e, 7.8, 6), { fill: skin, lw: 2, edge: 5 }); shape(c, ell(w[0] - 2, w[1], 5.8, 5), { fill: skin, lw: 1.8, edge: 3 }); shape(c, limb(e, w, 6, 4.7), { fill: skin, lw: 2, edge: 5 }); cuff(c, e, w, 5.4, 0.8, 2.2, '#7a3a2a');
}
