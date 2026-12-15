# V6 "stick-hybrid" sample: illustrated Petya in a dense, dimensional ChTZ yard. 3 shots, 4.5 s, 1080x1920 @ 30 fps.
# Story beat: Petya walks up to his T-34, winds up and knocks a proud idler-hub nut home with his big wrench
# (spark + dust + nut seats), reacts, then turns to camera: wrench on shoulder, thumbs-up, wink.
# usage: python yard6.py frames f0 f1 | still f     (env SPP, PCT, OUTDIR)
import os, sys, os, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'studio', 'toon3d')))
MODE = sys.argv[1] if len(sys.argv) > 1 else 'still'
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'toon_yard5.py')).read()
exec(compile(_src[:_src.index('# ---------------------------------------------------------------- Petya')], 'yard5_world', 'exec'))
import hybrid
bpy.context.view_layer.update()
def tank_local(x, y, z=0.0): return T['root'].matrix_world @ Vector((x, y, z))
sun_obj = [o for o in bpy.data.objects if o.type == 'LIGHT'][0]; hybrid.set_sun(sun_obj)
sc.cycles.transparent_max_bounces = 16
CEL = hybrid.cel; HULL = hybrid.hull
random.seed(42)

# ================================================================ WORLD v6
# --- muddy yard ground: packed earth, wet darker ruts, gravel speckle (no repeating cobble pattern)
def mud_mat():
    m = bpy.data.materials.new('ground_mud'); m.use_nodes = True; nt = m.node_tree; L = nt.links
    bs = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord')
    n1 = core._noise(nt, 0.6, 6, 0.6); n2 = core._noise(nt, 4.0, 8, 0.7)
    base = core._ramp(nt, n1.outputs['Fac'], [(0.35, rgb('#6e4a30')), (0.5, rgb('#8c6442')), (0.68, rgb('#a27a52'))])
    wet = core._ramp(nt, n2.outputs['Fac'], [(0.42, (0, 0, 0, 1)), (0.58, (1, 1, 1, 1))])
    col = core.mix(nt, base.outputs[0], rgb('#5a3b26'), wet.outputs[0], 'MIX')
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 38; L.new(tc.outputs['Object'], vo.inputs['Vector'])
    grav = core._ramp(nt, vo.outputs['Distance'], [(0.0, (1, 1, 1, 1)), (0.12, (0, 0, 0, 1))])
    gn = core._noise(nt, 2.0, 3, 0.5); gm = core._ramp(nt, gn.outputs['Fac'], [(0.55, (0, 0, 0, 1)), (0.7, (0.6, 0.6, 0.6, 1))])
    gk = nt.nodes.new('ShaderNodeMath'); gk.operation = 'MULTIPLY'; L.new(grav.outputs[0], gk.inputs[0]); L.new(gm.outputs[0], gk.inputs[1])
    col = core.mix(nt, col, rgb('#a58d6c'), gk.outputs[0])
    L.new(col, bs.inputs['Base Color'])
    rr = core._ramp(nt, n2.outputs['Fac'], [(0.42, (0.85, 0.85, 0.85, 1)), (0.58, (0.45, 0.45, 0.45, 1))]); L.new(rr.outputs[0], bs.inputs['Roughness'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.5; b.inputs['Distance'].default_value = 0.04
    hh = core.mix(nt, n2.outputs['Fac'], grav.outputs[0], gm.outputs[0]); L.new(hh, b.inputs['Height']); L.new(b.outputs[0], bs.inputs['Normal'])
    return m
gnd.data.materials.clear(); gnd.data.materials.append(mud_mat())

# --- puddles (reflect the sky), each with a darker wet rim
pud = bpy.data.materials.new('puddle'); pud.use_nodes = True; pb = pud.node_tree.nodes['Principled BSDF']
pb.inputs['Base Color'].default_value = rgb('#3c3a3a'); pb.inputs['Roughness'].default_value = 0.04
rim = CEL('wetrim', '#4e3322', shade=0.8, k=0.5)
def blob(name, loc, rx, ry, mat, z, seed, n=40):
    random.seed(seed); bm = bmesh.new(); vs = []
    ph = [random.uniform(0, math.tau) for _ in range(3)]
    for i in range(n):
        a = math.tau * i / n; r = 1 + 0.18 * math.sin(2 * a + ph[0]) + 0.1 * math.sin(3 * a + ph[1]) + 0.06 * math.sin(5 * a + ph[2])
        vs.append(bm.verts.new((rx * r * math.cos(a), ry * r * math.sin(a), 0)))
    bm.faces.new(vs); return obj_from_bm(name, bm, mat, None, (loc[0], loc[1], z))
for i, (x, y, rx, ry) in enumerate([(4.6, -3.3, 0.9, 0.5), (1.8, -4.6, 0.6, 0.35), (6.8, -1.2, 1.1, 0.6), (-2.6, -2.8, 0.8, 0.45), (8.5, -4.5, 0.7, 0.4), (0.2, 6.5, 1.4, 0.6)]):
    p = tank_local(x, y)
    blob(f'puddle{i}', p, rx, ry, pud, 0.012, i).rotation_euler.z = random.uniform(0, 3)
    blob(f'wet{i}', p, rx * 1.28, ry * 1.35, rim, 0.006, i + 50).rotation_euler.z = random.uniform(0, 3)

# --- rocks, gravel clumps, scrap and debris (story: a working tank yard)
rock_mats = [CEL(f'rock{i}', c, shade=0.7, k=0.45) for i, c in enumerate(['#8d8479', '#a39a8c', '#6f675f', '#b3a48a'])]
def rock(name, loc, s, seed):
    random.seed(seed); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=s, location=loc)
    o = bpy.context.active_object; o.name = name
    for v in o.data.vertices: v.co *= random.uniform(0.75, 1.2)
    o.scale = (random.uniform(0.8, 1.4), random.uniform(0.7, 1.2), random.uniform(0.45, 0.8)); o.rotation_euler = (0, 0, random.uniform(0, 6))
    o.data.materials.append(random.choice(rock_mats)); return o
for i in range(260):                       # scattered through the action area and the foreground
    lx, ly = random.uniform(-4, 11), random.uniform(-7.5, -1.6)
    if 1.0 < lx < 3.6 and -3.0 < ly < -1.6: continue      # keep Petya's working spot clear
    s = random.choice([0.03, 0.04, 0.05, 0.07, 0.1, 0.16]) * random.uniform(0.8, 1.3)
    p = tank_local(lx, ly); rock(f'rock{i}', (p.x, p.y, s * 0.25), s, i)
scrap = CEL('scrap', '#6a5f56', shade=0.7, k=0.4); rust = CEL('rust', '#9c5a33', shade=0.7, k=0.4)
for i in range(22):
    lx, ly = random.uniform(-3, 10), random.uniform(-7, -2.2)
    if 0.8 < lx < 3.8 and -3.2 < ly < -1.6: continue
    p = tank_local(lx, ly); k = i % 3
    if k == 0: o = box(f'plate{i}', (random.uniform(0.25, 0.5), random.uniform(0.15, 0.35), 0.015), (p.x, p.y, 0.02), random.choice([scrap, rust]), bev=0.004)
    elif k == 1: o = cyl(f'pipe{i}', 0.035, random.uniform(0.4, 0.9), (p.x, p.y, 0.035), random.choice([scrap, rust]), None, (math.pi / 2, 0, 0), 12, bev=0)
    else: o = cyl(f'bolt{i}', 0.025, 0.06, (p.x, p.y, 0.03), scrap, None, (0, 0, 0), 6, bev=0.003)
    o.rotation_euler.z = random.uniform(0, 6); o.rotation_euler.x += random.uniform(-0.15, 0.15)

# --- tank components: spare track run, track links pile, a spare road wheel leaning on a crate, toolbox
steel = CEL('trackmetal', '#5b5853', shade=0.68, k=0.35)
def track_link(name, loc, rot, parent=None):
    g = empty(name, loc, rot, parent)
    box(name + '_p', (0.5, 0.17, 0.05), (0, 0, 0.025), steel, g, bev=0.01)
    box(name + '_g', (0.08, 0.15, 0.07), (0, 0, 0.07), steel, g, bev=0.01)
    cyl(name + '_pin', 0.022, 0.56, (0, 0.08, 0.03), steel, g, (0, math.pi / 2, 0), 10, bev=0)
    return g
run = empty('spare_run', tank_local(4.4, -1.0), (0, 0, TROT + 0.3))
for k in range(9): track_link(f'trk{k}', (0, k * 0.18 - 0.7, 0), (0, 0, 0), run)
for k in range(5): track_link(f'trkpile{k}', tank_local(6.2 + 0.1 * k, 0.4 + 0.05 * k, 0.07 * k), (0.2 * (k % 2), 0, random.uniform(0, 3)))
env.crate('crate_fg', tank_local(5.6, -3.4), TROT + 0.4, 0.55, 'ЧТЗ'); env.crate('crate_fg2', tank_local(6.3, -2.6), TROT - 0.3, 0.5)
spw = empty('spare_wheel', tank_local(5.25, -2.9, 0.42), (math.radians(78), 0, TROT + 0.4)); t34.loose_wheel('spw', spw, (0, 0, 0), '#5d7a37')
tb = empty('toolbox', tank_local(6.3, -2.6, 0.58), (0, 0, TROT - 0.3))
box('tb_body', (0.42, 0.2, 0.16), (0, 0, 0.08), CEL('toolred', '#b8372b', shade=0.72), tb, bev=0.012)
tube('tb_handle', (-0.12, 0, 0.17), (0.12, 0, 0.17), 0.012, 0.012, steel, tb)
cyl('oilcan', 0.08, 0.22, tank_local(5.15, -3.75, 0.11), CEL('oilcan', '#d6a54a', shade=0.72), None, (0, 0, 0), 16, bev=0.01)
tube('oilspout', (0, 0, 0), (0.12, 0, 0.12), 0.012, 0.006, CEL('oilcan', '#d6a54a', shade=0.72), empty('osp', tank_local(5.15, -3.75, 0.21)))
env.barrel('barrel_fg', tank_local(7.4, -4.2), '#c7362a'); env.barrel('barrel_fg2', tank_local(7.95, -3.6), '#2f6db3')
env.barrel('barrel_tip', tank_local(8.6, -5.3), '#6b7a3a', tipped=True) if 'tipped' in env.barrel.__code__.co_varnames else None

# --- the interaction target: a proud nut on the right idler hub (gets knocked home)
NUT0 = Vector((2.52, -1.53, 0.64)); NUT1 = Vector((2.52, -1.43, 0.64))
nut = cyl('idler_nut', 0.075, 0.12, tank_local(*NUT0), CEL('nutsteel', '#7f888e', shade=0.7, k=0.3), None, (math.pi / 2, 0, TROT), 6, bev=0.008)
nut.parent = None; HULL(nut, 0.008)

# --- weeds and grass: clumps at rocks, edges, under the tank, and big foreground weeds (animated sway)
tufts((-6, 12, -9, -4), 160, 11, (0.1, 0.32), '#6f9a2e'); tufts((-6, 12, -4, 0.5), 90, 12, (0.08, 0.26), '#7fa83a')
fg_weeds = []
def weed(name, loc, h, seed):
    random.seed(seed); bm = bmesh.new()
    for k in range(random.randint(9, 15)):
        a = random.random() * math.tau; lean = random.uniform(0.05, 0.25); hh = h * random.uniform(0.6, 1.0)
        tip = Vector((math.cos(a) * lean, math.sin(a) * lean, hh)); w = 0.02 * h / 0.4
        v1 = bm.verts.new((-w * math.sin(a), w * math.cos(a), 0)); v2 = bm.verts.new((w * math.sin(a), -w * math.cos(a), 0))
        v3 = bm.verts.new(tip * 0.5 + Vector((0, 0, 0.02))); v4 = bm.verts.new(tip)
        bm.faces.new((v1, v2, v3)); bm.faces.new((v3, v4, v2))
    o = obj_from_bm(name, bm, CEL('weed', '#5e8f2c', shade=0.7, k=0.4), None, loc)
    for k in range(random.randint(1, 3)):     # dandelion heads
        toon.ball(f'{name}_fl{k}', 0.025, (random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), h * random.uniform(0.7, 1.0)), CEL('dandelion', '#f2c230', shade=0.8), o)
    fg_weeds.append(o); return o
for i in range(26):
    lx, ly = random.uniform(-2, 10), random.uniform(-7.5, -2.4)
    if 0.8 < lx < 3.8 and -3.2 < ly < -1.6: continue
    p = tank_local(lx, ly); weed(f'weed{i}', (p.x, p.y, 0), random.uniform(0.25, 0.55), 100 + i)

# --- gantry crane behind the tank: legs, beam, trolley, chain + hook carrying a road wheel (sways)
crane_m = CEL('crane', '#d9a43a', shade=0.7, k=0.35); dk = CEL('cranedark', '#3c3a36', shade=0.7)
CR = empty('crane', (-3.0, 9.0, 0))
for x in (-5.0, 5.0):
    for dy in (-1.1, 1.1): tube(f'cleg{x}{dy}', (x, dy, 0), (x, 0, 7.0), 0.12, 0.1, crane_m, CR)
    box(f'cfoot{x}', (0.6, 2.6, 0.25), (x, 0, 0.12), dk, CR, bev=0.03)
    for z in (2.5, 5.0): box(f'cbrace{x}{z}', (0.12, 1.8 - z * 0.15, 0.1), (x, 0, z), crane_m, CR, bev=0.01)
box('cbeam', (11.2, 0.55, 0.65), (0, 0, 7.25), crane_m, CR, bev=0.04)
for i in range(12): box(f'cweb{i}', (0.08, 0.6, 0.6), (-5 + i * 0.9, 0, 7.25), dk, CR, bev=0.005)
trolley = box('ctrolley', (0.9, 0.9, 0.45), (1.5, 0, 6.75), dk, CR, bev=0.03)
hook_piv = empty('hookpiv', (1.5, 0, 6.5), parent=CR)
for i in range(16): tube(f'chain{i}', (0, 0, -0.18 * i), (0, 0, -0.18 * i - 0.16), 0.03, 0.03, dk, hook_piv, n=8)
hk = empty('hook', (0, 0, -2.95), parent=hook_piv)
tube('hookbody', (0, 0, 0), (0, 0, -0.35), 0.06, 0.05, dk, hk); lathe('hookcurl', [(0.12, -0.35), (0.16, -0.45), (0.12, -0.55), (0.05, -0.55)], dk, hk, n=16)
hwl = empty('hookwheel', (0, 0, -0.95), (math.pi / 2, 0, 0.4), hk); t34.loose_wheel('hw', hwl, (0, 0, 0), '#5d7a37')
banner_c = empty('cranesign', (0, -0.3, 7.25), parent=CR)
box('csign', (2.6, 0.05, 0.42), (0, 0, 0), CEL('signred', '#c0392b', shade=0.75), banner_c, bev=0.01)
decal_text('csign_t', 'ГРУЗ 5т', 0.3, (0, -0.04, -0.02), (math.pi / 2, 0, 0), banner_c, '#f4ecd8')

# --- red flag on a pole by the gate + a pennant on the tank's antenna (both flutter)
def cloth(name, w, h, nx, ny, color, parent, loc):
    bm = bmesh.new(); V = [[bm.verts.new((w * i / nx, 0, -h * j / ny)) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx): bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    o = obj_from_bm(name, bm, CEL(name + 'm', color, shade=0.72, k=0.3), parent, loc, smooth=True)
    o['rest'] = [tuple(v.co) for v in o.data.vertices]; o['w'] = w; return o
FP = empty('flagpole', (7.6, 8.4, 0))
cyl('fpole', 0.06, 9.0, (0, 0, 4.5), CEL('polegrey', '#d9d5cc', shade=0.75), FP, n=12, bev=0); toon.ball('fknob', 0.12, (0, 0, 9.05), CEL('brass6', '#e0b04e'), FP)
flag = cloth('flag', 3.0, 1.9, 30, 16, '#c8302a', FP, (0.06, 0, 8.9))
ant = empty('antenna', (-2.35, 0.75, 1.18), parent=T['root'])
cyl('ant_rod', 0.012, 2.1, (0, 0, 1.05), dk, ant, n=8, bev=0)
pennant = cloth('pennant', 0.7, 0.32, 14, 6, '#d23a2c', ant, (0.015, 0, 2.05))
FLAGS = [(flag, 3.0, 0.22, 2.2), (pennant, 0.7, 0.06, 3.4)]
def flutter(t):
    for o, w, amp, spd in FLAGS:
        me = o.data
        for v, r in zip(me.vertices, o['rest']):
            u = r[0] / w; ph = 6.0 * u - spd * t * 2.2
            v.co = (r[0] * (1 - 0.04 * u * (1 + math.sin(ph))), amp * u * math.sin(ph) + 0.4 * amp * u * math.sin(2.3 * ph + r[2] * 3), r[2] - 0.05 * u * u)
        me.update()

# --- tractor exhaust puffs + dust FX pool (used at the hit)
TX = [o for o in TRC['root'].children_recursive if 'exhaust' in o.name.lower() or 'stack' in o.name.lower()]
bpy.context.view_layer.update()
EXH = (TX[0].matrix_world.translation + Vector((0, 0, 0.5))) if TX else Vector((3.4, 4.2, 2.4))
smk2 = CEL('exhaust', '#8b8781', shade=0.75, k=0.6)
exh = [toon.ball(f'exh{i}', 0.18, EXH, smk2, None) for i in range(5)]
dust_m = bpy.data.materials.new('dust'); dust_m.use_nodes = True; _db = dust_m.node_tree.nodes['Principled BSDF']; _db.inputs['Base Color'].default_value = rgb('#9c7b58'); _db.inputs['Alpha'].default_value = 0.35; _db.inputs['Roughness'].default_value = 1.0
dust = [toon.ball(f'dust{i}', 0.05, (0, 0, -5), dust_m, None) for i in range(9)]
spark_m = hybrid.cel('spark', '#fff2a8', shade=1.0, k=0.0)
spark = empty('spark', (0, 0, -5))
for i in range(8):
    a = math.tau * i / 8; o = tube(f'spk{i}', (0, 0, 0), (0.0, 0.22 * math.cos(a) * (1.3 if i % 2 else 0.7), 0.22 * math.sin(a) * (1.3 if i % 2 else 0.7)), 0.018, 0.002, spark_m, spark, n=6)

# --- far backdrop: hazy distant works (chimneys, sheds) and a low hill line for depth
haze = [CEL(f'haze{i}', c, shade=0.92, k=0.85) for i, c in enumerate(['#9fb4c6', '#b6c6d2', '#c9d5dd'])]
for i in range(14):
    x = -40 + i * 6.5 + random.uniform(-2, 2); y = 46 + random.uniform(0, 14); hm = haze[min(2, int((y - 46) / 5))]
    box(f'farshed{i}', (random.uniform(4, 8), 3, random.uniform(3, 7)), (x, y, 1.5), hm, bev=0)
    if i % 3 == 0: cyl(f'farchim{i}', 0.5, random.uniform(12, 18), (x + 1, y, 7), hm, None, n=12, bev=0)
for i in range(7): toon.ball(f'hill{i}', 14, (-60 + i * 20, 80, -8), haze[2], None, scale=(1.6, 0.6, 0.7))

# --- ring of distant works, poplars and a yard fence all round (no empty horizon from any camera)
C0 = tank_local(2.5, -2.0)
fence_m = CEL('fence', '#8a6a48', shade=0.72, k=0.35)
for i in range(64):
    a_ = math.tau * i / 64; r_ = 16.0; x_, y_ = C0.x + r_ * math.cos(a_), C0.y + r_ * math.sin(a_)
    if y_ > 12: continue
    box(f'fencep{i}', (0.12, 0.12, 1.6), (x_, y_, 0.8), fence_m, bev=0.01)
    a2 = math.tau * (i + 1) / 64; x2, y2 = C0.x + r_ * math.cos(a2), C0.y + r_ * math.sin(a2)
    for z_ in (0.55, 1.25):
        o = box(f'fencer{i}{z_}', (math.hypot(x2 - x_, y2 - y_), 0.06, 0.14), ((x_ + x2) / 2, (y_ + y2) / 2, z_), fence_m, bev=0.005); o.rotation_euler.z = math.atan2(y2 - y_, x2 - x_)
poplar = CEL('poplar', '#5f8f3a', shade=0.72, k=0.4)
for i in range(46):
    a_ = math.tau * i / 46 + random.uniform(-0.05, 0.05); r_ = random.uniform(30, 44); x_, y_ = C0.x + r_ * math.cos(a_), C0.y + r_ * math.sin(a_)
    if y_ > 14: continue
    if i % 2: box(f'ringshed{i}', (random.uniform(5, 9), random.uniform(4, 7), random.uniform(3, 8)), (x_, y_, 2.0), haze[i % 3], bev=0)
    else: toon.ball(f'ringtree{i}', random.uniform(2.0, 3.2), (x_, y_, 3.5), poplar if r_ < 36 else haze[0], None, scale=(0.7, 0.7, 1.6))
    if i % 7 == 0: cyl(f'ringchim{i}', 0.6, random.uniform(12, 18), (x_ + 2, y_, 7), haze[1], None, n=12, bev=0)
# --- clouds: fuller, shaded cumulus (cel shaded so they read as volumes, not flat cut-outs)
cmat = CEL('cloud6', '#fdfaf4', shade=0.8, k=0.25)
for o in bpy.data.objects:
    if o.name.startswith('cloud') and o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(cmat)
for i, (x, y, z, s) in enumerate([(-8, 60, 22, 2.6), (24, 66, 30, 3.2), (-30, 62, 26, 2.2)]):
    cloud(f'cloudB{i}', (x, y, z), s, 30 + i)
for o in bpy.data.objects:
    if o.name.startswith('cloudB') and o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(cmat)

# --- one cohesive look: PBR -> soft toon; ink hulls on vehicles and hero props
toonify_all(k=0.2)
def hull_tree(root, t):
    for o in [root] + list(root.children_recursive):
        if o.type == 'MESH' and len(o.data.polygons) and o.dimensions.length > 0.12: HULL(o, t)
for r, t in ((T['root'], 0.016), (TRC['root'], 0.016), (run, 0.01), (spw, 0.01), (tb, 0.008), (CR, 0.03), (FP, 0.02)):
    hull_tree(r, t)
for nm in ('crate_fg', 'crate_fg2', 'barrel_fg', 'barrel_fg2', 'crate1', 'crate2', 'barrel1', 'barrel2', 'barrel3'):
    if nm in bpy.data.objects: hull_tree(bpy.data.objects[nm], 0.012)

# ================================================================ PETYA v6 + wrench
R = hybrid.petya('petya', (0, 0, 0), 0.0); J = R['J']
hand_m = None
W = toon.wrench('wrench', J['wrist.R'], (0, -0.02, -0.05), (math.pi / 2, 0, 0), coll('PROPS'))
for o in W.children:
    if o.type == 'MESH': HULL(o, 0.008)
def facing(d): return math.atan2(d.x, -d.y)

# ---------------------------------------------------------------- poses (degrees, joint: x, y, z)
P_WALK = {'shoulder.R': (-20, 0, -8), 'elbow.R': (-30, 0, 0), 'shoulder.L': (10, 0, 8), 'elbow.L': (-20, 0, 0), 'head': (4, 0, 0)}
P_SET = {'spine': (12, 0, 0), 'head': (14, 0, 0), 'shoulder.R': (-40, 0, -10), 'elbow.R': (-60, 0, 0), 'wrist.R': (-10, 0, 0),
         'shoulder.L': (-20, 0, 18), 'elbow.L': (-40, 0, 0), 'hip.L': (-10, 0, 3), 'knee.L': (16, 0, 0), 'hip.R': (8, 0, -3), 'knee.R': (6, 0, 0)}
P_WIND = {'spine': (-8, 0, 6), 'head': (8, 0, -4), 'shoulder.R': (-175, 0, -15), 'elbow.R': (-70, 0, 0), 'wrist.R': (-40, 0, 0),
          'shoulder.L': (-55, 0, 25), 'elbow.L': (-30, 0, 0), 'hips': (0, 0, 6), 'hip.L': (-14, 0, 3), 'knee.L': (20, 0, 0), 'hip.R': (10, 0, -3), 'knee.R': (12, 0, 0)}
P_HIT = {'spine': (38, 0, -4), 'head': (8, 0, 2), 'shoulder.R': (-58, 0, -6), 'elbow.R': (-12, 0, 0), 'wrist.R': (-15, 0, 0),
         'shoulder.L': (-5, 0, 35), 'elbow.L': (-45, 0, 0), 'hips': (0, 0, -6), 'hip.L': (-56, 0, 3), 'knee.L': (90, 0, 0), 'hip.R': (-40, 0, -3), 'knee.R': (85, 0, 0)}
P_RECOIL = {'spine': (6, 0, 0), 'head': (-6, 0, 4), 'shoulder.R': (-75, 0, -12), 'elbow.R': (-55, 0, 0), 'wrist.R': (-25, 0, 0),
            'shoulder.L': (-30, 0, 30), 'elbow.L': (-70, 0, 0), 'hip.L': (-8, 0, 3), 'knee.L': (10, 0, 0), 'hip.R': (6, 0, -3), 'knee.R': (6, 0, 0)}
P_PROUD = {'spine': (-3, 0, 0), 'head': (-2, 0, 0), 'shoulder.R': (-35, 0, -28), 'elbow.R': (-140, 0, 0), 'wrist.R': (-60, 0, 0),
           'shoulder.L': (-55, 0, 18), 'elbow.L': (-35, 0, 0), 'wrist.L': (0, 0, 0), 'hip.L': (0, 0, 4), 'hip.R': (0, 0, -4)}

CROUCH = float(os.environ.get('CROUCH', 0.134))
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def ease5(u): u = min(max(u, 0.0), 1.0); return u ** 3 * (u * (6 * u - 15) + 10)
def easein(u): u = min(max(u, 0.0), 1.0); return u ** 3
def easeout(u): u = min(max(u, 0.0), 1.0); return 1 - (1 - u) ** 3
B = hybrid.blend

# positions in tank-local space
STAND = Vector((float(os.environ.get('SX', 2.691)), float(os.environ.get('SY', -2.278)))); START = Vector((5.0, -3.9))
NUTW = tank_local(*NUT0)
def petya_place(p2, yaw_extra=0.0):
    w = tank_local(p2.x, p2.y); d = T['root'].matrix_world.to_3x3() @ Vector((-0.9, 1.0, 0.0))
    R['root'].location = (w.x, w.y, 0); R['root'].rotation_euler.z = facing(d.normalized()) + yaw_extra
CAMW = None   # set per shot (for turning to camera)

def state(t):
    """Returns pose dict, root placement and face state for time t (seconds)."""
    face = dict(expr='neutral'); hands = ('fist', 'fist'); yaw = 0.0; lift = 0.0; pos = STAND
    if t < 1.1:                                       # S1: walk in, wrench down in the right hand
        u = ease(t / 1.1); pos = START.lerp(STAND, u)
        ph = t / 1.1 * 3.0 * math.pi; sw = math.sin(ph) * (1 - ease((t - 0.85) / 0.25))
        P = dict(P_WALK); P['hip.L'] = (-26 * sw, 0, 3); P['hip.R'] = (26 * sw, 0, -3)
        P['knee.L'] = (max(0, 30 * math.sin(ph + 0.9)) * (1 - u * 0.3), 0, 0); P['knee.R'] = (max(0, -30 * math.sin(ph + 0.9)) * (1 - u * 0.3), 0, 0)
        P['shoulder.L'] = (24 * sw, 0, 8); P['shoulder.R'] = (-20 - 14 * sw, 0, -8); P['spine'] = (4, 0, 3 * sw)
        lift = abs(math.sin(ph)) * 0.025
        P = B(P, P_SET, ease((t - 0.8) / 0.3))
        face = dict(expr='neutral', gaze=(0.4, -0.5)) if t < 0.55 else dict(expr='confident', gaze=(0.2, -0.8))
        if 0.42 < t < 0.5: face['blink'] = 1.0
    elif t < 1.5:                                     # settle: eyes on the nut, sizing it up
        k = ease((t - 1.1) / 0.4); P = B(P_SET, B(P_SET, P_WIND, 0.12), k)
        face = dict(expr='confident', gaze=(0.3, -0.9), lid=0.5)
    elif t < 1.78:                                    # S2 anticipation + wind-up: wrench way back, squint, tongue-in-teeth
        k = ease5((t - 1.5) / 0.28); P = B(B(P_SET, P_WIND, 0.12), P_WIND, k)
        face = dict(expr='angry', mouth='grit', gaze=(0.3, -0.9), red=0.0, lid=0.45)
    elif t < 1.9:                                     # main action: fast swing (ease-in, accelerating)
        k = easein((t - 1.78) / 0.12); P = B(P_WIND, P_HIT, k); lift = -CROUCH * k
        face = dict(expr='angry', mouth='grit', gaze=(0.3, -1.0), red=0.0, lid=0.5)
    elif t < 2.05:                                    # contact: hold the hit, eyes squeezed
        k2 = 0.15 * ease((t - 1.9) / 0.15); P = B(P_HIT, P_RECOIL, k2); lift = -CROUCH * (1 - k2); face = dict(expr='angry', mouth='grit', blink=1.0, red=0.0)
    elif t < 2.35:                                    # reaction: recoil, surprised at the clang
        k = easeout((t - 2.05) / 0.3); P = B(P_HIT, P_RECOIL, 0.15 + 0.85 * k); lift = -CROUCH * (1 - (0.15 + 0.85 * k))
        face = dict(expr='surprised', gaze=(0.2, -0.6))
    elif t < 3.0:                                     # settle: looks at the seated nut, grin grows, small nod
        k = ease((t - 2.35) / 0.4); P = dict(P_RECOIL); nod = 7 * math.sin(max(0, t - 2.55) / 0.45 * math.pi) * (t < 3.0)
        P['head'] = (P_RECOIL['head'][0] + 10 * k + nod, 0, 4 - 4 * k); P['spine'] = (6 - 3 * k, 0, 0)
        face = dict(expr='smiling' if t < 2.6 else 'happy', gaze=(0.2, -0.7 + 0.4 * k))
    else:                                             # S3: turn to camera, wrench to shoulder, thumbs-up, wink, hold
        k = ease5((t - 3.0) / 0.45); P = B(P_RECOIL, P_PROUD, k); yaw = k
        if t > 3.42: hands = ('thumb', 'fist')
        th = ease5((t - 3.42) / 0.25)
        P['shoulder.L'] = (-55 - 20 * th, 0, 18 + 4 * th); P['elbow.L'] = (-35 - 15 * th, 0, 0)
        breathe = 1.5 * math.sin((t - 3.0) * 4.0)
        P['spine'] = (P['spine'][0] + breathe * 0.5, 0, 0); P['head'] = (P['head'][0] - 4 * ease((t - 3.5) / 0.3), 0, -6 * ease((t - 3.55) / 0.35))
        face = dict(expr='happy', gaze=(0.0, 0.1))
        if 3.62 < t < 4.0: face = dict(expr='happy', wink='L', gaze=(0.0, 0.1))
        elif t > 4.0: face = dict(expr='confident', gaze=(0.0, 0.0), lid=0.3, mouth='smile')
        if 4.32 < t < 4.4: face['blink'] = 1.0
    return P, pos, yaw, lift, face, hands

def apply(t):
    P, pos, yaw, lift, face, hands = state(t)
    petya_place(pos); hybrid.pose(R, P); R['J']['hips'].location.z = 0.6 + lift
    if yaw > 0 and CAMW is not None:                  # turn the whole body toward camera
        rc = R['root']; d = CAMW - rc.location; d.z = 0
        a0 = rc.rotation_euler.z; a1 = facing(d.normalized()) - math.radians(12)
        da = (a1 - a0 + math.pi) % math.tau - math.pi; rc.rotation_euler.z = a0 + da * yaw
    hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **face)
    if CAMW is not None:   # face-turn cheat (2D-cel convention): features slide toward camera, max 35 deg
        hd = R['head']; hd.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
        loc_c = hd.matrix_world.inverted() @ CAMW; yaw_c = math.atan2(loc_c.x, -loc_c.y)
        hd.rotation_euler.z = max(-0.61, min(0.61, 0.55 * yaw_c))
    # nut seats on contact; spark + dust burst
    kn = ease((t - 1.9) / 0.08); nut.location = tank_local(*(NUT0.lerp(NUT1, kn)))
    ft = t - 1.9
    if 0 <= ft < 0.14:
        spark.location = tank_local(NUT0.x, NUT0.y - 0.06, NUT0.z); s = 0.6 + 4 * ft; spark.scale = (s, s, s)
        spark.rotation_euler = (0, 0, TROT + ft * 9)
    else: spark.location = (0, 0, -5)
    for i, o in enumerate(dust):
        if 0 <= ft < 0.7:
            a = math.tau * i / len(dust) + 0.3; r = 0.15 + 0.7 * easeout(ft / 1.2)
            base = tank_local(NUT0.x + 0.1 * math.cos(a), NUT0.y - 0.15, 0.1)
            o.location = (base.x + 0.6 * r * math.cos(a), base.y + 0.6 * r * math.sin(a) * 0.6, 0.6 + 0.25 * easeout(ft / 1.0) * (0.5 + 0.5 * math.sin(i * 1.7)))
            s = (0.4 + 1.4 * easeout(ft / 0.7)) * (1 - ease((ft - 0.3) / 0.4)); o.scale = (s, s, s * 0.8)
        else: o.location = (0, 0, -5)
    # world life
    flutter(t)
    for i, o in enumerate(exh):
        u = ((t * 0.7 + i / len(exh)) % 1.0); o.location = EXH + Vector((0.35 * u, 0.1 * u, 2.2 * u)); s = 0.6 + 3.0 * u; o.scale = (s, s, s * (1 - 0.6 * u))
    for i, o in enumerate(puffs):
        u = ((t * 0.12 + i / len(puffs)) % 1.0); o.location = (cx + 2.5 * u, cy, cz + 0.3 + 6 * u); s = 0.7 + 1.6 * u; o.scale = (s, s, s)
    hook_piv.rotation_euler = (0.06 * math.sin(t * 1.9), 0.04 * math.sin(t * 1.3 + 1), 0)
    for i, o in enumerate(fg_weeds): o.rotation_euler = (0.06 * math.sin(t * 2.6 + i), 0.05 * math.sin(t * 2.1 + i * 1.7), 0)
    for o in bpy.data.objects:
        if o.name.startswith('tree') and o.type == 'EMPTY': o.rotation_euler = (0.012 * math.sin(t * 1.4 + o.location.x), 0, 0)
    for o in bpy.data.objects:
        if (o.name.startswith('cloud')) and o.type == 'EMPTY': o.location.x += 0.0   # (kept still: parallax comes from camera)

# ---------------------------------------------------------------- 3 deliberate shots
cam = look.camera(tank_local(9, -8, 3), tank_local(1, -1, 1), lens=26, fstop=5.6, focus=8.0)
def head_w(): bpy.context.view_layer.update(); return R['head'].matrix_world.translation.copy()
def shot(t):
    """Camera per shot: S1 wide establishing (high 3/4, slow push), S2 medium low at the track, S3 close push-in."""
    global CAMW
    if t < 1.5:      # S1: whole yard: tank, tractor, crane, flag, Petya walking in. Slow push-in.
        u = ease5(t / 1.5)
        p = tank_local(8.2, -7.0, 2.9).lerp(tank_local(7.3, -6.1, 2.5), u); lk = tank_local(2.2, -0.9, 1.0).lerp(tank_local(2.6, -1.6, 0.9), u)
        lens, fs, ink = 24, 8.0, 1.5
    elif t < 3.0:    # S2: low 3/4 across the nut, Petya's face readable; small push, hit impulse shake that settles
        u = ease5((t - 1.5) / 1.5)
        p = tank_local(0.05, -2.85, 1.35).lerp(tank_local(0.4, -2.8, 1.3), u); lk = tank_local(2.3, -1.8, 0.75)
        hit = t - 1.9
        if 0 < hit < 0.3: p = p + Vector((0, 0, 0.03 * math.sin(hit * 60) * (1 - hit / 0.3)))
        lens, fs, ink = 24, 3.5, 1.0
    else:            # S3: close-up on Petya, slow push-in, background (tank, pennant) falls out of focus
        u = ease5((t - 3.0) / 1.5); h = R['root'].location
        p = tank_local(5.0, -3.6, 1.35).lerp(tank_local(4.55, -3.3, 1.35), u); lk = Vector((h.x, h.y, 1.12)).lerp(Vector((h.x, h.y, 1.2)), u)
        lens, fs, ink = 42, 2.8, 0.75
    CAMW = p
    look.aim(cam, p, lk); cam.data.lens = lens; cam.data.dof.aperture_fstop = fs
    hybrid.set_ink_scale(ink)
    return p

FR = os.environ.get('OUTDIR', f'{OUT}/frames6'); os.makedirs(FR, exist_ok=True)
if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
frames = range(int(sys.argv[2]), int(sys.argv[3])) if MODE == 'frames' else [int(x) for x in sys.argv[2].split(',')]
for f in frames:
    t = f / 30.0
    shot(t); apply(t); p = shot(t)
    hw = head_w(); cam.data.dof.focus_distance = (p - (hw if t >= 1.5 else hw * 0.7 + tank_local(2.4, -1.6, 1.0) * 0.3)).length
    sc.frame_set(f)
    if not os.environ.get('DRY'): look.render(f'{FR}/{f:04d}.png')
    if f == 57:
        tip = (J['wrist.R'].matrix_world @ Vector((0, -0.36, -0.05))); fz = [round((J['ankle.' + q].matrix_world.translation.z), 3) for q in 'LR']; print('FEET', fz); d_ = T['root'].matrix_world.inverted().to_3x3() @ (NUTW - tip); print('TIPCHECK', 'dist', round((tip - NUTW).length, 3), 'local_delta', tuple(round(c, 3) for c in d_))
    print('FRAME', f, flush=True)
