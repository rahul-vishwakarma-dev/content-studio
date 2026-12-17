# Terracotta Army: "The Farmers Who Dug a Well and Found 8,000 Soldiers" (Big Head Tales, toon3d V6 hybrid look).
#   python productions/terracotta_tomb/film.py still <shot> [t]      one frame (fast check: SPP=8 PCT=25)
#   python productions/terracotta_tomb/film.py shot <shot> [f0 f1]   render frames -> out/toon3d/terracotta_tomb/frames/<shot>/
#   python productions/terracotta_tomb/film.py list                  edit list
# Sets: field (the well, 1974), hole (inside the shaft), pit (the army pit), palace (Qin Shi Huang's hall),
#       hill (the tomb mound outside), tomb (imagined interior from Sima Qian's account: mercury rivers, crossbows).
# Cast: farmers Wang + Li (our own generic characters), clay soldiers (generic stylised figures, instanced protos).
# Qin Shi Huang (d. 210 BC) = generic cartoon emperor, no portrait likeness. Shot lengths = voice cut points + ~0.25 s handle (assemble.py trims).
import os, sys, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))

FILM = 'terracotta_tomb'
EDL = [('01', 'field', 3.63, 'In 1974, farmers in China were digging a well.'),
       ('02', 'hole', 3.14, 'Instead of water, they found a clay soldier.'),
       ('02b', 'hole', 1.64, 'Life-size.'),
       ('03', 'pit', 2.59, 'Then another. And another.'),
       ('04', 'pit', 5.98, 'Today we know there are more than eight thousand, with chariots and horses, lined up for battle.'),
       ('E1', 'palace', 3.71, 'But who buries an army? Qin Shi Huang.'),
       ('E1b', 'palace', 5.6, 'Over two thousand years ago, he united China and became its very first emperor.'),
       ('E2', 'palace', 4.97, 'As he grew old, he desperately searched for a potion to live forever.'),
       ('05', 'pit', 3.49, 'And he had this army made to protect him after death.'),
       ('06', 'pit', 4.74, 'Every soldier has a different face. Most carried real bronze weapons.'),
       ('M1', 'pit', 2.32, 'But the army is only the guard.'),
       ('M1b', 'hill', 5.26, "About a mile away, under a huge hill, lies the emperor's own tomb."),
       ('T1', 'tomb', 5.04, 'An ancient historian wrote that inside, rivers of mercury were made to flow,'),
       ('T1b', 'tomb', 3.73, 'and crossbows were set to shoot anyone who breaks in.'),
       ('S1', 'hill', 5.78, 'Scientists tested the soil on that hill. The mercury levels are unusually high.'),
       ('11', 'pit', 5.49, 'And to this day, nobody has opened it. Two thousand years later, his army is still on guard.'),
       ('08', 'pit', 3.75, 'Follow for more stories like this.')]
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
sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=36, sun_azim=-30, strength=5.0, exposure=0.5)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = FPS
if os.environ.get('LITE', '1') == '1':      # cel look is mostly self-lit: 1 diffuse bounce, no gloss (same look, much faster here)
    sc.cycles.diffuse_bounces = int(os.environ.get('DIFB', 1)); sc.cycles.glossy_bounces = 0; sc.cycles.max_bounces = 3
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.cycles.denoising_quality = 'BALANCED'   # OIDN balanced: -9 s/frame, mean diff 0.56/255 vs HIGH
    sc.cycles.use_light_tree = False      # one sun + sky: the light tree only adds overhead (~45% faster, same image)
if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
hybrid.set_sun(sun)
cel = hybrid.cel; hull = hybrid.hull

# ===================================================================== CAST SPECS (our own characters)
P = hybrid.PETYA
WANG = dict(P, id='wang', mat_suffix='_wang', jacket='#3d6ea5', jacket_d='#2e5684', scarf=None, belt='#4a3a2e', brass='#2a2a30',
            trouser='#3b3f4a', boot='#3a2c22', glove='#d9a882', skin='#e2b48c', hat='none', hat_main='#1b1513', hat_band=None,
            hat_star=None, badge=None,
            face=dict(moustache='none', brow_col=(30, 22, 18, 255), skin=(226, 180, 140), nose_col=(190, 130, 95, 255),
                      nose_hi=(240, 200, 165, 255), blush_col=(222, 116, 96)))
LI = dict(P, id='li', mat_suffix='_li', jacket='#7b8a6a', jacket_d='#5f6d50', scarf='#f2efe4', belt='#5a4030', brass='#2a2a30',
          trouser='#45413a', boot='#3a2c22', glove='#cf9c76', skin='#d4a57c', hat='straw', hat_main='#e3c47c', hat_band='#a0412f',
          hat_star=None, badge=None,
          face=dict(moustache='thin', brow_col=(30, 22, 18, 255), skin=(212, 165, 124), nose_col=(176, 118, 84, 255),
                    nose_hi=(232, 190, 150, 255), blush_col=(214, 110, 90)))
CLAY = dict(P, id='clay', mat_suffix='_clay', jacket='#a9744f', jacket_d='#8e5f40', scarf='#b98761', belt='#7d5238', brass='#9c6a48',
            trouser='#a06d4b', boot='#8a5a3c', glove='#b8835c', skin='#c28c64', hat='topknot', hat_main='#8a5a3c', hat_band='#7d5238',
            hat_star=None, badge=None,
            face=dict(moustache='walrus', brow_col=(96, 60, 38, 255), skin=(194, 140, 100), nose_col=(150, 95, 65, 255),
                      nose_hi=(216, 162, 122, 255), blush_col=(176, 112, 80), lid=0.4, blush=0.0))
ARMOR_CLAY = ('#9a6845', '#b88560')
PAINT = dict(CLAY, id='paint', mat_suffix='_paint', jacket='#c8402f', jacket_d='#2f7f5f', scarf='#5b8fd0', belt='#6a3f8a', brass='#d9a441',
             trouser='#3e7fa8', boot='#4a2f22', glove='#e6b896', skin='#e6b896', hat_main='#2a1f1a', hat_band='#c8402f',
             face=dict(CLAY['face'], moustache='walrus', brow_col=(40, 26, 20, 255), skin=(230, 184, 150), nose_col=(196, 130, 100, 255),
                       nose_hi=(244, 206, 176, 255), blush_col=(220, 120, 100)))
ARMOR_PAINT = ('#3a2c2a', '#d9a441')
# per-material clay target for the paint-flake shot (material name -> clay colour)
PAINT_TO_CLAY = {'jacket': CLAY['jacket'], 'jacketd': CLAY['jacket_d'], 'scarf': CLAY['scarf'], 'belt': CLAY['belt'], 'brass': CLAY['brass'],
                 'trouser': CLAY['trouser'], 'boot': CLAY['boot'], 'glove': CLAY['glove'], 'skin': CLAY['skin'], 'cap': CLAY['hat_main'],
                 'fur': CLAY['hat_band'], 'armor': ARMOR_CLAY[0], 'stud': ARMOR_CLAY[1], 'hair': CLAY['hat_main']}

P_IDLE = {'shoulder.L': (-6, 0, 12), 'shoulder.R': (-6, 0, -12), 'elbow.L': (-20, 0, 0), 'elbow.R': (-20, 0, 0)}
P_HOLD = dict(P_IDLE, **{'shoulder.R': (-35, 0, -10), 'elbow.R': (-75, 0, 0)})                     # was holding a spear
P_REST = dict(P_IDLE, **{'shoulder.L': (-25, 0, -10), 'elbow.L': (-70, 0, 0), 'shoulder.R': (-25, 0, 10), 'elbow.R': (-70, 0, 0)})
P_DIG_UP = {'spine': (-8, 0, 0), 'shoulder.L': (-95, 0, -12), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-120, 0, 12), 'elbow.R': (-30, 0, 0)}
P_DIG_DN = {'spine': (-30, 0, 0), 'neck': (-10, 0, 0), 'shoulder.L': (-30, 0, -14), 'elbow.L': (-20, 0, 0),
            'shoulder.R': (-45, 0, 14), 'elbow.R': (-15, 0, 0)}
P_CROUCH = {'spine': (-38, 0, 0), 'neck': (-5, 0, 0), 'shoulder.L': (-45, 0, 12), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-45, 0, -12),
            'elbow.R': (-30, 0, 0), 'hip.L': (-25, 0, 4), 'hip.R': (-25, 0, -4), 'knee.L': (35, 0, 0), 'knee.R': (35, 0, 0)}
P_SHOCK = {'spine': (6, 0, 0), 'shoulder.L': (-30, 0, 40), 'elbow.L': (-60, 0, 0), 'shoulder.R': (-30, 0, -40), 'elbow.R': (-60, 0, 0)}
P_LEAN = {'spine': (-35, 0, 0), 'neck': (-15, 0, 0), 'shoulder.L': (-60, 0, 20), 'elbow.L': (-50, 0, 0), 'shoulder.R': (-60, 0, -20), 'elbow.R': (-50, 0, 0)}
P_MEASURE = dict(P_IDLE, **{'shoulder.R': (-90, 0, -60), 'elbow.R': (-60, 0, 0), 'neck': (0, 0, -10)})
P_POINT = dict(P_IDLE, **{'shoulder.R': (-80, 0, -35), 'elbow.R': (-10, 0, 0)})
P_FACEPALM = dict(P_IDLE, **{'shoulder.R': (-100, 0, 28), 'elbow.R': (-118, 0, 0), 'neck': (-12, 0, 0), 'spine': (-6, 0, 0)})
P_CHEEKS = {'shoulder.L': (-95, 0, 30), 'elbow.L': (-120, 0, 0), 'shoulder.R': (-95, 0, -30), 'elbow.R': (-120, 0, 0), 'spine': (4, 0, 0)}
P_WAVE = dict(P_IDLE, **{'shoulder.R': (-160, 0, -25), 'elbow.R': (-30, 0, 0)})

def put(R, Pz, hands=('fist', 'fist'), **face):
    hybrid.pose(R, Pz); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **face)

def talk(t, rate=9): return ('A', 'E', 'O', 'E')[int(t * rate) % 4]

# ===================================================================== PROPS
def armor(R, cols, X):
    """Scale-armour vest + shoulder guards + studs over the tunic (soldier only)."""
    sp = R['J']['spine']; am = cel('armor' + X, cols[0], shade=0.74); st = cel('stud' + X, cols[1], shade=0.8)
    v = lathe('armor', [(0.0, 0.445), (0.15, 0.45), (0.197, 0.405), (0.207, 0.28), (0.214, 0.12), (0.224, 0.035), (0.0, 0.03)], am, sp, n=40)
    v.scale = (1.0, 0.8, 1.0); hull(v, 0.012)
    for z in (0.1, 0.18, 0.26, 0.34):
        for a in (-50, -25, 0, 25, 50):
            r = 0.212 + (0.01 if z < 0.15 else 0.0); ar = math.radians(a)
            ball(f'stud{z}{a}', 0.013, (r * math.sin(ar), -0.8 * r * math.cos(ar) - 0.004, z), st, sp, seg=10)
    for s, sx in (('L', 1), ('R', -1)):
        g = ball('guard.' + s, 0.1, (0, 0, 0.0), am, R['J']['shoulder.' + s], scale=(0.9, 0.8, 0.55)); hull(g, 0.01)

def soldier(name, loc=(0, 0, 0), rot_z=0.0, spec=CLAY, pose=P_IDLE, armor_cols=ARMOR_CLAY, **face):
    R = hybrid.character(name, loc, rot_z, spec); armor(R, armor_cols, spec['mat_suffix']); put(R, pose, ('fist', 'fist'), **face); return R

def shovel(parent, loc=(0, 0, -0.05), rot=(0, 0, 0)):
    root = empty('shovel', loc, rot, parent); wd = cel('shovel_wood', '#9a6a3c', shade=0.75); mt = cel('shovel_iron', '#6d7078', shade=0.7)
    h = tube('shovel_handle', (0, 0, 0.35), (0, 0, -0.85), 0.018, 0.018, wd, root, n=10); hull(h, 0.006)
    b = box('shovel_blade', (0.2, 0.02, 0.26), (0, 0, -0.98), mt, root, bev=0.01); hull(b, 0.008)
    return root

def aim_shovel(sv, R, tip):
    """Handle through Wang's right fist, blade towards tip (world)."""
    bpy.context.view_layer.update(); h = R['J']['wrist.R'].matrix_world.translation.copy()
    d = (Vector(tip) - h); sv.location = h + d.normalized() * 0.04
    sv.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler(); s_ = d.length / 0.98; sv.scale = (1, 1, max(0.6, min(1.3, s_)))

def make_proto(cname, build):
    """Build objects with build(), move them into an unlinked collection, return it for instancing."""
    before = set(bpy.data.objects); build(); c = bpy.data.collections.new(cname)
    for o in set(bpy.data.objects) - before:
        for u in list(o.users_collection): u.objects.unlink(o)
        c.objects.link(o)
    return c

def inst(coll_, name, loc, rot_z=0.0, s=1.0):
    e = bpy.data.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = coll_
    link(e); e.location = loc; e.rotation_euler = (0, 0, rot_z); e.scale = (s, s, s); return e

def horse(name):
    clay = cel('horse_clay', '#a9744f', shade=0.72); dk = cel('horse_dark', '#7d5238', shade=0.72); r = empty(name)
    b = ball('h_body', 0.5, (0, 0, 1.15), clay, r, scale=(0.55, 1.25, 0.6)); hull(b, 0.014)
    n = tube('h_neck', (0, -0.45, 1.3), (0, -0.78, 1.78), 0.19, 0.14, clay, r, n=16); hull(n, 0.012)
    h = ball('h_head', 0.16, (0, -0.95, 1.78), clay, r, scale=(0.75, 1.7, 0.85)); h.rotation_euler = (0.5, 0, 0); hull(h, 0.01)
    for sx in (1, -1):
        e = tube(f'h_ear{sx}', (sx * 0.06, -0.82, 1.9), (sx * 0.08, -0.8, 2.04), 0.03, 0.006, clay, r, n=8); hull(e, 0.005)
        for sy in (1, -1):
            lg = tube(f'h_leg{sx}{sy}', (sx * 0.16, sy * 0.4, 1.0), (sx * 0.16, sy * 0.42, 0.05), 0.07, 0.055, clay, r, n=12); hull(lg, 0.008)
            hf = cyl(f'h_hoof{sx}{sy}', 0.07, 0.07, (sx * 0.16, sy * 0.42, 0.035), dk, r, n=12); hull(hf, 0.005)
    m = box('h_mane', (0.05, 0.42, 0.1), (0, -0.66, 1.62), dk, r, rot=(0.95, 0, 0), bev=0.02); hull(m, 0.006)
    t = tube('h_tail', (0, 0.6, 1.3), (0, 0.78, 0.8), 0.06, 0.03, dk, r, n=10); hull(t, 0.006)
    return r

def chariot(name):
    wd = cel('chariot_wood', '#8a5a3a', shade=0.72); dk = cel('chariot_dark', '#5e3d28', shade=0.7); r = empty(name)
    b = box('c_box', (1.3, 1.0, 0.45), (0, 0, 1.0), wd, r, bev=0.03); hull(b, 0.012)
    rl = box('c_rail', (1.34, 1.04, 0.06), (0, 0, 1.25), dk, r, bev=0.01); hull(rl, 0.008)
    for sx in (1, -1):
        w = cyl(f'c_wheel{sx}', 0.68, 0.07, (sx * 0.8, 0.0, 0.68), dk, r, rot=(0, math.radians(90), 0), n=40); hull(w, 0.012)
        hb = cyl(f'c_hub{sx}', 0.12, 0.18, (sx * 0.82, 0.0, 0.68), wd, r, rot=(0, math.radians(90), 0), n=16); hull(hb, 0.006)
    a = box('c_axle', (1.75, 0.07, 0.07), (0, 0, 0.68), dk, r, bev=0.01)
    p = tube('c_pole', (0, -0.5, 0.95), (0, -2.6, 1.15), 0.04, 0.04, dk, r, n=10); hull(p, 0.006)
    y = box('c_yoke', (1.4, 0.06, 0.06), (0, -2.55, 1.2), dk, r, bev=0.01); hull(y, 0.006)
    return r

def tree(name, loc, s=1.0, seed=0):
    rnd = random.Random(seed); r = empty(name, loc); r.scale = (s, s, s)
    tr = cel('trunk', '#6b4a32', shade=0.72); lf = cel('leaf', '#6f9e48', shade=0.7); lf2 = cel('leaf2', '#87b257', shade=0.72)
    t = cyl(name + '_t', 0.16, 2.4, (0, 0, 1.2), tr, r, n=12, r2=0.1); hull(t, 0.02)
    for k in range(3):
        b = ball(f'{name}_c{k}', rnd.uniform(0.9, 1.3), (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.4, 0.4), 2.6 + k * 0.55), lf if k % 2 else lf2, r,
                 scale=(1.1, 1.0, 0.85), seg=20); hull(b, 0.03)
    return r

def sky_dressing(rnd, y0=70, y1=110, hills=True):
    cloud = cel('cloud', '#ffffff', shade=0.86, k=0.2)
    for i in range(7):
        cx, cy, cz = rnd.uniform(-45, 45), rnd.uniform(y0, y1), rnd.uniform(16, 34)
        for k in range(4):
            ball(f'cloud{i}_{k}', rnd.uniform(2.5, 4.5), (cx + k * 3.2 - 5, cy, cz + rnd.uniform(-0.8, 0.8)), cloud, None, scale=(1.4, 1, 0.75), seg=20)
    if hills:   # Mount Li ridge: soft blue-green hills far behind
        hm = cel('hill', '#8eae9c', shade=0.82, k=0.15); hm2 = cel('hill2', '#a3bfae', shade=0.85, k=0.15)
        for i in range(9):
            ball(f'hill{i}', rnd.uniform(30, 48), (-150 + i * 38 + rnd.uniform(-8, 8), 230 + rnd.uniform(-20, 20), -18), hm if i % 2 else hm2, None,
                 scale=(1.6, 0.6, 0.55), seg=24)

# ===================================================================== SETS
def build_field():
    """1974: the farmers' well in a wheat field outside Xi'an. Wang digs in the shaft, Li hauls the basket."""
    W = {}; rnd = random.Random(4)
    soil = cel('loess', '#c29a66', shade=0.8); dark = cel('shaft', '#3a2a20', shade=0.9, k=0.1); dirt = cel('dirt', '#a87a4c', shade=0.76)
    box('ground', (400, 400, 1.0), (0, 0, -0.5), soil, bev=0)
    cyl('well_hole', 0.78, 0.02, (0, 0, 0.005), dark, n=40)
    ring = lathe('well_lip', [(0.76, 0.0), (0.86, 0.09), (1.05, 0.11), (1.25, 0.0)], dirt, None, n=40); hull(ring, 0.012)
    for i, (x, y, r) in enumerate(((-1.7, 0.6, 0.55), (-1.3, 1.5, 0.42), (1.6, 1.3, 0.5), (2.1, 0.4, 0.35))):
        m = ball(f'mound{i}', r, (x, y, -0.05), dirt, None, scale=(1.4, 1.2, 0.7), seg=20); hull(m, 0.015)
    # windlass: two posts, crossbar, rope down the shaft
    wd = cel('post_wood', '#8a5f3c', shade=0.72)
    for sx in (1, -1):
        p = box(f'post{sx}', (0.1, 0.1, 1.5), (sx * 1.0, 0.95, 0.75), wd, bev=0.01); hull(p, 0.01)
    cb = cyl('crossbar', 0.06, 2.2, (0, 0.95, 1.42), wd, rot=(0, math.radians(90), 0), n=12); hull(cb, 0.008)
    rope = cel('rope', '#d8c39a', shade=0.8); W['rope'] = cyl('rope', 0.012, 1.4, (-0.3, 0.95, 0.7), rope, n=8)
    bk = cel('basket', '#b88a4a', shade=0.75); W['basket'] = cyl('basket', 0.2, 0.25, (-0.3, 0.95, 0.2), bk, n=20, r2=0.24); hull(W['basket'], 0.01)
    # spare spade stuck in the mound
    sp = shovel(None, (-1.6, 0.7, 0.85), (0.25, 0.2, 0.4))
    # wheat rows (instanced clumps), persimmon trees, a farmhouse wall, hills, clouds
    def clump():
        g = cel('wheat', '#86b04c', shade=0.74); g2 = cel('wheat2', '#a2c25a', shade=0.76); r = empty('clump')
        for k, (x, y, h) in enumerate(((0, 0, 0.42), (0.09, 0.05, 0.34), (-0.08, 0.06, 0.37))):
            cyl(f'blade{k}', 0.05, h, (x, y, h / 2), g if k % 2 else g2, r, n=6, r2=0.0)
    cw = make_proto('wheat_proto', clump)
    for y in [3.0 + 0.85 * i for i in range(40)]:
        for x in [-26 + 0.55 * j for j in range(95)]:
            if abs(x) < 3.2 and y < 4.5: continue
            if rnd.random() < 0.12: continue
            inst(cw, 'w', (x + rnd.uniform(-0.1, 0.1), y + rnd.uniform(-0.1, 0.1), 0), rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.2))
    for i, (x, y, s) in enumerate(((-6.5, 6, 1.0), (5.5, 9, 1.15), (-11, 16, 1.2), (12, 18, 1.1), (-2, 30, 1.3), (8, 34, 1.2), (-18, 28, 1.3), (20, 40, 1.4))):
        tree(f'tree{i}', (x, y, 0), s, seed=i)
    brick = cel('wall_mud', '#d2b48a', shade=0.78); roof = cel('roof', '#6e6a68', shade=0.74)
    h = box('house', (6, 3.5, 2.8), (-14, 24, 1.4), brick, bev=0.05); hull(h, 0.02)
    rf = prism('house_roof', [(-3.4, 0), (3.4, 0), (0, 1.4)], 4.0, (-14, 24, 2.8), roof, bev=0.02); hull(rf, 0.02)
    sky_dressing(rnd)
    return W

def build_hole():
    """Inside the shaft: layered loess walls, sky above, Li peeking over the rim."""
    W = {}; R0 = 2.2; RIM = 3.0
    cols = ['#b88d5c', '#a9804f', '#c39966', '#9e7448', '#b48a58', '#a57c4c']
    for i in range(6):
        z0, z1 = i * RIM / 6, (i + 1) * RIM / 6; rr = R0 + 0.04 * math.sin(i * 1.7)
        lathe(f'layer{i}', [(rr, z0), (rr + 0.03, (z0 + z1) / 2), (rr, z1 + 0.001)], cel(f'layer{i}', cols[i], shade=0.8), None, n=64, close=False)
    floor = cel('hole_floor', '#9a7046', shade=0.78); box('hole_floor', (6, 6, 0.2), (0, 0, -0.1), floor, bev=0)
    top = cel('rim_top', '#c29a66', shade=0.8)
    for (x, y, sx, sy) in ((0, 30 + R0, 60, 60), (0, -30 - R0, 60, 60), (30 + R0, 0, 60, 2 * R0 + 0.2), (-30 - R0, 0, 60, 2 * R0 + 0.2)):
        box(f'rim{x}{y}', (sx, sy, 0.6), (x, y, RIM - 0.3), top, bev=0)
    rl = lathe('rim_lip', [(R0 - 0.05, RIM), (R0 + 0.2, RIM + 0.12), (R0 + 0.6, RIM)], cel('rim_lip', '#b58a58', shade=0.78), None, n=64); hull(rl, 0.02)
    dirt = cel('dirt', '#a87a4c', shade=0.76); rnd = random.Random(9)
    for i in range(7):   # dirt clods + roots on the floor and walls
        a = rnd.uniform(0, 6.28); r = rnd.uniform(1.3, 1.9)
        c = ball(f'clod{i}', rnd.uniform(0.12, 0.25), (math.cos(a) * r, math.sin(a) * r, 0.02), dirt, None, scale=(1.3, 1.1, 0.6), seg=16); hull(c, 0.01)
    rootm = cel('root', '#5a3c26', shade=0.7)
    for i in range(5):
        a = rnd.uniform(-0.5, 3.6); z = rnd.uniform(1.4, 2.7)
        p0 = (math.cos(a) * R0, math.sin(a) * R0, z); p1 = (math.cos(a) * (R0 - 0.3), math.sin(a) * (R0 - 0.3), z - 0.35)
        tube(f'root{i}', p0, p1, 0.025, 0.008, rootm, None, n=8)
    W['bucket'] = cyl('pail', 0.17, 0.26, (-1.25, -0.6, 0.13), cel('basket', '#b88a4a', shade=0.75), n=20, r2=0.2); hull(W['bucket'], 0.01)
    # the world beyond the rim (seen when the camera looks up): trees + clouds
    rnd = random.Random(5)
    for i, (x, y) in enumerate(((-4, 7), (3, 9), (8, 3), (-8, 2))): tree(f'rtree{i}', (x, y, RIM), 1.2, seed=20 + i)
    sky_dressing(rnd, 40, 70, hills=False)
    return W

PIT_TOP = 2.4; CORR = [c * 3.35 for c in range(-3, 4)]
def build_pit():
    """The excavated army pit: earth partition walls, corridors of soldiers, chariots + horses, rim, the emperor's mound far behind."""
    W = {}; rnd = random.Random(11)
    floor = cel('pit_floor', '#a97d52', shade=0.78); rim = cel('loess', '#c29a66', shade=0.8); wallm = cel('pit_wall', '#b48858', shade=0.76)
    box('pit_floor', (40, 70, 0.2), (0, 18, -0.1), floor, bev=0)
    X0, Y0, Y1 = 11.9, -5.0, 42.0
    for nm, (cx, cy, sx, sy) in dict(L=(-X0 - 40, 18, 80, 300), R=(X0 + 40, 18, 80, 300), F=(0, Y0 - 40, 2 * X0, 80), B=(0, Y1 + 120, 2 * X0, 240)).items():
        box('rim' + nm, (sx, sy, PIT_TOP), (cx, cy, PIT_TOP / 2), rim, bev=0)
    for k in range(6):   # partition walls between the 7 corridors
        x = (CORR[k] + CORR[k + 1]) / 2
        w = box(f'part{k}', (0.8, Y1 - 5.0, 1.35), (x, (Y1 + 5.0) / 2, 0.675), wallm, bev=0.06); hull(w, 0.02)
        for j in range(9):   # timber-beam ends on the wall tops
            b = box(f'beam{k}_{j}', (1.0, 0.25, 0.12), (x, 6 + j * 4.0, 1.4), cel('beam', '#6e4b33', shade=0.72), bev=0.02)
    for x in (-X0 + 0.15, X0 - 0.15):   # outer pit walls, a slightly darker band
        box(f'outer{x}', (0.3, Y1 - Y0, PIT_TOP), (x, (Y0 + Y1) / 2, PIT_TOP / 2), wallm, bev=0)
    box('outerF', (2 * X0, 0.3, PIT_TOP), (0, Y0 + 0.15, PIT_TOP / 2), wallm, bev=0)
    # soldier protos (3 faces/poses), horses, chariot
    V = [dict(moustache='walrus', pose=P_IDLE), dict(moustache='thin', pose=P_HOLD, tilt=0.3), dict(moustache='none', pose=P_REST, lid=0.3)]
    protos = []
    for i, v in enumerate(V):
        fc = dict(CLAY['face'], moustache=v['moustache']); fc.update({k: v[k] for k in ('tilt', 'lid') if k in v})
        spec = dict(CLAY, id=f'clay{i}', mat_suffix='_clay', face=fc)
        protos.append(make_proto(f'soldier_proto{i}', lambda spec=spec, v=v: soldier(f'sp{i}', (0, 0, 0), 0.0, spec, pose=v['pose'])))
    hp = make_proto('horse_proto', lambda: horse('horse')); cp = make_proto('chariot_proto', lambda: chariot('chariot'))
    W['soldiers'] = []      # (instance, base_loc, row_rank) ; rank = order they pop up in shot 03
    def add(x, y, rank):
        e = inst(protos[rnd.randrange(3)], 's', (x, y, 0), math.radians(rnd.uniform(-6, 6)), rnd.uniform(0.95, 1.06))
        W['soldiers'].append((e, Vector((x, y, 0)), rank))
    for r, y in enumerate((-2.2, -1.1, 0.0)):        # vanguard: three cross rows in front
        for j in range(25):
            x = -10.4 + j * 0.866
            if SHOT == '06' and abs(x) < 2.3 and r == 0: continue
            add(x + rnd.uniform(-0.05, 0.05), y + rnd.uniform(-0.05, 0.05), (2 - r, abs(x)))
    W['horses'] = []
    for c in CORR:
        for i in range(29):
            y = 6.0 + i * 1.15
            if c in (CORR[2], CORR[4]) and y < 10.5: continue
            for dx in (-0.78, 0.0, 0.78): add(c + dx + rnd.uniform(-0.04, 0.04), y, (3 + i, abs(c)))
    for c in (CORR[2], CORR[4]):
        for k, dx in enumerate((-0.6, -0.2, 0.2, 0.6)):
            W['horses'].append(inst(hp, 'h', (c + dx * 1.15, 6.4 + 0.1 * (k % 2), 0), 0.0, 0.92))
        inst(cp, 'c', (c, 9.2, 0), 0.0, 1.0)
    # rim dressing: trees and a shed roof edge on the far rim, the mound (emperor's tomb) far behind, hills, clouds
    for i in range(10):
        x = -22 + i * 4.9 + rnd.uniform(-1, 1); tree(f'rimtree{i}', (x, Y1 + 4 + rnd.uniform(0, 6), PIT_TOP), rnd.uniform(1.1, 1.5), seed=40 + i)
    for i in range(6):
        tree(f'sidetree{i}', (rnd.choice((-1, 1)) * rnd.uniform(14, 22), rnd.uniform(-2, 40), PIT_TOP), rnd.uniform(1.0, 1.4), seed=60 + i)
    mound = cel('mound', '#7fa05a', shade=0.78, k=0.2)
    m = lathe('tomb_mound', [(0.0, 34), (22, 33), (40, 26), (62, 8), (72, 0), (0.0, 0.0)], mound, None, loc=(10, 190, PIT_TOP - 0.5), n=4)
    m.rotation_euler = (0, 0, math.radians(45)); hull(m, 0.15)
    for i in range(14):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(5, 38)
        b = ball(f'moundtree{i}', rnd.uniform(2.0, 3.2), (10 + math.cos(a) * r * 0.7, 190 + math.sin(a) * r * 0.7, PIT_TOP + 32 - r * 0.55),
                 cel('leaf', '#6f9e48'), None, scale=(1, 1, 0.9), seg=16)
    sky_dressing(rnd, 120, 170)
    return W

# ===================================================================== NEW SETS (complete-story remake)
EMP = dict(P, id='emp', mat_suffix='_emp', jacket='#1f1b26', jacket_d='#c9a227', scarf='#a8322a', belt='#c9a227', brass='#e3c04a',
           trouser='#1f1b26', boot='#2a1f1a', glove='#e2b48c', skin='#e2b48c', hat='topknot', hat_main='#1b1513', hat_band='#c9a227',
           hat_star=None, badge=None, scale=1.08,
           face=dict(moustache='thin', brow_col=(30, 22, 18, 255), skin=(226, 180, 140), nose_col=(190, 130, 95, 255),
                     nose_hi=(240, 200, 165, 255), blush_col=(222, 116, 96)))
SCI = dict(hybrid.CHARACTERS['asha'], id='sci', mat_suffix='_sci', hat='short', hat_main='#1b1513', hat_band=None, badge=None,
           face=dict(hybrid.CHARACTERS['asha']['face'], glasses=(29, 24, 32, 255)))

def emperor(name, loc, rot_z):
    """Generic cartoon emperor: black robe to the floor, gold trim, mianguan crown (flat board + bead strings), pointed beard."""
    R = hybrid.character(name, loc, rot_z, EMP); hd = R['J']['head']; hp = R['J']['hips']
    robe = cel('robe_emp', EMP['jacket']); gold = cel('gold_emp', '#d9b13a', shade=0.8); bead = cel('bead_emp', '#b8322a', shade=0.8)
    sk = lathe('robe_skirt', [(0.0, 0.06), (0.2, 0.06), (0.24, -0.15), (0.29, -0.42), (0.31, -0.55), (0.0, -0.56)], robe, hp, n=40)
    sk.scale = (1.0, 0.85, 1.0); hull(sk, 0.014)
    hm = lathe('robe_hem', [(0.305, -0.53), (0.322, -0.53), (0.322, -0.49), (0.3, -0.49)], gold, hp, n=40); hm.scale = (1.0, 0.85, 1.0)
    bd = box('crown_board', (0.52, 0.34, 0.03), (0, 0.02, 0.72), robe, hd, bev=0.008); bd.rotation_euler = (math.radians(-6), 0, 0); hull(bd, 0.008)
    bt = box('crown_trim', (0.54, 0.36, 0.012), (0, 0.02, 0.7), gold, hd, bev=0.004); bt.rotation_euler = (math.radians(-6), 0, 0)
    cyl('crown_post', 0.05, 0.14, (0, 0.02, 0.64), gold, hd, n=12)
    for yy, zz in ((-0.17, 0.71), (0.21, 0.73)):
        for i in range(7):
            x = -0.24 + i * 0.08
            for k in range(3): ball(f'bead{yy}{i}{k}', 0.016, (x, yy, zz - 0.05 - 0.045 * k), bead, hd, seg=8)
    br = cel('beard_emp', '#1b1513', shade=0.8)
    b = tube('beard', (0, -0.235, 0.07), (0, -0.25, -0.1), 0.05, 0.008, br, hd, n=12); hull(b, 0.006)
    return R

def elixir(parent):
    g = cel('elixir', '#7fe0b8', shade=0.9, k=0.15); cork = cel('cork', '#8a5a3a', shade=0.75); r = empty('elixir', (0, -0.02, -0.11), (0, 0, 0), parent)
    a = ball('gourd_lo', 0.065, (0, 0, -0.03), g, r); hull(a, 0.006); b = ball('gourd_hi', 0.045, (0, 0, 0.06), g, r); hull(b, 0.006)
    c = cyl('gourd_cork', 0.02, 0.04, (0, 0, 0.115), cork, r, n=10)
    gl = [ball(f'glint{i}', 0.012, (0, 0, -9), cel('glint', '#ffffff', shade=1.0, k=0.05), None, seg=8) for i in range(6)]
    return r, gl

def spear(loc, h=2.3):
    wd = cel('spear_wood', '#6b4a32', shade=0.72); bz = cel('bronze', '#c08a3e', shade=0.8)
    x, y, z = loc; s_ = tube('spear', (x, y, 0.05), (x, y, h), 0.016, 0.016, wd, None, n=8); hull(s_, 0.005)
    t = tube('spear_tip', (x, y, h), (x, y, h + 0.26), 0.04, 0.0, bz, None, n=10); hull(t, 0.005)

def build_palace():
    """Qin Shi Huang's hall: dark stone, red lacquer columns, a stepped dais + throne, black-and-gold banners, a map table."""
    W = {}
    stone = cel('stone', '#4a3f3a', shade=0.78); red = cel('lacquer', '#a8322a', shade=0.74); gold = cel('gold', '#d9b13a', shade=0.8)
    blk = cel('black', '#1f1b26', shade=0.8); wall = cel('hall_wall', '#6e2a22', shade=0.78); carpet = cel('carpet', '#8e2420', shade=0.78)
    box('hall_floor', (40, 40, 0.2), (0, 0, -0.1), stone, bev=0)
    box('carpet', (2.4, 14, 0.02), (0, -4, 0.01), carpet, bev=0)
    for i in range(3):
        st_ = box(f'step{i}', (7 - i * 1.2, 1.2 - 0.0, 0.25), (0, 2.6 + i * 0.5, 0.125 + 0.25 * i), stone if i % 2 == 0 else blk, bev=0.02); hull(st_, 0.012)
    dz = 0.75
    box('dais', (5.0, 2.5, dz), (0, 4.6, dz / 2), blk, bev=0.02)
    seat = box('throne_seat', (1.5, 0.9, 0.5), (0, 4.6, dz + 0.25), gold, bev=0.04); hull(seat, 0.012)
    bk = box('throne_back', (1.9, 0.25, 1.8), (0, 5.05, dz + 0.9), blk, bev=0.04); hull(bk, 0.012)
    bt = box('throne_trim', (2.05, 0.2, 0.18), (0, 5.05, dz + 1.82), gold, bev=0.03); hull(bt, 0.01)
    box('back_wall', (24, 0.5, 9), (0, 7.2, 4.5), wall, bev=0)
    for sx in (1, -1):
        box(f'side_wall{sx}', (0.5, 30, 9), (sx * 11, -6, 4.5), wall, bev=0)
        for j, y in enumerate((-12, -8, -4, 0, 3.8)):
            c = cyl(f'col{sx}{j}', 0.42, 8.5, (sx * 4.2, y, 4.25), red, n=24); hull(c, 0.02)
            cyl(f'colbase{sx}{j}', 0.6, 0.35, (sx * 4.2, y, 0.17), stone, n=24)
        bn = box(f'banner{sx}', (1.4, 0.08, 4.0), (sx * 2.6, 6.85, 4.2), blk, bev=0.01); hull(bn, 0.01)
        box(f'banner_trim{sx}', (1.2, 0.1, 0.12), (sx * 2.6, 6.8, 5.6), gold, bev=0.01)
        box(f'banner_trim2{sx}', (1.2, 0.1, 0.12), (sx * 2.6, 6.8, 2.8), gold, bev=0.01)
        for k in range(2):   # bronze lamp stands
            y = -1.0 - 5 * k; cyl(f'lamp{sx}{k}', 0.06, 1.3, (sx * 2.3, y, 0.65), gold, n=10)
            cyl(f'lampbowl{sx}{k}', 0.22, 0.12, (sx * 2.3, y, 1.32), gold, n=16, r2=0.12)
            ball(f'flame{sx}{k}', 0.1, (sx * 2.3, y, 1.46), cel('flame', '#ffb43a', shade=1.0, k=0.05), None, scale=(1, 1, 1.5), seg=12)
    for i in range(6): box(f'beam{i}', (24, 0.5, 0.6), (0, -14 + i * 4.2, 8.6), red, bev=0.02)
    # map table (E1b): 7 warring states as coloured tiles that all turn Qin black
    tb = box('map_table', (3.4, 2.2, 0.12), (0, -2.2, 0.82), cel('table', '#5a3a26', shade=0.75), bev=0.02); hull(tb, 0.01)
    for sx in (1, -1):
        for sy in (1, -1): cyl(f'tleg{sx}{sy}', 0.07, 0.8, (sx * 1.5, -2.2 + sy * 0.9, 0.4), cel('table', '#5a3a26'), n=10)
    cols = ['#2f6fb0', '#3a9a5a', '#d08a2a', '#8a4fb0', '#c8b23a', '#2fa8a8', '#1f1b26']
    tiles = [(-1.05, 0.45, 1.0, 0.9), (0.05, 0.55, 1.1, 0.7), (1.05, 0.4, 0.9, 1.0), (-1.1, -0.45, 0.9, 0.85),
             (0.0, -0.3, 1.0, 0.8), (1.0, -0.5, 1.0, 0.8), (-0.1, 0.0, 0.0, 0.0)]
    W['tiles'] = []
    for i, (x, y, sx_, sy_) in enumerate(tiles[:6]):
        m = cel(f'state{i}', cols[i], shade=0.82)
        t = box(f'state{i}', (sx_ - 0.04, sy_ - 0.04, 0.06), (x, -2.2 + y, 0.91), m, bev=0.01); hull(t, 0.006)
        W['tiles'].append((t, m))
    return W

def mound_obj(name, loc, s=1.0, mat=None):
    mat = mat or cel('mound', '#7fa05a', shade=0.78, k=0.2)
    m = lathe(name, [(0.0, 34 * s), (22 * s, 33 * s), (40 * s, 26 * s), (62 * s, 8 * s), (72 * s, 0), (0.0, 0.0)], mat, None, loc=loc, n=4)
    m.rotation_euler = (0, 0, math.radians(45)); hull(m, 0.1 * s); return m

def build_hill():
    """Outside the tomb: wheat field, a path, and the huge flat-topped mound (Mount Li ridge behind)."""
    W = {}; rnd = random.Random(21)
    soil = cel('loess', '#c29a66', shade=0.8); grass = cel('grass', '#8fae5a', shade=0.78); path = cel('path', '#d1b07c', shade=0.8)
    box('ground', (400, 400, 1.0), (0, 0, -0.5), grass, bev=0)
    box('path', (2.2, 120, 0.02), (0.6, 50, 0.01), path, bev=0)
    box('dig_patch', (2.4, 2.0, 0.02), (0, 0.2, 0.012), soil, bev=0)
    mound_obj('tomb_hill', (0, 95, -1.0), 0.9)
    for i in range(30):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(4, 34)
        ball(f'hilltree{i}', rnd.uniform(1.8, 2.8), (math.cos(a) * r * 0.7, 95 + math.sin(a) * r * 0.7, 28 - r * 0.5),
             cel('leaf', '#6f9e48'), None, scale=(1, 1, 0.9), seg=16)
    def clump():
        g = cel('wheat', '#86b04c', shade=0.74); g2 = cel('wheat2', '#a2c25a', shade=0.76); r = empty('clump')
        for k, (x, y, h) in enumerate(((0, 0, 0.42), (0.09, 0.05, 0.34), (-0.08, 0.06, 0.37))):
            cyl(f'blade{k}', 0.05, h, (x, y, h / 2), g if k % 2 else g2, r, n=6, r2=0.0)
    cw = make_proto('wheat_proto', clump)
    for y in [-6 + 0.9 * i for i in range(36)]:
        for x in [-22 + 0.6 * j for j in range(74)]:
            if abs(x - 0.6) < 2.2 or (abs(x) < 2.4 and abs(y) < 2.0) or rnd.random() < 0.15: continue
            inst(cw, 'w', (x + rnd.uniform(-0.1, 0.1), y + rnd.uniform(-0.1, 0.1), 0), rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.2))
    for i, (x, y, s_) in enumerate(((-6, 8, 1.1), (7, 12, 1.2), (-12, 22, 1.3), (14, 26, 1.2), (-4, 40, 1.4), (18, 45, 1.3))):
        tree(f'tree{i}', (x, y, 0), s_, seed=70 + i)
    sky_dressing(rnd, 140, 190)
    return W

def build_tomb():
    """Imagined tomb interior after Sima Qian: dark hall, model hills, rivers of mercury flowing to a 'sea', the coffin on a platform,
    crossbows on the side walls aimed at the door. Open above (cel look is self-lit), cameras keep the sky out of frame."""
    W = {}; rnd = random.Random(31)
    floor = cel('tomb_floor', '#3c3646', shade=0.85, k=0.15); wall = cel('tomb_wall', '#54485a', shade=0.85, k=0.15)
    merc = cel('mercury', '#e4ebf3', shade=0.92, k=0.12); merc2 = cel('mercury2', '#b9c4d1', shade=0.9, k=0.12)
    bz = cel('bronze', '#c08a3e', shade=0.8); hillm = cel('model_hill', '#5c5a3c', shade=0.8); hillm2 = cel('model_hill2', '#6e6a46', shade=0.8)
    box('tomb_floor', (30, 50, 0.2), (0, 10, -0.1), floor, bev=0)
    for sx in (1, -1): box(f'twall{sx}', (0.6, 50, 4.2), (sx * 7.5, 10, 2.1), wall, bev=0)
    box('twall_back', (16, 0.6, 4.2), (0, 26, 2.1), wall, bev=0)
    box('twall_front', (5.0, 0.6, 4.2), (-5.0, -6, 2.1), wall, bev=0); box('twall_front2', (5.0, 0.6, 4.2), (5.0, -6, 2.1), wall, bev=0)
    box('door_lintel', (5.0, 0.6, 1.2), (0, -6, 3.6), wall, bev=0)
    box('ceiling', (16, 34, 0.3), (0, 10, 4.35), cel('tomb_ceiling', '#1c1830', shade=0.9, k=0.1), bev=0)
    for i in range(40): ball(f'star{i}', 0.05, (rnd.uniform(-7, 7), rnd.uniform(-5, 25), 4.18), cel('pearl', '#f4f0e0', shade=1.0, k=0.05), None, seg=8)
    # rivers: winding ribbons (polylines) that flow to a 'sea' pool at the front
    W['rivers'] = []
    for k, x0 in enumerate((-4.5, -1.6, 1.8, 4.6)):
        pts = [Vector((x0 + 0.7 * math.sin(i * 0.55 + k), 22 - i * 1.6, 0.012)) for i in range(12)]
        pts[-1] = Vector((x0 * 0.45, 3.0, 0.012))
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]; d = b - a; c = (a + b) / 2
            r_ = box(f'river{k}_{i}', (0.42, d.length + 0.18, 0.02), c, merc if i % 2 else merc2, bev=0)
            r_.rotation_euler = (0, 0, math.atan2(-d.x, d.y))
        W['rivers'].append(pts)
    sea = ball('sea', 3.2, (0, 1.4, 0.0), merc, None, scale=(1.4, 0.7, 0.012), seg=32)
    for i in range(14):   # model hills between the rivers
        x = rnd.choice((-3.1, -0.1, 3.2)) + rnd.uniform(-0.5, 0.5); y = rnd.uniform(6, 21)
        h = cyl(f'mhill{i}', rnd.uniform(0.45, 0.8), rnd.uniform(0.5, 1.1), (x, y, 0.3), hillm if i % 2 else hillm2, n=10, r2=0.05); hull(h, 0.01)
    W['sparks'] = [ball(f'spark{i}', 0.05, (0, 0, -9), cel('spark', '#ffffff', shade=1.0, k=0.05), None, seg=8) for i in range(28)]
    # platform + coffin
    pl = box('platform', (5.0, 4.0, 0.7), (0, 16, 0.35), cel('plat', '#3e3540', shade=0.85), bev=0.03); hull(pl, 0.015)
    cf = box('coffin', (1.3, 2.6, 0.9), (0, 16, 1.15), cel('coffin', '#7a1f1c', shade=0.8), bev=0.06); hull(cf, 0.012)
    lid = box('coffin_lid', (1.45, 2.75, 0.14), (0, 16, 1.65), cel('coffin_lid', '#1f1b26', shade=0.8), bev=0.04); hull(lid, 0.01)
    for sy in (-1, 1): box(f'coffin_trim{sy}', (1.5, 0.1, 0.1), (0, 16 + sy * 1.2, 1.72), bz, bev=0.01)
    for sx in (1, -1):   # lamps
        for y in (4, 12, 20):
            cyl(f'tlamp{sx}{y}', 0.05, 1.1, (sx * 6.3, y, 0.55), bz, n=8)
            ball(f'tflame{sx}{y}', 0.12, (sx * 6.3, y, 1.25), cel('flame', '#ffb43a', shade=1.0, k=0.05), None, scale=(1, 1, 1.5), seg=12)
    # crossbows on stands along both side walls, aimed at the door (-Y)
    wd = cel('xbow_wood', '#9a6a40', shade=0.8); strg = cel('xbow_string', '#e8dcc0', shade=0.9)
    W['xbows'] = []
    for sx in (1, -1):
        for j, y in enumerate((-3.6, -1.6, 0.4, 2.4)):
            x = sx * 6.6; root = empty(f'xbow{sx}{j}', (x, y, 1.35), (0, 0, math.radians(-sx * 12)))
            cyl(f'xpost{sx}{j}', 0.05, 1.3, (x, y, 0.65), wd, n=8)
            st_ = box('stock', (0.11, 0.9, 0.1), (0, 0.1, 0), wd, root, bev=0.01); hull(st_, 0.005)
            for s2 in (1, -1):
                arm = tube('arm', (0, -0.3, 0), (s2 * 0.46, -0.1, 0), 0.035, 0.02, bz, root, n=8); hull(arm, 0.004)
                tube('string', (s2 * 0.46, -0.1, 0), (0, 0.06, 0.02), 0.006, 0.006, strg, root, n=6)
            ar = empty('arrow', (0, -0.1, 0.05), (0, 0, 0), root)
            tube('arrow_shaft', (0, 0.15, 0), (0, -0.5, 0), 0.02, 0.02, wd, ar, n=6); tube('arrow_tip', (0, -0.5, 0), (0, -0.66, 0), 0.045, 0.0, bz, ar, n=8)
            W['xbows'].append((root, ar))
    return W

# ===================================================================== CAST PER SET
def build_cast(W):
    C = {}
    if SET == 'field':
        C['wang'] = hybrid.character('wang', (0.0, 0.0, -0.72), math.radians(-40), WANG)
        C['shovel'] = shovel(None)
        C['li'] = hybrid.character('li', (-1.25, 1.0, 0.0), math.radians(-20), LI)
        C['clods'] = [ball(f'clod{i}', 0.07, (0, 0, -9), cel('dirt', '#a87a4c'), None, scale=(1.2, 1, 0.8), seg=12) for i in range(8)]
        for c in C['clods']: hull(c, 0.008)
    elif SET == 'hole':
        C['wang'] = hybrid.character('wang', (-1.0, 1.0, 0.0) if SHOT == '02' else (0.5, 0.05, 0.0), math.radians(40 if SHOT == '02' else -35), WANG)
        if SHOT == '02': C['shovel'] = shovel(None)
        C['li'] = hybrid.character('li', (-0.35, 2.42, 3.0), math.radians(0), LI)
        if SHOT == '02':
            C['sol'] = soldier('buried', (-0.45, 0.35, -1.22), math.radians(20), CLAY, P_IDLE, lid=0.4)
            d = cel('dirt', '#a87a4c'); m = ball('burial_mound', 0.45, (-0.45, 0.35, -0.02), d, None, scale=(1.3, 1.2, 0.35), seg=24); hull(m, 0.012)
            C['dust'] = [ball(f'dust{i}', 0.06, (0, 0, -9), cel('dust', '#d9c29a', shade=0.85, k=0.2), None, seg=12) for i in range(10)]
        elif SHOT == '02b':
            C['sol'] = soldier('sol', (-0.4, 0.35, 0.0), math.radians(20), CLAY, P_IDLE, lid=0.4)
        else:
            C['sol'] = soldier('painted', (-0.4, 0.35, 0.0), math.radians(20), PAINT, P_HOLD, armor_cols=ARMOR_PAINT, lid=0.4)
            C['mats'] = []
            for mt in bpy.data.materials:
                if not mt.name.endswith('_paint') and '_paint_' not in mt.name: continue
                key = next((k for k in sorted(PAINT_TO_CLAY, key=len, reverse=True) if mt.name.startswith(k)), None)
                node = next((n for n in mt.node_tree.nodes if n.type == 'RGB'), None) if mt.node_tree else None
                if key and node: C['mats'].append((node, Vector(node.outputs[0].default_value[:3]), Vector(rgb(PAINT_TO_CLAY[key])[:3])))
            rnd = random.Random(3); C['flakes'] = []
            cols = [PAINT['jacket'], PAINT['jacket_d'], PAINT['trouser'], PAINT['scarf'], PAINT['skin'], '#d9a441']
            for i in range(46):
                f = box(f'flake{i}', (0.035, 0.035, 0.006), (0, 0, -9), cel(f'flake{i % 6}', cols[i % 6], shade=0.8), bev=0)
                z0 = rnd.uniform(0.3, 1.6); a = rnd.uniform(-1.2, 1.2); r = 0.22 if z0 < 1.15 else 0.27
                C['flakes'].append((f, dict(p=Vector((-0.4 + r * math.sin(a), 0.35 - r * math.cos(a), z0)), t0=rnd.uniform(1.9, 4.3),
                                            v=Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.5, -0.1), rnd.uniform(0.0, 0.4))),
                                            spin=(rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-9, 9)))))
    elif SET == 'pit':
        if SHOT in ('01b', '08'):
            C['wang'] = hybrid.character('wang', (-0.4, -5.75, PIT_TOP), math.radians(180 if SHOT == '01b' else 10), WANG)
            C['li'] = hybrid.character('li', (0.45, -5.85, PIT_TOP), math.radians(180 if SHOT == '01b' else -12), LI)
        elif SHOT == '03':
            C['wang'] = hybrid.character('wang', (1.4, -2.9, 0.0), math.radians(-30), WANG)
        elif SHOT == '06':
            rnd = random.Random(2); C['faces'] = []
            FV = [dict(moustache='walrus', lid=0.4), dict(moustache='thin', lid=0.25, tilt=0.4), dict(moustache='none', lid=0.45, asym=0.5),
                  dict(moustache='walrus', lid=0.15, tilt=-0.3, mouth='smile'), dict(moustache='thin', lid=0.5, brow=-0.03)]
            for i, fv in enumerate(FV):
                fc = dict(CLAY['face'], **fv); spec = dict(CLAY, id=f'face{i}', mat_suffix='_clay', face=fc, scale=(0.97, 1.03, 0.99, 1.05, 1.0)[i])
                pz = (P_HOLD, P_IDLE, P_HOLD, P_REST, P_HOLD)[i]
                C['faces'].append(soldier(f'face{i}', (-1.8 + i * 0.9, -2.2, 0.0), math.radians(rnd.uniform(-5, 5)), spec, pz))
                if pz is P_HOLD:
                    bpy.context.view_layer.update(); wp = C['faces'][-1]['J']['wrist.R'].matrix_world.translation
                    spear((wp.x, wp.y - 0.02, 0))
    elif SET == 'palace':
        if SHOT == 'E1b':
            C['emp'] = emperor('emp', (0.0, -0.75, 0.0), math.radians(180 + 180))
        else:
            C['emp'] = emperor('emp', (0.0, 3.6, 0.75), 0.0)
            if SHOT == 'E2': C['gourd'], C['glints'] = elixir(C['emp']['J']['wrist.R'])
    elif SET == 'hill' and SHOT == 'S1':
        C['sci'] = hybrid.character('sci', (0.0, 0.0, 0.0), math.radians(-25), SCI)
        mt = cel('probe', '#9aa3ad', shade=0.75); C['probe'] = tube('probe', (-0.55, -0.35, 0.75), (-0.55, -0.35, -0.3), 0.022, 0.022, mt, None, n=10)
        box('probe_head', (0.12, 0.12, 0.1), (-0.55, -0.35, 0.78), cel('meter', '#f2c230', shade=0.8), None, bev=0.01)
        dev = cel('meter', '#f2c230', shade=0.8); scr = cel('screen', '#203028', shade=0.95, k=0.1)
        bpy.context.view_layer.update()
        m = empty('meter', (0, -0.03, -0.1), (0, 0, 0), C['sci']['J']['wrist.L'])
        b = box('meter_body', (0.16, 0.05, 0.24), (0, 0, 0), dev, m, bev=0.015); hull(b, 0.006)
        box('meter_screen', (0.12, 0.012, 0.11), (0, -0.026, 0.04), scr, m, bev=0.004)
        C['bars'] = []
        for i in range(4):
            bm_ = cel(f'bar{i}', ('#4cd964', '#c8d94c', '#f2a03a', '#e8402f')[i], shade=1.0, k=0.05)
            o = box(f'meter_bar{i}', (0.02, 0.006, 0.08), (-0.042 + i * 0.028, -0.034, 0.0), bm_, m, bev=0); C['bars'].append(o)
    return C

# ===================================================================== ACTING (t = seconds into the shot)
def dig_cycle(R, t, period=0.62, ph=0.0):
    u = ((t + ph) % period) / period; k = 0.5 - 0.5 * math.cos(u * math.tau)
    return hybrid.blend(P_DIG_UP, P_DIG_DN, k), u

def act(C, W, t):
    if SHOT == '01':
        w, l = C['wang'], C['li']; Pd, u = dig_cycle(w, t)
        put(w, Pd, ('fist', 'fist'), expr='happy' if t < 0.9 else 'talking', mouth=None if t < 0.9 else talk(t, 7), blink=1.0 if 0.5 < t < 0.57 else 0.0)
        # clods thrown out on each up-stroke
        for i, c in enumerate(C['clods']):
            born = 0.25 + (i // 3) * 0.62 + 0.03 * (i % 3); v = t - born
            if v < 0 or v > 0.75: c.location = (0, 0, -9); continue
            dirx = (-1.0 + 0.4 * (i % 3), 0.3 + 0.2 * (i % 2))
            c.location = (0.2 + dirx[0] * 2.1 * v, -0.2 + dirx[1] * v, 0.6 + 3.2 * v - 4.9 * v * v)
        Pl = dict(P_IDLE, **{'shoulder.L': (-70, 0, -20), 'elbow.L': (-40 - 20 * math.sin(t * 9), 0, 0), 'shoulder.R': (-70, 0, 20),
                             'elbow.R': (-40 + 20 * math.sin(t * 9), 0, 0), 'spine': (-6, 0, 0)})
        put(l, Pl, ('fist', 'fist'), expr='smiling', gaze=(-0.4, -0.3), blink=1.0 if 1.2 < t < 1.27 else 0.0)
        k = 0.5 - 0.5 * math.cos(((t % 0.62) / 0.62) * math.tau)
        aim_shovel(C['shovel'], w, Vector((0.15, -0.35, -0.6 - 0.35 * k)))
        W['basket'].location.z = 0.2 + 0.35 * seg(t, 0.0, DUR); W['rope'].scale.z = 1.0 - 0.25 * seg(t, 0.0, DUR)
    elif SHOT == '01b':
        w, l = C['wang'], C['li']
        if t < 0.35: put(l, P_IDLE, ('fist', 'fist'), expr='neutral', gaze=(0, -0.6)); put(w, P_IDLE, ('fist', 'fist'), expr='neutral', gaze=(0, -0.6))
        else:
            k = seg(t, 0.35, 0.55)
            put(l, hybrid.blend(P_IDLE, P_CHEEKS, k), ('open', 'open'), expr='surprised', mouth='O', gaze=(0, -0.5))
            put(w, hybrid.blend(P_IDLE, P_SHOCK, seg(t, 0.45, 0.65)), ('open', 'open'), expr='surprised', mouth='shout' if t < 1.2 else 'O', gaze=(0.2, -0.6))
            w['root'].location.z = PIT_TOP + 0.12 * math.sin(math.pi * seg(t, 0.45, 0.8))
    elif SHOT == '02':
        w, l, s = C['wang'], C['li'], C['sol']
        HIT = 1.45
        if t < HIT - 0.2:
            Pd, u = dig_cycle(w, t, 0.7); put(w, Pd, ('fist', 'fist'), expr='neutral' if t < 1.6 else 'talking', mouth=None if t < 1.6 else talk(t, 6),
                                              blink=1.0 if 1.1 < t < 1.17 else 0.0, gaze=(-0.3, -0.5))
        elif t < HIT + 0.15:   # last big stroke -> CLINK
            k = seg(t, HIT - 0.2, HIT); put(w, hybrid.blend(P_DIG_UP, P_DIG_DN, k), ('fist', 'fist'), expr='neutral', gaze=(-0.3, -0.6))
        elif t < HIT + 0.55:   # freeze, eyes pop
            sh = wobble(t, 60, 2.5) * (1 - seg(t, HIT + 0.15, HIT + 0.45))
            Pz = dict(P_DIG_DN); Pz['spine'] = (-30 + sh, 0, 0)
            put(w, Pz, ('fist', 'fist'), expr='surprised', mouth='O', gaze=(-0.4, -0.7))
        else:                  # drops the spade, crouches, stares at the clay face
            k = seg(t, HIT + 0.55, HIT + 0.95); put(w, hybrid.blend(P_DIG_DN, P_CROUCH, k), ('open', 'open'), expr='surprised', mouth='O' if t < HIT + 1.2 else 'grit',
                                                     gaze=(-0.4, -0.6))
            w['root'].location.z = -0.05 * k
        sv = C.get('shovel')
        if t <= HIT + 0.55:
            if t < HIT - 0.2: kk = 0.5 - 0.5 * math.cos((((t) % 0.7) / 0.7) * math.tau)
            else: kk = seg(t, HIT - 0.2, HIT)
            aim_shovel(sv, w, Vector((-0.55, 0.45, 0.35 - 0.3 * kk)) if t < HIT - 0.2 else Vector((-0.5, 0.42, 0.45 - 0.3 * kk)))
        else:     # the spade falls to the floor beside him
            k = seg(t, HIT + 0.55, HIT + 0.85); sv.scale = (1, 1, 1)
            sv.location = Vector((-1.3, 0.45, 0.03 + 1.2 * (1 - k))); sv.rotation_euler = (math.radians(90), 0, math.radians(30))
        # dust puff at the hit
        for i, d in enumerate(C['dust']):
            v = t - HIT - 0.02 * i
            if v < 0 or v > 0.6: d.location = (0, 0, -9); continue
            a = i * 0.63; r = 0.15 + 0.5 * ease(v / 0.9)
            d.location = (-0.45 + math.cos(a) * r, 0.35 + math.sin(a) * r * 0.6, 0.05 + 0.35 * v); sc_ = 0.5 + 0.9 * ease(v / 0.3) * (1 - ease((v - 0.3) / 0.3))
            d.scale = (sc_,) * 3
        s['root'].location.z = -1.22 + 0.06 * seg(t, HIT + 0.9, HIT + 1.4)      # head rises a touch as the dirt is brushed off
        put(s, P_IDLE, ('fist', 'fist'), lid=0.4)
        # Li peeks over the rim from 0.6 s, gasps at the clink
        ky = seg(t, 0.5, 1.1); l['root'].location = (-0.35, 2.42, 3.0 - 0.0 * ky)
        put(l, hybrid.blend(P_IDLE, P_LEAN, ky), ('open', 'open'), expr='smiling' if t < HIT else 'surprised', mouth=None if t < HIT else 'O', gaze=(0.2, -0.9))
    elif SHOT == '02b':
        w, l, s = C['wang'], C['li'], C['sol']
        k = seg(t, 0.1, 0.45); Pm = hybrid.blend(P_IDLE, P_MEASURE, k)
        put(w, Pm, ('fist', 'open'), expr='surprised' if t < 0.7 else 'happy', mouth='O' if t < 0.7 else 'grin', gaze=(-0.9, 0.3))
        put(s, P_IDLE, ('fist', 'fist'), lid=0.4)
        put(l, P_LEAN, ('open', 'open'), expr='surprised', mouth='O', gaze=(0.1, -0.9))
    elif SHOT == '07':
        w, l, s = C['wang'], C['li'], C['sol']
        p = seg(t, 1.6, 4.6)    # paint -> clay
        for node, a, b in C['mats']: node.outputs[0].default_value = tuple(a.lerp(b, p)) + (1.0,)
        for f, q in C['flakes']:
            u = t - q['t0']
            if u < 0 or u > 1.4: f.location = (0, 0, -9); continue
            pz = q['p'] + q['v'] * u + Vector((0, 0, -4.0 * u * u))
            if pz.z < 0.01: pz.z = 0.01; f.rotation_euler = (0, 0, q['spin'][2])
            else: f.rotation_euler = tuple(x_ * u for x_ in q['spin'])
            f.location = pz
        if t < 1.5:   put(w, hybrid.blend(P_IDLE, P_POINT, seg(t, 0.1, 0.4)), ('fist', 'open'), expr='happy', mouth='grin' if t < 0.5 else talk(t, 7), gaze=(-0.8, 0.2))
        elif t < 2.6: put(w, P_POINT, ('fist', 'open'), expr='confused', gaze=(-0.8, 0.1))
        elif t < 3.6: put(w, hybrid.blend(P_POINT, P_CHEEKS, seg(t, 2.6, 2.85)), ('open', 'open'), expr='surprised', mouth='O', gaze=(-0.7, 0.0))
        else:         put(w, hybrid.blend(P_CHEEKS, P_FACEPALM, seg(t, 3.6, 3.9)), ('fist', 'open'), expr='confused', blink=1.0 if t > 3.9 else 0.0)
        put(s, P_HOLD, ('fist', 'fist'), lid=0.4)
        put(l, P_LEAN, ('open', 'open'), expr='happy' if t < 2.4 else 'surprised', mouth=None if t < 2.4 else 'O', gaze=(0.1, -0.9))
    elif SHOT == '03':
        w = C['wang']; waves = [(0.1, 0.9), (1.15, 2.1)]
        for e, base, rank in W['soldiers']:
            r0, dx = rank
            if r0 <= 2: t0 = 0.12 + (2 - r0) * 0.22 + dx * 0.012
            else: t0 = 1.2 + (r0 - 3) * 0.03 + dx * 0.01
            e.location.z = -2.1 + 2.1 * back((t - t0) / 0.28)
        for e in W['horses']: e.location.z = -2.3 + 2.3 * back((t - 1.25) / 0.3)
        if t < 0.15: put(w, P_IDLE, ('fist', 'fist'), expr='neutral', gaze=(0.0, 0.0))
        elif t < 1.1: put(w, hybrid.blend(P_IDLE, P_SHOCK, seg(t, 0.15, 0.35)), ('open', 'open'), expr='surprised', mouth='O', gaze=(-0.6, 0.2))
        else:
            put(w, hybrid.blend(P_SHOCK, P_CHEEKS, seg(t, 1.15, 1.35)), ('open', 'open'), expr='surprised', mouth='shout', gaze=(-0.4, 0.4))
            w['root'].location.z = 0.2 * abs(math.sin(math.pi * seg(t, 1.15, 1.55)))
        w['root'].rotation_euler.z = math.radians(-30 + 40 * seg(t, 1.1, 1.6))
    elif SHOT == 'E1':      # the emperor rises from the throne and strikes a proud pose
        e = C['emp']
        P_PROUD = {'spine': (6, 0, 0), 'shoulder.L': (-20, 0, 35), 'elbow.L': (-100, 0, 0), 'shoulder.R': (-20, 0, -35), 'elbow.R': (-100, 0, 0)}
        k = seg(t, 1.2, 1.7)
        put(e, hybrid.blend(P_IDLE, P_PROUD, k), ('fist', 'fist'), expr='neutral' if t < 1.2 else 'smiling', gaze=(0, 0) if t < 1.2 else (0.1, 0.1),
            blink=1.0 if 0.6 < t < 0.67 else 0.0, mouth=None if t < 2.2 else 'smile')
        e['root'].location.z = 0.75 + 0.04 * math.sin(math.pi * seg(t, 1.2, 1.6))
    elif SHOT == 'E1b':     # warring states on the map turn Qin black one by one; the emperor slams a fist
        e = C['emp']; blk = Vector(rgb('#1f1b26')[:3])
        for i, (tile, m) in enumerate(W['tiles']):
            node = next(n for n in m.node_tree.nodes if n.type == 'RGB')
            if 'c0' not in tile: tile['c0'] = list(node.outputs[0].default_value[:3])
            k = seg(t, 1.0 + i * 0.45, 1.25 + i * 0.45); c0 = Vector(tile['c0'])
            node.outputs[0].default_value = tuple(c0.lerp(blk, k)) + (1.0,)
            tile.location.z = 0.91 + 0.08 * math.sin(math.pi * k)
        if t < 3.9:
            put(e, hybrid.blend(P_IDLE, P_POINT, seg(t, 0.4, 0.8)), ('fist', 'open'), expr='smiling', gaze=(0.0, -0.8), mouth=None if t < 1.0 else 'smile')
        else:
            P_SLAM = {'spine': (-15, 0, 0), 'shoulder.R': (-60, 0, -10), 'elbow.R': (-30, 0, 0), 'shoulder.L': (-6, 0, 12), 'elbow.L': (-20, 0, 0)}
            put(e, hybrid.blend(P_POINT, P_SLAM, seg(t, 3.9, 4.1)), ('fist', 'fist'), expr='happy', mouth='grin', gaze=(0.0, 0.3))
    elif SHOT == 'E2':      # holds up the glowing gourd, studies it, sips, hopeful
        e = C['emp']
        P_LOOK = {'shoulder.R': (-95, 0, -20), 'elbow.R': (-70, 0, 0), 'shoulder.L': (-6, 0, 12), 'elbow.L': (-20, 0, 0), 'neck': (8, 0, 0)}
        P_SIP = {'shoulder.R': (-105, 0, 25), 'elbow.R': (-135, 0, 0), 'shoulder.L': (-6, 0, 12), 'elbow.L': (-20, 0, 0), 'neck': (14, 0, 0)}
        if t < 2.6: put(e, hybrid.blend(P_IDLE, P_LOOK, seg(t, 0.2, 0.7)), ('open', 'fist'), expr='confused' if t < 1.4 else 'neutral', gaze=(-0.4, 0.5),
                        blink=1.0 if 1.5 < t < 1.57 else 0.0)
        elif t < 3.9: put(e, hybrid.blend(P_LOOK, P_SIP, seg(t, 2.6, 3.0)), ('open', 'fist'), expr='neutral', blink=1.0, mouth='O')
        else: put(e, hybrid.blend(P_SIP, P_LOOK, seg(t, 3.9, 4.3)), ('open', 'fist'), expr='happy', mouth='grin', gaze=(0.0, 0.3))
        bpy.context.view_layer.update(); gp = C['gourd'].matrix_world.translation
        for i, g in enumerate(C['glints']):
            ph = (t * 0.8 + i / 6) % 1.0; a = i * 1.05 + t
            g.location = gp + Vector((0.12 * math.cos(a), 0.12 * math.sin(a) - 0.05, 0.05 + 0.35 * ph)); g.scale = (1 - ph,) * 3
    elif SHOT in ('T1', 'T1b'):
        for i, sp_ in enumerate(W['sparks']):   # glints flowing down the mercury rivers
            pts = W['rivers'][i % 4]; u = ((t * 0.18 + i * 0.137) % 1.0) * (len(pts) - 1); j = int(u); f_ = u - j
            sp_.location = pts[j].lerp(pts[min(j + 1, len(pts) - 1)], f_) + Vector((0.1 * math.sin(i * 2.1), 0, 0.03))
        if SHOT == 'T1b':   # one crossbow fires at the end
            root, ar = W['xbows'][1]
            k = max(0.0, t - 2.55); ar.location = (0, -0.1 - 9.0 * k, 0.05)
    elif SHOT == 'S1':
        c = C['sci']
        P_READ = {'shoulder.L': (-50, 0, 5), 'elbow.L': (-85, 0, 0), 'shoulder.R': (-6, 0, -12), 'elbow.R': (-20, 0, 0)}
        P_WOW = dict(P_READ, **{'shoulder.R': (-80, 0, -30), 'elbow.R': (-20, 0, 0), 'spine': (5, 0, 0)})
        put(c, hybrid.blend(P_READ, P_WOW, seg(t, 3.0, 3.4)), ('fist', 'open'), expr='neutral' if t < 2.8 else 'surprised',
            mouth=None if t < 2.8 else 'O', gaze=(0.4, 0.1), blink=1.0 if 1.0 < t < 1.07 else 0.0)
        lvl = seg(t, 1.4, 3.0) * 4
        for i, b in enumerate(C['bars']): b.scale.z = 0.05 if lvl < i + 0.2 else 1.0
    elif SHOT == '08':
        w, l = C['wang'], C['li']; sw = 25 * math.sin(t * 9)
        put(w, dict(P_WAVE, **{'shoulder.R': (-160, 0, -25 + sw)}), ('fist', 'open'), expr='happy', mouth='grin' if t < 1.2 else 'smile', blink=1.0 if 1.8 < t < 1.87 else 0.0)
        Pl = dict(P_WAVE); Pl = {('shoulder.L' if k_ == 'shoulder.R' else 'elbow.L' if k_ == 'elbow.R' else k_): v for k_, v in Pl.items()}
        Pl['shoulder.L'] = (-160, 0, 25 - sw); Pl['shoulder.R'] = (-6, 0, -12); Pl['elbow.R'] = (-20, 0, 0)
        put(l, Pl, ('open', 'fist'), **(dict(expr='happy', wink='L') if 1.0 < t < 1.5 else dict(expr='happy', mouth='grin')))

# ===================================================================== CAMERAS
CAM = None
def camera(t):
    def put_cam(p, lk, lens, fstop=None, focus=None, ink=1.0):
        global CAM
        if CAM is None: CAM = look.camera(p, lk, lens=lens)
        look.aim(CAM, p, lk); CAM.data.lens = lens
        if fstop: CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = fstop; CAM.data.dof.focus_distance = focus
        else: CAM.data.dof.use_dof = False
        hybrid.set_ink_scale(ink)
    V = Vector; u = seg(t, 0, DUR)
    if SHOT == '01':
        put_cam(V((2.6, -3.6, 1.0)).lerp(V((2.2, -3.0, 0.95)), u), V((-0.2, 0.4, 0.75)), 28, 4.0, 3.8, ink=1.05)
    elif SHOT == '01b':     # their faces, then swing up and over the army
        k = seg(t, 0.55, 1.9)
        p = V((0.5, -2.4, 3.85)).lerp(V((0.2, -8.6, 9.2)), k); lk = V((0.0, -5.8, 3.55)).lerp(V((0.0, 14.0, 0.0)), ease(min(1, k * 1.25)))
        put_cam(p, lk, 30 - 6 * k, ink=1.0 + 0.4 * k)
    elif SHOT == '02':
        put_cam(V((0.9, -1.25, 1.35)).lerp(V((0.75, -1.1, 1.2)), u), V((-0.7, 0.7, 1.0)).lerp(V((-0.6, 0.55, 0.75)), seg(t, 2.6, 4.0)), 24, ink=0.95)
    elif SHOT == '02b':
        put_cam(V((0.6, -1.7, 1.05)).lerp(V((0.5, -1.55, 1.05)), u), V((0.05, 0.4, 1.1)), 22, ink=0.95)
    elif SHOT == '07':
        put_cam(V((1.25, -1.6, 1.15)).lerp(V((1.05, -1.45, 1.1)), u), V((-0.1, 0.4, 1.1)), 19, ink=0.95)
    elif SHOT == '03':
        put_cam(V((2.7, -4.5, 1.45)).lerp(V((2.5, -4.75, 1.75)), u), V((-0.8, 4.0, 1.0)), 22, ink=1.1)
    elif SHOT == '04':
        put_cam(V((-9.5, -11.0, 6.8)).lerp(V((-6.5, -9.5, 9.0)), u), V((0.5, 15.0, -0.5)), 22, ink=1.5)
    elif SHOT == '05':
        cp = V((2.4, -5.2, 1.5)).lerp(V((2.1, -4.4, 1.6)), u); y81 = -5.2 + 0.8 * seg(82 / FPS, 0, DUR)
        cp.y = max(cp.y, y81)       # hold until the camera is inside the pit's front wall (frames 0-81 were inside it)
        put_cam(cp, V((1.0, 60.0, 7.0)), 24, ink=1.2)
    elif SHOT == '06':
        x = -1.85 + 3.7 * seg(t, 0.0, DUR)
        put_cam(V((x + 0.3, -3.75, 1.5)), V((x - 0.05, -2.2, 1.42)), 36, 2.8, 1.45, ink=0.8)
    elif SHOT == 'E1':
        put_cam(V((0.0, -2.6, 2.1)).lerp(V((0.0, -0.2, 2.2)), u), V((0.0, 3.6, 2.0)), 32 + 6 * u, ink=1.0)
    elif SHOT == 'E1b':
        put_cam(V((0.9, -4.6, 2.45)).lerp(V((0.75, -4.3, 2.35)), u), V((0.0, -1.3, 1.3)), 26, ink=1.0)
    elif SHOT == 'E2':
        put_cam(V((0.5, 0.9, 2.15)).lerp(V((0.35, 1.35, 2.15)), u), V((0.0, 3.6, 2.0)), 34, 3.2, 2.5, ink=0.95)
    elif SHOT == 'M1':      # over the army, the camera turns towards the far mound
        k = seg(t, 0.2, DUR)
        put_cam(V((-3.0, -9.0, 6.0)).lerp(V((-2.0, -8.0, 7.5)), k), V((0.0, 14.0, -1.0)).lerp(V((10.0, 190.0, 18.0)), k), 24, ink=1.4)
    elif SHOT == 'M1b':
        put_cam(V((0.6, -10.0, 1.7)).lerp(V((0.6, -5.0, 2.0)), u), V((0.0, 95.0, 16.0)), 32, ink=1.2)
    elif SHOT == 'T1':
        put_cam(V((0.0, -4.0, 3.4)).lerp(V((0.0, 5.0, 2.6)), u), V((0.0, 16.0, 0.4)), 24, ink=1.0)
    elif SHOT == 'T1b':
        put_cam(V((4.9, -5.0, 1.6)).lerp(V((5.0, -4.8, 1.6)), u), V((6.6, 0.4, 1.35)), 30, ink=0.95)
    elif SHOT == 'S1':
        put_cam(V((0.6, -2.9, 1.35)).lerp(V((0.5, -2.6, 1.35)), u), V((-0.2, 0.0, 1.15)), 26, 4.0, 2.8, ink=0.95)
    elif SHOT == '11':      # low along the front rank, slow push, the emperor's mound far behind
        put_cam(V((-3.0, -4.3, 1.25)).lerp(V((-2.5, -3.8, 1.35)), u), V((2.0, 40.0, 2.8)), 24, ink=1.1)
    elif SHOT == '08':
        put_cam(V((0.45, -8.9, 3.95)).lerp(V((0.4, -8.4, 3.9)), u), V((0.0, 2.0, 2.6)), 30, 4.0, 2.9, ink=1.0)

# ===================================================================== BUILD + RENDER
W = {'field': build_field, 'hole': build_hole, 'pit': build_pit, 'palace': build_palace, 'hill': build_hill, 'tomb': build_tomb}[SET](); C = build_cast(W); hybrid.set_emit(1.0)
if os.environ.get('PROBE'):
    act(C, W, 1.0); camera(1.0); exec(open(os.environ['PROBE']).read()); sys.exit(0)
if MODE == 'still':
    T = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; frames = [round(T * FPS)]
    FR = os.environ.get('OUTDIR', out_dir(FILM, 'stills'))
else:
    f0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; f1 = int(sys.argv[4]) if len(sys.argv) > 4 else NF
    frames = range(f0, min(f1, NF)); FR = os.environ.get('OUTDIR', out_dir(FILM, 'frames', SHOT))
import time
DEADLINE = float(os.environ.get('DEADLINE', 0)); last_dt = 0.0
for f in frames:
    p = os.path.join(FR, f'{SHOT}_{f:04d}.png' if MODE == 'still' else f'{f:04d}.png')
    if MODE == 'shot' and os.path.exists(p) and not os.environ.get('FORCE'): continue
    if DEADLINE and time.time() + last_dt * 1.2 > DEADLINE: print('DEADLINE', SHOT, f, flush=True); break
    t0 = time.time(); t = f / FPS; act(C, W, t); camera(t); sc.frame_set(f)
    if not os.environ.get('DRY'): look.render(p)
    last_dt = time.time() - t0
    print('FRAME', SHOT, f, 't', round(t, 3), 'dt', round(last_dt, 1), flush=True)
else:
    if MODE == 'shot' and len(frames) == NF: open(os.path.join(FR, '.done'), 'w').write('ok')
