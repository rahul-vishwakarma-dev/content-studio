"""Kabhi Socha? 3D: the six needles of a mosquito, its saliva and the itch."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

class Mosquito:
    """Side view, head to the left, proboscis pointing down from the head. About 3 long. needles(k) opens the sheath."""
    def __init__(self, parent=None):
        e = self.e = empty((0, 0, 0), parent); K, S, R = mat('#2A2F4A', 0.35, coat=0.6), mat('#E9EDF5', 0.4), mat('#E0202A', 0.25, coat=0.7)
        ball(0.42, (0, 0, 0), K, e, (1.15, 0.9, 1.0)); h = self.h = empty((-0.62, 0, -0.12), e); ball(0.27, (0, 0, 0), K, h)
        for s in (-1, 1): ball(0.17, (-0.1, s * 0.15, 0.06), mat('#19B58E', 0.12, coat=1.0), h); Tube([(-0.2, s * 0.06, 0.12), (-0.45, s * 0.16, 0.25), (-0.7, s * 0.22, 0.12)], 0.02, K, h)
        for i in range(7): r = 0.26 * (1 - 0.06 * i); x = 0.42 + i * 0.25; ball(r, (x, 0, -0.10 - 0.05 * i), K if i % 2 else S, e, (0.72, 1, 1), 24)
        self.belly = move(ball(0.3, (1.05, 0, -0.2), R, e, (1.9, 1, 1)))
        self.legs = [Tube([(-0.1 + 0.18 * i, s * 0.25, -0.2), (-0.5 + 0.55 * i, s * 0.75, 0.55), (-0.75 + 0.85 * i, s * 1.0, -0.6), (-1.0 + 1.15 * i, s * 1.15, -1.75)], 0.03, K, e) for i in range(3) for s in (-1, 1)]
        self.wings = [empty((0.05, s * 0.12, 0.3), e) for s in (-1, 1)]
        for q, s in zip(self.wings, (-1, 1)): slab([(0, 0), (0.7, 0.28), (1.7, 0.3), (2.1, 0.05), (1.6, -0.18), (0.6, -0.14)], 0.02, (0, 0, 0), mat('#CFE6FF', 0.15, coat=1.0, alpha=0.5), 0.005, q)
        self.sheath = Tube([(-0.15, 0, -0.1), (-0.3, 0, -0.8), (-0.32, 0, -1.6)], 0.055, K, h)
    def pose(self, t, fly=1.0, full=0.0):
        for q, s in zip(self.wings, (-1, 1)): q.rotation_euler = (s * (0.5 + fly * 0.75 * math.sin(t * 95)), -0.25, s * 0.35)
        self.belly.scale = (1.7 + 0.5 * full, 0.6 + 0.75 * full, 0.6 + 0.75 * full)

COL = ['#FFC928', '#FF5A36', '#12B5B0', '#E8368F', '#7ED957', '#5AA9FF']
class Hook(Shot):
    lines = (0, 0)
    def __init__(self):
        reset('#FF5A36', '#8A1240', 0.6); Skin(9, 5); self.m = Mosquito(); h = self.m.h; self.n = [Tube([(-0.15, 0, -0.1), (-0.3, 0, -0.8)], 0.028, mat(c, 0.25, coat=0.8, emit=0.35), h) for c in COL]; self.m.sheath.o.hide_render = False
        self.cam = camera(50); studio((0, 0, 1), 0.9)
    def pose(self, t):
        p = w(0, 'छह'); k = spring(t, p - 0.08, 2.4, 6); e = self.m.e; e.location = (0.75, 0, 3.0 + 0.08 * math.sin(t * 7)); self.m.pose(t, 1); e.rotation_euler = (0, 0.06 * math.sin(t * 5), -0.25)
        self.m.sheath.set([(-0.15, 0, -0.1), (-0.3 + 0.55 * k, 0, -0.8), (-0.32 + 1.0 * k, 0, -1.25 - 0.35 * (1 - k))])
        for i, n in enumerate(self.n): s = (i - 2.5) * 0.21 * k; n.set([(-0.17, 0, -0.1), (-0.3 + s * 0.35, 0, -0.75), (-0.32 + s * 1.25, -0.05, -1.65 - 0.12 * k)])
        self.look(t, (0, (0.9, -8.6, 2.6), (0.65, 0, 2.4)), (p, (0.3, -6.6, 2.2), (0.35, 0, 2.2)), (self.b, (0.2, -6.0, 2.0), (0.3, 0, 2.1)))

class Smell(Shot):
    lines = (1, 1)
    def __init__(self):
        reset('#26308F', '#080B2A', 0.32); room('#2A3A9E', '#3A2A7A', 0, 3.2, '#5A6BE0'); box((5.2, 2.4, 0.6), (1.2, 0.8, 0.5), mat('#7A3FA0', 0.6), 0.2); ball(0.62, (0.3, 0.2, 1.05), mat(CREAM, 0.6), None, (1.4, 1, 0.45)); box((3.4, 2.2, 0.55), (2.6, 0.8, 0.95), mat('#12B5B0', 0.65), 0.25)
        self.p = Person(None, 0.45, 0.1, 1.45, top='#12B5B0'); self.p.e.rotation_euler = (0, PI / 2, 0); self.g = Dots(26, 0.13, mat('#9FE8FF', 0.6, coat=0, emit=0.9, alpha=0.55)); self.m = Mosquito(); self.moon = area((-4, -3, 6), (0, 0, 1), 300, 2.5, '#9FC0FF'); area((3, -6, 3), (0, 0, 1), 160, 3, '#FFD0A0'); self.cam = camera(50)
    def pose(self, t):
        p = self.p; p.pose(0, 0, (0, 0), (0, 0), 0, 0, 0.5); p.e.location = (2.2, 0.1, 1.4); p.e.rotation_euler = (0, -PI / 2, 0); a, b = self.a, self.b; k = ease(t, a, b); [setattr(o, 'scale', (1.1, 0.5, 0.12)) for o in p.eyes]; [setattr(o, 'scale', (0.001,) * 3) for o in p.pupils]
        for i in range(26): r = self.g.r[i]; q = (t * 0.4 + i / 26) % 1; self.g.put(i, (0.15 - 2.2 * q + 0.2 * math.sin(6 * q + i), -0.6 - 0.8 * q, 1.45 + 2.0 * q + 0.35 * (r[0] - 0.5)), (0.5 + 1.3 * q) * math.sin(PI * min(1, q * 1.1)))
        e = self.m.e; x = lerp(-3.4, -0.6, k); e.location = (x, -0.9, 3.9 - 1.1 * k + 0.18 * math.sin(t * 6)); e.scale = (0.5,) * 3; e.rotation_euler = (0, 0.25, PI + 0.3); self.m.pose(t, 1)
        self.look(t, (a, (0.5, -10.0, 3.2), (0.2, 0, 2.3)), (b, (0.3, -8.4, 2.8), (0.35, 0, 2.15)))

class Bite(Shot):
    lines = (2, 4)
    def __init__(self):
        reset('#2C56D8', '#0D1540', 0.55); Skin(6, 1.6); self.m = Mosquito(); self.m.e.scale = (1.15,) * 3; self.sheath = Tube([(0, 0, 0)] * 4, 0.08, mat('#2A2F4A', 0.35, coat=0.6)); self.m.sheath.o.hide_render = True
        self.n = [Tube([(0, 0, 0)] * 3, 0.036, mat(c, 0.25, coat=0.8, emit=0.35)) for c in COL]; self.s = Dots(34, 0.06, mat('#7ED957', 0.15, coat=1, emit=0.7), seg=12); self.b_ = Dots(16, 0.05, mat('#FF2A3A', 0.2, coat=1, emit=0.3), seg=12)
        self.bump = move(ball(0.7, (0, 0, 0), mat('#FF6A5A', 0.4, coat=0.4))); self.wave = [move(hoop((0, -0.86, -0.5), mat('#FF3A2A', 0.4, emit=2.0), None, 'Y')) for _ in range(3)]; self.cam = camera(50); studio((0, 0, 0), 0.8)
    def pose(self, t):
        c = self.F.cut; land, down, sal, itch = c[2] + 0.35, w(2, 'उतरती') - 0.3, w(3, 'लार'), w(4, 'खुजली'); y = -0.86; dn = ease(t, down, down + 0.8); fly = 1 - ease(t, land - 0.1, land); up = ease(t, c[4] + 0.1, c[4] + 0.9); dn *= 1 - ease(t, c[4], c[4] + 0.25)
        e = self.m.e; e.location = (0.95 + 2.5 * up, y + 0.1, 2.12 + 1.4 * (1 - ease(t, self.a, land)) + 3.5 * up - 0.22 * dn); e.rotation_euler = (0, 0.12, 0); self.m.pose(t, max(fly, up), ease(t, w(3, 'खून'), c[4]))
        hx, hz = e.location.x - 0.9, e.location.z - 0.32; tip = lerp(max(0.02, hz - 1.55), 0.02, ease(t, land - 0.2, land)) if up == 0 else hz - 1.5; bend = 0.5 * dn
        self.sheath.set([(hx, y, hz), (hx + bend * 0.7, y, lerp(hz, tip, 0.35)), (hx + bend, y, lerp(hz, tip, 0.7)), (hx - 0.02, y, tip)])
        for i, n in enumerate(self.n):
            s = (i - 2.5) * 0.1; ti = tip - (1.55 + 0.12 * (i % 3)) * dn; n.o.hide_render = dn < 0.02; n.set([(hx + s * 0.12, y - 0.03, hz), (hx + s * 0.35, y - 0.05, tip + 0.1), (hx + s * (0.4 + 1.2 * dn), y - 0.03, ti)])
        x0, z0 = hx + 0.05 * 1.6, tip - 1.6
        for i in range(34):
            r = self.s.r[i]; q = t - sal - i * 0.055; on = q > 0; sp = min(1, max(0, q) / 1.2); a = r[0] * 6.28; self.s.put(i, (x0 + 1.5 * sp * r[1] * math.cos(a) * 1.3, y - 0.06, -1.6 + 0.75 * sp * r[1] * math.sin(a) - 0.1 * sp) if on and sp > 0 else None, (0.7 + 0.8 * r[2]) * min(1, q * 5) * (1 - 0.5 * ease(t, itch, itch + 1)))
        for i in range(16): q = (t * 1.3 + i / 16) % 1; on = dn > 0.95 and t > w(3, 'खून') - 0.3; self.b_.put(i, (hx + 0.02 - 0.04 * (1 - q), y - 0.1, lerp(-1.75, hz, q)) if on else None, 1)
        k = spring(t, itch - 0.15, 2, 5); self.bump.location = (0.05, 0, -0.1); self.bump.scale = (1.35, 1.0, 0.02 + 0.55 * max(0, k))
        for i, o in enumerate(self.wave): q = ((t - itch) * 0.9 + i / 3) % 1; o.scale = (0.3 + 1.5 * q,) * 3 if t > itch else (0.001,) * 3; o.location = (0.05, -0.88, -0.75)
        self.look(t, (c[2], (0.9, -9.4, 2.2), (0.6, 0, 1.3)), (down, (0.2, -6.6, 1.1), (0.1, 0, 0.35)), (down + 1, (0, -5.2, -0.2), (0.05, 0, -0.5)), (c[4], (0, -4.9, -0.5), (0.05, 0, -0.75)), (c[4] + 0.6, (0, -5.8, 0.4), (0.05, 0, -0.2)), shake=0.4 * math.exp(-3 * max(0, t - itch)) * (t > itch))

class Female(Shot):
    lines = (5, 6)
    def __init__(self):
        reset('#12B5B0', '#0A3F63', 0.6); box((20, 8, 0.3), (0, 2, -0.15), mat('#2EA8FF', 0.08, coat=1.0), 0); self.f, self.m = Mosquito(), Mosquito(); L = mat('#21B35B', 0.4, coat=0.4)
        for x, y in ((-1.2, 1.6), (1.7, 2.2)): cyl(0.95, 0.06, (x, y, 0.05), L)
        self.eggs = [move(lathe(smooth_pts([(0.0, -0.17), (0.075, -0.1), (0.08, 0.06), (0.0, 0.18)], 4), (0, 0, -9), mat('#FFF3DC', 0.3, coat=0.6), seg=16)) for _ in range(14)]
        self.fl = empty((1.05, 0.1, 0)); Tube([(0, 0, 0), (0.05, 0, 0.8), (0, 0, 1.6)], 0.05, L, self.fl); ball(0.2, (0, -0.06, 1.65), mat(YEL, 0.4), self.fl)
        for i in range(7): a = i * 0.9; ball(0.2, (0.33 * math.cos(a), 0, 1.65 + 0.33 * math.sin(a)), mat('#FF7AC0', 0.4, coat=0.4), self.fl, (1, 0.35, 1))
        self.nose = [Tube([(-0.15, 0, -0.1), (-0.3, 0, -0.8), (-0.3, 0, -1.2)], 0.05, mat('#2A2F4A', 0.35), m.h) for m in ()]; self.cam = camera(50); studio((0, 0, 1.5), 0.9)
    def pose(self, t):
        c = self.F.cut; n, eg = w(5, 'नर') - 0.15, w(5, 'अंडों'); k = ease(t, n, n + 0.4); last = t >= c[6]
        f, m = self.f.e, self.m.e; f.scale = m.scale = (0.78,) * 3; f.location = ((0.1 - 1.0 * k) if not last else -0.2, -0.2, 2.25 + 0.1 * math.sin(t * 6)); f.rotation_euler = (0, 0, 0.0); self.f.pose(t, 1, 1)
        m.location = (lerp(4, 0.95 + 0.72, k), 0.0, 2.9 + 0.05 * math.sin(t * 7)) if not last else (9, 0, 0); self.m.pose(t, 1, 0); self.fl.location = (lerp(4, 1.05, k), 0, 0) if not last else (9, 0, 0)
        for i, o in enumerate(self.eggs): q = max(0, t - eg - i * 0.04); o.location = (-0.75 + 0.17 * (i % 7) - 0.0, -0.6 + 0.17 * (i // 7), max(0.17, 2 - 6 * q * q)) if q > 0 else (0, 0, -9)
        if last: s = t - c[6]; self.look(t, (c[6], (0.6, -7.0, 2.3), (0.15, 0, 2.0)), (self.b, (0, -6.0, 2.0), (0.1, 0, 1.95)))
        else: self.look(t, (c[5], (0, -6.8, 2.2), (0.2, 0, 1.5)), (n, (0.1, -7.0, 2.0), (0.2, 0, 1.5)), (n + 0.6, (0.3, -10.4, 2.8), (0.45, 0, 1.75)))

F.play([Hook, Smell, Bite, Female])
