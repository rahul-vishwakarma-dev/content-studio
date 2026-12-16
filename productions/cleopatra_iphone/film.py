# Big Head Tales: "Cleopatra Lived Closer to the iPhone Than to the Great Pyramid" (~34 s toon3d Short). One file: sets, cast, acting, cameras.
#   python productions/cleopatra_iphone/film.py still <shot> [t]     one frame (fast check: SPP=8 PCT=25)
#   python productions/cleopatra_iphone/film.py shot <shot> [f0 f1]  render a shot -> out/toon3d/cleopatra_iphone/frames/<shot>/
#   python productions/cleopatra_iphone/film.py list                 edit list
# Sets: giza (the finished Great Pyramid + two smaller pyramids, dunes, palms, a fallen casing block) and build (the pyramid
# half built: ramp, a block on a sledge hauled by two workers, pharaoh Khufu pointing). Cast: Cleopatra and Khufu as our own
# cartoon characters (long-dead; no likeness of any portrait, statue or actor), generic workers. The phone is a plain slab:
# no logo, no real UI (the word iPhone is only in the voice and captions).
# Egypt outfits/presets (kilt, dress, eg_worker, eg_wife) come from studio/toon3d/hybrid.py (added by tomb_builder_sick_notes).
# Shot lengths = voice cut points (voice at 1.12x) + 0.3 s handle; assemble.py trims to the word timings.
import os, sys, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FILM = 'cleopatra_iphone'

EDL = [('01', 'giza', 4.2, 'Cleopatra lived closer to the iPhone... than to the Great Pyramid.'),
       ('02', 'giza', 2.8, "Sounds crazy? Let's do the math."),
       ('03', 'build', 4.5, "Pharaoh Khufu's Great Pyramid was built around 2600 BC."),
       ('04', 'giza', 6.0, 'Cleopatra was born in 69 BC... about two thousand five hundred years later.'),
       ('05', 'giza', 2.8, 'To her, the pyramid was already ancient.'),
       ('06', 'giza', 4.3, 'Now count forward. The first iPhone came out in 2007...'),
       ('07', 'giza', 3.7, 'about two thousand and seventy-five years after she was born.'),
       ('08', 'giza', 5.0, 'So Cleopatra sits closer to your phone than to the pyramid builders.'),
       ('09', 'giza', 3.4, 'Follow for more stories like this.')]
SHOTS = {s: dict(set=st, dur=d, line=l) for s, st, d, l in EDL}
FPS = 30
MODE = sys.argv[1] if len(sys.argv) > 1 else 'list'
if MODE == 'list':
    tot = 0
    for s, st, d, l in EDL: print(f'{s:4s} {st:8s} {d:4.1f}s {round(d * FPS):4d}f  {l}'); tot += d
    print(f'total {tot:.1f}s {round(tot * FPS)} frames'); sys.exit(0)
SHOT = sys.argv[2]; SET = SHOTS[SHOT]['set']; DUR = SHOTS[SHOT]['dur']; NF = round(DUR * FPS)

import bpy, bmesh
from mathutils import Vector
from core import *; import look, toon, hybrid
from toon import lathe, ball, tube
from paths import out_dir

def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def seg(t, a, b): return ease((t - a) / (b - a))
def wobble(t, f, a): return a * math.sin(t * f) + 0.5 * a * math.sin(t * f * 2.3 + 1.0)

reset()
sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=36, sun_azim=-48, strength=5.2, exposure=0.45)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = FPS
sc.cycles.transparent_max_bounces = 16
if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.45
hybrid.set_sun(sun)
CACHE = os.path.join(os.environ.get('TOON3D_CACHE', '/tmp/toon3d_cache'), 'screens'); os.makedirs(CACHE, exist_ok=True)

# ===================================================================== MATERIALS + SMALL PROPS (our own designs)
SAND = toon.toon('sand', '#e3bf86', k=0.3)
DUNE = [hybrid.cel(f'dune{i}', c, shade=0.78) for i, c in enumerate(('#e8c68c', '#dcb377', '#efd29c'))]
STONE = [hybrid.cel(f'pyr{i}', c, shade=0.74) for i, c in enumerate(('#e2c592', '#d6b47c', '#ead09f'))]
ROCK = [hybrid.cel(f'rock{i}', c, shade=0.72) for i, c in enumerate(('#d6a160', '#c48d52', '#e0b274'))]
WOOD = hybrid.cel('palmwood', '#8a6440', shade=0.72)
LEAF = hybrid.cel('palmleaf', '#5e9a3e', shade=0.7)
CLAY = hybrid.cel('jarclay', '#b8643a', shade=0.74)
REED = hybrid.cel('reed', '#cfa865', shade=0.75)
MUDB = hybrid.cel('mudramp', '#c98f57', shade=0.74)
GOLD = hybrid.cel('gold', '#f0b93a', shade=0.75)
BLUE = hybrid.cel('lapis', '#2f5fb0', shade=0.75)
HAIR = hybrid.cel('cleo_hair', '#141016', shade=0.8, k=0.2)
PHONE = hybrid.cel('phone_body', '#26232c', shade=0.8, k=0.25)
ROPE = hybrid.cel('rope', '#b08850', shade=0.75)

def jar(name, loc, s=1.0, mat=None, parent=None):
    j = lathe(name, [(0.0, 0.0), (0.08 * s, 0.01), (0.15 * s, 0.12 * s), (0.16 * s, 0.26 * s), (0.1 * s, 0.4 * s), (0.055 * s, 0.46 * s),
                     (0.07 * s, 0.5 * s), (0.05 * s, 0.51 * s), (0.0, 0.47 * s)], mat or CLAY, parent, loc=loc, n=32)
    hybrid.hull(j, 0.01); return j

def basket(name, loc, s=1.0, parent=None, rot=(0, 0, 0)):
    b = lathe(name, [(0.0, 0.0), (0.16 * s, 0.0), (0.22 * s, 0.16 * s), (0.2 * s, 0.17 * s), (0.0, 0.03 * s)], REED, parent, loc=loc, n=32)
    b.rotation_euler = rot; hybrid.hull(b, 0.01)
    f = ball(name + '_fill', 0.19 * s, (0, 0, 0.14 * s), ROCK[2], b, scale=(1, 1, 0.35)); hybrid.hull(f, 0.008); return b

def palm(name, loc, h=5.0, lean=(0.15, 0.05), seed=1):
    root = empty(name, loc); rnd = random.Random(seed); n = 8; top = Vector((0, 0, 0))
    for i in range(n):
        a = top.copy(); u = (i + 1) / n
        top = Vector((lean[0] * h * u * u, lean[1] * h * u * u, h * u))
        c = tube(f'{name}_tr{i}', a, top, 0.16 - 0.05 * i / n, 0.15 - 0.05 * u, WOOD, root, n=12); hybrid.hull(c, 0.012)
    for k in range(9):
        a = k * math.tau / 9 + rnd.uniform(-0.2, 0.2); droop = rnd.uniform(0.35, 0.7)
        f = ball(f'{name}_fr{k}', 1.0, top + Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, -0.15)), LEAF, root, scale=(1.05, 0.22, 0.05))
        f.rotation_euler = (0, droop, a); hybrid.hull(f, 0.015)
    for k in range(4):
        d = ball(f'{name}_date{k}', 0.07, top + Vector((math.cos(k * 1.6) * 0.18, math.sin(k * 1.6) * 0.18, -0.25)), CLAY, root); hybrid.hull(d, 0.008)
    return root

def rock(name, loc, r, seed, flat=0.6, mat=None):
    rnd = random.Random(seed)
    o = ball(name, r, loc, mat or ROCK[seed % 3], None, scale=(rnd.uniform(0.9, 1.4), rnd.uniform(0.8, 1.2), flat), seg=20)
    o.rotation_euler = (0, 0, rnd.uniform(0, 3)); hybrid.hull(o, 0.012 + 0.004 * r); return o

def dust(name, n=8):
    m = hybrid.cel('dust', '#f1dcb4', shade=0.82, k=0.25); P = []
    for i in range(n):
        p = ball(f'{name}{i}', 0.08, (0, 0, -50), m, None, seg=16); hybrid.hull(p, 0.01); P.append(p)
    return P

def puff_at(P, base, t, t0, rate=0.05, life=0.7, spread=0.35):
    for i, p in enumerate(P):
        born = t0 + i * rate; u = (t - born) / life
        if u < 0 or u > 1: p.location = (0, 0, -50); continue
        a = i * 2.39996; r = spread * ease(u)
        p.location = (base[0] + math.cos(a) * r, base[1] + math.sin(a) * r * 0.5 - 0.05, base[2] + 0.25 * u)
        s = (0.5 + 1.2 * ease(u)) * (1 - max(0, u - 0.6) / 0.4); p.scale = (max(s, 0.01),) * 3


def pyramid(name, loc, half, h, layers=24, upto=1.0, ink=0.03):
    """Stepped cartoon pyramid: stacked limestone courses (ink lines between them read as the block steps)."""
    root = empty(name, loc); dz = h / layers
    for i in range(int(round(layers * upto))):
        s = half * (1 - i / layers)
        o = box(f'{name}_c{i}', (2 * s, 2 * s, dz), (0, 0, (i + 0.5) * dz), STONE[i % 3], root, bev=min(0.08, dz * 0.15)); hybrid.hull(o, ink)
    return root

def dunes(y0=48.0, seed=5):
    rnd = random.Random(seed)
    for i in range(18):
        x = -90 + i * 10 + rnd.uniform(-3, 3); y = y0 + rnd.uniform(0, 20); r = rnd.uniform(7, 13)
        o = ball(f'dune{i}', r, (x, y, -r * 0.55), DUNE[i % 3], None, scale=(1.8, 1.0, 0.6), seg=24); hybrid.hull(o, 0.05)

def block(name, loc, size=(1.1, 0.8, 0.7), rot_z=0.0, mat=None, parent=None):
    o = box(name, size, loc, mat or STONE[1], parent, rot=(0, 0, rot_z), bev=0.05); hybrid.hull(o, 0.012); return o

def phone(R, side='R'):
    """Plain cartoon smartphone in the hand: dark slab, glowing screen on one face, a small camera bump on the back.
    Our own design: no logo, no real interface. Returns (root, screen material)."""
    w = R['J']['wrist.' + side]; root = empty(R['root'].name + '_phone', (0.0, -0.07, -0.1), (math.radians(90), 0, 0), w)
    body = box(root.name + '_body', (0.15, 0.27, 0.026), (0, 0, 0), PHONE, root, bev=0.012); hybrid.hull(body, 0.006)
    m = bpy.data.materials.new(root.name + '_screen'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.name = 'EM'
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Y'], rp.inputs[0]); nt.links.new(rp.outputs[0], em.inputs['Color'])
    rp.color_ramp.elements[0].color = (0.25, 0.35, 1.0, 1); rp.color_ramp.elements[1].color = (0.95, 0.45, 0.85, 1)
    em.inputs['Strength'].default_value = 0.0; nt.links.new(em.outputs[0], out.inputs['Surface'])
    sc_ = box(root.name + '_scr', (0.13, 0.245, 0.004), (0, 0, 0.0135), m, root, bev=0.0)
    if SHOT in ('06', '07', '08'): box(root.name + '_scr2', (0.13, 0.245, 0.004), (0, 0, -0.0135), m, root, bev=0.0)   # shown to us: glow on both faces
    cam_ = cyl(root.name + '_cam', 0.018, 0.01, (0.04, 0.09, -0.016), PHONE, root, n=16); hybrid.hull(cam_, 0.004)
    return root, em

def queen_head(R):
    """Cleopatra's look (our own design): black bob with straight fringe, gold diadem with a cobra at the front, big gold earrings."""
    hd = R['J']['head']
    for sx in (1, -1):
        s = ball(f'{R["root"].name}_bob{sx}', 0.2, (sx * 0.235, 0.05, 0.25), HAIR, hd, scale=(0.5, 1.05, 1.3)); hybrid.hull(s, 0.012)
        e = lathe(f'{R["root"].name}_ear{sx}', [(0.0, 0.0), (0.035, -0.01), (0.04, -0.04), (0.0, -0.07)], GOLD, hd, loc=(sx * 0.3, -0.06, 0.16), n=20); hybrid.hull(e, 0.005)
    b = ball(f'{R["root"].name}_bobback', 0.26, (0.0, 0.16, 0.26), HAIR, hd, scale=(1.15, 0.6, 1.2)); hybrid.hull(b, 0.012)
    f = ball(f'{R["root"].name}_fringe', 0.16, (0.0, -0.205, 0.46), HAIR, hd, scale=(1.55, 0.42, 0.42)); hybrid.hull(f, 0.01)
    d = lathe(f'{R["root"].name}_diadem', [(0.27, -0.022), (0.292, -0.018), (0.294, 0.018), (0.27, 0.022)], GOLD, hd, loc=(0, 0.01, 0.5), n=48)
    d.rotation_euler = (math.radians(-12), 0, 0); hybrid.hull(d, 0.006)
    c = tube(f'{R["root"].name}_cobra', (0, -0.29, 0.48), (0, -0.315, 0.6), 0.022, 0.018, GOLD, hd, n=10); hybrid.hull(c, 0.005)
    ch = ball(f'{R["root"].name}_cobrahead', 0.035, (0, -0.32, 0.62), GOLD, hd, scale=(1.3, 0.6, 1.0)); hybrid.hull(ch, 0.005)

def nemes(R):
    """Khufu's royal headcloth (gold with blue stripes), side lappets and a short false beard: our own cartoon design."""
    hd = R['J']['head']; n = R['root'].name
    hybrid._hair_shell(hd, GOLD, front=0.22, back=-0.12, r=0.305)          # headcloth cap, open at the face
    for i, z in enumerate((0.47, 0.53)):
        s = lathe(f'{n}_str{i}', [(0.0, z + 0.06), (0.2, z + 0.03), (0.0, z)], BLUE, hd, n=48); s.location = (0, 0.06, 0.0); s.scale = (1.0, 1.0, 0.3)
    for sx in (1, -1):
        l = box(f'{n}_lap{sx}', (0.12, 0.05, 0.42), (sx * 0.27, -0.06, 0.12), GOLD, hd, rot=(0.12, 0, 0), bev=0.02); hybrid.hull(l, 0.008)
        for k in range(3):
            box(f'{n}_lapst{sx}{k}', (0.124, 0.054, 0.03), (sx * 0.27, -0.06, 0.25 - k * 0.12), BLUE, hd, rot=(0.12, 0, 0), bev=0.005)
    bd = tube(n + '_beard', (0, -0.215, 0.03), (0, -0.2, -0.1), 0.03, 0.026, HAIR, hd, n=12); hybrid.hull(bd, 0.006)
    c = tube(n + '_ucobra', (0, -0.3, 0.42), (0, -0.33, 0.52), 0.02, 0.016, GOLD, hd, n=10); hybrid.hull(c, 0.005)

# ===================================================================== SETS
def build_giza():
    W = {}
    box('ground', (400, 400, 0.1), (0, 0, -0.05), SAND, bev=0)
    W['pyr'] = pyramid('great', (3.0, 34.0, 0), 15.0, 19.0, layers=26)
    pyramid('khafre', (-24.0, 52.0, 0), 11.0, 14.0, layers=20, ink=0.04); pyramid('menkaure', (-44.0, 66.0, 0), 6.5, 8.0, layers=14, ink=0.05)
    dunes(60.0)
    palm('palm0', (-5.2, 5.0, 0), h=5.0, lean=(0.12, 0.05), seed=1); palm('palm1', (6.0, 6.5, 0), h=4.3, lean=(-0.15, 0.02), seed=2)
    palm('palm2', (-9.0, 12.0, 0), h=5.5, lean=(0.05, 0.0), seed=3); palm('palm3', (11.0, 14.0, 0), h=5.0, lean=(-0.05, 0.0), seed=4)
    # the old fallen casing block Cleopatra pats (shot 05) + scattered stones, jars, a reed mat for depth
    W['oldblock'] = block('oldblock', (1.15, 0.9, 0.38), (1.2, 0.9, 0.76), math.radians(-14), ROCK[2])
    for k in range(5):
        o = ball(f'chip{k}', 0.07 + 0.02 * k, (1.9 + 0.15 * k, 0.4 - 0.1 * k, 0.0), ROCK[k % 3], None, scale=(1.2, 1, 0.6), seg=14); hybrid.hull(o, 0.006)
    jar('jar0', (-1.9, 1.6, 0), 1.2); jar('jar1', (-1.55, 1.9, 0), 0.9)
    for i, (x, y, r) in enumerate(((-2.9, -2.4, 0.35), (3.1, -2.0, 0.3), (-3.8, 0.6, 0.5), (4.2, 2.6, 0.45), (-1.1, 3.6, 0.3), (2.0, 4.2, 0.35))):
        rock(f'rk{i}', (x, y, 0.0), r, i)
    for i in range(6):
        block(f'ruin{i}', (-6 + i * 2.4 + (i % 2) * 0.6, 9.0 + (i % 3) * 1.3, 0.3), (1.0, 0.8, 0.6), i * 0.5, STONE[i % 3])
    W['dust'] = dust('dust')
    return W

def build_build():
    W = {}
    box('ground', (400, 400, 0.1), (0, 0, -0.05), SAND, bev=0)
    W['pyr'] = pyramid('great_wip', (4.0, 26.0, 0), 15.0, 19.0, layers=26, upto=0.62)
    # a mud-brick ramp up the pyramid's side, tiny workers on it, blocks waiting at its foot
    rp = box('ramp', (3.2, 22.0, 1.0), (-9.5, 18.0, 5.6), MUDB, rot=(math.radians(31), 0, 0), bev=0.05); hybrid.hull(rp, 0.03)
    for k in range(8): block(f'wait{k}', (-4.5 + (k % 4) * 1.3, 8.0 + (k // 4) * 1.3, 0.35), (1.0, 0.8, 0.7), k * 0.3, STONE[k % 3])
    pyramid('khafre_far', (-34.0, 60.0, 0), 4.0, 2.0, layers=4, ink=0.04)          # a far quarry mound (no second pyramid yet)
    dunes(56.0, seed=7)
    palm('bpalm0', (7.5, 4.0, 0), h=4.6, lean=(-0.12, 0.02), seed=5); palm('bpalm1', (-7.5, 6.0, 0), h=5.2, lean=(0.1, 0.0), seed=6)
    # the hero block on a wooden sledge, a rope to the two haulers
    W['sledge'] = empty('sledge', (-0.4, 2.6, 0.0))
    for sx in (-0.4, 0.4):
        r_ = box(f'runner{sx}', (0.12, 1.7, 0.12), (sx, 0, 0.06), WOOD, W['sledge'], bev=0.03); hybrid.hull(r_, 0.008)
    block('hero_block', (0, 0, 0.52), (1.1, 1.3, 0.8), 0.0, STONE[2], W['sledge'])
    W['rope'] = tube('rope', (0.0, -0.65, 0.2), (-0.15, -2.1, 0.95), 0.025, 0.025, ROPE, W['sledge'], n=8)
    W['dust'] = dust('bdust')
    for i, (x, y, r) in enumerate(((-2.6, -1.8, 0.3), (3.2, -1.2, 0.35), (2.6, 3.6, 0.4))): rock(f'brk{i}', (x, y, 0.0), r, i + 2)
    return W

# ===================================================================== CAST + POSES
P_IDLE = {'shoulder.L': (-6, 0, 12), 'shoulder.R': (-6, 0, -12), 'elbow.L': (-20, 0, 0), 'elbow.R': (-20, 0, 0)}
P_HIPS = {'shoulder.L': (12, 0, 40), 'elbow.L': (-95, 0, 0), 'shoulder.R': (12, 0, -40), 'elbow.R': (-95, 0, 0), 'spine': (3, 0, 0)}
P_SHRUG = {'shoulder.L': (-30, 0, 42), 'elbow.L': (-80, 0, 0), 'shoulder.R': (-30, 0, -42), 'elbow.R': (-80, 0, 0), 'neck': (0, 0, 8)}
P_POINT = dict(P_IDLE, **{'shoulder.L': (-80, 0, 10), 'elbow.L': (-10, 0, 0)})
P_POINT_UP = dict(P_IDLE, **{'shoulder.L': (-150, 0, 10), 'elbow.L': (-15, 0, 0)})
P_WAVE = dict(P_IDLE, **{'shoulder.R': (-160, 0, -22), 'elbow.R': (-25, 0, 0)})
P_SELFIE = dict(P_IDLE, **{'shoulder.R': (-115, 0, -25), 'elbow.R': (-10, 0, 0), 'neck': (0, 0, -6)})
P_SHOW = dict(P_IDLE, **{'shoulder.R': (-60, 0, -8), 'elbow.R': (-70, 0, 0)})          # phone held up in front of the chest, screen out
P_LOOK = dict(P_IDLE, **{'shoulder.R': (-55, 0, -18), 'elbow.R': (-80, 0, 0), 'neck': (-14, 0, 0)})   # looking down at the phone
P_PAT = dict(P_IDLE, **{'spine': (-10, 0, 0), 'shoulder.L': (-75, 0, -5), 'elbow.L': (-25, 0, 0)})
P_PULL = {'spine': (-16, 0, 0), 'shoulder.L': (-45, 0, 25), 'elbow.L': (-100, 0, 0), 'shoulder.R': (-45, 0, -25), 'elbow.R': (-100, 0, 0)}

def put(R, P, hands=('fist', 'fist'), **face):
    hybrid.pose(R, P); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **face)

def talk(t, rate=9): return ('A', 'E', 'O', 'E')[int(t * rate) % 4]
def walk(R, t, speed=2.2, amp=26):
    s = math.sin(t * speed * math.pi); P = {'hip.L': (amp * s, 0, 4), 'hip.R': (-amp * s, 0, -4), 'knee.L': (max(0, -s) * 40, 0, 0),
                                           'knee.R': (max(0, s) * 40, 0, 0)}
    R['J']['hips'].location.z = 0.6 + 0.02 * abs(math.cos(t * speed * math.pi)); return P


QUEEN = dict(hybrid.CHARACTERS['eg_wife'], id='eg_queen', mat_suffix='_egq', jacket='#f6f0e2', belt='#c0452f', collar='#2f5fb0',
             collar_b='#f0b93a', hat='short', hat_main='#141016', skin='#c68a5c',
             face=dict(hybrid.CHARACTERS['eg_wife']['face'], skin=(198, 138, 92)))
PHARAOH = dict(hybrid.CHARACTERS['eg_worker'], id='eg_pharaoh', mat_suffix='_egk', belt='#f0b93a', collar='#2f5fb0', collar_b='#f0b93a',
               hat='short', face=dict(hybrid.CHARACTERS['eg_worker']['face'], moustache='none'))

def build_cast(W):
    C = {}
    if SET == 'giza':
        C['cleo'] = hybrid.character('cleo', (0.0, 0.0, 0), 0.0, QUEEN); queen_head(C['cleo'])
        C['phone'], C['screen'] = phone(C['cleo'])
    else:
        C['khufu'] = hybrid.character('khufu', (1.7, 0.1, 0), math.radians(30), PHARAOH); nemes(C['khufu'])
        C['w1'] = hybrid.character('w1', (-1.05, 1.0, 0), math.radians(8), 'eg_worker')
        C['w2'] = hybrid.character('w2', (-0.15, 0.2, 0), math.radians(8), 'eg_worker')
    return C

def phone_on(C, k):
    """k: 0 hidden .. 1 full size (pop with overshoot); screen glows when shown."""
    s = 0.0 if k <= 0 else (1.0 + 0.25 * math.sin(math.pi * min(1.0, k)) * (k < 1)) * min(1.0, k * 1.6)
    C['phone'].scale = (max(s, 0.001),) * 3; C['phone'].hide_render = k <= 0
    C['screen'].inputs['Strength'].default_value = 1.3 if k > 0 else 0.0
    C['phone'].rotation_euler = (math.radians(90), math.pi if SHOT in ('06', '07', '08') else 0.0, 0)   # screen to camera in 06-08

# ===================================================================== ACTING (t = seconds into the shot)
def act(C, W, t):
    if SET == 'giza': c = C['cleo']; c['root'].location = (0.0, 0.0, 0.0); c['root'].rotation_euler.z = 0.0
    if SHOT == '01':   # hook: selfie with the Great Pyramid, then she turns to us with a knowing smirk
        phone_on(C, 1.0); c['root'].rotation_euler.z = math.radians(25 - 25 * seg(t, 2.2, 2.7))
        if t < 2.2: put(c, P_SELFIE, ('open', 'fist'), expr='happy', mouth='grin', gaze=(-0.3, 0.2), blink=1.0 if 1.2 < t < 1.3 else 0.0)
        else:       put(c, hybrid.blend(P_SELFIE, P_SHOW, seg(t, 2.2, 2.7)), ('open', 'fist'), expr='confident', mouth='smirk', gaze=(0.0, 0.0),
                        wink='L' if 3.2 < t < 3.6 else None)
    elif SHOT == '02':   # "Sounds crazy?" eyebrows up, then finger up: "let's do the math"
        phone_on(C, 0.0)
        if t < 1.1: put(c, hybrid.blend(P_IDLE, P_SHRUG, seg(t, 0.1, 0.4)), ('open', 'open'), expr='surprised', mouth=talk(t, 8) if t < 0.8 else 'O', gaze=(0.0, 0.0))
        else:       put(c, hybrid.blend(P_SHRUG, P_POINT_UP, seg(t, 1.1, 1.4)), ('open', 'fist'), expr='confident', mouth=talk(t, 8) if t < 2.2 else 'smirk', gaze=(-0.2, 0.3))
    elif SHOT == '04':   # she strolls in front of the huge finished pyramid, looks up at it
        phone_on(C, 0.0); u = seg(t, 0.0, 3.6); c['root'].location = (-1.2 + 1.2 * u, 0.4 - 0.4 * u, 0.0); c['root'].rotation_euler.z = math.radians(-60 * (1 - u))
        Pw = walk(c, t) if u < 1.0 else {}
        if u >= 1.0: c['J']['hips'].location.z = 0.6
        Pw.update(P_IDLE if t < 3.6 else P_POINT); Pw['neck'] = (8 * seg(t, 1.0, 2.0) * (1 - seg(t, 3.4, 3.8)), 0, 0)
        put(c, Pw, ('fist', 'open'), expr='happy' if t < 3.6 else 'smiling', gaze=(0.0, 0.6) if t < 3.8 else (0.0, 0.0))
    elif SHOT == '05':   # pats the old weathered block: a chunk crumbles, dust; she coughs
        phone_on(C, 0.0); c['root'].location = (0.55, 0.2, 0.0); c['root'].rotation_euler.z = math.radians(30)
        tap = 0.6 < t < 1.3
        Pp = hybrid.blend(P_IDLE, P_PAT, seg(t, 0.2, 0.55)); Pp['elbow.L'] = (-25 - 18 * abs(math.sin(t * 14)) * tap, 0, 0)
        if t > 1.5: Pp = hybrid.blend(P_PAT, dict(P_IDLE, **{'shoulder.R': (-100, 0, 10), 'elbow.R': (-110, 0, 0)}), seg(t, 1.5, 1.8))
        put(c, Pp, ('open', 'fist'), expr='smiling' if t < 1.4 else 'surprised', mouth='O' if t > 1.6 else None, gaze=(0.5, -0.4) if t < 1.4 else (0.0, 0.0),
            blink=1.0 if 1.9 < t < 2.3 else 0.0)
        puff_at(W['dust'], (1.0, 0.75, 0.75), t, 1.0, rate=0.05, life=0.8, spread=0.45)
    elif SHOT == '06':   # pop! a phone appears in her hand, she stares at the glowing screen
        phone_on(C, seg(t, 0.9, 1.25) if t > 0.9 else 0.0)
        if t < 0.9: put(c, P_IDLE, ('fist', 'fist'), expr='neutral', mouth=talk(t, 8), gaze=(0.0, 0.0))
        else:       put(c, hybrid.blend(P_IDLE, P_SHOW, seg(t, 0.9, 1.2)), ('fist', 'open'), expr='surprised', mouth='O' if t < 2.4 else 'grin', gaze=(-0.4, -0.5),
                        brow=0.12 if t < 2.4 else 0.0)
    elif SHOT == '07':   # close: she looks down at the phone, taps it, delighted
        phone_on(C, 1.0)
        Pl = dict(P_LOOK); Pl['shoulder.L'] = (-55 - 8 * abs(math.sin(t * 9)) * (1.0 < t < 2.2), 0, 18); Pl['elbow.L'] = (-85, 0, 0)
        put(c, Pl, ('fist', 'open'), expr='happy', mouth='grin' if t > 1.5 else talk(t, 7), gaze=(-0.2, -0.8), blink=1.0 if 2.6 < t < 2.7 else 0.0)
    elif SHOT == '08':   # wide: phone raised to us, the pyramid far behind
        phone_on(C, 1.0); c['root'].location = (0.0, -0.4, 0.0)
        put(c, P_SHOW, ('fist', 'open'), expr='confident', mouth=talk(t, 7) if t < 3.4 else 'smirk', gaze=(0.0, 0.0), wink='L' if 3.8 < t < 4.2 else None)
    elif SHOT == '09':   # end card: wave with the phone hand down
        phone_on(C, 0.0)
        put(c, hybrid.blend(P_IDLE, P_WAVE, seg(t, 0.1, 0.35)) | {'elbow.R': (-25 + 25 * math.sin(t * 9), 0, 0)}, ('fist', 'open'), expr='happy',
            gaze=(0.0, 0.0), wink='L' if 1.6 < t < 2.0 else None)
    elif SHOT == '03':   # the pyramid half built: Khufu points at it, two workers haul a block on a sledge (it creeps forward)
        k, w1, w2 = C['khufu'], C['w1'], C['w2']
        put(k, hybrid.blend(P_HIPS, P_POINT, seg(t, 0.6, 1.0)), ('fist', 'fist'), expr='confident', mouth=talk(t, 7) if 1.0 < t < 2.4 else 'smirk', gaze=(0.6, 0.2))
        u = t * 0.12; W['sledge'].location = (-0.4, 2.6 - u, 0.0)
        for i, w in enumerate((w1, w2)):
            w['root'].location = (-1.05 + 0.9 * i, 1.0 - 0.8 * i - u, 0); Pw = walk(w, t + i * 0.4, speed=1.6, amp=18); Pw.update(P_PULL)
            put(w, Pw, ('fist', 'fist'), expr='confused', mouth='grit', gaze=(0.0, -0.3))
        puff_at(W['dust'], (-0.4, 1.9 - u, 0.05), t, (int(t / 0.7)) * 0.7, rate=0.05, life=0.6, spread=0.3)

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
    V = Vector
    if SHOT == '01':
        if t < 2.2: u = seg(t, 0, 2.2); put_cam(V((1.0, -2.1, 0.95)).lerp(V((0.85, -1.85, 0.97)), u), (-0.1, 1.2, 1.6), 24, ink=0.95)
        else:       u = seg(t, 2.2, DUR); put_cam(V((0.15, -2.2, 1.3)).lerp(V((0.1, -1.95, 1.3)), u), (0.0, 0.0, 1.2), 30, 4.0, 2.1, ink=0.9)
    elif SHOT == '02':
        u = seg(t, 0, DUR); put_cam(V((-0.3, -1.6, 1.32)).lerp(V((-0.2, -1.4, 1.3)), u), (0.0, 0.0, 1.25), 32, 4.0, 1.5, ink=0.8)
    elif SHOT == '04':
        u = seg(t, 0, DUR); put_cam(V((-0.6, -4.6, 0.8)).lerp(V((-0.3, -4.0, 0.85)), u), (0.6, 6.0, 4.0), 24, ink=1.2)
    elif SHOT == '05':
        u = seg(t, 0, DUR); put_cam(V((-0.9, -1.9, 1.15)).lerp(V((-0.75, -1.7, 1.15)), u), (0.85, 0.5, 0.95), 28, 4.0, 2.1, ink=0.9)
    elif SHOT == '06':
        u = seg(t, 0, DUR); put_cam(V((0.35, -2.4, 1.3)).lerp(V((0.25, -1.9, 1.28)), u), (0.0, 0.0, 1.15), 30, 4.0, 2.0, ink=0.9)
    elif SHOT == '07':
        u = seg(t, 0, DUR); put_cam(V((-0.45, -1.25, 1.5)).lerp(V((-0.38, -1.12, 1.48)), u), (0.0, -0.15, 1.36), 30, 4.0, 1.3, ink=0.75)
    elif SHOT == '08':
        u = seg(t, 0, DUR); put_cam(V((0.0, -3.4, 0.7)).lerp(V((0.0, -4.2, 0.72)), u), (0.4, 8.0, 3.2), 26, ink=1.2)
    elif SHOT == '09':
        u = seg(t, 0, DUR); put_cam(V((0.0, -3.2, 1.3)).lerp(V((0.0, -2.9, 1.32)), u), (0.0, 0.0, 1.3), 30, 4.0, 3.0, ink=1.0)
    elif SHOT == '03':
        u = seg(t, 0, DUR); put_cam(V((2.7, -4.0, 1.15)).lerp(V((2.4, -3.6, 1.2)), u), (-0.3, 2.0, 1.9), 26, ink=1.1)

# ===================================================================== BUILD + RENDER
W = build_giza() if SET == 'giza' else build_build()
C = build_cast(W); hybrid.set_emit(1.0)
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
    t = f / FPS; act(C, W, t); camera(t); sc.frame_set(f)
    if not os.environ.get('DRY'): look.render(p)
    last_dt = time.time() - t0
    print('FRAME', SHOT, f, 't', round(t, 3), flush=True)
else:
    if MODE == 'shot' and len(frames) == NF: open(os.path.join(FR, '.done'), 'w').write('ok')
