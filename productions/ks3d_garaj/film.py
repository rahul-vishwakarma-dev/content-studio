"""Kabhi Socha? 3D: the flash and the late sound: the hot channel, the shock wave, the race over one kilometre."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

def cloud(x, y, z, k=1.0, c='#5A6488'):
    e = empty((x, y, z)); e.scale = (k,) * 3; [ball(r, p, mat(c, 0.8, coat=0), e, (1.25, 0.9, 0.85), 28) for r, p in ((0.8, (0, 0, 0)), (0.6, (-0.95, -0.1, -0.12)), (0.65, (0.95, 0, -0.1)), (0.5, (0.4, -0.35, 0.35)), (0.45, (-0.5, -0.3, 0.3)))]; return e
def house(x, y, k=1.0, c='#E8803A', parent=None):
    e = empty((x, y, 0), parent); e.scale = (k,) * 3; box((1.4, 1.2, 1.1), (0, 0, 0.55), mat(c, 0.6), 0.04, e); prism([(-0.95, 0), (0.95, 0), (0, 0.75)], 1.4, (0, 0, 1.1), mat('#8A2A3A', 0.6), 0.04, e); box((0.32, 0.05, 0.6), (0.3, -0.61, 0.3), mat('#5A3420', 0.6), 0.02, e); box((0.34, 0.05, 0.34), (-0.32, -0.61, 0.66), mat('#FFD98A', 0.4, emit=1.4), 0.02, e); return e
class Storm(Shot):
    lines = (0, 1)
    def __init__(self):
        reset('#2A3570', '#0A0F2E', 0.3); box((60, 60, 0.4), (0, 22, -0.2), mat('#1F5A4A', 0.85, coat=0), 0); self.cl = [cloud(-2.6, 7, 7.4, 1.6), cloud(1.0, 8, 8.0, 1.9, '#4A5478'), cloud(3.6, 6.5, 7.2, 1.5)]; house(-2.7, 5, 1.0); house(2.9, 7, 1.1, '#2E9AD0'); self.p = Person(None, 0.75, 0, 1.6, skin='#D99A6B', top='#FFC928'); self.b1 = [Bolt(0.09, '#EAF4FF'), Bolt(0.045), Bolt(0.045)]; self.l = [bulb_light((-0.8, 4, 4), 1, '#BFD8FF', 1.0), bulb_light((-1.5, -3, 4), 1, '#BFD8FF', 1.0)]; self.r = [move(hoop((0, 0, 0), mat('#FFC928', 0.3, emit=1.5), None, 'Y', 1, 0.025)) for _ in range(3)]; self.cam = camera(50); studio((0, 0, 1.6), 0.45)
    def pose(self, t):
        first = self.lines[0] == 0; a = w(0, 'चमकी') if first else self.a + 0.5; h = w(0, 'गरज') if first else a + 1.6; e = w(1, 'पल') if first else 1e9; f = lambda q: (t >= q) * math.exp(-5 * max(0, t - q)); on = 0 <= t - a < 0.4 or 0 <= t - e < 0.45; fl = f(a) + f(e); wv = h if t < e else e
        if t < 0.18 and first: on, fl = True, 1
        self.b1[0].set((-1.2, 6, 7), (-1.0, 6, 0.1), t, 0.45, 12, on); self.b1[1].set((-1.1, 6, 4.6), (0.6, 6, 2.6), t + 0.1, 0.25, 7, on); self.b1[2].set((-1.1, 6, 3.6), (-2.5, 6, 2.2), t + 0.2, 0.25, 7, on)
        for l, p in zip(self.l, (2600, 700)): l.data.energy = p * fl + 0.01
        for i, o in enumerate(self.r): q = clamp((t - wv - 0.12 * i) / 0.8); o.location = (-1.0, 5.5, 1.4); show(o, 5.5 * q if 0 < q < 1 else 0)
        s = max(f(h) if t > h else 0, 0.7 * f(e)); s = min(1, s * 1.6); smile = 0 if first else 1; self.p.pose(s * (1 if first else 0.0), 0.12 * abs(ring(t, h, 3, 5)) * (t > h) * first, (0.1 + 0.62 * s, 0.1 + 0.62 * s), (-0.7 if not s else 0, 0.4), 0, 0, t, smile)
        self.look(t, (self.a, (0.4, -7.8, 2.6), (0, 0, 2.3)), (self.b, (0.1, -6.6, 2.4), (0, 0, 2.2)), shake=1.6 * s * first)

class Channel(Shot):
    lines = (2, 3)
    def __init__(self):
        reset('#1F2E8A', '#0A0F33', 0.4); self.g = mat('#BFE0FF', 0.3, emit=12); rn = random.Random(3); self.pts = [(0.28 * rn.uniform(-1, 1), 0, -5 + i * 0.7) for i in range(16)]; self.core = Tube(self.pts, 0.16, self.g, smooth=False); self.halo = [move(cyl(r, 11, (0, 0, 0), mat(c, 0.6, coat=0, alpha=a), seg=32)) for r, c, a in ((0.42, '#FFB84D', 0.35), (0.7, '#FF6A2A', 0.18))]; self.sun = empty((0, 0, 0)); ball(0.75, (0, 0, 0), mat('#FFC21A', 0.4, emit=1.5), self.sun); [box((0.12, 0.12, 0.42), (1.12 * math.sin(a), 0, 1.12 * math.cos(a)), mat('#FFC21A', 0.4, emit=1.5), 0.04, self.sun, (0, a, 0)) for a in (PI * i / 5 for i in range(10))]
        self.d = Dots(130, 0.1, mat('#8FD8FF', 0.2, coat=0.9)); self.r = [move(hoop((0, 0, 0), mat('#FFFFFF', 0.3, emit=1.4), None, 'Z', 1, 0.03)) for _ in range(12)]; self.l = bulb_light((0, -1.6, 0), 60, '#BFD8FF', 0.4); self.cam = camera(50); studio((0, 0, 0), 0.7)
    def pose(self, t):
        c = self.F.cut[3]; s = w(2, 'सूरज'); h = w(2, 'गर्म'); k = w(3, 'झटके'); d = w(3, 'धमाका'); rn = random.Random(int(t * 30) // 3); self.core.set([(x + 0.06 * rn.uniform(-1, 1), 0, z) for x, _, z in self.pts], 0.13 + 0.05 * math.sin(t * 40) + 0.06 * ease(t, h - 0.3, h)); self.l.data.energy = 60 + 60 * math.sin(t * 40) ** 2
        g = ease(t, self.a + 0.6, h); [setattr(o, 'scale', ((g + 0.02) * (1 + 0.1 * math.sin(t * 23 + i)),) * 2 + (1,)) for i, o in enumerate(self.halo)]; show(self.sun, 0.72 * spring(t, s - 0.1, 2.2, 6) * (t < c)); self.sun.location = (1.15, -0.8, 0.35); self.sun.rotation_euler = (0, t * 0.6, 0)
        bl = out(t, k, k + 0.7) * 2.3 + out(t, d, d + 0.6) * 1.2
        for i in range(130): r = self.d.r[i]; a = r[0] * 6.28; q = 0.75 + 1.7 * r[1] + bl * (1.2 - 0.4 * r[1]); j = 0.05 * (1 + 2 * g) * math.sin(t * (9 + 14 * g) + i); self.d.put(i, (q * math.cos(a) + j, q * math.sin(a) * 0.8 + 0.3, -3.2 + 6.4 * r[2] + j), 0.6 + 0.6 * r[3])
        for i, o in enumerate(self.r): st = (k, d)[i // 6]; q = clamp((t - st) / 0.75); o.location = (0, 0, -2.6 + 1.04 * (i % 6)); show(o, 0.3 + 3.4 * q if 0 < q < 1 else 0)
        self.look(t, (self.a, (0.4, -9.2, 0.6), (0, 0, 0)), (s, (0.3, -7.0, 0.4), (0.3, 0, 0.05)), (c, (0.3, -6.4, 0.4), (0.3, 0, 0.1)), (k, (0, -7.0, 1.4), (0, 0, 0)), (self.b, (0.2, -8.6, 2.2), (0, 0, 0)), shake=1.6 * (math.exp(-5 * max(0, t - k)) * (t > k) + math.exp(-5 * max(0, t - d)) * (t > d)))

class Race(Shot):
    lines = (4, 4)
    def __init__(self):
        reset('#2A3570', '#0A0F2E', 0.45); box((20, 60, 0.4), (0, 20, -0.2), mat('#1F6A4A', 0.85, coat=0), 0); box((1.7, 60, 0.05), (0, 20, 0.02), mat('#F2D9A0', 0.8, coat=0), 0); self.cl = [cloud(-0.6, 11.5, 5.3, 1.1), cloud(0.9, 12, 5.6, 1.0, '#4A5478')]; self.b1 = Bolt(0.07, '#EAF4FF'); self.p = Person(None, 0, 0, 0.85, skin='#D99A6B', top='#FFC928', yaw=PI); self.r = [move(hoop((0, 0, 0), mat('#FFC928', 0.3, emit=1.5), None, 'Y', 1, 0.05)) for _ in range(3)]; self.li = Tube([(0, 0, 0)] * 2, 0.07, mat('#EAF6FF', 0.3, emit=6)); self.n = []
        for i in range(3): e = empty((-1.55 if i % 2 == 0 else 1.55, 8.0 - 3.0 * i, 0)); cyl(0.05, 0.9, (0, 0, 0.45), steel(), e); cyl(0.42, 0.1, (0, 0, 1.2), mat('#FF5A36', 0.35, coat=0.6), e, 'Y'); text(str(i + 1), 0.55, (0, -0.08, 1.2), mat('#FFFFFF', 0.3, emit=0.8), e, 0.03); self.n.append(e)
        self.l = bulb_light((0, 9, 3), 1, '#BFD8FF', 1.0); self.cam = camera(50); studio((0, 2, 1.5), 0.8)
    def pose(self, t):
        a = w(4, 'फ़ौरन') - 0.25; s = w(4, 'आवाज़'); e = self.b - 0.35; on = 0 <= t - a < 0.45; self.b1.set((0, 11, 4.9), (0.1, 11, 0.1), t, 0.35, 11, on); self.l.data.energy = 1500 * (t > a) * math.exp(-4 * max(0, t - a)) + 0.01; q = clamp((t - a) / 0.2); self.li.o.hide_render = not 0 < t - a < 0.5; self.li.set([(0, 10.8, 1.3), (0, lerp(10.6, 0.5, q), 0.95)])
        u = clamp((t - s) / (e - s))
        for i, o in enumerate(self.r): o.location = (0, lerp(10.6, 0.3, u) + 0.35 * i, 0.95); show(o, (0.85 - 0.14 * i) * (t > s) * (1 + 0.06 * math.sin(t * 30)))
        for i, o in enumerate(self.n): show(o, spring(t, s + (e - s) * (i + 0.75) / 3, 2.6, 6))
        d = ease(t, e - 0.05, e + 0.1); self.p.pose(d, 0.1 * d, (0.1 + 0.6 * d, 0.1 + 0.6 * d), (0, 0), 0, 0, t); self.look(t, (self.a, (0.8, -6.4, 4.4), (0, 4, 1.4)), (self.b, (0.3, -5.6, 3.6), (0, 3.4, 1.2)))

class Count(Shot):
    lines = (5, 5)
    def __init__(self):
        reset('#7A3FA0', '#24104A', 0.6); room('#6A3FB8', '#D8502E', 0, 3.2); self.p = Person(None, 0, 0.2, 1.7, skin='#D99A6B', top='#FFC928'); W = mat('#FFFFFF', 0.3, emit=0.8); self.n = [move(text(str(i), 1.0, (0, -0.6, 3.25), W, None, 0.08)) for i in range(1, 7)]; self.q = [move(text(s, z, p, m, None, 0.07)) for s, z, p, m in (('6 ÷ 3', 0.85, (0, -0.6, 3.6), W), ('= 2 KM', 0.75, (0, -0.6, 2.85), mat('#FFD23A', 0.3, emit=1.0)))]; self.b1 = Bolt(0.05, '#EAF4FF'); box((1.7, 0.08, 1.7), (-1.55, 3.06, 3.0), mat('#101A4A', 0.3), 0.02); self.l = bulb_light((-1.5, 2, 3), 1, '#BFD8FF', 0.5); self.cam = camera(50); studio((0, 0, 2.2), 1)
    def pose(self, t):
        g, d, k = w(5, 'गिनो'), w(5, 'भाग'), w(5, 'मिल'); z = self.a + 0.15; on = 0 <= t - z < 0.4; self.b1.set((-1.4, 2.95, 3.8), (-1.6, 2.95, 2.2), t, 0.15, 8, on); self.l.data.energy = 200 * (t > z) * math.exp(-4 * max(0, t - z)) + 0.01; e = w(5, 'तीन') - 0.15; s = z + 0.35; i0 = int(clamp((t - s) / (e - s)) * 5.999) if s < t < e else -1
        for i, o in enumerate(self.n): show(o, spring(t, s + (e - s) * i / 6, 3, 7) if i == i0 else 0)
        show(self.q[0], spring(t, e, 2.4, 6) if t > e else 0); show(self.q[1], 1.1 * spring(t, k - 0.35, 2.4, 6) if t > k - 0.35 else 0); b = max(0, math.sin((t - s) * 6 * PI / (e - s) * 1.0)) if s < t < e else 0; j = ease(t, k - 0.3, k); self.p.pose(0, 0.08 * abs(math.sin(t * 8)) * j, (0.12 + 0.6 * j, 0.55 + 0.15 * b), (0.1, 0.5), 0, 0, t, 0.3 + 0.7 * j); self.look(t, (self.a, (0.4, -7.4, 2.6), (0, 0, 2.2)), (self.b, (0, -7.4, 2.8), (0, 0, 2.75)))

class Last(Storm): lines = (6, 6)
F.play([Storm, Channel, Race, Count, Last])
