"""Ready-made parts for cutaway3d films: timing, camera keys, cut-open shells, rooms, hands, body section, skin block, car, dots and arrows.
A film file is:  from props import *;  F = Film(__file__);  class A(Shot): lines = (0, 1) ... ;  F.play([A, B, ...])"""
import json, random, sys, time
from kit import *
import kit


# ---- timing
class Film:
    def __init__(self, file):
        self.here = os.path.dirname(os.path.abspath(file)); tr = json.load(open(os.path.join(self.here, 'voice/track.json'), encoding='utf-8'))
        self.lines, self.cut, self.end = tr['lines'], tr['cuts'] + [tr['frames'] / 30], tr['frames'] / 30
    def w(self, line, start, plus=0.0):
        """Second at which the first word of `line` that begins with `start` is spoken."""
        return next(a for w, a, _ in self.lines[line]['words'] if w.startswith(start)) + plus
    def play(self, shots):
        """film.py <out dir> <frames: 0,30 or 0-100> [scale %] [samples] [noblur]"""
        out_, spec = sys.argv[1:3]; scale = int(sys.argv[3]) if len(sys.argv) > 3 else 100; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 16; blur = 'noblur' not in sys.argv
        for s in shots: s.F = self; s.a, s.b = self.cut[s.lines[0]], self.cut[s.lines[1] + 1]
        os.makedirs(out_, exist_ok=True); n = round(self.end * 30); now = None
        if spec == 'sheet': frames = sorted({min(n - 1, int((self.cut[i] + (self.cut[i + 1] - self.cut[i]) * k) * 30)) for i in range(len(self.lines)) for k in (0.3, 0.85)})
        else: frames = [f for p in spec.split(',') for f in (range(int(p.split('-')[0]), int(p.split('-')[1]) + 1) if '-' in p else [int(p)])]
        for f in frames:
            t = f / 30; S = next((s for s in shots if s.a <= t + 1e-6 < s.b), shots[-1])
            if type(now) is not S: now = S(); configure(spp, scale, blur)
            t0 = time.time()
            if os.environ.get('DRY'): now.pose(t); bpy.context.view_layer.update(); print('DRY', f, S.__name__); continue
            render_frame(now, t, os.path.abspath(f'{out_}/{f:04d}.jpg'), blur); print('FRAME', f, S.__name__, f'{time.time() - t0:.1f}s', flush=True)

class Shot:
    lines, wide = (0, 0), 1.25      # wide: every camera distance times this
    def look(self, t, *keys, shake=0.0, low=0.045):
        """Camera through keys (second, position, target), eased. `low` lifts the subject above the captions."""
        k = [q for q in keys if q[0] <= t]; i = max(0, len(k) - 1); a = keys[i]; b = keys[min(i + 1, len(keys) - 1)]
        u = ease(t, a[0], b[0]) if b[0] > a[0] else 0; p, q = vlerp(a[1], b[1], u), vlerp(a[2], b[2], u); p = q + (p - q) * self.wide
        d = (p - q).length; q.z -= low * d; p.z -= low * d * 0.5; s = shake * d * 0.012
        aim(self.cam, p + Vector((s * math.sin(t * 61), 0, s * math.sin(t * 47))), q)


# ---- shapes
def smooth_pts(p, n=6, closed=False):
    """Catmull-Rom curve through 2D or 3D points."""
    N = len(p); out_ = []; g = (lambda i: p[i % N]) if closed else (lambda i: p[max(0, min(N - 1, i))])
    for i in range(N if closed else N - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(n):
            u = j / n; out_.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u ** 3) for k in range(len(b))))
    return out_ if closed else out_ + [tuple(p[-1])]

def ccw(p):
    s = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))); return p if s > 0 else p[::-1]
def slab(points, depth, loc, m, bevel=0.03, parent=None, n=6, smooth=True):
    """Flat shape with a soft outline (XZ plane), `depth` thick."""
    return prism(ccw(smooth_pts(points, n, True) if smooth else list(points)), depth, loc, m, bevel, parent)

def cut_lathe(ring, loc, m, m_cut, a0=0, a1=180, parent=None, axis='Z', seg=56, scale=(1, 1, 1)):
    """Turned body with a wedge taken out. ring = closed outline [(radius, height)...]; it is turned from a0 to a1 degrees (0 = +X, 270 = to the
    camera); 0..180 keeps the back half, so both cut faces look straight into the camera. They get m_cut."""
    a0, a1 = math.radians(a0), math.radians(a1); n = len(ring); ring = ccw(ring)
    v = [(max(r, 1e-4) * math.cos(a), max(r, 1e-4) * math.sin(a), z) for i in range(seg + 1) for a in (a0 + (a1 - a0) * i / seg,) for r, z in ring]
    f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(seg) for j in range(n)] + [tuple(range(n)), tuple(reversed(range(seg * n, seg * n + n)))]
    o = _mesh_(v, f, m, loc, parent); o.data.materials.append(m_cut)
    for p in o.data.polygons[-2:]: p.material_index = 1; p.use_smooth = False
    o.rotation_euler = AXIS[axis]; o.scale = scale; e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(35); return o
def _mesh_(v, f, m, loc, parent): return kit._mesh(v, f, m, loc, parent, smooth=True)
def shell(outer, thick, loc, m, m_cut, **k):
    """Open vessel wall: outer = [(radius, height)...] from bottom to top; the inside follows it `thick` further in."""
    inner = []
    for i, (r, z) in enumerate(outer):
        a, b = outer[max(0, i - 1)], outer[min(len(outer) - 1, i + 1)]; dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz) or 1; inner.append((max(0, r - thick * dz / l), z + thick * dx / l))
    return cut_lathe(list(outer) + inner[::-1], loc, m, m_cut, **k)
def hoop(loc, m, parent=None, axis='Z', r=1.0, th=0.04, seg=56):
    """Thin ring (a shock wave, a rim)."""
    v = [((r + th * math.cos(b)) * math.cos(a), (r + th * math.cos(b)) * math.sin(a), th * math.sin(b)) for i in range(seg) for a in (2 * PI * i / seg,) for b in (0, PI / 3, 2 * PI / 3, PI, 4 * PI / 3, 5 * PI / 3)]
    o = _mesh_(v, [(i * 6 + j, (i + 1) % seg * 6 + j, (i + 1) % seg * 6 + (j + 1) % 6, i * 6 + (j + 1) % 6) for i in range(seg) for j in range(6)], m, loc, parent); o.rotation_euler = AXIS[axis]; return o
def dome(r, a=0, b=180, n=24):
    """Half circle outline (radius, height) from bottom to top."""
    return [(r * math.sin(math.radians(a + (b - a) * i / n)), -r * math.cos(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]

def arrow(m, parent=None, r=0.05):
    """Arrow that .set(points) lays along a path; the tip sits at the last point."""
    return Arrow(m, parent, r)
class Arrow:
    def __init__(self, m, parent, r):
        self.t = Tube([(0, 0, 0), (0, 0, 0.1)], r, m, parent); self.e = empty((0, 0, 0), parent); self.e.rotation_mode = 'QUATERNION'; lathe([(r * 2.6, 0), (0.001, r * 5)], (0, 0, 0), m, self.e, seg=24)
    def set(self, pts, show=1.0):
        """show 0..1 draws the arrow up to that share of its path."""
        hide = show <= 0.03; self.t.o.hide_render = hide; self.e.scale = (0.001,) * 3 if hide else (1, 1, 1)
        if hide: return
        P = [Vector(p) for p in smooth_pts(pts, 8)] if len(pts) > 2 else [Vector(pts[0]).lerp(Vector(pts[1]), i / 8) for i in range(9)]
        n = max(2, int(len(P) * show)); P = P[:n]; self.t.set([tuple(p) for p in P]); d = P[-1] - P[-2]
        self.e.location = P[-1]; self.e.rotation_quaternion = d.to_track_quat('Z', 'Y')

class Dots:
    """n small balls; put(i, position or None, size) places or hides one."""
    def __init__(self, n, r, m, parent=None, seg=14, seed=1):
        self.o = [move(ball(r, (0, 0, -50), m, parent, seg=seg)) for _ in range(n)]; rn = random.Random(seed); self.r = [[rn.random() for _ in range(5)] for _ in range(n)]
    def put(self, i, p, k=1.0):
        o = self.o[i]
        if p is None or not isinstance(k, tuple) and k <= 0.01: o.location = (0, 0, -50); o.scale = (0.001,) * 3
        else: o.location = p; o.scale = (k,) * 3 if not isinstance(k, tuple) else k
    def __len__(self): return len(self.o)

def show(o, k):
    """Pop an object in (k = 0..1, may overshoot)."""
    o.scale = (max(k, 0.001),) * 3


# ---- places
def room(wall='#12B5B0', floor='#F2A33A', z=0.0, y=3.0, skirt=CREAM):
    box((24, 0.2, 14), (0, y, z + 6), mat(wall, 0.6), 0); box((24, 14, 0.2), (0, y - 7, z - 0.1), mat(floor, 0.5), 0); box((24, 0.1, 0.3), (0, y - 0.12, z + 0.15), mat(skirt, 0.5), 0.02)
def table(z=0.0, color='#C47A3A', y=0.0): box((9, 3.4, 0.25), (0, y, z - 0.125), mat(color, 0.45, coat=0.4), 0.06); box((9.05, 0.08, 0.12), (0, y - 1.7, z - 0.12), mat('#8A4B22', 0.5), 0.02)


# ---- body parts
SKIN = '#C98A5B'
class Finger:
    """A pointing finger, tip at the origin of .e, coming from +X (side=1) or -X, about 1 long per phalanx."""
    def __init__(self, parent=None, k=1.0, skin=SKIN, glove=None, side=1):
        e = self.e = empty((0, 0, 0), parent); e.scale = (k, k, k); m = mat(glove or skin, 0.85 if glove else 0.5, coat=0.0 if glove else 0.15); s = side; self.m = m
        Tube([(s * 0.19, 0, 0.0), (s * 0.6, 0, 0.03), (s * 1.1, 0, 0.1), (s * 1.6, 0, 0.16)], 0.19, m, e); ball(0.19, (s * 0.19, 0, 0), m, e)
        if not glove: ball(0.13, (s * 0.1, -0.02, 0.12), mat('#F2C9A8', 0.25, coat=0.6), e, (1.1, 0.95, 0.5))
        for i, (z, l) in enumerate(((-0.34, 1.05), (-0.62, 1.12), (-0.88, 1.25))): Tube([(s * l, -0.06, z - 0.05), (s * (l - 0.1), -0.22, z), (s * (l + 0.35), -0.3, z + 0.02), (s * 1.9, -0.1, z + 0.08)], 0.185, m, e)
        Tube([(s * 1.15, -0.3, 0.02), (s * 1.4, -0.42, -0.12), (s * 1.9, -0.25, -0.2)], 0.17, m, e)
        box((1.3, 0.55, 1.35), (s * 2.35, 0, -0.32), m, 0.25, e); cyl(0.55, 1.1, (s * 3.3, 0, -0.32), mat('#2E7BEB', 0.5), e, 'X', 0.1)

class Bust:
    """Cut-open side view of head and chest (XZ plane, face to the left). Parts lie in front of the pink section."""
    def __init__(self, parent=None, chest=True, skin=SKIN):
        e = self.e = empty((0, 0, 0), parent); S, P = mat(skin, 0.5, coat=0.15), mat('#F29A8E', 0.5, coat=0.3); H = mat('#17120F', 0.4)
        head = [(-0.02, 1.0), (-0.52, 0.86), (-0.78, 0.5), (-0.80, 0.2), (-0.98, -0.06), (-0.84, -0.16), (-0.86, -0.28), (-0.80, -0.36), (-0.84, -0.48), (-0.72, -0.70), (-0.42, -0.74), (-0.30, -0.95)]
        body = [(-0.42, -1.25), (-0.95, -1.75), (-1.15, -2.6), (-1.12, -3.9), (1.05, -3.9), (1.1, -2.4), (0.95, -1.5), (0.55, -1.1)] if chest else [(-0.42, -1.3), (-0.6, -1.7), (0.75, -1.7), (0.6, -1.2)]
        back = [(0.45, -0.75), (0.74, -0.3), (0.86, 0.2), (0.74, 0.66), (0.42, 0.93)]
        o = head + body + back; slab(o, 0.5, (0, 0.3, 0), S, 0.05, e); c = (-0.0, -0.1 if not chest else -1.4)
        inner = [(x + (-0.07 if x > 0 else 0.07), z + (-0.06 if z > c[1] else 0.0)) for x, z in o]; slab(inner, 0.1, (0, 0.02, 0), P, 0.03, e)
        slab([(-0.55, 0.74), (-0.1, 1.08), (0.5, 0.98), (0.92, 0.6), (0.98, 0.05), (0.72, -0.32), (0.62, 0.1), (0.42, 0.5), (-0.2, 0.72)], 0.6, (0, 0.42, 0), H, 0.05, e)
        self.brain = move(slab([(-0.52, 0.42), (-0.4, 0.68), (0.0, 0.82), (0.42, 0.72), (0.66, 0.4), (0.62, 0.08), (0.3, -0.02), (-0.1, 0.1), (-0.42, 0.16)], 0.22, (0, -0.08, 0), mat('#FF9FB2', 0.4, coat=0.5), 0.07, e))
        for p in ([(-0.35, 0.3), (-0.2, 0.5), (-0.3, 0.62)], [(-0.05, 0.2), (0.05, 0.45), (-0.08, 0.7)], [(0.2, 0.12), (0.3, 0.35), (0.2, 0.55), (0.3, 0.7)], [(0.45, 0.15), (0.5, 0.35), (0.42, 0.5)]): Tube([(x, -0.2, z) for x, z in smooth_pts(p, 4)], 0.018, mat('#D45A78', 0.5), self.brain)
        self.mouth = slab([(-0.80, -0.30), (-0.62, -0.18), (-0.25, -0.16), (0.02, -0.28), (0.0, -0.44), (-0.4, -0.50), (-0.74, -0.44)], 0.06, (0, -0.06, 0), mat('#5A1420', 0.5), 0.015, e)
        self.tongue = Tube([(-0.02, -0.16, -0.52), (-0.25, -0.16, -0.40), (-0.5, -0.16, -0.40), (-0.68, -0.16, -0.42)], 0.075, mat('#E8506A', 0.35, coat=0.6), e)
        for x, z in ((-0.735, -0.25), (-0.735, -0.41)): box((0.06, 0.1, 0.09), (x, -0.12, z), mat('#FFFFFF', 0.2, coat=0.6), 0.02, e)
        ball(0.1, (-0.62, -0.05, 0.18), mat('#FFFFFF', 0.2), e, (0.8, 0.5, 1)); self.pupil = move(ball(0.05, (-0.67, -0.1, 0.18), mat('#14100E', 0.2), e, (0.8, 0.5, 1)))


class Skin:
    """Block of skin cut from the side: top at z = 0. Hairs are added with hair()."""
    def __init__(self, w=5.0, d=1.6, skin='#E0A074'):
        self.w = w; box((w, d, 0.32), (0, 0, -0.16), mat(skin, 0.5, coat=0.2), 0.08); box((w - 0.01, d - 0.01, 1.7), (0, 0, -1.12), mat('#F29A8E', 0.5, coat=0.3), 0.05)
        box((w - 0.02, d - 0.02, 0.9), (0, 0, -2.4), mat('#FFD36B', 0.45, coat=0.4), 0.06); rn = random.Random(3)
        for i in range(int(w * 5)): ball(rn.uniform(0.13, 0.2), (rn.uniform(-w / 2 + 0.2, w / 2 - 0.2), -d / 2 + 0.05, rn.uniform(-2.7, -2.1)), mat('#FFE08C', 0.35, coat=0.5), None, (1, 0.6, 1))
        for z, c in ((-1.75, '#E0202A'), (-1.9, '#3B4BD8')): Tube([(x * 0.5 - w / 2, -d / 2 - 0.02, z + 0.06 * math.sin(x * 1.3)) for x in range(int(w * 2) + 1)], 0.055, mat(c, 0.35, coat=0.6))


# ---- things
class Car:
    """Toy car seen from the front (facing -Y) by default; turn .e for other views. About 2 wide, 3.6 long, wheels on z = 0."""
    def __init__(self, parent=None, color=CORAL, van=False):
        e = self.e = empty((0, 0, 0), parent); M, K, G = mat(color, 0.25, coat=0.9), mat('#15161F', 0.6), mat('#9FD8FF', 0.08, coat=1.0); S = steel()
        if van:
            box((1.95, 4.2, 1.7), (0, 0.3, 1.35), M, 0.16, e); box((1.9, 0.9, 0.75), (0, -2.05, 0.85), M, 0.16, e); o = box((1.65, 0.08, 0.72), (0, -1.86, 1.62), G, 0.06, e); o.rotation_euler = (-0.12, 0, 0)
        else:
            box((1.9, 3.9, 0.62), (0, 0, 0.68), M, 0.2, e); prism([(-1.35, 0), (1.45, 0), (0.95, 0.68), (-0.75, 0.68)], 1.62, (0, 0.25, 0.95), M, 0.1, e).rotation_euler = (0, 0, PI / 2)
            o = box((1.4, 0.05, 0.62), (0, -0.92, 1.28), G, 0.05, e); o.rotation_euler = (-0.72, 0, 0); o = box((1.4, 0.05, 0.6), (0, 1.43, 1.28), G, 0.05, e); o.rotation_euler = (0.62, 0, 0)
            for s in (-1, 1): box((0.04, 1.5, 0.42), (s * 0.81, 0.2, 1.3), G, 0.05, e)
        f = -2.5 if van else -1.95; self.lamps = [cyl(0.2, 0.08, (s * 0.66, f - 0.02, 0.82), mat('#FFF6D8', 0.2, emit=6.0), e, 'Y') for s in (-1, 1)]
        for s in (-1, 1): cyl(0.15, 0.06, (s * 0.7, 2.42 if van else 1.96, 0.85), mat('#E0202A', 0.3, emit=2.0), e, 'Y')
        box((1.1, 0.08, 0.2), (0, f, 0.6), K, 0.04, e); box((1.95, 0.12, 0.2), (0, f + 0.02, 0.42), S, 0.05, e); self.wheels = []
        for x in (-0.92, 0.92):
            for y in ((-1.7, 1.6) if van else (-1.2, 1.2)):
                w = empty((x, y, 0.4), e); cyl(0.4, 0.3, (0, 0, 0), K, w, 'X', 0.08); cyl(0.22, 0.32, (0, 0, 0), S, w, 'X'); self.wheels.append(w)
    def drive(self, y, r=0.4):
        for w in self.wheels: w.rotation_euler = (y / r, 0, 0)

def bulb_light(loc, power, color='#FFD9A0', size=0.3):
    d = bpy.data.lights.new('p', 'POINT'); d.energy = power; d.shadow_soft_size = size; d.color = rgb(color)[:3]; o = link(bpy.data.objects.new('p', d)); o.location = loc; return move(o)

def cup(loc, color=CORAL, tea=True, parent=None, k=1.0):
    e = empty(loc, parent); e.scale = (k,) * 3; m = mat(color, 0.3, coat=0.7); lathe([(0.2, 0), (0.24, 0.02), (0.36, 0.5), (0.33, 0.5), (0.22, 0.08), (0.0, 0.07)], (0, 0, 0), m, e); Tube([(0.33, 0, 0.4), (0.55, 0, 0.42), (0.55, 0, 0.18), (0.28, 0, 0.14)], 0.04, m, e)
    if tea: cyl(0.325, 0.02, (0, 0, 0.43), mat('#A8602A', 0.15, coat=0.8), e)
    return e
class Steam:
    """Soft white puffs rising from a point."""
    def __init__(self, n=10, r=0.13, parent=None, color='#FFFFFF', alpha=0.35): self.d = Dots(n, r, mat(color, 0.9, coat=0, alpha=alpha), parent)
    def pose(self, t, at, h=1.2, on=1.0, wide=0.25):
        n = len(self.d)
        for i in range(n):
            a = self.d.r[i]; q = (t * 0.55 + i / n) % 1; self.d.put(i, (at[0] + wide * (a[0] - 0.5) + 0.12 * math.sin(t * 2 + i * 2.1) * q, at[1] + wide * (a[1] - 0.5), at[2] + h * q), on * math.sin(PI * min(1, q * 1.05)) * (0.6 + q))

class Bolt:
    """Electric spark between two points, jumping every frame."""
    def __init__(self, r=0.03, color='#BFE3FF', parent=None): self.t = Tube([(0, 0, 0), (0, 0, 0.1)], r, mat(color, 0.3, emit=18.0), parent, smooth=False)
    def set(self, a, b, t, amp=0.15, n=9, on=True):
        self.t.o.hide_render = not on
        if not on: return
        rn = random.Random(int(t * 30) // 2); a, b = Vector(a), Vector(b); self.t.set([tuple(a.lerp(b, i / n) + (Vector((rn.uniform(-1, 1), rn.uniform(-0.4, 0.4), rn.uniform(-1, 1))) * amp if 0 < i < n else Vector())) for i in range(n + 1)])


def tint(m, a, b, k):
    """Blend a material's colour from a to b (k = 0..1)."""
    x, y = rgb(a), rgb(b); s = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); c = [lerp(p, q, clamp(k)) for p, q in zip(x[:3], y[:3])]; s.inputs['Base Color'].default_value = (*c, 1)

def tyre(parent=None, color='#1B1C22', r=1.0, wide=0.62, rim=True, a0=0, a1=360, axis='Y'):
    """Tyre with tread blocks and a steel rim. Turn .rotation_euler of the returned holder. a0..a1 cuts a wedge."""
    e = empty((0, 0, 0), parent); M = mat(color, 0.55, coat=0.25); h = wide / 2
    ring = [(r * 0.62, -h * 0.8), (r * 0.8, -h), (r * 0.94, -h * 0.92), (r * 0.98, -h * 0.7), (r * 0.98, h * 0.7), (r * 0.94, h * 0.92), (r * 0.8, h), (r * 0.62, h * 0.8), (r * 0.68, h * 0.62), (r * 0.8, h * 0.72), (r * 0.86, 0), (r * 0.8, -h * 0.72), (r * 0.68, -h * 0.62)]
    g = empty((0, 0, 0), e); g.rotation_euler = AXIS[axis]; cut_lathe(ring, (0, 0, 0), M, mat('#3A3C48', 0.5), a0=a0, a1=a1 - (0.01 if a1 - a0 >= 360 else 0), parent=g)
    for i in range(30):
        a = math.radians(a0) + math.radians(a1 - a0) * (i + 0.5) / 30
        for s in (-1, 0, 1): box((r * 0.07, r * 0.15, h * 0.5), (r * 1.0 * math.cos(a + 0.05 * s), r * 1.0 * math.sin(a + 0.05 * s), s * h * 0.62), M, r * 0.015, g, (0, 0, a))
    if rim: S = steel('#DDE4EE', 0.25); cut_lathe([(r * 0.62, -h * 0.75), (r * 0.65, -h * 0.7), (r * 0.63, h * 0.7), (r * 0.57, h * 0.7), (r * 0.57, -h * 0.5)], (0, 0, 0), S, S, a1=359.99, parent=g); cyl(r * 0.58, 0.03, (0, 0, h * 0.5), mat('#3A3C48', 0.5), g); cyl(r * 0.16, h * 1.2, (0, 0, 0), S, g); [box((r * 0.46, r * 0.13, h * 0.5), (r * 0.36 * math.cos(q), r * 0.36 * math.sin(q), h * 0.2), S, r * 0.03, g, (0, 0, q)) for q in (2 * PI * i / 5 for i in range(5))]
    return e, M

class Quad:
    """Toy animal standing on z = 0, body along X with the head at -X; the head looks at the camera. kind: cat, dog, cow."""
    def __init__(self, parent=None, kind='cat', color='#F2902A', k=1.0, fur=0):
        e = self.e = empty((0, 0, 0), parent); e.scale = (k,) * 3; self.kind = kind; M, L, K, W = mat(color, 0.55, coat=0.15), mat('#FFF3E0', 0.5), mat('#17120F', 0.3), mat('#FFFFFF', 0.2, coat=0.5); P = mat('#F28A9A', 0.4)
        lathe([(0.001, -0.62), (0.2, -0.58), (0.31, -0.4), (0.3, 0.0), (0.33, 0.35), (0.22, 0.58), (0.001, 0.64)], (0, 0, 0.72), M, e, 'X'); self.legs = [Tube([(x, y, 0.65), (x, y, 0.35), (x, y, 0.08)], 0.085, M, e) for x in (-0.38, 0.4) for y in (-0.15, 0.17)]; self.x = [(x, y) for x in (-0.38, 0.4) for y in (-0.15, 0.17)]
        self.feet = [move(ball(0.1, (x, y - 0.03, 0.07), K if kind == 'cow' else L, e, (1, 1.2, 0.7), 24)) for x, y in self.x]; self.tail = Tube([(0.6, 0, 0.85), (0.8, 0, 1.0), (0.9, 0, 1.3), (0.8, 0, 1.55)], 0.055 if kind != 'cow' else 0.03, M, e)
        h = self.head = empty((-0.62, -0.12, 1.2), e); Tube([(-0.38, 0, 0.85), (-0.52, -0.04, 1.0), (-0.6, -0.06, 1.12)], 0.19, M, e); ball(0.32, (0, 0, 0), M, h, (1.08, 0.95, 0.95))
        ey = '#7CF08A' if kind == 'cat' else '#FFFFFF'; self.glow = [mat(ey, 0.1, coat=1.0, emit=0.001) for _ in 'lr']; self.eyes = [move(ball(0.085, (s * 0.13, -0.255, 0.06), self.glow[i], h, (0.95, 0.6, 1.1), 28)) for i, s in enumerate((-1, 1))]; self.pupils = [move(ball(0.045, (s * 0.13, -0.302, 0.06), K, h, (0.45 if kind == 'cat' else 1, 0.5, 1.4 if kind == 'cat' else 1.1), 20)) for s in (-1, 1)]
        for s in (-1, 1):
            if kind == 'cat': o = lathe([(0.13, 0), (0.001, 0.26)], (s * 0.2, 0, 0.2), M, h, seg=20); o.rotation_euler = (0, s * 0.3, 0); o = lathe([(0.08, 0), (0.001, 0.18)], (s * 0.2, -0.06, 0.21), P, h, seg=20); o.rotation_euler = (0, s * 0.3, 0); [Tube([(s * 0.1, -0.3, -0.09 + 0.03 * j), (s * 0.42, -0.3, -0.14 + 0.08 * j)], 0.007, W, h) for j in range(3)]
            elif kind == 'dog': ball(0.13, (s * 0.3, -0.02, 0.0), mat('#7A4420', 0.5), h, (0.6, 0.8, 1.7), 24)
            else: ball(0.12, (s * 0.37, 0.02, 0.1), M, h, (1.4, 0.6, 0.7), 24); Tube([(s * 0.16, 0, 0.24), (s * 0.27, 0, 0.36), (s * 0.22, 0, 0.5)], 0.04, L, h)
        big = {'cat': 0.7, 'dog': 1.05, 'cow': 1.35}[kind]; ball(0.15 * big, (0, -0.27, -0.12), P if kind == 'cow' else L, h, (1.25, 0.8 * big, 0.85), 28); ball(0.05 * big, (0, -0.28 - 0.12 * big * big, -0.05), P if kind != 'dog' else K, h, (1.3, 0.8, 0.9), 20)
        if kind == 'cow': [ball(r_, p, K, e, (1, 0.35, 0.9), 24) for r_, p in ((0.17, (0.1, -0.24, 0.85)), (0.13, (0.42, -0.26, 0.68)), (0.12, (-0.25, -0.24, 0.62)))]
        self.fur = []; rn = random.Random(4)
        for i in range(fur):
            a, x = rn.uniform(-0.5, PI + 0.5), rn.uniform(-0.55, 0.6); r_ = 0.3 * math.sqrt(max(0.05, 1 - (x / 0.68) ** 2)); d = Vector((x * 0.7, -math.cos(a), math.sin(a) + 0.15)).normalized(); o = move(lathe([(0.045, 0), (0.001, 0.3)], (x, -r_ * math.cos(a), 0.72 + r_ * math.sin(a)), M, e, seg=8)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); self.fur.append(o)
    def pose(self, t, walk=0.0, fluff=0.0, wag=0.0, look=(0, 0), glow=None):
        for i, (o, f) in enumerate(zip(self.legs, self.feet)): x, y = self.x[i]; s = walk * 0.2 * math.sin(t * 10 + (0, PI, PI, 0)[i]); z = walk * 0.08 * max(0, math.cos(t * 10 + (0, PI, PI, 0)[i])); o.set([(x, y, 0.65), (x + s * 0.4, y, 0.35 + z), (x + s, y, 0.08 + z)]); f.location = (x + s, y - 0.03, 0.07 + z)
        q = wag * 0.2 * math.sin(t * 14); self.tail.set([(0.6, 0, 0.85), (0.8, q, 1.0), (0.92, 2 * q, 1.28), (0.82, 3 * q, 1.55)], (0.055 if self.kind != 'cow' else 0.03) * (1 + 1.6 * fluff)); self.head.rotation_euler = (-look[1] * 0.4, 0, look[0] * 0.8); self.head.location.z = 1.2 + 0.025 * walk * math.sin(t * 20)
        for i, o in enumerate(self.fur): o.scale = (0.6 + 0.5 * fluff, 0.6 + 0.5 * fluff, 0.12 + 1.0 * fluff)
        if glow is not None:
            for m in self.glow: next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = glow
