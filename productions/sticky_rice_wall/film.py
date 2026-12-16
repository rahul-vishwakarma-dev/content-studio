# Big Head Tales: "Parts of the Great Wall Are Held Together With Rice" (~32 s toon3d Short). One file: sets, cast, acting, cameras.
#   python productions/sticky_rice_wall/film.py still <shot> [t]     one frame (fast check: SPP=8 PCT=25)
#   python productions/sticky_rice_wall/film.py shot <shot> [f0 f1]  render a shot -> out/toon3d/sticky_rice_wall/frames/<shot>/
#   python productions/sticky_rice_wall/film.py list                 edit list
# One build holds both places: the Ming wall work site (origin; wall + watchtower climbing a green ridge, rice pot on a fire,
# lime trough, brick stack) and a generic brick tomb (x = 30) for the bulldozer gag. Cast: builders Bao (straw hat) and Wu,
# and a present-day restorer (Mangalyaan's 'dev' look): our own generic characters, no real people.
# Shot lengths = voice cut points (voice at 1.1x) + ~0.3 s handle; assemble.py trims to the word timings.
import os, sys, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
FILM = 'sticky_rice_wall'

EDL = [('01', 'wall', 4.97, 'Parts of the Great Wall of China are held together... with rice.'),
       ('02', 'wall', 3.34, 'Ming dynasty builders cooked sticky rice into a soup,'),
       ('03', 'wall', 3.27, 'and mixed it with slaked lime to make mortar.'),
       ('04', 'wall', 2.27, 'Sounds silly? It worked.'),
       ('05', 'wall', 5.5, 'A starch in the rice, amylopectin, made it stronger and more water-resistant.'),
       ('06', 'wall', 2.77, 'These walls have survived major earthquakes.'),
       ('07', 'tomb', 4.37, 'One Ming tomb was so solid, a bulldozer could do nothing about it.'),
       ('08', 'wall', 3.7, 'Today, sticky rice is even used to repair old buildings.'),
       ('09', 'wall', 2.97, 'Follow for more stories like this.')]
SHOTS = {s: dict(set=st, dur=d, line=l) for s, st, d, l in EDL}
FPS = 30
MODE = sys.argv[1] if len(sys.argv) > 1 else 'list'
if MODE == 'list':
    tot = 0
    for s, st, d, l in EDL: print(f'{s:4s} {st:6s} {d:4.2f}s {round(d * FPS):4d}f  {l}'); tot += d
    print(f'total {tot:.1f}s {round(tot * FPS)} frames'); sys.exit(0)
SHOT = sys.argv[2]; SET = SHOTS[SHOT]['set']; DUR = SHOTS[SHOT]['dur']; NF = round(DUR * FPS)

import bpy
from mathutils import Vector
from core import *; import look, hybrid
from toon import lathe, ball, tube
from paths import out_dir

def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def seg(t, a, b): return ease((t - a) / (b - a))
def wobble(t, f, a): return a * math.sin(t * f) + 0.5 * a * math.sin(t * f * 2.3 + 1.0)
def back(u):   # ease with overshoot (pop)
    u = min(max(u, 0.0), 1.0); s = 1.9; u -= 1; return u * u * ((s + 1) * u + s) + 1

reset()
sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=38, sun_azim=-40, strength=5.0, exposure=0.5)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = FPS
if os.environ.get('LITE', '1') == '1':      # same speed-ups as terracotta_army (cel look is mostly self-lit)
    sc.cycles.diffuse_bounces = int(os.environ.get('DIFB', 1)); sc.cycles.glossy_bounces = 0; sc.cycles.max_bounces = 3
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.cycles.denoising_quality = 'BALANCED'; sc.cycles.use_light_tree = False
if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
hybrid.set_sun(sun)
cel = hybrid.cel; hull = hybrid.hull

# ===================================================================== CAST SPECS (our own characters)
P = hybrid.PETYA
BAO = dict(P, id='bao', mat_suffix='_bao', jacket='#7b8a6a', jacket_d='#5f6d50', scarf='#f2efe4', belt='#5a4030', brass='#2a2a30',
           trouser='#45413a', boot='#3a2c22', glove='#cf9c76', skin='#d4a57c', hat='straw', hat_main='#e3c47c', hat_band='#a0412f',
           hat_star=None, badge=None,
           face=dict(moustache='thin', brow_col=(30, 22, 18, 255), skin=(212, 165, 124), nose_col=(176, 118, 84, 255),
                     nose_hi=(232, 190, 150, 255), blush_col=(214, 110, 90)))
WU = dict(P, id='wu', mat_suffix='_wu', jacket='#3d6ea5', jacket_d='#2e5684', scarf=None, belt='#a0412f', brass='#2a2a30',
          trouser='#3b3f4a', boot='#3a2c22', glove='#d9a882', skin='#e2b48c', hat='topknot', hat_main='#1b1513', hat_band='#a0412f',
          hat_star=None, badge=None,
          face=dict(moustache='none', brow_col=(30, 22, 18, 255), skin=(226, 180, 140), nose_col=(190, 130, 95, 255),
                    nose_hi=(240, 200, 165, 255), blush_col=(222, 116, 96)))
DEV = hybrid.CHARACTERS['dev']

# ===================================================================== MATERIALS + PROPS (our own designs)
GRASS = cel('grass', '#86b04c', shade=0.76, k=0.25); DIRT = cel('dirt', '#b99266', shade=0.78)
BRICK = [cel(f'brick{i}', c, shade=0.74) for i, c in enumerate(('#8f8a82', '#9c968c', '#85807a', '#a39d92'))]   # Ming grey bricks
MORTAR = cel('mortar', '#ece6d6', shade=0.82); WET = cel('wet_mortar', '#f4efe2', shade=0.86, k=0.2)
STONE = [cel(f'stone{i}', c, shade=0.74) for i, c in enumerate(('#b7ab95', '#a69a84', '#c3b8a2'))]
WOOD = cel('wood', '#8a6440', shade=0.72); IRON = cel('iron', '#3b3836', shade=0.7); RICE = cel('rice', '#fbf8ee', shade=0.88, k=0.2)
SOUP = cel('soup', '#efe8d4', shade=0.85, k=0.2); LIME = cel('lime', '#f7f5ef', shade=0.86, k=0.2)
FIRE = cel('fire', '#ff9a2e', shade=0.95, k=0.1); FIRE2 = cel('fire2', '#ffd44a', shade=0.95, k=0.1)
WATER = cel('water', '#7cc4ea', shade=0.85, k=0.2); BOWL = cel('bowl', '#e9e4da', shade=0.82); BOWLB = cel('bowl_band', '#2f63a8', shade=0.8)
YEL = cel('dozer', '#f2b62a', shade=0.74); DARKM = cel('dozer_dark', '#2c2a2e', shade=0.8); GLASS = cel('cab_glass', '#5d7f96', shade=0.85)
LEAF = cel('leaf', '#6f9e48', shade=0.7); LEAF2 = cel('leaf2', '#87b257', shade=0.72); TRUNK = cel('trunk', '#6b4a32', shade=0.72)
STEAM = cel('steam', '#ffffff', shade=0.9, k=0.2); DUSTM = cel('dust', '#e8dcc4', shade=0.84, k=0.25)

def bricks(name, x0, x1, z0, z1, y, depth=0.45, bw=0.42, bh=0.2, gap=0.035, seed=1, skip=None, front=-1):
    """Front face of real bricks (running bond) on a mortar backing: one joined mesh per colour + one mortar slab."""
    rnd = random.Random(seed); groups = {i: [] for i in range(4)}; row = 0; z = z0
    box(name + '_mortar', (x1 - x0, depth, z1 - z0), ((x0 + x1) / 2, y + depth / 2 - 0.02 * front, (z0 + z1) / 2), MORTAR, bev=0)
    while z + bh <= z1 + 1e-6:
        x = x0 - (bw / 2 if row % 2 else 0)
        while x < x1 - 0.05:
            a, b = max(x, x0), min(x + bw, x1)
            if b - a > 0.08 and not (skip and skip(a, b, z)):
                o = box(f'{name}_{row}_{len(groups[0]) + len(groups[1]) + len(groups[2]) + len(groups[3])}', (b - a - gap, depth, bh - gap),
                        ((a + b) / 2, y + depth / 2 - 0.01 * rnd.random(), z + bh / 2), None, bev=0.012, seg=1)
                groups[rnd.randrange(4)].append(o)
            x += bw
        z += bh; row += 1
    out = []
    for i, objs in groups.items():
        if not objs: continue
        for o in objs: apply_mods(o)
        j = join(objs, f'{name}_c{i}'); j.data.materials.clear(); j.data.materials.append(BRICK[i]); hull(j, 0.006); out.append(j)
    return out

def wall_segment(name, x0, x1, base_z, y, h=3.2, thick=1.6, mat=None, crenel=True):
    """Distant wall: plain body + parapet merlons (cheap)."""
    L = x1 - x0; m = mat or BRICK[0]
    b = box(name, (L, thick, h), ((x0 + x1) / 2, y + thick / 2, base_z + h / 2), m, bev=0.03); hull(b, 0.02)
    if crenel:
        n = max(1, int(L / 0.9))
        for k in range(n):
            if k % 2 == 0: c = box(f'{name}_m{k}', (0.55, 0.35, 0.5), (x0 + 0.45 + k * 0.9 * L / (n * 0.9), y + 0.18, base_z + h + 0.25), m, bev=0.02); hull(c, 0.01)
    return b

def tower(name, x, y, z0=0.0, s=1.0):
    root = empty(name, (x, y, z0)); root.scale = (s, s, s)
    b = box(name + '_body', (4.2, 4.2, 6.2), (0, 2.1, 3.1), BRICK[1], root, bev=0.05); hull(b, 0.02)
    base = box(name + '_base', (4.5, 4.5, 1.2), (0, 2.1, 0.6), STONE[1], root, bev=0.05); hull(base, 0.02)
    for k in range(5):
        c = box(f'{name}_m{k}', (0.6, 0.4, 0.6), (-1.8 + k * 0.9, -0.05, 6.5), BRICK[1], root, bev=0.02); hull(c, 0.01)
    for k, x_ in enumerate((-1.1, 0.0, 1.1)):     # three arched windows
        w = box(f'{name}_w{k}', (0.55, 0.12, 0.9), (x_, -0.02, 4.4), DARKM, root, bev=0.02)
        a = cyl(f'{name}_wa{k}', 0.275, 0.12, (x_, -0.02, 4.85), DARKM, root, rot=(math.radians(90), 0, 0), n=16, bev=0)
    d = box(name + '_door', (1.0, 0.12, 1.6), (0, -0.02, 2.0), DARKM, root, bev=0.02)
    da = cyl(name + '_da', 0.5, 0.12, (0, -0.02, 2.8), DARKM, root, rot=(math.radians(90), 0, 0), n=16, bev=0)
    return root

def tree(name, loc, s=1.0, seed=0):
    rnd = random.Random(seed); r = empty(name, loc); r.scale = (s, s, s)
    t = cyl(name + '_t', 0.16, 2.4, (0, 0, 1.2), TRUNK, r, n=12, r2=0.1); hull(t, 0.02)
    for k in range(3):
        b = ball(f'{name}_c{k}', rnd.uniform(0.9, 1.3), (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.4, 0.4), 2.6 + k * 0.55), LEAF if k % 2 else LEAF2, r,
                 scale=(1.1, 1.0, 0.85), seg=20); hull(b, 0.03)
    return r

def bowl(name, loc, parent=None, s=1.0):
    b = lathe(name, [(0.0, 0.0), (0.05 * s, 0.0), (0.06 * s, 0.01 * s), (0.11 * s, 0.07 * s), (0.12 * s, 0.075 * s), (0.0, 0.03 * s)], BOWL, parent, loc=loc, n=28)
    hull(b, 0.005); band = lathe(name + '_band', [(0.112 * s, 0.06 * s), (0.122 * s, 0.07 * s), (0.118 * s, 0.075 * s)], BOWLB, b, n=28)
    heap = ball(name + '_rice', 0.105 * s, (0, 0, 0.07 * s), RICE, b, scale=(1, 1, 0.55), seg=20); hull(heap, 0.005)
    for k in range(10):   # grains
        a = k * 2.4; r_ = 0.06 * s * math.sqrt((k + 1) / 10)
        g = ball(f'{name}_g{k}', 0.014 * s, (math.cos(a) * r_, math.sin(a) * r_, 0.12 * s - r_ * 0.4), RICE, b, scale=(1.6, 1, 1), seg=8)
        g.rotation_euler = (0, 0, a); hull(g, 0.002)
    return b

def bucket(name, loc, parent=None, fill=None):
    b = lathe(name, [(0.0, 0.0), (0.13, 0.0), (0.16, 0.28), (0.15, 0.29), (0.12, 0.02), (0.0, 0.02)], WOOD, parent, loc=loc, n=24); hull(b, 0.006)
    for z in (0.06, 0.22): lathe(f'{name}_hoop{z}', [(0.135 + z * 0.1, z), (0.15 + z * 0.1, z + 0.01), (0.135 + z * 0.1, z + 0.03)], IRON, b, n=24)
    if fill: cyl(name + '_fill', 0.145, 0.01, (0, 0, 0.25), fill, b, n=24, bev=0)
    return b

def puffs(name, mat, n=10, r=0.09):
    out = []
    for i in range(n):
        p = ball(f'{name}{i}', r, (0, 0, -50), mat, None, seg=14); hull(p, 0.008); out.append(p)
    return out

def puff_at(Pp, base, t, t0, rate=0.05, life=0.8, spread=0.35, rise=0.3, grow=1.2):
    for i, p in enumerate(Pp):
        born = t0 + i * rate; u = (t - born) / life
        if u < 0 or u > 1: p.location = (0, 0, -50); continue
        a = i * 2.39996; r = spread * ease(u)
        p.location = (base[0] + math.cos(a) * r, base[1] + math.sin(a) * r * 0.5, base[2] + rise * u)
        s = (0.5 + grow * ease(u)) * (1 - max(0, u - 0.6) / 0.4); p.scale = (max(s, 0.01),) * 3

def steam(Pp, base, t, period=1.6):
    """Looping steam puffs rising from the pot."""
    n = len(Pp)
    for i, p in enumerate(Pp):
        u = ((t / period) + i / n) % 1.0
        p.location = (base[0] + 0.12 * math.sin(i * 1.7 + u * 3), base[1] + 0.06 * math.cos(i), base[2] + 0.9 * u)
        s = (0.6 + 1.3 * u) * (1 - max(0, u - 0.7) / 0.3); p.scale = (max(s, 0.01),) * 3

def dozer(name):
    """Our own cartoon bulldozer: yellow body, cab with dark glass (no driver shown), two tracks, push blade, exhaust stack."""
    root = empty(name); H = {'root': root}
    body = box(name + '_body', (1.6, 2.2, 1.0), (0, 0, 1.0), YEL, root, bev=0.12, seg=3); hull(body, 0.02)
    cab = box(name + '_cab', (1.3, 1.1, 1.1), (0, 0.55, 2.0), YEL, root, bev=0.08, seg=2); hull(cab, 0.02)
    for sx in (1, -1): box(f'{name}_win{sx}', (0.04, 0.8, 0.7), (sx * 0.66, 0.55, 2.1), GLASS, root, bev=0.01)
    box(name + '_winf', (1.0, 0.04, 0.65), (0, -0.01, 2.12), GLASS, root, bev=0.01)
    for sx in (1, -1):
        tr = box(f'{name}_track{sx}', (0.5, 2.6, 0.62), (sx * 0.95, 0.0, 0.33), DARKM, root, bev=0.25, seg=4); hull(tr, 0.015)
        for k in range(4):
            w = cyl(f'{name}_wh{sx}{k}', 0.2, 0.06, (sx * 1.21, -0.9 + k * 0.6, 0.33), YEL, root, rot=(0, math.radians(90), 0), n=16)
            H[f'wh{sx}{k}'] = w
    for sx in (1, -1):
        arm = box(f'{name}_arm{sx}', (0.14, 1.2, 0.18), (sx * 0.72, -1.45, 0.6), YEL, root, rot=(math.radians(-15), 0, 0), bev=0.03); hull(arm, 0.01)
    bl = box(name + '_blade', (2.5, 0.25, 0.95), (0, -2.05, 0.55), YEL, root, rot=(math.radians(8), 0, 0), bev=0.06); hull(bl, 0.02)
    ed = box(name + '_edge', (2.5, 0.12, 0.12), (0, -2.12, 0.08), DARKM, root, bev=0.02)
    ex = cyl(name + '_exh', 0.07, 0.8, (0.5, -0.5, 1.8), DARKM, root, n=12); hull(ex, 0.01)
    H['exh_top'] = Vector((0.5, -0.5, 2.25)); return H

# ===================================================================== SETS
def build():
    W = {}; rnd = random.Random(7)
    box('ground', (400, 400, 1.0), (0, 0, -0.5), GRASS, bev=0)
    box('work_dirt', (14, 6, 0.04), (0, 0.4, 0.0), DIRT, bev=0)
    # --- the Ming wall: real bricks near the work site, plain segments further off, climbing the ridge to the right
    WY = 2.2
    W['wall'] = bricks('wallface', -4.0, 4.0, 0.0, 3.0, WY, seed=3,
                       skip=lambda a, b, z: (-0.3 < (a + b) / 2 < 0.75 and z >= 1.15 and z < 1.35))   # the gap Bao fills (shot 01/04)
    body = box('wall_body', (8.0, 1.2, 3.0), (0.0, WY + 1.05, 1.5), BRICK[2], bev=0.02)
    for k in range(9):    # parapet merlons on the brick face section
        if k % 2 == 0: m = box(f'merlon{k}', (0.7, 0.4, 0.55), (-3.6 + k * 0.9, WY + 0.22, 3.27), BRICK[k % 4], bev=0.02); hull(m, 0.01)
    box('walkway_top', (8.0, 1.6, 0.1), (0.0, WY + 0.8, 3.02), STONE[2], bev=0.01)
    base = box('wall_footing', (8.2, 0.3, 0.35), (0.0, WY - 0.05, 0.17), STONE[0], bev=0.03); hull(base, 0.01)
    tower('tower', -6.2, WY - 0.6, 0.0)
    x, z = 4.0, 0.0
    for i in range(9):    # wall climbs the ridge, zig-zagging back
        x1 = x + 5.0; z1 = z + 0.9 + 0.25 * i; ang = 0.0
        s_ = wall_segment(f'seg{i}', x, x1, z, WY + i * 1.6, 3.0, mat=BRICK[i % 4]); s_.rotation_euler = (0, -math.atan2(z1 - z, 5.0), 0)
        ball(f'ridge{i}', 4.2, ((x + x1) / 2, WY + i * 1.6 + 1.0, z - 3.6), GRASS, None, scale=(1.0, 1.5, 1.0), seg=24)
        x, z = x1, z1
        if i in (2, 6): tower(f'tower{i}', x + 0.5, WY + i * 1.6 - 0.8, z - 0.4, 0.9)
    for i in range(8):    # wall going left beyond the tower, down into the valley and over the next hill
        wall_segment(f'segL{i}', -8.3 - (i + 1) * 5.0, -8.3 - i * 5.0, 0.4 * math.sin(i * 0.8), WY + i * 1.2, 3.0, mat=BRICK[(i + 1) % 4])
    hm = cel('hill', '#7fa070', shade=0.8, k=0.15); hm2 = cel('hill2', '#9bb98a', shade=0.84, k=0.15); hm3 = cel('hill3', '#b5c9b0', shade=0.86, k=0.12)
    for i in range(12):   # rolling ridges behind
        ball(f'hillA{i}', rnd.uniform(12, 18), (-90 + i * 16 + rnd.uniform(-4, 4), 40 + rnd.uniform(-4, 6), -6), hm if i % 2 else hm2, None,
             scale=(1.5, 0.9, 0.75), seg=24)
    for i in range(9):
        ball(f'hillB{i}', rnd.uniform(30, 44), (-150 + i * 38, 140 + rnd.uniform(-15, 15), -14), hm3, None, scale=(1.6, 0.6, 0.6), seg=24)
    cloud = cel('cloud', '#ffffff', shade=0.86, k=0.2)
    for i in range(7):
        cx, cy, cz = rnd.uniform(-45, 45), rnd.uniform(70, 110), rnd.uniform(18, 34)
        for k in range(4):
            ball(f'cloud{i}_{k}', rnd.uniform(2.5, 4.5), (cx + k * 3.2 - 5, cy, cz + rnd.uniform(-0.8, 0.8)), cloud, None, scale=(1.4, 1, 0.75), seg=20)
    for i, (x_, y_, s_) in enumerate(((-13.0, 4.0, 1.1), (7.5, -2.5, 1.0), (-12, 6, 1.3), (10.5, -6, 1.2), (-6, -7, 1.1), (5, 12, 1.2))):
        tree(f'tree{i}', (x_, y_, 0), s_, seed=i)
    for i in range(14):   # foreground rocks + grass tufts for depth
        a = rnd.uniform(-7, 7); b = rnd.uniform(-5.5, -2.0)
        if abs(a) < 2.5 and b > -3.5: continue
        o = ball(f'rk{i}', rnd.uniform(0.12, 0.35), (a, b, 0.0), STONE[i % 3], None, scale=(1.3, 1.0, 0.6), seg=16); hull(o, 0.01)
    # --- work site props: rice pot on a fire (left), lime trough + lime heap (right), brick stack, tools
    W['pot_at'] = Vector((-2.3, -0.2, 0.0))
    px, py, _ = W['pot_at']
    for k in range(8):    # fire ring stones
        a = k * math.tau / 8; o = ball(f'ring{k}', 0.16, (px + math.cos(a) * 0.62, py + math.sin(a) * 0.62, 0.08), STONE[k % 3], None, scale=(1.2, 1, 0.8), seg=14); hull(o, 0.008)
    for k in range(4): tube(f'log{k}', (px + 0.5 * math.cos(k * 1.6), py + 0.5 * math.sin(k * 1.6), 0.08), (px - 0.1 * math.cos(k * 1.6), py - 0.1 * math.sin(k * 1.6), 0.18), 0.06, 0.05, WOOD, None, n=10)
    W['flames'] = []
    for k in range(6):
        f = ball(f'flame{k}', 0.13, (px + 0.28 * math.cos(k * 1.05), py + 0.28 * math.sin(k * 1.05), 0.2), FIRE if k % 2 else FIRE2, None, scale=(0.8, 0.8, 1.6), seg=12)
        W['flames'].append(f)
    pot = lathe('pot', [(0.0, 0.3), (0.35, 0.32), (0.56, 0.5), (0.62, 0.72), (0.6, 0.92), (0.64, 0.95), (0.6, 0.97), (0.56, 0.9), (0.0, 0.88)], IRON, None, loc=(px, py, 0), n=40)
    hull(pot, 0.012)
    cyl('soup_top', 0.57, 0.01, (px, py, 0.9), SOUP, n=36, bev=0)
    W['grains'] = []
    for k in range(14):
        a = k * 2.4; r_ = 0.45 * math.sqrt((k + 1) / 14)
        g = ball(f'pg{k}', 0.035, (px + math.cos(a) * r_, py + math.sin(a) * r_, 0.91), RICE, None, scale=(1.7, 1, 0.8), seg=8); g.rotation_euler = (0, 0, a)
        W['grains'].append((g, a, r_))
    W['steam'] = puffs('steam', STEAM, 8, 0.07)
    tx, ty = 1.9, -0.4
    tr = box('trough', (1.8, 0.8, 0.4), (tx, ty, 0.2), WOOD, bev=0.04); hull(tr, 0.012)
    W['trough_fill'] = box('trough_fill', (1.6, 0.6, 0.05), (tx, ty, 0.37), LIME, bev=0.0)
    for k in range(3): ball(f'limebump{k}', 0.2, (tx - 0.5 + k * 0.5, ty, 0.38), LIME, None, scale=(1.3, 1.0, 0.35), seg=14)
    heap = cyl('lime_heap', 0.65, 0.6, (3.4, 0.6, 0.3), LIME, n=24, r2=0.12, bev=0.1); hull(heap, 0.012)
    for k in range(3):
        bg = box(f'limebag{k}', (0.45, 0.32, 0.22), (3.9 + 0.1 * k, -0.3 + 0.36 * k, 0.11 + 0.0), cel('sack', '#d8c39a', shade=0.78), bev=0.08); hull(bg, 0.008)
    for r_ in range(4):   # brick stack
        for c in range(3):
            o = box(f'stack{r_}{c}', (0.4, 0.2, 0.17), (-3.9 + c * 0.42, 1.0 + (0.2 if r_ % 2 else 0), 0.09 + r_ * 0.18), BRICK[(r_ + c) % 4], bev=0.012); hull(o, 0.005)
    W['bucket'] = bucket('pail', (0.0, 0.0, -50), fill=SOUP)
    W['wpail'] = bucket('wpail', (0.0, 0.0, -50), fill=WATER)
    W['water'] = puffs('water', WATER, 14, 0.07)
    W['dust'] = puffs('dust', DUSTM, 12, 0.11)
    W['pebbles'] = [ball(f'peb{k}', 0.05, (0, 0, -50), STONE[k % 3], None, seg=10) for k in range(6)]
    # the brick Bao lays + the mortar blob in the gap
    W['brick'] = box('lay_brick', (0.4, 0.42, 0.17), (0, 0, -50), BRICK[3], bev=0.012); hull(W['brick'], 0.006)
    W['blob'] = ball('blob', 0.12, (0.22, WY - 0.02, 1.2), WET, None, scale=(1.6, 0.6, 0.5), seg=16); hull(W['blob'], 0.006)
    W['patch'] = []
    for k in range(6):
        o = ball(f'dab{k}', 0.09, (-2.1 + k * 0.21, WY - 0.01, 1.42 + 0.2 * (k % 2)), WET, None, scale=(1.4, 0.4, 0.35), seg=12); hull(o, 0.004)
        o.hide_render = True; W['patch'].append(o)
    W['bowl'] = bowl('ricebowl', (0, 0, -50), s=1.4)
    W['paddle'] = None
    # --- the tomb (x = 30): an arched brick front set into an earth mound; the bulldozer pushes it and gets nowhere
    TX, TY = 30.0, -20.0     # tomb front faces +y; the bulldozer comes from the north, the camera looks south
    bricks('tombface', TX - 3.2, TX + 3.2, 0.0, 2.8, TY - 0.45, front=1, seed=9, skip=lambda a, b, z: abs((a + b) / 2 - TX) < 0.7 and z < 1.6)
    box('tomb_door', (1.3, 0.1, 1.6), (TX, TY - 0.02, 0.8), DARKM, bev=0)
    cyl('tomb_arch', 0.65, 0.1, (TX, TY - 0.02, 1.6), DARKM, rot=(math.radians(90), 0, 0), n=20, bev=0)
    mound = ball('tomb_mound', 5.5, (TX, TY - 5.0, -2.2), cel('mound', '#7d9c58', shade=0.76), None, scale=(1.2, 1.0, 0.85), seg=32); hull(mound, 0.03)
    cap = box('tomb_cap', (6.8, 0.6, 0.3), (TX, TY - 0.3, 2.95), STONE[1], bev=0.05); hull(cap, 0.012)
    for sx in (-1, 1):
        pl = box(f'tomb_pillar{sx}', (0.5, 0.6, 3.1), (TX + sx * 3.35, TY - 0.3, 1.55), STONE[2], bev=0.05); hull(pl, 0.012)
    for i in range(10):
        o = ball(f'trk{i}', rnd.uniform(0.15, 0.4), (TX + rnd.uniform(-7, 7), TY + rnd.uniform(2, 8), 0.0), STONE[i % 3], None, scale=(1.3, 1, 0.6), seg=14); hull(o, 0.01)
    for i, (x_, y_) in enumerate(((TX - 6, TY - 4), (TX + 6.5, TY - 5), (TX - 9, TY + 3), (TX + 9.5, TY - 1))): tree(f'ttree{i}', (x_, y_, 0), 1.2, seed=30 + i)
    for i in range(10):   # southern hills behind the tomb
        ball(f'hillS{i}', rnd.uniform(12, 20), (TX - 80 + i * 17, TY - 45 + rnd.uniform(-6, 6), -6), hm if i % 2 else hm2, None, scale=(1.5, 0.9, 0.75), seg=24)
    for i in range(5):
        cx, cy, cz = TX + rnd.uniform(-35, 35), TY - rnd.uniform(50, 80), rnd.uniform(14, 26)
        for k in range(4):
            ball(f'cloudS{i}_{k}', rnd.uniform(2.5, 4.0), (cx + k * 3.2 - 5, cy, cz), cloud, None, scale=(1.4, 1, 0.75), seg=20)
    W['dozer'] = dozer('dozer') if SHOT == '07' else None
    W['TX'], W['TY'], W['WY'] = TX, TY, WY
    return W

# ===================================================================== CAST + POSES
P_IDLE = {'shoulder.L': (-6, 0, 12), 'shoulder.R': (-6, 0, -12), 'elbow.L': (-20, 0, 0), 'elbow.R': (-20, 0, 0)}
P_STIR = {'spine': (-12, 0, 0), 'shoulder.L': (-75, 0, -10), 'elbow.L': (-40, 0, 0), 'shoulder.R': (-60, 0, 10), 'elbow.R': (-50, 0, 0)}
P_POUR = {'shoulder.L': (-62, 0, -18), 'elbow.L': (-22, 0, 0), 'shoulder.R': (-62, 0, 18), 'elbow.R': (-22, 0, 0)}
P_CARRY = {'shoulder.L': (-55, 0, -20), 'elbow.L': (-60, 0, 0), 'shoulder.R': (-55, 0, 20), 'elbow.R': (-60, 0, 0)}
P_LAY = {'spine': (-10, 0, 0), 'shoulder.L': (-85, 0, -8), 'elbow.L': (-25, 0, 0), 'shoulder.R': (-85, 0, 8), 'elbow.R': (-25, 0, 0)}
P_BOWL = dict(P_IDLE, **{'shoulder.L': (-55, 0, -25), 'elbow.L': (-70, 0, 0)})
P_SHOW = dict(P_IDLE, **{'shoulder.L': (-95, 0, -30), 'elbow.L': (-35, 0, 0)})
P_SHRUG = {'shoulder.L': (-30, 0, 42), 'elbow.L': (-80, 0, 0), 'shoulder.R': (-30, 0, -42), 'elbow.R': (-80, 0, 0), 'neck': (0, 0, 8)}
P_THUMB = dict(P_IDLE, **{'shoulder.R': (-75, 0, -20), 'elbow.R': (-70, 0, 0)})
P_THROW_B = {'spine': (8, 0, 0), 'shoulder.L': (-40, 0, -20), 'elbow.L': (-70, 0, 0), 'shoulder.R': (-40, 0, 20), 'elbow.R': (-70, 0, 0)}
P_THROW_F = {'spine': (-16, 0, 0), 'shoulder.L': (-110, 0, -12), 'elbow.L': (-10, 0, 0), 'shoulder.R': (-110, 0, 12), 'elbow.R': (-10, 0, 0)}
P_WOBBLE = {'shoulder.L': (-40, 0, 70), 'elbow.L': (-20, 0, 0), 'shoulder.R': (-40, 0, -70), 'elbow.R': (-20, 0, 0)}
P_TROWEL = {'spine': (-6, 0, 0), 'shoulder.R': (-95, 0, 10), 'elbow.R': (-30, 0, 0), 'shoulder.L': (-40, 0, -20), 'elbow.L': (-70, 0, 0)}
P_WAVE = dict(P_IDLE, **{'shoulder.R': (-160, 0, -25), 'elbow.R': (-30, 0, 0)})
P_HIPS = {'shoulder.L': (12, 0, 40), 'elbow.L': (-95, 0, 0), 'shoulder.R': (12, 0, -40), 'elbow.R': (-95, 0, 0), 'spine': (3, 0, 0)}

def put(R, Pz, hands=('fist', 'fist'), **face):
    hybrid.pose(R, Pz); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **face)

def talk(t, rate=9): return ('A', 'E', 'O', 'E')[int(t * rate) % 4]

def paddle(R):     # long wooden stirring paddle in both hands
    w = R['J']['wrist.R']; p = tube(R['root'].name + '_paddle', (0, 0, 0.35), (0, 0, -0.9), 0.018, 0.018, WOOD, w, n=10); hull(p, 0.005)
    bl = box(R['root'].name + '_pblade', (0.12, 0.03, 0.25), (0, 0, -1.0), WOOD, w, bev=0.01); hull(bl, 0.005); return p

def trowel(R):     # small iron trowel in the right hand
    w = R['J']['wrist.R']; h = tube(R['root'].name + '_trh', (0, 0, 0.0), (0, -0.12, -0.02), 0.014, 0.014, WOOD, w, n=8); hull(h, 0.004)
    b = box(R['root'].name + '_trb', (0.14, 0.18, 0.012), (0, -0.25, -0.03), IRON, w, bev=0.004); hull(b, 0.004); return b

def build_cast(W):
    C = {}; WY = W['WY']
    if SET == 'tomb': return C
    if SHOT in ('01', '02', '04', '05', '06', '09'):
        C['bao'] = hybrid.character('bao', (0.25, 1.15, 0), math.radians(180), BAO)
    if SHOT in ('03', '04', '05', '06', '09'):
        C['wu'] = hybrid.character('wu', (1.3, 0.2, 0), math.radians(-20), WU)
    if SHOT == '02':
        C['bao']['root'].location = (-1.55, -0.35, 0); C['bao']['root'].rotation_euler.z = math.radians(-100); C['paddle'] = paddle(C['bao'])
    if SHOT == '03':
        C['wu']['root'].location = (0.95, -0.55, 0); C['wu']['root'].rotation_euler.z = math.radians(90)
    if SHOT == '08':
        C['dev'] = hybrid.character('dev', (-0.75, 1.5, 0), math.radians(275), DEV); C['trowel'] = trowel(C['dev'])
    return C

def attach_to_hand(obj, R, side='L', off=(0, -0.05, -0.1)):
    bpy.context.view_layer.update(); m = R['J'][f'wrist.{side}'].matrix_world
    obj.location = m @ Vector(off)

# ===================================================================== ACTING (t = seconds into the shot)
def act(C, W, t):
    WY = W['WY']; px, py, _ = W['pot_at']
    for k, f in enumerate(W['flames']):      # fire flicker (always)
        f.scale = (0.8 + 0.15 * math.sin(t * 17 + k), 0.8, 1.6 + 0.45 * math.sin(t * 13 + k * 2.1))
    steam(W['steam'], (px, py, 1.0), t)
    for g, a, r_ in W['grains']:            # grains drift in the simmering soup
        aa = a + 0.4 * t; g.location = (px + math.cos(aa) * r_, py + math.sin(aa) * r_, 0.91 + 0.01 * math.sin(t * 9 + a))
    if SHOT == '01':   # wide: Bao spreads mortar into the gap of the wall, turns to us with a bowl of rice and a grin
        b = C['bao']
        if t < 2.45:
            b['root'].rotation_euler.z = math.radians(180)
            put(b, hybrid.blend(P_IDLE, P_LAY, seg(t, 0.1, 0.5)), ('open', 'open'), expr='confident', gaze=(0.0, 0.2))
            W['blob'].scale = (1.6 * (0.6 + 0.4 * seg(t, 0.4, 1.4)), 0.6, 0.5)
            W['bowl'].location = (0.95, 0.75, 0.0)
        else:
            u = seg(t, 2.45, 2.85); b['root'].rotation_euler.z = math.radians(180 - 160 * u)
            put(b, hybrid.blend(P_IDLE, P_SHOW, seg(t, 2.6, 3.1)), ('open', 'open'), expr='happy' if t > 3.0 else 'smiling',
                mouth='smile' if t < 3.5 else talk(t, 6), gaze=(0.0, 0.0), wink='L' if 4.2 < t < 4.5 else None)
            W['bowl'].location = (0.32, 0.72, 1.0 + 0.04 * math.sin(t * 3))
    elif SHOT == '02':   # Bao stirs the big pot of sticky rice soup over the fire; steam; he tastes, smiles
        b = C['bao']; ph = t * 2.2
        Pz = dict(P_STIR); Pz['shoulder.R'] = (-60 + 14 * math.sin(ph * math.pi), 0, 10 + 18 * math.cos(ph * math.pi))
        Pz['shoulder.L'] = (-75 + 12 * math.sin(ph * math.pi), 0, -10 + 16 * math.cos(ph * math.pi))
        put(b, Pz, ('fist', 'fist'), expr='smiling' if t < 2.2 else 'happy', gaze=(0.3, -0.5) if t < 2.2 else (0.0, 0.0),
            mouth=None if t < 2.2 else 'smile', blink=1.0 if 1.2 < t < 1.3 else 0.0)
        C['paddle'].scale = (1, 1, 1)
    elif SHOT == '03':   # Wu pours a pail of soup into the lime trough (splash), then the white mix turns creamy
        w = C['wu']; k = seg(t, 0.4, 1.3)
        put(w, hybrid.blend(P_CARRY, P_POUR, k), ('open', 'open'), expr='confident' if t < 1.8 else 'happy', gaze=(0.4, 0.0), mouth='O' if 1.0 < t < 1.8 else ('smile' if t > 1.8 else None))
        W['bucket'].location = (1.45 + 0.1 * k, -0.55, 0.7 + 0.08 * k); W['bucket'].rotation_euler = (0, math.radians(100 * k), 0)
        if t > 1.1: puff_at(W['dust'], (1.9, -0.45, 0.42), t, 1.1, rate=0.04, life=0.6, spread=0.35, rise=0.25, grow=0.8)
        W['trough_fill'].active_material = SOUP if t > 1.6 else LIME
    elif SHOT == '04':   # Wu shrugs ("sounds silly?"), Bao presses the brick into the mortar: squish; Wu: thumbs up
        b, w = C['bao'], C['wu']; WYb = WY
        b['root'].rotation_euler.z = math.radians(180)
        if t < 1.1:
            put(w, hybrid.blend(P_IDLE, P_SHRUG, seg(t, 0.0, 0.3)), ('open', 'open'), expr='confused', mouth=talk(t, 7) if t < 0.9 else 'wavy', gaze=(-0.6, 0.1))
        else:
            put(w, hybrid.blend(P_SHRUG, P_THUMB, seg(t, 1.5, 1.8)), ('fist', 'thumb' if t > 1.6 else 'open'), expr='surprised' if t < 1.6 else 'happy',
                mouth='O' if t < 1.6 else 'smile', gaze=(-0.6, 0.1) if t < 1.6 else (0.0, 0.0))
        put(b, P_LAY, ('open', 'open'), expr='confident', gaze=(0.0, 0.3))
        u = seg(t, 0.4, 1.2); W['brick'].location = (0.22, WY - 0.6 + 0.6 * u, 1.24 + 0.15 * (1 - u)); W['brick'].rotation_euler = (0, 0, 0)
        W['blob'].scale = (1.6 + 0.9 * seg(t, 1.0, 1.25), 0.6, 0.5 - 0.25 * seg(t, 1.0, 1.25))
        W['blob'].location = (0.22, WY - 0.05 - 0.07 * seg(t, 1.0, 1.25), 1.17)
        if t > 1.0: puff_at(W['dust'], (0.22, WY - 0.2, 1.2), t, 1.0, rate=0.02, life=0.4, spread=0.25, rise=0.05, grow=0.4)
    elif SHOT == '05':   # Wu throws a pail of water at the wall: the splash bounces off, the wall shrugs it off; Bao proud
        b, w = C['bao'], C['wu']; b['root'].location = (-0.9, 0.9, 0); b['root'].rotation_euler.z = math.radians(-160)
        w['root'].location = (0.6, -0.35, 0); w['root'].rotation_euler.z = math.radians(170)
        T = 2.6
        if t < T - 0.4: put(w, hybrid.blend(P_CARRY, P_THROW_B, seg(t, 1.4, T - 0.4)), ('open', 'open'), expr='confident', gaze=(0.0, 0.2))
        else:           put(w, hybrid.blend(P_THROW_B, P_THROW_F, seg(t, T - 0.4, T)), ('open', 'open'), expr='happy' if t > T + 0.8 else 'confident',
                            mouth='shout' if t < T + 0.6 else 'smile', gaze=(0.0, 0.2))
        kk = seg(t, T - 0.4, T); W['wpail'].location = (0.6, -0.1 + 0.15 * kk, 0.62 + 0.45 * kk); W['wpail'].rotation_euler = (math.radians(-110 * kk), 0, 0)
        for i, d in enumerate(W['water']):      # water blobs fly to the wall, splat and drop
            born = T - 0.1 + i * 0.012; u = (t - born) / 0.35
            if u < 0: d.location = (0, 0, -50); continue
            a = i * 2.39996; spread = 0.5
            if u <= 1: d.location = (0.6 + 0.3 * math.cos(a) * u, -0.1 + (WY - 0.15 + 0.1) * u, 1.3 + 0.4 * math.sin(math.pi * u) + 0.3 * math.sin(a) * u)
            else:
                v = min((t - born - 0.35) / 0.9, 1.0)
                d.location = (0.6 + 0.3 * math.cos(a) + spread * math.cos(a) * v, WY - 0.15 - 0.6 * v, max(0.03, 1.3 + 0.3 * math.sin(a) + 0.4 * v - 2.4 * v * v))
            d.scale = (1.0 if u <= 1 else 1.3, 1.0, 1.0 if u <= 1 else 0.7)
        put(b, P_HIPS if t < T + 0.7 else hybrid.blend(P_HIPS, P_THUMB, seg(t, T + 0.7, T + 1.0)), ('fist', 'thumb' if t > T + 0.8 else 'fist'),
            expr='confident' if t < T + 0.7 else 'happy', gaze=(0.4, 0.0) if t < T + 0.7 else (0.0, 0.0), wink='L' if T + 1.6 < t < T + 1.9 else None)
    elif SHOT == '06':   # earthquake: everything shakes, dust and pebbles fall, the builders wobble; the wall stands
        b, w = C['bao'], C['wu']; b['root'].location = (-0.9, 0.0, 0); b['root'].rotation_euler.z = math.radians(-10)
        w['root'].location = (0.9, -0.1, 0); w['root'].rotation_euler.z = math.radians(10)
        q = seg(t, 0.15, 0.35) * (1 - seg(t, 2.1, 2.5)); jig = q * math.sin(t * 38)
        for R, s_ in ((b, 1), (w, -1)):
            R['root'].rotation_euler.y = math.radians(6 * jig * s_); R['root'].location.z = 0.03 * abs(math.sin(t * 31)) * q
        put(b, hybrid.blend(P_IDLE, P_WOBBLE, q), ('open', 'open'), expr='surprised' if q > 0.2 else 'happy', mouth='shout' if q > 0.2 else 'smile', gaze=(0.3, 0.2))
        put(w, hybrid.blend(P_IDLE, P_WOBBLE, q), ('open', 'open'), expr='surprised' if q > 0.2 else 'confident', mouth='O' if q > 0.2 else 'smirk', gaze=(-0.3, 0.2))
        puff_at(W['dust'], (0.0, WY - 0.2, 0.05), t, 0.25, rate=0.1, life=1.0, spread=2.6, rise=0.5, grow=2.0)
        for k, p in enumerate(W['pebbles']):
            t0 = 0.35 + k * 0.22; u = t - t0
            p.location = (-3.2 + k * 1.2, WY - 0.1, max(0.04, 3.3 - 4.9 * u * u)) if u > 0 else (0, 0, -50)
    elif SHOT == '07':   # the bulldozer rolls at the tomb front, hits it, stalls with a jolt and a puff of smoke, then backs off
        D = W['dozer']; TX, TY = W['TX'], W['TY']; T = 1.7
        if t < T: y = TY + 6.5 - 4.25 * min(1.0, t / T) ** 1.2
        else:     y = TY + 2.25 + 0.35 * math.sin(math.pi * seg(t, T, T + 0.35)) + 0.6 * seg(t, T + 1.6, DUR)
        D['root'].location = (TX, y, 0.0); D['root'].rotation_euler = (math.radians(4 * math.sin(math.pi * seg(t, T, T + 0.4))), 0, 0)
        spin = (t if t < T else T) * 9 - max(0, t - (T + 1.6)) * 6
        for k in range(4):
            for sx in (1, -1): D[f'wh{sx}{k}'].rotation_euler = (spin, math.radians(90), 0)
        ex = Vector((TX + 0.5, y - 0.5, 2.3))
        puff_at(W['dust'], (TX, TY + 0.15, 0.4), t, T, rate=0.03, life=0.6, spread=0.8, rise=0.3, grow=1.0)
        steam(W['steam'], (ex.x, ex.y, ex.z), t, period=0.9)
    elif SHOT == '08':   # present day: a restorer smooths fresh sticky-rice mortar into a worn patch of the old wall
        d = C['dev']
        for k, o in enumerate(W['patch']): o.hide_render = t < 0.25 + k * 0.4
        Pz = dict(P_TROWEL); Pz['shoulder.R'] = (-95 + 8 * math.sin(t * 6), 0, 10 + 22 * math.sin(t * 3.2))
        if t > 2.7: Pz = hybrid.blend(Pz, P_IDLE, seg(t, 2.7, 3.0)); d['root'].rotation_euler.z = math.radians(275 - 245 * seg(t, 2.7, 3.1))
        put(d, Pz, ('open', 'fist'), expr='confident' if t < 2.7 else 'happy', gaze=(0.0, 0.3) if t < 2.7 else (0.0, 0.0),
            mouth=None if t < 2.7 else 'smile')
        W['bowl'].location = (-2.6, WY - 0.35, 0.0)
    elif SHOT == '09':   # end card: Bao + Wu wave in front of the wall
        b, w = C['bao'], C['wu']; b['root'].location = (-0.55, 0.3, 0); b['root'].rotation_euler.z = math.radians(-8)
        w['root'].location = (0.6, 0.25, 0); w['root'].rotation_euler.z = math.radians(10)
        put(b, hybrid.blend(P_IDLE, P_WAVE, seg(t, 0.1, 0.35)) | {'elbow.R': (-25 + 25 * math.sin(t * 9), 0, 0)}, ('fist', 'open'), expr='happy', gaze=(0.0, 0.0))
        put(w, hybrid.blend(P_IDLE, P_WAVE, seg(t, 0.3, 0.55)) | {'elbow.R': (-25 + 25 * math.sin(t * 9 + 1), 0, 0)}, ('fist', 'open'), expr='happy',
            gaze=(0.0, 0.0), wink='L' if 1.6 < t < 2.0 else None)
        W['bowl'].location = (1.9, -0.4, 0.41)

# ===================================================================== CAMERAS (eye-level 3/4, always moving)
CAM = None
def camera(t):
    global CAM
    def put_cam(p, lk, lens, fstop=None, focus=None, ink=1.0, shake=0.0):
        global CAM
        p = Vector(p); lk = Vector(lk)
        if shake: p += Vector((shake * math.sin(t * 41), 0, shake * math.sin(t * 53 + 1))); lk += Vector((shake * math.sin(t * 37 + 2), 0, 0))
        if CAM is None: CAM = look.camera(p, lk, lens=lens, fstop=fstop, focus=focus)
        look.aim(CAM, p, lk); CAM.data.lens = lens
        if fstop: CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = fstop; CAM.data.dof.focus_distance = focus
        else: CAM.data.dof.use_dof = False
        hybrid.set_ink_scale(ink)
    V = Vector
    if SHOT == '01':
        if t < 2.45:
            if os.environ.get('CAMTEST'): c = [float(x) for x in os.environ['CAMTEST'].split(',')]; put_cam(c[0:3], c[3:6], c[6], ink=1.4); return
            u = seg(t, 0, 2.45); put_cam(V((-14.0, -4.0, 7.0)).lerp(V((-5.5, -5.0, 3.0)), u), V((14.0, 12.0, 5.0)).lerp(V((0.5, 1.5, 1.4)), u), 24, ink=1.4)
        else:        u = seg(t, 2.45, DUR); put_cam(V((0.55, -1.55, 1.35)).lerp(V((0.5, -1.35, 1.35)), u), (0.25, 1.1, 1.25), 30, 4.0, 2.4, ink=0.85)
    elif SHOT == '02':
        u = seg(t, 0, DUR); put_cam(V((-1.1, -3.1, 1.6)).lerp(V((-1.3, -2.8, 1.55)), u), (-2.0, -0.2, 0.95), 30, 4.0, 3.0, ink=0.95)
    elif SHOT == '03':
        u = seg(t, 0, DUR); put_cam(V((2.9, -3.3, 1.5)).lerp(V((2.75, -3.0, 1.45)), u), (1.35, -0.4, 0.85), 30, 4.0, 3.1, ink=0.95)
    elif SHOT == '04':
        u = seg(t, 0, DUR); put_cam(V((1.6, -2.4, 1.4)).lerp(V((1.45, -2.2, 1.4)), u), (0.55, 1.0, 1.2), 28, 4.0, 3.0, ink=0.95)
    elif SHOT == '05':
        u = seg(t, 0, DUR); put_cam(V((2.6, -2.7, 1.45)).lerp(V((2.3, -2.4, 1.45)), u), (-0.1, 1.2, 1.25), 26, 5.6, 3.6, ink=1.0)
    elif SHOT == '06':
        u = seg(t, 0, DUR); q = seg(t, 0.15, 0.35) * (1 - seg(t, 2.1, 2.5))
        put_cam(V((1.8, -6.0, 1.5)).lerp(V((1.6, -5.6, 1.5)), u), (-0.8, 1.6, 2.1), 24, ink=1.25, shake=0.05 * q)
    elif SHOT == '07':
        u = seg(t, 0, DUR); put_cam(V((35.6, -12.6, 1.6)).lerp(V((35.2, -13.0, 1.6)), u), (30.0, -18.0, 1.3), 26, ink=1.2,
                                    shake=0.05 * (1 - seg(t, 1.7, 2.1)) * (t > 1.7))
    elif SHOT == '08':
        u = seg(t, 0, DUR); put_cam(V((-1.2, -1.2, 1.45)).lerp(V((-1.1, -1.0, 1.45)), u), (-1.2, 1.7, 1.35), 26, 4.0, 2.9, ink=0.85)
    elif SHOT == '09':
        u = seg(t, 0, DUR); put_cam(V((0.0, -3.4, 1.35)).lerp(V((0.0, -3.1, 1.38)), u), (0.0, 0.6, 1.25), 30, 4.0, 3.5, ink=1.0)

# ===================================================================== BUILD + RENDER
W = build()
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
