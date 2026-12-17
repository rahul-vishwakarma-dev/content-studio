# Big Head Tales: "The Town That Couldn't Stop Dancing" (dancing plague of 1518, ~33 s toon3d Short). One file: sets, cast,
# acting, cameras, edit list.
#   python productions/dancing_plague_full/film.py still <shot> [t]     one frame (fast check: SPP=8 PCT=25)
#   python productions/dancing_plague_full/film.py shot <shot> [f0 f1]  render a shot -> out/toon3d/dancing_plague/frames/<shot>/
#   python productions/dancing_plague_full/film.py list                 edit list
# Sets: town (1500s half-timbered street/market square with a cathedral spire behind, a musicians' stage in shots 05-06) and
# shrine (a small hilltop chapel). Cast: generic fictional townsfolk (eu_* presets); Frau Troffea's real look is unknown.
# Shot lengths = voice cut points (voice at 1.08x) + 0.3 s handle; assemble.py trims to the word timings.
import os, sys, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FILM = 'dancing_plague_full'

EDL = [('01', 'town', 4.8, 'In 1518, a whole city caught a dancing plague.'),
       ('02', 'town', 7.6, "July, Strasbourg. A woman named Frau Troffea starts dancing in the street... and doesn't stop for nearly a week."),
       ('03', 'town', 3.2, 'Within days, more than thirty people join her.'),
       ('04', 'town', 3.1, 'One chronicle counts four hundred within a month.'),
       ('05', 'town', 5.2, "The city's fix? Hire musicians and build stages, so they could dance it out."),
       ('06', 'town', 3.8, 'Instead, dancers collapsed from exhaustion.'),
       ('07', 'shrine', 4.9, 'It only ended in September, when they were taken to a mountaintop shrine to pray.'),
       ('E1', 'town', 4.23, 'But why did it happen? Nobody knows for sure.'),
       ('E2', 'town', 6.45, 'The most popular theory: mass hysteria, in a city worn down by hunger and disease.'),
       ('E3', 'town', 3.82, "One person's strange behavior, copied by hundreds."),
       ('08', 'town', 3.2, 'Follow for more stories like this.')]
SHOTS = {s: dict(set=st, dur=d, line=l) for s, st, d, l in EDL}
FPS = 30
MODE = sys.argv[1] if len(sys.argv) > 1 else 'list'
if MODE == 'list':
    tot = 0
    for s, st, d, l in EDL: print(f'{s:4s} {st:8s} {d:4.1f}s {round(d * FPS):4d}f  {l}'); tot += d
    print(f'total {tot:.1f}s {round(tot * FPS)} frames'); sys.exit(0)
SHOT = sys.argv[2]; SET = SHOTS[SHOT]['set']; DUR = SHOTS[SHOT]['dur']; NF = round(DUR * FPS)
REAL = SHOT; SHOT = {'E1': '04', 'E2': '06', 'E3': '03'}.get(REAL, REAL)   # ending shots reuse these set-ups

import bpy, bmesh
from mathutils import Vector
from core import *; import look, toon, hybrid
from toon import lathe, ball, tube
from paths import out_dir

def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def seg(t, a, b): return ease((t - a) / (b - a))
def wobble(t, f, a): return a * math.sin(t * f) + 0.5 * a * math.sin(t * f * 2.3 + 1.0)

reset()
sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=38, sun_azim=-42, strength=5.0, exposure=0.45)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = FPS
sc.cycles.transparent_max_bounces = 16
if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.45
hybrid.set_sun(sun)
CACHE = os.path.join(os.environ.get('TOON3D_CACHE', '/tmp/toon3d_cache'), 'screens'); os.makedirs(CACHE, exist_ok=True)

# ===================================================================== MATERIALS + PROPS (our own designs)
COBBLE = toon.toon('cobble_ground', '#b9ab95', k=0.3)
STONE = [hybrid.cel(f'cobble{i}', c, shade=0.74) for i, c in enumerate(('#a89a86', '#c2b49c', '#968a78'))]
PLASTER = [hybrid.cel(f'plaster{i}', c, shade=0.8) for i, c in enumerate(('#f2e6c8', '#f0d9b0', '#e9ecd8', '#f3d6c4'))]
TIMBER = hybrid.cel('timber', '#5a3a26', shade=0.72)
ROOF = [hybrid.cel(f'roof{i}', c, shade=0.72) for i, c in enumerate(('#b9503a', '#a8432f', '#c45f40'))]
DARK = hybrid.cel('window', '#2a2230', shade=0.9, k=0.1)
SHUT = [hybrid.cel(f'shutter{i}', c, shade=0.75) for i, c in enumerate(('#3f7d8c', '#4f7a3a', '#b5473a'))]
SAND = hybrid.cel('sandstone', '#d88f78', shade=0.74)     # pink sandstone spire (generic, stylized)
WOOD = hybrid.cel('plank', '#9a6a40', shade=0.72)
CLOTH = [hybrid.cel(f'flag{i}', c, shade=0.8) for i, c in enumerate(('#d94a3a', '#f0b93a', '#3f7d8c', '#f4f1ea'))]
GRASS = toon.toon('grass', '#8fbf5a', k=0.3)
LEAF = [hybrid.cel(f'leaf{i}', c, shade=0.7) for i, c in enumerate(('#5e9a3e', '#6fae48', '#4f8a36'))]
CHAPEL = hybrid.cel('chapel', '#e9e1cf', shade=0.78)
PAGE = hybrid.cel('page', '#f4ead0', shade=0.85)
LEATHER = hybrid.cel('leather', '#7a3a24', shade=0.72)
DRUM = hybrid.cel('drum', '#c0452f', shade=0.75); SKIN = hybrid.cel('drumskin', '#f3e6c4', shade=0.85)
FLOWER = hybrid.cel('flowers', '#e8545c', shade=0.8)
RED_SHOE = hybrid.cel('red_shoe', '#d62b2b', shade=0.72)

def ink_decal_mat(name, path):
    """Image with alpha laid over a surface: cel-like emission of the image, transparent where alpha is 0."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); tc = nt.nodes.new('ShaderNodeTexCoord')
    img = nt.nodes.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(path, check_existing=True); img.name = 'IMG'
    L.new(tc.outputs['UV'], img.inputs['Vector'])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 0.8; L.new(img.outputs['Color'], em.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    L.new(img.outputs['Alpha'], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface']); return m

def decal(name, w, h, loc, rot, mat, parent=None):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    f = bm.faces.new(vs)
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = c
    return obj_from_bm(name, bm, mat, parent, loc, rot)

def chronicle_art(marks, big=False):
    """Right-hand book page: our own decorative script squiggles, tally marks (0..60) and, at the end, a big red '400'."""
    from PIL import Image, ImageDraw, ImageFont
    p = os.path.join(CACHE, f'chron_{marks}_{int(big)}.png')
    if os.path.exists(p): return p
    W_, H_ = 700, 900; im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rnd = random.Random(7)
    blk = (30, 22, 18, 255); red = (190, 36, 24, 255)
    for r in range(5):        # a few lines of 'writing' at the top
        y = 60 + r * 42; x = 50
        while x < 620:
            n = rnd.randint(3, 6); pts = [(x + i * 8, y + 9 * math.sin(i * 1.3 + r + x)) for i in range(n)]
            d.line(pts, fill=blk, width=8, joint='curve'); x += n * 8 + 18
    for k in range(min(marks, 60)):   # tally groups of five, 6 per row
        g, i = divmod(k, 5); row, col = divmod(g, 4); x0 = 70 + col * 150; y0 = 300 + row * 110
        if i < 4: d.line([(x0 + i * 24, y0), (x0 + i * 24 + 4, y0 + 80)], fill=blk, width=10)
        else: d.line([(x0 - 12, y0 + 62), (x0 + 96, y0 + 14)], fill=red, width=10)
    if big:
        try:
            f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fonts', 'Montserrat-Variable.ttf'), 210)
            try: f.set_variation_by_name('ExtraBold')
            except Exception: pass
        except Exception: f = ImageFont.load_default()
        d.text((350, 700), '400', font=f, fill=red, anchor='mm')
        d.ellipse((90, 590, 610, 820), outline=red, width=12)
    im.save(p); return p

def set_page(root, path):
    m = bpy.data.objects[root['decal']].active_material
    m.node_tree.nodes['IMG'].image = bpy.data.images.load(path, check_existing=True)

def roof_prism(name, w, d, h, loc, mat, parent=None, rot=(0, 0, 0)):
    """Steep gable roof: triangle profile in X/Z, ridge along Y (depth d), with overhang."""
    o = prism(name, [(-w / 2 - 0.15, 0.0), (w / 2 + 0.15, 0.0), (0.0, h)], d + 0.3, loc, mat, parent, rot, bev=0.03)
    hybrid.hull(o, 0.02); return o

def house(name, x, y, w, h, d=3.0, rot_z=0.0, seed=0, door=True):
    """1500s half-timbered house, front facing -Y: plaster walls, dark timber frame (posts, rails, braces), a jettied upper
    floor, shuttered windows, flower box, steep tiled gable roof facing the street."""
    rnd = random.Random(seed); root = empty(name, (x, y, 0), (0, 0, rot_z)); P = PLASTER[seed % 4]
    h1 = h * 0.45
    g = box(name + '_g', (w, d, h1), (0, d / 2, h1 / 2), P, root, bev=0.04); hybrid.hull(g, 0.02)
    up = box(name + '_u', (w + 0.2, d + 0.2, h - h1), (0, d / 2 - 0.1, h1 + (h - h1) / 2), P, root, bev=0.04); hybrid.hull(up, 0.02)
    fy = -0.03; fy2 = -0.13
    for k in range(5):     # posts on the front, both floors
        px = -w / 2 + 0.07 + k * (w - 0.14) / 4
        box(f'{name}_p{k}', (0.12, 0.08, h1), (px, fy, h1 / 2), TIMBER, root, bev=0.01)
        box(f'{name}_pu{k}', (0.12, 0.08, h - h1), (px * (w + 0.2) / w, fy2, h1 + (h - h1) / 2), TIMBER, root, bev=0.01)
    for z in (h1 - 0.06, h1 + 0.06, h - 0.06):
        box(f'{name}_r{z:.2f}', (w + 0.25, 0.09, 0.12), (0, fy2 if z > h1 else fy, z), TIMBER, root, bev=0.01)
    box(f'{name}_rm', (w + 0.25, 0.09, 0.1), (0, fy2, h1 + (h - h1) * 0.55), TIMBER, root, bev=0.01)
    for k in range(4):     # braces in the upper panels
        a = -w / 2 + 0.1 + (k + 0.5) * (w - 0.2) / 4; s_ = 1 if k % 2 == 0 else -1
        L_ = (h - h1) * 0.5
        box(f'{name}_br{k}', (0.09, 0.08, L_ * 1.25), (a, fy2 - 0.005, h1 + (h - h1) * 0.27), TIMBER, root, rot=(0, s_ * 0.6, 0), bev=0.01)
    # windows: upper row with shutters, ground row
    for k in range(2):
        wx = (-0.5 + k) * w * 0.48
        box(f'{name}_w{k}', (0.42, 0.06, 0.5), (wx, fy2 - 0.02, h1 + (h - h1) * 0.75), DARK, root, bev=0.01)
        for sx in (-1, 1):
            s = box(f'{name}_s{k}{sx}', (0.2, 0.05, 0.52), (wx + sx * 0.33, fy2 - 0.04, h1 + (h - h1) * 0.75), SHUT[seed % 3], root,
                    rot=(0, 0, sx * 0.35), bev=0.01); hybrid.hull(s, 0.006)
        fb = box(f'{name}_fb{k}', (0.5, 0.16, 0.12), (wx, fy2 - 0.1, h1 + (h - h1) * 0.75 - 0.32), WOOD, root, bev=0.01); hybrid.hull(fb, 0.006)
        for i in range(4): ball(f'{name}_fl{k}{i}', 0.06, (wx - 0.18 + i * 0.12, fy2 - 0.1, h1 + (h - h1) * 0.75 - 0.22), FLOWER, root)
    if door:
        dx = rnd.uniform(-0.25, 0.25) * w
        box(f'{name}_door', (0.75, 0.06, 1.45), (dx, fy - 0.02, 0.73), TIMBER, root, bev=0.02)
        box(f'{name}_lint', (0.95, 0.1, 0.12), (dx, fy - 0.04, 1.5), TIMBER, root, bev=0.01)
        st = box(f'{name}_step', (1.0, 0.35, 0.12), (dx, -0.17, 0.06), STONE[1], root, bev=0.02); hybrid.hull(st, 0.008)
    else:
        box(f'{name}_gw', (0.5, 0.06, 0.6), (0, fy - 0.02, h1 * 0.55), DARK, root, bev=0.01)
    # gable facing the street: roof ridge along Y? No: the gable end faces -Y, so ridge along Y
    rf = roof_prism(f'{name}_roof', w + 0.2, d + 0.2, h * 0.75, (0, d / 2 - 0.1, h), ROOF[seed % 3], root)
    gb = prism(f'{name}_gable', [(-w / 2 - 0.05, 0.0), (w / 2 + 0.05, 0.0), (0.0, h * 0.7)], 0.1, (0, -0.1, h), P, root, bev=0.01)
    box(f'{name}_gw2', (0.3, 0.05, 0.35), (0, -0.16, h + h * 0.22), DARK, root, bev=0.01)
    return root

def spire(name, loc, s=1.0):
    """Generic Gothic church tower with one tall pointed spire (stylized, our own design)."""
    root = empty(name, loc)
    t = box(name + '_t', (3.2 * s, 3.2 * s, 14 * s), (0, 0, 7 * s), SAND, root, bev=0.1); hybrid.hull(t, 0.04)
    for k in range(3):
        box(f'{name}_win{k}', (0.6 * s, 0.1, 2.2 * s), ((-1 + k) * 0.95 * s, -1.62 * s, 9.5 * s), DARK, root, bev=0.05)
    o = box(name + '_oct', (2.2 * s, 2.2 * s, 5 * s), (0, 0, 16.5 * s), SAND, root, rot=(0, 0, 0.785), bev=0.08); hybrid.hull(o, 0.04)
    c = cyl(name + '_cone', 1.5 * s, 10 * s, (0, 0, 24 * s), SAND, root, n=8, r2=0.05, bev=0.05); hybrid.hull(c, 0.04)
    for sx in (-1, 1):
        p = cyl(f'{name}_pin{sx}', 0.35 * s, 3 * s, (sx * 1.45 * s, -1.45 * s, 15.5 * s), SAND, root, n=6, r2=0.02, bev=0.02); hybrid.hull(p, 0.02)
    nave = box(name + '_nave', (8 * s, 16 * s, 9 * s), (5.5 * s, 7 * s, 4.5 * s), SAND, root, bev=0.1); hybrid.hull(nave, 0.04)
    roof_prism(name + '_nroof', 8 * s, 16 * s, 4 * s, (5.5 * s, 7 * s, 9 * s), ROOF[1], root)
    return root

def bunting(name, a, b, n=11, sag=0.35):
    a, b = Vector(a), Vector(b); pts = []
    for i in range(n + 1):
        u = i / n; p = a.lerp(b, u); p.z -= sag * 4 * u * (1 - u); pts.append(p)
    for i in range(n):
        tube(f'{name}_c{i}', pts[i], pts[i + 1], 0.008, 0.008, TIMBER, None, n=6)
        m = (pts[i] + pts[i + 1]) / 2; d_ = (pts[i + 1] - pts[i]).normalized()
        f = prism(f'{name}_f{i}', [(-0.13, 0.0), (0.13, 0.0), (0.0, -0.3)], 0.01, m, CLOTH[i % 4], None,
                  (0, -math.atan2(d_.z, math.hypot(d_.x, d_.y)), math.atan2(d_.y, d_.x)), bev=0); hybrid.hull(f, 0.006)

def cobbles(n, xr, yr, seed=2):
    rnd = random.Random(seed)
    for i in range(n):
        o = ball(f'cob{i}', rnd.uniform(0.09, 0.15), (rnd.uniform(*xr), rnd.uniform(*yr), 0.0), STONE[i % 3], None,
                 scale=(1.2, 1.0, 0.18), seg=12)
        o.rotation_euler = (0, 0, rnd.uniform(0, 3))

def barrel(name, loc, s=1.0):
    b = lathe(name, [(0.0, 0.0), (0.2 * s, 0.0), (0.25 * s, 0.3 * s), (0.2 * s, 0.6 * s), (0.0, 0.6 * s)], WOOD, None, loc=loc, n=24); hybrid.hull(b, 0.01)
    for z in (0.1, 0.5):
        r = lathe(name + f'_h{z}', [(0.215 * s, z * s - 0.02), (0.24 * s, z * s - 0.02), (0.24 * s, z * s + 0.02), (0.215 * s, z * s + 0.02)], TIMBER, None, loc=loc, n=24)
    return b

def well(name, loc):
    root = empty(name, loc)
    w = lathe(name + '_w', [(0.45, 0.0), (0.6, 0.0), (0.6, 0.7), (0.45, 0.7)], STONE[1], root, n=32); hybrid.hull(w, 0.014)
    for sx in (-1, 1): p = box(f'{name}_p{sx}', (0.1, 0.1, 1.5), (sx * 0.55, 0, 1.4), TIMBER, root); hybrid.hull(p, 0.008)
    roof_prism(name + '_r', 1.3, 0.9, 0.5, (0, 0, 2.1), ROOF[0], root, rot=(0, 0, 1.5708))
    return root

def tree(name, loc, h=3.0, seed=1):
    rnd = random.Random(seed); root = empty(name, loc)
    t = tube(name + '_tr', (0, 0, 0), (0, 0, h * 0.55), 0.14, 0.1, WOOD, root, n=10); hybrid.hull(t, 0.012)
    for k in range(4):
        c = ball(f'{name}_c{k}', h * rnd.uniform(0.22, 0.3), (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), h * (0.6 + 0.12 * k)),
                 LEAF[k % 3], root, scale=(1.1, 1.1, 0.9), seg=20); hybrid.hull(c, 0.02)
    return root

def dust(name, n=8):
    m = hybrid.cel('dust', '#efe4d0', shade=0.82, k=0.25); P = []
    for i in range(n):
        p = ball(f'{name}{i}', 0.08, (0, 0, -50), m, None, seg=16); hybrid.hull(p, 0.01); P.append(p)
    return P

def puff_at(P, base, t, t0, rate=0.04, life=0.7, spread=0.45):
    for i, p in enumerate(P):
        born = t0 + i * rate; u = (t - born) / life
        if u < 0 or u > 1: p.location = (0, 0, -50); continue
        a = i * 2.39996; r = spread * ease(u)
        p.location = (base[0] + math.cos(a) * r, base[1] + math.sin(a) * r * 0.5 - 0.05, base[2] + 0.2 * u)
        s = (0.5 + 1.2 * ease(u)) * (1 - max(0, u - 0.6) / 0.4); p.scale = (max(s, 0.01),) * 3

# ===================================================================== SETS
STAGE_Y = 1.8
def build_town():
    W = {}
    box('ground', (300, 300, 0.1), (0, 0, -0.05), COBBLE, bev=0)
    cobbles(220, (-4.5, 4.5), (-3.5, 3.0))
    # the square: a row of houses behind (y ~ 5), angled houses left and right, a second roofline and the spire far behind
    rnd = random.Random(4)
    xs = [(-7.2, 3.0, 5.4), (-4.1, 3.0, 6.0), (-1.1, 2.8, 5.2), (1.8, 2.9, 6.2), (4.8, 3.0, 5.6), (7.9, 3.1, 5.0)]
    for i, (x, w, h) in enumerate(xs):
        house(f'hb{i}', x, 4.6 + rnd.uniform(-0.2, 0.2), w, h, seed=i, door=(i != 3 or SHOT not in ('02', '08')))
    for sx in (-1, 1):
        for i in range(3):
            house(f'hs{sx}{i}', sx * (5.2 + i * 0.6), 1.8 - i * 2.9, 2.8, 5.0 + 0.4 * ((i + (sx > 0)) % 2), rot_z=sx * math.radians(70),
                  seed=i + 3 + (sx > 0), door=True)
    for i in range(8):
        x = -10 + i * 2.9
        house(f'hr{i}', x, 10.5 + rnd.uniform(-0.5, 0.5), 2.8, 6.0 + rnd.uniform(0, 1.5), seed=i + 7, door=False)
    spire('spire', (-3.0, 22.0, 0.0), 1.0)
    for i, x in enumerate((-14, -6, 10, 16)):
        tree(f'tb{i}', (x, 15 + i, 0), h=5.0, seed=i)
    # street life: well, barrels, bunting across the square
    well('well', (3.4, 2.2, 0)); barrel('bar0', (-3.4, 2.6, 0)); barrel('bar1', (-3.0, 2.9, 0), 0.9); barrel('bar2', (-3.65, 3.05, 0), 0.85)
    bunting('bunt0', (-5.5, 3.8, 4.2), (5.5, 3.8, 4.4)); bunting('bunt1', (-5.0, 0.6, 4.0), (5.0, 0.4, 3.9), n=10)
    W['dust'] = dust('dust') if SHOT == '06' else None
    if SHOT in ('05', '06'):
        # wooden stage in the market (the city built platforms for the dancers), striped skirt, posts with flags
        st = box('stage', (3.6, 2.2, 0.55), (0.3, STAGE_Y, 0.275), WOOD, bev=0.03); hybrid.hull(st, 0.016)
        for k in range(9):
            box(f'plank{k}', (0.02, 2.2, 0.01), (-1.4 + k * 0.4, STAGE_Y, 0.555), TIMBER, bev=0)
        for k in range(8):
            box(f'skirt{k}', (0.45, 0.03, 0.45), (-1.27 + k * 0.45, STAGE_Y - 1.12, 0.25), CLOTH[k % 2], bev=0.01)
        for sx in (-1, 1):
            p = cyl(f'post{sx}', 0.05, 2.0, (0.3 + sx * 1.75, STAGE_Y - 1.05, 1.5), TIMBER, n=10); hybrid.hull(p, 0.008)
            f = prism(f'pflag{sx}', [(0.0, 0.0), (0.55, -0.15), (0.0, -0.3)], 0.01, (0.3 + sx * 1.75, STAGE_Y - 1.05, 2.45), CLOTH[1 if sx < 0 else 0],
                      None, (0, 0, math.radians(-100 if sx > 0 else -80)), bev=0); hybrid.hull(f, 0.006)
        stp = box('stage_steps', (0.8, 0.5, 0.28), (-1.9, STAGE_Y - 0.6, 0.14), WOOD, bev=0.02); hybrid.hull(stp, 0.01)
    if SHOT == '04':
        # the chronicler's lectern with a big open book (our own page art)
        lec = box('lectern', (0.5, 0.4, 1.0), (0.55, -0.55, 0.5), WOOD, bev=0.02); hybrid.hull(lec, 0.012)
        top = empty('book', (0.55, -0.62, 1.06), (math.radians(28), 0, 0))
        cov = box('book_cover', (0.78, 0.52, 0.03), (0, 0, 0), LEATHER, top, bev=0.01); hybrid.hull(cov, 0.006)
        for sx in (-1, 1):
            pg = box(f'book_page{sx}', (0.36, 0.48, 0.04), (sx * 0.185, 0, 0.03), PAGE, top, rot=(0, sx * -0.05, 0), bev=0.012); hybrid.hull(pg, 0.004)
        dm = ink_decal_mat('page_ink', chronicle_art(0))
        d = decal('page_decal', 0.33, 0.43, (0.185, 0.0, 0.058), (0, -0.05, 0), dm, top); top['decal'] = d.name
        dl = ink_decal_mat('page_ink_l', chronicle_art(60)); decal('page_decal_l', 0.33, 0.43, (-0.185, 0.0, 0.058), (0, 0.05, 0), dl, top)
        W['book'] = top
    return W

def build_shrine():
    W = {}
    box('ground', (300, 300, 0.1), (0, 0, -0.05), GRASS, bev=0)
    rnd = random.Random(9)
    # hilltop: the chapel on a rise at the back, a stone path up to it, rolling hills and a valley far below
    hill = ball('rise', 6.0, (0.0, 8.5, -3.6), GRASS, None, scale=(1.6, 1.2, 0.75), seg=40); hybrid.hull(hill, 0.04)
    ch = empty('chapel', (0.0, 8.0, 0.88))
    b = box('ch_body', (3.0, 4.0, 2.6), (0, 0, 1.3), CHAPEL, ch, bev=0.05); hybrid.hull(b, 0.02)
    roof_prism('ch_roof', 3.0, 4.0, 1.8, (0, 0, 2.6), ROOF[0], ch)
    gb = prism('ch_gable', [(-1.5, 0.0), (1.5, 0.0), (0.0, 1.7)], 0.1, (0, -2.0, 2.6), CHAPEL, ch, bev=0.01)
    box('ch_door', (0.9, 0.1, 1.6), (0, -2.04, 0.8), TIMBER, ch, bev=0.02)
    arch = cyl('ch_arch', 0.45, 0.1, (0, -2.04, 1.6), TIMBER, ch, rot=(math.radians(90), 0, 0), n=20)
    bt = box('ch_bell', (0.8, 0.8, 1.0), (0, -1.4, 4.6), CHAPEL, ch, bev=0.03); hybrid.hull(bt, 0.012)
    c = cyl('ch_cone', 0.6, 1.4, (0, -1.4, 5.8), ROOF[1], ch, n=4, r2=0.02, bev=0.02); c.rotation_euler = (0, 0, 0.785); hybrid.hull(c, 0.014)
    cr = box('cross_v', (0.06, 0.06, 0.5), (0, -1.4, 6.7), TIMBER, ch, bev=0.005); box('cross_h', (0.3, 0.06, 0.06), (0, -1.4, 6.75), TIMBER, ch, bev=0.005)
    box('ch_win', (0.35, 0.1, 0.6), (-1.52, 0, 1.6), DARK, ch, rot=(0, 0, 1.5708), bev=0.01)
    for i in range(14):    # stone path from the camera up to the door
        u = i / 13; p = Vector((0.2 * math.sin(u * 3), -2.0 + u * 7.6, 0.0))
        p.z = max(0.0, (p.y - 1.2) * 0.17) if p.y > 1.2 else 0.0
        o = ball(f'path{i}', 0.32, p, STONE[i % 3], None, scale=(1.3, 1.0, 0.15), seg=14); o.rotation_euler = (0, 0, rnd.uniform(0, 3))
    for i in range(14):
        x = -40 + i * 6.5 + rnd.uniform(-1, 1)
        o = ball(f'farhill{i}', rnd.uniform(6, 10), (x, 36 + rnd.uniform(0, 10), -3.0), LEAF[i % 3], None, scale=(1.6, 1.0, 0.6), seg=24); hybrid.hull(o, 0.06)
    for i, (x, y) in enumerate(((-4.0, 5.0), (4.2, 6.0), (-6.5, 9.0), (6.0, 10.5), (-2.8, 12.0), (3.0, 13.0))):
        tree(f'tr{i}', (x, y, 0 if y < 7 else 0.6), h=3.4 + 0.4 * (i % 3), seed=i + 3)
    for i in range(10):
        r_ = ball(f'rock{i}', rnd.uniform(0.15, 0.35), (rnd.uniform(-4, 4), rnd.uniform(-2.5, 4), 0), STONE[i % 3], None,
                  scale=(1.2, 1.0, 0.6), seg=14); hybrid.hull(r_, 0.01)
    for i in range(18):   # wild flowers
        ball(f'wf{i}', 0.05, (rnd.uniform(-4, 4), rnd.uniform(-2.5, 3), 0.05), CLOTH[i % 2] if i % 3 else FLOWER, None)
    return W

# ===================================================================== CAST + POSES
P_IDLE = {'shoulder.L': (-6, 0, 12), 'shoulder.R': (-6, 0, -12), 'elbow.L': (-20, 0, 0), 'elbow.R': (-20, 0, 0)}
P_SHRUG = {'shoulder.L': (-30, 0, 42), 'elbow.L': (-80, 0, 0), 'shoulder.R': (-30, 0, -42), 'elbow.R': (-80, 0, 0), 'neck': (0, 0, 8)}
P_POINT = dict(P_IDLE, **{'shoulder.R': (-80, 0, -10), 'elbow.R': (-10, 0, 0)})
P_WAVE = dict(P_IDLE, **{'shoulder.R': (-150, 0, -60), 'elbow.R': (-25, 0, 0)})
P_HIPS = {'shoulder.L': (12, 0, 40), 'elbow.L': (-95, 0, 0), 'shoulder.R': (12, 0, -40), 'elbow.R': (-95, 0, 0), 'spine': (3, 0, 0)}
P_WRITE = {'spine': (-14, 0, 0), 'neck': (-12, 0, 0), 'shoulder.L': (-55, 0, -12), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-70, 0, 14), 'elbow.R': (-25, 0, 0)}
P_PRAY = {'spine': (-6, 0, 0), 'neck': (-10, 0, 0), 'shoulder.L': (-45, 0, -30), 'elbow.L': (-105, 0, 0), 'shoulder.R': (-45, 0, 30), 'elbow.R': (-105, 0, 0),
          'hip.L': (0, 0, 4), 'knee.L': (92, 0, 0), 'hip.R': (0, 0, -4), 'knee.R': (92, 0, 0)}
P_DRUM = {'spine': (-4, 0, 0), 'shoulder.L': (-50, 0, -20), 'elbow.L': (-70, 0, 0), 'shoulder.R': (-50, 0, 20), 'elbow.R': (-70, 0, 0)}
P_PIPE = {'neck': (8, 0, 0), 'shoulder.L': (-70, 0, -28), 'elbow.L': (-95, 0, 0), 'shoulder.R': (-60, 0, 28), 'elbow.R': (-95, 0, 0)}

def put(R, P, hands=('fist', 'fist'), **face):
    hybrid.pose(R, P); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **face)

def talk(t, rate=9): return ('A', 'E', 'O', 'E')[int(t * rate) % 4]

BASE = {}
def place(R, x, y, rz):
    R['root'].location = (x, y, 0); R['root'].rotation_euler = (0, 0, math.radians(rz)); BASE[R['root'].name] = (x, y, rz)

def dance(R, t, ph=0.0, k=1.0, tired=0.0, speed=2.6, style=0):
    """Wild folk dance: alternate leg kicks, arms waving overhead, hip bounce, body spin wobble. k = energy, tired = 0..1 slump."""
    a = t * speed * math.pi + ph; s = math.sin(a); c = math.cos(a); kk = k * (1 - 0.5 * tired)
    x, y, rz = BASE[R['root'].name]
    P = {'hip.L': (-45 * max(0, s) * kk, 0, 4), 'knee.L': (70 * max(0, s) * kk, 0, 0),
         'hip.R': (-45 * max(0, -s) * kk, 0, -4), 'knee.R': (70 * max(0, -s) * kk, 0, 0),
         'spine': (-6 * tired + 6 * c * kk, 0, 10 * s * kk), 'neck': (-14 * tired, 0, -8 * s * kk)}
    if style == 0:     # both arms up, waving
        P.update({'shoulder.L': (-140 + 25 * s * kk, 0, 62 + 15 * c), 'elbow.L': (-30, 0, 0),
                  'shoulder.R': (-140 - 25 * s * kk, 0, -62 - 15 * c), 'elbow.R': (-30, 0, 0)})
    elif style == 1:   # hands on hips, stomping
        P.update({'shoulder.L': (12, 0, 40), 'elbow.L': (-95, 0, 0), 'shoulder.R': (12, 0, -40), 'elbow.R': (-95, 0, 0)})
    else:              # one arm up, one out (twirl)
        P.update({'shoulder.L': (-150, 0, 62 + 10 * s), 'elbow.L': (-20, 0, 0), 'shoulder.R': (-20, 0, -80 - 10 * c), 'elbow.R': (-15, 0, 0)})
    if tired > 0:      # droopy arms
        for j in ('shoulder.L', 'shoulder.R'):
            v = P[j]; P[j] = (v[0] * (1 - 0.6 * tired), v[1], v[2] * (1 - 0.4 * tired))
    R['J']['hips'].location.z = 0.6 + 0.05 * abs(c) * kk
    R['root'].rotation_euler.z = math.radians(rz + 25 * math.sin(a * 0.5) * kk)
    R['root'].location = (x + 0.05 * math.sin(a * 0.5) * kk, y, 0)
    return P

def fall(R, t, t0, dur=0.5, side=1):
    """Collapse backwards onto the stage floor (root tips back about its feet, lifted so the body rests on the floor)."""
    u = ease((t - t0) / dur); x, y, rz = BASE[R['root'].name]
    R['root'].rotation_euler = (0, math.radians(side * 84 * u), math.radians(rz * (1 - u)))
    R['root'].location = (x, y, R['base_z'] + 0.27 * math.sin(u * math.pi / 2)); return u

def drum_prop(R):
    root = R['root']; d = lathe(root.name + '_drum', [(0.0, -0.13), (0.17, -0.13), (0.18, 0.0), (0.17, 0.13), (0.0, 0.13)], DRUM, R['J']['spine'],
                                   loc=(0, -0.27, 0.05), n=28); d.rotation_euler = (math.radians(90), 0, 0); hybrid.hull(d, 0.01)
    sk = cyl(root.name + '_skin', 0.172, 0.01, (0, -0.27, 0.185), SKIN, R['J']['spine'], n=28, bev=0)
    for s in ('L', 'R'):
        st = tube(f'{root.name}_stick{s}', (0, -0.02, -0.03), (0, -0.2, -0.1), 0.012, 0.01, WOOD, R['J']['wrist.' + s], n=8); hybrid.hull(st, 0.004)
        b = ball(f'{root.name}_knob{s}', 0.022, (0, -0.2, -0.1), SKIN, R['J']['wrist.' + s])

def pipe_prop(R):
    p = tube(R['root'].name + '_pipe', (0, -0.29, 0.24), (0, -0.62, 0.05), 0.016, 0.03, WOOD, R['J']['head'], n=12); hybrid.hull(p, 0.005)
    b = lathe(R['root'].name + '_bell', [(0.03, 0.0), (0.06, -0.06), (0.0, -0.065)], WOOD, R['J']['head'], loc=(0, -0.62, 0.05), n=16)
    b.rotation_euler = (math.radians(-60), 0, 0); hybrid.hull(b, 0.005)

def quill(R):
    q = tube(R['root'].name + '_quill', (0, -0.03, -0.02), (0.02, 0.08, -0.22), 0.008, 0.004, PAGE, R['J']['wrist.R'], n=8); hybrid.hull(q, 0.003)
    f = ball(R['root'].name + '_feather', 0.05, (0.015, 0.05, -0.17), PAGE, R['J']['wrist.R'], scale=(0.3, 0.5, 1.4)); hybrid.hull(f, 0.004)

def red_shoes(R):
    for s in ('L', 'R'):
        for o in R['J']['ankle.' + s].children:
            if o.name.startswith('boot'): o.active_material = RED_SHOE

CAST_02 = [('frau', 'eu_woman', 0.0, 0.2, 0)]
DANCERS = [('frau', 'eu_woman', 0.0, 0.0, 0), ('d1', 'eu_man', -1.25, 0.6, 20), ('d2', 'eu_woman2', 1.2, 0.5, -20), ('d3', 'eu_man2', -0.6, 1.7, 10),
           ('d4', 'eu_musician', 0.75, 1.9, -15), ('d5', 'eu_woman2', -2.2, 1.6, 30), ('d6', 'eu_man', 2.1, 1.5, -30), ('d7', 'eu_man2', 0.1, 3.0, 0)]

def build_cast(W):
    C = {}
    if SHOT in ('01', '03'):
        for nm, sp, x, y, rz in DANCERS: C[nm] = hybrid.character(nm, (x, y, 0), math.radians(rz), sp); place(C[nm], x, y, rz)
    elif SHOT in ('02', '08'):
        C['frau'] = hybrid.character('frau', (0.4, 3.6, 0), 0.0, 'eu_woman'); place(C['frau'], 0.4, 3.4, 0)
        if SHOT == '02':
            C['husb'] = hybrid.character('husb', (1.8, 4.3, 0), math.radians(-35), 'eu_man'); place(C['husb'], 1.75, 4.25, -35)
            C['nb'] = hybrid.character('nb', (-1.6, 4.25, 0), math.radians(30), 'eu_woman2'); place(C['nb'], -1.6, 4.25, 30)
    elif SHOT == '04':
        C['chron'] = hybrid.character('chron', (0.02, -0.5, 0), math.radians(90), 'eu_council'); place(C['chron'], 0.02, -0.5, 90); quill(C['chron'])
        for nm, sp, x, y, rz in DANCERS[:6]:
            C[nm] = hybrid.character(nm, (x - 0.4, y + 1.6, 0), math.radians(rz), sp); place(C[nm], x - 0.4, y + 1.6, rz)
    elif SHOT in ('05', '06'):
        z = 0.555
        C['drum'] = hybrid.character('drum', (-1.0, STAGE_Y + 0.55, z), math.radians(15), 'eu_musician'); drum_prop(C['drum'])
        C['piper'] = hybrid.character('piper', (1.55, STAGE_Y + 0.6, z), math.radians(-20), 'eu_man2'); pipe_prop(C['piper'])
        for nm, sp, x, y, rz in (('frau', 'eu_woman', 0.25, STAGE_Y - 0.1, 0), ('d1', 'eu_man', -0.55, STAGE_Y - 0.35, 15), ('d2', 'eu_woman2', 1.0, STAGE_Y - 0.3, -15)):
            C[nm] = hybrid.character(nm, (x, y, z), math.radians(rz), sp); place(C[nm], x, y, rz)
        for k in ('drum', 'piper', 'frau', 'd1', 'd2'):
            C[k]['base_z'] = z; C[k]['root'].location.z = z
        if SHOT == '05':
            C['council'] = hybrid.character('council', (-1.9, -0.6, 0), math.radians(40), 'eu_council'); place(C['council'], -1.9, -0.6, 40)
            for nm, sp, x, y, rz in (('d5', 'eu_woman2', -0.6, -0.2, 160), ('d6', 'eu_man', 1.6, 0.1, 200)):
                C[nm] = hybrid.character(nm, (x, y, 0), math.radians(rz), sp); place(C[nm], x, y, rz)
    else:   # shrine: dancers kneel in a row facing the chapel, red shoes on their feet
        for nm, sp, x, y in (('frau', 'eu_woman', 0.0, 2.6), ('d1', 'eu_man', -1.05, 2.4), ('d2', 'eu_woman2', 1.05, 2.4), ('d3', 'eu_man2', -0.5, 1.4), ('d4', 'eu_woman2', 0.6, 1.4)):
            C[nm] = hybrid.character(nm, (x, y, 0), math.radians(180), sp); place(C[nm], x, y, 180); red_shoes(C[nm])
    for k, R in C.items():
        if 'base_z' not in R: R['base_z'] = 0.0
    return C

# ===================================================================== ACTING (t = seconds into the shot)
def blink_at(t, *ts): return 1.0 if any(a < t < a + 0.08 for a in ts) else 0.0

def act(C, W, t):
    if SHOT == '01':   # the whole square is dancing; Frau in front, grinning, everyone else wild
        exprs = ['happy', 'surprised', 'happy', 'confused', 'happy', 'surprised', 'smiling', 'happy']
        for i, (nm, sp, x, y, rz) in enumerate(DANCERS):
            put(C[nm], dance(C[nm], t, ph=i * 1.3, k=1.0, style=i % 3), ('open', 'open'), expr=exprs[i], gaze=(0.0, 0.1),
                blink=blink_at(t, 1.2 + i * 0.3))
    elif SHOT == '02':   # Frau alone in front of her house: taps a foot, then dances; neighbours stare. Later (a week on): exhausted, still dancing
        f, hb, nb = C['frau'], C['husb'], C['nb']
        if t < 3.4:     # a sunny morning; then her foot starts tapping by itself
            tap = seg(t, 2.2, 2.6); P = dict(P_IDLE); P['hip.R'] = (-20 * max(0, math.sin(t * 14)) * tap, 0, -4)
            P['knee.R'] = (25 * max(0, math.sin(t * 14)) * tap, 0, 0)
            put(f, P, ('open', 'open'), expr='smiling' if t < 2.2 else 'confused', gaze=(0.0, -0.4) if t > 2.2 else (0.3, 0.0), blink=blink_at(t, 0.9, 2.9))
        elif t < 5.2:
            put(f, dance(f, t, k=seg(t, 3.4, 3.9), style=2), ('open', 'open'), expr='surprised' if t < 4.3 else 'happy', gaze=(-0.2, 0.2))
        else:
            put(f, dance(f, t, k=0.75, tired=0.9, style=0, speed=2.0), ('open', 'open'), expr='confused', lid=0.55, mouth='wavy', gaze=(0.0, -0.3))
        put(hb, P_SHRUG if t > 5.6 else hybrid.blend(P_IDLE, P_HIPS, seg(t, 3.6, 4.0)), ('open', 'open'),
            expr=('neutral' if t < 3.4 else 'surprised') if t < 5.2 else 'confused', gaze=(-0.5, 0.0), blink=blink_at(t, 1.8, 6.5))
        put(nb, hybrid.blend(P_IDLE, P_POINT if t < 5.2 else P_IDLE, seg(t, 3.7, 4.1)), ('open', 'open'),
            expr=('smiling' if t < 3.4 else 'surprised') if t < 5.2 else 'confused', gaze=(0.5, 0.0), mouth=talk(t, 7) if 4.1 < t < 5.0 else None)
    elif SHOT == '03':   # more and more join: back-row dancers start still, then catch the dance one by one
        for i, (nm, sp, x, y, rz) in enumerate(DANCERS):
            start = 0.0 if i == 0 else 0.15 + 0.3 * i
            k = seg(t, start, start + 0.4)
            P = hybrid.blend(P_IDLE, dance(C[nm], t, ph=i * 1.1, k=max(k, 0.001), style=i % 3), k)
            put(C[nm], P, ('open', 'open'), expr='surprised' if k < 0.6 else ('happy' if i % 2 else 'confused'), gaze=(0.0, 0.0))
    elif REAL == 'E1':   # the chronicler puts down his quill, looks up and shrugs: nobody knows
        ch = C['chron']; set_page(W['book'], chronicle_art(60, big=True))
        put(ch, hybrid.blend(P_WRITE, P_SHRUG, seg(t, 0.5, 0.9)), ('open', 'open'), expr='confused', mouth='wavy' if t > 1.0 else None,
            gaze=(-0.2, 0.0) if t < 1.5 else (-0.8, 0.0), blink=1.0 if 2.2 < t < 2.27 else 0.0)
        for i, (nm, sp, x, y, rz) in enumerate(DANCERS[:6]):
            put(C[nm], dance(C[nm], t, ph=i, k=0.9, style=i % 3), ('open', 'open'), expr='happy' if i % 2 else 'confused')
    elif SHOT == '04':   # the chronicler writes tally marks, they fill the page; a big red 400 appears; dancers behind
        ch = C['chron']; n = min(60, int(t * 30))
        set_page(W['book'], chronicle_art(n, big=t > 2.1))
        P = dict(P_WRITE); P['shoulder.R'] = (P['shoulder.R'][0] + wobble(t, 15, 5), 0, P['shoulder.R'][2] + wobble(t, 11, 6))
        put(ch, P, ('open', 'fist'), expr='surprised' if t > 2.1 else 'confident', gaze=(0.0, -0.8) if t < 2.1 else (-0.7, 0.1))
        for i, (nm, sp, x, y, rz) in enumerate(DANCERS[:6]):
            put(C[nm], dance(C[nm], t, ph=i, k=0.9, style=i % 3), ('open', 'open'), expr='happy' if i % 2 else 'confused')
    elif SHOT in ('05', '06'):
        dr, pp = C['drum'], C['piper']
        play = 1.0 if SHOT == '05' else 1.0 - seg(t, 2.2, 2.6)
        Pd = dict(P_DRUM); hit = abs(math.sin(t * 9)) * play
        Pd['shoulder.L'] = (-50 - 25 * hit, 0, -20); Pd['shoulder.R'] = (-50 - 25 * abs(math.sin(t * 9 + 1.5)) * play, 0, 20)
        put(dr, Pd, ('fist', 'fist'), expr='happy' if play > 0.5 else 'surprised', gaze=(0.3, 0.0))
        dr['J']['hips'].location.z = 0.6 + 0.03 * hit
        Pp = dict(P_PIPE); Pp['neck'] = (8 + 6 * math.sin(t * 6) * play, 0, 0)
        put(pp, Pp, ('fist', 'fist'), expr='confident' if play > 0.5 else 'surprised', mouth='U' if play > 0.5 else 'O', gaze=(-0.3, 0.0))
        if SHOT == '05':
            for i, nm in enumerate(('frau', 'd1', 'd2')):
                put(C[nm], dance(C[nm], t, ph=i * 1.7, k=1.0, style=(i + 1) % 3), ('open', 'open'), expr='happy' if i != 1 else 'surprised')
                C[nm]['root'].location.z = C[nm]['base_z']
            co = C['council']
            if t < 2.6:   put(co, hybrid.blend(P_IDLE, P_POINT, seg(t, 0.4, 0.8)), ('open', 'open'), expr='confident', mouth=talk(t, 7) if t > 0.6 else None, gaze=(0.4, 0.2))
            else:         put(co, P_HIPS, ('open', 'open'), expr='smiling', gaze=(0.4, 0.3), blink=blink_at(t, 3.4))
            for i, nm in enumerate(('d5', 'd6')):
                put(C[nm], dance(C[nm], t, ph=i * 2, k=0.9, style=i), ('open', 'open'), expr='happy')
        else:   # collapse one by one: d1, frau, d2
            for i, (nm, t0) in enumerate((('d1', 1.2), ('frau', 1.6), ('d2', 2.0))):
                if t < t0:
                    put(C[nm], dance(C[nm], t, ph=i * 1.7, k=0.6, tired=1.0, speed=2.0, style=0), ('open', 'open'), expr='confused', lid=0.6, mouth='wavy')
                    C[nm]['root'].location.z = C[nm]['base_z']
                else:
                    u = fall(C[nm], t, t0, 0.45, side=(-1) ** i)
                    put(C[nm], hybrid.blend(P_IDLE, P_SHRUG, u), ('open', 'open'), expr='confused', blink=1.0 if u > 0.98 and int(t * 2) % 3 == 0 else 0.0,
                        lid=0.7, mouth='wavy', gaze=(0.0, 0.0))
                    if W['dust']: puff_at(W['dust'], (C['frau']['root'].location.x, STAGE_Y - 0.1, 0.6), t, 1.9)
    elif SHOT == '07':   # kneeling in prayer before the chapel, still; a slow calm
        for i, nm in enumerate(('frau', 'd1', 'd2', 'd3', 'd4')):
            R = C[nm]; R['J']['hips'].location.z = 0.36
            P = dict(P_PRAY); P['neck'] = (-10 - 4 * math.sin(t * 1.5 + i), 0, 0)
            put(R, P, ('open', 'open'), expr='neutral', lid=0.85, mouth='rest', blink=0.0)
    elif SHOT == '08':   # Frau, tired but smiling, one last twirl, then waves goodbye
        f = C['frau']
        if t < 1.4: put(f, dance(f, t, k=0.8, style=2, speed=2.2), ('open', 'open'), expr='happy', gaze=(0.0, 0.0))
        else:
            f['root'].rotation_euler.z = 0.0; f['root'].location = (0.4, 3.4, 0); f['J']['hips'].location.z = 0.6
            P = dict(P_WAVE); P['elbow.R'] = (-25 + 20 * math.sin(t * 10), 0, 0)
            put(f, hybrid.blend(P_IDLE, P, seg(t, 1.4, 1.7)), ('open', 'open'), expr='smiling', gaze=(0.0, 0.0), blink=blink_at(t, 2.4))

# ===================================================================== CAMERAS (eye-level 3/4, always moving)
CAM = None
def camera(t):
    global CAM
    def put_cam(p, lk, lens, fstop=None, focus=None, ink=1.0):
        global CAM
        if CAM is None: CAM = look.camera(p, lk, lens=lens, fstop=fstop, focus=focus)
        look.aim(CAM, p, lk); CAM.data.lens = lens
        if fstop: CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = fstop; CAM.data.dof.focus_distance = focus
        else: CAM.data.dof.use_dof = False
        hybrid.set_ink_scale(ink)
    V = Vector
    if REAL == 'E1':
        u = seg(t, 0, DUR); put_cam(V((1.9, -1.55, 1.5)).lerp(V((1.65, -1.4, 1.5)), u), (0.1, -0.5, 1.3), 30, 4.0, 1.9, ink=0.9); return
    if REAL == 'E2':
        u = seg(t, 0, DUR); put_cam(V((-1.2, -3.2, 2.2)).lerp(V((-0.8, -2.7, 1.9)), u), (0.25, STAGE_Y, 0.9), 24, 5.6, 4.0, ink=1.1); return
    if REAL == 'E3':
        u = seg(t, 0, DUR); put_cam(V((0.0, -6.0, 3.2)).lerp(V((0.0, -4.6, 2.2)), u), (0.0, 1.4, 1.0), 24, 5.6, 5.5, ink=1.2); return
    if SHOT == '01':
        u = seg(t, 0, DUR); put_cam(V((0.5, -4.0, 1.05)).lerp(V((0.25, -3.2, 1.15)), u), (0.0, 1.2, 1.45), 26, 5.6, 3.6, ink=1.15)
    elif SHOT == '02':
        if t < 5.2: u = seg(t, 0, 5.2); put_cam(V((1.0, -0.4, 1.3)).lerp(V((0.8, 0.4, 1.3)), u), (0.4, 4.0, 1.6), 26, ink=1.1)
        else:       u = seg(t, 5.2, DUR); put_cam(V((-0.3, 1.4, 1.2)).lerp(V((-0.15, 1.75, 1.22)), u), (0.4, 3.4, 1.0), 32, 4.0, 2.0, ink=0.85)
    elif SHOT == '03':
        u = seg(t, 0, DUR); put_cam(V((0.0, -3.0, 1.25)).lerp(V((0.3, -4.9, 1.5)), u), (0.0, 1.4, 1.25), 26, 5.6, 4.5, ink=1.2)
    elif SHOT == '04':
        u = seg(t, 0, DUR); put_cam(V((0.3, -2.35, 1.55)).lerp(V((0.4, -2.1, 1.55)), u), (0.33, -0.58, 1.22), 25, 4.0, 1.6, ink=0.95)
    elif SHOT == '05':
        if t < 2.6: u = seg(t, 0, 2.6); put_cam(V((-2.25, -2.6, 1.25)).lerp(V((-2.1, -2.3, 1.25)), u), (-1.75, -0.6, 1.3), 30, 4.0, 1.8, ink=0.9)
        else:       u = seg(t, 2.6, DUR); put_cam(V((0.0, -3.4, 1.4)).lerp(V((0.3, -2.9, 1.5)), u), (0.25, STAGE_Y, 1.4), 26, 5.6, 3.2, ink=1.1)
    elif SHOT == '06':
        u = seg(t, 0, DUR); put_cam(V((0.7, -2.5, 1.6)).lerp(V((0.5, -2.1, 1.6)), u), (0.25, STAGE_Y, 1.0), 26, 5.6, 4.0, ink=1.1)
    elif SHOT == '07':
        u = seg(t, 0, DUR); put_cam(V((1.6, -1.4, 0.9)).lerp(V((0.9, -2.2, 1.3)), u), (0.0, 6.0, 2.2), 24, 5.6, 4.0, ink=1.15)
    elif SHOT == '08':
        u = seg(t, 0, DUR); put_cam(V((0.4, 0.35, 1.3)).lerp(V((0.4, 0.65, 1.3)), u), (0.4, 3.4, 1.15), 30, 4.0, 3.0, ink=1.0)

# ===================================================================== BUILD + RENDER
W = build_town() if SET == 'town' else build_shrine()
C = build_cast(W); hybrid.set_emit(1.0)
if MODE == 'still':
    T = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; frames = [round(T * FPS)]
    FR = os.environ.get('OUTDIR', out_dir(FILM, 'stills'))
else:
    f0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; f1 = int(sys.argv[4]) if len(sys.argv) > 4 else NF
    frames = range(f0, min(f1, NF)); FR = os.environ.get('OUTDIR', out_dir(FILM, 'frames', REAL))
import time
DEADLINE = float(os.environ.get('DEADLINE', 0))      # epoch s: stop cleanly before a frame that would overrun it
last_dt = 0.0
for f in frames:
    p = os.path.join(FR, f'{REAL}_{f:04d}.png' if MODE == 'still' else f'{f:04d}.png')
    if MODE == 'shot' and os.path.exists(p) and not os.environ.get('FORCE'): continue      # resumable
    if DEADLINE and time.time() + last_dt * 1.2 > DEADLINE:
        print('DEADLINE', SHOT, f, flush=True); break
    t0 = time.time()
    t = f / FPS; act(C, W, t); camera(t); sc.frame_set(f)
    if not os.environ.get('DRY'): look.render(p)
    last_dt = time.time() - t0
    print('FRAME', SHOT, f, 't', round(t, 3), flush=True)
else:
    if MODE == 'shot' and len(frames) == NF: open(os.path.join(FR, '.done'), 'w').write('ok')
