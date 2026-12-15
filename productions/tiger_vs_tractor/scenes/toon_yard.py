# STYLIZED CARTOON direction test: engineer Petya beside a T-34 and a blue tractor in the ChTZ factory yard.
# usage: python toon_yard.py close|wide|alt|frames [f0 f1]   (env SPP, PCT override samples / resolution %)
import sys, os, math, random; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'studio', 'toon3d')))
import bpy, bmesh
from mathutils import Vector
from core import *; import core, look, t34, tractor, env, toon
SHOT = sys.argv[1] if len(sys.argv) > 1 else 'wide'
from paths import out_dir; OUT = out_dir('tiger_vs_tractor')
reset()
SPP = int(os.environ.get('SPP', 64))
sun = look.setup(samples=SPP, sun_elev=30, sun_azim=-72, strength=5.5, exposure=0.55)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sun.data.color = rgb('#ffe2b8')[:3]; sun.data.angle = math.radians(2.5)
# cartoon sky: clean gradient, deep blue zenith to warm pale horizon (lights the scene softly blue)
wnt = sc.world.node_tree
for n in list(wnt.nodes):
    if n.type == 'TEX_SKY': wnt.nodes.remove(n)
bg = wnt.nodes['Background']; tcw = wnt.nodes.new('ShaderNodeTexCoord'); sepw = wnt.nodes.new('ShaderNodeSeparateXYZ')
wnt.links.new(tcw.outputs['Generated'], sepw.inputs[0])
skyr = core._ramp(wnt, sepw.outputs['Z'], [(0.0, rgb('#f2e6d2')), (0.04, rgb('#cfe4f2')), (0.22, rgb('#78b6e8')), (0.6, rgb('#3f86d6'))])
wnt.links.new(skyr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.75

# --- cartoon paint: same builders, cleaner and more saturated finish (light wear only, no heavy mud)
_paint = core.paint
def cpaint(name, base, wear=0.6, dirt=0.7, mud=0.5, rough=0.55, edge='#8a8278'):
    return _paint(name, base, wear=wear * 0.45, dirt=dirt * 0.35, mud=mud * 0.15, rough=0.5, edge='#c9c2a8')
for m in (t34, tractor, env): m.paint = cpaint

# --- ground: warm packed earth + cobbled apron (procedural voronoi stones)
def ground_mat():
    m = bpy.data.materials.new('toonground'); m.use_nodes = True; nt = m.node_tree
    bs = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 7.5
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    vc = nt.nodes.new('ShaderNodeTexVoronoi'); vc.inputs['Scale'].default_value = 7.5; nt.links.new(tc.outputs['Object'], vc.inputs['Vector'])
    # mask: cobbles where y < 1.5 band (apron in front of the factory and around the cast), dirt elsewhere
    nz = core._noise(nt, 0.35, 3, 0.5); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 6.5; mr.inputs['From Max'].default_value = 9.0
    nt.links.new(sep.outputs['Y'], mr.inputs['Value'])
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; nt.links.new(mr.outputs[0], add.inputs[0]); nt.links.new(nz.outputs['Fac'], add.inputs[1])
    mr2 = nt.nodes.new('ShaderNodeMapRange'); mr2.inputs['From Min'].default_value = 0.85; mr2.inputs['From Max'].default_value = 0.95; nt.links.new(add.outputs[0], mr2.inputs['Value'])
    stone = core._ramp(nt, vc.outputs['Color'], [(0.0, rgb('#d2ad86')), (0.5, rgb('#e3c39b')), (1.0, rgb('#c49e78'))])
    mortar = core._ramp(nt, vo.outputs['Distance'], [(0.012, rgb('#9a7656')), (0.035, (1, 1, 1, 1))])
    cob = core.mix(nt, stone.outputs[0], rgb('#9a7656'), mortar.outputs[0], 'MULTIPLY')
    dn = core._noise(nt, 1.2, 6, 0.65); dirt = core._ramp(nt, dn.outputs['Fac'], [(0.3, rgb('#7d5a3c')), (0.55, rgb('#9a7350')), (0.75, rgb('#8a6a46'))])
    col = core.mix(nt, cob, dirt.outputs[0], mr2.outputs[0])
    nt.links.new(col, bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.85
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.35; b.inputs['Distance'].default_value = 0.03
    mix_h = core.mix(nt, mortar.outputs[0], dn.outputs['Fac'], mr2.outputs[0])
    nt.links.new(mix_h, b.inputs['Height']); nt.links.new(b.outputs[0], bs.inputs['Normal'])
    return m
gnd = box('ground', (90, 90, 0.2), (0, 20, -0.1), ground_mat(), bev=0)

# grass tufts (bright, cartoon green) at edges and cracks
def tufts(area, n, seed, h=(0.08, 0.28), col='#6f9a2e'):
    random.seed(seed); bm = bmesh.new()
    for i in range(n):
        cx, cy = random.uniform(area[0], area[1]), random.uniform(area[2], area[3])
        for k in range(random.randint(5, 9)):
            x, y = cx + random.uniform(-0.08, 0.08), cy + random.uniform(-0.08, 0.08); hh = random.uniform(*h)
            a = random.random() * math.tau; lx, ly = math.cos(a) * 0.014, math.sin(a) * 0.014
            t = Vector((random.uniform(-0.07, 0.07), random.uniform(-0.07, 0.07), 0))
            v1 = bm.verts.new((x - lx, y - ly, 0)); v2 = bm.verts.new((x + lx, y + ly, 0)); v3 = bm.verts.new(Vector((x, y, hh)) + t)
            bm.faces.new((v1, v2, v3))
    return obj_from_bm('tufts', bm, toon.toon('grass', col, k=0.35, rough=0.6))
tufts((-14, 14, 17.0, 19.3), 900, 1, (0.12, 0.4)); tufts((-8, -3.5, -2, 2), 60, 2, (0.12, 0.35)); tufts((4, 9, -2, 2.5), 60, 3, (0.12, 0.35)); tufts((-1.5, 2.5, 0.6, 2.5), 14, 4, (0.08, 0.2))

# --- factory (brick), set back; trees and clouds behind for a lively skyline
fac = env.factory(w=44, h=10, bays=7, depth=18, gate_bay=3); fac.location = (-1.0, 20.0, 0)
def tree(name, loc, s=1.0, seed=1):
    random.seed(seed); g = empty(name, loc)
    tube(name + '_trunk', (0, 0, 0), (0, 0, 3.2 * s), 0.22 * s, 0.14 * s, toon.toon('bark', '#5c4030', k=0.3), g)
    leaf = toon.toon('leaf' + str(seed % 3), ['#4f8a34', '#5e9a3a', '#457d30'][seed % 3], k=0.32, bump=0.5, bscale=6)
    for i in range(9):
        a = random.random() * math.tau; r = random.uniform(0.3, 1.3) * s
        toon.ball(f'{name}_c{i}', random.uniform(0.9, 1.4) * s, (math.cos(a) * r, math.sin(a) * r * 0.7, (3.4 + random.uniform(-0.5, 1.3)) * s), leaf, g)
    return g
from toon import tube
for i, (x, y, s) in enumerate([(-14, 17.5, 1.6), (-9.5, 18.6, 1.3), (12.5, 18, 1.7), (16.5, 16.5, 1.4), (7.5, 18.8, 1.2), (-18, 15.5, 1.5), (-4, 19, 1.1), (3, 19.2, 1.25)]):
    tree(f'tree{i}', (x, y, 0), s, i + 1)
cloudm = toon.toon('cloud', '#fbf7f0', k=0.75, rough=1.0)
def cloud(name, loc, s, seed):
    random.seed(seed); g = empty(name, loc)
    for i in range(8):
        x = random.uniform(-2.5, 2.5); toon.ball(f'{name}{i}', random.uniform(1.0, 1.9), (x, random.uniform(-0.5, 0.5), random.uniform(0, 0.8) - abs(x) * 0.15), cloudm, g, scale=(1.3, 0.8, 0.9))
    g.scale = (s, s, s); return g
for i, (x, y, z, s) in enumerate([(-22, 70, 48, 4.0), (14, 80, 62, 5.0), (40, 70, 40, 3.6), (-48, 72, 36, 3.2), (2, 75, 34, 2.6)]):
    cloud(f'cloud{i}', (x, y, z), s, i + 7)

# --- vehicles
OLIVE = '#5d7a37'
T = t34.t34('t34', OLIVE, '214', 1); T['root'].location = (-2.7, 3.0, 0); T['root'].rotation_euler.z = math.radians(-55)
TR = tractor.tractor('tractor', '#2f6db3', '#c7362a', 3); TR['root'].location = (3.2, 3.6, 0); TR['root'].rotation_euler.z = math.radians(205)
# props: crates, barrels, wheel stack, toolbox
env.crate('crate1', (5.6, 0.6, 0), 0.3, 0.8, 'ЧТЗ'); env.crate('crate2', (5.3, 0.9, 0.8), 0.6, 0.65)
env.barrel('barrel1', (-4.9, 0.2, 0), '#c7362a'); env.barrel('barrel2', (-4.2, -0.4, 0), '#2f6db3'); env.barrel('barrel3', (-5.6, 0.9, 0), '#c7362a')
env.wheel_stack('wstack', (-0.4, 5.6, 0), 4, lambda n, g, l: t34.loose_wheel(n, g, l, OLIVE))
lw = t34.loose_wheel('lean', None, (1.25, 0.9, 0.42), OLIVE); lw.rotation_euler = (math.radians(80), 0, math.radians(15))

# --- the cast
R = toon.engineer('petya', (0.15, 0.0, 0.0), math.radians(22))
W = toon.wrench('wrench', R['J']['wrist.R'], (0, -0.03, -0.09), (math.pi + 0.75, 0.0, 0.35), toon.ink_coll())
toon.pose(R, toon.POSES['shoulder_wrench']); toon.set_mouth(R, 'grin')
toon.freestyle(3.2)

# --- compositor bloom (soft glow on highlights, like a filmic grade)
def bloom():
    try:
        sc.use_nodes = True; nt = sc.node_tree
    except Exception:
        try:
            ng = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); sc.compositing_node_group = ng; nt = ng
            nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
            rl = nt.nodes.new('CompositorNodeRLayers'); gl = nt.nodes.new('CompositorNodeGlare'); out = nt.nodes.new('NodeGroupOutput')
            try: gl.glare_type = 'BLOOM'
            except Exception: pass
            for k, v in (('Threshold', 0.9), ('Strength', 0.35), ('Size', 0.5)):
                if k in gl.inputs: gl.inputs[k].default_value = v
            nt.links.new(rl.outputs['Image'], gl.inputs['Image']); nt.links.new(gl.outputs['Image'], out.inputs[0]); return True
        except Exception as e:
            print('BLOOM-SKIP', e); return False
    return False
# bloom is applied in post (post_grade.py): Blender 5's compositor needs a GPU context here

CAMS = {
    'close': ((0.95, -1.75, 1.62), (0.12, 0.0, 1.5), 50, 2.0),
    'wide': ((1.4, -4.9, 1.35), (-0.4, 3.0, 2.9), 28, 5.6),
    'alt': ((2.0, -1.9, 0.72), (-1.2, 2.6, 1.95), 24, 4.0),
}
if SHOT in CAMS:
    p, l, lens, f = CAMS[SHOT]
    c = look.camera(p, l, lens=lens, fstop=f, focus=(Vector(p) - Vector((0.15, 0, 1.4))).length)
    look.render(f'{OUT}/toon_{SHOT}.png')

# ---------------------------------------------------------------- 4.5 s acting shot
if SHOT == 'frames':
    f0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0; f1 = int(sys.argv[3]) if len(sys.argv) > 3 else 135
    sc.render.use_persistent_data = True
    def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
    base = dict(toon.POSES['shoulder_wrench'])
    def P(**kw):
        d = {k: tuple(v) for k, v in base.items()}
        for k, v in kw.items(): d[k.replace('_', '.', 1) if k.count('_') and k.split('_')[-1] in ('L', 'R') else k] = v
        return d
    # key poses (seconds): look at the tank -> turn to camera -> grin + wave -> proud nod
    KEYS = [
        (0.0, P(head=(-2, -4, 34), spine=(-2, 2, 8))),
        (0.7, P(head=(-2, -4, 32), spine=(-2, 2, 8))),
        (1.4, P(head=(-6, -6, 2), spine=(-3, 4, 0))),
        (2.0, P(head=(-8, 4, 0), spine=(-4, 0, 0), **{'shoulder_L': (-15, -100, 0), 'elbow_L': (-40, 0, 0)})),
        (2.4, P(head=(-8, 6, 0), spine=(-4, -2, 0), **{'shoulder_L': (-15, -145, 0), 'elbow_L': (-35, 0, 0), 'wrist_L': (0, 0, -25)})),
        (3.4, P(head=(-6, 6, 0), spine=(-4, -2, 0), **{'shoulder_L': (-15, -145, 0), 'elbow_L': (-35, 0, 0), 'wrist_L': (0, 0, -25)})),
        (3.9, P(head=(4, 0, 0), spine=(-6, 0, 0))),
        (4.5, P(head=(-3, -3, 4), spine=(-5, 2, 2))),
    ]
    def pose_at(t):
        for (ta, A), (tb, B) in zip(KEYS, KEYS[1:]):
            if ta <= t <= tb: return A, B, ease((t - ta) / (tb - ta))
        return KEYS[-1][1], KEYS[-1][1], 0.0
    clouds = [o for o in bpy.data.objects if o.name.startswith('cloud') and o.parent is None]; c0 = {o.name: o.location.copy() for o in clouds}
    trees = [o for o in bpy.data.objects if o.name.startswith('tree') and o.parent is None]
    C0, L0, C1, L1 = Vector((2.3, -5.4, 1.25)), Vector((-0.3, 1.6, 2.0)), Vector((1.15, -3.0, 1.42)), Vector((0.0, 0.6, 1.78))
    cam = look.camera(C0, L0, lens=30, fstop=4.0, focus=4.0)
    os.makedirs(f'{OUT}/frames', exist_ok=True)
    for f in range(f0, f1):
        t = f / 30.0; u = ease(t / 4.5)
        A, B, k = pose_at(t); toon.pose(R, A, B, k)
        # wave: wrist oscillation while the arm is up; breathing; weight shift
        J = R['J']
        if 2.3 <= t <= 3.5: J['wrist.L'].rotation_euler.z += math.radians(28 * math.sin((t - 2.3) * 2 * math.pi * 1.6))
        J['spine'].rotation_euler.x += math.radians(1.2 * math.sin(t * 2 * math.pi * 0.45))
        J['hips'].rotation_euler.y = math.radians(1.5 * math.sin(t * 2 * math.pi * 0.3))
        toon.blink(R, 2 if (1.55 <= t <= 1.66 or 4.05 <= t <= 4.15) else 0)
        toon.set_mouth(R, 'smile' if t < 1.7 else ('grin' if t < 3.9 else ('oh' if t < 4.1 else 'grin')))
        # camera: one continuous eased arc + push-in, focus on Petya
        p = C0.lerp(C1, u); p.x += 0.35 * math.sin(u * math.pi); lk = L0.lerp(L1, u)
        look.aim(cam, p, lk); cam.data.lens = 30 + 6 * u
        cam.data.dof.focus_distance = (p - Vector((0.15, 0, 1.5))).length
        for o in clouds: o.location = c0[o.name] + Vector((t * 0.9, 0, 0))
        for i, o in enumerate(trees): o.rotation_euler = (math.radians(0.6 * math.sin(t * 2.1 + i)), math.radians(0.6 * math.cos(t * 1.7 + i)), 0)
        sc.frame_set(f); look.render(f'{OUT}/frames/{f:04d}.png')
