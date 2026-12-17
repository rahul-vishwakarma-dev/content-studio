# Big Head Tales: "Ancient Egyptian Workers Had Sick Days" (~30 s toon3d Short). One file: sets, cast, acting, cameras, edit list.
#   python productions/sick_days_strike/film.py still <shot> [t]     one frame (fast check: SPP=8 PCT=25)
#   python productions/sick_days_strike/film.py shot <shot> [f0 f1]  render a shot -> out/toon3d/tomb_builder_sick_notes/frames/<shot>/
#   python productions/sick_days_strike/film.py list                 edit list
# Sets: village (Deir el-Medina-style mud-brick street, scribe's table, Theban hills) and valley (Valley of the Kings: cliffs,
# a tomb doorway being cut). Cast: Nakht (worker), the scribe, Nakht's wife: generic fictional villagers, no real people.
# Shot lengths = voice cut points (voice at 1.08x) + 0.3 s handle; assemble.py trims to the word timings.
import os, sys, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FILM = 'sick_days_strike'

EDL = [('01', 'village', 5.1, 'Ancient Egyptian workers had sick days... and their excuses were written in stone.'),
       ('02', 'valley', 3.6, 'They built the royal tombs in the Valley of the Kings.'),
       ('03', 'village', 4.1, 'One stone lists forty workers, and why they missed work.'),
       ('04', 'village', 4.2, 'Often the scribe wrote just one word: ill.'),
       ('05', 'village', 3.8, 'Two had eye trouble. One was stung by a scorpion.'),
       ('06', 'village', 3.3, 'Other records blame a hangover... or a fight with his wife.'),
       ('07', 'valley', 4.9, 'And out of two hundred and eighty days, only about seventy look like full workdays.'),
       ('X1', 'valley', 3.76, 'But these same workers made history in another way.'),
       ('X2', 'village', 4.74, 'Around 1170 BC, their grain rations were eighteen days late.'),
       ('X3', 'valley', 3.72, 'So they threw down their tools and refused to work.'),
       ('X4', 'village', 2.66, 'Their protest: "We are hungry."'),
       ('X5', 'valley', 3.23, 'It may be the first strike in recorded history.'),
       ('08', 'village', 3.4, 'Follow for more stories like this.')]
SHOTS = {s: dict(set=st, dur=d, line=l) for s, st, d, l in EDL}
FPS = 30
MODE = sys.argv[1] if len(sys.argv) > 1 else 'list'
if MODE == 'list':
    tot = 0
    for s, st, d, l in EDL: print(f'{s:4s} {st:8s} {d:4.1f}s {round(d * FPS):4d}f  {l}'); tot += d
    print(f'total {tot:.1f}s {round(tot * FPS)} frames'); sys.exit(0)
SHOT = sys.argv[2]; SET = SHOTS[SHOT]['set']; DUR = SHOTS[SHOT]['dur']; NF = round(DUR * FPS)

import bpy, bmesh
from mathutils import Vector
from core import *; import look, toon, hybrid
from toon import lathe, ball, tube
from paths import out_dir

def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def seg(t, a, b): return ease((t - a) / (b - a))
def wobble(t, f, a): return a * math.sin(t * f) + 0.5 * a * math.sin(t * f * 2.3 + 1.0)

reset()
sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=36, sun_azim=-48, strength=5.2, exposure=0.45)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = FPS
sc.cycles.transparent_max_bounces = 16
if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.45
hybrid.set_sun(sun)
CACHE = os.path.join(os.environ.get('TOON3D_CACHE', '/tmp/toon3d_cache'), 'screens'); os.makedirs(CACHE, exist_ok=True)

# ===================================================================== MATERIALS + SMALL PROPS (our own designs)
SAND = toon.toon('sand', '#e3bf86', k=0.3)
MUD = [hybrid.cel(f'mudbrick{i}', c, shade=0.74) for i, c in enumerate(('#d9a46a', '#c98f57', '#e2b47c'))]
ROCK = [hybrid.cel(f'rock{i}', c, shade=0.72) for i, c in enumerate(('#d6a160', '#c48d52', '#e0b274'))]
DARK = hybrid.cel('doorway', '#2a1c14', shade=0.9, k=0.1)
WOOD = hybrid.cel('palmwood', '#8a6440', shade=0.72)
LEAF = hybrid.cel('palmleaf', '#5e9a3e', shade=0.7)
LIME = hybrid.cel('limestone', '#dcc79f', shade=0.78)
CLAY = hybrid.cel('jarclay', '#b8643a', shade=0.74)
REED = hybrid.cel('reed', '#cfa865', shade=0.75)
COPPER = hybrid.cel('copper', '#c77a3c', shade=0.75)

def ink_decal_mat(name, path):
    """Image with alpha laid over a surface (ink on stone): cel-like emission of the image, transparent where alpha is 0."""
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
    """Flat UV-mapped plane (w x h) in its local XY plane, facing +Z."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    f = bm.faces.new(vs)
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = c
    return obj_from_bm(name, bm, mat, parent, loc, rot)

def ostracon_art(lines, ill=False, mark_rows=0):
    """Our own decorative 'hieratic-like' squiggles in columns (black) with red-ink notes; not a copy of the real ostracon.
    lines: how many rows are written so far (0..14); ill: add a big red note; mark_rows: red ticks next to the first rows."""
    from PIL import Image, ImageDraw
    p = os.path.join(CACHE, f'ostracon_{lines}_{int(ill)}_{mark_rows}.png')
    if os.path.exists(p): return p
    W_, H_ = 1000, 820; im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rnd = random.Random(11)
    blk = (24, 18, 14, 255); red = (190, 36, 24, 255)
    for r in range(min(lines, 14)):
        y = 60 + r * 52; x = 70
        # a 'name' (black squiggle group), then a few red 'reason' strokes
        for k in range(rnd.randint(3, 5)):
            pts = [(x + i * 9, y + 15 * math.sin(i * 0.9 + k + r)) for i in range(rnd.randint(3, 5))]
            d.line(pts, fill=blk, width=15, joint='curve'); x += pts[-1][0] - pts[0][0] + 22
        if r % 3 != 1:
            x2 = 560 + rnd.randint(0, 40)
            for k in range(rnd.randint(2, 3)):
                pts = [(x2 + i * 9, y + 12 * math.cos(i * 1.1 + k)) for i in range(rnd.randint(3, 4))]
                d.line(pts, fill=red, width=15, joint='curve'); x2 += pts[-1][0] - pts[0][0] + 20
        if r < mark_rows: d.ellipse((500 - 15, y - 15, 500 + 15, y + 15), fill=red)
    if ill:   # one bold red note (our own brush glyph)
        d.ellipse((735, 250, 805, 320), outline=red, width=22)                                   # abstract brush sign, not a letter
        d.line([(770, 330), (740, 420), (790, 470), (860, 430)], fill=red, width=26, joint='curve')
        d.line([(700, 520), (900, 505)], fill=red, width=24); d.ellipse((850, 300, 885, 335), fill=red)
    im.save(p); return p

def ostracon(name, loc, rot, s=1.0, art=None):
    """Big limestone flake with ink (cartoon-sized ~0.55 m), lying flat; art drawn on its top face."""
    root = empty(name, loc, rot); st = random.Random(4)
    o = ball(name + '_stone', 0.3 * s, (0, 0, 0), LIME, root, scale=(1.0, 0.82, 0.13), seg=40)
    bm_ = o.data
    for v in bm_.vertices:      # irregular flake outline
        a = math.atan2(v.co.y, v.co.x); k = 1.0 + 0.07 * math.sin(a * 3 + 1) + 0.05 * math.sin(a * 7)
        v.co.x *= k; v.co.y *= k
    hybrid.hull(o, 0.008)
    dm = ink_decal_mat(name + '_ink', art or ostracon_art(14, False))
    root['decal'] = decal(name + '_decal', 0.5 * s, 0.41 * s, (0, 0, 0.3 * s * 0.13 + 0.002), (0, 0, 0), dm, root).name
    return root

def set_ostracon_art(root, path):
    m = bpy.data.objects[root['decal']].active_material
    m.node_tree.nodes['IMG'].image = bpy.data.images.load(path, check_existing=True)

def jar(name, loc, s=1.0, mat=None, parent=None):
    j = lathe(name, [(0.0, 0.0), (0.08 * s, 0.01), (0.15 * s, 0.12 * s), (0.16 * s, 0.26 * s), (0.1 * s, 0.4 * s), (0.055 * s, 0.46 * s),
                     (0.07 * s, 0.5 * s), (0.05 * s, 0.51 * s), (0.0, 0.47 * s)], mat or CLAY, parent, loc=loc, n=32)
    hybrid.hull(j, 0.01); return j

def basket(name, loc, s=1.0, parent=None, rot=(0, 0, 0)):
    b = lathe(name, [(0.0, 0.0), (0.16 * s, 0.0), (0.22 * s, 0.16 * s), (0.2 * s, 0.17 * s), (0.0, 0.03 * s)], REED, parent, loc=loc, n=32)
    b.rotation_euler = rot; hybrid.hull(b, 0.01)
    f = ball(name + '_fill', 0.19 * s, (0, 0, 0.14 * s), ROCK[2], b, scale=(1, 1, 0.35)); hybrid.hull(f, 0.008); return b

def palm(name, loc, h=5.0, lean=(0.15, 0.05), seed=1):
    root = empty(name, loc); rnd = random.Random(seed); n = 8; top = Vector((0, 0, 0))
    for i in range(n):
        a = top.copy(); u = (i + 1) / n
        top = Vector((lean[0] * h * u * u, lean[1] * h * u * u, h * u))
        c = tube(f'{name}_tr{i}', a, top, 0.16 - 0.05 * i / n, 0.15 - 0.05 * u, WOOD, root, n=12); hybrid.hull(c, 0.012)
    for k in range(9):
        a = k * math.tau / 9 + rnd.uniform(-0.2, 0.2); droop = rnd.uniform(0.35, 0.7)
        f = ball(f'{name}_fr{k}', 1.0, top + Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, -0.15)), LEAF, root, scale=(1.05, 0.22, 0.05))
        f.rotation_euler = (0, droop, a); hybrid.hull(f, 0.015)
    for k in range(4):
        d = ball(f'{name}_date{k}', 0.07, top + Vector((math.cos(k * 1.6) * 0.18, math.sin(k * 1.6) * 0.18, -0.25)), CLAY, root); hybrid.hull(d, 0.008)
    return root

def rock(name, loc, r, seed, flat=0.6, mat=None):
    rnd = random.Random(seed)
    o = ball(name, r, loc, mat or ROCK[seed % 3], None, scale=(rnd.uniform(0.9, 1.4), rnd.uniform(0.8, 1.2), flat), seg=20)
    o.rotation_euler = (0, 0, rnd.uniform(0, 3)); hybrid.hull(o, 0.012 + 0.004 * r); return o

def hills(y0=30.0, seed=5):
    """Theban hills: a ring of ochre cliffs + the pyramid-shaped peak behind."""
    rnd = random.Random(seed)
    for i in range(16):
        x = -60 + i * 8 + rnd.uniform(-2, 2); y = y0 + rnd.uniform(0, 12); r = rnd.uniform(6, 11)
        o = ball(f'hill{i}', r, (x, y, -r * 0.25), ROCK[i % 3], None, scale=(1.4, 1.0, 0.75), seg=24); hybrid.hull(o, 0.06)
    pk = cyl('peak', 14.0, 22.0, (6.0, y0 + 26.0, 9.0), ROCK[0], n=5, r2=0.6, bev=0.3); pk.rotation_euler = (0, 0, 0.4); hybrid.hull(pk, 0.06)

def scorpion(name):
    root = empty(name, (0, 0, -50)); m = hybrid.cel('scorpion', '#5a3518', shade=0.7)
    for i in range(4):
        b = ball(f'{name}_b{i}', 0.045 - 0.004 * i, (0, 0.05 * i, 0.04), m, root, scale=(1.0, 0.9, 0.6)); hybrid.hull(b, 0.006)
    pts = [Vector((0, 0.16 + 0.12 * math.cos(math.radians(th)), 0.16 + 0.12 * math.sin(math.radians(th)))) for th in range(-90, 171, 26)]
    for i in range(len(pts) - 1):      # segmented tail curling up and over the back
        b = tube(f'{name}_t{i}', pts[i], pts[i + 1], 0.026 - 0.0015 * i, 0.024 - 0.0015 * i, m, root, n=10); hybrid.hull(b, 0.005)
    d_ = (pts[-1] - pts[-2]).normalized()
    sting = tube(f'{name}_sting', pts[-1], pts[-1] + d_ * 0.05 + Vector((0, 0, -0.02)), 0.016, 0.003, m, root, n=8); hybrid.hull(sting, 0.004)
    for sx in (1, -1):
        a = tube(f'{name}_arm{sx}', (sx * 0.03, -0.02, 0.04), (sx * 0.09, -0.1, 0.05), 0.012, 0.012, m, root, n=8); hybrid.hull(a, 0.004)
        c = ball(f'{name}_claw{sx}', 0.03, (sx * 0.1, -0.13, 0.05), m, root, scale=(0.8, 1.3, 0.7)); hybrid.hull(c, 0.005)
        for k in range(4):
            l = tube(f'{name}_leg{sx}{k}', (sx * 0.03, 0.02 + 0.035 * k, 0.04), (sx * 0.1, 0.0 + 0.045 * k, 0.0), 0.007, 0.006, m, root, n=6)
    eyes = hybrid.cel('scorp_eye', '#ffffff', shade=0.9)
    for sx in (1, -1): e = ball(f'{name}_eye{sx}', 0.012, (sx * 0.018, -0.03, 0.065), eyes, root); hybrid.hull(e, 0.004)
    return root

def dust(name, n=8):
    m = hybrid.cel('dust', '#f1dcb4', shade=0.82, k=0.25); P = []
    for i in range(n):
        p = ball(f'{name}{i}', 0.08, (0, 0, -50), m, None, seg=16); hybrid.hull(p, 0.01); P.append(p)
    return P

def puff_at(P, base, t, t0, rate=0.05, life=0.7, spread=0.35):
    for i, p in enumerate(P):
        born = t0 + i * rate; u = (t - born) / life
        if u < 0 or u > 1: p.location = (0, 0, -50); continue
        a = i * 2.39996; r = spread * ease(u)
        p.location = (base[0] + math.cos(a) * r, base[1] + math.sin(a) * r * 0.5 - 0.05, base[2] + 0.25 * u)
        s = (0.5 + 1.2 * ease(u)) * (1 - max(0, u - 0.6) / 0.4); p.scale = (max(s, 0.01),) * 3

# ===================================================================== SETS
def build_village():
    W = {}
    box('ground', (300, 300, 0.1), (0, 0, -0.05), SAND, bev=0)
    rnd = random.Random(3)
    # street of mud-brick houses behind the scribe (doors, little windows, parapets, a roof stair)
    for i, (x, w, h, y) in enumerate(((-6.2, 3.0, 2.9, 4.2), (-3.0, 3.2, 3.3, 4.6), (0.3, 3.0, 2.7, 4.3), (3.5, 3.2, 3.1, 4.7), (6.8, 3.0, 2.8, 4.4))):
        m = MUD[i % 3]; hs = box(f'house{i}', (w, 2.6, h), (x, y + 1.3, h / 2), m, bev=0.06); hybrid.hull(hs, 0.02)
        for k in range(int(w / 0.5)):   # parapet bumps
            if k % 2 == 0: p = box(f'par{i}_{k}', (0.3, 0.25, 0.22), (x - w / 2 + 0.25 + k * 0.5, y + 0.15, h + 0.1), m, bev=0.03); hybrid.hull(p, 0.01)
        dx = rnd.uniform(-0.6, 0.6)
        dr = box(f'door{i}', (0.8, 0.1, 1.7), (x + dx, y - 0.02, 0.85), DARK, bev=0.02)
        lt = box(f'lintel{i}', (1.1, 0.18, 0.18), (x + dx, y - 0.05, 1.78), WOOD, bev=0.02); hybrid.hull(lt, 0.01)
        wn = box(f'win{i}', (0.4, 0.1, 0.25), (x + dx + (1.0 if dx < 0 else -1.0), y - 0.02, 2.2), DARK, bev=0.01)
        st = box(f'step{i}', (1.0, 0.4, 0.18), (x + dx, y - 0.25, 0.09), ROCK[2], bev=0.02); hybrid.hull(st, 0.01)
    # second row higher up the slope + the cliffs and the peak far behind
    for i in range(7):
        x = -9 + i * 3.1; h = rnd.uniform(2.4, 3.2)
        hs = box(f'house_b{i}', (2.9, 2.5, h), (x, 10.5, h / 2 + 0.4), MUD[(i + 1) % 3], bev=0.06); hybrid.hull(hs, 0.02)
        box(f'door_b{i}', (0.7, 0.1, 1.4), (x + rnd.uniform(-0.6, 0.6), 9.22, 1.1), DARK, bev=0.02)
    hills(26.0)
    palm('palm0', (-4.6, 2.2, 0), h=5.2, lean=(0.12, 0.05), seed=1); palm('palm1', (5.4, 2.6, 0), h=4.4, lean=(-0.15, 0.02), seed=2)
    palm('palm2', (9.5, 8.0, 0), h=5.5, lean=(-0.05, 0.0), seed=3)
    # props near the action: the scribe's stone table, jars, baskets, a reed mat; foreground rocks for depth
    tb = box('table', (0.95, 0.6, 0.56), (0.5, -0.1, 0.28), ROCK[1], bev=0.05); hybrid.hull(tb, 0.014)
    W['stone'] = ostracon('ostracon', (0.42, -0.2, 0.76), (math.radians(58), 0, math.radians(-6)), s=0.92)
    prop = box('stone_prop', (0.4, 0.12, 0.22), (0.42, -0.02, 0.67), ROCK[0], bev=0.03); hybrid.hull(prop, 0.008)
    for k in range(5):     # a stack of finished ostraca on the table
        o = ball(f'stack{k}', 0.12, (0.85, 0.07, 0.59 + 0.025 * k), LIME, None, scale=(1.0, 0.8, 0.13), seg=20)
        o.rotation_euler = (0, 0, k * 0.7); hybrid.hull(o, 0.005)
    ink = cyl('inkpot', 0.05, 0.07, (0.1, 0.05, 0.6), CLAY, n=16); hybrid.hull(ink, 0.005)
    jar('jar0', (-1.6, 1.2, 0), 1.3); jar('jar1', (-1.25, 1.45, 0), 1.0); jar('jar2', (2.2, 1.6, 0), 1.2)
    basket('basket0', (1.8, 1.1, 0), 1.2)
    mat = box('mat', (1.4, 0.9, 0.02), (-2.2, 0.6, 0.01), REED, bev=0.005)
    for i, (x, y, r) in enumerate(((-2.8, -2.6, 0.35), (2.9, -2.2, 0.3), (-3.6, 0.0, 0.5), (3.8, 0.4, 0.4), (-1.0, 2.4, 0.25), (1.2, 2.9, 0.3))):
        rock(f'rk{i}', (x, y, 0.0), r, i)
    W['beer'] = jar('beerjar', (-0.95, -0.35, 0), 0.75)
    W['beer'].hide_render = True
    W['scorp'] = scorpion('scorpion') if SHOT == '05' else None
    W['dust'] = dust('dust') if SHOT == '05' else None
    return W

def build_valley():
    W = {}
    box('ground', (300, 300, 0.1), (0, 0, -0.05), SAND, bev=0)
    rnd = random.Random(8)
    # the cliff face with the tomb doorway (centre back), side cliffs closing the valley
    face = box('cliff_face', (12.0, 5.0, 7.5), (0.0, 8.5, 3.6), ROCK[2], bev=0.4); hybrid.hull(face, 0.03)
    for i in range(9):
        o = ball(f'cliff_top{i}', rnd.uniform(1.8, 2.8), (-6 + i * 1.5, 8.6 + rnd.uniform(-0.5, 0.8), 7.2 + rnd.uniform(-0.3, 0.4)),
                 ROCK[i % 3], None, scale=(1.3, 1.0, 0.6), seg=20); hybrid.hull(o, 0.03)
    for sx in (-1, 1):
        for i in range(6):
            o = ball(f'side{sx}_{i}', rnd.uniform(2.8, 4.0), (sx * rnd.uniform(7.5, 9.5), -3 + i * 2.6, rnd.uniform(1.0, 2.2)),
                     ROCK[(i + (sx > 0)) % 3], None, scale=(1.0, 1.2, 1.1), seg=22); hybrid.hull(o, 0.04)
    # doorway cut into the rock: dark opening, a rough frame, a ramp of rubble out of it
    dr = box('tomb_door', (1.7, 0.6, 2.4), (0.0, 6.05, 1.2), DARK, bev=0.03)
    for sx in (-1, 1):
        j = box(f'jamb{sx}', (0.35, 0.7, 2.6), (sx * 1.02, 5.95, 1.3), ROCK[1], bev=0.05); hybrid.hull(j, 0.014)
    li = box('tomb_lintel', (2.5, 0.75, 0.45), (0.0, 5.92, 2.65), ROCK[1], bev=0.05); hybrid.hull(li, 0.014)
    for i in range(22):
        rock(f'rub{i}', (rnd.uniform(-3.5, 3.5), rnd.uniform(2.5, 5.8), 0), rnd.uniform(0.08, 0.28), i + 3)
    hills(34.0, seed=9)
    basket('vb0', (1.7, 4.4, 0), 1.1); basket('vb1', (-2.3, 3.2, 0), 1.0); jar('vjar', (2.6, 3.6, 0), 1.1)
    for i, (x, y) in enumerate(((-1.0, 1.6), (1.25, 1.35))):     # rocks the resting workers sit on (shot 07)
        o = ball(f'seat{i}', 0.42, (x, y, 0.0), ROCK[i], None, scale=(1.2, 1.0, 0.7), seg=20); hybrid.hull(o, 0.012); W[f'seat{i}'] = o
    # shade: a simple reed awning over the resting spot
    for x in (-1.85, -0.78):
        p = cyl(f'pole{x}', 0.05, 2.2, (x, 2.3, 1.1), WOOD, n=10); hybrid.hull(p, 0.008)
    for i, z in enumerate((2.2, 4.4, 6.1)):   # rock strata on the cliff face
        l = box(f'ledge{i}', (12.4, 0.3, 0.18), (0.0, 5.95, z + (0.5 if abs(z - 2.2) < 0.1 else 0)), ROCK[(i + 1) % 3], bev=0.06); hybrid.hull(l, 0.012)
    aw = box('awning', (1.5, 1.4, 0.05), (-1.32, 1.8, 2.2), REED, rot=(math.radians(-8), 0, 0), bev=0.01); hybrid.hull(aw, 0.01)
    W['dust'] = dust('vdust')
    if SHOT == '02':
        for k in ('seat0', 'seat1'): W[k].hide_render = True
    return W

# ===================================================================== CAST + POSES
P_IDLE = {'shoulder.L': (-6, 0, 12), 'shoulder.R': (-6, 0, -12), 'elbow.L': (-20, 0, 0), 'elbow.R': (-20, 0, 0)}
P_BELLY = {'spine': (-12, 0, 0), 'neck': (-8, 0, 0), 'shoulder.L': (-35, 0, -22), 'elbow.L': (-95, 0, 0), 'shoulder.R': (-35, 0, 22), 'elbow.R': (-95, 0, 0)}
P_HEAD = {'spine': (-6, 0, 0), 'neck': (-10, 0, 0), 'shoulder.L': (-128, 0, 4), 'elbow.L': (-60, 0, 0), 'shoulder.R': (-128, 0, -4), 'elbow.R': (-60, 0, 0)}
P_EYE = dict(P_IDLE, **{'shoulder.R': (-112, 0, -2), 'elbow.R': (-60, 0, 0), 'neck': (-6, 0, 0)})
P_WRITE = {'spine': (-18, 0, 0), 'neck': (-10, 0, 0), 'shoulder.L': (-55, 0, -12), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-78, 0, 14), 'elbow.R': (-12, 0, 0)}
P_HIPS = {'shoulder.L': (12, 0, 40), 'elbow.L': (-95, 0, 0), 'shoulder.R': (12, 0, -40), 'elbow.R': (-95, 0, 0), 'spine': (3, 0, 0)}
P_SHRUG = {'shoulder.L': (-30, 0, 42), 'elbow.L': (-80, 0, 0), 'shoulder.R': (-30, 0, -42), 'elbow.R': (-80, 0, 0), 'neck': (0, 0, 8)}
P_POINT = dict(P_IDLE, **{'shoulder.L': (-80, 0, 10), 'elbow.L': (-10, 0, 0)})
P_JUMP = {'spine': (6, 0, 0), 'shoulder.L': (-140, 0, 50), 'elbow.L': (-20, 0, 0), 'shoulder.R': (-140, 0, -50), 'elbow.R': (-20, 0, 0),
          'hip.L': (-70, 0, 6), 'knee.L': (95, 0, 0), 'hip.R': (-10, 0, -4)}
P_WAVE = dict(P_IDLE, **{'shoulder.R': (-160, 0, -22), 'elbow.R': (-25, 0, 0)})
P_CROSS = {'shoulder.L': (-50, 0, -30), 'elbow.L': (-110, 0, 0), 'shoulder.R': (-45, 0, 30), 'elbow.R': (-110, 0, 0), 'spine': (4, 0, 0)}
P_FIST_UP = dict(P_IDLE, **{'shoulder.R': (-165, 0, -15), 'elbow.R': (-20, 0, 0), 'spine': (5, 0, 0)})
P_SIT = {'spine': (-4, 0, 0), 'hip.L': (-84, 0, 8), 'knee.L': (84, 0, 0), 'hip.R': (-84, 0, -8), 'knee.R': (84, 0, 0),
         'shoulder.L': (-30, 0, 18), 'elbow.L': (-50, 0, 0), 'shoulder.R': (-30, 0, -18), 'elbow.R': (-50, 0, 0)}
P_CARRY = {'shoulder.L': (-170, 0, 22), 'elbow.L': (-35, 0, 0), 'shoulder.R': (-170, 0, -22), 'elbow.R': (-35, 0, 0)}
P_HAMMER_UP = {'spine': (-8, 0, 0), 'shoulder.L': (-80, 0, -10), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-165, 0, -10), 'elbow.R': (-30, 0, 0)}
P_HAMMER_DN = {'spine': (-14, 0, 0), 'shoulder.L': (-80, 0, -10), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-85, 0, -10), 'elbow.R': (-20, 0, 0)}

def put(R, P, hands=('fist', 'fist'), **face):
    hybrid.pose(R, P); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **face)

def talk(t, rate=9): return ('A', 'E', 'O', 'E')[int(t * rate) % 4]
def walk(R, t, speed=2.2, amp=26):
    s = math.sin(t * speed * math.pi); P = {'hip.L': (amp * s, 0, 4), 'hip.R': (-amp * s, 0, -4), 'knee.L': (max(0, -s) * 40, 0, 0),
                                           'knee.R': (max(0, s) * 40, 0, 0)}
    R['J']['hips'].location.z = 0.6 + 0.02 * abs(math.cos(t * speed * math.pi)); return P

def pen(R):   # reed pen in the right hand
    w = R['J']['wrist.R']; p = tube(R['root'].name + '_pen', (0, -0.04, -0.02), (0.0, 0.1, -0.2), 0.01, 0.007, REED, w, n=8); hybrid.hull(p, 0.004)
    return p

def tools(R):  # copper chisel (left hand) + wooden mallet (right hand)
    c = tube(R['root'].name + '_chisel', (0, -0.02, -0.03), (0, -0.25, -0.06), 0.014, 0.01, COPPER, R['J']['wrist.L'], n=8); hybrid.hull(c, 0.004)
    h = tube(R['root'].name + '_handle', (0, -0.01, -0.03), (0, -0.01, -0.22), 0.014, 0.014, WOOD, R['J']['wrist.R'], n=8); hybrid.hull(h, 0.004)
    m = lathe(R['root'].name + '_mallet', [(0.0, 0.0), (0.06, 0.0), (0.075, 0.14), (0.0, 0.15)], WOOD, R['J']['wrist.R'], loc=(0, -0.01, -0.33), n=16)
    hybrid.hull(m, 0.006)

def build_cast(W):
    C = {}
    if SET == 'village':
        C['scribe'] = hybrid.character('scribe', (0.6, 0.38, 0), math.radians(-12), 'eg_scribe'); C['pen'] = pen(C['scribe'])
        C['nakht'] = hybrid.character('nakht', (-0.6, -0.2, 0), math.radians(24), 'eg_worker')
        if SHOT == 'X2':
            C['bask'] = basket('empty_basket', (0, -0.08, -0.1), 0.9, C['nakht']['J']['wrist.L'])
            for o in C['bask'].children: o.hide_render = True        # empty: no grain
        if SHOT == '06': C['wife'] = hybrid.character('wife', (-2.6, 0.3, 0), math.radians(60), 'eg_wife')
    else:
        C['w1'] = hybrid.character('w1', (-0.42, 5.05, 0), math.radians(-72), 'eg_worker'); tools(C['w1'])
        if SHOT == '02':
            C['w2'] = hybrid.character('w2', (1.6, 4.0, 0), math.radians(-10), 'eg_worker')
            C['bask'] = basket('head_basket', (0, 0, 0.56), 1.0, C['w2']['J']['head'])
        elif SHOT in ('X1', 'X3', 'X5'):
            C['w2'] = hybrid.character('w2', (-1.0, 1.55, 0.0), math.radians(14), 'eg_worker')
            C['w3'] = hybrid.character('w3', (1.25, 1.3, 0.0), math.radians(-22), 'eg_worker')
            if SHOT == 'X3':
                W['drop0'] = tube('drop0', (0, 0, 0), (0.25, 0, 0), 0.014, 0.01, COPPER, None, n=8)
                W['drop1'] = tube('drop1', (0, 0, 0), (0, 0, 0.3), 0.03, 0.03, WOOD, None, n=8)
            if SHOT in ('X3', 'X5'):   # w1 out of the doorway, beside the others, facing camera
                C['w1']['root'].location = (0.15, 2.3, 0.0); C['w1']['root'].rotation_euler.z = 0.0
            if SHOT == 'X5':           # his tools lie on the ground
                for o in bpy.data.objects:
                    if o.name.startswith('w1_') and o.parent is not None and 'wrist' in o.parent.name: o.hide_render = True
                tube('dropped_chisel', (0.55, 1.9, 0.02), (0.8, 1.75, 0.02), 0.014, 0.01, COPPER, None, n=8)
                lathe('dropped_mallet', [(0.0, 0.0), (0.06, 0.0), (0.075, 0.14), (0.0, 0.15)], WOOD, None, loc=(-0.45, 1.85, 0.06), n=16).rotation_euler = (math.radians(90), 0, 0.5)
        else:
            C['w2'] = hybrid.character('w2', (-1.0, 1.55, 0.0), math.radians(14), 'eg_worker')
            C['w3'] = hybrid.character('w3', (1.25, 1.3, 0.0), math.radians(-22), 'eg_worker')
    return C

def scribe_write(C, t, k=1.0, P=None):
    s = C['scribe']; P = dict(P or P_WRITE)
    w = wobble(t, 13, 4) * k; P['shoulder.R'] = (P['shoulder.R'][0] + w, 0, P['shoulder.R'][2] + wobble(t, 9, 5) * k)
    return P

# ===================================================================== ACTING (t = seconds into the shot)
def act(C, W, t):
    if SET == 'village':
        n, s = C['nakht'], C['scribe']
    if SHOT == '01':   # Nakht groans with a sore head; the scribe looks up, then writes it down on the stone
        n['root'].rotation_euler.z = math.radians(24)
        put(n, hybrid.blend(P_IDLE, P_HEAD, seg(t, 0.1, 0.5)), ('open', 'open'), expr='confused', mouth='wavy' if t < 1.6 else 'O',
            gaze=(0.3, -0.2), blink=1.0 if 0.9 < t < 1.5 else 0.0)
        if t < 1.8: put(s, P_IDLE, ('fist', 'fist'), expr='neutral', gaze=(-0.6, 0.0), blink=1.0 if 1.0 < t < 1.08 else 0.0)
        else:       put(s, hybrid.blend(P_IDLE, scribe_write(C, t), seg(t, 1.8, 2.2)), ('open', 'fist'), expr='confident', gaze=(-0.2, -0.7))
        set_ostracon_art(W['stone'], ostracon_art(8 + min(4, int(max(0.0, t - 2.2) * 2)), False))
    elif SHOT == '03':   # the stone, full of names; the scribe taps down the list counting
        set_ostracon_art(W['stone'], ostracon_art(14, False, mark_rows=min(14, int(t * 4.5))))
        put(s, scribe_write(C, t, 0.6), ('open', 'fist'), expr='smiling', gaze=(-0.1, -0.8), mouth=talk(t, 6) if 1.0 < t < 2.4 else None)
        put(n, P_IDLE, ('fist', 'fist'), expr='neutral', gaze=(0.4, -0.3))
    elif SHOT == '04':   # Nakht, bent and holding his belly, says he's ill; the scribe writes one big red word: ILL
        ill = t > 3.0
        set_ostracon_art(W['stone'], ostracon_art(14, ill))
        Pn = hybrid.blend(P_IDLE, P_BELLY, seg(t, 0.2, 0.6)); Pn['spine'] = (-12 - 6 * abs(math.sin(t * 4)) * (t < 2.0), 0, 0)
        put(n, Pn, ('open', 'open'), expr='confused', mouth=talk(t, 7) if 0.6 < t < 2.0 else 'wavy', gaze=(0.5, 0.0), lid=0.45)
        if t < 2.2:   put(s, P_IDLE, ('fist', 'fist'), expr='neutral', gaze=(-0.7, 0.0), **({'brow': 0.12} if t > 1.2 else {}))
        elif t < 3.0: put(s, scribe_write(C, t, 1.4), ('open', 'fist'), expr='confident', gaze=(-0.2, -0.7))
        else:         put(s, hybrid.blend(scribe_write(C, t, 0.0), P_POINT, seg(t, 3.0, 3.3)), ('open', 'fist'), expr='happy', mouth='smirk', gaze=(-0.6, 0.0))
    elif SHOT == '05':   # eye trouble (hand over one eye), then a scorpion scuttles in: Nakht jumps with a yelp
        sp = W['scorp']; T = 1.55
        if t < T:
            put(n, hybrid.blend(P_IDLE, P_EYE, seg(t, 0.1, 0.4)), ('fist', 'open'), expr='confused', wink='R', mouth='frown', gaze=(0.2, 0.0))
            sp.location = (0, 0, -50)
        else:
            u = t - T; x = -0.15 - 0.4 * (1 - seg(u, 0.0, 0.6)); sp.location = (x - 0.1, -0.75, 0.0); sp.scale = (1.7,) * 3
            sp.rotation_euler = (0, 0, math.radians(-80 + 10 * math.sin(u * 30)))
            if u < 0.7:   put(n, P_IDLE, ('fist', 'fist'), expr='neutral', gaze=(0.0, -0.9))
            else:
                k = seg(u, 0.7, 0.85); put(n, hybrid.blend(P_IDLE, P_JUMP, k), ('open', 'open'), expr='surprised', mouth='shout', gaze=(0.0, -0.7))
                n['root'].location.z = 0.18 * math.sin(math.pi * min(1.0, (u - 0.7) / 0.55)) if u < 1.25 else 0.0
            puff_at(W['dust'], (sp.location.x + 0.1, -0.75, 0.0), t, T, rate=0.06, life=0.5, spread=0.2)
        put(s, P_IDLE, ('fist', 'fist'), expr='surprised' if t > T + 0.8 else 'neutral', gaze=(-0.7, -0.2), mouth='O' if t > T + 0.8 else None)
    elif SHOT == '06':   # hangover (head in hands, beer jar at his feet), then his wife storms in, hands on hips; Nakht shrugs
        W['beer'].hide_render = False; T = 1.55
        if t < T: put(n, P_HEAD, ('open', 'open'), expr='confused', lid=0.6, mouth='wavy', gaze=(0.0, -0.4))
        else:     put(n, hybrid.blend(P_HEAD, P_SHRUG, seg(t, T + 0.5, T + 0.8)), ('open', 'open'), expr='confused', mouth='grit', gaze=(-0.8, 0.0))
        wf = C['wife']; u = seg(t, T - 0.3, T + 0.45); wf['root'].location = (-2.6 + 1.25 * u, 0.15 - 0.3 * u, 0)
        Pw = walk(wf, t) if u < 1.0 else {}
        if u >= 1.0: wf['J']['hips'].location.z = 0.6
        Pw.update(P_HIPS if t > T + 0.3 else P_IDLE)
        put(wf, Pw, ('fist', 'fist'), expr='angry', mouth=talk(t, 8) if t > T + 0.5 else 'frown', gaze=(0.6, 0.0))
        put(s, P_IDLE, ('fist', 'fist'), expr='confident', gaze=(-0.8, 0.0), wink='L' if 2.6 < t < 3.0 else None)
    elif SHOT == 'X1':   # all three at work; they stop and turn to us
        w1, w2, w3 = C['w1'], C['w2'], C['w3']; ph = (t * 1.6) % 1.0
        if t < 1.6: put(w1, hybrid.blend(P_HAMMER_UP, P_HAMMER_DN, seg(ph, 0.35, 0.55)) if ph < 0.75 else hybrid.blend(P_HAMMER_DN, P_HAMMER_UP, seg(ph, 0.75, 1.0)),
                        ('fist', 'fist'), expr='confident', mouth='grit')
        else: put(w1, P_IDLE, ('fist', 'fist'), expr='neutral', gaze=(0.6, -0.2))
        for k, w in enumerate((w2, w3)):
            Pw = walk(w, t) if t < 1.4 else {}
            if t >= 1.4: w['J']['hips'].location.z = 0.6
            Pw.update(P_CARRY if t < 1.4 else P_IDLE)
            put(w, Pw, ('open', 'open') if t < 1.4 else ('fist', 'fist'), expr='smiling' if t < 2.0 else 'confident', gaze=(0.0, 0.0))
    elif SHOT == 'X2':   # Nakht turns the ration basket upside down: empty. The scribe counts the days on his fingers.
        k = seg(t, 0.3, 0.8)
        Pn = dict(P_IDLE, **{'shoulder.L': (-60 - 30 * k, 0, 10), 'elbow.L': (-40, 0, 0)})
        put(n, Pn, ('open', 'open'), expr='confused' if t < 2.2 else 'angry', mouth='frown' if t < 2.2 else talk(t, 7), gaze=(0.2, 0.5) if t < 2.2 else (0.6, 0.0))
        C['bask'].rotation_euler.x = math.pi * seg(t, 0.4, 0.9) + 0.3 * math.sin(t * 6) * (t > 1.0) * (t < 2.0)
        put(s, P_SHRUG if t > 2.4 else P_IDLE, ('open', 'open') if t > 2.4 else ('fist', 'fist'), expr='confused', gaze=(-0.7, 0.0), mouth='wavy' if t > 2.4 else None)
    elif SHOT == 'X3':   # tools thrown down, arms crossed: no food, no work
        w1, w2, w3 = C['w1'], C['w2'], C['w3']; T = 0.9
        held = [o for o in bpy.data.objects if o.name.startswith('w1_') and o.parent is not None and 'wrist' in o.parent.name]
        for o in held: o.hide_render = t > T + 0.25
        if t < T: put(w1, P_HAMMER_UP, ('fist', 'fist'), expr='angry', mouth='grit')
        elif t < T + 0.4: put(w1, hybrid.blend(P_HAMMER_UP, P_IDLE, seg(t, T, T + 0.25)), ('open', 'open'), expr='angry', mouth='shout')
        else: put(w1, hybrid.blend(P_IDLE, P_CROSS, seg(t, T + 0.4, T + 0.8)), ('fist', 'fist'), expr='angry', mouth='frown', gaze=(0.0, 0.0))
        for k, w in enumerate((w2, w3)):
            put(w, hybrid.blend(P_IDLE, P_CROSS, seg(t, 0.6 + 0.3 * k, 1.0 + 0.3 * k)), ('fist', 'fist'), expr='angry', mouth='frown' if t < 2.0 else talk(t, 6), gaze=(0.0, 0.0))
        for k in range(2):   # the dropped tools fall
            o = W[f'drop{k}']
            u = max(0.0, t - T - 0.25); z = max(0.03, 0.9 - 4.9 * u * u)
            o.location = (0.35 - 0.6 * k, 2.0, z if t > T + 0.25 else -9); o.rotation_euler = (0, math.radians(90) * min(1, u * 3) if k else 0, 0.3 * k)
    elif SHOT == 'X4':   # Nakht shouts it, fist up; the scribe writes it down
        put(n, hybrid.blend(P_IDLE, P_FIST_UP, seg(t, 0.2, 0.5)), ('fist', 'fist'), expr='angry', mouth='shout' if t < 1.8 else talk(t, 8), gaze=(0.5, 0.1))
        put(s, scribe_write(C, t), ('open', 'fist'), expr='confident', gaze=(-0.2, -0.7))
    elif SHOT == 'X5':   # all three sit on the ground, arms crossed, in front of the unfinished tomb
        for k, w in enumerate((C['w1'], C['w2'], C['w3'])):
            w['J']['hips'].location.z = 0.36
            P5 = dict(P_SIT, **{k_: v for k_, v in P_CROSS.items() if 'shoulder' in k_ or 'elbow' in k_})
            put(w, P5, ('fist', 'fist'), expr='confident' if k != 1 else 'angry', mouth='smirk' if k == 0 else 'frown', blink=1.0 if 1.6 + 0.3 * k < t < 1.67 + 0.3 * k else 0.0)
    elif SHOT == '08':   # end card: both wave
        put(n, hybrid.blend(P_IDLE, P_WAVE, seg(t, 0.1, 0.35)) | {'elbow.R': (-25 + 25 * math.sin(t * 9), 0, 0)}, ('fist', 'open'), expr='happy', gaze=(0.0, 0.0))
        put(s, hybrid.blend(P_IDLE, P_WAVE, seg(t, 0.3, 0.55)) | {'elbow.R': (-25 + 25 * math.sin(t * 9 + 1), 0, 0)}, ('fist', 'open'), expr='happy',
            gaze=(0.0, 0.0), wink='L' if 1.6 < t < 2.0 else None)
        set_ostracon_art(W['stone'], ostracon_art(14, True))
    elif SHOT == '02':   # the tomb being cut: one worker chisels at the doorway (dust), another carries a basket of rubble out
        w1, w2 = C['w1'], C['w2']; ph = (t * 1.6) % 1.0; hit = ph > 0.55
        put(w1, hybrid.blend(P_HAMMER_UP, P_HAMMER_DN, seg(ph, 0.35, 0.55)) if ph < 0.75 else hybrid.blend(P_HAMMER_DN, P_HAMMER_UP, seg(ph, 0.75, 1.0)),
            ('fist', 'fist'), expr='confident', mouth='grit' if hit else None)
        for k in range(6):
            if (t * 1.6 - 0.55) >= k and (t * 1.6 - 0.55) < k + 0.8: puff_at(W['dust'], (-0.85, 5.0, 1.15), t, (k + 0.55) / 1.6, rate=0.03, life=0.6, spread=0.3)
        u = t / DUR; w2['root'].location = (1.45 - 0.15 * u, 4.3 - 0.9 * u, 0); w2['root'].rotation_euler.z = math.radians(-10)
        Pw = walk(w2, t); Pw.update(P_CARRY); put(w2, Pw, ('open', 'open'), expr='smiling', gaze=(0.3, 0.0))
    elif SHOT == '07':   # the twist: one worker chisels alone, two sit in the shade; one yawns, one dozes
        w1, w2, w3 = C['w1'], C['w2'], C['w3']; ph = (t * 1.2) % 1.0
        put(w1, hybrid.blend(P_HAMMER_UP, P_HAMMER_DN, seg(ph, 0.35, 0.55)) if ph < 0.75 else hybrid.blend(P_HAMMER_DN, P_HAMMER_UP, seg(ph, 0.75, 1.0)),
            ('fist', 'fist'), expr='confused', mouth='grit', gaze=(-0.6, 0.0) if 2.0 < t < 3.2 else (0.0, -0.2))
        for k in range(6):
            if (t * 1.2 - 0.55) >= k and (t * 1.2 - 0.55) < k + 0.8: puff_at(W['dust'], (-0.85, 5.0, 1.15), t, (k + 0.55) / 1.2, rate=0.03, life=0.6, spread=0.3)
        for w in (w2, w3): w['J']['hips'].location.z = 0.36
        yawn = 0.6 < t < 1.9
        P2 = dict(P_SIT, **({'shoulder.L': (-170, 0, 30), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-170, 0, -30), 'elbow.R': (-30, 0, 0)} if yawn else {}))
        put(w2, P2, ('fist', 'fist'), expr='happy' if not yawn else 'neutral', mouth='O' if yawn else 'smile', blink=1.0 if yawn else 0.0)
        P3 = dict(P_SIT, neck=(-18 + 4 * math.sin(t * 2), 0, 12))
        put(w3, P3, ('fist', 'fist'), expr='neutral', blink=1.0, mouth='rest')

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
    if SHOT == '01':
        if t < 2.35: u = seg(t, 0, 2.35); put_cam(V((-0.55, -2.75, 1.38)).lerp(V((-0.6, -2.35, 1.4)), u), (-0.25, 0.2, 1.25), 32, 4.0, 2.5, ink=0.95)
        else:        u = seg(t, 2.35, DUR); put_cam(V((0.05, -1.45, 1.2)).lerp(V((0.12, -1.3, 1.18)), u), (0.5, 0.15, 0.95), 30, 4.0, 1.35, ink=0.8)
    elif SHOT == '03':
        u = seg(t, 0, DUR); put_cam(V((-0.15, -1.5, 1.25)).lerp(V((0.05, -1.4, 1.22)), u), (0.5, 0.2, 0.98), 30, 4.0, 1.45, ink=0.8)
    elif SHOT == '04':
        if t < 2.9: u = seg(t, 0, 2.9); put_cam(V((0.9, -3.3, 1.3)).lerp(V((0.7, -2.9, 1.32)), u), (-0.05, 0.2, 1.15), 32, 4.0, 3.0, ink=1.0)
        else:       u = seg(t, 2.9, DUR); put_cam(V((-0.1, -1.55, 1.25)).lerp(V((0.0, -1.42, 1.24)), u), (0.5, 0.2, 1.02), 30, 4.0, 1.5, ink=0.8)
    elif SHOT == '05':
        if t < 1.55: u = seg(t, 0, 1.55); put_cam(V((-0.1, -2.6, 1.42)).lerp(V((-0.2, -2.3, 1.42)), u), (-0.55, -0.1, 1.35), 34, 4.0, 2.3, ink=0.95)
        else:        u = seg(t, 1.55, DUR); put_cam(V((0.6, -2.9, 0.55)).lerp(V((0.5, -2.7, 0.6)), u), (-0.45, -0.3, 0.8), 28, 4.0, 2.4, ink=1.0)
    elif SHOT == '06':
        u = seg(t, 0, DUR); put_cam(V((-0.2, -2.9, 1.3)).lerp(V((-0.35, -2.6, 1.3)), u), (-1.05, 0.0, 1.05), 30, 4.0, 2.7, ink=1.0)
    elif SHOT == '08':
        u = seg(t, 0, DUR); put_cam(V((0.0, -3.4, 1.35)).lerp(V((0.0, -3.1, 1.38)), u), (0.0, 0.2, 1.25), 32, 4.0, 3.4, ink=1.0)
    elif SHOT == '02':
        u = seg(t, 0, DUR); put_cam(V((1.9, 0.9, 1.2)).lerp(V((1.7, 1.5, 1.25)), u), (-0.4, 5.0, 1.45), 26, ink=1.05)
    elif SHOT == 'X1':
        u = seg(t, 0, DUR); put_cam(V((0.3, -2.3, 1.3)).lerp(V((0.2, -1.9, 1.3)), u), (0.0, 3.0, 1.3), 22, 5.6, 4.0, ink=1.1)
    elif SHOT == 'X2':
        u = seg(t, 0, DUR); put_cam(V((-0.9, -2.6, 1.3)).lerp(V((-0.75, -2.3, 1.3)), u), (-0.3, 0.1, 1.15), 30, 4.0, 2.4, ink=0.95)
    elif SHOT == 'X3':
        u = seg(t, 0, DUR); put_cam(V((0.15, -1.6, 1.25)).lerp(V((0.15, -1.3, 1.25)), u), (0.1, 2.3, 1.1), 22, 5.6, 3.6, ink=1.05)
    elif SHOT == 'X4':
        u = seg(t, 0, DUR); put_cam(V((-0.4, -2.0, 1.3)).lerp(V((-0.45, -1.8, 1.32)), u), (-0.5, -0.1, 1.2), 32, 4.0, 1.8, ink=0.9)
    elif SHOT == 'X5':
        u = seg(t, 0, DUR); put_cam(V((0.15, -0.9, 0.95)).lerp(V((0.15, -2.4, 1.4)), u), (0.1, 2.5, 0.8), 22, 5.6, 3.4, ink=1.1)
    elif SHOT == '07':
        u = seg(t, 0, DUR); put_cam(V((0.15, -2.2, 1.25)).lerp(V((0.1, -1.8, 1.28)), u), (0.1, 3.0, 1.3), 22, 5.6, 4.0, ink=1.1)

# ===================================================================== BUILD + RENDER
W = build_village() if SET == 'village' else build_valley()
C = build_cast(W); hybrid.set_emit(1.0)
if MODE == 'still':
    T = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; frames = [round(T * FPS)]
    FR = os.environ.get('OUTDIR', out_dir(FILM, 'stills'))
else:
    f0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; f1 = int(sys.argv[4]) if len(sys.argv) > 4 else NF
    frames = range(f0, min(f1, NF)); FR = os.environ.get('OUTDIR', out_dir(FILM, 'frames', SHOT))
import time
DEADLINE = float(os.environ.get('DEADLINE', 0))      # epoch s: stop cleanly before a frame that would overrun it
last_dt = 0.0
for f in frames:
    p = os.path.join(FR, f'{SHOT}_{f:04d}.png' if MODE == 'still' else f'{f:04d}.png')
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
