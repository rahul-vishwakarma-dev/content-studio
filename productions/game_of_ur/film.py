# Big Head Tales: "We Can Still Play This 4,500-Year-Old Board Game" (the Royal Game of Ur).
#   python productions/game_of_ur/film.py list | still <shot> [t ...] | shot <shot> [f0 f1]
# Sets: museum (the board in a gallery case), dig (1920s Ur excavation), board (two players in ancient Ur), tablet (a
#       Babylonian scribe writes the rules), kochi (two kids play on a veranda in Kochi, India).
# Cast: generic cartoon players, scribe, archaeologist, kids, museum visitor. The curator who read the rules is not shown.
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
sc, sun = bht.scene(sun_elev=42, sun_azim=-35 if SET != 'museum' else -70, strength=5.0 if SET != 'museum' else 3.5)
cel = hybrid.cel; hull = hybrid.hull
def put(R, P, hands=('fist', 'fist'), **f):
    hybrid.pose(R, P); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **f)
C_ = hybrid.CHARACTERS
P1 = dict(C_['eg_worker'], id='p1', mat_suffix='_p1', belt='#2f6fb0', collar='#2f6fb0')
P2 = dict(C_['eg_scribe'], id='p2', mat_suffix='_p2', belt='#b8443a', collar='#e0b04e', face=dict(C_['eg_scribe']['face'], moustache='walrus'))
ARCH = dict(C_['visitor'], id='arch', mat_suffix='_arch', jacket='#c9b38a', jacket_d='#a8936c', trouser='#8a7a5a', skin='#e2b48c',
            face=dict(C_['visitor']['face'], moustache='walrus', skin=(226, 180, 140)))
VIS = dict(C_['visitor'], id='vis', mat_suffix='_vis2', jacket='#3a7fc0', jacket_d='#2c65a0', skin='#f0c49c', hat='bun', hat_main='#6a3a22',
           hat_band='#e0b04e', face=dict(C_['visitor']['face'], moustache='none', lashes=True, skin=(240, 196, 156)))
KID1 = dict(C_['visitor'], id='kid1', mat_suffix='_kid1', jacket='#f2f0e8', jacket_d='#d8d4c8', trouser='#3a4a7a', skin='#a8744c',
            face=dict(C_['visitor']['face'], moustache='none', skin=(168, 116, 76)), hat='short', hat_main='#1b1513')
KID2 = dict(C_['eg_wife'], id='kid2', mat_suffix='_kid2', jacket='#e8b84a', jacket_d='#c8983a', skin='#9c6a44', glove='#8a5a38',
            face=dict(C_['eg_wife']['face'], skin=(156, 106, 68)))

# ----------------------------------------------------------------------------- the board
ROWS = {0: (0, 1, 2, 3, 6, 7), 1: tuple(range(8)), 2: (0, 1, 2, 3, 6, 7)}
ROSE = {(0, 0), (2, 0), (1, 3), (0, 6), (2, 6)}
def board(name, loc, s=1.0, rot_z=0.0, parent=None, pieces=True):
    """Royal Game of Ur board (3 rows, 20 squares, 5 rosettes), shell-and-lapis look. Returns (root, square centres, pieces)."""
    root = empty(name, loc, (0, 0, rot_z), parent)
    base = cel('ur_base', '#2a2a5a', shade=0.8); sq = cel('ur_sq', '#e8dcc0', shade=0.8); lap = cel('ur_lapis', '#2f4fa8', shade=0.8); red = cel('ur_red', '#b8443a', shade=0.8)
    cells = {}
    q = 0.07 * s
    for r, cols in ROWS.items():
        for c in cols:
            x = (c - 3.5) * q; y = (r - 1) * q; cells[(r, c)] = Vector((x, y, 0.035 * s))
            b = box(f'{name}_b{r}{c}', (q, q, 0.03 * s), (x, y, 0.015 * s), base, root, bev=0.002 * s)
            t = box(f'{name}_t{r}{c}', (q * 0.86, q * 0.86, 0.006 * s), (x, y, 0.032 * s), sq, root, bev=0.001 * s)
            if (r, c) in ROSE:
                for k in range(8):
                    a = k * math.tau / 8; ball(f'{name}_p{r}{c}{k}', 0.011 * s, (x + 0.018 * s * math.cos(a), y + 0.018 * s * math.sin(a), 0.036 * s), red, root, scale=(1, 1, 0.3))
                ball(f'{name}_c{r}{c}', 0.012 * s, (x, y, 0.037 * s), lap, root, scale=(1, 1, 0.4))
            else:
                for k in range(5): ball(f'{name}_d{r}{c}{k}', 0.006 * s, (x + (k % 3 - 1) * 0.016 * s * (1 if k < 3 else 0), y + (0.016 * s if k == 3 else -0.016 * s if k == 4 else 0), 0.036 * s), lap, root, scale=(1, 1, 0.4))
    P = []
    if pieces:
        wm = cel('piece_w', '#f4efe4', shade=0.8); bm = cel('piece_b', '#1b1513', shade=0.85)
        for side, m in ((0, wm), (2, bm)):
            for i in range(3):
                pc = cyl(f'{name}_pc{side}{i}', 0.022 * s, 0.014 * s, (0, 0, 0), m, root, n=16); hull(pc, 0.002 * s); P.append((pc, side))
    return root, cells, P

def dice(name, loc, s=1.0):
    m = cel('ur_die', '#e8dcc0', shade=0.8)
    o = lathe(name, [(0.0, 0.0), (0.03 * s, 0.0), (0.0, 0.045 * s)], m, None, loc=loc, n=3); hull(o, 0.002); return o

# ----------------------------------------------------------------------------- sets
def build():
    W = {}
    if SET in ('board', 'tablet'):
        meso.city()
        tb = box('table', (1.0, 0.7, 0.62), (0.0, -0.25, 0.31), egypt.M('rock1'), bev=0.05); hull(tb, 0.014)
        if SET == 'board':
            W['root'], W['cells'], W['pieces'] = board('bd', (0.0, -0.25, 0.62), 2.2)
            W['dice'] = [dice(f'die{i}', (0.32 + 0.05 * i, -0.45, 0.62), 2.0) for i in range(4)]
        else:
            W['tab'], W['marks'] = meso.tablet('tab', (0.0, -0.33, 0.78), rot=(math.radians(-70), 0, 0), rows=9, s=1.6)
            for o in W['marks']: o.hide_render = True
            board('ref', (-0.3, -0.15, 0.62), 1.3, 0.3, pieces=False)
    elif SET == 'dig':
        box('ground', (300, 300, 0.1), (0, 0, -0.05), egypt.M('sand'), bev=0)
        for i, (x, y, w, d) in enumerate(((0, 2.4, 6, 0.4), (-2.6, 0.5, 0.4, 4), (2.6, 0.5, 0.4, 4))):
            b = box(f'trench_wall{i}', (w, d, 1.3), (x, y, -0.0), egypt.M('rock1'), bev=0.05); hull(b, 0.02)
        rnd = random.Random(5)
        for i in range(7):
            x = -1.8 + (i % 3) * 1.6 + rnd.uniform(-0.2, 0.2); y = 0.6 + (i // 3) * 0.9
            b = box(f'ruin{i}', (rnd.choice((0.9, 0.3)), rnd.choice((0.3, 0.8)), rnd.uniform(0.3, 0.7)), (x, y, 0.1), egypt.M(f'mud{i % 3}'), bev=0.04); hull(b, 0.012)
        for i, (x, y, r) in enumerate(((-0.6, -0.3, 0.3), (0.0, 0.0, -0.2), (0.6, -0.35, 0.5))):
            board(f'dug{i}', (x, y, 0.0), 1.6, r, pieces=False)
        egypt.basket('dig_basket', (1.4, -0.7, 0.0), 1.0); egypt.hills(40.0)
        for o in bpy.data.objects:
            if o.name == 'peak': o.hide_render = True
    elif SET == 'kochi':
        tile = cel('k_tile', '#b8543a', shade=0.78); tile2 = cel('k_tile2', '#a8482e', shade=0.78); wall = cel('k_wall', '#f2efe6', shade=0.8)
        for i in range(12):
            for j in range(10): box(f'kt{i}_{j}', (0.49, 0.49, 0.04), (-3 + i * 0.5, -2.5 + j * 0.5, 0.0), tile if (i + j) % 2 else tile2, bev=0.01)
        box('k_wall', (10, 0.3, 3.2), (0, 2.4, 1.6), wall, bev=0)
        for x in (-1.6, 1.6):
            c = cyl(f'k_pillar{x}', 0.13, 2.6, (x, 1.6, 1.3), cel('k_wood', '#6a3a22', shade=0.78), n=16); hull(c, 0.01)
        box('k_roof', (5, 1.8, 0.15), (0, 1.5, 2.65), cel('k_roofc', '#8a3a2a', shade=0.76), rot=(math.radians(-14), 0, 0), bev=0.03)
        box('k_door', (0.9, 0.1, 2.0), (0.0, 2.24, 1.0), cel('k_doorc', '#3f6a8a', shade=0.8), bev=0.02)
        box('k_grass', (60, 40, 0.1), (0, -22, -0.06), cel('k_grassc', '#5e9a3e', shade=0.75), bev=0)
        for i, (x, y) in enumerate(((-4.5, 0.5), (4.2, 1.0), (-6.0, -4.0), (6.5, -3.0))): egypt.palm(f'kpalm{i}', (x, y, 0), 6.0, (0.1 * (1 if i % 2 else -1), 0.05), seed=i + 2)
        mat = box('k_mat', (1.4, 1.0, 0.02), (0.0, -0.2, 0.03), cel('k_matc', '#d8b86a', shade=0.8), bev=0.005)
        W['root'], W['cells'], W['pieces'] = board('kb', (0.0, -0.2, 0.05), 2.4)
    elif SET == 'museum':
        W.update(museum.gallery())
        W['root'], W['cells'], _ = board('mb', (0.0, 0.0, W['case_top'] + 0.02), 3.2, 0.0, pieces=False)
    return W

# ----------------------------------------------------------------------------- cast
def build_cast(W):
    C = {}
    if SET == 'board':
        C['a'] = hybrid.character('p1', (-0.75, -0.2, 0.0), math.radians(-80), P1); meso.robe(C['a'], '#2f5f9a')
        C['b'] = hybrid.character('p2', (0.75, -0.2, 0.0), math.radians(80), P2); meso.robe(C['b'], '#8e3a2a')
    elif SET == 'tablet' and SHOT != '05':     # 05: just the tablet and the board, nobody at the desk
        C['s'] = hybrid.character('scribe', (0.0, 0.3, 0.0), 0, P2); meso.robe(C['s'], '#6a8a3a', fringe=False)
        C['sty'] = tube('stylus', (0, -0.04, -0.02), (0.0, 0.05, -0.2), 0.01, 0.006, egypt.M('reed'), C['s']['J']['wrist.R'], n=8)
    elif SET == 'dig':
        C['ar'] = hybrid.character('arch', (0.1, -0.9, 0.0), math.radians(-15), ARCH)
    elif SET == 'kochi':
        C['k1'] = hybrid.character('kid1', (-0.85, -0.2, 0.0), math.radians(-80), KID1); C['k1']['root'].scale = (0.8,) * 3
        C['k2'] = hybrid.character('kid2', (0.85, -0.2, 0.0), math.radians(80), KID2); C['k2']['root'].scale = (0.8,) * 3
    elif SET == 'museum' and SHOT in ('01', '10', '11'):
        C['v'] = hybrid.character('vis', (0.85, -0.55, 0.0), math.radians(-20), VIS)
    return C

def place_pieces(t, moving=True):
    """Pieces sit on squares; one hops along the middle row over time."""
    cells = W['cells']; root = W['root']
    path = [(0, 3), (0, 2), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (1, 5)]
    for i, (pc, side) in enumerate(W['pieces']):
        if i == 0 and moving:
            k = t * 1.6; a = int(k) % (len(path) - 1); f = ease(min(1.0, (k - int(k)) * 1.6))
            p0, p1 = cells[path[a]], cells[path[a + 1]]
            pc.location = p0.lerp(p1, f) + Vector((0, 0, 0.06 * math.sin(math.pi * f) * root.scale.x))
        else:
            spot = [(side, 0), (side, 1), (side, 6), (side, 7)][i % 3 + (1 if side == 2 else 0)]
            if spot in cells: pc.location = cells[spot]

P = bht
def act(t):
    u = t / DUR
    if SET in ('board', 'kochi'):
        place_pieces(t)
        A, B = (C['a'], C['b']) if SET == 'board' else (C['k1'], C['k2'])
        lean = {'spine': (18, 0, 0), 'neck': (10, 0, 0), 'shoulder.L': (-40, 0, 12), 'elbow.L': (-50, 0, 0), 'shoulder.R': (-60, 0, -10), 'elbow.R': (-30, 0, 0)}
        mv = dict(lean, **{'shoulder.R': (-75 + 10 * math.sin(t * 6), 0, -10), 'elbow.R': (-15, 0, 0)})
        happy = SHOT in ('07', '08', '09')
        put(A, mv, ('fist', 'fist'), expr='confident' if SHOT != '04' else 'confused', mouth='smirk' if not happy else 'grin', gaze=(0.3, -0.6), blink=blink(t))
        put(B, lean if SHOT != '07' else P.P_CHEEKS, ('fist', 'fist') if SHOT != '07' else ('open', 'open'),
            expr='confused' if SHOT in ('04',) else ('surprised' if SHOT == '07' else 'happy'), mouth='O' if SHOT == '07' else 'smile', gaze=(-0.3, -0.6), blink=blink(t, (0.7, 2.1)))
        if SHOT == '04':
            put(B, P.P_SHRUG, ('open', 'open'), expr='confused', gaze=(0, 0)); put(A, P.P_THINK, ('open', 'fist'), expr='confused')
    elif SET == 'tablet':
        if SHOT == '05':
            for o in W['marks']: o.hide_render = False
            return
        Pw = {'spine': (16, 0, 0), 'neck': (8, 0, 0), 'shoulder.L': (-55, 0, -12), 'elbow.L': (-30, 0, 0),
              'shoulder.R': (-80 + P.wobble(t, 16, 6), 0, 14 + P.wobble(t, 11, 5)), 'elbow.R': (-15, 0, 0)}
        put(C['s'], Pw, ('open', 'fist'), expr='neutral', gaze=(0, -0.7), blink=blink(t))
        n = int(len(W['marks']) * seg(t, 0.2, DUR - 0.3)) if SHOT == '06' else len(W['marks'])
        for i, o in enumerate(W['marks']): o.hide_render = i >= n
    elif SET == 'dig':
        if t < DUR * 0.6:
            Pd = {'spine': (25, 0, 0), 'neck': (10, 0, 0), 'shoulder.R': (-80 + 15 * math.sin(t * 10), 0, -10), 'elbow.R': (-20, 0, 0), 'shoulder.L': (-40, 0, 10), 'elbow.L': (-50, 0, 0)}
            put(C['ar'], Pd, ('open', 'open'), expr='neutral', gaze=(0, -0.8), blink=blink(t))
        else: put(C['ar'], P.P_CHEEKS, ('open', 'open'), expr='surprised', mouth='O', gaze=(0, -0.6))
    elif SET == 'museum':
        if 'v' in C:
            if SHOT == '11':
                put(C['v'], dict(P.P_WAVE, **{'shoulder.R': (-160, 0, -25 + 25 * math.sin(t * 9))}), ('fist', 'open'), expr='happy', mouth='grin', blink=blink(t))
            else: put(C['v'], P.P_THINK if SHOT == '10' else P.P_CHEEKS, ('open', 'fist'), expr='happy', mouth='smile' if SHOT == '10' else 'O', gaze=(-0.3, -0.2), blink=blink(t))
        W['root'].rotation_euler.z = 0.15 * math.sin(t * 0.7)

cam = bht.Cam()
def camera(t):
    u = seg(t, 0, DUR)
    if SHOT == '01':   cam(lerp3((0.0, -1.2, 1.75), (0.0, -0.8, 1.6), u), (0.0, 0.0, 1.1), 32, 2.8)
    elif SHOT == '02': cam(lerp3((1.3, -3.0, 1.5), (0.9, -2.7, 1.3), u), (0.0, -0.3, 0.3), 28, 4.0)
    elif SHOT in ('03', '07'): cam(lerp3((0.15, -1.15, 1.25), (0.05, -0.95, 1.15), u), (0.0, -0.25, 0.65), 32, 2.4, ink=0.8)
    elif SHOT == '04': cam(lerp3((0.0, -2.6, 1.3), (0.0, -2.3, 1.3), u), (0.0, -0.2, 1.0), 28, 4.0)
    elif SHOT == '05': cam(lerp3((0.3, -1.2, 1.15), (0.2, -1.0, 1.05), u), (-0.05, -0.25, 0.7), 32, 2.4, ink=0.8)
    elif SHOT == '06': cam(lerp3((0.8, -1.8, 1.4), (0.6, -1.5, 1.35), u), (0.0, -0.1, 0.95), 28, 4.0, ink=0.9)
    elif SHOT in ('08', '09'): cam(lerp3((0.0, -2.8, 1.25), (0.2, -2.4, 1.2), u), (0.0, -0.1, 0.6), 28, 4.0)
    elif SHOT == '10': cam(lerp3((-0.3, -2.4, 1.5), (-0.1, -2.1, 1.5), u), (0.35, -0.2, 1.2), 30, 4.0)
    elif SHOT == '11': cam(lerp3((0.3, -2.9, 1.4), (0.3, -2.7, 1.4), u), (0.5, -0.4, 1.25), 32, 4.0)

W = build(); C = build_cast(W); hybrid.set_emit(1.0)
bht.run(S, MODE, SHOT, act, camera)
