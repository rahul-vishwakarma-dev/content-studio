"""Kabhi Socha? 3D: why a corn kernel bursts. Kernel cut in half, steam, pressure, foam."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

KERNEL = smooth_pts([(0.0, -0.95), (0.3, -0.78), (0.62, -0.2), (0.74, 0.35), (0.52, 0.8), (0.0, 0.93)], 6)
def flake(parent=None, seed=1, k=1.0):
    """One popped corn: a cloud of round lobes with bits of hull."""
    e = empty((0, 0, 0), parent); g = empty((0, 0, 0), e); g.scale = (k,) * 3; rn = random.Random(seed); W, C = mat('#FFF8E6', 0.6, coat=0.1), mat('#FFE9B0', 0.6)
    for i in range(11):
        a, z = i * 2.4, 1 - 2 * (i + 0.5) / 11; r = math.sqrt(1 - z * z); ball(rn.uniform(0.34, 0.5), (0.52 * r * math.cos(a), 0.52 * r * math.sin(a), 0.5 * z), W if i % 4 else C, g, seg=24)
    for i in range(3): ball(0.2, (rn.uniform(-0.4, 0.4), -0.55, rn.uniform(-0.6, 0.0)), mat('#F2A33A', 0.25, coat=0.8), g, (1, 0.35, 1.2), seg=20)
    return e
def kernel(parent=None, k=1.0):
    e = empty((0, 0, 0), parent); g = empty((0, 0, 0), e); g.scale = (k,) * 3; lathe(KERNEL, (0, 0, 0), mat('#FFB21E', 0.2, coat=0.9), g); lathe([(0.0, -0.99), (0.17, -0.92), (0.3, -0.72), (0.2, -0.7)], (0, 0, 0), mat('#FFF3DC', 0.5), g); return e

class Pan(Shot):
    lines = (0, 0)
    def __init__(self):
        reset('#FF8A3D', '#C22A4A', 0.6); S = mat('#2B3150', 0.35, 0.6)
        lathe([(0.0, -0.12), (3.0, -0.12), (3.5, 0.75), (3.62, 0.75), (3.62, 0.85), (3.42, 0.85), (2.95, 0.0), (0.0, 0.0)], (0, 0.6, 0), S, seg=72); self.k = kernel(); self.f = flake(seed=3)
        self.others = [kernel(None, 0.8) for _ in range(6)]; self.pos = [(-1.7, 0.9), (1.75, 0.6), (-1.1, 2.2), (1.1, 2.4), (0.1, 3.0), (2.3, 1.9)]; self.oil = Dots(16, 0.07, mat('#FFE08C', 0.1, coat=1)); self.cam = camera(50); studio((0, 0, 1), 0.8); area((0, 1, -1.5), (0, 0, 2), 100, 2, '#FF6A2A')
    def pose(self, t):
        p = w(0, 'फटता'); q = clamp(t / p); sh = 0.09 * q * q; d = max(0, t - p)
        self.k.location = (sh * math.sin(t * 83), 0, 0.95 + abs(sh * math.sin(t * 71))); self.k.rotation_euler = (0, 0.25 * math.sin(t * 9) * q, 0); show(self.k, (1 + 0.12 * q ** 3) if d == 0 else 0)
        self.f.location = (0, -0.3 * d, 1.2 + 2.6 * d - 3.4 * d * d if d < 0.76 else 1.2); show(self.f, 1.75 * spring(t, p, 3, 9)); self.f.rotation_euler = (0.5 * d, 2.2 * min(d, 0.76), 0)
        for i, (o, (x, y)) in enumerate(zip(self.others, self.pos)): o.location = (x + 0.04 * q * math.sin(t * 60 + i), y, 0.5 + 0.05 * q * abs(math.sin(t * 47 + i * 2))); o.rotation_euler = (1.3, 0.3, i * 1.3)
        for i in range(16): r = self.oil.r[i]; z = (t * (1.4 + r[2]) + r[3]) % 1; self.oil.put(i, (5 * r[0] - 2.5, 2.4 * r[1] - 0.2, 0.05 + 1.5 * z * (1 - z) * q), q)
        self.look(t, (0, (0.6, -6.4, 2.9), (0, 0, 1.05)), (p, (0.2, -4.9, 2.1), (0, 0, 1.0)), (p + 0.5, (0, -7.2, 2.6), (0, 0, 1.6)), shake=1.2 * (d > 0) * math.exp(-5 * d))

class Inside(Shot):
    lines = (1, 3)
    def __init__(self):
        reset('#2C56D8', '#0D1540', 0.55); HU, ST = mat('#FFB21E', 0.25, coat=0.8), mat('#FFF1C9', 0.55); g = self.g = empty(); 
        ring = [(r, z) for r, z in KERNEL]; self.h = [empty((0, 0, 0), g) for _ in (0, 1)]
        for e, (a0, a1) in zip(self.h, ((0, 90), (90, 180))): shell(ring, 0.085, (0, 0, 0), HU, mat('#E07A10', 0.35, coat=0.6), a0=a0, a1=a1, parent=e, seg=28)
        self.st = empty((0, 0, 0), g); cut_lathe([(r * 0.87, z * 0.88) for r, z in KERNEL], (0, 0.02, 0), ST, ST, parent=self.st)
        self.germ = slab([(-0.2, -0.75), (0.22, -0.72), (0.26, -0.2), (0.0, 0.1), (-0.26, -0.2)], 0.08, (0, 0.0, 0), mat('#F5C15A', 0.5), 0.03, self.st)
        self.w = Dots(12, 0.085, mat('#2EA8FF', 0.08, coat=1.0), g); self.s = Dots(46, 0.05, mat('#FFFFFF', 0.4, emit=1.2), g, seg=10); self.f = flake(seed=5); self.bits = Dots(10, 0.12, HU)
        self.heat = area((0, -1, -3), (0, 0, 0), 1, 2, '#FF5A1F'); self.cam = camera(50); studio((0, 0, 0), 0.7)
    def pose(self, t):
        F_ = self.F; c = F_.cut; steam, boom, foam = w(1, 'भाप'), w(3, 'टूटा'), w(3, 'झाग'); hot = ease(t, c[2], w(2, 'दबाव') + 0.5); d = max(0, t - boom); pr = hot * (d == 0)
        self.g.location = (0.035 * pr * math.sin(t * 77), 0, 0.03 * pr * math.sin(t * 63)); show(self.g, 1 + 0.06 * hot + 0.03 * ring(t, w(2, 'चार'), 5, 4)); self.heat.data.energy = 5 + 350 * hot
        for i in range(12):
            a = i * 2.4; r = 0.13 + 0.4 * math.sqrt(i / 12); k = spring(t, w(1, 'पानी') - 0.1 + i * 0.03, 2.5, 7) * (1 - ease(t, steam + i * 0.05, steam + 1.2 + i * 0.12)); self.w.put(i, (r * math.cos(a), -0.08, r * math.sin(a) * 1.05 + 0.1), k)
        for i in range(46):
            r = self.s.r[i]; on = ease(t, steam + r[0] * 1.4, steam + r[0] * 1.4 + 0.3); v = 1.1 + 2.6 * hot; tri = lambda x: 2 * abs(2 * (x % 1) - 1) - 1
            x, z = tri(t * v * (0.35 + 0.3 * r[1]) + r[2]), tri(t * v * (0.4 + 0.25 * r[3]) + r[4]); z2 = 0.08 + 0.72 * z; R = 0.6 * math.sqrt(max(0, 1 - ((z2 - 0.15) / 0.85) ** 2))
            if d: a = r[2] * 6.28; self.s.put(i, (3.5 * d * math.cos(a) * (0.5 + r[1]), -0.3 - 2 * d, 3.5 * d * math.sin(a) * (0.5 + r[1])), 1.4 * (1 - d * 1.6))
            else: self.s.put(i, (R * x, -0.12, z2), on * (1 + 0.4 * hot))
        for e, s in zip(self.h, (1, -1)): e.location = (s * 3.4 * d, -0.4 * d, 0.8 * d - 3 * d * d); e.rotation_euler = (0, s * 3 * d, 0); show(e, 1 - ease(d, 0.5, 0.8))
        gone = ease(t, boom, boom + 0.25); show(self.st, 1 + 0.5 * gone if gone < 1 else 0); show(self.f, 0 if not d else 0.8 + 0.75 * ease(t, boom, foam) + 0.45 * spring(t, foam, 2.4, 6)); self.f.rotation_euler = (0.3 * d, 0.7 * d, 0); self.f.location = (0, 0.1, 0)
        for i in range(10): r = self.bits.r[i]; a = i * 0.63; self.bits.put(i, (4 * d * math.cos(a), -0.5, 4 * d * math.sin(a) - 2 * d * d) if d else None, (1, 0.3, 1.1) if d < 1 else 0)
        self.look(t, (c[1], (0.9, -4.7, 1.0), (0, 0, 0)), (c[1] + 1.2, (0.2, -4.0, 0.25), (0, 0, 0)), (c[2], (0, -3.7, 0.1), (0, 0, 0)), (boom, (0, -3.5, 0.1), (0, 0, 0)), (boom + 0.35, (0, -5.8, 0.4), (0, 0, 0)), (c[4], (0.3, -5.2, 0.3), (0, 0, 0)), shake=1.5 * math.exp(-5 * d) * (d > 0) + 0.25 * pr)

class Big(Shot):
    lines = (4, 6)
    def __init__(self):
        reset('#FF4F7B', '#7A1E6A', 0.6); table(0, '#FFC928', 1); self.k = kernel(None, 0.36); self.f = flake(None, 8, 1.0); self.un = [kernel(None, 0.5) for _ in range(5)]; self.x = [empty((0, 0, 0)) for _ in range(5)]
        self.drop = [move(ball(0.09, (0, 0, -9), mat('#2EA8FF', 0.08, coat=1)))]; b = self.bowl = empty()
        lathe([(0.0, 0.0), (0.8, 0.0), (1.55, 1.25), (1.62, 1.25), (1.62, 1.35), (1.5, 1.35), (0.75, 0.12), (0.0, 0.12)], (0, 0, 0), mat('#E0202A', 0.25, coat=0.9), b); lathe([(1.1, 0.5), (1.13, 0.52), (1.36, 0.88), (1.33, 0.9)], (0, 0, 0), mat('#FFFFFF', 0.3), b)
        self.p = [flake(None, 20 + i, 0.36) for i in range(30)]; self.cam = camera(50); studio((0, 0, 1), 0.85)
    def pose(self, t):
        c = self.F.cut; q = w(4, 'पचास'); a = t < c[5]; b = c[5] <= t < c[6]; e = t >= c[6]
        self.k.location = (-1.05, -0.3, 0.36) if a else (0, 0, -9); g = 0.42 + 0.68 * spring(t, q, 2.2, 6); self.f.location = (0.42, 0.2, 1.0 * g) if a else (0, 0, -9); show(self.f, g); self.f.rotation_euler = (0, 0, 0.5 * (t - c[4]))
        for i, o in enumerate(self.un): o.location = (-1.15 + 0.58 * i, 0.25 * (i % 2), 0.5 + 0.12 * abs(math.sin(9 * (t - c[5]) + i)) * (t < c[5] + 0.8)) if b else (0, 0, -9); o.rotation_euler = (0, 0.2 * math.sin(i * 3), 0)
        low = w(5, 'पानी'); self.drop[0].location = (0, -0.75, 0.55) if b and t > low else (0, 0, -9); show(self.drop[0], 1.8 * spring(t, low, 2, 6) * (1 - 0.75 * ease(t, low + 0.4, low + 0.9)))
        self.bowl.location = (0, 0.3, 0) if e else (0, 0, -9); rn = random.Random(4)
        for i, o in enumerate(self.p):
            ang, r = i * 2.4, 1.1 * math.sqrt((i % 15) / 15); z = 1.15 + 0.42 * (i // 15) + 0.25 * (1.1 - r) + 0.1 * rn.random(); d = max(0, t - c[6] - i * 0.05); y0 = 5.5
            o.location = (r * math.cos(ang), 0.3 + r * math.sin(ang), max(z, y0 - 9 * d * d) + 0.25 * abs(math.sin(d * 8)) * math.exp(-3 * d) * (d > 0.68)) if e else (0, 0, -9); o.rotation_euler = (i + 2 * min(d, 0.7), i * 2.0, 0)
        if a: self.look(t, (c[4], (0, -6.2, 1.7), (0, 0, 0.9)), (c[5], (0.2, -5.5, 1.5), (0.1, 0, 0.95)))
        elif b: self.look(t, (c[5], (-0.6, -6.6, 2.4), (0, 0, 0.4)), (c[6], (0.2, -5.0, 1.6), (0, 0, 0.45)))
        else: self.look(t, (c[6], (0, -8.4, 3.2), (0, 0.3, 1.2)), (self.b, (0.3, -7.0, 2.7), (0, 0.3, 1.15)))

F.play([Pan, Inside, Big])
