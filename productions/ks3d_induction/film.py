"""Kabhi Socha? 3D: what is under the glass: a copper coil that makes the pot heat itself."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

def pot(col='#C9D2DC', parent=None, half=True, metal=True):
    e = empty((0, 0, 0), parent); M = mat(col, 0.2, 1.0, 0.0) if metal else mat(col, 0.3); a = dict(parent=e, a1=180 if half else 360, seg=56)
    cut_lathe([(0.0, 0.0), (1.35, 0.0), (1.45, 0.08), (1.45, 1.55), (1.55, 1.6), (1.5, 1.66), (1.36, 1.6), (1.36, 0.16), (0.0, 0.16)], (0, 0, 0), M, mat('#FFFFFF', 0.3, coat=0.5) if half else M, **a)
    for s in (-1, 1): Tube([(s * 1.44, 0.1, 1.2), (s * 1.8, 0.1, 1.25), (s * 1.8, 0.1, 0.9), (s * 1.44, 0.1, 0.9)], 0.07, mat('#20263F', 0.4), e)
    return e
class Stove(Shot):
    lines, wide = (0, 6), 1.3
    def __init__(self):
        reset('#FF8A3D', '#B21E52', 0.6); box((14, 8, 0.4), (0, 1, -1.75), mat('#C47A3A', 0.45, coat=0.4), 0.05)
        b = self.body = empty(); K = mat('#20263F', 0.35, coat=0.5); box((4.4, 3.4, 0.2), (0, 0.2, -1.4), K, 0.08, b); [box((0.16, 3.4, 0.75), (s * 2.12, 0.2, -1.0), K, 0.05, b) for s in (-1, 1)]; box((4.4, 0.16, 0.75), (0, 1.85, -1.0), K, 0.05, b); self.lip = box((4.4, 0.14, 0.75), (0, -1.45, -1.0), K, 0.05); move(self.lip); self.led = move(ball(0.07, (1.4, -1.54, -1.0), mat('#FF3A2A', 0.3, emit=6)))
        g = self.glass = empty(); box((4.5, 3.5, 0.1), (0, 0.2, -0.57), mat('#101426', 0.08, coat=1.0), 0.04, g); [lathe([(r, -0.005), (r + 0.03, 0.006), (r + 0.06, -0.005)], (0, 0.2, -0.515), mat('#FFFFFF', 0.4, emit=0.6), g, seg=64) for r in (0.9, 1.45)]
        co = self.coil = empty((0, 0.2, -1.0)); C = mat('#F2803A', 0.2, 1.0, 0.0, emit=0.25); self.C = Tube([((0.3 + 0.021 * i) * math.cos(i * 0.35), (0.3 + 0.021 * i) * math.sin(i * 0.35), 0) for i in range(58)], 0.055, C, co)
        cyl(1.65, 0.1, (0, 0, -0.14), mat('#2B3150', 0.5), co)
        self.p, self.cu = pot(), pot('#F07A3A'); W = mat('#2EA8FF', 0.06, coat=1.0); self.wa = cut_lathe([(0.0, 0.17), (1.34, 0.17), (1.34, 1.15), (0.0, 1.15)], (0, 0.02, 0), W, W, parent=self.p); self.wb = cut_lathe([(0.0, 0.17), (1.34, 0.17), (1.34, 1.15), (0.0, 1.15)], (0, 0.02, 0), W, W, parent=self.cu)
        self.bub = Dots(38, 0.07, mat('#EAF7FF', 0.1, coat=1, emit=0.5), seg=12); self.st = Steam(14, 0.18); self.sp = Dots(28, 0.05, mat('#7FE0FF', 0.3, emit=6), seg=10); self.hot = move(cut_lathe([(0.0, 0.01), (1.36, 0.01), (1.36, 0.15), (0.0, 0.15)], (0, -0.012, 0), mat('#FF5A1F', 0.4, emit=3.5), mat('#FF5A1F', 0.4, emit=3.5), a1=180))
        self.fld = [Tube([(0, 0, 0)] * 5, 0.028, mat('#8A5CFF', 0.3, emit=1.6)) for _ in range(6)]; self.ed = [Tube([(0, 0, 0)] * 14, 0.035, mat('#FFE23A', 0.3, emit=6)) for _ in range(4)]
        m = self.mag = empty(); R = mat('#E0202A', 0.25, coat=0.9); Tube([(-0.42, 0, 0.35), (-0.42, 0, -0.35), (0.0, 0, -0.95), (0.42, 0, -0.35), (0.42, 0, 0.35)], 0.17, R, m); [cyl(0.175, 0.3, (s * 0.42, 0, 0.42), steel('#F4F7FA', 0.2), m) for s in (-1, 1)]
        self.cam = camera(50); studio((0, 0, 0.3), 0.9)
    def pose(self, t):
        c = self.F.cut; op, hz, ed, cold, mg, stk = c[1] + 0.15, w(2, 'हज़ारों'), w(3, 'भंवर'), c[4], c[5], w(5, 'चिपका'); far = (0, 0, -40)
        o = ease(t, op, op + 0.6) * (1 - ease(t, c[6] - 0.15, c[6])); up = o * (1 - ease(t, c[3], c[3] + 0.5)); self.glass.location = (0, 0, 2.3 * up); self.lip.location = (0, -1.45, -1.0 - 1.0 * o); show(self.lip, 1 - o)
        pz = -0.51 + 2.35 * up; mag = mg <= t < c[6]; cop = cold <= t < mg; tip = ease(t, mg + 0.1, mg + 0.6) if mag else 0
        self.p.location = far if cop else (0, 0.2, pz + 1.7 * tip); self.p.rotation_euler = (0.0, PI * 0.0, 0); self.cu.location = (0, 0.2, pz) if cop else far; self.wa.scale = (1, 1, 1) if not mag else (0.001,) * 3
        dry = cop or mag; heat = 0 if dry else (1 if t < c[1] or t > c[6] else ease(t, w(3, 'खुद'), w(3, 'गर्म'))); boil = heat * (t < c[1] or t > w(3, 'खुद'))
        for i in range(38): r = self.bub.r[i]; q = (t * (0.9 + r[1]) + r[2]) % 1; self.bub.put(i, (2.5 * (r[0] - 0.5), 0.1, pz + 0.2 + 0.95 * q), boil * (0.4 + 0.9 * q))
        self.st.pose(t, (0, 0.2, pz + 1.3), 1.7, boil, 1.8); self.hot.location = (0, 0.2, pz) if heat > 0.02 else far; self.hot.scale = (1, 1, 1)
        fq = (t * 2.2) % 1; al = op + 0.7 < t < c[6]
        for i in range(28): a = (i / 28) * 58 * 0.35; q = (i / 28 + (t * 0.5 if int(t * 3) % 2 else -t * 0.5)) % 1; u = q * 57; r = 0.3 + 0.021 * u; self.sp.put(i, (r * math.cos(u * 0.35), 0.2 + r * math.sin(u * 0.35), -0.92) if al and t > hz - 0.8 else None, 1)
        fon = hz < t < c[6]
        for i, f in enumerate(self.fld):
            f.o.hide_render = not fon or mag; s = 1 if i % 2 else -1; k = 0.5 + 0.35 * (i // 2) + 0.08 * math.sin(t * 12 + i); f.set([(s * 0.25, -0.35, -0.95), (s * (0.25 + 0.2 * k), -0.4, -0.95 + 0.9 * k), (s * (0.6 + 0.6 * k), -0.4, -0.95 + 1.1 * k), (s * (1.1 + 0.5 * k), -0.4, -0.95 + 0.7 * k), (s * 1.4, -0.35, -0.95)])
        eo = ed - 0.1 < t < c[4]
        for i, e in enumerate(self.ed): e.o.hide_render = not eo; x = -0.96 + 0.64 * i; s = 1 if i % 2 else -1; e.set([(x + 0.27 * (1 - j / 14) * math.cos(j * 0.9 + s * t * 13), -0.1 - 0.002 * j, pz + 0.09 + 0.17 * (1 - j / 14) * math.sin(j * 0.9 + s * t * 13)) for j in range(14)])
        k = ease(t, stk - 0.35, stk); self.mag.location = (0, 0.0, lerp(-1.6, pz + 1.7 * tip - 0.6, k) + 0.04 * ring(t, stk, 9, 7)) if mag else far
        self.look(t, (0, (0.8, -8.2, 2.4), (0, 0, 0.35)), (c[1], (0.2, -6.8, 1.7), (0, 0, 0.35)), (op + 0.8, (0.3, -8.8, 4.0), (0, 0, 0.3)), (c[2], (0.1, -6.6, 3.6), (0, 0, -0.5)), (c[3], (0, -6.0, 3.0), (0, 0, -0.5)), (ed, (0, -5.6, 0.9), (0, 0, -0.15)), (c[4], (0, -5.8, 0.8), (0, 0, 0.0)), (c[4] + 0.6, (0.2, -7.4, 1.5), (0, 0, 0.25)), (c[5] + 0.6, (0, -8.0, 0.6), (0, 0, 0.8)), (c[6], (0, -7.2, 0.5), (0, 0, 0.8)), (self.b, (0.3, -7.4, 1.9), (0, 0, 0.5)))

F.play([Stove])
