"""Kabhi Socha? 3D: a melting chocolate bar beside a radar, turning water molecules, the giant first oven."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

def choc(parent=None, k=1.0):
    e = empty((0, 0, 0), parent); B, F_ = mat('#5A2A12', 0.25, coat=0.8), mat('#E0202A', 0.3, coat=0.6); g = empty((0, 0, 0), e); g.scale = (k,) * 3
    box((1.0, 0.2, 1.3), (0, 0, 0), B, 0.05, g); [box((0.42, 0.14, 0.36), (x, -0.1, z), B, 0.05, g) for x in (-0.24, 0.24) for z in (-0.42, 0.0, 0.42)]; w_ = move(box((1.1, 0.32, 0.72), (0, 0, -0.42), F_, 0.05, g)); return e, g
class Radar(Shot):
    lines = (0, 2)
    def __init__(self):
        reset('#12B5B0', '#0A3F63', 0.6); room('#1799A8', '#5A3F8A', 0, 4, '#BFEFEA'); self.p = Person(None, -0.9, 0, 2.0, skin='#E2A980', top='#F4F7FA', legs='#3A3F55', hair='#5A3420'); e = self.p.e; box((0.17, 0.03, 0.16), (0.09, -0.205, 0.74), mat('#DDE6F2', 0.5), 0.02, e); self.c, _ = choc(None, 0.24); D = mat('#5A2A12', 0.15, coat=1.0); self.dr = [Tube([(0, 0, 0)] * 3, 0.03, D) for _ in range(4)]; self.db = [move(ball(0.05, (0, 0, -9), D)) for _ in range(4)]
        r = self.r = empty((1.35, 0.4, 2.7)); shell([(1.25 * math.sin(a), -1.0 * math.cos(a)) for a in (i * 0.09 for i in range(13))], 0.06, (0, 0, 0), mat('#FFC928', 0.3, coat=0.7), mat('#FFC928', 0.3), parent=r, a0=0, a1=360, axis='X'); cyl(0.05, 1.0, (-0.6, 0, 0), steel(), r, 'X'); ball(0.12, (-0.1, 0, 0), mat(CORAL, 0.3, emit=1), r); cyl(0.16, 1.9, (1.6, 0.5, 1.0), steel()); box((1.4, 1.2, 0.7), (1.6, 0.6, 0.35), mat('#2B3150', 0.4), 0.08)
        self.wv = [move(lathe([(0.96, -0.025), (1.0, -0.035), (1.04, 0), (1.0, 0.035)], (0, 0, 0), mat('#FFE23A', 0.3, emit=3), None, 'X')) for _ in range(6)]; self.cam = camera(50); studio((0, 0, 2), 1)
    def pose(self, t):
        c = self.F.cut; m = w(2, 'पिघल'); a = max(ease(t, 0.3, 1.8) * (t < c[1]), ease(t, m - 0.5, m + 0.6)); sh = ease(t, m, m + 0.3); self.p.pose(0.8 * sh, 0.1 * sh * abs(math.sin(t * 9)), (0.1 + 0.6 * sh, 0.1 + 0.5 * sh), (0.5, -0.6 * (t > c[2]) + 0.1), 0, 0, t); b = self.p.e.location; X, Y, Z = b.x + 0.18, -0.46, b.z + 1.66
        self.c.location = (X, -0.4, Z); self.c.scale = (1 + 0.15 * a, 1, 1 - 0.3 * a); self.c.rotation_euler = (0, 0.12 * a, 0)
        for i, (d, o) in enumerate(zip(self.dr, self.db)): L = a * (0.25 + 0.16 * ((i * 7) % 4)); x = X - 0.13 + 0.09 * i; d.set([(x, Y - 0.02, Z - 0.05), (x + 0.01, Y - 0.05, Z - 0.05 - L * 0.5), (x, Y - 0.03, Z - 0.05 - L)]); o.location = (x, Y - 0.03, Z - 0.07 - L); d.o.hide_render = a < 0.05; show(o, a * 1.1)
        for i, o in enumerate(self.wv): q = (t * 0.7 + i / 6) % 1; o.location = (lerp(0.8, -1.4, q), -0.2, lerp(2.7, 2.0, q)); o.scale = ((0.2 + 0.5 * q),) * 3 if t >= c[1] - 0.05 else (0.001,) * 3
        self.r.rotation_euler = (0, -0.25, 0.25 * math.sin(t * 2))
        self.look(t, (0, (0.1, -3.4, 2.1), (-0.7, 0, 1.6)), (c[1], (-0.4, -2.7, 1.9), (-0.72, 0, 1.55)), (c[1], (0.4, -9.0, 3.0), (0.2, 0, 2.0)), (c[2], (0.2, -7.8, 2.7), (0.1, 0, 2.1)), (c[2], (-0.2, -4.4, 2.3), (-0.75, 0, 1.75)), (self.b, (-0.5, -3.0, 2.0), (-0.75, 0, 1.6)))

class Water(Shot):
    lines = (3, 4)
    def __init__(self):
        reset('#3C2A9A', '#140C3A', 0.55); R, W = mat('#FF3A4A', 0.2, coat=0.9), mat('#F4F7FA', 0.2, coat=0.9); self.m = []; rn = random.Random(6)
        for i in range(17):
            e = empty(); ball(0.36, (0, 0, 0), R, e, seg=28); [ball(0.22, (0.36 * math.cos(a), 0, 0.36 * math.sin(a)), W, e, seg=24) for a in (0.9, 2.24)]; self.m.append((e, (-1.75 + (i % 4) * 1.15 + 0.5 * ((i // 4) % 2), 0.9 * rn.random() + (0.9 if i % 3 else 0), -1.9 + (i // 4) * 1.0), rn.uniform(0, 6)))
        self.wv = [Tube([(x * 0.35 - 3.2, -0.6, 0) for x in range(20)], 0.045, mat('#FFE23A', 0.3, emit=4)) for _ in range(3)]; self.hot = area((0, -3, 0), (0, 0, 0), 1, 3, '#FF6A1F'); self.st = Steam(16, 0.2); self.cam = camera(50); studio((0, 0, 0), 0.8)
    def pose(self, t):
        c = self.F.cut; g = w(3, 'घुमाती'); k = ease(t, w(3, 'तरंगें'), g + 0.2); h = ease(t, c[4], w(4, 'गर्म')); th = 1.6 * (t - self.a) * k * 5
        for i, (e, p, ph) in enumerate(self.m): j = 0.18 * h; e.location = (p[0] + j * math.sin(t * 23 + i * 2), p[1], p[2] + j * math.cos(t * 27 + i)); e.rotation_euler = (0, ph * (1 - k) + th * (1 + 0.08 * math.sin(i)) + 0.3 * math.sin(t * 2 + i), 0)
        for n, o in enumerate(self.wv): on = t > w(3, 'वजह') + 0.2; o.o.hide_render = not on; o.set([(x * 0.35 - 3.2, -0.75, -1.5 + 1.5 * n + 0.32 * math.sin(x * 0.9 - t * 11)) for x in range(20)])
        self.hot.data.energy = 1 + 420 * h; self.st.pose(t, (0, -0.8, 0.8), 2.2, h, 3); self.look(t, (c[3], (0.5, -8.4, 0.3), (0, 0, 0)), (c[4], (0, -6.8, 0.1), (0, 0, 0)), (self.b, (-0.2, -6.0, 0), (0, 0, 0)), shake=0.5 * h)

class Giant(Shot):
    lines = (5, 6)
    def __init__(self):
        reset('#FFC928', '#F2721E', 0.7); room('#FFB52E', '#E8563A', 0, 3); S, K = steel('#D5DCE4', 0.25), mat('#20263F', 0.3, coat=0.6); g = self.g = empty((0.75, 0.8, 0)); box((1.7, 1.5, 3.55), (0, 0, 1.78), S, 0.08, g); box((1.3, 0.1, 1.0), (0, -0.76, 2.6), K, 0.05, g); box((1.05, 0.1, 0.75), (0, -0.8, 2.6), mat('#FFB84D', 0.2, emit=1.2), 0.05, g); [cyl(0.1, 0.1, (-0.45 + 0.3 * i, -0.78, 1.75), mat(CORAL, 0.3), g, 'Y') for i in range(4)]; [box((1.2, 0.06, 0.06), (0, -0.77, 0.5 + 0.16 * i), K, 0.02, g) for i in range(5)]
        self.p = Person(None, -0.95, 0.3, 2.3, skin='#E2A980', top='#2E7BEB', hair='#5A3420'); s = self.s = empty((0, 0, 0)); box((2.5, 0.12, 0.62), (0, 0, 0), mat('#E0202A', 0.3, coat=0.7), 0.1, s); text('340 KG', 0.46, (0, -0.08, 0), mat('#FFFFFF', 0.3, emit=0.6), s)
        n = self.n = empty((20, 0, 0)); table(0, '#C47A3A'); t_ = empty((20, 0, 0)); box((9, 3.4, 0.25), (0, 0, -0.12), mat('#C47A3A', 0.45, coat=0.4), 0.06, t_); box((20, 0.2, 14), (0, 3, 3), mat('#12B5B0', 0.6), 0, t_); box((2.7, 1.4, 1.6), (0, 0, 0.85), mat('#F4F7FA', 0.25, coat=0.8), 0.1, n); box((1.75, 0.08, 1.2), (-0.35, -0.7, 0.85), K, 0.06, n); box((1.45, 0.08, 0.92), (-0.35, -0.73, 0.85), mat('#FFB84D', 0.15, coat=1, emit=1.3), 0.06, n); [cyl(0.09, 0.08, (0.92, -0.72, 0.5 + 0.28 * i), mat(CORAL if i == 0 else '#2B3150', 0.3), n, 'Y') for i in range(4)]
        self.c, _ = choc(None, 0.62); self.cam = camera(50); studio((0, 0, 2), 1); area((16, -6, 6), (20, 0, 1), 900, 3, '#FFF0D8')
    def pose(self, t):
        c = self.F.cut; k = w(5, 'तीन'); h = w(5, 'ऊँचा'); self.p.pose(0.5 * ease(t, k, k + 0.3), 0, (0.1, 0.2 + 0.7 * ease(t, h - 0.3, h)), (0.9, 0.4), 0, 0, t, 0.6); show(self.s, spring(t, k, 2.2, 6)); self.s.location = (0.05, -0.6, 4.15); self.g.location.z = 0.05 * abs(ring(t, k, 5, 6)); self.c.location = (20, -0.35, 2.6 + 0.12 * math.sin(t * 4)); self.c.rotation_euler = (0, 0.15, 1.2 * (t - c[6]) - 0.6); show(self.c, spring(t, c[6] + 0.15, 2.2, 6))
        self.look(t, (c[5], (0.4, -9.8, 2.6), (0, 0, 2.0)), (c[6], (-0.1, -8.8, 2.4), (0, 0, 2.15)), (c[6], (20.6, -8.6, 2.4), (20, 0, 1.5)), (self.b, (20, -7.4, 2.1), (20, 0, 1.6)))

F.play([Radar, Water, Giant])
