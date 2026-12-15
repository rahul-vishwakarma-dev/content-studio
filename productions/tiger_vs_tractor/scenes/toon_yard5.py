# V5 (locked cartoon direction, refined): Petya checks his T-34 in the ChTZ yard. Vehicles, factory, props share the toon look.
# usage: python toon_yard5.py still|frames [f0 f1]   (env SPP, PCT override samples / resolution %)
import sys, os, math, random; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'studio', 'toon3d')))
import bpy, bmesh
from mathutils import Vector
from core import *; import core, look, t34, tractor, env, toon
SHOT = sys.argv[1] if len(sys.argv) > 1 else 'wide'
from paths import out_dir; OUT = out_dir('tiger_vs_tractor')
reset()
SPP = int(os.environ.get('SPP', 64))
sun = look.setup(samples=SPP, sun_elev=32, sun_azim=-95, strength=5.5, exposure=0.55)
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
from toon import tube, lathe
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

# ---------------------------------------------------------------- shared art direction helpers
INK2 = coll('INK2')                         # thinner ink line for vehicles / props / factory / trees
def to_ink2(root):
    for o in [root] + list(root.children_recursive):
        for c in list(o.users_collection): c.objects.unlink(o)
        INK2.objects.link(o)
def toonify_all(k=0.22, skip=('toon', 'ink', 'ground')):
    """Give every PBR material the same soft self-lit toon response as the characters (one cohesive look)."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('toonified') or any(m.name.startswith(x) for x in skip): continue
        nt = m.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not out or not bs or not out.inputs['Surface'].links: continue
        src = out.inputs['Surface'].links[0].from_socket
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 0.5
        bc = bs.inputs['Base Color']
        if bc.links: nt.links.new(bc.links[0].from_socket, em.inputs['Color'])
        else: em.inputs['Color'].default_value = bc.default_value
        mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = k
        nt.links.new(src, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
        m['toonified'] = 1

# vehicles keep a little honest wear (cartoon-clean, not muddy)
def cpaint2(name, base, wear=0.6, dirt=0.7, mud=0.5, rough=0.55, edge='#8a8278'):
    return _paint(name, base, wear=wear * 0.5, dirt=dirt * 0.4, mud=mud * 0.3, rough=0.5, edge='#d2c9a8')
for m in (t34, tractor, env): m.paint = cpaint2

# ---------------------------------------------------------------- factory: richer frontage
fac.location = (-1.0, 16.0, 0)
FY = 16.0 - 0.35
glow = toon.toon('warmglow', '#ffcf7a', k=0.95)
for i in range(7):                                    # warm interior glow behind each arched window
    x = -1.0 - 22 + 44 / 7 * (i + 0.5)
    if i != 3: box(f'winglow{i}', (2.6, 0.05, 4.4), (x, FY + 0.55, 4.6), glow, bev=0)
red = toon.toon('banner', '#c0392b', k=0.45); cream = '#f4ecd8'
box('banner', (10.5, 0.06, 1.25), (-1.0, FY - 0.08, 8.35), red, bev=0.01)
decal_text('banner_txt', 'ВСЁ ДЛЯ ФРОНТА!', 0.62, (-1.0, FY - 0.13, 8.3), (math.pi / 2, 0, 0), None, cream)
for x in (-5.4, 3.4):                                  # wall lamps over the gate
    g = empty(f'lamp{x}', (x + 1.2, FY - 0.1, 6.6))
    tube(f'lamparm{x}', (0, 0, 0), (0, -0.7, 0.2), 0.035, 0.035, toon.toon('lampgreen', '#2f4a3a', k=0.3), g)
    lathe(f'lampshade{x}', [(0.0, 0.12), (0.12, 0.08), (0.3, -0.08), (0.0, -0.07)], toon.toon('lampgreen', '#2f4a3a', k=0.3), g, loc=(0, -0.75, 0.15))
    toon.ball(f'bulb{x}', 0.08, (0, -0.75, 0.04), glow, g)
for x in (-13.5, 11.5):                                # drainpipes
    cyl(f'drain{x}', 0.09, 10.0, (x, FY - 0.25, 5.0), toon.toon('pipe', '#4b5a5e', k=0.3), None, n=16, bev=0)
# chimney smoke: soft cartoon puffs (animated in frames mode)
smoke_m = toon.toon('smoke', '#d9d4cc', k=0.7, rough=1.0)
chim = [o for o in bpy.data.objects if 'chim' in o.name.lower()]
cz = max((o.matrix_world.translation.z + o.dimensions.z / 2 for o in chim), default=16.0)
cx, cy = (chim[0].matrix_world.translation.x, chim[0].matrix_world.translation.y) if chim else (8.0, 22.0)
puffs = [toon.ball(f'smoke{i}', 0.6 + 0.25 * i, (cx + 0.5 * i, cy, cz + 0.3 + 0.9 * i), smoke_m, None) for i in range(5)]
# yard dressing: lamp post, pallets, hand cart, crates, barrels, tyre-wheel stack
post = empty('lamppost', (4.4, 6.5, 0))
cyl('post', 0.07, 4.2, (0, 0, 2.1), toon.toon('lampgreen', '#2f4a3a', k=0.3), post, n=16, bev=0)
lathe('postshade', [(0.0, 0.1), (0.1, 0.05), (0.32, -0.1), (0.0, -0.09)], toon.toon('lampgreen', '#2f4a3a', k=0.3), post, loc=(0, 0, 4.25))
toon.ball('postbulb', 0.09, (0, 0, 4.12), glow, post)
for k in range(4):
    for j in range(3): box(f'pallet{k}{j}', (1.2, 0.12, 0.05), (-5.6, 5.6 + j * 0.42, 0.06 + k * 0.14), wood('pallet', '#b28b5c', grain=10), None, bev=0.01)
env.crate('crate1', (3.6, -0.9, 0), 0.4, 0.8, 'ЧТЗ'); env.crate('crate2', (3.4, -0.6, 0.8), 0.7, 0.62)
env.barrel('barrel1', (-4.4, -0.6, 0), '#c7362a'); env.barrel('barrel2', (-3.8, -1.2, 0), '#2f6db3'); env.barrel('barrel3', (-4.9, 0.1, 0), '#c7362a')
env.wheel_stack('wstack', (2.0, 6.0, 0), 4, lambda n, g, l: t34.loose_wheel(n, g, l, '#5d7a37'))

# ---------------------------------------------------------------- vehicles (same builders, refined)
OLIVE = '#5d7a37'
T = t34.t34('t34', OLIVE, '214', 1); TR0 = Vector((-0.5, 2.6, 0)); TROT = math.radians(-35)
T['root'].location = TR0; T['root'].rotation_euler.z = TROT
for o in T['root'].children_recursive:                 # chunkier, painted 76 mm barrel (cartoon proportion)
    if o.name.endswith(('_barrel', '_muzzle')):
        o.scale = (1.3, 1.3, 1.0); o.data.materials.clear(); o.data.materials.append(core.paint(f'paint_{OLIVE}', OLIVE))
deck = empty('deckkit', (-1.55, 0, 1.68), parent=T['root'])
tarp = cyl('tarp', 0.2, 1.9, (0, 0, 0.12), toon.toon('tarp', '#8a7a4e', k=0.3, bump=0.6, bscale=20), deck, (math.pi / 2, 0, 0), 24, bev=0.03)
for y in (-0.6, 0.6): cyl(f'tarprope{y}', 0.205, 0.05, (0, y, 0.12), toon.toon('rope', '#5a4632', k=0.3), deck, (math.pi / 2, 0, 0), 24, bev=0)
for i, y in enumerate((-1.24, -1.24)):
    pass
for i, x in enumerate((-0.9, -0.3)):                   # ammo boxes on the right fender
    b = box(f'ammo{i}', (0.42, 0.28, 0.24), (x, -1.3, 1.25), toon.toon('ammo', '#6b7a3a', k=0.3), T['root'], bev=0.015)
    decal_text(f'ammolbl{i}', '76', 0.09, (x, -1.445, 1.25), (math.pi / 2, 0, 0), T['root'], '#f2e9cf')
TRC = tractor.tractor('tractor', '#2f6db3', '#c7362a', 3); TRC['root'].location = (3.6, 3.6, 0); TRC['root'].rotation_euler.z = math.radians(212)

# ---------------------------------------------------------------- Petya, standing at the tank's front-right fender
bpy.context.view_layer.update()
def tank_local(x, y, z=0.0):
    return T['root'].matrix_world @ Vector((x, y, z))
print('TANKCHECK gun', [tuple(round(c, 2) for c in o.matrix_world.translation) for o in T['root'].children_recursive if o.name.endswith('_muzzle')], 'front', tuple(tank_local(3, 0)))
P0 = tank_local(1.55, -2.02); FACE_TANK = math.degrees(TROT) + 180
R = toon.engineer('petya', (P0.x, P0.y, 0.0), math.radians(FACE_TANK))
W = toon.wrench('wrench', R['J']['wrist.R'], (0, -0.03, -0.09), (math.pi + 0.15, 0, 0), toon.ink_coll())
toon.set_mouth(R, 'smile')

# ---------------------------------------------------------------- ink: characters 3.2 px, world 1.6 px
for root in (T['root'], TRC['root'], fac):
    to_ink2(root)
for o in bpy.data.objects:
    if o.name.startswith(('tree', 'crate', 'barrel', 'wstack', 'pallet', 'lamp', 'post', 'drain', 'banner', 'deckkit', 'tarp', 'ammo')) and o.users_collection and o.users_collection[0].name not in ('INK', 'INK2'):
        for c in list(o.users_collection): c.objects.unlink(o)
        INK2.objects.link(o)
toonify_all()
ls = toon.freestyle(2.8)
fs = sc.view_layers[0].freestyle_settings
l2 = fs.linesets.new('world'); l2.select_by_collection = True; l2.collection = INK2; l2.select_by_visibility = True
l2.select_silhouette = True; l2.select_border = False; l2.select_crease = False; l2.select_contour = True; l2.select_external_contour = True
l2.linestyle.color = rgb('#2a2018')[:3]; l2.linestyle.thickness = 1.6
try: l2.linestyle.caps = 'ROUND'
except Exception: pass

def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
STAND = {'shoulder.R': (-60, 0, -10), 'elbow.R': (-70, 0, 0), 'shoulder.L': (-6, 0, 10), 'elbow.L': (-22, 0, 0), 'head': (14, 0, 0), 'spine': (-4, 0, 0)}
C0, L0 = Vector((2.7, -4.5, 1.28)), Vector((-0.7, 1.4, 1.35))
C1, L1 = Vector((1.35, -3.15, 1.45)), Vector((-0.45, 0.5, 1.5))
STILL_POSE = {'shoulder.R': (-10, 0, -8), 'elbow.R': (-30, 0, 0), 'shoulder.L': (-80, 0, 22), 'elbow.L': (-8, 0, 0), 'wrist.L': (20, 0, 0),
              'spine': (-3, 0, -48), 'head': (-6, 4, -62), 'hips': (0, 0, -30)}
if SHOT == 'still':
    toon.pose(R, STILL_POSE)
    toon.set_mouth(R, 'grin'); toon.brow(R, 0.008, 6); toon.gaze(R, 4, 2)
    cp = tank_local(float(os.environ.get('CX', 4.0)), float(os.environ.get('CY', -4.8)), 1.3)
    look.camera(cp, tank_local(float(os.environ.get('LX', 1.4)), -0.8, float(os.environ.get('LZ', 2.15))), lens=float(os.environ.get('LENS', 26)), fstop=5.6, focus=(cp - Vector((P0.x, P0.y, 1.5))).length)
    look.render(f'{OUT}/v5_still.png')

# ---------------------------------------------------------------- 4.5 s: tap-tap check, turn to camera, pat the tank, wink + nod
if SHOT == 'frames':
    f0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0; f1 = int(sys.argv[3]) if len(sys.argv) > 3 else 135
    sc.render.use_persistent_data = True
    CHECK = {'shoulder.R': (-92, 0, -14), 'elbow.R': (-38, 0, 0), 'shoulder.L': (-8, 0, 10), 'elbow.L': (-25, 0, 0),
             'spine': (6, 0, 0), 'head': (14, 0, 6), 'hips': (0, 0, 0)}
    LISTEN = dict(CHECK, head=(4, -10, 10), spine=(2, 0, 0))
    PRESENT = dict(STILL_POSE)
    PROUD = dict(STILL_POSE, **{'shoulder.R': (-25, 0, -12), 'elbow.R': (-145, 0, 8), 'head': (-8, 0, -60)})
    KEYS = [(0.0, CHECK), (1.2, CHECK), (1.45, LISTEN), (2.25, PRESENT), (3.35, PRESENT), (4.05, PROUD), (4.5, PROUD)]
    def pose_at(t):
        for (ta, A), (tb, B) in zip(KEYS, KEYS[1:]):
            if ta <= t <= tb: return A, B, ease((t - ta) / (tb - ta))
        return KEYS[-1][1], KEYS[-1][1], 0.0
    Wrot0, Wrot1 = (math.pi + 0.15, 0, 0), (math.pi + 0.75, 0.0, 0.35)
    clouds = [o for o in bpy.data.objects if o.name.startswith('cloud') and o.parent is None]; c0 = {o.name: o.location.copy() for o in clouds}
    trees = [o for o in bpy.data.objects if o.name.startswith('tree') and o.parent is None]
    p0 = {o.name: o.location.copy() for o in puffs}
    CA, LA = tank_local(4.5, -5.3, 1.22), tank_local(1.5, -0.9, 2.05)
    CB, LB = tank_local(3.55, -4.25, 1.36), tank_local(1.35, -1.2, 1.95)
    cam = look.camera(CA, LA, lens=26, fstop=4.5, focus=4.0)
    FR = os.environ.get('OUTDIR', f'{OUT}/frames5'); os.makedirs(FR, exist_ok=True)
    OPT = os.environ.get('OPT', 'base').split('+'); cyc = sc.cycles
    if 'lighttree0' in OPT: cyc.use_light_tree = False
    if 'nocaustics' in OPT: cyc.caustics_reflective = False; cyc.caustics_refractive = False; cyc.blur_glossy = 1.0
    if 'oidnfast' in OPT: cyc.denoising_prefilter = 'FAST'
    if 'noaobevel' in OPT:   # measurement only: how much time the ray-traced AO + Bevel shader nodes cost
        for m in bpy.data.materials:
            if not m.use_nodes: continue
            for n in list(m.node_tree.nodes):
                if n.type in ('AMBIENT_OCCLUSION', 'BEVEL'):
                    for o in n.outputs:
                        for l in list(o.links): m.node_tree.links.remove(l)
    if 'nofs' in OPT: sc.render.use_freestyle = False   # measurement only: Freestyle ink-line cost
    if 'nodenoise' in OPT: cyc.use_denoising = False   # measurement only: OIDN cost
    if 'threads2' in OPT: sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
    J = R['J']
    for f in range(f0, f1):
        t = f / 30.0; u = ease(t / 4.5)
        A, B, k = pose_at(t); toon.pose(R, A, B, k)
        # two wrench taps on the fender (anticipation up, hit down), with a small body follow-through
        for tc in (0.45, 0.95):
            d = t - tc
            if -0.22 < d < 0.18:
                hit = math.exp(-(d / 0.07) ** 2); J['shoulder.R'].rotation_euler.x += math.radians(30 * hit) - math.radians(10 * math.exp(-((d + 0.13) / 0.06) ** 2))
                J['spine'].rotation_euler.x += math.radians(3 * hit)
        # pats on the tank with the free hand while grinning at us
        if 2.35 <= t <= 3.3: J['shoulder.L'].rotation_euler.x += math.radians(7 * max(0, math.sin((t - 2.35) * 2 * math.pi * 2.1)))
        # nod
        if 3.75 <= t <= 4.35: J['head'].rotation_euler.x += math.radians(12 * math.sin((t - 3.75) / 0.6 * math.pi))
        # breathing + weight shift
        J['spine'].rotation_euler.x += math.radians(1.2 * math.sin(t * 2 * math.pi * 0.45))
        J['hips'].rotation_euler.y += math.radians(1.4 * math.sin(t * 2 * math.pi * 0.3))
        W.rotation_euler = Vector(Wrot0).lerp(Vector(Wrot1), ease((t - 3.4) / 0.65))
        # face: concentration -> listening -> surprise/joy -> grin -> wink
        if t < 1.2: toon.blink(R, 1); toon.brow(R, -0.004, -10); toon.gaze(R, 0, -14); toon.set_mouth(R, 'smile')
        elif t < 1.5: toon.blink(R, -10.0); toon.brow(R, 0.004, 4); toon.gaze(R, 10, -4); toon.set_mouth(R, 'smile')
        elif t < 1.85: toon.blink(R, -45.0); toon.brow(R, 0.016, 10); toon.gaze(R, 0, 2); toon.set_mouth(R, 'oh')
        else:
            toon.blink(R, 0); toon.brow(R, 0.008, 6); toon.gaze(R, 4, 2); toon.set_mouth(R, 'grin')
            if 3.45 <= t <= 3.8: toon.blink(R, 2, side='L'); toon.brow(R, 0.004, -4)
        if 2.9 <= t <= 2.97: toon.blink(R, 2)
        # camera: one continuous eased push-in with a slight arc; focus on Petya's face
        p = CA.lerp(CB, u); lk = LA.lerp(LB, u); look.aim(cam, p, lk); cam.data.lens = 26 + 4 * u
        cam.data.dof.focus_distance = (p - Vector((P0.x, P0.y, 1.55))).length
        for o in clouds: o.location = c0[o.name] + Vector((t * 0.9, 0, 0))
        for i, o in enumerate(trees): o.rotation_euler = (math.radians(0.7 * math.sin(t * 2.1 + i)), math.radians(0.7 * math.cos(t * 1.7 + i)), 0)
        for i, o in enumerate(puffs):
            ph = ((t * 0.35 + i / len(puffs)) % 1.0); o.location = p0[puffs[0].name] + Vector((ph * 2.6, 0, ph * 4.0)); o.scale = [0.5 + ph * 1.6] * 3
        sc.frame_set(f); look.render(f'{FR}/{f:04d}.png')
