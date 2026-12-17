# Big Head Tales: "Ancient Egypt's Pregnancy Test Used Wheat and Barley" (toon3d V6 hybrid, bht kit).
#   python productions/egypt_pregnancy_test/film.py list | still <shot> [t ...] | shot <shot> [f0 f1]
# Sets: village (mud-brick street, sets/egypt.py), bags (close on the two grain bags), scribe (a doctor-scribe's table),
#       lab (1963 lab, sets/lab.py). Cast: a village woman (eg_wife), her husband (eg_worker), a scribe (eg_scribe),
#       a 1963 scientist (generic): all fictional, no real people.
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
from sets import egypt, lab
sc, sun = bht.scene(sun_elev=40 if SET != 'lab' else 55, sun_azim=-30 if SET != 'lab' else -60)
cel = hybrid.cel; hull = hybrid.hull
put = lambda R, P, hands=('fist', 'fist'), **f: (hybrid.pose(R, P), hybrid.hand(R, 'L', hands[0]), hybrid.hand(R, 'R', hands[1]), hybrid.set_face(R, **f))

# ----------------------------------------------------------------------------- props
GREEN = None
def sprouts(name, base, n=9, r=0.09, h=0.22, seed=1):
    """A tuft of green blades on top of a bag/tray cell; grow(k) scales them 0..1."""
    global GREEN
    GREEN = GREEN or cel('sprout', '#6cc04a', shade=0.75)
    rnd = random.Random(seed); root = empty(name, base)
    for i in range(n):
        a = rnd.uniform(0, math.tau); rr = rnd.uniform(0, r); hh = h * rnd.uniform(0.6, 1.1)
        p0 = Vector((rr * math.cos(a), rr * math.sin(a), 0)); p1 = p0 + Vector((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), hh))
        b = tube(f'{name}_b{i}', p0, p1, 0.012, 0.004, GREEN, root, n=6); hull(b, 0.003)
    root.scale = (1, 1, 0.001); return root

def grow(root, k):
    k = max(0.001, min(1.0, k)); root.scale = (0.6 + 0.4 * k, 0.6 + 0.4 * k, k)

def stalk(name, parent, ear='#e2c25a', bearded=False):
    """A cereal stalk held in the hand: stem + ear (barley = bearded, wheat = plump)."""
    st = cel(name + '_stem', '#c9a650', shade=0.78); em = cel(name + '_ear', ear, shade=0.78)
    root = empty(name, (0, -0.03, -0.04), (0, 0, 0), parent)
    t = tube(name + '_s', (0, 0, 0.1), (0, 0, -0.42), 0.007, 0.006, st, root, n=6); hull(t, 0.003)
    e = ball(name + '_e', 0.035, (0, 0, -0.47), em, root, scale=(0.8, 0.8, 2.0 if not bearded else 1.6)); hull(e, 0.004)
    if bearded:
        for k in range(7):
            a = k * 0.9; aw = tube(f'{name}_aw{k}', (0.02 * math.cos(a), 0.02 * math.sin(a), -0.44 - 0.012 * k),
                                   (0.07 * math.cos(a), 0.07 * math.sin(a), -0.6 - 0.01 * k), 0.003, 0.002, st, root, n=4)
    return root

# ----------------------------------------------------------------------------- sets
def build_village():
    egypt.village(props=SHOT not in ('03', '04', '05'))
    W = {}
    W['bagW'] = egypt.grain_bag('bag_wheat', (-0.26, -0.42, 0), 1.0)
    W['bagB'] = egypt.grain_bag('bag_barley', (0.27, -0.4, 0), 1.0, mat=cel('linen2', '#b89c72', shade=0.76), rot_z=0.5, grain='#d7b25a')
    for k, b in (('W', W['bagW']), ('B', W['bagB'])):
        W['sp' + k] = sprouts(f'sp{k}', (b.location.x, b.location.y, 0.3), seed=3 if k == 'W' else 7)
    if SET == 'scribe':
        tb = box('table', (1.1, 0.7, 0.56), (0.15, -0.3, 0.28), egypt.M('rock1'), bev=0.05); hull(tb, 0.014)
        W['scroll'] = egypt.scroll('scroll', (0.15, -0.35, 0.57), 0.62, 0.36)
        W['scroll_ink'] = []
        ink = cel('scroll_ink', '#2a1c14', shade=0.9, k=0.1)
        for i in range(6):     # lines of hieratic-like strokes that appear as he writes
            row = []
            for j in range(8):
                o = box(f'ink{i}_{j}', (0.035, 0.012, 0.002), (-0.22 + j * 0.06, 0.13 - i * 0.05, 0.004), ink, W['scroll'], bev=0)
                o.hide_render = True; row.append(o)
            W['scroll_ink'].append(row)
        egypt.jar('inkjar', (-0.3, -0.15, 0.56), 0.25)
        for o in (W['bagW'], W['bagB']): o.location.x += 1.6; o.location.y += 0.35
        for k in ('spW', 'spB'): W[k].location.x += 1.6; W[k].location.y += 0.35
    return W

def build_lab():
    W = lab.room()
    W['trays'] = []
    for i, x in enumerate((-0.55, 0.0, 0.55)):
        root, cells = lab.tray(f'tray{i}', (x, 1.55, 0.96), rows=2, cols=3)
        sp = [sprouts(f'tsp{i}_{c}', (x + cx, 1.55 + cy, 1.03), n=5, r=0.03, h=0.13, seed=i * 10 + c) for c, (cx, cy, cz) in enumerate(cells)]
        W['trays'].append(sp)
    W['jar'] = lab.flask('sample', (1.0, 1.5, 0.96), 1.1, 'liq2')
    return W

# ----------------------------------------------------------------------------- cast
def build_cast(W):
    C = {}
    if SET in ('village', 'bags'):
        C['w'] = hybrid.character('woman', (0.0, 0.25, 0.0), math.radians(8), 'eg_wife')
        if SHOT in ('01',):
            C['hW'] = egypt.grain_bag('held_w', (0, -0.05, -0.2), 0.75, parent=C['w']['J']['wrist.L'])
            C['hB'] = egypt.grain_bag('held_b', (0, -0.05, -0.2), 0.75, mat=cel('linen2', '#b89c72', shade=0.76), parent=C['w']['J']['wrist.R'], grain='#d7b25a')
            for b in (W['bagW'], W['bagB'], W['spW'], W['spB']): egypt.hide(b)
        if SHOT == '02':
            C['pot'] = egypt.jar('pour_jar', (0.0, -0.06, -0.05), 0.35, parent=C['w']['J']['wrist.R'])
            m = cel('drop', '#bfe0ea', shade=0.9, k=0.1)
            C['drops'] = [ball(f'drop{i}', 0.008, (0, 0, -9), m, None, scale=(1, 1, 2.2)) for i in range(6)]
        if SHOT in ('03', '04', '05'):
            C['w']['root'].location = (0.0, 0.3, 0.0)      # standing just behind the bags
        if SHOT in ('12', '13'):
            C['h'] = hybrid.character('husband', (-0.9, 0.35, 0.0), math.radians(25), 'eg_worker')
            C['w']['root'].location = (0.25, 0.3, 0.0)
    elif SET == 'scribe':
        C['s'] = hybrid.character('scribe', (0.15, 0.25, 0.0), 0.0, 'eg_scribe')
        C['pen'] = tube('pen', (0, -0.04, -0.02), (0.0, 0.1, -0.2), 0.01, 0.007, egypt.M('reed'), C['s']['J']['wrist.R'], n=8)
        if SHOT == '07':
            C['barley'] = stalk('barley', C['s']['J']['wrist.R'], '#d9b85a', bearded=True)
            C['wheat'] = stalk('wheat', C['s']['J']['wrist.L'], '#e8c86a')
            C['pen'].hide_render = True
    elif SET == 'lab':
        C['sci'] = hybrid.character('sci', (-1.05, 1.0, 0.0), math.radians(-35), 'scientist')
        C['pen'] = cyl('dropper', 0.012, 0.16, (0, -0.03, -0.08), cel('dropper', '#bfe3e6', shade=0.85), C['sci']['J']['wrist.R'], n=10)
    return C

# ----------------------------------------------------------------------------- acting (t = seconds into the shot)
P = bht
def act(t):
    u = t / DUR
    if SHOT == '01':      # holds up the two bags, proud
        k = back(seg(t, 0.1, 0.6))
        Pz = hybrid.blend(P.P_IDLE, {'shoulder.L': (-75, 0, 40), 'elbow.L': (-25, 0, 0), 'shoulder.R': (-75, 0, -40), 'elbow.R': (-25, 0, 0)}, k)
        put(C['w'], Pz, ('fist', 'fist'), expr='happy', mouth='grin' if t > 0.6 else 'smile', blink=blink(t))
    elif SHOT == '02':    # bends over the bags and waters them from a small jar
        Pp = {'spine': (-12, 0, 0), 'neck': (-14, 0, 0), 'shoulder.R': (-70, 0, -8), 'elbow.R': (-25, 0, 0), 'shoulder.L': (-30, 0, 20), 'elbow.L': (-60, 0, 0)}
        k = seg(t, 0.3, 1.0); put(C['w'], hybrid.blend(P.P_IDLE, Pp, k), ('open', 'fist'), expr='smiling', gaze=(0.2, -0.7), blink=blink(t))
        sw = 0.5 * (1 - math.cos(min(1, max(0, (t - 1.0) / max(0.1, DUR - 1.8))) * math.pi))   # move from the wheat bag to the barley bag
        C['w']['root'].rotation_euler.z = math.radians(8 - 30 * sw + 15)
        bpy.context.view_layer.update(); jp = C['pot'].matrix_world.translation
        for i, d in enumerate(C['drops']):
            ph = ((t * 2.6 + i / len(C['drops'])) % 1.0)
            d.location = (jp.x, jp.y - 0.06, jp.z - 0.08 - jp.z * 0.55 * ph) if t > 1.0 else (0, 0, -9)
    elif SHOT == '03':    # sits and waits, taps her chin, the light shifts (days pass)
        put(C['w'], dict(P.P_THINK, spine=(-8, 0, 0)), ('open', 'fist'),
            expr='neutral' if t < DUR * 0.5 else 'confused', gaze=(0.0, -0.6), blink=blink(t, (0.6, 1.6, 2.3)))
        sun.rotation_euler.z = math.radians(-30 + 80 * u)
    elif SHOT == '04':    # sprouts pop up, she jumps up and cheers
        k = seg(t, 0.25, DUR * 0.55)
        grow(W['spW'], k); grow(W['spB'], seg(t, 0.4, DUR * 0.6))
        sit = {}
        up = seg(t, DUR * 0.55, DUR * 0.7)
        Pz = hybrid.blend(dict(P.P_CHEEKS, **sit), P.P_CHEER, up)
        put(C['w'], Pz, ('open', 'open'), expr='surprised' if up < 0.5 else 'happy', mouth='O' if up < 0.5 else 'grin', gaze=(0, -0.5 * (1 - up)))
        C['w']['root'].location.z = 0.15 * math.sin(math.pi * seg(t, DUR * 0.6, DUR * 0.85))
    elif SHOT == '05':    # nothing grows: a shrug
        k = seg(t, 0.5, 1.0)
        put(C['w'], hybrid.blend(P.P_IDLE, P.P_SHRUG, k),
            ('open', 'open'), expr='confused', gaze=(0.0, -0.5) if t < 0.8 else (0.0, 0.0), blink=blink(t))
    elif SHOT == '06':    # the scribe writes it down; strokes appear row by row
        Pw = {'spine': (-18, 0, 0), 'neck': (-10, 0, 0), 'shoulder.L': (-55, 0, -12), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-78, 0, 14), 'elbow.R': (-12, 0, 0)}
        Pw['shoulder.R'] = (-78 + P.wobble(t, 13, 4), 0, 14 + P.wobble(t, 9, 5))
        put(C['s'], Pw, ('open', 'fist'), expr='neutral', gaze=(0, -0.8), blink=blink(t))
        n = int(48 * seg(t, 0.3, DUR - 0.4))
        for i, row in enumerate(W['scroll_ink']):
            for j, o in enumerate(row): o.hide_render = (i * 8 + j) >= n
    elif SHOT == '07':    # holds up barley (right) then wheat (left)
        for row in W['scroll_ink']:
            for o in row: o.hide_render = False
        kb = back(seg(t, 0.2, 0.6)); kw = back(seg(t, DUR * 0.55, DUR * 0.55 + 0.4))
        Pz = dict(P.P_IDLE, **{'shoulder.R': (-6 - 120 * kb, 0, -12 - 10 * kb), 'elbow.R': (-20 + 0 * kb, 0, 0),
                               'shoulder.L': (-6 - 120 * kw, 0, 12 + 10 * kw), 'elbow.L': (-20, 0, 0)})
        put(C['s'], Pz, ('fist', 'fist'), expr='confident' if t < DUR * 0.55 else 'happy', gaze=(-0.4, 0.3) if t < DUR * 0.55 else (0.4, 0.3), blink=blink(t))
    elif SHOT == '08':    # walks to the bench, picks up the dropper, raises an eyebrow
        k = seg(t, 0.0, 1.4); bpy_p = lerp3((-2.2, 0.2, 0.0), (-1.05, 1.0, 0.0), k); C['sci']['root'].location = bpy_p
        if k < 1: Pz, bob = P.walk_pose(t); C['sci']['root'].location.z = bob
        else: Pz = hybrid.blend(P.P_IDLE, P.P_THINK, seg(t, 1.5, 2.0))
        put(C['sci'], Pz, ('fist', 'fist'), expr='confused' if t > 1.6 else 'neutral', gaze=(0.5, 0.1), blink=blink(t))
        for tr in W['trays']:
            for s_ in tr: grow(s_, 0.0)
    elif SHOT == '09':    # trays sprout one cell after another
        Pd = dict(P.P_IDLE, **{'shoulder.R': (-60, 0, 20), 'elbow.R': (-40, 0, 0)})
        put(C['sci'], Pd, ('fist', 'fist'), expr='surprised' if t > DUR * 0.4 else 'neutral', gaze=(0.6, -0.3), blink=blink(t))
        cells = [s_ for tr in W['trays'] for s_ in tr]
        for i, s_ in enumerate(cells):
            on = i % 10 < 7                              # 7 of every 10 cells sprout
            grow(s_, seg(t, 0.3 + i * 0.12, 0.9 + i * 0.12) if on else 0.0)
    elif SHOT in ('10', '11'):
        cells = [s_ for tr in W['trays'] for s_ in tr]
        for i, s_ in enumerate(cells): grow(s_, 1.0 if i % 10 < 7 else 0.0)
        if SHOT == '10':
            put(C['sci'], hybrid.blend(P.P_IDLE, P.P_THINK, seg(t, 0.2, 0.7)), ('open', 'fist'), expr='neutral' if t < DUR * 0.6 else 'smiling',
                gaze=(0.3, 0.6), blink=blink(t))
        else:
            sh = math.sin(t * 9) * 12 * seg(t, DUR * 0.45, DUR * 0.55) * (1 - seg(t, DUR * 0.85, DUR))
            put(C['sci'], dict(P.P_SHRUG, **{'neck': (0, 0, sh)}), ('open', 'open'), expr='confused' if t < DUR * 0.4 else 'neutral',
                mouth=None if t < DUR * 0.4 else 'wavy', blink=blink(t))
    elif SHOT in ('12', '13'):
        grow(W['spW'], 1.0); grow(W['spB'], 1.0)
        if SHOT == '12':
            k = seg(t, 0.0, 1.2); C['h']['root'].location.x = -1.6 + 0.7 * k
            Ph, bob = P.walk_pose(t) if k < 1 else (P.P_IDLE, 0.0)
            put(C['h'], Ph if k < 1 else hybrid.blend(P.P_IDLE, P.P_CHEEKS, seg(t, 1.3, 1.6)), ('open', 'open'),
                expr='surprised' if t > 1.3 else 'neutral', gaze=(0.5, -0.3))
            put(C['w'], hybrid.blend(P.P_IDLE, P.P_POINT, seg(t, 0.4, 0.8)), ('fist', 'open'), expr='happy', gaze=(-0.5, 0.0), blink=blink(t))
        else:
            sw = 25 * math.sin(t * 9)
            put(C['w'], dict(P.P_WAVE, **{'shoulder.R': (-160, 0, -25 + sw)}), ('fist', 'open'), expr='happy', mouth='grin', blink=blink(t))
            put(C['h'], dict(P.P_IDLE, **{'shoulder.L': (-160, 0, 25 - sw), 'elbow.L': (-30, 0, 0)}), ('open', 'fist'), expr='happy', mouth='grin')

# ----------------------------------------------------------------------------- cameras
cam = bht.Cam()
def camera(t):
    u = seg(t, 0, DUR)
    if SHOT == '01':  cam(lerp3((0.4, -3.0, 1.3), (0.2, -2.1, 1.25), u), (0.0, 0.2, 1.1), 32, 4.0, ink=1.0)
    elif SHOT == '02': cam(lerp3((1.3, -2.4, 1.1), (1.0, -2.1, 1.0), u), (0.0, -0.2, 0.6), 30, 4.0, ink=0.95)
    elif SHOT == '03': cam(lerp3((0.0, -2.7, 0.75), (0.0, -2.4, 0.75), u), (0.0, 0.2, 0.85), 30, 4.0, ink=0.9)
    elif SHOT == '04': cam(lerp3((0.3, -2.2, 0.6), (0.05, -2.8, 0.9), u), (0.0, 0.2, 0.85), 28, 4.0, ink=0.9)
    elif SHOT == '05': cam(lerp3((-0.4, -2.6, 0.75), (-0.25, -2.4, 0.75), u), (0.0, 0.2, 0.85), 30, 4.0, ink=0.9)
    elif SHOT == '06': cam(lerp3((1.1, -2.1, 1.35), (0.9, -1.85, 1.3), u), (0.1, 0.0, 0.9), 30, 4.0, ink=0.9)
    elif SHOT == '07': cam(lerp3((0.15, -2.5, 1.3), (0.15, -2.2, 1.3), u), (0.15, 0.2, 1.35), 30, 4.0, ink=0.95)
    elif SHOT == '08': cam(lerp3((0.5, -1.6, 1.4), (0.2, -1.2, 1.35), u), (-0.9, 1.0, 1.15), 30, ink=1.0)
    elif SHOT == '09': cam(lerp3((0.2, 0.2, 1.65), (0.1, 0.45, 1.55), u), (0.0, 1.55, 1.0), 26, 4.0, ink=0.85)
    elif SHOT == '10': cam(lerp3((-0.2, -1.2, 1.35), (-0.35, -0.95, 1.35), u), (-1.05, 1.0, 1.3), 30, 4.0, ink=0.9)
    elif SHOT == '11': cam(lerp3((0.4, -1.6, 1.4), (0.3, -1.4, 1.4), u), (-0.7, 1.1, 1.15), 28, 4.0, ink=0.95)
    elif SHOT == '12': cam(lerp3((0.2, -3.3, 1.25), (0.0, -2.9, 1.2), u), (-0.3, 0.0, 0.95), 30, 4.0, ink=1.0)
    elif SHOT == '13': cam(lerp3((-0.3, -3.2, 1.3), (-0.3, -3.0, 1.3), u), (-0.3, 0.2, 1.2), 32, 4.0, ink=1.0)

W = build_lab() if SET == 'lab' else build_village()
C = build_cast(W); hybrid.set_emit(1.0)
bht.run(S, MODE, SHOT, act, camera)
