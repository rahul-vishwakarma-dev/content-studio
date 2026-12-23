"""Kabhi Socha? 3D: a road stud cut open: glass, a mirror, rubber that wipes itself. No bulb."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../studio/cutaway3d'))
from props import *
F = Film(__file__); w = F.w

def beam(parent=None, n=1): return Tube([(0, 0, 0), (0, 0, 0.1)], 0.05, mat('#FFE9A0', 0.3, emit=5), parent, False)
class Road(Shot):
    lines = (0, 1)
    def __init__(self):
        reset('#1A2458', '#05070F', 0.16); box((9, 90, 0.2), (0, 40, -0.1), mat('#23283A', 0.75, coat=0.1), 0); [box((40, 90, 0.18), (s * 24.4, 40, -0.16), mat('#123A2A', 0.9, coat=0), 0) for s in (-1, 1)]; [box((0.16, 90, 0.02), (s * 4.0, 40, 0.012), mat('#F4F7FA', 0.5), 0) for s in (-1, 1)]; [box((0.16, 2.2, 0.02), (0, 1.5 + 5 * i, 0.012), mat('#F4F7FA', 0.5), 0) for i in range(16)]
        self.s = []
        for i in range(16):
            e = empty((0, 4.1 + 5 * i, 0)); box((0.5, 0.5, 0.09), (0, 0, 0.04), mat('#5A6478', 0.4, 0.6), 0.03, e); box((0.3, 0.3, 0.12), (0, 0, 0.12), mat('#F4F7FA', 0.5), 0.04, e); g = move(empty((0, -0.16, 0.13), e)); [ball(0.055, (s * 0.075, 0, 0), mat('#FFF3B0', 0.2, emit=22), g, seg=12) for s in (-1, 1)]; self.s.append(g)
        self.moon = ball(1.4, (-5, 70, 21), mat('#FFF8E0', 0.4, emit=2)); self.l = [area((x, -6, 1.6), (x * 0.4, 14, 0), 900, 0.6, '#FFE9B8') for x in (-1.0, 1.0)]; [move(o) for o in self.l]; self.bulb = empty(); B = mat('#FFF2C0', 0.1, coat=1, emit=1.6); ball(0.42, (0, 0, 0.3), B, self.bulb); cyl(0.2, 0.36, (0, 0, -0.2), steel(), self.bulb); self.x = [move(box((1.5, 0.1, 0.16), (0, -0.5, 0.15), mat('#FF2A3A', 0.3, emit=1.5), 0.03, self.bulb, (0, s * 0.78, 0))) for s in (-1, 1)]; self.cam = camera(50)
    def pose(self, t):
        z = 5.5 * t if t < self.F.cut[1] or self.lines[0] else 5.5 * self.F.cut[1] + 1.2 * (t - self.F.cut[1]); q = w(0, 'बल्ब'); y = z % 5.0
        for i, g in enumerate(self.s): show(g, clamp(1.6 - 0.055 * (5 * i + 4 - y)) * (0.92 + 0.08 * math.sin(t * 9 + i)) * (1.25))
        k = spring(t, q, 2.2, 6) if self.lines[0] == 0 else 0; self.bulb.location = (0, y + 1.6, 2.5); show(self.bulb, k); [show(o, spring(t, self.F.cut[1] + 0.25, 2.4, 7)) for o in self.x]
        for l, x in zip(self.l, (-1, 1)): aim(l, (x, y - 6.0, 1.6), (x * 0.4, y + 14, 0))
        aim(self.cam, (0.75, y - 4.2, 1.55), (0.05, y + 4.0, 0.85))

class Stud(Shot):
    lines = (2, 5)
    def __init__(self):
        reset('#2C56D8', '#0D1540', 0.6); A = mat('#2B3042', 0.85, coat=0); box((14, 5, 2.2), (0, 2.4, -1.55), A, 0); [box((6, 2.6, 2.2), (s * 4.55, -0.6, -1.55), A, 0.02) for s in (-1, 1)]; I = mat('#8E9AAC', 0.35, 0.8); self.h = empty(); box((3.1, 1.2, 0.2), (0, 0.5, -1.15), I, 0.05, self.h); [box((0.28, 1.2, 1.35), (s * 1.42, 0.5, -0.5), I, 0.06, self.h) for s in (-1, 1)]
        r = self.r = empty(); W, WC = mat('#F4F7FA', 0.55), mat('#DCE4EE', 0.6); slab([(-1.25, -1.0), (-1.25, -0.2), (-0.95, 0.35), (-0.5, 0.62), (0.5, 0.62), (0.95, 0.35), (1.25, -0.2), (1.25, -1.0)], 1.0, (0, 0.5, 0), W, 0.08, r, 4)
        G = mat('#8FE3FF', 0.04, coat=1.0, alpha=0.6)
        for s in (-1, 1): cyl(0.27, 1.0, (s * 0.62, -0.08, 0.17), G, r, 'X', 0.1); ball(0.27, (s * 1.12, -0.08, 0.17), G, r, (0.8, 1, 1)); cyl(0.29, 0.1, (s * 0.1, -0.08, 0.17), mat('#FFFFFF', 0.04, 1.0, 0.0), r, 'X')
        self.eye = [empty((s * 1.22, -0.1, 0.17), r) for s in (-1, 1)]; [ball(0.2, (0, 0, 0), mat('#FFF3B0', 0.2, emit=6), e, (0.5, 1, 1)) for e in self.eye]
        self.ray = [arrow(mat('#FFE23A' if i < 2 else '#7ED957', 0.3, emit=4), r=0.04) for i in range(4)]; self.dirt = Dots(26, 0.09, mat('#6B4A2A', 0.9, coat=0), r, seg=10); self.wip = [move(box((0.12, 0.8, 0.5), (0, 0, 0), mat('#E0202A', 0.5), 0.03)) for _ in (0, 1)]; w_ = self.wh = empty(); lathe([(1.5, -0.7), (1.95, -0.62), (2.05, -0.4), (2.05, 0.4), (1.95, 0.62), (1.5, 0.7)], (0, 0, 0), mat('#15161F', 0.7), w_, 'Y', 64); cyl(1.5, 1.2, (0, 0, 0), steel(), w_, 'Y'); [cyl(0.24, 1.3, (0.9 * math.cos(a), 0, 0.9 * math.sin(a)), mat('#2B3150', 0.5), w_, 'Y') for a in (i * PI * 2 / 5 for i in range(5))]; [box((0.24, 1.3, 0.14), (2.03 * math.cos(a), 0, 2.03 * math.sin(a)), mat('#15161F', 0.8), 0.03, w_, (0, -a + PI / 2, 0)) for a in (i * PI / 11 for i in range(22))]
        self.p = Person(None, 0, 1.2, 1.7, skin='#E2A980', top='#7A5230', legs='#3A3F55', hair='#5A3420', hat='#3A2B1A'); self.cam = camera(50); studio((0, 0, 0), 0.95)
    def pose(self, t):
        c = self.F.cut; ct, g, m, inn, out_, sq, wp = w(2, 'काटो'), w(2, 'काँच'), w(2, 'शीशा'), c[3] + 0.6, w(3, 'लौट'), w(4, 'दबकर'), w(4, 'पोंछ'); roll = ease(t, c[4], c[4] + 0.15); x = lerp(5.6, -5.6, clamp((t - c[4] - 0.1) / (w(4, 'खुद') + 0.7 - c[4]))) if c[4] <= t < c[5] else 60; self.wh.location = (x, 0.4, 2.62); self.wh.rotation_euler = (0, x / 2.05, 0)
        dn = max(0, 1 - abs(x) / 1.7) if x < 50 else 0; dn = dn * dn * (3 - 2 * dn); self.r.location = (0, 0, -0.62 * dn); self.r.scale = (1 + 0.05 * dn, 1, 1 - 0.1 * dn); clean = ease(-x, -0.3, 1.4) if x < 50 else (0 if t < c[4] else 1)
        for i in range(26): s = 1 if i % 2 else -1; r = self.dirt.r[i]; on = c[4] - 0.05 <= t < c[5]; self.dirt.put(i, (s * (1.12 + 0.24 * r[0]), -0.32, 0.17 + 0.5 * (r[1] - 0.5)) if on else None, (0.6 + r[2]) * (1 - clean))
        for o, s in zip(self.wip, (-1, 1)): o.location = (s * 1.32, 0.0, -0.32); show(o, 1 if c[4] - 0.05 <= t < c[5] else 0)
        shine = ease(t, out_ - 0.2, out_ + 0.1) * (t < c[4]) + clean * (t >= wp); [show(e, 0.01 + shine * (1 + 0.1 * math.sin(t * 12))) for e in self.eye]
        for i, a in enumerate(self.ray): s = -1; z = 0.05 * (i % 2); k = clamp((t - inn) / 0.6) if i < 2 else clamp((t - out_ + 0.25) / 0.5); on = c[3] <= t < c[4]; p = [(-3.4, -0.45, 0.65 + z), (-1.2, -0.42, 0.24 + z), (-0.2, -0.42, 0.14 + z)]; q = [(-0.2, -0.45, 0.10 + z), (-1.2, -0.45, 0.10 + z), (-3.4, -0.48, 0.42 + z)]; a.set(p if i < 2 else q, k if on else 0)
        last = t >= c[5]; self.p.e.scale = (1.7,) * 3 if last else (0.001,) * 3; self.p.pose(0, 0, (0.85, 0.85), (0, -0.2), 0, 0.05 * math.sin(t * 3), t, 1)
        if last: self.r.location = (0, -0.25, 1.95); self.r.scale = (0.5,) * 3; self.p.base = Vector((0, 0.7, -0.35)); [show(e, 1.2) for e in self.eye]
        self.look(t, (c[2], (1.4, -8.6, 2.6), (0, 0, 0)), (ct + 0.4, (0.3, -6.4, 1.0), (0, 0, -0.05)), (m, (-0.4, -4.6, 0.7), (-0.3, 0, 0.05)), (c[3], (-0.5, -5.4, 0.7), (-0.5, 0, 0.1)), (c[4], (-0.6, -5.9, 0.7), (-0.6, 0, 0.1)), (c[4], (0.4, -9.4, 1.6), (0, 0, 0.75)), (wp, (0.1, -7.6, 1.2), (0, 0, 0.4)), (c[5], (0, -5.6, 0.9), (0, 0, 0.1)), (c[5], (0.4, -7.0, 2.2), (0, 0.5, 1.2)), (self.b, (0, -6.2, 2.0), (0, 0.5, 1.25)), shake=0.7 * dn)

class Again(Road): lines = (6, 6)
F.play([Road, Stud, Again])
