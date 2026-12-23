"""Kabhi Socha? 3D: a flask cut in half: two walls, no air between them, a mirror coat, the lid."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

OUT = [(0.0, -2.0), (0.86, -2.0), (0.98, -1.9), (1.0, -1.7), (1.0, 1.0), (0.92, 1.35), (0.66, 1.62), (0.62, 1.95)]
IN = [(0.0, -1.68), (0.5, -1.62), (0.68, -1.42), (0.72, -1.2), (0.72, 0.95), (0.66, 1.2), (0.46, 1.5), (0.43, 1.95)]
def flask(parent=None, half=False):
    """The whole flask, or its back half with both walls showing."""
    e = empty((0, 0, 0), parent); R, S = mat('#E0202A', 0.22, coat=0.9), steel('#E9EEF5', 0.12)
    k = dict(parent=e, seg=48) if half else dict(parent=e, seg=64, a0=0, a1=360)
    shell(OUT, 0.09, (0, 0, 0), R, mat('#FF6A5A', 0.4), **k); shell([(r + 0.07, z) for r, z in IN], 0.07, (0, 0, 0), S, mat('#FFFFFF', 0.25, coat=0.8), **k)
    cut_lathe([(0.42, 1.95), (0.64, 1.95), (0.64, 2.03), (0.42, 2.03)], (0, 0, 0), S, S, **k); lid = empty((0, 0, 0), e)
    cut_lathe([(0.0, 1.62), (0.40, 1.62), (0.40, 2.03), (0.74, 2.05), (0.74, 2.5), (0.66, 2.62), (0.0, 2.62)], (0, 0, 0), mat('#20263F', 0.35, coat=0.5), mat('#3A4470', 0.45), parent=lid, a1=180 if half else 360)
    if half: cut_lathe([(0.0, -1.6), (0.48, -1.55), (0.62, -1.4), (0.65, -1.2), (0.65, 0.9), (0.0, 0.9)], (0, 0.01, 0), mat('#A8602A', 0.15, coat=0.8), mat('#B86A30', 0.3, coat=0.6), parent=e)
    return e, lid

class Morning(Shot):
    lines = (0, 1)
    def __init__(self):
        reset('#FFB84D', '#E8563A', 0.6); room('#12B5B0', '#C47A3A', 0, 2.6); self.f, self.lid = flask(); self.f.location = (-0.75, 0, 2.0); self.c = cup((1.05, -0.5, 0), YEL, k=1.7); self.st = Steam(12, 0.13); c = self.clock = empty((0.95, 2.35, 4.35)); cyl(0.95, 0.14, (0, 0, 0), mat('#FFFFFF', 0.4), c, 'Y'); lathe([(0.93, -0.09), (1.06, -0.07), (1.06, 0.07), (0.93, 0.09)], (0, 0, 0), mat(NAVY, 0.3), c, 'Y')
        for i in range(12): a = i * PI / 6; box((0.06, 0.05, 0.16), (0.76 * math.sin(a), -0.09, 0.76 * math.cos(a)), mat(NAVY, 0.4), 0.01, c, rot=(0, a, 0))
        self.hand = []
        for l, r, col in ((0.45, 0.05, NAVY), (0.68, 0.035, CORAL)): e = empty((0, -0.12, 0), c); box((r * 2, 0.04, l), (0, 0, l / 2), mat(col, 0.4), 0.01, e); self.hand.append(e)
        self.saw = box((0.02, 3, 4.9), (-0.75, 0, 2.2), mat('#FFFFFF', 0.2, emit=4.0), 0); move(self.saw); self.cam = camera(50); studio((0, 0, 2), 0.95)
    def pose(self, t):
        a, cut = self.F.cut[1], w(1, 'काटकर'); h = lerp(7, 13, ease(t, 0.3, a - 0.2)); self.hand[0].rotation_euler = (0, h * PI / 6, 0); self.hand[1].rotation_euler = (0, h * 2 * PI, 0)
        self.st.pose(t, (1.05, -0.5, 0.8), 1.5, 1); k = ease(t, cut - 0.3, cut + 0.05); self.saw.location = (-0.75, 0, lerp(8, 2.2, k)); show_ = t > cut - 0.35; self.saw.scale = (1, 1, 1) if show_ else (0.001,) * 3; self.f.rotation_euler = (0, 0, 0.05 * ring(t, cut, 9, 6))
        self.look(t, (0, (0.6, -10.2, 3.2), (0.05, 0, 2.6)), (a, (0.2, -9.0, 2.9), (0, 0, 2.55)), (self.b, (-0.5, -6.6, 2.5), (-0.7, 0, 2.25)))

class Cut(Shot):
    lines = (2, 5)
    def __init__(self):
        reset('#2C56D8', '#0D1540', 0.6); self.f, self.lid = flask(None, True); f2 = self.front = empty(); R = mat('#E0202A', 0.22, coat=0.9)
        cut_lathe([(0.0, -2.0), (0.86, -2.0), (0.98, -1.9), (1.0, -1.7), (1.0, 1.0), (0.92, 1.35), (0.66, 1.62), (0.74, 2.05), (0.74, 2.5), (0.66, 2.62), (0.0, 2.62)], (0, 0, 0), R, R, a0=180, a1=360, parent=f2)
        self.air = Dots(44, 0.045, mat('#BFE6FF', 0.4, emit=1.2), seg=10); self.h = Dots(36, 0.055, mat('#FF8A1E', 0.4, emit=3.0), seg=10); self.ray = [arrow(mat('#FFD23A', 0.3, emit=3.0), r=0.022) for _ in range(6)]; self.up = [arrow(mat('#FF5A1F', 0.4, emit=2.5), r=0.05) for _ in range(3)]; self.st = Steam(8, 0.12)
        self.cam = camera(50); studio((0, 0, 0), 0.8)
    def pose(self, t):
        c = self.F.cut; op, out_t, back = c[2] + 0.1, w(2, 'निकाल'), w(4, 'चमकीली'); o = ease(t, op, op + 0.6); self.front.location = (2.6 * o, -1.2 * o, 0); self.front.rotation_euler = (0, 0, 1.2 * o); show(self.front, 1 - ease(t, op + 0.45, op + 0.75))
        for i in range(44):
            r = self.air.r[i]; s = 1 if i % 2 else -1; z = -1.5 + 2.6 * r[0]; x = 0.865 + 0.03 * math.sin(t * 6 + i); q = ease(t, out_t + 0.5 * (1 - r[0]), out_t + 0.8 + 0.5 * (1 - r[0])); self.air.put(i, (s * (x + 1.6 * q * r[1]), -0.06 - 1.5 * q, z + 2.2 * q), 1 - q if t > op else 0)
        on = ease(t, c[3], c[3] + 0.4) * (t < c[4] + 0.2)
        for i in range(36):
            r = self.h.r[i]; s = 1 if i % 2 else -1; q = (t * 1.1 + i / 36) % 1; x = 0.15 + 0.62 * (1 - abs(2 * q - 1) ** 1.5); self.h.put(i, (s * x, -0.1, -1.4 + 2.2 * r[0] + 0.2 * math.sin(t * 3 + i)), on)
        for i, a in enumerate(self.ray):
            s = 1 if i % 2 else -1; z = -1.1 + 0.36 * i; q = ((t - back + 0.5) * 0.8 + i * 0.13) % 1.25; vis = c[4] <= t < c[5] and t > c[4] + 0.3; a.set([(0, -0.12, z), (s * 0.45, -0.12, z + 0.12), (s * 0.70, -0.12, z + 0.2), (s * 0.45, -0.12, z + 0.3), (s * 0.05, -0.12, z + 0.42)], min(1, q) if vis else 0)
        lid = t >= c[5]
        for i, a in enumerate(self.up): q = ((t - c[5]) * 0.8 + i * 0.33) % 1; a.set([((i - 1) * 0.16, -0.12, 0.95), ((i - 1) * 0.2, -0.14, 1.9), ((i - 1) * 0.42, -0.16, 3.2)], q if lid else 0)
        self.lid.location = (0, 0, 0.06 * abs(math.sin(9 * (t - c[5]))) * lid); self.st.pose(t, (0, -0.1, 0.95), 0.8, 0.5 * (t > op), 0.7)
        self.look(t, (c[2], (0.3, -7.4, 0.6), (0, 0, 0.3)), (op + 1.0, (0, -6.2, 0.4), (0, 0, 0.25)), (c[3], (0.2, -5.6, 0.2), (0.1, 0, 0.05)), (c[4], (0.1, -4.4, 0.1), (0.05, 0, -0.1)), (c[5], (0.0, -4.0, 0.2), (0.0, 0, 0.05)), (c[5] + 0.8, (0.2, -5.4, 2.0), (0, 0, 1.75)))

class Dewar(Shot):
    lines = (6, 6)
    def __init__(self):
        reset('#3C2A9A', '#1A1145', 0.5); room('#3B2A9A', '#5A3420', 0, 3, '#8F7BE8'); table(1.0, '#C47A3A', -0.6); self.p = Person(None, -0.3, 1.6, 1.75, skin='#E2A980', top='#F4F7FA', legs='#3A3F55', hair='#D8D8DE', style='beard')
        for i, (x, col, h) in enumerate(((-1.45, '#2EA8FF', 0.8), (-1.0, '#21B35B', 0.55), (1.45, '#E8368F', 0.7))): lathe([(0.0, 0), (0.24, 0), (0.24, 0.12), (0.1, h * 0.7), (0.1, h), (0.12, h)], (x, -0.3, 1.0), mat(col, 0.12, coat=1.0), None)
        self.f, _ = flask(); self.f.scale = (0.33,) * 3; self.f.location = (1.0, -0.8, 1.67); self.sign = empty((0, -1.0, 3.75)); box((2.9, 0.16, 0.8), (0, 0, 0), mat('#E0202A', 0.3, coat=0.8), 0.12, self.sign); text('THERMOS', 0.5, (0, -0.1, 0), mat('#FFFFFF', 0.3, emit=0.6), self.sign); self.cam = camera(50); studio((0, 0, 2.2), 1.0)
    def pose(self, t):
        n, th = w(6, 'नहीं'), w(6, 'थर्मस'); sad = ease(t, n, n + 0.3); self.p.pose(0.1 + 0.4 * ease(t, th, th + 0.3), 0, (0.2, 0.5 + 0.2 * math.sin(t * 5) * (1 - sad)), (0.4 * (1 - sad), 0.6 * ease(t, th, th + 0.3)), 0, 0.12 * sad * math.sin(t * 7) * (t < th), t, 1 - sad)
        k = spring(t, th, 2.2, 6); show(self.sign, k); self.sign.location = (0, -0.4, 3.35 + 0.4 * (1 - min(1, k))); self.f.rotation_euler = (0, 0, t); self.look(t, (self.a, (0.5, -8.0, 2.8), (0.1, 0, 2.2)), (th, (0.1, -7.0, 2.6), (0.05, 0, 2.3)), (self.b, (0, -7.8, 2.8), (0, 0, 2.6)))

F.play([Morning, Cut, Dewar])
