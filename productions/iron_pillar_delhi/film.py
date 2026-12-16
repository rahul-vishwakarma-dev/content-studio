# Big Head Tales: "The 1,600-Year-Old Iron Pillar That Barely Rusts" (~33 s toon3d Short). One file: sets, cast, acting, cameras.
#   python productions/iron_pillar_delhi/film.py still <shot> [t]     one frame (fast check: SPP=8 PCT=25)
#   python productions/iron_pillar_delhi/film.py shot <shot> [f0 f1]  render a shot -> out/toon3d/iron_pillar_delhi/frames/<shot>/
#   python productions/iron_pillar_delhi/film.py list                 edit list
# Sets: forge (Gupta-era open-air smithy, c. 400 AD: furnace, anvil, the pillar on log rests / standing) and qutb (the courtyard in
# Delhi today: stone colonnade, arched screen, a tall fluted tower far behind, neem trees). Cast: two generic smiths, a present-day
# visitor, a scientist (preset 'asha', labcoat). No real people; the band on the pillar is our own decoration, not the inscription.
# Shot lengths = voice cut points (voice at 1.08x) + 0.3 s handle; assemble.py trims to the word timings.
import os, sys, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FILM = 'iron_pillar_delhi'

EDL = [('01', 'qutb', 5.0, 'This iron pillar is sixteen hundred years old... and it has barely rusted.'),
       ('02', 'forge', 6.9, 'Around 400 AD, in the age of the Gupta king Chandragupta the Second, Indian smiths made it.'),
       ('03', 'forge', 4.3, 'Over twenty-three feet tall. More than six tonnes of iron.'),
       ('04', 'qutb', 3.2, 'Later it was moved to Delhi, where it still stands.'),
       ('05', 'qutb', 5.4, 'Once, a cannonball hit it at close range. A dent... but the pillar held.'),
       ('06', 'qutb', 3.4, 'So why no rust? Phosphorus in the iron.'),
       ('07', 'qutb', 4.3, 'It helps a thin protective film form, shielding the metal underneath.'),
       ('08', 'qutb', 3.2, 'Follow for more stories like this.')]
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
sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=36, sun_azim=-40, strength=5.2, exposure=0.45)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = FPS
sc.cycles.transparent_max_bounces = 16
if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.45
hybrid.set_sun(sun)

# ===================================================================== MATERIALS (our own palette)
IRON = hybrid.cel('iron', '#5b4a42', shade=0.66, k=0.25)
IRON_HI = hybrid.cel('iron_worn', '#6e5d52', shade=0.66, k=0.25)
DARK = hybrid.cel('dark', '#221814', shade=0.9, k=0.1)
SANDST = [hybrid.cel(f'sandstone{i}', c, shade=0.74) for i, c in enumerate(('#c98e63', '#b8774f', '#d8a57a'))]
REDST = hybrid.cel('redstone', '#b0583a', shade=0.72)
CREAM = hybrid.cel('creamstone', '#e4cfa6', shade=0.78)
PAVE = toon.toon('pave', '#d2b48a', k=0.3)
EARTH = toon.toon('earth', '#c79a64', k=0.3)
GRASS = hybrid.cel('grass', '#79a84a', shade=0.72)
LEAF = hybrid.cel('leaf', '#4f8a3a', shade=0.7)
LEAF2 = hybrid.cel('leaf2', '#669d44', shade=0.7)
WOOD = hybrid.cel('wood', '#8a6440', shade=0.72)
THATCH = hybrid.cel('thatch', '#d2ab62', shade=0.75)
CLAY = hybrid.cel('clay', '#b8643a', shade=0.74)
COAL = hybrid.cel('charcoal', '#2b2522', shade=0.85)
STONE = hybrid.cel('greystone', '#9b938a', shade=0.74)
GLOW = emissive('glow', '#ff8a2a', 6)
HOT = emissive('hotiron', '#ff6a1c', 4)
SPARK = emissive('spark', '#ffd35a', 8)
SMOKE = hybrid.cel('smoke', '#e9e4dc', shade=0.84, k=0.25)
CANNON = hybrid.cel('cannon', '#3a3633', shade=0.7)
BRASS = hybrid.cel('brass', '#d8a640', shade=0.75)
WATER = hybrid.cel('water', '#9fd6f2', shade=0.85)

def film_mat():
    """The protective film (shot 07): see-through cyan glow; strength/alpha animated through node 'MIX'."""
    m = bpy.data.materials.new('film'); m.use_nodes = True; nt = m.node_tree; L = nt.links
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.35, 0.95, 1.0, 1); em.inputs['Strength'].default_value = 2.2
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.name = 'MIX'
    mx.inputs['Fac'].default_value = 0.0
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    return m

# ===================================================================== PROPS
PIL_R0, PIL_R1, PIL_H = 0.21, 0.155, 6.1      # shaft radius bottom / top, shaft height (+ capital ~1.1 m => ~7.2 m)

def pillar(name, loc=(0, 0, 0), rot=(0, 0, 0), hot=False):
    """The iron pillar (cartoon proportions after the real one: tapering shaft, bell capital, square top block)."""
    root = empty(name, loc, rot)
    m = HOT if hot else IRON
    sh = lathe(name + '_shaft', [(0.0, -0.2), (PIL_R0, -0.2), (PIL_R0, 0.0), (PIL_R0 * 0.985, 1.0), (PIL_R1 + 0.01, 4.0), (PIL_R1, PIL_H),
                                  (0.0, PIL_H)], m, root, n=40)
    hybrid.hull(sh, 0.014)
    z = PIL_H
    cap = lathe(name + '_bell', [(0.0, z), (0.17, z), (0.26, z + 0.14), (0.25, z + 0.42), (0.2, z + 0.5), (0.0, z + 0.5)], m, root, n=32)
    hybrid.hull(cap, 0.012)
    for k in range(16):   # bell ribs (lotus petals)
        a = k * math.tau / 16; r = ball(f'{name}_rib{k}', 0.04, (math.cos(a) * 0.235, math.sin(a) * 0.235, z + 0.28), m, root, scale=(0.6, 0.6, 3.2))
    for i, (r, h) in enumerate(((0.2, 0.08), (0.16, 0.12), (0.22, 0.12))):
        z += 0.5 if i == 0 else h
        d = cyl(f'{name}_disc{i}', r, h, (0, 0, z + h / 2), m, root, n=32); hybrid.hull(d, 0.01)
    z += 0.12
    top = box(name + '_top', (0.36, 0.36, 0.28), (0, 0, z + 0.14 + 0.12), m, root, bev=0.02); hybrid.hull(top, 0.01)
    if not hot:   # worn band at hand height (polished by visitors) + our own decorative band higher up
        b = lathe(name + '_band', [(PIL_R0 * 0.99 + 0.004, 0.9), (PIL_R0 + 0.006, 0.92), (PIL_R0 + 0.004, 1.45), (PIL_R0 * 0.99 + 0.003, 1.47)], IRON_HI, root, n=40)
        for k in range(3):
            r_ = PIL_R0 * 0.975 + 0.007
            g = lathe(f'{name}_deco{k}', [(r_ - 0.004, 1.9 + k * 0.08), (r_, 1.905 + k * 0.08), (r_, 1.935 + k * 0.08), (r_ - 0.004, 1.94 + k * 0.08)],
                      IRON_HI, root, n=40)
    return root

def neem(name, loc, h=4.5, seed=1, r=1.6):
    root = empty(name, loc); rnd = random.Random(seed)
    tr = tube(name + '_tr', (0, 0, 0), (0.15, 0.1, h * 0.6), 0.22, 0.14, WOOD, root, n=12); hybrid.hull(tr, 0.014)
    for k in range(6):
        a = k * math.tau / 6 + rnd.uniform(-0.3, 0.3); d = r * rnd.uniform(0.4, 0.75)
        c = ball(f'{name}_c{k}', r * rnd.uniform(0.55, 0.8), (math.cos(a) * d, math.sin(a) * d, h * 0.62 + rnd.uniform(0.2, 0.9)),
                 LEAF if k % 2 else LEAF2, root, scale=(1, 1, 0.75), seg=20); hybrid.hull(c, 0.03)
    c = ball(name + '_top', r * 0.8, (0, 0, h * 0.62 + 1.2), LEAF2, root, scale=(1, 1, 0.8), seg=20); hybrid.hull(c, 0.03)
    return root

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
    return root

def rock(name, loc, r, seed, flat=0.6, mat=None):
    rnd = random.Random(seed)
    o = ball(name, r, loc, mat or SANDST[seed % 3], None, scale=(rnd.uniform(0.9, 1.4), rnd.uniform(0.8, 1.2), flat), seg=20)
    o.rotation_euler = (0, 0, rnd.uniform(0, 3)); hybrid.hull(o, 0.012 + 0.004 * r); return o

def puffs(name, n=10, mat=None, r=0.08):
    P = []
    for i in range(n):
        p = ball(f'{name}{i}', r, (0, 0, -50), mat or SMOKE, None, seg=16); hybrid.hull(p, 0.01); P.append(p)
    return P

def puff_at(P, base, t, t0, rate=0.04, life=0.8, spread=0.4, rise=0.3, dirv=(0, 0, 0)):
    for i, p in enumerate(P):
        born = t0 + i * rate; u = (t - born) / life
        if u < 0 or u > 1: p.location = (0, 0, -50); continue
        a = i * 2.39996; r = spread * ease(u)
        p.location = (base[0] + math.cos(a) * r + dirv[0] * ease(u), base[1] + math.sin(a) * r * 0.5 + dirv[1] * ease(u),
                      base[2] + rise * u + dirv[2] * ease(u))
        s = (0.5 + 1.3 * ease(u)) * (1 - max(0, u - 0.6) / 0.4); p.scale = (max(s, 0.01),) * 3

def sparks_at(S, base, t, t0, life=0.45, seed=0):
    rnd = random.Random(seed)
    for i, p in enumerate(S):
        a = rnd.uniform(0, math.tau); v = rnd.uniform(1.2, 2.6); vz = rnd.uniform(1.0, 2.4); u = t - t0
        if u < 0 or u > life: p.location = (0, 0, -50); continue
        p.location = (base[0] + math.cos(a) * v * u, base[1] + math.sin(a) * v * u * 0.6, base[2] + vz * u - 4.9 * u * u)
        p.scale = (max(0.01, 1 - u / life),) * 3

# ===================================================================== SETS
def build_forge():
    """Open-air smithy, c. 400 AD (our own design): thatched shelter, clay furnace with glow, stone anvil, charcoal, iron blooms."""
    W = {}
    box('ground', (300, 300, 0.1), (0, 0, -0.05), EARTH, bev=0)
    rnd = random.Random(5)
    # shelter: four posts + a thatched roof behind the anvil
    for x, y in ((-2.6, 0.9), (0.4, 0.9), (-2.6, 3.4), (0.4, 3.4)):
        p = cyl(f'post{x}{y}', 0.08, 2.7, (x, y, 1.35), WOOD, n=10); hybrid.hull(p, 0.01)
    rf = box('roof', (3.6, 3.2, 0.22), (-1.1, 2.15, 2.8), THATCH, rot=(math.radians(-9), 0, 0), bev=0.08); hybrid.hull(rf, 0.02)
    # furnace: clay dome, glowing mouth, chimney puff, bellows bags
    fu = ball('furnace', 0.75, (-1.9, 2.3, 0.2), CLAY, None, scale=(1, 1, 1.2), seg=28); hybrid.hull(fu, 0.016)
    mo = ball('furnace_mouth', 0.25, (-1.75, 1.62, 0.42), GLOW, None, scale=(1.0, 0.4, 0.8), seg=20)
    ch = cyl('chimney', 0.17, 0.6, (-1.9, 2.35, 1.2), CLAY, n=16); hybrid.hull(ch, 0.01)
    for k, x in enumerate((-2.75, -2.45)):
        bg = ball(f'bellows{k}', 0.22, (x, 1.75, 0.2), hybrid.cel(f'leather{k}', '#8a5a36', shade=0.72), None, scale=(1, 1.3, 0.6)); hybrid.hull(bg, 0.01)
    # anvil stone + a glowing bar on it
    an = box('anvil', (0.6, 0.45, 0.5), (0.35, 0.2, 0.25), STONE, bev=0.05); hybrid.hull(an, 0.012)
    W['bar'] = box('hotbar', (0.5, 0.09, 0.07), (0.33, 0.18, 0.54), HOT, bev=0.02)
    # charcoal heap, iron blooms (lumps), baskets
    for k in range(14):
        c = ball(f'coal{k}', rnd.uniform(0.08, 0.14), (-2.9 + rnd.uniform(-0.4, 0.4), 0.4 + rnd.uniform(-0.3, 0.3), 0.05 + rnd.uniform(0, 0.12)), COAL, None)
    for k in range(6):
        b = ball(f'bloom{k}', rnd.uniform(0.11, 0.16), (1.4 + rnd.uniform(-0.3, 0.3), 1.3 + rnd.uniform(-0.25, 0.25), 0.1), IRON, None, scale=(1, 1, 0.7))
        hybrid.hull(b, 0.008)
    # the pillar: lying on log rests (shot 02) or standing on a stone base (shot 03)
    if SHOT == '03':
        W['pillar'] = pillar('pillar', (1.3, 1.6, 0.0))
        bs = cyl('pbase', 0.55, 0.25, (1.3, 1.6, 0.0), STONE, n=24); hybrid.hull(bs, 0.012)
    else:
        W['pillar'] = pillar('pillar', (2.6, -0.1, 0.42), (0, math.radians(90), math.radians(-8)))
        for k, x in enumerate((2.4, 4.6, 6.8)):
            lg = tube(f'log{k}', (x, -0.65, 0.18), (x - 0.06, 0.45, 0.18), 0.17, 0.17, WOOD, None, n=12); hybrid.hull(lg, 0.012)
    # background: green hills with a rocky ridge (Udayagiri-like), palms, a few huts
    for i in range(14):
        x = -40 + i * 6.5 + rnd.uniform(-1.5, 1.5); y = 26 + rnd.uniform(0, 8); r = rnd.uniform(5, 9)
        o = ball(f'hill{i}', r, (x, y, -r * 0.3), GRASS if i % 3 else SANDST[i % 3], None, scale=(1.5, 1.0, 0.7), seg=24); hybrid.hull(o, 0.05)
    for i in range(7):
        o = ball(f'ridge{i}', rnd.uniform(1.6, 2.6), (-6 + i * 2.2, 16 + rnd.uniform(-1, 1), 0.6), SANDST[i % 3], None, scale=(1.3, 1.0, 0.9), seg=20)
        hybrid.hull(o, 0.03)
    for i, (x, y) in enumerate(((-6.0, 8.5), (5.5, 9.5), (-9.5, 12.0))):
        hb = box(f'hut{i}', (2.4, 2.0, 1.8), (x, y, 0.9), CLAY if i % 2 else SANDST[0], bev=0.06); hybrid.hull(hb, 0.02)
        rr = ball(f'hutroof{i}', 1.6, (x, y, 1.8), THATCH, None, scale=(1.0, 0.9, 0.45), seg=20); hybrid.hull(rr, 0.02)
    palm('palm0', (-4.8, 3.5, 0), 5.0, (0.12, 0.05), 1); palm('palm1', (4.6, 4.8, 0), 4.6, (-0.12, 0.03), 2); palm('palm2', (8.5, 10.0, 0), 5.4, (0, 0.05), 3)
    for i, (x, y, r) in enumerate(((-3.6, -2.2, 0.35), (3.6, -2.6, 0.3), (-4.2, 0.6, 0.45), (5.0, 1.6, 0.4))):
        rock(f'rk{i}', (x, y, 0.0), r, i)
    W['smoke'] = puffs('chsmoke', 8); W['sparks'] = puffs('spark', 12, SPARK, 0.022)
    return W

def build_qutb():
    """The courtyard in Delhi today (our own simplified design): stone floor, colonnade, arched screen, tall fluted tower behind."""
    W = {}
    box('ground', (300, 300, 0.1), (0, 0, -0.05), PAVE, bev=0)
    rnd = random.Random(7)
    W['pillar'] = pillar('pillar', (0, 0, 0))
    pl = cyl('plinth', 0.62, 0.12, (0, 0, 0.0), CREAM, n=32); hybrid.hull(pl, 0.01)
    # floor slabs (seams) around the pillar
    for i in range(-6, 7):
        box(f'seamx{i}', (14, 0.03, 0.012), (0, i * 1.2, 0.006), SANDST[1], bev=0)
    # colonnade behind (y = 6): columns + lintel + roof slab
    for i in range(13):
        x = -9 + i * 1.5
        c = cyl(f'col{i}', 0.17, 3.0, (x, 6.2, 1.5), SANDST[i % 3], n=8, bev=0.02); hybrid.hull(c, 0.012)
        for z in (0.2, 2.85):
            k = box(f'colcap{i}_{z}', (0.46, 0.46, 0.22), (x, 6.2, z), SANDST[(i + 1) % 3], bev=0.03); hybrid.hull(k, 0.01)
    li = box('lintel', (20, 0.6, 0.35), (0, 6.2, 3.15), SANDST[2], bev=0.04); hybrid.hull(li, 0.015)
    rs = box('roofslab', (20, 2.2, 0.25), (0, 7.1, 3.4), SANDST[0], bev=0.04); hybrid.hull(rs, 0.015)
    box('colback', (20, 0.2, 3.3), (0, 8.1, 1.65), SANDST[1], bev=0.02)
    # arched screen (left-back): tall wall with a pointed arch opening, smaller arches beside
    def arch_wall(name, x, y, w, h, aw, ah, mat):
        wall = box(name, (w, 0.9, h), (x, y, h / 2), mat, bev=0.06); hybrid.hull(wall, 0.02)
        prof = [(-aw / 2, 0)] + [(-aw / 2 * math.cos(a), ah * 0.62 + ah * 0.38 * math.sin(a)) for a in [i * math.pi / 2 / 8 for i in range(9)]]
        prof += [(-p[0], p[1]) for p in reversed(prof[:-1])]
        op = prism(name + '_open', [(px, pz) for px, pz in prof], 0.95, (x, y - 0.05, 0.0), DARK, bev=0.0)
        fr = prism(name + '_frame', [(px * 1.15, pz * 1.06) for px, pz in prof], 0.2, (x, y - 0.42, 0.0), REDST, bev=0.01)
        hybrid.hull(fr, 0.01)
    arch_wall('screen', -6.5, 11.0, 6.0, 7.5, 2.6, 5.8, SANDST[0])
    arch_wall('screen_l', -11.5, 11.4, 4.0, 5.0, 1.6, 3.8, SANDST[2])
    arch_wall('screen_r', 3.5, 13.0, 4.5, 6.0, 1.9, 4.5, SANDST[1])
    # the tower far behind (tall, fluted, banded balconies), our simplified shape
    tx, ty = 7.5, 30.0; z = 0.0; r = 3.2
    for tier, (hgt, col) in enumerate(((9.0, REDST), (6.5, REDST), (5.0, REDST), (3.6, CREAM), (2.8, CREAM))):
        r2 = r * 0.8
        tw = cyl(f'tower{tier}', r, hgt, (tx, ty, z + hgt / 2), col, n=20, r2=r2, bev=0.05); hybrid.hull(tw, 0.04)
        z += hgt
        bal = cyl(f'balc{tier}', r2 + 0.55, 0.35, (tx, ty, z), SANDST[2], n=24, bev=0.04); hybrid.hull(bal, 0.03)
        r = r2
    dm = ball('tower_dome', r * 0.9, (tx, ty, z + 0.2), CREAM, None, scale=(1, 1, 0.8), seg=24); hybrid.hull(dm, 0.03)
    # trees + far ring of trees/buildings so no empty horizon
    neem('neem0', (-3.8, 3.4, 0), 4.6, 1, 1.7); neem('neem1', (4.4, 4.2, 0), 4.2, 2, 1.5); neem('neem2', (10.5, 9.0, 0), 5.2, 3, 2.0)
    for i in range(12):
        neem(f'far{i}', (-30 + i * 5.5 + rnd.uniform(-1, 1), 22 + rnd.uniform(0, 6), 0), rnd.uniform(4.5, 6.5), 10 + i, rnd.uniform(1.8, 2.6))
    for i, (x, y, r_) in enumerate(((-2.4, -1.8, 0.28), (2.6, -2.0, 0.25), (-3.2, 1.0, 0.35))):
        rock(f'ruin{i}', (x, y, 0.0), r_, i + 4, flat=0.8, mat=SANDST[i % 3])
    # dent at ~4 m on the camera-facing side (hidden until the cannonball hits)
    W['dent'] = ball('dent', 0.05, (0, -(PIL_R1 + 0.017 + (PIL_R0 - PIL_R1) * (1 - 4.0 / PIL_H) * 0.5) + 0.01, 4.0), hybrid.cel('dentiron', '#2e2420', shade=0.8), W['pillar'], scale=(1.1, 0.35, 0.9))
    W['dent'].hide_render = SHOT in ('01', '04') or SHOT == '05'
    if SHOT == '05':
        ca = empty('cannon', (-3.6, -2.4, 0), (0, 0, math.radians(124)))
        br = tube('barrel', (0, 0.05, 0.62), (0, -1.25, 0.95), 0.15, 0.1, CANNON, ca, n=20); hybrid.hull(br, 0.012)
        mz = lathe('muzzle', [(0.0, 0.0), (0.13, 0.0), (0.13, 0.08), (0.0, 0.08)], CANNON, ca, loc=(0, 0, 0), n=20)
        mz.location = (0, -1.26, 0.955); mz.rotation_euler = (math.radians(75), 0, 0); hybrid.hull(mz, 0.008)
        cb = box('carriage', (0.4, 1.0, 0.3), (0, -0.2, 0.42), WOOD, bev=0.03, parent=ca); hybrid.hull(cb, 0.01)
        for sx in (1, -1):
            wh = cyl(f'wheel{sx}', 0.38, 0.08, (sx * 0.28, -0.1, 0.38), WOOD, ca, rot=(0, math.radians(90), 0), n=24); hybrid.hull(wh, 0.01)
            hb = cyl(f'hub{sx}', 0.08, 0.12, (sx * 0.3, -0.1, 0.38), BRASS, ca, rot=(0, math.radians(90), 0), n=12)
        W['cannon'] = ca
        W['ball'] = ball('cball', 0.09, (0, 0, -50), CANNON, None, seg=20); hybrid.hull(W['ball'], 0.008)
        W['smoke'] = puffs('csmoke', 14, r=0.3); W['chips'] = puffs('chip', 10, SANDST[2], 0.03)
    if SHOT == '07':
        fm = film_mat(); W['film_mat'] = fm
        r_ = PIL_R0 * 0.985 + 0.02
        W['film'] = lathe('filmshell', [(r_, 1.6), (r_ + 0.004, 1.62), (r_ - 0.01, 3.4), (r_ - 0.014, 3.42)], fm, W['pillar'], n=48, close=False)
        W['drops'] = puffs('drop', 26, WATER, 0.016)
    return W

# ===================================================================== CAST + POSES
P_IDLE = {'shoulder.L': (-6, 0, 12), 'shoulder.R': (-6, 0, -12), 'elbow.L': (-20, 0, 0), 'elbow.R': (-20, 0, 0)}
P_REACH = dict(P_IDLE, **{'shoulder.R': (-78, 0, 4), 'elbow.R': (-25, 0, 0)})
P_TAP = dict(P_IDLE, **{'shoulder.R': (-84, 0, 4), 'elbow.R': (-45, 0, 0)})
P_LOOKUP = {'spine': (6, 0, 0), 'neck': (22, 0, 0), 'shoulder.L': (-6, 0, 12), 'shoulder.R': (-6, 0, -12), 'elbow.L': (-20, 0, 0), 'elbow.R': (-20, 0, 0)}
P_WIDE = {'shoulder.L': (-20, 0, 80), 'elbow.L': (-10, 0, 0), 'shoulder.R': (-20, 0, -80), 'elbow.R': (-10, 0, 0), 'neck': (10, 0, 0)}
P_SHRUG = {'shoulder.L': (-30, 0, 42), 'elbow.L': (-80, 0, 0), 'shoulder.R': (-30, 0, -42), 'elbow.R': (-80, 0, 0), 'neck': (0, 0, 8)}
P_POINT = dict(P_IDLE, **{'shoulder.L': (-80, 0, 10), 'elbow.L': (-10, 0, 0)})
P_POINT_UP = dict(P_IDLE, **{'shoulder.L': (-150, 0, 10), 'elbow.L': (-10, 0, 0), 'neck': (14, 0, 0)})
P_WAVE = dict(P_IDLE, **{'shoulder.R': (-160, 0, -22), 'elbow.R': (-25, 0, 0)})
P_COVER = {'shoulder.L': (-120, 0, 30), 'elbow.L': (-70, 0, 0), 'shoulder.R': (-120, 0, -30), 'elbow.R': (-70, 0, 0), 'spine': (-6, 0, 0)}
P_LENS = {'spine': (-10, 0, 0), 'neck': (-4, 0, 0), 'shoulder.R': (-92, 0, 6), 'elbow.R': (-40, 0, 0), 'shoulder.L': (-30, 0, 20), 'elbow.L': (-60, 0, 0)}
P_HAMMER_UP = {'spine': (-8, 0, 0), 'shoulder.L': (-70, 0, -10), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-165, 0, -10), 'elbow.R': (-30, 0, 0)}
P_HAMMER_DN = {'spine': (-16, 0, 0), 'shoulder.L': (-70, 0, -10), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-80, 0, -10), 'elbow.R': (-20, 0, 0)}
P_PUSH = {'spine': (-14, 0, 0), 'shoulder.L': (-95, 0, 8), 'elbow.L': (-30, 0, 0), 'shoulder.R': (-95, 0, -8), 'elbow.R': (-30, 0, 0)}

def put(R, P, hands=('fist', 'fist'), **face):
    hybrid.pose(R, P); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **face)

def talk(t, rate=9): return ('A', 'E', 'O', 'E')[int(t * rate) % 4]
def hammer_cycle(t, rate):
    ph = (t * rate) % 1.0
    P = hybrid.blend(P_HAMMER_UP, P_HAMMER_DN, seg(ph, 0.35, 0.55)) if ph < 0.75 else hybrid.blend(P_HAMMER_DN, P_HAMMER_UP, seg(ph, 0.75, 1.0))
    return P, ph

def hammer(R):   # wooden handle + iron head in the right hand; tongs in the left
    h = tube(R['root'].name + '_hh', (0, -0.01, -0.03), (0, -0.01, -0.3), 0.015, 0.015, WOOD, R['J']['wrist.R'], n=8); hybrid.hull(h, 0.004)
    b = box(R['root'].name + '_hhead', (0.16, 0.07, 0.07), (0, -0.01, -0.33), IRON, R['J']['wrist.R'], bev=0.012); hybrid.hull(b, 0.006)
    tg = tube(R['root'].name + '_tong', (0, -0.02, -0.03), (0, -0.3, -0.08), 0.01, 0.008, IRON, R['J']['wrist.L'], n=8); hybrid.hull(tg, 0.004)

def lens(R):     # magnifying glass in the right hand
    w = R['J']['wrist.R']
    h = tube(R['root'].name + '_lh', (0, -0.01, -0.03), (0, -0.01, -0.16), 0.014, 0.014, hybrid.cel('lenshandle', '#2f4f7a', shade=0.72), w, n=8)
    hybrid.hull(h, 0.004)
    rim = lathe(R['root'].name + '_rim', [(0.07, -0.01), (0.085, -0.01), (0.085, 0.01), (0.07, 0.01)], BRASS, w, n=32)
    rim.location = (0, -0.01, -0.25); rim.rotation_euler = (math.radians(90), 0, 0); hybrid.hull(rim, 0.004)
    g = cyl(R['root'].name + '_glass', 0.072, 0.006, (0, -0.01, -0.25), hybrid.cel('lensglass', '#cfeaf5', shade=0.9), w, rot=(math.radians(90), 0, 0), n=32)

def build_cast(W):
    C = {}
    if SET == 'forge':
        if SHOT == '02':
            C['s1'] = hybrid.character('s1', (0.35, -0.42, 0), math.radians(20), 'in_smith'); hammer(C['s1'])
            C['s2'] = hybrid.character('s2', (2.9, -0.85, 0), math.radians(-30), 'in_smith2'); hammer(C['s2'])
        else:
            C['s1'] = hybrid.character('s1', (0.55, 1.05, 0), math.radians(-35), 'in_smith')
            C['s2'] = hybrid.character('s2', (2.15, 1.15, 0), math.radians(30), 'in_smith2')
    else:
        if SHOT in ('01', '04', '08'):
            C['v'] = hybrid.character('visitor', (0.8, -0.52, 0), math.radians(-58), 'visitor')
        if SHOT in ('06', '08'):
            C['sci'] = hybrid.character('sci', (-0.55, -0.4, 0), math.radians(55), 'asha')
            if SHOT == '06': lens(C['sci'])
    return C

# ===================================================================== ACTING (t = seconds into the shot)
def act(C, W, t):
    if SHOT == '01':   # hook: the visitor knocks on the pillar, looks at the knuckle (no rust), looks up, amazed
        v = C['v']
        if t < 1.0:   put(v, hybrid.blend(P_IDLE, P_REACH, seg(t, 0.2, 0.7)), ('fist', 'fist'), expr='neutral', gaze=(-0.7, 0.2))
        elif t < 2.0:
            k = abs(math.sin((t - 1.0) * math.pi * 3)); put(v, hybrid.blend(P_REACH, P_TAP, k), ('fist', 'fist'), expr='confident', gaze=(-0.7, 0.1))
        elif t < 3.0: put(v, hybrid.blend(P_TAP, dict(P_IDLE, **{'shoulder.R': (-70, 0, -30), 'elbow.R': (-100, 0, 0)}), seg(t, 2.0, 2.3)),
                          ('fist', 'open'), expr='confused', gaze=(-0.2, -0.5), mouth='O' if t > 2.4 else None)
        else:         put(v, hybrid.blend(P_IDLE, P_LOOKUP, seg(t, 3.0, 3.4)), ('open', 'open'), expr='surprised', mouth='O', gaze=(-0.3, 0.8))
    elif SHOT == '02':   # c. 400 AD: two smiths hammer (glowing bar on the anvil; the long pillar on its log rests)
        s1, s2 = C['s1'], C['s2']
        P, ph = hammer_cycle(t, 1.7); put(s1, P, ('fist', 'fist'), expr='confident', mouth='grit' if ph > 0.5 else None, gaze=(-0.1, -0.6))
        P2, ph2 = hammer_cycle(t + 0.3, 1.4); put(s2, P2, ('fist', 'fist'), expr='happy' if t > 4.6 else 'confident', mouth='grit' if ph2 > 0.5 else 'smile',
                                                    gaze=(0.2, -0.5), wink='L' if 5.4 < t < 5.8 else None)
        k = int(t * 1.7 - 0.55); t0 = (k + 0.55) / 1.7
        sparks_at(W['sparks'], (0.33, 0.18, 0.62), t, t0, seed=k)
        puff_at(W['smoke'], (-1.9, 2.35, 1.6), t % 2.0, 0.0, rate=0.22, life=1.6, spread=0.3, rise=1.4)
        W['bar'].active_material = HOT
    elif SHOT == '03':   # the pillar stands: s1 looks up and up, s2 spreads his arms ("this big"), then pats it
        s1, s2 = C['s1'], C['s2']
        put(s1, hybrid.blend(P_IDLE, P_POINT_UP, seg(t, 0.3, 0.8)), ('open', 'fist'), expr='surprised', mouth='O' if t < 2.0 else 'smile', gaze=(0.0, 0.9))
        if t < 2.2: put(s2, hybrid.blend(P_IDLE, P_WIDE, seg(t, 0.4, 0.9)), ('open', 'open'), expr='happy', mouth=talk(t, 7) if t > 0.9 else 'smile', gaze=(-0.4, 0.0))
        else:       put(s2, hybrid.blend(P_WIDE, P_PUSH, seg(t, 2.2, 2.7)), ('open', 'open'), expr='confident', mouth='smirk', gaze=(-0.5, 0.0),
                        wink='R' if 3.2 < t < 3.6 else None)
        puff_at(W['smoke'], (-1.9, 2.35, 1.6), t % 2.0, 0.0, rate=0.22, life=1.6, spread=0.3, rise=1.4)
    elif SHOT == '04':   # Delhi today: the visitor walks around it, points up at it, happy
        v = C['v']; u = seg(t, 0.0, 1.6); v['root'].location = (1.6 - 0.95 * u, -1.2 + 0.8 * u, 0)
        Pw = {}
        if u < 1.0:
            s = math.sin(t * 2.2 * math.pi); Pw = {'hip.L': (24 * s, 0, 4), 'hip.R': (-24 * s, 0, -4), 'knee.L': (max(0, -s) * 40, 0, 0), 'knee.R': (max(0, s) * 40, 0, 0)}
        Pw.update(hybrid.blend(P_IDLE, P_POINT_UP, seg(t, 1.6, 2.0)))
        put(v, Pw, ('open', 'fist'), expr='happy', gaze=(-0.2, 0.6) if t > 1.6 else (-0.5, 0.0), mouth='smile')
    elif SHOT == '05':   # long ago: a cannon fires at close range; the ball hits about 4 m up, a dent... the pillar stands
        ca = W['cannon']; T = 0.5; Th = 1.05
        mpos = Vector((-3.6, -2.4, 0)) + Vector((1.078, 0.727, 0.96))      # muzzle in world space (cannon turned 124 deg)
        dent = Vector((0, -0.2, 4.0)); b = W['ball']
        if T <= t < Th:
            u = (t - T) / (Th - T); b.location = mpos.lerp(dent, u)
        elif t >= Th and t < Th + 0.6:
            u = (t - Th) / 0.6; b.location = dent + Vector((-0.5 * u, -0.8 * u, -4.0 * u * u))
        else: b.location = (0, 0, -50) if t < T else Vector((-0.5, -0.8, 0.09)) + Vector((-0.6 * seg(t, Th + 0.6, Th + 1.4), -0.3 * seg(t, Th + 0.6, Th + 1.4), 0))
        recoil = 0.25 * math.sin(math.pi * min(1.0, max(0.0, (t - T) / 0.35))) if t > T else 0.0
        ca.location = (-3.6 - recoil * 0.83, -2.4 - recoil * 0.55, 0)
        puff_at(W['smoke'], tuple(mpos), t, T, rate=0.02, life=1.3, spread=0.9, rise=0.5, dirv=(0.9, 0.6, 0.3))
        puff_at(W['chips'], (dent.x, dent.y, dent.z), t, Th, rate=0.01, life=0.5, spread=0.35, rise=-0.6)
        W['dent'].hide_render = t < Th
        W['pillar'].rotation_euler = (math.radians(0.6 * math.sin((t - Th) * 40) * math.exp(-(t - Th) * 6)) if t > Th else 0.0, 0, 0)
    elif SHOT == '06':   # the scientist inspects with her magnifier, then turns to camera ("phosphorus!")
        s = C['sci']
        if t < 1.7: put(s, P_LENS, ('fist', 'fist'), expr='neutral', gaze=(-0.6, 0.3), brow=0.12 if t > 0.8 else 0.0)
        else:       put(s, hybrid.blend(P_LENS, dict(P_IDLE, **{'shoulder.L': (-80, 0, 10), 'elbow.L': (-60, 0, 0)}), seg(t, 1.7, 2.0)),
                        ('open', 'fist'), expr='happy', mouth=talk(t, 8) if t < 2.9 else 'smile', gaze=(0.0, 0.0))
        s['root'].rotation_euler.z = math.radians(55 - 30 * seg(t, 1.6, 2.1))
    elif SHOT == '07':   # rain bounces off the pillar; a thin cyan film glows over the iron
        k = seg(t, 0.4, 1.4); W['film_mat'].node_tree.nodes['MIX'].inputs['Fac'].default_value = 0.22 * k * (0.85 + 0.15 * math.sin(t * 6))
        rnd = random.Random(3)
        for i, d in enumerate(W['drops']):
            a = rnd.uniform(-1.4, 1.4); ph = rnd.uniform(0, 1); per = 0.55
            u = ((t / per) + ph) % 1.0; z0 = 3.6; zc = 1.7 + rnd.uniform(0, 1.6)
            x = math.sin(a) * (PIL_R0 + 0.03); y = -math.cos(a) * (PIL_R0 + 0.03)
            if u < 0.7:
                uu = u / 0.7; d.location = (x * (1.6 - 0.6 * uu), y * (1.6 - 0.6 * uu), z0 + 0.8 - (z0 + 0.8 - zc) * uu); d.scale = (0.8, 0.8, 1.6)
            else:
                uu = (u - 0.7) / 0.3; d.location = (x * (1 + 1.2 * uu), y * (1 + 1.2 * uu), zc + 0.25 * math.sin(math.pi * uu)); d.scale = (0.7 * (1 - uu) + 0.05,) * 3
    elif SHOT == '08':   # end card: visitor and scientist wave
        v, s = C['v'], C['sci']
        put(v, hybrid.blend(P_IDLE, P_WAVE, seg(t, 0.1, 0.35)) | {'elbow.R': (-25 + 25 * math.sin(t * 9), 0, 0)}, ('fist', 'open'), expr='happy', gaze=(0.0, 0.0))
        put(s, hybrid.blend(P_IDLE, P_WAVE, seg(t, 0.3, 0.55)) | {'elbow.R': (-25 + 25 * math.sin(t * 9 + 1), 0, 0)}, ('fist', 'open'), expr='happy',
            gaze=(0.0, 0.0), wink='L' if 1.6 < t < 2.0 else None)

# ===================================================================== CAMERAS (eye-level / low 3/4, always moving)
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
        if t < 2.9: u = seg(t, 0, 2.9); put_cam(V((1.3, -2.6, 1.3)).lerp(V((1.15, -2.3, 1.25)), u), (0.25, 0.0, 1.35), 30, 4.0, 2.6, ink=0.95)
        else:       u = seg(t, 2.9, DUR); put_cam(V((1.6, -3.4, 0.7)).lerp(V((1.9, -4.2, 0.6)), u), (0.1, 0.0, 2.6 + 0.6 * u), 24, ink=1.0)
    elif SHOT == '02':
        if t < 3.4: u = seg(t, 0, 3.4); put_cam(V((-0.9, -3.0, 1.35)).lerp(V((-0.6, -2.7, 1.35)), u), (0.4, 0.4, 0.95), 30, 4.0, 3.2, ink=1.0)
        else:       u = seg(t, 3.4, DUR); put_cam(V((5.5, -3.2, 1.2)).lerp(V((5.0, -3.0, 1.25)), u), (2.4, 0.0, 0.7), 28, 4.0, 4.0, ink=1.05)
    elif SHOT == '03':
        u = seg(t, 0, DUR); put_cam(V((1.6, -4.6, 0.6)).lerp(V((1.55, -5.4, 0.55)), u), (1.3, 1.6, 3.4), 22, ink=1.15)
    elif SHOT == '04':
        u = seg(t, 0, DUR); put_cam(V((2.8, -6.8, 1.5)).lerp(V((2.2, -7.4, 1.7)), u), (0.6, 4.0, 3.4), 20, ink=1.3)
    elif SHOT == '05':
        if t < 1.0: u = seg(t, 0, 1.0); put_cam(V((-5.6, -5.2, 1.3)).lerp(V((-5.4, -5.0, 1.35)), u), (-0.8, 0.2, 2.3), 24, ink=1.2)
        elif t < 3.0: u = seg(t, 1.0, 3.0); put_cam(V((0.9, -2.0, 3.6)).lerp(V((0.8, -1.8, 3.7)), u), (0.0, 0.0, 3.95), 34, 4.0, 2.0, ink=0.85)
        else:       u = seg(t, 3.0, DUR); put_cam(V((1.4, -5.2, 0.8)).lerp(V((1.6, -5.8, 0.7)), u), (0.0, 0.0, 3.0), 22, ink=1.2)
    elif SHOT == '06':
        u = seg(t, 0, DUR); put_cam(V((0.6, -2.5, 1.35)).lerp(V((0.5, -2.2, 1.35)), u), (-0.3, -0.1, 1.3), 32, 4.0, 2.4, ink=0.95)
    elif SHOT == '07':
        u = seg(t, 0, DUR); put_cam(V((0.7, -2.5, 2.3)).lerp(V((0.55, -2.2, 2.4)), u), (0.0, 0.0, 2.5), 32, 4.0, 2.4, ink=0.85)
    elif SHOT == '08':
        u = seg(t, 0, DUR); put_cam(V((0.1, -3.4, 1.35)).lerp(V((0.1, -3.1, 1.38)), u), (0.12, 0.0, 1.25), 27, 4.0, 3.3, ink=1.0)

# ===================================================================== BUILD + RENDER
W = build_forge() if SET == 'forge' else build_qutb()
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
