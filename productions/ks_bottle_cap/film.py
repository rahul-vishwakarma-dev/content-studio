# Kabhi Socha sample in the Big Head Tales format: "बोतल के ढक्कन में हमेशा 21 दांत क्यों?" (toon3d V6 hybrid, bht kit).
#   python productions/ks_bottle_cap/film.py list | still <shot> [t ...] | shot <shot> [f0 f1]
# Sets: macro (a giant crown cap on a bottle neck in a dark studio: teeth light up as they are counted),
#       shop (an Indian cold-drink stall today), workshop (an 1890s inventor's workshop), mirror (1900s washstand + mirror).
# Cast (generic cartoon people; long-dead inventors as cartoons, as Big Head Tales does): a boy (kid), a shopkeeper (dukaan),
# the inventor (painter), the salesman (gillette).
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'studio', 'toon3d')))
import bht
from bht import ease, seg, back, talk, blink, lerp3
S, MODE, SHOT = bht.story_from_argv(HERE)
SET = S.sets[SHOT]; DUR = S.dur(SHOT)

import bpy, bmesh
from mathutils import Vector
import hybrid
from core import box, cyl, empty, emissive, obj_from_bm
from toon import lathe, ball, tube
WORLD = {'macro': (0.05, 0.07, 0.1), 'workshop': (0.55, 0.45, 0.35), 'mirror': (0.55, 0.45, 0.35)}.get(SET)
sc, sun = bht.scene(sun_elev={'macro': 55, 'shop': 22}.get(SET, 40), sun_azim={'shop': -50}.get(SET, -30),
                    strength={'macro': 3.6, 'shop': 4.2}.get(SET, 4.6), exposure={'macro': 0.2}.get(SET, 0.45), world=WORLD)
cel = hybrid.cel; hull = hybrid.hull
put = lambda R, P, hands=('fist', 'fist'), **f: (hybrid.pose(R, P), hybrid.hand(R, 'L', hands[0]), hybrid.hand(R, 'R', hands[1]), hybrid.set_face(R, **f))
P = bht

# ----------------------------------------------------------------------------- cast specs (data only, from the PETYA base)
B = hybrid.PETYA
KID = dict(B, id='ks_kid', mat_suffix='_kskid', jacket='#f2c230', jacket_d='#d9a51c', scarf=None, belt='#3a2c26', brass='#d9d4c8',
           trouser='#2f4f7a', boot='#c0452f', glove='#a8714e', skin='#a8714e', hat='short', hat_main='#1b1513', hat_band=None,
           hat_star=None, badge=None, outfit='shirt', tie=None, scale=0.82,
           face=dict(moustache='none', brow_col=(28, 20, 18, 255), skin=(168, 113, 78), nose_col=(140, 80, 58, 255),
                     nose_hi=(196, 136, 104, 255), blush_col=(196, 86, 76)))
DUKAAN = dict(B, id='ks_dukaan', mat_suffix='_ksdk', jacket='#f1ede4', jacket_d='#d6cfbf', scarf='#2f8f8a', belt='#5a3a26', brass='#d9d4c8',
              trouser='#5a4a3a', boot='#3a2a20', glove='#9c6440', skin='#9c6440', hat='none', hat_main='#2a1e18', hat_band=None,
              hat_star=None, badge=None, outfit='shirt', tie=None, scale=1.02,
              face=dict(moustache='walrus', brow_col=(30, 22, 18, 255), skin=(156, 100, 64), nose_col=(128, 76, 48, 255),
                        nose_hi=(186, 128, 92, 255), blush_col=(186, 80, 62)))
PAINTER = dict(B, id='ks_painter', mat_suffix='_kspt', jacket='#6e4a30', jacket_d='#55381f', scarf=None, belt='#2a201a', brass='#d9b45a',
               trouser='#3b3530', boot='#2a1f1a', glove='#ecc4a0', skin='#ecc4a0', hat='none', hat_main='#8a8478', hat_band=None,
               hat_star=None, badge=None, outfit='shirt', tie='#7a2a2a',
               face=dict(moustache='walrus', brow_col=(120, 112, 100, 255), skin=(236, 196, 160)))
GILLETTE = dict(B, id='ks_gillette', mat_suffix='_ksgl', jacket='#e9e4d6', jacket_d='#cfc8b6', scarf=None, belt='#2a201a', brass='#d9b45a',
                trouser='#2e3442', boot='#1f1a18', glove='#efc8a4', skin='#efc8a4', hat='short', hat_main='#3a2a20', hat_band=None,
                hat_star=None, badge=None, outfit='shirt', tie='#2f4f7a',
                face=dict(moustache='thin', brow_col=(58, 40, 28, 255), skin=(239, 200, 164)))

# ----------------------------------------------------------------------------- materials
CAP_RED = cel('cap_red', '#d0352b', shade=0.7, k=0.35)
CAP_SIL = cel('cap_silver', '#c9cdd4', shade=0.72, k=0.4)
CAP_GOLD = cel('cap_gold', '#e2b13c', shade=0.72, k=0.4)
GLASS = cel('bottle_green', '#2f8a5a', shade=0.78, k=0.2)
GLASS_B = cel('bottle_brown', '#7a4a22', shade=0.78, k=0.2)
DOT = emissive('tooth_dot', '#ffd84a', 7)
DOT_RED = emissive('tooth_red', '#ff3a2a', 7)
FIZZ = cel('fizz', '#eef7fb', shade=0.9, k=0.15)
WOOD = cel('wood', '#8a6440', shade=0.74); WOOD_D = cel('wood_dark', '#5e4128', shade=0.76)
IRON = cel('iron', '#4a4744', shade=0.72); BRASS = cel('brass', '#d8a640', shade=0.75)


# ----------------------------------------------------------------------------- the crown cap
def crown(name, n, R=0.3, H=0.1, mat=CAP_RED, loc=(0, 0, 0), parent=None):
    """Crown cap: slightly domed top, then a pleated skirt with n flutes that flares at the bottom.
    Returns (root, tooth_points) with tooth_points in the root's local space (bottom tips of the flutes)."""
    root = empty(name, loc, (0, 0, 0), parent)
    bm = bmesh.new(); seg_n = n * 8
    def ring(r_fn, z_fn):
        return [bm.verts.new((r_fn(th) * math.cos(th), r_fn(th) * math.sin(th), z_fn(th))) for th in (2 * math.pi * i / seg_n for i in range(seg_n))]
    centre = bm.verts.new((0, 0, 0.018 * R / 0.3))
    rings = [ring(lambda th: R * 0.55, lambda th: 0.012 * R / 0.3), ring(lambda th: R * 0.9, lambda th: 0.0), ring(lambda th: R, lambda th: -0.012 * R / 0.3)]
    for k in range(1, 6):
        u = k / 5
        rings.append(ring(lambda th, u=u: R * (1 + 0.1 * u ** 1.5) + R * 0.07 * u ** 0.8 * math.cos(n * th),
                          lambda th, u=u: -0.012 * R / 0.3 - H * u - H * 0.12 * u * (0.5 + 0.5 * math.cos(n * th))))
    for i in range(seg_n):
        bm.faces.new((centre, rings[0][i], rings[0][(i + 1) % seg_n]))
    for a, b in zip(rings, rings[1:]):
        for i in range(seg_n):
            j = (i + 1) % seg_n; bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name + '_shell', bm, mat, root, smooth=True)
    sol = o.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = 0.008 * R / 0.3
    hull(o, 0.006 * R / 0.3)
    tips = [Vector(((R * 1.17 + 0.006) * math.cos(2 * math.pi * k / n), (R * 1.17 + 0.006) * math.sin(2 * math.pi * k / n),
                    -0.012 * R / 0.3 - H * 1.12)) for k in range(n)]
    return root, tips


def tooth_dots(name, cap, tips, mat=DOT, r=0.016):
    D = []
    for k, p in enumerate(tips):
        d = ball(f'{name}{k}', r, p, mat, cap, seg=12); d.hide_render = True; D.append(d)
    return D


def bottle(name, loc, s=1.0, mat=GLASS, parent=None):
    prof = [(0.0, 0.0), (0.5, 0.0), (0.55, 0.05), (0.55, 0.85), (0.5, 1.0), (0.3, 1.18), (0.22, 1.3), (0.21, 1.42), (0.25, 1.44),
            (0.26, 1.48), (0.22, 1.5), (0.0, 1.5)]
    b = lathe(name, [(r * s, z * s) for r, z in prof], mat, parent, loc=loc, n=40); hull(b, 0.012 * s); return b


def puffs(name, n=12, r=0.06):
    out = []
    for i in range(n):
        p = ball(f'{name}{i}', r, (0, 0, -50), FIZZ, None, seg=16); hull(p, 0.006); out.append(p)
    return out


def puff_at(Pf, base, t, t0, rate=0.06, life=0.9, spread=0.5, rise=0.6):
    rnd = random.Random(11)
    for i, p in enumerate(Pf):
        a = rnd.uniform(0, math.tau); born = t0 + i * rate; u = (t - born) / life
        k = (u % 1.0) if u >= 0 else -1
        if k < 0: p.location = (0, 0, -50); continue
        p.location = (base[0] + math.cos(a) * spread * k, base[1] + math.sin(a) * spread * k, base[2] + rise * k)
        sc_ = 0.4 + 1.2 * k * (1 - k) * 2; p.scale = (sc_,) * 3


# ----------------------------------------------------------------------------- sets
def build_macro():
    W = {}
    fl = box('studio_floor', (30, 30, 0.02), (0, 0, -0.01), cel('studio_floor', '#24323d', shade=0.8), bev=0)
    bk = box('studio_back', (30, 0.2, 14), (0, 6.0, 7), cel('studio_back', '#1b2833', shade=0.85), bev=0)
    W['bottle'] = bottle('hero_bottle', (0, 0, 0), 1.0)
    rnd = random.Random(5)
    for i in range(7):    # soft bottles behind (depth of field)
        x = -2.6 + i * 0.85 + rnd.uniform(-0.1, 0.1)
        if abs(x) < 0.6: continue
        bottle(f'bg_bottle{i}', (x, 2.4 + rnd.uniform(-0.4, 0.6), 0), rnd.uniform(0.8, 1.1), GLASS if i % 2 else GLASS_B)
    lamp = bpy.data.lights.new('key', 'AREA'); lamp.energy = 260; lamp.size = 2.0; lamp.color = (1.0, 0.92, 0.8)
    lo = bpy.data.objects.new('key', lamp); sc.collection.objects.link(lo); lo.location = (-1.6, -1.8, 3.4)
    lo.rotation_euler = (Vector((0, 0, 1.5)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
    rim = bpy.data.lights.new('rim', 'AREA'); rim.energy = 180; rim.size = 1.5; rim.color = (0.7, 0.85, 1.0)
    ro = bpy.data.objects.new('rim', rim); sc.collection.objects.link(ro); ro.location = (1.8, 2.0, 2.8)
    ro.rotation_euler = (Vector((0, 0, 1.5)) - ro.location).to_track_quat('-Z', 'Y').to_euler()
    TOP = 1.5
    n = {'01': 21, '02': 21, '06': 24, '07': 24, '08': 12, '09': 21}[SHOT]
    W['cap'], W['tips'] = crown('cap', n, 0.3, 0.1, CAP_RED if n == 21 else CAP_SIL if n == 24 else CAP_GOLD, (0, 0, TOP + 0.04))
    W['dots'] = tooth_dots('dot', W['cap'], W['tips'])
    W['red'] = tooth_dots('red', W['cap'], W['tips'], DOT_RED, 0.02) if SHOT == '07' else []
    W['fizz'] = puffs('fizz') if SHOT == '08' else []
    W['TOP'] = TOP
    return W


def awning(y, x0, x1, z, depth=1.1):
    stripes = [cel('awn_r', '#d6402e', shade=0.76), cel('awn_w', '#f3ead6', shade=0.8)]
    n = int((x1 - x0) / 0.3)
    for i in range(n):
        a = box(f'awn{i}', (0.3, depth, 0.03), (x0 + 0.15 + i * 0.3, y - depth / 2, z), stripes[i % 2], rot=(math.radians(-14), 0, 0), bev=0)
        fl = box(f'awnf{i}', (0.3, 0.03, 0.16), (x0 + 0.15 + i * 0.3, y - depth * 0.97, z - 0.2), stripes[i % 2], bev=0.005)
    lights = []
    for i in range(14):
        L = ball(f'bulb{i}', 0.035, (x0 + 0.2 + i * (x1 - x0 - 0.4) / 13, y - depth, z - 0.33 - 0.04 * math.sin(i * 1.3)),
                 emissive(f'bulb_m{i % 3}', ('#ffd36a', '#ff9a4a', '#ffe9a8')[i % 3], 5), None, seg=12)
        lights.append(L)
    return lights


def build_shop():
    W = {}
    ground = box('pavement', (30, 30, 0.02), (0, 0, -0.01), cel('pave', '#b9a68c', shade=0.8), bev=0)
    for i in range(12):
        box(f'tile{i}', (0.9, 0.9, 0.012), (-4 + (i % 6) * 1.6, -1.2 + (i // 6) * 1.6, 0.005), cel('pave2', '#a8957b', shade=0.8), bev=0)
    wall = box('shop_wall', (8, 0.2, 3.4), (0, 2.6, 1.7), cel('shop_wall', '#2f7f86', shade=0.8), bev=0)
    for k, z in enumerate((1.15, 1.75, 2.35)):     # shelves of bottles
        box(f'shelf{k}', (3.2, 0.4, 0.05), (0.4, 2.3, z), WOOD, bev=0.01)
        for i in range(10):
            bottle(f'sb{k}_{i}', (-1.0 + i * 0.3, 2.3, z + 0.03), 0.17, (GLASS, GLASS_B)[(i + k) % 2])
    side = box('side_wall_l', (0.2, 3.0, 3.4), (-3.2, 1.2, 1.7), cel('shop_wall2', '#e0b04e', shade=0.8), bev=0)
    W['lights'] = awning(2.5, -3.1, 3.6, 3.0, 1.0)
    ctr = box('counter', (2.2, 0.7, 0.95), (0.9, 1.0, 0.475), cel('counter', '#c0452f', shade=0.76), bev=0.02); hull(ctr, 0.012)
    top = box('counter_top', (2.3, 0.8, 0.05), (0.9, 1.0, 0.97), WOOD, bev=0.01); hull(top, 0.008)
    cool = box('cooler', (0.8, 0.6, 1.0), (-2.2, 1.6, 0.5), cel('cooler', '#2e6fb3', shade=0.76), bev=0.04); hull(cool, 0.012)
    box('cooler_lid', (0.82, 0.62, 0.06), (-2.2, 1.6, 1.03), cel('cooler_lid', '#e8e2d3', shade=0.8), bev=0.02)
    crate = box('crate', (0.75, 0.45, 0.18), (1.4, 1.0, 1.08), WOOD_D, bev=0.01); hull(crate, 0.008)
    for i in range(6):
        b = bottle(f'cb{i}', (1.15 + (i % 3) * 0.25, 0.9 + (i // 3) * 0.2, 1.05), 0.2, (GLASS, GLASS_B)[i % 2])
        cp, _ = crown(f'cbcap{i}', 21, 0.3 * 0.2, 0.1 * 0.2, CAP_RED, (1.15 + (i % 3) * 0.25, 0.9 + (i // 3) * 0.2, 1.05 + 1.5 * 0.2 + 0.008))
    W['open_bottle'] = bottle('open_bottle', (1.0, 0.8, 1.0), 0.22, GLASS)
    W['top_cap'], _ = crown('top_cap', 21, 0.3 * 0.22, 0.1 * 0.22, CAP_RED, (1.0, 0.8, 1.0 + 1.5 * 0.22 + 0.009))
    W['fizz'] = puffs('shopfizz', 10, 0.025)
    return W


def build_room(mirror=False):
    W = {}
    for i in range(14):
        box(f'plank{i}', (0.36, 12, 0.03), (-2.6 + i * 0.37, 1, 0.0), (WOOD, WOOD_D)[i % 2], bev=0.004)
    brick = [cel(f'brick{i}', c, shade=0.76) for i, c in enumerate(('#a8553a', '#b8643f', '#9a4c33'))]
    box('room_wall', (9, 0.2, 3.6), (0, 2.6, 1.8), cel('mortar', '#d8c3a0', shade=0.82), bev=0)
    rnd = random.Random(2)
    for r in range(14):
        for c in range(16):
            x = -4.2 + c * 0.55 + (0.27 if r % 2 else 0)
            if -1.9 < x < -0.6 and 1.5 < 0.13 + r * 0.25 < 2.7 and not mirror: continue
            box(f'b{r}_{c}', (0.5, 0.06, 0.2), (x, 2.48, 0.13 + r * 0.25), brick[rnd.randrange(3)], bev=0.008)
    if not mirror:
        box('window_sky', (1.2, 0.05, 1.1), (-1.25, 2.52, 2.1), cel('sky', '#a9d6f0', shade=0.95, k=0.05), bev=0)
        for k, (sx, sz, x, z) in enumerate(((1.35, 0.08, -1.25, 2.68), (1.35, 0.08, -1.25, 1.52), (0.08, 1.2, -1.9, 2.1), (0.08, 1.2, -0.6, 2.1), (0.05, 1.1, -1.25, 2.1))):
            fr = box(f'wf{k}', (sx, 0.08, sz), (x, 2.44, z), WOOD_D, bev=0.01); hull(fr, 0.006)
    return W


def build_workshop():
    W = build_room()
    top = box('bench_top', (2.4, 0.8, 0.08), (0.9, 1.2, 0.92), WOOD, bev=0.01); hull(top, 0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f'leg{sx}{sy}', (0.08, 0.08, 0.9), (0.9 + sx * 1.1, 1.2 + sy * 0.32, 0.45), WOOD_D, bev=0.01)
    # hand press: base, column, head, screw, lever with ball ends
    pr = empty('press', (1.25, 1.25, 0.96))
    for nm, sz, z in (('pbase', (0.42, 0.32, 0.08), 0.04), ('phead', (0.34, 0.2, 0.12), 0.78)):
        o = box(nm, sz, (0, 0.04, z), IRON, pr, bev=0.02); hull(o, 0.008)
    col = box('pcol', (0.08, 0.08, 0.8), (0, 0.13, 0.42), IRON, pr, bev=0.01); hull(col, 0.006)
    W['ram'] = cyl('pram', 0.06, 0.22, (0, 0.04, 0.55), BRASS, pr, n=20); hull(W['ram'], 0.006)
    W['lever'] = empty('lever', (0, 0.04, 0.9), (0, 0, 0), pr)
    lv = tube('lever_bar', (-0.4, 0, 0), (0.4, 0, 0), 0.018, 0.018, IRON, W['lever'], n=10); hull(lv, 0.005)
    for sx in (-1, 1): b = ball(f'lever_ball{sx}', 0.05, (sx * 0.42, 0, 0), BRASS, W['lever']); hull(b, 0.006)
    W['caps'] = []
    rnd = random.Random(8)
    for i in range(9):
        cp, _ = crown(f'wcap{i}', 24, 0.05, 0.017, CAP_SIL, (0.25 + rnd.uniform(-0.3, 0.55), 1.0 + rnd.uniform(-0.15, 0.15), 0.99))
        cp.rotation_euler = (0, 0, rnd.uniform(0, 3)); W['caps'].append(cp)
    lampb = cyl('lamp_base', 0.07, 0.04, (1.85, 1.35, 0.98), BRASS, n=20)
    W['flame'] = ball('lamp_glow', 0.05, (1.85, 1.35, 1.1), emissive('lampglow', '#ffb24a', 9), None, scale=(0.8, 0.8, 1.4))
    gl = lathe('lamp_glass', [(0.0, 0.0), (0.06, 0.0), (0.08, 0.08), (0.05, 0.2), (0.0, 0.2)], cel('lampglass', '#f6e6c0', shade=0.9, k=0.1), None, loc=(1.85, 1.35, 1.0), n=20)
    pt = bpy.data.lights.new('lamp', 'POINT'); pt.energy = 60; pt.color = (1.0, 0.75, 0.45); lo = bpy.data.objects.new('lamp', pt)
    sc.collection.objects.link(lo); lo.location = (1.85, 1.2, 1.3)
    sign = box('sign', (1.3, 0.04, 0.32), (1.1, 2.4, 2.75), cel('sign', '#2f4f3a', shade=0.85), bev=0.01); hull(sign, 0.006)
    return W


def build_mirror():
    W = build_room(mirror=True)
    stand = box('washstand', (1.0, 0.55, 0.85), (0.6, 1.9, 0.425), WOOD, bev=0.02); hull(stand, 0.01)
    bowl = lathe('basin', [(0.0, 0.0), (0.18, 0.0), (0.26, 0.12), (0.24, 0.13), (0.0, 0.02)], cel('porcelain', '#f2efe8', shade=0.85), None, loc=(0.6, 1.9, 0.86), n=32)
    hull(bowl, 0.006)
    fr = box('mirror_frame', (0.8, 0.06, 1.0), (0.6, 2.42, 1.75), cel('gilt', '#c9973a', shade=0.76), bev=0.02); hull(fr, 0.01)
    box('mirror_glass', (0.66, 0.04, 0.86), (0.6, 2.38, 1.75), cel('mirror', '#bfe0ea', shade=0.95, k=0.05), bev=0)
    W['caps'] = []
    for i in range(3):
        cp, _ = crown(f'mcap{i}', 21, 0.045, 0.015, CAP_RED, (0.25 + i * 0.09, 1.75, 0.87)); W['caps'].append(cp)
    W['blades'] = []
    for i in range(4):     # a little pile of thin blades on the stand (appear in shot 12)
        bl = box(f'blade{i}', (0.09, 0.04, 0.004), (0.95, 1.75 + i * 0.012, 0.87 + i * 0.005), cel('steel', '#d9dde3', shade=0.8, k=0.3), bev=0.002)
        bl.rotation_euler = (0, 0, 0.3 * i); bl.hide_render = True; W['blades'].append(bl)
    return W


# ----------------------------------------------------------------------------- cast
def razor(name, parent):
    root = empty(name, (0, -0.02, -0.05), (math.radians(-30), 0, 0), parent)
    h = tube(name + '_h', (0, 0, 0.04), (0, 0, -0.14), 0.012, 0.012, cel('steel2', '#c9ccd2', shade=0.78, k=0.3), root, n=10); hull(h, 0.004)
    hd = box(name + '_head', (0.09, 0.03, 0.025), (0, 0, -0.16), cel('steel2', '#c9ccd2', shade=0.78, k=0.3), root, bev=0.004); hull(hd, 0.004)
    return root


def build_cast(W):
    C = {}
    if SET == 'shop':
        C['kid'] = hybrid.character('kid', (-0.75, 0.15, 0.0), math.radians(-18), KID)
        C['dk'] = hybrid.character('dukaan', (0.45, 1.55, 0.0), math.radians(12), DUKAAN)
        C['kcap'], _ = crown('kid_cap', 21, 0.06, 0.02, CAP_RED, (0.0, -0.06, -0.06), C['kid']['J']['wrist.R'])
        C['kcap'].rotation_euler = (math.radians(80), 0, 0)
        C['opener'] = box('opener', (0.03, 0.12, 0.012), (0.0, -0.04, -0.1), IRON, C['dk']['J']['wrist.R'], bev=0.004)
        C['opener'].hide_render = SHOT not in ('10',)
    elif SET == 'workshop':
        C['p'] = hybrid.character('painter', (0.75, 0.55, 0.0), math.radians(-8), PAINTER)
        C['pcap'], _ = crown('held_cap', 24, 0.07, 0.024, CAP_SIL, (0.0, -0.05, -0.07), C['p']['J']['wrist.R'])
        C['pcap'].rotation_euler = (math.radians(80), 0, 0); C['pcap'].hide_render = SHOT == '04'
    elif SET == 'mirror':
        C['g'] = hybrid.character('gillette', (0.0, 1.2, 0.0), math.radians(-12), GILLETTE)
        C['razor'] = razor('razor', C['g']['J']['wrist.R']); C['razor'].hide_render = SHOT == '11'
        C['gcap'], _ = crown('g_cap', 21, 0.06, 0.02, CAP_RED, (0.0, -0.05, -0.06), C['g']['J']['wrist.L'])
        C['gcap'].rotation_euler = (math.radians(80), 0, 0)
    return C


# ----------------------------------------------------------------------------- acting (t = seconds into the shot)
def show_dots(D, k):
    for i, d in enumerate(D): d.hide_render = i >= k


def act(t):
    u = t / DUR
    if SET == 'macro':
        cap = W['cap']; TOP = W['TOP']
        cap.rotation_euler = (0, 0, 0.25 * t)
        if SHOT == '01':      # teeth light up one by one while the cap turns slowly
            show_dots(W['dots'], int(21 * seg(t, 0.2, DUR - 0.25) + 0.001))
        elif SHOT == '02':    # all 21 lit, a gentle pulse
            show_dots(W['dots'], 21); s = 1 + 0.03 * math.sin(t * 6) * (1 - seg(t, 1.5, 2.5)); cap.scale = (s, s, s)
        elif SHOT == '06':    # the 1892 cap: 24 teeth count up fast
            show_dots(W['dots'], int(24 * seg(t, 0.1, DUR - 0.3) + 0.001))
        elif SHOT == '07':    # grip tightens (cap squeezes down), then the folds go red: stress
            show_dots(W['dots'], 24)
            sq = seg(t, 0.2, 1.2); cap.scale = (1 - 0.04 * sq, 1 - 0.04 * sq, 1 + 0.03 * sq)
            k = int(24 * seg(t, DUR * 0.45, DUR * 0.85) + 0.001)
            for i, (d, r) in enumerate(zip(W['dots'], W['red'])): r.hide_render = i >= k; d.hide_render = i < k
            cap.location.x = 0.004 * math.sin(t * 50) * seg(t, DUR * 0.45, DUR * 0.6)
        elif SHOT == '08':    # few teeth: the cap rattles loose and lifts, gas escapes
            show_dots(W['dots'], 0)
            lift = 0.06 * seg(t, 0.4, 1.4)
            cap.location = (0.01 * math.sin(t * 31), 0.008 * math.cos(t * 27), TOP + 0.04 + lift)
            cap.rotation_euler = (0.18 * seg(t, 0.4, 1.4), 0.05 * math.sin(t * 9), 0.25 * t)
            puff_at(W['fizz'], (0, 0, TOP + 0.02), t, 0.5, rate=0.07, life=1.1, spread=0.55, rise=0.5)
        elif SHOT == '09':    # the 21-tooth cap drops onto the neck and locks; ring of gold
            z = TOP + 0.04 + 0.9 * (1 - back(seg(t, 0.3, 1.0)))
            cap.location = (0, 0, z); cap.rotation_euler = (0, 0, 1.5 * (1 - seg(t, 0.3, 1.0)) + 0.1 * t)
            show_dots(W['dots'], 21 if t > 1.05 else 0)
    elif SET == 'shop':
        kid, dk = C['kid'], C['dk']
        if SHOT == '03':      # the boy turns the cap in his fingers, puzzled; the shopkeeper shrugs
            Pk = dict(P.P_IDLE, **{'shoulder.R': (-75, 0, -25), 'elbow.R': (-70, 0, 0), 'shoulder.L': (-40, 0, 20), 'elbow.L': (-60, 0, 0)})
            C['kcap'].rotation_euler.y = t * 2.5
            put(kid, Pk, ('open', 'fist'), expr='confused' if t > DUR * 0.35 else 'neutral', gaze=(0.3, -0.4) if t < DUR * 0.55 else (0.6, 0.3),
                mouth=talk(t) if DUR * 0.55 < t < DUR * 0.9 else None, blink=blink(t))
            put(dk, hybrid.blend(P.P_IDLE, P.P_SHRUG, seg(t, DUR * 0.6, DUR * 0.75)), ('open', 'open'),
                expr='neutral' if t < DUR * 0.6 else 'confused', gaze=(-0.5, -0.2), blink=blink(t, (1.2, 3.4)))
        elif SHOT == '10':    # shopkeeper pops a cap with the opener, fizz, the boy cheers
            k = seg(t, 0.4, 1.0)
            Pd = dict(P.P_IDLE, **{'shoulder.R': (-60 - 25 * k, 0, 25), 'elbow.R': (-70, 0, 0), 'spine': (-6, 0, 0)})
            put(dk, Pd, ('fist', 'fist'), expr='confident' if t < 1.0 else 'happy', gaze=(-0.2, -0.6), blink=blink(t))
            pop = seg(t, 0.95, 1.5)
            W['top_cap'].location = (1.0 + 0.25 * pop, 0.8 - 0.1 * pop, 1.339 + 0.5 * math.sin(math.pi * min(1, pop)) - 0.3 * pop * pop)
            W['top_cap'].rotation_euler = (5 * pop, 3 * pop, 0)
            puff_at(W['fizz'], (1.0, 0.8, 1.34), t, 1.0, rate=0.05, life=0.8, spread=0.12, rise=0.35)
            put(kid, hybrid.blend(P.P_IDLE, P.P_CHEER, seg(t, 1.1, 1.5)), ('fist', 'open'), expr='happy' if t > 1.1 else 'surprised',
                mouth='grin' if t > 1.1 else 'O', gaze=(0.6, 0.2), blink=blink(t))
            kid['root'].location.z = 0.08 * math.sin(math.pi * seg(t, 1.2, 1.6))
        elif SHOT == '13':    # boy holds the cap up to camera, counting on his fingers, wink
            Pk = dict(P.P_IDLE, **{'shoulder.R': (-110, 0, -20), 'elbow.R': (-40, 0, 0)})
            put(kid, hybrid.blend(P.P_IDLE, Pk, back(seg(t, 0.2, 0.7))), ('fist', 'fist'), expr='happy' if t > DUR * 0.6 else 'confident',
                mouth=talk(t) if t < DUR * 0.85 else 'grin', wink='L' if t > DUR * 0.8 else None, blink=blink(t))
            put(dk, P.P_PROUD, ('fist', 'fist'), expr='smiling', gaze=(-0.4, -0.2), blink=blink(t))
        elif SHOT == '14':    # both wave
            sw = 25 * math.sin(t * 9)
            put(kid, dict(P.P_WAVE, **{'shoulder.R': (-160, 0, -25 + sw)}), ('fist', 'open'), expr='happy', mouth='grin', blink=blink(t))
            put(dk, dict(P.P_IDLE, **{'shoulder.L': (-160, 0, 25 - sw), 'elbow.L': (-30, 0, 0)}), ('open', 'fist'), expr='happy', mouth='grin')
        for i, L in enumerate(W['lights']): L.scale = ((0.85 + 0.15 * math.sin(t * 3 + i)),) * 3
    elif SET == 'workshop':
        p = C['p']
        if SHOT == '04':      # he pulls the press lever, a fresh cap pops out
            k = math.sin(math.pi * ((t * 0.9) % 1.0)) ** 2
            W['lever'].rotation_euler.y = math.radians(-35 * k); W['ram'].location.z = 0.55 - 0.08 * k
            Pp = dict(P.P_IDLE, **{'shoulder.R': (-80, 0, -50), 'elbow.R': (-40 - 20 * k, 0, 0), 'spine': (4, 0, 0)})
            put(p, Pp, ('fist', 'fist'), expr='confident', gaze=(0.7, -0.4), blink=blink(t))
        elif SHOT == '05':    # holds up the cap like a crown, proud, then puts it on his head as a joke
            k = back(seg(t, 0.2, 0.8)); crown_on = seg(t, DUR * 0.72, DUR * 0.85)
            Pp = dict(P.P_IDLE, **{'shoulder.R': (-6 - 130 * k + 20 * crown_on, 0, -12 - 10 * k + 25 * crown_on), 'elbow.R': (-20 - 70 * crown_on, 0, 0)})
            put(p, Pp, ('fist', 'fist'), expr='happy' if t > DUR * 0.7 else 'confident', mouth=talk(t) if 0.8 < t < DUR * 0.7 else None,
                gaze=(0.2, 0.5) if t < DUR * 0.7 else (0.0, 0.0), blink=blink(t))
            if crown_on > 0.99:
                bpy.context.view_layer.update()
                hp = p['head'].matrix_world.translation
                C['pcap'].parent = None; C['pcap'].location = (hp.x, hp.y, hp.z + 0.27); C['pcap'].rotation_euler = (0, 0, t)
                C['pcap'].scale = (2.6, 2.6, 2.6)
    elif SET == 'mirror':
        g = C['g']
        if SHOT == '11':      # salesman tosses a used cap away, looks at the camera with an idea coming
            tos = seg(t, 0.4, 1.0)
            Pg = dict(P.P_IDLE, **{'shoulder.L': (-40 - 80 * tos, 0, 30), 'elbow.L': (-60 + 40 * tos, 0, 0)})
            put(g, Pg, ('fist', 'fist') if t < 1.0 else ('open', 'fist'), expr='neutral' if t < DUR * 0.5 else 'confident',
                mouth=talk(t) if t > DUR * 0.5 else None, gaze=(0.4, 0.4) if t < 1.2 else (0.0, 0.0), blink=blink(t))
            if t > 1.0:
                f = t - 1.0; C['gcap'].hide_render = f > 1.0
                bpy.context.view_layer.update()
            g['root'].rotation_euler.z = math.radians(-12 + 10 * seg(t, 1.2, 2.0))
        elif SHOT == '12':    # idea! shaves with the new razor, blades pile up on the stand
            C['gcap'].hide_render = True
            idea = seg(t, 0.3, 0.7)
            if t < DUR * 0.45:
                put(g, hybrid.blend(P.P_IDLE, P.P_POINT, idea), ('fist', 'open'), expr='surprised' if t < 1.0 else 'happy', mouth='O' if t < 1.0 else 'grin',
                    gaze=(0.0, 0.5), blink=blink(t))
            else:
                k = seg(t, DUR * 0.45, DUR * 0.55); sh = math.sin(t * 8) * 6
                Pg = dict(P.P_IDLE, **{'shoulder.R': (-95 + sh, 0, -35), 'elbow.R': (-120, 0, 0), 'neck': (0, 0, 10)})
                put(g, hybrid.blend(P.P_IDLE, Pg, k), ('open', 'fist'), expr='confident', mouth='smile', gaze=(-0.6, 0.0), blink=blink(t))
            for i, bl in enumerate(W['blades']): bl.hide_render = t < DUR * 0.55 + i * 0.35


# ----------------------------------------------------------------------------- cameras
cam = bht.Cam()
def camera(t):
    u = seg(t, 0, DUR)
    if SET == 'macro':
        TOP = 1.5
        if SHOT == '01':   cam(lerp3((0.0, -1.95, 2.45), (0.0, -1.6, 2.25), u), (0, 0, TOP - 0.05), 50, 4.0, ink=0.85)
        elif SHOT == '02': cam(lerp3((0.7, -1.7, 2.2), (0.55, -1.85, 2.3), u), (0, 0, TOP - 0.05), 50, 4.0, ink=0.85)
        elif SHOT == '06': cam(lerp3((-0.6, -1.8, 2.35), (-0.45, -1.6, 2.3), u), (0, 0, TOP - 0.05), 50, 4.0, ink=0.85)
        elif SHOT == '07': cam(lerp3((0.0, -1.5, 1.85), (0.15, -1.3, 1.8), u), (0, 0, TOP - 0.05), 50, 4.0, ink=0.85)
        elif SHOT == '08': cam(lerp3((0.6, -2.0, 2.0), (0.45, -2.2, 2.1), u), (0, 0, TOP + 0.1), 45, 4.0, ink=0.85)
        elif SHOT == '09': cam(lerp3((0.0, -2.2, 2.2), (0.0, -1.8, 2.15), u), (0, 0, TOP + 0.05), 50, 4.0, ink=0.85)
    elif SET == 'shop':
        if SHOT == '03':   cam(lerp3((-0.6, -2.7, 1.25), (-0.65, -2.3, 1.2), u), (-0.2, 0.7, 1.0), 30, 4.0, ink=1.0)
        elif SHOT == '10': cam(lerp3((0.3, -1.7, 1.45), (0.25, -1.45, 1.4), u), (0.6, 1.0, 1.2), 30, 4.0, ink=0.95)
        elif SHOT == '13': cam(lerp3((-0.5, -1.7, 1.05), (-0.6, -1.4, 1.0), u), (-0.7, 0.2, 1.0), 30, 4.0, ink=1.0)
        elif SHOT == '14': cam(lerp3((0.0, -3.2, 1.35), (0.0, -2.9, 1.3), u), (-0.1, 0.8, 1.1), 30, 4.0, ink=1.0)
    elif SET == 'workshop':
        if SHOT == '04':   cam(lerp3((-0.4, -1.9, 1.6), (-0.2, -1.6, 1.55), u), (0.95, 0.85, 1.15), 28, 4.0, ink=0.95)
        elif SHOT == '05': cam(lerp3((0.75, -2.3, 1.35), (0.75, -1.95, 1.35), u), (0.75, 0.6, 1.3), 30, 4.0, ink=1.0)
    elif SET == 'mirror':
        if SHOT == '11':   cam(lerp3((-1.0, -1.6, 1.35), (-0.8, -1.4, 1.35), u), (0.1, 1.3, 1.25), 30, 4.0, ink=1.0)
        elif SHOT == '12': cam(lerp3((-0.4, -1.4, 1.4), (-0.2, -1.1, 1.4), u), (0.2, 1.4, 1.3), 30, 4.0, ink=1.0)


W = {'macro': build_macro, 'shop': build_shop, 'workshop': build_workshop, 'mirror': build_mirror}[SET]()
C = build_cast(W); hybrid.set_emit(1.0)
bht.run(S, MODE, SHOT, act, camera)
