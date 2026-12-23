"""Kabhi Socha? 3D: how a gecko holds on: hairs, split tips, and peeling a toe off."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

class Gecko:
    """Feet on z = 0, back up, head to -X. About 4 long."""
    def __init__(self, parent=None):
        e = self.e = empty((0, 0, 0), parent); G, D, Y = mat('#8BD450', 0.4, coat=0.5), mat('#F2772E', 0.4, coat=0.4), mat('#D9F29B', 0.45); self.G = G
        for i in range(9): u = i / 8; ball(0.3 + 0.13 * math.sin(PI * u), (-0.75 + 1.6 * u, 0, 0.42), G, e, (1, 1.05, 0.8), 24)
        ball(0.42, (-1.35, 0, 0.5), G, e, (1.35, 1, 0.72)); [ball(0.17, (-1.45, s * 0.33, 0.68), mat('#FFC928', 0.1, coat=1), e) for s in (-1, 1)]; [ball(0.09, (-1.52, s * 0.43, 0.72), mat('#14100E', 0.1), e, (0.5, 1, 1.4)) for s in (-1, 1)]
        for x, y in ((-0.5, 0.15), (-0.2, -0.18), (0.15, 0.16), (0.45, -0.14), (0.75, 0.08), (-1.2, 0.0)): ball(0.1, (x, y, 0.42 + 0.31), D, e, (1.2, 1, 0.45), 16)
        self.tail = Tube([(0.8, 0, 0.4), (1.5, 0, 0.3), (2.2, 0, 0.2), (2.8, 0, 0.1)], 0.17, G, e); self.leg = [(x, s, Tube([(0, 0, 0)] * 3, 0.12, G, e), empty((0, 0, 0), e)) for x in (-0.6, 0.6) for s in (-1, 1)]
        for x, s, l, f in self.leg:
            for a in (-70, -35, 0, 35, 70): b = math.radians(a) + (PI / 2 if s > 0 else -PI / 2); ball(0.09, (0.26 * math.cos(b), 0.26 * math.sin(b), 0.05), Y, f, (1.1, 1.1, 0.5), 14); Tube([(0, 0, 0.07), (0.24 * math.cos(b), 0.24 * math.sin(b), 0.06)], 0.045, G, f, False)
    def pose(self, t, run=1.0):
        self.tail.set([(0.8, 0, 0.4), (1.5, 0.25 * math.sin(t * 9) * run, 0.3), (2.2, 0.5 * math.sin(t * 9 - 1), 0.2), (2.8, 0.7 * math.sin(t * 9 - 2) * run, 0.1)])
        for i, (x, s, l, f) in enumerate(self.leg): ph = t * 14 + (0 if (x > 0) == (s > 0) else PI); dx = 0.3 * math.sin(ph) * run; up = 0.18 * max(0, math.cos(ph)) * run; p = (x * 1.15 + dx, s * 0.95, up); f.location = p; l.set([(x * 0.8, s * 0.25, 0.42), (x * 1.05 + dx * 0.4, s * 0.62, 0.5), (p[0], p[1], up + 0.08)])

class Ceiling(Shot):
    lines, wide = (0, 0), 1.55
    def __init__(self):
        reset('#12B5B0', '#0A4A6E', 0.6); box((24, 12, 0.3), (0, 2, 4.15), mat('#FFF3DC', 0.55), 0); box((24, 0.2, 12), (0, 4.5, -2), mat('#FF8A5A', 0.6), 0); box((24, 0.2, 0.4), (0, 4.3, 3.8), mat('#FFFFFF', 0.5), 0.04); self.g = Gecko(); self.g.e.rotation_euler = (PI, 0, 0); self.f = empty((1.9, 2, 2.3)); cyl(0.05, 1.8, (0, 0, 0.9), steel(), self.f); cyl(0.3, 0.25, (0, 0, 0), mat('#7A3F20', 0.4), self.f); self.bl = empty((0, 0, 0), self.f); [box((1.5, 0.3, 0.05), (0.95 * math.cos(a), 0.95 * math.sin(a), 0), mat('#8A4B22', 0.4), 0.03, self.bl, (0, 0, a)) for a in (0, PI * 2 / 3, PI * 4 / 3)]
        self.cam = camera(50); studio((0, 0, 1), 1.0); area((0, -4, -2), (0, 0, 4), 350, 4)
    def pose(self, t):
        s = w(0, 'गिरती') - 0.15; k = min(t, s); x = lerp(3.2, 0.05, clamp(k / s)); self.g.e.location = (x, -0.6, 4.0); self.g.pose(min(t, s) + 0.02 * max(0, t - s), 1 if t < s else 0.15); self.bl.rotation_euler = (0, 0, t * 9)
        self.look(t, (0, (0.4, -7.2, 0.9), (0.4, 0, 2.7)), (s, (0, -5.6, 1.1), (0, -0.4, 3.2)), (self.b, (-0.5, -4.3, 1.5), (-0.3, -0.5, 3.35)))

class Foot(Shot):
    lines = (1, 2)
    def __init__(self):
        reset('#FF5A8A', '#7A1E6A', 0.6); G, Y = mat('#8BD450', 0.4, coat=0.5), mat('#F5E6A8', 0.5); P = mat('#FFD9A8', 0.6); e = self.e = empty(); ball(0.75, (0, 0.2, -0.6), G, e, (1, 0.6, 1)); Tube([(0, 0.4, -0.8), (0.1, 0.9, -1.8), (0.3, 1.4, -3.2)], 0.5, G, e)
        for a in (-72, -36, 0, 36, 72):
            q = empty((0, 0, -0.6), e); q.rotation_euler = (0, math.radians(a), 0); slab([(-0.2, 0.4), (-0.3, 1.0), (-0.46, 1.6), (-0.36, 2.15), (0, 2.35), (0.36, 2.15), (0.46, 1.6), (0.3, 1.0), (0.2, 0.4)], 0.3, (0, 0.15, 0), G, 0.08, q)
            for i in range(9): z = 0.95 + i * 0.14; wd = 0.34 + 0.4 * math.sin(PI * clamp((z - 0.5) / 1.9)); box((wd, 0.08, 0.1), (0, -0.05, z), Y if i % 2 else P, 0.03, q)
        self.h = [Tube([(0, 0, 0), (0, 0, 0.1)], 0.012, mat('#FFF9E0', 0.4, emit=0.5)) for _ in range(90)]; rn = random.Random(5); self.hp = [(rn.uniform(-0.3, 0.3), 0.95 + (i % 9) * 0.14 - 0.6, rn.uniform(-0.04, 0.04)) for i in range(90)]; self.glue = [move(o) for o in (text('GLUE', 0.45, (0, 0, 0), mat('#FFFFFF', 0.4, emit=0.8)),)]; self.x = [move(box((2.2, 0.12, 0.2), (0, 0, 0), mat('#FF2A3A', 0.3, emit=1.2), 0.04)) for _ in (0, 1)]
        self.cam = camera(50); studio((0, 0, 0.5), 0.9)
    def pose(self, t):
        c = self.F.cut; g = w(1, 'गोंद'); k = spring(t, g, 2.4, 7) * (t < c[2]); self.glue[0].location = (0, -1.1, -0.95); show(self.glue[0], k)
        for o, s in zip(self.x, (-1, 1)): o.location = (0, -1.25, -0.95); o.rotation_euler = (0, s * 0.35, 0); show(o, spring(t, g + 0.35, 2.4, 7) * (t < c[2]))
        for i, (h, (x, z, y)) in enumerate(zip(self.h, self.hp)): L = 0.28 * ease(t, c[2] - 0.2, c[2] + 0.4); h.set([(x, -0.1, z + y), (x + 0.02, -0.1 - L * 0.7, z + y - 0.02), (x + 0.05 * math.sin(i), -0.1 - L, z + y + 0.05)])
        self.look(t, (c[1], (0.5, -8.2, 0.9), (0, 0, 0.45)), (g + 0.5, (0.1, -7.0, 0.6), (0, 0, 0.4)), (c[2], (0.1, -6.8, 0.7), (0, 0, 0.45)), (self.b, (0.75, -2.0, 1.55), (0.02, 0, 0.95)))

class Hairs(Shot):
    lines = (3, 5)
    def __init__(self):
        reset('#2C56D8', '#0D1540', 0.6); self.pad = empty(); P = mat('#FFD9A8', 0.5, coat=0.3); box((12, 2.6, 1.6), (0, 0.6, 3.1), P, 0.2, self.pad); H, T = mat('#F2A33A', 0.35, coat=0.5), mat('#FFF1C9', 0.35, coat=0.4, emit=0.25); self.H = []
        for i in range(15):
            y = (i % 3) * 0.55; x = (i // 3 - 2) * 1.05 + 0.3 * (i % 3); st = Tube([(0, 0, 0)] * 4, 0.1, H); br = [Tube([(0, 0, 0)] * 3, 0.03, T) for _ in range(9 if i % 3 == 0 else 5)]; tp = [move(ball(0.075, (0, 0, -9), T, None, (1.2, 0.8, 0.35), 12)) for _ in br]; self.H.append((x, y, st, br, tp))
        rn = random.Random(2); A = [mat('#12B5B0', 0.25, coat=0.9), mat('#2EA8FF', 0.25, coat=0.9)]; self.at = [ball(0.2, (-3 + 0.37 * i + 0.18 * (j % 2), j * 0.36, -1.95 - 0.3 * (j == 0) * 0), A[(i + j) % 2], seg=20) for i in range(17) for j in range(5)]; box((8, 2.4, 1.2), (0, 0.8, -2.65), A[0], 0.05)
        self.pull = [arrow(mat('#7ED957', 0.3, emit=2.5), r=0.035) for _ in range(6)]; self.cam = camera(50); studio((0, 0, 0), 0.9)
    def pose(self, t):
        c = self.F.cut; sp, near, pl, bend, off = w(3, 'सैकड़ों'), w(4, 'पास'), w(4, 'खींच'), w(5, 'मोड़ो'), w(5, 'छूट'); s = ease(t, sp - 0.35, sp + 0.3); dn = ease(t, c[4], near + 0.3); pe = ease(t, bend, off + 0.25); self.pad.location = (0, 0, -0.55 * dn); self.pad.rotation_euler = (0, -0.42 * pe, 0); self.pad.location.z += 1.5 * pe
        for i, (x, y, st, br, tp) in enumerate(self.H):
            lift = clamp(pe * 2.2 - (x + 2.6) / 5.2 * 1.0) * pe; z0 = 2.35 - 0.55 * dn + 1.5 * pe + 0.42 * pe * x; sway = 0.08 * math.sin(t * 2.5 + i) * (1 - dn); z1 = lerp(0.1, -0.75, dn) + 2.1 * lift; x1 = x + 0.35 + sway; st.set([(x, y, z0), (x + 0.05, y, lerp(z0, z1, 0.4)), (x + 0.22, y, lerp(z0, z1, 0.8)), (x1, y, z1)])
            for j, (b, o) in enumerate(zip(br, tp)): n = len(br); u = (j / (n - 1) - 0.5); L = 0.85 * s; p = (x1 + 0.9 * u * s, y - 0.12 * (j % 2), z1 - L * (1 - 0.25 * abs(u))); touch = dn * (1 - lift); p = (p[0], p[1], lerp(p[2], -1.72, touch * 0.95)); b.set([(x1, y, z1 + 0.05), (x1 + 0.35 * u * s, y, z1 - 0.35 * L), p]); o.location = p; show(o, max(0.02, s)); o.scale = (1.2 * s + 0.01, 0.8 * s + 0.01, 0.35 * s + 0.01)
        for i, a in enumerate(self.pull): q = ((t - pl) * 1.2 + i * 0.17) % 1; a.set([(-1.25 + 0.5 * i, -0.45, -1.0), (-1.25 + 0.5 * i, -0.45, -1.75)], min(1, q * 1.6) if pl - 0.1 < t < c[5] else 0)
        self.look(t, (c[3], (0.3, -6.2, 0.4), (0.1, 0, 0.55)), (sp + 0.3, (0.15, -4.5, -0.3), (0.2, 0, -0.1)), (c[4], (0.2, -5.0, -0.2), (0.1, 0, -0.2)), (near + 0.3, (0.1, -4.6, -0.9), (0.1, 0, -1.05)), (c[5], (0, -4.6, -0.8), (0.1, 0, -1.0)), (off + 0.2, (0, -7.2, 0.3), (0, 0, 0.1)), shake=0.8 * math.exp(-5 * max(0, t - off)) * (t > off))

class End(Ceiling):
    lines = (6, 6)
    def pose(self, t): self.g.e.location = (0.15, -0.6, 4.0); self.g.e.rotation_euler = (PI, 0, 0.3 * math.sin(t)); self.g.pose(t * 0.4, 0.2); self.bl.rotation_euler = (0, 0, t * 9); self.look(t, (self.a, (-0.6, -4.2, 1.4), (-0.3, -0.5, 3.3)), (self.b, (0.3, -5.8, 1.2), (0.1, -0.4, 3.2)))

F.play([Ceiling, Foot, Hairs, End])
