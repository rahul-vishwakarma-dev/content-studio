# Big Head Tales: "The Oldest Customer Complaint Is 3,750 Years Old" (Nanni vs Ea-nasir, Ur ~1750 BC).
#   python productions/ea_nasir_complaint/film.py list | still <shot> [t ...] | shot <shot> [f0 f1]
# Sets: city (Ur street + ziggurat), stall (Ea-nasir's copper stall), tablet (Nanni writes), dig (1920s excavation),
#       museum (gallery case). Cast: Nanni, Ea-nasir, a servant, an archaeologist, a museum visitor: cartoon
#       characters with no portrait likeness (nobody knows what they looked like).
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
NANNI = dict(C_['eg_worker'], id='nanni', mat_suffix='_nan', belt='#2f6fb0', collar='#2f6fb0', hat='short')
EANASIR = dict(C_['eg_scribe'], id='eanasir', mat_suffix='_ean', belt='#b8443a', collar='#e0b04e', hat='none', hat_main='#2a1c14',
               face=dict(C_['eg_scribe']['face'], moustache='walrus'))
SERVANT = dict(C_['eg_worker'], id='servant', mat_suffix='_srv', jacket='#9c6440', skin='#9c6440', glove='#7a4b2e')
ARCH = dict(C_['visitor'], id='arch', mat_suffix='_arch', jacket='#c9b38a', jacket_d='#a8936c', trouser='#8a7a5a', skin='#e2b48c',
            face=dict(C_['visitor']['face'], moustache='walrus', skin=(226, 180, 140)))
VIS = dict(C_['visitor'], id='vis', mat_suffix='_vis2', jacket='#3a7fc0', jacket_d='#2c65a0', skin='#f0c49c', hat='bun', hat_main='#6a3a22',
           hat_band='#e0b04e', face=dict(C_['visitor']['face'], moustache='none', lashes=True, skin=(240, 196, 156)))

def nanni(loc, rz):
    R = hybrid.character('nanni', loc, math.radians(rz), NANNI); meso.robe(R, '#2f5f9a'); return R
def eanasir(loc, rz):
    R = hybrid.character('eanasir', loc, math.radians(rz), EANASIR); meso.robe(R, '#8e3a2a'); return R
def helmet(R):     # 1920s sun helmet
    hd = R['J']['head']; m = cel('helmet', '#e6d9b8', shade=0.8)
    h = lathe('helmet', [(0.0, 0.66), (0.18, 0.64), (0.29, 0.55), (0.32, 0.44), (0.42, 0.4), (0.43, 0.38), (0.3, 0.41), (0.0, 0.42)], m, hd, n=40); hull(h, 0.01)
    b = lathe('helmet_band', [(0.3, 0.44), (0.315, 0.45), (0.31, 0.48), (0.29, 0.48)], cel('helmet_band', '#6a5236', shade=0.8), hd, n=40)

# ----------------------------------------------------------------------------- sets
def build():
    W = {}
    if SET in ('city', 'stall', 'tablet'):
        meso.city()
        if SET == 'stall':
            meso.stall((0.0, 0.55, 0.0))
            W['good'] = [meso.ingot(f'good{i}', (-0.45 + i * 0.3, 0.45, 0.8), rot_z=0.3 * i) for i in range(4)]
            for i in range(3): meso.ingot(f'stack{i}', (0.55, 0.65, 0.8 + 0.07 * i), rot_z=0.5 * i)
        if SET == 'tablet':
            tb = box('desk', (1.0, 0.6, 0.62), (0.0, -0.25, 0.31), egypt.M('rock1'), bev=0.05); hull(tb, 0.014)
            W['tab'], W['marks'] = meso.tablet('tab', (0.0, -0.33, 0.78), rot=(math.radians(-70), 0, 0), rows=9, s=1.6)
            for o in W['marks']: o.hide_render = True
            egypt.jar('clayjar', (0.38, -0.2, 0.62), 0.35)
    elif SET == 'dig':
        box('ground', (300, 300, 0.1), (0, 0, -0.05), egypt.M('sand'), bev=0)
        box('trench_floor', (6, 5, 0.1), (0, 0.5, -0.65), egypt.M('rock2'), bev=0)
        for i, (x, y, w, d) in enumerate(((0, 2.4, 6, 0.4), (-2.6, 0.5, 0.4, 4), (2.6, 0.5, 0.4, 4))):   # trench walls (earth)
            b = box(f'trench_wall{i}', (w, d, 1.3), (x, y, -0.0), egypt.M('rock1'), bev=0.05); hull(b, 0.02)
        box('trench_hole', (4.8, 4.0, 0.7), (0, 0.4, -0.3), egypt.M('rock2'), bev=0)   # dug-out pit (lower floor)
        rnd = random.Random(5)
        for i in range(9):      # ruined mud-brick house walls poking up
            x = -1.8 + (i % 3) * 1.6 + rnd.uniform(-0.2, 0.2); y = 0.2 + (i // 3) * 0.9
            b = box(f'ruin{i}', (rnd.choice((0.9, 0.3)), rnd.choice((0.3, 0.8)), rnd.uniform(0.3, 0.7)), (x, y, 0.1), egypt.M(f'mud{i % 3}'), bev=0.04); hull(b, 0.012)
        W['tabs'] = []
        for i in range(6):
            r, mk = meso.tablet(f'dtab{i}', (-0.9 + i * 0.32, -0.25 + 0.15 * (i % 2), 0.52), rot=(math.radians(-80), 0, rnd.uniform(-0.4, 0.4)), rows=6, s=1.2)
            W['tabs'].append(r)
        egypt.basket('dig_basket', (1.4, -0.7, 0.0), 1.0); egypt.hills(40.0)
        for o in bpy.data.objects:
            if o.name == 'peak': o.hide_render = True
        sh = tube('shovel_h', (1.8, -0.5, 1.2), (2.0, -0.3, 0.45), 0.02, 0.02, egypt.M('wood'), None, n=8)
        for o in bpy.data.objects:
            if o.name == 'trench_hole': o.location.z = 0.05; o.scale.z = 0.01
    elif SET == 'museum':
        W.update(museum.gallery())
        W['tab'], _ = meso.tablet('case_tab', (0.0, 0.0, W['case_top'] + 0.3), rot=(math.radians(-10), 0, 0), rows=9, s=1.4)
    return W

# ----------------------------------------------------------------------------- cast
def build_cast(W):
    C = {}
    if SET == 'city':
        C['n'] = nanni((0.0, 0.0, 0.0), 10)
        C['tab'], _ = meso.tablet('carry_tab', (0, -0.05, -0.12), rot=(math.radians(-90), 0, 0), parent=C['n']['J']['wrist.R'], rows=6)
        if SHOT == '02':
            C['x1'] = hybrid.character('x1', (-2.2, 1.6, 0), math.radians(60), SERVANT); meso.robe(C['x1'], '#6a8a3a', fringe=False)
            C['x2'] = hybrid.character('x2', (2.4, 2.2, 0), math.radians(-40), dict(C_['eg_wife'], id='x2', mat_suffix='_x2'))
    elif SET == 'stall':
        C['e'] = eanasir((0.0, 1.15, 0.0), 0)
        if SHOT == '03':
            C['n'] = nanni((0.75, -0.25, 0.0), 145)
            C['purse'] = ball('purse', 0.07, (0, -0.06, -0.1), cel('purse', '#6a3a22', shade=0.78), C['n']['J']['wrist.R'], scale=(1, 1, 1.2))
        if SHOT == '04':
            C['shiny'] = meso.ingot('shiny', (0, -0.08, -0.08), parent=C['e']['J']['wrist.R'])
        if SHOT in ('05', '06'):
            C['s'] = hybrid.character('servant', (1.15, 0.2, 0.0), math.radians(-70), SERVANT)
            C['e']['root'].rotation_euler.z = math.radians(35)
            C['bad'] = [meso.ingot(f'bad{i}', (0, -0.08, -0.06 - 0.05 * i), bad=True, parent=C['s']['J']['wrist.L'], rot_z=i) for i in range(2)]
            for o in C['bad']: o.scale = (0.55 * 1.4, 0.55, 0.55 * 0.6)
            for o in W['good']: egypt.hide(o)
    elif SET == 'tablet':
        C['n'] = nanni((0.0, 0.3, 0.0), 0)
        if SHOT == '07':
            C['sty'] = tube('stylus', (0, -0.04, -0.02), (0.0, 0.05, -0.2), 0.01, 0.006, egypt.M('reed'), C['n']['J']['wrist.R'], n=8)
    elif SET == 'dig':
        C['a'] = hybrid.character('arch', (0.1, -0.7, 0.0), math.radians(-15), ARCH); helmet(C['a'])
        C['held'], _ = meso.tablet('held_tab', (0, -0.06, -0.1), rot=(math.radians(-90), 0, 0), parent=C['a']['J']['wrist.R'], rows=6, s=1.3)
        if SHOT == '09': egypt.hide(C['held'])
    elif SET == 'museum':
        C['v'] = hybrid.character('vis', (0.8, -0.55, 0.0), math.radians(-20), VIS)
        if SHOT == '12': egypt.hide(C['v']['root'])
    return C

P = bht
def act(t):
    u = t / DUR
    if SHOT == '01':      # Nanni stomps down the street, furious, tablet in hand
        Pw, bob = P.walk_pose(t, 2.4)
        Pw['shoulder.R'] = (-70, 0, -20); Pw['elbow.R'] = (-40, 0, 0)
        C['n']['root'].location = (0.0, -0.6 * u, bob)
        put(C['n'], Pw, ('fist', 'fist'), expr='angry', mouth=None if t < 1.0 else talk(t, 6) if t < 2.5 else 'shout', blink=blink(t))
    elif SHOT == '02':
        Pw, bob = P.walk_pose(t, 2.0); Pw['shoulder.R'] = (-70, 0, -20); Pw['elbow.R'] = (-40, 0, 0)
        C['n']['root'].location = (0.0, -1.0 * u, bob); put(C['n'], Pw, ('fist', 'fist'), expr='angry', blink=blink(t))
        for k, d in (('x1', 1), ('x2', -1)):
            Px, b2 = P.walk_pose(t + d, 1.8); C[k]['root'].location.x += 0.004 * d; C[k]['root'].location.z = b2; put(C[k], Px, ('fist', 'fist'), expr='neutral')
    elif SHOT == '03':    # Nanni pays, Ea-nasir takes the purse with a big smile
        k = seg(t, 0.4, 1.2)
        put(C['n'], hybrid.blend(P.P_IDLE, P.P_POINT, k), ('fist', 'fist'), expr='smiling', blink=blink(t))
        put(C['e'], hybrid.blend(P.P_IDLE, dict(P.P_IDLE, **{'shoulder.L': (-80, 0, 30), 'elbow.L': (-20, 0, 0)}), seg(t, 0.9, 1.5)),
            ('open', 'fist'), expr='happy', mouth='grin' if t > 1.6 else 'smile', blink=blink(t))
    elif SHOT == '04':    # holds up a shiny ingot: "fine quality!"
        k = back(seg(t, 0.2, 0.7))
        put(C['e'], dict(P.P_IDLE, **{'shoulder.R': (-6 - 130 * k, 0, -12), 'elbow.R': (-20, 0, 0)}), ('open', 'fist'),
            expr='confident', mouth=talk(t, 7) if 0.8 < t < DUR - 0.6 else 'smirk', blink=blink(t))
        C['shiny'].rotation_euler.z = t * 2.0
    elif SHOT == '05':    # the servant looks at the lumpy green copper, disgusted
        put(C['s'], dict(P.P_IDLE, **{'shoulder.L': (-45, 0, 10), 'elbow.L': (-45, 0, 0)}), ('open', 'fist'),
            expr='confused' if t < DUR * 0.4 else 'angry', gaze=(0.3, -0.6), blink=blink(t))
        put(C['e'], P.P_PROUD, ('fist', 'fist'), expr='confident', blink=blink(t))
    elif SHOT == '06':    # Ea-nasir shoos him away; the servant backs off
        sh = 25 * math.sin(t * 12) * seg(t, 0.2, 0.5)
        put(C['e'], dict(P.P_IDLE, **{'shoulder.R': (-90, 0, -40 + sh), 'elbow.R': (-30, 0, 0)}), ('fist', 'open'), expr='angry', mouth='shout' if t < DUR * 0.6 else 'smirk')
        C['s']['root'].location = lerp3((1.15, 0.2, 0.0), (1.6, -0.6, 0.0), seg(t, 0.6, DUR))
        put(C['s'], P.P_SHOCK, ('open', 'open'), expr='surprised', mouth='O')
    elif SHOT == '07':    # Nanni presses wedges into the clay, angrier with every row
        Pw = {'spine': (-16, 0, 0), 'neck': (-8, 0, 0), 'shoulder.L': (-55, 0, -12), 'elbow.L': (-30, 0, 0),
              'shoulder.R': (-80 + P.wobble(t, 16, 6), 0, 14 + P.wobble(t, 11, 5)), 'elbow.R': (-15, 0, 0)}
        put(C['n'], Pw, ('open', 'fist'), expr='angry', mouth='shout' if t > DUR * 0.55 else talk(t, 7), gaze=(0, -0.7), blink=blink(t))
        n = int(len(W['marks']) * seg(t, 0.2, DUR - 0.3))
        for i, o in enumerate(W['marks']): o.hide_render = i >= n
    elif SHOT == '08':    # holds up the finished tablet: "refund!"
        for o in W['marks']: o.hide_render = False
        k = back(seg(t, 0.15, 0.6))
        put(C['n'], dict(P.P_IDLE, **{'shoulder.R': (-6 - 130 * k, 0, -12), 'elbow.R': (-20, 0, 0)}), ('fist', 'fist'), expr='angry', mouth='shout')
        bpy.context.view_layer.update()
        W['tab'].location = C['n']['J']['wrist.R'].matrix_world.translation + Vector((0, -0.06, 0.12 * k))
        W['tab'].rotation_euler = (math.radians(-90 + 20 * k), 0, 0)
    elif SHOT == '09':    # 1920s dig: the archaeologist brushes the dirt, stoops
        Pd = {'spine': (25, 0, 0), 'neck': (10, 0, 0), 'shoulder.R': (-80 + 15 * math.sin(t * 10), 0, -10), 'elbow.R': (-20, 0, 0), 'shoulder.L': (-40, 0, 10), 'elbow.L': (-50, 0, 0)}
        put(C['a'], Pd, ('open', 'open'), expr='neutral' if t < DUR * 0.6 else 'surprised', gaze=(0, -0.8), blink=blink(t))
    elif SHOT == '10':    # holds a tablet up, eyes wide, then spots another
        k = back(seg(t, 0.1, 0.5))
        put(C['a'], dict(P.P_IDLE, **{'shoulder.R': (-6 - 100 * k, 0, -20), 'elbow.R': (-30, 0, 0)}), ('fist', 'fist'), expr='surprised',
            mouth='O', gaze=(0.3, 0.2) if t < DUR * 0.5 else (-0.5, -0.6))
    elif SHOT == '11':    # reads it and laughs
        put(C['a'], dict(P.P_IDLE, **{'shoulder.R': (-55, 0, 10), 'elbow.R': (-50, 0, 0), 'spine': (4 + 3 * math.sin(t * 14), 0, 0)}), ('open', 'fist'),
            expr='happy', mouth='grin' if t > 0.8 else 'smile', gaze=(0.2, -0.3), blink=blink(t))
    elif SHOT in ('12', '13'):
        if SHOT == '12':
            pass
        else:
            put(C['v'], P.P_CHEEKS, ('open', 'open'), expr='happy', mouth='grin', gaze=(-0.3, 0.0))
            C['v']['root'].location.z = 0.03 * abs(math.sin(t * 12))
        W['tab'].rotation_euler.z = 0.2 * math.sin(t * 0.8)
    elif SHOT == '14':
        sw = 25 * math.sin(t * 9)
        put(C['v'], dict(P.P_WAVE, **{'shoulder.R': (-160, 0, -25 + sw)}), ('fist', 'open'), expr='happy', mouth='grin', blink=blink(t))

cam = bht.Cam()
def camera(t):
    u = seg(t, 0, DUR)
    if SHOT == '01':   cam(lerp3((0.4, -3.2, 1.3), (0.3, -2.8, 1.3), u), (0.0, -0.4 * u, 1.2), 32, 4.0)
    elif SHOT == '02': cam(lerp3((2.5, -7.0, 2.2), (1.5, -7.5, 4.5), u), (0.5, 8.0, 3.0), 24, ink=1.3)
    elif SHOT == '03': cam(lerp3((-1.5, -2.3, 1.4), (-1.3, -2.0, 1.4), u), (0.35, 0.4, 1.2), 26, 4.0)
    elif SHOT == '04': cam(lerp3((0.2, -1.4, 1.45), (0.15, -1.0, 1.5), u), (0.0, 1.15, 1.45), 30, 4.0, ink=0.9)
    elif SHOT == '05': cam(lerp3((0.1, -1.9, 1.35), (0.25, -1.6, 1.3), u), (0.9, 0.3, 1.2), 30, 4.0, ink=0.9)
    elif SHOT == '06': cam(lerp3((-0.2, -2.5, 1.35), (-0.1, -2.8, 1.35), u), (0.6, 0.3, 1.1), 28, 4.0)
    elif SHOT == '07': cam(lerp3((0.7, -1.5, 1.35), (0.5, -1.25, 1.3), u), (0.0, -0.1, 0.95), 30, 4.0, ink=0.9)
    elif SHOT == '08': cam(lerp3((0.3, -2.2, 1.35), (0.2, -1.9, 1.4), u), (0.0, 0.3, 1.35), 30, 4.0)
    elif SHOT == '09': cam(lerp3((1.3, -2.9, 1.4), (1.0, -2.6, 1.2), u), (0.0, -0.5, 0.6), 28, 4.0)
    elif SHOT == '10': cam(lerp3((0.6, -2.9, 1.35), (0.5, -2.6, 1.35), u), (0.05, -0.7, 1.3), 30, 4.0)
    elif SHOT == '11': cam(lerp3((-0.6, -2.8, 1.4), (-0.45, -2.55, 1.4), u), (0.1, -0.7, 1.3), 30, 4.0)
    elif SHOT == '12': cam(lerp3((-0.25, -1.3, 1.65), (-0.1, -0.85, 1.55), u), (0.0, 0.0, 1.38), 32, 2.8)
    elif SHOT == '13': cam(lerp3((0.0, -2.6, 1.45), (0.1, -2.3, 1.45), u), (0.45, -0.3, 1.3), 30, 4.0)
    elif SHOT == '14': cam(lerp3((0.3, -2.9, 1.4), (0.3, -2.7, 1.4), u), (0.5, -0.4, 1.25), 32, 4.0)

W = build(); C = build_cast(W); hybrid.set_emit(1.0)
bht.run(S, MODE, SHOT, act, camera)
