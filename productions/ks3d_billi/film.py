"""Kabhi Socha? 3D: light inside a cat eye: the mirror layer, a second pass, the leftover glow."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

class CatFace:
    """Big cat head at the origin, facing the camera; .glow sets the eye light."""
    def __init__(self, parent=None, color='#3A3F66'):
        e = self.e = empty((0, 0, 0), parent); M, L, K = mat(color, 0.55, coat=0.2), mat('#C9CCE6', 0.5), mat('#07080F', 0.15, coat=0.8); ball(1.0, (0, 0, 0), M, e, (1.12, 0.9, 0.95)); self.g = mat('#8CFF7A', 0.12, coat=1.0, emit=0.002); self.ears = []
        for s in (-1, 1):
            o = lathe([(0.42, 0), (0.001, 0.85)], (s * 0.62, 0.0, 0.62), M, e, seg=28); o.rotation_euler = (0, s * 0.32, 0); o = lathe([(0.27, 0), (0.001, 0.6)], (s * 0.62, -0.2, 0.68), mat('#F28A9A', 0.45), e, seg=28); o.rotation_euler = (0, s * 0.32, 0)
            ball(0.33, (s * 0.42, -0.72, 0.14), self.g, e, (1, 0.55, 1)); [Tube([(s * 0.32, -0.92, -0.32 + 0.07 * j), (s * 1.35, -0.95, -0.5 + 0.24 * j)], 0.013, mat('#FFFFFF', 0.4), e) for j in range(3)]; ball(0.25, (s * 0.17, -0.82, -0.36), L, e, (1, 0.75, 0.8))
        self.pu = [move(ball(0.2, (s * 0.42, -0.87, 0.14), K, e, (0.4, 0.35, 1.25))) for s in (-1, 1)]; ball(0.09, (0, -0.98, -0.22), mat('#F28A9A', 0.3, coat=0.7), e, (1.3, 0.7, 0.9))
    def glow(self, k): next(n for n in self.g.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = 0.02 + 2.2 * k
class Dark(Shot):
    lines = (0, 1)
    def __init__(self):
        reset('#141C4A', '#04060F', 0.14); box((20, 0.2, 14), (0, 3, 3), mat('#1C2560', 0.8, coat=0), 0); box((20, 12, 0.2), (0, 0, -1.6), mat('#141A40', 0.6), 0); self.c = CatFace(); self.st = [ball(0.05, (random.Random(i).uniform(-3, 3), 2.8, random.Random(i + 50).uniform(1.6, 4)), mat('#FFF3C0', 0.4, emit=3), seg=10) for i in range(22)]; self.l = [bulb_light((s * 0.42, -1.5, 0.1), 1, '#8CFF7A', 0.2) for s in (-1, 1)]; self.cam = camera(50); area((-3, -3, 4), (0, 0, 0.3), 160, 2, '#7F9CFF'); area((3.5, 1, 2), (0, 0, 0.3), 260, 1.5, '#6F8CFF')
    def pose(self, t):
        k = ease(t, 0.35, 0.7); j = w(0, 'जलाई'); f = k * (1 + 0.8 * abs(ring(t, j, 3, 4)) * (t > j)); self.c.glow(f)
        for l in self.l: l.data.energy = 14 * f + 0.01
        self.c.e.rotation_euler = (0, 0.06 * math.sin(t * 1.6), 0.12 * math.sin(t * 1.1)); q = 0.12 if 1.75 < t < 1.85 else 1
        for o in self.c.pu: o.scale = (0.4 - 0.12 * ease(t, j - 0.2, j), 0.35, 1.25)
        z = w(1, 'अंदर'); self.look(t, (0, (0.6, -6.0, 0.8), (0, 0, 0.2)), (j, (0, -4.6, 0.4), (0, 0, 0.2)), (self.F.cut[1] + 0.3, (0, -4.6, 0.3), (0, 0, 0.2)), (self.b, (0.42, -1.8, 0.16), (0.42, 0, 0.17)))

class Eye(Shot):
    lines = (2, 4)
    def __init__(self):
        reset('#3B2A9A', '#120A3A', 0.55); W, P, T = mat('#F4F7FA', 0.35, coat=0.5), mat('#FF7A8A', 0.4, coat=0.4), mat('#28F0D0', 0.12, 0.35, 0.9, emit=0.5); self.T = T
        arc = lambda r, a0, a1, y, th, m, d: slab([(r * math.cos(a), r * math.sin(a)) for a in (math.radians(a0 + (a1 - a0) * i / 24) for i in range(25))] + [((r - th) * math.cos(a), (r - th) * math.sin(a)) for a in (math.radians(a1 - (a1 - a0) * i / 24) for i in range(25))], d, (0, y, 0), m, 0.015, None, 1, False)
        cyl(1.86, 0.1, (0, 0.62, 0), mat('#2A1F6A', 0.6), axis='Y', seg=80); arc(2.0, -148, 148, 0, 0.13, W, 1.2); arc(1.86, -95, 95, 0, 0.13, T, 1.16); arc(1.72, -100, 100, 0, 0.12, P, 1.12)
        slab([(-1.62, 1.12), (-2.0, 0.85), (-2.38, 0.35), (-2.45, 0), (-2.38, -0.35), (-2.0, -0.85), (-1.62, -1.12), (-1.85, -0.75), (-2.2, -0.3), (-2.27, 0), (-2.2, 0.3), (-1.85, 0.75)], 1.0, (0, 0, 0), mat('#BFEFFF', 0.05, coat=1), 0.02, None, 3); self.ir = [box((0.12, 1.0, 0.62), (-1.5, 0, s * 0.8), mat('#4FBF4A', 0.35, coat=0.6), 0.04) for s in (-1, 1)]; ball(0.5, (-1.12, 0, 0), mat('#E6F7FF', 0.05, coat=1.0), None, (0.45, 0.8, 1.2)); Tube([(1.95, 0, -0.5), (2.6, 0, -0.8), (3.6, 0, -0.9)], 0.24, mat('#FFC27A', 0.4, coat=0.4))
        self.r1 = [arrow(mat('#FFE23A', 0.3, emit=1.6), None, 0.05) for _ in range(3)]; self.r2 = [arrow(mat('#7CFF6A', 0.3, emit=1.6), None, 0.05) for _ in range(3)]; self.fl = [move(ball(0.13, (1.6 * math.cos(a), -0.62, 1.6 * math.sin(a)), mat('#FFFFFF', 0.3, emit=1.5), seg=18)) for a in (0.45, 0.0, -0.45)]; self.n = [move(text(s, 0.95, (-0.1, -0.9, z), mat('#FFFFFF', 0.3, emit=1), None, 0.06)) for s, z in (('x1', 0.05), ('x2', 0.05))]
        p = self.p = Person(None, -4.7, 0.4, 0.95, skin='#D99A6B', top='#E8368F'); self.cam = camera(50); studio((0, 0, 0), 0.95); area((-6, -5, 3), (-4.7, 0, 0), 300, 3)
    def pose(self, t):
        c = self.F.cut; g, m, b = w(2, 'गुज़र'), w(2, 'शीशे'), w(2, 'वापस'); d = w(3, 'दो'); o = w(4, 'बाहर'); A = ((0.55, 0.45), (0.0, 0.0), (-0.55, -0.45)); st = 0
        for i, (z0, a) in enumerate(A):
            hit = (1.72 * math.cos(a * 1.0), -0.7, 1.72 * math.sin(a)); s = ease(t, c[2] + 0.15 + 0.08 * i, m); re = ease(t, m + 0.1, b + 0.35); self.r1[i].set([(-4.2, -0.7, z0 * 0.75), (-1.2, -0.7, z0 * 0.6), hit], s); out_ = ease(t, o - 0.4, o + 0.4)
            self.r2[i].set([(hit[0], -0.8, hit[2] - 0.14), (-0.9, -0.8, z0 * 0.42 - 0.2), (lerp(-1.1, -4.0, out_), -0.8, lerp(z0 * 0.38 - 0.2, z0 * 0.7 - 0.25, out_))], re); show(self.fl[i], (0.7 + 0.5 * math.sin(t * 12 + i)) * (abs(t - m) < 0.35 or c[3] < t < c[4]))
        on = c[3] <= t < c[4]; show(self.n[0], spring(t, c[3] + 0.3, 2.4, 7) if on and t < d else 0); show(self.n[1], spring(t, d, 2.6, 6) * 1.2 if on and t >= d else 0); tm = next(n for n in self.T.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); tm.inputs['Emission Color'].default_value = rgb('#28F0D0'); tm.inputs['Emission Strength'].default_value = 0.4 + 1.4 * max(0, 1 - abs(t - m) * 1.5) * (0.6 + 0.4 * math.sin(t * 20))
        ch = w(4, 'चमक'); f = ease(t, ch - 0.1, ch + 0.2); self.p.pose(f, 0, (0.1 + 0.6 * f, 0.1 + 0.6 * f), (0.9, 0.3), 0, 0, t); self.p.e.location = (-4.55, 0.4, -1.15)
        self.look(t, (c[2], (-0.6, -9.2, 0.6), (-0.6, 0, 0)), (m, (0.4, -7.0, 0.3), (0.3, 0, 0)), (b, (0.6, -6.2, 0.2), (0.35, 0, 0)), (c[3], (0.2, -6.4, 0.2), (0, 0, 0)), (c[4], (0, -7.0, 0.2), (-0.1, 0, 0)), (o, (-1.0, -9.6, 0.4), (-1.4, 0, 0)), (self.b, (-2.2, -9.4, 0.4), (-2.6, 0, 0)))

class Others(Shot):
    lines = (5, 5)
    def __init__(self):
        reset('#1F2E8A', '#0A0F33', 0.35); room('#24349A', '#1C5A4A', 0, 3.2, '#4A5FC8'); self.c = Quad(None, 'cow', '#F4F1EA', 1.3); self.d = Quad(None, 'dog', '#C98A4A', 0.95); self.p = Person(None, 20, 0, 2.0, skin='#D99A6B', top='#FFC928', style='uncle'); box((20, 0.2, 14), (24, 3.2, 6), mat('#24349A', 0.6), 0); self.l = bulb_light((0, -3, 2.2), 1, '#BFFFC0', 0.4); self.cam = camera(50); studio((0, 0, 1.4), 0.7); studio((20, 0, 1.8), 0.7)
    def pose(self, t):
        i = w(5, 'पर'); n = w(5, 'नहीं'); g = ease(t, self.a + 0.35, self.a + 0.6); self.c.e.location = (0.75, 0.9, 0); self.c.pose(t, 0, 0, 0.6, (0, 0), 2.0 * g); self.d.e.location = (0.1, -0.9, 0); self.d.pose(t, 0, 0, 1.0, (0, 0.2), 2.0 * g); self.l.data.energy = 25 * g + 0.01; self.p.pose(0.15, 0, (0.1, 0.1), (0.5 * math.sin(t * 4), 0), 0, 0.12 * math.sin((t - n) * 14) * math.exp(-1.5 * max(0, t - n)) * (t > n), t)
        self.look(t, (self.a, (0.4, -7.4, 2.0), (0, 0, 1.3)), (i - 0.02, (0, -6.6, 1.9), (0, 0, 1.3)), (i - 0.02, (20.4, -5.8, 2.4), (20, 0, 2.0)), (self.b, (20, -4.4, 2.4), (20, 0, 2.25)))

class Hunt(Shot):
    lines = (6, 6)
    def __init__(self):
        reset('#1F2E8A', '#0A0F33', 0.32); room('#28389E', '#4A2F7A', 0, 3.2, '#4A5FC8'); cyl(0.17, 7, (1.0, 0.4, 3.5), mat('#8A93A8', 0.4, 0.5)); self.p = Person(None, 0, 0.35, 1.9, skin='#D99A6B', top='#FFC928', style='uncle'); self.c = Quad(None, 'cat', '#F2902A', 0.9, fur=40); m = self.m = empty(); ball(0.2, (0, 0, 0.18), mat('#A9B0C4', 0.5), m, (1.4, 0.9, 0.9)); ball(0.13, (-0.26, 0, 0.24), mat('#A9B0C4', 0.5), m); [ball(0.08, (-0.22, s * 0.1, 0.36), mat('#F28A9A', 0.5), m, (1, 0.4, 1)) for s in (-1, 1)]; ball(0.025, (-0.36, -0.08, 0.27), mat('#14100E', 0.2), m); Tube([(0.25, 0, 0.15), (0.5, 0, 0.1), (0.75, 0, 0.25)], 0.02, mat('#F28A9A', 0.5), m); self.s = [move(ball(0.07, (0, 0, 0), mat('#FFE23A', 0.3, emit=1.5), seg=10)) for _ in range(5)]; self.cam = camera(50); studio((0, 0, 1.4), 0.75)
    def pose(self, t):
        k = w(6, 'टकराते'); h = w(6, 'शिकार'); x = lerp(-1.9, 0.42, clamp((t - self.a) / (k - self.a))) if t < k else 0.42 - 0.45 * out(t, k, k + 0.4); d = math.exp(-1.2 * max(0, t - k)) * (t > k); self.p.pose(0.9 * d, 0.05 * abs(math.sin(t * 10)) * (t < k), (0.45, 0.45), (0.5, 0), -0.25 * ring(t, k, 1.5, 3) * (t > k), 0, t); self.p.e.location.x = x
        for i, o in enumerate(self.s): a = t * 6 + i * 1.257; o.location = (x + 0.65 * math.cos(a), 0.2 + 0.4 * math.sin(a), 3.0); show(o, 1.0 * (t > k) * min(1, (self.b - t)))
        self.c.e.location = (lerp(3.6, -0.75, ease(t, h - 0.6, h + 0.5)), -1.2, 0.25 * math.sin(PI * clamp((t - h + 0.2) / 0.7))); self.c.pose(t, 1.0 * (t < h + 0.5), 0, 0.5, (-0.6, -0.1), 1.6); self.m.location = (lerp(2.4, -1.75, ease(t, h - 0.7, h + 0.25)), -1.2, 0.04 * abs(math.sin(t * 20)))
        self.look(t, (self.a, (0.2, -8.0, 2.4), (0, 0, 1.7)), (k, (0.3, -6.4, 2.3), (0.3, 0, 1.8)), (h, (0, -7.2, 2.0), (-0.3, 0, 1.4)), (self.b, (-0.3, -6.2, 1.5), (-0.6, 0, 1.1)), shake=1.4 * math.exp(-5 * max(0, t - k)) * (t > k))
F.play([Dark, Eye, Others, Hunt])
