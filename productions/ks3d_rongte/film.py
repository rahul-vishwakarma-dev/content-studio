"""Kabhi Socha? 3D: a frightened hair root: the tiny muscle, the fluffed cat, the old button."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

class Fright(Shot):
    lines = (0, 0)
    def __init__(self):
        reset('#1F3FA8', '#0A0F33', 0.3); room('#24409A', '#3A2A6A', 0, 3, '#5A6FC8'); self.p = Person(None, 0, 0, 2.1, skin='#D99A6B', top='#FFC928', style='short'); self.h = [Tube([(0, 0, 0)] * 3, 0.013, mat('#17120F', 0.4), self.p.head) for _ in range(26)]; self.g = empty((0, 2.7, 0)); K = mat('#0B1030', 0.9, coat=0); slab([(-1.3, 0), (-1.5, 1.8), (-1.0, 3.4), (0, 4.1), (1.0, 3.4), (1.5, 1.8), (1.3, 0)], 0.1, (0, 0, 0), K, 0.02, self.g); [ball(0.2, (s * 0.42, -0.08, 3.1), mat('#FF3A2A', 0.3, emit=1.6), self.g, (1.3, 0.3, 0.8)) for s in (-1, 1)]; [slab([(s * 1.2, 1.8), (s * 1.9, 2.8), (s * 1.6, 3.6), (s * 2.1, 3.9), (s * 2.4, 2.7), (s * 1.5, 1.2)], 0.1, (0, 0, 0), K, 0.02, self.g) for s in (-1, 1)]; self.cam = camera(50); studio((0, 0, 1.8), 0.7); area((0, -4, 1), (0, 0, 2.4), 160, 2, '#8FB4FF')
    def pose(self, t):
        k = w(0, 'डर'); r = w(0, 'रोंगटे'); f = ease(t, k, k + 0.25); q = ease(t, r - 0.2, r + 0.1); self.p.pose(f, 0.1 * abs(ring(t, k, 3, 4)), (0.1 + 0.55 * f, 0.1 + 0.55 * f), (0.3 * math.sin(t * 3), 0.2), 0.02 * math.sin(t * 40) * f, 0, t); s = ease(t, 0, 0.5); self.g.location = (0, 2.7, -4.2 * (1 - s)); self.g.scale = (1.0 + 0.1 * math.sin(t * 2),) * 3
        for i, o in enumerate(self.h): a = (i / 25 - 0.5) * 2.7; L = 0.09 + 0.34 * q * (1 + 0.3 * (i % 3)); o.set([(0.21 * math.sin(a), 0.02 - 0.05 * (i % 2), 0.21 * math.cos(a)), ((0.23 + L * 0.5) * math.sin(a), 0.02 - 0.05 * (i % 2), (0.23 + L * 0.5) * math.cos(a)), ((0.23 + L) * math.sin(a) + 0.012 * math.sin(t * 35 + i), 0.02 - 0.05 * (i % 2), (0.23 + L) * math.cos(a))])
        self.look(t, (0, (0.5, -5.6, 2.5), (0, 0, 2.1)), (r, (0.1, -4.4, 2.6), (0, 0, 2.3)), (self.b, (0.2, -4.0, 2.5), (0.05, 0, 2.35)), shake=0.5 * f)

class Root(Shot):
    lines = (1, 2)
    def __init__(self):
        reset('#12B5B0', '#0A3F63', 0.6); Skin(9, 1.6, SKIN); H = mat('#2A1810', 0.35, coat=0.6); self.hs = []
        for i, x in enumerate((-2.6, -0.15, 2.3)):
            k = 1.0; bump = move(ball(0.42, (x + 0.1, -0.1, -0.12), mat(SKIN, 0.5, coat=0.2), None, (1.25, 1.2, 0.5))); sh = Tube([(0, 0, 0)] * 3, 0.17, mat('#FFC2A8', 0.4, coat=0.5)); hr = Tube([(0, 0, 0)] * 4, 0.075, H); bl = move(ball(0.22, (0, 0, 0), mat('#7A3A2A', 0.35, coat=0.6), None, (1, 1, 1.15))); ms = Tube([(0, 0, 0)] * 3, 0.11, mat('#E0202A', 0.3, coat=0.8)); st = [Tube([(0, 0, 0)] * 3, 0.014, mat('#FF9A9A', 0.4)) for _ in range(2)]; self.hs.append((x, bump, sh, hr, bl, ms, st))
        self.sn = Dots(40, 0.05, mat('#FFFFFF', 0.4, emit=0.6)); self.cam = camera(50); studio((0, -0.5, 0), 0.9)
    def pose(self, t):
        c = self.F.cut[2]; s = w(2, 'सिकुड़ी'); u = w(2, 'सीधा'); on = ease(t, s - 0.05, s + 0.3); up = ease(t, s + 0.05, u); m = w(1, 'मांसपेशी'); Y = -0.95
        for i, (x, bump, sh, hr, bl, ms, st) in enumerate(self.hs):
            a = lerp(0.72, 0.05, up); rt = Vector((x - 0.62 + 0.2 * up, Y, -1.25 + 0.12 * up)); top = Vector((x + 0.12, Y, 0.0)); d = (top - rt).normalized(); v = Vector((math.sin(a), 0, math.cos(a))); wob = 0.05 * ring(t, u, 5, 4) if t > u else 0; sh.set([rt, rt.lerp(top, 0.5), top + Vector((0, 0, -0.04))]); hr.set([rt, top, top + v * 0.9 + Vector((wob, 0, 0)), top + v * 1.9 + Vector((0.25 * (1 - up) + wob * 3, 0, -0.12 * (1 - up)))]); bl.location = rt
            q = rt.lerp(top, 0.22) + Vector((0.12, -0.03, 0)); p = Vector((x + 1.05, Y - 0.03, -0.32)); mid = q.lerp(p, 0.5) + Vector((0, 0, -0.16 * (1 - on) + 0.03 * math.sin(t * 40) * on)); gl = 1 + 0.35 * (0.5 + 0.5 * math.sin(t * 9)) * (m - 0.2 < t < c); ms.set([q, mid, p], 0.095 * (1 + 0.55 * on) * gl); bump.location = (x + 0.12, -0.15, -0.16 + 0.2 * on); bump.scale = (1.25, 1.2, 0.35 + 0.4 * on)
            for j, o in enumerate(st): dz = 0.04 * (j * 2 - 1); o.set([q + Vector((0, -0.12, dz)), mid + Vector((0, -0.14, dz)), p + Vector((0, -0.12, dz))])
        cold = ease(t, w(2, 'ठंड') - 0.2, w(2, 'ठंड') + 0.1)
        for i in range(40): r = self.sn.r[i]; self.sn.put(i, (3 - ((t * 2.2 + r[0] * 6) % 6), -0.9 + r[1], 0.3 + 2.2 * r[2] + 0.1 * math.sin(t * 5 + i)), cold * (0.6 + r[3]))
        n = w(1, 'त्वचा'); self.look(t, (self.a, (0.3, -9.0, 2.6), (0, -0.8, 0.6)), (w(1, 'हर'), (0.1, -6.6, 0.6), (0, -0.8, -0.2)), (m, (0.25, -3.9, -0.3), (0.12, -0.8, -0.62)), (c, (0.2, -4.0, -0.2), (0.12, -0.8, -0.55)), (s, (0.1, -5.2, 0.3), (0.05, -0.8, 0.05)), (self.b, (-0.1, -5.6, 0.5), (0.05, -0.8, 0.2)), shake=0.8 * math.exp(-4 * max(0, t - s)) * (t > s))

class Cat(Shot):
    lines, wide = (3, 4), 1.4
    def __init__(self):
        reset('#7A3FA0', '#24104A', 0.6); room('#6A4FC8', '#D8502E', 0, 3.4); self.c = Quad(None, 'cat', '#F2902A', 1.45, fur=170); self.d = Quad(None, 'dog', '#8A5A34', 1.25); self.sn = Dots(50, 0.05, mat('#FFFFFF', 0.4, emit=0.6)); self.ht = Dots(26, 0.07, mat('#FF8A2A', 0.3, emit=1.6)); self.cam = camera(50); studio((0, 0, 1.2), 1)
    def pose(self, t):
        k = w(3, 'फूल'); c = self.F.cut[4]; en = w(4, 'दुश्मन'); b = w(4, 'बड़े'); f = ease(t, k - 0.15, k + 0.15); a = 0.15 * ring(t, b, 4, 5) if t > b else 0; self.c.e.location = (0.1 + 0.75 * ease(t, en - 0.4, en), 0, 0); s = 1.45 * (1 + 0.16 * f + a + 0.12 * ease(t, b - 0.2, b)); self.c.e.scale = (s,) * 3; self.c.pose(t, 0, f, 0.4, (-0.2 - 0.6 * ease(t, en - 0.2, en), 0)); self.d.e.location = (lerp(-5, -1.55, ease(t, en - 0.5, en)) - 1.2 * ease(t, b, b + 0.6), -0.4, 0.12 * abs(ring(t, b, 3, 4))); self.d.e.rotation_euler = (0, 0, PI); self.d.pose(t, 1.0 * (t < en or t > b), 0, 0.2, (0.6 if t < b else 0.9, 0)); self.d.head.rotation_euler = (0, 0, PI + 0.5)
        cold = ease(t, c, c + 0.2) * (1 - ease(t, en - 0.5, en - 0.2))
        for i in range(50): r = self.sn.r[i]; self.sn.put(i, (3 - ((t * 3 + r[0] * 6) % 6), -1.4 + r[1] * 2, 0.2 + 3.2 * r[2]), cold * (0.6 + r[3]))
        for i in range(26): r = self.ht.r[i]; self.ht.put(i, (0.1 + 1.1 * (r[0] - 0.5) * 1.4, -0.72, 1.05 + 0.55 * (r[1] - 0.5) + 0.05 * math.sin(t * 6 + i)), cold * 0.9)
        self.look(t, (self.a, (0.4, -6.4, 1.8), (0, 0, 1.3)), (k, (0.1, -5.6, 1.6), (0, 0, 1.3)), (c, (0, -5.2, 1.5), (0, 0, 1.3)), (en - 0.4, (0, -5.4, 1.5), (0, 0, 1.3)), (en, (0, -7.2, 1.6), (-0.1, 0, 1.3)), (self.b, (0.2, -6.6, 1.2), (0, 0, 1.4)), shake=0.8 * math.exp(-5 * max(0, t - k)) * (t > k))

class Button(Shot):
    lines = (5, 5)
    def __init__(self):
        reset('#12B5B0', '#0A3F63', 0.6); a = self.arm = Tube([(-4, 0.4, 0.3), (-1.5, 0.4, 0.42), (1.2, 0.4, 0.3), (4, 0.4, 0.2)], 0.75, mat(SKIN, 0.5, coat=0.15)); self.h = [(rn_, Tube([(0, 0, 0)] * 3, 0.014, mat('#2A1810', 0.4))) for rn_ in [(random.Random(i).uniform(-1.9, 1.9), random.Random(i + 99).uniform(-0.75, 0.35)) for i in range(70)]]
        e = self.e = empty((0, -0.7, 2.2)); lathe([(0.001, 0), (0.85, 0), (0.85, 0.2), (0.7, 0.34), (0.001, 0.34)], (0, 0, 0), mat('#8A7A66', 0.8, coat=0), e); self.bt = move(lathe([(0.001, 0), (0.52, 0), (0.52, 0.3), (0.4, 0.42), (0.001, 0.46)], (0, 0, 0.3), mat('#C0301F', 0.45, coat=0.4), e)); [Tube([(0.8 * math.cos(q), 0.8 * math.sin(q), 0.2), (0.6 * math.cos(q), 0.6 * math.sin(q), 0.62), (0.2 * math.cos(q + 0.3), 0.2 * math.sin(q + 0.3), 0.8)], 0.008, mat('#E8E4DA', 0.9, coat=0), e) for q in (3.6, 4.2, 4.9, 5.5)]; e.rotation_euler = (0.45, 0, 0)
        self.f = Finger(None, 0.8); self.f.e.rotation_euler = (0, -0.9, 0); self.du = Dots(24, 0.06, mat('#D9CDB8', 0.9, coat=0)); self.cam = camera(50); studio((0, 0, 1.2), 1)
    def pose(self, t):
        k = w(5, 'दबता'); p = ease(t, k - 0.12, k + 0.05); b = w(5, 'पुराना'); show(self.e, spring(t, b - 0.6, 2.2, 6)); self.bt.location.z = 0.3 - 0.2 * p; q = ease(t, b + 0.2, k); self.f.e.location = (lerp(3.4, 0.1, q), -1.0, lerp(4.2, 3.12, q) - 0.17 * p); up = ease(t, k, k + 0.25)
        for (x, y), o in self.h: n = Vector((0, y, math.sqrt(max(0.02, 0.56 - y * y)))).normalized(); r = Vector((x, 0.4 + 0.74 * n.y, 0.36 + 0.74 * n.z)); d = (n * lerp(0.25, 1, up) + Vector((lerp(0.9, 0.05, up), 0, 0))).normalized(); o.set([r, r + d * 0.13, r + d * 0.27 + Vector((0.01 * math.sin(t * 30 + x * 9) * up, 0, 0))])
        for i in range(24): r = self.du.r[i]; u = clamp((t - k) / 0.7); self.du.put(i, (0 + 1.3 * (r[0] - 0.5) * (0.6 + 2 * u), -1.0 - r[1] * 0.5, 2.6 + 0.9 * u * r[2]), (1 - u) * (t > k))
        self.look(t, (self.a, (0.5, -4.2, 1.6), (0, 0, 0.75)), (b - 0.4, (0.2, -4.8, 1.8), (0, 0, 0.95)), (b, (0.2, -7.2, 2.8), (0, 0, 1.85)), (self.b, (0, -6.2, 2.4), (0, 0, 1.65)), shake=1.0 * math.exp(-5 * max(0, t - k)) * (t > k))

class Old(Shot):
    lines = (6, 6)
    def __init__(self):
        reset('#1F3FA8', '#0A0F33', 0.45); room('#3A2A8A', '#5A3F8A', 0, 3.4, '#6A5FC8'); self.p = Person(None, -0.85, -0.3, 1.75, skin='#D99A6B', top='#FFC928'); B = '#7A4A28'; self.o = Person(None, 0.9, 0.6, 2.4, skin='#A8704A', top=B, legs=B, hair='#4A2A14', style='beard'); M = mat(B, 0.7, coat=0); self.fur = []; rn = random.Random(2)
        for i in range(110): a, z = rn.uniform(PI * 0.95, PI * 2.05), rn.uniform(0.42, 0.95); r = 0.2; o = lathe([(0.03, 0), (0.001, 0.17)], (r * math.cos(a), r * math.sin(a), z), M, self.o.e, seg=8); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((math.cos(a), math.sin(a), -0.5)).to_track_quat('Z', 'Y'); self.fur.append(move(o))
        self.cam = camera(50); studio((0, 0, 1.8), 0.95)
    def pose(self, t):
        k = w(6, 'जागा'); u = ease(t, k - 0.15, k + 0.35); f = 0.9 * (1 - ease(t, k + 1.6, k + 2.2)); self.p.pose(f, 0, (0.45 * f + 0.1, 0.45 * f + 0.1), (0.8 * u, 0.3), 0, 0, t, 0.6 * (1 - f)); self.o.pose(0.1, -3.9 * (1 - u), (0.25 + 0.55 * u, 0.25 + 0.55 * u * abs(math.sin(t * 4))), (-0.6, -0.2), 0, 0, t, 0.8)
        for i, o in enumerate(self.fur): o.scale = (1, 1, 0.6 + 0.9 * abs(ring(t, k + 0.3, 2, 1.5)) + 0.2 * math.sin(t * 9 + i))
        self.look(t, (self.a, (-0.6, -4.8, 2.2), (-0.8, 0, 1.8)), (k, (0, -7.2, 2.4), (0, 0, 1.95)), (self.b, (0.2, -6.4, 2.3), (0.05, 0, 2.0)))
F.play([Fright, Root, Cat, Button, Old])
