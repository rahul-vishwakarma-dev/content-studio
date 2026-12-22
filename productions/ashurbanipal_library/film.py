# Big Head Tales: "The Fire That Saved a 2,600-Year-Old Library" (Ashurbanipal's library, Nineveh, 612 BC).
#   python productions/ashurbanipal_library/film.py list | still <shot> [t ...] | shot <shot> [f0 f1]
# Sets: burn (the city on fire, dusk), city (Nineveh street), tablet (a scribe copies a text), shelves (the palace
#       library), shelfburn (the library in flames, tablets glowing), dig (1849 excavation), museum (gallery case).
# Cast: King Ashurbanipal (cartoon, no portrait likeness), a scribe, an archaeologist, a museum visitor (generic).
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'studio', 'toon3d')))
import bht
from bht import ease, seg, back, talk, blink, lerp3
S, MODE, SHOT = bht.story_from_argv(HERE)
SET = S.sets[SHOT]; DUR = S.dur(SHOT)

import bpy
from mathutils import Vector
import hybrid
from core import box, cyl, empty
from toon import lathe, ball, tube
from sets import egypt, mesopotamia as meso, museum
FIRE = SET in ('burn', 'shelfburn')
sc, sun = bht.scene(sun_elev=14 if FIRE else 42, sun_azim=-35 if SET != 'museum' else -70,
                    strength=4.0 if FIRE else (5.0 if SET != 'museum' else 3.5), world=(0.45, 0.16, 0.08) if SET == 'burn' else ((0.3, 0.12, 0.06) if SET == 'shelfburn' else None))
if FIRE: sun.data.color = (1.0, 0.6, 0.35)
cel = hybrid.cel; hull = hybrid.hull
def put(R, P, hands=('fist', 'fist'), **f):
    hybrid.pose(R, P); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **f)
C_ = hybrid.CHARACTERS
KING = dict(C_['eg_worker'], id='king', mat_suffix='_king', jacket='#c08a5e', skin='#c08a5e', glove='#a8744c', belt='#e0b04e',
            collar='#e0b04e', collar_b='#b8443a', hat='short', face=dict(C_['eg_worker']['face'], moustache='walrus', skin=(192, 138, 94)))
SCRIBE = dict(C_['eg_scribe'], id='scribe', mat_suffix='_scr', belt='#2f6fb0', collar='#2f6fb0')
ARCH = dict(C_['visitor'], id='arch', mat_suffix='_arch', jacket='#c9b38a', jacket_d='#a8936c', trouser='#8a7a5a', skin='#e2b48c',
            face=dict(C_['visitor']['face'], moustache='walrus', skin=(226, 180, 140)))
VIS = dict(C_['visitor'], id='vis', mat_suffix='_vis2', jacket='#3a7fc0', jacket_d='#2c65a0', skin='#f0c49c', hat='bun', hat_main='#6a3a22',
           hat_band='#e0b04e', face=dict(C_['visitor']['face'], moustache='none', lashes=True, skin=(240, 196, 156)))

def king(loc, rz):
    R = hybrid.character('king', loc, math.radians(rz), KING); meso.robe(R, '#5a2a7a', trim='#e0b04e')
    hd = R['J']['head']; g = cel('crown', '#e0b04e', shade=0.8)     # tall Assyrian royal cap with a small point
    c = lathe('crown', [(0.0, 0.78), (0.05, 0.78), (0.06, 0.74), (0.2, 0.72), (0.25, 0.46), (0.27, 0.42), (0.0, 0.42)], g, hd, n=40); hull(c, 0.01)
    b = lathe('crown_band', [(0.262, 0.47), (0.272, 0.47), (0.274, 0.52), (0.262, 0.52)], cel('crown_band', '#b8443a', shade=0.8), hd, n=40)
    return R
def helmet(R):
    hd = R['J']['head']; m = cel('helmet', '#e6d9b8', shade=0.8)
    h = lathe('helmet', [(0.0, 0.66), (0.18, 0.64), (0.29, 0.55), (0.32, 0.44), (0.42, 0.4), (0.43, 0.38), (0.3, 0.41), (0.0, 0.42)], m, hd, n=40); hull(h, 0.01)

FL = []
def flame(name, loc, s=1.0, seed=0):
    """Toon flame: three nested teardrops (red, orange, yellow); flicker() scales them every frame."""
    root = empty(name, loc)
    for i, (col, r) in enumerate((('#d8402a', 1.0), ('#f28a2a', 0.72), ('#ffd54a', 0.45))):
        m = cel(f'flame{i}', col, shade=1.0, k=0.0)
        o = lathe(f'{name}_{i}', [(0.0, 0.0), (0.22 * r * s, 0.12 * s), (0.2 * r * s, 0.4 * s * r + 0.1 * s), (0.08 * r * s, 0.75 * s * r + 0.1 * s), (0.0, 0.95 * s * r + 0.1 * s)],
                  m, root, loc=(0, -0.24 * s * (1 - r) - 0.03 * s * i, 0.02 * s * i), n=16)
        hull(o, 0.004 * s) if i == 0 else None
    FL.append((root, seed)); return root
def flicker(t):
    for root, sd in FL:
        root.scale = (1 + 0.08 * math.sin(t * 11 + sd), 1 + 0.08 * math.sin(t * 9 + sd * 2), 1 + 0.18 * math.sin(t * 13 + sd * 3) + 0.08 * math.sin(t * 29 + sd))
        root.rotation_euler.z = 0.15 * math.sin(t * 7 + sd)
SMOKE = []
def smoke(name, loc, n=5, s=1.0, seed=0):
    m = cel('smoke', '#3a302c', shade=0.9, k=0.1)
    for i in range(n):
        o = ball(f'{name}_{i}', 0.6 * s, loc, m, None, scale=(1, 1, 0.8)); SMOKE.append((o, Vector(loc), i / n, s, seed))
def drift(t):
    for o, base, ph, s, sd in SMOKE:
        k = (t * 0.12 + ph) % 1.0
        o.location = base + Vector((0.8 * s * math.sin(sd + k * 3), 0, 6 * s * k)); o.scale = Vector((1, 1, 0.8)) * (0.5 + 1.6 * k)

def shelves_room(burning=False):
    """Palace library: brick floor, back wall, three wooden shelves packed with tablets (one material per shelf so they can glow)."""
    box('lib_floor', (12, 10, 0.1), (0, 0, -0.05), egypt.M('rock2'), bev=0)
    box('lib_wall', (12, 0.3, 4.5), (0, 2.4, 2.25), egypt.M('mud1'), bev=0)
    for sx in (-1, 1): box(f'lib_side{sx}', (0.3, 8, 4.5), (sx * 4.2, -1.5, 2.25), egypt.M('mud0'), bev=0)
    rnd = random.Random(7); W = {'tabmats': []}
    for k, x in enumerate((-2.0, 0.0, 2.0)):
        tm = cel(f'shelf_tab{k}', '#c99a6a', shade=0.78); W['tabmats'].append(tm)
        for j in range(4):
            z = 0.35 + j * 0.62
            b = box(f'shelf{k}_{j}', (1.8, 0.5, 0.06), (x, 2.0, z), egypt.M('wood'), bev=0.01); hull(b, 0.006)
            for i in range(11):
                t = box(f'stab{k}_{j}_{i}', (0.1, 0.05 + 0.03 * rnd.random(), 0.2 + 0.08 * rnd.random()), (x - 0.8 + i * 0.16, 2.0 + rnd.uniform(-0.08, 0.05), z + 0.15),
                        tm, rot=(0, rnd.uniform(-0.12, 0.12), 0), bev=0.012); hull(t, 0.004)
        for sx in (-1, 1): p = box(f'shelf_post{k}{sx}', (0.07, 0.5, 2.5), (x + sx * 0.92, 2.0, 1.25), egypt.M('wood'), bev=0.01); hull(p, 0.006)
    W['tabs'] = [o for o in bpy.data.objects if o.name.startswith('stab')]
    random.Random(3).shuffle(W['tabs'])
    if burning:
        for i, (x, y, s) in enumerate(((-2.9, 1.3, 2.4), (-1.0, 1.4, 2.0), (1.0, 1.3, 2.2), (2.9, 1.2, 2.6), (0.1, 0.3, 1.4), (-1.9, -0.2, 1.6), (2.0, -0.1, 1.3), (-0.5, -1.4, 1.0))):
            flame(f'lf{i}', (x, y, 0.0), s, seed=i * 1.7)
        smoke('lsmoke', (0, 1.6, 3.2), 6, 0.8, 1.0)
        for i in range(5):   # fallen roof beams
            b = box(f'beam{i}', (1.6, 0.14, 0.14), (-2 + i, 0.8 - 0.2 * (i % 2), 0.08), cel('charred', '#2a1e18', shade=0.9, k=0.1), rot=(0, 0, rnd.uniform(-0.6, 0.6)), bev=0.02)
    return W

# ----------------------------------------------------------------------------- sets
def build():
    W = {}
    if SET in ('city', 'tablet', 'burn'):
        meso.city()
        if SET == 'burn':
            for i, (x, y, s) in enumerate(((-2.2, 1.0, 2.6), (2.4, 1.6, 3.0), (-0.6, 3.6, 3.4), (3.8, 4.5, 3.2), (-4.0, 4.0, 3.6), (1.0, 7.0, 4.2), (6.0, 9.0, 4.0), (-3.0, 10.0, 4.6), (0.5, 3.2, 2.2))):
                flame(f'cf{i}', (x, y, 0.0 if i < 5 else 2.5), s, seed=i * 1.3)
            for i, (x, y) in enumerate(((-3.0, 6.0), (2.5, 8.0), (0.0, 16.0), (6.0, 14.0))): smoke(f'cs{i}', (x, y, 3.0), 5, 1.6, i)
        if SET == 'tablet':
            tb = box('desk', (1.0, 0.6, 0.62), (0.0, -0.25, 0.31), egypt.M('rock1'), bev=0.05); hull(tb, 0.014)
            W['tab'], W['marks'] = meso.tablet('tab', (0.0, -0.33, 0.78), rot=(math.radians(-70), 0, 0), rows=9, s=1.6)
            for o in W['marks']: o.hide_render = True
            W['src'], _ = meso.tablet('src', (-0.32, -0.25, 0.72), rot=(math.radians(-80), 0, 0.3), rows=9, s=1.3)
            for i in range(4): meso.tablet(f'pile{i}', (0.38, -0.2, 0.67 + 0.055 * i), rot=(0, math.radians(90), 0.2 * i), rows=4, s=1.0)
    elif SET in ('shelves', 'shelfburn'):
        W.update(shelves_room(SET == 'shelfburn'))
    elif SET == 'dig':
        box('ground', (300, 300, 0.1), (0, 0, -0.05), egypt.M('sand'), bev=0)
        for i, (x, y, w, d) in enumerate(((0, 2.4, 6, 0.4), (-2.6, 0.5, 0.4, 4), (2.6, 0.5, 0.4, 4))):
            b = box(f'trench_wall{i}', (w, d, 1.3), (x, y, -0.0), egypt.M('rock1'), bev=0.05); hull(b, 0.02)
        rnd = random.Random(5)
        for i in range(9):
            x = -1.8 + (i % 3) * 1.6 + rnd.uniform(-0.2, 0.2); y = 0.2 + (i // 3) * 0.9
            b = box(f'ruin{i}', (rnd.choice((0.9, 0.3)), rnd.choice((0.3, 0.8)), rnd.uniform(0.3, 0.7)), (x, y, 0.1), egypt.M(f'mud{i % 3}'), bev=0.04); hull(b, 0.012)
        for i in range(10):
            meso.tablet(f'dtab{i}', (-1.1 + i * 0.26, -0.25 + 0.15 * (i % 2), 0.06), rot=(math.radians(-85), 0, rnd.uniform(-0.5, 0.5)), rows=6, s=1.2)
        egypt.basket('dig_basket', (1.4, -0.7, 0.0), 1.0); egypt.hills(40.0)
        for o in bpy.data.objects:
            if o.name == 'peak': o.hide_render = True
        tube('shovel_h', (1.8, -0.5, 1.2), (2.0, -0.3, 0.45), 0.02, 0.02, egypt.M('wood'), None, n=8)
    elif SET == 'museum':
        W.update(museum.gallery())
        W['tab'], _ = meso.tablet('case_tab', (0.0, 0.0, W['case_top'] + 0.3), rot=(math.radians(-10), 0, 0), rows=9, s=1.4)
        for i, x in enumerate((-0.28, 0.28)):
            meso.tablet(f'case_tab_s{i}', (x, 0.05, W['case_top'] + 0.18), rot=(math.radians(-10), 0, 0.15 * (1 if i else -1)), rows=6, s=0.9)
    return W

# ----------------------------------------------------------------------------- cast
def build_cast(W):
    C = {}
    if SET == 'city':
        C['k'] = king((0.0, 0.0, 0.0), 10)
        C['tab'], _ = meso.tablet('read_tab', (0, -0.06, -0.08), rot=(math.radians(-90), 0, 0), parent=C['k']['J']['wrist.R'], rows=7, s=1.2)
    elif SET == 'tablet':
        C['s'] = hybrid.character('scribe', (0.0, 0.3, 0.0), 0, SCRIBE); meso.robe(C['s'], '#6a8a3a', fringe=False)
        C['sty'] = tube('stylus', (0, -0.04, -0.02), (0.0, 0.05, -0.2), 0.01, 0.006, egypt.M('reed'), C['s']['J']['wrist.R'], n=8)
        C['k'] = king((1.0, 0.5, 0.0), -35)
    elif SET == 'shelves':
        C['k'] = king((0.0, 0.6, 0.0), 0)
    elif SET == 'dig':
        C['a'] = hybrid.character('arch', (0.1, -0.7, 0.0), math.radians(-15), ARCH); helmet(C['a'])
        C['held'], _ = meso.tablet('held_tab', (0, -0.06, -0.1), rot=(math.radians(-90), 0, 0), parent=C['a']['J']['wrist.R'], rows=6, s=1.3)
    elif SET == 'museum' and SHOT in ('08', '11'):
        C['v'] = hybrid.character('vis', (0.8, -0.55, 0.0), math.radians(-20), VIS)
    return C

P = bht
def act(t):
    u = t / DUR
    if FL: flicker(t)
    if SMOKE: drift(t)
    if SHOT == '02':      # the king strolls, reading a tablet
        Pw, bob = P.walk_pose(t, 1.6, 0.6)
        Pw['shoulder.R'] = (-75, 0, -25); Pw['elbow.R'] = (-55, 0, 0); Pw['neck'] = (-12, 0, 0)
        C['k']['root'].location = (0.0, -0.5 * u, bob)
        put(C['k'], Pw, ('fist', 'fist'), expr='smiling', gaze=(0.0, -0.6), blink=blink(t))
    elif SHOT == '03':    # the scribe copies; the king nods
        Pw = {'spine': (16, 0, 0), 'neck': (8, 0, 0), 'shoulder.L': (-55, 0, -12), 'elbow.L': (-30, 0, 0),
              'shoulder.R': (-80 + P.wobble(t, 16, 6), 0, 14 + P.wobble(t, 11, 5)), 'elbow.R': (-15, 0, 0)}
        put(C['s'], Pw, ('open', 'fist'), expr='neutral', gaze=(0, -0.7), blink=blink(t))
        n = int(len(W['marks']) * seg(t, 0.2, DUR - 0.3))
        for i, o in enumerate(W['marks']): o.hide_render = i >= n
        put(C['k'], dict(P.P_PROUD, neck=(6 * math.sin(t * 3), 0, 0)), ('fist', 'fist'), expr='happy', mouth='smile', gaze=(-0.4, -0.4), blink=blink(t))
    elif SHOT == '04':    # the king shows off his packed shelves
        k = back(seg(t, 0.3, 1.0))
        put(C['k'], hybrid.blend(P.P_IDLE, P.P_ARMS_OUT, k), ('open', 'open'), expr='happy', mouth='grin' if t > 0.9 else 'smile', blink=blink(t))
    elif SHOT == '06':    # the tablets glow one by one as they bake
        global EMBER
        try: EMBER
        except NameError: EMBER = cel('ember', '#ff8a2a', shade=1.0, k=0.0)
        n = int(len(W['tabs']) * seg(t, 0.2, DUR * 0.85))
        for i, o in enumerate(W['tabs']):
            o.data.materials[0] = EMBER if i < n else W['tabmats'][0]
    elif SHOT == '07':    # the archaeologist brushes, then lifts a tablet
        if t < DUR * 0.55:
            egypt.hide(C['held'])
            Pd = {'spine': (25, 0, 0), 'neck': (10, 0, 0), 'shoulder.R': (-80 + 15 * math.sin(t * 10), 0, -10), 'elbow.R': (-20, 0, 0), 'shoulder.L': (-40, 0, 10), 'elbow.L': (-50, 0, 0)}
            put(C['a'], Pd, ('open', 'open'), expr='neutral', gaze=(0, -0.8), blink=blink(t))
        else:
            egypt.hide(C['held'], False)
            k = back(seg(t, DUR * 0.55, DUR * 0.75))
            put(C['a'], dict(P.P_IDLE, **{'shoulder.R': (-6 - 100 * k, 0, -20), 'elbow.R': (-30, 0, 0)}), ('fist', 'fist'), expr='surprised', mouth='O', gaze=(0.3, 0.2))
    elif SHOT == '08':
        put(C['v'], P.P_THINK, ('open', 'fist'), expr='neutral', gaze=(-0.3, 0.0), blink=blink(t))
    elif SHOT == '11':
        sw = 25 * math.sin(t * 9)
        put(C['v'], dict(P.P_WAVE, **{'shoulder.R': (-160, 0, -25 + sw)}), ('fist', 'open'), expr='happy', mouth='grin', blink=blink(t))
    if SET == 'museum': W['tab'].rotation_euler.z = 0.2 * math.sin(t * 0.8)

cam = bht.Cam()
def camera(t):
    u = seg(t, 0, DUR)
    if SHOT == '01':   cam(lerp3((1.5, -7.0, 2.0), (1.0, -8.0, 4.0), u), (0.5, 8.0, 3.0), 24, ink=1.3)
    elif SHOT == '02': cam(lerp3((0.4, -3.2, 1.3), (0.3, -2.8, 1.3), u), (0.0, -0.4 * u, 1.2), 32, 4.0)
    elif SHOT == '03': cam(lerp3((0.7, -2.6, 1.5), (0.6, -2.3, 1.45), u), (0.55, 0.2, 1.05), 28, 4.0, ink=0.9)
    elif SHOT == '04': cam(lerp3((0.0, -3.6, 1.5), (0.0, -3.0, 1.45), u), (0.0, 1.2, 1.3), 28, 5.0)
    elif SHOT == '05': cam(lerp3((0.0, -4.2, 1.6), (0.3, -3.6, 1.5), u), (0.0, 1.5, 1.2), 26, 5.0, ink=1.1)
    elif SHOT == '06': cam(lerp3((-0.9, -1.2, 1.2), (-0.5, -0.6, 1.25), u), (0.0, 2.0, 1.15), 30, 4.0, ink=0.9)
    elif SHOT == '07': cam(lerp3((1.3, -2.9, 1.4), (0.9, -2.6, 1.3), u), (0.0, -0.5, 0.7), 28, 4.0)
    elif SHOT == '08': cam(lerp3((0.0, -2.6, 1.45), (0.1, -2.3, 1.45), u), (0.45, -0.3, 1.3), 30, 4.0)
    elif SHOT == '09': cam(lerp3((-0.25, -1.3, 1.65), (-0.1, -0.85, 1.55), u), (0.0, 0.0, 1.38), 32, 2.8)
    elif SHOT == '10': cam(lerp3((0.6, -1.8, 1.5), (0.3, -1.4, 1.5), u), (0.0, 0.0, 1.35), 30, 3.2)
    elif SHOT == '11': cam(lerp3((0.3, -2.9, 1.4), (0.3, -2.7, 1.4), u), (0.5, -0.4, 1.25), 32, 4.0)

W = build(); C = build_cast(W); hybrid.set_emit(1.0)
bht.run(S, MODE, SHOT, act, camera)
