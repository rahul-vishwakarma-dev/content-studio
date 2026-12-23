"""Kabhi Socha? 3D: a dog walk in the mountains, a burr hook up close, hooks and loops, a space suit."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

FUR = '#8A5A34'
class Shoe(Shot):
    lines = (0, 0)
    def __init__(self):
        reset('#12B5B0', '#0A3F63', 0.65); room('#19BDB8', '#F2A33A', 0, 3.4); e = self.e = empty((0, -0.4, 0)); e.scale = (1.35,) * 3; slab([(-1.0, 0.1), (-1.05, 0.38), (-0.6, 0.62), (-0.05, 0.85), (0.1, 1.2), (0.72, 1.2), (0.78, 0.6), (0.75, 0.1)], 0.75, (0, 0, 0), mat('#E0202A', 0.35, coat=0.7), 0.12, e, 4); box((1.95, 0.85, 0.18), (-0.12, 0, 0.08), mat('#FFFFFF', 0.5), 0.06, e); self.sl = []
        for x, z, a in ((-0.36, 0.72, 0.5), (0.0, 0.93, 0.62)): h = empty((x + 0.1, 0.0, z), e); h.rotation_euler = (0, a - 0.95, 0); g = empty((0, 0.3, 0.05), h); box((0.26, 0.95, 0.07), (0, -0.42, 0.02), mat('#FFC928', 0.4, coat=0.5), 0.03, g); box((0.2, 0.4, 0.03), (0, -0.66, -0.03), mat('#3A3F55', 0.95, coat=0), 0.01, g); self.sl.append(g)
        self.d = Quad(None, 'dog', FUR, 1.25); self.cam = camera(50); studio((0, 0, 1.2), 1)
    def pose(self, t):
        k = w(0, 'कुत्ते'); [setattr(g, 'rotation_euler', (-1.5 * (0.5 - 0.5 * math.cos((t + 0.25 * i) * 3.6)) * (t < k), 0, 0)) for i, g in enumerate(self.sl)]; u = spring(t, k - 0.1, 1.8, 6) if t > k - 0.1 else 0; self.d.e.location = (1.0, 1.4, lerp(-3.2, 0.75, min(1.1, u))); self.d.pose(t, 0, 0, 1, (0, 0.1)); self.look(t, (0, (-0.6, -4.8, 2.6), (0, -0.4, 0.95)), (k - 0.2, (-0.2, -4.6, 2.2), (0, -0.4, 1.0)), (k + 0.3, (0, -7.2, 2.4), (0, 0, 1.5)), (self.b, (0.2, -6.4, 2.3), (0, 0, 1.5)))

def burr(parent=None, r=0.3, n=60, hook=0.12):
    e = empty((0, 0, 0), parent); M = mat('#6E8A2A', 0.55, coat=0.3); H = mat('#C9A24A', 0.45, coat=0.4); ball(r, (0, 0, 0), M, e, seg=30)
    for i in range(n): z = 1 - 2 * (i + 0.5) / n; a = i * 2.39996; q = math.sqrt(1 - z * z); d = Vector((q * math.cos(a), q * math.sin(a), z)); s = d.cross(Vector((0.3, 0.2, 1))).normalized(); Tube([d * r * 0.9, d * (r + hook), d * (r + hook * 1.5) + s * hook * 0.25, d * (r + hook * 1.35) + s * hook * 0.6, d * (r + hook * 1.0) + s * hook * 0.6], r * 0.045, H, e)
    return e
class Walk(Shot):
    lines = (1, 1)
    def __init__(self):
        reset('#5AC8F5', '#CDEFFF', 0.8); box((60, 30, 0.4), (0, 6, -0.2), mat('#58B84A', 0.8, coat=0), 0); [lathe([(h * 0.75, 0), (h * 0.3, h * 0.62), (0.001, h)], (x, y, -0.2), mat('#6A7FA8', 0.8, coat=0), seg=9) or lathe([(h * 0.31, 0), (0.001, h * 0.4)], (x, y, h * 0.61 - 0.2), mat('#FFFFFF', 0.6), seg=9) for x, y, h in ((-4.5, 14, 7.5), (1.0, 17, 9.5), (6.0, 14, 6.5))]
        self.p = Person(None, 0.6, 0.4, 1.7, skin='#F0BE98', top='#2E7BEB', legs='#5A4A3A', hair='#6A3F20', hat='#8A5A2E'); self.d = Quad(None, 'dog', FUR, 0.95); self.bs = []; rn = random.Random(3)
        for i in range(9): b = burr(self.d.e, 0.075, 16, 0.045); b.location = (rn.uniform(-0.45, 0.5), -0.3, 0.72 + rn.uniform(-0.12, 0.2)); self.bs.append(b)
        self.tuft = []
        for i in range(12): e = empty((i * 1.1 - 6, -1.6 if i % 2 else 1.6, 0)); [Tube([(0, 0, 0), (s * 0.08, 0, 0.35), (s * 0.16, 0, 0.55)], 0.025, mat('#2F8A3A', 0.6), e) for s in (-1, 0, 1)]; self.tuft.append((e, i * 1.1 - 6))
        self.cam = camera(50); studio((0, 0, 1.6), 1.1)
    def pose(self, t):
        s = t - self.a; self.p.pose(0, 0.05 * abs(math.sin(t * 5)), (0.25 + 0.15 * math.sin(t * 5), 0.25 - 0.15 * math.sin(t * 5)), (-0.6, 0), 0.04 * math.sin(t * 5), 0, t, 0.8); [self.p.legs[i].set([(q * 0.09, 0, 0.45), (q * 0.1 - 0.06 * math.sin(t * 5) * q, 0, 0.25), (q * 0.1 - 0.14 * math.sin(t * 5) * q, 0, 0.07)]) for i, q in enumerate((-1, 1))]; self.d.e.location = (-0.85, -0.7, 0); self.d.pose(t, 1, 0, 1, (-0.2, 0.2))
        for e, x in self.tuft: e.location.x = (x + 1.3 * s + 6) % 13.2 - 6.6
        self.look(t, (self.a, (0.6, -9.0, 2.2), (0, 0, 1.6)), (self.b, (0, -7.0, 1.9), (-0.1, 0, 1.4)))

class Hook(Shot):
    lines = (2, 3)
    def __init__(self):
        reset('#F2A33A', '#8A3A1F', 0.6); box((20, 0.4, 14), (0, 1.6, 0), mat('#A06A3C', 0.9, coat=0), 0); rn = random.Random(1); C = [mat(c, 0.6, coat=0.2) for c in ('#8A5A34', '#A8703F', '#6E4526')]; self.f = [(rn.uniform(-3.4, 3.4), rn.uniform(-0.1, 1.2), Tube([(0, 0, 0)] * 4, rn.uniform(0.03, 0.055), C[i % 3])) for i in range(150)]; self.b_ = [burr(None, 0.55, 90, 0.26), burr(None, 0.3, 50, 0.15), burr(None, 0.34, 50, 0.16)]
        self.big = empty((30, 0, 0)); G = mat('#C9A24A', 0.35, coat=0.6); box((20, 0.3, 14), (30, 2.4, 0), mat('#E8803A', 0.7), 0); self.hk = Tube([(29.0, 0, 3.4), (29.3, 0, 1.2), (29.5, 0, -0.1), (29.75, 0, -0.75), (30.25, 0, -0.85), (30.5, 0, -0.45), (30.42, 0, 0.0)], 0.2, G); self.hr = [Tube([(0, 0, 0)] * 4, 0.1, C[i % 3]) for i in range(5)]; ball(1.6, (28.6, 0.4, 4.2), mat('#6E8A2A', 0.5, coat=0.3)); self.cam = camera(50); studio((0, 0, 0), 1); area((27, -6, 5), (30, 0, 0), 900, 3, '#FFF0D8'); area((34, -4, 1), (30, 0, 0), 400, 2, '#7FB4FF')
    def pose(self, t):
        c = self.F.cut[3]; k = w(2, 'चिपके'); h = w(2, 'छूट'); hk = w(3, 'हुक'); tug = max(0, math.sin((t - h) * 9)) * (t > h) * (t < c); near = ease(t, c, w(3, 'काँटे'))
        for i, (x, y, o) in enumerate(self.f): sw = 0.12 * math.sin(t * 2 + x); pull = 0.45 * tug * math.exp(-(x / 0.8) ** 2); o.set([(x, y, 2.6), (x + 0.1 + sw * 0.3, y - 0.3 - pull * 0.5, 1.0), (x + 0.15 + sw * 0.6, y - 0.35 - pull, -0.6), (x + 0.35 + sw, y - 0.1 - pull * 0.6, -2.2)])
        for i, (b, p) in enumerate(zip(self.b_, ((0, -0.55, 0.15), (-1.05, -0.3, 1.0), (1.0, -0.3, -0.75)))): q = ease(t, self.a + 0.2 + i * 0.15, k + i * 0.1); b.location = (p[0] + (1 - q) * (3 if i % 2 else -3), p[1] - 0.35 * tug * (i == 0) - 1.5 * (1 - q), p[2] + (1 - q) * 1.5); b.rotation_euler = (0.3 * i, 4 * (1 - q) + 0.08 * tug, i)
        u = 0.5 + 0.5 * math.sin((t - hk) * 5) if t > hk else 0
        for i, o in enumerate(self.hr): z = -0.35 - 0.05 * i; y = -0.45 + 0.22 * i; o.set([(26.5, y, z - 1.2), (29.2, y, z - 0.05 + 0.06 * u), (30.1, y, z + 0.0 + 0.1 * u), (33.5, y, z - 0.9 + 0.2 * u)])
        cut = w(3, 'नोक') - 0.05
        if t < cut: self.look(t, (self.a, (0.5, -7.0, 0.5), (0, 0, 0.1)), (k, (0.2, -5.6, 0.3), (0, 0, 0.1)), (c, (0, -4.8, 0.2), (0, 0, 0.1)), (cut, (0.1, -2.2, 0.1), (0.1, -0.5, 0.05)))
        else: self.look(t, (cut, (30.4, -9.0, 1.0), (30, 0, 0.7)), (hk, (30.1, -6.2, 0.4), (29.95, 0, 0.0)), (self.b, (30, -5.6, 0.3), (30, 0, -0.15)))

class Strip(Shot):
    lines = (4, 5)
    def __init__(self):
        reset('#3B2A9A', '#120A3A', 0.6); self.t_ = empty((0, 0, 0)); self.N = 11; H, L = mat('#FFC928', 0.3, coat=0.7), mat('#FF7AA8', 0.45, coat=0.4); self.up = [move(empty((0, 0, 0))) for _ in range(self.N)]; self.lo = empty((0, 0, 0)); box((4.6, 1.2, 0.25), (0, 0, -0.35), mat('#E8368F', 0.6), 0.05, self.lo); self.lp = []
        for i, e in enumerate(self.up):
            box((0.42, 1.2, 0.25), (0, 0, 0.35), mat('#2E7BEB', 0.5), 0.03, e)
            for y in (-0.45, 0.0, 0.42): Tube([(0, y, 0.25), (0, y, -0.12), (0.03, y, -0.3), (0.13, y, -0.36), (0.21, y, -0.28), (0.2, y, -0.16)], 0.036, H, e)
        rn = random.Random(4)
        for i in range(48): x, y = rn.uniform(-2.2, 2.2), rn.uniform(-0.55, 0.5); r = rn.uniform(0.14, 0.2); Tube([(x - 0.05, y, -0.25), (x - r, y, -0.08), (x - r * 0.6, y, 0.12), (x + r * 0.5, y, 0.14), (x + r, y, -0.06), (x + 0.05, y, -0.25)], 0.024, L, self.lo)
        self.sp = Dots(20, 0.05, mat('#FFE23A', 0.3, emit=1.5)); self.cam = camera(50); studio((0, 0, 0), 1)
    def pose(self, t):
        p, f, o = w(4, 'दबाओ'), w(4, 'खींचो'), w(4, 'छूटे'); c = self.F.cut[5]; dn = ease(t, p, p + 0.4); pe = ease(t, f, o + 0.2)
        if t >= c: dn = 1; q = (t - c) / (self.b - c); pe = clamp(1.25 * q)
        for i, e in enumerate(self.up):
            x = (i - 5) * 0.42; k = clamp(pe * 1.6 - (10 - i) / 10 * 0.75); lift = 1.7 * k * k; e.location = (x - 0.25 * k * k, 0, lerp(1.35, 0.33, dn) + lift + (0.03 * math.sin(t * 60 + i) * (0 < k < 0.6))); e.rotation_euler = (0, -0.75 * math.sin(PI * min(1, k) * 0.5) * (k > 0), 0)
        edge = (5 - (pe * 1.6) / 0.075 * 0.42 * 0.42)
        for i in range(20): r = self.sp.r[i]; u = (t * 2.5 + r[0]) % 1; x = lerp(2.2, -2.2, clamp(pe * 1.3)); self.sp.put(i, (x + 0.9 * (r[1] - 0.3) * u, -0.7, 0.05 + 1.1 * u * r[2]), (1 - u) if t >= c and 0.02 < pe < 1 else 0)
        self.look(t, (self.a, (0.8, -7.4, 1.4), (0, 0, 0.35)), (p, (0.3, -5.8, 0.7), (0, 0, 0.3)), (f, (0.2, -4.6, 0.4), (0.2, 0, 0.15)), (c, (0.4, -6.6, 0.8), (0, 0, 0.6)), (c, (0.6, -4.8, 0.5), (0.5, 0, 0.35)), (self.b, (-0.3, -6.4, 0.8), (0, 0, 0.6)), shake=0.7 * (t >= c) * (pe < 1))

class Space(Shot):
    lines = (6, 6)
    def __init__(self):
        reset('#0B1240', '#02030C', 0.4); [ball(random.Random(i).uniform(0.03, 0.07), (random.Random(i + 9).uniform(-7, 7), 12, random.Random(i + 77).uniform(-8, 11)), mat('#FFFFFF', 0.4, emit=4), seg=8) for i in range(80)]; ball(5.5, (0.5, 7, -6.2), mat('#2E8AF0', 0.4, coat=0.6)); [ball(1.4, (x, 2.6 + abs(x) * 0.35, z), mat('#4FBF4A', 0.6), None, (1.2, 0.4, 0.5)) for x, z in ((-1.9, -2.7), (1.6, -2.3))]
        self.p = Person(None, 0, 0, 1.8, skin='#D99A6B', top='#F4F7FA', legs='#F4F7FA'); e = self.p.e; box((0.42, 0.2, 0.5), (0, 0.24, 0.72), mat('#C9D2DE', 0.4), 0.05, e); ball(0.37, (0, 0, 0.0), mat('#DFF4FF', 0.03, coat=1, alpha=0.16), self.p.head); hoop((0, 0, -0.27), mat('#FF5A36', 0.3, coat=0.6), self.p.head, r=0.26, th=0.04); [box((0.13, 0.05, 0.1), (x, -0.2, z), mat(c, 0.35, coat=0.5), 0.015, e) for x, z, c in ((-0.08, 0.78, '#FF5A36'), (0.09, 0.78, '#2EA8FF'))]; box((0.36, 0.06, 0.07), (0, -0.2, 0.62), mat('#FFC928', 0.45), 0.02, e)
        self.d = Quad(None, 'dog', FUR, 0.8); ball(0.5, (0, -0.03, 0.02), mat('#DFF4FF', 0.03, coat=1, alpha=0.16), self.d.head); self.cam = camera(50); studio((0, 0, 1.5), 1)
    def pose(self, t):
        s = t - self.a; self.p.pose(0, 0.5 + 0.12 * math.sin(t * 1.5), (0.55 + 0.1 * math.sin(t * 2), 0.8 + 0.08 * math.sin(t * 5)), (0.2, 0), 0.18 * math.sin(t * 0.9), 0, t, 0.8); self.d.e.location = (lerp(-4, -0.75, ease(t, self.a, w(6, 'अंतरिक्ष'))), -0.7, 0.35 + 0.15 * math.sin(t * 1.7 + 1)); self.d.e.rotation_euler = (0, 0.3 * math.sin(t * 1.1), 0); self.d.pose(t, 0.6, 0, 0.8, (0.2, 0.1)); self.look(t, (self.a, (0.6, -8.6, 1.8), (0.2, 0, 1.7)), (self.b, (0, -6.8, 1.8), (0, 0, 1.75)))
F.play([Shoe, Walk, Hook, Strip, Space])
