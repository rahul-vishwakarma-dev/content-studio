# Kabhi Socha cast engine ("bean" vinyl-toy look), our own design, separate from the Big Head Tales hybrid characters:
#  - one soft pear-shaped body (head and body are one shape, split in two colours), no neck, no ink outline
#  - real 3D eyes: glossy white eyeballs, pupils that look around, a catch-light, blinks by squashing the eye
#  - 3D eyebrows, swappable 3D mouths (smile / grin / O / flat / wavy / smirk), blush cheeks
#  - noodle arms with round hands, short legs with chunky shoes; hair / cap / moustache / glasses as add-ons
#  - soft "clay / vinyl" materials (Principled BSDF with a light coat) instead of cel shading + outlines
# Joint names match the bht pose library (shoulder.L/R, elbow.L/R, wrist.L/R, spine, neck), so P_IDLE, P_CHEER ... work.
import math
import bpy
from mathutils import Vector
from core import empty, rgb
from toon import lathe, tube, ball, partial_ball

_MATS = {}


def clay(name, color, shade=None, k=None, rough=0.5, coat=0.25, sss=0.0, face=False):
    """Soft matte-vinyl material. (shade/k accepted so it can stand in for hybrid.cel.)"""
    key = (name, color, rough, coat)
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    c = rgb(color); bs.inputs['Base Color'].default_value = c; bs.inputs['Roughness'].default_value = rough
    for k_, v in (('Coat Weight', coat), ('Coat Roughness', 0.35), ('Specular IOR Level', 0.35), ('Subsurface Weight', sss)):
        try: bs.inputs[k_].default_value = v
        except Exception: pass
    if sss:
        try: bs.inputs['Subsurface Radius'].default_value = (0.08, 0.04, 0.03); bs.inputs['Subsurface Scale'].default_value = 0.05
        except Exception: pass
    _MATS[key] = m; return m


def no_hull(o, t=0.0):
    return o


MOUTHS = ('rest', 'smile', 'grin', 'O', 'wavy', 'smirk')
EXPR = {   # brow raise (m), brow tilt (deg, + = worried/inner up), lid (0 open .. 1 closed), default mouth, blush
    'neutral': (0.0, 0, 0.0, 'rest', 0.3), 'happy': (0.025, -6, 0.15, 'grin', 1.0), 'smiling': (0.015, -4, 0.1, 'smile', 0.8),
    'confident': (-0.005, 12, 0.38, 'smirk', 0.5), 'surprised': (0.05, -10, 0.0, 'O', 0.4), 'confused': (0.02, 0, 0.1, 'wavy', 0.4),
    'angry': (-0.02, 22, 0.3, 'wavy', 0.2), 'talking': (0.01, 0, 0.05, 'smile', 0.5)}


def character(name, loc, rot_z, S):
    """S: dict(top, bottom, skin, shoe, hair, hair_style, height, eye, moust, glasses, cap, collar, pattern)."""
    h = S.get('height', 1.0)
    root = empty(name, loc, (0, 0, rot_z)); root.scale = (h, h, h); J = {}
    def joint(n, p, parent): J[n] = empty(f'{name}.{n}', p, (0, 0, 0), parent); return J[n]
    hips = joint('hips', (0, 0, 0.2), root); spine = joint('spine', (0, 0, 0.0), hips); neck = joint('neck', (0, 0, 0.62), spine)
    top = clay(f'top_{name}', S['top'], rough=0.55); bot = clay(f'bottom_{name}', S['bottom'], rough=0.6)
    skin = clay(f'skin_{name}', S['skin'], rough=0.45, coat=0.15, sss=0.15)
    shoe = clay(f'shoe_{name}', S.get('shoe', '#f2efe6'), rough=0.4, coat=0.4)
    # body: clothes (pear bottom) + skin dome (head) as one silhouette
    lathe('body', [(0.0, -0.08), (0.27, -0.07), (0.335, 0.08), (0.34, 0.3), (0.32, 0.47), (0.31, 0.5), (0.0, 0.5)], top, spine, n=48)
    band = lathe('hem', [(0.282, -0.065), (0.3, -0.06), (0.338, 0.07), (0.338, 0.1), (0.3, -0.02), (0.282, -0.05)], bot, spine, n=48)
    head = lathe('head', [(0.0, 0.44), (0.31, 0.46), (0.33, 0.6), (0.315, 0.78), (0.26, 0.93), (0.16, 1.0), (0.0, 1.02)], skin, spine, n=48)
    if S.get('collar'):
        lathe('collar', [(0.3, 0.46), (0.325, 0.47), (0.33, 0.52), (0.31, 0.53), (0.3, 0.5)], clay(f'collar_{name}', S['collar'], rough=0.5), spine, n=48)
    if S.get('pattern'):   # a few big buttons / pocket on the front
        pm = clay(f'pat_{name}', S['pattern'], rough=0.4, coat=0.4)
        for i, z in enumerate((0.33, 0.2, 0.07)): ball(f'btn{i}', 0.028, (0, -0.335 - 0.004 * i, z), pm, spine, scale=(1, 0.5, 1))
    # legs + shoes
    for s, sx in (('L', 1), ('R', -1)):
        hp = joint('hip.' + s, (sx * 0.13, 0, -0.04), hips)
        tube('leg.' + s, (0, 0, 0), (0, 0, -0.12), 0.07, 0.065, bot, hp, n=16)
        ball('shoe.' + s, 0.09, (0, -0.05, -0.13), shoe, hp, scale=(0.95, 1.45, 0.7))
    # arms: noodle upper/fore + round hand
    for s, sx in (('L', 1), ('R', -1)):
        sh = joint('shoulder.' + s, (sx * 0.31, 0, 0.34), spine); el = joint('elbow.' + s, (0, 0, -0.2), sh); wr = joint('wrist.' + s, (0, 0, -0.18), el)
        ball('cap_sh.' + s, 0.07, (0, 0, 0), top, sh)
        tube('upper.' + s, (0, 0, 0), (0, 0, -0.2), 0.055, 0.05, top, sh, n=14)
        tube('fore.' + s, (0, 0, 0), (0, 0, -0.18), 0.05, 0.045, skin, el, n=14)
        ball('hand.' + s, 0.065, (0, 0, -0.02), skin, wr, scale=(0.9, 0.8, 1.0))
    # face (local to the neck joint; head front surface is about y = -0.3 at z 0.1-0.25 above the neck)
    F = empty(f'{name}.face', (0, 0, 0), (0, 0, 0), neck)
    white = clay('eye_white', '#fbfbf7', rough=0.15, coat=0.6); black = clay('pupil', '#15121a', rough=0.12, coat=0.8)
    glint = clay('glint', '#ffffff', rough=0.05); dark = clay('mouth_dark', '#3a1518', rough=0.5); tongue = clay('tongue', '#e46a6a', rough=0.5)
    browc = clay(f'brow_{name}', S.get('hair', '#2a1e18'), rough=0.6)
    eyes, pupils, brows = [], [], []
    ey = S.get('eye', 0.085)
    for s, sx in (('L', 1), ('R', -1)):
        e = empty(f'eye.{s}', (sx * 0.115, -0.255, 0.2), (0, 0, 0), F)
        ball(f'eyeball.{s}', ey, (0, 0, 0), white, e, scale=(1, 0.85, 1.12))
        pv = empty(f'pupilpiv.{s}', (0, 0, 0), (0, 0, 0), e)
        ball(f'pupil.{s}', ey * 0.52, (0, -ey * 0.62, 0), black, pv, scale=(1, 0.6, 1.1))
        ball(f'glint.{s}', ey * 0.16, (ey * 0.18, -ey * 0.96, ey * 0.26), glint, pv)
        b = empty(f'browpiv.{s}', (sx * 0.115, -0.25, 0.31), (0, 0, 0), F)
        tube(f'brow.{s}', (-0.055, 0, 0), (0.055, 0, 0), 0.016, 0.014, browc, b, n=10)
        eyes.append(e); pupils.append(pv); brows.append(b)
    M = {}
    mz = 0.035; my = -0.335
    M['rest'] = [tube('m_rest', (-0.045, my, mz), (0.045, my, mz), 0.011, 0.011, dark, F, n=8)]
    sm = []
    for i in range(6):
        a0, a1 = -0.6 + i * 0.2, -0.6 + (i + 1) * 0.2
        p0 = (0.08 * math.sin(a0), my + 0.01 * abs(a0), mz - 0.04 * math.cos(a0) + 0.04)
        p1 = (0.08 * math.sin(a1), my + 0.01 * abs(a1), mz - 0.04 * math.cos(a1) + 0.04)
        sm.append(tube(f'm_smile{i}', p0, p1, 0.012, 0.012, dark, F, n=8))
    M['smile'] = sm
    g = partial_ball('m_grin', 0.085, (0, my + 0.03, mz + 0.02), lambda v: v.z < 0.0, dark, F, seg=32, scale=(1, 0.5, 0.85))
    t = ball('m_tongue', 0.04, (0, my + 0.0, mz - 0.035), tongue, F, scale=(1, 0.5, 0.5))
    tw = ball('m_teeth', 0.06, (0, my + 0.005, mz + 0.012), white, F, scale=(1, 0.3, 0.18))
    M['grin'] = [g, t, tw]
    M['O'] = [ball('m_O', 0.042, (0, my + 0.01, mz - 0.005), dark, F, scale=(0.85, 0.5, 1.1)),
              ball('m_Ot', 0.025, (0, my + 0.0, mz - 0.03), tongue, F, scale=(1, 0.5, 0.6))]
    wv = []
    for i in range(4):
        x0 = -0.06 + i * 0.03; wv.append(tube(f'm_wavy{i}', (x0, my, mz + (0.008 if i % 2 else -0.008)), (x0 + 0.03, my, mz + (-0.008 if i % 2 else 0.008)), 0.01, 0.01, dark, F, n=8))
    M['wavy'] = wv
    M['smirk'] = [tube('m_smirk0', (-0.05, my, mz), (0.02, my, mz - 0.005), 0.011, 0.011, dark, F, n=8),
                  tube('m_smirk1', (0.02, my, mz - 0.005), (0.06, my + 0.005, mz + 0.025), 0.011, 0.01, dark, F, n=8)]
    blush = [ball(f'blush.{s}', 0.045, (sx * 0.2, -0.27, 0.08), clay('blush', '#ff8f8a', rough=0.7), F, scale=(1, 0.3, 0.6)) for s, sx in (('L', 1), ('R', -1))]
    nose = ball('nose', 0.035, (0, -0.32, 0.12), clay(f'nose_{name}', S['skin'], rough=0.45, coat=0.15), F, scale=(1, 0.8, 0.8))
    # extras
    hair = clay(f'hair_{name}', S.get('hair', '#2a1e18'), rough=0.55, coat=0.3)
    st = S.get('hair_style', 'tuft')
    if st == 'tuft':
        for i, (x, a) in enumerate(((-0.06, -0.5), (0.0, 0.0), (0.07, 0.5))):
            tube(f'tuft{i}', (x, -0.02, 0.38), (x + 0.12 * math.sin(a), -0.08, 0.5), 0.045, 0.012, hair, neck, n=10)
        partial_ball('hairshell', 0.335, (0, 0.01, 0.02), lambda v: v.z > 0.2 - 0.12 * max(0, v.y) * 3, hair, neck, seg=40, scale=(1.0, 1.0, 1.15))
    elif st == 'side':
        partial_ball('hairshell', 0.335, (0, 0.01, 0.03), lambda v: v.z > 0.18 + 0.05 * v.x * 3 - 0.2 * max(0, v.y), hair, neck, seg=40, scale=(1.0, 1.0, 1.12))
    elif st == 'ring':   # bald top, hair around the back and sides
        partial_ball('hairring', 0.33, (0, 0.02, 0.0), lambda v: 0.0 < v.z < 0.2 and v.y > -0.12, hair, neck, seg=40, scale=(1.0, 1.0, 1.1))
    elif st == 'cap':
        cm = clay(f'capc_{name}', S.get('cap', '#d6402e'), rough=0.5, coat=0.3)
        partial_ball('cap_dome', 0.335, (0, 0.01, 0.04), lambda v: v.z > 0.2, cm, neck, seg=40, scale=(1.0, 1.0, 1.1))
        vis = ball('cap_visor', 0.2, (0, -0.3, 0.27), cm, neck, scale=(1.1, 1.0, 0.12)); vis.rotation_euler = (math.radians(-12), 0, 0)
    if S.get('moust'):
        mm = clay(f'moust_{name}', S.get('moust_col', S.get('hair', '#2a1e18')), rough=0.6)
        for s, sx in (('L', 1), ('R', -1)):
            tube(f'moust.{s}', (0, -0.33, 0.085), (sx * 0.1, -0.31, 0.06), 0.03, 0.018, mm, F, n=10)
    if S.get('glasses'):
        gm = clay('glass_frame', S['glasses'], rough=0.3, coat=0.5)
        for s, sx in (('L', 1), ('R', -1)):
            for i in range(12):
                a0, a1 = i * math.tau / 12, (i + 1) * math.tau / 12; r = 0.098
                tube(f'gl{s}{i}', (sx * 0.115 + r * math.cos(a0), -0.335, 0.2 + r * math.sin(a0)), (sx * 0.115 + r * math.cos(a1), -0.335, 0.2 + r * math.sin(a1)), 0.008, 0.008, gm, F, n=6)
        tube('gl_bridge', (-0.02, -0.34, 0.21), (0.02, -0.34, 0.21), 0.008, 0.008, gm, F, n=6)
    R = {'root': root, 'J': J, 'eyes': eyes, 'pupils': pupils, 'brows': brows, 'mouths': M, 'blush': blush, 'spec': S}
    face(R); return R


def pose(R, P):
    for n, j in R['J'].items(): j.rotation_euler = (0, 0, 0)
    for n, v in P.items():
        if n == 'neck': continue          # head and body are one shape here: no separate head turn
        if n in R['J']: R['J'][n].rotation_euler = tuple(math.radians(a) for a in v)


VIS = {'A': 'O', 'E': 'grin', 'O': 'O', 'U': 'O', 'M': 'rest', 'F': 'smile', 'L': 'smile'}


def face(R, expr='neutral', mouth=None, gaze=(0.0, 0.0), blink=0.0, wink=None, **_):
    raise_, tilt, lid, m0, bl = EXPR.get(expr, EXPR['neutral'])
    m = VIS.get(mouth, mouth) if mouth else m0
    for k, objs in R['mouths'].items():
        for o in objs: o.hide_render = (k != m)
    for i, (e, pv, b) in enumerate(zip(R['eyes'], R['pupils'], R['brows'])):
        sx = 1 if i == 0 else -1
        closed = max(lid, blink, 1.0 if (wink == 'L' and i == 0) or (wink == 'R' and i == 1) else 0.0)
        e.scale = (1, 1, max(0.08, 1 - 0.92 * closed))
        pv.rotation_euler = (math.radians(25 * gaze[1]), 0, math.radians(-30 * gaze[0]))
        b.location.z = 0.31 + raise_ - 0.03 * closed * (1 if closed > 0.9 else 0)
        b.rotation_euler = (0, math.radians(-sx * tilt), 0)
    for o in R['blush']: o.scale = (bl, 0.3 * max(bl, 0.05), 0.6 * bl) if bl > 0.05 else (0.001, 0.001, 0.001)


def put(R, P, hands=None, **f):
    pose(R, P); face(R, **f)


def lights(target=(0, 0.5, 1.0), key=(-2.0, -2.4, 3.2), rim=(1.8, 2.6, 2.6), ke=320, re=260, sc=None):
    """Soft studio key + coloured rim (the vinyl-toy look: bright highlights, a cool edge on every silhouette)."""
    sc = sc or bpy.context.scene
    for nm, pos, en, col, size in (('ks_key', key, ke, (1.0, 0.93, 0.82), 2.5), ('ks_rim', rim, re, (0.65, 0.85, 1.0), 1.6)):
        l = bpy.data.lights.new(nm, 'AREA'); l.energy = en; l.size = size; l.color = col
        o = bpy.data.objects.new(nm, l); sc.collection.objects.link(o); o.location = pos
        o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
