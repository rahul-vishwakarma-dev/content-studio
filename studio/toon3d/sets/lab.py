# A 1900s-1960s science lab: tiled floor, pale walls, a window, a long bench with flasks, shelves, a chalkboard.
# Bench top along x at y=0.55, height 0.92; the free floor in front (y<0) is the acting area; chalkboard on the back wall.
import math, random
from core import box, cyl, empty
from toon import lathe, ball
import hybrid

_M = {}
def M(k):
    if not _M:
        c = hybrid.cel
        _M.update(floor=c('lab_floor', '#c9d3cf', shade=0.8), floor2=c('lab_floor2', '#aebcb8', shade=0.8), wall=c('lab_wall', '#e6e2d3', shade=0.82),
                  trim=c('lab_trim', '#5f8a86', shade=0.78), bench=c('lab_bench', '#2f3a3d', shade=0.8), wood=c('lab_wood', '#8a6440', shade=0.75),
                  glass=c('lab_glass', '#bfe3e6', shade=0.85, k=0.15), liq=c('lab_liquid', '#8fd06a', shade=0.85, k=0.1),
                  liq2=c('lab_liquid2', '#e8c05a', shade=0.85, k=0.1), board=c('chalkboard', '#2c4a3c', shade=0.85, k=0.1),
                  sky=c('lab_sky', '#a9d6f0', shade=0.95, k=0.05), soil=c('soil', '#6b4a32', shade=0.78), tray=c('tray', '#b8643a', shade=0.76),
                  sprout=c('sprout', '#6cc04a', shade=0.78), chalk=c('chalk', '#f2f2ea', shade=0.95, k=0.05))
    return _M[k]

def flask(name, loc, s=1.0, liquid='liq'):
    f = lathe(name, [(0.0, 0.0), (0.09 * s, 0.0), (0.1 * s, 0.03 * s), (0.04 * s, 0.17 * s), (0.03 * s, 0.26 * s), (0.0, 0.26 * s)], M('glass'), None, loc=loc, n=24)
    hybrid.hull(f, 0.006)
    l = lathe(name + '_l', [(0.0, 0.004), (0.085 * s, 0.004), (0.09 * s, 0.03 * s), (0.06 * s, 0.09 * s), (0.0, 0.09 * s)], M(liquid), None, loc=loc, n=24)
    return f

def room(w=9.0, d=7.0, h=3.6, window=True, board=True):
    """Room from x=-w/2..w/2, back wall at y=d/2-? (y=2.4), open towards -Y (camera side)."""
    for i in range(int(w / 0.6) + 1):
        for j in range(int(d / 0.6) + 1):
            box(f'tile{i}_{j}', (0.6, 0.6, 0.02), (-w / 2 + i * 0.6, -d / 2 + j * 0.6, 0.0), M('floor' if (i + j) % 2 else 'floor2'), bev=0)
    box('backwall', (w + 2, 0.2, h), (0, 2.5, h / 2), M('wall'), bev=0)
    for sx in (-1, 1): box(f'sidewall{sx}', (0.2, d + 2, h), (sx * (w / 2 + 0.6), 0, h / 2), M('wall'), bev=0)
    box('dado', (w + 2, 0.22, 0.12), (0, 2.39, 1.05), M('trim'), bev=0.01)
    box('skirting', (w + 2, 0.22, 0.14), (0, 2.39, 0.07), M('trim'), bev=0.01)
    if window:
        box('window_sky', (1.6, 0.05, 1.3), (-2.8, 2.38, 2.25), M('sky'), bev=0)
        for k, (sx, sz, x, z) in enumerate(((1.75, 0.09, -2.8, 2.9), (1.75, 0.09, -2.8, 1.6), (0.09, 1.4, -3.66, 2.25), (0.09, 1.4, -1.94, 2.25),
                                            (0.06, 1.3, -2.8, 2.25), (1.6, 0.06, -2.8, 2.25))):
            fr = box(f'win_frame{k}', (sx, 0.08, sz), (x, 2.33, z), M('trim'), bev=0.01); hybrid.hull(fr, 0.006)
    W = {}
    if board:
        bd = box('chalkboard', (2.6, 0.06, 1.3), (1.6, 2.37, 2.1), M('board'), bev=0.01); hybrid.hull(bd, 0.01)
        fr = box('board_frame', (2.75, 0.05, 1.45), (1.6, 2.39, 2.1), M('wood'), bev=0.01); hybrid.hull(fr, 0.008)
        W['board'] = bd
    # bench along the back wall
    top = box('bench_top', (6.0, 0.9, 0.08), (0, 1.75, 0.92), M('bench'), bev=0.01); hybrid.hull(top, 0.01)
    cab = box('bench_cab', (5.9, 0.8, 0.86), (0, 1.8, 0.45), M('wood'), bev=0.02); hybrid.hull(cab, 0.012)
    rnd = random.Random(4)
    for i in range(7):
        x = -2.6 + i * 0.75 + rnd.uniform(-0.1, 0.1)
        if -0.6 < x < 0.6: continue
        flask(f'flask{i}', (x, 1.8 + rnd.uniform(-0.15, 0.1), 0.96), rnd.uniform(0.8, 1.3), 'liq' if i % 2 else 'liq2')
    sh = box('shelf', (2.2, 0.3, 0.05), (-0.3, 2.3, 2.75), M('wood'), bev=0.01); hybrid.hull(sh, 0.006)
    for i in range(6):
        b = cyl(f'bottle{i}', 0.07, 0.24, (-1.2 + i * 0.36, 2.28, 2.9), M('liq2' if i % 3 else 'glass'), n=16); hybrid.hull(b, 0.005)
    return W

def tray(name, loc, rows=3, cols=4, s=1.0):
    """Seed tray: clay frame + soil; returns (root, [(cell centre local)]) so a film can grow sprouts in it."""
    root = empty(name, loc)
    w, d = cols * 0.13 * s, rows * 0.13 * s
    fr = box(name + '_frame', (w + 0.04, d + 0.04, 0.07), (0, 0, 0.035), M('tray'), root, bev=0.008); hybrid.hull(fr, 0.006)
    box(name + '_soil', (w, d, 0.02), (0, 0, 0.065), M('soil'), root, bev=0)
    cells = [(-w / 2 + (c + 0.5) * 0.13 * s, -d / 2 + (r + 0.5) * 0.13 * s, 0.075) for r in range(rows) for c in range(cols)]
    return root, cells
