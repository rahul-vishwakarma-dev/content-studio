"""Kabhi Socha? 3D: static shock: charge from the carpet, dry air, the spark at the knob."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

def minus(parent=None):
    e = empty((0, 0, -50), parent); ball(0.1, (0, 0, 0), mat('#2EA8FF', 0.2, coat=0.9, emit=0.9), e, seg=18); box((0.1, 0.03, 0.028), (0, -0.1, 0), mat('#FFFFFF', 0.3, emit=2), 0.006, e); return e
class Door(Shot):
    lines, wide = (0, 1), 1.4
    def __init__(self):
        reset('#7A3FA0', '#24104A', 0.5); room('#6A3FB8', '#D8502E', 0, 2.2); box((2.3, 0.2, 4.7), (1.35, 1.95, 2.35), mat('#F2A33A', 0.4, coat=0.5), 0.04); [box((1.5, 0.08, 1.5), (1.35, 1.83, z), mat('#E08A20', 0.4, coat=0.5), 0.06) for z in (1.15, 3.35)]; cyl(0.2, 0.08, (0.52, 1.8, 2.2), steel(), axis='Y'); self.knob = (0.52, 1.5, 2.2); ball(0.2, self.knob, mat('#FFD23A', 0.12, 1.0, 0.0)); cyl(0.07, 0.3, (0.52, 1.7, 2.2), steel(), axis='Y')
        self.p = Person(None, -0.75, 0.9, 1.95, top='#E8368F', style='plait', hair='#17120F'); self.b1 = [Bolt(0.035), Bolt(0.02), Bolt(0.02)]; self.fl = bulb_light((0.3, 1.2, 2.2), 1, '#A8D0FF', 0.2); self.ch = [minus() for _ in range(18)]; self.hr = [Tube([(0, 0, 0)] * 3, 0.018, mat('#17120F', 0.4), self.p.head) for _ in range(14)]; self.cam = camera(50); studio((0, 0, 2), 0.8)
    def pose(self, t):
        z = w(0, 'झटका') if t < 60 else 0; y = self.F.cut[1]; r = ease(t, 0, z - 0.1); d = t - z; zap = 0 <= d < 0.35; f = math.exp(-1.4 * max(0, d)) * (d > 0); on = t >= y or self.lines[0] > 1
        if self.lines[0] > 1: r, f, zap = 0.9, 0.25, (t % 1.1) < 0.4
        self.p.pose(f, 0.12 * math.exp(-5 * max(0, d)) * (d > 0) * (self.lines[0] < 2), (0.2 + 0.6 * f, 0.62 * r + 0.1 * f), (0.8 * (1 - f), 0.2), -0.12 * f, 0, t); h = self.p.e.location + 1.95 * self.p.hands[1].location; k = Vector(self.knob)
        for i, b in enumerate(self.b1): b.set(h, k, t + i * 0.2, 0.12 + 0.08 * i, on=zap)
        self.fl.data.energy = 220 * zap * (0.6 + 0.4 * math.sin(t * 80)) + 0.01
        for i, o in enumerate(self.hr): a = (i / 13 - 0.5) * 2.4; g = max(f, 0.7 * on); o.set([(0.22 * math.sin(a), 0.02, 0.21 * math.cos(a)), (0.3 * math.sin(a), 0.02, 0.26 * math.cos(a) + 0.02), ((0.24 + 0.22 * g) * math.sin(a), 0.02, (0.2 + 0.26 * g) * math.cos(a) + 0.02 * math.sin(t * 20 + i))])
        for i, o in enumerate(self.ch): a, q = i * 2.4, (i + 0.5) / 18; s = spring(t, y + i * 0.025, 2.5, 7) if self.lines[0] < 2 else 1; o.location = (-0.75 + (0.5 + 0.12 * math.sin(t * 5 + i)) * math.cos(a) * 1.25, 0.9 - 0.55, 0.5 + 2.6 * q + 0.06 * math.sin(t * 7 + i)); show(o, s * 1.1 if on else 0)
        if self.lines[0] > 1: self.look(t, (self.a, (0.3, -6.0, 2.6), (0, 0.9, 2.1)), (self.b, (-0.1, -7.4, 2.8), (0, 0.9, 2.1)))
        else: self.look(t, (0, (0.8, -5.6, 2.8), (0.05, 1, 2.15)), (z, (0.4, -4.2, 2.6), (0.1, 1, 2.15)), (z + 1.0, (0.1, -6.6, 2.7), (0, 1, 2.1)), (y, (0, -6.4, 2.6), (0, 1, 2.0)), (self.b, (-0.6, -5.2, 2.4), (-0.5, 1, 2.0)), shake=1.2 * math.exp(-4 * max(0, d)) * (d > 0))

class Carpet(Shot):
    lines = (2, 3)
    def __init__(self):
        reset('#12B5B0', '#0A3F63', 0.6); box((14, 6, 0.5), (0, 1, -0.3), mat('#8A1240', 0.9, coat=0), 0.05); rn = random.Random(1); C = [mat(c, 0.9, coat=0) for c in ('#E0305A', '#F2A33A', '#C2204A')]
        for i in range(260): x, y = rn.uniform(-3.2, 3.2), rn.uniform(-1.4, 1.8); Tube([(x, y, -0.1), (x + rn.uniform(-0.08, 0.08), y, 0.12), (x + rn.uniform(-0.12, 0.12), y - 0.05, rn.uniform(0.2, 0.3))], 0.045, C[i % 3], smooth=False)
        self.sh = []
        for s in (0, 1):
            e = empty(); slab([(-1.0, 0.0), (-1.05, 0.35), (-0.6, 0.62), (-0.05, 0.85), (0.1, 1.25), (0.72, 1.25), (0.78, 0.6), (0.75, 0.0)], 0.75, (0, 0, 0), mat('#FFC928', 0.35, coat=0.7), 0.12, e, 4); box((1.95, 0.85, 0.16), (-0.12, 0, 0.0), mat('#FFFFFF', 0.5), 0.06, e); Tube([(0.42, 0, 1.1), (0.45, 0, 2.6), (0.3, 0, 6)], 0.36, mat('#2C3A78', 0.6, coat=0), e); [Tube([(-0.5 + 0.16 * k, -0.36, 0.62 + 0.09 * k), (-0.42 + 0.16 * k, 0, 0.75 + 0.1 * k), (-0.5 + 0.16 * k, 0.36, 0.62 + 0.09 * k)], 0.03, mat('#FFFFFF', 0.5), e) for k in range(4)]; self.sh.append(e)
        self.ch = [minus() for _ in range(34)]; self.rn = [[rn.random() for _ in range(4)] for _ in range(34)]; self.dr = Dots(16, 0.09, mat('#7FD6FF', 0.08, coat=1)); self.cam = camera(50); studio((0, 0, 1), 0.9)
    def pose(self, t):
        c = self.F.cut; dry = t >= c[3]
        for i, e in enumerate(self.sh): ph = (min(t, c[3] - 0.1) - c[2]) * 5 + i * PI; e.location = (0.35 + 0.85 * math.cos(ph) - 0.2, 0.75 * i - 0.2, 0.32 + 0.28 * max(0, math.sin(ph))); e.rotation_euler = (0, -0.18 * max(0, math.sin(ph)), 0)
        for i, o in enumerate(self.ch):
            r = self.rn[i]; q = t - c[2] - 0.3 - i * 0.085; u = clamp(q / 1.0); f = self.sh[i % 2].location; o.location = (f.x - 0.9 + 1.6 * r[0] * (1 - u) + (1.05 + 0.6 * r[1]) * u, f.y - 0.55 - 0.1 * r[2], 0.3 + 3.4 * u * (0.25 + 0.75 * r[3]) + 0.05 * math.sin(t * 8 + i)); show(o, min(1, q * 6) * 1.15 if q > 0 else 0)
        x = ease(t, w(3, 'सूखी'), w(3, 'सूखी') + 0.6)
        for i in range(16): r = self.dr.r[i]; self.dr.put(i, (-2.0 + 4.0 * r[0], -1.0, 0.8 + 2.6 * r[1] + 0.06 * math.sin(t * 3 + i)), (1 - x) * dry * (0.8 + r[2]))
        self.look(t, (c[2], (0.5, -6.4, 1.9), (0, 0, 1.0)), (c[2] + 2, (0.1, -5.6, 1.6), (0, 0, 1.15)), (c[3], (-0.3, -6.0, 1.8), (0, 0, 1.6)), (self.b, (-0.2, -6.6, 2.0), (0, 0, 1.8)))

class Spark(Shot):
    lines, wide = (4, 5), 1.4
    def __init__(self):
        reset('#1A2A80', '#070A24', 0.35); box((14, 0.4, 14), (0, 2.6, 0), mat('#C4601E', 0.5, coat=0.4), 0); ball(1.0, (-1.55, 0.2, 0), mat('#FFD23A', 0.1, 1.0, 0.0)); cyl(0.35, 2.2, (-1.55, 1.4, 0), steel(), axis='Y'); self.f = Finger(None, 1.05); self.ch = [minus() for _ in range(26)]; rn = random.Random(7); self.rn = [[rn.random() for _ in range(3)] for _ in range(26)]; self.b1 = [Bolt(0.05), Bolt(0.028), Bolt(0.028), Bolt(0.02, '#FFFFFF')]; self.l = bulb_light((-0.2, -0.6, 0.1), 1, '#A8D0FF', 0.15); self.cam = camera(50); studio((0, 0, 0), 0.55)
    def pose(self, t):
        c = self.F.cut; j, s2 = w(4, 'कूद'), w(5, 'चिंगारी'); x = lerp(2.0, 0.42, ease(t, c[4], j - 0.05)); zap = j <= t < j + 0.45 or t > s2 - 0.1; rec = 0.12 * ring(t, j, 3, 5); self.f.e.location = (x + max(0, rec), 0, 0); a, b = (x + 0.02, 0, 0), (-0.58, 0.05, 0.03)
        for i, q in enumerate(self.b1): q.set(a, b, t + i * 0.13, 0.13 + 0.04 * i, on=zap)
        self.l.data.energy = 90 * zap * (0.7 + 0.3 * math.sin(t * 83)) + 0.01
        for i, o in enumerate(self.ch): r = self.rn[i]; k = ease(t, c[4] + 0.2, j); px = lerp(0.6 + 2.0 * r[0], 0.1 + 0.9 * r[0] ** 2, k); go = clamp((t - j - 0.1 * r[1]) / 0.25); o.location = vlerp((x + px, -0.42, 0.2 * (r[1] - 0.5) + 0.05), (-0.7, -0.5, 0), go); show(o, 0.9 * (1 - go) + 0.0)
        self.look(t, (c[4], (0.5, -6.6, 0.8), (0.35, 0, 0)), (j, (0.1, -4.6, 0.3), (0, 0, 0)), (c[5], (0, -4.4, 0.3), (0, 0, 0)), (self.b, (0, -2.9, 0.15), (-0.08, 0, 0.0)), shake=1.4 * math.exp(-5 * max(0, t - j)) * (t > j))

class Again(Door): lines = (6, 6)
F.play([Door, Carpet, Spark, Again])
