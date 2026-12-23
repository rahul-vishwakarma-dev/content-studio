"""Kabhi Socha? 3D: a pencil split open: graphite and clay, sliding layers, H and B, the old wrong name."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

def pencil(parent=None, L=5.0, color='#FFC21A', core='#2B2D38', cut=False, r=0.42, cr=0.15):
    """Pencil along Z, tip at the origin, eraser on top. cut removes the front half of the wood."""
    e = empty((0, 0, 0), parent); W, P, G = mat('#F0C48A', 0.6), mat(color, 0.3, coat=0.7), mat(core, 0.35, 0.3, 0.3); a1 = 180 if cut else 359.99; kw = dict(a1=a1, parent=e, seg=6 if not cut else 24)
    cut_lathe([(cr, 0.55), (r * 0.82, 1.25), (r * 0.82, L), (cr, L)], (0, 0, 0), W, mat('#FFDDAA', 0.6), **{**kw, 'seg': 40}); cut_lathe([(r * 0.8, 1.15), (r, 1.42), (r, L), (r * 0.8, L)], (0, 0, 0), P, P, **kw); lathe([(0.02, 0), (cr, 0.55), (cr, L)], (0, 0, 0), G, e, seg=28)
    lathe([(r * 1.03, L), (r * 1.08, L + 0.05), (r * 1.03, L + 0.12), (r * 1.08, L + 0.2), (r * 1.03, L + 0.42)], (0, 0, 0), steel(), e); lathe([(r * 0.98, L + 0.42), (r * 0.98, L + 0.8), (r * 0.7, L + 0.95)], (0, 0, 0), mat('#FF7AA8', 0.6), e); return e
class Name(Shot):
    lines = (0, 0)
    def __init__(self):
        reset('#12B5B0', '#0A3F63', 0.6); box((20, 14, 0.2), (0, 2, -0.1), mat('#FFF8E8', 0.7, coat=0), 0); [box((20, 0.03, 0.01), (0, -4 + 0.75 * i, 0.006), mat('#8FC8F0', 0.7), 0) for i in range(16)]; self.p = pencil(); self.t = empty((0, 0.3, 0.02)); text('LEAD', 1.05, (0, 0, 0.01), mat('#2B2D38', 0.6), self.t, 0.02, (0, 0, 0)); self.x = [move(box((3.0, 0.2, 0.08), (0, 0.3, 0.12), mat('#FF2A3A', 0.3, emit=1.0), 0.03, None, (0, 0, s * 0.42))) for s in (-1, 1)]; self.cam = camera(50); studio((0, 0, 0.5), 1)
    def pose(self, t):
        n = w(0, 'नहीं') if any(q[0].startswith('नहीं') for q in self.F.lines[0]['words']) else self.b - 0.6; k = w(0, 'लेड'); self.t.scale = (max(0.001, ease(t, 0.1, k + 0.5)), 1, 1); u = clamp((t - 0.1) / (k + 0.4)); self.p.location = (lerp(-1.3, 1.45, u), 0.1 + 0.25 * math.sin(t * 16) * (u < 1), 0.05 + 0.5 * ease(t, k + 0.5, n)); self.p.rotation_euler = (-0.35, 0.5, 0.1 * math.sin(t * 16) * (u < 1)); [show(o, spring(t, n - 0.1 + 0.12 * i, 2.6, 7) if t > n - 0.1 else 0) for i, o in enumerate(self.x)]; self.look(t, (0, (0.2, -6.0, 5.0), (0.2, 0.5, 0.9)), (self.b, (0, -6.2, 5.6), (0.1, 0.4, 0.8)), shake=1.0 * math.exp(-5 * max(0, t - n)) * (t > n))

class Inside(Shot):
    lines = (1, 1)
    def __init__(self):
        reset('#F2721E', '#7A1F3A', 0.6); self.a_ = pencil(None, 5.0); self.c = pencil(None, 5.0, cut=True); self.w = empty(); W, P = mat('#F0C48A', 0.6), mat('#FFC21A', 0.3, coat=0.7); cut_lathe([(0.15, 0.55), (0.34, 1.25), (0.34, 5.0), (0.15, 5.0)], (0, 0, 0), W, W, a0=180, a1=360, parent=self.w); cut_lathe([(0.34, 1.15), (0.42, 1.42), (0.42, 5.0), (0.34, 5.0)], (0, 0, 0), P, P, a0=180, a1=360, parent=self.w, seg=6); self.g = Dots(60, 0.05, mat('#50546A', 0.25, 0.5, 0.5)); self.cl = Dots(45, 0.05, mat('#E8A070', 0.7, coat=0)); self.cam = camera(50); studio((0, 0, 0.4), 1.05)
    def pose(self, t):
        k = w(1, 'काटकर'); g = w(1, 'ग्रेफाइट'); m = w(1, 'मिट्टी'); u = ease(t, k, k + 0.5); R = (0, 0.5, 0); on = t >= k
        for o, z in ((self.a_, not on), (self.c, on), (self.w, on)): o.location = (-1.25, 0, -1.9) if z else (0, 0, -60); o.rotation_euler = R; o.scale = (1.1,) * 3
        d = Vector((math.sin(0.5), 0, math.cos(0.5))); self.w.location = Vector(self.w.location) + Vector((-0.4, -3.2, -0.8)) * u * u if on else (0, 0, -60); self.w.rotation_euler = (0.9 * u, 0.5, -0.5 * u)
        for D, st, n in ((self.g, g, 60), (self.cl, m, 45)):
            for i in range(n): r = D.r[i]; q = ease(t, st - 0.2 + 0.4 * r[4], st + 0.3 + 0.4 * r[4]); s = 0.9 + 3.6 * r[0]; b = Vector((-1.25, 0, -1.9)) + d * s * 1.1 + Vector((0.13 * (r[1] * 2 - 1), -0.17, 0.0)); far = b + Vector((3 * (r[2] - 0.5), -1.2, 2.5 * (r[3] - 0.5))); D.put(i, far.lerp(b, q), q * (0.8 + 0.4 * r[4]))
        self.look(t, (self.a, (0.4, -7.2, 0.8), (0.1, 0, 0.3)), (k + 0.6, (0.1, -6.4, 0.5), (0, 0, 0.3)), (g, (0.1, -5.0, 0.4), (-0.05, 0, 0.25)), (self.b, (0, -3.9, 0.3), (-0.05, 0, 0.2)))

class Layers(Shot):
    lines = (2, 3)
    def __init__(self):
        reset('#3B2A9A', '#120A3A', 0.6); B, S = mat('#4A5270', 0.2, 0.4, 0.8), mat('#9FB0D8', 0.3, 0.4, 0.5); self.l = []; h = 0.42
        P = [(i, j) for i in range(-4, 5) for j in range(-2, 4)]
        for k in range(5):
            e = empty((0, 0, 0)); at = []
            for i, j in P:
                x, y = i * h * 1.5, j * h * math.sqrt(3) + (h * math.sqrt(3) / 2 if i % 2 else 0); a = [(x + h * math.cos(q), y + h * math.sin(q)) for q in (0, PI / 3)]
                at += [a[0], a[1]]
            for p in at: ball(0.105, (p[0], p[1], 0), B, e, seg=14)
            for i, p in enumerate(at):
                for q in at[i + 1:]:
                    if abs(math.hypot(p[0] - q[0], p[1] - q[1]) - h) < 0.02: Tube([(p[0], p[1], 0), (q[0], q[1], 0)], 0.035, S, e, smooth=False)
            self.l.append(e)
        self.pp = move(box((14, 7, 0.3), (0, 0, -1.75), mat('#FFF8E8', 0.8, coat=0), 0.02)); self.ar = [arrow(mat('#FFC928', 0.3, emit=1.3), None, 0.06) for _ in range(3)]; self.cam = camera(50); studio((0, 0, 0.3), 1.1)
    def pose(self, t):
        c = self.F.cut[3]; u = w(2, 'ऊपर'); s = w(3, 'फिसलकर'); p = w(3, 'छूट'); self.pp.location.z = -1.75 if t >= c else -40; sl = ease(t, s - 0.3, p + 0.3)
        for i, e in enumerate(self.l): z = (i - 2) * 0.62; st = self.a + 0.15 + i * (u - self.a) / 5; dz = 2.5 * (1 - ease(t, st, st + 0.35)); z0 = z + dz; e.location = (lerp(0.0, (2 - i) * -1.0 * (i < 4), sl) if t >= c else 0, 0, lerp(z0, max(-1.45 + 0.14 * i, z - 1.2) if i < 2 else z, sl) if t >= c else z0); e.rotation_euler = (0, 0, 0.0)
        for i, a in enumerate(self.ar): z = 0.93 - 0.62 * i; a.set([(1.6, -1.6, z), (-1.0, -1.6, z)], ease(t, s - 0.4 + 0.12 * i, s + 0.2 + 0.12 * i) if t >= c else 0)
        self.look(t, (self.a, (1.6, -8.0, 3.2), (0, 0, 0.2)), (c, (0.6, -7.0, 2.4), (0, 0, 0.1)), (self.b, (0, -7.4, 2.2), (-0.1, 0, -0.2)))

class HB(Shot):
    lines = (4, 4)
    def __init__(self):
        reset('#FFC928', '#E8563A', 0.7); box((20, 14, 0.2), (0, 2, -0.1), mat('#FFF8E8', 0.7, coat=0), 0); self.h = pencil(None, 4.2, '#2E7BEB', '#B8A090'); self.b_ = pencil(None, 4.2, '#E0202A', '#14151C', cr=0.24); self.lh = Tube([(0, 0, 0)] * 2, 0.02, mat('#A8AAB4', 0.7)); self.lb = Tube([(0, 0, 0)] * 2, 0.11, mat('#15161C', 0.8, coat=0)); self.t = [move(text(s, 1.0, (x, 1.7, 0.5), mat(c, 0.35, coat=0.6), None, 0.12, (1.0, 0, 0))) for s, x, c in (('H', -1.0, '#2E7BEB'), ('B', 1.0, '#E0202A'))]; self.cam = camera(50); studio((0, 0, 0.8), 1.05)
    def pose(self, t):
        k, g = w(4, 'सख्त'), w(4, 'ग्रेफाइट'); e = self.b - 0.4
        for p, l, x, a, b, r in ((self.h, self.lh, -1.65, self.a + 0.2, g - 0.2, 0.012), (self.b_, self.lb, 0.35, g, e, 0.03)):
            u = clamp((t - a) / (b - a)); f = lambda v: (x + 1.3 * v, 0.1 + 0.32 * math.sin(v * 15), r); p.location = Vector(f(u)) + Vector((0, 0, 0.02 + 0.0)); p.rotation_euler = (-0.3, 0.32, 0); N = max(2, int(40 * u)); l.set([f(u * i / N) for i in range(N + 1)]); l.o.hide_render = u < 0.02
        show(self.t[0], spring(t, k - 0.2, 2.4, 6)); show(self.t[1], spring(t, w(4, 'काली') - 0.2, 2.4, 6)); self.look(t, (self.a, (0.2, -6.4, 4.6), (0, 0.4, 0.9)), (self.b, (0, -6.0, 4.2), (0, 0.4, 0.8)))

class Old(Shot):
    lines = (5, 5)
    def __init__(self):
        reset('#8A5A34', '#2A1810', 0.5); room('#A86A3A', '#5A3420', 0, 3, '#E8C08A'); self.p = [Person(None, x, y, k, skin=s, top=c, legs='#4A3420', hair=h, style=st, hat=ha) for x, y, k, s, c, h, st, ha in ((-0.95, 0.3, 1.6, '#F0BE98', '#7A3A5A', '#6A3F20', 'beard', '#5A3420'), (0.95, 0.5, 1.65, '#E2A980', '#3A6A4A', '#D8D8DE', 'beard', None))]; r = self.r = empty((0, -0.5, 1.7)); rn = random.Random(5); [ball(rn.uniform(0.2, 0.32), (rn.uniform(-0.3, 0.3), rn.uniform(-0.2, 0.2), rn.uniform(-0.2, 0.2)), mat('#4A4E60', 0.25, 0.6, 0.3), r, seg=9) for _ in range(9)]; g = self.g = empty(); box((1.9, 0.08, 0.75), (0, 0, 0), mat('#FFF1D0', 0.6), 0.05, g); text('LEAD', 0.52, (0, -0.06, 0), mat('#2B2D38', 0.5), g, 0.03); self.x = text('X', 0.62, (0.95, -0.12, 0.35), mat('#FF2A3A', 0.3, emit=1.0), g, 0.05); self.cam = camera(50); studio((0, 0, 1.8), 1)
    def pose(self, t):
        l = w(5, 'लेड'); g = w(5, 'गलत'); [p.pose(0.3 * (t < l), 0, (0.35 + 0.25 * (i == 0), 0.35 + 0.25 * (i == 1)), ((0.6, -0.6)[i], -0.1), 0, 0.05 * math.sin(t * 3 + i), t, 0.7) for i, p in enumerate(self.p)]; self.r.rotation_euler = (0.2, 0, t); self.r.location.z = 1.5 + 0.06 * math.sin(t * 3); show(self.g, spring(t, l - 0.15, 2.3, 6) if t > l - 0.15 else 0); self.g.location = (0, -0.7, 2.55); self.g.rotation_euler = (0, 0.05 * math.sin(t * 2), 0); show(self.x, spring(t, g, 2.4, 6) if t > g else 0); self.look(t, (self.a, (0.4, -7.0, 2.2), (0, 0, 1.75)), (self.b, (0, -6.0, 2.1), (0, 0, 1.85)))

class School(Shot):
    lines = (6, 6)
    def __init__(self):
        reset('#5AC8F5', '#CDEFFF', 0.75); room('#4FBFEF', '#F2A33A', 0, 3.2); self.p = Person(None, -0.35, 0, 1.9, skin='#D99A6B', top='#FFFFFF', legs='#2C3A78'); e = self.g = empty((0.95, -0.5, 0)); M = mat('#E8368F', 0.45, coat=0.4); box((1.05, 0.55, 1.2), (0, 0, 0.6), M, 0.14, e); box((0.8, 0.2, 0.5), (0, -0.32, 0.42), mat('#FFC928', 0.45, coat=0.4), 0.08, e); self.q = [pencil(e, 2.6, c, r=0.24, cr=0.09) for c in ('#FFC21A', '#2E7BEB', '#21B35B')]; self.cam = camera(50); studio((0, 0, 1.6), 1.05)
    def pose(self, t):
        b = w(6, 'बस्ते'); u = ease(t, b - 0.2, b + 0.2); self.p.pose(0, 0.08 * abs(math.sin(t * 5)), (0.2, 0.2 + 0.4 * u), (0.6, -0.3), 0, 0, t, 0.8)
        for i, o in enumerate(self.q): o.rotation_euler = (PI, 0.24 * (i - 1), 0); o.location = (0.26 * (i - 1) - 0.0, 0.05, lerp(1.0, 2.35, spring(t, b - 0.2 + 0.1 * i, 2.0, 6)) if t > b - 0.2 + 0.1 * i else 1.0); o.scale = (0.75,) * 3
        self.look(t, (self.a, (0.5, -7.2, 2.2), (0.15, 0, 1.55)), (self.b, (0.2, -6.0, 2.0), (0.2, 0, 1.6)))
F.play([Name, Inside, Layers, HB, Old, School])
