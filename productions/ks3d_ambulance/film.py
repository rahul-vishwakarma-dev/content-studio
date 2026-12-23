"""Kabhi Socha? 3D: mirror writing: the van, the driver, the mirror that turns it round, the road that opens."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

def van(parent=None, mirrored=True):
    c = Car(parent, '#F4F7FA', van=True); e = c.e; box((1.97, 3.4, 0.2), (0, 0.6, 1.02), mat('#E8362A', 0.35, coat=0.6), 0.02, e); g = empty((0, -2.54, 1.02), e); g.scale = (-1 if mirrored else 1, 1, 1); text('AMBULANCE', 0.262, (0, 0, 0), mat('#E0202A', 0.35, emit=0.3), g, 0.012); c.txt = g; [box((0.5, 0.05, 0.16), (0, -2.54, 0.0), mat('#E0202A', 0.4), 0.02, empty((0, 0, 0), e)) for _ in ()]
    c.sir = [move(box((0.5, 0.4, 0.24), (s * 0.45, -1.2, 2.32), mat(cl, 0.15, coat=1.0, emit=1.3 + 0.001 * s), 0.08, e)) for s, cl in ((-1, '#FF2A3A'), (1, '#2E7BFF'))]; [box(z, (0, 2.42, 1.4), mat('#21B35B', 0.4), 0.02, e) for z in ((0.7, 0.04, 0.22), (0.22, 0.04, 0.7))]; return c
def flash(c, t):
    for i, o in enumerate(c.sir): show(o, 1.0 + 0.22 * max(0, math.sin(t * 14 + PI * i)))
def road(y0=0, L=80, w_=3.4):
    box((60, L, 0.3), (0, y0, -0.2), mat('#4FB84A', 0.85, coat=0), 0); box((2 * w_, L, 0.3), (0, y0, -0.15), mat('#3A3F52', 0.85, coat=0), 0); [box((0.14, L, 0.02), (s * (w_ - 0.25), y0, 0.012), mat('#FFFFFF', 0.6), 0) for s in (-1, 1)]; return [move(box((0.16, 1.4, 0.02), (0, i * 3.0 - 18, 0.012), mat('#FFFFFF', 0.6), 0)) for i in range(16)]
class Front(Shot):
    lines = (0, 0)
    def __init__(self): reset('#5AC8F5', '#BDE8FF', 0.7); self.d = road(10); self.v = van(); self.l = [bulb_light((s * 1.4, -3.2, 2.6), 1, c, 0.3) for s, c in ((-1, '#FF3A4A'), (1, '#3A7BFF'))]; self.q = [move(text('?', 1.0, (x, -1.9, z), mat('#FFC928', 0.3, emit=0.9), None, 0.08)) for x, z in ((-1.0, 3.1), (0.0, 3.4), (1.0, 3.1))]; self.cam = camera(50); studio((0, -1, 1.4), 1.1)
    def pose(self, t):
        s = ease(t, 0, 0.8); end = self.lines[0] == 6; self.v.e.location = (0, lerp(9, 0, s) if not end else 0, 0.02 * abs(math.sin(t * 16))); self.v.drive(-t * 5); flash(self.v, t); g = w(0, 'गलती') if not end else 1e9
        for i, l in enumerate(self.l): l.data.energy = 45 * max(0, math.sin(t * 14 + PI * i)) + 0.01
        for i, o in enumerate(self.q): show(o, spring(t, g + 0.1 * i, 2.4, 6) if t > g else 0)
        for i, o in enumerate(self.d): o.location.y = (i * 3.0 + 9 * t) % 48 - 18
        self.look(t, (self.a, (0.8, -11.0, 2.2), (0, -1, 1.3)), (self.a + 1.0, (0.3, -8.6, 1.7), (0, -1, 1.3)), (self.b, (0, -7.6, 1.5), (0, -1.5, 1.45)))

class Behind(Shot):
    lines = (1, 1)
    def __init__(self): reset('#5AC8F5', '#BDE8FF', 0.7); self.d = road(10); self.v = van(); self.c = Car(None, '#FFC21A'); self.ar = arrow(mat('#FF2A3A', 0.3, emit=1.0), None, 0.09); self.cam = camera(50); studio((0, -2, 1.4), 1.2)
    def pose(self, t):
        k = w(1, 'आगे'); self.v.e.location = (0.35, 3.4, 0.02 * abs(math.sin(t * 16))); flash(self.v, t); self.c.e.location = (-0.45, -2.6, 0.02 * abs(math.sin(t * 13))); self.c.drive(-t * 5); self.v.drive(-t * 5); self.ar.set([(-0.45, -2.4, 4.1 + 0.15 * math.sin(t * 7)), (-0.45, -2.4, 2.35 + 0.15 * math.sin(t * 7))], ease(t, k, k + 0.3))
        for i, o in enumerate(self.d): o.location.y = (i * 3.0 + 9 * t) % 48 - 18
        self.look(t, (self.a, (0.8, -11.5, 4.4), (0, 0, 1.6)), (k, (0.4, -11.0, 3.8), (0, -1, 1.5)), (self.b, (-0.2, -10.0, 3.0), (-0.3, -2, 1.4)))

class Mirror(Shot):
    lines = (2, 3)
    def __init__(self):
        reset('#5AC8F5', '#3A6A9A', 0.6); self.p = Person(None, 0, 1.0, 2.0, skin='#D99A6B', top='#2E7BEB', style='uncle'); box((3.4, 0.3, 1.1), (0, 0.1, 0.4), mat('#2B3150', 0.6), 0.15); self.wh = move(hoop((0, -0.15, 1.35), mat('#15161F', 0.4, coat=0.5), None, 'Y', 0.62, 0.07)); K = mat('#20243A', 0.35, coat=0.7); box((6, 0.3, 0.4), (0, 0, 4.85), K, 0.1); [box((0.35, 0.3, 6), (s * 2.3, 0.1, 2.6), K, 0.1, None, (0, s * -0.12, 0)) for s in (-1, 1)]
        self.mi = empty((0, -0.6, 3.75)); box((3.1, 0.16, 1.3), (0, 0, 0), K, 0.14, self.mi); self.glass = box((2.85, 0.03, 1.08), (0, -0.085, 0), mat('#BFE4FA', 0.12, coat=1, emit=0.25), 0.08, self.mi); cyl(0.05, 0.6, (0, 0.05, 0.85), K, self.mi)
        self.v = van(self.mi, False); self.v.e.scale = (0.36, 0.05, 0.36); self.v.e.location = (0, -0.24, -0.5); self.big = van(None, True); self.big.e.location = (40, 0, 0); self.t1, self.t2 = empty((0, 0, 0)), empty((0, 0, 0)); R = mat('#E0202A', 0.35, emit=0.4); g = empty((0, 0, 0), self.t1); g.scale = (-1, 1, 1); box((2.9, 0.06, 0.75), (0, 0.05, 0), mat('#FFFFFF', 0.5), 0.06, self.t1); text('AMBULANCE', 0.4, (0, -0.02, 0), R, g, 0.02); box((2.9, 0.06, 0.75), (0, 0.05, 0), mat('#D8F2FF', 0.3), 0.06, self.t2); text('AMBULANCE', 0.4, (0, -0.02, 0), R, self.t2, 0.02); self.ar = arrow(mat('#FFC928', 0.3, emit=1.0), None, 0.07); self.cam = camera(50); studio((0, 0, 2.6), 0.95)
    def pose(self, t):
        c = self.F.cut[3]; s = w(2, 'शीशे'); f = w(3, 'पलट'); r = w(3, 'सीधा'); u = ease(t, s - 0.3, s); self.p.pose(0.15, 0, (0.45, 0.45), (0.6 * math.sin(t * 5) * (1 - u), 0.9 * u), 0, 0.12 * math.sin(t * 4) * (1 - u), t); flash(self.v, t); self.v.e.scale = (0.3 + 0.08 * ease(t, self.a, self.b), 0.05, 0.3 + 0.08 * ease(t, self.a, self.b)); self.wh.rotation_euler = (PI / 2, 0.15 * math.sin(t * 3), 0)
        on = t >= c; self.t1.location = (0, -1.4, 2.2) if on else (0, 0, -30); k = ease(t, f - 0.1, f + 0.5); self.t2.location = (0, -1.4, 2.82) if on and k > 0.02 else (0, 0, -30); self.t2.scale = (0.72 * (max(0.02, abs(math.cos(PI * (1 - k)))) if k < 1 else 1 + 0.08 * ring(t, r, 3, 5)), 0.72, 0.72); show(self.t1, 0.72 * spring(t, c + 0.1, 2.3, 7) if on else 0); self.ar.set([(0.95, -1.6, 2.2), (1.12, -1.6, 2.5), (0.95, -1.6, 2.8)], ease(t, f - 0.3, f + 0.2) if on else 0)
        self.look(t, (self.a, (0.4, -8.2, 2.8), (0, 0, 2.7)), (s, (0.1, -7.2, 3.2), (0, 0, 3.0)), (c, (0, -4.6, 3.7), (0, 0, 3.6)), (f, (0, -6.6, 3.0), (0, 0, 2.9)), (self.b, (0, -5.9, 3.0), (0, 0, 2.95)))

class Clear(Shot):
    lines = (4, 4)
    def __init__(self): reset('#5AC8F5', '#BDE8FF', 0.7); self.d = road(10); self.v = van(); self.c = [Car(None, c) for c in ('#FFC21A', '#2EA8FF', '#E8368F', '#21B35B')]; self.cam = camera(50); studio((0, -2, 2), 1.5)
    def pose(self, t):
        k = w(4, 'रास्ता'); u = ease(t, k - 0.5, k + 0.15); v = ease(t, k - 0.1, self.b + 0.3); self.v.e.location = (0, lerp(9, -5.0, v), 0.02 * abs(math.sin(t * 16))); flash(self.v, t); self.v.drive(-t * 8)
        for i, c in enumerate(self.c): s = -1 if i % 2 else 1; c.e.location = (s * lerp(0.75, 2.45, u), -3.6 + 2.3 * i, 0); c.e.rotation_euler = (0, 0, s * 0.35 * math.sin(PI * u)); c.drive(-t * 3)
        for i, o in enumerate(self.d): o.location.y = (i * 3.0 + 3 * t) % 48 - 18
        self.look(t, (self.a, (0.6, -10.5, 8.0), (0, 0, 0.6)), (self.b, (0.2, -11.0, 6.6), (0, -1.4, 0.7)))

class Walking(Shot):
    lines = (5, 5)
    def __init__(self):
        reset('#F2C46A', '#C4703A', 0.65); box((60, 50, 0.3), (0, -4, -0.15), mat('#D8A45A', 0.85, coat=0), 0); [ball(3, (x, 9, -1.6), mat('#B87A3A', 0.85, coat=0), None, (1.8, 0.6, 1)) for x in (-5, 1.5, 7)]; e = self.e = empty(); Wd, C = mat('#8A4B22', 0.6), mat('#FFF8E8', 0.7, coat=0); box((2.7, 1.3, 0.16), (0, 0, 0.85), Wd, 0.03, e); o = cyl(0.75, 2.6, (0, 0, 1.2), C, e, 'X', seg=40); [hoop((x, 0, 1.2), mat('#E8C08A', 0.6), e, 'X', 0.765, 0.025) for x in (-1.2, -0.4, 0.4, 1.2)]; [box(z, (0, -0.79, 1.35), mat('#21B35B', 0.4), 0.02, e) for z in ((0.62, 0.05, 0.2), (0.2, 0.05, 0.62))]; self.w = []
        for x in (-0.95, 0.95):
            g = empty((x, -0.78, 0.48), e); hoop((0, 0, 0), Wd, g, 'Y', 0.45, 0.055); cyl(0.09, 0.14, (0, 0, 0), Wd, g, 'Y'); [box((0.05, 0.05, 0.86), (0, 0, 0), Wd, 0.01, g, (0, a, 0)) for a in (0, PI / 3, 2 * PI / 3)]; self.w.append(g)
        self.h = Quad(None, 'cow', '#A8703F', 1.0); self.p = Person(None, 0.6, 0.0, 1.1, skin='#E2A980', top='#F4F7FA'); Tube([(-1.35, -0.4, 0.9), (-2.2, -0.35, 0.85)], 0.04, Wd, e); self.cam = camera(50); studio((0, 0, 1.2), 1.1)
    def pose(self, t):
        s = t - self.a; k = w(5, 'अस्पताल'); self.e.location = (0.7, 0, 0.03 * abs(math.sin(t * 7))); [setattr(g, 'rotation_euler', (0, -3.0 * s, 0)) for g in self.w]; self.h.e.location = (-1.55, 0.1, 0); self.h.pose(t * 0.6, 1, 0, 0.5, (-0.3, 0)); u = spring(t, k - 0.2, 2.2, 6) if t > k - 0.2 else 0; self.p.e.scale = (max(0.001, 1.1 * min(1.1, u)),) * 3; self.p.pose(0, 1.72, (0.3 + 0.4 * abs(math.sin(t * 5)), 0.2), (-0.2, 0), 0, 0, t, 0.9); self.look(t, (self.a, (0.4, -9.6, 2.0), (-0.1, 0, 1.3)), (self.b, (0, -8.6, 2.2), (0, 0, 1.6)))

class Last(Front): lines = (6, 6)
F.play([Front, Behind, Mirror, Clear, Walking, Last])
