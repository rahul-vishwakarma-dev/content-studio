# Big Head Tales: "Napoleon Was Chased by Rabbits" (~30 s toon3d Short). One file: set, cast, rabbits, acting, cameras, edit list.
#   python productions/napoleon_rabbits/film.py still <shot> [t]     one frame (fast check: SPP=8 PCT=25)
#   python productions/napoleon_rabbits/film.py shot <shot> [f0 f1]  render a shot -> out/toon3d/napoleon_rabbits/frames/<shot>/
#   python productions/napoleon_rabbits/film.py list                 edit list
# Set: a French country park (lawn, hedges, round trees, a chateau far back, gravel path, rabbit crates, a parked carriage).
# Cast: Napoleon (grey greatcoat, sideways bicorne), Berthier (blue coat, red sash), a servant: our own cartoon designs,
# no portrait copies. Rabbits: our own design, many linked copies of one model.
# Shot lengths = voice cut points (voice at 1.08x) + 0.3 s handle; assemble.py trims to the word timings.
import os, sys, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FILM = 'napoleon_rabbits'

EDL = [('01', 4.6, 'Napoleon beat whole armies... but he was chased by rabbits.'),
       ('02', 3.6, 'His chief of staff, Berthier, set up a rabbit hunt for him.'),
       ('03', 3.8, 'But his man bought tame hutch rabbits, not wild ones.'),
       ('04', 3.3, "So when they were let loose, the rabbits didn't run away."),
       ('05', 4.1, 'They rushed straight at Napoleon, and piled onto his legs.'),
       ('06', 2.6, 'Some even climbed onto his carriages.'),
       ('07', 3.9, "It comes from one general's memoirs, so it may be stretched..."),
       ('08', 3.9, "but it's the one charge Napoleon never saw coming."),
       ('09', 3.1, 'Follow for more stories like this.')]
SHOTS = {s: dict(dur=d, line=l) for s, d, l in EDL}
FPS = 30
MODE = sys.argv[1] if len(sys.argv) > 1 else 'list'
if MODE == 'list':
    tot = 0
    for s, d, l in EDL: print(f'{s:4s} {d:4.1f}s {round(d * FPS):4d}f  {l}'); tot += d
    print(f'total {tot:.1f}s {round(tot * FPS)} frames'); sys.exit(0)
SHOT = sys.argv[2]; DUR = SHOTS[SHOT]['dur']; NF = round(DUR * FPS)

import bpy, bmesh
from mathutils import Vector
from core import *; import look, toon, hybrid
from toon import lathe, ball, tube
from paths import out_dir

def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def seg(t, a, b): return ease((t - a) / (b - a))
def lerp(a, b, u): return a + (b - a) * u

reset()
sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=38, sun_azim=-40, strength=5.0, exposure=0.45)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = FPS
sc.cycles.transparent_max_bounces = 16
if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.45
hybrid.set_sun(sun)

# ===================================================================== MATERIALS
GRASS = toon.toon('lawn', '#7dbb4e', k=0.3)
GRASS2 = hybrid.cel('lawn_dark', '#5f9e3c', shade=0.72)
HEDGE = [hybrid.cel(f'hedge{i}', c, shade=0.7) for i, c in enumerate(('#3f8a3a', '#4c9a3f', '#367a34'))]
LEAF = [hybrid.cel(f'leaf{i}', c, shade=0.7) for i, c in enumerate(('#5aa43f', '#6db548', '#4a9438'))]
BARK = hybrid.cel('bark', '#7a5636', shade=0.72)
GRAVEL = hybrid.cel('gravel', '#e3d3ad', shade=0.8)
STONE = hybrid.cel('chateau', '#efe2c4', shade=0.78)
ROOF = hybrid.cel('slate', '#5d6f86', shade=0.74)
WIN = hybrid.cel('window', '#2b3550', shade=0.9, k=0.1)
CRATE = hybrid.cel('crate', '#b98a55', shade=0.72)
CRATE_D = hybrid.cel('crate_d', '#8a6238', shade=0.72)
DARK = hybrid.cel('dark', '#2a1c14', shade=0.9, k=0.1)
COACH = hybrid.cel('coach', '#2f5a46', shade=0.74)
GOLD = hybrid.cel('gold', '#e3b54a', shade=0.8)
WHEEL = hybrid.cel('wheel', '#c0452f', shade=0.74)
FLOWER = [hybrid.cel(f'flower{i}', c, shade=0.8) for i, c in enumerate(('#f4f1ea', '#f2d04a', '#e86f8a'))]
FUR = [hybrid.cel(f'fur{i}', c, shade=0.8, k=0.25) for i, c in enumerate(('#f3eee4', '#c99a6b', '#8f8a86', '#e9d9bd'))]
PINK = hybrid.cel('rabbit_pink', '#f2a3ac', shade=0.85)
EYE = hybrid.cel('rabbit_eye', '#1d1820', shade=0.95, k=0.1)
GUNWOOD = hybrid.cel('gunwood', '#7a4a2a', shade=0.72); STEEL = hybrid.cel('steel', '#8d96a3', shade=0.8)
HATBLK = hybrid.cel('bicorne', '#1e1a1e', shade=0.8, k=0.25)
CK = [hybrid.cel(f'cockade{i}', c, shade=0.85) for i, c in enumerate(('#c0392b', '#f4f1ea', '#2c4f8f'))]

def inked(o, t=0.012): hybrid.hull(o, t); return o

# ===================================================================== RABBITS (our own design; one master per fur colour, linked copies)
RMASTERS = {}
def rabbit_master(ci):
    root = empty(f'rabbitM{ci}', (0, 0, -60)); m = FUR[ci]
    body = inked(ball(f'rb_body{ci}', 0.11, (0, 0.03, 0.1), m, root, scale=(0.95, 1.25, 0.9)), 0.008)
    head = inked(ball(f'rb_head{ci}', 0.075, (0, -0.1, 0.19), m, root, scale=(1.0, 1.0, 0.95)), 0.007)
    for sx in (1, -1):
        e = inked(ball(f'rb_ear{ci}{sx}', 0.05, (sx * 0.03, -0.09, 0.32), m, root, scale=(0.42, 0.25, 1.6)), 0.006)
        e.rotation_euler = (math.radians(-12), sx * math.radians(14), 0)
        ie = ball(f'rb_earin{ci}{sx}', 0.033, (sx * 0.03, -0.103, 0.32), PINK, root, scale=(0.36, 0.12, 1.5)); ie.rotation_euler = e.rotation_euler
        ey = ball(f'rb_eye{ci}{sx}', 0.016, (sx * 0.038, -0.158, 0.21), EYE, root)
        hi = ball(f'rb_hi{ci}{sx}', 0.006, (sx * 0.034, -0.172, 0.218), FUR[0], root)
        ft = inked(ball(f'rb_foot{ci}{sx}', 0.04, (sx * 0.06, 0.06, 0.025), m, root, scale=(0.7, 1.6, 0.55)), 0.005)
        pw = inked(ball(f'rb_paw{ci}{sx}', 0.026, (sx * 0.045, -0.08, 0.03), m, root, scale=(0.8, 1.2, 0.8)), 0.004)
    nose = ball(f'rb_nose{ci}', 0.014, (0, -0.172, 0.185), PINK, root)
    tail = inked(ball(f'rb_tail{ci}', 0.04, (0, 0.17, 0.12), FUR[0], root), 0.005)
    RMASTERS[ci] = root; return root

def rabbit(name, ci=None, rnd=None):
    """Linked copy of a master rabbit (shares meshes; hulls registered so ink scale applies). Returns its root empty."""
    ci = ci if ci is not None else (rnd.choice((0, 0, 1, 2, 3)) if rnd else 0)
    M = RMASTERS.get(ci) or rabbit_master(ci)
    root = empty(name, (0, 0, -60)); ears = []
    for ch in M.children:
        o = ch.copy(); bpy.context.scene.collection.objects.link(o); o.parent = root
        if 'ink' in o.modifiers: hybrid.HULLS.append((o, o.modifiers['ink'].thickness))
        if '_ear' in ch.name: ears.append((o, tuple(o.rotation_euler)))
    root['ci'] = ci; RAB_EARS[root.name] = ears; return root
RAB_EARS = {}

def rabbit_pose(r, pos, heading, hop=0.0, s=1.0, ear=0.0, sit=0.0):
    """pos (x,y,z ground), heading radians (0 = facing -Y), hop phase 0..1 (0 = on ground), ear wiggle radians, sit 0..1 (sit up)."""
    h = 0.13 * math.sin(math.pi * hop) if 0 < hop < 1 else 0.0
    r.location = (pos[0], pos[1], pos[2] + h * s); r.scale = (s,) * 3
    pitch = -0.35 * math.sin(2 * math.pi * hop) if 0 < hop < 1 else 0.0
    r.rotation_euler = (pitch - 0.35 * sit, 0, heading)
    for o, base in RAB_EARS[r.name]:
        o.rotation_euler = (base[0] + ear + 0.2 * sit, base[1], base[2])

def hide(o): o.location = (0, 0, -60)

# ===================================================================== PROPS + SET
def tree(name, loc, h=3.2, r=1.3, seed=1):
    rnd = random.Random(seed); root = empty(name, loc)
    inked(tube(name + '_tr', (0, 0, 0), (0, 0, h * 0.6), 0.16, 0.11, BARK, root, n=12), 0.02)
    for k in range(6):
        a = k * 1.1 + rnd.uniform(0, 0.5); rr = r * rnd.uniform(0.55, 0.8)
        inked(ball(f'{name}_c{k}', rr, (math.cos(a) * r * 0.45, math.sin(a) * r * 0.45, h * 0.6 + r * 0.5 + rnd.uniform(-0.2, 0.4)),
                   LEAF[k % 3], root, seg=24), 0.03)
    inked(ball(f'{name}_top', r * 0.75, (0, 0, h * 0.6 + r * 1.05), LEAF[seed % 3], root, seg=24), 0.03)
    return root

def hedge(name, loc, size, rot=0.0, i=0):
    o = box(name, size, loc, HEDGE[i % 3], rot=(0, 0, rot), bev=min(size) * 0.3, seg=3); return inked(o, 0.02)

def crate(name, loc, rot=0.0, door=0.0):
    """Wooden hutch crate (slatted front, hinged door that swings down with door 0..1). Returns root; root['door'] = door object."""
    root = empty(name, loc, (0, 0, rot))
    inked(box(name + '_base', (0.7, 0.5, 0.06), (0, 0, 0.03), CRATE_D, root, bev=0.01), 0.008)
    inked(box(name + '_back', (0.7, 0.05, 0.45), (0, 0.225, 0.27), CRATE, root, bev=0.01), 0.008)
    for sx in (1, -1): inked(box(f'{name}_side{sx}', (0.05, 0.5, 0.45), (sx * 0.325, 0, 0.27), CRATE, root, bev=0.01), 0.008)
    inked(box(name + '_roof', (0.78, 0.58, 0.06), (0, 0, 0.52), CRATE_D, root, bev=0.012), 0.008)
    inked(box(name + '_dark', (0.6, 0.42, 0.4), (0, 0.02, 0.26), DARK, root, bev=0.0), 0.004)
    hinge = empty(name + '_hinge', (0, -0.25, 0.06), (0, 0, 0), root)
    for k in range(5):
        inked(box(f'{name}_slat{k}', (0.04, 0.03, 0.42), (-0.24 + k * 0.12, 0, 0.21), CRATE, hinge, bev=0.006), 0.005)
    for z in (0.03, 0.39): inked(box(f'{name}_rail{z}', (0.64, 0.035, 0.04), (0, 0, z), CRATE_D, hinge, bev=0.006), 0.005)
    hinge.rotation_euler = (-math.radians(95) * door, 0, 0); root['hinge'] = hinge.name
    return root

def set_door(cr, k): bpy.data.objects[cr['hinge']].rotation_euler = (-math.radians(95) * k, 0, 0)

def wheel(name, r, loc, parent, spokes=10):
    root = empty(name, loc, (0, math.radians(90), 0), parent)
    rim = lathe(name + '_rim', [(r - 0.045, -0.035), (r, -0.035), (r, 0.035), (r - 0.045, 0.035)], WHEEL, root, n=40); inked(rim, 0.008)
    tyre = lathe(name + '_tyre', [(r, -0.03), (r + 0.015, -0.03), (r + 0.015, 0.03), (r, 0.03)], DARK, root, n=40)
    hub = inked(cyl(name + '_hub', 0.07, 0.12, (0, 0, 0), GOLD, root, n=16), 0.006)
    for k in range(spokes):
        a = k * math.tau / spokes
        inked(tube(f'{name}_sp{k}', (0, 0, 0), (math.cos(a) * (r - 0.04), math.sin(a) * (r - 0.04), 0), 0.016, 0.014, WHEEL, root, n=8), 0.004)
    return root

def carriage(name, loc, rot=0.0):
    """Closed travelling coach (our own simple design): green body on red spoked wheels, gold trim, driver's bench, roof rail."""
    root = empty(name, loc, (0, 0, rot))
    body = inked(box(name + '_body', (1.15, 1.7, 1.05), (0, 0, 1.25), COACH, root, bev=0.12, seg=3), 0.016)
    inked(box(name + '_skirt', (1.05, 1.4, 0.3), (0, 0, 0.7), COACH, root, bev=0.1, seg=3), 0.012)
    inked(box(name + '_roof', (1.28, 1.82, 0.1), (0, 0, 1.82), DARK, root, bev=0.04), 0.012)
    for x in (-0.6, 0.6):
        for y in (-0.85, 0.85): inked(cyl(f'{name}_post{x}{y}', 0.025, 0.18, (x, y, 1.96), GOLD, root, n=8), 0.004)
    for sx in (1, -1):
        inked(box(f'{name}_rail{sx}', (0.04, 1.75, 0.04), (sx * 0.6, 0, 2.05), GOLD, root, bev=0.01), 0.004)
        inked(box(f'{name}_win{sx}', (0.04, 0.55, 0.45), (sx * 0.58, -0.35, 1.38), WIN, root, bev=0.02), 0.006)
        inked(box(f'{name}_door{sx}', (0.04, 0.6, 0.95), (sx * 0.585, 0.3, 1.2), COACH, root, bev=0.03), 0.008)
        inked(box(f'{name}_dwin{sx}', (0.05, 0.4, 0.35), (sx * 0.6, 0.3, 1.45), WIN, root, bev=0.02), 0.006)
        inked(box(f'{name}_trim{sx}', (0.05, 1.6, 0.05), (sx * 0.585, 0, 0.98), GOLD, root, bev=0.01), 0.004)
        inked(box(f'{name}_step{sx}', (0.25, 0.35, 0.04), (sx * 0.72, 0.3, 0.45), DARK, root, bev=0.01), 0.005)
    inked(box(name + '_bench', (1.0, 0.5, 0.12), (0, -1.15, 1.45), COACH, root, bev=0.04), 0.008)
    inked(box(name + '_benchback', (1.0, 0.08, 0.3), (0, -0.92, 1.6), DARK, root, bev=0.02), 0.006)
    inked(box(name + '_axle_f', (1.3, 0.08, 0.08), (0, -0.7, 0.45), DARK, root, bev=0.01), 0.005)
    inked(box(name + '_axle_b', (1.3, 0.08, 0.08), (0, 0.65, 0.6), DARK, root, bev=0.01), 0.005)
    for sx in (1, -1):
        wheel(f'{name}_wf{sx}', 0.42, (sx * 0.72, -0.7, 0.45), root)
        wheel(f'{name}_wb{sx}', 0.57, (sx * 0.72, 0.65, 0.6), root)
        inked(tube(f'{name}_shaft{sx}', (sx * 0.35, -1.0, 0.55), (sx * 0.4, -2.6, 0.5), 0.035, 0.03, CRATE_D, root, n=8), 0.005)
    return root

def chateau(y=34.0):
    root = empty('chateau', (0, y, 0))
    inked(box('ch_main', (22, 5, 8), (0, 0, 4), STONE, root, bev=0.2), 0.05)
    inked(box('ch_roof', (22.4, 4.0, 3.0), (0, 0.3, 9.3), ROOF, root, bev=0.6, seg=3), 0.05)
    for sx in (-1, 1):
        inked(box(f'ch_wing{sx}', (6, 6, 9), (sx * 13, -1.0, 4.5), STONE, root, bev=0.2), 0.05)
        inked(box(f'ch_wroof{sx}', (6.4, 5.2, 3.6), (sx * 13, -0.7, 10.6), ROOF, root, bev=0.8, seg=3), 0.05)
    for i in range(9):
        for z in (2.2, 5.6):
            box(f'ch_w{i}_{z}', (1.0, 0.1, 1.8), (-8 + i * 2, -2.52, z), WIN, root, bev=0.0)
    for sx in (-1, 1):
        for z in (2.2, 5.6):
            for k in (-1, 1): box(f'ch_ww{sx}{k}{z}', (1.0, 0.1, 1.8), (sx * 13 + k * 1.4, -4.02, z), WIN, root, bev=0.0)
    return root

def musket(name, parent):
    """Hunting gun in the right hand, along the hand's local -Z (grip at the hand)."""
    root = empty(name, (0, -0.02, -0.06), (0, 0, 0), parent)
    inked(tube(name + '_stock', (0, 0, 0.22), (0, 0, -0.18), 0.03, 0.022, GUNWOOD, root, n=10), 0.005)
    inked(tube(name + '_barrel', (0, -0.01, -0.12), (0, -0.01, -0.9), 0.014, 0.012, STEEL, root, n=8), 0.004)
    return root

def bicorne(R, scale=1.0, feather=False, trim=False):
    """Bicorne worn sideways (points over the shoulders): crescent prism + round crown + tricolour cockade."""
    hd = R['J']['head']; root = empty(R['root'].name + '_bicorne', (0, 0.01, 0.43), (math.radians(-4), 0, 0), hd); root.scale = (scale,) * 3
    A, Ht, B = 0.44, 0.36, 0.06; n = 24
    top = [(-A + 2 * A * i / n, Ht * max(0.0, 1 - abs((-A + 2 * A * i / n) / A) ** 1.6) ** 1.3) for i in range(n + 1)]
    bot = [(A - 2 * A * i / n, B * (1 - ((A - 2 * A * i / n) / A) ** 2)) for i in range(1, n)]
    prof = [(x, z + 0.02) for x, z in top] + bot
    inked(prism(R['root'].name + '_bic', prof, 0.17, (0, 0, 0), HATBLK, root, bev=0.025), 0.012)
    inked(lathe(R['root'].name + '_crown', [(0.0, 0.16), (0.14, 0.15), (0.2, 0.08), (0.21, 0.0), (0.0, -0.01)], HATBLK, root, n=32, sy=0.6), 0.01)
    if trim:
        tp = [(x, z + 0.02) for x, z in top]
        for i in range(len(tp) - 1):
            a, b = tp[i], tp[i + 1]
            for sy in (-1, 1): tube(f'{R["root"].name}_trim{i}{sy}', (a[0], sy * 0.09, a[1]), (b[0], sy * 0.09, b[1]), 0.008, 0.008, GOLD, root, n=6)
    for k, (r, y) in enumerate(((0.07, -0.095), (0.05, -0.1), (0.028, -0.105))):
        c = cyl(f'{R["root"].name}_ck{k}', r, 0.01, (0.1, y, 0.15), CK[k], root, rot=(math.radians(90), 0, 0), n=24, bev=0)
    if feather:
        for k in range(5):
            inked(ball(f'{R["root"].name}_fe{k}', 0.05, (-0.25 + k * 0.12, 0.0, 0.25 + 0.04 * math.sin(k * 1.3)), FLOWER[0], root, scale=(1.3, 0.6, 0.7)), 0.005)
    return root

def coat_skirt(R, col, length=0.27):
    """Long greatcoat skirt below the waist (hangs from the spine joint)."""
    m = hybrid.cel(R['root'].name + '_skirt', col)
    k = lathe(R['root'].name + '_coatskirt', [(0.0, 0.02), (0.2, 0.02), (0.215, -0.1), (0.235, -length), (0.0, -length - 0.01)], m, R['J']['spine'], n=40)
    k.scale = (1.0, 0.85, 1.0); inked(k, 0.012)

def epaulettes(R):
    for s, sx in (('L', 1), ('R', -1)):
        e = ball(f'{R["root"].name}_ep{s}', 0.07, (sx * 0.02, 0, 0.04), GOLD, R['J']['shoulder.' + s], scale=(1.2, 1.0, 0.45)); inked(e, 0.006)

NAP = dict(hybrid.PETYA, id='napoleon', mat_suffix='_nap', jacket='#8e9198', jacket_d='#6f737b', scarf=None, belt='#6f737b',
           brass='#e3b54a', trouser='#f1ede4', boot='#1f1a1c', glove='#f1ede4', hat='short', hat_main='#3a2a20', hat_band=None,
           hat_star=None, badge='#c0392b', face=dict(moustache='none', brow_col=(40, 28, 22, 255)))
BER = dict(hybrid.PETYA, id='berthier', mat_suffix='_ber', jacket='#2c4f8f', jacket_d='#223d70', scarf=None, belt='#c0392b',
           brass='#e3b54a', trouser='#f1ede4', boot='#1f1a1c', glove='#f1ede4', hat='short', hat_main='#5a3b28', hat_band=None,
           hat_star=None, badge='#e3b54a', face=dict(moustache='none', brow_col=(60, 40, 28, 255)), scale=1.03)
SERV = dict(hybrid.PETYA, id='servant', mat_suffix='_srv', jacket='#4f7a3a', jacket_d='#3d6130', scarf='#efe2c0', belt='#6b4326',
            brass='#e0b04e', trouser='#6b5440', boot='#4a2f22', glove='#8a6a4a', hat='none', hat_main='#6a4630', hat_band=None,
            hat_star=None, badge=None, face=dict())

def build_park():
    W = {}
    box('ground', (300, 300, 0.1), (0, 0, -0.05), GRASS, bev=0)
    rnd = random.Random(7)
    # gravel path running back toward the chateau
    box('path', (2.2, 60, 0.02), (4.2, 20, 0.0), GRAVEL, bev=0)
    chateau(36.0)
    for i in range(12): hedge(f'hedge_b{i}', (-22 + i * 3.6 + (2.0 if i > 5 else 0), 16.0, 0.6), (3.3, 1.0, 1.2), 0, i)
    for i, (x, y, h, r) in enumerate(((-7.5, 9, 3.6, 1.6), (-12, 13, 4.2, 1.9), (9.5, 10, 3.4, 1.5), (14, 13.5, 4.0, 1.8), (-3.5, 13, 3.0, 1.3),
                                      (1.5, 14.5, 3.6, 1.5), (-17, 8, 3.8, 1.8), (19, 8, 3.6, 1.7), (-9, 3.5, 3.4, 1.5), (10.5, 4.5, 3.2, 1.4))):
        tree(f'tree{i}', (x, y, 0), h, r, seed=i)
    for i in range(40):     # lawn tufts + flowers for texture
        x, y = rnd.uniform(-9, 9), rnd.uniform(-4, 9)
        if abs(x - 4.2) < 1.3: continue
        t = ball(f'tuft{i}', 0.12, (x, y, 0.0), GRASS2, None, scale=(1.4, 1.0, 0.45), seg=12)
        if i % 3 == 0: ball(f'fl{i}', 0.04, (x + 0.08, y, 0.07), FLOWER[i % 3], None, seg=10)
    # the rabbit crates (left of Napoleon), the carriage on the path (right, back)
    W['crates'] = [crate('crate0', (-1.6, 1.6, 0), math.radians(25)), crate('crate1', (-2.4, 2.1, 0), math.radians(15)),
                   crate('crate2', (-1.9, 2.25, 0.58), math.radians(20)), crate('crate3', (-0.8, 2.4, 0), math.radians(5))]
    W['coach'] = carriage('coach', (4.2, 5.2, 0), math.radians(-28))
    return W

# ===================================================================== CAST + POSES
P_IDLE = {'shoulder.L': (-6, 0, 12), 'shoulder.R': (-6, 0, -12), 'elbow.L': (-20, 0, 0), 'elbow.R': (-20, 0, 0)}
P_PROUD = {'spine': (4, 0, 0), 'neck': (6, 0, 0), 'shoulder.L': (-30, 0, 30), 'elbow.L': (-100, 0, 0), 'shoulder.R': (-14, 0, -14), 'elbow.R': (-60, 0, 0)}
P_GUN = {'shoulder.L': (-60, 0, -25), 'elbow.L': (-40, 0, 0), 'shoulder.R': (-24, 0, -12), 'elbow.R': (-62, 0, 0)}
P_AIM = {'spine': (-4, 0, 0), 'shoulder.L': (-88, 0, -28), 'elbow.L': (-8, 0, 0), 'shoulder.R': (-80, 0, -6), 'elbow.R': (-12, 0, 0), 'neck': (-4, 0, 0)}
P_BOW = {'spine': (-28, 0, 0), 'neck': (-6, 0, 0), 'shoulder.L': (-20, 0, 10), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-60, 0, -70), 'elbow.R': (-20, 0, 0)}
P_PRESENT = {'spine': (-4, 0, 0), 'shoulder.L': (-12, 0, 10), 'elbow.L': (-20, 0, 0), 'shoulder.R': (-70, 0, -80), 'elbow.R': (-10, 0, 0)}
P_FLAIL = {'spine': (8, 0, 0), 'shoulder.L': (-150, 0, 60), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-150, 0, -60), 'elbow.R': (-30, 0, 0),
           'hip.L': (-20, 0, 8), 'knee.L': (30, 0, 0)}
P_SHRUG = {'shoulder.L': (-30, 0, 42), 'elbow.L': (-80, 0, 0), 'shoulder.R': (-30, 0, -42), 'elbow.R': (-80, 0, 0), 'neck': (0, 0, 8)}
P_HIPS = {'shoulder.L': (12, 0, 40), 'elbow.L': (-95, 0, 0), 'shoulder.R': (12, 0, -40), 'elbow.R': (-95, 0, 0), 'spine': (3, 0, 0)}
P_CARRY = {'spine': (-6, 0, 0), 'shoulder.L': (-62, 0, 14), 'elbow.L': (-58, 0, 0), 'shoulder.R': (-62, 0, -14), 'elbow.R': (-58, 0, 0)}
P_OPEN = {'spine': (-30, 0, 0), 'neck': (-10, 0, 0), 'shoulder.L': (-80, 0, 6), 'elbow.L': (-20, 0, 0), 'shoulder.R': (-60, 0, -10), 'elbow.R': (-20, 0, 0)}
P_WAVE = dict(P_IDLE, **{'shoulder.R': (-160, 0, -22), 'elbow.R': (-25, 0, 0)})
P_PAT = dict(P_IDLE, **{'shoulder.L': (-150, 0, 18), 'elbow.L': (-70, 0, 0)})

def put(R, P, hands=('fist', 'fist'), **face):
    hybrid.pose(R, P); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **face)

def talk(t, rate=9): return ('A', 'E', 'O', 'E')[int(t * rate) % 4]
def walk(R, t, speed=2.2, amp=26):
    s = math.sin(t * speed * math.pi); P = {'hip.L': (amp * s, 0, 4), 'hip.R': (-amp * s, 0, -4), 'knee.L': (max(0, -s) * 40, 0, 0),
                                           'knee.R': (max(0, s) * 40, 0, 0)}
    R['J']['hips'].location.z = 0.6 + 0.02 * abs(math.cos(t * speed * math.pi)); return P

NAP_POS = (0.4, 0.4, 0); BER_POS = (-0.75, 0.75, 0)
def build_cast(W):
    C = {}
    C['nap'] = hybrid.character('nap', NAP_POS, math.radians(-8), NAP); coat_skirt(C['nap'], NAP['jacket']); bicorne(C['nap'])
    C['gun'] = musket('nap_gun', C['nap']['J']['wrist.R']) if SHOT in ('02', '03', '04') else None
    if SHOT in ('02', '07', '09'):
        C['ber'] = hybrid.character('ber', BER_POS, math.radians(30), BER); epaulettes(C['ber']); bicorne(C['ber'], 0.9, feather=True, trim=True)
    if SHOT in ('03', '04'):
        C['srv'] = hybrid.character('srv', (-1.0, 0.9, 0), math.radians(40), SERV)
    return C

# rabbits per shot: (count) -- each entry gets a fixed random path
NRAB = {'01': 16, '02': 0, '03': 6, '04': 10, '05': 22, '06': 7, '07': 6, '08': 14, '09': 10}
def build_rabbits(W):
    rnd = random.Random(int(SHOT) * 13); R = []
    for i in range(NRAB[SHOT]): R.append(rabbit(f'rab{i}', rnd=rnd))
    # a carried crate for shot 03 (servant), with rabbits peeking out of the slats
    if SHOT == '03':
        W['carry'] = crate('carry', (0, 0, -60), 0.0)
    if SHOT in ('07', '08', '09'):    # one rabbit sits on Napoleon's hat
        W['hatrab'] = rabbit('hatrab', ci=0)
    return R

def swarm_targets(n, rnd, center, rmin=0.22, rmax=0.75):
    """Target spots around Napoleon's boots: a ring on the ground + a few piled on top (z up the legs)."""
    T = []
    for i in range(n):
        a = i * 2.39996 + rnd.uniform(-0.2, 0.2)
        if i < n - 6: r = rnd.uniform(rmin, rmax); z = 0.0
        else: r = rnd.uniform(0.1, 0.22); z = 0.18 + 0.12 * (i - (n - 6)) / 6
        T.append((center[0] + math.cos(a) * r, center[1] + math.sin(a) * r * 0.8, z))
    return T

def drive_rabbits(R, W, t, C):
    rnd = random.Random(int(SHOT) * 31)
    if SHOT == '01':      # 0-2.3 s: Napoleon proud. Then rabbits pour in from the left and the front, straight at him
        T = swarm_targets(len(R), rnd, (NAP_POS[0], NAP_POS[1] - 0.05))
        for i, r in enumerate(R):
            st = (T[i][0] - 2.6 - rnd.uniform(0, 1.5), T[i][1] - 1.6 - rnd.uniform(0, 1.6), 0.0) if i % 2 else \
                 (T[i][0] - 3.2 - rnd.uniform(0, 1.0), T[i][1] + rnd.uniform(-0.5, 1.5), 0.0)
            t0 = 2.2 + rnd.uniform(0, 0.7); u = seg(t, t0, t0 + 1.4)
            p = tuple(lerp(st[k], T[i][k], u) for k in range(3))
            hd = math.atan2(-(T[i][0] - st[0]), (T[i][1] - st[1])) + math.pi
            rabbit_pose(r, p if t > t0 - 0.05 else (0, 0, -60), hd if u < 1 else math.atan2(-(NAP_POS[0] - p[0]), (NAP_POS[1] - p[1])) + math.pi,
                        hop=(t * 3.2 + i * 0.37) % 1.0 if u < 1 else 0.0, ear=0.2 * math.sin(t * 9 + i))
    elif SHOT == '03':     # rabbits peek out of the crates; the carried crate's rabbits too
        spots = [(-1.6, 1.25, 0.05), (-2.35, 1.75, 0.05), (-1.9, 1.95, 0.63), (-0.8, 2.12, 0.05)]
        for i, r in enumerate(R[:4]):
            p = spots[i]; rabbit_pose(r, p, math.radians(20 + 5 * i), ear=0.25 * math.sin(t * 5 + i), s=0.95, sit=0.3 + 0.3 * math.sin(t * 2 + i))
        for i, r in enumerate(R[4:]):     # in the carried crate (follows the servant's hands)
            s = C['srv']; rabbit_pose(r, (0, 0, -60), 0)
    elif SHOT == '04':     # crate doors drop, rabbits hop out a little... then sit and stare at Napoleon
        for k, cr in enumerate(W['crates']): set_door(cr, seg(t, 0.3 + 0.15 * k, 0.7 + 0.15 * k))
        for i, r in enumerate(R):
            cr = W['crates'][i % 4]; base = Vector(cr.location); a = cr.rotation_euler.z
            out = Vector((math.sin(a) * -0.1, -math.cos(a) * 0.1, 0))
            st = base + Vector((0, 0, 0.05 if cr.location.z < 0.1 else 0.0)); en = base + Vector((rnd.uniform(-0.5, 0.9), -0.9 - rnd.uniform(0, 1.0), -base.z))
            t0 = 0.7 + 0.12 * i; u = seg(t, t0, t0 + 0.9)
            p = st.lerp(en, u)
            hd = math.atan2(-(NAP_POS[0] - p.x), (NAP_POS[1] - p.y)) + math.pi
            rabbit_pose(r, tuple(p) if t > t0 else (0, 0, -60), hd, hop=(t * 3 + i * 0.3) % 1.0 if 0 < u < 1 else 0.0,
                        ear=0.15 * math.sin(t * 7 + i), sit=seg(t, t0 + 0.9, t0 + 1.2) * 0.8)
    elif SHOT == '05':     # the charge: rabbits converge on the boots, the last ones climb onto his legs
        T = swarm_targets(len(R), rnd, (NAP_POS[0], NAP_POS[1] - 0.02))
        for i, r in enumerate(R):
            a = i * 2.39996; st = (NAP_POS[0] + math.cos(a) * 2.6, NAP_POS[1] + math.sin(a) * 1.8 - 0.6, 0.0)
            t0 = rnd.uniform(0.0, 1.2); u = seg(t, t0, t0 + 1.5)
            p = tuple(lerp(st[k], T[i][k], u) for k in range(3))
            hd = math.atan2(-(NAP_POS[0] - p[0]), (NAP_POS[1] - p[1])) + math.pi
            rabbit_pose(r, p, hd, hop=(t * 3.4 + i * 0.29) % 1.0 if u < 1 else 0.0, ear=0.25 * math.sin(t * 10 + i),
                        sit=0.6 if T[i][2] > 0 and u >= 1 else 0.0)
    elif SHOT == '06':     # carriage: rabbits on the roof, the bench, the step; one hops up the step
        co = W['coach']; M = co.matrix_world
        spots = [(0.3, 0.4, 1.88), (-0.25, -0.3, 1.88), (0.1, -0.6, 1.88), (0.2, -1.2, 1.52), (-0.3, -1.15, 1.52), (0.72, 0.3, 0.48), (0.95, 0.5, 0.0)]
        for i, r in enumerate(R):
            p = M @ Vector(spots[i])
            if i == 6:   # hops from the ground onto the step
                u = seg(t, 0.4, 1.2); p = (M @ Vector((1.25, 0.2, 0.0))).lerp(M @ Vector((0.72, 0.3, 0.48)), u)
            rabbit_pose(r, tuple(p), co.rotation_euler.z + math.radians(150 + 25 * i), hop=(t * 2.5) % 1.0 if i == 6 and t < 1.2 else 0.0,
                        ear=0.25 * math.sin(t * 6 + i), sit=0.5 if i % 2 else 0.0)
    elif SHOT in ('07', '08', '09'):   # aftermath: rabbits sit around his feet; one on his hat
        for i, r in enumerate(R):
            a = i * 2.39996 + 0.5; rr = 0.35 + 0.25 * (i % 3)
            p = (NAP_POS[0] + math.cos(a) * rr, NAP_POS[1] + math.sin(a) * rr * 0.8 - 0.1, 0.0)
            hop = ((t * 1.3 + i * 0.41) % 2.0) if SHOT == '09' else 0.0
            rabbit_pose(r, p, math.atan2(-(NAP_POS[0] - p[0]), (NAP_POS[1] - p[1])) + math.pi, hop=hop if hop < 1 else 0.0,
                        ear=0.25 * math.sin(t * 4 + i), sit=0.4 + 0.3 * math.sin(t * 1.5 + i))

def place_hatrab(W, C, t):
    hr = W.get('hatrab')
    if not hr: return
    hd = C['nap']['J']['head'].matrix_world
    p = hd @ Vector((0.0, -0.02, 0.73)); rabbit_pose(hr, tuple(p), math.radians(-10) + 0.1 * math.sin(t * 2), s=0.9, ear=0.3 * math.sin(t * 6), sit=0.3)

# ===================================================================== ACTING (t = seconds into the shot)
def act(C, W, R, t):
    n = C['nap']
    if SHOT == '01':   # proud conqueror -> notices the rabbits -> shocked, steps back
        if t < 2.4: put(n, P_PROUD, ('open', 'fist'), expr='confident', gaze=(0.3, 0.1), blink=1.0 if 1.2 < t < 1.28 else 0.0)
        else:
            k = seg(t, 2.4, 2.8)
            put(n, hybrid.blend(P_PROUD, P_FLAIL, seg(t, 3.0, 3.4)), ('open', 'open'), expr='surprised' if t > 2.7 else 'confused',
                mouth='O' if t < 3.3 else 'grit', gaze=(-0.6, -0.5))
            n['root'].location.y = NAP_POS[1] + 0.25 * seg(t, 3.0, 3.6)
    elif SHOT == '02':  # Berthier bows and presents the hunt; Napoleon pleased
        b = C['ber']
        if t < 1.4: put(b, hybrid.blend(P_IDLE, P_BOW, seg(t, 0.1, 0.6)), ('fist', 'open'), expr='smiling', gaze=(0.3, -0.4))
        else: put(b, hybrid.blend(P_BOW, P_PRESENT, seg(t, 1.4, 1.9)), ('fist', 'open'), expr='happy', mouth=talk(t, 7) if t < 3.0 else 'grin', gaze=(0.6, 0.0))
        put(n, P_GUN, ('fist', 'fist'), expr='smiling' if t < 1.9 else 'happy', gaze=(-0.7, 0.0) if t < 2.0 else (-0.9, -0.2))
    elif SHOT == '03':  # the servant carries a hutch crate in, proud of his bargain
        s = C['srv']; u = seg(t, 0.0, 2.6)
        s['root'].location = (lerp(-2.9, -1.2, u), lerp(0.7, 0.95, u), 0); s['root'].rotation_euler.z = math.radians(55)
        Pw = walk(s, t) if u < 1 else {}
        if u >= 1: s['J']['hips'].location.z = 0.6
        Pw.update(P_CARRY); put(s, Pw, ('open', 'open'), expr='happy', mouth=talk(t, 7) if t > 2.6 else 'grin', gaze=(0.4, 0.0))
        cr = W['carry']; hm = s['J']['spine'].matrix_world
        cr.location = hm @ Vector((0, -0.42, 0.12)); cr.rotation_euler = (0, 0, s['root'].rotation_euler.z); cr.scale = (0.75,) * 3
        for i, r in enumerate(R[4:]):
            p = cr.matrix_world @ Vector((-0.15 + 0.3 * i, -0.05, 0.05)); rabbit_pose(r, tuple(p), cr.rotation_euler.z, s=0.62, ear=0.3 * math.sin(t * 6 + i))
        put(n, P_GUN, ('fist', 'fist'), expr='neutral', gaze=(-0.8, 0.0))
    elif SHOT == '04':  # Napoleon aims... the rabbits just sit and stare at him. Confused.
        s = C['srv']; s['root'].location = (-1.0, 0.75, 0); s['root'].rotation_euler.z = math.radians(30)
        put(s, hybrid.blend(P_OPEN, P_IDLE, seg(t, 1.0, 1.5)), ('open', 'open'), expr='smiling' if t < 2 else 'confused', gaze=(0.3, -0.3))
        if t < 1.6: put(n, hybrid.blend(P_GUN, P_AIM, seg(t, 0.2, 0.8)), ('fist', 'fist'), expr='confident', gaze=(-0.5, -0.4), wink='L' if t > 0.8 else None)
        else: put(n, hybrid.blend(P_AIM, P_GUN, seg(t, 2.0, 2.5)), ('fist', 'fist'), expr='confused', gaze=(-0.5, -0.6))
    elif SHOT == '05':  # swarmed: flails, wobbles, gun waving
        k = seg(t, 0.4, 0.9)
        P = hybrid.blend(P_GUN, P_FLAIL, k)
        if t > 0.9:
            w = math.sin(t * 11); P = dict(P, **{'spine': (8 + 6 * w, 0, 8 * w), 'shoulder.L': (-150 + 25 * w, 0, 60), 'shoulder.R': (-150 - 25 * w, 0, -60)})
        put(n, P, ('open', 'fist'), expr='surprised', mouth='shout' if 1.2 < t < 2.6 else 'grit', gaze=(0.0, -0.9))
        n['root'].rotation_euler.y = math.radians(6) * math.sin(t * 7) * seg(t, 1.0, 1.5)
    elif SHOT == '06':  # carriage shot: Napoleon at the left edge, backing toward his coach, stunned
        n['root'].location = (5.35, 3.9, 0); n['root'].rotation_euler.z = math.radians(25)
        put(n, P_FLAIL if t < 0.8 else hybrid.blend(P_FLAIL, P_SHRUG, seg(t, 0.8, 1.2)), ('open', 'open'), expr='surprised', mouth='O', gaze=(0.6, 0.4))
    elif SHOT == '07':  # aftermath: Napoleon glares, rabbit on his hat; Berthier shrugs sheepishly
        b = C['ber']
        put(n, P_HIPS, ('fist', 'fist'), expr='angry', mouth='frown', gaze=(-0.7, 0.0))
        put(b, hybrid.blend(P_IDLE, P_SHRUG, seg(t, 0.6, 1.0)), ('open', 'open'), expr='confused', mouth='grit' if t > 1.0 else 'wavy', gaze=(0.5, 0.1))
    elif SHOT == '08':  # close: Napoleon sighs, looks up at the hat rabbit, then a small smile
        P = hybrid.blend(P_HIPS, P_PAT, seg(t, 1.4, 1.9))
        put(n, P, ('fist', 'open' if t > 1.4 else 'fist'), expr='confused' if t < 1.4 else ('neutral' if t < 2.5 else 'smiling'),
            gaze=(0.0, 0.8) if 0.6 < t < 2.6 else (0.0, 0.0), blink=1.0 if 2.9 < t < 2.98 else (0.6 if t < 0.6 else 0.0))
    elif SHOT == '09':  # end card: both wave
        b = C['ber']
        put(n, hybrid.blend(P_IDLE, P_WAVE, seg(t, 0.1, 0.35)) | {'elbow.R': (-25 + 25 * math.sin(t * 9), 0, 0)}, ('fist', 'open'), expr='happy')
        put(b, hybrid.blend(P_IDLE, P_WAVE, seg(t, 0.3, 0.55)) | {'elbow.R': (-25 + 25 * math.sin(t * 9 + 1), 0, 0)}, ('fist', 'open'), expr='happy',
            wink='L' if 1.6 < t < 2.0 else None)

# ===================================================================== CAMERAS (eye-level 3/4, always moving)
CAM = None
def camera(t):
    global CAM
    def put_cam(p, lk, lens, fstop=None, focus=None, ink=1.0):
        global CAM
        if CAM is None: CAM = look.camera(p, lk, lens=lens, fstop=fstop, focus=focus)
        look.aim(CAM, p, lk); CAM.data.lens = lens
        if fstop: CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = fstop; CAM.data.dof.focus_distance = focus
        else: CAM.data.dof.use_dof = False
        hybrid.set_ink_scale(ink)
    V = Vector; u = seg(t, 0, DUR)
    if SHOT == '01':
        put_cam(V((0.9, -2.9, 1.25)).lerp(V((0.75, -2.4, 1.2)), u), (0.0, 0.4, 0.95), 30, 4.0, 3.0, ink=1.0)
    elif SHOT == '02':
        put_cam(V((0.2, -3.0, 1.3)).lerp(V((0.0, -2.7, 1.3)), u), (-0.25, 0.6, 1.05), 30, 4.0, 3.3, ink=1.0)
    elif SHOT == '03':
        put_cam(V((-0.4, -2.6, 1.15)).lerp(V((-0.7, -2.3, 1.12)), u), (-1.5, 1.3, 0.8), 28, 4.0, 3.2, ink=0.95)
    elif SHOT == '04':
        if t < 1.5: put_cam(V((-0.7, -1.9, 0.7)).lerp(V((-0.8, -1.7, 0.68)), seg(t, 0, 1.5)), (-1.6, 1.5, 0.55), 24, 4.0, 3.2, ink=0.95)
        else:       put_cam(V((-1.9, -1.3, 0.35)).lerp(V((-1.8, -1.1, 0.4)), seg(t, 1.5, DUR)), (0.2, 0.3, 0.75), 28, 4.0, 2.4, ink=1.0)
    elif SHOT == '05':
        put_cam(V((1.1, -1.9, 0.55)).lerp(V((0.95, -1.6, 0.6)), u), (0.35, 0.35, 0.75), 24, 4.0, 2.1, ink=1.0)
    elif SHOT == '06':
        put_cam(V((2.0, 1.2, 1.6)).lerp(V((2.3, 1.7, 1.7)), u), (4.1, 5.0, 1.45), 28, 5.6, 4.1, ink=1.0)
    elif SHOT == '07':
        put_cam(V((0.0, -2.9, 1.35)).lerp(V((-0.1, -2.6, 1.35)), u), (-0.15, 0.55, 1.25), 30, 4.0, 3.2, ink=1.0)
    elif SHOT == '08':
        put_cam(V((0.75, -1.55, 1.35)).lerp(V((0.7, -1.35, 1.38)), u), (0.4, 0.4, 1.35), 32, 4.0, 1.75, ink=0.8)
    elif SHOT == '09':
        put_cam(V((0.0, -3.4, 1.3)).lerp(V((0.0, -3.1, 1.32)), u), (-0.15, 0.55, 1.15), 30, 4.0, 3.6, ink=1.0)

# ===================================================================== BUILD + RENDER
W = build_park()
C = build_cast(W); R = build_rabbits(W); hybrid.set_emit(1.0)
for M in RMASTERS.values(): M.location = (0, 0, -60)
if MODE == 'still':
    T = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; frames = [round(T * FPS)]
    FR = os.environ.get('OUTDIR', out_dir(FILM, 'stills'))
else:
    f0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; f1 = int(sys.argv[4]) if len(sys.argv) > 4 else NF
    frames = range(f0, min(f1, NF)); FR = os.environ.get('OUTDIR', out_dir(FILM, 'frames', SHOT))
import time
DEADLINE = float(os.environ.get('DEADLINE', 0))      # epoch s: stop cleanly before a frame that would overrun it
last_dt = 0.0
for f in frames:
    p = os.path.join(FR, f'{SHOT}_{f:04d}.png' if MODE == 'still' else f'{f:04d}.png')
    if MODE == 'shot' and os.path.exists(p) and not os.environ.get('FORCE'): continue      # resumable
    if DEADLINE and time.time() + last_dt * 1.2 > DEADLINE:
        print('DEADLINE', SHOT, f, flush=True); break
    t0 = time.time()
    t = f / FPS; act(C, W, R, t); bpy.context.view_layer.update(); drive_rabbits(R, W, t, C); act(C, W, R, t) if SHOT == '03' else None
    bpy.context.view_layer.update(); place_hatrab(W, C, t); camera(t); sc.frame_set(f)
    if not os.environ.get('DRY'): look.render(p)
    last_dt = time.time() - t0
    print('FRAME', SHOT, f, 't', round(t, 3), flush=True)
else:
    if MODE == 'shot' and len(frames) == NF: open(os.path.join(FR, '.done'), 'w').write('ok')
