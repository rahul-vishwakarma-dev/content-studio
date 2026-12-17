# Ancient Mesopotamia (Ur, ~1750 BC): reuses the Egypt mud-brick street, swaps the peak for a ziggurat; robes, beards,
# copper ingots, clay tablets. Characters are hybrid presets dressed here (robe/beard/cap are props on the rig).
import math, random
from mathutils import Vector
from core import box, cyl, empty
from toon import lathe, ball, tube
import hybrid
from sets import egypt

_M = {}
def M(k):
    if not _M:
        c = hybrid.cel
        _M.update(zig=c('zig', '#c98f57', shade=0.74), zig2=c('zig2', '#b77d4a', shade=0.74), clay=c('tablet_clay', '#c99a6a', shade=0.78),
                  clay_d=c('tablet_mark', '#7a5232', shade=0.85, k=0.1), copper=c('ingot', '#c9733c', shade=0.72), copper_bad=c('ingot_bad', '#5f6a4a', shade=0.75),
                  beard=c('meso_beard', '#1b1513', shade=0.8), stall=c('stall_wood', '#8a6440', shade=0.74), cloth=c('awning', '#b8443a', shade=0.76))
    return _M[k]

def ziggurat(loc=(4.0, 48.0, 0.0), s=1.0):
    for i, (w, h) in enumerate(((30, 5), (22, 5), (14, 5))):
        z = sum(hh for _, hh in ((30, 5), (22, 5), (14, 5))[:i]) * s
        b = box(f'zig{i}', (w * s, w * 0.7 * s, h * s), (loc[0], loc[1], loc[2] + z + h * s / 2), M('zig' if i % 2 == 0 else 'zig2'), bev=0.3 * s)
        hybrid.hull(b, 0.06)
    st = box('zig_stair', (4 * s, 14 * s, 0.6 * s), (loc[0], loc[1] - 14 * s, 6 * s), M('zig2'), rot=(math.radians(36), 0, 0), bev=0.1)
    box('zig_shrine', (6 * s, 5 * s, 3 * s), (loc[0], loc[1], loc[2] + 16.5 * s), M('zig2'), bev=0.2)

def city():
    """Ur street: the mud-brick village + a ziggurat behind instead of the Theban peak."""
    egypt.village()
    for o in list(__import__('bpy').data.objects):
        if o.name == 'peak': o.hide_render = True
    ziggurat()

def robe(R, col, trim='#e0b04e', fringe=True):
    """Long wool robe from the hips to the ankles + a shawl over one shoulder (fringed hem)."""
    hp = R['J']['hips']; sp = R['J']['spine']; m = hybrid.cel('robe_' + R['root'].name, col, shade=0.74)
    tm = hybrid.cel('robe_trim_' + R['root'].name, trim, shade=0.8)
    sk = lathe('robe', [(0.0, 0.06), (0.19, 0.06), (0.23, -0.15), (0.27, -0.42), (0.29, -0.55), (0.0, -0.56)], m, hp, n=40)
    sk.scale = (1.0, 0.85, 1.0); hybrid.hull(sk, 0.013)
    if fringe:
        for k in range(28):
            a = k / 28 * math.tau; tube(f'fr{k}', (0.29 * math.cos(a), 0.85 * 0.29 * math.sin(a), -0.53), (0.3 * math.cos(a), 0.85 * 0.3 * math.sin(a), -0.6), 0.008, 0.006, tm, hp, n=5)
    sh = box('shawl', (0.12, 0.36, 0.5), (0.1, 0.0, 0.28), m, sp, rot=(0, math.radians(-28), 0), bev=0.04); hybrid.hull(sh, 0.01)
    return sk

def beard(R, col=None):
    hd = R['J']['head']; m = hybrid.cel('beard_' + R['root'].name, col, shade=0.8) if col else M('beard')
    b = ball('beard', 0.085, (0, -0.215, 0.0), m, hd, scale=(1.3, 0.55, 1.35)); hybrid.hull(b, 0.006)
    for k in range(3):
        tube(f'beard_curl{k}', (-0.05 + k * 0.05, -0.262, 0.04), (-0.05 + k * 0.05, -0.262, -0.07), 0.005, 0.005, hybrid.cel('beard_curl', '#5a4232', shade=0.9), hd, n=5)
    return b

def ingot(name, loc, bad=False, rot_z=0.0, parent=None):
    """Bun-shaped copper ingot (bad ones are green-grey and lumpy)."""
    o = ball(name, 0.11, loc, M('copper_bad' if bad else 'copper'), parent, scale=(1.4, 1.0, 0.45 if not bad else 0.6), seg=20)
    o.rotation_euler = (0, 0, rot_z); hybrid.hull(o, 0.006)
    if bad:
        for k in range(3): ball(f'{name}_lump{k}', 0.035, (0.05 * (k - 1), 0.02 * k, 0.05), M('copper_bad'), o, seg=10)
    return o

def tablet(name, loc, rot=(0, 0, 0), parent=None, rows=8, s=1.0):
    """Clay tablet (pillow-shaped) with rows of wedge marks; returns (root, [mark objects in order])."""
    root = empty(name, loc, rot, parent)
    t = box(name + '_body', (0.16 * s, 0.05 * s, 0.24 * s), (0, 0, 0), M('clay'), root, bev=0.02 * s); hybrid.hull(t, 0.006)
    marks = []
    for r in range(rows):
        for c in range(5):
            m = box(f'{name}_m{r}_{c}', (0.016 * s, 0.006, 0.008 * s), (-0.05 * s + c * 0.025 * s, -0.026 * s, 0.09 * s - r * 0.025 * s), M('clay_d'), root,
                    rot=(0, 0, math.radians(20 if (r + c) % 2 else -15)), bev=0)
            marks.append(m)
    return root, marks

def stall(loc=(0, 0, 0)):
    """Merchant's stall: a low table under a red cloth awning."""
    x, y, z = loc
    tb = box('stall_table', (1.6, 0.7, 0.75), (x, y, 0.375), M('stall'), bev=0.03); hybrid.hull(tb, 0.012)
    for sx in (-1, 1):
        p = cyl(f'stall_pole{sx}', 0.04, 2.3, (x + sx * 0.85, y + 0.25, 1.15), M('stall'), n=10); hybrid.hull(p, 0.006)
    a = box('stall_awning', (1.9, 1.1, 0.04), (x, y - 0.05, 2.25), M('cloth'), rot=(math.radians(-12), 0, 0), bev=0.01); hybrid.hull(a, 0.01)
