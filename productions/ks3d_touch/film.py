"""Kabhi Socha? 3D: the glass, the electric net under it, a bare finger, a wool glove, copper thread."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

class Phone(Shot):
    lines = (0, 0)
    def __init__(self):
        reset('#FFC928', '#E8563A', 0.65); e = self.e = empty((0, 0, 0)); e.rotation_euler = (-0.12, 0, 0.0); box((2.3, 0.22, 4.3), (0, 0, 0), mat('#1B1F33', 0.25, coat=0.9), 0.12, e); box((2.1, 0.06, 3.95), (0, -0.1, 0), mat('#2E7BEB', 0.12, coat=1.0, emit=0.35), 0.05, e); [box((0.42, 0.05, 0.42), (-0.62 + 0.62 * (i % 3), -0.14, 1.45 - 0.62 * (i // 3)), mat(c, 0.25, coat=0.8, emit=0.3), 0.09, e) for i, c in enumerate(('#FF5A36', '#FFC928', '#21B35B', '#E8368F', '#FFFFFF', '#7A3FA0'))]
        self.f = Finger(None, 0.95, glove='#E8368F'); self.sad = empty((0, -0.16, -0.75), e); W = mat('#FFFFFF', 0.3, emit=0.8); [ball(0.13, (s * 0.32, 0, 0.2), W, self.sad, (1, 0.4, 1)) for s in (-1, 1)]; Tube([(-0.36, 0, -0.38), (-0.2, 0, -0.2), (0, 0, -0.14), (0.2, 0, -0.2), (0.36, 0, -0.38)], 0.055, W, self.sad); self.q = [move(text('?', 0.8, (0, 0, 0), mat('#FFFFFF', 0.3, emit=0.6), None, 0.06)) for _ in range(3)]; self.cam = camera(50); studio((0, 0, 0), 1.05)
    def pose(self, t):
        b = w(0, 'बंद'); tap = 0.5 - 0.5 * math.cos(t * 8.5); self.f.e.location = (0.35, -0.32 - 0.45 * (1 - tap), 0.55); self.f.e.rotation_euler = (0, 0.35, 0.35); show(self.sad, spring(t, b - 0.1, 2.4, 6)); self.sad.rotation_euler = (0, 0.12 * math.sin(t * 5), 0); self.e.rotation_euler = (-0.12, 0, 0.05 * math.sin(t * 2) + 0.06 * ring(t, b, 5, 5))
        for i, o in enumerate(self.q): show(o, spring(t, b + 0.15 + 0.15 * i, 2.4, 6)); o.location = (-1.15 + 1.15 * i, -0.5, 2.55 + 0.12 * math.sin(t * 4 + i) + 0.2 * (i == 1)); o.rotation_euler = (PI / 2, 0.15 * (i - 1), 0)
        self.look(t, (0, (0.5, -6.8, 0.6), (0.3, 0, 0.3)), (b, (0.1, -7.4, 0.5), (0.15, 0, 0.3)), (self.b, (0, -8.6, 0.6), (0.1, 0, 0.45)))

class Net(Shot):
    """Glass over a net of glowing lines. mode: bare finger, wool glove or thread glove."""
    lines, glove = (1, 3), None
    def __init__(self):
        reset('#1F2E8A', '#070A24', 0.45); B = empty((0, 0, 0)); box((5.2, 5.2, 0.4), (0, 0.6, -0.75), mat('#1B1F33', 0.4, coat=0.5), 0.12); self.gl = move(box((5.2, 5.2, 0.16), (0, 0.6, 0), mat('#BFEFFF', 0.04, coat=1.0, alpha=0.28), 0.04)); self.X, self.Y = [], []
        for i in range(9): v = -2.0 + 0.5 * i; m1, m2 = mat('#28F0D0', 0.3, emit=1.0 + i * 0.001), mat('#FFB02E', 0.3, emit=1.0 + i * 0.001); self.X.append((v, Tube([(v, -1.8, -0.4), (v, 3.0, -0.4)], 0.04, m1), m1)); self.Y.append((v + 0.6, Tube([(-2.4, v + 0.6, -0.32), (2.4, v + 0.6, -0.32)], 0.04, m2), m2))
        g = self.glove; self.f = Finger(None, 1.0, glove='#E8368F' if g else None); self.f.e.rotation_euler = (0, -0.75, 0.25)
        if g == 'wool': [Tube([(0.25 + 0.17 * i, 0.2 * math.cos(a), 0.02 + 0.03 * i + 0.2 * math.sin(a)) for a in (2 * PI * j / 8 for j in range(9))], 0.035, mat('#FF7AB8', 0.95, coat=0), self.f.e) for i in range(8)]
        if g == 'thread': self.th = [Tube([(0.1 + 0.055 * j, 0.215 * math.cos(j * 0.9 + p), 0.01 * j + 0.215 * math.sin(j * 0.9 + p)) for j in range(28)], 0.028, mat('#FF9A3A', 0.18, 0.9, 0.3, emit=0.4), self.f.e) for p in (0, PI)]
        self.d = Dots(40, 0.055, mat('#FFFFFF', 0.3, emit=2)); self.r = [move(hoop((0, 0, 0), mat('#FFE23A', 0.3, emit=1.6), None, 'Z', 1, 0.045)) for _ in range(3)]; self.fl = Dots(14, 0.06, mat('#8FE3FF', 0.3, emit=1.4)); self.l = bulb_light((0, 0, 0.5), 1, '#FFE9A8', 0.3); self.cam = camera(50); studio((0, 0, 0.4), 0.75)
    def em(self, m, k): next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = k
    def net(self, t, k, p):
        for (v, o, m) in self.X: q = k * math.exp(-((v - p[0]) / 0.45) ** 2); o.set([(v, -1.8, -0.4), (v, p[1] - 0.8, -0.4), (v, p[1], -0.4 + 0.24 * q), (v, p[1] + 0.8, -0.4), (v, 3.0, -0.4)]); self.em(m, 0.7 + 0.15 * math.sin(t * 6 + v * 3) + 2.6 * q)
        for (v, o, m) in self.Y: q = k * math.exp(-((v - p[1]) / 0.45) ** 2); o.set([(-2.4, v, -0.32), (p[0] - 0.8, v, -0.32), (p[0], v, -0.32 + 0.22 * q), (p[0] + 0.8, v, -0.32), (2.4, v, -0.32)]); self.em(m, 0.7 + 0.15 * math.sin(t * 6 + v * 3) + 2.6 * q)
        for i in range(40): r = self.d.r[i]; u = (t * 0.45 + r[0]) % 1; v = -2.0 + 0.5 * int(r[1] * 9); self.d.put(i, (v, -1.8 + 4.8 * u, -0.38) if i % 2 else (-2.4 + 4.8 * u, v + 0.6, -0.3), 0.9)
    def pose(self, t):
        if self.lines[0] == 1:
            c = self.F.cut; to = w(2, 'छूते'); hr = w(3, 'यहाँ'); j = w(1, 'जाल'); op = ease(t, w(1, 'नीचे') - 0.3, j) * (1 - ease(t, c[2], c[2] + 0.5)); self.gl.location.z = 1.0 * op; P = (0.0, 0.2); k = ease(t, to, to + 0.2); z = lerp(2.6, 0.27, ease(t, to - 0.6, to)); self.f.e.location = (P[0], P[1], z + (3 if t < c[2] else 0))
            for i in range(14): u = (t * 0.9 + i / 14) % 1; q = 0.25 + 2.4 * u; self.fl.put(i, (P[0] + q * 0.7, P[1] - 0.28, z + 0.1 + q * 0.72), 1.0 if c[2] < t < to + 1.5 else 0)
            keys = ((c[1], (0.6, -6.6, 3.6), (0, 0.4, 0.3)), (j, (0.3, -5.8, 3.8), (0, 0.4, 0.15)), (c[2], (0.3, -5.6, 3.6), (0, 0.4, 0.1)), (to, (0.4, -5.6, 2.8), (0.2, 0.2, 0.4)), (c[3], (0.2, -4.6, 2.6), (0.1, 0.2, 0.1)), (self.b, (0, -5.0, 3.4), (0.05, 0.2, 0.0)))
        elif self.glove == 'wool':
            hr = 1e9; k = 0; P = (0, 0.2); tap = 0.5 - 0.5 * math.cos((t - self.a) * 6); self.f.e.location = (0, 0.2, 0.3 + 0.35 * (1 - tap)); keys = ((self.a, (0.5, -5.8, 2.8), (0.3, 0.2, 0.4)), (self.b, (0.1, -4.8, 2.2), (0.15, 0.2, 0.2)))
        else:
            to = w(5, 'धागे'); hr = to + 0.1; k = ease(t, to, to + 0.2); P = (0, 0.2); self.f.e.location = (0, 0.2, lerp(1.9, 0.27, ease(t, to - 0.6, to))); keys = ((self.a, (0.6, -4.4, 2.6), (0.5, 0.1, 1.6)), (to - 0.5, (0.5, -4.2, 2.4), (0.5, 0.1, 1.5)), (to + 0.2, (0.3, -5.4, 2.6), (0.2, 0.2, 0.4)), (self.b, (0.1, -5.0, 2.8), (0.1, 0.2, 0.2)))
        self.net(t, k, P); self.l.data.energy = 0.01 + 18 * k
        for i, o in enumerate(self.r): q = ((t - hr) * 0.9 + i / 3) % 1; o.location = (P[0], P[1], 0.12); show(o, 0.2 + 1.3 * q if t > hr else 0)
        self.look(t, *keys)
class Wool(Net): lines, glove = (4, 4), 'wool'
class Thread(Net): lines, glove = (5, 5), 'thread'

class End(Shot):
    lines = (6, 6)
    def __init__(self):
        reset('#12B5B0', '#0A3F63', 0.6); room('#19BDB8', '#F2A33A', 0, 3.2); self.p = Person(None, 0, 0, 1.9, skin='#D99A6B', top='#FFC928'); e = self.e = empty(); box((0.62, 0.07, 1.1), (0, 0, 0), mat('#1B1F33', 0.25, coat=0.9), 0.05, e); box((0.55, 0.03, 0.98), (0, -0.035, 0), mat('#2E7BEB', 0.12, coat=1, emit=0.6), 0.03, e); W = mat('#FFFFFF', 0.3, emit=1); [ball(0.05, (s * 0.12, -0.06, 0.12), W, e, (1, 0.4, 1)) for s in (-1, 1)]; Tube([(-0.15, -0.06, -0.06), (-0.07, -0.06, -0.14), (0.07, -0.06, -0.14), (0.15, -0.06, -0.06)], 0.022, W, e); self.b1 = [Bolt(0.022, '#FFE98A') for _ in range(2)]; self.cam = camera(50); studio((0, 0, 1.6), 1)
    def pose(self, t):
        k = w(6, 'बिजली'); self.p.pose(0, 0, (0.55, 0.42), (0.5, -0.1), 0, 0, t, 0.8); h = self.p.e.location + 1.9 * self.p.hands[1].location; self.e.location = (h.x + 0.02, h.y - 0.18, h.z + 0.42 + 0.02 * math.sin(t * 3)); g = Vector(self.e.location); l = self.p.e.location + 1.9 * self.p.hands[0].location
        for i, b in enumerate(self.b1): b.set(l + Vector((0, -0.12, 0.05)), g + Vector((-0.3, -0.1, 0)), t + 0.1 * i, 0.12, 9, k <= t < k + 0.6 or (t % 1.3) < 0.25)
        self.look(t, (self.a, (0.5, -6.4, 2.4), (0.15, 0, 1.9)), (self.b, (0, -6.2, 2.4), (0.15, 0, 1.95)))
F.play([Phone, Net, Wool, Thread, End])
