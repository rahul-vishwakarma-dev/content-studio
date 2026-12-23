"""Kabhi Socha? 3D sample: what if the lift's ropes snap? Seven shots; times come from voice/track.json.
Simplified on purpose: a real safety gear sits under the cab on both rails, and the governor rope reaches it through a linkage."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../studio/cutaway3d'))
from kit import *
import kit

TR = json.load(open(os.path.join(HERE, 'voice/track.json'), encoding='utf-8')); CUT = TR['cuts'] + [TR['frames'] / 30]
word = lambda l, w: TR['lines'][l]['words'][w][1]
FLOOR = 3.0


class Lift:
    """Cut-open shaft with the yellow cab. Cab floor is at z = self.cab.location.z; people ride inside."""
    def __init__(self, low=-9, high=4, people=True):
        reset('#1C3E9E', '#0B1030', 0.35)
        W, B, C, R = mat('#0FA3A8', 0.55), mat('#0B7F8C', 0.6), mat(CORAL, 0.4), steel()
        zlo, zhi = low * FLOOR, high * FLOOR; mid, h = (zlo + zhi) / 2, zhi - zlo
        box((3.0, 0.2, h), (0, 1.45, mid), W, 0.0)
        for s in (-1, 1):
            box((0.3, 2.6, h), (s * 1.62, 0.25, mid), B, 0.0); box((0.34, 0.06, h), (s * 1.62, -1.06, mid), C, 0.02)
            box((0.05, 0.16, h), (s * 1.3, 0.25, mid), R, 0.008); box((0.12, 0.04, h), (s * 1.38, 0.33, mid), R, 0.008)
        for n in range(low, high):
            z = n * FLOOR
            box((3.0, 0.12, 0.22), (0, 1.32, z - 0.11), mat(CREAM, 0.5), 0.03)
            box((1.34, 0.08, 2.2), (0, 1.33, z + 1.1), mat('#0A5563', 0.5), 0.02)
            for s in (-1, 1): box((0.6, 0.06, 2.08), (s * 0.305, 1.29, z + 1.06), mat('#F2A33A', 0.35), 0.02)
            cyl(0.2, 0.06, (0.95, 1.33, z + 1.75), mat(NAVY, 0.4), axis='Y'); text(str(n - low + 1), 0.3, (0.95, 1.285, z + 1.75), mat('#FFFFFF', 0.4, emit=1.5))
            for s in (-1, 1):
                box((0.05, 0.09, 1.1), (s * 1.44, -0.98, z + 1.5), mat('#FFF4D0', 0.4, emit=5.0), 0.02)
                box((3.0, 2.4, 0.26), (s * 3.27, 0.3, z - 0.13), mat('#28449C', 0.5), 0.03); box((3.0, 0.1, 0.3), (s * 3.27, -0.95, z - 0.13), C, 0.02)
        self.build_cab(people); self.cam = camera(50)
        self.lights = [area((-1.6, -5.5, 3.5), (0, 0, 1), 330, 2.2, '#FFF0D8'), area((3, -4.5, 0.5), (0, 0, 1), 170, 2.0, '#8FC0FF')]
        for o in self.lights: move(o)
        self.lbase = [o.location.copy() for o in self.lights]
    def build_cab(self, people):
        c = self.cab = empty(); Y, I, S = mat(YEL, 0.3, coat=0.6), mat(CREAM, 0.5), steel()
        box((2.2, 1.9, 0.16), (0, 0.15, -0.08), Y, 0.04, c); box((2.2, 1.9, 0.14), (0, 0.15, 2.37), Y, 0.04, c)
        box((2.06, 1.76, 0.03), (0, 0.15, 0.01), mat('#7A3FA0', 0.5), 0.01, c)
        box((2.1, 0.08, 2.3), (0, 1.02, 1.15), I, 0.02, c)
        for s in (-1, 1): box((0.09, 1.86, 2.3), (s * 1.05, 0.15, 1.15), Y, 0.03, c); box((0.02, 1.7, 2.2), (s * 0.995, 0.15, 1.15), I, 0.0, c)
        t = Tube([(-0.8, 0.9, 0.95), (0.8, 0.9, 0.95)], 0.025, S, c, smooth=False)
        box((0.24, 0.03, 0.62), (0.72, 0.97, 1.45), S, 0.02, c)
        for i in range(6): cyl(0.03, 0.03, (0.67 + 0.1 * (i % 2), 0.95, 1.27 + 0.16 * (i // 2)), mat(CORAL if i == 3 else '#FFFFFF', 0.3, emit=1.5), c, 'Y')
        box((1.3, 0.9, 0.03), (0, 0.1, 2.29), mat('#FFF7DE', 0.4, emit=6.0), 0.01, c)
        box((1.5, 0.2, 0.2), (0, 0.2, 2.66), mat(CORAL, 0.35), 0.03, c)            # beam the ropes hold
        for s in (-1, 1): box((0.12, 0.16, 0.5), (s * 0.62, 0.2, 2.5), mat(CORAL, 0.35), 0.02, c)
        self.rx = (-0.36, -0.12, 0.12, 0.36)
        for x in self.rx: cyl(0.06, 0.16, (x, 0.2, 2.82), mat('#FFFFFF', 0.3, 0.9), c); cyl(0.036, 0.1, (x, 0.2, 2.94), steel(), c)
        self.brakes = []                                                           # brake blocks on both rails
        for s in (-1, 1): self.brakes.append(move(box((0.16, 0.26, 0.34), (s * 1.17, 0.22, 2.62), mat(CORAL, 0.35, emit=0.25), 0.03, c)))
        rope = steel('#D5DAE2', 0.35); self.ropes = [Tube([(0, 0, 0)] * 4, 0.03, rope) for _ in self.rx]; self.tails = [Tube([(0, 0, 0)] * 4, 0.03, rope) for _ in self.rx]
        self.gold = Tube([(0, 0, 0)] * 4, 0.036, mat(YEL, 0.25, coat=0.6, emit=0.6)); self.gold.o.hide_render = True
        self.people = [Person(c, -0.56, 0.1, 1.08, top='#E8268A', style='bun').saree(), Person(c, 0.56, 0.15, 1.16, skin='#B97A4C', top='#2E7BEB', style='uncle'),
                       Person(c, 0.02, -0.28, 0.74, top='#21B35B', legs='#7A3FA0').schoolbag()] if people else []
    def rope(self, i, z, t, snap=None, top=11.5, pluck=0.0):
        """Rope i from the cab to the top; after `snap` the upper end whips away and the stump curls down on the roof."""
        x, y, z0 = self.rx[i], 0.2, z + 2.95; r, k = self.ropes[i], self.tails[i]
        if snap is None or t < snap:
            m = pluck * math.sin(t * 95 + i); r.set([(x, y, z0), (x + m, y, z0 + 1.2), (x - m * 0.6, y, z0 + 3), (x, y, z0 + top)]); k.set([(x, y, z0 - 0.02), (x, y, z0 - 0.01), (x, y, z0), (x, y, z0 + 0.01)]); return
        d = t - snap; w = math.sin(d * 21 + i * 1.7) * 0.34 * min(1, d * 7); a = self.snapz + 0.6 + 7.5 * d + 0.1 * i
        r.set([(x + w, y - 0.3 * abs(w), a), (x - w * 0.9, y, a + 0.35), (x + w * 0.5, y, a + 0.9), (x, y, a + 2.2), (x, y, a + 9)])
        f = min(1, d * 5); s = -1 if i < 2 else 1
        k.set([(x, y, z0), (x + 0.03 * s, y, z0 + 0.45), (x + s * (0.1 + 0.3 * f), y - 0.25 * f, z0 + 0.62 - 0.1 * f + 0.06 * math.sin(d * 16 + i)), (x + s * (0.12 + 0.55 * f), y - 0.42 * f, z0 + 0.8 - 0.62 * f + 0.1 * math.sin(d * 13 + i))])
    snapz = 2.95
    def light_at(self, z):
        for o, b in zip(self.lights, self.lbase): o.location = b + Vector((0, 0, z))


class Hook(Lift):
    a, b = 0.0, CUT[1]
    def __init__(self): super().__init__(-9, 4)
    def pose(self, t):
        s = 0.62; d = max(0, t - s); z = -0.12 * min(t, s) - 3.1 * d * d; self.cab.location.z = z; self.snapz = 2.87
        for i in range(4): self.rope(i, z, t, s + (0, 0.06, 0.03, 0.09)[i] - 0.05, pluck=0.02 * ease(t, 0, s))
        f = out(d, 0.02, 0.4); fl = 0.34 * ease(d, 0.05, 0.6)
        A, U, K = self.people; wob = math.sin(t * 8)
        A.pose(f, fl * (0.8 + 0.12 * wob), (f * 0.95, f * 0.85), (0.4 * (1 - f), 0.6 * f), 0.1 * f * math.sin(t * 5), 0, t)
        U.pose(f, fl * (0.65 - 0.1 * wob), (f * 0.8, f * 1.0), (-0.5 * (1 - f), 0.6 * f), -0.12 * f * math.sin(t * 4.4), 0, t)
        K.pose(f, fl * (1.35 + 0.1 * wob), (f, f), (0, 0.9 - 0.5 * f), 0.2 * f * math.sin(t * 6), 0, t)
        for i, b in enumerate(self.brakes): b.location.x = (-1, 1)[i] * 1.17
        cz = z + 0.55 * ease(d, 0, 0.5) * (1 - ease(d, 0.6, 1.5)); sh = 0.05 * ease(d, 0, 0.2) * math.sin(t * 61), 0.05 * ease(d, 0, 0.2) * math.sin(t * 47)
        k = ease(t, 0, 0.6) * (1 - ease(d, 0.05, 0.9)); y = lerp(-8.1, -6.9, ease(d, 1.0, 2.5)) + 0.6 * k
        aim(self.cam, (0.55 + sh[0], y, cz + 1.7 + sh[1]), (0.02, 0.2, cz + 0.98), 0.035 * math.sin(t * 3) * ease(d, 0, 0.4)); self.light_at(cz)


class Ropes(Lift):
    a, b = CUT[1], CUT[3]
    def __init__(self): super().__init__(-4, 4)
    def pose(self, t):
        one, all_ = word(1, 9) - 0.15, word(2, 3) + 0.05; d = max(0, t - all_); self.snapz = 3.35
        dip = -0.07 * (spring(t, one + 0.05, 2.6, 5)); z = 0.05 * ring(t, CUT[1], 3, 5) + dip - 5.5 * d * d; self.cab.location.z = z
        back = ease(t, CUT[2] - 0.12, CUT[2] + 0.12)                                # line 3 shows all four again
        for i in range(4):
            hit = word(1, 1) + 0.22 * i; pl = 0.035 * math.exp(-6 * (t - hit)) if t > hit else 0
            if i == 1 or t < one or t >= CUT[2]: self.rope(i, z, t, all_ + 0.03 * i if t >= CUT[2] else None, pluck=pl)
            else: self.rope(i, z, t, one + 0.05 * i)
        g = self.gold.o; g.hide_render = not (one <= t < CUT[2]); self.ropes[1].o.hide_render = not g.hide_render
        x = self.rx[1]; self.gold.set([(x, 0.2, z + 2.95), (x, 0.2, z + 4), (x, 0.2, z + 6), (x, 0.2, z + 14)])
        f = 0.75 * ease(t, one, one + 0.2) * (1 - ease(t, one + 0.7, one + 1.2)) + ease(t, all_, all_ + 0.1)
        for i, p in enumerate(self.people): p.pose(min(1, f), 0.3 * ease(d, 0.02, 0.3), (f * 0.8, f * 0.8), (0, 0.8), 0, 0, t + i)
        k = ease(t, CUT[1], CUT[2]); push = ease(t, CUT[2], all_)
        aim(self.cam, (lerp(1.5, 0.75, k), lerp(-6.4, -5.7, k) + 0.7 * push, lerp(5.0, 4.4, k)), (0, 0.2, 1.85 - 0.35 * d)); self.light_at(2.2)


class Governor:
    """The wheel at the top of the shaft: weights swing out with speed until a tooth catches them."""
    a, b = CUT[3], CUT[4]
    def __init__(self):
        reset('#FF8A3D', '#C22A4A', 0.6); N, Y, C, S = mat(NAVY, 0.35), mat(YEL, 0.3, coat=0.6), mat(CORAL, 0.3, coat=0.6), steel()
        box((6, 3, 0.3), (0, 0.4, -1.72), mat('#0FA3A8', 0.5), 0.05); box((6, 0.1, 0.36), (0, -1.12, -1.72), mat(CREAM, 0.5), 0.03)
        for y in (-0.02, 0.62):
            if y > 0: prism([(-0.75, -1.57), (0.75, -1.57), (0.2, 0.15), (-0.2, 0.15)], 0.12, (0, y, 0), N, 0.03)
        box((1.9, 1.1, 0.12), (0, 0.35, -1.52), N, 0.04)
        R = 1.22; pts = []; n = 26                                               # fixed toothed ring behind the weights
        inner = [(R - (0.13 if i % 4 < 2 else 0.0), 2 * PI * i / 72) for i in range(72)]
        v = [(R + 0.14, a) for _, a in inner]
        for i in range(72):
            j = (i + 1) % 72; q = [inner[i], v[i], v[j], inner[j]]; prism([(r * math.cos(a), r * math.sin(a)) for r, a in q], 0.16, (0, 0.38, 0), S, 0.0)
        w = self.wheel = empty((0, 0.1, 0)); 
        lathe([(0.98, -0.1), (1.0, -0.09), (1.0, -0.055), (0.93, -0.03), (0.93, 0.03), (1.0, 0.055), (1.0, 0.09), (0.98, 0.1), (0.8, 0.1), (0.8, -0.1)], (0, 0, 0), Y, w, 'Y', 96)
        for i in range(5):
            a = 2 * PI * i / 5; o = box((0.8, 0.09, 0.15), (0.45 * math.cos(a), 0.03, 0.45 * math.sin(a)), Y, 0.03, w); o.rotation_euler = (0, -a, 0)
        cyl(0.2, 0.3, (0, 0, 0), C, w, 'Y'); cyl(0.09, 0.4, (0, 0, 0), S, w, 'Y')
        self.arms = []
        for i in (0, 1):
            e = empty((0.56 * math.cos(PI * i), -0.15, 0.56 * math.sin(PI * i)), w); self.arms.append(e); cyl(0.07, 0.16, (0, 0, 0), S, e, 'Y')
            arc = [(0.17 * math.cos(b) , 0.17 * math.sin(b)) for b in (PI + PI * k / 8 for k in range(9))]
            g = 1 if i == 0 else -1
            prism([(x * g, z * g) for x, z in [(-0.13, 0.0), (0.0, -0.13), (0.17, 0.12), (0.3, 0.5), (0.2, 0.78), (0.02, 0.7), (-0.03, 0.4)]], 0.13, (0, 0, 0), C, 0.03, e)
        rope = steel('#EEF2F6', 0.35); arc = [(0.965 * math.cos(a), 0.1, 0.965 * math.sin(a)) for a in (PI - PI * i / 24 for i in range(25))]
        Tube([(-0.965, 0.1, -4)] + arc + [(0.965, 0.1, -4)], 0.04, rope, smooth=False)
        self.beads = [move(ball(0.062, (0, 0, 0), mat(CORAL, 0.3, emit=0.5))) for _ in range(16)]
        self.lock = move(ball(0.14, (0, 0, 0), mat('#FFF6C8', 0.3, emit=12.0)))
        self.cam = camera(50); studio((0, 0, 0), 0.8)
    def pose(self, t):
        t0, L = self.a, word(3, 8) + 0.02; p = clamp((min(t, L) - t0) / (L - t0)); T = L - t0
        ang = 3.0 * p * T + 15 * T * p ** 3 / 3 + 0.05 * ring(t, L, 9, 7); self.wheel.rotation_euler = (0, ang, 0)
        sw = lerp(0.42, -0.12, ease(p, 0.25, 0.97)) + (0.03 * math.sin(ang * 2) * p)
        for i, e in enumerate(self.arms): e.rotation_euler = (0, -sw, 0)
        tot = 2 * 4 + PI * 0.965
        for i, b in enumerate(self.beads):
            u = (i * tot / 16 + ang * 0.965) % tot
            if u < 4: q = (-0.965, -4 + u)
            elif u < 4 + PI * 0.965: a = PI - (u - 4) / 0.965; q = (0.965 * math.cos(a), 0.965 * math.sin(a))
            else: q = (0.965, -(u - 4 - PI * 0.965))
            b.location = (q[0], 0.1, q[1])
        fl = max(0, 1 - (t - L) * 5) if t >= L else 0; self.lock.scale = (fl * 1.6 + 1e-3,) * 3; q = ang - math.atan2(0.745, 0.90); self.lock.location = (1.16 * math.cos(q), -0.3, -1.16 * math.sin(q))
        k = ease(t, t0, t0 + 1.6); z = 0.05 * ring(t, L, 11, 7); push = out(t, L - 0.05, L + 0.25)
        aim(self.cam, (lerp(2.4, 0.5, k), lerp(-8.6, -7.0, k) + 0.45 * push, lerp(0.2, 0.55, k) + z), (z, 0.1, lerp(-0.75, -0.28, k)))


class Jaws:
    """Close-up on one rail, riding with the cab: the lever lifts two wedges, sloped guides squeeze them on the rail."""
    a, b = CUT[4], CUT[5]
    def __init__(self):
        reset('#2C56D8', '#0D1540', 0.55); Y, C, S, N = mat(YEL, 0.3, coat=0.6), mat(CORAL, 0.3, coat=0.5), steel(), mat(NAVY, 0.4)
        self.run = empty(); r = self.run
        box((0.3, 0.5, 60), (0, 0.1, 0), steel('#DCE3EA', 0.2), 0.02, r); box((1.1, 0.12, 60), (0, 0.42, 0), steel('#9AA6B4', 0.35), 0.02, r)
        box((9, 0.2, 60), (0, 2.6, 0), mat('#0FA3A8', 0.6), 0.0, r)
        for i in range(-20, 20):
            box((9, 0.14, 0.24), (0, 2.45, i * 1.5), mat(CREAM, 0.5), 0.03, r); box((0.31, 0.02, 0.05), (0, -0.155, i * 0.75), mat('#51606F', 0.4), 0.0, r)
            for s in (-1, 1): box((0.16, 0.1, 0.8), (s * 2.0, 2.4, i * 1.5 + 0.75), mat('#FFF4D0', 0.4, emit=4.0), 0.03, r)
        for s in (-1, 1):
            prism([(s * x, z) for x, z in ([(0.62, -1.0), (1.35, -1.0), (1.35, 1.0), (0.40, 1.0)] if s > 0 else [(0.40, 1.0), (1.35, 1.0), (1.35, -1.0), (0.62, -1.0)])], 0.62, (0, -0.02, 0), Y, 0.04)
            for z in (-0.7, 0.7): cyl(0.1, 0.1, (s * 1.08, -0.36, z), S, axis='Y'); cyl(0.05, 0.12, (s * 1.08, -0.38, z), N, axis='Y')
        for z in (1.12, -1.12): box((2.75, 0.3, 0.22), (0, 0.72, z), Y, 0.04)
        self.w = []
        for s in (-1, 1):
            e = empty(); self.w.append(e)                                       # wedge: flat side to the rail, slope to the housing
            q = [(0.0, -0.62), (0.37, -0.62), (0.235, 0.62), (0.0, 0.62)]; prism([(s * x, z) for x, z in (q if s > 0 else q[::-1])], 0.5, (0, -0.02, 0), C, 0.02, e)
            for k in range(9): box((0.05, 0.5, 0.05), (s * 0.0, -0.02, -0.5 + k * 0.125), S, 0.012, e, rot=(0, PI / 4, 0))
        self.bar = empty(); box((1.5, 0.14, 0.14), (0, -0.42, 0), S, 0.03, self.bar)
        for s in (-1, 1): box((0.1, 0.12, 0.5), (s * 0.4, -0.42, 0.22), S, 0.03, self.bar)
        self.rope = Tube([(0, 0, 0)] * 2, 0.045, mat('#F4F7FA', 0.35, 0.6), smooth=False); cyl(0.12, 0.2, (0.72, -0.42, 0), C, self.bar, 'Y')
        rnd = random.Random(4); H = mat('#FFD36B', 0.3, emit=14.0)
        self.sp = [(move(ball(rnd.uniform(0.012, 0.03), (0, 0, 0), H, seg=10)), rnd.choice((-1, 1)), rnd.random(), rnd.uniform(-1, 1), rnd.uniform(0.6, 1.6), rnd.uniform(-0.5, 0.5)) for _ in range(70)]
        self.heat = [move(area((s * 0.25, -0.7, 0), (0, 0, 0), 1, 0.4, '#FF9A3D')) for s in (-1, 1)]
        self.cam = camera(50); studio((0, 0, 0), 0.75)
    def pose(self, t):
        pull, grip = word(4, 2), word(4, 9); stop = grip + 0.55; v = 13.0
        x = v * (min(t, grip) - self.a); 
        if t > grip: u = min(t, stop) - grip; x += v * (u - u * u / (2 * (stop - grip)))
        self.run.location.z = (x % 1.5) if t < stop else (x % 1.5) + 0.012 * ring(t, stop, 8, 8)
        up = ease(t, pull, pull + 0.35) * 0.45 + ease(t, word(4, 6), grip) * 0.55; sh = 0.03 * math.sin(t * 70) * (1 - ease(t, grip, stop)) * (0.25 + ease(t, grip - 0.1, grip))
        lift = lerp(-0.72, -0.02, up); gap = lerp(0.20, 0.0, up)
        for e, s in zip(self.w, (-1, 1)): e.location = (s * (0.175 + gap), 0, lift)
        self.bar.location = (0, 0, lift - 0.62); self.rope.set([(0.72, -0.42, lift - 0.62), (0.72, -0.42, 6)])
        hot = ease(t, grip - 0.15, grip) * (1 - ease(t, stop - 0.1, stop + 0.25))
        for h in self.heat: h.data.energy = 130 * hot * (0.8 + 0.2 * math.sin(t * 90)) + 0.01
        for o, s, ph, vx, vz, vy in self.sp:
            life = 0.38; q = ((t - grip) / life + ph) % 1.0; born = t - q * life; on = grip - 0.12 < born < stop - 0.08; d = q * life
            o.location = (s * 0.2 + s * abs(vx) * 2.6 * d, -0.3 - 1.6 * d + vy * d, 0.25 * vx + 3.6 * vz * d - 5 * d * d) if on else (0, 30, 0); o.scale = ((1 - q * 0.8),) * 3 if on else (0.01,) * 3
        k = ease(t, self.a, grip); z = ease(t, grip, stop + 0.4)
        aim(self.cam, (lerp(2.6, 0.7, k) + sh, lerp(-6.6, -6.0, k) + 0.7 * z, lerp(1.6, 0.35, k) + sh), (0, 0, lerp(-0.45, -0.42, k)), 0.03 * (1 - k))


class Stop(Lift):
    a, b = CUT[5], CUT[6]
    def __init__(self): super().__init__(-4, 4)
    def pose(self, t):
        s = self.a + 0.24; u = clamp((t - self.a) / 0.24); z = 2.0 * (1 - u) ** 2 + 0.05 * ring(t, s, 7, 7); self.cab.location.z = z; self.snapz = -9
        for i in range(4): self.rope(i, z, t + 0.3 * i, self.a - 2)
        for i, b in enumerate(self.brakes): b.location.x = (-1, 1)[i] * 1.245
        d = max(0, t - s); fear = 1 - ease(d, 0.25, 0.6); joy = ease(d, 0.45, 0.75); fl = 0.3 * (1 - ease(t, s - 0.05, s + 0.16))
        for i, p in enumerate(self.people):
            hop = 0.16 * joy * abs(math.sin((t - i * 0.12) * 9)) if i == 2 else 0
            p.pose(fear, fl + hop, (max(fear * 0.9, joy * (0.95 if i == 2 else 0.8)), max(fear * 0.9, joy * (0.9 if i != 1 else 0.3))), (0, 0.5 * fear), 0.05 * ring(t, s, 4, 5), 0, t, joy, -0.05 * ring(t, s, 4, 6))
        sh = 0.07 * ring(t, s, 12, 7); aim(self.cam, (0.4, lerp(-8.0, -6.9, ease(t, s, self.b)), 1.75 + sh), (0.02, 0.2, 1.08 + sh)); self.light_at(0)


class Otis:
    """New York, 1854: Otis on an open platform has the rope cut in front of a crowd."""
    a, b = CUT[6], CUT[8]
    def __init__(self):
        reset('#3C2A9A', '#1A1145', 0.42); W, D, B, S = mat('#C47A3A', 0.5), mat('#8A4B22', 0.55), mat('#E3A35B', 0.5), steel()
        box((16, 0.3, 14), (0, 4.2, 5), mat('#3C2A9A', 0.6), 0.0); box((16, 14, 0.3), (0, 0, -0.95), mat('#231A5C', 0.5), 0.0)
        for x in (-4.2, -1.4, 1.4, 4.2):                                         # tall arched windows
            arch = [(-0.85, 0), (0.85, 0)] + [(0.85 * math.cos(a), 4.2 + 0.85 * math.sin(a)) for a in (PI * i / 14 for i in range(15))]
            prism([(x + p, q) for p, q in arch], 0.1, (0, 4.0, 1.6), mat('#FFB84D', 0.5, emit=0.55), 0.02)
            for z in (2.6, 3.7, 4.8): box((1.75, 0.1, 0.09), (x, 3.92, z), mat('#2A1D70', 0.5), 0.01)
            box((0.09, 0.1, 5), (x, 3.92, 4.1), mat('#2A1D70', 0.5), 0.01)
        for s in (-1, 1):
            box((0.3, 0.34, 9.4), (s * 1.75, 0.5, 3.75), W, 0.03)
            for i in range(24): box((0.12, 0.2, 0.14), (s * 1.56, 0.5, -0.5 + i * 0.36), S, 0.03)   # toothed rail
        box((4.4, 0.6, 0.36), (0, 0.5, 8.2), W, 0.05); lathe([(0.42, -0.08), (0.36, -0.03), (0.36, 0.03), (0.42, 0.08)], (0, 0.5, 7.7), S, None, 'Y')
        p = self.plat = empty(); box((3.0, 2.0, 0.2), (0, 0.3, -0.1), W, 0.03, p)
        for i in range(6): box((0.47, 2.02, 0.05), (-1.25 + i * 0.5, 0.3, 0.02), B if i % 2 else mat('#D8924B', 0.5), 0.01, p)
        for s in (-1, 1): box((0.18, 0.2, 2.9), (s * 1.36, 0.5, 1.4), D, 0.03, p); self_ = box((0.3, 0.22, 0.16), (s * 1.47, 0.5, 2.88), mat(YEL, 0.3, emit=0.3), 0.03, p)
        box((3.0, 0.24, 0.24), (0, 0.5, 2.88), D, 0.03, p); cyl(0.09, 0.2, (0, 0.5, 3.05), S, p)
        lathe([(0.27, 0), (0.33, 0.2), (0.35, 0.38), (0.33, 0.56), (0.27, 0.76)], (-0.98, 0.72, 0.05), D, p)
        for z in (0.18, 0.62): lathe([(0.336, -0.03), (0.342, 0.03)], (-0.98, 0.72, z), S, p)
        box((0.62, 0.6, 0.6), (0.98, 0.7, 0.35), B, 0.03, p); box((0.46, 0.46, 0.44), (0.95, 0.7, 0.88), D, 0.03, p)
        self.otis = Person(p, 0, -0.1, 1.28, skin='#E2A980', top='#20263F', legs='#3A3F55', hair='#3B2314', style='beard', hat='#15161F'); self.otis.base.z = 0.05
        box((0.09, 0.04, 0.05), (0, -0.2, 0.93), mat('#E0312F', 0.4), 0.015, self.otis.e)
        self.rope = Tube([(0, 0, 0)] * 4, 0.055, mat('#FFF1D0', 0.7)); self.stump = Tube([(0, 0, 0)] * 4, 0.055, mat('#FFF1D0', 0.7))
        box((1.5, 0.9, 0.16), (1.5, 0.45, 5.3), W, 0.03); self.man = Person(None, 1.25, 0.35, 1.2, skin='#C98A5B', top='#12B5B0', legs='#7A3F20', hair='#7A3F20', style='uncle'); self.man.base.z = 5.38
        self.axe = empty(); Tube([(0, 0, 0), (0, 0, 0.85)], 0.032, B, self.axe, smooth=False); prism([(-0.02, 0.62), (0.02, 0.62), (0.02, 0.88), (-0.02, 0.88), (-0.3, 0.98), (-0.36, 0.75), (-0.3, 0.52)], 0.05, (0, 0, 0), S, 0.012, self.axe)
        rnd = random.Random(9); self.crowd = []
        for i in range(13):
            row = i % 2; x = -3.0 + i * 0.5 + rnd.uniform(-0.08, 0.08); st = rnd.choice(('bun', 'short', 'short')); hat = None if st == 'bun' else rnd.choice(('#15161F', '#3A2B5A', '#5A3420'))
            q = Person(None, x, -2.5 - 0.62 * row, 1.12, skin=rnd.choice(('#E2A980', '#C98A5B')), top=rnd.choice(('#2E7BEB', '#12B5B0', '#7A3FA0', '#E8368F', '#F2A33A')), style=st, hat=hat, yaw=PI); q.base.z = -0.8 - 0.12 * row; self.crowd.append(q)
        self.cam = camera(50); area((-4, -7, 7), (0, 0, 1.5), 1250, 3.0, '#FFE8C4'); area((5, -4, 4), (0, 0, 2), 550, 2.0, '#8FB4FF'); area((0, -3.5, 7.5), (0.4, 0.4, 5.5), 45, 1.5, '#FFF0D8')
    def pose(self, t):
        cut = word(6, 14) + 0.12; stop = cut + 0.16; d = max(0, t - cut); P = 0.5; z = P - 0.22 * clamp(d / 0.16) ** 2 + 0.05 * ring(t, stop, 7, 6); self.plat.location.z = z
        k = d * 4; top = z + 3.15
        if t < cut: self.rope.set([(0, 0.5, top), (0, 0.5, 5), (0, 0.5, 6.5), (0, 0.5, 7.7)]); self.stump.set([(0, 0.5, top - 0.02)] * 3 + [(0, 0.5, top)])
        else:
            w = 0.25 * math.sin(d * 14) * math.exp(-d * 2); self.rope.set([(w * 1.4, 0.5, 6.15 + 0.3 * min(1, k)), (w, 0.5, 6.6), (w * 0.3, 0.5, 7.2), (0, 0.5, 7.7)])
            f = min(1, d * 3.2); self.stump.set([(0, 0.5, top), (0.02, 0.5, top + 0.7 - 0.25 * f), (0.3 * f, 0.35, top + 1.6 - 1.0 * f), (0.75 * f, 0.1, top + 2.6 - 2.6 * f)])
        free = CUT[7] + 0.1; joy = ease(t, free, free + 0.4); o = self.otis; tip = ease(t, free + 0.25, free + 0.65)
        o.pose(0.12, 0.0, (0.45 + 0.2 * joy, lerp(0.35, 1.0, tip)), (0, 0.25 * (1 - joy)), 0.03 * ring(t, stop, 4, 5), 0.08 * joy * math.sin(t * 5), t, 0.5 + 0.5 * joy, -0.03 * ring(t, stop, 5, 6))
        o.hat.location = vlerp((0, 0.01, 0.17), (0.58, -0.1, 0.2), tip); o.hat.rotation_euler = (0, -0.5 * tip, 0)
        sw = ease(t, cut - 0.75, cut - 0.3) * (1 - clamp((t - cut + 0.14) / 0.14)); done = ease(t, cut - 0.14, cut)
        self.man.pose(0.1, 0, (0.55 + 0.42 * sw - 0.1 * done, 0.2), (-0.9, 0), -0.08 * done, 0, t)
        hand = self.man.base + 1.2 * self.man.hands[0].location; self.axe.location = hand; self.axe.rotation_euler = (0, lerp(-0.5, 0.75, sw) - 0.75 * done, 0)
        gasp = ease(t, cut, cut + 0.15) * (1 - ease(t, free - 0.1, free + 0.1))
        for i, q in enumerate(self.crowd): h = abs(math.sin((t + i * 0.37) * 7.5)); q.pose(gasp, 0.2 * joy * h, (0.25 + 0.6 * gasp + 0.7 * joy * (i % 3 > 0), 0.2 + 0.6 * gasp + 0.75 * joy * (i % 3 < 2)), (0, 1), 0, 0.12 * math.sin(i * 2 + t * 1.5), t + i)
        c1, c2, c3 = word(6, 6), word(6, 10) + 0.25, cut + 0.18
        if t < c1: k = ease(t, self.a, c1); aim(self.cam, (lerp(-2.4, -0.6, k), lerp(-13.5, -11.4, k), 2.9), (0, 0.3, lerp(2.9, 2.2, k)))
        elif t < c2: k = ease(t, c1, c2); aim(self.cam, (lerp(0.9, 0.3, k), lerp(-6.6, -5.9, k), 2.0), (0, 0, lerp(1.35, 1.25, k)))
        elif t < c3: k = ease(t, c2, cut); aim(self.cam, (lerp(-1.4, -0.8, k), lerp(-5.6, -4.9, k), 6.1), (0.42, 0.45, 5.75))
        elif t < free: aim(self.cam, (-0.7, -11.2 + 0.6 * ease(t, c3, free), 2.7 + 0.12 * ring(t, stop, 9, 6)), (0, 0.3, 2.1))
        else: k = ease(t, free, self.b); aim(self.cam, (lerp(-0.4, 0.2, k), lerp(-9.2, -6.6, k), lerp(2.7, 2.3, k)), (0.05, 0, lerp(1.7, 1.62, k)))


SHOTS = [Hook, Ropes, Governor, Jaws, Stop, Otis]

if __name__ == '__main__':   # film.py <out dir> <frames: 0,30 or 0-100> [scale %] [samples] [noblur]
    out_, spec = sys.argv[1:3]; scale = int(sys.argv[3]) if len(sys.argv) > 3 else 100; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 16; blur = 'noblur' not in sys.argv
    os.makedirs(out_, exist_ok=True); frames = [f for p in spec.split(',') for f in (range(int(p.split('-')[0]), int(p.split('-')[1]) + 1) if '-' in p else [int(p)])]
    now = None; import time
    for f in frames:
        t = f / 30; S = next((s for s in SHOTS if s.a <= t + 1e-6 < s.b), SHOTS[-1])
        if type(now) is not S: now = S(); configure(spp, scale, blur)
        t0 = time.time(); render_frame(now, t, os.path.abspath(f'{out_}/{f:04d}.jpg'), blur); print('FRAME', f, S.__name__, f'{time.time() - t0:.1f}s', flush=True)
