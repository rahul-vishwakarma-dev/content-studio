# Ancient Rome: plastered street with red-tiled roofs, columns, a fountain; a fullery (laundry vats); a marble palace hall.
# Characters: hybrid presets dressed as Romans here (tunic via the 'kilt' outfit in one colour, toga via 'dress' + drape).
import math, random
from core import box, cyl, empty
from toon import lathe, ball, tube
import hybrid

_M = {}
def M(k):
    if not _M:
        c = hybrid.cel
        _M.update(paving=c('rome_paving', '#bdb3a1', shade=0.78), paving2=c('rome_paving2', '#a99f8c', shade=0.78),
                  wall0=c('rome_wall0', '#e3b778', shade=0.76), wall1=c('rome_wall1', '#d98f5c', shade=0.76), wall2=c('rome_wall2', '#efd9b0', shade=0.78),
                  roof=c('rome_roof', '#b5482c', shade=0.74), marble=c('marble', '#f1ece2', shade=0.8), marble2=c('marble2', '#ddd5c6', shade=0.8),
                  dark=c('rome_door', '#3a2418', shade=0.9, k=0.1), wood=c('rome_wood', '#8a6440', shade=0.74), water=c('rome_water', '#6fb7d6', shade=0.9, k=0.1),
                  red=c('rome_red', '#a8282c', shade=0.78), purple=c('purple', '#6a2a7a', shade=0.78), gold=c('rome_gold', '#d9b13a', shade=0.8),
                  laurel=c('laurel', '#4f8a3a', shade=0.78), vat=c('vat', '#c98f57', shade=0.76), cloth=c('wet_cloth', '#e8e2d4', shade=0.8),
                  amph=c('amphora', '#b8643a', shade=0.74), sky=c('sky_far', '#e8d6b0', shade=0.9))
    return _M[k]

def house(name, x, y, w, h, m, door=True, rnd=None):
    b = box(name, (w, 3.0, h), (x, y + 1.5, h / 2), M(m), bev=0.05); hybrid.hull(b, 0.02)
    r = box(name + '_roof', (w + 0.3, 3.3, 0.25), (x, y + 1.5, h + 0.12), M('roof'), bev=0.04); hybrid.hull(r, 0.012)
    for k in range(int(w / 0.35)):   # tile ridges along the eave
        cyl(f'{name}_tile{k}', 0.06, 0.4, (x - w / 2 + 0.2 + k * 0.35, y - 0.12, h + 0.05), M('roof'), rot=(math.radians(90), 0, 0), n=8)
    if door:
        dx = (rnd.uniform(-0.5, 0.5) if rnd else 0)
        box(name + '_door', (0.9, 0.1, 1.9), (x + dx, y - 0.01, 0.95), M('dark'), bev=0.02)
        box(name + '_win', (0.5, 0.1, 0.4), (x + dx + (1.0 if dx < 0 else -1.0), y - 0.01, 2.3), M('dark'), bev=0.01)

def column(name, loc, h=3.0, r=0.22, m='marble'):
    x, y, z = loc
    c = cyl(name, r, h, (x, y, z + h / 2), M(m), n=20); hybrid.hull(c, 0.012)
    for k, zz in enumerate((z + 0.08, z + h - 0.08)):
        b = box(f'{name}_cap{k}', (r * 2.8, r * 2.8, 0.16), (x, y, zz), M(m), bev=0.02); hybrid.hull(b, 0.008)

def amphora(name, loc, s=1.0, parent=None):
    a = lathe(name, [(0.0, 0.0), (0.04 * s, 0.02 * s), (0.16 * s, 0.25 * s), (0.17 * s, 0.4 * s), (0.08 * s, 0.6 * s), (0.06 * s, 0.72 * s),
                     (0.07 * s, 0.75 * s), (0.0, 0.74 * s)], M('amph'), parent, loc=loc, n=24); hybrid.hull(a, 0.008)
    return a

def street(seed=4):
    """Street running along X; house fronts at y~3 (doors face -Y); acting area near the origin; a fountain at x=-2.5."""
    rnd = random.Random(seed)
    for i in range(16):
        for j in range(10):
            box(f'pave{i}_{j}', (0.98, 0.98, 0.06), (-8 + i, -6 + j, 0.0), M('paving' if (i * 7 + j * 3) % 5 else 'paving2'), bev=0.02)
    for i, (x, w, h, m) in enumerate(((-6.5, 3.2, 3.4, 'wall0'), (-3.2, 3.2, 4.2, 'wall1'), (0.1, 3.2, 3.6, 'wall2'), (3.4, 3.2, 4.4, 'wall0'), (6.7, 3.2, 3.5, 'wall1'))):
        house(f'house{i}', x, 3.0, w, h, m, rnd=rnd)
    for i in range(6):   # second row, taller (insulae) behind
        house(f'insula{i}', -9 + i * 3.6, 7.5, 3.4, rnd.uniform(5, 7), ('wall2', 'wall0', 'wall1')[i % 3], door=False)
    for x in (-1.4, 1.6):  # portico columns in front of the middle house
        column(f'col{x}', (x, 2.7, 0.0), 2.8, 0.15)
    box('portico_beam', (3.6, 0.5, 0.25), (0.1, 2.7, 2.9), M('marble'), bev=0.02)
    f = cyl('fountain', 0.7, 0.45, (-2.6, 0.8, 0.22), M('marble2'), n=28); hybrid.hull(f, 0.012)
    cyl('fountain_water', 0.62, 0.05, (-2.6, 0.8, 0.42), M('water'), n=28)
    sp = cyl('fountain_spout', 0.09, 1.0, (-2.6, 0.8, 0.9), M('marble'), n=12); hybrid.hull(sp, 0.006)
    amphora('amph0', (2.6, 2.2, 0.03), 1.1); amphora('amph1', (2.95, 2.35, 0.03), 0.95)

def fullery():
    """Laundry yard: three round vats sunk in a stone floor, clothes on a line, a back wall."""
    for i in range(10):
        for j in range(8): box(f'fl{i}_{j}', (0.98, 0.98, 0.06), (-5 + i, -4 + j, 0.0), M('paving2' if (i + j) % 3 else 'paving'), bev=0.02)
    box('fl_wall', (12, 0.3, 3.2), (0, 3.0, 1.6), M('wall1'), bev=0.02)
    for x in (-3.5, 0.0, 3.5): column(f'fcol{x}', (x, 2.5, 0.0), 3.0, 0.16, 'wall2')
    W = {'vats': []}
    for i, x in enumerate((-1.3, 0.0, 1.3)):
        v = lathe(f'vat{i}', [(0.0, 0.0), (0.42, 0.0), (0.45, 0.55), (0.5, 0.58), (0.48, 0.6), (0.0, 0.5)], M('vat'), None, loc=(x, 0.9, 0.0), n=32)
        hybrid.hull(v, 0.012); cyl(f'vat_liq{i}', 0.44, 0.04, (x, 0.9, 0.5), M('cloth'), n=28); W['vats'].append((x, 0.9))
    for k in range(5):
        cl = box(f'cloth{k}', (0.6, 0.02, 0.8), (-2.4 + k * 1.2, 2.2, 2.0), M(('cloth', 'red', 'cloth', 'purple', 'cloth')[k]), bev=0.01); hybrid.hull(cl, 0.006)
    tube('line', (-3.5, 2.2, 2.45), (3.5, 2.2, 2.45), 0.01, 0.01, M('wood'), None, n=6)
    return W

def palace():
    """Marble hall: columns both sides, red curtains, a raised seat; acting area near the origin, the seat at y=2."""
    for i in range(12):
        for j in range(10): box(f'pf{i}_{j}', (0.98, 0.98, 0.06), (-6 + i, -5 + j, 0.0), M('marble' if (i + j) % 2 else 'marble2'), bev=0.01)
    box('pal_wall', (14, 0.4, 6), (0, 4.0, 3.0), M('wall2'), bev=0)
    for sx in (-1, 1):
        for y in (-2.5, 0.5, 3.0): column(f'pcol{sx}{y}', (sx * 2.8, y, 0.0), 4.5, 0.26)
        cu = box(f'curtain{sx}', (1.2, 0.1, 4.0), (sx * 1.4, 3.75, 2.6), M('red'), bev=0.02); hybrid.hull(cu, 0.01)
    st = box('dais', (2.4, 1.4, 0.3), (0, 2.2, 0.15), M('marble2'), bev=0.02); hybrid.hull(st, 0.01)
    seat = box('seat', (1.0, 0.7, 0.5), (0, 2.3, 0.55), M('gold'), bev=0.04); hybrid.hull(seat, 0.01)
    bk = box('seat_back', (1.1, 0.2, 1.2), (0, 2.65, 1.0), M('purple'), bev=0.04); hybrid.hull(bk, 0.01)

SPQR = None
def roman(name, loc, rz, tunic='#c0452f', skin='#e2b48c', hair='#2a1c14', toga=False, emperor=False, face=None):
    """A Roman: one-colour tunic (or a white toga with a drape; emperors get a purple band + laurel wreath)."""
    base = hybrid.CHARACTERS['eg_worker']
    spec = dict(base, id=name, mat_suffix='_' + name, jacket=tunic if not toga else '#f4efe4', jacket_d=tunic if not toga else '#ddd5c6',
                linen=tunic if not toga else '#f4efe4', collar=tunic if not toga else '#f4efe4', collar_b=tunic if not toga else '#f4efe4',
                belt='#6a4a30' if not toga else ('#6a2a7a' if emperor else '#c9b38a'), glove=skin, skin=skin, hat='short', hat_main=hair,
                outfit='kilt' if not toga else 'dress', face=dict(base['face'], **(face or {}), skin=tuple(int(skin[i:i + 2], 16) for i in (1, 3, 5))))
    R = hybrid.character(name, loc, math.radians(rz), spec)
    if toga:
        sp = R['J']['spine']; m = M('purple') if emperor else hybrid.cel('toga_' + name, '#f4efe4', shade=0.78)
        d = box('toga_drape', (0.12, 0.38, 0.62), (0.08, -0.02, 0.22), hybrid.cel('toga_w' + name, '#f4efe4', shade=0.78), sp, rot=(0, math.radians(-30), 0), bev=0.05); hybrid.hull(d, 0.01)
        if emperor:
            b = box('toga_band', (0.03, 0.4, 0.64), (0.15, -0.03, 0.2), M('purple'), sp, rot=(0, math.radians(-30), 0), bev=0.01)
    if emperor:
        hd = R['J']['head']
        for k in range(16):
            a = math.radians(-150 + k * 20)
            l = ball(f'laurel{k}', 0.045, (0.3 * math.sin(a), 0.3 * math.cos(a) * -1 * -1, 0.46), M('laurel'), hd, scale=(1.0, 0.5, 0.35))
            l.rotation_euler = (0.3, 0, -a)
    return R
