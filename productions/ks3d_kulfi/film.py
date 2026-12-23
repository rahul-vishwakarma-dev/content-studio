"""Kabhi Socha? 3D: brain freeze: cold palate, swelling vessels, one nerve shared with the forehead."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

def kulfi(parent=None, k=1.0):
    e = empty((0, 0, 0), parent); g = empty((0, 0, 0), e); g.scale = (k,) * 3; lathe([(0.0, -0.75), (0.36, -0.75), (0.42, -0.65), (0.27, 0.55), (0.16, 0.72), (0.0, 0.76)], (0, 0, 0), mat('#FFE0A0', 0.45, coat=0.4), g); [ball(0.05, (0.36 * math.cos(a) * (1 - 0.25 * z), -0.36 * abs(math.sin(a)) * (1 - 0.25 * z), z * 0.7 - 0.1), mat('#7ED957' if i % 2 else '#F2803A', 0.5), g, seg=10) for i, (a, z) in enumerate((j * 1.7, ((j * 0.37) % 1.6) - 0.8) for j in range(14))]; cyl(0.06, 0.8, (0, 0, -1.1), mat('#E3B878', 0.6), g); return e
class Man(Shot):
    lines = (0, 1)
    def __init__(self):
        reset('#12B5B0', '#0A5A7A', 0.65); room('#19C2BC', '#FFC928', 0, 3); self.p = Person(None, 0, 0, 2.2, top='#E8368F', style='short'); self.k = kulfi(None, 0.62); self.r = [move(lathe([(0.95, -0.03), (1, -0.05), (1.05, 0), (1, 0.05)], (0, 0, 0), mat('#FF2A3A', 0.3, emit=3), None, 'Y')) for _ in range(3)]; self.b1 = [Bolt(0.03, '#FFE23A') for _ in range(4)]; self.cam = camera(50); studio((0, 0, 2.4), 1)
    def pose(self, t):
        q = w(0, 'माथे'); end = self.lines[0] > 1; a = ease(t, 0.1, 0.9) if not end else 0; f = ease(t, q - 0.1, q + 0.15) if not end else 0.0; self.p.pose(0.95 * f, 0.04 * f * math.sin(t * 40), (0.15 + 0.85 * f, lerp(0.35, 0.62, a) if not end else 0.7), (0, -0.4 * (1 - f)), 0, 0.12 * f * math.sin(t * 11), t, 1 if end else 0); h = self.p.e.location + 2.2 * self.p.hands[1].location
        self.k.location = vlerp(h + Vector((0, -0.2, 0.6)), (0.12, -0.95, 2.35), a * (1 - f) if not end else 0); self.k.rotation_euler = (0.5 * a * (1 - f), -0.3 * a * (1 - f), 0); hd = 2.2 * 1.36
        for i, o in enumerate(self.r): u = ((t - q) * 1.1 + i / 3) % 1; o.location = (0, -0.62, hd); o.scale = (0.12 + 0.6 * u,) * 3 if f > 0.5 else (0.001,) * 3
        for i, b in enumerate(self.b1): x = (-1, -0.45, 0.45, 1)[i]; b.set((x * 0.45, -0.3, hd + 0.35), (x * 0.85, -0.3, hd + 0.75 + 0.12 * (i in (1, 2))), t + i, 0.07, 5, f > 0.5)
        self.look(t, (self.a, (0.5, -5.8, 2.9), (0, 0, 2.3)), (q if not end else self.b, (0, -4.6, 2.8), (0, 0, 2.45)), (self.b + 0.01, (0.1, -4.2, 2.8), (0, 0, 2.5)), shake=0.5 * f)

class Inside(Shot):
    lines = (2, 5)
    def __init__(self):
        reset('#3C2A9A', '#140C3A', 0.6); self.B = Bust(None, False); self.k = kulfi(None, 0.55); self.v = [Tube([(0, 0, 0)] * 4, 0.03, mat('#FF2A3A', 0.3, coat=0.7, emit=0.5)) for _ in range(3)]; self.ice = Dots(16, 0.05, mat('#9FEFFF', 0.1, coat=1, emit=1.8), seg=10); N = mat('#FFE23A', 0.3, emit=1.4); self.n1 = [(-0.45, -0.24, -0.14), (-0.1, -0.24, -0.06), (0.25, -0.24, -0.05), (0.42, -0.26, 0.15), (0.3, -0.28, 0.4)]; self.n2 = [(-0.72, -0.24, 0.62), (-0.35, -0.26, 0.42), (0.1, -0.26, 0.12), (0.36, -0.26, 0.1), (0.3, -0.28, 0.4)]; Tube(self.n1, 0.03, N); self.t2 = Tube(self.n2, 0.03, N)
        self.sig = Dots(8, 0.075, mat('#FF5A1F', 0.3, emit=6)); self.sg2 = Dots(6, 0.075, mat('#FF2A3A', 0.3, emit=6)); self.fh = [move(lathe([(0.95, -0.04), (1, -0.06), (1.05, 0), (1, 0.06)], (-0.78, -0.3, 0.6), mat('#FF2A3A', 0.3, emit=4), None, 'Y')) for _ in range(3)]; self.cam = camera(50); studio((0, 0, 0), 0.9)
    def pose(self, t):
        c = self.F.cut; cold, sq, sw, ne, fo, tg = w(2, 'ठंड'), w(2, 'सिकुड़ीं'), w(2, 'फूल'), w(3, 'नस'), w(4, 'धोखा'), w(5, 'दबा'); kin = ease(t, c[2] - 0.1, c[2] + 0.4) * (1 - ease(t, c[3], c[3] + 0.5)); self.k.location = (lerp(-2.6, -0.98, kin), -0.3, lerp(-0.6, -0.3, kin)); self.k.rotation_euler = (0, 1.25, 0)
        r = 0.045 - 0.028 * ease(t, sq - 0.2, sq + 0.2) + 0.075 * ease(t, sw - 0.1, sw + 0.25) - 0.05 * ease(t, tg, tg + 0.8); r *= 1 + 0.12 * math.sin(t * 14) * (t > sw)
        for i, v in enumerate(self.v): z = -0.12 + 0.05 * i; v.set([(-0.72, -0.2 - 0.03 * i, -0.22 + 0.05 * i), (-0.5, -0.2 - 0.03 * i, z), (-0.2, -0.2 - 0.03 * i, z), (0.02, -0.2 - 0.03 * i, z - 0.1)], max(0.012, r))
        for i in range(16): q = self.ice.r[i]; self.ice.put(i, (-0.7 + 0.7 * q[0], -0.28, -0.24 + 0.1 * q[1]), (0.6 + 0.7 * q[2]) * ease(t, cold, cold + 0.4) * (1 - ease(t, tg, tg + 0.6)) * (0.8 + 0.2 * math.sin(t * 9 + i)))
        def along(P, u): u = clamp(u) * (len(P) - 1); k = min(len(P) - 2, int(u)); return vlerp(P[k], P[k + 1], u - k) + Vector((0, -0.05, 0))
        for i in range(8): u = (t * 0.9 + i / 8) % 1; self.sig.put(i, along(self.n1, u) if ne - 0.4 < t < c[5] else None, 1)
        for i in range(6): u = (t * 0.9 + i / 6) % 1; self.sg2.put(i, along(self.n2, 1 - u) if fo - 0.2 < t < tg + 0.3 else None, 1)
        self.t2.o.hide_render = t < c[4]
        for i, o in enumerate(self.fh): u = ((t - fo) * 1.1 + i / 3) % 1; o.scale = (0.08 + 0.42 * u,) * 3 if fo < t < tg + 0.3 else (0.001,) * 3
        s = 1 + 0.04 * math.sin(t * 10) * (t > w(3, 'दिमाग')) + 0.12 * ring(t, fo, 3, 4); self.B.brain.scale = (s, 1, s); k = ease(t, tg - 0.3, tg); self.B.tongue.set([(-0.02, -0.16, -0.52), (-0.25, -0.18, lerp(-0.40, -0.32, k)), (-0.45, -0.18, lerp(-0.40, -0.2, k)), (-0.62, -0.18, lerp(-0.42, -0.23, k))]); self.B.pupil.location.z = 0.18 + 0.04 * (t > c[4])
        self.look(t, (c[2], (-0.4, -6.2, 0.2), (-0.25, 0, 0.0)), (sq, (-0.4, -3.4, 0.0), (-0.42, 0, -0.12)), (c[3], (-0.35, -3.2, 0.0), (-0.38, 0, -0.1)), (c[3] + 0.8, (0, -4.6, 0.3), (-0.05, 0, 0.1)), (c[4], (-0.1, -4.6, 0.3), (-0.1, 0, 0.12)), (fo, (-0.3, -4.2, 0.4), (-0.25, 0, 0.25)), (c[5], (-0.3, -4.6, 0.3), (-0.2, 0, 0.12)), (tg, (-0.4, -3.4, 0.0), (-0.35, 0, -0.15)), (self.b, (-0.35, -3.8, 0.1), (-0.3, 0, -0.05)))

class End(Man): lines = (6, 6)
F.play([Man, Inside, End])
