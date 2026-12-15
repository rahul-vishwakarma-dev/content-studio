# Environments + props: red-brick factory, muddy yard ground with ruts and puddles, crates, barrels, scrap, gantry.
import bpy, bmesh, math, random
from mathutils import Vector, noise
from core import *

def _bool_many(target, cutters, op='DIFFERENCE'):
    for c in cutters:
        if c.modifiers:
            bpy.context.view_layer.objects.active = c
            for md in list(c.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
        m = target.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = c; m.solver = 'EXACT'
        bpy.context.view_layer.objects.active = target; bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(c, do_unlink=True)

def factory(name='factory', w=34, h=11, bays=6, depth=16, seed=2, gate_bay=2):
    """Red-brick workshop front: arched windows with white stone trim, pilasters, cornice, sawtooth roof, chimney."""
    random.seed(seed)
    bk = brick('brick', '#b0472b', '#ddd2bf', 1.0); stone = flat('stone', '#e8e0cf', 0.75, 0, 0.12, 4)
    gl = glass('win', '#33495a'); fr = flat('frame', '#e9e4d8', 0.6, 0, 0.05)
    dark = flat('gate_dark', '#17130f', 0.95, 0, 0.1); wd = wood('gatewood', '#6a4a2e')
    root = empty(name)
    wall = box(name + '_wall', (w, 0.6, h), (0, 0, h / 2), bk, None, bev=0)
    bw = w / bays; cut = []
    for i in range(bays):
        x = -w / 2 + bw * (i + 0.5)
        if i == gate_bay:
            gw, gh = 4.2, 5.6
            cut.append(box('c', (gw, 2, gh - gw / 2), (x, 0, (gh - gw / 2) / 2 + 0.01), None, None, bev=0))
            cut.append(cyl('c', gw / 2, 2, (x, 0, gh - gw / 2), None, None, (math.pi / 2, 0, 0), 32, bev=0))
        else:
            ww, wh, z0 = 2.9, 5.0, 2.3
            cut.append(box('c', (ww, 2, wh - ww / 2), (x, 0, z0 + (wh - ww / 2) / 2), None, None, bev=0))
            cut.append(cyl('c', ww / 2, 2, (x, 0, z0 + wh - ww / 2), None, None, (math.pi / 2, 0, 0), 32, bev=0))
    _bool_many(wall, cut); wall.parent = root
    for i in range(bays):
        x = -w / 2 + bw * (i + 0.5)
        if i == gate_bay:
            gw, gh = 4.2, 5.6; zc = gh - gw / 2
            box(name + '_gdark', (gw, 0.1, gh), (x, 0.25, gh / 2), dark, root, bev=0)
            # arch trim of stone voussoirs + keystone
            for k in range(13):
                a = math.pi * k / 12; vo = box(f'{name}_v{i}{k}', (0.42, 0.7, 0.28), (x + math.cos(a) * (gw / 2 + 0.2), -0.05, zc + math.sin(a) * (gw / 2 + 0.2)), stone, root, (0, -(a - math.pi / 2), 0), bev=0.02)
            # one wooden leaf half open
            leaf = box(name + '_leaf', (gw / 2, 0.12, gh - 1.2), (x - gw / 4 - 0.4, -0.9, (gh - 1.2) / 2), wd, root, (0, 0, -0.9), bev=0.02)
            continue
        ww, wh, z0 = 2.9, 5.0, 2.3; zc = z0 + wh - ww / 2
        box(f'{name}_glass{i}', (ww, 0.05, wh), (x, 0.12, z0 + wh / 2), gl, root, bev=0)
        # mullions: vertical + horizontal bars (white painted steel)
        for k in range(1, 4): box(f'{name}_mv{i}{k}', (0.06, 0.08, wh), (x - ww / 2 + k * ww / 4, 0.05, z0 + wh / 2), fr, root, bev=0.005)
        for k in range(1, 6): box(f'{name}_mh{i}{k}', (ww, 0.08, 0.06), (x, 0.05, z0 + k * (wh - ww / 2) / 5 + 0.0), fr, root, bev=0.005)
        for k in range(15):
            a = math.pi * k / 14; box(f'{name}_v{i}{k}', (0.36, 0.7, 0.22), (x + math.cos(a) * (ww / 2 + 0.16), -0.05, zc + math.sin(a) * (ww / 2 + 0.16)), stone, root, (0, -(a - math.pi / 2), 0), bev=0.02)
        box(f'{name}_sill{i}', (ww + 0.5, 0.8, 0.18), (x, -0.12, z0 - 0.09), stone, root, bev=0.02)
    # pilasters between bays, plinth, cornice bands, parapet
    for i in range(bays + 1):
        x = -w / 2 + bw * i; box(f'{name}_pil{i}', (0.8, 0.9, h), (x, -0.15, h / 2), bk, root, bev=0.02)
        box(f'{name}_pilcap{i}', (1.0, 1.0, 0.25), (x, -0.15, h - 1.3), stone, root, bev=0.02)
    box(name + '_plinth', (w + 0.6, 1.0, 0.7), (0, -0.2, 0.35), flat('plinth', '#6e6258', 0.85, 0, 0.2), root, bev=0.03)
    box(name + '_cornice', (w + 1.0, 1.2, 0.35), (0, -0.25, h - 1.0), stone, root, bev=0.03)
    box(name + '_band', (w + 0.4, 0.8, 0.18), (0, -0.1, 1.95), stone, root, bev=0.02)
    box(name + '_parapet', (w + 0.6, 0.7, 1.2), (0, 0, h + 0.4), bk, root, bev=0.02)
    # sawtooth roof behind
    roofm = flat('roof', '#4f4f52', 0.8, 0.2, 0.15)
    for i in range(5):
        r = box(f'{name}_roof{i}', (w, 3.6, 0.15), (0, 2.0 + i * 3.2, h + 1.6), roofm, root, (0.55, 0, 0), bev=0.01)
        box(f'{name}_rglass{i}', (w - 0.4, 0.06, 1.5), (0, 0.5 + i * 3.2, h + 1.6), gl, root, bev=0)
    box(name + '_side', (0.6, depth, h), (w / 2, depth / 2, h / 2), bk, root, bev=0)
    # chimney stack with stone bands
    ch = cyl(name + '_chimney', 1.2, 24, (w / 2 - 4, depth - 3, 12), bk, root, n=32, r2=0.85, bev=0)
    for z in (10, 20, 23.5): cyl(f'{name}_chb{z}', 1.3 - z * 0.017, 0.35, (w / 2 - 4, depth - 3, z), stone, root, n=32)
    # emblem roundel over the gate
    gx = -w / 2 + bw * (gate_bay + 0.5)
    cyl(name + '_emb', 1.0, 0.12, (gx, -0.35, 8.6), stone, root, (math.pi / 2, 0, 0), 40)
    cyl(name + '_emb2', 0.85, 0.14, (gx, -0.36, 8.6), flat('embred', '#a3261c', 0.5), root, (math.pi / 2, 0, 0), 40)
    decal_text(name + '_embtxt', 'ЧТЗ', 0.55, (gx, -0.44, 8.55), (math.pi / 2, 0, 0), root)
    return root

def height(x, y):
    """Yard ground height: gentle noise + two tread ruts + puddle hollows."""
    z = noise.noise(Vector((x * 0.15, y * 0.15, 0.3))) * 0.06 + noise.noise(Vector((x * 0.9, y * 0.9, 1.7))) * 0.015
    for (px, py, pr) in PUDDLES:  # flatten the ground in and around each puddle so the waterline is a clean curve
        d = math.hypot(x - px, y - py) / (pr * 1.5)
        if d < 1: w = (1 - d) ** 0.5; z = z * (1 - w) + 0.0 * w
    for (ax, ay, bx, by) in RUTS:
        # distance to segment
        p = Vector((x, y)); a = Vector((ax, ay)); b = Vector((bx, by)); ab = b - a; t = max(0, min(1, (p - a).dot(ab) / ab.length_squared)); d = (p - (a + ab * t)).length
        for off in (-1.2, 1.2):
            dd = abs(d - 0) if off == 0 else None
        # two parallel ruts 2.4 m apart: signed distance across
        n = Vector((-ab.y, ab.x)).normalized(); s = (p - a).dot(n)
        if 0 <= t <= 1:
            for off in (-1.2, 1.2):
                k = abs(s - off); z -= 0.045 * max(0, 1 - (k / 0.32) ** 2)
                z += 0.025 * max(0, 1 - ((k - 0.42) / 0.12) ** 2)
    for (px, py, pr) in PUDDLES:
        d = math.hypot(x - px, y - py) / pr; z -= 0.1 * max(0, 1 - d * d) ** 2
    return z

RUTS = []; PUDDLES = []; WATER_OFF = False

def yard_ground(name='yard', size=(60, 60), res=360, ruts=(), puddles=()):
    RUTS[:] = ruts; PUDDLES[:] = puddles
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=0.5)
    for v in bm.verts:
        x, y = v.co.x * size[0], v.co.y * size[1]; v.co = Vector((x, y, height(x, y)))
    o = obj_from_bm(name, bm, mud_mat(), smooth=True)
    # water: one plane at puddle level, masked by height in the shader is complex -> separate disc meshes
    wm = water_mat()
    for i, (px, py, pr) in enumerate(puddles):
        bm = bmesh.new(); n = 40; vs = []
        for k in range(n):
            a = k * math.tau / n; rr = pr * 1.0 * (1 + 0.08 * math.sin(a * 3 + i) + 0.04 * math.sin(a * 7 + 2 * i))
            vs.append(bm.verts.new((px + math.cos(a) * rr * 1.25, py + math.sin(a) * rr, 0)))
        bm.faces.new(vs); pu = obj_from_bm(f'puddle{i}', bm, wm, o, (0, 0, -0.058)); pu.hide_render = WATER_OFF
    return o

def mud_mat():
    key = ('mud',)
    if key in _MUD: return _MUD[key]
    m = bpy.data.materials.new('mud'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    from core import _noise, _ramp
    n1 = _noise(nt, 0.35, 6, 0.6); n2 = _noise(nt, 3.5, 8, 0.65)
    r1 = _ramp(nt, n1.outputs['Fac'], [(0.35, rgb('#5c4129')), (0.5, rgb('#7a5a3c')), (0.68, rgb('#97795a'))])
    col = mix(nt, r1.outputs[0], rgb('#3e2c1e'), n2.outputs['Fac'], 'MULTIPLY')
    # wet patches darker + glossy where the ground is low (object Z)
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0])
    wet = _ramp(nt, sep.outputs['Z'], [(0.0, (1, 1, 1, 1)), (0.06, (0, 0, 0, 1))])
    # the ramp reads Z in metres: map -0.1..0.1 to 0..1 first
    mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -0.12; mp.inputs['From Max'].default_value = -0.06
    nt.links.new(sep.outputs['Z'], mp.inputs['Value']); nt.links.new(mp.outputs[0], wet.inputs[0])
    wetc = mix(nt, col, rgb('#2e2118'), wet.outputs[0])
    nt.links.new(wetc, bs.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.92; rr.inputs['To Max'].default_value = 0.45
    nt.links.new(wet.outputs[0], rr.inputs['Value']); nt.links.new(rr.outputs[0], bs.inputs['Roughness'])
    bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.35; n3 = _noise(nt, 14, 6, 0.7)
    nt.links.new(n3.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs[0], bs.inputs['Normal'])
    _MUD[key] = m; return m
_MUD = {}

def water_mat():
    m = bpy.data.materials.new('water'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = rgb('#1d2228'); bs.inputs['Roughness'].default_value = 0.03; bs.inputs['Metallic'].default_value = 0.0
    bs.inputs['Specular IOR Level'].default_value = 0.55
    from core import _noise
    nt = m.node_tree; bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.04; n = _noise(nt, 8, 3, 0.5)
    nt.links.new(n.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs[0], bs.inputs['Normal'])
    return m

# ---------------------------------------------------------------- props
def crate(name, loc, rot=0, s=1.0, label=None, parent=None):
    wd = wood('crate', '#a88456', grain=14); mt = metal('strap', '#4a4640', 0.5, 0.4)
    g = empty(name, loc, (0, 0, rot), parent)
    for k in range(4): box(f'{name}_p{k}', (1.2 * s, 1.0 * s, 0.22 * s), (0, 0, (0.13 + k * 0.245) * s), wd, g, bev=0.012)
    for x in (-0.56, 0.56):
        for y in (-0.46, 0.46): box(f'{name}_c{x}{y}', (0.1 * s, 0.1 * s, 1.0 * s), (x * s, y * s, 0.5 * s), wd, g, bev=0.01)
    for z in (0.2, 0.8): box(f'{name}_st{z}', (1.22 * s, 1.02 * s, 0.05 * s), (0, 0, z * s), mt, g, bev=0.004)
    if label: decal_text(name + '_lbl', label, 0.18 * s, (0, -0.51 * s, 0.5 * s), (math.pi / 2, 0, 0), g, '#2a2420')
    return g

def barrel(name, loc, color='#3f5a3a', parent=None, tipped=False):
    pm = paint('barrel_' + color, color, 0.8, 0.8, 0.6)
    g = empty(name, loc, parent=parent)
    cyl(name + '_b', 0.3, 0.88, (0, 0, 0.44), pm, g, n=28, bev=0.02)
    for z in (0.15, 0.44, 0.73): cyl(f'{name}_r{z}', 0.315, 0.04, (0, 0, z), pm, g, n=28, bev=0.008)
    cyl(name + '_cap', 0.04, 0.03, (0.15, 0, 0.89), metal('darksteel', '#3b3a37', 0.45, 0.35), g, n=10, bev=0)
    if tipped: g.rotation_euler = (math.pi / 2, 0, random.random() * 3); g.location.z += 0.3
    return g

def scrap(name, loc, n=18, seed=1, r=1.6, parent=None):
    random.seed(seed); g = empty(name, loc, parent=parent)
    ms = [metal('scrapA', '#5a544c', 0.5, 0.7), metal('scrapB', '#6e4a30', 0.6, 0.9), paint('scrapP', '#56613a', 0.9, 0.8, 0.7)]
    for i in range(n):
        a = random.random() * math.tau; d = random.random() ** 0.6 * r; z = (1 - d / r) * 0.4 + random.random() * 0.1
        if random.random() < 0.5:
            box(f'{name}{i}', (random.uniform(0.3, 1.2), random.uniform(0.2, 0.8), random.uniform(0.03, 0.12)), (math.cos(a) * d, math.sin(a) * d, z), random.choice(ms), g, (random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), random.random() * 3), bev=0.01)
        else:
            cyl(f'{name}{i}', random.uniform(0.04, 0.12), random.uniform(0.4, 1.4), (math.cos(a) * d, math.sin(a) * d, z + 0.05), random.choice(ms), g, (math.pi / 2 + random.uniform(-0.4, 0.4), 0, random.random() * 3), 12)
    return g

def i_beam(name, a, b, parent=None, m=None):
    m = m or paint('gantry', '#c99a2e', 0.7, 0.6, 0.2)
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; g = empty(name, (a + b) / 2, parent=parent)
    g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    box(name + '_w', (0.03, 0.3, L), (0, 0, 0), m, g, bev=0.004)
    for s in (-1, 1): box(f'{name}_f{s}', (0.3, 0.3, 0.03), (0, 0, 0), m, g, bev=0.004).location = (0, 0, 0)
    for s in (-1, 1): box(f'{name}_fl{s}', (0.3, 0.03, L), (0, s * 0.15, 0), m, g, bev=0.004)
    return g

def gantry(name, x, y, span=10, h=7.5, parent=None):
    g = empty(name, (x, y, 0), parent=parent)
    for s in (-1, 1):
        i_beam(f'{name}_leg{s}a', (s * span / 2, -0.6, 0), (s * span / 2, 0, h), g); i_beam(f'{name}_leg{s}b', (s * span / 2, 0.6, 0), (s * span / 2, 0, h), g)
    i_beam(name + '_top', (-span / 2 - 0.4, 0, h + 0.15), (span / 2 + 0.4, 0, h + 0.15), g)
    return g

def wheel_stack(name, loc, n, wheel_fn, parent=None):
    g = empty(name, loc, parent=parent)
    for i in range(n):
        w = wheel_fn(f'{name}_{i}', g, (0, 0, 0.09 + i * 0.17)); w.rotation_euler = (math.pi / 2, 0, i * 0.7)
    return g
