"""Kabhi Socha? 3D: one face for ever: spin and orbit locked together, the pull of Earth, the first look behind."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

def moon(r=1.0, parent=None, face=True, seed=2, dark=False):
    """Moon whose near side (-Y) has the grey seas and a small red flag; the far side is only craters."""
    e = empty((0, 0, 0), parent); M, S, C = mat('#C9CBD4' if not dark else '#A9ABB8', 0.85, coat=0), mat('#7E8296', 0.9, coat=0), mat('#A4A7B6', 0.9, coat=0); ball(r, (0, 0, 0), M, e, seg=64); rn = random.Random(seed)
    def patch(a, b, s, m):
        d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); o = ball(s * r, d * r * 0.985, m, e, (1, 1, 0.12), 24); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    for a, b, s in ((-0.45, 0.45, 0.33), (0.2, 0.5, 0.26), (0.55, 0.2, 0.24), (-0.6, 0.0, 0.3), (0.35, -0.2, 0.2), (-0.15, -0.55, 0.13)): patch(a, b, s, S)
    for i in range(46): b = math.asin(rn.uniform(-0.95, 0.95)); patch(rn.uniform(1.4, 4.9), b, rn.uniform(0.06, 0.2), C)
    if face: cyl(0.02 * r, 0.42 * r, (0, -r * 1.2, 0), steel(), e, 'Y'); prism([(0, 0), (0.42 * r, 0.14 * r), (0, 0.28 * r)], 0.03, (0.01, -r * 1.36, 0.0), mat('#FF2A3A', 0.4, emit=0.8), 0.01, e)
    return e
def earth(r=1.0):
    e = empty((0, 0, 0)); ball(r, (0, 0, 0), mat('#2E8AF0', 0.3, coat=0.8), e, seg=64); G = mat('#4FBF4A', 0.6)
    for a, b, s, k in ((0.0, 0.35, 0.42, 1.3), (0.7, -0.2, 0.36, 0.8), (-0.9, 0.5, 0.4, 1.1), (-1.6, -0.3, 0.36, 0.7), (2.2, 0.4, 0.5, 1.2), (3.2, -0.1, 0.38, 0.9), (1.5, 0.7, 0.3, 1.2)): d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); o = ball(s * r, d * r * 0.97, G, e, (k, 1, 0.12), 28); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    [ball(0.3 * r, (0, 0, s * r * 0.92), mat('#FFFFFF', 0.6), e, (1.5, 1.5, 0.35), 28) for s in (-1, 1)]; return e
def stars(n=90, y=14, w_=9): [ball(random.Random(i).uniform(0.02, 0.06), (random.Random(i + 9).uniform(-w_, w_), y, random.Random(i + 77).uniform(-11, 12)), mat('#FFFFFF', 0.4, emit=4), seg=8) for i in range(n)]
class Face(Shot):
    lines = (0, 1)
    def __init__(self): reset('#141C4A', '#04060F', 0.16); stars(); self.m = moon(1.5, face=False); self.q = [move(text('?', s, p, mat('#FFC928', 0.3, emit=1), None, 0.08)) for s, p in ((1.0, (0, -0.4, 2.35)), (0.7, (-1.3, -0.4, 1.95)), (0.7, (1.3, -0.4, 1.95)))]; self.ar = arrow(mat('#28F0D0', 0.3, emit=1.4), None, 0.06); self.cam = camera(50); area((-5, -6, 4), (0, 0, 0), 1100, 2, '#FFF0D8'); area((5, 1, 2), (0, 0, 0), 500, 2, '#7F9CFF')
    def pose(self, t):
        c = self.F.cut[1]; n = w(0, 'क्यों'); g = w(1, 'घूमता', 0); s2 = c + 0.6 * (self.b - c); pk = 0.8 * math.sin(clamp(t / n) * PI) if t < n else 0; self.m.rotation_euler = (0, 0, pk if t < s2 else 6.0 * ease(t, s2, self.b)); [show(o, spring(t, n - 0.1 + 0.1 * i, 2.4, 6) * (t < c)) for i, o in enumerate(self.q)]; self.ar.set([(1.9 * math.sin(a), -1.9 * math.cos(a), -0.2) for a in (-1.5 + 0.3 * i for i in range(11))], ease(t, s2, s2 + 0.5)); self.look(t, (0, (0.4, -6.6, 0.6), (0, 0, 0.1)), (c, (0, -7.4, 0.8), (0, 0, 0.45)), (self.b, (0, -7.0, 1.4), (0, 0, 0.1)))

class Orbit(Shot):
    lines = (2, 4)
    def __init__(self): reset('#1C2466', '#05070F', 0.32); stars(110, 16, 10); self.e = earth(1.0); self.m = moon(0.52, dark=False); hoop((0, 0, 0), mat('#8FA8FF', 0.5, emit=0.8), None, 'Z', 2.35, 0.018, 90); self.ln = Tube([(0, 0, 0)] * 2, 0.03, mat('#FF5A6A', 0.3, emit=1.5), smooth=False); self.rp = [Tube([(0, 0, 0)] * 7, 0.045, mat('#FFC928', 0.3, emit=1.4)) for _ in range(3)]; self.cam = camera(50); area((-6, -6, 6), (0, 0, 0), 1500, 3, '#FFF0D8'); area((5, 3, 3), (0, 0, 0), 500, 2, '#7F9CFF')
    def pose(self, t):
        c = self.F.cut; q = clamp((t - self.a) / (c[4] - self.a)); a = 0.4 + 2 * PI * 1.25 * q; pl = ease(t, w(4, 'खिंचाव') - 0.3, w(4, 'खिंचाव')); x, y = 2.35 * math.cos(a), 2.35 * math.sin(a); self.m.location = (x, y, 0); self.m.rotation_euler = (0, 0, a - PI / 2 + PI) if False else (0, 0, a - PI / 2); s = 0.1 * pl; self.m.scale = (1 - s * 0.4, 1 + s, 1 - s * 0.4); self.e.rotation_euler = (0.2, 0, t * 0.8)
        on = c[3] <= t; d = Vector((math.cos(a), math.sin(a), 0)); self.ln.o.hide_render = not (on and t < c[4]); self.ln.set([tuple(d * 1.05), tuple(d * 1.55)]); p = Vector((-d.y, d.x, 0))
        for i, o in enumerate(self.rp): o.o.hide_render = pl < 0.05; o.set([tuple(d * (0.9 + 0.95 * pl * j / 6) + Vector((0, 0, (i - 1) * 0.16)) + p * 0.05 * math.sin(j * 2.2 + t * 14 + i)) for j in range(7)])
        self.look(t, (c[2], (0.3, -8.2, 6.2), (0, 0, 0)), (c[3], (0, -7.8, 7.0), (0, 0, 0)), (c[4], (0.2, -7.6, 5.4), (0, 0, 0)), (self.b, (0.4, -6.4, 3.6), (0.4 * d.x, 0.4 * d.y, 0)))

class Luna(Shot):
    lines = (5, 5)
    def __init__(self):
        reset('#141C4A', '#04060F', 0.18); stars(); self.m = moon(1.5, face=False); p = self.p = empty(); G, S = mat('#FFC21A', 0.2, 0.8, 0.3), steel(); cyl(0.2, 0.62, (0, 0, 0), S, p); ball(0.2, (0, 0, 0.31), G, p); ball(0.2, (0, 0, -0.31), G, p); [box((0.5, 0.03, 0.3), (s * 0.5, 0, 0), mat('#2E5BEB', 0.25, coat=0.8), 0.01, p) for s in (-1, 1)]; [Tube([(0.1 * s, 0, 0.45), (0.3 * s, 0, 0.95)], 0.014, S, p) for s in (-1, 1)]; cyl(0.08, 0.1, (0, -0.22, 0.05), mat('#14100E', 0.1, coat=1), p, 'Y')
        F_ = self.fr = empty(); [box((3.6, 0.08, 0.13), (0, 0, s * 1.75), mat('#FFFFFF', 0.4, emit=0.6), 0.02, F_) for s in (-1, 1)]; [box((0.13, 0.08, 3.6), (s * 1.75, 0, 0), mat('#FFFFFF', 0.4, emit=0.6), 0.02, F_) for s in (-1, 1)]; self.fl = bulb_light((0, -3, 1), 1, '#FFFFFF', 0.4); self.cam = camera(50); area((-5, -6, 4), (0, 0, 0), 900, 2, '#FFF0D8'); area((5, 1, 2), (0, 0, 0), 600, 2, '#7F9CFF')
    def pose(self, t):
        g, d = w(5, 'यान'), w(5, 'देखा'); q = ease(t, self.a, w(5, 'दुनिया')); self.m.rotation_euler = (0, 0, PI * q); a = lerp(2.4, -0.45, ease(t, self.a, g + 0.8)); self.p.location = (2.35 * math.sin(a) * 0.72, -2.2 * math.cos(a), 0.6 + 0.1 * math.sin(t * 2)); self.p.rotation_euler = (0.2, 0.35 + 0.1 * math.sin(t), 0.5 * a); fl = (t > d) * math.exp(-5 * max(0, t - d)); self.fl.data.energy = 900 * fl + 0.01; self.fr.location = (0, -1.8, 0); show(self.fr, 0.76 * spring(t, d, 2.4, 7) if t > d else 0); self.look(t, (self.a, (0.6, -7.8, 1.2), (0.1, 0, 0.2)), (self.b, (0, -7.0, 0.5), (0, 0, 0.1)))

class Dada(Shot):
    lines = (6, 6)
    def __init__(self):
        reset('#1F2E7A', '#0A0F33', 0.3); stars(70, 13, 8); self.m = moon(1.25, face=False); self.m.location = (0.1, 8, 5.4); area((-2, 1.5, 7), (0.1, 8, 5.4), 1300, 3, '#FFF6E0'); box((30, 9, 3), (0, -1.0, -1.5), mat('#C4602E', 0.8, coat=0), 0); box((30, 0.25, 0.7), (0, 2.6, 0.35), mat('#E8904A', 0.7, coat=0), 0.03); self.p = Person(None, -0.55, 0.6, 1.7, skin='#C98A5B', top='#F4F1EA', legs='#F4F1EA', hair='#E4E4EA', style='beard', yaw=PI - 0.45); self.k = Person(None, 0.75, 0.5, 1.15, skin='#D99A6B', top='#FFC928', yaw=PI + 0.45); self.cam = camera(50); area((0, 6, 7), (0, 0, 1.4), 700, 2, '#DCE6FF'); area((-3, -6, 3), (0, 0, 1.3), 420, 3, '#FFD9A8')
    def pose(self, t):
        k = w(6, 'चाँद'); u = ease(t, k - 0.4, k); self.p.pose(0, 0, (0.1, 0.1 + 0.75 * u), (0, 0.7), 0, 0, t, 0.8); self.k.pose(0, 0.05 * abs(math.sin(t * 5)), (0.1 + 0.6 * u, 0.15), (0, 0.8), 0, 0, t, 0.8); self.look(t, (self.a, (0.4, -7.4, 1.6), (0, 0, 2.2)), (self.b, (0, -6.6, 1.5), (0.02, 0, 2.3)))
F.play([Face, Orbit, Luna, Dada])
