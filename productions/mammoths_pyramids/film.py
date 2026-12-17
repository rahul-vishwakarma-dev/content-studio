# Big Head Tales: "Mammoths Were Still Alive When the Great Pyramid Was Built" (~77 s toon3d Short). One file: sets, cast, acting, cameras.
#   python productions/mammoths_pyramids/film.py still <shot> [t]     one frame (fast check: SPP=8 PCT=25)
#   python productions/mammoths_pyramids/film.py shot <shot> [f0 f1]  render a shot -> out/toon3d/mammoths_pyramids/frames/<shot>/
#   python productions/mammoths_pyramids/film.py list                 edit list
# Sets: giza (finished Great Pyramid, from cleopatra_iphone), build (pyramid half built, Khufu + workers, from cleopatra_iphone),
# tundra (Wrangel Island in summer: grassy tundra, snow patches, sea + ice floes behind, low hills), winter (same island in snow),
# map (oblique "map" of Siberia + land bridge + Wrangel Island, the sea rises and floods the bridge).
# Cast: woolly mammoths (our own cartoon design: brown shaggy body, curled tusks, curling trunk), an African elephant (same rig,
# grey, big ears), Khufu + workers (cartoon, no likeness), a generic scientist (asha preset) and a generic Arctic hunter.
# Egypt outfits/presets (kilt, eg_worker) come from studio/toon3d/hybrid.py (tomb_builder_sick_notes / iron_pillar_delhi).
# Shot lengths = voice cut points (voice at 1.10x) + 0.3 s handle; assemble.py trims to the word timings.
import os, sys, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FILM = 'mammoths_pyramids'

EDL = [('01', 'giza', 4.2, 'Woolly mammoths were still alive when Egypt built the Great Pyramid.'),
       ('02', 'tundra', 3.9, 'Not frozen in ice. Alive, and walking around.'),
       ('03', 'tundra', 5.3, 'Mammoths were shaggy Ice Age elephants, about as big as an African elephant.'),
       ('04', 'winter', 5.9, 'On the mainland of Siberia, the last of them died out about ten thousand years ago.'),
       ('05', 'map', 3.1, 'But as the ice melted, the seas rose,'),
       ('06', 'map', 3.1, 'and cut off a lonely island in the Arctic Ocean,'),
       ('07', 'tundra', 3.4, 'off Siberia. Wrangel Island.'),
       ('08', 'tundra', 2.7, 'Fewer than ten mammoths were trapped there.'),
       ('09', 'tundra', 2.3, 'No people lived there to hunt them.'),
       ('10', 'tundra', 4.9, 'The herd grew to a few hundred, and lasted another six thousand years.'),
       ('11', 'build', 3.7, 'Meanwhile, around 2600 BC, in Egypt,'),
       ('12', 'build', 5.0, 'workers built a giant tomb for Pharaoh Khufu. The Great Pyramid.'),
       ('13', 'tundra', 3.4, 'And far to the north, the mammoths were still grazing.'),
       ('14', 'winter', 3.8, 'Then, about four thousand years ago, they vanished.'),
       ('15', 'winter', 2.8, 'Scientists long blamed inbreeding.'),
       ('16', 'winter', 4.9, 'But a 2024 DNA study found the herd stayed stable right to the end.'),
       ('17', 'winter', 4.2, 'Something sudden finished them. Maybe a disease, maybe a disaster.'),
       ('18', 'winter', 2.2, 'Nobody knows what.'),
       ('19', 'winter', 4.0, 'The first people reached the island about four hundred years too late to see them.'),
       ('20', 'giza', 3.4, "So the last mammoths weren't just cave-painting animals."),
       ('21', 'giza', 2.4, 'They shared the planet with the pharaohs.'),
       ('22', 'giza', 3.2, 'Follow for more stories like this.')]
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
from toon import lathe, ball, tube, sweep
from paths import out_dir

def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def seg(t, a, b): return ease((t - a) / (b - a))
def lerp(a, b, u): return a + (b - a) * u
def wobble(t, f, a): return a * math.sin(t * f) + 0.5 * a * math.sin(t * f * 2.3 + 1.0)

reset()
COLD = SET in ('winter', 'map')
sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=30 if COLD else 36, sun_azim=-48, strength=4.6 if SET == 'winter' else 5.2,
                 exposure=0.3 if SET == 'winter' else 0.45)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = FPS
sc.cycles.transparent_max_bounces = 16
if os.environ.get('LITE', '1') == '1':      # same speed-ups as terracotta_army / sticky_rice_wall (cel look is mostly self-lit)
    sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 0; sc.cycles.max_bounces = 3
    sc.cycles.denoising_quality = 'BALANCED'; sc.cycles.use_light_tree = False
if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.5 if COLD else 0.45
hybrid.set_sun(sun)

# ===================================================================== MATERIALS (our own designs)
SAND = toon.toon('sand', '#e3bf86', k=0.3)
DUNE = [hybrid.cel(f'dune{i}', c, shade=0.78) for i, c in enumerate(('#e8c68c', '#dcb377', '#efd29c'))]
STONE = [hybrid.cel(f'pyr{i}', c, shade=0.74) for i, c in enumerate(('#e2c592', '#d6b47c', '#ead09f'))]
ROCK = [hybrid.cel(f'rock{i}', c, shade=0.72) for i, c in enumerate(('#d6a160', '#c48d52', '#e0b274'))]
GREY = [hybrid.cel(f'grock{i}', c, shade=0.72) for i, c in enumerate(('#8d8a86', '#7a7772', '#a09c96'))]
WOOD = hybrid.cel('palmwood', '#8a6440', shade=0.72)
LEAF = hybrid.cel('palmleaf', '#5e9a3e', shade=0.7)
MUDB = hybrid.cel('mudramp', '#c98f57', shade=0.74)
GOLD = hybrid.cel('gold', '#f0b93a', shade=0.75)
BLUE = hybrid.cel('lapis', '#2f5fb0', shade=0.75)
HAIR = hybrid.cel('hairblk', '#141016', shade=0.8, k=0.2)
ROPE = hybrid.cel('rope', '#b08850', shade=0.75)
TUNDRA = hybrid.cel('tundra', '#9aa85e', shade=0.78, k=0.3)
TUND2 = [hybrid.cel(f'tund{i}', c, shade=0.78) for i, c in enumerate(('#a6b468', '#8e9c55', '#b7b979'))]
SNOW = hybrid.cel('snow', '#f2f5fa', shade=0.82, k=0.25)
SNOW2 = [hybrid.cel(f'snow{i}', c, shade=0.82) for i, c in enumerate(('#eef2f8', '#e2e8f2', '#f6f8fb'))]
SEA = hybrid.cel('sea', '#3f86c2', shade=0.82, k=0.2)
ICE = hybrid.cel('icefloe', '#e6f1fb', shade=0.82, k=0.25)
GRASS = hybrid.cel('grass', '#7f9a46', shade=0.72)
FLOWER = hybrid.cel('cotton', '#ffffff', shade=0.85, k=0.2)
IVORY = hybrid.cel('ivory', '#f1e6c8', shade=0.78, k=0.25)
OLDIVORY = hybrid.cel('oldivory', '#d9c9a2', shade=0.76, k=0.25)
BONE = hybrid.cel('bone', '#c9a46a', shade=0.78, k=0.25)
SKIN_BOAT = hybrid.cel('skinboat', '#b98d5a', shade=0.74)
DRIFT = hybrid.cel('driftwood', '#9b8467', shade=0.74)
EYEW = hybrid.cel('eyewhite', '#ffffff', shade=0.95, k=0.1)
PUPIL = hybrid.cel('pupil', '#1a1418', shade=0.9, k=0.1)
TABLET = hybrid.cel('tablet', '#26232c', shade=0.8, k=0.25)

def inked(o, t=0.012): hybrid.hull(o, t); return o

# ===================================================================== MAMMOTH (our own cartoon rig) + elephant variant
VAR = {   # kind: fur, fur_dark, skin (trunk tip / feet), tusk material, tusk curl, ear size, fringe
    'mammoth':  dict(fur='#7a4a2c', dark='#5c3620', foot='#4a3a34', curl=1.0, ear=0.17, fringe=True, dome=True),
    'mammoth2': dict(fur='#8c5732', dark='#6a3f22', foot='#4a3a34', curl=1.0, ear=0.17, fringe=True, dome=True),
    'mammoth3': dict(fur='#6b3f25', dark='#4d2c19', foot='#4a3a34', curl=1.0, ear=0.17, fringe=True, dome=True),
    'elephant': dict(fur='#9a958f', dark='#7f7a74', foot='#6f6a64', curl=0.0, ear=0.62, fringe=False, dome=False),
}
MAMMOTHS = []

def mammoth(name, kind='mammoth', loc=(0, 0, 0), rot_z=0.0, s=1.0, calf=False):
    """Rig: root (ground, facing -Y) > body > neck pivot > head (eyes/ears/tusks/trunk chain); 4 leg pivots; tail.
    Returns dict with joints. s = overall scale (1.0 ~ 3 m at the shoulder next to our ~1.7 m characters)."""
    V_ = VAR[kind]; X = '_' + kind
    fur = hybrid.cel('fur' + X, V_['fur'], shade=0.74); dark = hybrid.cel('furd' + X, V_['dark'], shade=0.72)
    foot = hybrid.cel('foot' + X, V_['foot'], shade=0.75)
    root = empty(name, loc, (0, 0, rot_z)); root.scale = (s,) * 3
    body = empty(name + '_body', (0, 0, 0), (0, 0, 0), root)
    elephant = kind == 'elephant'
    inked(ball(name + '_torso', 1.0, (0, 0.25, 1.75), fur, body, scale=(0.82, 1.3, 0.82) if not elephant else (0.78, 1.3, 0.78), seg=40), 0.03)
    if not elephant:
        inked(ball(name + '_hump', 0.72, (0, -0.4, 2.3), fur, body, scale=(0.82, 0.95, 0.85), seg=32), 0.03)   # high shoulder hump
    if V_['fringe']:   # shaggy skirt: hanging tufts along the belly, sides and chest
        for i in range(30):
            a = 2 * math.pi * i / 30; x = 0.74 * math.cos(a); y = 0.25 + 1.15 * math.sin(a); L = 0.32 + 0.1 * ((i * 7) % 3)
            inked(tube(f'{name}_tuft{i}', (x, y, 1.4), (x * 1.08, y * 1.02, 1.4 - L), 0.24, 0.07, dark if i % 2 else fur, body, n=10), 0.02)
    # legs: pivot at the hip, pillar + flat round foot
    legs = {}
    for k, (lx, ly) in {'FL': (0.45, -0.55), 'FR': (-0.45, -0.55), 'BL': (0.45, 0.95), 'BR': (-0.45, 0.95)}.items():
        p = empty(f'{name}_leg{k}', (lx, ly, 1.35), (0, 0, 0), body)
        inked(cyl(f'{name}_legm{k}', 0.27, 1.2, (0, 0, -0.62), fur, p, n=20, r2=0.25, bev=0.05), 0.025)
        inked(cyl(f'{name}_foot{k}', 0.29, 0.14, (0, 0, -1.28), foot, p, n=20, bev=0.04), 0.02)
        legs[k] = p
    tail = empty(name + '_tailp', (0, 1.5, 1.95), (0, 0, 0), body)
    inked(tube(name + '_tail', (0, 0, 0), (0, 0.15, -0.55), 0.06, 0.04, fur, tail, n=10), 0.012)
    inked(ball(name + '_tailtuft', 0.1, (0, 0.17, -0.62), dark, tail, scale=(1, 1, 1.4)), 0.01)
    # head on a neck pivot
    neck = empty(name + '_neck', (0, -0.95, 2.05), (0, 0, 0), body)
    inked(ball(name + '_head', 0.62, (0, -0.35, 0.25), fur, neck, scale=(0.9, 0.95, 1.0), seg=36), 0.025)
    if V_['dome']: inked(ball(name + '_dome', 0.42, (0, -0.25, 0.78), dark, neck, scale=(0.85, 0.9, 0.9), seg=28), 0.02)
    ears = []
    for sx in (1, -1):
        e = empty(f'{name}_earp{sx}', (sx * 0.48, -0.2, 0.35), (0, 0, 0), neck)
        r = V_['ear']
        inked(ball(f'{name}_ear{sx}', r, (sx * r * 0.5, 0.0, -r * 0.25), dark if not elephant else fur, e, scale=(0.35, 1.0, 1.15) if elephant else (0.6, 0.9, 1.0)), 0.012)
        ears.append((e, sx))
    eyes = []
    for sx in (1, -1):
        ew = inked(ball(f'{name}_eye{sx}', 0.12, (sx * 0.3, -0.8, 0.42), EYEW, neck, scale=(0.75, 0.5, 1.0)), 0.012)
        pu = ball(f'{name}_pup{sx}', 0.065, (sx * 0.31, -0.86, 0.4), PUPIL, neck, scale=(0.8, 0.5, 1.0))
        hi = ball(f'{name}_hi{sx}', 0.022, (sx * 0.29, -0.9, 0.45), EYEW, neck)
        eyes.append(ew); eyes.append(pu); eyes.append(hi)
        br = inked(box(f'{name}_brow{sx}', (0.2, 0.05, 0.05), (sx * 0.3, -0.82, 0.6), dark, neck, rot=(0, sx * -0.15, 0), bev=0.02), 0.008)
        eyes.append(br)
    # trunk: chain of 7 segments (each a child of the previous), curl by rotating every joint the same angle
    trunk = []; par = empty(name + '_tr0', (0, -0.85, 0.1), (0, 0, 0), neck)
    seglen = 0.24; r0 = 0.2
    for i in range(7):
        rr = r0 * (1 - i * 0.1); rn = r0 * (1 - (i + 1) * 0.1)
        inked(tube(f'{name}_trs{i}', (0, 0, 0), (0, 0, -seglen), rr, rn, fur if i < 6 else foot, par, n=14), 0.014)
        trunk.append(par)
        par = empty(f'{name}_tr{i + 1}', (0, 0, -seglen), (0, 0, 0), par)
    tusks = []
    if not calf:
        for sx in (1, -1):
            if elephant:
                pts = [(sx * 0.25, -0.72, -0.05), (sx * 0.3, -0.95, -0.3), (sx * 0.32, -1.25, -0.35)]; rad = [0.07, 0.06, 0.035]
            else:      # long tusks: down, forward, out, then curling up and in
                pts = [(sx * 0.26, -0.7, 0.0), (sx * 0.38, -1.0, -0.45), (sx * 0.55, -1.45, -0.55), (sx * 0.62, -1.85, -0.3),
                       (sx * 0.48, -2.05, 0.1), (sx * 0.25, -1.98, 0.35)]
                rad = [0.1, 0.095, 0.085, 0.07, 0.055, 0.03]
            tusks.append(inked(sweep(f'{name}_tusk{sx}', pts, rad, IVORY, neck, n=14), 0.014))
    M = dict(root=root, body=body, legs=legs, neck=neck, ears=ears, eyes=eyes, trunk=trunk, tail=tail, tusks=tusks, s=s, kind=kind, calf=calf)
    MAMMOTHS.append(M); return M

def m_pose(M, t=0.0, walk=0.0, speed=1.0, head=0.0, turn=0.0, trunk=0.35, swing=0.0, ear=0.0, blink=False, graze=0.0):
    """walk: 0..1 gait amount (legs swing, body bob); head: neck pitch deg (+ = up); turn: neck yaw deg;
    trunk: curl per joint (rad, + = curls toward the mouth / forward-up); swing: trunk side sway amount; graze: chewing bob."""
    ph = t * speed * 2 * math.pi
    for k, p in M['legs'].items():
        sgn = 1 if k in ('FL', 'BR') else -1
        p.rotation_euler = (math.radians(20 * walk * sgn * math.sin(ph)), 0, 0)
    M['body'].location.z = 0.05 * walk * abs(math.sin(ph))
    M['body'].rotation_euler = (0, math.radians(2.5 * walk * math.sin(ph)), 0)
    M['neck'].rotation_euler = (math.radians(head + 4 * walk * math.sin(ph * 2) + 6 * graze * math.sin(t * 9)), 0, math.radians(turn))
    for i, j in enumerate(M['trunk']):
        j.rotation_euler = (-trunk * (0.6 + 0.12 * i) * (1 if i else 0.6), math.radians(swing * 10 * math.sin(t * 2.4 + i * 0.6)), 0)
    for e, sx in M['ears']: e.rotation_euler = (0, 0, sx * (ear + 0.12 * math.sin(t * 3.1)))
    M['tail'].rotation_euler = (0, math.radians(18 * math.sin(t * 5)), 0)
    for o in M['eyes']:
        if '_brow' in o.name: continue
        o.scale.z = 0.12 if blink else 1.0

def m_place(M, x, y, heading):
    M['root'].location = (x, y, 0.0); M['root'].rotation_euler.z = heading

def hide_m(M): M['root'].location = (0, 0, -80)

# ===================================================================== SMALL PROPS
def palm(name, loc, h=5.0, lean=(0.15, 0.05), seed=1):
    rnd = random.Random(seed); root = empty(name, loc); top = (lean[0] * h, lean[1] * h, h)
    inked(tube(name + '_tr', (0, 0, 0), top, 0.16, 0.1, WOOD, root, n=12), 0.02)
    for k in range(7):
        a = k * 2 * math.pi / 7 + rnd.uniform(-0.2, 0.2); L = rnd.uniform(1.6, 2.2)
        tip = (top[0] + math.cos(a) * L, top[1] + math.sin(a) * L, top[2] - 0.7)
        mid = (top[0] + math.cos(a) * L * 0.5, top[1] + math.sin(a) * L * 0.5, top[2] + 0.25)
        inked(sweep(f'{name}_lf{k}', [top, mid, tip], [0.05, 0.2, 0.03], LEAF, root, n=8, flat=0.2), 0.012)
    return root

def rock(name, loc, r, seed, flat=0.6, mat=None):
    rnd = random.Random(seed); m = mat or ROCK[seed % 3]
    return inked(ball(name, r, loc, m, None, scale=(rnd.uniform(0.9, 1.3), rnd.uniform(0.8, 1.1), flat), seg=16), 0.012)

def pyramid(name, loc, half, h, layers=24, upto=1.0, ink=0.03):
    """Stepped cartoon pyramid (cleopatra_iphone): stacked limestone courses."""
    root = empty(name, loc); dz = h / layers
    for i in range(int(round(layers * upto))):
        s = half * (1 - i / layers)
        inked(box(f'{name}_c{i}', (2 * s, 2 * s, dz), (0, 0, (i + 0.5) * dz), STONE[i % 3], root, bev=min(0.08, dz * 0.15)), ink)
    return root

def dunes(y0=48.0, seed=5):
    rnd = random.Random(seed)
    for i in range(18):
        x = -90 + i * 10 + rnd.uniform(-3, 3); y = y0 + rnd.uniform(0, 20); r = rnd.uniform(7, 13)
        inked(ball(f'dune{i}', r, (x, y, -r * 0.55), DUNE[i % 3], None, scale=(1.8, 1.0, 0.6), seg=24), 0.05)

def block(name, loc, size=(1.1, 0.8, 0.7), rot_z=0.0, mat=None, parent=None):
    return inked(box(name, size, loc, mat or STONE[1], parent, rot=(0, 0, rot_z), bev=0.05), 0.012)

def dust(name, n=8, col='#f1dcb4'):
    m = hybrid.cel(name + '_m', col, shade=0.82, k=0.25); P = []
    for i in range(n): P.append(inked(ball(f'{name}{i}', 0.08, (0, 0, -50), m, None, seg=16), 0.01))
    return P

def puff_at(P, base, t, t0, rate=0.05, life=0.7, spread=0.35):
    for i, p in enumerate(P):
        born = t0 + i * rate; u = (t - born) / life
        if u < 0 or u > 1: p.location = (0, 0, -50); continue
        a = i * 2.39996; r = spread * ease(u)
        p.location = (base[0] + math.cos(a) * r, base[1] + math.sin(a) * r * 0.5 - 0.05, base[2] + 0.25 * u)
        sz = (0.5 + 1.2 * ease(u)) * (1 - max(0, u - 0.6) / 0.4); p.scale = (max(sz, 0.01),) * 3

def grass_tufts(n, area, seed, flowers=True):
    rnd = random.Random(seed); (x0, x1), (y0, y1) = area
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if abs(x) < 1.6 and -2.5 < y < 2.0: continue          # keep the acting spot clear
        h = rnd.uniform(0.18, 0.4)
        inked(cyl(f'tuft{seed}_{i}', 0.12, h, (x, y, h / 2), GRASS, None, n=8, r2=0.01, bev=0), 0.008)
        if flowers and i % 3 == 0:
            inked(tube(f'stem{seed}_{i}', (x + 0.1, y, 0), (x + 0.12, y, 0.42), 0.008, 0.008, GRASS, None, n=6), 0.004)
            inked(ball(f'cott{seed}_{i}', 0.05, (x + 0.12, y, 0.46), FLOWER, None, seg=12), 0.004)

def snowfall(n=60, seed=3):
    rnd = random.Random(seed); P = []
    for i in range(n):
        o = ball(f'flake{i}', 0.03, (0, 0, -50), SNOW, None, seg=8)
        P.append((o, rnd.uniform(-5, 5), rnd.uniform(-4, 6), rnd.uniform(0, 4), rnd.uniform(0.6, 1.1), rnd.uniform(0, 6.28)))
    return P

def snow_at(P, t, wind=0.3, cx=0.0, cy=0.0):
    for o, x, y, z0, v, ph in P:
        z = (z0 - v * t) % 4.0
        o.location = (cx + x + wind * t + 0.15 * math.sin(t * 1.7 + ph), cy + y, z)

def tusk_prop(name, loc, rot_z=0.0, sink=0.0, mat=None):
    """A lone old tusk lying half buried (curved sweep)."""
    root = empty(name, loc, (0, 0, rot_z))
    pts = [(0, 0, -0.1 - sink), (0.45, 0.0, 0.12), (0.95, 0.15, 0.28), (1.35, 0.45, 0.3), (1.55, 0.8, 0.18)]
    inked(sweep(name + '_t', pts, [0.12, 0.11, 0.09, 0.065, 0.035], mat or OLDIVORY, root, n=14), 0.014)
    return root

def skull_prop(name, loc, rot_z=0.0):
    """Big old mammoth skull (cartoon): domed bone with eye holes, two tusk stubs."""
    root = empty(name, loc, (0, 0, rot_z))
    inked(ball(name + '_s', 0.55, (0, 0, 0.42), BONE, root, scale=(0.9, 0.8, 0.85), seg=28), 0.016)
    inked(ball(name + '_d', 0.35, (0, 0.1, 0.82), BONE, root, scale=(0.85, 0.8, 0.8), seg=20), 0.014)
    for sx in (1, -1):
        ball(f'{name}_eh{sx}', 0.1, (sx * 0.3, -0.4, 0.5), PUPIL, root, scale=(0.8, 0.4, 0.9))
        inked(sweep(f'{name}_tk{sx}', [(sx * 0.2, -0.35, 0.15), (sx * 0.35, -0.8, 0.05), (sx * 0.5, -1.2, 0.18), (sx * 0.4, -1.45, 0.45)],
                    [0.09, 0.08, 0.06, 0.03], OLDIVORY, root, n=12), 0.012)
    return root

def boat(name, loc, rot_z=0.0):
    """Skin boat (our own simple design): hide-covered open hull with a wooden gunwale."""
    root = empty(name, loc, (0, 0, rot_z))
    bm_ = lathe(name + '_hull', [(0.0, -0.32), (0.45, -0.28), (0.62, -0.1), (0.66, 0.12), (0.6, 0.14)], SKIN_BOAT, root, n=40, close=False)
    bm_.scale = (1.0, 3.2, 1.0); bm_.location = (0, 0, 0.3); inked(bm_, 0.02)
    g = lathe(name + '_gun', [(0.6, 0.12), (0.67, 0.12), (0.67, 0.16), (0.6, 0.16)], DRIFT, root, n=40); g.scale = (1.0, 3.2, 1.0); g.location = (0, 0, 0.3)
    inked(g, 0.01)
    inked(tube(name + '_oar', (0.3, -0.6, 0.5), (-0.5, 1.4, 0.55), 0.03, 0.03, DRIFT, root, n=8), 0.008)
    return root

# ===================================================================== SETS
def far_ring(seed=11, snow=False):
    """Low hills + distant snowy mountains so no camera sees an empty horizon."""
    rnd = random.Random(seed)
    for i in range(14):
        a = math.radians(-80 + i * 12 + rnd.uniform(-4, 4)); d = rnd.uniform(55, 75); r = rnd.uniform(9, 16)
        x, y = math.sin(a) * d, math.cos(a) * d
        inked(ball(f'hill{i}', r, (x, y, -r * 0.55), (SNOW2 if snow else TUND2)[i % 3], None, scale=(1.8, 1.0, 0.5), seg=24), 0.05)
    for i in range(7):
        x = -70 + i * 22 + rnd.uniform(-5, 5); y = 110 + rnd.uniform(0, 20); h = rnd.uniform(14, 24)
        o = inked(cyl(f'mtn{i}', h * 0.9, h, (x, y, h / 2 - 1), GREY[i % 3], None, n=7, r2=0.5, bev=0), 0.08)
        inked(cyl(f'mcap{i}', h * 0.36, h * 0.42, (x, y, h - 1 - h * 0.21 + 0.05), SNOW, None, n=7, r2=0.4, bev=0), 0.06)

def build_tundra():
    W = {}
    box('ground', (400, 400, 0.1), (0, 0, -0.05), TUNDRA, bev=0)
    # the sea behind (north), with floating ice floes
    box('sea', (400, 200, 0.1), (0, 130, -0.02), SEA, bev=0)
    rnd = random.Random(4)
    for i in range(16):
        x = rnd.uniform(-60, 60); y = rnd.uniform(34, 70); r = rnd.uniform(0.8, 2.6)
        inked(cyl(f'floe{i}', r, 0.25, (x, y, 0.05), ICE, None, n=9, bev=0.05), 0.03)
    box('beach', (400, 6, 0.1), (0, 31, 0.0), GREY[2], bev=0)
    # snow patches + low hummocks
    for i in range(12):
        x = rnd.uniform(-25, 25); y = rnd.uniform(4, 28)
        if abs(x) < 4 and y < 8: continue
        inked(cyl(f'snowp{i}', rnd.uniform(0.8, 2.2), 0.06, (x, y, 0.0), SNOW, None, n=12, bev=0.03), 0.01)
    for i in range(10):
        x = rnd.uniform(-30, 30); y = rnd.uniform(12, 30); r = rnd.uniform(2, 4)
        inked(ball(f'humm{i}', r, (x, y, -r * 0.7), TUND2[i % 3], None, scale=(1.6, 1.0, 0.45), seg=20), 0.03)
    far_ring()
    grass_tufts(80, ((-9, 9), (-2.5, 14)), 7)
    for i, (x, y, r) in enumerate(((-3.2, -2.6, 0.35), (3.4, -1.8, 0.45), (-4.6, 2.4, 0.6), (5.2, 4.0, 0.5), (-2.0, 7.5, 0.7), (7.5, 9.0, 0.8))):
        rock(f'rk{i}', (x, y, 0.0), r, i, mat=GREY[i % 3])
    W['dust'] = dust('dust', col='#c8c3a6')
    return W

def build_winter():
    W = {}
    box('ground', (400, 400, 0.1), (0, 0, -0.05), SNOW, bev=0)
    box('sea', (400, 200, 0.1), (0, 130, -0.02), hybrid.cel('wsea', '#5c8fb8', shade=0.82, k=0.2), bev=0)
    rnd = random.Random(5)
    for i in range(18):
        x = rnd.uniform(-60, 60); y = rnd.uniform(34, 70); r = rnd.uniform(1.0, 3.2)
        inked(cyl(f'floe{i}', r, 0.3, (x, y, 0.05), ICE, None, n=9, bev=0.05), 0.03)
    for i in range(10):
        x = rnd.uniform(-30, 30); y = rnd.uniform(8, 30); r = rnd.uniform(2, 4)
        inked(ball(f'drift{i}', r, (x, y, -r * 0.7), SNOW2[i % 3], None, scale=(1.6, 1.0, 0.45), seg=20), 0.03)
    far_ring(12, snow=True)
    for i, (x, y, r) in enumerate(((-3.4, -2.4, 0.35), (3.8, -1.5, 0.4), (-5.0, 3.0, 0.6), (5.5, 5.0, 0.55), (-1.8, 8.5, 0.6))):
        o = rock(f'rk{i}', (x, y, 0.0), r, i, mat=GREY[i % 3])
        inked(ball(f'rkcap{i}', r * 0.8, (x, y, r * 0.35), SNOW, None, scale=(1.1, 0.95, 0.35), seg=14), 0.008)
    rnd2 = random.Random(9)
    for i in range(30):   # dry grass poking through the snow
        x, y = rnd2.uniform(-8, 8), rnd2.uniform(-4, 12)
        if abs(x) < 2.2 and -3 < y < 3: continue
        inked(cyl(f'dry{i}', 0.08, 0.25, (x, y, 0.12), hybrid.cel('drygrass', '#b8a878', shade=0.75), None, n=6, r2=0.01, bev=0), 0.006)
    W['snow'] = snowfall()
    W['dust'] = dust('wdust', col='#ffffff')
    return W

def build_map():
    """Oblique 'map': Siberian mainland (south, foreground), a low land bridge, Wrangel Island (north); the sea rises."""
    W = {}
    W['sea'] = box('sea', (600, 600, 0.1), (0, 0, -1.2), SEA, bev=0)
    inked(box('mainland', (220, 60, 2.0), (0, -38, -0.7), TUNDRA, bev=0.6), 0.05)
    rnd = random.Random(2)
    for i in range(12):
        x = rnd.uniform(-60, 60); y = rnd.uniform(-60, -16); r = rnd.uniform(3, 7)
        inked(ball(f'mhill{i}', r, (x, y, 0.3 - r * 0.6), TUND2[i % 3], None, scale=(1.6, 1.0, 0.5), seg=20), 0.04)
    for i in range(6):
        x = -50 + i * 20 + rnd.uniform(-4, 4); y = -55 + rnd.uniform(-4, 4); h = rnd.uniform(7, 11)
        inked(cyl(f'mm{i}', h * 0.8, h, (x, y, h / 2), GREY[i % 3], None, n=7, r2=0.4, bev=0), 0.05)
        inked(cyl(f'mmc{i}', h * 0.32, h * 0.4, (x, y, h - h * 0.2), SNOW, None, n=7, r2=0.3, bev=0), 0.04)
    # land bridge: low, wide (gets flooded)
    inked(box('bridge', (16, 44, 1.0), (5, 12, -1.05), TUND2[1], bev=0.4), 0.04)
    # Wrangel Island: raised plateau with hills and snow
    W['island'] = inked(ball('island', 14, (6, 44, -5.6), TUNDRA, None, scale=(1.4, 1.0, 0.5), seg=40), 0.05)
    for i in range(6):
        a = i * 1.05; inked(ball(f'ihill{i}', 3.5, (6 + 9 * math.cos(a), 44 + 6 * math.sin(a), 0.2), TUND2[i % 3], None, scale=(1.5, 1.0, 0.5), seg=20), 0.03)
    inked(ball('isnow', 4, (2, 48, 0.9), SNOW, None, scale=(1.5, 1.0, 0.35), seg=20), 0.03)
    for i in range(20):
        x = rnd.uniform(-60, 60); y = rnd.uniform(20, 90)
        if abs(x - 6) < 22 and abs(y - 44) < 16: continue
        inked(cyl(f'mfloe{i}', rnd.uniform(1, 3), 0.3, (x, y, -1.1), ICE, None, n=8, bev=0.05), 0.03)
    return W

def build_giza():
    W = {}
    box('ground', (400, 400, 0.1), (0, 0, -0.05), SAND, bev=0)
    W['pyr'] = pyramid('great', (3.0, 34.0, 0), 15.0, 19.0, layers=26)
    pyramid('khafre', (-24.0, 52.0, 0), 11.0, 14.0, layers=20, ink=0.04); pyramid('menkaure', (-44.0, 66.0, 0), 6.5, 8.0, layers=14, ink=0.05)
    dunes(60.0)
    palm('palm0', (-6.2, 5.0, 0), h=5.0, lean=(0.12, 0.05), seed=1); palm('palm1', (7.0, 6.5, 0), h=4.3, lean=(-0.15, 0.02), seed=2)
    palm('palm2', (-10.0, 12.0, 0), h=5.5, lean=(0.05, 0.0), seed=3); palm('palm3', (12.0, 14.0, 0), h=5.0, lean=(-0.05, 0.0), seed=4)
    for i, (x, y, r) in enumerate(((-3.9, -2.4, 0.35), (4.1, -2.0, 0.3), (-4.8, 0.6, 0.5), (5.2, 2.6, 0.45), (-1.1, 4.6, 0.3), (2.0, 5.2, 0.35))):
        rock(f'rk{i}', (x, y, 0.0), r, i)
    for i in range(6):
        block(f'ruin{i}', (-6 + i * 2.4 + (i % 2) * 0.6, 10.0 + (i % 3) * 1.3, 0.3), (1.0, 0.8, 0.6), i * 0.5, STONE[i % 3])
    W['dust'] = dust('dust')
    return W

def build_build():
    W = {}
    box('ground', (400, 400, 0.1), (0, 0, -0.05), SAND, bev=0)
    W['pyr'] = pyramid('great_wip', (4.0, 26.0, 0), 15.0, 19.0, layers=26, upto=0.62)
    inked(box('ramp', (3.2, 22.0, 1.0), (-9.5, 18.0, 5.6), MUDB, rot=(math.radians(31), 0, 0), bev=0.05), 0.03)
    for k in range(8): block(f'wait{k}', (-4.5 + (k % 4) * 1.3, 8.0 + (k // 4) * 1.3, 0.35), (1.0, 0.8, 0.7), k * 0.3, STONE[k % 3])
    pyramid('quarry_far', (-34.0, 60.0, 0), 4.0, 2.0, layers=4, ink=0.04)
    dunes(56.0, seed=7)
    palm('bpalm0', (7.5, 4.0, 0), h=4.6, lean=(-0.12, 0.02), seed=5); palm('bpalm1', (-7.5, 6.0, 0), h=5.2, lean=(0.1, 0.0), seed=6)
    W['sledge'] = empty('sledge', (-0.4, 2.6, 0.0))
    for sx in (-0.4, 0.4): inked(box(f'runner{sx}', (0.12, 1.7, 0.12), (sx, 0, 0.06), WOOD, W['sledge'], bev=0.03), 0.008)
    block('hero_block', (0, 0, 0.52), (1.1, 1.3, 0.8), 0.0, STONE[2], W['sledge'])
    W['rope'] = tube('rope', (0.0, -0.65, 0.2), (-0.15, -2.1, 0.95), 0.025, 0.025, ROPE, W['sledge'], n=8)
    W['dust'] = dust('bdust')
    for i, (x, y, r) in enumerate(((-2.6, -1.8, 0.3), (3.2, -1.2, 0.35), (2.6, 3.6, 0.4))): rock(f'brk{i}', (x, y, 0.0), r, i + 2)
    return W

# ===================================================================== HUMAN CAST + POSES
P_IDLE = {'shoulder.L': (-6, 0, 12), 'shoulder.R': (-6, 0, -12), 'elbow.L': (-20, 0, 0), 'elbow.R': (-20, 0, 0)}
P_HIPS = {'shoulder.L': (12, 0, 40), 'elbow.L': (-95, 0, 0), 'shoulder.R': (12, 0, -40), 'elbow.R': (-95, 0, 0), 'spine': (3, 0, 0)}
P_SHRUG = {'shoulder.L': (-30, 0, 55), 'elbow.L': (-80, 0, 0), 'shoulder.R': (-30, 0, -55), 'elbow.R': (-80, 0, 0), 'neck': (0, 0, 8)}
P_POINT = dict(P_IDLE, **{'shoulder.L': (-80, 0, 10), 'elbow.L': (-10, 0, 0)})
P_POINT_UP = dict(P_IDLE, **{'shoulder.L': (-150, 0, 10), 'elbow.L': (-15, 0, 0)})
P_WAVE = dict(P_IDLE, **{'shoulder.R': (-160, 0, -22), 'elbow.R': (-25, 0, 0)})
P_SCRATCH = dict(P_IDLE, **{'shoulder.R': (-150, 0, -60), 'elbow.R': (-110, 0, 0), 'neck': (0, 0, -6)})
P_HOLD = dict(P_IDLE, **{'shoulder.R': (-60, 0, -8), 'elbow.R': (-70, 0, 0), 'shoulder.L': (-55, 0, 10), 'elbow.L': (-75, 0, 0)})
P_LOOK = dict(P_HOLD, **{'neck': (-14, 0, 0)})
P_PULL = {'spine': (-16, 0, 0), 'shoulder.L': (-45, 0, 25), 'elbow.L': (-100, 0, 0), 'shoulder.R': (-45, 0, -25), 'elbow.R': (-100, 0, 0)}
P_ARMSUP = {'shoulder.L': (-150, 0, 60), 'elbow.L': (-20, 0, 0), 'shoulder.R': (-150, 0, -60), 'elbow.R': (-20, 0, 0)}
P_CROUCH = dict(P_IDLE, **{'spine': (-28, 0, 0), 'shoulder.L': (-70, 0, 8), 'elbow.L': (-30, 0, 0), 'hip.L': (-40, 0, 0), 'knee.L': (60, 0, 0),
                           'hip.R': (-40, 0, 0), 'knee.R': (60, 0, 0)})

def put(R, P, hands=('fist', 'fist'), **face):
    hybrid.pose(R, P); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **face)

def talk(t, rate=9): return ('A', 'E', 'O', 'E')[int(t * rate) % 4]
def walk(R, t, speed=2.2, amp=26):
    s = math.sin(t * speed * math.pi); P = {'hip.L': (amp * s, 0, 4), 'hip.R': (-amp * s, 0, -4), 'knee.L': (max(0, -s) * 40, 0, 0),
                                           'knee.R': (max(0, s) * 40, 0, 0)}
    R['J']['hips'].location.z = 0.6 + 0.02 * abs(math.cos(t * speed * math.pi)); return P

PHARAOH = dict(hybrid.CHARACTERS['eg_worker'], id='eg_pharaoh', mat_suffix='_egk', belt='#f0b93a', collar='#2f5fb0', collar_b='#f0b93a',
               hat='short', face=dict(hybrid.CHARACTERS['eg_worker']['face'], moustache='none'))
SCIENTIST = dict(hybrid.CHARACTERS['asha'], id='sci', mat_suffix='_sci', jacket='#f1ede4', scarf='#3a7fc0', hat_band='#3a7fc0')
HUNTER = dict(hybrid.PETYA, id='hunter', mat_suffix='_hun', jacket='#9a6b43', jacket_d='#7d5434', scarf='#efe7d6', belt='#5a3c26',
              brass='#d8c8a8', trouser='#6b4a30', boot='#5a3c26', hat='ushanka', hat_main='#8a6040', hat_band='#efe7d6', hat_star=None, badge=None,
              skin='#b8835c', face=dict(moustache='none', brow_col=(30, 20, 16, 255), skin=(184, 131, 92), nose_col=(150, 92, 60, 255),
                                        nose_hi=(206, 150, 112, 255), blush_col=(200, 90, 72)))

def nemes(R):
    """Khufu's royal headcloth (gold with blue stripes), side lappets, short false beard: our own cartoon design (cleopatra_iphone)."""
    hd = R['J']['head']; n = R['root'].name
    hybrid._hair_shell(hd, GOLD, front=0.22, back=-0.12, r=0.305)
    for i, z in enumerate((0.47, 0.53)):
        s = lathe(f'{n}_str{i}', [(0.0, z + 0.06), (0.2, z + 0.03), (0.0, z)], BLUE, hd, n=48); s.location = (0, 0.06, 0.0); s.scale = (1.0, 1.0, 0.3)
    for sx in (1, -1):
        inked(box(f'{n}_lap{sx}', (0.12, 0.05, 0.42), (sx * 0.27, -0.06, 0.12), GOLD, hd, rot=(0.12, 0, 0), bev=0.02), 0.008)
        for k in range(3): box(f'{n}_lapst{sx}{k}', (0.124, 0.054, 0.03), (sx * 0.27, -0.06, 0.25 - k * 0.12), BLUE, hd, rot=(0.12, 0, 0), bev=0.005)
    inked(tube(n + '_beard', (0, -0.215, 0.03), (0, -0.2, -0.1), 0.03, 0.026, HAIR, hd, n=12), 0.006)
    inked(tube(n + '_ucobra', (0, -0.3, 0.42), (0, -0.33, 0.52), 0.02, 0.016, GOLD, hd, n=10), 0.005)

def tablet(R, side='R'):
    w = R['J']['wrist.' + side]; root = empty(R['root'].name + '_tab', (0.0, -0.07, -0.1), (math.radians(90), 0, 0), w)
    inked(box(root.name + '_b', (0.26, 0.34, 0.025), (0, 0, 0), TABLET, root, bev=0.012), 0.006)
    m = hybrid.cel('tabscreen', '#7fd0ff', shade=0.95, k=0.05)
    box(root.name + '_s', (0.23, 0.3, 0.004), (0, 0, -0.0135), m, root, bev=0.0)
    box(root.name + '_s2', (0.23, 0.3, 0.004), (0, 0, 0.0135), m, root, bev=0.0)
    return root

# ===================================================================== CAST PER SET
def build_cast(W):
    C = {}
    if SET == 'giza':
        if SHOT in ('20', '21', '22'):
            C['khufu'] = hybrid.character('khufu', (-1.5, -0.9, 0), math.radians(-20), PHARAOH); nemes(C['khufu'])
        C['m'] = mammoth('mam', 'mammoth', (0, 0, 0), 0.0)
    elif SET == 'build':
        C['khufu'] = hybrid.character('khufu', (1.7, 0.1, 0), math.radians(30), PHARAOH); nemes(C['khufu'])
        C['w1'] = hybrid.character('w1', (-1.05, 1.0, 0), math.radians(8), 'eg_worker')
        C['w2'] = hybrid.character('w2', (-0.15, 0.2, 0), math.radians(8), 'eg_worker')
    elif SET == 'tundra':
        if SHOT == '03':
            C['m'] = mammoth('mam', 'mammoth', (-1.9, 0, 0), 0.0); C['e'] = mammoth('ele', 'elephant', (1.9, 0, 0), 0.0)
        elif SHOT in ('02', '13'):
            C['m'] = mammoth('mam', 'mammoth', (0, 0, 0), 0.0)
        elif SHOT in ('07', '08'):
            rnd = random.Random(8); C['herd'] = []
            spots = [(0, 0), (-2.6, 1.2), (2.7, 1.5), (-1.2, 3.4), (1.6, 4.2), (-3.8, 4.6), (0.7, 1.9)]
            for i, (x, y) in enumerate(spots):
                calf = i in (5, 6); C['herd'].append(mammoth(f'h{i}', ('mammoth', 'mammoth2', 'mammoth3')[i % 3], (x, y, 0), rnd.uniform(-0.4, 0.4),
                                                             s=0.55 if calf else rnd.uniform(0.9, 1.05), calf=calf))
        elif SHOT == '09':
            C['m'] = mammoth('mam', 'mammoth2', (0, 0, 0), 0.0, s=0.55, calf=True)
            C['mom'] = mammoth('mom', 'mammoth', (-3.6, 4.6, 0), 0.5)
        elif SHOT == '10':
            rnd = random.Random(10); C['herd'] = []
            for i in range(26):
                x = rnd.uniform(-14, 14); y = rnd.uniform(-1, 26)
                if abs(x) < 2.5 and y < 1.5: x += 4 * (1 if x >= 0 else -1)
                calf = i % 5 == 4
                C['herd'].append(mammoth(f'h{i}', ('mammoth', 'mammoth2', 'mammoth3')[i % 3], (x, y, 0), rnd.uniform(-math.pi, math.pi),
                                         s=0.55 if calf else rnd.uniform(0.85, 1.05), calf=calf))
    elif SET == 'winter':
        if SHOT in ('15', '16', '18'):
            C['sci'] = hybrid.character('sci', (0.9, -0.4, 0), math.radians(-25), SCIENTIST)
            C['tab'] = tablet(C['sci']); W['skull'] = skull_prop('skull', (-0.7, 0.2, 0.0), math.radians(-15))
        elif SHOT == '19':
            C['hun'] = hybrid.character('hun', (0, 0, 0), 0.0, HUNTER)
            box('shorewater', (40, 60, 0.1), (-24.5, 10, -0.03), hybrid.cel('wsea2', '#5c8fb8', shade=0.82, k=0.2), bev=0)
            W['boat'] = boat('boat', (-4.2, 2.6, 0.0), math.radians(-80))
            W['tusk'] = tusk_prop('tusk', (0.9, 0.6, 0.0), math.radians(160), sink=0.05)
        elif SHOT == '04':
            W['tusk'] = tusk_prop('tusk', (-0.6, 0.4, 0.0), math.radians(20), sink=0.1)
            W['skull'] = skull_prop('skull', (1.6, 2.2, -0.25), math.radians(-30))
        elif SHOT == '14':
            W['tusk'] = tusk_prop('tusk', (-0.3, 0.2, 0.0), math.radians(-10), sink=0.08)
        elif SHOT == '17':
            C['m'] = mammoth('mam', 'mammoth', (0, 0, 0), 0.0)
    elif SET == 'map':
        C['herd'] = []
        for i, (x, y) in enumerate(((2, 40), (8, 46), (11, 41), (4, 47), (6, 22), (0, 30))):
            C['herd'].append(mammoth(f'mh{i}', 'mammoth', (x, y, 0.4), i * 1.1, s=0.9))
    return C

# ===================================================================== ACTING (t = seconds into the shot)
def act(C, W, t):
    if SHOT == '01':   # hook: a woolly mammoth strolls past the Great Pyramid, stops, swings its trunk, looks at us
        m = C['m']; u = seg(t, 0.0, 2.6); x = lerp(-6.0, -0.4, u)
        m_place(m, x, 1.0, math.radians(90 - 70 * seg(t, 2.4, 3.2)))
        m_pose(m, t, walk=1.0 - seg(t, 2.2, 2.7), speed=0.9, head=6 * seg(t, 2.6, 3.0), turn=0, trunk=0.25 + 0.5 * seg(t, 2.8, 3.4), swing=1.0,
               ear=0.1, blink=3.6 < t < 3.72)
    elif SHOT == '02':   # close on the face: blink, trunk curls up like a wave, then it steps toward us
        m = C['m']; m_place(m, 0, 0.6 - 0.5 * seg(t, 2.3, DUR), math.radians(8))
        m_pose(m, t, walk=seg(t, 2.2, 2.6), speed=0.9, head=4, turn=-6 + 10 * seg(t, 0.4, 1.4), trunk=0.2 + 0.75 * seg(t, 0.8, 1.6) * (1 - seg(t, 2.6, 3.4)),
               swing=0.6, ear=0.2 * seg(t, 0.8, 1.2), blink=(0.3 < t < 0.42) or (2.0 < t < 2.12))
    elif SHOT == '03':   # side by side: mammoth (shaggy, curled tusks) vs African elephant (grey, big ears): same size
        m, e = C['m'], C['e']
        m_place(m, -1.9, 0.0, math.radians(-30)); m_place(e, 1.9, 0.0, math.radians(30))
        m_pose(m, t, head=4, turn=10 + 14 * seg(t, 1.5, 2.3), trunk=0.3 + 0.3 * math.sin(t * 2), swing=0.8, ear=0.1, blink=2.8 < t < 2.92)
        m_pose(e, t + 1.3, head=4, turn=-10 - 14 * seg(t, 1.8, 2.6), trunk=0.25 + 0.2 * math.sin(t * 2.2), swing=0.8, ear=0.25 + 0.15 * math.sin(t * 4),
               blink=3.6 < t < 3.72)
    elif SHOT == '04':   # mainland, ten thousand years ago: a snowy plain, an old tusk and skull in the snow, snow falling
        snow_at(W['snow'], t, cy=0.0)
    elif SHOT in ('05', '06'):   # the sea rises and floods the land bridge; the island is cut off
        T = t if SHOT == '05' else t + 86 / 30
        W['sea'].location.z = lerp(-1.2, 0.05, seg(T, 0.2, 4.2))
        for i, m in enumerate(C['herd']):
            x, y = m['root'].location.x, m['root'].location.y
            if i == 4:   # one walks north over the bridge just before it floods
                m_place(m, 6, lerp(14, 34, seg(T, 0.0, 3.8)), math.pi)
                m['root'].location.z = -0.55 + 0.95 * seg(T, 3.4, 3.8)
            m_pose(m, T + i, walk=1.0 if i == 4 and T < 3.8 else 0.0, speed=1.2, head=0, trunk=0.3, swing=0.8)
    elif SHOT == '07':   # Wrangel Island: wide coast, sea and ice, the herd small and far
        for i, m in enumerate(C['herd']):
            m['root'].location.y += 0
            m_pose(m, t + i * 0.7, walk=0.0, head=-14 if i % 2 else 2, trunk=0.2, swing=0.6, graze=1.0 if i % 2 else 0.0, ear=0.1)
    elif SHOT == '08':   # the tiny herd, huddled, looking around: fewer than ten
        for i, m in enumerate(C['herd']):
            m_pose(m, t + i * 0.5, head=2, turn=20 * math.sin(t * 0.8 + i), trunk=0.25, swing=0.8, ear=0.15, blink=(i * 0.37 + t) % 2.2 < 0.12)
    elif SHOT == '09':   # nobody to hunt them: a calf romps freely through the cotton grass, mum watches
        m = C['m']; ph = t * 1.6; m_place(m, lerp(-2.5, 2.2, seg(t, 0, DUR)), 0.2 + 0.4 * math.sin(ph), math.radians(70))
        m['root'].location.z = 0.18 * abs(math.sin(ph * 2))
        m_pose(m, t, walk=1.0, speed=1.6, head=10, trunk=0.8 + 0.3 * math.sin(t * 4), swing=1.5, ear=0.35)
        m_pose(C['mom'], t, head=-4, turn=-25, trunk=0.3, swing=0.6, blink=1.2 < t < 1.32)
    elif SHOT == '10':   # wide: a big herd across the tundra, grazing and walking
        for i, m in enumerate(C['herd']):
            wk = 1.0 if i % 4 == 1 else 0.0
            if wk:
                h = m['root'].rotation_euler.z; m['root'].location.x -= 0; m['root'].location.x += math.sin(-h) * 0.0
            m_pose(m, t + i * 0.9, walk=wk, speed=0.9, head=-16 if i % 2 == 0 else 0, graze=1.0 if i % 2 == 0 else 0.0, trunk=0.2, swing=0.5,
                   ear=0.1)
    elif SHOT in ('11', '12'):   # Egypt: the pyramid half built, Khufu points, two workers haul a block
        k, w1, w2 = C['khufu'], C['w1'], C['w2']
        T = t + (0 if SHOT == '11' else 103 / 30)
        put(k, hybrid.blend(P_HIPS, P_POINT, seg(T, 0.6, 1.0)), ('fist', 'fist'), expr='confident',
            mouth=talk(T, 7) if (1.0 < T < 2.4 or 5.0 < T < 6.4) else 'smirk', gaze=(0.6, 0.2) if T < 4.5 else (0.0, 0.0))
        u = T * 0.12; W['sledge'].location = (-0.4, 2.6 - u, 0.0)
        for i, w in enumerate((w1, w2)):
            w['root'].location = (-1.05 + 0.9 * i, 1.0 - 0.8 * i - u, 0); Pw = walk(w, T + i * 0.4, speed=1.6, amp=18); Pw.update(P_PULL)
            put(w, Pw, ('fist', 'fist'), expr='confused', mouth='grit', gaze=(0.0, -0.3))
        puff_at(W['dust'], (-0.4, 1.9 - u, 0.05), T, (int(T / 0.7)) * 0.7, rate=0.05, life=0.6, spread=0.3)
    elif SHOT == '13':   # meanwhile up north: a mammoth grazing, trunk pulls grass, chewing, happy blink
        m = C['m']; m_place(m, 0, 0.3, math.radians(-35))
        pull = math.sin(t * 2.2)
        m_pose(m, t, head=-18 + 14 * max(0, pull), trunk=0.15 + 0.7 * max(0, pull), swing=0.3, graze=1.0, ear=0.15, blink=(1.5 < t < 1.62) or (3.0 < t < 3.12))
    elif SHOT == '14':   # 4,000 years ago: the island empty; only a tusk in the snow, snow falling
        snow_at(W['snow'], t)
    elif SHOT in ('15', '16', '18'):   # the scientist at an old skull: thinks (15), surprised by the DNA result (16), shrugs (18)
        s = C['sci']
        if SHOT == '15':
            put(s, P_LOOK, ('fist', 'fist'), expr='confused', mouth=talk(t, 7) if t < 1.6 else 'wavy', gaze=(-0.3, -0.6), blink=2.1 < t < 2.2)
        elif SHOT == '16':
            if t < 1.6: put(s, P_LOOK, ('fist', 'fist'), expr='neutral', mouth=talk(t, 7), gaze=(-0.2, -0.7))
            else:
                P = hybrid.blend(P_LOOK, dict(P_HOLD, **{'neck': (6, 0, 0), 'spine': (4, 0, 0)}), seg(t, 1.6, 1.9))
                put(s, P, ('fist', 'fist'), expr='surprised', mouth='O' if t < 3.4 else 'smile', gaze=(0.0, 0.0), brow=0.12)
        else:
            C['tab'].scale = (0.001,) * 3; C['tab'].hide_render = True
            put(s, hybrid.blend(P_IDLE, P_SHRUG, seg(t, 0.1, 0.5)), ('open', 'open'), expr='confused', mouth=talk(t, 7) if t < 1.2 else 'wavy', gaze=(0.0, 0.0))
        snow_at(W['snow'], t, wind=0.15)
    elif SHOT == '17':   # something sudden: snow storm, the mammoth turns and walks off into the white, fading away
        m = C['m']; u = seg(t, 0.6, DUR)
        m_place(m, 0.4 * u, lerp(0.0, 9.0, u), math.radians(180 - 150 * (1 - seg(t, 0.2, 1.0))))
        m_pose(m, t, walk=seg(t, 0.4, 1.0), speed=0.8, head=-6, trunk=0.15, swing=0.4, ear=0.05, blink=0.1 < t < 0.24)
        snow_at(W['snow'], t * 1.8, wind=1.2)
        for P in W['snow']: P[0].scale = (2.0,) * 3
    elif SHOT == '19':   # a hunter's skin boat on the shore: he looks around, finds only an old tusk, scratches his head
        h = C['hun']; u = seg(t, 0.0, 1.4); h['root'].location = (lerp(-1.6, 0.0, u), lerp(1.8, 0.0, u), 0)
        h['root'].rotation_euler.z = math.radians(lerp(-120, -15, u) if t < 1.4 else -15 + 40 * seg(t, 1.6, 2.0))
        if t < 1.4:
            Pw = walk(h, t, speed=2.0); Pw.update(P_IDLE); put(h, Pw, ('fist', 'fist'), expr='happy', gaze=(0.3, 0.0))
        elif t < 2.6:
            h['J']['hips'].location.z = 0.6
            put(h, hybrid.blend(P_IDLE, P_POINT, seg(t, 1.6, 1.9)), ('fist', 'fist'), expr='surprised', mouth='O', gaze=(0.6, -0.5))
        else:
            h['J']['hips'].location.z = 0.6; h['root'].rotation_euler.z = math.radians(-10)
            put(h, hybrid.blend(P_POINT, P_SCRATCH, seg(t, 2.6, 2.9)), ('fist', 'open'), expr='confused', mouth='wavy', gaze=(0.0, 0.0))
        snow_at(W['snow'], t, wind=0.2)
    elif SHOT in ('20', '21', '22'):   # payoff: Khufu at his pyramid turns, sees the mammoth; they share the moment, then wave
        k, m = C['khufu'], C['m']
        if SHOT == '20':
            m_place(m, lerp(4.8, 1.7, seg(t, 0.0, 1.8)), 1.6, math.radians(-80))
            m_pose(m, t, walk=1.0 - seg(t, 1.6, 2.0), speed=0.9, head=4, trunk=0.3, swing=0.8, ear=0.1)
            k['root'].rotation_euler.z = math.radians(-20 - 60 * seg(t, 1.6, 2.1))
            if t < 1.6: put(k, P_HIPS, ('fist', 'fist'), expr='confident', gaze=(-0.4, 0.2))
            else: put(k, hybrid.blend(P_HIPS, P_SHRUG, seg(t, 1.8, 2.1)), ('open', 'open'), expr='surprised', mouth='O', gaze=(0.6, 0.3), brow=0.15)
        elif SHOT == '21':
            m_place(m, 1.7, 1.6, math.radians(-80))
            m_pose(m, t, head=6, turn=-10, trunk=0.6 + 0.3 * seg(t, 0.3, 1.0), swing=0.4, ear=0.2, blink=1.8 < t < 1.92)
            k['root'].rotation_euler.z = math.radians(-80 + 55 * seg(t, 0.8, 1.4))
            put(k, hybrid.blend(P_IDLE, P_POINT_UP, seg(t, 0.5, 0.9) * (1 - seg(t, 1.6, 2.0))), ('fist', 'open'), expr='happy', mouth='grin',
                gaze=(0.6, 0.4) if t < 1.2 else (0.0, 0.0))
        else:
            m_place(m, 1.7, 1.6, math.radians(-40))
            m_pose(m, t, head=8, turn=-12, trunk=0.9 + 0.25 * math.sin(t * 6), swing=1.4, ear=0.3, blink=1.4 < t < 1.52)
            k['root'].rotation_euler.z = math.radians(-25)
            put(k, hybrid.blend(P_IDLE, P_WAVE, seg(t, 0.1, 0.35)) | {'elbow.R': (-25 + 25 * math.sin(t * 9), 0, 0)}, ('fist', 'open'), expr='happy',
                gaze=(0.0, 0.0), wink='L' if 1.8 < t < 2.2 else None)

# ===================================================================== CAMERAS (eye-level 3/4, always moving)
CAM = None
def camera(t):
    global CAM
    def put_cam(p, lk, lens, fstop=None, focus=None, ink=1.0):
        global CAM
        if CAM is None: CAM = look.camera(p, lk, lens=lens, fstop=fstop, focus=focus)
        look.aim(CAM, p, lk); CAM.data.lens = lens; CAM.data.clip_end = 1000
        if fstop: CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = fstop; CAM.data.dof.focus_distance = focus
        else: CAM.data.dof.use_dof = False
        hybrid.set_ink_scale(ink)
    V = Vector; u = seg(t, 0, DUR)
    if SHOT == '01':   put_cam(V((1.6, -7.6, 1.1)).lerp(V((1.1, -6.6, 1.2)), u), (-0.9, 6.0, 4.0), 24, ink=1.25)
    elif SHOT == '02': put_cam(V((0.9, -5.4, 2.4)).lerp(V((0.6, -4.7, 2.35)), u), (0.0, -1.0, 2.4), 32, 4.0, 4.4, ink=1.0)
    elif SHOT == '03': put_cam(V((0.0, -10.5, 1.9)).lerp(V((0.0, -9.6, 1.95)), u), (0.0, 0.0, 1.9), 26, ink=1.3)
    elif SHOT == '04': put_cam(V((1.6, -4.2, 1.3)).lerp(V((1.1, -3.5, 1.25)), u), (0.2, 1.2, 0.4), 28, 4.0, 4.0, ink=1.0)
    elif SHOT in ('05', '06'):
        T = t if SHOT == '05' else t + 86 / 30; w = seg(T, 0.0, 6.2)
        put_cam(V((-6.0, -46.0, 30.0)).lerp(V((2.0, 8.0, 18.0)), w), V((4.0, 14.0, 0.0)).lerp(V((6.0, 42.0, 0.0)), w), 30, ink=2.2)
    elif SHOT == '07': put_cam(V((-3.0, -12.0, 2.4)).lerp(V((-2.2, -11.0, 2.2)), u), (0.6, 14.0, 1.0), 26, ink=1.5)
    elif SHOT == '08': put_cam(V((1.6, -9.0, 2.6)).lerp(V((1.0, -7.8, 2.5)), u), (-0.4, 2.4, 1.3), 28, ink=1.3)
    elif SHOT == '09': put_cam(V((1.0, -6.6, 1.2)).lerp(V((1.6, -6.2, 1.2)), u), (0.0, 0.8, 1.0), 28, 5.0, 6.5, ink=1.1)
    elif SHOT == '10': put_cam(V((-6.0, -14.0, 6.5)).lerp(V((-4.0, -13.0, 6.0)), u), (0.0, 10.0, 0.5), 26, ink=1.8)
    elif SHOT == '11': put_cam(V((6.5, -9.5, 2.4)).lerp(V((5.0, -8.4, 2.2)), u), (0.0, 14.0, 6.0), 24, ink=1.4)
    elif SHOT == '12': put_cam(V((2.7, -4.0, 1.15)).lerp(V((2.4, -3.6, 1.2)), u), (-0.3, 2.0, 1.9), 26, ink=1.1)
    elif SHOT == '13': put_cam(V((1.8, -6.2, 1.5)).lerp(V((1.4, -5.5, 1.45)), u), (-0.7, -0.6, 1.3), 30, 4.0, 5.6, ink=1.0)
    elif SHOT == '14': put_cam(V((0.6, -4.5, 1.6)).lerp(V((0.4, -3.6, 1.4)), u), (0.0, 2.0, 0.6), 26, ink=1.0)
    elif SHOT == '15': put_cam(V((0.3, -3.6, 1.3)).lerp(V((0.2, -3.2, 1.3)), u), (0.1, 0.0, 0.95), 28, 4.0, 3.3, ink=0.95)
    elif SHOT == '16': put_cam(V((1.6, -2.6, 1.35)).lerp(V((1.3, -2.2, 1.35)), u), (0.7, -0.3, 1.15), 30, 4.0, 2.2, ink=0.85)
    elif SHOT == '17': put_cam(V((2.2, -8.0, 1.8)).lerp(V((1.4, -6.6, 1.8)), u), (0.5, 3.0, 1.7), 28, ink=1.3)
    elif SHOT == '18': put_cam(V((0.9, -2.4, 1.3)).lerp(V((0.85, -2.1, 1.3)), u), (0.9, -0.4, 1.15), 30, 4.0, 1.8, ink=0.85)
    elif SHOT == '19': put_cam(V((1.5, -3.8, 1.25)).lerp(V((1.2, -3.3, 1.25)), u), (-0.6, 1.0, 0.95), 28, ink=1.0)
    elif SHOT == '20': put_cam(V((-0.6, -7.6, 1.4)).lerp(V((-0.3, -7.0, 1.4)), u), (0.1, 2.0, 2.1), 26, ink=1.2)
    elif SHOT == '21': put_cam(V((-0.3, -6.6, 1.35)).lerp(V((-0.1, -6.1, 1.35)), u), (0.0, 1.0, 1.8), 28, ink=1.15)
    elif SHOT == '22': put_cam(V((0.0, -6.9, 1.4)).lerp(V((0.0, -6.5, 1.4)), u), (0.0, 1.0, 1.85), 28, ink=1.15)

# ===================================================================== BUILD + RENDER
W = {'giza': build_giza, 'build': build_build, 'tundra': build_tundra, 'winter': build_winter, 'map': build_map}[SET]()
if SET == 'winter' and SHOT not in ('04', '14', '15', '16', '17', '18', '19'): pass
C = build_cast(W); hybrid.set_emit(1.0)
for M in MAMMOTHS:     # register mammoth hulls so ink scale applies
    pass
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
