# Big Head Tales: "Ancient Rome Had Fast Food" (Pompeii's thermopolia; the Regio V snack bar dug up from 2019).
#   python productions/pompeii_fast_food/film.py list | still <shot> [t ...] | shot <shot> [f0 f1]
# Sets: street (Pompeii street, sets/rome.py), counter (a thermopolium counter with jars and painted panels),
#       erupt (the street under Vesuvius' ash cloud), dig (the counter half-buried in grey ash, archaeologist).
# Cast: a Roman cook, two customers, an archaeologist: generic cartoon characters.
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
from sets import rome, egypt
ERUPT = SET == 'erupt'
sc, sun = bht.scene(sun_elev=18 if ERUPT else 44, sun_azim=-35, strength=3.5 if ERUPT else 5.0, world=(0.42, 0.36, 0.34) if ERUPT else None)
if ERUPT: sun.data.color = (1.0, 0.7, 0.5)
cel = hybrid.cel; hull = hybrid.hull
def put(R, P, hands=('fist', 'fist'), **f):
    hybrid.pose(R, P); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **f)
C_ = hybrid.CHARACTERS
ARCH = dict(C_['visitor'], id='arch', mat_suffix='_arch', jacket='#d88a3a', jacket_d='#b8702a', trouser='#5a5a62', skin='#e8b892',
            face=dict(C_['visitor']['face'], moustache='none', lashes=True, skin=(232, 184, 146)), hat='bun', hat_main='#3a2418', hat_band='#d88a3a')

# ----------------------------------------------------------------------------- props
def counter(ash=False):
    """L-shaped masonry counter at the origin (front faces -Y), 4 jar mouths in the top, painted front panels.
    Returns the jar mouth positions (world) and the panel roots."""
    W = {}
    top_m = cel('ctr_top', '#e8e0d0', shade=0.8); front = cel('ctr_front', '#c8402e', shade=0.76); yel = cel('ctr_yel', '#e8b84a', shade=0.78)
    b = box('ctr', (2.2, 0.7, 0.95), (0, 0.6, 0.475), front, bev=0.03); hull(b, 0.014)
    b2 = box('ctr_side', (0.7, 1.3, 0.95), (1.45, 1.0, 0.475), front, bev=0.03); hull(b2, 0.014)
    t = box('ctr_slab', (2.3, 0.78, 0.06), (0, 0.6, 0.98), top_m, bev=0.02); hull(t, 0.008)
    box('ctr_slab2', (0.78, 1.38, 0.06), (1.45, 1.0, 0.98), top_m, bev=0.02)
    dark = cel('jar_dark', '#2a1a12', shade=0.9, k=0.1); rim = cel('jar_rim', '#b8643a', shade=0.76)
    W['jars'] = []
    for i, x in enumerate((-0.75, -0.25, 0.25, 0.75)):
        r = lathe(f'jar_rim{i}', [(0.12, 1.0), (0.17, 1.0), (0.17, 1.03), (0.12, 1.03)], rim, None, n=28); r.location = (x, 0.6, 0); hull(r, 0.005)
        cyl(f'jar_hole{i}', 0.12, 0.01, (x, 0.6, 1.025), dark, n=24); W['jars'].append(Vector((x, 0.6, 1.05)))
    # painted panels on the front (yellow frames): nymph on a seahorse, two ducks, a rooster; a dog on the side
    P = []
    def panel(name, x, col):
        fr = box(name, (0.62, 0.02, 0.6), (x, 0.24, 0.5), yel, bev=0.005)
        bg = box(name + '_bg', (0.54, 0.02, 0.52), (x, 0.235, 0.5), cel(name + '_c', col, shade=0.8), bev=0.003); return fr
    panel('p_nymph', -0.72, '#4f8fb0'); panel('p_ducks', 0.0, '#e8dcc0'); panel('p_rooster', 0.72, '#e8dcc0')
    g = cel('seahorse', '#3f8f5a', shade=0.8); sk = cel('nymph_skin', '#f0c49c', shade=0.8)
    for k in range(6):   # seahorse: curling body
        a = k * 0.55; ball(f'sh{k}', 0.05 - 0.005 * k, (-0.72 + 0.1 * math.sin(a), 0.22, 0.42 + 0.06 * k * math.cos(a * 0.5)), g, None, scale=(1, 0.3, 1))
    ball('nymph_body', 0.05, (-0.7, 0.22, 0.6), sk, None, scale=(0.8, 0.3, 1.4)); ball('nymph_head', 0.035, (-0.7, 0.22, 0.7), sk, None, scale=(1, 0.3, 1))
    for i, x in enumerate((-0.12, 0.12)):    # mallards: green head, brown body
        ball(f'duck{i}', 0.07, (x, 0.22, 0.42), cel('duck_body', '#8a6a4a', shade=0.8), None, scale=(1.4, 0.3, 0.8))
        ball(f'duckh{i}', 0.04, (x + 0.08, 0.22, 0.5), cel('duck_head', '#2f8a4a', shade=0.8), None, scale=(1, 0.3, 1))
        ball(f'duckb{i}', 0.018, (x + 0.12, 0.22, 0.5), yel, None, scale=(1.6, 0.3, 0.6))
    ball('rooster', 0.08, (0.72, 0.22, 0.45), cel('rooster', '#e8e0d0', shade=0.8), None, scale=(1.1, 0.3, 1))
    ball('rooster_h', 0.04, (0.78, 0.22, 0.57), cel('rooster', '#e8e0d0', shade=0.8), None, scale=(1, 0.3, 1))
    ball('rooster_comb', 0.025, (0.78, 0.22, 0.62), cel('comb', '#d8302a', shade=0.8), None, scale=(1.4, 0.3, 0.8))
    for k in range(4): tube(f'rtail{k}', (0.66, 0.22, 0.48), (0.56 - 0.02 * k, 0.22, 0.6 - 0.06 * k), 0.012, 0.006, cel('rtail', '#2a3a6a', shade=0.8), None, n=5)
    # dog on the side panel (faces -X)
    box('p_dog', (0.02, 0.9, 0.55), (1.09, 1.0, 0.5), yel, bev=0.005); box('p_dog_bg', (0.02, 0.82, 0.47), (1.085, 1.0, 0.5), cel('p_dog_c', '#e8dcc0', shade=0.8), bev=0.003)
    dg = cel('dog', '#4a3a2e', shade=0.8)
    ball('dog_body', 0.1, (1.07, 1.0, 0.45), dg, None, scale=(0.3, 1.6, 0.7)); ball('dog_head', 0.06, (1.07, 0.8, 0.55), dg, None, scale=(0.3, 1.2, 1))
    for k, y in enumerate((0.88, 0.96, 1.06, 1.14)): tube(f'dog_leg{k}', (1.07, y, 0.4), (1.07, y, 0.3), 0.012, 0.012, dg, None, n=5)
    tube('dog_lead', (1.07, 0.75, 0.55), (1.07, 0.6, 0.75), 0.005, 0.005, cel('lead', '#c8402e', shade=0.8), None, n=4)
    # back shelf with amphorae + a small fire for hot food
    for i in range(3): rome.amphora(f'ctr_amph{i}', (-0.8 + i * 0.4, 1.8, 0.03), 0.9)
    if ash:
        a = cel('ash', '#8e8a86', shade=0.8)
        box('ash_floor', (30, 30, 0.5), (0, 0, 0.05), a, bev=0)
        for i in range(6): ball(f'ash_heap{i}', 0.7, (-2.5 + i, 1.6 + 0.4 * (i % 2), 0.1), a, None, scale=(1.3, 1, 0.5))
    return W

FOODS = {}
def food_icons():
    """Duck, fish, pork, snail icons that pop out of the jars in shot 08."""
    out = []
    yel = cel('f_duck', '#f2c94a', shade=0.8); org = cel('f_beak', '#e8802a', shade=0.8)
    r = empty('i_duck', (0, 0, 0)); ball('i_duck_b', 0.09, (0, 0, 0), yel, r, scale=(1.3, 1, 0.9)); ball('i_duck_h', 0.055, (0.08, 0, 0.09), yel, r); ball('i_duck_k', 0.025, (0.14, 0, 0.08), org, r, scale=(1.6, 1, 0.5)); out.append(r)
    fm = cel('f_fish', '#6fa8c8', shade=0.8)
    r = empty('i_fish', (0, 0, 0)); ball('i_fish_b', 0.09, (0, 0, 0), fm, r, scale=(1.6, 0.5, 0.8)); ball('i_fish_t', 0.05, (-0.15, 0, 0), fm, r, scale=(0.6, 0.3, 1.2)); out.append(r)
    pm = cel('f_pig', '#f0a0a8', shade=0.8)
    r = empty('i_pig', (0, 0, 0)); ball('i_pig_b', 0.09, (0, 0, 0), pm, r, scale=(1.3, 1, 1)); ball('i_pig_s', 0.035, (0.12, 0, 0.0), pm, r, scale=(0.6, 1, 0.8))
    for sx in (-1, 1): ball(f'i_pig_e{sx}', 0.025, (0.05, sx * 0.05, 0.09), pm, r, scale=(1, 0.5, 1.4))
    out.append(r)
    sm = cel('f_snail', '#c89a5a', shade=0.8); sb = cel('f_snailb', '#b8a88a', shade=0.8)
    r = empty('i_snail', (0, 0, 0)); ball('i_snail_s', 0.08, (0, 0, 0.05), sm, r, scale=(1, 0.7, 1)); ball('i_snail_b', 0.05, (0.05, 0, -0.02), sb, r, scale=(2.2, 0.8, 0.6)); out.append(r)
    for o in out: o.scale = (0.001,) * 3
    return out

def vesuvius():
    m = cel('vesuvius', '#6a5a4e', shade=0.74)
    v = lathe('vesuvius', [(0.0, 0.0), (60.0, 0.0), (30.0, 14.0), (10.0, 24.0), (8.0, 25.0), (0.0, 24.0)], m, None, n=48); v.location = (10, 140, -2); hull(v, 0.2)

ASH = []
def ash_cloud():
    m = cel('ash_cloud', '#3a3230', shade=0.9, k=0.1)
    rnd = random.Random(3)
    for i in range(14):
        o = ball(f'cloud{i}', rnd.uniform(5, 10), (10 + rnd.uniform(-15, 15), 140 + rnd.uniform(-8, 8), 30 + i * 4), m, None, scale=(1.4, 1, 0.8)); ASH.append((o, o.location.copy(), i))
    m2 = cel('ash_fleck', '#d8d0c8', shade=1.0, k=0.0)
    for i in range(60):
        o = ball(f'fleck{i}', 0.03, (rnd.uniform(-4, 4), rnd.uniform(-2, 6), rnd.uniform(0, 5)), m2, None); ASH.append((o, o.location.copy(), -1 - i))

# ----------------------------------------------------------------------------- sets
def build():
    W = {}
    if SET in ('street', 'erupt'):
        rome.street()
        if SET == 'erupt': vesuvius(); ash_cloud()
        else: vesuvius()
        if SET == 'street':
            c = counter(); W.update(c)
            for o in bpy.data.objects:
                if o.name.startswith(('ctr', 'jar_', 'p_', 'sh', 'nymph', 'duck', 'rooster', 'rtail', 'dog')) and o.parent is None:
                    o.location.x += 2.6; o.location.y += 1.4
    elif SET in ('counter', 'dig'):
        rome.street(); W.update(counter(ash=SET == 'dig'))
        if SHOT == '08': W['icons'] = food_icons()
        if SET == 'dig':
            for o in bpy.data.objects:
                if o.name.startswith(('house', 'insula', 'col', 'portico', 'fountain', 'amph')): o.hide_render = True
            egypt.basket('dig_basket', (-1.2, -0.6, 0.3), 1.0, fill=False)
    return W

# ----------------------------------------------------------------------------- cast
def build_cast(W):
    C = {}
    if SET == 'street':
        if SHOT in ('01', '02', '11', '12'):
            C['cook'] = rome.roman('cook', (2.6, 2.3, 0.0), 0, tunic='#e8dcc0', skin='#c8946a', hair='#2a1c14')
        C['a'] = rome.roman('cust1', (0.0, -0.3, 0.0), 20, tunic='#3a7fc0', skin='#e2b48c')
        if SHOT in ('02', '10', '11'):
            C['b'] = rome.roman('cust2', (-1.2, 0.2, 0.0), -10, tunic='#6a8a3a', skin='#b5794f', hair='#1b1513')
        C['bowl'] = lathe('bowl', [(0.0, -0.04), (0.08, -0.04), (0.1, 0.02), (0.09, 0.025), (0.0, -0.02)], cel('bowl', '#b8643a', shade=0.78), C['a']['J']['wrist.R'], loc=(0, -0.05, -0.08), n=20)
    elif SET == 'counter':
        C['cook'] = rome.roman('cook', (0.0, 1.35, 0.0), 0, tunic='#e8dcc0', skin='#c8946a', hair='#2a1c14')
        if SHOT == '04': C['a'] = rome.roman('cust1', (-0.4, -0.55, 0.0), 160, tunic='#3a7fc0', skin='#e2b48c')
        C['ladle'] = tube('ladle', (0, -0.04, -0.02), (0.0, 0.05, -0.3), 0.012, 0.01, egypt.M('wood'), C['cook']['J']['wrist.R'], n=8)
    elif SET == 'erupt':
        C['a'] = rome.roman('cust1', (0.0, -0.3, 0.0), 160, tunic='#3a7fc0', skin='#e2b48c')
        C['b'] = rome.roman('cust2', (-1.0, 0.0, 0.0), 170, tunic='#6a8a3a', skin='#b5794f', hair='#1b1513')
    elif SET == 'dig':
        C['ar'] = hybrid.character('arch', (0.3, -0.55, 0.3), math.radians(-10), ARCH)
    return C

P = bht
def act(t):
    u = t / DUR
    for o, base, i in ASH:
        if i >= 0: o.location = base + Vector((2 * math.sin(t * 0.3 + i), 0, 1.5 * t + 0.5 * math.sin(t + i)))
        else: o.location = Vector((base.x + 0.2 * math.sin(t + i), base.y, (base.z - 0.6 * t) % 5.0))
    if SET == 'street':
        if 'cook' in C: put(C['cook'], dict(P.P_IDLE, **{'shoulder.R': (-60, 0, -20), 'elbow.R': (-40, 0, 0)}), ('fist', 'open'), expr='happy', mouth=talk(t, 6) if SHOT in ('01',) else 'smile', blink=blink(t))
        k = seg(t, 0.2, 0.8)
        put(C['a'], dict(P.P_IDLE, **{'shoulder.R': (-70 * k - 5, 0, -15), 'elbow.R': (-70 * k, 0, 0), 'neck': (-10 * k, 0, 0)}), ('fist', 'fist'),
            expr='happy', mouth='grin' if SHOT in ('11', '12') else ('O' if 1.0 < t < 1.4 else 'smile'), gaze=(0, -0.4 * k), blink=blink(t))
        if SHOT == '12': put(C['a'], dict(P.P_WAVE, **{'shoulder.L': (-160, 0, 25 + 25 * math.sin(t * 9))}), ('open', 'fist'), expr='happy', mouth='grin')
        if 'b' in C:
            Pw, bob = P.walk_pose(t, 2.0); C['b']['root'].location = (-1.2 + 0.5 * u, 0.2, bob); C['b']['root'].rotation_euler.z = math.radians(-80)
            put(C['b'], Pw, ('fist', 'fist'), expr='happy' if SHOT != '10' else 'surprised', blink=blink(t))
    elif SET == 'counter':
        stir = 25 * math.sin(t * 6)
        Pc = {'spine': (12, 0, 0), 'shoulder.R': (-70, 0, -10 + stir), 'elbow.R': (-40, 0, 0), 'shoulder.L': (-30, 0, 20), 'elbow.L': (-60, 0, 0)}
        if SHOT == '07': Pc = dict(P.P_ARMS_OUT); Pc['spine'] = (0, 0, 0)
        if SHOT == '09': Pc = dict(P.P_IDLE, **{'shoulder.R': (-140, 0, -20), 'elbow.R': (-20, 0, 0)})
        put(C['cook'], Pc, ('fist', 'fist' if SHOT != '07' else 'open'), expr='happy' if SHOT != '09' else 'confident',
            mouth='grin' if SHOT in ('07', '09') else talk(t, 6) if SHOT == '03' else 'smile', gaze=(0, -0.5) if SHOT in ('03', '08') else (0, 0), blink=blink(t))
        if SHOT == '09': C['ladle'].hide_render = True
        if 'a' in C: put(C['a'], P.P_POINT, ('fist', 'fist'), expr='happy', mouth=talk(t, 7), blink=blink(t))
        if SHOT == '08':
            for i, (ic, jp) in enumerate(zip(W['icons'], W['jars'])):
                k = back(seg(t, 0.4 + i * DUR * 0.18, 0.8 + i * DUR * 0.18))
                ic.location = jp + Vector((0, 0, 0.05 + 0.35 * k + 0.03 * math.sin(t * 5 + i))); ic.scale = (max(0.001, 1.3 * k),) * 3
                ic.rotation_euler.z = math.radians(-90) + 0.3 * math.sin(t * 3 + i)
    elif SET == 'erupt':
        for k_, R in (('a', C['a']), ('b', C['b'])):
            put(R, P.P_SHOCK, ('open', 'open'), expr='surprised', mouth='O', gaze=(0, 0.6))
            R['root'].location.y += 0.0
    elif SET == 'dig':
        Pd = {'spine': (25, 0, 0), 'neck': (10, 0, 0), 'shoulder.R': (-80 + 15 * math.sin(t * 10), 0, -10), 'elbow.R': (-20, 0, 0), 'shoulder.L': (-40, 0, 10), 'elbow.L': (-50, 0, 0)}
        if t > DUR * 0.6: Pd = P.P_CHEEKS
        put(C['ar'], Pd, ('open', 'open'), expr='neutral' if t < DUR * 0.6 else 'surprised', mouth=None if t < DUR * 0.6 else 'O', gaze=(0, -0.7), blink=blink(t))

cam = bht.Cam()
def camera(t):
    u = seg(t, 0, DUR)
    if SHOT == '01':   cam(lerp3((-1.5, -6.5, 1.8), (-0.5, -5.0, 1.6), u), (1.6, 2.0, 1.4), 26, 5.0)
    elif SHOT == '02': cam(lerp3((0.8, -3.4, 1.4), (1.4, -2.8, 1.4), u), (2.4, 1.8, 1.1), 28, 4.0)
    elif SHOT in ('03', '08'): cam(lerp3((0.0, -1.6, 1.9), (0.0, -1.3, 1.8), u), (0.0, 0.8, 1.0), 30, 4.0, ink=0.9)
    elif SHOT == '04': cam(lerp3((-1.6, -2.4, 1.4), (-1.3, -2.1, 1.4), u), (0.0, 0.6, 1.1), 28, 4.0)
    elif SHOT == '05': cam(lerp3((0.0, -6.0, 1.4), (0.0, -7.0, 2.5), u), (3.0, 60.0, 18.0), 24, ink=1.3)
    elif SHOT == '06': cam(lerp3((0.8, -2.6, 1.5), (0.6, -2.3, 1.4), u), (0.2, 0.4, 0.8), 28, 4.0)
    elif SHOT == '07': cam(lerp3((-0.9, -1.3, 0.75), (0.9, -1.3, 0.75), u), (lerp3((-0.7, 0.3, 0.5), (0.8, 0.3, 0.5), u)), 32, 3.0, ink=0.8)
    elif SHOT == '09': cam(lerp3((0.4, -1.8, 1.6), (0.3, -1.5, 1.6), u), (0.0, 1.3, 1.5), 30, 4.0)
    elif SHOT == '10': cam(lerp3((-2.0, -7.5, 2.4), (2.0, -7.5, 2.4), u), (0.0, 3.0, 1.6), 24, ink=1.2)
    elif SHOT in ('11', '12'): cam(lerp3((0.3, -3.0, 1.4), (0.2, -2.7, 1.4), u), (0.4, 0.5, 1.2), 30, 4.0)

W = build(); C = build_cast(W); hybrid.set_emit(1.0)
bht.run(S, MODE, SHOT, act, camera)
