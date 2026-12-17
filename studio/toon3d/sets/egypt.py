# Ancient Egypt: mud-brick village street (Deir el-Medina style), palms, jars, baskets, Theban hills.
# From the sick_days_strike / tomb_builder_sick_notes films. Characters: hybrid presets eg_worker, eg_scribe, eg_wife.
import math, random
from mathutils import Vector
from core import box, cyl, empty
from toon import lathe, ball, tube
import toon, hybrid

_M = {}
def M(k):
    if not _M:
        _M['sand'] = toon.toon('sand', '#e3bf86', k=0.3)
        for i, c in enumerate(('#d9a46a', '#c98f57', '#e2b47c')): _M[f'mud{i}'] = hybrid.cel(f'mudbrick{i}', c, shade=0.74)
        for i, c in enumerate(('#d6a160', '#c48d52', '#e0b274')): _M[f'rock{i}'] = hybrid.cel(f'rock{i}', c, shade=0.72)
        _M['dark'] = hybrid.cel('doorway', '#2a1c14', shade=0.9, k=0.1); _M['wood'] = hybrid.cel('palmwood', '#8a6440', shade=0.72)
        _M['leaf'] = hybrid.cel('palmleaf', '#5e9a3e', shade=0.7); _M['lime'] = hybrid.cel('limestone', '#dcc79f', shade=0.78)
        _M['clay'] = hybrid.cel('jarclay', '#b8643a', shade=0.74); _M['reed'] = hybrid.cel('reed', '#cfa865', shade=0.75)
        _M['copper'] = hybrid.cel('copper', '#c77a3c', shade=0.75); _M['linen'] = hybrid.cel('linen_bag', '#cdb48a', shade=0.76)
        _M['papyrus'] = hybrid.cel('papyrus', '#e9d29a', shade=0.8)
    return _M[k]

def jar(name, loc, s=1.0, mat=None, parent=None):
    j = lathe(name, [(0.0, 0.0), (0.08 * s, 0.01), (0.15 * s, 0.12 * s), (0.16 * s, 0.26 * s), (0.1 * s, 0.4 * s), (0.055 * s, 0.46 * s),
                     (0.07 * s, 0.5 * s), (0.05 * s, 0.51 * s), (0.0, 0.47 * s)], mat or M('clay'), parent, loc=loc, n=32)
    hybrid.hull(j, 0.01); return j

def basket(name, loc, s=1.0, parent=None, rot=(0, 0, 0), fill=True):
    b = lathe(name, [(0.0, 0.0), (0.16 * s, 0.0), (0.22 * s, 0.16 * s), (0.2 * s, 0.17 * s), (0.0, 0.03 * s)], M('reed'), parent, loc=loc, n=32)
    b.rotation_euler = rot; hybrid.hull(b, 0.01)
    if fill: f = ball(name + '_fill', 0.19 * s, (0, 0, 0.14 * s), M('rock2'), b, scale=(1, 1, 0.35)); hybrid.hull(f, 0.008)
    return b

def palm(name, loc, h=5.0, lean=(0.15, 0.05), seed=1):
    root = empty(name, loc); rnd = random.Random(seed); n = 8; top = Vector((0, 0, 0))
    for i in range(n):
        a = top.copy(); u = (i + 1) / n
        top = Vector((lean[0] * h * u * u, lean[1] * h * u * u, h * u))
        c = tube(f'{name}_tr{i}', a, top, 0.16 - 0.05 * i / n, 0.15 - 0.05 * u, M('wood'), root, n=12); hybrid.hull(c, 0.012)
    for k in range(9):
        a = k * math.tau / 9 + rnd.uniform(-0.2, 0.2); droop = rnd.uniform(0.35, 0.7)
        f = ball(f'{name}_fr{k}', 1.0, top + Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, -0.15)), M('leaf'), root, scale=(1.05, 0.22, 0.05))
        f.rotation_euler = (0, droop, a); hybrid.hull(f, 0.015)
    return root

def rock(name, loc, r, seed, flat=0.6, mat=None):
    rnd = random.Random(seed)
    o = ball(name, r, loc, mat or M(f'rock{seed % 3}'), None, scale=(rnd.uniform(0.9, 1.4), rnd.uniform(0.8, 1.2), flat), seg=20)
    o.rotation_euler = (0, 0, rnd.uniform(0, 3)); hybrid.hull(o, 0.012 + 0.004 * r); return o

def hills(y0=30.0, seed=5):
    rnd = random.Random(seed)
    for i in range(16):
        x = -60 + i * 8 + rnd.uniform(-2, 2); y = y0 + rnd.uniform(0, 12); r = rnd.uniform(6, 11)
        o = ball(f'hill{i}', r, (x, y, -r * 0.25), M(f'rock{i % 3}'), None, scale=(1.4, 1.0, 0.75), seg=24); hybrid.hull(o, 0.06)
    pk = cyl('peak', 14.0, 22.0, (6.0, y0 + 26.0, 9.0), M('rock0'), n=5, r2=0.6, bev=0.3); pk.rotation_euler = (0, 0, 0.4); hybrid.hull(pk, 0.06)

def village(seed=3, props=True):
    """Street of mud-brick houses along y~4.5 (doors face -Y), a second row behind, hills, palms. Action area around the origin."""
    box('ground', (300, 300, 0.1), (0, 0, -0.05), M('sand'), bev=0)
    rnd = random.Random(seed)
    for i, (x, w, h, y) in enumerate(((-6.2, 3.0, 2.9, 4.2), (-3.0, 3.2, 3.3, 4.6), (0.3, 3.0, 2.7, 4.3), (3.5, 3.2, 3.1, 4.7), (6.8, 3.0, 2.8, 4.4))):
        m = M(f'mud{i % 3}'); hs = box(f'house{i}', (w, 2.6, h), (x, y + 1.3, h / 2), m, bev=0.06); hybrid.hull(hs, 0.02)
        for k in range(int(w / 0.5)):
            if k % 2 == 0: p = box(f'par{i}_{k}', (0.3, 0.25, 0.22), (x - w / 2 + 0.25 + k * 0.5, y + 0.15, h + 0.1), m, bev=0.03); hybrid.hull(p, 0.01)
        dx = rnd.uniform(-0.6, 0.6)
        box(f'door{i}', (0.8, 0.1, 1.7), (x + dx, y - 0.02, 0.85), M('dark'), bev=0.02)
        lt = box(f'lintel{i}', (1.1, 0.18, 0.18), (x + dx, y - 0.05, 1.78), M('wood'), bev=0.02); hybrid.hull(lt, 0.01)
        box(f'win{i}', (0.4, 0.1, 0.25), (x + dx + (1.0 if dx < 0 else -1.0), y - 0.02, 2.2), M('dark'), bev=0.01)
        st = box(f'step{i}', (1.0, 0.4, 0.18), (x + dx, y - 0.25, 0.09), M('rock2'), bev=0.02); hybrid.hull(st, 0.01)
    for i in range(7):
        x = -9 + i * 3.1; h = rnd.uniform(2.4, 3.2)
        hs = box(f'house_b{i}', (2.9, 2.5, h), (x, 10.5, h / 2 + 0.4), M(f'mud{(i + 1) % 3}'), bev=0.06); hybrid.hull(hs, 0.02)
        box(f'door_b{i}', (0.7, 0.1, 1.4), (x + rnd.uniform(-0.6, 0.6), 9.22, 1.1), M('dark'), bev=0.02)
    hills(26.0)
    palm('palm0', (-4.6, 2.2, 0), h=5.2, lean=(0.12, 0.05), seed=1); palm('palm1', (5.4, 2.6, 0), h=4.4, lean=(-0.15, 0.02), seed=2)
    palm('palm2', (9.5, 8.0, 0), h=5.5, lean=(-0.05, 0.0), seed=3)
    if props:
        jar('jar0', (-1.6, 1.2, 0), 1.3); jar('jar1', (-1.25, 1.45, 0), 1.0); jar('jar2', (2.2, 1.6, 0), 1.2)
        basket('basket0', (1.8, 1.1, 0), 1.2)
        for i, (x, y, r) in enumerate(((-2.8, -2.6, 0.35), (2.9, -2.2, 0.3), (-3.6, 0.0, 0.5), (3.8, 0.4, 0.4), (-1.0, 2.4, 0.25), (1.2, 2.9, 0.3))):
            rock(f'rk{i}', (x, y, 0.0), r, i)

def grain_bag(name, loc, s=1.0, mat=None, rot_z=0.0, parent=None, grain='#e8c86a'):
    """A small open linen sack of grain: round belly, pinched neck, rolled-down rim, grain showing on top."""
    b = lathe(name, [(0.0, 0.0), (0.1 * s, 0.0), (0.15 * s, 0.05 * s), (0.165 * s, 0.13 * s), (0.14 * s, 0.21 * s), (0.105 * s, 0.25 * s),
                     (0.125 * s, 0.275 * s), (0.13 * s, 0.29 * s), (0.11 * s, 0.295 * s), (0.0, 0.27 * s)],
              mat or M('linen'), parent, loc=loc, n=28)
    b.rotation_euler = (0, 0, rot_z); b.scale = (1.0, 0.92, 1.0); hybrid.hull(b, 0.008)
    g = ball(name + '_grain', 0.105 * s, (0, 0, 0.275 * s), hybrid.cel(name + '_g', grain, shade=0.8), b, scale=(1, 1, 0.3)); hybrid.hull(g, 0.004)
    return b

def hide(o, on=True):
    """Hide an object and everything parented under it (hide_render on a parent does not hide children)."""
    o.hide_render = on
    for c in o.children_recursive: c.hide_render = on

def scroll(name, loc, w=0.5, h=0.32, parent=None, rot=(0, 0, 0)):
    """Open papyrus sheet with rolled ends."""
    root = empty(name, loc, rot, parent)
    box(name + '_sheet', (w, h, 0.006), (0, 0, 0), M('papyrus'), root, bev=0.002)
    for sx in (1, -1):
        r = cyl(f'{name}_roll{sx}', 0.025, h + 0.02, (sx * w / 2, 0, 0.02), M('papyrus'), root, rot=(math.radians(90), 0, 0), n=14); hybrid.hull(r, 0.004)
    return root
