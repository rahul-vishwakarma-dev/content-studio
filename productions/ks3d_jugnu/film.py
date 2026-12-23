"""Kabhi Socha? 3D: a firefly cut open: luciferin, oxygen tubes, cold light, and a false signal."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

class Bug:
    """Side view, head to the left, about 3 long. Lantern = the last three rings."""
    def __init__(self, parent=None, half=False):
        e = self.e = empty((0, 0, 0), parent); K, R, B = mat('#2A2230', 0.3, coat=0.8), mat('#FF7A3A', 0.3, coat=0.7), mat('#5A3A2A', 0.3, coat=0.8); ball(0.32, (-1.25, 0, 0.0), K, e); [ball(0.16, (-1.35, s * 0.22, 0.08), mat('#19151F', 0.08, coat=1), e) for s in (-1, 1)]; [ball(0.045, (-1.42, s * 0.36, 0.14), mat('#FFFFFF', 0.2, emit=1), e) for s in (-1, 1)]; ball(0.45, (-0.82, 0, 0.12), R, e, (0.9, 1, 0.8)); [Tube([(-1.45, s * 0.12, 0.2), (-1.75, s * 0.25, 0.55), (-2.1, s * 0.35, 0.6)], 0.035, K, e) for s in (-1, 1)]
        ball(0.5, (-0.1, 0, 0.05), B, e, (1.4, 0.95, 0.85)); self.glow = mat('#C8FF4A', 0.3, emit=5.0); self.lan = []
        if not half:
            for i in range(3): o = move(ball(0.42 - 0.06 * i, (0.55 + 0.32 * i, 0, -0.05 - 0.05 * i), self.glow, e, (0.62, 1, 1))); self.lan.append(o)
            self.dark = [move(ball(0.425 - 0.06 * i, (0.55 + 0.32 * i, 0, -0.05 - 0.05 * i), mat('#8A8F4A', 0.4), e, (0.62, 1, 1))) for i in range(3)]
        self.w = [empty((-0.5, s * 0.15, 0.4), e) for s in (-1, 1)]; [slab([(0, 0), (0.6, 0.3), (1.6, 0.32), (1.9, 0.05), (1.4, -0.15), (0.5, -0.1)], 0.03, (0, 0, 0), mat('#7A3F20', 0.3, coat=0.8), 0.01, q) for q in self.w]; [Tube([(-0.6 + 0.35 * i, s * 0.3, -0.2), (-0.7 + 0.4 * i, s * 0.6, -0.45), (-0.65 + 0.4 * i, s * 0.6, -0.8)], 0.04, K, e) for i in range(3) for s in (-1, 1)]
    def pose(self, t, on=1.0, fly=1.0):
        for q, s in zip(self.w, (-1, 1)): q.rotation_euler = (s * (0.3 + fly * 0.45 * math.sin(t * 80)), -0.45 * fly - 0.05, s * 0.25)
        for a, b in zip(self.lan, self.dark): a.scale = (0.62, 1, 1) if on > 0.5 else (0.01,) * 3; b.scale = (0.62, 1, 1) if on <= 0.5 else (0.01,) * 3
def grass():
    box((40, 20, 0.3), (0, 5, -0.15), mat('#0E3A2E', 0.9, coat=0), 0); rn = random.Random(3); G = [mat(c, 0.6) for c in ('#1E7A4A', '#155A3E', '#2A9A54')]
    for i in range(70): x, y, h = rn.uniform(-5, 5), rn.uniform(-0.5, 5), rn.uniform(0.6, 1.9); Tube([(x, y, 0), (x + 0.1, y, h * 0.6), (x + rn.uniform(-0.4, 0.4), y - 0.1, h)], 0.045, G[i % 3])
class Night(Shot):
    lines = (0, 0)
    def __init__(self):
        reset('#23307A', '#060A20', 0.35); grass(); self.b_ = Bug(); self.l = bulb_light((0, 0, 0), 60, '#C8FF4A', 0.3); self.o = Dots(16, 0.07, mat('#C8FF4A', 0.3, emit=14), seg=10); ball(1.2, (2.8, 14, 8.2), mat('#FFF8E0', 0.4, emit=2)); self.cam = camera(50); studio((0, 0, 2), 0.35)
    def pose(self, t):
        q = w(0, 'चमकता') - 0.6; on = t > q or t % 0.9 < 0.4; e = self.b_.e; e.location = (0.15 * math.sin(t * 2), 0, 2.7 + 0.12 * math.sin(t * 5)); e.rotation_euler = (0, 0.1, 0.35); self.b_.pose(t, on); self.l.location = e.location + Vector((0.8, -0.8, -0.3)); self.l.data.energy = 90 if on else 0.01
        for i in range(16): r = self.o.r[i]; self.o.put(i, (6 * r[0] - 3 + 0.3 * math.sin(t + i), 2 + 4 * r[1], 0.8 + 4.5 * r[2]), 1 if math.sin(t * 2.2 + 6 * r[3]) > 0 else 0)
        self.look(t, (0, (0.8, -7.4, 2.9), (0, 0, 2.5)), (self.b, (0.2, -4.6, 2.7), (0.1, 0, 2.6)))

class Inside(Shot):
    lines = (1, 3)
    def __init__(self):
        reset('#12806A', '#06263A', 0.5); self.b_ = Bug(None, True); s = self.s = empty((0.55, 0, 0)); D = mat('#5A3A2A', 0.3, coat=0.8); ring_ = smooth_pts([(0.0, -1.1), (0.55, -0.95), (0.95, -0.35), (0.98, 0.3), (0.7, 0.95), (0.0, 1.2)], 5); shell(ring_, 0.1, (1.0, 0, -0.1), D, mat('#FFB84D', 0.4), parent=s, scale=(1.25, 1, 1)); self.core = [move(cut_lathe([(r * 0.88, z * 0.89) for r, z in ring_], (1.0, 0.01, -0.1), m, m, parent=s, scale=(1.25, 1, 1))) for m in (mat('#5A6A2A', 0.5), mat('#B8F03A', 0.4, emit=1.8))]
        self.lu = Dots(26, 0.085, mat('#E8FF7A', 0.2, coat=0.8, emit=0.9), s, seg=14); self.o2 = Dots(20, 0.07, mat('#4FC3FF', 0.2, coat=0.8, emit=1.6), s, seg=12); T = mat('#CFE9F5', 0.3, coat=0.6); self.tubes = [[(-0.1 + 0.55 * i, -0.12, -1.75), (0.1 + 0.55 * i, -0.12, -0.95), (0.3 + 0.45 * i, -0.12, -0.35), (0.35 + 0.45 * i, -0.12, 0.25)] for i in range(4)]; [Tube(p, 0.05, T, s) for p in self.tubes]; self.fl = Dots(18, 0.06, mat('#F6FFB0', 0.2, emit=12), s, seg=10); self.l = bulb_light((1.5, -1.2, 0), 1, '#C8FF4A', 0.4)
        k = self.bulb = empty((0, 0, 0)); ball(0.6, (0, 0, 0.3), mat('#FFB020', 0.1, coat=1, emit=2.5), k); cyl(0.28, 0.5, (0, 0, -0.4), steel(), k); self.st = Steam(8, 0.16, None, '#FFB08A'); self.ice = [move(box((0.07, 0.07, 0.9), (0, 0, 0), mat('#BFF3FF', 0.2, emit=1.5), 0.02)) for _ in range(3)]; self.cam = camera(50); studio((0.8, 0, 0), 0.8)
    def pose(self, t):
        c = self.F.cut; ox, li = w(2, 'ऑक्सीजन') - 0.3, w(2, 'रोशनी'); on = t > li - 0.05; self.b_.pose(t, 1, 0.1); [show(o, 1 if (i == 1) == on else 0.0) for i, o in enumerate(self.core)]; [setattr(o, 'scale', (1.25, 1, 1) if (i == 1) == on else (0.001,) * 3) for i, o in enumerate(self.core)]; pu = 0.8 + 0.2 * math.sin(t * 5); self.l.data.energy = 60 * on * pu + 0.01
        for i in range(26): r = self.lu.r[i]; a, q = i * 2.4, 0.78 * math.sqrt((i + 0.5) / 26); k = spring(t, w(1, 'रसायन') - 0.3 + 0.02 * i, 2.4, 7); self.lu.put(i, (1.0 + 1.1 * q * math.cos(a) + 0.03 * math.sin(t * 4 + i), -0.12, -0.08 + q * math.sin(a)), k * (1.15 if not on else 1.0))
        for i in range(20): u = ((t - ox) * 0.8 + i / 20) % 1; P = self.tubes[i % 4]; v = u * 3; j = min(2, int(v)); self.o2.put(i, vlerp(P[j], P[j + 1], v - j) + Vector((0, -0.1, 0)) if ox < t < c[3] and t - ox > 0.0 else None, 1.1)
        for i in range(18): r = self.fl.r[i]; u = (t * 1.3 + r[0]) % 1; a = r[1] * 6.28; self.fl.put(i, (1.0 + (0.3 + 1.6 * u) * math.cos(a), -0.35 - 0.6 * u, -0.1 + (0.3 + 1.4 * u) * math.sin(a)) if on else None, 1 - u)
        cm = t >= c[3]; self.bulb.location = (0.1, -1.2, 2.55) if cm else (0, 0, -40); show(self.bulb, spring(t, c[3], 2.2, 7)); self.st.pose(t, (0.1, -1.2, 3.2), 1.0, cm * (t < w(3, 'पर') + 0.4), 0.7); cd = spring(t, w(3, 'ठंडी') - 0.1, 2.2, 7)
        for i, o in enumerate(self.ice): o.location = (2.75, -1.0, 1.0); o.rotation_euler = (0, i * PI / 3 + t * 0.4, 0); show(o, cd if cm else 0)
        self.look(t, (c[1], (0.4, -8.4, 0.6), (0.2, 0, 0)), (w(1, 'रसायन'), (1.4, -5.2, 0.3), (1.35, 0, -0.1)), (c[2], (1.5, -4.6, 0.2), (1.45, 0, -0.15)), (li, (1.5, -5.0, 0.1), (1.45, 0, -0.35)), (c[3], (1.5, -5.4, 0.3), (1.45, 0, -0.1)), (c[3] + 0.5, (1.1, -7.4, 1.0), (1.0, 0, 0.9)), (self.b, (1.2, -7.0, 0.9), (1.05, 0, 0.8)))

class Signal(Shot):
    lines = (4, 6)
    def __init__(self):
        reset('#3A1F7A', '#0A0620', 0.4); grass(); self.m, self.f = Bug(), Bug(); self.f.e.scale = (1.25,) * 3; self.ho = [move(o) for o in (Tube([(-0.0, 0, 0), (0, 0, 0.001)], 0.01, mat(CORAL)).o,)]; R = mat('#FF3A6A', 0.25, coat=0.9, emit=0.6); h = self.h = empty(); [ball(0.24, (s * 0.17, 0, 0.12), R, h) for s in (-1, 1)]; o = box((0.42, 0.3, 0.42), (0, 0, 0), R, 0.09, h); o.rotation_euler = (0, PI / 4, 0); self.wv = [move(lathe([(0.96, -0.02), (1, -0.035), (1.04, 0), (1, 0.035)], (0, 0, 0), mat('#C8FF4A', 0.3, emit=3), None, 'Y')) for _ in range(3)]; T = mat('#FFFFFF', 0.3); self.jaw = [empty() for _ in (0, 1)]; [Tube([(0, 0, 0), (-0.3, 0, s * 0.22), (-0.62, 0, s * 0.05)], 0.06, T, q) for q, s in zip(self.jaw, (1, -1))]
        self.l = [bulb_light((0, 0, 0), 50, '#C8FF4A', 0.3) for _ in (0, 1)]; self.cam = camera(50); studio((0, 0, 2), 0.45)
    def pose(self, t):
        c = self.F.cut; cp, eat = w(5, 'नकल'), w(5, 'खा'); far = (0, 0, -40); m, f = self.m.e, self.f.e; bl = t % 0.8 < 0.42; two = t >= c[5]; k = ease(t, cp + 0.3, eat - 0.1); gone = ease(t, eat, eat + 0.12)
        f.location = (1.15, 0.2, 1.75) if two else far; f.rotation_euler = (0, 0.1, 0); m.location = (lerp(-2.6, -0.85, k), 0, lerp(3.4, 2.05, k) + 0.08 * math.sin(t * 6)) if two else (0.0, 0, 2.4 + 0.1 * math.sin(t * 5)); m.rotation_euler = (0, 0.05, PI if two else 0.3); show(self.m.e, (0.72 if two else 1.0) * (1 - gone)); self.m.pose(t, bl, 1); self.f.pose(t, (t + 0.1) % 0.8 < 0.42 or t < cp - 0.2 and False, 0.1)
        for l, e, o in zip(self.l, (m, f), (bl, two and (t + 0.1) % 0.8 < 0.42)): l.location = e.location + Vector((0.6, -1.0, -0.2)); l.data.energy = 60 if o else 0.01
        src = f.location + Vector((1.1, -0.3, 0)) if two else m.location + Vector((0.8, -0.3, -0.1))
        for i, o in enumerate(self.wv): u = (t * 0.8 + i / 3) % 1; o.location = src; o.scale = (0.3 + 1.7 * u,) * 3
        self.h.location = (-1.2, -0.3, 3.55 + 0.08 * math.sin(t * 5)) if not two else (0.2, -0.3, 3.4) if t < eat else far; show(self.h, spring(t, w(4, 'साथी') if not two else c[5] + 0.3, 2.2, 6)); g = max(0, math.sin((t - eat) * 9)) if two and t > eat - 0.3 else 0.4
        for q, s in zip(self.jaw, (1, -1)): q.location = f.location + Vector((-1.75, -0.2, 0.0)); q.rotation_euler = (0, s * 0.75 * g, 0); show(q, 1.0 if two and t > eat - 0.8 else 0)
        self.look(t, (c[4], (0.3, -6.6, 2.7), (0, 0, 2.45)), (c[5], (-0.1, -7.2, 2.8), (-0.1, 0, 2.6)), (c[5], (0.4, -9.2, 2.9), (0.1, 0, 2.4)), (eat, (-0.1, -6.6, 2.5), (-0.1, 0, 2.2)), (c[6], (0.1, -6.2, 2.4), (0.2, 0, 2.0)), (self.b, (0.3, -7.6, 2.7), (0.4, 0, 2.2)), shake=0.8 * math.exp(-5 * max(0, t - eat)) * (t > eat))

F.play([Night, Inside, Signal])
