"""Kabhi Socha? 3D: a hiccup from the inside: diaphragm, windpipe and the closing glottis."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

class Man(Shot):
    lines = (0, 0)
    def __init__(self): reset('#FFC928', '#F2721E', 0.7); room('#FFC23A', '#E8563A', 0, 3); self.p = Person(None, 0, 0, 2.1, top='#2E7BEB', style='uncle'); self.x = Dots(8, 0.09, mat('#FFFFFF', 0.4, emit=1)); self.cam = camera(50); studio((0, 0, 2), 1)
    def pose(self, t):
        h = max(ring(t, x, 1.6, 6) for x in (0.12, 1.25)); q = max(0, h); self.p.pose(0.9 * q, 0.16 * q, (0.1 + 0.3 * q,) * 2, (0.6 * math.sin(t * 2), 0.5), 0, 0, t, 0, 0.07 * q)
        for i in range(8): a = i * PI / 4 + 0.4; self.x.put(i, (0.75 * math.cos(a) * (1 + q), -0.3, 2.55 + 0.85 * math.sin(a) * (1 + q)) if q > 0.05 else None, q * 1.5)
        n = w(0, 'अंदर'); self.look(t, (0, (0.6, -6.6, 2.6), (0, 0, 1.95)), (n, (0.1, -5.4, 2.2), (0, 0, 1.95)), (n + 0.7, (0, -3.0, 1.9), (0, 0, 1.7)))

class Inside(Shot):
    lines = (1, 4)
    def __init__(self):
        reset('#12B5B0', '#0A3F63', 0.6); b = self.b_ = Bust(); T = mat('#7A1E3A', 0.5); Tube([(x, -0.06, z) for x, z in ((-0.62, 0.0), (-0.2, 0.02), (0.1, -0.1), (0.14, -0.5), (0.08, -0.95))], 0.07, T); Tube([(0.02, -0.06, -0.35), (0.12, -0.06, -0.7), (0.02, -0.06, -1.3), (-0.02, -0.06, -2.0)], 0.13, T); self.wr = [Tube([(-0.02 - 0.15, -0.16, -1.3 - i * 0.14), (-0.02, -0.24, -1.31 - i * 0.14), (0.13, -0.16, -1.3 - i * 0.14)], 0.03, mat('#FFE3DC', 0.4)) for i in range(5)]
        L = mat('#FF7F92', 0.4, coat=0.5); self.lung = [empty((s * 0.5, -0.1, -2.5)) for s in (-1, 1)]
        for e, s in zip(self.lung, (-1, 1)): slab([(s * -0.12, 0.62), (s * 0.18, 0.62), (s * 0.42, 0.1), (s * 0.45, -0.72), (s * -0.3, -0.62), (s * -0.34, 0.0)], 0.3, (0, 0, 0), L, 0.1, e); Tube([(s * -0.45, -0.2, 0.45), (s * -0.1, -0.2, 0.2), (s * 0.12, -0.2, -0.3)], 0.05, mat('#7A1E3A', 0.4), e)
        self.dia = Tube([(0, 0, 0)] * 5, 0.13, mat('#E0202A', 0.35, coat=0.7)); self.fl = [empty((0.02 + s * 0.17, -0.2, -1.12)) for s in (-1, 1)]
        for e, s in zip(self.fl, (-1, 1)): box((0.24, 0.22, 0.09), (-s * 0.1, 0, 0), mat(YEL, 0.3, coat=0.7, emit=0.4), 0.04, e)
        self.air = Dots(30, 0.05, mat('#BFF3FF', 0.3, emit=2.5), seg=10); self.ringo = [move(lathe([(0.95, -0.03), (1.0, -0.05), (1.05, 0), (1.0, 0.05)], (0, 0, 0), mat('#FFFFFF', 0.4, emit=2.5), None, 'Y')) for _ in range(3)]; self.cam = camera(50); studio((0, 0, -1), 0.9)
    def pose(self, t):
        c = self.F.cut; j, shut, hic = w(1, 'झटके'), w(3, 'बंद'), w(4, 'हिक'); s = out(t, j, j + 0.14) * (1 - ease(t, c[2] - 0.1, c[2])) + out(t, c[2], c[2] + 0.35) * (1 - 0.8 * ease(t, hic + 0.3, hic + 1)); s = max(s, 0.0); br = 0.06 * math.sin(t * 3) * (t < j)
        z = -3.42 - 0.38 * s + br; self.dia.set([(-1.0, -0.12, -3.7), (-0.75, -0.14, z + 0.08), (0.0, -0.16, z + 0.22 * (1 - s)), (0.7, -0.14, z + 0.08), (0.95, -0.12, -3.7)])
        for e in self.lung: e.scale = (1 + 0.06 * s, 1, 1 + 0.16 * s); e.location.z = -2.5 - 0.1 * s
        g = ease(t, shut - 0.03, shut + 0.03) * (1 - ease(t, c[4] - 0.12, c[4] - 0.05)) + ease(t, hic - 0.03, hic + 0.02) * (1 - ease(t, hic + 0.6, hic + 0.8))
        for e, q in zip(self.fl, (-1, 1)): e.rotation_euler = (0, q * lerp(1.15, 0.0, g), 0)
        for i in range(30):
            r = self.air.r[i]; q = (t * 1.5 + i / 30) % 1; on = c[2] - 0.05 < t < shut; path = [(-1.9, -0.25, 0.1), (-0.95, -0.25, -0.38), (-0.35, -0.25, -0.3), (0.05, -0.25, -0.5), (0.05, -0.25, -1.2), (0.0, -0.3, -2.1), ((r[1] - 0.5) * 1.3, -0.35, -2.8)]
            u = q * 6; k = min(5, int(u)); p = vlerp(path[k], path[k + 1], u - k); self.air.put(i, p + Vector((0.12 * (r[0] - 0.5), 0, 0.12 * (r[2] - 0.5))) if on else None, 1.2)
        for i, o in enumerate(self.ringo): q = (t - hic) * 1.5 - i * 0.22; o.location = (0.02, -0.35, -1.1) if q < 0.4 else (-0.95, -0.35, -0.38); o.scale = (0.15 + 1.6 * q,) * 3 if 0 < q < 1.1 else (0.001,) * 3
        self.look(t, (c[1], (0.4, -8.2, -1.2), (0, 0, -1.5)), (j, (0.1, -6.2, -2.4), (0, 0, -2.7)), (c[2], (0, -6.6, -1.8), (0, 0, -2.2)), (c[2] + 0.5, (-0.1, -7.0, -1.0), (-0.1, 0, -1.3)), (c[3], (0, -4.4, -0.9), (0, 0, -1.0)), (shut, (0, -2.7, -0.95), (0.02, 0, -1.1)), (c[4], (0, -3.2, -0.9), (0, 0, -1.05)), (hic + 0.3, (-0.1, -6.2, -0.8), (-0.05, 0, -1.0)), shake=1.4 * (math.exp(-6 * max(0, t - shut)) * (t > shut) + math.exp(-6 * max(0, t - hic)) * (t > hic)))

class Record(Shot):
    lines = (5, 6)
    def __init__(self):
        reset('#7A3FA0', '#24104A', 0.6); room('#6A35A8', '#E8563A', 0, 3); self.p = Person(None, 0, 0, 1.9, skin='#E2A980', top='#8A5A2B', style='beard', hair='#E8E8EE'); self.n = [move(text(str(y), 0.72, (0, -0.8, -9), mat(YEL, 0.3, emit=0.8))) for y in (1922, 1936, 1950, 1964, 1978, 1990)]
        w_ = self.womb = empty((12, 0, 0)); shell(dome(1.75, 0, 180), 0.2, (0, 0, 0), mat('#FF7F92', 0.35, coat=0.6), mat('#E8506A', 0.4), parent=w_); cut_lathe(dome(1.5), (0, 0.6, 0), mat('#FFB0A8', 0.4, emit=0.15), mat('#FF9A92', 0.4, emit=0.15), parent=w_); b = self.baby = empty((0, -0.1, 0), w_); S = mat('#E2A980', 0.45, coat=0.2)
        ball(0.52, (-0.2, 0, 0.5), S, b); ball(0.55, (0.25, 0, -0.35), S, b, (1, 0.9, 1.1)); Tube([(0.35, -0.3, -0.6), (-0.35, -0.42, -0.35), (-0.3, -0.42, -0.85), (-0.05, -0.42, -0.95)], 0.16, S, b); Tube([(0.1, -0.35, -0.05), (-0.25, -0.5, 0.0), (-0.5, -0.48, 0.2)], 0.11, S, b); ball(0.05, (-0.4, -0.47, 0.52), mat('#14100E', 0.3), b, (1.6, 0.5, 0.35)); ball(0.05, (-0.05, -0.5, 0.52), mat('#14100E', 0.3), b, (1.6, 0.5, 0.35)); ball(0.06, (-0.24, -0.52, 0.32), mat('#5A1420', 0.4), b, (1, 0.5, 0.7)); Tube([(0.2, -0.45, -0.3), (0.7, -0.4, -0.7), (1.0, -0.2, -0.2), (1.35, 0, 0.3)], 0.07, mat('#F2C9A8', 0.4), b)
        self.cam = camera(50); studio((0, 0, 1.8), 1); area((9, -6, 4), (12, 0, 0), 700, 3, '#FFE0D0')
    def pose(self, t):
        c = self.F.cut; h = max(0, math.sin((t - self.a) * 5.5)) ** 6; self.p.pose(0.7 * h, 0.14 * h, (0.15, 0.15), (0, 0), 0, 0, t, 0, 0.06 * h); k = clamp((t - c[5]) / (c[6] - c[5] - 0.4)) * 5.99
        for i, o in enumerate(self.n): o.location = (0, -0.8, 3.55) if int(k) == i and t < c[6] else (0, 0, -9)
        self.baby.location = (0, -0.1, 0.12 * h); self.baby.rotation_euler = (0, 0.06 * math.sin(t * 2), 0)
        if t < c[6]: self.look(t, (c[5], (0.4, -7.6, 2.6), (0, 0, 2.2)), (c[6], (0, -6.6, 2.4), (0, 0, 2.15)))
        else: self.look(t, (c[6], (12.5, -8.0, 0.5), (12, 0, 0)), (self.b, (12, -6.3, 0.2), (12, 0, 0)))

F.play([Man, Inside, Record])
