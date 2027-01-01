# Big Head Tales: data-driven film runner. A film is just episode.json: each beat is
#   ["01", "<set>", "<script line>", {shot spec}]
# and productions/<film>/film.py is a 3-line stub calling storyboard.main(HERE). See docs/toon3d/07-daily-big-head-tales.md.
#
# Sets: egypt_village, meso_city, meso_stall, rome_street, rome_fullery, rome_palace, museum, lab, dig, courtyard,
#       greek_street (rome_street with white walls), egypt_night, meso_tablet (scribe desk in the city),
#       from sets/places.py: road, paris, parlor, ship (Chinese junk), ship_med (ancient Mediterranean ship), hall_cn, arena (flooded), arena_dry, college, lake_city, indus.
# Shot spec keys (all optional):
#   cast:  [{id, who, at:[x,y], rz, pose, hands:[L,R], expr, mouth, gaze:[x,y], walk:[x,y], scale, hold, spec:{...},
#            robe:"#hex", tunic:"#hex", toga, emperor, skin:"#hex", hair:"#hex", lines:[t0,t1]}]
#          expr: neutral happy angry confident surprised confused (sad -> confused)
#          who = a hybrid preset (eg_worker, eg_scribe, eg_wife, scientist, scientist2, visitor, eu_man, ...) or "roman".
#          pose = IDLE SHOCK CHEEKS POINT WAVE SHRUG THINK PROUD CHEER HOLD FACEPALM SLUMP ARMS_OUT, or walk, work, write,
#                 drink, sit, run, carry (a sack on the shoulder), faint (leaning back). helm: true = Roman soldier's helmet, qing: true = Chinese official's hat. mouth "talk" lip-flaps. hold = cup, bread, coin, scroll, tablet, jar, flask, stylus, bowl.
#   props: [{kind, at:[x,y,z], s, rz, color}]  kinds: jar amphora basket grain_bag scroll tablet ingot column palm rock
#          flask tray table tub coin bread cup cat stele crown gear_box sign
#          car curtain sack boat galley tower money coins (a heap of gold); any prop may have move:[x,y,z] (where it ends up at the end of the shot)
#   exhibit: {kind, s, color}   (museum: an object on the case)
#   cam:   {from:[..], to:[..], end:[..] (dolly end), lens, fstop, ink}  or  {on:"<cast id>|all", shot:wide|medium|close,
#          side:deg, push:bool, lens}; follow:true keeps the camera beside a walking/running character
#   light: {elev, azim, strength, world:[r,g,b]}
import os, sys, math, random, json
TOON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOON)
import bht
from bht import ease, seg, back, talk, blink, lerp3

POSES = {k[2:]: getattr(bht, k) for k in dir(bht) if k.startswith('P_')}
EXPR_ALIAS = {'sad': 'confused', 'worried': 'confused', 'shocked': 'surprised', 'smug': 'confident'}   # faceart has no 'sad'


def main(here):
    S, MODE, SHOT = bht.story_from_argv(here)
    SET = S.sets[SHOT]; DUR = S.dur(SHOT)
    beat = next(b for b in S.ep['beats'] if b[0] == SHOT)
    spec = beat[3] if len(beat) > 3 else {}
    import bpy
    from mathutils import Vector
    import hybrid
    from core import box, cyl, empty
    from toon import lathe, ball, tube
    from sets import egypt, mesopotamia as meso, museum, rome, lab, places
    L = dict(elev=40, azim=-35, strength=5.0, world=None)
    if SET in ('museum', 'lab'): L.update(azim=-70, strength=3.5)
    if SET == 'egypt_night': L.update(elev=20, strength=1.6, world=(0.06, 0.08, 0.2))
    L.update(spec.get('light', {}))
    sc, sun = bht.scene(sun_elev=L['elev'], sun_azim=L['azim'], strength=L['strength'], world=L['world'])
    cel, hull = hybrid.cel, hybrid.hull
    C_ = hybrid.CHARACTERS

    def hexm(name, col, shade=0.78): return cel(name, col, shade=shade)

    # ------------------------------------------------------------------ props
    def prop(kind, loc, s=1.0, rz=0.0, color=None, parent=None, name=None):
        name = name or f'{kind}_{len(bpy.data.objects)}'
        r = math.radians(rz)
        if kind == 'jar': return egypt.jar(name, loc, s, parent=parent)
        if kind == 'amphora': return rome.amphora(name, loc, s, parent=parent)
        if kind == 'basket': return egypt.basket(name, loc, s, parent=parent)
        if kind == 'grain_bag': return egypt.grain_bag(name, loc, s, rot_z=r, parent=parent)
        if kind == 'scroll': return egypt.scroll(name, loc, 0.5 * s, 0.32 * s, parent=parent, rot=(0, 0, r))
        if kind == 'tablet':
            t, marks = meso.tablet(name, loc, rot=(math.radians(-70), 0, r), parent=parent, s=s); return t
        if kind == 'ingot': return meso.ingot(name, loc, rot_z=r, parent=parent)
        if kind == 'column': return rome.column(name, loc, 3.0 * s, 0.22 * s)
        if kind == 'palm': return egypt.palm(name, loc, 5.0 * s, seed=int(abs(loc[0] * 7)) + 1)
        if kind == 'rock': return egypt.rock(name, loc, 0.4 * s, int(abs(loc[0] * 5)) + 1)
        if kind == 'flask': return lab.flask(name, loc, s)
        if kind == 'tray': return lab.tray(name, loc, s=s)
        if kind == 'table':
            o = box(name, (1.2 * s, 0.7 * s, 0.75), (loc[0], loc[1], 0.375), hexm('table_' + name, color or '#8a5a3a'), parent, bev=0.04); hull(o, 0.012); return o
        if kind == 'tub':
            o = lathe(name, [(0.0, 0.0), (0.55 * s, 0.0), (0.62 * s, 0.5 * s), (0.66 * s, 0.55 * s), (0.58 * s, 0.55 * s), (0.5 * s, 0.08 * s), (0.0, 0.08 * s)],
                      hexm('tub_' + name, color or '#c9b38a'), parent, loc=loc, n=40); hull(o, 0.014)
            w = cyl(name + '_water', 0.52 * s, 0.02, (loc[0], loc[1], loc[2] + 0.42 * s), hexm('water', '#6fb6d8', 0.85), parent, n=40); return o
        if kind == 'coin':
            o = cyl(name, 0.05 * s, 0.012 * s, loc, hexm('gold', color or '#e8b84a', 0.85), parent, n=24); hull(o, 0.003); return o
        if kind == 'bread':
            o = ball(name, 0.09 * s, loc, hexm('bread', color or '#c8843a'), parent, scale=(1, 1, 0.55)); hull(o, 0.006); return o
        if kind == 'cup':
            o = lathe(name, [(0.0, 0.0), (0.05 * s, 0.0), (0.07 * s, 0.11 * s), (0.065 * s, 0.115 * s), (0.0, 0.02 * s)], hexm('cup_' + name, color or '#b8643a'), parent, loc=loc, n=20); hull(o, 0.004); return o
        if kind == 'bowl':
            o = lathe(name, [(0.0, -0.04), (0.08, -0.04), (0.1, 0.02), (0.09, 0.025), (0.0, -0.02)], hexm('bowl', color or '#b8643a'), parent, loc=loc, n=20); return o
        if kind == 'stylus':
            return tube(name, (0, -0.04, -0.02), (0.0, 0.05, -0.2), 0.01, 0.006, egypt.M('reed'), parent, n=8)
        if kind == 'cat': return cat(name, loc, s, r, color or '#d8a04e')
        if kind == 'stele':
            o = box(name, (0.7 * s, 0.35 * s, 2.2 * s), (loc[0], loc[1], loc[2] + 1.1 * s), hexm('stele', color or '#2a2a30', 0.85), parent, bev=0.12 * s); hull(o, 0.012)
            for k in range(14): box(f'{name}_l{k}', (0.5 * s, 0.02, 0.02 * s), (loc[0], loc[1] - 0.18 * s, loc[2] + 0.25 * s + k * 0.09 * s), hexm('stele_t', '#5a5a64'), parent, bev=0)
            ball(name + '_top', 0.36 * s, (loc[0], loc[1], loc[2] + 2.2 * s), hexm('stele', color or '#2a2a30', 0.85), parent, scale=(1, 0.48, 0.5)); return o
        if kind == 'gear_box':
            o = box(name, (0.32 * s, 0.18 * s, 0.2 * s), loc, hexm('bronze', color or '#5f8a6a', 0.8), parent, bev=0.02 * s); hull(o, 0.006)
            for k, (gx, gz, gr) in enumerate(((-0.06, 0.03, 0.07), (0.07, -0.02, 0.05), (0.0, -0.05, 0.035))):
                g = cyl(f'{name}_g{k}', gr * s, 0.02 * s, (loc[0] + gx * s, loc[1] - 0.1 * s, loc[2] + gz * s), hexm('bronze2', '#8aa86a', 0.8), parent, n=12, rot=(math.pi / 2, 0, 0))
            return o
        if kind == 'crown':
            o = lathe(name, [(0.0, 0.0), (0.16 * s, 0.0), (0.18 * s, 0.12 * s), (0.0, 0.12 * s)], hexm('gold', '#e8b84a', 0.85), parent, loc=loc, n=24); hull(o, 0.004); return o
        if kind == 'sign':
            o = box(name, (0.9 * s, 0.06, 0.5 * s), (loc[0], loc[1], loc[2] + 0.25 * s), hexm('sign', color or '#f2efe6'), parent, bev=0.02); hull(o, 0.008); return o
        if kind == 'car': return places.car(name, loc, s, rz)
        if kind == 'boat': return places.boat(name, loc, s, rz)
        if kind == 'galley': return places.galley(name, loc, s, rz, color or 'red')
        if kind == 'curtain': return places.curtain(name, loc, 1.0, 1.3 * s)
        if kind == 'tower': return places.tower(name, loc, 2.0 * s)
        if kind == 'coins':
            rnd = random.Random(4)
            for k in range(34):
                a, q = rnd.uniform(0, 6.28), rnd.uniform(0, 1) ** 0.7
                o = cyl(f'{name}_{k}', 0.085 * s, 0.03 * s, (loc[0] + 0.3 * s * q * math.cos(a), loc[1] + 0.22 * s * q * math.sin(a), loc[2] + 0.02 * s + 0.26 * s * (1 - q) * rnd.uniform(0.5, 1)),
                        hexm('gold', color or '#e8b84a', 0.85), parent, n=20, rot=(rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0)); hull(o, 0.005)
            return o
        if kind == 'sack': return places.sack(name, loc, s, parent)
        if kind == 'money':
            for k in range(6):
                o = box(f'{name}_{k}', (0.3 * s, 0.16 * s, 0.05 * s), (loc[0] + 0.02 * (k % 2), loc[1], loc[2] + 0.03 * s + k * 0.055 * s), hexm('money', '#8fbf7a'), parent, bev=0.01); hull(o, 0.005)
            return o
        raise SystemExit(f'unknown prop kind {kind}')

    def cat(name, loc, s, r, col):
        root = empty(name, loc, (0, 0, r))
        m = hexm('cat_' + name, col); d = hexm('cat_d', '#1b1513', 0.9)
        b = ball(name + '_b', 0.16 * s, (0, 0, 0.18 * s), m, root, scale=(0.8, 1.4, 0.8)); hull(b, 0.006)
        h = ball(name + '_h', 0.11 * s, (0, -0.24 * s, 0.32 * s), m, root); hull(h, 0.006)
        for sx in (-1, 1):
            e = ball(f'{name}_e{sx}', 0.045 * s, (sx * 0.06 * s, -0.24 * s, 0.42 * s), m, root, scale=(0.7, 0.4, 1.2)); hull(e, 0.004)
            ball(f'{name}_i{sx}', 0.018 * s, (sx * 0.04 * s, -0.33 * s, 0.34 * s), d, root)
            for fy in (-0.12, 0.14):
                l = cyl(f'{name}_l{sx}{fy}', 0.03 * s, 0.16 * s, (sx * 0.07 * s, fy * s, 0.08 * s), m, root, n=10); hull(l, 0.004)
        t = tube(name + '_t', (0, 0.2 * s, 0.2 * s), (0, 0.45 * s, 0.45 * s), 0.025 * s, 0.02 * s, m, root, n=8); hull(t, 0.004)
        return root

    # ------------------------------------------------------------------ sets
    W = {}; MOVERS = []
    def build():
        if SET in ('egypt_village', 'egypt_night'): egypt.village()
        elif SET in ('meso_city', 'meso_tablet'): meso.city()
        elif SET == 'meso_stall': meso.city(); meso.stall()
        elif SET in ('rome_street', 'greek_street'):
            rome.street()
            if SET == 'greek_street':
                wm = hexm('greek_wall', '#f2efe6', 0.8)
                for o in bpy.data.objects:
                    if o.name.startswith(('house', 'insula')) and o.type == 'MESH' and o.data.materials and 'wall' in o.data.materials[0].name: o.data.materials[0] = wm
        elif SET == 'rome_fullery': rome.fullery()
        elif SET == 'rome_palace': rome.palace()
        elif SET == 'museum':
            W.update(museum.gallery())
        elif SET == 'lab': lab.room()
        elif SET == 'dig':
            box('ground', (300, 300, 0.1), (0, 0, -0.05), egypt.M('sand'), bev=0)
            for i, (x, y, w, d) in enumerate(((0, 2.4, 6, 0.4), (-2.6, 0.5, 0.4, 4), (2.6, 0.5, 0.4, 4))):
                b = box(f'trench_wall{i}', (w, d, 1.3), (x, y, 0.0), egypt.M('rock1'), bev=0.05); hull(b, 0.02)
            rnd = random.Random(5)
            for i in range(6):
                b = box(f'ruin{i}', (rnd.choice((0.9, 0.3)), rnd.choice((0.3, 0.8)), rnd.uniform(0.3, 0.7)), (-1.8 + (i % 3) * 1.6, 0.9 + (i // 3) * 0.9, 0.1), egypt.M(f'mud{i % 3}'), bev=0.04); hull(b, 0.012)
            egypt.basket('dig_basket', (1.4, -0.7, 0.0), 1.0); egypt.hills(40.0)
            for o in bpy.data.objects:
                if o.name == 'peak': o.hide_render = True   # looks like a pyramid: wrong outside Egypt
        elif SET == 'ship_med': places.ship(False)
        elif SET in ('arena', 'arena_dry'): places.arena(SET == 'arena')
        elif SET in ('road', 'paris', 'parlor', 'ship', 'hall_cn', 'college', 'lake_city', 'indus'): getattr(places, SET)()
        elif SET == 'courtyard':
            t1, t2, wall = hexm('k_tile', '#b8543a'), hexm('k_tile2', '#a8482e'), hexm('k_wall', '#f2efe6', 0.8)
            for i in range(12):
                for j in range(10): box(f'kt{i}_{j}', (0.49, 0.49, 0.04), (-3 + i * 0.5, -2.5 + j * 0.5, 0.0), t1 if (i + j) % 2 else t2, bev=0.01)
            box('k_wall', (10, 0.3, 3.2), (0, 2.4, 1.6), wall, bev=0)
            box('k_door', (0.9, 0.1, 2.0), (0.0, 2.24, 1.0), hexm('k_doorc', '#3f6a8a', 0.8), bev=0.02)
            box('k_grass', (60, 40, 0.1), (0, -22, -0.06), hexm('k_grassc', '#5e9a3e', 0.75), bev=0)
        else:
            raise SystemExit(f'unknown set {SET}')
        if SET == 'meso_tablet':
            tb = box('desk', (1.0, 0.7, 0.62), (0.0, -0.25, 0.31), egypt.M('rock1'), bev=0.05); hull(tb, 0.014)
        for k, p in enumerate(spec.get('props', [])):
            o_ = prop(p['kind'], tuple(p['at']), p.get('s', 1.0), p.get('rz', 0), p.get('color'), name=p.get('name', f"p{k}_{p['kind']}"))
            W.setdefault('props', []).append(o_)
            if p.get('move'): MOVERS.append((o_, Vector(p['at']), Vector(p['move'])))
        ex = spec.get('exhibit')
        if ex and 'case_top' in W:
            W['exhibit'] = prop(ex['kind'], (0.0, 0.0, W['case_top'] + 0.02), ex.get('s', 1.0), ex.get('rz', 0), ex.get('color'), name='exhibit')

    # ------------------------------------------------------------------ cast
    def pz_carry(c): return c.get('pose') == 'carry'
    C = {}
    def cast():
        for i, c in enumerate(spec.get('cast', [])):
            cid = c.get('id', f'c{i}'); who = c.get('who', 'eg_worker'); rz = c.get('rz', 0); at = c.get('at', [0, 0])
            loc = (at[0], at[1], at[2] if len(at) > 2 else 0.0)
            if who == 'roman':
                R = rome.roman(cid, loc, rz, tunic=c.get('tunic', '#c0452f'), skin=c.get('skin', '#e2b48c'), hair=c.get('hair', '#2a1c14'),
                               toga=c.get('toga', False), emperor=c.get('emperor', False))
            else:
                base = C_[who]; sp = dict(base, id=cid, mat_suffix='_' + cid)
                if c.get('skin'):
                    h = c['skin']; sp.update(skin=h, glove=h, face=dict(base['face'], skin=tuple(int(h[k:k + 2], 16) for k in (1, 3, 5))))
                if c.get('hair'): sp.update(hat_main=c['hair'])
                if c.get('robe'): sp.update(linen=c['robe'])      # the skirt under the robe must not show through
                sp.update(c.get('spec', {}))
                sp['face'] = {k: tuple(v) if isinstance(v, list) else v for k, v in {**base['face'], **sp['face']}.items()}   # JSON has no tuples
                R = hybrid.character(cid, loc, math.radians(rz), sp)
                if c.get('robe'): meso.robe(R, c['robe'], fringe=c.get('fringe', True))
            if c.get('scale'): R['root'].scale = (c['scale'],) * 3
            if c.get('hold'):
                R['held'] = prop(c['hold'], (0, -0.05, -0.08), 0.8, parent=R['J']['wrist.R'], name=f'{cid}_held')
            if c.get('helm'):
                hd = R['J']['head']; g = hexm('helm', '#d9a93f', 0.82)
                h = ball(f'{cid}_helm', 0.315, (0, 0.04, 0.45), g, hd, scale=(1.04, 1.04, 0.72)); hull(h, 0.01)
                b = cyl(f'{cid}_brim', 0.335, 0.045, (0, 0.04, 0.46), g, hd, n=32); hull(b, 0.006)
                for k in range(9):
                    a = math.radians(-70 + k * 17.5); f = box(f'{cid}_crest{k}', (0.06, 0.1, 0.14), (0, 0.04 + 0.31 * math.sin(a), 0.46 + 0.27 * math.cos(a)), hexm('crest', '#c8402f'), hd, rot=(-a, 0, 0), bev=0.02); hull(f, 0.006)
            if c.get('qing'):
                hd = R['J']['head']; o = lathe(f'{cid}_qhat', [(0.0, 0.3), (0.1, 0.27), (0.34, 0.02), (0.36, 0.0), (0.33, -0.01), (0.0, 0.05)], hexm('qhat', '#c8402f'), hd, loc=(0, 0.02, 0.44), n=36); hull(o, 0.01)
                b = cyl(f'{cid}_qband', 0.365, 0.035, (0, 0.02, 0.44), hexm('qband', '#2a2230'), hd, n=36); hull(b, 0.005); k_ = ball(f'{cid}_qball', 0.05, (0, 0.02, 0.77), hexm('gold', '#e8b84a', 0.85), hd); hull(k_, 0.005)
            if pz_carry(c): prop('sack', (-0.1, 0.16, 0.3), 0.72, parent=R['J']['spine'], name=f'{cid}_sack')
            if c.get('crown'): prop('crown', (0, 0, 0.42), 1.4, parent=R['J']['head'], name=f'{cid}_crown')
            R['spec'] = c; R['home'] = Vector(loc)
            C[cid] = R

    WORK = lambda t: {'spine': (25, 0, 0), 'neck': (10, 0, 0), 'shoulder.R': (-80 + 15 * math.sin(t * 10), 0, -10), 'elbow.R': (-20, 0, 0), 'shoulder.L': (-40, 0, 10), 'elbow.L': (-50, 0, 0)}
    WRITE = lambda t: {'spine': (16, 0, 0), 'neck': (8, 0, 0), 'shoulder.L': (-55, 0, -12), 'elbow.L': (-30, 0, 0),
                       'shoulder.R': (-80 + bht.wobble(t, 16, 6), 0, 14 + bht.wobble(t, 11, 5)), 'elbow.R': (-15, 0, 0)}
    DRINK = lambda t: dict(bht.P_IDLE, **{'shoulder.R': (-95, 0, -10), 'elbow.R': (-125 - 10 * math.sin(t * 2), 0, 0), 'neck': (-12, 0, 0)})

    CARRY = {'spine': (10, 0, 0), 'shoulder.L': (-150, 0, 20), 'elbow.L': (-70, 0, 0), 'shoulder.R': (-150, 0, -20), 'elbow.R': (-70, 0, 0)}
    FAINT = lambda t: {'spine': (-16 + bht.wobble(t, 4, 3), 0, bht.wobble(t, 3, 5)), 'neck': (-16, 0, bht.wobble(t, 3, 8)), 'shoulder.L': (-5, 0, 10), 'elbow.L': (-5, 0, 0), 'shoulder.R': (-5, 0, -10), 'elbow.R': (-5, 0, 0)}
    def RUN(t, rate=2.6):
        s = math.sin(t * rate * math.tau)
        return {'spine': (14, 0, 3 * s), 'shoulder.L': (-10 + 55 * s, 0, 10), 'elbow.L': (-85, 0, 0), 'shoulder.R': (-10 - 55 * s, 0, -10), 'elbow.R': (-85, 0, 0),
                'hip.L': (-38 * s, 0, 0), 'hip.R': (38 * s, 0, 0)}, 0.07 * abs(s)

    def act(t):
        u = t / DUR
        for o, p0, p1 in MOVERS: o.location = p0.lerp(p1, u)
        for cid, R in C.items():
            c = R['spec']; pz = c.get('pose', 'IDLE'); hands = tuple(c.get('hands', ('fist', 'fist'))); P = None
            if pz == 'walk' or c.get('walk'):
                Pw, bob = bht.walk_pose(t, 2.0)
                if c.get('walk'):
                    tgt = Vector((c['walk'][0], c['walk'][1], R['home'].z)); R['root'].location = R['home'].lerp(tgt, u) + Vector((0, 0, bob))
                    d = tgt - R['home']
                    if d.length > 1e-3: R['root'].rotation_euler.z = math.atan2(d.x, -d.y)
                P = Pw if pz in ('walk', 'IDLE') else POSES.get(pz, Pw)
                if pz == 'run': P, rb = RUN(t); R['root'].location.z += rb - bob
                elif pz == 'carry': P = dict(CARRY, **{k: v for k, v in Pw.items() if k.startswith('hip')})
                elif pz == 'faint': P = dict(FAINT(t), **{k: v for k, v in Pw.items() if k.startswith('hip')})
            elif pz == 'run': P, rb = RUN(t); R['root'].location.z = R['home'].z + rb
            elif pz == 'carry': P = CARRY
            elif pz == 'faint': P = FAINT(t)
            elif pz == 'work': P = WORK(t); hands = ('open', 'open')
            elif pz == 'write': P = WRITE(t); hands = ('open', 'fist')
            elif pz == 'drink': P = DRINK(t)
            elif pz == 'WAVE': P = dict(bht.P_WAVE, **{'shoulder.R': (-160, 0, -25 + 25 * math.sin(t * 9))}); hands = ('fist', 'open')
            else: P = POSES.get(pz, bht.P_IDLE)
            m = c.get('mouth')
            lines = c.get('lines')
            if m == 'talk': m = talk(t, 7) if (not lines or lines[0] <= t <= lines[1]) else 'smile'
            hybrid.pose(R, P); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1])
            ex = c.get('expr', 'neutral'); ex = EXPR_ALIAS.get(ex, ex)
            kw = dict(expr=ex, blink=blink(t, (0.8 + i_off(cid), 2.9, 5.1)))
            if m: kw['mouth'] = m
            if c.get('gaze'): kw['gaze'] = tuple(c['gaze'])
            hybrid.set_face(R, **kw)
        if 'exhibit' in W: W['exhibit'].rotation_euler.z = 0.25 * math.sin(t * 0.7)

    def i_off(cid): return (sum(map(ord, cid)) % 7) * 0.17

    cam = bht.Cam()
    CAM = spec.get('cam', {'on': 'all', 'shot': 'medium', 'push': True})
    DIST = {'wide': (4.4, 1.6, 0.95, 28), 'medium': (2.6, 1.4, 1.05, 30), 'close': (1.9, 1.45, 1.2, 32)}
    def camera(t):
        u = seg(t, 0, DUR)
        if 'from' in CAM:
            p = lerp3(tuple(CAM['from']), tuple(CAM.get('end', CAM['from'])), u)
            cam(p, tuple(CAM['to']), CAM.get('lens', 30), CAM.get('fstop', 4.0), ink=CAM.get('ink', 1.0)); return
        d, h, lz, lens = DIST[CAM.get('shot', 'medium')]
        if CAM.get('follow') and CAM.get('on') in C:
            q = C[CAM['on']]['root'].location; a = math.radians(CAM.get('side', 0)); k = 1.08 - 0.14 * u
            cam((q.x + math.sin(a) * d * k, q.y - math.cos(a) * d * k, h), (q.x, q.y, lz), CAM.get('lens', lens), CAM.get('fstop', 4.0), ink=CAM.get('ink', 1.0)); return
        if CAM.get('on', 'all') == 'all' or CAM.get('on') not in C:
            pts = [R['home'] for R in C.values()] or [Vector((0, 0, 0))]
            ctr = sum(pts, Vector((0, 0, 0))) / len(pts); spread = max((p - ctr).length for p in pts)
            d += spread * 1.6; rz = math.radians(CAM.get('side', 0))
            if 'exhibit' in W and not C: ctr = Vector((0, 0, W['case_top'] - 0.4))
        else:
            R = C[CAM['on']]; ctr = R['home'].copy(); rz = R['root'].rotation_euler.z + math.radians(CAM.get('side', 0))
            if R['root'].scale.x < 0.95: h *= R['root'].scale.x; lz *= R['root'].scale.x
        k = (1.12 - 0.22 * u) if CAM.get('push', True) else 1.0
        f = Vector((math.sin(rz), -math.cos(rz), 0))
        p = ctr + f * d * k + Vector((0, 0, h)); tgt = ctr + Vector((0, 0, lz))
        cam(tuple(p), tuple(tgt), CAM.get('lens', lens), CAM.get('fstop', 4.0), ink=CAM.get('ink', 1.0))

    build(); cast(); hybrid.set_emit(1.0)
    bht.run(S, MODE, SHOT, act, camera)
