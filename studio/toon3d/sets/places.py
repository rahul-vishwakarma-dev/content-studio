# More simple places for storyboard films: country road, Paris street, hotel parlor, Chinese junk, Chinese hall, flooded arena,
# medieval college, Aztec lake city, city council ("indus": brick street with a covered drain).
# Every set keeps the acting area round the origin and faces the camera at -Y.
import math, random
from core import box, cyl
from toon import lathe, ball, tube
import hybrid

_M = {}
def M(k):
    if not _M:
        c = hybrid.cel
        _M.update(dust=c('pl_dust', '#dcb98a', 0.82), grass=c('pl_grass', '#8fae55', 0.76), grass2=c('pl_grass2', '#6f9647', 0.76), trunk=c('pl_trunk', '#7a5638', 0.74),
                  leaf=c('pl_leaf', '#5d8f3f', 0.72), leaf2=c('pl_leaf2', '#79a548', 0.72), wood=c('pl_wood', '#a87a4c', 0.74), wood2=c('pl_wood2', '#8d6238', 0.74),
                  cream=c('pl_cream', '#efe3c8', 0.8), cream2=c('pl_cream2', '#e2d0ac', 0.8), slate=c('pl_slate', '#5f6f86', 0.74), dark=c('pl_dark', '#33343f', 0.9),
                  stone=c('pl_stone', '#c9c2b4', 0.8), stone2=c('pl_stone2', '#b7ae9d', 0.8), iron=c('pl_iron', '#7d5b43', 0.74), wine=c('pl_wine', '#8c2f3b', 0.76),
                  gold=c('pl_gold', '#e0b04e', 0.84), sea=c('pl_sea', '#3f93b8', 0.82), sea2=c('pl_sea2', '#63b0cc', 0.85), sail=c('pl_sail', '#c8553a', 0.78),
                  lacq=c('pl_lacq', '#b33227', 0.74), lacq2=c('pl_lacq2', '#8e231d', 0.74), paper=c('pl_paper', '#f3ead4', 0.85), tuff=c('pl_tuff', '#e0c296', 0.78),
                  tuff2=c('pl_tuff2', '#cfae7f', 0.78), brick=c('pl_brick', '#c77a4e', 0.76), brick2=c('pl_brick2', '#b56a42', 0.76), white=c('pl_white', '#f4efe4', 0.82),
                  red=c('pl_red', '#c8402f', 0.76), sky=c('pl_sky', '#bfe0ee', 0.95))
    return _M[k]

def _b(name, size, loc, m, ink=0.012, bev=0.03, rot=(0, 0, 0), parent=None):
    o = box(name, size, loc, M(m), parent, rot=rot, bev=bev)
    if ink: hybrid.hull(o, ink)
    return o

def tree(name, x, y, s=1.0, m='leaf'):
    t = cyl(name + '_t', 0.12 * s, 1.6 * s, (x, y, 0.8 * s), M('trunk'), n=10); hybrid.hull(t, 0.012)
    for k, (dx, dz, r) in enumerate(((0, 2.2, 0.85), (-0.5, 1.8, 0.6), (0.55, 1.9, 0.6))):
        b = ball(f'{name}_l{k}', r * s, (x + dx * s, y, dz * s), M(m), None, scale=(1, 0.8, 0.85), seg=20); hybrid.hull(b, 0.02)

def road():
    """Long dusty road along X, rail fence, fields, trees and low hills (1900s Missouri)."""
    box('ground', (300, 300, 0.1), (0, 0, -0.06), M('grass'), bev=0)
    box('road', (120, 4.4, 0.06), (0, -0.4, -0.02), M('dust'), bev=0)
    for i in range(36):
        x = -18 + i; _b(f'post{i}', (0.1, 0.1, 0.9), (x, 2.3, 0.45), 'wood', 0.008)
    for z in (0.35, 0.72): _b(f'rail{z}', (37, 0.05, 0.1), (0, 2.25, z), 'wood2', 0.008)
    for i in range(9): tree(f'tree{i}', -16 + i * 4.1, 5.2 + (i % 3) * 1.7, 1.0 + 0.2 * (i % 2), ('leaf', 'leaf2')[i % 2])
    for i in range(10):
        h = ball(f'hill{i}', 9, (-50 + i * 11, 38 + (i % 3) * 5, -3.5), M(('grass2', 'grass')[i % 2]), None, scale=(1.4, 1, 0.7), seg=20); hybrid.hull(h, 0.05)

def tower(name, loc, h=10.0):
    """The Eiffel Tower in a few boxes: four leaning legs, two decks, a spire."""
    x, y, z = loc; w = h * 0.2
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k, (a, b, z0, z1, r) in enumerate(((1.0, 0.52, 0, 0.22, 0.05), (0.5, 0.24, 0.22, 0.45, 0.035))):
                t = tube(f'{name}_l{sx}{sy}{k}', (x + sx * w * a, y + sy * w * a, z + h * z0), (x + sx * w * b, y + sy * w * b, z + h * z1), h * r, h * r * 0.8, M('iron'), None, n=4)
                hybrid.hull(t, 0.0018 * h)
    for k, (ww, zz, hh) in enumerate(((0.62, 0.22, 0.03), (0.32, 0.45, 0.025))): _b(f'{name}_d{k}', (w * 2 * ww, w * 2 * ww, h * hh), (x, y, z + h * zz), 'iron', 0.0018 * h, 0.01)
    s = cyl(name + '_s', h * 0.045, h * 0.5, (x, y, z + h * 0.71), M('iron'), n=4, r2=h * 0.008); hybrid.hull(s, 0.0018 * h)
    _b(f'{name}_c', (h * 0.035, h * 0.035, h * 0.03), (x, y, z + h * 0.94), 'iron', 0.001 * h, 0.01)

def paris():
    """Paris street: cream houses with slate roofs left and right, the tower in the gap."""
    for i in range(14):
        for j in range(10): box(f'cob{i}_{j}', (0.98, 0.98, 0.06), (-7 + i, -5 + j, 0.0), M('stone' if (i + j * 2) % 3 else 'stone2'), bev=0.02)
    box('lawn', (200, 120, 0.05), (0, 66, -0.05), M('grass'), bev=0)
    for s in (-1, 1):
        for k in range(3):
            x, y = s * (3.9 + k * 1.1), 4.0 + k * 3.6; h = 4.6 + 0.5 * ((k + (s > 0)) % 2)
            _b(f'ph{s}{k}', (3.2, 3.4, h), (x, y, h / 2), ('cream', 'cream2')[k % 2], 0.02); _b(f'pr{s}{k}', (3.3, 3.5, 0.9), (x, y, h + 0.45), 'slate', 0.02, 0.2)
            for w in range(6):
                wx, wz = x - 1.0 + (w % 3) * 1.0, 1.5 + (w // 3) * 1.6
                box(f'pw{s}{k}{w}', (0.5, 0.08, 1.0), (wx, y - 1.73, wz), M('slate'), bev=0.01); _b(f'ps{s}{k}{w}', (0.62, 0.12, 0.07), (wx, y - 1.76, wz - 0.53), 'white', 0.005, 0.01)
    tower('eiffel', (0, 26, 0), 15.0)

def parlor():
    """Grand hotel room: wine wallpaper, gold frames, a tall window with the tower outside, a small table."""
    for i in range(12):
        for j in range(8): box(f'pq{i}_{j}', (0.74, 0.98, 0.04), (-4 + i * 0.75, -4 + j, 0.0), M('wood' if (i + j) % 2 else 'wood2'), bev=0.01)
    for x, w in ((-2.85, 3.3), (2.85, 3.3)): box(f'wall{x}', (w, 0.2, 4.4), (x, 2.6, 2.2), M('wine'), bev=0)
    box('wall_t', (2.5, 0.2, 1.2), (0, 2.6, 3.8), M('wine'), bev=0); box('wall_b', (2.5, 0.2, 0.7), (0, 2.6, 0.35), M('wine'), bev=0)
    for x in (-1.2, 0.0, 1.2): _b(f'wf{x}', (0.09, 0.12, 2.6), (x, 2.5, 1.95), 'white', 0.006)
    for z in (0.72, 2.0, 3.2): _b(f'wz{z}', (2.5, 0.12, 0.09), (0, 2.5, z), 'white', 0.006)
    for s in (-1, 1): _b(f'cur{s}', (0.55, 0.16, 3.0), (s * 1.5, 2.38, 1.75), 'gold', 0.012, 0.06)
    for x in (-2.7, 2.7): _b(f'fr{x}', (1.0, 0.07, 1.3), (x, 2.45, 2.3), 'gold', 0.01); box(f'pic{x}', (0.8, 0.08, 1.1), (x, 2.43, 2.3), M('slate'), bev=0.01)
    _b('dado', (9, 0.14, 0.12), (0, 2.46, 0.66), 'gold', 0.006)
    box('outside', (200, 100, 0.05), (0, 60, -2.0), M('grass'), bev=0); tower('eiffel', (0.5, 20, -2.0), 11.0)

def ship(chinese=True):
    """Deck of a ship at sea: a Chinese junk with red ribbed sails and more junks behind, or an ancient galley with a square sail."""
    box('sea', (400, 400, 0.1), (0, 150, -1.2), M('sea'), bev=0)
    rnd = random.Random(3)
    for i in range(26): box(f'wave{i}', (rnd.uniform(1.5, 4), 0.25, 0.06), (rnd.uniform(-16, 16), rnd.uniform(5, 40), -1.1), M('sea2'), bev=0.02)
    for i in range(14): box(f'deck{i}', (0.58, 8.0, 0.08), (-4 + i * 0.6, -1.0, 0.0), M('wood' if i % 2 else 'wood2'), bev=0.01)
    _b('gunwale', (8.6, 0.16, 0.16), (0, 2.9, 0.85), 'lacq', 0.01)
    for i in range(12): _b(f'bal{i}', (0.1, 0.1, 0.8), (-4 + i * 0.73, 2.9, 0.42), 'wood2', 0.006)
    if not chinese:
        m = cyl('mast', 0.1, 6.5, (1.5, 2.2, 3.25), M('wood2'), n=12); hybrid.hull(m, 0.01)
        _b('sail', (3.4, 0.06, 2.9), (1.5, 2.05, 4.0), 'white', 0.014); _b('sailband', (3.42, 0.07, 0.5), (1.5, 2.04, 4.0), 'red', 0.0); _b('yard', (3.8, 0.12, 0.12), (1.5, 2.02, 5.5), 'wood', 0.008)
        for i, (x, y, s) in enumerate(((-6, 15, 1.3), (-1.5, 24, 1.5), (7, 22, 1.4), (-12, 30, 1.6))): galley(f'gl{i}', (x, y, -1.1), s)
        return
    junk_sail('main', (1.9, 2.2, 0), 1.0)
    for i, (x, y, s) in enumerate(((-7, 16, 0.9), (-2.2, 24, 1.0), (5.5, 20, 0.9), (10, 32, 1.1), (-13, 30, 1.0), (1.8, 38, 1.0))): junk(f'jk{i}', (x, y, -1.1), s)

def junk_sail(name, loc, s=1.0):
    x, y, z = loc
    m = cyl(name + '_m', 0.1 * s, 6.5 * s, (x, y, z + 3.25 * s), M('wood2'), n=12); hybrid.hull(m, 0.01)
    for k in range(6):
        w = (2.6 - 0.18 * k) * s; _b(f'{name}_s{k}', (w, 0.06 * s, 0.68 * s), (x - 0.35 * s, y - 0.12 * s, z + (1.9 + k * 0.72) * s), 'sail', 0.01); _b(f'{name}_r{k}', (w + 0.1, 0.1 * s, 0.05 * s), (x - 0.35 * s, y - 0.14 * s, z + (1.55 + k * 0.72) * s), 'wood', 0.005, 0.01)

def junk(name, loc, s=1.0):
    x, y, z = loc
    _b(name + '_h', (4.2 * s, 1.5 * s, 0.9 * s), (x, y, z + 0.5 * s), 'wood2', 0.03, 0.2); _b(name + '_st', (1.1 * s, 1.5 * s, 0.9 * s), (x + 1.6 * s, y, z + 1.2 * s), 'lacq2', 0.03, 0.1)
    for dx, k in ((-1.0, 0.62), (0.6, 0.72)): junk_sail(f'{name}_sl{dx}', (x + dx * s, y, z + 0.4 * s), k * s)

def hall_cn():
    """Governor's hall: red lacquer columns, lattice screen, a raised desk chair."""
    for i in range(12):
        for j in range(9): box(f'hc{i}_{j}', (0.98, 0.98, 0.05), (-6 + i, -5 + j, 0.0), M('stone' if (i + j) % 2 else 'stone2'), bev=0.01)
    box('hc_wall', (14, 0.3, 5), (0, 3.6, 2.5), M('paper'), bev=0)
    for i in range(15): _b(f'lat{i}', (0.06, 0.1, 2.4), (-4.2 + i * 0.6, 3.4, 2.2), 'lacq2', 0.004, 0.01)
    for z in (1.0, 1.8, 2.6, 3.4): _b(f'latz{z}', (9, 0.1, 0.07), (0, 3.4, z), 'lacq2', 0.004, 0.01)
    for x in (-3.0, -1.55, 1.55, 3.0):
        c = cyl(f'hcol{x}', 0.2, 4.6, (x, 2.7, 2.3), M('lacq'), n=20); hybrid.hull(c, 0.012); _b(f'hbase{x}', (0.55, 0.55, 0.2), (x, 2.7, 0.1), 'stone', 0.01)
    _b('hbeam', (8, 0.3, 0.4), (0, 2.7, 4.4), 'lacq', 0.012); _b('hpanel', (1.7, 0.1, 0.7), (0, 2.5, 3.75), 'gold', 0.012)
    _b('hdais', (3.0, 1.4, 0.2), (0, 2.1, 0.1), 'lacq2', 0.012)

def arena(flooded=True):
    """Inside the Colosseum: a curved wall of arches round the arena floor; flooded = water instead of sand."""
    box('a_floor', (60, 60, 0.1), (0, 6, -0.06), M('sea' if flooded else 'tuff'), bev=0)
    if flooded:
        rnd = random.Random(7)
        for i in range(30): box(f'rip{i}', (rnd.uniform(0.6, 1.8), 0.08, 0.02), (rnd.uniform(-7, 7), rnd.uniform(-3, 9), 0.0), M('sea2'), bev=0.01)
    R = 13.0
    for tier in range(3):
        r = R + tier * 1.3; z0 = 0.0 if tier == 0 else 1.9 + (tier - 1) * 2.7; h = 1.9 if tier == 0 else 2.7
        for k in range(23):
            a = math.radians(-77 + k * 7); x, y = r * math.sin(a), r * math.cos(a) - 1.5; w = 2 * r * math.tan(math.radians(3.5)) + 0.02
            _b(f'aw{tier}_{k}', (w, 0.5, h), (x, y, z0 + h / 2), ('tuff', 'tuff2')[(k + tier) % 2], 0.02, 0.01, rot=(0, 0, -a))
            if tier: box(f'aa{tier}_{k}', (w * 0.5, 0.1, h * 0.6), (x - 0.3 * math.sin(a), y - 0.3 * math.cos(a), z0 + h * 0.42), M('dark'), bev=0.08, rot=(0, 0, -a))

def galley(name, loc, s=1.0, rz=0.0, color='red'):
    """Small Roman warship, side on: hull, oars, square sail."""
    from core import empty
    root = empty(name, loc, (0, 0, math.radians(rz)))
    def part(n, size, at, m, ink=0.012, bev=0.03, rot=(0, 0, 0)): return _b(f'{name}_{n}', tuple(v * s for v in size), tuple(v * s for v in at), m, ink, bev * s, rot, root)
    part('h', (3.0, 0.8, 0.55), (0, 0, 0.25), 'wood2', bev=0.18); part('rim', (3.1, 0.86, 0.1), (0, 0, 0.52), color, bev=0.04)
    part('ram', (0.7, 0.18, 0.16), (-1.75, 0, 0.1), 'gold'); part('mast', (0.09, 0.09, 2.0), (0.1, 0, 1.4), 'wood'); part('sail', (1.3, 0.05, 1.0), (0.1, -0.06, 1.75), 'white'); part('band', (1.3, 0.055, 0.22), (0.1, -0.065, 1.75), color, 0.0)
    for k in range(7): part(f'o{k}', (0.05, 1.0, 0.05), (-1.1 + k * 0.36, -0.75, 0.2), 'wood', 0.006, 0.01, rot=(math.radians(22), 0, 0))
    return root

def college():
    """Medieval Oxford: a stone quad with pointed doors, a tower and a lawn."""
    box('ground', (200, 200, 0.1), (0, 0, -0.06), M('grass'), bev=0); box('path', (2.4, 20, 0.05), (0, -3, 0.0), M('stone2'), bev=0)
    _b('cw', (13, 2.4, 3.6), (0, 6.0, 1.8), 'tuff', 0.02); _b('croof', (13.3, 2.7, 0.3), (0, 6.0, 3.7), 'slate', 0.015)
    for i in range(22): _b(f'mer{i}', (0.32, 0.25, 0.35), (-6.3 + i * 0.6, 4.85, 4.0), 'tuff', 0.008)
    _b('ct', (2.6, 2.6, 7.0), (0, 5.6, 3.5), 'tuff2', 0.02)
    for sx in (-1, 1): p = cyl(f'pin{sx}', 0.25, 1.5, (sx * 1.1, 4.5, 7.7), M('tuff'), n=6, r2=0.02); hybrid.hull(p, 0.01)
    box('cdoor', (1.2, 0.1, 2.0), (0, 4.27, 1.0), M('wood2'), bev=0.02); cyl('cdoor_t', 0.6, 0.1, (0, 4.27, 2.0), M('wood2'), rot=(math.radians(90), 0, 0), n=40)
    box('cwin', (0.8, 0.1, 1.6), (0, 4.27, 4.9), M('slate'), bev=0.05)
    for i, x in enumerate((-5.2, -3.9, -2.6, 2.6, 3.9, 5.2)): box(f'cw{i}', (0.55, 0.1, 1.5), (x, 4.77, 1.9), M('slate'), bev=0.06); _b(f'cs{i}', (0.75, 0.16, 0.1), (x, 4.75, 1.1), 'white', 0.005, 0.01)
    tree('ctree0', -4.4, 2.8, 0.8); tree('ctree1', 4.6, 3.0, 0.9, 'leaf2')

def lake_city():
    """Tenochtitlan: a stepped twin temple on an island in a lake, causeway, mountains."""
    box('lake', (300, 300, 0.1), (0, 60, -0.35), M('sea2'), bev=0); _b('causeway', (4.5, 26, 0.5), (0, 3, -0.25), 'stone', 0.02)
    _b('island', (26, 14, 0.6), (0, 22, -0.25), 'stone2', 0.03)
    for k in range(4): _b(f'tp{k}', (10 - 2 * k, 8 - 1.6 * k, 1.7), (0, 23, 0.85 + k * 1.7), ('cream', 'cream2')[k % 2], 0.03, 0.06)
    _b('tstair', (2.6, 6.8, 0.4), (0, 18.2, 3.3), 'white', 0.02, 0.02, rot=(math.radians(50), 0, 0))
    for sx, m in ((-1, 'red'), (1, 'slate')): _b(f'shr{sx}', (1.5, 1.6, 1.6), (sx * 1.1, 23.6, 7.6), 'white', 0.02); _b(f'shrr{sx}', (1.7, 1.8, 0.9), (sx * 1.1, 23.6, 8.8), m, 0.02, 0.1)
    for i, (x, w) in enumerate(((-10, 3), (-7, 2.4), (7, 2.6), (10.2, 3))): _b(f'lh{i}', (w, 2.4, 1.9), (x, 18 + (i % 2) * 2, 0.9), ('white', 'cream')[i % 2], 0.02)
    for i in range(9):
        p = cyl(f'mt{i}', 13, 11, (-56 + i * 14, 90 + (i % 2) * 8, 4), M('slate' if i % 2 else 'grass2'), n=6, r2=0.8); hybrid.hull(p, 0.08)

def indus():
    """Brick street of an Indus city: straight brick houses and a drain down the street, partly covered with brick slabs."""
    box('ground', (200, 200, 0.1), (0, 0, -0.06), M('tuff2'), bev=0)
    for i, (x, w, h) in enumerate(((-6.4, 3.1, 3.2), (-3.2, 3.1, 3.8), (0.0, 3.1, 3.4), (3.2, 3.1, 4.0), (6.4, 3.1, 3.3))):
        _b(f'ih{i}', (w, 3, h), (x, 4.9, h / 2), ('brick', 'brick2')[i % 2], 0.02, 0.03)
        for r in range(int(h / 0.3)): box(f'il{i}_{r}', (w - 0.06, 0.02, 0.025), (x, 3.385, 0.3 + r * 0.3), M(('brick2', 'brick')[i % 2]), bev=0)
        box(f'idr{i}', (0.8, 0.1, 1.7), (x + 0.4 * (-1) ** i, 3.37, 0.85), M('dark'), bev=0.02)
    for i in range(6): _b(f'ib{i}', (3.0, 2.6, 3.6 + (i % 3) * 0.5), (-8 + i * 3.2, 9.6, 1.9), ('brick2', 'brick')[i % 2], 0.02)
    for s in (-1, 1): _b(f'dk{s}', (18, 0.14, 0.16), (0, 1.35 + s * 0.3, 0.06), 'brick2', 0.01)
    box('dwater', (18, 0.46, 0.04), (0, 1.35, 0.04), M('sea2'), bev=0)
    for i in range(16):
        if i % 4 != 2: _b(f'dc{i}', (0.95, 0.72, 0.08), (-8 + i * 1.02, 1.35, 0.18), 'brick', 0.008, 0.02)
    _b('well', (1.1, 1.1, 0.7), (2.9, 2.5, 0.35), 'brick2', 0.014, 0.1); cyl('wellw', 0.4, 0.04, (2.9, 2.5, 0.72), M('dark'), n=24)

def car(name, loc, s=1.0, rz=0.0):
    """1904 open car, side on."""
    from core import empty
    root = empty(name, loc, (0, 0, math.radians(rz)))
    def part(n, size, at, m, ink=0.01, bev=0.03, rot=(0, 0, 0)): return _b(f'{name}_{n}', tuple(v * s for v in size), tuple(v * s for v in at), m, ink, bev * s, rot, root)
    part('b', (2.1, 0.9, 0.3), (0, 0, 0.55), 'lacq', bev=0.06); part('hood', (0.6, 0.7, 0.35), (-0.85, 0, 0.85), 'lacq', bev=0.08); part('seat', (0.6, 0.85, 0.16), (0.35, 0, 0.78), 'dark'); part('back', (0.14, 0.85, 0.6), (0.72, 0, 1.0), 'dark')
    part('lamp', (0.14, 0.2, 0.2), (-1.2, -0.3, 0.9), 'gold'); part('fl', (2.4, 0.95, 0.05), (0, 0, 0.42), 'wood2')
    for x in (-0.8, 0.8):
        for y in (-0.52, 0.52):
            w = cyl(f'{name}_w{x}{y}', 0.38 * s, 0.1 * s, (x * s, y * s, 0.38 * s), M('dark'), root, rot=(math.radians(90), 0, 0), n=28); hybrid.hull(w, 0.008)
            cyl(f'{name}_wc{x}{y}', 0.27 * s, 0.11 * s, (x * s, y * s, 0.38 * s), M('cream'), root, rot=(math.radians(90), 0, 0), n=24)
    st = tube(f'{name}_st', (-0.35 * s, 0, 0.85 * s), (-0.1 * s, 0, 1.15 * s), 0.025 * s, 0.025 * s, M('dark'), root, n=8)
    return root

def curtain(name, loc, s=1.0, w=1.3, h=2.6, m='red'):
    """A hanging curtain made of folds."""
    for k in range(int(w / 0.16)):
        c = cyl(f'{name}_{k}', 0.1, h * s, (loc[0] - w / 2 + 0.08 + k * 0.16, loc[1] + 0.03 * (k % 2), loc[2] + h * s / 2), M(m), n=12); hybrid.hull(c, 0.008)
    r = cyl(f'{name}_rod', 0.04, w + 0.4, (loc[0], loc[1], loc[2] + h * s + 0.02), M('gold'), rot=(0, math.radians(90), 0), n=10); hybrid.hull(r, 0.005)

def sack(name, loc, s=1.0, parent=None, lying=False):
    m = hybrid.cel('sack', '#cdaa72', 0.76)
    o = lathe(name, [(0.0, 0.0), (0.3 * s, 0.0), (0.38 * s, 0.25 * s), (0.36 * s, 0.7 * s), (0.22 * s, 1.0 * s), (0.1 * s, 1.1 * s), (0.19 * s, 1.24 * s), (0.0, 1.2 * s)], m, parent, loc=loc, n=28); hybrid.hull(o, 0.012)
    if lying: o.rotation_euler = (0, math.radians(90), 0)
    t = tube(name + '_cord', (-0.12 * s, 0, 1.1 * s), (0.12 * s, 0, 1.1 * s), 0.05 * s, 0.05 * s, hybrid.cel('sack_cord', '#8a5a36', 0.76), o, n=10)
    return o

def boat(name, loc, s=1.0, rz=0.0):
    from core import empty
    root = empty(name, loc, (0, 0, math.radians(rz)))
    for n, size, at, m in (('h', (2.4, 0.8, 0.3), (0, 0, 0.1), 'wood2'), ('rim', (2.5, 0.88, 0.08), (0, 0, 0.27), 'wood'), ('bow', (0.3, 0.3, 0.7), (-1.2, 0, 0.35), 'wood2'), ('stern', (0.3, 0.3, 0.7), (1.2, 0, 0.35), 'wood2')):
        _b(f'{name}_{n}', tuple(v * s for v in size), tuple(v * s for v in at), m, 0.01, 0.08 * s, parent=root)
    return root
