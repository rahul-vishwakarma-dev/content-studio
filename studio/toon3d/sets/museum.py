# A museum gallery: polished floor, dark walls with framed pictures, a lit glass case on a plinth at the origin.
# case(obj_builder) puts any prop inside the case; the acting area for visitors is y<-0.6, camera from -Y.
import math
from core import box, cyl, empty
from toon import lathe, ball
import hybrid

_M = {}
def M(k):
    if not _M:
        c = hybrid.cel
        _M.update(floor=c('mus_floor', '#b08a5e', shade=0.8), floor2=c('mus_floor2', '#9c774e', shade=0.8), wall=c('mus_wall', '#3c4a5c', shade=0.82),
                  trim=c('mus_trim', '#d9c08a', shade=0.8), plinth=c('mus_plinth', '#efe9dc', shade=0.82), glass=c('mus_glass', '#cfe8ef', shade=0.95, k=0.05),
                  frame=c('mus_frame', '#c79a3a', shade=0.8), pic1=c('mus_pic1', '#7a9a6a', shade=0.85), pic2=c('mus_pic2', '#b86a4a', shade=0.85),
                  rope=c('mus_rope', '#a8282c', shade=0.8), brass=c('mus_brass', '#d9b45a', shade=0.8), label=c('mus_label', '#f6f1e4', shade=0.9, k=0.1))
    return _M[k]

def gallery(case_h=1.05, ropes=True):
    for i in range(14):
        box(f'board{i}', (0.55, 16, 0.02), (-3.6 + i * 0.55, 0, 0.0), M('floor' if i % 2 else 'floor2'), bev=0)
    box('back_wall', (10, 0.2, 4.2), (0, 2.6, 2.1), M('wall'), bev=0)
    for sx in (-1, 1): box(f'side_wall{sx}', (0.2, 12, 4.2), (sx * 4.0, -2, 2.1), M('wall'), bev=0)
    box('wall_trim', (10, 0.24, 0.1), (0, 2.48, 0.9), M('trim'), bev=0.01)
    for i, (x, w, h, m) in enumerate(((-2.4, 1.2, 0.9, 'pic1'), (2.4, 1.0, 1.3, 'pic2'))):
        f = box(f'frame{i}', (w + 0.14, 0.06, h + 0.14), (x, 2.47, 2.3), M('frame'), bev=0.02); hybrid.hull(f, 0.008)
        box(f'pic{i}', (w, 0.04, h), (x, 2.44, 2.3), M(m), bev=0)
    p = box('plinth', (0.9, 0.9, case_h), (0, 0, case_h / 2), M('plinth'), bev=0.02); hybrid.hull(p, 0.012)
    # glass case = its brass edges only (the panes are left out so the exhibit reads clearly)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'case_edge{sx}{sy}', 0.012, 0.7, (sx * 0.4, sy * 0.4, case_h + 0.35), M('brass'), n=8)
    for k, (sz, loc) in enumerate((((0.82, 0.02, 0.02), (0, -0.4, case_h + 0.7)), ((0.82, 0.02, 0.02), (0, 0.4, case_h + 0.7)),
                                    ((0.02, 0.82, 0.02), (-0.4, 0, case_h + 0.7)), ((0.02, 0.82, 0.02), (0.4, 0, case_h + 0.7)))):
        box(f'case_top{k}', sz, loc, M('brass'), bev=0.003)
    g = None
    lb = box('case_label', (0.3, 0.02, 0.14), (0.25, -0.46, case_h - 0.2), M('label'), rot=(math.radians(-20), 0, 0), bev=0.004)
    if ropes:
        for x in (-1.1, 1.1):
            cyl(f'post{x}', 0.03, 0.9, (x, -0.75, 0.45), M('brass'), n=12); cyl(f'postb{x}', 0.12, 0.04, (x, -0.75, 0.02), M('brass'), n=16)
        for k in range(9):
            u = k / 8; x = -1.1 + 2.2 * u; z = 0.82 - 0.18 * math.sin(math.pi * u)
            ball(f'rope{k}', 0.025, (x, -0.75, z), M('rope'), None, seg=8)
    return {'case_top': case_h, 'glass': g}
