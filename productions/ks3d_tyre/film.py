"""Kabhi Socha? 3D: white latex, black powder locking the rubber, heat leaving the tread, seven of ten drums."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

W, B = '#FFF8E8', '#1B1C22'
class Milk(Shot):
    lines = (0, 0)
    def __init__(self):
        reset('#1FA36B', '#0B3F45', 0.65); room('#25B07A', '#8A5A2E', 0, 5, '#1FA36B'); T = mat('#8A5A34', 0.8, coat=0); cyl(0.62, 9, (-1.05, 1.2, 3), T); [Tube([(-1.05 - 0.6 * math.cos(a), 1.2 - 0.6 * math.sin(a), 2.95 - 0.45 * (a / PI)) for a in (PI * j / 10 for j in range(11))], 0.035, mat('#F6E3C0', 0.5)) for _ in 'a']
        lathe([(0.001, 0), (0.3, 0), (0.42, 0.5), (0.38, 0.5), (0.28, 0.06), (0.001, 0.05)], (-0.95, 0.15, 1.35), mat('#FFC928', 0.3, coat=0.7)); self.milk = move(cyl(0.31, 0.05, (-0.95, 0.15, 1.6), mat(W, 0.15, coat=1))); self.dr = Tube([(0, 0, 0)] * 3, 0.05, mat(W, 0.1, coat=1)); self.d = Dots(7, 0.07, mat(W, 0.1, coat=1))
        self.y, _ = tyre(None, B, 0.95); self.cam = camera(50); studio((0, 0, 1.6), 1)
    def pose(self, t):
        k = w(0, 'काला'); z = lerp(5.5, 1.0, clamp((t - k + 0.45) / 0.45) ** 2); b = 0.25 * abs(ring(t, k, 3, 5)) if t > k else 0; self.y.location = (0.6, -0.7, z + b); self.y.rotation_euler = (0, 0.4 * (t - k), -0.35); self.y.scale = (1, 1, 1 - 0.12 * ring(t, k, 4, 6))
        self.dr.set([(-0.98, 0.55, 2.5), (-0.95, 0.3, 2.35), (-0.95, 0.15, 2.15)]); self.milk.location.z = 1.55 + 0.2 * ease(t, 0, 3)
        for i in range(7): q = (t * 1.5 + i / 7) % 1; self.d.put(i, (-0.95, 0.15, 2.15 - 0.6 * q * q), 1)
        self.look(t, (0, (-0.6, -4.2, 2.6), (-0.8, 0.2, 1.95)), (k - 0.6, (-0.3, -5.2, 2.6), (-0.5, 0, 1.85)), (k, (0.1, -6.6, 2.4), (0, 0, 1.5)), (self.b, (0.3, -5.8, 2.1), (0.1, 0, 1.4)), shake=1.3 * math.exp(-5 * max(0, t - k)) * (t > k))

class Mix(Shot):
    lines = (1, 1)
    def __init__(self):
        reset('#F2A33A', '#8A2A4A', 0.6); table(0, '#C47A3A'); shell([(0.001, 0.05), (0.9, 0.05), (1.25, 0.35), (1.35, 1.5)], 0.1, (0, 0, 0), mat('#2E7BEB', 0.3, coat=0.8), mat('#9CC8FF', 0.4)); self.m = mat(W, 0.31, coat=0.9); lathe_ = cut_lathe([(0.001, 0.16), (0.85, 0.16), (1.13, 0.4), (1.2, 1.1), (0.001, 1.1)], (0, -0.01, 0), self.m, self.m)
        self.d = Dots(120, 0.06, mat(B, 0.7, coat=0.1)); s = self.s = empty((0.8, -0.1, 3.0)); lathe([(0.001, 0), (0.42, 0), (0.44, 0.02), (0.44, 1.0), (0.4, 1.0), (0.4, 0.04), (0.001, 0.04)], (0, 0, 0), mat('#FFC928', 0.35, coat=0.6), s); cyl(0.39, 0.7, (0, 0, 0.42), mat(B, 0.9, coat=0), s); self.sp = empty((0, 0, 0)); Tube([(0, 0, 0.5), (0.1, 0, 1.8), (0.3, 0, 3.4)], 0.07, mat('#D9A066', 0.6), self.sp); ball(0.26, (0, 0, 0.45), mat('#D9A066', 0.6), self.sp, (1, 0.4, 1.4)); self.cam = camera(50); studio((0, 0, 1.2), 1)
    def pose(self, t):
        p = w(1, 'मिलाते'); e = self.b - 0.5; k = ease(t, p + 0.5, e); tint(self.m, W, '#22232B', k); self.s.rotation_euler = (0, -1.9 * ease(t, self.a, p + 0.2), 0); self.sp.rotation_euler = (0.1 * math.sin(t * 7), 0.22 * math.cos(t * 7), 0); self.sp.location = (0.35 * math.cos(t * 7), 0.2, 0.02)
        for i in range(120):
            r = self.d.r[i]; q = t - p - 0.1 - i * 0.022
            if q < 0: self.d.put(i, None); continue
            z = 2.9 - 4.5 * q * q; x = 0.25 + 0.35 * (r[0] - 0.5) - 0.3 * q
            if z < 1.1: a = t * 3 * (0.5 + r[1]) + r[2] * 6; x, y, z = (0.15 + 0.85 * r[0]) * math.cos(a), -0.1, 0.65 + 0.38 * math.sin(a * 0.8 + r[3] * 6)
            else: y = -0.1 + 0.2 * r[1]
            self.d.put(i, (x, y, z), 0.7 + 0.7 * r[4])
        self.look(t, (self.a, (0.3, -7.6, 3.0), (0.2, 0, 1.75)), (self.b, (0, -5.0, 2.0), (0, 0, 1.05)))

class Lock(Shot):
    lines = (2, 2)
    def __init__(self):
        reset('#3B2A9A', '#120A3A', 0.6); C = [mat(c, 0.35, coat=0.6) for c in ('#FFE2A8', '#FFD08A', '#FFF1D0')]; self.c = [Tube([(x * 0.5 - 3, 0, 0) for x in range(13)], 0.075, C[i % 3]) for i in range(9)]; self.p = []; rn = random.Random(5)
        for i, (x, z) in enumerate(((-0.95, 1.35), (0.55, 1.75), (-0.1, 0.35), (1.15, 0.45), (-1.2, -0.45), (0.45, -0.85), (-0.45, -1.7), (1.2, -1.75))):
            e = empty((x, -0.05, z)); [ball(rn.uniform(0.17, 0.25), (rn.uniform(-0.2, 0.2), rn.uniform(-0.12, 0.12), rn.uniform(-0.2, 0.2)), mat(B, 0.3, coat=0.9), e, seg=24) for _ in range(6)]; self.p.append((e, x, z))
        self.cam = camera(50); studio((0, 0, 0), 1)
    def pose(self, t):
        g = w(2, 'जकड़'); m = w(2, 'मज़बूत'); k = ease(t, g - 0.2, g + 0.2)
        for i, c in enumerate(self.c): z = -2.2 + i * 0.55; c.set([(x * 0.5 - 3, 0.25 * math.sin(i * 2 + x), z + (0.42 * (1 - k) + 0.1) * math.sin(x * 1.1 + i * 1.7 + t * 4 * (1 - 0.9 * k))) for x in range(13)])
        for i, (e, x, z) in enumerate(self.p): a = ease(t, self.a + 0.3 + i * 0.1, g); e.location = (lerp(x * 3.2, x, a), lerp(-2.5, -0.05, a), lerp(z * 2.5, z, a)); e.rotation_euler = (0, 3 * (1 - a) + i, 0); s = 1 + 0.18 * ring(t, g, 4, 6) + 0.1 * ring(t, m, 4, 6); e.scale = (s,) * 3
        self.look(t, (self.a, (0.4, -7.6, 0.6), (0, 0, 0)), (g, (0, -6.0, 0.2), (0, 0, 0)), (self.b, (-0.2, -5.4, 0), (0, 0, 0)), shake=1.0 * math.exp(-5 * max(0, t - m)) * (t > m))

class Road(Shot):
    lines = (3, 4)
    def __init__(self):
        reset('#FF8A3A', '#7A1F3A', 0.6); box((40, 7, 0.4), (0, 1.0, -0.2), mat('#3A3F52', 0.85, coat=0), 0); self.ln = [move(box((1.0, 0.2, 0.02), (0, -1.0, 0.01), mat('#FFFFFF', 0.6), 0)) for _ in range(8)]
        self.y, _ = tyre(None, B, 1.35, 0.8, a0=0, a1=360); self.y2, self.m2 = tyre(None, '#F2E6CC', 1.351, 0.79); self.g = mat('#FF4A10', 0.4, emit=1.6); self.hot = move(box((1.3, 0.86, 0.1), (0, 0, 0.05), self.g, 0.04)); self.l = bulb_light((0, -1.2, 0.3), 1, '#FF6A1F', 0.3); self.ar = [arrow(mat('#FFD23A', 0.3, emit=1.6), None, 0.055) for _ in range(5)]; self.h = Dots(30, 0.075, mat('#FF7A2A', 0.3, emit=1.6)); self.cr = Dots(60, 0.07, mat('#F2E6CC', 0.6)); self.sm = Steam(12, 0.3); self.cam = camera(50); studio((0, 0, 1.4), 1)
    def pose(self, t):
        c = self.F.cut[4]; on = t < c; r = 1.35; wear = 0 if on else ease(t, c + 0.3, w(4, 'घिस') + 0.4); R = r * (1 - 0.22 * wear); s = 1 - 0.22 * wear; dt = t - self.a
        self.y.location = (0, 0, r + 0.03) if on else (0, 0, -60); self.y2.location = (0, 0, -60) if on else (0, 0, R); self.y2.scale = (s, 1, s); self.y.rotation_euler = self.y2.rotation_euler = (0, 5 * dt / s, 0)
        for i, o in enumerate(self.ln): o.location.x = (i * 2.4 - 6.8 * dt) % 19.2 - 9.6
        g = ease(t, w(3, 'गर्मी') - 0.6, w(3, 'गर्मी')); k = w(3, 'बाहर'); f = g if on else 1; self.l.data.energy = 1 + 130 * f; show(self.hot, f)
        for i, a in enumerate(self.ar): q = math.radians(200 + i * 35); d = (math.cos(q), math.sin(q)); q0 = math.radians(30 + 30 * i); d = (math.cos(q0), math.sin(q0)); a.set([(1.45 * d[0], -0.55, r + 1.45 * d[1]), (2.05 * d[0], -0.55, r + 2.05 * d[1])], ease(t, k + 0.08 * i, k + 0.35 + 0.08 * i) if on else 0)
        for i in range(30):
            u = (dt * 0.6 + i / 30) % 1; a = math.radians(-90 + (i % 2 * 2 - 1) * 170 * min(1, u * 1.5) ** 0.8); rr = 1.12 + 1.1 * max(0, u - 0.55); self.h.put(i, (rr * math.cos(a), -0.6, r + rr * math.sin(a)) if on and t > w(3, 'खींच') - 0.5 else None, 1.2 - u * 0.6)
        for i in range(60): u = (dt * 1.3 + i / 60) % 1; v = self.cr.r[i]; self.cr.put(i, (0.3 + 3.2 * u * (0.5 + v[0]), -0.5 + v[1], 0.05 + 2.2 * u * (1 - u) * (0.4 + v[2] * 1.4)) if not on else None, 0.6 + v[3])
        self.sm.pose(t, (0.6, -0.5, 0.2), 1.0, 0 if on else wear * 0.9, 0.8)
        self.look(t, (self.a, (1.2, -7.6, 1.8), (0, 0, 1.5)), (c - 0.05, (0.3, -6.8, 1.5), (0, 0, 1.45)), (c, (0.9, -6.6, 1.4), (0.2, 0, 1.3)), (self.b, (0.4, -5.4, 1.1), (0.2, 0, 1.1)), shake=0.25)

class Share(Shot):
    lines = (5, 5)
    def __init__(self):
        reset('#1FA3D8', '#0B2A6A', 0.6); room('#2FB4E0', '#F2A33A', 0, 4); self.o = []
        for i in range(10): e = empty(); cyl(0.3, 0.62, (0, 0, 0.31), mat(B if i < 7 else '#8A93A8', 0.35, coat=0.6), e); [hoop((0, 0, z), mat('#FFC928', 0.3), e, r=0.3, th=0.025) for z in (0.2, 0.44)]; self.o.append(e)
        self.y, _ = tyre(None, B, 0.95, 0.62); self.y.rotation_euler = (0, 0, -0.3); s = self.s = empty((0, 0, 0)); text('70%', 0.85, (0, 0, 0), mat('#FFFFFF', 0.3, emit=1), s, 0.08); self.cam = camera(50); studio((0, 0, 1.5), 1)
    def pose(self, t):
        k = w(5, 'सत्तर'); m = w(5, 'टायरों')
        for i, e in enumerate(self.o):
            x0, z0 = -1.35 + 0.675 * (i % 5), 0.62 * (i // 5) + 0.0; q = ease(t, k + i * 0.1, k + 0.7 + i * 0.1) if i < 7 else 0; x1, z1 = (-0.62 + 0.62 * (i % 3), 0.64 * (i // 3)) if i < 6 else (0, 1.28); e.location = (x0 if i < 7 else x0 * 1.0, lerp(0.6, -0.3, q), z0 + 1.2 * math.sin(PI * q) * 0.6); u = ease(t, m - 0.2 + i * 0.05, m + 0.35 + i * 0.05) if i < 7 else 0; e.location = Vector(e.location).lerp(Vector((0, 0.2, 2.1)), u); show(e, spring(t, self.a + i * 0.06, 2.4, 7) * (1 - 0.95 * u))
        self.y.location = (0, 0.3, 2.15); show(self.y, spring(t, m + 0.2, 2.0, 5)); self.y.rotation_euler = (0, 1.5 * (t - m), -0.3); self.s.location = (0, -0.4, 1.95 if t < m else 0.75); show(self.s, spring(t, k, 2.4, 7))
        self.look(t, (self.a, (0.4, -7.6, 2.4), (0, 0, 1.2)), (m, (0, -7.2, 2.3), (0, 0, 1.5)), (self.b, (-0.2, -6.8, 2.2), (0, 0, 1.85)))

class End(Shot):
    lines = (6, 6)
    def __init__(self):
        reset('#FFC928', '#E8563A', 0.7); room('#FFB52E', '#3A3F52', 0, 5); self.c = Car(None, '#E0202A'); self.y, _ = tyre(None, B, 0.95, 0.66); self.cam = camera(50); studio((0, 0, 1.4), 1.1)
    def pose(self, t):
        k = w(6, 'ताकत'); u = ease(t, self.a, k); self.c.e.rotation_euler = (0, 0, -0.55); self.c.e.location = (0.55, lerp(6, 2.0, u) if False else 1.9, 0.05 * abs(ring(t, k, 4, 6))); self.c.e.scale = (1.25,) * 3; self.c.drive(0); x = lerp(-4.5, -0.55, u); self.y.location = (x, -0.9, 0.97); self.y.rotation_euler = (0, x / 0.95, 0.25 * u); s = 1 + 0.1 * ring(t, k, 4, 6); self.y.scale = (s, 1, s)
        self.look(t, (self.a, (0.5, -8.6, 2.4), (0, 0, 1.25)), (self.b, (0, -6.4, 2.0), (-0.1, 0, 1.15)))
F.play([Milk, Mix, Lock, Road, Share, End])
