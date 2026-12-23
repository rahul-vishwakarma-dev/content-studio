"""Kabhi Socha? 3D: a mothball that turns straight into gas: the cupboard, the packed crystal, the moth, the high shelf."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

def shirt(parent, x, c, z=0.0, k=1.0):
    e = empty((x, 0, z), parent); e.scale = (k,) * 3; slab([(-0.32, -1.35), (-0.34, -0.3), (-0.62, -0.62), (-0.78, -0.38), (-0.4, 0.08), (-0.14, 0.16), (0, 0.06), (0.14, 0.16), (0.4, 0.08), (0.78, -0.38), (0.62, -0.62), (0.34, -0.3), (0.32, -1.35)], 0.16, (0, 0, 0), mat(c, 0.75, coat=0), 0.05, e, 2); Tube([(0, 0, 0.12), (0, 0, 0.42), (0.1, 0, 0.5), (0.0, 0, 0.58)], 0.022, steel(), e); return e
BALL = '#F6F9FF'
class Cupboard(Shot):
    lines = (0, 1)
    def __init__(self):
        reset('#12B5B0', '#0A3F63', 0.6); room('#19BDB8', '#8A5A2E', 0, 3.2); W, I = mat('#C4703A', 0.45, coat=0.4), mat('#8A4B22', 0.6); box((4.2, 0.15, 4.9), (0, 1.35, 2.5), I, 0.02); [box((0.18, 1.6, 4.9), (s * 2.05, 0.6, 2.5), W, 0.04) for s in (-1, 1)]; box((4.3, 1.6, 0.2), (0, 0.6, 5.0), W, 0.04); box((4.3, 1.6, 0.2), (0, 0.6, 0.62), W, 0.04); box((4.3, 1.5, 0.55), (0, 0.6, 0.3), W, 0.04); cyl(0.05, 4.0, (0, 0.5, 4.2), steel(), axis='X'); [box((0.1, 1.9, 4.6), (s * 2.3, -1.0, 2.55), W, 0.04, None, (0, 0, s * -0.5)) for s in (-1, 1)]; self.s = [shirt(None, x, c, 3.66, 0.82) for x, c in ((-1.3, '#E8368F'), (0.0, '#FFC928'), (1.3, '#2E7BEB'))]; [setattr(o.location, 'y', 0.5) for o in self.s]
        B = mat(BALL, 0.3, coat=0.8); self.b1 = move(ball(0.42, (0, 0, 0), B)); self.o = [move(ball(0.2, (x, -0.1, 0.92), B)) for x in (-1.3, 1.35)]; self.g = Dots(46, 0.05, mat('#CFE6FF', 0.4, emit=0.8, alpha=0.8)); self.x = [move(text('?', 0.9, (0, -0.4, 1.15), mat('#FFC928', 0.3, emit=1.0), None, 0.08))]; self.cam = camera(50); studio((0, 0, 2.2), 1)
    def pose(self, t):
        end = self.lines[0] == 6; k = w(0, 'गायब') if not end else w(6, 'हवा'); a0 = self.a + (0.7 if not end else 0.2); s = 1 - ease(t, a0, k + 0.35); s = max(0, s); self.b1.location = (0, -0.35, 0.74 + 0.42 * s); show(self.b1, s ** 0.7 if s > 0.02 else 0); [show(o, max(0.001, s) ** 0.6) for o in self.o]
        for i in range(46): r = self.g.r[i]; u = ((t - a0) * 0.75 + r[0]) % 1; self.g.put(i, (0.9 * (r[1] - 0.5) * (0.6 + 2.2 * u), -0.45 + 0.3 * r[2], 1.0 + 2.6 * u), 1.4 * (1 - u) * (0.05 < s < 0.98))
        show(self.x[0], spring(t, k + 0.45, 2.4, 6) * (t < self.F.cut[1] + 0.2) if not end and t > k + 0.45 else 0); y = w(1, 'कपड़े') if not end else 1e9
        for i, o in enumerate(self.s): o.rotation_euler = (0, 0.05 * math.sin(t * 2 + i) + 0.22 * ring(t, y, 1.6, 2) * (t > y), 0)
        if end: self.look(t, (self.a, (0.3, -5.8, 1.8), (0, 0, 1.45)), (self.b, (0, -8.2, 2.8), (0, 0, 2.4)))
        else: self.look(t, (0, (0.3, -4.6, 1.8), (0, 0, 1.35)), (k, (0, -5.4, 1.9), (0, 0, 1.5)), (self.F.cut[1], (0, -6.0, 2.2), (0, 0, 1.8)), (self.b, (0.2, -7.6, 2.8), (0, 0, 2.7)))

class Crystal(Shot):
    lines = (2, 3)
    def __init__(self):
        reset('#3B2A9A', '#120A3A', 0.55); rn = random.Random(4); self.B = mat('#DCE8FF', 0.25, coat=0.9); self.p = []; h = 0.36
        for z in range(-5, 6):
            for x in range(-5, 6):
                for y in range(0, 3):
                    v = Vector((x * h + (0.5 * h if z % 2 else 0), y * h * 0.9, z * h * 0.9))
                    if v.length < 1.72: self.p.append((v, rn.random(), rn.random(), rn.random()))
        self.p.sort(key=lambda q: -q[0].length - 0.25 * q[1]); self.d = Dots(len(self.p), 0.2, self.B, seg=18); self.ti = [Tube([(0, 0, 0)] * 2, 0.03, mat('#FFB02E', 0.4, emit=0.8), smooth=False) for _ in ()]; self.dr = empty((0, -1.4, -0.1)); lathe([(0.001, -0.42), (0.26, -0.34), (0.36, -0.1), (0.27, 0.14), (0.001, 0.62)], (0, 0, 0), mat('#2EA8FF', 0.05, coat=1), self.dr); [box((1.7, 0.1, 0.18), (0, -0.4, 0), mat('#FF2A3A', 0.3, emit=1), 0.03, self.dr, (0, s * 0.78, 0)) for s in (-1, 1)]; self.cam = camera(50); studio((0, 0, 0), 1)
    def pose(self, t):
        c = self.F.cut[3]; g = w(2, 'गैस'); m = w(2, 'बिना'); N = len(self.p); show(self.dr, spring(t, m, 2.4, 6) * (t < c) if t > m else 0); e = self.b - 0.3
        for i, (v, a, b, r) in enumerate(self.p):
            st = g - 0.25 + 0.9 * (i / N) * (i < N * 0.28) / 0.28 if i < N * 0.28 else lerp(c, e, (i - N * 0.28) / (N * 0.72) * 1.35); q = t - st; j = 0.02 * math.sin(t * 25 + i)
            if q < 0: self.d.put(i, v + Vector((j, 0, j)), 1)
            else: d = (v + Vector((0, -0.6, 0.7))).normalized(); p = v + d * (0.4 * q + 2.0 * q * q * 0.7) + Vector((0.3 * math.sin(t * 3 + a * 6), 0, 0.3 * q)); self.d.put(i, p, max(0, 0.75 - 0.22 * q) if p.length < 6 else 0)
        self.look(t, (self.a, (0.6, -7.6, 0.6), (0, 0, 0)), (g, (0.2, -6.6, 0.3), (0, 0, 0.1)), (c, (0, -7.0, 0.3), (0, 0, 0.15)), (self.b, (-0.3, -6.4, 0.2), (0, 0, 0.1)))

class Moth(Shot):
    lines = (4, 4)
    def __init__(self):
        reset('#F2A33A', '#8A2A4A', 0.6); box((14, 0.6, 9), (0, 1.0, -0.5), mat('#2E7BEB', 0.95, coat=0), 0.1); [Tube([(-6 + 0.5 * j, 0.68 + 0.05 * (j % 2), -4 + 0.5 * i) for j in range(25)], 0.05, mat('#5A9BFF', 0.9, coat=0), smooth=False) for i in range(17)]; cyl(0.62, 0.1, (0.1, 0.69, -0.35), mat('#173A8A', 0.9, coat=0), axis='Y'); e = self.e = empty(); M, D = mat('#D8B27A', 0.7, coat=0.1), mat('#8A6A3A', 0.7); lathe([(0.001, -0.75), (0.17, -0.45), (0.2, 0.0), (0.15, 0.4), (0.001, 0.5)], (0, 0, 0), D, e); ball(0.2, (0, -0.02, 0.55), M, e); [ball(0.075, (s * 0.11, -0.15, 0.6), mat('#14100E', 0.1, coat=1), e) for s in (-1, 1)]; [Tube([(s * 0.07, 0, 0.7), (s * 0.2, -0.02, 0.95), (s * 0.4, -0.02, 1.08)], 0.016, D, e) for s in (-1, 1)]; self.wg = []
        for s in (-1, 1): g = empty((s * 0.1, 0.05, 0.15), e); slab([(0, 0.12), (s * 0.75, 0.55), (s * 1.15, 0.3), (s * 0.95, -0.25), (s * 0.6, -0.75), (s * 0.15, -0.55)], 0.04, (0, 0, 0), M, 0.015, g); ball(0.14, (s * 0.7, -0.03, 0.12), D, g, (1, 0.2, 1)); self.wg.append((s, g))
        self.g = Dots(70, 0.1, mat('#CFE6FF', 0.5, emit=0.5, alpha=0.75)); self.cam = camera(50); studio((0, 0, 0), 1)
    def pose(self, t):
        k = w(4, 'कीड़ों'); m = w(4, 'मारती'); f = ease(t, m - 0.2, m + 0.5); a = t - self.a; self.e.location = (0.1 + 0.12 * math.sin(t * 9) * (1 - f), -0.25, 0.35 + 0.1 * math.sin(t * 5) * (1 - f) - 3.6 * f * f); self.e.rotation_euler = (0, 0.12 * math.sin(t * 6) + 2.6 * f, 0); [setattr(g, 'rotation_euler', (0, 0, s * (0.35 + 0.65 * math.sin(t * 34) * (1 - f)))) for s, g in self.wg]
        for i in range(70): r = self.g.r[i]; u = clamp((a - 0.3 - 1.2 * r[0]) / 1.2); self.g.put(i, (lerp(-3.2, 2.6 * (r[1] - 0.5), u) + 0.15 * math.sin(t * 3 + i), -0.7 - 0.5 * r[2], 3.0 * (r[3] - 0.5) + 0.3 + 0.12 * math.sin(t * 2 + i)), (0.5 + r[4]) * min(1, u * 4))
        self.look(t, (self.a, (0.4, -6.6, 0.6), (0.05, 0, 0.2)), (self.b, (0, -5.6, 0.3), (0.05, 0, 0.0)))

class Safe(Shot):
    lines = (5, 5)
    def __init__(self):
        reset('#FF8A3A', '#7A1F3A', 0.6); room('#FFB24A', '#D8502E', 0, 3.0); self.p = Person(None, -0.65, 0.2, 1.35, skin='#D99A6B', top='#21B35B'); self.m = Person(None, 0.95, 0.5, 1.95, skin='#C98A5B', top='#E8368F', style='bun').saree(); box((2.6, 0.8, 0.12), (-0.75, 2.4, 3.65), mat('#8A4B22', 0.5, coat=0.3), 0.03); [box((0.1, 0.6, 0.5), (-0.75 + s * 0.9, 2.5, 3.35), mat('#8A4B22', 0.5), 0.02) for s in (-1, 1)]; j = self.j = empty(); lathe([(0.001, 0), (0.3, 0), (0.34, 0.06), (0.34, 0.6), (0.26, 0.7), (0.26, 0.76)], (0, 0, 0), mat('#BFEFFF', 0.05, coat=1.0, alpha=0.35), j); cyl(0.3, 0.14, (0, 0, 0.82), mat('#E0202A', 0.35, coat=0.6), j); [ball(0.13, p, mat(BALL, 0.3, coat=0.8), j) for p in ((-0.13, -0.05, 0.16), (0.13, -0.05, 0.16), (0, 0.1, 0.18), (0, -0.05, 0.38))]; self.w = [Tube([(0, 0, 0)] * 4, 0.035, mat('#CFE6FF', 0.5, emit=0.7)) for _ in range(3)]; self.cam = camera(50); studio((0, 0, 2.0), 1.05)
    def pose(self, t):
        g, b, d = w(5, 'हमारे'), w(5, 'बच्चों'), w(5, 'दूर'); u = ease(t, b, d + 0.3); s = self.p.e; self.m.pose(0.25 * (t < b), 0, (0.2, lerp(0.3, 0.95, ease(t, b - 0.3, d))), (-0.5 * (t < b), 0.6 * u), 0, 0.1 * math.sin(t * 9) * (g < t < b), t, 0.8 * (t > d)); self.p.pose(0, 0, (0.15, lerp(0.55, 0.75, u)), (0.7, 0.3 + 0.6 * u), 0, 0, t, 0.0 if t > b else 0.8); h = self.m.e.location + 1.95 * self.m.hands[1].location; st = Vector((0.15, -0.55, 0.95)); en = Vector((-0.75, 2.2, 3.72)); self.j.location = st.lerp(en, u) + Vector((0, -0.9 * math.sin(PI * u), 0.5 * math.sin(PI * u)))
        for i, o in enumerate(self.w): p = Vector(self.j.location) + Vector((0.2 * (i - 1), -0.1, 0.95)); o.set([p + Vector((0.08 * math.sin(t * 5 + k * 1.6 + i), 0, 0.2 * k)) for k in range(4)]); o.o.hide_render = u > 0.05
        self.look(t, (self.a, (0.3, -6.6, 1.9), (0.1, 0, 1.6)), (b, (0.2, -7.0, 2.2), (0.1, 0, 1.8)), (self.b, (0, -8.0, 2.7), (0.1, 0, 2.75)))
class Gone(Cupboard): lines = (6, 6)
F.play([Cupboard, Crystal, Moth, Safe, Gone])
