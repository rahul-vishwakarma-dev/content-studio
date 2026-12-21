# Kabhi Socha cast engine v2: detailed stylised people with real proportions (about 5 heads tall for adults, 3.6 for kids).
# Our own design, separate from the Big Head Tales hybrid rig and from the v1 "bean" look:
#  - sculpted head mesh (cranium, tapering jaw, chin, cheeks) with subdivision, separate neck, ears, nose with nostril wings
#  - real 3D eyes: white ball, coloured iris, pupil, catch-light; upper lids that blink and narrow; shaped brows; lips that
#    change shape (rest / smile / grin with teeth and tongue / O / wavy / smirk)
#  - torso with chest, waist and shoulders; jointed arms with five-finger hands that curl (fist / open / point);
#    thighs, shins, shoes with soles; layered costumes (shirt + collar + buttons, kurta + Nehru jacket, waistcoat + tie,
#    leather apron, rolled sleeves) and sculpted hair made of clumps
#  - soft skin (subsurface) and fabric (sheen) materials, no ink outlines
# Joints and pose dicts match the bht pose library (shoulder/elbow/wrist/hip/knee .L/.R, spine, neck, head).
import math, random
import bpy, bmesh
from mathutils import Vector
from core import empty, rgb, obj_from_bm, subsurf, box
from toon import lathe, tube, ball, partial_ball, sweep

_MATS = {}


def mat(name, color, rough=0.55, coat=0.0, sss=0.0, sheen=0.0, metal=0.0):
    key = (name, color, rough, coat, sss, sheen, metal)
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = rgb(color); bs.inputs['Roughness'].default_value = rough
    for k, v in (('Coat Weight', coat), ('Coat Roughness', 0.3), ('Specular IOR Level', 0.4), ('Subsurface Weight', sss),
                 ('Sheen Weight', sheen), ('Sheen Roughness', 0.4), ('Metallic', metal)):
        try: bs.inputs[k].default_value = v
        except Exception: pass
    if sss:
        try:
            bs.inputs['Subsurface Radius'].default_value = (1.0, 0.45, 0.3); bs.inputs['Subsurface Scale'].default_value = 0.012
        except Exception: pass
    _MATS[key] = m; return m


def clay(name, color, shade=None, k=None, rough=0.5, coat=0.25):
    """Props / sets material (stands in for hybrid.cel)."""
    return mat(name, color, rough=rough, coat=coat)


def no_hull(o, t=0.0):
    return o


# ------------------------------------------------------------------ head
HX, HY, HZ = 0.132, 0.148, 0.168            # head half-sizes (x wide, y deep, z tall), head-local origin = head centre


def head_mesh(name, m, parent, loc=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=28, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        t = max(0.0, -z)                                     # 0 at the middle, 1 at the chin
        x *= 1 - 0.3 * t ** 1.4                             # jaw tapers
        if y < 0: y *= 1 - 0.08 * t                          # face a little flatter low down
        if y < 0 and z < -0.55: y -= 0.07 * (min(1, (-z - 0.55) / 0.3)) * (1 - abs(x) * 1.5)   # chin forward
        if y > 0 and z > -0.2: y *= 1.1                      # back of the skull
        if y < 0 and -0.45 < z < 0.05: x *= 1.05             # cheekbones
        if y < -0.5 and 0.2 < z < 0.45: y -= 0.04 * (1 - abs(x) * 2)   # brow ridge
        v.co = Vector((x * HX, y * HY, z * HZ))
    o = obj_from_bm(name, bm, m, parent, loc, smooth=True); subsurf(o, 1); return o


def surf_y(x, z):
    """Approximate front surface y of the head at (x, z) (head-local)."""
    t = max(0.0, -z / HZ); xs = x / (HX * (1 - 0.3 * t ** 1.4))
    k = max(0.0, 1 - xs ** 2 - (z / HZ) ** 2)
    return -HY * (1 - 0.08 * t) * math.sqrt(k) - (0.07 * HY * min(1, (t - 0.55) / 0.3) if t > 0.55 else 0)


# ------------------------------------------------------------------ hands
def hand(name, sx, skin, parent):
    """Palm hanging down (-z) from the wrist, palm facing the body; four two-joint fingers + thumb. Returns finger joints."""
    H = empty(name, (0, 0, 0), (0, 0, 0), parent)
    palm = ball(name + '_palm', 0.042, (0, 0, -0.045), skin, H, scale=(0.55, 1.0, 1.05))
    F = []
    for i, (yy, ln) in enumerate(((-0.026, 0.05), (-0.009, 0.056), (0.009, 0.053), (0.025, 0.043))):
        j1 = empty(f'{name}_f{i}a', (0, yy, -0.085), (0, 0, 0), H)
        tube(f'{name}_f{i}s1', (0, 0, 0), (0, 0, -ln * 0.55), 0.0105, 0.0098, skin, j1, n=10)
        j2 = empty(f'{name}_f{i}b', (0, 0, -ln * 0.55), (0, 0, 0), j1)
        tube(f'{name}_f{i}s2', (0, 0, 0), (0, 0, -ln * 0.45), 0.0096, 0.0085, skin, j2, n=10)
        F.append((j1, j2))
    tj = empty(name + '_thumb', (0, -0.035, -0.03), (0, 0, 0), H)
    tube(name + '_th', (0, 0, 0), (-sx * 0.012, -0.03, -0.035), 0.012, 0.0105, skin, tj, n=10)
    return {'root': H, 'fingers': F, 'thumb': tj, 'sx': sx}


def set_hand(h, shape):
    sx = h['sx']; c1, c2, th = {'fist': (85, 95, 40), 'open': (8, 6, -10), 'point': (85, 95, 40), 'relaxed': (30, 35, 10),
                                 'hold': (60, 70, 35)}.get(shape, (30, 35, 10))
    for i, (j1, j2) in enumerate(h['fingers']):
        a1, a2 = (c1, c2) if not (shape == 'point' and i == 0) else (5, 0)
        j1.rotation_euler = (0, math.radians(sx * a1), 0); j2.rotation_euler = (0, math.radians(sx * a2), 0)
    h['thumb'].rotation_euler = (math.radians(th), 0, 0)


# ------------------------------------------------------------------ face parts
EXPR = {   # brow raise, brow tilt (deg, + = angry/inner down), lid (0 open .. 1 shut), mouth
    'neutral': (0.0, 0, 0.12, 'rest'), 'happy': (0.006, -8, 0.22, 'grin'), 'smiling': (0.004, -5, 0.18, 'smile'),
    'confident': (-0.002, 10, 0.42, 'smirk'), 'surprised': (0.014, -12, 0.0, 'O'), 'confused': (0.006, 0, 0.18, 'wavy'),
    'angry': (-0.006, 22, 0.35, 'wavy'), 'talking': (0.003, 0, 0.12, 'grin')}
VIS = {'A': 'O', 'E': 'grin', 'O': 'O', 'U': 'O', 'M': 'rest', 'F': 'smile', 'L': 'smile'}
MZ = -0.088                                   # mouth height (head-local)


def lips(name, F, lipm, dark, white, tongue, w, c, g, asym=0.0, wav=0.0):
    """One mouth shape: upper + lower lip sweeps; if open (g>0) a dark cavity, top teeth and a tongue."""
    objs = []; n = 9
    def y_at(x): return surf_y(x, MZ) + 0.004
    up, lo = [], []
    for i in range(n):
        u = -1 + 2 * i / (n - 1); x = u * w; cz = c * u * u + asym * u * 0.012 * (u > 0) * 2 + wav * math.sin(u * 7) * 0.004
        bulge = math.sqrt(max(0.0, 1 - u * u))
        up.append((x, y_at(x), MZ + cz + g * 0.5 * bulge + 0.002)); lo.append((x, y_at(x) + 0.001, MZ + cz - g * 0.5 * bulge - 0.002))
    rr = [0.004 + 0.004 * math.sqrt(max(0, 1 - (-1 + 2 * i / (n - 1)) ** 2)) for i in range(n)]
    objs.append(sweep(name + '_up', up, rr, lipm, F, n=10, flat=0.7))
    objs.append(sweep(name + '_lo', lo, [r * 1.25 for r in rr], lipm, F, n=10, flat=0.7))
    if g > 0.004:
        objs.append(ball(name + '_cav', 1.0, (0, y_at(0) + 0.01, MZ + c * 0.35), dark, F, scale=(w * 0.92, 0.012, g * 0.48)))
        objs.append(ball(name + '_teeth', 1.0, (0, y_at(0) + 0.004, MZ + c * 0.35 + g * 0.3), white, F, scale=(w * 0.72, 0.006, g * 0.18)))
        objs.append(ball(name + '_tongue', 1.0, (0, y_at(0) + 0.008, MZ + c * 0.35 - g * 0.28), tongue, F, scale=(w * 0.55, 0.008, g * 0.2)))
    return objs


# ------------------------------------------------------------------ the character
def character(name, loc, rot_z, S):
    """S keys: skin, hair, hair_style ('side'|'spiky'|'balding'), eye (iris colour), height (m), head_k (head size factor),
    build (girth factor), outfit ('tshirt'|'kurta'|'apron'|'vest'), top, top2, bottom, shoe, moust (None|'walrus'|'thin'),
    moust_col, glasses (frame colour), print (t-shirt print colour), tie."""
    h = S.get('height', 1.65); k = h / 1.65; hk = S.get('head_k', 1.12); gb = S.get('build', 1.12); lk = S.get('leg_k', 1.0)
    root = empty(name, loc, (0, 0, rot_z)); root.scale = (k, k, k); J = {}
    def joint(n, p, parent): J[n] = empty(f'{name}.{n}', p, (0, 0, 0), parent); return J[n]
    hips = joint('hips', (0, 0, 0.11 + 0.71 * lk), root); spine = joint('spine', (0, 0, 0.06), hips)
    neck = joint('neck', (0, 0, 0.48), spine); head = joint('head', (0, 0, 0.06), neck)
    skin = mat(f'skin_{name}', S['skin'], rough=0.48, sss=0.25)
    top = mat(f'top_{name}', S['top'], rough=0.78, sheen=0.4); top2 = mat(f'top2_{name}', S.get('top2', S['top']), rough=0.72, sheen=0.4)
    bot = mat(f'bot_{name}', S['bottom'], rough=0.8, sheen=0.3)
    shoe = mat(f'shoe_{name}', S.get('shoe', '#3a2a20'), rough=0.38, coat=0.3); sole = mat('sole', '#2a2420', rough=0.7)
    btn = mat('button', '#efe9dc', rough=0.3, coat=0.5)
    out = S.get('outfit', 'tshirt')
    # ---- legs, trousers, shoes
    lathe('pelvis', [(0.0, -0.13), (0.11, -0.13), (0.155 * gb, -0.08), (0.162 * gb, 0.0), (0.155 * gb, 0.06), (0.0, 0.06)], bot, hips, n=32, sy=0.72)
    for s, sx in (('L', 1), ('R', -1)):
        hp = joint('hip.' + s, (sx * 0.085 * gb, 0, -0.05), hips); kn = joint('knee.' + s, (0, 0, -0.36 * lk), hp); an = joint('ankle.' + s, (0, 0, -0.35 * lk), kn)
        tube('thigh.' + s, (0, 0, 0.02), (0, 0, -0.36 * lk), 0.075 * gb, 0.06 * gb, bot, hp, n=18)
        tube('shin.' + s, (0, 0, 0), (0, 0, -0.33 * lk), 0.058 * gb, 0.05 * gb, bot, kn, n=18)
        lathe('cuff.' + s, [(0.05 * gb, -0.31 * lk), (0.058 * gb, -0.315 * lk), (0.058 * gb, -0.345 * lk), (0.05 * gb, -0.35 * lk)], bot, kn, n=18)
        box('sole.' + s, (0.088, 0.2, 0.022), (0, -0.045, -0.058), sole, an, bev=0.01)
        ball('shoe.' + s, 0.05, (0, -0.05, -0.03), shoe, an, scale=(0.85, 1.85, 0.62))
        ball('toe.' + s, 0.038, (0, -0.115, -0.035), shoe, an, scale=(1.05, 1.0, 0.72))
    # ---- torso + costume
    tor = [(0.0, -0.1), (0.155 * gb, -0.1), (0.15 * gb, 0.04), (0.155 * gb, 0.2), (0.175 * gb, 0.3), (0.18 * gb, 0.37), (0.14, 0.43), (0.07, 0.47), (0.0, 0.47)]
    lathe('torso', tor, top, spine, n=40, sy=0.66)
    for s, sx in (('L', 1), ('R', -1)): ball('delt.' + s, 0.064 * gb, (sx * 0.178 * gb, 0, 0.39), top, spine, scale=(1.0, 0.85, 0.9))
    lathe('collar', [(0.055, 0.44), (0.072, 0.445), (0.074, 0.49), (0.06, 0.5), (0.055, 0.47)], top2 if out in ('kurta',) else top, spine, n=28, sy=0.85)
    if out in ('tshirt',):
        pm = mat(f'print_{name}', S.get('print', '#ffd84a'), rough=0.6)
        ball('print', 1.0, (0, -0.128, 0.27), pm, spine, scale=(0.06, 0.008, 0.06))
        q = mat('print_q', '#1b1720', rough=0.6); ball('print_q', 1.0, (0, -0.134, 0.29), q, spine, scale=(0.012, 0.004, 0.02)); ball('print_dot', 0.008, (0, -0.134, 0.245), q, spine)
        lathe('hem', [(0.152 * gb, -0.1), (0.16 * gb, -0.1), (0.16 * gb, -0.07), (0.152 * gb, -0.07)], top2, spine, n=40, sy=0.66)
    if out == 'kurta':       # long kurta flares below the hips + Nehru jacket over it
        lathe('kurta_skirt', [(0.15 * gb, 0.02), (0.165 * gb, -0.12), (0.19 * gb, -0.4), (0.2 * gb, -0.46), (0.16 * gb, -0.46)], top, spine, n=40, sy=0.7)
        lathe('jacket', [(0.16 * gb, -0.13), (0.158 * gb, 0.04), (0.165 * gb, 0.2), (0.183 * gb, 0.3), (0.186, 0.37), (0.146, 0.43), (0.08, 0.46), (0.076, 0.47)],
              top2, spine, n=40, sy=0.68)
        for i in range(5): ball(f'jbtn{i}', 0.009, (0, -0.122 * gb - 0.006 + 0.004 * i, 0.33 - i * 0.085), btn, spine, scale=(1, 0.6, 1))
        lathe('mandarin', [(0.076, 0.45), (0.082, 0.455), (0.082, 0.5), (0.076, 0.5)], top2, spine, n=28, sy=0.85)
    if out in ('vest', 'apron'):  # shirt + tie (or bow tie) + waistcoat
        vest = mat(f'vest_{name}', S['top2'], rough=0.7, sheen=0.3)
        lathe('waistcoat', [(0.158 * gb, -0.11), (0.155 * gb, 0.04), (0.162 * gb, 0.2), (0.172 * gb, 0.28), (0.15, 0.32)], vest, spine, n=40, sy=0.68)
        for i in range(4): ball(f'vbtn{i}', 0.008, (0, -0.118 * gb + 0.002 * i, 0.22 - i * 0.07), mat('brassbtn', '#d8b04a', rough=0.25, metal=0.8), spine, scale=(1, 0.6, 1))
        tie = mat(f'tie_{name}', S.get('tie', '#7a2a2a'), rough=0.45, sheen=0.3)
        if out == 'apron':      # bow tie + leather apron with straps (workshop)
            ball('bow_l', 0.022, (0.022, -0.085, 0.455), tie, spine, scale=(1.2, 0.6, 0.8)); ball('bow_r', 0.022, (-0.022, -0.085, 0.455), tie, spine, scale=(1.2, 0.6, 0.8))
            ball('bow_k', 0.01, (0, -0.093, 0.455), tie, spine)
            ap = mat(f'apron_{name}', '#8a5a34', rough=0.55, coat=0.15)
            ab = box('apron_bib', (0.2, 0.012, 0.22), (0, -0.128 * gb, 0.18), ap, spine, bev=0.006); ab.rotation_euler = (math.radians(-4), 0, 0)
            box('apron_skirt', (0.3 * gb, 0.012, 0.5), (0, -0.118 * gb, -0.2), ap, spine, bev=0.006)
            for sx in (1, -1): tube(f'strap{sx}', (sx * 0.09, -0.12, 0.29), (sx * 0.06, -0.06, 0.45), 0.008, 0.008, ap, spine, n=6)
            box('apron_pocket', (0.12, 0.006, 0.08), (0, -0.128 * gb - 0.008, -0.1), mat('apron_d', '#6e4528', rough=0.6), spine, bev=0.004)
        else:
            sweep('tie', [(0, -0.088, 0.45), (0, -0.104, 0.4), (0, -0.115, 0.33), (0, -0.12, 0.3)], [0.012, 0.018, 0.022, 0.012], tie, spine, n=8, flat=0.35)
    if out in ('tshirt', 'vest', 'apron'):   # front placket + buttons on shirts (not the kurta, under its jacket)
        if out != 'tshirt':
            for i in range(2): ball(f'sbtn{i}', 0.007, (0, -0.096 - 0.006 * i, 0.4 - 0.045 * i), btn, spine, scale=(1, 0.6, 1))
    # ---- arms + hands
    hands = {}
    for s, sx in (('L', 1), ('R', -1)):
        sh = joint('shoulder.' + s, (sx * 0.19 * gb, 0, 0.39), spine); el = joint('elbow.' + s, (0, 0, -0.27), sh); wr = joint('wrist.' + s, (0, 0, -0.24), el)
        short = out == 'tshirt' or S.get('rolled')
        tube('upper.' + s, (0, 0, 0.01), (0, 0, -0.27), 0.058 * gb, 0.05 * gb, top, sh, n=16)
        if short:
            lathe('sleeve_end.' + s, [(0.05, -0.12 if out == 'tshirt' else -0.22), (0.06, -0.125 if out == 'tshirt' else -0.225), (0.06, -0.15 if out == 'tshirt' else -0.26),
                                       (0.05, -0.155 if out == 'tshirt' else -0.265)], top2 if out == 'tshirt' else top, sh, n=16)
            if out == 'tshirt': tube('arm_skin.' + s, (0, 0, -0.14), (0, 0, -0.27), 0.04, 0.038, skin, sh, n=14)
            tube('fore.' + s, (0, 0, 0), (0, 0, -0.24), 0.044 * gb, 0.035 * gb, skin, el, n=14)
        else:
            tube('fore.' + s, (0, 0, 0), (0, 0, -0.23), 0.05 * gb, 0.044 * gb, top, el, n=16)
            lathe('cuff_a.' + s, [(0.04, -0.2), (0.047, -0.205), (0.047, -0.235), (0.04, -0.24)], top2 if out == 'kurta' else top, el, n=16)
        ball('wrist_j.' + s, 0.031, (0, 0, 0), skin, wr)
        hands[s] = hand(f'{name}_hand.{s}', sx, skin, wr)
    # ---- neck + head
    tube('neck', (0, 0, -0.04), (0, 0, 0.05), 0.048, 0.046, skin, neck, n=16)
    Hd = empty(f'{name}.H', (0, 0, 0.13), (0, 0, 0), head); Hd.scale = (hk, hk, hk)
    head_mesh('head', skin, Hd)
    # ears
    for s, sx in (('L', 1), ('R', -1)):
        e = ball('ear.' + s, 1.0, (sx * (HX - 0.006), 0.012, -0.005), skin, Hd, scale=(0.012, 0.03, 0.04)); e.rotation_euler = (0, 0, math.radians(-sx * 20))
        ball('earin.' + s, 1.0, (sx * (HX + 0.002), 0.008, -0.005), mat(f'earin_{name}', S['skin'], rough=0.6, sss=0.2), Hd, scale=(0.006, 0.018, 0.026))
    # nose (bridge, tip, wings)
    ny = surf_y(0, -0.03)
    sweep('nose_bridge', [(0, surf_y(0, 0.03) - 0.004, 0.03), (0, ny - 0.016, -0.025)], [0.01, 0.014], skin, Hd, n=10)
    ball('nose_tip', 0.019, (0, ny - 0.02, -0.03), skin, Hd, scale=(1.0, 1.05, 0.9))
    for sx in (1, -1): ball(f'nostril{sx}', 0.012, (sx * 0.016, ny - 0.008, -0.04), skin, Hd, scale=(1.0, 0.9, 0.8))
    # eyes
    white = mat('eye_white', '#f7f5ef', rough=0.12, coat=0.6); iris = mat(f'iris_{name}', S.get('eye', '#5a3a22'), rough=0.2, coat=0.6)
    pup = mat('pupil', '#0d0b10', rough=0.1, coat=0.8); glint = mat('glint', '#ffffff', rough=0.05)
    lidm = mat(f'lid_{name}', S['skin'], rough=0.5, sss=0.2)
    eyes, pupils, lids, brows = [], [], [], []
    for s, sx in (('L', 1), ('R', -1)):
        ex, ez = sx * 0.05, 0.018; ey = surf_y(ex, ez) + 0.024
        e = empty(f'{name}.eye.{s}', (ex, ey, ez), (0, 0, 0), Hd)
        ball('eyeball.' + s, 0.03, (0, 0, 0), white, e, seg=24)
        pv = empty(f'{name}.gaze.{s}', (0, 0, 0), (0, 0, 0), e)
        ball('iris.' + s, 1.0, (0, -0.0265, 0), iris, pv, scale=(0.016, 0.006, 0.016))
        ball('pupil.' + s, 1.0, (0, -0.0305, 0), pup, pv, scale=(0.0085, 0.003, 0.0085))
        ball('glint.' + s, 0.0035, (0.005, -0.032, 0.006), glint, pv)
        ld = empty(f'{name}.lid.{s}', (0, 0, 0), (0, 0, 0), e)
        partial_ball('lid.' + s, 0.0325, (0, 0, 0), lambda v: v.z > 0.0, lidm, ld, seg=24)
        lathe('lidline.' + s, [(0.031, 0.0), (0.0335, 0.0), (0.0335, 0.003), (0.031, 0.003)], mat(f'lash_{name}', '#24191a', rough=0.5), ld, n=24)
        partial_ball('lowlid.' + s, 0.0318, (0, 0, 0), lambda v: v.z < -0.022, lidm, e, seg=24)
        b = empty(f'{name}.brow.{s}', (ex, surf_y(ex, 0.062) + 0.004, 0.062), (0, 0, 0), Hd)
        hm = mat(f'hair_{name}', S.get('hair', '#1e1612'), rough=0.5, coat=0.2, sheen=0.3)
        sweep('brow.' + s, [(-sx * 0.022, 0.0, -0.002), (0, -0.002, 0.004), (sx * 0.024, 0.003, -0.001)], [0.0055, 0.0075, 0.004], hm, b, n=8, flat=0.55)
        eyes.append(e); pupils.append(pv); lids.append(ld); brows.append(b)
    # mouths
    lipm = mat(f'lips_{name}', S.get('lips', '#b4695c'), rough=0.42, sss=0.2); dark = mat('mouth_dark', '#3a1416', rough=0.6)
    tongue = mat('tongue', '#d9605e', rough=0.45); teeth = mat('teeth', '#f8f5ee', rough=0.25, coat=0.4)
    M = {'rest': lips('m_rest', Hd, lipm, dark, teeth, tongue, 0.03, 0.0, 0.0),
         'smile': lips('m_smile', Hd, lipm, dark, teeth, tongue, 0.036, 0.011, 0.0),
         'grin': lips('m_grin', Hd, lipm, dark, teeth, tongue, 0.038, 0.012, 0.022),
         'O': lips('m_O', Hd, lipm, dark, teeth, tongue, 0.018, -0.002, 0.024),
         'wavy': lips('m_wavy', Hd, lipm, dark, teeth, tongue, 0.03, -0.002, 0.0, wav=1.0),
         'smirk': lips('m_smirk', Hd, lipm, dark, teeth, tongue, 0.032, 0.002, 0.0, asym=1.0)}
    # hair
    hm = mat(f'hair_{name}', S.get('hair', '#1e1612'), rough=0.5, coat=0.2, sheen=0.3)
    st = S.get('hair_style', 'side'); rnd = random.Random(hash(name) % 1000)
    if st in ('side', 'spiky'):
        partial_ball('scalp', 1.0, (0, 0.006, 0.006), lambda v: v.z > (0.2 if v.y < 0 else -0.25) * 1.0 - 0.05 * abs(v.x), hm, Hd, seg=40,
                     scale=(HX * 1.06, HY * 1.07, HZ * 1.05))
        if st == 'side':
            for i in range(14):
                a = -0.9 + i * 0.13; x0 = 0.03 + 0.01 * math.sin(i)
                p0 = (x0, -0.1 + i * 0.016, HZ * 0.98); p1 = (-0.06 - 0.06 * math.cos(a), -0.11 + i * 0.018, HZ * 0.75 - 0.02 * abs(math.sin(a)))
                sweep(f'clump{i}', [p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, HZ * 1.04), p1], [0.022, 0.026, 0.008], hm, Hd, n=8, flat=0.6)
            sweep('fringe', [(0.05, -0.12, 0.13), (0.0, -0.145, 0.12), (-0.07, -0.12, 0.1)], [0.016, 0.022, 0.01], hm, Hd, n=8, flat=0.6)
        else:
            for i in range(11):
                a = i / 11 * math.tau * 0.75 - 2.4; r = 0.09
                p0 = (r * math.cos(a) * 0.9, r * math.sin(a) * 0.9 + 0.01, HZ * 0.9)
                p1 = (r * math.cos(a) * 1.3, r * math.sin(a) * 1.3 + 0.02, HZ * 1.22 + rnd.uniform(-0.02, 0.02))
                sweep(f'spike{i}', [p0, p1], [0.026, 0.004], hm, Hd, n=8)
            sweep('fringe', [(0.06, -0.125, 0.12), (0.0, -0.15, 0.1), (-0.06, -0.125, 0.12)], [0.014, 0.022, 0.014], hm, Hd, n=8, flat=0.6)
    elif st == 'balding':
        for i in range(16):
            a = -0.5 + i * (math.pi + 1.0) / 15
            p = (HX * 1.02 * math.cos(a), HY * 0.95 * math.sin(a) + 0.02, 0.03 + 0.02 * math.sin(i * 1.7))
            ball(f'puff{i}', 0.03, p, hm, Hd, scale=(1, 1, 1.25))
    # moustache
    if S.get('moust'):
        mm = mat(f'moust_{name}', S.get('moust_col', S.get('hair', '#1e1612')), rough=0.55, sheen=0.3)
        my = surf_y(0, -0.062) - 0.006
        for sx in (1, -1):
            if S['moust'] == 'walrus':
                sweep(f'moust{sx}', [(0, my - 0.012, -0.058), (sx * 0.025, my - 0.008, -0.062), (sx * 0.045, my, -0.078)], [0.012, 0.014, 0.006], mm, Hd, n=10, flat=0.7)
            else:
                sweep(f'moust{sx}', [(0, my - 0.01, -0.06), (sx * 0.03, my - 0.004, -0.064)], [0.006, 0.004], mm, Hd, n=8, flat=0.6)
    if S.get('glasses'):
        gm = mat('frames', S['glasses'], rough=0.3, metal=0.6)
        for (s, sx), e in zip((('L', 1), ('R', -1)), eyes):
            pts = [(e.location.x + 0.036 * math.cos(t_), e.location.y - 0.022, e.location.z + 0.03 * math.sin(t_)) for t_ in [i * math.tau / 16 for i in range(17)]]
            sweep('glass.' + s, pts, [0.0032] * len(pts), gm, Hd, n=6)
            sweep('arm.' + s, [(sx * 0.086, eyes[0].location.y - 0.02, 0.02), (sx * HX * 1.02, 0.0, 0.015)], [0.003, 0.003], gm, Hd, n=6)
        sweep('bridge', [(0.014, eyes[0].location.y - 0.026, 0.024), (0, eyes[0].location.y - 0.03, 0.03), (-0.014, eyes[0].location.y - 0.026, 0.024)], [0.003] * 3, gm, Hd, n=6)
    R = {'root': root, 'J': J, 'eyes': eyes, 'pupils': pupils, 'lids': lids, 'brows': brows, 'mouths': M, 'hands': hands, 'spec': S}
    face(R); set_hand(hands['L'], 'relaxed'); set_hand(hands['R'], 'relaxed'); return R


def pose(R, P):
    for n, j in R['J'].items(): j.rotation_euler = (0, 0, 0)
    for n, v in P.items():
        if n in R['J']: R['J'][n].rotation_euler = tuple(math.radians(a) for a in v)


def face(R, expr='neutral', mouth=None, gaze=(0.0, 0.0), blink=0.0, wink=None, **_):
    raise_, tilt, lid, m0 = EXPR.get(expr, EXPR['neutral'])
    m = VIS.get(mouth, mouth) if mouth else m0
    for k_, objs in R['mouths'].items():
        for o in objs: o.hide_render = (k_ != m)
    for i, (pv, ld, b) in enumerate(zip(R['pupils'], R['lids'], R['brows'])):
        sx = 1 if i == 0 else -1
        closed = max(lid, blink, 1.0 if (wink == 'L' and i == 0) or (wink == 'R' and i == 1) else 0.0)
        ld.rotation_euler = (math.radians(-50 + 140 * closed), 0, 0)   # -50 = lid folded up, 90 = shut
        pv.rotation_euler = (math.radians(22 * gaze[1]), 0, math.radians(-28 * gaze[0]))
        b.location.z = 0.062 + raise_ - (0.004 if closed > 0.9 else 0)
        b.rotation_euler = (0, math.radians(sx * tilt), 0)


def put(R, P, hands=('relaxed', 'relaxed'), **f):
    pose(R, P); face(R, **f)
    if hands:
        set_hand(R['hands']['L'], hands[0]); set_hand(R['hands']['R'], hands[1])


def lights(target=(0, 0.5, 1.0), key=(-2.0, -2.4, 3.2), rim=(1.8, 2.6, 2.6), ke=320, re=260, sc=None):
    """Soft studio key + cool rim light."""
    sc = sc or bpy.context.scene
    for nm, pos, en, col, size in (('ks_key', key, ke, (1.0, 0.93, 0.82), 2.5), ('ks_rim', rim, re, (0.65, 0.85, 1.0), 1.6)):
        l = bpy.data.lights.new(nm, 'AREA'); l.energy = en; l.size = size; l.color = col
        o = bpy.data.objects.new(nm, l); sc.collection.objects.link(o); o.location = pos
        o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
