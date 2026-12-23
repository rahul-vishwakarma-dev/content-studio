"""Kabhi Socha? 3D: the crown cap: trapped gas, teeth folded round the neck, the soft seal, 21 teeth, a crown."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

class Crown:
    """Crown cap, top at z = 0, 21 flutes; .bend(b) folds the skirt in (0 open, 1 gripped). half keeps the back half."""
    def __init__(self, m, parent=None, half=False, liner=None):
        self.half = half; self.n = 21 * 10 // (2 if half else 1) + (1 if half else 0); self.e = empty((0, 0, 0), parent); v = self.verts(0); n, R = self.n, 7; f = [(i * R + j, ((i + 1) % n) * R + j, ((i + 1) % n) * R + j + 1, i * R + j + 1) for i in range(n - half) for j in range(R - 1)]
        self.o = kit._mesh(v, f, m, (0, 0, 0), self.e, smooth=True); s = self.o.modifiers.new('s', 'SOLIDIFY'); s.thickness = 0.06; s.offset = -1
        if liner: cut_lathe([(0.001, -0.17), (0.86, -0.17), (0.86, -0.07), (0.001, -0.07)], (0, 0, 0), liner, liner, a1=180 if half else 359.9, parent=self.e)
        move(self.o)
    def verts(self, b):
        out_ = []
        for i in range(self.n):
            a = (PI * i / (self.n - 1)) if self.half else 2 * PI * i / self.n; w_ = 0.5 + 0.5 * math.cos(21 * a)
            for r, z, k in ((0.001, 0, 0), (0.75, 0, 0), (0.93, -0.03, 0), (1.03, -0.14, 0.05), (lerp(1.12, 1.06, b), -0.3, 0.4), (lerp(1.24, 1.05, b), -0.46, 0.8), (lerp(1.36, 1.0, b), -0.6, 1)): q = r + k * 0.09 * w_ - k * 0.03; out_.append((q * math.cos(a), q * math.sin(a), z))
        return out_
    def bend(self, b):
        for p, c in zip(self.o.data.vertices, self.verts(b)): p.co = c
        self.o.data.update()
NECK = [(1.5, -4.6), (1.5, -3.6), (1.25, -2.7), (0.86, -1.5), (0.8, -0.95), (0.98, -0.78), (0.98, -0.6), (0.86, -0.5), (0.9, -0.24), (0.82, -0.18)]
RED, GLASS = '#E0202A', '#3FB56A'
def bottle(parent=None, k=1.0, liquid='#7A2A14', label=YEL):
    e = empty((0, 0, 0), parent); e.scale = (k,) * 3; lathe([(0.001, -7.2), (1.4, -7.2), (1.5, -7.0)] + NECK + [(0.001, -0.18)], (0, 0, 0), mat(GLASS, 0.1, coat=1.0), e); lathe([(1.52, -6.4), (1.53, -6.38), (1.53, -4.2), (1.52, -4.18)], (0, 0, 0), mat(label, 0.5), e); return e
class Cap(Shot):
    lines = (0, 0)
    def __init__(self):
        reset('#FFC928', '#E8563A', 0.7); self.b = bottle(None, 1); self.c = Crown(mat(RED, 0.22, coat=0.9), None); self.c.bend(0.6); self.st = move(text('?', 0.9, (0, 0, 0.03), mat('#FFFFFF', 0.3), self.c.e, 0.03, (0, 0, 0))); self.cam = camera(50); studio((0, 0, 0.5), 1.1)
    def pose(self, t):
        k = w(0, 'दाँत'); u = ease(t, 0, 0.9); self.b.location = (0, 0.6, -1.5); self.c.e.location = (0, -0.5, 0.9 + 0.08 * math.sin(t * 3)); self.c.e.rotation_euler = (lerp(0.2, 0.75, u) - 0.25 * ease(t, k - 0.4, k), 0.12 * math.sin(t * 2), 0.9 * t); s = 1.05 + 0.12 * ring(t, k, 3, 5); self.c.e.scale = (s,) * 3
        self.look(t, (0, (0, -6.6, 1.6), (0, 0, 0.4)), (k, (0.2, -4.6, 1.2), (0, 0, 0.75)), (self.b_(), (-0.2, -5.0, 1.3), (0, 0, 0.6)))
    def b_(self): return self.F.cut[1]
class Seal(Shot):
    lines = (1, 3)
    def __init__(self):
        reset('#1F5FD8', '#0A1A5A', 0.6); wall = shell([(1.5, -6.5)] + NECK, 0.17, (0, 0, 0), mat(GLASS, 0.12, coat=1), mat('#9FF0B8', 0.25, coat=0.6)); cut_lathe([(0.001, -6.5), (1.32, -6.5), (1.32, -3.6), (1.13, -2.95), (0.001, -2.95)], (0, 0, 0), mat('#7A2A14', 0.1, coat=1), mat('#A8401F', 0.2, coat=0.9)); self.c = Crown(mat(RED, 0.22, coat=0.9), None, True, mat('#FFE9A8', 0.6)); self.d = Dots(46, 0.085, mat('#DDF6FF', 0.1, coat=1, emit=0.3)); self.ar = [arrow(mat('#FFFFFF', 0.3, emit=1), None, 0.05) for _ in range(3)]
        self.p = empty(); S = steel(); cyl(0.5, 3, (0, 0.3, 2.0), S, self.p); cut_lathe([(0.001, 0.02), (1.0, 0.02), (1.12, -0.3), (1.35, -0.3), (1.35, 0.6), (0.001, 0.6)], (0, 0, 0), S, mat('#C9D2DE', 0.3), parent=self.p); self.cam = camera(50); studio((0, 0, -1.2), 1)
    def pose(self, t):
        c = self.F.cut; p, g, l = w(2, 'दबाती'), w(2, 'जकड़'), w(3, 'परत'); on = t >= c[2] - 0.05; u = ease(t, c[2], p); b = ease(t, p, g + 0.1); self.c.bend(b); self.c.e.location = (0, 0, lerp(3.2, 0.03, ease(t, c[2] - 0.05, p - 0.4)) if on else 40); self.p.location = (0, 0, lerp(4.5, 0.05, u) + 4.0 * ease(t, g + 0.5, g + 1.1) if on else 40)
        lid = ease(t, p - 0.5, p - 0.2)
        for i in range(46):
            r = self.d.r[i]; q = (t * (0.4 + 0.3 * r[4]) + r[0]) % 1; z = lerp(-5.8, 2.6, q); R = 1.15 if z < -3.3 else lerp(1.05, 0.55, clamp((z + 3.3) / 1.8)); x = (2 * r[1] - 1) * R
            if z > -0.35 and lid > 0.5: z = -0.35 - 0.9 * ((q * 7.3 + r[2]) % 1); x = (2 * r[1] - 1) * 0.55 + 0.04 * math.sin(t * 25 + i)
            elif z > -0.2: x *= 1 + 0.8 * (z + 0.2) * 0.6
            self.d.put(i, (x, -0.1 - 0.12 * r[3], z), 0.6 + 0.7 * r[2])
        for i, a in enumerate(self.ar): x = (i - 1) * 0.42; a.set([(x, -0.35, -1.6), (x * 1.3, -0.35, 0.8 + 0.12 * math.sin(t * 8))], ease(t, w(1, 'बाहर') - 0.2, w(1, 'बाहर') + 0.3) if t < c[2] else 0)
        self.look(t, (c[1], (0.4, -9.2, -1.0), (0, 0, -2.2)), (c[2], (0.1, -7.2, 0.2), (0, 0, -0.9)), (p, (0.2, -6.4, 0.4), (0, 0, -0.5)), (g, (0.4, -4.6, 0.0), (0.1, 0, -0.45)), (c[3], (0.3, -4.4, 0.0), (0.1, 0, -0.45)), (self.b, (0.9, -2.7, -0.2), (0.72, 0, -0.28)), shake=0.9 * math.exp(-6 * max(0, t - p)) * (t > p))

class Count(Shot):
    lines = (4, 4)
    def __init__(self):
        reset('#12B5B0', '#0A3F63', 0.65); self.c = Crown(mat(RED, 0.22, coat=0.9), None); self.c.bend(0.55); self.c.e.rotation_euler = (PI / 2, 0, 0); self.c.e.scale = (1.15,) * 3; self.b_ = [move(ball(0.1, (1.62 * math.sin(2 * PI * i / 21), -0.1, 1.62 * math.cos(2 * PI * i / 21)), mat('#FFD23A', 0.2, coat=0.9, emit=0.6), None, seg=20)) for i in range(21)]; self.n = [move(text(str(i), 1.15, (0, -0.08, 0), mat('#FFFFFF', 0.3, emit=0.5), None, 0.05)) for i in range(1, 22)]; self.cam = camera(50); studio((0, 0, 0), 1)
    def pose(self, t):
        a, b = self.a + 0.05, w(4, 'इक्कीस'); n = int(clamp((t - a) / (b - a)) * 21)
        for i, o in enumerate(self.b_): show(o, spring(t, a + (b - a) * i / 21, 3, 8) if t > a + (b - a) * i / 21 else 0)
        for i, o in enumerate(self.n): show(o, (1 + 0.25 * ring(t, b, 3, 5) if i == 20 else 1) if i == n - 1 else 0)
        self.c.e.rotation_euler = (PI / 2, 0, 0); self.look(t, (self.a, (0.4, -6.4, 0.3), (0, 0, 0)), (self.b, (0, -5.6, 0), (0, 0, 0)))

class Painter(Shot):
    lines = (5, 5)
    def __init__(self):
        reset('#F2A33A', '#8A2A4A', 0.65); room('#E8803A', '#7A3F2A', 0, 3.2, '#FFD9A0'); self.p = Person(None, 0, 0, 2.2, skin='#F0BE98', top='#3A3F55', legs='#2A2E40', hair='#6A3F20', style='beard'); self.c = Crown(mat(RED, 0.22, coat=0.9), None); self.c.bend(0.3); self.k = Crown(mat('#FFC21A', 0.18, 1.0, 0), None); self.k.bend(0.0); self.cam = camera(50); studio((0, 0, 2.2), 1.1)
    def pose(self, t):
        n = w(5, 'नाम'); g = w(5, 'ताज'); u = ease(t, n, n + 0.6); d = ease(t, g - 0.4, g); s = clamp(t - self.a, 0, 0.3) / 0.3; self.p.pose(0, 0, (0.15, 0.62 * (1 - u) * s + 0.1), (0.6 * (1 - u), 0.5 * u + 0.1), 0, 0, t, 0.7); h = 2.2 * self.p.hands[1].location; z = lerp(3.95, 3.28, d) + 0.1 * abs(ring(t, g, 3, 5))
        P = Vector((h.x + 0.12, h.y - 0.1, h.z + 0.45)).lerp(Vector((0, 0.02, z + 0.24)), u); r = (0.9 * (1 - u) + PI * u, 0, 1.2 * t)
        for o, on in ((self.c.e, t < n + 0.3), (self.k.e, t >= n + 0.3)): o.location = P if on else (0, 0, -40); o.rotation_euler = r; o.scale = (lerp(0.36, 0.44, u),) * 3
        self.look(t, (self.a, (0.4, -5.6, 2.8), (0.2, 0, 2.35)), (n, (0.2, -5.2, 2.8), (0.15, 0, 2.4)), (self.b, (0, -4.4, 2.8), (0, 0, 2.75)))

class Row(Shot):
    lines = (6, 6)
    def __init__(self):
        reset('#7A3FA0', '#24104A', 0.6); room('#6A3FB8', '#D8502E', 0, 4); self.e = []
        for i, (x, y, c, l) in enumerate(((-1.35, 0.6, '#FFC21A', '#E8368F'), (0, -0.3, '#FFC21A', '#FFC928'), (1.35, 0.6, '#FFC21A', '#2EA8FF'))): e = empty((x, y, 2.9)); bottle(e, 0.4, label=l); k = Crown(mat(c, 0.16, 1.0, 0), e); k.bend(1.0); k.e.scale = (0.4,) * 3; self.e.append((e, k))
        self.cam = camera(50); studio((0, 0, 2), 1.1)
    def pose(self, t):
        g = w(6, 'ताज')
        for i, (e, k) in enumerate(self.e): e.location.z = 2.9 + 0.1 * abs(math.sin(t * 5 + i)) * (t > g); k.e.location = (0, 0, 0.02 + 1.6 * (1 - ease(t, g - 0.5 + 0.1 * i, g + 0.1 * i))); k.e.rotation_euler = (0, 0, t)
        self.look(t, (self.a, (0.5, -8.0, 3.0), (0, 0, 1.9)), (self.b, (0, -5.8, 3.0), (0, 0, 2.3)))
F.play([Cap, Seal, Count, Painter, Row])
