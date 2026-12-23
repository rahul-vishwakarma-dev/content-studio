"""cutaway3d: the building blocks of Kabhi Socha? 3D films (Blender as a Python module, Cycles).
Glossy toy-like objects cut open, strong flat colours, soft studio light. Units are metres, Z is up, the camera looks along +Y.
A film is a list of shots; each shot builds its own small scene once and is then posed for any time t, so every frame can be
rendered alone on any machine. Objects that move are registered with move(); their motion blur comes from posing t a little
before and after the frame."""
import math, os
import bpy
from mathutils import Matrix, Vector

NAVY, YEL, CORAL, TEAL, CREAM, STEEL, DARK = '#10183A', '#FFC928', '#FF5A36', '#12B5B0', '#FFF3DC', '#C9D2DC', '#20263F'
PI = math.pi
MOVE = []
_mats = {}


# ---- time helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, k): return a + (b - a) * k
def ease(t, a, b):
    """0 before a, 1 after b, smooth between."""
    k = clamp((t - a) / max(1e-6, b - a)); return k * k * (3 - 2 * k)
def out(t, a, b):
    k = clamp((t - a) / max(1e-6, b - a)); return 1 - (1 - k) ** 3
def spring(t, at, f=2.4, d=6.0):
    """0 before `at`, then swings past 1 and settles on 1."""
    x = t - at; return 0.0 if x <= 0 else 1 - math.exp(-d * x) * math.cos(2 * PI * f * x)
def ring(t, at, f=6.0, d=5.0):
    """A shake that starts at `at` and dies away, -1..1."""
    x = t - at; return 0.0 if x <= 0 else math.exp(-d * x) * math.sin(2 * PI * f * x)
def vlerp(a, b, k): return Vector(a).lerp(Vector(b), k)


# ---- scene
def rgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

def reset(top='#2A5BD7', bottom=NAVY, light=0.55):
    """Empty scene with a vertical colour fade as background; `light` is how much that sky lights the objects."""
    bpy.ops.wm.read_factory_settings(use_empty=True); MOVE.clear(); _mats.clear()
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links
    N.clear(); o = N.new('ShaderNodeOutputWorld'); mix = N.new('ShaderNodeMixShader'); lp = N.new('ShaderNodeLightPath')
    fill = N.new('ShaderNodeBackground'); fill.inputs[0].default_value = rgb('#DDE8FF'); fill.inputs[1].default_value = light
    back = N.new('ShaderNodeBackground'); ramp = N.new('ShaderNodeValToRGB'); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ')
    ramp.color_ramp.elements[0].color = rgb(bottom); ramp.color_ramp.elements[1].color = rgb(top)
    L.new(tc.outputs['Window'], sp.inputs[0]); L.new(sp.outputs[1], ramp.inputs[0]); L.new(ramp.outputs[0], back.inputs[0])
    L.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); L.new(fill.outputs[0], mix.inputs[1]); L.new(back.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], o.inputs[0])

def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def move(*objs):
    MOVE.extend(objs); return objs[0]
def empty(loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new('e', None), parent); o.location = loc; return move(o)

def mat(color, rough=0.35, metal=0.0, coat=0.35, emit=0.0, alpha=1.0, glass=False):
    key = (color, rough, metal, coat, emit, alpha, glass)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = rgb(color); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.12
    if emit > 1.6 and max(rgb(color)[:3]) - min(rgb(color)[:3]) > 0.45: emit = 1.6      # stronger light turns a strong colour into pastel
    if emit: b.inputs['Emission Color'].default_value = rgb(color); b.inputs['Emission Strength'].default_value = emit
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    if glass: b.inputs['Transmission Weight'].default_value = 1.0
    _mats[key] = m; return m
def steel(color=STEEL, rough=0.28): return mat(color, rough, 1.0, 0.0)

def _mesh(verts, faces, m, loc, parent, smooth=False, bevel=0.0, seg=3):
    me = bpy.data.meshes.new('g'); me.from_pydata(verts, [], faces); me.update(); me.materials.append(m)
    if smooth: me.shade_smooth()
    o = link(bpy.data.objects.new('g', me), parent); o.location = loc
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40)
        me.shade_smooth(); w = o.modifiers.new('n', 'WEIGHTED_NORMAL'); w.keep_sharp = False
    return o

def box(size, loc, m, bevel=0.02, parent=None, rot=None):
    x, y, z = (s / 2 for s in size)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = _mesh(v, f, m, loc, parent, bevel=min(bevel, min(size) * 0.45))
    if rot: o.rotation_euler = rot
    return o

def prism(outline, depth, loc, m, bevel=0.01, parent=None):
    """Flat shape in the XZ plane (counter-clockwise from the front), `depth` thick along Y."""
    n = len(outline); v = [(x, -depth / 2, z) for x, z in outline] + [(x, depth / 2, z) for x, z in outline]
    f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return _mesh(v, f, m, loc, parent, bevel=bevel)

AXIS = {'Z': (0, 0, 0), 'X': (0, PI / 2, 0), 'Y': (PI / 2, 0, 0)}
def lathe(profile, loc, m, parent=None, axis='Z', seg=48, scale=(1, 1, 1)):
    """Turned shape: profile = [(radius, height)...] from bottom to top."""
    v, f = [], []; n = len(profile)
    for r, z in profile:
        for i in range(seg): a = 2 * PI * i / seg; v.append((max(r, 1e-4) * math.cos(a), max(r, 1e-4) * math.sin(a), z))
    for j in range(n - 1):
        for i in range(seg): k = (i + 1) % seg; f.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    f += [tuple(reversed(range(seg))), tuple(range((n - 1) * seg, n * seg))]
    o = _mesh(v, f, m, loc, parent, smooth=True); o.rotation_euler = AXIS[axis]; o.scale = scale
    e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(35); return o
def cyl(r, h, loc, m, parent=None, axis='Z', bevel=0.012, seg=48):
    b = min(bevel, r * 0.4, h * 0.4); arc = [(r - b + b * math.sin(a), b - b * math.cos(a)) for a in (0, PI / 6, PI / 3, PI / 2)]
    return lathe([(p, z - h / 2) for p, z in arc] + [(p, h / 2 - z) for p, z in reversed(arc)], loc, m, parent, axis, seg)
def ball(r, loc, m, parent=None, scale=(1, 1, 1), seg=40):
    p = [(r * math.sin(PI * i / 20), -r * math.cos(PI * i / 20)) for i in range(21)]
    o = lathe(p, loc, m, parent, 'Z', seg); o.scale = scale; return o

class Tube:
    """A rope, arm or lever through any number of points; .set(points) bends it."""
    def __init__(self, pts, r, m, parent=None, smooth=True):
        c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 5; c.use_fill_caps = True
        self.o = link(bpy.data.objects.new('t', c), parent); c.materials.append(m); self.c = c; self.smooth = smooth; self.set(pts)
    def set(self, pts, r=None):
        self.c.splines.clear(); s = self.c.splines.new('NURBS' if self.smooth else 'POLY'); s.points.add(len(pts) - 1)
        for p, q in zip(s.points, pts): p.co = (*q, 1)
        if self.smooth: s.order_u = min(4, len(pts)); s.use_endpoint_u = True; s.resolution_u = 6
        if r: self.c.bevel_depth = r

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../kabhi-socha/remotion/public/fonts/Poppins-Bold.ttf')
def text(s, size, loc, m, parent=None, depth=0.02, rot=(PI / 2, 0, 0)):
    c = bpy.data.curves.new('x', 'FONT'); c.body = s; c.font = bpy.data.fonts.load(FONT, check_existing=True); c.size = size; c.extrude = depth; c.bevel_depth = size * 0.015
    c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.materials.append(m); o = link(bpy.data.objects.new('x', c), parent); o.location = loc; o.rotation_euler = rot; return o

def area(loc, look, power, size, color='#FFFFFF'):
    d = bpy.data.lights.new('a', 'AREA'); d.energy = power; d.size = size; d.color = rgb(color)[:3]; o = link(bpy.data.objects.new('a', d)); aim(o, loc, look); return o
def aim(o, loc, look, roll=0.0):
    q = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y'); o.location = loc
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q @ Matrix.Rotation(roll, 3, 'Z').to_quaternion()
def camera(lens=50):
    d = bpy.data.cameras.new('c'); d.lens = lens; d.sensor_width = 36; o = link(bpy.data.objects.new('c', d)); bpy.context.scene.camera = o; return move(o)
def studio(target=(0, 0, 0), k=1.0, warm='#FFF0D8', cool='#7FB4FF'):
    """Big warm key from the upper left, cool rim from the right, weak front fill. Distances suit a subject about 3 m tall."""
    x, y, z = target
    return [area((x - 4, y - 6, z + 5), target, 900 * k, 3.0, warm), area((x + 5, y - 2, z + 2), target, 420 * k, 2.0, cool), area((x, y - 9, z - 1), target, 200 * k, 5.0)]


# ---- toy people
class Person:
    """A round toy figure about 1.5 m tall, facing the camera (-Y). pose() sets everything for one frame."""
    def __init__(self, parent, x, y=0.0, k=1.0, skin='#C98A5B', top='#E8368F', legs='#2C3A78', hair='#17120F', style='short', hat=None, yaw=0.0):
        self.e = empty((x, y, 0), parent); self.e.scale = (k, k, k); self.base = Vector((x, y, 0)); self.yaw = yaw; e = self.e
        S, T, B, H = mat(skin, 0.5, coat=0.15), mat(top, 0.45, coat=0.2), mat(legs, 0.5, coat=0.1), mat(hair, 0.4, coat=0.3)
        long = style in ('bun', 'plait')
        if long: lathe([(0.27, 0.05), (0.275, 0.09), (0.22, 0.5), (0.185, 0.72), (0.2, 0.86), (0.17, 0.97), (0.07, 1.02)], (0, 0, 0), T, e)
        else: lathe([(0.17, 0.4), (0.2, 0.44), (0.2, 0.7), (0.205, 0.86), (0.17, 0.97), (0.07, 1.02)], (0, 0, 0), T, e)
        self.legs = [Tube([(s * 0.09, 0, 0.45), (s * 0.1, 0, 0.25), (s * 0.1, 0, 0.07)], 0.07, B, e) for s in (-1, 1)]
        self.feet = [move(ball(0.09, (s * 0.1, -0.04, 0.06), mat('#22242E', 0.3), e, (0.9, 1.5, 0.65))) for s in (-1, 1)]
        self.arms = [Tube([(0, 0, 0)] * 4, 0.052, T, e) for _ in 'lr']; self.hands = [move(ball(0.068, (0, 0, 0), S, e)) for _ in 'lr']
        h = self.head = empty((0, 0, 1.2), e); ball(0.235, (0, 0, 0), S, h, (1, 0.95, 1.02))
        for s in (-1, 1): ball(0.05, (s * 0.232, 0, -0.01), S, h, (0.6, 1, 1.1))
        ball(0.033, (0, -0.232, -0.03), S, h)
        W, K = mat('#FFFFFF', 0.2), mat('#14100E', 0.15)
        self.eyes = [move(ball(0.056, (s * 0.085, -0.193, 0.035), W, h, (0.9, 0.55, 1.1))) for s in (-1, 1)]
        self.pupils = [move(ball(0.027, (s * 0.085, -0.224, 0.035), K, h, (1, 0.5, 1.1))) for s in (-1, 1)]
        self.brows = [move(box((0.085, 0.02, 0.02), (s * 0.085, -0.222, 0.12), H, 0.009, h)) for s in (-1, 1)]
        self.mouth = move(ball(0.05, (0, -0.208, -0.1), mat('#5A1420', 0.4), h, (1, 0.4, 0.5)))
        cap = [(0.248 * math.sin(a), -0.248 * math.cos(a)) for a in (PI * (0.56 + 0.44 * i / 12) for i in range(13))]
        o = lathe(cap, (0, 0.018, 0.015), H, h); o.rotation_euler = (-0.62, 0, 0)
        if style == 'bun': ball(0.11, (0, 0.23, 0.1), H, h); ball(0.215, (0, 0.085, -0.03), H, h, (1.16, 0.9, 1.12))
        if style in ('short', 'uncle', 'beard') and not hat: [ball(0.075, (x, -0.13, z), H, h, (1.25, 0.9, 0.7)) for x, z in ((-0.1, 0.185), (0.0, 0.205), (0.1, 0.19))]
        if style == 'plait': [ball(0.055, (s * 0.24, 0.05, -0.08), H, h, (0.8, 0.8, 1.7)) for s in (-1, 1)]
        if style == 'uncle': [ball(0.05, (s * 0.04, -0.222, -0.062), H, h, (1.1, 0.4, 0.38)) for s in (-1, 1)]
        if style == 'beard': ball(0.16, (0, -0.09, -0.16), H, h, (1.12, 0.85, 0.85)); self.mouth.location.y = -0.235; self.mouth.location.z = -0.115
        self.grin = Tube([(0.075 * math.sin(a), -0.222 + 0.03 * abs(math.sin(a)), -0.07 - 0.05 * math.cos(a)) for a in (-1.25, -0.8, -0.4, 0, 0.4, 0.8, 1.25)], 0.012, mat('#5A1420', 0.4), h)
        if style == 'beard': self.grin.o.location = (0, -0.035, -0.02)
        self.hat = None
        if hat:
            self.hat = empty((0, 0.01, 0.17), h); M = mat(hat, 0.35, coat=0.4)
            lathe([(0.3, 0), (0.305, 0.012), (0.3, 0.025), (0.2, 0.03), (0.19, 0.05), (0.2, 0.3), (0.19, 0.31)], (0, 0, 0), M, self.hat)
            cyl(0.2, 0.05, (0, 0, 0.065), mat(CORAL, 0.5), self.hat)
    def pose(self, fear=0.0, lift=0.0, arms=(0.0, 0.0), look=(0, 0), lean=0.0, tilt=0.0, t=0.0, smile=0.0, bob=0.0):
        """fear 0..1 opens eyes and mouth; lift raises the figure off its floor; arms: 0 hanging, 1 straight up, for left and right."""
        self.e.location = self.base + Vector((0, 0, lift)); self.e.rotation_euler = (0, lean, self.yaw)
        self.head.rotation_euler = (-look[1] * 0.25, tilt, look[0] * 0.5); self.head.location.z = 1.2 + bob
        for i, s in enumerate((-1, 1)):
            a = arms[i]; ang = lerp(-1.25, 1.2, a) + 0.05 * math.sin(t * 17 + i * 2) * fear; L = 0.42
            sh = Vector((s * 0.17, 0, 0.88)); d = Vector((s * math.cos(ang), -0.25, math.sin(ang))); hand = sh + d * L
            mid = sh + d * L * 0.5 + Vector((s * 0.05, 0, -0.04 + 0.05 * a)); self.arms[i].set([sh, sh + d * 0.1, mid, hand]); self.hands[i].location = hand
            sw = 0.09 * min(1, lift * 6) * math.sin(t * 9 + i * 2.6)
            self.legs[i].set([(s * 0.09, 0, 0.45), (s * 0.1 + sw * 0.4, 0, 0.25), (s * 0.1 + sw, 0, 0.07)]); self.feet[i].location = (s * 0.1 + sw, -0.04, 0.06)
            self.eyes[i].scale = (0.9 + 0.3 * fear, 0.55, (1.1 + 0.4 * fear) * (0.12 if fear < 0.3 and (t + 0.4) % 2.6 < 0.1 else 1))
            self.pupils[i].location = (s * 0.085 + look[0] * 0.018, -0.226, 0.035 + look[1] * 0.02); self.pupils[i].scale = (1 - 0.25 * fear, 0.5, 1.1 - 0.25 * fear)
            self.brows[i].location.z = 0.13 + 0.045 * max(fear, smile); self.brows[i].rotation_euler = (0, s * (0.3 * fear + 0.1), 0)
        self.mouth.scale = (1, 0.4, lerp(0.22, 1.25, fear)); g = smile > 0.45 and fear < 0.5; self.mouth_part(g)

    def mouth_part(self, grin):
        self.grin.o.hide_render = not grin; self.mouth.hide_render = grin
    def saree(self, border=YEL):
        """Gold hem, a pallu over the shoulder and a bindi."""
        G = mat(border, 0.3, coat=0.5); lathe([(0.279, 0.045), (0.284, 0.06), (0.279, 0.105)], (0, 0, 0), G, self.e)
        Tube([(0.2, -0.1, 0.5), (0.08, -0.215, 0.62), (-0.06, -0.2, 0.8), (-0.14, -0.06, 0.985), (-0.13, 0.16, 0.9), (-0.1, 0.24, 0.5)], 0.034, G, self.e)
        ball(0.017, (0, -0.234, 0.095), mat('#E0202A', 0.4), self.head, (1, 0.5, 1)); return self
    def schoolbag(self, color=CORAL):
        M = mat(color, 0.4, coat=0.3); box((0.34, 0.16, 0.42), (0, 0.27, 0.72), M, 0.05, self.e)
        for s in (-1, 1): Tube([(s * 0.11, 0.2, 0.96), (s * 0.13, -0.05, 1.0), (s * 0.125, -0.2, 0.84), (s * 0.15, -0.16, 0.6), (s * 0.18, 0.1, 0.52)], 0.026, M, self.e)
        return self


# ---- rendering
def configure(samples=12, scale=100, blur=True):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = samples; c.use_adaptive_sampling = False; c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 3; c.transparent_max_bounces = 6
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_light_tree = False; c.seed = 7
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, scale; r.fps = 30; r.use_persistent_data = False
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97; r.use_motion_blur = blur; r.motion_blur_shutter = 0.5
    for v in ('Khronos PBR Neutral', 'AgX', 'Standard'):
        try: sc.view_settings.view_transform = v; break
        except TypeError: pass

def _pose(shot, t):
    shot.pose(t); bpy.context.view_layer.update()

def render_frame(shot, t, path, blur=True):
    sc = bpy.context.scene
    if blur:
        for o in MOVE: o.animation_data_clear()
        way = lambda o: 'rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler'
        def at(x): shot.pose(x); return [(o.location.copy(), o.scale.copy(), getattr(o, way(o)).copy()) for o in MOVE]
        a, b, now = at(t - 0.5 / 30), at(t + 0.5 / 30), at(t)   # frame 2 is the picture; half the time between two frames blurs
        for o, p, q, c in zip(MOVE, a, b, now):
            if (p[0] - q[0]).length > 1.2: p = q = c              # a jump (camera cut, object brought in): no streak
            for fr, v in ((1, p), (3, q)):
                o.location, o.scale = v[0], v[1]; setattr(o, way(o), v[2])
                for ch in ('location', 'scale', way(o)): o.keyframe_insert(ch, frame=fr)
        anims = {id(a): a for a in (o.animation_data.action for o in MOVE if o.animation_data)}.values()
        for a in anims:
            for lay in a.layers:
                for st in lay.strips:
                    for bag in st.channelbags:
                        for fc in bag.fcurves:
                            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        shot.pose(t); sc.frame_set(2)
    else: _pose(shot, t)
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    if blur:
        for a in list(bpy.data.actions): bpy.data.actions.remove(a)
